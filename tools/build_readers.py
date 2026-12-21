# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown-it-py==4.4.0"]
# ///
"""Compile the offline reading edition from the same files the assistant uses."""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
from html import escape
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from markdown_it import MarkdownIt
from markdown_it.token import Token

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/read"
PAGES = {
    "setup": "README.md",
    "install": "INSTALL.md",
    "research": "RESEARCH.md",
    "testing": "tests/README.md",
    "credits": "CREDITS.md",
    "guide": "examples/foldline/guidelines.md",
    "website": "examples/website.md",
    "board-studio": "skills/aura-board/references/studio.md",
    "overtone": "examples/overtone/README.md",
    "rehearsal": "examples/foldline/studies/slide-test.md",
    "audit": "examples/foldline/studies/audit.md",
}
SKILLS = {p.parent.name: p for p in sorted((ROOT / "skills").glob("aura*/SKILL.md"))}
REFS = {p.stem: p for p in sorted((ROOT / "skills/aura/references").glob("*.md"))}
FILES = {**{k: ROOT / v for k, v in PAGES.items()}, **REFS, **SKILLS}
INDEX = {v: k for k, v in FILES.items()}
CATALOG = {
    d["id"]: d
    for d in json.loads(
        (ROOT / "docs/catalog.js")
        .read_text(encoding="utf-8")
        .split("const auraCatalog = ", 1)[1]
        .strip()
        .rstrip(";")
    )
}


def relative(path):
    return quote(Path(os.path.relpath(path, OUT)).as_posix(), safe="/-._~")


def link_from(source, link):
    # Keep the downloadable guide useful offline even when GitHub needs absolute links.
    public = "https://jlsteenwyk.com/aura/"
    if source == ROOT / "README.md" and link.startswith(public):
        local = link[len(public):]
        local = {"": "Start-here.html", "skills/": "Start-here.html#skills",
                 "#work": "Start-here.html#work", "work/overtone/": "examples/overtone/README.md"}.get(local, local)
        local = local.replace("assets/studio/#", "assets/studio/index.html#")
        link = local + "index.html" if local.endswith("/") else local
    url = urlsplit(link)
    if url.scheme or url.netloc or not url.path:
        return link
    target = (source.parent / unquote(url.path)).resolve()
    if not target.is_relative_to(ROOT):
        raise ValueError(f"Link escapes kit: {link}")
    path = INDEX[target] + ".html" if target in INDEX else relative(target)
    return urlunsplit(("", "", path, url.query, url.fragment))


def table_labels(tokens):
    """Retain native headers and add a matching visual hint to stacked phone rows."""
    roles = {
        "table": "table",
        "thead": "rowgroup",
        "tbody": "rowgroup",
        "tr": "row",
        "th": "columnheader",
        "td": "cell",
    }
    keys = []
    index = 0
    for i, token in enumerate(tokens):
        tag = token.tag
        if tag in roles and token.nesting == 1:
            token.attrSet("role", roles[tag])
            if tag == "table":
                keys = []
            if tag == "tr":
                index = 0
            if tag == "th":
                token.attrSet("scope", "col")
                keys.append(tokens[i + 1].content)
        yield token
        if token.type == "td_open":
            label = escape(keys[index])
            yield Token(
                "html_inline",
                "",
                0,
                content=f'<span aria-hidden="true" class="col-label">{label}</span>',
            )
            index += 1


def render(slug, source):
    text = source.read_text(encoding="utf-8")
    skill = slug in SKILLS
    if skill:
        text = text.split("---", 2)[2].lstrip()
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    tokens = md.parse(text)
    heads = []
    ids = set()
    title = ""
    for i, t in enumerate(tokens):
        if t.type == "heading_open":
            h = tokens[i + 1].content
            key = re.sub("[^a-z0-9]+", "-", h.lower()).strip("-") or "section"
            unique = key
            n = 1
            while unique in ids:
                n += 1
                unique = f"{key}-{n}"
            ids.add(unique)
            t.attrSet("id", unique)
            if t.tag == "h1":
                title = h
            if t.tag == "h2":
                heads.append((unique, h))
        if t.type == "table_open":
            t.attrSet("aria-label", heads[-1][1] if heads else title)
        for child in t.children or []:
            for attr in ("href", "src"):
                url = child.attrGet(attr)
                if url:
                    child.attrSet(attr, link_from(source, url))
    if not title:
        raise ValueError(f"Title missing in {source}")
    body = md.renderer.render(list(table_labels(tokens)), md.options, {})
    body = body.replace(
        "<table ",
        '<div class="reader-table"><table ',
    ).replace("</table>", "</table></div>")
    body = body.replace("<pre>", '<pre tabindex="0">')
    section = "Reference" if slug in REFS else "Studio notes"
    start = "../../Start-here.html"
    action = (
        '<a class="doc-action" href="../../Start-here.html#brief">Build a brief ↗</a>'
    )
    if skill:
        section = "Skill / $" + slug
        row = CATALOG[slug]
        start += "#" + slug
        url = escape(link_from(ROOT / "Start-here.html", row["url"]))
        action = f'<a class="doc-action" href="{url}">{escape(row["link"])} ↗</a><a class="doc-action" href="{start}">Get a prompt ↗</a>'
    elif slug in {"board-studio", "overtone"}:
        action = (
            '<a class="doc-action" href="../../skills/aura-board/assets/studio/index.html">Open Board Studio ↗</a>'
            '<a class="doc-action" href="../../skills/aura-board/assets/studio/index.html#overtone">Compare Overtone ↗</a>'
        )
    elif slug in {"guide", "audit", "rehearsal"}:
        section = "Example / Foldline"
        action = '<a class="doc-action" href="../../examples/foldline/board.html">See the board ↗</a><a class="doc-action" href="../../output/pdf/Foldline.pdf">Open the PDF ↗</a>'
    elif slug == "website":
        section = "Public site study"
        action = '<a class="doc-action" href="aura-extract.html">Read the skill ↗</a>'
    elif slug == "setup":
        action = '<a class="doc-action" href="install.html">Install Aura ↗</a><a class="doc-action" href="../../Start-here.html#brief">Build a brief ↗</a>'
    elif slug == "research":
        action = '<a class="doc-action" href="testing.html">Read the test notes ↗</a>'
    entries = "".join(f'<a href="#{key}">{escape(h)}</a>' for key, h in heads)
    nav = (
        ('<nav aria-label="On this page" class="page-toc">' + entries + "</nav>")
        if entries
        else ""
    )
    source_link = relative(source)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Aura</title>
<link rel="icon" href="../../brand/mark.svg">
<link rel="stylesheet" href="../aura.css"><link rel="stylesheet" href="../read.css">
</head>
<body id="top">
<a class="skip" href="#text">Skip to text</a>
<header class="page rail">
<a href="../../Start-here.html" class="stamp"><img src="../../brand/mark.svg" width="44" height="42" alt="">Aura</a>
<nav aria-label="Studio"><a href="setup.html">Guide</a><a href="../../Start-here.html#work">Examples</a><a href="../../Start-here.html#skills">Skills</a><a href="research.html">Research</a></nav>
<a href="{start}" class="setup">← {"Back to skill" if skill else "Studio"}</a>
</header>
<main class="page reader">
<aside class="side"><div class="pin"><div class="label">{escape(section)}</div>{nav}<div class="doc-links">{action}</div></div></aside>
<article id="text">
{body}
<div class="closing"><a href="{source_link}">Markdown source</a><a href="#top">Back to top ↑</a></div>
</article>
</main>
<footer class="page rail"><a class="stamp" href="../../Start-here.html"><img src="../../brand/mark.svg" width="44" height="42" alt="">Aura</a>
<nav aria-label="Footer"><a href="install.html">Install</a><a href="testing.html">Testing</a><a href="credits.html">Credits</a></nav>
</footer>
</body>
</html>
"""


def demo_source():
    """Embed just the three fictional samples for direct file:// and standalone use."""
    folder = ROOT / "examples/overtone"
    spec = [
        ("Soundcheck", "project.aura.json"),
        ("House lights", "house-lights.json"),
        ("Box office", "box-office.json"),
    ]
    projects = {}
    for name, file in spec:
        value = json.loads((folder / file).read_text(encoding="utf-8"))
        for slot, attachment in value.get("assets", {}).items():
            if (
                slot != "visual"
                or attachment.get("path") != "stage.svg"
                or set(attachment) - {"path", "alt"}
            ):
                raise ValueError("Review attachments before adding them to the demo")
            raw = (folder / "stage.svg").read_bytes()
            value["assets"][slot] = {
                "name": "stage.svg",
                "alt": attachment["alt"],
                "data": "data:image/svg+xml;base64,"
                + base64.b64encode(raw).decode("ascii"),
            }
        projects[name] = value
    return (
        "// Generated from examples/overtone by tools/build_readers.py.\n"
        "window.AuraDemo = "
        + json.dumps(projects, ensure_ascii=False, indent=2)
        + ";\n"
    )


def build(check=False):
    if not check:
        OUT.mkdir(parents=True, exist_ok=True)
    stale = []
    demo = ROOT / "skills/aura-board/assets/studio/demo.js"
    if check:
        if not demo.is_file() or demo.read_text(encoding="utf-8") != demo_source():
            stale.append("Board Studio example")
    else:
        demo.write_text(demo_source(), encoding="utf-8")
    for slug, source in FILES.items():
        result = render(slug, source)
        path = OUT / (slug + ".html")
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != result:
                stale.append(slug)
        else:
            path.write_text(result, encoding="utf-8")
    if check:
        stale.extend(p.stem for p in OUT.glob("*.html") if p.stem not in FILES)
    if stale:
        raise ValueError("Rebuild or review obsolete reader pages: " + ", ".join(stale))
    print(("Verified" if check else "Wrote"), len(FILES), "reader pages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
