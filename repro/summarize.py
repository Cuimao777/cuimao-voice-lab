"""Recompute the tables and verify the listening set. Uses Python 3.10+ only."""

import argparse
import csv
import hashlib
import json
import math
import statistics
import wave
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RATE = 44_100
LANGS = ("zh", "en", "ja")
LEVELS = ("calm", "angry", "furious", "rage")


def read_table(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def quantile(values, p):
    ordered = sorted(values)
    pos = p * (len(ordered) - 1)
    i = int(pos)
    return ordered[i] + (ordered[math.ceil(pos)] - ordered[i]) * (pos - i)


def summarize(rows):
    first = [float(r["ttfa_ms"]) for r in rows]
    done = [float(r["completion_ms"]) for r in rows]
    frames = [int(r["pcm_frames"]) for r in rows]
    require(all(0 < a <= b and n > 0 for a, b, n in zip(first, done, frames)), "Invalid timing")
    secs = sum(frames) / RATE
    total = math.fsum(done) / 1000
    return {
        "n": len(rows),
        "raw_s": secs,
        "wall_s": total,
        "ttfa_p50_ms": quantile(first, 0.5),
        "ttfa_p95_ms": quantile(first, 0.95),
        "wall_p50_ms": quantile(done, 0.5),
        "wall_p95_ms": quantile(done, 0.95),
        "rtf": total / secs,
        "speed": secs / total,
    }


def duplex_stats(rows):
    for row in rows:
        end = 4 * 0.320 + int(row["input_frames"]) / 16_000
        first = float(row["first_delta_s"])
        require(abs(1000 * (first - end) - int(row["after_input_ms"])) <= 0.551, "Timing mismatch")
        require(float(row["last_delta_s"]) >= first and int(row["output_bytes"]) > 0, "Bad audio")
    delay = [int(r["after_input_ms"]) for r in rows]
    return {
        "n": len(rows),
        "sessions": len({r["session"] for r in rows}),
        "p50_ms": statistics.median(delay),
        "min_ms": min(delay),
        "max_ms": max(delay),
        "output_s": sum(int(r["output_bytes"]) for r in rows) / (2 * RATE),
        "chunks": sum(int(r["audio_chunks"]) for r in rows),
    }


def verify(rows):
    clips = read_table("clips.csv")
    selected = {r["clip"]: r for r in rows if r["clip"]}
    require(len({r["take"] for r in rows}) == len(rows) == 116, "Take IDs")
    require(len(clips) == len(selected) == sum(bool(r["clip"]) for r in rows) == 18, "Clip IDs")
    require(sum(r["condition"] == "scene" for r in rows) == 6, "Scene count")
    cells = {(lang, level) for lang in LANGS for level in LEVELS}
    require(
        Counter((r["language"], r["condition"]) for r in selected.values() if r["condition"] != "scene")
        == Counter(cells),
        "Intensity grid",
    )
    prompts = json.loads((ROOT / "data/prompts.json").read_text("utf-8"))
    js = (ROOT / "docs/tracks.js").read_text("utf-8").strip()
    tracks = json.loads(js.removeprefix("window.STUDY_CLIPS=").removesuffix(";"))
    ids = [r["clip"] for r in clips]
    require(
        set(ids) == set(selected)
        and ids == [t["id"] for t in tracks]
        and ids == [p["clip"] for p in prompts],
        "Playlist order",
    )
    for clip, prompt, track in zip(clips, prompts, tracks):
        label = clip["clip"]
        take = selected[label]
        require(take["take"] == track["take"] == clip["take"], label)
        require(take["language"] == track["lang"] == prompt["language"], label)
        require(track["explicit"] == prompt["explicit"] == (take["condition"] != "scene"), label)
        require(
            float(take["temperature"]) == prompt["temperature"]
            and int(take["token_cap"]) == prompt["max_new_tokens"],
            label,
        )
        require(
            track["ttfa"] == float(take["ttfa_ms"]) and track["complete"] == float(take["completion_ms"]),
            label,
        )
        require(abs(track["rawSec"] - int(take["pcm_frames"]) / RATE) < 0.000051, label)
        for ext in ("wav", "mp3"):
            asset = ROOT / "docs/audio" / (label + "." + ext)
            require(hashlib.sha256(asset.read_bytes()).hexdigest() == clip[ext + "_sha256"], label)
            if ext == "wav":
                with wave.open(str(asset), "rb") as wav:
                    require(
                        (wav.getnchannels(), wav.getframerate(), wav.getsampwidth()) == (1, RATE, 2), label
                    )
                    require(wav.getnframes() == int(clip["edited_frames"]), label)
                    require(abs(track["sec"] - wav.getnframes() / RATE) < 0.000051, label)
    return sum(int(r["edited_frames"]) for r in clips) / RATE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Keep unrounded values")
    args = parser.parse_args()
    rows = read_table("takes.csv")
    edited = verify(rows)
    groups = {
        "all": rows,
        "scenes": [r for r in rows if r["condition"] == "scene"],
        "intensity": [r for r in rows if r["condition"] != "scene"],
        "released": [r for r in rows if r["clip"]],
    }
    for language in LANGS:
        groups[language] = [r for r in rows if r["language"] == language]
    results = {name: summarize(group) for name, group in groups.items()}
    duplex = duplex_stats(read_table("duplex.csv"))
    if args.json:
        print(json.dumps({"tts": results, "duplex": duplex, "edited_s": edited}, indent=2))
        return
    print("group         n    raw_s   wall_s   TTFA p50/p95 ms     EOF p50/p95 ms    RTF  speed")
    for name, s in results.items():
        print(
            f"{name:10} {s['n']:4} {s['raw_s']:8.3f} {s['wall_s']:8.3f}  "
            f"{s['ttfa_p50_ms']:7.2f} {s['ttfa_p95_ms']:7.2f}   "
            f"{s['wall_p50_ms']:8.2f} {s['wall_p95_ms']:8.2f}   {s['rtf']:.4f} {s['speed']:5.2f}x"
        )
    print("Duplex", duplex)
    print(f"Verified 18 edited clips ({edited:.3f} s) and both encodings.")


if __name__ == "__main__":
    main()
