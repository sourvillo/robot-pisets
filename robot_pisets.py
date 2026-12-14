"""Render text as pen strokes without contacting a plotter."""
import argparse
import unicodedata
from pathlib import Path

from glyphs import get_cursive_glyph

A4 = (210, 297)
MARGIN = 12
CAP = 5
LINE = 9


def layout(text):
    """Return separate strokes in mm, with the origin at the page's top left."""
    strokes = []
    y = MARGIN + CAP + 1
    for row in unicodedata.normalize("NFC", text).expandtabs(4).splitlines():
        if y > A4[1] - MARGIN - 2:
            raise ValueError("text exceeds the A4 page height")
        x = MARGIN + 1
        for ch in row:
            if ch.isspace():
                x += 2
                continue
            advance, glyph = get_cursive_glyph(ch)
            if not glyph:
                raise ValueError(f"unsupported character: {ch!r}")
            for stroke in glyph:
                points = [(x + CAP * (gx + .25 * gy), y - CAP * gy)
                          for gx, gy in stroke]
                if len(points) == 1:
                    px, py = points[0]
                    points.append((px + .12, py))
                if any(not (MARGIN <= px <= A4[0] - MARGIN and MARGIN <= py <= A4[1] - MARGIN)
                       for px, py in points):
                    raise ValueError("text exceeds the A4 page margins; insert line breaks")
                if points:
                    strokes.append(points)
            x += CAP * advance + .18
        y += LINE
    return strokes


def svg(strokes):
    paths = []
    for stroke in strokes:
        points = " ".join(f"{x:.3f},{y:.3f}" for x, y in stroke)
        paths.append(f'<polyline points="{points}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" '
            'viewBox="0 0 210 297">\n'
            '<g fill="none" stroke="#172a44" stroke-width=".27" '
            'stroke-linecap="round" stroke-linejoin="round">\n'
            + "\n".join(paths) + "\n</g>\n</svg>\n")


def gcode(strokes):
    """Emit an XY-only simulator trace, not a machine-ready job."""
    f = ["; SIMULATION ONLY - no pen lift, homing, origin or calibration",
         "G21", "G90"]
    for stroke in strokes:
        x, y = stroke[0]
        f.extend(("; PEN UP", f"G0 X{x:.3f} Y{A4[1]-y:.3f}", "; PEN DOWN"))
        for x, y in stroke[1:]:
            f.append(f"G1 X{x:.3f} Y{A4[1]-y:.3f} F300")
    return "\n".join(f + ["; END", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 text file")
    parser.add_argument("output", type=Path, help=".svg or simulation-only .gcode")
    args = parser.parse_args()
    renderer = {".svg": svg, ".gcode": gcode}.get(args.output.suffix.lower())
    if renderer is None:
        parser.error("output must end in .svg or .gcode")
    if args.input.resolve() == args.output.resolve():
        parser.error("input and output must be distinct")
    try:
        strokes = layout(args.input.read_text(encoding="utf-8"))
        if not strokes:
            raise ValueError("input has no drawable text")
        args.output.write_text(renderer(strokes), encoding="utf-8")
    except (UnicodeError, OSError, ValueError) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
