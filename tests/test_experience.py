"""Interact with the extracted site's normal, empty and fallback states in isolation."""

import os
import struct
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
START = "Start-here.html"
EX = "examples/foldline/"
STUDY = EX + "studies/"
SAMPLE = STUDY + "specimen.html"
BIRDS = "examples/nightjar/directions.html"
AXE = os.environ.get("AURA_AXE")


class Experience(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = sync_playwright().start()
        cls.browser = cls.driver.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()

    def setUp(self):
        self.ctx = self.browser.new_context(
            viewport={"width": 1220, "height": 900},
            offline=True,
            accept_downloads=False,
            service_workers="block",
            reduced_motion="reduce",
        )
        self.addCleanup(self.ctx.close)
        self.ctx.add_init_script("""Object.defineProperty(navigator,'clipboard',{configurable:true,value:{async writeText(t){window.lastCopy=t}}})
        document.execCommand=()=>false""")
        self.page = p = self.ctx.new_page()
        self.errors = []
        p.on("pageerror", lambda error: self.errors.append(str(error)))
        p.on(
            "request",
            lambda request: (
                self.errors.append(request.url)
                if request.url.startswith(("http:", "https:"))
                else None
            ),
        )
        p.set_default_timeout(5500)

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def open(self, name=START):
        path, sep, frag = name.partition("#")
        self.page.goto((ROOT / path).as_uri() + sep + frag)
        self.page.evaluate("async()=>await document.fonts.ready")
        self.assertFalse(
            self.page.evaluate(
                "()=>[...document.images].some(i=>i.complete&&!i.naturalWidth&&i.loading!=='lazy')"
            ),
            name,
        )
        return self.page

    def route(self, name):
        self.page.locator(f'.routes [value="{name}"]+span').click()

    def test_prompts(self):
        p = self.open()
        for route in ["new", "assets", "site"]:
            self.route(route)
            p.fill("#subject", "Field & Soil <lab>")
            p.fill("#details", "Use the wordmark café-01.")
            for task in ["combined", "board", "guide", "book", "all", "study"]:
                with self.subTest(route=route, task=task):
                    p.select_option("#outcome", task)
                    result = p.inner_text("#compose-text")
                    self.assertIn("Field & Soil <lab>", result)
                    self.assertIn("café-01", result)
                    self.assertTrue(result.startswith("$aura "))
                    self.assertFalse(p.locator("#compose-text lab").count())
                    if task == "study":
                        self.assertNotIn("two or three", result)
                    elif route in ["new", "assets"]:
                        self.assertIn("two or three", result)
                        self.assertIn("pause for my choice", result.lower())
                    else:
                        self.assertIn("faithful", result)
                        self.assertIn("Cite", result)
                    if task == "all":
                        self.assertIn("book", result)
                        self.assertIn("guidelines", result)
                        self.assertIn("six-panel", result)
                    p.click('[data-copy="compose-text"]')
                    self.assertEqual(
                        p.evaluate("window.lastCopy"), p.text_content("#compose-text")
                    )
        self.assertTrue(p.locator(".ready .copy-message").inner_text())

    def test_board_image_sizes(self):
        p = self.open()
        sizes = p.locator("#image-sizes")
        prompt = p.locator("#compose-text")
        self.assertIn("1600 × 2000", prompt.inner_text())
        p.locator(".sizes .pair").click()
        self.assertIn("1200 × 1350", prompt.inner_text())
        self.route("site")
        p.locator(".sizes .four").click()
        self.assertIn("four numbered 1600 × 900", prompt.inner_text())
        for outcome in ["study", "book", "guide"]:
            p.select_option("#outcome", outcome)
            self.assertTrue(sizes.is_hidden())
            self.assertNotIn("1600 × 900", prompt.inner_text())
        p.select_option("#outcome", "all")
        self.assertTrue(sizes.is_visible())
        self.assertIn("four numbered", prompt.inner_text())
        self.route("new")
        self.assertIn("1200 × 1350", prompt.inner_text())
        p.locator(".sizes .wide").click()
        self.assertIn("three columns and two rows", prompt.inner_text())
        p.check("input[name=sizing][value=master]")
        self.assertNotIn("1600 ×", prompt.inner_text())
        self.assertIn("master layout only", prompt.inner_text())
        p.click("#reset")
        self.assertIn("1600 × 2000", prompt.inner_text())

    def test_link_roles(self):
        p = self.open()
        self.route("site")
        btn = p.locator('[data-copy="compose-text"]')
        for url in [
            "https://me:example@example.org",
            "data:text/plain,hello",
            "public site",
            "example.org/?access_token=redacted",
            "file:///abc",
        ]:
            p.fill("#url", url)
            self.assertTrue(btn.is_disabled(), url)
            self.assertNotIn(url, p.text_content("#compose-text"))
        p.fill("#url", "example.org/news?page=2#feature")
        p.fill("#subject", "Loam")
        self.assertTrue(btn.is_enabled())
        for choice in ["inspire", "format", "subject"]:
            p.select_option("#use", choice)
            text = p.inner_text("#compose-text")
            self.assertIn("https://example.org/news?page=2#feature", text)
            self.assertIn("Loam", text)
            if choice == "subject":
                self.assertIn("faithful study", text)
                self.assertNotIn("comparable proofs", text)
            else:
                self.assertIn(
                    "presentation reference"
                    if choice == "format"
                    else "as inspiration",
                    text,
                )
                self.assertIn("Keep its identity", text)
                self.assertIn("comparable proofs", text)

    def test_restore_all_drafts(self):
        p = self.open()
        p.fill("#subject", "My museum")
        self.route("assets")
        p.fill("#subject", "A seaside bakery")
        self.route("site")
        p.fill("#url", "example.org/bread")
        p.select_option("#use", "format")
        p.select_option("#outcome", "study")
        for demo in ["site", "new", "assets"]:
            p.click(f'[data-brief="{demo}"]')
            self.assertNotIn("My museum", p.text_content("#compose-text"))
        p.click("#reset")
        self.assertEqual(p.input_value("#url"), "example.org/bread")
        self.assertEqual(p.input_value("#use"), "format")
        self.assertEqual(p.input_value("#outcome"), "study")
        for route, name in [("assets", "A seaside bakery"), ("new", "My museum")]:
            self.route(route)
            self.assertEqual(p.input_value("#subject"), name)
        p.click("#reset")
        self.assertFalse(p.input_value("#subject"))

    def test_library(self):
        p = self.open(START + "#aura-assets")
        self.assertIn("$aura-assets", p.text_content("#phase"))
        self.assertEqual(28, p.locator("#choices a").count())
        seen = set()
        for _ in range(28):
            slug = p.locator("#choices [aria-current]").get_attribute("data-skill")
            self.assertEqual(p.url.rsplit("#", 1)[1], slug)
            self.assertTrue(p.text_content("#try-text").startswith("$" + slug + " "))
            self.assertEqual(
                p.get_attribute("#instructions", "href"), "docs/read/" + slug + ".html"
            )
            seen.add(slug)
            p.click("#next")
        self.assertEqual(len(seen), 28)
        p.click("#prev")
        self.assertNotIn("$aura-assets", p.text_content("#phase"))
        p.go_back()
        expect(p.locator("#phase")).to_contain_text("$aura-assets")
        p.fill("#find", "NotARealSkill")
        self.assertTrue(p.is_visible("#no-match"))
        self.assertFalse(p.is_visible("#detail"))
        p.click("#clear")
        self.assertEqual(p.locator("#choices a").count(), 28)
        p.locator("#categories button", has_text="Review").click()
        self.assertEqual(p.locator("#choices a").count(), 2)
        p.fill("#find", "critique")
        self.assertEqual(p.get_attribute("#choices a", "data-skill"), "aura-critique")
        self.assertTrue(p.is_disabled("#next"))
        p.locator("#choices a").press("Enter")
        self.assertEqual(p.evaluate("document.activeElement.id"), "picked")
        p.click('[data-copy="try-text"]')
        self.assertEqual(p.evaluate("window.lastCopy"), p.text_content("#try-text"))
        p.evaluate("delete navigator.clipboard")
        p.evaluate("Object.defineProperty(navigator,'clipboard',{value:null})")
        p.click('[data-copy="try-text"]')
        self.assertEqual(
            p.evaluate("window.getSelection().toString()"), p.text_content("#try-text")
        )

    def test_identity_studies(self):
        p = self.open()
        for color, file in [("pink", "afterglow"), ("green", "canopy"), ("blue", "swatches")]:
            p.click(".tone." + color)
            p.locator("#swatches").evaluate("e=>e.decode()")
            self.assertEqual(p.get_attribute("#swatches", "src"), f"brand/{file}.svg")
            self.assertEqual(
                p.evaluate("document.querySelector('#swatches').naturalWidth"), 1320
            )
            self.assertEqual(p.locator(".tone[aria-pressed=true]").count(), 1)
        p = self.open(BIRDS)
        self.assertEqual(p.locator("[data-panel]").count(), 6)
        for expanded in [False, True]:
            p.locator("button").press("Space")
            self.assertEqual(p.is_visible(".note"), expanded)
            self.assertEqual(
                p.get_attribute("button", "aria-expanded"), str(expanded).lower()
            )
            self.assertEqual(p.locator("[data-panel]:visible").count(), 6)

    def test_ink_layers(self):
        p = self.open(EX + "shop.html")
        for i, description, visible in [
            (0, "pine-green", [1, 0]),
            (1, "coral petals", [0, 1]),
            (2, "darker center", [1, 1]),
        ]:
            p.locator(f'[data-ink="{i}"]').press("Enter")
            self.assertEqual(p.get_attribute("[aria-pressed=true]", "data-ink"), str(i))
            self.assertIn(description, p.get_attribute("figure", "aria-label"))
            self.assertEqual(
                visible,
                p.eval_on_selector_all(
                    ".proof img",
                    "imgs=>imgs.map(i=>Number(getComputedStyle(i).opacity))",
                ),
            )

    def test_color_and_family(self):
        p = self.open(SAMPLE)
        values = {
            ("Pine", "Oat"): 10.93,
            ("Oat", "Coral"): 2.89,
            ("Pine", "Coral"): 3.79,
        }
        for fg in ["Pine", "Coral", "Oat"]:
            for bg in ["Pine", "Coral", "Oat"]:
                p.select_option("#ink", fg)
                p.select_option("#stock", bg)
                result = p.text_content("#contrast-result")
                number = float(result.split()[0])
                self.assertEqual(number, values.get((fg, bg), values.get((bg, fg), 1)))
                self.assertEqual(number >= 4.5, "Meets" in result)
                self.assertEqual((fg, bg) == ("Pine", "Oat"), "Matches" in result)
        p.click("#fix")
        self.assertIn("Matches", p.text_content("#contrast-result"))
        for name in ["Fraunces", "Georgia", "Fraunces"]:
            self.assertIn(
                name,
                p.locator("#example .display").evaluate(
                    "e=>getComputedStyle(e).fontFamily"
                ),
            )
            p.click("#substitute")
        rows = p.eval_on_selector_all(
            ".iconwall>div",
            'nodes=>nodes.map(e=>[...e.querySelectorAll("img")].map(i=>i.getBoundingClientRect().width))',
        )
        self.assertEqual(rows, [[16, 20, 24, 40]] * 6)

    def test_motion(self):
        p = self.open(SAMPLE)
        self.assertTrue(p.is_disabled("#play"))
        p.locator("#time").press("Home")
        self.assertEqual(p.text_content("#phase"), "Pine only")
        p.locator("#time").press("End")
        self.assertEqual(p.text_content("#phase"), "Both inks")
        p.emulate_media(reduced_motion="no-preference")
        expect(p.locator("#play")).to_be_enabled()
        p.click("#play")
        p.wait_for_function("document.getElementById('time').valueAsNumber>50")
        p.click("#play")
        self.assertEqual(p.text_content("#play"), "Resume")
        v = p.input_value("#time")
        self.assertTrue(0 < int(v) < 1600)
        p.click("#play")
        expect(p.locator("#play")).to_have_text("Replay")
        p.click("#play")
        p.click("#rest")
        self.assertEqual(p.input_value("#time"), "1600")
        p.emulate_media(reduced_motion="reduce")
        expect(p.locator("#play")).to_be_disabled()
        self.assertEqual(p.text_content("#phase"), "Both inks")

    def test_delivery_open_alone(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        dest = Path(temp.name)
        src = ROOT / EX / "delivery"
        with ZipFile(src / "kit.zip") as archive:
            archive.extractall(dest)
        p = self.open(str(dest / "index.html"))
        self.assertEqual(p.text_content(".slip strong"), "018")
        self.assertEqual(p.locator("[download]").count(), 7)
        for href in p.eval_on_selector_all(
            "[download]", 'links=>links.map(a=>a.getAttribute("href"))'
        ):
            self.assertTrue((dest / href).is_file())
        css = (dest / "tokens.css").read_text(encoding="utf-8")
        self.assertIn("--counter-badge", css)
        self.assertNotIn("campaign-blue", css)
        self.assertEqual(
            p.locator(".slip strong").evaluate("e=>getComputedStyle(e).color"),
            "rgb(12, 63, 50)",
        )

    def test_formats(self):
        p = self.open(STUDY + "campaign.html")
        p.click("#guide")
        self.assertEqual(p.get_attribute("#guide", "aria-pressed"), "true")
        p.evaluate("document.documentElement.setAttribute('data-aura-export','')")
        p.set_viewport_size({"width": 1600, "height": 1180})
        for i, (name, w, h, limits) in enumerate(
            [
                ("feed", 1080, 1350, (0, 0.125)),
                ("story", 1080, 1920, (0, 0.25)),
                ("link", 1600, 900, (0.05, 0)),
            ]
        ):
            with self.subTest(name=name):
                loc = p.locator("[data-panel]").nth(i)
                bounds = loc.bounding_box()
                self.assertEqual((bounds["width"], bounds["height"]), (w, h))
                self.assertNotEqual(
                    loc.locator(".crop").evaluate("e=>getComputedStyle(e).boxShadow"),
                    "none",
                )
                self.assertEqual(loc.locator(".where").text_content(), "Studio 4")
                self.assertIn("10:30", loc.locator(".when").text_content())
                self.assertEqual(
                    loc.get_attribute("aria-label"),
                    p.locator("details p").nth(i).text_content(),
                )
                path = ROOT / STUDY / "social" / (name + ".png")
                self.assertEqual(struct.unpack(">II", path.read_bytes()[16:24]), (w, h))
                dx, dy = limits
                boxes = []
                for selector in [".display", ".when", ".where"]:
                    rect = loc.locator(selector).bounding_box()
                    x, y = rect["x"] - bounds["x"], rect["y"] - bounds["y"]
                    self.assertGreaterEqual(x, dx * w - 5)
                    self.assertGreaterEqual(y, dy * w - 1)
                    self.assertLessEqual(x + rect["width"], w - dx * w + 1)
                    self.assertLessEqual(y + rect["height"], h - dy * w + 1)
                    for x1, y1, x2, y2 in boxes:
                        self.assertTrue(
                            x >= x2
                            or x + rect["width"] <= x1
                            or y >= y2
                            or y + rect["height"] <= y1
                        )
                    boxes.append([x, y, x + rect["width"], y + rect["height"]])

    def test_reader_tables(self):
        for path in sorted((ROOT / "docs/read").glob("*.html")):
            if 'class="reader-table"' not in path.read_text(encoding="utf-8"):
                continue
            p = self.open(path.relative_to(ROOT).as_posix())
            for width in [320, 390, 690, 691, 980, 1280]:
                p.set_viewport_size({"width": width, "height": 830})
                result = p.evaluate("""()=>[...document.querySelectorAll('table')].every(t=>{
                     const keys=[...t.querySelectorAll('th')].map(th=>th.textContent.trim());
                     if (t.getBoundingClientRect().width>t.parentElement.clientWidth+1) return false;
                     return [...t.querySelectorAll('tbody tr')].every(row=>
                        [...row.cells].every((td,i)=>{
                         const label=td.querySelector('.col-label');
                         return label?.textContent.trim()===keys[i] && Boolean(label.getClientRects().length)===(innerWidth<=690)
                         && td.getBoundingClientRect().right<=t.getBoundingClientRect().right+1;
                        }))
                })""")
                self.assertTrue(result, (path.stem, width))
                self.assertLessEqual(
                    p.evaluate("document.documentElement.scrollWidth-innerWidth"), 1
                )

    def test_reflow(self):
        p = self.page
        for file in [
            START,
            START + "#aura-competitive",
            BIRDS,
            EX + "shop.html",
            EX + "handoff/index.html",
            SAMPLE,
            STUDY + "press.html",
            STUDY + "campaign.html",
            STUDY + "decisions.html",
            "docs/read/setup.html",
            "docs/read/guide.html",
            "docs/read/tools.html",
            "docs/read/aura-board.html",
            "docs/read/research.html",
            "docs/read/website.html",
            "docs/read/board-studio.html",
            "docs/read/overtone.html",
        ]:
            self.open(file)
            for spaced, widths in [
                (False, [320, 390, 768, 900, 1024, 1360]),
                (True, [320, 821]),
            ]:
                if spaced:
                    p.add_style_tag(
                        content="*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important} p{margin-bottom:2em!important}"
                    )
                for width in widths:
                    with self.subTest(file=file, width=width, spacing=spaced):
                        p.set_viewport_size({"width": width, "height": 844})
                        delta = p.evaluate(
                            "document.documentElement.scrollWidth-innerWidth"
                        )
                        self.assertLessEqual(delta, 1)
                        self.assertFalse(
                            p.evaluate(
                                "[...document.querySelectorAll('button')].some(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth>0)"
                            )
                        )

    @unittest.skipUnless(AXE, "AURA_AXE can point to a local axe.min.js")
    def test_accessibility_sample(self):
        for file in [
            START,
            EX + "shop.html",
            EX + "handoff/index.html",
            EX + "board.html",
            EX + "manual.html",
            EX + "system/reference.html",
            BIRDS,
            SAMPLE,
            STUDY + "press.html",
            STUDY + "campaign.html",
            STUDY + "decisions.html",
            "docs/read/setup.html",
            "docs/read/research.html",
            "docs/read/website.html",
            "docs/read/guide.html",
            "docs/read/tools.html",
            "docs/read/aura-board.html",
        ]:
            p = self.open(file)
            p.add_script_tag(path=Path(AXE).resolve())
            for width in (320, 1210):
                with self.subTest(file=file, width=width):
                    p.set_viewport_size({"width": width, "height": 930})
                    findings = p.evaluate("""async()=>{
                        const result=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})
                        return result.violations.flatMap(v=>v.nodes.map(n=>[v.id,n.target.join(' ')]))
                    }""")
                    if file == EX + "manual.html":
                        # The rejected slip is an explicit color-contrast lesson.
                        for rule, selector in findings:
                            self.assertEqual(rule, "color-contrast")
                            target = p.locator(selector)
                            self.assertEqual(target.text_content(), "018")
                            self.assertTrue(
                                target.evaluate(
                                    "e=>!!e.closest('.slips article:first-child')"
                                )
                            )
                    else:
                        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
