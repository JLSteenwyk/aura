"""Offline/loopback browser tests in fresh Chromium contexts."""

import argparse
import functools
import hashlib
import json
import struct
import sys
import tempfile
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from types import SimpleNamespace

from playwright.sync_api import sync_playwright

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/aura/scripts"
sys.path.insert(0, str(SCRIPTS))
import evidence
import studio

from output import new_folder


def png_size(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not png")
    return struct.unpack(">II", data[16:24])


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Studio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp = Path(d.name)
        self.out = self.tmp / "export"
        self.source = self.tmp / "board.html"
        self.draft = """<!doctype html><meta charset="utf-8"><style>
        *{margin:0;box-sizing:border-box}
        main{display:grid;grid-template-columns:1fr 1fr}
        section{position:relative;width:400px;height:225px;padding:40px;overflow:hidden}
        @media print{main{display:block}section{break-after:page}}
        @page{size:400px 225px;margin:0}</style>
        <main data-board><section data-panel="first">Hello</section><section data-panel>World</section></main>"""

    def run_render(self, book=False, draft=None):
        self.source.write_text(draft or self.draft)
        with new_folder(self.out) as folder:
            studio.render(
                self.browser,
                SimpleNamespace(source=self.source, width=800, scale=2, book=book),
                folder,
            )

    def test_dimensions(self):
        self.run_render()
        self.assertEqual(png_size(self.out / "board.png"), (1600, 450))
        self.assertEqual(png_size(self.out / "panel-02.png"), (800, 450))

    def test_marked_lettering_and_master_checksums(self):
        self.run_render(
            draft=self.draft.replace(
                "Hello",
                '<b data-read="headline" style="color:white;background:#aaa;font-size:20px">Hello</b>'
                '<span data-read style="display:block;transform:scale(.8);font-size:20px">Smaller</span>',
            )
        )
        report = json.loads((self.out / "proof.json").read_text())
        panel = report["panels"][0]
        for key, filename in [(panel, "panel-01.png"), (report["master"], "board.png")]:
            data = (self.out / filename).read_bytes()
            self.assertEqual(key["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(key["bytes"], len(data))
            self.assertEqual(key["pixelSize"], list(png_size(self.out / filename)))
        headline, transformed = panel["readings"]
        self.assertEqual(headline["at360"], 9)
        self.assertAlmostEqual(headline["contrast"], 2.323, places=2)
        self.assertEqual(len(headline["issues"]), 2)
        self.assertIsNone(transformed["at360"])
        self.assertIsNone(transformed["contrast"])
        self.assertNotIn("readings", report["panels"][1])

    def test_declared_labels_at_more_than_one_size(self):
        self.render_sizes(
            "<!doctype html><style>*{margin:0}main{width:100vw;height:100vh}</style>"
            '<main data-frame="specimen"><b data-read="label" data-zone="Stamp" '
            'style="font-size:25px;background:linear-gradient(#fff,#000)">Issue one</b></main>',
            [(800, 700), (1600, 900)],
        )
        report = json.loads((self.out / "proof.json").read_text())
        large, small = [f["frames"][0]["readings"][0] for f in report["sizes"].values()]
        self.assertEqual(
            (large["label"], large["at360"], large["contrast"]), ("Stamp", 11.25, None)
        )
        self.assertFalse(large["issues"])
        self.assertTrue(small["issues"])

    def test_reject_stretched_master(self):
        photo = '<img width="180" height="60" alt="Square" src="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2290%22 height=%2290%22/%3E">'
        with self.assertRaisesRegex(ValueError, "stretches image"):
            self.run_render(draft=self.draft.replace("Hello", photo))
        self.assertFalse(self.out.exists())

    def render_sizes(self, html, sizes, limit=None):
        self.source.write_text(html, encoding="utf-8")
        args = SimpleNamespace(
            source=self.source, size=sizes, max_bytes=limit, book=False
        )
        with new_folder(self.out) as folder:
            studio.export_sizes(self.browser, args, folder)

    def test_exact_frames(self):
        css = (SCRIPTS.parents[1] / "aura-board/assets/grid.css").read_text()
        cards = "".join(
            f'<section data-panel="{i}">Panel {i}</section>' for i in range(6)
        )
        html = (
            f"<!doctype html><style>{css}</style>"
            f'<main data-frame="board" data-board aria-label="Six panels">{cards}</main>'
            '<section data-frame="flat" data-alt="Close-up" '
            'style="width:100vw;height:100vh;background:#123456">Original</section>'
        )
        self.assertEqual(studio.size_pair("1200 × 1350"), (1200, 1350))
        with self.assertRaises(argparse.ArgumentTypeError):
            studio.size_pair("4:5")
        sizes = [(1600, 2000), (1200, 1350), (1600, 900), (875, 619)]
        self.render_sizes(html, sizes + sizes[:1])
        proof = json.loads((self.out / "proof.json").read_text())
        self.assertEqual(len(proof["sizes"]), len(sizes))
        for width, height in sizes:
            key = f"{width}x{height}"
            frames = proof["sizes"][key]["frames"]
            self.assertEqual([f["alt"] for f in frames], ["Six panels", "Close-up"])
            for frame, name in zip(frames, ["01-board.png", "02-flat.png"]):
                image = self.out / key / name
                self.assertEqual(png_size(image), (width, height))
                self.assertEqual(frame["pixelSize"], [width, height])
                self.assertEqual(frame["file"], f"{key}/{name}")
                self.assertEqual(frame["bytes"], image.stat().st_size)
        self.assertEqual(self.source.read_text(), html)
        with self.assertRaisesRegex(ValueError, "exists"):
            self.render_sizes(html, sizes)
        self.assertEqual(json.loads((self.out / "proof.json").read_text()), proof)

    def test_frame_failures_do_not_publish_partial_sets(self):
        base = """<!doctype html><style>body{margin:0}section{width:100vw;height:100vh}
        @media(orientation:landscape){.portrait{height:75vh}}</style>"""
        for content, message, limit in [
            (
                '<section class="portrait" data-frame="logo">A</section>',
                "Recompose",
                None,
            ),
            ('<section data-frame="../name">A</section>', "data-frame name", None),
            ('<section data-frame="one">A</section>', "limit is 1", 1),
            (
                (
                    '<section data-frame="bad"><img width="180" height="60" alt="Square" '
                    'src="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 '
                    'width=%2290%22 height=%2290%22/%3E"></section>'
                ),
                "stretches image",
                None,
            ),
            (
                (
                    '<section data-frame="one">A</section><section style="margin-top:-20px" '
                    'data-frame="two">B</section>'
                ),
                "overlaps frame",
                None,
            ),
        ]:
            with (
                self.subTest(message=message),
                self.assertRaisesRegex(ValueError, message),
            ):
                self.render_sizes(base + content, [(320, 400), (640, 360)], limit)
            self.assertFalse(self.out.exists())

    def test_board_grid(self):
        main = SCRIPTS.parents[1] / "aura-board/assets/grid.css"
        css = main.read_text(encoding="utf-8")
        html = (
            '<!doctype html><meta charset="utf-8"><style>'
            + css
            + "</style><main data-board>"
            + "".join(
                f'<section data-panel="Lane {i}" style="background:#{i * 25:02x}8844"></section>'
                for i in range(1, 7)
            )
            + "</main>"
        )
        self.source.write_text(html)
        with new_folder(self.out) as folder:
            studio.render(
                self.browser,
                SimpleNamespace(source=self.source, width=1440, scale=2, book=False),
                folder,
            )
        proof = json.loads((self.out / "proof.json").read_text())
        self.assertFalse(proof["notices"])
        self.assertEqual(png_size(self.out / "board.png"), (2880, 2482))
        for i in range(1, 7):
            self.assertEqual(png_size(self.out / f"panel-{i:02d}.png"), (1376, 774))
        with self.browser.new_context(
            offline=True, viewport={"width": 375, "height": 812}
        ) as context:
            page = context.new_page()
            page.goto(self.source.as_uri())
            boxes = [e.bounding_box() for e in page.locator("[data-panel]").all()]
            self.assertEqual(len({r["x"] for r in boxes}), 1)
            self.assertEqual(len({r["y"] for r in boxes}), 6)

    def test_pixel_edges(self):
        self.run_render(draft=self.draft.replace("height:225px", "height:224.25px"))
        proof = json.loads((self.out / "proof.json").read_text())
        self.assertEqual(len(proof["notices"]), 2)
        for row in proof["panels"]:
            self.assertEqual(
                tuple(row["pixelSize"]),
                png_size(self.out / f"panel-{row['index']:02d}.png"),
            )

    def test_book(self):
        self.run_render(True)
        proof = json.loads((self.out / "proof.json").read_text())
        self.assertEqual(len(proof["pages"]), 2)
        for page in proof["pages"]:
            self.assertAlmostEqual(page["points"][0], 400 * 0.75, delta=0.5)
            self.assertAlmostEqual(page["points"][1], 225 * 0.75, delta=0.5)
        self.assertEqual([p["characters"] for p in proof["pages"]], [5, 5])

    def test_book_media(self):
        with self.assertRaisesRegex(ValueError, "page|panel"):
            self.run_render(True, self.draft.replace("400px 225px", "200px 200px"))

    def test_reject_problems(self):
        tests = [
            ('<span style="position:absolute;left:405px">Bad</span>', "outside panel"),
            (
                '<div style="height:8px;overflow:hidden">Invisible</div>',
                "clipped inside",
            ),
            ('<img src="missing.svg">', "unavailable|missing"),
            ('<img src="https://example.invalid/no.jpg">', "unavailable|invalid"),
            ('<img src="data:,broken">', "broken|unavailable"),
            ('<script>throw new Error("broken source")</script>', "broken source"),
            (
                '<div data-zone="large" style="position:absolute">One</div><div data-zone="small">Two</div>',
                "overlapping zones",
            ),
            ("<div data-panel>Nested</div>", "nested"),
        ]
        for html, match in tests:
            with self.subTest(test=match):
                with self.assertRaisesRegex(ValueError, match):
                    self.run_render(draft=self.draft.replace("Hello", html))
                self.assertFalse(self.out.exists())

    def test_long_board(self):
        content = "<section data-panel>One</section>" * 14
        self.run_render(draft=self.draft.replace("</main>", content + "</main>"))
        self.assertEqual(png_size(self.out / "board.png"), (1600, 3600))

    def test_export_layout(self):
        css = "html[data-aura-export] section{height:200px}"
        self.run_render(draft=self.draft.replace("</style>", css + "</style>"))
        self.assertEqual(png_size(self.out / "panel-01.png"), (800, 400))

    def test_rehearse(self):
        self.source.write_text(
            self.draft.replace(
                "Hello",
                '<h2 id="title"><em>Short</em></h2><p id="note" style="position:absolute;top:76px">Label</p>',
            )
        )
        original = self.source.read_bytes()
        trials = self.tmp / "trials.json"
        plan = {
            "label": "Test a line",
            "target": "#title",
            "maxLines": 1,
            "avoid": ["#note"],
        }
        proposals = [
            "An exceptionally long name crossing the baseline of this first slide",
            "Fits",
        ]
        trials.write_text(json.dumps([dict(plan, replacement=x) for x in proposals]))
        with new_folder(self.out) as folder:
            status = studio.render(
                self.browser,
                SimpleNamespace(
                    source=self.source, trials=trials, width=800, scale=1, book=False
                ),
                folder,
            )
        self.assertEqual(status, 1)
        proof = json.loads((self.out / "rehearsal.json").read_text())
        self.assertEqual(proof["flagged"], 1)
        a, b = proof["trials"]
        self.assertIn("line budget exceeded", a["after"]["issues"])
        self.assertEqual(a["before"], b["before"])
        self.assertFalse(b["after"]["issues"])
        self.assertEqual(self.source.read_bytes(), original)
        self.assertEqual(png_size(self.out / b["image"]), (400, 225))

    def test_observe(self):
        (self.tmp / "art.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200"><path fill="red" d="M0 0h300v200H0z"/></svg>'
        )
        self.source.write_text("""<!doctype html><meta name="viewport" content="width=device-width">
        <style>
        body{margin:0;background:white}
        h1{font:36px "Definitely Missing",sans-serif;position:relative}
        @media(max-width:500px){h1{font-size:18px}}
        img{position:absolute;pointer-events:none;left:0;top:0}
        </style><img alt=""><h1>Hello</h1>
        <h3>The sound <span>of</span> space</h3>
        <h3>The sound <span style="font-family:serif;font-style:italic">of</span> time</h3>
        <aside role="dialog" aria-label="Cookies"><button>Manage preferences</button></aside>
        <a href="guide.html">Brand guidelines</a>
        <p lang="en">Good morning</p><p lang="fr">Bonjour</p>
        <p style="background-color:rgba(45,54,18,.4)">Translucent</p>
        <section style="background-color:white"><p>&lt;em&gt;Sample&lt;/em&gt;</p></section>
        <script>setTimeout(()=>document.images[0].src='art.svg?size=300#red',600)</script>""")
        with ThreadingHTTPServer(
            ("127.0.0.1", 0), functools.partial(Handler, directory=self.tmp)
        ) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/board.html"
                with new_folder(self.out) as folder:
                    studio.observe(self.browser, SimpleNamespace(url=url), folder)
            finally:
                server.shutdown()
                thread.join()
        proof = json.loads((self.out / "observations.json").read_text())
        for label, width, size in [("desktop", 1440, 36), ("phone", 390, 18)]:
            view = proof["views"][label]
            self.assertEqual(view["notices"], [])
            self.assertTrue(view["stable"])
            self.assertIn("guide.html", view["links"][0]["href"])
            self.assertEqual(png_size(self.out / (label + ".png"))[0], width)
            sample = next(t for t in view["samples"] if t["tag"] == "h1")
            self.assertTrue(sample["possibleMediaOverlap"])
            self.assertTrue(sample["complexSurface"])
            self.assertIn("Definitely Missing", sample["styles"]["fontFamily"])
            self.assertNotEqual(
                sample["glyphFonts"][0]["familyName"], "Definitely Missing"
            )
            self.assertEqual(sample["styles"]["fontSize"], str(size) + "px")
            rows = {r.get("example"): r for r in view["samples"]}
            self.assertIn("translucent color", rows["Translucent"]["review"])
            self.assertEqual(rows["Bonjour"]["language"], "fr")
            self.assertEqual(rows["Good morning"]["language"], "en")
            self.assertEqual(view["artwork"][0]["naturalPixels"], [300, 200])
            self.assertEqual(
                view["artwork"][0]["sourceHint"], url.replace("board.html", "art.svg")
            )
            overlays = [row for row in view["samples"] if row.get("overlay")]
            self.assertEqual([r["example"] for r in overlays], ["Manage preferences"])
            self.assertFalse(evidence.matches(overlays[0], "action"))
            self.assertTrue(evidence.matches(overlays[0], "overlay"))
            accents = [row for row in view["samples"] if "accentOf" in row]
            self.assertEqual(
                [(r["example"], r["accentOf"]) for r in accents],
                [("of", "The sound of time")],
            )
            self.assertTrue(accents[0]["glyphFonts"])
            self.assertEqual(accents[0]["styles"]["fontStyle"], "italic")
        self.assertTrue((self.out / "evidence.html").is_file())
        dest = self.tmp / "comparison.html"
        evidence.report([self.out, self.out], dest)
        with self.assertRaises(ValueError):
            evidence.report([self.out], dest)
        with self.browser.new_context(offline=True, service_workers="block") as ctx:
            page = ctx.new_page()
            page.goto(dest.as_uri())
            self.assertEqual(page.locator("main .compare").count(), 2)
            self.assertEqual(page.locator("main .compare .pick:visible").count(), 4)
            page.locator(".compare a.pick:visible").first.click()
            page.wait_for_selector(".locator:visible")
            self.assertEqual(page.locator(".locator:visible").count(), 1)
            page.locator(".sample:target details summary").click()
            self.assertIn(
                "Definitely Missing", page.locator(".sample:target").inner_text()
            )
            self.assertEqual(page.locator("em").count(), 0)
            self.assertIn("<em>Sample</em>", page.text_content("main"))
            page.select_option("#role", "accent")
            self.assertEqual(page.locator("main .compare .pick:visible").count(), 4)
            self.assertNotIn("size=300", page.text_content("main"))
            page.select_option("#role", "p")
            self.assertEqual(page.locator(".compare .pick:visible").count(), 4)
            page.select_option("#role", "h2")
            self.assertEqual(page.locator(".compare .absent:visible").count(), 4)
            page.set_viewport_size({"width": 320, "height": 740})
            self.assertEqual(page.evaluate("document.documentElement.scrollWidth"), 320)
            page.locator("#v1phone-s0 [data-box]").click()
            self.assertEqual(
                page.evaluate("document.activeElement.className"), "return"
            )


if __name__ == "__main__":
    unittest.main()
