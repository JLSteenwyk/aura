"""Turn one or several local Aura website observations into a portable visual index."""

from __future__ import annotations

import argparse
import math
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

sys.dont_write_bytecode = True
from records import read, require

HERE = Path(__file__).resolve().parent
MODES = (
    ("h1", "Main heading"),
    ("accent", "Accent within heading"),
    ("h2", "Section heading"),
    ("p", "Paragraph"),
    ("nav", "Navigation"),
    ("action", "Button or link"),
    ("overlay", "Dialog or consent interface"),
)


def text(value):
    return escape(str(value), quote=True)


def px(value):
    if not isinstance(value, str) or not re.fullmatch(r"-?[\d.]+px", value):
        return text(value)
    return f"{float(value[:-2]):.1f}"


def matches(row, kind):
    tag = row["tag"]
    if not row.get("example"):
        return False
    if kind == "overlay":
        return bool(row.get("overlay"))
    if row.get("overlay"):
        return False
    if kind == "accent":
        return bool(row.get("accentOf"))
    if kind == "nav":
        return tag in ("button", "a") and row.get("region") in (
            "nav",
            "navigation",
            "header",
        )
    if kind == "action":
        return tag in ("button", "a") and row.get("region") not in (
            "nav",
            "navigation",
            "header",
            "footer",
        )
    return tag == kind


def fonts(row, long=False):
    face = row.get("glyphFonts")
    if not face:
        return "Unconfirmed" if row.get("example") else "No text sample"
    labels = []
    for record in face:
        name = text(
            record.get("postScriptName") or record.get("familyName") or "Unnamed"
        )
        if long:
            name += f" ({text(record.get('glyphCount', '?'))} glyphs)"
        labels.append(name)
    return " · ".join(labels)


def dimensions(row):
    s = row["styles"]
    return f"{px(s['fontSize'])} / {px(s['lineHeight'])}"


def position(row, view):
    if not row.get("inViewport"):
        return ""
    w, h = view.get("viewport", [view["width"], view["height"]])
    x, y, a, b = row["box"]
    if (
        not all(
            type(n) in (float, int) and math.isfinite(n) for n in (w, h, x, y, a, b)
        )
        or min(w, h, a, b) <= 0
    ):
        return ""
    top, left = max(0, y), max(0, x)
    height, width = min(h, y + b) - top, min(w, x + a) - left
    if min(height, width) <= 0:
        return ""
    return ",".join(
        f"{n:.4f}"
        for n in (100 * left / w, 100 * top / h, 100 * width / w, 100 * height / h)
    )


def trace(row, key, view):
    values = position(row, view)
    if not values:
        return '<span class="below">Outside crop</span>'
    name = text(
        row.get("example")
        or row.get("label")
        or row.get("tag")
        or row.get("type")
        or "surface"
    )
    return f'<button type="button" aria-label="Locate {name}" data-box="{values}" aria-controls="shot-{key.split("-")[0]}" aria-pressed="false">Locate</button>'


def sample(row, key, view):
    s = row["styles"]
    example = text(row.get("example", "")) or "Surface"
    flags = " · ".join(map(text, row.get("review", []))) or (
        "Check layers" if row["complexSurface"] else "Check painted pair"
    )
    count = row.get("occurrences", 1)
    context = (
        f'<dt>Accent within</dt><dd><bdi dir="auto">{text(row["accentOf"])}</bdi></dd>'
        if row.get("accentOf")
        else ""
    )
    features = " · ".join(
        text(s[k])
        for k in (
            "fontWeight",
            "fontStyle",
            "letterSpacing",
            "fontVariationSettings",
            "fontFeatureSettings",
            "textTransform",
        )
        if s.get(k) and s[k] not in ("none", "normal")
    )
    note = row.get("language") or "unspecified"
    return f"""<section class="sample" id="{key}">
<div class="row">
<div><span class="tag">{text(row.get("region", "page"))} / {text(row["tag"])}</span> <bdi dir="auto">{example}</bdi></div>
<div class="glyph"><span class="tag">{dimensions(row)} px</span>{fonts(row)}</div>
<div>{trace(row, key, view)}</div></div>
<details><summary>Source details · {text(count)} in group</summary>
<dl>
{context}<dt>Font stack</dt><dd>{text(s["fontFamily"])}</dd>
<dt>Rendered</dt><dd>{fonts(row, True)}</dd>
<dt>Type details</dt><dd>{features} · {text(note)} · {text(s.get("direction", ""))}</dd>
<dt>CSS foreground</dt><dd>{text(s["color"])}</dd>
<dt>Surface hint</dt><dd>{text(row.get("surfaceHint") or "Unresolved")}</dd>
<dt>Review</dt><dd>{flags}</dd>
<dt>Locator</dt><dd><code>{text(row["locator"])}</code></dd>
</dl></details></section>"""


def asset(row, key, view):
    w, h = row["box"][2:]
    label = text(row.get("label") or "No label")
    note = ", ".join(map(text, row.get("paintHints") or [])) or "Inspect image"
    source = (
        f"<p>Source hint, parameters omitted</p><code>{text(row['sourceHint'])}</code>"
        if row.get("sourceHint")
        else ""
    )
    return f"""<section class="sample" id="{key}">
<div class="row">
<div><span class="tag">{text(row.get("region", ""))} / {text(row["type"])}</span><bdi dir="auto">{label}</bdi></div>
<div class="glyph"><span class="tag">{text(w)} × {text(h)} px</span>{note}</div>
<div>{trace(row, key, view)}</div></div>
<details><summary>Image details</summary><code>{text(row["locator"])}</code>{source}</details>
</section>"""


def surface(key, kind, view, stamp, relative):
    url = text(view["url"])
    image = quote(relative(kind + ".png"), safe="/-._")
    raw = quote(relative("observations.json"), safe="/-._")
    notices = "".join(f"<li>{text(line)}</li>" for line in view.get("notices", []))
    cues = view.get("links", [])
    links = "".join(
        f"<li>{text(row['text'])} · {text(row['href'])}</li>" for row in cues
    )
    if links:
        links = f"<details><summary>Possible first-party resources to verify</summary><ul>{links}</ul></details>"
    rows = view["samples"]
    pictures = view.get("artwork", [])
    samples = "".join(sample(row, f"{key}-s{i}", view) for i, row in enumerate(rows))
    assets = "".join(asset(row, f"{key}-i{i}", view) for i, row in enumerate(pictures))
    if assets:
        assets = (
            "<h3>Image and vector candidates</h3><p>These are rendered sizes. Fills can belong to illustrations or third parties.</p>"
            + assets
        )
    if notices:
        notices = '<ul class="warning">' + notices + "</ul>"
    heading = text(view.get("title") or view["url"])
    lang = text(view.get("language") or "unspecified language")
    return f"""<section id="{key}" class="page">
<div class="rule"><span>{text(kind)} / {int(view["width"])} × {int(view["height"])}</span><a href="#overview">Overview ↑</a></div>
<h2>{heading}</h2>
<p class="url">{url} · {stamp} · {lang}</p>
{notices}
<div class="inspect">
<div class="left">
<figure class="{kind}" id="shot-{key}">
<div class="frame"><img src="{image}" alt="First view of {heading} on {kind}"><span class="locator" hidden></span></div>
<figcaption><a href="{image}">Open original</a><a class="return" hidden>Back to sample ↓</a></figcaption></figure>
</div>
<div class="observations">
<h3>Type and surfaces</h3>
<p>{len(rows)} of {int(view["distinctStylesSeen"])} style groups. One measured node per group. The pair shows size and leading. Expand a row for computed CSS and glyph data.</p>
{samples}
{assets}
<div class="raw">{links}<a href="{raw}">Open capture data</a></div>
</div></div>
</section>"""


def overview(key, view, kind):
    for i, row in enumerate(view["samples"]):
        if matches(row, kind):
            words = text(row["example"])
            note = "Check layers" if row["complexSurface"] else "Check surface"
            return f"""<a class="pick" href="#{key}-s{i}">
<span class="reading">{dimensions(row)} <small>px</small></span><strong>{fonts(row)}</strong>
<bdi dir="auto">{words}</bdi>
<span class="tag">{note} ↘</span>
</a>"""
    return '<div class="absent">No matching sample</div>'


def report(folders, dest):
    dest = Path(dest).absolute()
    require(dest.suffix.lower() == ".html", "use an HTML destination")
    require(dest.parent.is_dir(), "create the study folder first")
    require(not dest.exists() and not dest.is_symlink(), "choose a new report filename")
    sections = []
    cards = []
    for n, folder in enumerate(folders, 1):
        folder = Path(folder).resolve()
        require(
            folder.is_relative_to(dest.parent.resolve()),
            "keep the output beside or above its captures",
        )
        info = read(folder / "observations.json")
        stamp = text(info["captured"][:19].replace("T", " ")) + " UTC"
        url = text(info["requested"])
        title = text(info["views"]["desktop"].get("title") or info["requested"])
        variants = []

        def relative(name, base=folder):
            return (base / name).relative_to(dest.parent.resolve()).as_posix()

        for kind in ["desktop", "phone"]:
            require((folder / (kind + ".png")).is_file(), f"missing {kind} image")
            key = f"v{n}{kind}"
            view = info["views"][kind]
            sections.append(surface(key, kind, view, stamp, relative))
            choices = "".join(
                f'<div data-kind="{k}"{"" if k == "h1" else " hidden"}>{overview(key, view, k)}</div>'
                for k, _ in MODES
            )
            variants.append(
                f'<div><a class="tag" href="#{key}">{kind} · {int(view["width"])} px ↘</a>{choices}</div>'
            )
        cards.append(
            f'<div class="compare"><h2><span class="tag">Page {n:02d}</span>{title}<small>{url}</small></h2>{"".join(variants)}</div>'
        )
    options = "".join(f'<option value="{k}">{v}</option>' for k, v in MODES)
    css = (HERE / "evidence.css").read_text(encoding="utf-8")
    js = (HERE / "evidence.js").read_text(encoding="utf-8")
    content = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aura · Website evidence</title>
<style>{css}</style>
<body><header class="rule" id="overview"><span>Aura / Website evidence</span><span>Internal study</span></header>
<main><h1>Read the page</h1>
<p class="intro">Compare the first sampled example of a role across layouts. Follow a measurement to the screenshot. A shared tag can serve different purposes.</p>
<div class="choose"><label for="role">Compare</label><select id="role">{options}</select><span>Size / line height · Rendered face</span></div>
{"".join(cards)}
<p class="fine">Reduced motion in fresh Chromium sessions. Dimensions in CSS pixels. The rendered face refers to the measured node, which may include children. Overlays, fallback and page state can change the result. URLs omit queries and fragments. Keep screenshots and text internal. These observations do not establish approved brand rules.</p>
{"".join(sections)}
</main>
<footer class="rule"><span>Aura / Evidence</span><a href="#overview">Top ↑</a></footer>
<script>{js}</script></body></html>"""
    with dest.open("x", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "captures",
        nargs="+",
        type=Path,
        help="one or more folders made by studio.py observe",
    )
    parser.add_argument(
        "--out",
        required=True,
        type=Path,
        help="new .html file in the common parent folder",
    )
    args = parser.parse_args()
    try:
        report(args.captures, args.out)
        print("Wrote", args.out)
    except (KeyError, IndexError, TypeError, ValueError, OSError) as err:
        sys.exit(f"Aura: {err}")
