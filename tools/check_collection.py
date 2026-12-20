# /// script
# requires-python = ">=3.10"
# dependencies = ["beautifulsoup4==4.15.0", "pypdf==7.4.2", "PyYAML==6.0.5", "markdown-it-py==4.4.0"]
# ///
"""Check that the skills, offline site, editable examples and exports agree."""

from __future__ import annotations

import re
import struct
import sys
from collections import Counter
from functools import cache
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree
from zipfile import ZipFile

import yaml
from bs4 import BeautifulSoup
from pypdf import PdfReader

sys.dont_write_bytecode = True
from build_readers import CATALOG, ROOT, SKILLS
from build_readers import build as readers

sys.path.insert(0, str(ROOT / "skills/aura/scripts"))
import aura

sys.path.insert(0, str(ROOT / "skills/aura-directions/scripts"))
import compare as comparison
from records import Brand, read, require

FOLD = ROOT / "examples/foldline"
START = ROOT / "Start-here.html"
CSS_URL = r"""url\(\s*['"]?([^'")]+?)['"]?\s*\)"""


@cache
def parse(path):
    return BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")


def links():
    issues = []
    checked = 0
    external = set()

    def verify(source, url, external_ok=False):
        nonlocal checked
        parsed = urlsplit(url.strip())
        if parsed.scheme == "data":
            return
        if parsed.scheme in ("https", "http") and external_ok:
            external.add(url)
            return
        target = (
            (source.parent / unquote(parsed.path)).resolve() if parsed.path else source
        )
        fragment = unquote(parsed.fragment)
        if (
            parsed.scheme
            or parsed.netloc
            or not target.is_relative_to(ROOT)
            or not target.is_file()
        ):
            issues.append((source.relative_to(ROOT), url))
            return
        # Fail case mismatches even on case-insensitive development volumes.
        for part in target.relative_to(ROOT).parts:
            if part in ("..", "."):
                issues.append((source.relative_to(ROOT), url))
        cursor = target
        while cursor != ROOT:
            if cursor.name not in listed(cursor.parent):
                issues.append((source.relative_to(ROOT), url))
                break
            cursor = cursor.parent
        if (
            fragment
            and target.suffix == ".html"
            and not (
                (target == START and fragment in CATALOG)
                or parse(target).find(id=fragment)
            )
        ):
            issues.append((source.relative_to(ROOT), url))
        checked += 1

    @cache
    def listed(folder):
        return {p.name for p in folder.iterdir()}

    for folder in ["docs", "examples", "tools", "brand", "skills"]:
        for path in sorted((ROOT / folder).rglob("*.css")):
            for url in re.findall(CSS_URL, path.read_text(encoding="utf-8")):
                verify(path, url)
        for path in sorted((ROOT / folder).rglob("*.svg")):
            xml = ElementTree.parse(path)
            require(xml.getroot().tag.endswith("svg"), f"Invalid artwork {path}")
            ids = [node.get("id") for node in xml.iter() if node.get("id")]
            require(len(ids) == len(set(ids)), f"Duplicate SVG IDs in {path}")
            for element in xml.iter():
                for k, v in element.attrib.items():
                    if k.endswith("href"):
                        if v.startswith("#"):
                            require(
                                v[1:] in ids, f"Invalid reference in {path.name} {v}"
                            )
                        else:
                            verify(path, v)
    pages = [START]
    for folder in ("docs", "examples", "tools", "skills"):
        pages.extend(sorted((ROOT / folder).rglob("*.html")))
    for path in pages:
        page = parse(path)
        require(page.title and page.html.get("lang"), f"Check language/title in {path}")
        ids = Counter(n.get("id") for n in page.select("[id]"))
        require(all(i == 1 for i in ids.values()), f"Duplicate HTML IDs in {path}")
        require(
            not page.select("img:not([alt])"), f"Review image alternatives in {path}"
        )
        for tag in page.select("[src],[href],[poster],[srcset]"):
            for key in ("src", "href", "poster"):
                if tag.get(key) is not None:
                    verify(path, tag[key], tag.name == "a" and key == "href")
            for item in tag.get("srcset", "").split(","):
                if item.strip():
                    verify(path, item.strip().split()[0])
        for style in page.select("style,[style]"):
            for url in re.findall(CSS_URL, style.get("style", style.get_text())):
                verify(path, url)
    for row in CATALOG.values():
        verify(START, row["url"])
    require(
        not issues,
        "Broken or external asset links:\n" + "\n".join(f"{s}: {u}" for s, u in issues),
    )
    print(
        f"Verified {checked} local references in {len(pages)} pages and linked artwork. {len(external)} separate external destinations."
    )


def metadata():
    raw = (ROOT / "docs/catalog.js").read_text(encoding="utf-8")
    require(
        set(SKILLS) == set(CATALOG) and len(SKILLS) == raw.count('"id":') == 28,
        "Skill and gallery inventories diverge",
    )
    titles = set()
    for slug, path in SKILLS.items():
        data = path.read_text(encoding="utf-8")
        fm = yaml.safe_load(data.split("---", 2)[1])
        require(
            fm["name"] == slug
            and len(fm["description"]) > 40
            and len(fm["description"]) <= 1024,
            f"Check front matter in {slug}",
        )
        ui = yaml.safe_load(
            (path.parent / "agents/openai.yaml").read_text(encoding="utf-8")
        )["interface"]
        require(ui["display_name"] not in titles, f"Duplicate display for {slug}")
        titles.add(ui["display_name"])
        require(
            25 <= len(ui["short_description"]) <= 64
            and ("$" + slug + " ") in ui["default_prompt"],
            f"Check agent UI for {slug}",
        )
        row = CATALOG[slug]
        require(
            row["prompt"].startswith("$" + slug + " ")
            and all(
                row[k].strip()
                for k in (
                    "title",
                    "lesson",
                    "result",
                    "check",
                    "link",
                    "phase",
                    "summary",
                    "tags",
                )
            ),
            f"Missing studio content for {slug}",
        )
    for path in (ROOT / ".claude-plugin").glob("*.json"):
        require(read(path)["name"] == "aura", "Incorrect plugin name")
    example = Brand(read(ROOT / "skills/aura/assets/example.json"))
    example.verify_assets(ROOT / "skills/aura/assets")
    print(f"Verified {len(SKILLS)} skills, prompts, metadata and plugin names")


def png(path):
    with path.open("rb") as f:
        buf = f.read(24)
        require(buf[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG {path}")
        return struct.unpack(">II", buf[16:24])


def releases():
    brand = Brand(read(FOLD / "brand.json"))
    brand.verify_assets(FOLD)
    require(
        brand.audit(read(FOLD / "counter.json"), "counter")
        == read(FOLD / "studies/findings.json"),
        "Audit report out of date",
    )
    require(
        len(brand.approved("project")) == 14 and len(brand.approved("counter")) == 15,
        "Check decisions",
    )
    with TemporaryDirectory() as temp:
        for folder, mode, scope in [
            ("system", "approved", "project"),
            ("review", "review", "project"),
            ("handoff", "approved", "counter"),
        ]:
            target = Path(temp) / folder
            aura.build(brand, target, mode, scope)
            for file in target.iterdir():
                if folder == "handoff" and file.name not in (
                    "tokens.json",
                    "tokens.css",
                ):
                    continue
                require(
                    file.read_bytes() == (FOLD / folder / file.name).read_bytes(),
                    f"Stale {folder}/{file.name}",
                )
    handoff = FOLD / "handoff"
    require(
        aura.inventory(handoff) == read(FOLD / "delivery/files.json"),
        "Counter inventory differs",
    )
    with ZipFile(FOLD / "delivery/kit.zip") as archive:
        require(
            sorted(archive.namelist())
            == sorted(r["path"] for r in aura.inventory(handoff)["files"]),
            "Counter contents differ",
        )
        for name in archive.namelist():
            p = handoff / name
            require(p.read_bytes() == archive.read(name), f"Changed {name}")
            if name.startswith("art/"):
                require(
                    p.read_bytes() == (FOLD / name).read_bytes(),
                    f"Master mismatch {name}",
                )
    for subject in [FOLD, FOLD.parent / "nightjar"]:
        report = read(subject / "proof/proof.json")
        panels = report["panels"]
        require(not report["notices"], f"Open crop issues in {subject.name}")
        require(
            len(panels) == 6
            and len(parse(subject / report["source"]).select("[data-panel]")) == 6,
            "Missing panel",
        )
        for i, panel in enumerate(panels, 1):
            size = png(subject / f"proof/panel-{i:02}.png")
            require(list(size) == panel["pixelSize"], "Stale PNG dimensions")
            require(
                all(
                    abs(value - panel[key] * report["scale"]) < 0.1
                    for value, key in zip(size, ("width", "height"))
                ),
                f"Wrong panel size {size}",
            )
        require(
            abs(png(subject / "proof/board.png")[0] - report["width"] * report["scale"])
            <= 2,
            "Wrong board width",
        )
    night = ROOT / "examples/nightjar"
    require(
        comparison.build(night / "round.json")
        == (night / "review.html").read_text(encoding="utf-8"),
        "Stale direction review",
    )
    scene = ROOT / "examples/daymark"
    require(png(scene / "scene.png") == (2250, 1800), "Check tin scene size")
    for row in read(scene / "proof.json")["items"]:
        require(png(scene / row["flat"]) == (2000, 1000), "Check flat label")
    for f in (ROOT / "brand").glob("bricolage*"):
        require(
            f.read_bytes()
            == (ROOT / "skills/aura-mockups/assets/wrap" / f.name).read_bytes(),
            "Check packaged font and notice",
        )
        require(
            f.read_bytes()
            == (ROOT / "skills/aura-logo/assets/proof" / f.name).read_bytes(),
            "Check logo proof font and notice",
        )
    require(png(FOLD / "studies/mark-proof.png") == (1040, 870), "Incorrect logo proof")
    proof = read(FOLD / "studies/rehearsal/rehearsal.json")
    require(proof["flagged"] == 2 and len(proof["trials"]) == 5, "Check stress trials")
    for test, row in zip(
        read(FOLD / "studies/rehearsal.json"), proof["trials"], strict=True
    ):
        require(test == {k: row[k] for k in test}, "Stale copy test")
        require(
            png(FOLD / "studies/rehearsal" / row["image"]) == (1280, 720),
            "Check trial export",
        )
    pdf = PdfReader(BytesIO((ROOT / "output/pdf/Foldline.pdf").read_bytes()))
    pages = parse(FOLD / "manual.html").select("[data-panel]")
    require(len(pdf.pages) == len(pages) == 12, "Missing manual page")
    for n, (page, section) in enumerate(zip(pdf.pages, pages), 1):
        require(
            (page.mediabox.width, page.mediabox.height) == (960, 540),
            f"Check PDF dimensions on page {n}",
        )
        clean = lambda s: re.sub("[^a-z0-9]", "", s.lower())
        visible = clean(page.extract_text())
        require(len(visible) > 35, f"Check text on PDF page {n}")
        for title in section.select("h1,h2"):
            words = clean(title.get_text())
            if words:
                require(words in visible, f"Stale heading on page {n}: {words}")
    print(
        "Verified edition, proof counts, sizes, 12 PDF pages and the reopened handoff"
    )


if __name__ == "__main__":
    readers(True)
    metadata()
    links()
    releases()
