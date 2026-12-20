"""Exercise the product scene and both exports without writing to the examples."""

import hashlib
import json
import os
import struct
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
MOCKUPS = ROOT / "skills/aura-mockups"
EXAMPLE = ROOT / "examples/daymark"
WORDMARK = ROOT / "examples/foldline/art/foldline.svg"
sys.path.insert(0, str(MOCKUPS / "scripts"))
import wrap


class Wrap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        stage = TemporaryDirectory()
        self.addCleanup(stage.cleanup)
        self.dest = Path(stage.name) / "Delivery copy"

    def open(self, phone=False):
        ctx = self.browser.new_context(
            offline=True,
            service_workers="block",
            reduced_motion="reduce",
            accept_downloads=True,
            viewport=(
                {"width": 375, "height": 812}
                if phone
                else {"width": 1220, "height": 910}
            ),
        )
        self.addCleanup(ctx.close)
        p = ctx.new_page()
        p.set_default_timeout(25000)
        if os.environ.get("AURA_AXE"):
            p.add_init_script(path=Path(os.environ["AURA_AXE"]).resolve())
        self.errors = []
        p.on("pageerror", lambda e: self.errors.append(str(e)))
        p.on(
            "request",
            lambda req: (
                self.errors.append(req.url)
                if req.url.startswith(("http:", "https:"))
                else None
            ),
        )
        p.goto(wrap.APP.as_uri())
        self.ready(p)
        return p

    def ready(self, p):
        p.wait_for_selector("body[data-ready=true]")
        self.assertFalse(self.errors)

    def image(self, p, canvas):
        return p.eval_on_selector(canvas, "e=>e.toDataURL()")

    def test_label_drives_scene(self):
        p = self.open()
        p.click("#one")
        self.ready(p)
        # A simple four-band wrap lets us verify angular placement independent of the demo.
        p.select_option("#kind", "wrap")
        svg = b'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200"><path fill="red" d="M0 0h150v200H0z"/><path fill="lime" d="M150 0h100v200H150z"/><path fill="blue" d="M250 0h150v200H250z"/></svg>'
        p.locator("#file").set_input_files(
            {"name": "probe.svg", "mimeType": "image/svg+xml", "buffer": svg}
        )
        p.wait_for_selector("body[data-upload=ready]")
        p.check("#guides")
        expected = self.image(p, "#flat")
        for degrees, strongest in [(0, 1), (90, 2), (-90, 0)]:
            wrap.control(p, "#angle", degrees)
            self.ready(p)
            rgb = p.locator("#scene").evaluate(
                "e=>[...e.getContext('2d').getImageData(e.width/2,e.height/2,1,1).data].slice(0,3)"
            )
            self.assertEqual(rgb.index(max(rgb)), strongest)
            self.assertGreater(max(rgb) - min(rgb), 100)
            self.assertEqual(self.image(p, "#flat"), expected)
            ratio = p.locator("#guide").evaluate(
                "e=>parseFloat(e.style.backgroundPositionX)/e.getBoundingClientRect().width"
            )
            self.assertAlmostEqual(ratio, degrees / 360, 4)
        p.click("#back")
        self.assertEqual(p.input_value("#angle"), "180")
        p.click("#front")
        p.locator("#angle").press("ArrowRight")
        self.assertEqual(p.input_value("#angle"), "1")
        p.click("#restore")
        self.ready(p)
        self.assertNotEqual(self.image(p, "#flat"), expected)
        self.assertEqual(p.input_value("#angle"), "0")

    def test_marks_padding_and_recovery(self):
        p = self.open(phone=True)
        initial = self.image(p, "#flat")
        p.click("#tin-b")
        p.locator("#file").set_input_files(str(WORDMARK))
        p.wait_for_selector("body[data-upload=ready]")
        wrap.control(p, "#size", 125)
        wrap.control(p, "#paper", "#fff5df")
        self.ready(p)
        self.assertIn("foldline.svg", p.text_content("#label-name"))
        self.assertIn("125%", p.text_content("#percent"))
        p.select_option("#kind", "wrap")
        self.assertIn("aspect ratio", p.text_content("#art-status"))
        self.assertTrue(p.is_hidden("#scale-line"))
        before = self.image(p, "#flat")
        p.locator("#file").set_input_files(
            {
                "name": "not-an-image.png",
                "mimeType": "image/png",
                "buffer": b"not an image",
            }
        )
        p.wait_for_selector("body[data-upload=error]")
        self.assertEqual(before, self.image(p, "#flat"))
        p.click("#tin-a")
        self.assertEqual(self.image(p, "#flat"), initial)
        p.click("#tin-b")
        self.assertEqual(self.image(p, "#flat"), before)
        p.click('[data-ground="mist"]')
        self.ready(p)
        self.assertIn("mist", p.get_attribute("#scene", "aria-label"))
        p.locator("#angle").evaluate("el=>el.scrollIntoView({block:'center'})")
        self.assertGreater(
            p.locator("#scene").bounding_box()["y"]
            + p.locator("#scene").bounding_box()["height"],
            150,
        )
        self.assertLess(p.locator("#scene").bounding_box()["y"], 100)
        for w in [320, 390, 820, 1024, 1380]:
            p.set_viewport_size({"width": w, "height": 840})
            self.assertEqual(p.evaluate("document.documentElement.scrollWidth"), w)
        if os.environ.get("AURA_AXE"):
            violations = p.evaluate(
                """async()=>(await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>v.id)"""
            )
            self.assertEqual(violations, [])

    def test_reuse_matched_artwork(self):
        inputs = [EXAMPLE / "label-1.png", EXAMPLE / "label-2.png"]
        args = wrap.parser().parse_args(
            [
                "--art",
                str(inputs[0]),
                "--second",
                str(inputs[1]),
                "--kind",
                "wrap",
                "--ground",
                "apricot",
                "--second-angle",
                "180",
                "--out",
                str(self.dest),
            ]
        )
        self.dest.mkdir()
        wrap.render(self.browser, args, wrap.inputs(args), self.dest)
        proof = json.loads((self.dest / "proof.json").read_text())
        self.assertEqual(proof["items"][1]["angle"], 180)
        with self.browser.new_context(offline=True, service_workers="block") as ctx:
            page = ctx.new_page()
            for item, path in zip(proof["items"], inputs, strict=True):
                self.assertEqual(
                    item["sha256"], hashlib.sha256(path.read_bytes()).hexdigest()
                )

                # Different PNG encoders can represent the same pixels.
                def pixels(image):
                    page.goto(image.as_uri())
                    return page.evaluate(
                        """async()=>{const img=document.images[0];await img.decode();const c=document.createElement('canvas');c.width=img.width=img.naturalWidth;c.height=img.height=img.naturalHeight;c.getContext('2d').drawImage(img,0,0);return c.toDataURL()}"""
                    )

                self.assertEqual(pixels(self.dest / item["flat"]), pixels(path))
        self.assertEqual(
            struct.unpack(">II", (self.dest / "scene.png").read_bytes()[16:24]),
            (2250, 1800),
        )
        with self.assertRaises(ValueError):
            wrap.run(args)

    def test_bad_input(self):
        options = ["--art", str(WORDMARK), "--out", str(self.dest)]
        for invalid in [
            ["--size", "150"],
            ["--paper", "red"],
            ["--angle", "600"],
            ["--kind", "wrap", "--size", "50"],
            ["--second-angle", "45"],
        ]:
            with self.assertRaises(ValueError):
                wrap.inputs(wrap.parser().parse_args(options + invalid))
            self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()
