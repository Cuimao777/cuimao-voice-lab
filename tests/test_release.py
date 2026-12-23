"""Offline regression checks. No weights, external endpoints or personal material."""

import asyncio
import base64
import contextlib
import importlib.util
import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "repro"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deployment"))
import loopback
import prepare_duplex
import summarize
import tts_probe


class GateTests(unittest.IsolatedAsyncioTestCase):
    async def test_routes(self):
        import os
        from unittest.mock import AsyncMock, patch

        with patch.dict(os.environ, VOICE_LAB_TOKEN="x" * 40):
            for role, kind, method, path in (
                ("tts", "http", "POST", "/v1/audio/speech"),
                ("asr", "http", "POST", "/v1/audio/transcriptions"),
                ("duplex", "websocket", None, "/v1/realtime"),
            ):
                app, send = AsyncMock(), AsyncMock()
                gate = loopback.Gate(app, role)
                scope = {"type": kind, "method": method, "path": path, "headers": []}
                await gate(scope, None, send)
                app.assert_not_called()
                self.assertEqual(
                    send.await_args_list[0]
                    .args[0]
                    .get("status", send.await_args_list[0].args[0].get("code")),
                    403 if kind == "http" else 1008,
                )
                scope["headers"] = [(b"authorization", b"Bearer " + b"x" * 40)]
                await gate({**scope, "path": "/unsupported"}, None, send)
                app.assert_not_called()
                await gate(scope, None, send)
                app.assert_awaited_once()
        with patch.dict(os.environ, VOICE_LAB_TOKEN=""), self.assertRaises(RuntimeError):
            loopback.Gate(None)


class Release(unittest.TestCase):
    def test_streaming(self):
        rows = summarize.read_table("takes.csv")
        self.assertAlmostEqual(summarize.verify(rows), 94.968, places=3)
        stats = summarize.summarize(rows)
        self.assertAlmostEqual(stats["wall_s"], 99.2247)
        self.assertAlmostEqual(stats["ttfa_p50_ms"], 128.55)
        self.assertAlmostEqual(stats["ttfa_p95_ms"], 131.05)
        self.assertAlmostEqual(stats["wall_p50_ms"], 873.55)
        self.assertAlmostEqual(stats["rtf"], 0.1796, places=4)
        self.assertEqual(summarize.quantile([0, 1, 2], 0.75), 1.5)

    def test_turn_boundary(self):
        rows = summarize.read_table("duplex.csv")
        stats = summarize.duplex_stats(rows)
        self.assertEqual((stats["sessions"], stats["chunks"], stats["p50_ms"]), (2, 38, 1277))
        rows[0]["input_frames"] = "0"
        with self.assertRaises(ValueError):
            summarize.duplex_stats(rows)

    def test_payload(self):
        body = json.loads(tts_probe.payload("afterhours"))
        self.assertNotIn("seed", body)
        self.assertNotIn("references", body)
        self.assertEqual(body["response_format"], "pcm")
        self.assertTrue(body["stream"])
        with self.assertRaises(ValueError):
            tts_probe.payload("zh-angry")
        with self.assertRaises(ValueError):
            tts_probe.payload("low", Path("private.wav"))
        self.assertEqual(json.loads(tts_probe.payload("ja-rage", explicit=True))["max_new_tokens"], 260)

    def test_guard(self):
        with self.assertRaises(ValueError):
            prepare_duplex.replace("other revision", "missing", "new")
        with self.assertRaises(ValueError):
            prepare_duplex.replace("aa", "a", "b")

    def test_loopback_http(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                if self.path != "/v1/audio/speech" or body == b"fail":
                    return self.send_error(400)
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.end_headers()
                self.wfile.write(b"" if body == b"empty" else b"\x01\x00" * 4096)

            def log_message(self, *_):
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                pcm, stats = tts_probe.measure(tts_probe.payload("afterhours"), server.server_port)
                self.assertEqual(len(pcm), 8192)
                self.assertEqual(stats["pcm_frames"], 4096)
                self.assertLessEqual(stats["ttfa_ms"], stats["completion_ms"])
                with self.assertRaises(RuntimeError):
                    tts_probe.measure(b"fail", server.server_port)
                with self.assertRaises(ValueError):
                    tts_probe.measure(b"empty", server.server_port)
            finally:
                server.shutdown()
                worker.join()


@unittest.skipUnless(importlib.util.find_spec("aiohttp"), "Optional WebSocket tests require aiohttp")
class WebSocket(unittest.IsolatedAsyncioTestCase):
    async def test_session(self):
        import duplex_probe
        from aiohttp import web

        acks = []
        chunks = []
        data = base64.b64encode(b"\1\0" * 4410).decode("ascii")

        async def endpoint(request):
            ws = web.WebSocketResponse()
            await ws.prepare(request)
            packet = await ws.receive_json()
            self.assertEqual(packet["type"], "session.update")
            await ws.send_json({"type": "session.updated"})
            while True:
                packet = await ws.receive_json()
                if packet["type"] == "input_audio_buffer.append":
                    chunks.append(base64.b64decode(packet["audio"]))
                    if len(chunks) == 5:
                        await ws.send_json(
                            {"type": "response.audio.delta", "delta": data, "response_id": "one"}
                        )
                        await ws.send_json({"type": "response.done", "response": {"status": "completed"}})
                    else:
                        await ws.send_json({"type": "tick"})
                elif packet["type"] == "playback.ack":
                    acks.append(packet["played_ms"])
                elif packet["type"] == "session.close":
                    break
            await ws.close()
            return ws

        app = web.Application()
        app.router.add_get("/v1/realtime", endpoint)
        runner = web.AppRunner(app)
        await runner.setup()
        try:
            site = web.TCPSite(runner, "127.0.0.1", 0)
            await site.start()
            import wave
            from io import StringIO
            from tempfile import TemporaryDirectory

            with TemporaryDirectory() as folder:
                wav = Path(folder) / "probe.wav"
                with wave.open(str(wav), "wb") as output:
                    output.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
                    output.writeframes(b"\1\0" * 1600)
                with contextlib.redirect_stdout(StringIO()) as buf:
                    await asyncio.wait_for(duplex_probe.run(runner.addresses[0][1], [wav]), timeout=8)
                self.assertEqual(json.loads(buf.getvalue())["output_bytes"], 8820)
            self.assertEqual(chunks[:4], [bytes(10240)] * 4)
            self.assertEqual(chunks[4], b"\1\0" * 1600 + bytes(7040))
            self.assertEqual(acks, [100])
        finally:
            await runner.cleanup()


if __name__ == "__main__":
    unittest.main()
