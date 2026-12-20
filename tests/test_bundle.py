"""Reopen both kits and ensure adjacent projects cannot enter an archive by accident."""

import hashlib
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import bundle


class Archives(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.base = Path(d.name)
        self.small = self.base / "test-studio"
        self.out = self.base / "first edition"

    def sample(self):
        names = [bundle.LIST, "Start-here.html", "skills/aura/SKILL.md", *bundle.EXTRA]
        for name in names + ["skills/aura/private-draft.svg", "examples/note.txt"]:
            f = self.small / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("sample")
        (self.small / bundle.LIST).write_text("\n".join(sorted(names)) + "\n")
        return names

    def test_exclusions_and_repeatability(self):
        names = self.sample()
        bundle.bundle(self.out, self.small)
        with self.assertRaises(ValueError):
            bundle.bundle(self.out, self.small)
        out2 = self.base / "second"
        bundle.bundle(out2, self.small)
        for file, prefix in bundle.ARCHIVES.items():
            self.assertEqual((self.out / file).read_bytes(), (out2 / file).read_bytes())
            with ZipFile(self.out / file) as z:
                for name in z.namelist():
                    self.assertTrue(name.startswith(prefix + "/"))
                    self.assertIn(name.split("/", 1)[1], names)

    def test_stale_inputs(self):
        self.sample()
        listing = self.small / bundle.LIST
        current = listing.read_text()
        for entry in [
            "../note",
            "skills/aura/skill.md",
            "C:/data",
            "examples/.DS_Store",
        ]:
            listing.write_text("\n".join(sorted([*current.splitlines(), entry])) + "\n")
            with self.assertRaises(ValueError):
                bundle.bundle(self.out, self.small)
        listing.write_text(current)
        mark = self.small / "skills/aura/SKILL.md"
        mark.unlink()
        with self.assertRaises(ValueError):
            bundle.bundle(self.out, self.small)
        mark.symlink_to(self.small / "examples/note.txt")
        with self.assertRaises(ValueError):
            bundle.bundle(self.out, self.small)
        self.assertFalse(self.out.exists())

    def test_packages_and_slim_installer(self):
        counts = bundle.bundle(self.out)
        listed = bundle.listed_files(ROOT)
        self.assertGreater(counts["Aura-kit.zip"], counts["Aura-skills.zip"])
        for row in (self.out / "SHA256SUMS").read_text().splitlines():
            checksum, name = row.split("  ")
            self.assertEqual(
                hashlib.sha256((self.out / name).read_bytes()).hexdigest(), checksum
            )
            prefix = bundle.ARCHIVES[name]
            with ZipFile(self.out / name) as z:
                self.assertEqual(len(z.namelist()), counts[name])
                self.assertEqual(
                    len([k for k in z.namelist() if k.endswith("/SKILL.md")]), 28
                )
                self.assertEqual(
                    prefix + "/Start-here.html" in z.namelist(), name == "Aura-kit.zip"
                )
                for file in z.namelist():
                    self.assertEqual(file.split("/", 1)[0], prefix)
                    rel = file.split("/", 1)[1]
                    self.assertIn(rel, listed)
                    self.assertEqual(z.read(file), (ROOT / rel).read_bytes())
                    self.assertNotIn(b"/" + b"Users/", z.read(file))
                if name == "Aura-skills.zip":
                    z.extractall(self.base)
        slim = self.base / "Aura-skills"
        target = self.base / "installed"
        for result in ("Added and verified 28", "Already identical 28"):
            command = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(slim / "tools/install.py"),
                    "--dest",
                    str(target),
                ],
                cwd=self.base,
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn(result, command.stdout)
        expected = {
            p.relative_to(ROOT / "skills").as_posix()
            for p in (ROOT / "skills").rglob("*")
            if p.is_file()
            and not p.name.startswith(".")
            and "__pycache__" not in p.parts
            and p.suffix not in (".pyc", ".pyo")
        }
        self.assertEqual(
            expected,
            {
                p.relative_to(target).as_posix()
                for p in target.rglob("*")
                if p.is_file()
            },
        )


if __name__ == "__main__":
    unittest.main()
