"""Optional local-only conditioning for a voice you have permission to use."""

import argparse
import functools
import os
import wave
from pathlib import Path


@functools.lru_cache(maxsize=1)
def load_voice():
    from safetensors import safe_open

    path = Path(os.environ["VOICE_LAB_REF"]).resolve(strict=True)
    if path.stat().st_mode & 0o077:
        raise PermissionError("Conditioning file must be private (mode 0600)")
    with safe_open(str(path), framework="pt", device="cpu") as fp:
        text = fp.metadata()["ref_text"]
        codes = fp.get_tensor("codes")
    if codes.ndim != 2 or codes.shape[1] != 10 or codes.shape[0] <= 4 or not text.strip():
        raise ValueError("Expected nonempty text and frame-major 10-codebook reference")
    return {"ref_codes": codes, "ref_text": text}


def encode(model, wav, transcript, output):
    import torch
    from safetensors.torch import save
    from vllm_omni.model_executor.models.fish_speech.dac_encoder import (
        encode_reference_audio_codes,
    )

    if output.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Store personal material outside this repository")
    text = transcript.read_text("utf-8").strip()
    if not text:
        raise ValueError("Empty transcript")
    with wave.open(str(wav), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, 24000):
            raise ValueError("Provide a 24 kHz mono 16-bit PCM WAV")
        data = bytearray(f.readframes(f.getnframes()))
    if torch.cuda.device_count() != 3:
        raise ValueError("Expose exactly the three assigned devices in stage order")
    torch.cuda.set_device(2)
    audio = torch.frombuffer(data, dtype=torch.int16).float().div_(32768)
    with torch.inference_mode():
        codes = encode_reference_audio_codes(str(model), audio, 24000, device="cuda:2").cpu().contiguous()
    if codes.ndim != 2 or codes.shape[1] != 10 or codes.shape[0] <= 4:
        raise ValueError("Unexpected reference dimensions")
    data = save({"codes": codes}, metadata={"ref_text": text})
    with output.open("xb") as fp:
        fp.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("model", "wav", "transcript", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    encode(args.model, args.wav, args.transcript, args.output.resolve())
