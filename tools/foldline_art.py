# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools[woff]==4.69.1","uharfbuzz==0.57.0"]
# ///
"""Original, two-ink vector masters for a fictional short-run print workshop."""

from __future__ import annotations

import io
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "examples/foldline/art"
FONTS = ROOT / "examples/fonts"
PINE = "#0C3F32"
OAT = "#FFF5DF"
CORAL = "#FC5B42"


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") if x != 0 else "0"


def write(name, width, height, content, label, fill=PINE):
    text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" fill="{fill}" role="img"><title>{label}</title>\n{content}\n</svg>\n'
    (OUT / (name + ".svg")).write_text(text, encoding="utf-8")


def lettering(text):
    """Shape the bundled OFL face once for consistent placement without a live font."""
    base = TTFont(FONTS / "fraunces-latin-full-normal.woff2")
    f = instantiateVariableFont(base, {"wght": 615, "opsz": 85, "WONK": 1, "SOFT": 55})
    f.flavor = None
    b = io.BytesIO()
    f.save(b)
    font = hb.Font(hb.Face(b.getvalue()))
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"kern": True})
    scaled = 82 / f["head"].unitsPerEm
    xs = 0
    glyphs = f.getGlyphSet()
    order = f.getGlyphOrder()
    pen = SVGPathPen(glyphs, ntos=fmt)
    for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions):
        glyph = glyphs[order[info.codepoint]]
        glyph.draw(
            TransformPen(
                pen,
                (
                    scaled,
                    0,
                    0,
                    -scaled,
                    xs + pos.x_offset * scaled,
                    63 - pos.y_offset * scaled,
                ),
            )
        )
        xs += pos.x_advance * scaled - 4.25
    return round(xs + 6), '<path d="' + pen.getCommands() + '"/>'


def identity():
    stem = "M1 17 23 4v58L1 75Z"
    upper = "M27 4h46L60 24H27Z"
    lower = "M27 28h32L46 48H27Z"
    mark = '<path d="' + stem + upper + lower + '"/>'
    w, outline = lettering("Foldline")
    for suffix, ink in [("", PINE), ("-reverse", OAT)]:
        write("mark" + suffix, 75, 78, mark, "Foldline folded F", ink)
        write(
            "foldline" + suffix,
            w + 80,
            78,
            mark + '<g transform="translate(78 0)">' + outline + "</g>",
            "Foldline",
            ink,
        )
    # Open up the counter for the 16 px drawing.
    write(
        "mark-small",
        16,
        16,
        '<path d="M0 4 5 1v12l-5 3zm6-3h10l-3 4H6zm0 5h7l-3 4H6z"/>',
        "Foldline small F",
    )


def flower(petals, rx, ry, dist, color, rotation=0):
    return (
        f'<g fill="{color}" transform="rotate({rotation})">'
        + "".join(
            f'<ellipse cx="0" cy="-{dist}" rx="{rx}" ry="{ry}" transform="rotate({fmt(i * 360 / petals)})"/>'
            for i in range(petals)
        )
        + "</g>"
    )


def flora():
    # Separate color plates permit showing the registration and the final overprint.
    green = """<path d="M258 700Q300 498 345 270" fill="none" stroke="#0C3F32" stroke-width="12"/>
    <path d="M277 626Q98 656 39 396Q226 395 277 626M302 519Q367 356 586 387Q516 576 302 519Z"/>
    <circle cx="339" cy="273" r="101"/>"""
    green = '<g transform="translate(-22 4)">' + green + "</g>"
    red = (
        '<g transform="translate(308 279)">'
        + flower(14, 51, 145, 132, CORAL, 7.5)
        + "</g>"
    )
    for name, content in [("plate-pine", green), ("plate-coral", red)]:
        write(name, 600, 700, content, "Flower plate in " + name.split("-")[1])
    write(
        "flower",
        600,
        700,
        green + '<g style="mix-blend-mode:multiply">' + red + "</g>",
        "Two overlapping ink plates form a flower",
    )
    # A field of daisy discs with a single spot overprint at the intersections.
    unit = 240
    for name, fill, accent in [
        ("tile", PINE, CORAL),
        ("tile-quiet", "#E9DFC8", "#E9DFC8"),
    ]:
        parts = []
        for x in [0, unit]:
            for y in [0, unit]:
                parts.append(
                    f'<g transform="translate({x} {y})">'
                    + flower(12, 18, 53, 47, fill)
                    + "</g>"
                )
        parts.append(
            '<g transform="translate(120 120)" style="mix-blend-mode:multiply">'
            + flower(12, 19, 54, 47, accent, 15)
            + "</g>"
        )
        write(name, unit, unit, "".join(parts), "Alternating round flower repeat")
    # For a landscape feature use a radiating fan from the same family.
    wheel = flower(22, 30, 165, 155, CORAL, 6)
    wheel += (
        '<g style="mix-blend-mode:multiply">' + flower(16, 19, 102, 98, PINE) + "</g>"
    )
    write(
        "sun",
        640,
        640,
        '<g transform="translate(320 320)">' + wheel + "</g>",
        "Two flower impressions make a sun",
    )


def icons():
    drawings = {
        "stock": "M4 7 11 3h9v14l-6 4H4ZM4 7h10l6-4M14 7v14",
        "ink": "M12 2C9 7 5 10 5 14a7 7 0 0 0 14 0C19 10 15 7 12 2ZM9 15q0 2 3 2",
        "proof": "M19 12v8H4V4h10M9 10l3 3 9-9",
        "pickup": "M4 8h16l1 13H3zM8 10V7a4 4 0 0 1 8 0v3",
        "fold": "M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3zM9 3v15M15 6v15",
        "trim": "M6 2v16h16M2 6h16v16M14 10l-4 4",
    }
    for title, d in drawings.items():
        write(
            "icon-" + title,
            24,
            24,
            f'<path d="{d}" fill="none" stroke="{PINE}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>',
            title,
        )


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    identity()
    flora()
    icons()
