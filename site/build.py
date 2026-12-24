"""Build the project site in a new directory using only reviewed release files."""

from __future__ import annotations

import argparse
import json
import shutil
import struct
import subprocess
import sys
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup
from content import CASES, FAQ, ICONS, MEDIA, PROOF, STARTERS, STUDIO, TOOLS, WRAP
from jinja2 import Environment, FileSystemLoader, StrictUndefined

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "tools"))
from build_readers import CATALOG
from bundle import listed_files

BASE = "https://jlsteenwyk.com/aura/"
REPO = "https://github.com/JLSteenwyk/aura"
VERSION = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["version"]
RELEASE = REPO + "/releases/download/v" + VERSION
PREVIEW = BASE + "brand/aura-preview.png?v=" + VERSION
TITLE = "Aura · Brand identity skills for Claude Code, Codex and OpenCode"
DESC = "Design a brand with 28 open-source agent skills. Study a website, compare visual directions and make editable brand boards, guidelines, books and mockups."
PERSON = {
    "@type": "Person",
    "name": "Jacob L. Steenwyk",
    "url": "https://jlsteenwyk.com/",
}
SITE = {
    "@type": "WebSite",
    "@id": BASE + "#site",
    "name": "Aura",
    "url": BASE,
    "author": PERSON,
}
NAMES = dict(
    zip(
        CATALOG,
        [
            "Brand identity planning",
            "Brand discovery interview",
            "Brand guidelines from a website",
            "Competitive brand analysis",
            "Brand positioning",
            "Brand moodboards",
            "Visual directions",
            "Rebranding",
            "Logo design and testing",
            "Brand color palettes",
            "Brand typography",
            "Brand voice and tone",
            "Image art direction",
            "Brand patterns",
            "Icon design",
            "Motion identity",
            "Product mockups",
            "Branded web design",
            "Social media design",
            "Branded presentations",
            "Publication design",
            "Brand boards",
            "Brand guidelines",
            "Brand books",
            "Design tokens",
            "Brand asset kits",
            "Brand audits",
            "Design critique",
        ],
        strict=True,
    )
)


def write(out, name, text):
    p = out / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.rstrip() + "\n", encoding="utf-8")


def copy_kit(out):
    for name in listed_files(ROOT):
        if not (
            name.startswith(("brand/", "examples/", "docs/", "skills/", "output/"))
            or name
            in {
                "README.md",
                "RESEARCH.md",
                "INSTALL.md",
                "Start-here.html",
                "CREDITS.md",
                "LICENSE",
                "CITATION.cff",
                "tests/README.md",
                "tools/render_identity.py",
                "tools/foldline_art.py",
                "tools/press_figure.py",
                "tests/test_board.py",
                "tests/test_install.py",
                "tests/test_studio.py",
                "tools/contents.txt",
            }
        ):
            continue
        dest = out / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    write(out, ".nojekyll", "")
    write(
        out,
        "assets/site.css",
        "\n".join((HERE / k).read_text() for k in ["site.css", "pages.css"]),
    )
    shutil.copyfile(HERE / "site.js", out / "assets/site.js")
    media = {}
    for key, record in MEDIA.items():
        path, alt = record.split("|")
        original = "examples/" + path
        src = out / original
        w, h = struct.unpack(">II", src.read_bytes()[16:24])
        media[key] = {"width": w, "height": h, "original": original, "alt": alt}
        limit = 1780 if key in ["board", "walks", "posters"] else 1120
        subprocess.run(
            [
                "cwebp",
                "-quiet",
                "-q",
                "89",
                "-resize",
                str(min(w, limit)),
                "0",
                str(src),
                "-o",
                str(out / f"assets/{key}.webp"),
            ],
            check=True,
        )
    return media


def method(slug):
    doc = BeautifulSoup((ROOT / f"docs/read/{slug}.html").read_text(), "html.parser")
    article = doc.find("article")
    article.h1.decompose()
    article.select_one(".closing").decompose()
    for table in article.select(".reader-table"):
        table["tabindex"] = "0"
        table["role"] = "region"
        table["aria-label"] = table.table.get("aria-label") or "Scrollable table"
    for a in article.select("a[href]"):
        href = a["href"]
        if href.startswith(("#", "https:", "http:", "../../")):
            continue
        page = urlsplit(href)
        if (
            page.path.endswith(".html")
            and page.path[:-5] in CATALOG
            and not page.fragment
        ):
            a["href"] = "../" + page.path[:-5] + "/"
        else:
            a["href"] = "../../docs/read/" + href
    return {
        "article": article.decode_contents(),
        "toc": doc.select_one(".page-toc").decode_contents(),
    }


def index(out, urls):
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    tree = ET.Element("urlset", xmlns=ns)
    for url in sorted(urls):
        ET.SubElement(ET.SubElement(tree, "url"), "loc").text = url
    ET.indent(tree)
    ET.ElementTree(tree).write(
        out / "sitemap.xml", encoding="utf-8", xml_declaration=True
    )
    lines = [
        "# Aura",
        "",
        "> " + DESC,
        "",
        f"By Jacob L. Steenwyk. MIT license for original materials. Release {VERSION}. Third-party fonts retain their own licenses.",
        "",
        f"- [Install Aura]({BASE}#install) with `npx skills@latest add JLSteenwyk/aura`.",
        f"- [Source and license]({REPO})",
        f"- [Offline kit and skills]({REPO}/releases/latest)",
        f"- [Design research]({BASE}docs/read/research.html)",
        f"- [Credits]({BASE}docs/read/credits.html)",
        "",
        "## Browser tools",
        "",
    ]
    lines.extend(f"- [{name}]({BASE}{href}) — {desc}" for _, name, desc, href in TOOLS)
    lines += ["", "## Worked examples", ""]
    lines.extend(
        f"- [{c['name']}]({BASE}work/{c['id']}/) — {c['short']}" for c in CASES
    )
    lines += [
        f"- [Tacit Labs]({BASE}docs/read/website.html) — Independent study of typography on two public pages.",
        "",
        "## Skills",
        "",
    ]
    lines.extend(
        f"- [{key}]({BASE}skills/{key}/) — {item['summary']}"
        for key, item in CATALOG.items()
    )
    write(out, "llms.txt", "\n".join(lines))


def legacy(out, urls):
    """Keep offline destinations valid. Point duplicate readers at their primary skill."""
    featured = {
        STUDIO: (
            "Aura Board Studio · Editable brand board maker",
            "Edit a brand board, compare three poster and ticket designs and export PNGs in your browser.",
        ),
        WRAP: (
            "Aura Label Studio · Packaging mockup tool",
            "Wrap a label around a tea tin, adjust the angle and inspect the seam in a browser.",
        ),
        PROOF: (
            "Aura · Small logo test",
            "Compare two logo variants at 16 pixels and inspect how a mark holds up when reduced.",
        ),
        "docs/read/website.html": (
            "Tacit Labs typography study · Aura",
            "An independent analysis of homepage and editorial typefaces at desktop and phone widths, with observations and limits.",
        ),
        "docs/read/research.html": (
            "Brand identity design research · Aura",
            "Sources and practical tests behind Aura’s brand discovery, visual direction, typography and handoff skills.",
        ),
        "docs/read/install.html": (
            "Install Aura · Codex, Claude Code and OpenCode",
            "Install 28 brand design skills or select specific skills for your assistant. Includes offline setup and upgrade instructions.",
        ),
        "docs/read/guide.html": (
            "Sample brand guidelines · Foldline by Aura",
            "A practical guide to using the Foldline logo, inks and type system on print and digital applications.",
        ),
        "docs/read/board-studio.html": (
            "Aura Board Studio · Project format and commands",
            "Save an editable brand board, create a comparison and export layouts and panels with the Aura command line.",
        ),
        "docs/read/credits.html": (
            "Aura · Credits and licenses",
            "Artists, typeface licenses, illustrative projects, source data and production notes for Aura.",
        ),
    }
    for name, (title, desc) in featured.items():
        path = out / name
        html = path.read_text()
        start = html.index("<title>")
        end = html.index("</title>") + 8
        url = BASE + name.removesuffix("index.html")
        urls.add(url)
        tags = f'<title>{escape(title)}</title><link rel="canonical" href="{url}"><meta name="description" content="{escape(desc)}"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:image" content="{PREVIEW}"><meta property="og:url" content="{url}">'
        schema = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "@id": url + "#page",
            "name": title,
            "description": desc,
            "url": url,
            "author": PERSON,
            "isPartOf": {"@id": BASE + "#site"},
            "inLanguage": "en",
        }
        data = json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")
        tags += f'<script type="application/ld+json">{data}</script>'
        html = html[:start] + tags + html[end:]
        if name == STUDIO:
            html = html.replace(
                "<strong>Aura</strong>",
                '<strong><a href="../../../../" title="Aura home" style="color:inherit;text-decoration:none">Aura</a></strong>',
            )
        if name in (WRAP, PROOF):
            html = html.replace(
                '<div class="stamp">',
                '<a class="stamp" href="../../../../" title="Aura home" style="color:inherit;text-decoration:none">',
            ).replace("</svg>Aura</div>", "</svg>Aura</a>")
        write(out, name, html)
    # Keep legacy links usable by people opening a shared guide at a heading.
    for key in CATALOG:
        path = "docs/read/" + key + ".html"
        write(
            out,
            path,
            (out / path)
            .read_text()
            .replace(
                "</head>", f'<link rel="canonical" href="{BASE}skills/{key}/"></head>'
            ),
        )
    for path in (out / "docs/read").glob("*.html"):
        html = path.read_text()
        html = html.replace(
            'href="../../Start-here.html" class="stamp"', 'href="../../" class="stamp"'
        )
        html = html.replace("../../Start-here.html#work", "../../#work").replace(
            "../../Start-here.html#skills", "../../skills/"
        )
        write(out, path.relative_to(out), html)
    path = out / "Start-here.html"
    html = path.read_text().replace(
        'href="#top"><img src="brand/mark.svg"', 'href="./"><img src="brand/mark.svg"'
    )
    write(
        out,
        path.name,
        html.replace("<span>Identity studio</span>", "<span>Aura home</span>"),
    )


def add_analytics(out):
    """Tag the published HTML only. The three local editors prohibit network access."""
    loader = """<script>
if (location.hostname === 'jlsteenwyk.com') {
  const tag = document.createElement('script');
  tag.src = 'https://jlsteenwyk.com/assets/js/analytics.js';
  document.head.appendChild(tag);
}
</script>"""
    for path in out.rglob("*.html"):
        if path.relative_to(out).as_posix() in {STUDIO, WRAP, PROOF}:
            continue
        html = path.read_text(encoding="utf-8")
        # Some standalone examples use an implicit head.
        if "</title>" not in html or "assets/js/analytics.js" in html:
            raise ValueError(f"Unexpected page markup in {path}")
        path.write_text(html.replace("</title>", "</title>\n" + loader, 1), encoding="utf-8")


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    env = Environment(
        loader=FileSystemLoader(HERE), autoescape=True, undefined=StrictUndefined
    )
    env.globals.update(
        media=copy_kit(out),
        cases=CASES,
        repo=REPO,
        base=BASE,
        release=RELEASE,
        version=VERSION,
        preview=PREVIEW,
        skills=list(CATALOG.values()),
        studio=STUDIO,
        tools=TOOLS,
        icons=ICONS,
        starters=STARTERS,
        faq=FAQ,
    )
    urls = set()
    legacy(out, urls)

    def page(template, path, title, description, crumbs=(), **kw):
        url = BASE + path
        root = "../" * path.count("/") or "./"
        urls.add(url)
        typ = {
            "skills": "CollectionPage",
            "work": "Article",
            "skill": "TechArticle",
        }.get(template, "WebPage")
        item = {
            "@type": typ,
            "@id": url + "#page",
            "name": title,
            "headline": title,
            "author": PERSON,
            "url": url,
            "description": description,
            "isPartOf": {"@id": BASE + "#site"},
            "image": PREVIEW,
            "inLanguage": "en",
        }
        graph = [SITE, item]
        if crumbs:
            levels = [("Aura", ""), *crumbs]
            graph.append(
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {
                            "@type": "ListItem",
                            "name": name,
                            "position": i,
                            "item": BASE + dest,
                        }
                        for i, (name, dest) in enumerate(levels, 1)
                    ],
                }
            )
        if not path:
            graph.append(
                {
                    "@type": "SoftwareSourceCode",
                    "name": "Aura",
                    "@id": BASE + "#software",
                    "description": DESC,
                    "url": BASE,
                    "author": PERSON,
                    "codeRepository": REPO,
                    "version": VERSION,
                    "license": "https://opensource.org/license/mit",
                    "programmingLanguage": ["Python", "JavaScript"],
                }
            )
            item["mainEntity"] = {"@id": BASE + "#software"}
        if template == "skills":
            item["mainEntity"] = {
                "@type": "ItemList",
                "numberOfItems": len(CATALOG),
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": i,
                        "name": s["title"],
                        "url": BASE + "skills/" + key + "/",
                    }
                    for i, (key, s) in enumerate(CATALOG.items(), 1)
                ],
            }
        schema = {"@context": "https://schema.org", "@graph": graph}
        html = env.get_template(template + ".html").render(
            root=root,
            home=root if path else "",
            url=url,
            title=title,
            description=description,
            schema=schema,
            **kw,
        )
        write(out, path + "index.html", html)

    page("home", "", TITLE, DESC)
    page(
        "skills",
        "skills/",
        "28 brand design skills for AI assistants · Aura",
        "Search 28 skills for discovery, logos, typography, mockups, brand guidelines and audits. Each includes a worked example and a prompt.",
        [("Skills", "skills/")],
    )
    for key, s in CATALOG.items():
        path = "skills/" + key + "/"
        group = [k for k in CATALOG if CATALOG[k]["phase"] == s["phase"] and k != key]
        related = list(
            dict.fromkeys(
                group
                + [k for k in ["aura", "aura-board", "aura-guidelines"] if k != key]
            )
        )[:3]
        visual = {
            "aura-board": "posters",
            "aura-mockups": "tins",
            "aura-directions": "walks",
            "aura": "board",
            "aura-palette": "inks",
            "aura-type": "type",
            "aura-book": "fold",
            "aura-guidelines": "fold",
            "aura-imagery": "flower",
            "aura-motion": "inks",
            "aura-web": "screen",
            "aura-social": "flower",
            "aura-patterns": "fold",
            "aura-logo": "signature",
            "aura-tokens": "inks",
            "aura-assets": "signature",
            "aura-audit": "fold",
        }.get(key)
        case = {"posters": 3, "walks": 2, "tins": 1}.get(visual, 0)
        page(
            "skill",
            path,
            NAMES[key] + " · " + key + " skill | Aura",
            s["summary"],
            [("Skills", "skills/"), (s["title"], path)],
            s=s,
            heading=NAMES[key],
            sample=CASES[case] if visual else None,
            visual=visual,
            related=[CATALOG[k] for k in related],
            **method(key),
        )
    for i, c in enumerate(CASES):
        path = "work/" + c["id"] + "/"
        page(
            "work",
            path,
            c["name"] + " · " + c["short"] + " | Aura",
            c["intro"],
            [(c["name"], path)],
            c=c,
            nxt=CASES[(i + 1) % len(CASES)],
        )
    index(out, urls)
    add_analytics(out)
    print("Built", len(urls), "sitemap URLs in", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "dist/pages")
    build(ap.parse_args().out)
