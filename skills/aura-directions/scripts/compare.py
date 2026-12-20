"""Make one portable review page from two or three prepared visual directions."""

from __future__ import annotations

import argparse
import base64
import json
import sys
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def fields(obj, names, where, optional=()):
    if not isinstance(obj, dict):
        raise TypeError(f"{where} needs an object")
    required = set(names)
    missing = required - obj.keys()
    extra = obj.keys() - required - set(optional)
    if missing:
        raise ValueError(f"{where} is missing {sorted(missing)}")
    if extra:
        raise ValueError(f"Unknown fields in {where}: {sorted(extra)}")


def line(value, where):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where} needs text")
    return escape(value.strip())


def embed(path):
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        kind = "png"
    elif data.startswith(b"\xff\xd8\xff"):
        kind = "jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        kind = "webp"
    else:
        raise ValueError(f"Use a local PNG, WebP or JPEG proof for {path.name}")
    return "data:image/" + kind + ";base64," + base64.b64encode(data).decode("ascii")


def one(row, n, folder, types):
    key = f"{n:02d}"
    fields(row, ("name", "idea", "cost", *types), key)
    name = line(row["name"], "direction name")
    idea = line(row["idea"], "strength")
    cost = line(row["cost"], "tradeoff")
    frames = []
    for role, label in types.items():
        asset = row[role]
        fields(asset, ("file", "alt"), role)
        alt = line(asset["alt"], role + " description")
        if not isinstance(asset["file"], str):
            raise TypeError(f"{role} needs a file")
        path = (folder / asset["file"]).resolve()
        if not path.is_relative_to(folder) or not path.is_file():
            raise ValueError(f"Keep prepared proofs under {folder}")
        src = embed(path)
        frames.append(f"""<button class="proof {role}" type="button" aria-label="Open {key}, {label}. {alt}" data-view="{label}">
<img alt="{alt}" src="{src}"></button>""")
    return f"""<article id="route-{key}" data-code="{key}" data-name="{name}">
<h2>Direction {key}</h2>
{"".join(frames)}
<div class="note" hidden><h3>{name}</h3><p>{idea}</p><p><b>Tradeoff</b> &nbsp; {cost}</p></div>
<label for="note-{key}">Your notes on {key}</label>
<textarea id="note-{key}" rows="2" placeholder="What did you notice first?"></textarea>
</article>"""


def build(source):
    source = source.resolve()
    data = json.loads(source.read_text(encoding="utf-8"))
    fields(
        data,
        ("brand", "edition", "task", "primary", "directions"),
        "review",
        ("secondary", "recommendation"),
    )
    brand = line(data["brand"], "brand")
    edition = line(data["edition"], "edition")
    task = line(data["task"], "task")
    rows = data["directions"]
    if not isinstance(rows, list) or len(rows) not in (2, 3):
        raise ValueError("provide two or three directions")
    types = {
        role: line(data[role], role)
        for role in ["primary", "secondary"]
        if role in data
    }
    gallery = "".join(
        one(row, i, source.parent, types) for i, row in enumerate(rows, 1)
    )
    if len({r["name"].strip().casefold() for r in rows}) != len(rows):
        raise ValueError("give each direction a different name")
    recommendation = ""
    if "recommendation" in data:
        pick = data["recommendation"]
        fields(pick, ("number", "why"), "recommendation")
        number = pick["number"]
        if type(number) is not int or number not in range(1, len(rows) + 1):
            raise ValueError("check recommendation number")
        recommendation = f"<h2>A case for {number:02d}</h2><p>{line(pick['why'], 'recommendation')}</p><small>Design judgment for this brief. The decision is yours.</small>"
    options = "".join(
        f'<option value="{i:02d}">Develop direction {i:02d}</option>'
        for i in range(1, len(rows) + 1)
    )
    sizes = '<option value="all">All artwork</option><option value="distance">At a glance</option>'
    if len(types) == 2:
        sizes += "".join(
            f'<option value="{k}">{label} only</option>' for k, label in types.items()
        )
    css = (ASSETS / "review.css").read_text(encoding="utf-8")
    js = (ASSETS / "review.js").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{brand} · Direction review</title>
<style>{css}</style>
<body>
<header><span>Direction review &nbsp; / &nbsp; <span id="edition">{edition}</span></span><a href="#response">Your response ↓</a></header>
<main>
<div class="intro"><h1 id="brand">{brand}</h1><p>{task}</p></div>
<div class="controls">
<div class="view"><label for="view">Compare</label><select id="view">{sizes}</select></div>
<div class="actions"><button type="button" id="turn">Rotate order</button><button type="button" id="why" aria-expanded="false">Reveal design notes</button></div>
</div>
<p role="status" id="order"></p><p id="caution" role="alert"></p>
<div class="gallery c{len(rows)}">{gallery}</div>
<aside id="reading" hidden>{recommendation}</aside>
<section id="response">
<div class="form">
<h2>What comes next?</h2>
<p>Leave the decision open, ask for another round or choose a direction. A choice applies to this next step only.</p>
<label for="choice">Your call</label>
<select id="choice"><option value="">Keep the choice open</option>{options}<option value="again">Explore fresh alternatives</option></select>
<div id="next" hidden>
<label for="scope">Next step</label>
<select id="scope">
<option value="refine">Refine this direction</option>
<option value="board">Six-panel board</option>
<option value="guide">Quick guidelines</option>
<option value="book">Illustrated book</option>
<option value="both">Board and quick guidelines</option>
<option value="all">All three</option>
</select>
</div>
<label for="changes">What should stay or change?</label>
<textarea id="changes" rows="3" placeholder="Keep the lettering. Try a quieter background."></textarea></div>
<div class="response">
<h3>Reply to Aura</h3><p tabindex="0" id="reply"></p>
<button type="button" id="copy">Copy response</button>
<p id="copied" role="status"></p>
<small>This page sends nothing. Your notes stay here until you close or reload the page. Copy the response into the project conversation to continue.</small>
</div>
</section>
</main>
<dialog aria-labelledby="detail" id="viewer">
<div class="actions"><h2 id="detail">Detail</h2><button type="button" id="fit">Actual size</button><button type="button" id="close" autofocus>Close</button></div>
<div class="canvas" tabindex="0" role="group" aria-label="Enlarged proof"><img id="large" alt=""></div>
</dialog>
<footer>Made with Aura &nbsp; / &nbsp; Local review <a href="#brand">Back to the work ↑</a></footer>
<script>{js}</script></body></html>
"""


def write(source, path):
    if path.suffix.lower() != ".html":
        raise ValueError("choose a new .html file")
    html = build(source)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as fp:
        fp.write(html)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    try:
        write(args.source, args.out)
    except (TypeError, ValueError, OSError) as error:
        sys.exit(f"Aura: {error}")
    print("Saved", args.out)
