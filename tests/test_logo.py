"""Read the pixels behind a mark decision and verify local replacement and export."""

import base64
import json
import os
import struct
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "skills/aura-logo"
ART = ROOT / "examples/foldline/art"
sys.path.insert(0, str(DIR / "scripts"))
import logo_proof


class Marks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = sync_playwright().start()
        cls.browser = cls.driver.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name) / "output file.png"

    def ready(self, p):
        p.wait_for_selector("body[data-ready=true]")
        self.assertFalse(self.errors)
        return p.get_attribute("body", "data-result")

    def page(self):
        ctx = self.browser.new_context(
            viewport={"width": 1220, "height": 880},
            offline=True,
            service_workers="block",
            reduced_motion="reduce",
        )
        self.addCleanup(ctx.close)
        p = ctx.new_page()
        self.errors = []
        p.set_default_timeout(6000)
        p.on("pageerror", lambda e: self.errors.append(str(e)))
        p.on(
            "request",
            lambda r: (
                self.errors.append(r.url)
                if r.url.startswith(("http:", "https:"))
                else None
            ),
        )
        if os.environ.get("AURA_AXE"):
            p.add_init_script(path=Path(os.environ["AURA_AXE"]).resolve())
        p.goto(logo_proof.APP.as_uri())
        self.assertEqual(self.ready(p), "ok")
        return p

    def test_embedded_masters_and_crease(self):
        raw = (DIR / "assets/proof/demo.js").read_text(encoding="utf-8")
        for name, value in json.loads(
            raw.split("const sampleArt = ", 1)[1].strip().rstrip(";")
        ).items():
            self.assertEqual(
                (ART / (name + ".svg")).read_bytes(),
                base64.b64decode(value.split(",", 1)[1]),
            )
        p = self.page()
        alpha = p.evaluate(
            """()=>[...document.querySelectorAll(".actual")].map(c=>c.getContext('2d').getImageData(5,4,1,1).data[3])"""
        )
        self.assertGreater(alpha[0], 0)
        self.assertEqual(alpha[1], 0)
        for n in [12, 16, 17, 31, 48, 64]:
            p.eval_on_selector(
                "#size", "(el,n)=>{el.value=n;el.dispatchEvent(new Event('input'))}", n
            )
            self.assertEqual(p.locator(".actual").first.bounding_box()["width"], n)
            self.assertTrue(
                p.evaluate("""()=>[...document.querySelectorAll(".card")].every(c=>{
                const a=c.querySelector(".actual"),z=c.querySelector(".zoom"),k=z.width/a.width;
                const pix=(cv)=>cv.getContext("2d").getImageData(0,0,cv.width,cv.height).data;
                const A=pix(a),Z=pix(z);
                if (!Number.isInteger(k)||k<=1) return false;
                for(let y=0;y<z.height;y++) for(let x=0;x<z.width;x++) {
                  if(Z[4*(y*z.width+x)+3]!==A[4*(Math.floor(y/k)*a.width+Math.floor(x/k))+3]) return false;
                }
                return true;
            })""")
            )

    def test_import_and_recovery(self):
        p = self.page()
        p.click("#name")
        self.assertEqual(self.ready(p), "ok")
        p.set_input_files("#file-A", str(ART / "foldline-reverse.svg"))
        self.assertEqual(self.ready(p), "ok")
        self.assertEqual(p.locator(".filled:visible").count(), 1)
        self.assertNotIn("Small F", p.inner_text("main"))
        p.click('[data-paper="#241e32"]')
        self.assertEqual(p.input_value("#color"), "#241e32")
        p.locator("#size").press("ArrowRight")
        self.assertEqual(p.input_value("#size"), "17")
        p.set_input_files(
            "#file-B", {"name": "bad.png", "mimeType": "image/png", "buffer": b"?"}
        )
        self.assertEqual(self.ready(p), "error")
        self.assertIn("foldline-reverse.svg", p.inner_text("main"))
        p.set_input_files("#file-B", str(ART / "mark-reverse.svg"))
        self.assertEqual(self.ready(p), "ok")
        self.assertEqual(p.locator(".filled:visible").count(), 2)
        p.locator("#slot-B .clear").press("Enter")
        p.locator("#slot-A .clear").press("Enter")
        self.assertTrue(p.is_disabled("#save"))
        p.click("#demo")
        self.assertEqual(self.ready(p), "ok")
        self.assertEqual(p.input_value("#size"), "16")

    def test_single_and_pair(self):
        for n, paths in enumerate(
            [
                [ART / "foldline-reverse.svg"],
                [ART / "mark.svg", ART / "mark-small.svg"],
            ],
            1,
        ):
            dst = self.dest.with_name(f"{n}.png")
            logo_proof.capture(
                self.browser,
                paths,
                63 if n == 1 else 16,
                "#0c3f32" if n == 1 else "#fff5df",
                dst,
            )
            body = dst.read_bytes()
            self.assertEqual(struct.unpack(">II", body[16:24]), (1040, 158 + 356 * n))
            with self.assertRaises(ValueError):
                logo_proof.capture(self.browser, paths, 16, "#0c3f32", dst)
            self.assertEqual(dst.read_bytes(), body)
        with self.assertRaises(ValueError):
            logo_proof.capture(
                self.browser, [ART / "mark.svg"], 8, "#fff5df", self.dest
            )
        self.assertFalse(self.dest.exists())

    def test_devices(self):
        p = self.page()
        for width in [320, 375, 530, 796, 860, 1200]:
            p.set_viewport_size({"width": width, "height": 800})
            p.locator("#size").press("End")
            p.evaluate(
                "()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))"
            )
            self.assertEqual(p.evaluate("document.documentElement.scrollWidth"), width)
            self.assertTrue(
                p.evaluate(
                    """()=>[...document.querySelectorAll("canvas")].every(c=>c.getBoundingClientRect().width<=c.parentNode.clientWidth&&c.getBoundingClientRect().height<=c.parentNode.clientHeight)"""
                )
            )
        if os.environ.get("AURA_AXE"):
            issues = p.evaluate(
                """async()=>(await axe.run({runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]}})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])"""
            )
            self.assertFalse(issues)


if __name__ == "__main__":
    unittest.main()
