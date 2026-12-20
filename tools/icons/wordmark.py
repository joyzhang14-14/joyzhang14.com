"""A line of text in a system font, as an SVG of outlines, so every device shows the same letters.

Usage: python3 tools/icons/wordmark.py "My Portrait" "Snell Roundhand" 700 > wordmark.svg
Chrome lays the text out and prints it to a PDF, pdftocairo turns the glyphs into paths,
and the viewBox is cropped to the ink. The paths carry no fill, so the page's CSS colors them.
"""
import math
import pathlib
import re
import subprocess
import sys
import tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def outlines(text, family, weight):
    """[(path data, x, y)] for each glyph, in PDF points."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "w.html").write_text(
            '<!DOCTYPE html><meta charset="UTF-8"><style>@page{size:4000px 800px;margin:0}html,body{margin:0}'
            f'div{{font:{weight} 200px/1 "{family}";padding:250px 0 0 250px;white-space:nowrap}}</style><div>{text}</div>')
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={tmp / 'w.pdf'}", f"file://{tmp / 'w.html'}"],
                       check=True, capture_output=True)
        subprocess.run(["pdftocairo", "-svg", str(tmp / "w.pdf"), str(tmp / "w.svg")], check=True)
        svg = (tmp / "w.svg").read_text()
    glyphs = dict(re.findall(r'<g id="(glyph-[\d-]+)">\s*<path d="([^"]*)"/>', svg))
    return [(glyphs[g], float(x), float(y))      # a space has no path
            for g, x, y in re.findall(r'<use xlink:href="#(glyph-[\d-]+)" x="([\d.-]+)" y="([\d.-]+)"/>', svg)
            if g in glyphs]


def segments(d, ox, oy):
    """The path as absolute commands with its numbers moved by (ox, oy)."""
    out = []
    for cmd, nums in re.findall(r"([MLCZ])([^MLCZ]*)", d):
        v = [float(n) for n in nums.split()]
        out.append((cmd, [(v[i] + ox, v[i + 1] + oy) for i in range(0, len(v), 2)]))
    return out


def extent(paths):
    """Exact bounding box of the outlines: end points plus the turning points of each curve."""
    xs, ys = [], []
    for segs in paths:
        cur = None
        for cmd, pts in segs:
            if cmd == "C":
                for axis, acc in ((0, xs), (1, ys)):
                    p0, p1, p2, p3 = cur[axis], pts[0][axis], pts[1][axis], pts[2][axis]
                    a, b, c = -p0 + 3 * p1 - 3 * p2 + p3, 2 * (p0 - 2 * p1 + p2), p1 - p0
                    roots = ([-c / b] if b else []) if abs(a) < 1e-12 else (
                        [(-b + s * math.sqrt(b * b - 4 * a * c)) / (2 * a) for s in (1, -1)] if b * b >= 4 * a * c else [])
                    for t in roots:
                        if 0 < t < 1:
                            acc.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3)
            if pts:
                cur = pts[-1]
                xs.append(cur[0])
                ys.append(cur[1])
    return min(xs), min(ys), max(xs), max(ys)


def wordmark(text, family, weight):
    paths = [segments(d, x, y) for d, x, y in outlines(text, family, weight)]
    x0, y0, x1, y1 = extent(paths)
    d = "".join(cmd + " ".join(f"{px - x0:.1f} {py - y0:.1f}" for px, py in pts) for segs in paths for cmd, pts in segs)
    return f'<svg viewBox="0 0 {x1 - x0:.1f} {y1 - y0:.1f}" aria-hidden="true" focusable="false"><path d="{d}"/></svg>'


if __name__ == "__main__":
    print(wordmark(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "400"))
