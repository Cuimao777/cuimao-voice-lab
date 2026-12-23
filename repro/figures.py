"""Generate both README figures from the public data with the standard library."""

import argparse
import html
import json
import statistics

from summarize import RATE, ROOT, read_table

FIGURES = ROOT / "docs/figures"
ACCENT = "#d7fb60"
INK = "#18201d"
GREY = "#5c665f"
GREEN = "#456a12"
ORANGE = "#ba4c21"


def fit(xs, ys):
    slope, intercept = statistics.linear_regression(xs, ys)
    r2 = statistics.correlation(xs, ys) ** 2
    return slope, intercept, r2


def svg(title, width, height, bg):
    return [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img">'
        ),
        f"<title>{html.escape(title)}</title>",
        f'<rect width="100%" height="100%" rx="16" fill="{bg}"/>',
    ]


def label(x, y, text, size=15, color=INK, anchor="start", weight=400, mono=False):
    font = "Consolas, Liberation Mono, monospace" if mono else "Arial, Microsoft YaHei, sans-serif"
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-weight="{weight}" font-size="{size}" '
        f'text-anchor="{anchor}" fill="{color}">{html.escape(str(text))}</text>'
    )


def path(d, color, width=1):
    return f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none"/>'


def save(parts, name, check):
    result = "\n".join([*parts, "</svg>", ""])
    asset = FIGURES / name
    if check:
        if result != asset.read_text(encoding="utf-8"):
            raise ValueError("Figure out of date: " + name)
    else:
        asset.write_text(result, encoding="utf-8", newline="\n")


def cover(zh, tracks):
    title = "凌晨两点，同一个声音" if zh else "Two in the morning, one voice"
    a = svg(title, 1080, 262, INK)
    a.extend(
        [
            '<circle cx="55" cy="48" r="23" fill="#d7fb60"/>',
            '<path d="M50 38l16 10-16 10Z" fill="#18201d"/>',
            label(96, 58, title, 31, "#ffffff", weight=600),
            label(1042, 53, "进入试听室  ↗" if zh else "Open listening room  ↗", 19, ACCENT, "end", 600),
            path("M32 90H1048", "#3f4944"),
        ]
    )
    for i, t in enumerate(tracks[:3]):
        y = 119 + 52 * i
        a.append(label(35, y + 6, t["lang"].upper(), 19, ACCENT, weight=600, mono=True))
        left = 96
        step = (910 - left) * t["sec"] / 8 / len(t["wave"])
        lines = []
        for j, v in enumerate(t["wave"]):
            h = max(0.8, v * 0.2)
            lines.append(f"M{left + step * j:.1f} {y - h:.1f}v{2 * h:.1f}")
        a.append(path("".join(lines), "#d2dfca", 2.2))
        a.append(label(1043, y + 6, f"{t['sec']:.2f} s", 18, "#edf1ea", "end", mono=True))
    return a


def chart(zh, rows):
    name = "原始音频时长与合成耗时" if zh else "Streaming latency vs. raw speech duration"
    a = svg(name, 1080, 437, "#f6f6f0")
    a.append(label(30, 43, name, 25, INK, weight=600))
    for j, (en, cn, color, n) in enumerate(
        [("Other takes", "其余样本", GREEN, 98), ("Released", "入选样本", ORANGE, 18)]
    ):
        x = 728 + 170 * j
        a.append(f'<circle cx="{x}" cy="35" r="5" fill="{color}"/>')
        a.append(label(x + 12, 41, f"{cn if zh else en}  ({n})", 15))
    xs = [int(r["pcm_frames"]) / RATE for r in rows]
    for i, (attr, title, low, high, step) in enumerate(
        [
            ("ttfa_ms", "首包时间" if zh else "First PCM", 126, 144, 3),
            ("completion_ms", "整句生成耗时" if zh else "Completion", 400, 1400, 200),
        ]
    ):
        left = 80 + i * 528
        right = left + 422
        ys = [float(r[attr]) for r in rows]
        slope, intercept, r2 = fit(xs, ys)
        print(f"{attr} = {intercept:.5f} + {slope:.5f} * duration_s, R² = {r2:.6f}")

        def px(v, left=left, right=right):
            return left + (v - 2.5) / 5.5 * (right - left)

        def py(v, low=low, high=high):
            return 345 - (v - low) / (high - low) * 226

        a.append(label(left, 92, title + "  (ms)", 19, weight=600))
        a.append(label(right, 92, f"R² = {r2:.4f}", 16, GREY, "end", mono=True))
        for v in range(low, high + 1, step):
            a.append(path(f"M{left} {py(v):.2f}H{right}", "#d6dbd1"))
            a.append(label(left - 11, py(v) + 5, v, 15, GREY, "end", mono=True))
        for v in range(3, 9):
            a.append(label(px(v), 371, v, 15, GREY, "middle", mono=True))
        a.append(
            label((left + right) / 2, 405, "原始音频时长 (s)" if zh else "Raw audio (s)", 16, INK, "middle")
        )
        lo, hi = min(xs), max(xs)
        a.append(
            path(
                f"M{px(lo):.2f} {py(intercept + slope * lo):.2f}L{px(hi):.2f} {py(intercept + slope * hi):.2f}",
                "#888e84",
                1.5,
            )
        )
        for x, y, r in sorted(zip(xs, ys, rows), key=lambda point: bool(point[2]["clip"])):
            selected = bool(r["clip"])
            color = ORANGE if selected else GREEN
            a.append(
                f'<circle cx="{px(x):.2f}" cy="{py(y):.2f}" r="{4.7 if selected else 3.7}" '
                f'fill="{color}" fill-opacity="{0.97 if selected else 0.6}" stroke="#fff" stroke-width=".55"/>'
            )
    return a


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    js = (ROOT / "docs/tracks.js").read_text(encoding="utf-8")
    data = json.loads(js.strip().removeprefix("window.STUDY_CLIPS=").removesuffix(";"))
    takes = read_table("takes.csv")
    for lang in ("en", "zh"):
        save(cover(lang == "zh", data), f"listen-{lang}.svg", args.check)
        save(chart(lang == "zh", takes), f"latency-{lang}.svg", args.check)
