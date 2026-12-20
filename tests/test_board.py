"""Prove the installed editor, its command line and the extracted handoff offline."""

import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/aura-board"
STUDIO = SKILL / "assets/studio"
DEMO = ROOT / "examples/overtone"
SAMPLE = DEMO / "project.aura.json"
FOLD = ROOT / "examples/foldline"
AXE = os.environ.get("AURA_AXE")
sys.path.insert(0, str(SKILL / "scripts"))
import board


def input_file(name, data):
    return {
        "name": name,
        "mimeType": "application/json",
        "buffer": json.dumps(data).encode(),
    }


def observation():
    return {
        "requested": "https://example.test/item?edition=private#notes",
        "captured": "2026-12-10T12:03:18Z",
        "views": {
            "desktop": {
                "samples": [
                    {
                        "tag": "h1",
                        "example": "Art of listening",
                        "locator": "h1",
                        "styles": {
                            "color": "rgb(23, 35, 43)",
                            "backgroundColor": "rgba(0, 0, 0, 0)",
                        },
                    },
                    {
                        "tag": "em",
                        "example": "of",
                        "accentOf": "Art of listening",
                        "styles": {"color": "rgb(10, 35, 90)", "fontSize": "60px"},
                        "glyphFonts": [
                            {
                                "familyName": "Specimen Italic",
                                "glyphCount": 2,
                                "postScriptName": "Specimen-Italic",
                            }
                        ],
                    },
                ],
                "artwork": [
                    {
                        "type": "img",
                        "label": "Logo",
                        "sourceHint": "https://example.test/art.svg?asset=private",
                    }
                ],
            }
        },
    }


class Commands(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "New board"

    def run_cli(self, *args, success=True):
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SKILL / "scripts/board.py"),
                *map(str, args),
                "--out",
                str(self.out),
            ],
            capture_output=True,
            text=True,
            cwd=self.root,
            timeout=100,
            check=False,
        )
        self.assertEqual(
            result.returncode == 0, success, result.stderr[:480] + result.stdout[:400]
        )
        self.assertEqual(self.out.exists(), success)
        if not success:
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse(list(self.root.glob(".board-*")))
        return result

    def test_review_two_or_three_without_full_board(self):
        for n, width in ((2, 1624), (3, 2400)):
            self.out = self.root / str(n)
            paths = [SAMPLE, DEMO / "house-lights.json", DEMO / "box-office.json"]
            self.run_cli(
                "compare",
                *paths[:n],
                "--labels",
                *["Soundcheck", "House lights", "Box office"][:n],
            )
            projects = sorted(self.out.glob("*.aura.json"))
            self.assertEqual(len(projects), n)
            svg = board.read(projects[1])["assets"]["visual"]
            self.assertEqual(
                base64.b64decode(svg["data"].split(",")[1]),
                (DEMO / "stage.svg").read_bytes(),
            )
            files = board.read(self.out / "proof.json")["files"]
            self.assertEqual([f["width"] for f in files], [width] + [1200] * n)
            self.assertEqual([f["height"] for f in files], [1530] + [1350] * n)
            self.assertEqual(n + 1, len({x["sha256"] for x in files}))
            self.assertTrue(all(f["kind"] == "layout" for f in files))
            with ZipFile(self.out / "images.zip") as z:
                self.assertEqual(
                    set(z.namelist()), {"index.html", *(r["file"] for r in files)}
                )
                self.assertIsNone(z.testzip())

    def test_mismatched_event_or_duplicate_proof(self):
        data = board.read(SAMPLE)
        data["detail"] = "Friday 18 June / 9 PM"
        alt = self.root / "later.json"
        alt.write_text(board.dump(data))
        for case, message in [(alt, "same detail"), (SAMPLE, "identical")]:
            res = self.run_cli(
                "compare", SAMPLE, case, "--labels", "One", "Two", success=False
            )
            self.assertIn(message, res.stderr)

    def test_cli_budget_then_source_roundtrip(self):
        src = DEMO / "house-lights.json"
        result = self.run_cli(
            "render", src, "--set", "portrait", "--max-bytes", "3", success=False
        )
        self.assertIn("byte limit", result.stderr)
        self.run_cli("render", src, "--set", "portrait")
        first = board.read(self.out / "proof.json")["files"][0]
        original = self.out / "project.aura.json"
        self.out = self.root / "roundtrip"
        self.run_cli("render", original, "--set", "portrait")
        second = board.read(self.out / "proof.json")["files"][0]
        self.assertEqual(first["sha256"], second["sha256"])
        self.assertEqual(
            board.read(original), board.read(self.out / "project.aura.json")
        )
        self.assertEqual((first["width"], first["height"]), (1600, 2000))

    def test_read_explicit_proofs_only(self):
        with self.assertRaisesRegex(ValueError, "inside"):
            board.local(self.root, "..")
        raw = (FOLD / "proof/panel-01.png").read_bytes()
        (self.root / "sheet.png").write_bytes(raw)
        w, h = board.check_png(raw)
        with self.assertRaisesRegex(ValueError, "complete PNG"):
            board.check_png(raw[:-12])
        frame = {
            "file": "sheet.png",
            "label": "identity",
            "pixelSize": [w, h],
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "alt": "A paper sample",
        }
        proof = self.root / "proof.json"
        proof.write_text(board.dump({"sizes": {f"{w}x{h}": {"frames": [frame]}}}))
        self.run_cli(
            "gallery",
            proof,
            "--name",
            "Ink & Paper",
            "--note",
            "<Panel> · first sheet.",
        )
        data = board.read(self.out / "proof.json")["files"][0]
        self.assertEqual(data["alt"], frame["alt"])
        self.assertEqual((self.out / "images" / data["file"]).read_bytes(), raw)
        html = (self.out / "images/index.html").read_text()
        self.assertNotIn("<Panel>", html)
        self.assertIn("Ink &amp; Paper", html)
        (self.root / "sheet.png").write_bytes(b"0" + raw[1:])
        with self.assertRaisesRegex(ValueError, "digest"):
            list(board.selected([proof]))

    def test_preserve_existing_folder_and_check_attachments(self):
        self.out.mkdir()
        (self.out / "client.txt").write_text("draft")
        with self.assertRaisesRegex(ValueError, "exists"), board.output(self.out):
            self.fail()
        self.assertEqual((self.out / "client.txt").read_text(), "draft")
        src = self.root / "project.json"
        (self.root / "photo.png").write_bytes(b"PNG")
        (self.root / "secret.png").symlink_to(FOLD / "proof/panel-01.png")
        for key, path in (
            ("image", "secret.png"),
            ("text", "photo.png"),
            ("image", str(FOLD / "proof/panel-01.png")),
        ):
            src.write_text(board.dump({"assets": {key: {"path": path}}}))
            with self.assertRaises(ValueError):
                board.project(src)

    def test_minor_font_and_notice_keep_their_source(self):
        obs = self.root / "capture.json"
        raw = observation()
        samples = raw["views"]["desktop"]["samples"]
        samples[0]["glyphFonts"] = [
            {"familyName": "Spacing", "glyphCount": 2},
            {"familyName": "Headline", "glyphCount": 14},
        ]
        samples[:0] = [
            {
                "tag": "button",
                "example": "Accept",
                "overlay": True,
                "styles": {"color": "#123ABC"},
            },
            {
                "tag": "button",
                "region": "body",
                "example": "Cookie settings",
                "styles": {"color": "#456789"},
            },
        ]
        obs.write_text(board.dump(raw))
        self.run_cli("inspect", obs)
        data = board.read(self.out / "candidates.json")
        self.assertEqual(
            [r["value"] for r in data["families"]],
            ["Headline", "Specimen Italic", "Spacing"],
        )
        self.assertEqual(data["families"][-1]["evidence"][0]["sampleGlyphs"], 16)
        self.assertIn("Small share", data["families"][-1]["caution"])
        self.assertTrue(all(row.get("caution") for row in data["colors"][-2:]))
        self.assertEqual(data["colors"][-1]["roles"], ["Possible notice"])

    def test_inspect_sources(self):
        obs = self.root / "capture.json"
        obs.write_text(board.dump(observation()))
        self.run_cli("inspect", obs, FOLD / "handoff/tokens.json")
        text = (self.out / "candidates.json").read_text()
        self.assertNotIn("private", text)
        data = json.loads(text)
        self.assertIn("#FC5B42", [row["value"] for row in data["colors"]])
        self.assertIn("#17232B", [row["value"] for row in data["colors"]])
        row = next(i for i in data["families"] if i["value"] == "Specimen Italic")
        self.assertEqual(row["roles"], ["Accent"])
        self.assertEqual(row["evidence"][0]["line"], "Art of listening")
        self.assertEqual(data["images"][0]["hint"], "https://example.test/art.svg")


class Editor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = sync_playwright().start()
        cls.browser = cls.driver.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.errors = []
        ctx = self.browser.new_context(
            viewport={"width": 1320, "height": 866},
            offline=True,
            accept_downloads=True,
            bypass_csp=self._testMethodName == "test_accessibility",
            service_workers="block",
            reduced_motion="reduce",
        )
        self.addCleanup(ctx.close)
        self.page = p = ctx.new_page()
        p.set_default_timeout(6500)
        p.on("pageerror", lambda err: self.errors.append(str(err)))
        p.on(
            "request",
            lambda req: (
                self.errors.append(req.url)
                if req.url.startswith(("http:", "https:"))
                else None
            ),
        )
        p.goto((STUDIO / "index.html").as_uri())
        p.evaluate("async()=>await window.auraReady")

    def tearDown(self):
        self.assertEqual([], self.errors)

    def get_download(self, selector, name):
        p = self.page
        with p.expect_download(timeout=40000) as task:
            p.click(selector)
        path = self.root / name
        task.value.save_as(path)
        return path

    def test_evidence_is_opt_in_and_alt_text_is_public(self):
        p = self.page
        p.click("#fresh")
        p.fill("#name", "Listening room")
        p.click("[data-tab=style]")
        p.set_input_files("#evidence", input_file("site.json", observation()))
        expect(p.locator("#evidenceBox")).to_be_visible()
        expect(p.locator("#headline")).to_have_value("")
        p.locator("summary", has_text="Headlines and accents").click()
        p.get_by_role("button", name="Use headline · Art of listening").click()
        expect(p.locator("#headline")).to_have_value("Art of listening")
        expect(p.locator("#emphasis")).to_have_value("of")
        p.click("[data-tab=files]")
        p.set_input_files("#file-visual", DEMO / "stage.svg")
        desc = "A mic & two curtains <stage>"
        p.get_by_label("Hero artwork image description").fill(desc)
        saved = self.get_download("#save", "chosen.aura.json")
        data = board.read(saved)
        self.assertEqual(data["assets"]["visual"]["alt"], desc)
        self.assertNotIn("example.test", saved.read_text())
        p.click("#export")
        with ZipFile(self.get_download("[data-export=pair]", "approved.zip")) as z:
            html = z.read("index.html").decode()
            self.assertIn("A mic &amp; two curtains &lt;stage&gt;", html)
            self.assertNotIn("example.test", html)
            self.assertNotIn("stage.svg", html)

    def test_edit_undo_and_reopen_embedded_project(self):
        p = self.page
        sample = board.read(self.get_download("#save", "demo.json"))
        self.assertEqual(
            sample, p.evaluate("v=>AuraProject.validate(v)", board.read(SAMPLE))
        )
        p.click("#fresh")
        expect(p.locator("#name")).to_have_value("")
        p.fill("#name", "Foldline")
        p.fill("#headline", "Art of printing")
        p.click("[data-tab=style]")
        p.fill("#emphasis", "of")
        p.select_option("#text", "Fraunces")
        p.set_input_files("#evidence", input_file("observations.json", observation()))
        expect(p.locator("#evidenceBox")).to_be_visible()
        p.locator("#records select").select_option("2")
        p.locator("#records button", has_text="#17232B").click()
        expect(p.locator("#hex2")).to_have_value("#17232B")
        p.click("#undo")
        expect(p.locator("#hex2")).to_have_value("#216475")
        p.click("#redo")
        expect(p.locator("#hex2")).to_have_value("#17232B")
        p.click("[data-tab=files]")
        paths = {
            "logo": FOLD / "art/foldline.svg",
            "visual": FOLD / "art/flower.svg",
            "display": STUDIO / "fonts/dm-sans-latin-standard-normal.woff2",
        }
        for key, path in paths.items():
            p.set_input_files("#file-" + key, path)
            expect(p.locator("#assets")).to_contain_text(path.name)
        p.get_by_role("combobox", name="Hero artwork fit").select_option("contain")
        saved = self.get_download("#save", "draft.json")
        data = board.read(saved)
        for key, path in paths.items():
            self.assertEqual(
                base64.b64decode(data["assets"][key]["data"].split(",")[1]),
                path.read_bytes(),
            )
        self.assertEqual(data["artFit"], "contain")
        self.assertFalse(data["mark"])
        self.assertNotIn("example.test", saved.read_text())
        self.assertNotIn("Overtone", saved.read_text())
        p.click("#demo")
        expect(p.locator("#name")).to_have_value("Overtone")
        p.set_input_files("#load", saved)
        expect(p.locator("#name")).to_have_value("Foldline")
        reopened = board.read(self.get_download("#save", "reopened.json"))
        self.assertEqual(data, reopened)
        p.set_input_files(
            "#load", input_file("wrong.json", {"format": "aura-board/1", "seed": -1})
        )
        expect(p.locator("#status")).to_contain_text("variation")
        expect(p.locator("#name")).to_have_value("Foldline")

    def test_master_and_standalone_pixels_agree(self):
        p = self.page
        result = p.evaluate("""async()=>{
          const state=AuraProject.use(await AuraProject.prepare(AuraDemo.Soundcheck));
          const {surface,report}=AuraBoard.draw(state,'master');
          const ctx=surface.getContext('2d',{willReadFrequently:true});
          const panels={};
          for(const {name,x,y,width,height} of report.regions){
            const panel=AuraBoard.draw(state,'panel-'+name).surface;
            const tile=panel.getContext('2d').getImageData(0,0,width,height).data;
            const crop=ctx.getImageData(x,y,width,height).data;
            panels[name]=tile.findIndex((value,i)=>value!==crop[i]);
          }
          return panels;
        }""")
        self.assertEqual(
            set(result), {"signature", "poster", "type", "palette", "object", "web"}
        )
        self.assertTrue(all(pos == -1 for pos in result.values()), result)

    def test_direction_controls_and_preview_fit_together(self):
        p = self.page
        p.click("#overtone")
        expect(p.locator("#round")).to_be_visible()
        for width, height in [
            (1440, 900),
            (1280, 720),
            (1024, 660),
            (800, 720),
            (680, 610),
            (375, 667),
            (320, 568),
            (852, 393),
        ]:
            p.set_viewport_size({"width": width, "height": height})
            for view in ("All directions", "View A"):
                with self.subTest(width=width, height=height, view=view):
                    p.get_by_role("button", name=view, exact=True).click()
                    stats = p.evaluate("""async()=>{
                      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                      const el=document.querySelector('#round');
                      const c=el.querySelector('canvas'), r=c.getBoundingClientRect();
                      const actions=el.querySelectorAll('button,input');
                      return {x:el.scrollWidth-el.clientWidth,y:el.scrollHeight-el.clientHeight,
                        ratio:r.width/r.height*c.height/c.width, width:r.width,
                        visible:[...actions].filter(a=>a.getClientRects().length).every(a=>{
                          const b=a.getBoundingClientRect();
                          return b.top>=0&&b.bottom<=innerHeight&&b.left>=0&&b.right<=innerWidth;
                        })};
                    }""")
                    self.assertEqual((stats["x"], stats["y"]), (0, 0))
                    self.assertTrue(stats["visible"])
                    self.assertAlmostEqual(stats["ratio"], 1, delta=0.01)
                    if (width, height, view) == (1280, 720, "All directions"):
                        self.assertGreaterEqual(stats["width"], 700)

    def test_direction_name_edits_match_a_fresh_render(self):
        result = self.page.evaluate("""async()=>{
          const states = await Promise.all(Object.values(AuraDemo).map(v=>AuraProject.prepare(v)));
          states.forEach(s=>AuraProject.use(s));
          const results=[];
          for (const count of [2,3]){
            const projects=states.slice(0,count);
            const proof=AuraBoard.compare(projects,Object.keys(AuraDemo).slice(0,count));
            const labels=['Encore','The last show','Fanfare'].slice(0,count);
            const png=()=>proof.surface.toDataURL();
            const before=png();
            proof.rename(labels);
            const after=png();
            const clean=AuraBoard.compare(projects,labels).surface.toDataURL();
            results.push([before!==after,after===clean]);
          }
          return results;
        }""")
        self.assertEqual(result, [[True, True], [True, True]])

    def test_fix_invalid_direction_name_before_switching_views(self):
        p = self.page
        p.click("#overtone")
        first = p.get_by_label("Direction A name")
        first.fill(" HOUSE LIGHTS ")
        save = p.locator("#round-download")
        expect(save).to_be_disabled()
        expect(first).to_have_attribute("aria-invalid", "true")
        expect(p.locator("#round-note")).to_contain_text("different name")
        p.get_by_role("button", name="View B").click()
        expect(first).to_be_focused()
        expect(p.get_by_role("button", name="All directions")).to_have_attribute(
            "aria-pressed", "true"
        )
        first.fill("Sound field")
        expect(save).to_be_enabled()
        expect(p.locator("#round-choices [aria-invalid]")).to_have_count(0)
        expect(p.locator("#round-art canvas")).to_have_attribute(
            "aria-label", re.compile("Sound field")
        )
        p.get_by_role("button", name="View B").click()
        expect(p.locator("#round-choices input:visible")).to_have_value("House lights")

    def test_study_demo_and_combined_previews(self):
        p = self.page
        p.goto((STUDIO / "index.html").as_uri() + "?review=1#overtone")
        p.evaluate("async()=>await window.auraReady")
        expect(p.locator("#round")).to_be_visible()
        p.get_by_role("button", name="View C").click()
        expect(p.locator("#round-choices input:visible")).to_have_value("Box office")
        p.get_by_role("button", name="Open C", exact=True).click()
        expect(p.locator("#route-block")).to_have_attribute("aria-pressed", "true")
        p.set_viewport_size({"width": 375, "height": 812})
        for kind, count in (("pair", 2), ("four", 4)):
            p.select_option("#format", kind)
            expect(p.locator("#size")).to_contain_text(f"{count} images")
            box = p.locator("#art").bounding_box()
            self.assertAlmostEqual(box["width"] / box["height"], 16 / 9, places=2)
            p.click("#export")
            self.assertEqual(p.locator("[data-export]").count(), 1)
            archive = self.get_download(f"[data-export={kind}]", f"{kind}.zip")
            with ZipFile(archive) as z:
                dims = [
                    board.check_png(z.read(f))
                    for f in z.namelist()
                    if f.endswith(".png")
                ]
                self.assertEqual(
                    dims, [(1200, 1350) if count == 2 else (1600, 900)] * count
                )
        problems = p.evaluate("""async()=>{
          const notes={};
          for(const [name,v] of Object.entries(AuraDemo)){
            const a=AuraProject.use(await AuraProject.prepare(v));
            for(const kind of ['pair','four']){
              const {surface,report}=AuraExport.arrangement(a,kind);
              if(report.issues.length)notes[name+' '+kind]=report.issues;
              surface.width=1;
            }
          }
          return notes;
        }""")
        self.assertEqual(problems, {})

    def test_built_in_sets_and_visible_warnings(self):
        p = self.page
        result = p.evaluate("""async()=>{
          const s=AuraProject.templates(true);
          const a=AuraProject.use(await AuraProject.prepare(s));
          const dims=async set=>Promise.all(AuraExport.items(set).map(async (k,i)=>{
             const {meta}=await AuraExport.render(a,k,i);return [meta.width,meta.height];
          }));
          const names=['standard','boards','directions','pair','four'];
          const sets={};for(const name of names)sets[name]=await dims(name);
          const {report}=AuraBoard.draw(a,'portrait');
          s.name='Overtone Tools';s.emphasis='at';s.text='Fraunces';
          s.headline="Live at the Lyric with the London ensemble and the evening choir";
          s.colors[0].hex='#949494';s.colors[1].hex='#949494';
          const later=AuraProject.use(await AuraProject.prepare(s));
          const check=AuraBoard.draw(later,'wide').report;
          const accent=check.text.find(t=>t.label==='Headline').accent;
          return {sets,report,check,accent,symbol:later.value.mark};
        }""")
        sets = result["sets"]
        self.assertEqual(
            sets["standard"], [[1600, 2000], [2880, 2482]] + 6 * [[1376, 774]]
        )
        self.assertEqual(sets["pair"], 2 * [[1200, 1350]])
        self.assertEqual(sets["four"], 4 * [[1600, 900]])
        self.assertEqual(sets["directions"], [[2400, 1530]] + 3 * [[1200, 1350]])
        self.assertEqual(sets["boards"][1:3], [[1200, 1350], [1600, 900]])
        self.assertEqual(result["accent"], "Fraunces")
        self.assertFalse(result["symbol"])
        self.assertFalse(result["report"]["issues"])
        self.assertTrue(result["check"]["utilityInks"])
        self.assertTrue(any("360 px" in note for note in result["check"]["issues"]))

    def test_mobile_keyboard_and_download(self):
        p = self.page
        for width in (320, 390, 768, 1000, 1440):
            p.set_viewport_size({"width": width, "height": 820})
            p.evaluate(
                "()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"
            )
            self.assertLessEqual(
                p.evaluate("document.documentElement.scrollWidth"), width
            )
            self.assertLessEqual(p.locator("#art").bounding_box()["width"], width)
        p.click("#phoneView")
        self.assertLessEqual(p.locator("#art").bounding_box()["width"], 360)
        p.click("#compare")
        p.click("#export")
        expect(p.locator('[data-export="directions"]')).to_be_visible()
        self.assertEqual(p.locator("[data-export=boards]").count(), 0)
        p.keyboard.press("Escape")
        p.focus("#route-fold")
        p.keyboard.press("Enter")
        expect(p.locator("#route-fold")).to_have_attribute("aria-pressed", "true")
        p.click("#export")
        archive = self.get_download("[data-export=boards]", "boards.zip")
        with ZipFile(archive) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), 11)
            self.assertTrue(
                all(s == "index.html" or s.endswith(".png") for s in z.namelist())
            )
            images = [
                board.check_png(z.read(s)) for s in z.namelist() if s.endswith(".png")
            ]
            self.assertEqual(
                images,
                [(1600, 2000), (1200, 1350), (1600, 900), (2880, 2482)]
                + 6 * [(1376, 774)],
            )
            z.extractall(self.root)
        p.goto((self.root / "index.html").as_uri())
        expect(p.locator("a[data-kind]")).to_have_count(10)
        p.locator("a[data-kind]").last.click()
        p.wait_for_function("document.getElementById('hero').naturalWidth===1376")

    def test_open_compare_and_select_independent_files(self):
        p = self.page
        p.set_viewport_size({"width": 375, "height": 812})
        p.click("#compare")
        p.locator("#chooseStudies").wait_for()
        files = [
            input_file(f"{i}.aura.json", board.project(DEMO / path))
            for i, path in enumerate(
                ["project.aura.json", "house-lights.json", "box-office.json"]
            )
        ]
        p.set_input_files("#studyFiles", files)
        expect(p.locator("#round")).to_be_visible()
        expect(p.locator("#round-art canvas")).to_have_attribute(
            "aria-label", re.compile("Overtone comparison")
        )
        p.get_by_role("button", name="View B").click()
        p.locator("#round-choices input").nth(1).fill("House lights")
        expect(p.locator("#round-art canvas")).to_have_attribute(
            "aria-label", re.compile("House lights")
        )
        self.assertTrue(
            p.eval_on_selector("#round", "el=>el.scrollWidth<=el.clientWidth")
        )
        with ZipFile(self.get_download("#round-download", "round.zip")) as z:
            self.assertEqual(len(z.namelist()), 5)
            self.assertIn(b"House lights", z.read("index.html"))
            self.assertIsNone(z.testzip())
        p.get_by_role("button", name="Open B", exact=True).click()
        expect(p.locator("#route-fold")).to_have_attribute("aria-pressed", "true")
        selected = board.read(self.get_download("#save", "selected.json"))
        self.assertEqual(selected["display"], "Fraunces")
        self.assertEqual(set(selected["assets"]), {"visual"})
        p.click("#undo")
        expect(p.locator("#route-signal")).to_have_attribute("aria-pressed", "true")

    def test_placement_checks(self):
        notes = self.page.evaluate("""async()=>{
          const svg=(color,w,h)=>({name:'Art.svg',data:'data:image/svg+xml;base64,'+
            btoa('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'">'+
            '<rect width="100%" height="100%" fill="'+color+'"/></svg>')});
          const s=AuraProject.templates(false);
          Object.assign(s,{name:'Trace',headline:'Find the line',colors:[...s.colors]});
          s.assets={logo:svg(s.colors[1].hex,700,105),screen:svg('red',1940,1000),phone:svg('blue',390,844)};
          const state=AuraProject.use(await AuraProject.prepare(s));
          const {surface,report}=AuraBoard.draw(state,'portrait');
          const panel=AuraBoard.draw(state,'panel-web').surface;
          const row=panel.getContext('2d').getImageData(0,355,panel.width,1).data;
          const spans=[[],[]];
          for(let x=0;x<panel.width;x++){
            if(row[x*4]===255&&row[x*4+2]===0)spans[0].push(x);
            if(row[x*4+2]===255&&row[x*4]===0)spans[1].push(x);
          }
          return {issues:report.issues, desktop:spans[0].length,phone:spans[1].length,gap:spans[1][0]-spans[0].at(-1)};
        }""")
        self.assertTrue(any("logo nearly" in m for m in notes["issues"]))
        self.assertGreater(notes["desktop"], 800)
        self.assertGreater(notes["phone"], 200)
        self.assertGreater(notes["gap"], 12)

    @unittest.skipUnless(AXE, "Set AURA_AXE to a local axe.min.js")
    def test_accessibility(self):
        p = self.page

        def check():
            ids = p.evaluate(
                """async()=>(await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes[0].target])"""
            )
            self.assertEqual(ids, [])

        p.add_script_tag(path=AXE)
        check()
        for tab in ("style", "files"):
            p.click("[data-tab=" + tab + "]")
            check()
        p.click("[data-tab=style]")
        p.set_input_files("#evidence", input_file("source.json", observation()))
        p.locator("summary", has_text="Headlines and accents").click()
        check()
        p.keyboard.press("Escape")
        p.click("[data-tab=copy]")
        p.click("#overtone")
        check()
        p.keyboard.press("Escape")
        p.set_viewport_size({"width": 375, "height": 844})
        for which in ("#checks", "#export"):
            p.click(which)
            check()
            p.keyboard.press("Escape")
        p.click("#export")
        archive = self.get_download("[data-export=pair]", "pair.zip")
        with ZipFile(archive) as z:
            z.extractall(self.root)
        p.goto((self.root / "index.html").as_uri())
        p.add_script_tag(path=AXE)
        check()
