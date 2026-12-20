"""Test both supported route counts and the no-selection boundary."""

import json
import os
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "examples/nightjar"
sys.path.insert(0, str(ROOT / "skills/aura-directions/scripts"))
import compare


class DirectionReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = sync_playwright().start()
        cls.browser = cls.driver.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)
        self.data = json.loads((CASE / "round.json").read_text(encoding="utf-8"))
        self.source = self.out / "brief.json"
        self.pagepath = self.out / "review.html"

    def show(self, path, width=1230):
        ctx = self.browser.new_context(
            viewport={"width": width, "height": 882},
            offline=True,
            reduced_motion="reduce",
            service_workers="block",
        )
        self.addCleanup(ctx.close)
        ctx.add_init_script(
            "Object.defineProperty(navigator,'clipboard',{value:{async writeText(v){window.response=v}}})"
        )
        p = ctx.new_page()
        self.errors = []
        p.on("pageerror", lambda error: self.errors.append(str(error)))
        p.on(
            "request",
            lambda req: (
                self.errors.append(req.url)
                if req.url.startswith(("http:", "https:"))
                else None
            ),
        )
        p.set_default_timeout(6000)
        p.goto(path.as_uri())
        self.assertFalse(self.errors)
        return p

    def compact(self):
        self.data["directions"] = self.data["directions"][:2]
        self.data.pop("secondary")
        self.data.pop("recommendation")
        for row in self.data["directions"]:
            row.pop("secondary")
            f = Path(row["primary"]["file"])
            (self.out / f).parent.mkdir(exist_ok=True)
            (self.out / f).write_bytes((CASE / f).read_bytes())

    def save(self):
        self.source.write_text(json.dumps(self.data), encoding="utf-8")

    def test_proof_matches_input(self):
        self.assertTrue(
            compare.build(CASE / "round.json")
            == (CASE / "review.html").read_text(encoding="utf-8")
        )

    def test_decision(self):
        p = self.show(CASE / "review.html")
        self.assertFalse(p.is_visible("#reading"))
        self.assertNotIn("The call", p.inner_text("main"))
        self.assertFalse(p.text_content("#caution"))
        self.assertEqual(p.locator(".proof:visible").count(), 6)
        p.fill("#note-02", "Keep the bold arcs.")
        p.click("#turn")
        self.assertEqual(p.locator("article").first.get_attribute("data-code"), "02")
        self.assertEqual(
            p.locator("article").first.locator("textarea").input_value(),
            "Keep the bold arcs.",
        )
        p.locator("#why").press("Enter")
        self.assertTrue(p.is_visible("#reading"))
        self.assertEqual(p.input_value("#choice"), "")
        self.assertIn("not chosen", p.text_content("#reply"))
        p.select_option("#view", "secondary")
        self.assertEqual(p.locator(".proof:visible").count(), 3)
        self.assertEqual(p.locator(".primary:visible").count(), 0)
        anchor = p.locator(".secondary").first
        anchor.press("Enter")
        self.assertIn("02", p.text_content("#detail"))
        p.click("#fit")
        self.assertTrue(p.is_visible("#large.native"))
        p.keyboard.press("Escape")
        expect(anchor).to_be_focused()
        p.select_option("#choice", "02")
        p.select_option("#scope", "all")
        self.assertIn("The call", p.text_content("#reply"))
        self.assertIn("illustrated brand book", p.text_content("#reply"))
        p.fill("#changes", "Keep the route open <for review>.")
        p.select_option("#choice", "again")
        self.assertFalse(p.is_visible("#scope"))
        result = p.text_content("#reply")
        self.assertNotIn("illustrated brand book", result)
        self.assertNotIn("I choose", result)
        self.assertIn("02 — Keep the bold arcs.", result)
        self.assertIn("unselected", result)
        self.assertIn("<for review>", result)
        p.click("#copy")
        self.assertEqual(p.evaluate("window.response"), result)
        self.assertFalse(self.errors)

    def test_two_options_embedded(self):
        self.compact()
        self.data["brand"] = "Field & Sun <a>"
        self.save()
        compare.write(self.source, self.pagepath)
        with self.assertRaises(FileExistsError):
            compare.write(self.source, self.pagepath)
        # Move just the review. Its original source paths must not be needed.
        moved = self.out / "alone"
        moved.mkdir()
        path = self.pagepath.rename(moved / "read me.html")
        self.assertNotIn(str(self.out), path.read_text())
        p = self.show(path, 390)
        self.assertEqual(p.input_value("#view"), "distance")
        self.assertEqual(p.text_content("#brand"), self.data["brand"])
        self.assertEqual(p.locator(".proof:visible").count(), 2)
        self.assertEqual(p.locator("#view option").count(), 2)
        self.assertTrue(
            p.evaluate(
                "[...document.querySelectorAll('.proof img')].every(i=>i.complete&&i.naturalWidth===864)"
            )
        )
        first, second = [e.bounding_box() for e in p.locator(".proof").all()]
        self.assertEqual(first["y"], second["y"])
        self.assertGreater(second["x"], first["x"] + first["width"])
        p.click("#why")
        self.assertFalse(p.is_visible("#reading"))
        self.assertFalse(p.text_content("#caution"))

    def test_invalid_comparison(self):
        self.compact()
        two = self.data["directions"]
        for bad in [two[:1], two * 2, [two[0], two[0]]]:
            self.data["directions"] = bad
            self.save()
            with self.assertRaises(ValueError):
                compare.write(self.source, self.pagepath)
        self.data["directions"] = two
        self.data["recommendation"] = {"number": 3, "why": "Not present"}
        self.save()
        with self.assertRaises(ValueError):
            compare.write(self.source, self.pagepath)
        self.data.pop("recommendation")
        two[0]["primary"]["file"] = str(CASE / "proof/panel-01.png")
        self.save()
        with self.assertRaises(ValueError):
            compare.write(self.source, self.pagepath)
        self.assertFalse(self.pagepath.exists())

    def test_mobile_controls(self):
        p = self.show(CASE / "review.html", 320)
        for width in [320, 375, 680, 817, 980]:
            p.set_viewport_size({"width": width, "height": 850})
            for view in ["distance", "primary", "all", "secondary"]:
                p.select_option("#view", view)
                self.assertEqual(
                    p.evaluate("document.documentElement.scrollWidth"),
                    width,
                    (width, view),
                )
                if view == "distance":
                    for kind in ("primary", "secondary"):
                        boxes = [
                            item.bounding_box() for item in p.locator("." + kind).all()
                        ]
                        self.assertEqual(len({b["y"] for b in boxes}), 1)
                        self.assertLessEqual(
                            abs(boxes[0]["width"] - boxes[1]["width"]), 1
                        )
        if os.environ.get("AURA_AXE"):
            p.add_script_tag(path=Path(os.environ["AURA_AXE"]).resolve())
            p.click("#why")
            p.select_option("#choice", "03")
            for state in ["selection", "viewer"]:
                if state == "viewer":
                    p.locator(".secondary").first.click()
                issues = p.evaluate(
                    """async()=>(await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])"""
                )
                self.assertFalse(issues, (issues, state))


if __name__ == "__main__":
    unittest.main()
