"""Descriptive F0 on edited, released WAVs only. Requires praat-parselmouth 0.4.7."""

import argparse
import csv
import io
import statistics

import parselmouth
from summarize import ROOT, quantile, read_table


def analyze(path, floor, ceiling):
    sound = parselmouth.Sound(str(path))
    pitch = sound.to_pitch_ac(time_step=0.010, pitch_floor=floor, pitch_ceiling=ceiling)
    frequencies = pitch.selected_array["frequency"]
    voiced = [float(f) for f in frequencies if f > 0]
    if not voiced:
        raise ValueError("No voiced frames")
    return (
        len(frequencies),
        len(voiced),
        f"{statistics.median(voiced):.2f}",
        f"{quantile(voiced, 0.90):.2f}",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    print("praat-parselmouth", parselmouth.__version__, "Praat", parselmouth.PRAAT_VERSION)
    result = io.StringIO()
    writer = csv.writer(result, lineterminator="\n")
    writer.writerow(["clip", "floor_hz", "ceiling_hz", "frames", "voiced", "f0_p50_hz", "f0_p90_hz"])
    for row in read_table("clips.csv"):
        for low, high in [(65, 550), (75, 500)]:
            path = ROOT / "docs/audio" / (row["clip"] + ".wav")
            writer.writerow([row["clip"], low, high, *analyze(path, low, high)])
    path = ROOT / "data/pitch.csv"
    if args.check:
        if result.getvalue() != path.read_text(encoding="utf-8"):
            raise ValueError("Pitch measurements differ. Check the Praat version and platform.")
    else:
        path.write_text(result.getvalue(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
