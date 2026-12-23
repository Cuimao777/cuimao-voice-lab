"""Send a WAV at microphone cadence over a loopback-only WebSocket. Python 3.11+."""

import argparse
import asyncio
import base64
import json
import os
import time
import wave
from pathlib import Path

import aiohttp

TICK = 0.320
BLOCK = 10_240
SESSION = {
    "type": "session.update",
    "session": {
        "modalities": ["audio", "text"],
        "overlap_policy": "turn_controller",
        "audio": {
            "input": {"format": {"type": "audio/pcm", "rate": 16000}},
            "output": {"format": {"type": "audio/pcm", "rate": 44100}},
        },
        "extra_body": {"auto_response": True},
        "instructions": "请用自然的普通话简短回答，一两句话即可。",
    },
}


def read_wav(path):
    with wave.open(str(path), "rb") as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 16000):
            raise ValueError("Expected a mono, PCM16, 16 kHz WAV")
        frames = wav.readframes(wav.getnframes())
    if not frames or len(frames) > 32_000 * 60:
        raise ValueError("Expected a nonempty WAV up to one minute")
    return frames


async def trial(ws, frames):
    mic = bytes(BLOCK * 4) + frames
    end = len(mic) / 32_000
    start = time.monotonic()

    def now():
        return time.monotonic() - start

    async def feed():
        k = 0
        while True:
            await asyncio.sleep(max(0, (k + 1) * TICK - now()))
            part = mic[k * BLOCK : (k + 1) * BLOCK].ljust(BLOCK, b"\0")
            await ws.send_json(
                {
                    "type": "input_audio_buffer.append",
                    "format": "pcm16",
                    "sample_rate_hz": 16000,
                    "audio": base64.b64encode(part).decode("ascii"),
                }
            )
            k += 1

    async def acknowledge(rid, due, ms):
        await asyncio.sleep(max(0, due - now()))
        if rid and not ws.closed:
            await ws.send_json(
                {
                    "type": "playback.ack",
                    "response_id": rid,
                    "item_id": "item_" + rid,
                    "played_ms": ms,
                    "committed_ms": ms,
                }
            )

    sender = asyncio.create_task(feed())
    acks = []
    first = last = None
    total = 0
    queued_until = 0
    response_id = ""
    done = False
    nonzero = False
    try:
        async with asyncio.timeout(95):
            while not done or now() < queued_until + 0.48:
                if sender.done():
                    sender.result()
                    raise RuntimeError("Input stream stopped")
                try:
                    event = await ws.receive_json(timeout=2.5)
                except TimeoutError:
                    if done and now() >= queued_until + TICK:
                        break
                    continue
                kind = event["type"]
                reply = event.get("response") or {}
                response_id = event.get("response_id") or reply.get("id") or response_id
                if kind in {"session.error", "error", "session.closed"}:
                    raise RuntimeError("Realtime session failed or closed")
                if kind == "response.done":
                    if reply.get("status") in {"cancelled", "failed", "incomplete"}:
                        raise RuntimeError("No completed turn")
                    done = True
                elif kind in {"response.output_audio.delta", "response.audio.delta"} and event.get("delta"):
                    if first is None:
                        first = now()
                    pcm = base64.b64decode(event["delta"], validate=True)
                    if not pcm or len(pcm) % 2:
                        raise RuntimeError("Invalid output PCM")
                    total += len(pcm)
                    last = now()
                    queued_until = max(last, queued_until) + len(pcm) / 88200
                    nonzero = nonzero or any(pcm)
                    acks.append(
                        asyncio.create_task(acknowledge(response_id, queued_until, round(total / 88.2)))
                    )
            if not nonzero or first is None:
                raise RuntimeError("No nonzero audio received")
            await asyncio.gather(*acks)
    finally:
        for task in [sender, *acks]:
            task.cancel()
        await asyncio.gather(sender, *acks, return_exceptions=True)
    return {
        "input_frames": len(frames) // 2,
        "first_delta_s": round(first, 4),
        "after_input_ms": round((first - end) * 1000),
        "last_delta_s": round(last, 4),
        "output_bytes": total,
        "audio_chunks": len(acks),
    }


async def run(port, inputs):
    url = f"ws://127.0.0.1:{port}/v1/realtime?duplex=1&model=fishaudio/realtime1-mini-thinker"
    headers = {}
    if token := os.environ.get("VOICE_LAB_TOKEN"):
        headers["Authorization"] = "Bearer " + token
    async with (
        aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=None, sock_connect=5)) as client,
        client.ws_connect(url, headers=headers, heartbeat=20, max_msg_size=8 << 20) as ws,
    ):
        await ws.send_json(SESSION)
        for _ in range(10):
            event = await ws.receive_json(timeout=25)
            if event["type"] == "session.updated":
                break
            if event["type"] in {"session.error", "error"}:
                raise RuntimeError("Session setup failed")
        else:
            raise RuntimeError("No session.updated event")
        for i, wav in enumerate(inputs, start=1):
            stats = await trial(ws, read_wav(wav))
            print(json.dumps(dict(turn=i, **stats)), flush=True)
        await ws.send_json({"type": "session.close"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8200)
    parser.add_argument("wavs", nargs="+", type=Path, help="PCM16 inputs in playback order")
    opts = parser.parse_args()
    asyncio.run(run(opts.port, opts.wavs))
