"""Time one streaming speech request to a local SGLang-Omni worker."""

import argparse
import base64
import http.client
import json
import os
import time
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def payload(clip, reference=None, transcript=None, explicit=False):
    samples = json.loads((ROOT / "data/prompts.json").read_text("utf-8"))
    item = next((p for p in samples if p["clip"] == clip), None)
    if not item or (item["explicit"] and not explicit):
        raise ValueError("Unknown clip or missing --allow-explicit")
    obj = {"model": "drama-3", "response_format": "pcm", "stream": True}
    for k in ("input", "temperature", "top_p", "top_k", "max_new_tokens"):
        obj[k] = item[k]
    if reference is not None or transcript is not None:
        if not reference or not transcript:
            raise ValueError("Supply both --reference and --transcript")
        if any(p.resolve().is_relative_to(ROOT) for p in (reference, transcript)):
            raise ValueError("Keep voice material outside this repository")
        text = transcript.read_text("utf-8").strip()
        with wave.open(str(reference), "rb") as f:
            if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, 24000) or not text:
                raise ValueError("Expected mono signed PCM16, 24 kHz, with nonempty transcript")
        data = base64.b64encode(reference.read_bytes()).decode("ascii")
        obj["references"] = [{"audio_path": "data:audio/wav;base64," + data, "text": text}]
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")


def measure(body, port):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=55)
    headers = {"Content-Type": "application/json"}
    if token := os.environ.get("VOICE_LAB_TOKEN"):
        headers["Authorization"] = "Bearer " + token
    try:
        pieces = []
        first = None
        start = time.perf_counter()
        conn.request("POST", "/v1/audio/speech", body, headers=headers)
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Speech request failed with HTTP {response.status}")
        if "json" in response.getheader("Content-Type", "").lower():
            raise RuntimeError("Expected a PCM stream")
        while block := response.read1(65536):
            if first is None:
                first = time.perf_counter() - start
            pieces.append(block)
        pcm = b"".join(pieces)
        elapsed = time.perf_counter() - start
    finally:
        conn.close()
    if first is None or len(pcm) % 2 or pcm.startswith(b"RIFF"):
        raise ValueError("Missing or invalid raw PCM16")
    return pcm, {
        "pcm_frames": len(pcm) // 2,
        "ttfa_ms": round(first * 1000, 1),
        "completion_ms": round(elapsed * 1000, 1),
        "rtf": round(elapsed * 88200 / len(pcm), 5),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default=8100, type=int)
    parser.add_argument("--clip", default="afterhours")
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--transcript", type=Path)
    parser.add_argument("--allow-explicit", action="store_true")
    parser.add_argument("--out", type=Path, help="Optional new WAV outside this repository")
    args = parser.parse_args()
    os.umask(0o077)
    if args.out and (args.out.exists() or args.out.resolve().is_relative_to(ROOT)):
        parser.error("Choose a new output file outside this repository")
    body = payload(args.clip, args.reference, args.transcript, args.allow_explicit)
    pcm, stats = measure(body, args.port)
    if args.out:
        with args.out.open("xb") as raw, wave.open(raw, "wb") as out:
            out.setparams((1, 2, 44100, 0, "NONE", "not compressed"))
            out.writeframes(pcm)
    print(json.dumps(dict(clip=args.clip, conditioned=bool(args.reference), **stats)))


if __name__ == "__main__":
    main()
