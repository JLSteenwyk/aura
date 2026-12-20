"""Check values, trust boundaries and observable outputs, not skill wording."""

import copy
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/aura/scripts"
sys.path.insert(0, str(SCRIPTS))
from aura import build, inventory, pack
from records import Brand, compare, contrast, digest, read

from output import new_folder

CASE = ROOT / "examples/foldline"


class Records(unittest.TestCase):
    def setUp(self):
        self.d = read(CASE / "brand.json")
        self.brand = Brand(copy.deepcopy(self.d))
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)

    def bad(self, txt):
        with self.assertRaisesRegex(ValueError, txt):
            Brand(self.d)

    def test_exact_pair_boundaries(self):
        self.assertEqual(contrast("#000000", "#FFFFFF")["ratio"], 21)
        self.assertEqual(contrast("#DDDDDD", "#dddddd")["ratio"], 1)
        self.assertFalse(contrast("#777777", "#ffffff")["pass"])
        self.assertTrue(contrast("#777777", "#ffffff", "large")["pass"])
        self.assertTrue(contrast("#767676", "#ffffff")["pass"])
        # A displayed ratio of 4.50 is not necessarily a pass.
        r = contrast("#478080", "#ffffff")
        self.assertEqual(round(r["ratio"], 2), 4.50)
        self.assertFalse(r["pass"])

    def test_unsupported_color(self):
        for s in ["#gggggg", "#FF00FF54", "black", "rgb(0 0 0)", "oklch(82% 0.1 32)"]:
            with self.assertRaises(ValueError):
                contrast(s, "#FFFFFF")

    def test_bad_observation(self):
        self.d["tokens"]["x"] = dict(
            self.d["tokens"]["color.oat"], source="layout", origin="published"
        )
        self.bad("requires a guide")

    def test_private_reference(self):
        self.d["sources"]["site"]["kind"] = "reference"
        self.bad("inspiration")

    def test_unapproved_source(self):
        self.d["decisions"][0]["source"] = "layout"
        self.bad("owner")

    def test_duplicate_json(self):
        f = self.tmp / "bad.json"
        f.write_text('{"id": "a", "id": "b"}')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            read(f)

    def test_typo(self):
        self.d["tokens"]["color.pine"]["approved"] = True
        self.bad("unrecognized")

    def test_untracked_edit(self):
        self.d["tokens"]["color.pine"]["value"] = "#000000"
        self.bad("snapshot drift")

    def test_scope(self):
        self.assertNotIn("counter.badge", self.brand.approved("project"))
        self.assertIn("counter.badge", self.brand.approved("counter"))
        self.assertNotIn("counter.badge", self.brand.approved("site"))
        self.assertNotIn("campaign.blue", self.brand.approved("web"))

    def test_no_approval(self):
        self.d["decisions"] = []
        b = Brand(self.d)
        with self.assertRaisesRegex(ValueError, "no approved"):
            b.export("approved", "project")
        self.assertEqual(len(b.export("review", "project")[2]["values"]), 16)

    def test_declined(self):
        self.d["decisions"][1]["state"] = "declined"
        self.bad("declined")

    def test_unapproved_dependency(self):
        del self.d["decisions"][0]["values"]["color.pine"]
        with self.assertRaisesRegex(ValueError, "depends on unapproved"):
            Brand(self.d).export("approved", "project")

    def test_alias_cycle(self):
        self.d["tokens"]["role.ink"]["value"] = "{role.copy}"
        self.bad("cycle")

    def test_unknown_alias(self):
        self.d["tokens"]["role.ink"]["value"] = "{made.up}"
        self.bad("absent target")

    def test_incompatible(self):
        self.d["tokens"]["role.ink"]["value"] = "{font.title}"
        self.bad("incompatible")

    def test_collision(self):
        self.d["tokens"]["role-ink"] = self.d["tokens"]["role.ink"]
        self.bad("collision")

    def test_prefix(self):
        self.d["tokens"]["role"] = self.d["tokens"]["role.ink"]
        self.bad("cannot be a group")

    def test_units(self):
        for val in [
            12,
            True,
            {"value": 9, "unit": "pc"},
            {"value": True, "unit": "rem"},
        ]:
            self.d["tokens"]["space.unit"]["value"] = val
            with self.assertRaises(ValueError):
                Brand(self.d)

    def test_forbidden_family(self):
        self.d["tokens"]["font.title"]["value"] = ["Bad; font"]
        self.bad("font name")

    def test_design_tokens(self):
        dtcg, css, report = self.brand.export("approved", "project")
        self.assertEqual(dtcg["role"]["copy"]["$value"], "{role.ink}")
        self.assertEqual(
            dtcg["color"]["pine"]["$value"]["components"],
            [12 / 255, 63 / 255, 50 / 255],
        )
        self.assertEqual(report["values"]["role.copy"]["effective"], "#0C3F32")
        self.assertIn("--role-copy: var(--role-ink);", css)
        self.assertNotIn("campaign", css)
        self.assertNotIn("campaign", dtcg)
        self.assertNotIn("counter", dtcg)
        self.assertEqual(report["excludedPairCount"], 1)

    def test_approval_not_equal_release(self):
        self.d["pairs"].append(
            {
                "id": "unsafe",
                "fg": "color.coral",
                "bg": "color.oat",
                "role": "text",
                "use": "Captions",
            }
        )
        b = Brand(self.d)
        self.assertFalse(b.checks(b.tokens)[-1]["pass"])
        with self.assertRaisesRegex(ValueError, "failing"):
            build(b, self.tmp / "out", "approved", "counter")
        self.assertFalse((self.tmp / "out").exists())

    def test_release_excludes_research(self):
        self.d["sources"]["brief"]["locator"] = "Private owner notes"
        build(Brand(self.d), self.tmp / "out", "approved", "project")
        for item in (self.tmp / "out").iterdir():
            self.assertNotIn("Private owner notes", item.read_text())
            self.assertNotIn("#3659E6", item.read_text())

    def test_edition_effects(self):
        earlier = Brand(read(CASE / "earlier.json"))
        delta = compare(earlier, self.brand, "counter")
        self.assertEqual(
            set(delta["tokens"]),
            {"color.pine", "counter.badge", "role.copy", "role.ink"},
        )
        self.assertEqual(delta["tokens"]["role.copy"]["before"]["effective"], "#244537")
        self.assertNotEqual(
            delta["pairs"]["before"][0]["ratio"], delta["pairs"]["after"][0]["ratio"]
        )

    def test_empirical_limits(self):
        obs = read(CASE / "counter.json")
        audit = self.brand.audit(obs, "counter")
        self.assertEqual(
            [r["status"] for r in audit["findings"]],
            ["deviation", "pass", "unverified", "unverified"],
        )
        self.assertEqual(audit["findings"][0]["expected"], "#0C3F32")
        self.assertIn("role.copy", audit["notSampled"])
        with self.assertRaisesRegex(ValueError, "scope mismatch"):
            self.brand.audit(obs, "web")
        obs["brand"] = "other"
        with self.assertRaisesRegex(ValueError, "mismatch"):
            self.brand.audit(obs, "counter")

    def test_demo_masters(self):
        self.brand.verify_assets(CASE)
        self.assertEqual(
            {a["location"] for a in self.brand.assets.values()},
            {"art/" + f.name for f in (CASE / "art").glob("*.svg")},
        )
        self.assertEqual(
            sum(a["sharing"] == "include" for a in self.brand.assets.values()), 17
        )

    def test_local_assets(self):
        self.d["assets"] = {}
        p = self.tmp / "master.svg"
        p.write_text("<svg/>")
        self.d["assets"]["mark"] = {
            "source": "brief",
            "location": "master.svg",
            "usage": "Test mark",
            "sharing": "include",
            "sha256": digest(p),
        }
        b = Brand(self.d)
        b.verify_assets(self.tmp)
        p.write_text("<svg></svg>")
        with self.assertRaisesRegex(ValueError, "changed"):
            b.verify_assets(self.tmp)
        self.d["assets"]["mark"]["location"] = "../file"
        with self.assertRaisesRegex(ValueError, "local path"):
            Brand(self.d).verify_assets(self.tmp)

    def test_document_escaping(self):
        self.d["tokens"]["role.ink"]["use"] = "<em>Ink</em>"
        build(Brand(self.d), self.tmp / "out", "review", "project")
        doc = (self.tmp / "out/reference.html").read_text()
        self.assertIn("&lt;em&gt;Ink", doc)
        self.assertNotIn("<em>Ink", doc)

    def test_inventories(self):
        folder = self.tmp / "files"
        folder.mkdir()
        p = folder / "badge.svg"
        p.write_text("<svg/>")
        obj = inventory(folder)
        self.assertEqual(obj["files"][0]["bytes"], 6)
        p.write_text("changed")
        self.assertNotEqual(inventory(folder), obj)
        (folder / "outside").symlink_to(self.tmp)
        with self.assertRaisesRegex(ValueError, "symlink"):
            inventory(folder)

    def test_counter_archive(self):
        folder = self.tmp / "selected"
        folder.mkdir()
        (folder / "icon.svg").write_text("counter")
        (self.tmp / "internal.md").write_text("outside")
        out = self.tmp / "ready"
        pack(folder, out)
        with zipfile.ZipFile(out / "kit.zip") as z:
            self.assertEqual(z.namelist(), ["icon.svg"])
            z.extractall(self.tmp / "copy")
        self.assertEqual(inventory(self.tmp / "copy"), read(out / "files.json"))
        second = self.tmp / "second"
        pack(folder, second)
        self.assertEqual(digest(out / "kit.zip"), digest(second / "kit.zip"))
        with self.assertRaisesRegex(ValueError, "exists"):
            pack(folder, out)
        with self.assertRaisesRegex(ValueError, "outside"):
            pack(folder, folder / "delivery")
        (folder / ".notes").write_text("hidden data")
        with self.assertRaisesRegex(ValueError, "hidden"):
            pack(folder, self.tmp / "test")
        self.assertFalse((self.tmp / "test").exists())

    def test_partial_render_never_replaces_prior_work(self):
        dest = self.tmp / "kit"
        with self.assertRaises(RuntimeError), new_folder(dest) as t:
            (t / "file").write_text("bad")
            raise RuntimeError()
        self.assertFalse(dest.exists())
        dest.mkdir()
        (dest / "existing").write_text("keep")
        with self.assertRaises(ValueError), new_folder(dest):
            self.fail("clobber")
        self.assertEqual((dest / "existing").read_text(), "keep")

    def test_cli(self):
        def cli(args, expected=0):
            run = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "aura.py"), *args],
                cwd=self.tmp,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(run.returncode, expected, run.stderr)
            return run.stdout

        cli(["init", "new", "--id", "a-test", "--name", "A Test"])
        cli(["check", "new/brand.json"])
        cli(["contrast", "#777777", "#ffffff"], 1)
        cli(["build", str(CASE / "brand.json"), "--out", "review", "--mode", "review"])
        inv = cli(["inventory", "review"])
        (self.tmp / "manifest.json").write_text(inv)
        cli(["inventory", "review", "--verify", "manifest.json"])
        (self.tmp / "review/tokens.json").write_text("{}")
        cli(["inventory", "review", "--verify", "manifest.json"], 1)


if __name__ == "__main__":
    unittest.main()
