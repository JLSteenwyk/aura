"""Check a built site without contacting a service or touching a browser profile."""

import argparse
import json
import re
import threading
from functools import lru_cache
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

from bs4 import BeautifulSoup
from build import BASE, CASES, CATALOG, TOOLS
from playwright.sync_api import expect, sync_playwright


@lru_cache(maxsize=160)
def document(path):
    return BeautifulSoup(path.read_text(encoding="utf8"), "html.parser")


def check(root):
    files = {f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file()}
    errors = []
    links = 0

    def verify(src, ref):
        nonlocal links
        target = urljoin(BASE + src, ref)
        if not target.startswith(BASE):
            return
        parts = urlsplit(target[len(BASE) :])
        path = unquote(parts.path)
        if not path or path.endswith("/"):
            path += "index.html"
        links += 1
        if path not in files:
            errors.append((src, ref, "file"))
        elif parts.fragment and path.endswith(".html"):
            anchor = unquote(parts.fragment)
            if path == "Start-here.html" and anchor in CATALOG:
                return
            if path.endswith("/studio/index.html") and anchor == "overtone":
                return
            if not document(root / path).find(id=anchor):
                errors.append((src, ref, "id"))

    for f in sorted(files):
        if f.endswith(".css"):
            for ref in re.findall(r'url\([\'"]?([^\'")]+)', (root / f).read_text()):
                verify(f, ref)
        if not f.endswith(".html"):
            continue
        doc = document(root / f)
        ids = [e["id"] for e in doc.select("[id]")]
        if len(ids) != len(set(ids)):
            errors.append((f, "duplicate", "id"))
        assert not doc.select("img:not([alt])"), f
        for node in doc.select("[href],[src]"):
            verify(f, node.get("href", node.get("src")))
    for link in re.findall(r"\]\(([^)]+)\)", (root / "llms.txt").read_text()):
        verify("llms.txt", link)
    for link in re.findall(r"\]\(([^)]+)\)", (root / "README.md").read_text()):
        if link.startswith(BASE):
            verify("README.md", link)
    sitemap = ElementTree.parse(root / "sitemap.xml")
    urls = [n.text for n in sitemap.findall(".//{*}loc")]
    assert {BASE + "skills/" + k + "/" for k in CATALOG}.issubset(urls)
    assert len(set(urls)) == len(urls)
    titles = set()
    descriptions = set()
    for url in urls:
        assert url.startswith(BASE)
        path = url[len(BASE) :]
        doc = document(root / (path + "index.html" if url.endswith("/") else path))
        assert doc.select_one('link[rel="canonical"]')["href"] == url, url
        assert doc.title.text not in titles and len(doc.title.text) < 100, url
        titles.add(doc.title.text)
        description = doc.select_one('meta[name="description"]')["content"]
        assert description not in descriptions and 35 <= len(description) <= 205, (
            url,
            description,
        )
        descriptions.add(description)
        verify(path, doc.select_one('meta[property="og:image"]')["content"])
        if doc.select_one("#main"):
            schema = json.loads(
                doc.select_one('script[type="application/ld+json"]').string
            )
            assert schema["@graph"][1]["url"] == url
            assert len(doc.select("h1")) == 1
    assert not errors, (len(errors), errors[:15])
    print(
        f"{len(urls)} unique titles, descriptions and canonical URLs. Checked {links} internal references.",
        flush=True,
    )


def browsers(root, engines):
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kw):
            super().__init__(*args, directory=str(root), **kw)

        def log_message(self, *args):
            pass

        def do_GET(self):
            if not self.path.startswith("/aura/"):
                return self.send_error(404)
            self.path = self.path[len("/aura") :]
            return super().do_GET()

    with (
        ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server,
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}/aura/"
        for engine in engines:
            browser = getattr(pw, engine).launch(headless=True)
            issues = []
            with browser.new_context(
                viewport={"width": 1280, "height": 800},
                service_workers="block",
                reduced_motion="reduce",
            ) as ctx:

                def route(r, issues=issues):
                    if r.request.url.startswith(base):
                        return r.continue_()
                    issues.append(r.request.url[:100])
                    r.abort()

                ctx.route("**/*", route)
                p = ctx.new_page()
                p.set_default_timeout(9000)
                p.on("pageerror", lambda e, issues=issues: issues.append(str(e)[:150]))
                p.on(
                    "response",
                    lambda r, issues=issues: (
                        issues.append(r.url[:150]) if r.status >= 400 else None
                    ),
                )
                for path in [
                    "",
                    "skills/",
                    *["work/" + c["id"] + "/" for c in CASES],
                    *["skills/" + k + "/" for k in CATALOG],
                ]:
                    p.goto(base + path)
                    p.evaluate("async()=>await document.fonts.ready")
                    for w in (320, 390, 768, 1050, 1430):
                        p.set_viewport_size({"width": w, "height": 812})
                        if p.evaluate(
                            "document.documentElement.scrollWidth>innerWidth+1"
                        ):
                            issues.append((path, w, "overflow"))
                p.goto(base)
                mark = p.locator("#swatches")
                expect(mark).to_have_attribute("src", "brand/swatches.svg")
                for name in ("canopy", "afterglow", "swatches"):
                    button = p.locator(f"button.{name}")
                    button.click()
                    expect(button).to_have_attribute("aria-pressed", "true")
                    expect(mark).to_have_attribute("src", f"brand/{name}.svg")
                    mark.evaluate("img => img.decode()")
                p.set_viewport_size({"width": 375, "height": 812})
                p.click("#menu")
                p.locator("#nav a").nth(1).click()
                expect(p.locator(".catalog a:visible")).to_have_count(28)
                p.fill("#search", "xyznone")
                p.click("#nothing button")
                p.click('button:text-is("Deliver")')
                expect(p.locator(".catalog a:visible")).to_have_count(5)
                p.fill("#search", "aura-board")
                p.reload()
                expect(p.locator(".catalog a:visible")).to_have_count(1)
                p.click(".catalog a:visible")
                for tab, prefix in [
                    ("Claude Code", "/aura-board"),
                    ("OpenCode", "Use the aura-board skill."),
                    ("Codex", "$aura-board"),
                ]:
                    p.click('.assistants button:text-is("' + tab + '")')
                    assert p.locator("#try").text_content().startswith(prefix)
                # Exercise copy without changing the user's clipboard.
                p.evaluate(
                    "Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>window.copied=text}})"
                )
                p.click(".prompt .copy")
                assert p.evaluate("window.copied") == p.locator("#try").text_content()
                p.set_viewport_size({"width": 1240, "height": 850})
                for i, selector in enumerate(
                    ["#art", "#compose-text", "#cards canvas", "#scene"]
                ):
                    p.goto(base + TOOLS[i][3])
                    p.wait_for_selector(selector)
                    if i == 0:
                        p.evaluate("async()=>await window.auraReady")
            browser.close()
            assert not issues, issues[:12]
            print(
                engine,
                "passed all 34 responsive pages, filters, prompts, navigation and tool checks.",
                flush=True,
            )
        server.shutdown()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument(
        "--browser", action="append", choices=["chromium", "webkit", "firefox"]
    )
    args = ap.parse_args()
    check(args.root)
    if args.browser:
        browsers(args.root, args.browser)
