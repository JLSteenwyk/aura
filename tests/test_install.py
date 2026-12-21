"""Exercise only disposable install destinations."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import install


class LocalCopy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.target = self.root / "skills position"

    def test_dry_run_and_list(self):
        pending, existing = install.install(self.target, dry_run=True)
        self.assertEqual(
            set(pending),
            {p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file()},
        )
        self.assertEqual(existing, [])
        self.assertFalse(self.target.exists())
        with self.assertRaises(ValueError):
            install.install(self.target, ["aura", "../aura"])
        self.assertFalse(self.target.exists())

    def test_selection_and_readback(self):
        names = ["aura-board", "aura"]
        copied, existing = install.install(self.target, names)
        self.assertEqual(sorted(names), copied)
        self.assertFalse(existing)
        self.assertEqual({p.name for p in self.target.iterdir()}, set(names))
        for name in names:
            self.assertEqual(
                install.inventory(self.target / name),
                install.inventory(ROOT / "skills" / name),
            )
        ignored = self.target / "aura/scripts/__pycache__"
        ignored.mkdir(exist_ok=True)
        (ignored / "demo.pyc").touch()
        self.assertEqual(install.install(self.target, names), ([], sorted(names)))
        command = [
            sys.executable,
            "-B",
            str(self.target / "aura/scripts/aura.py"),
            "check",
            str(self.target / "aura/assets/example.json"),
        ]
        subprocess.run(command, cwd=self.root, check=True, capture_output=True)

    def test_preserve_local_changes(self):
        info = self.target / "aura-web/SKILL.md"
        info.parent.mkdir(parents=True)
        info.write_text("My changes")
        with self.assertRaisesRegex(ValueError, "aura-web"):
            install.install(self.target)
        self.assertEqual(list(self.target.iterdir()), [info.parent])
        self.assertEqual(info.read_text(), "My changes")

    def prior(self):
        previous = self.root / "previous" / "skills"
        for name in ["aura", "aura-board"]:
            old = previous / name
            old.mkdir(parents=True)
            (old / "SKILL.md").write_text("old " + name)
        install.install(self.target, source=previous)
        return previous

    def test_verified_upgrade(self):
        previous = self.prior()
        args = ["aura", "aura-board", "aura-type"]
        self.assertEqual(
            install.install(self.target, args, previous=previous, dry_run=True),
            (args, []),
        )
        self.assertFalse((self.root / "aura-backups").exists())
        install.install(self.target, args, previous=previous)
        (backup,) = (self.root / "aura-backups").iterdir()
        self.assertEqual(install.inventory(backup), install.inventory(previous))
        self.assertEqual(install.install(self.target, args), ([], args))
        self.assertEqual(
            install.install(self.target, args, previous=previous), ([], args)
        )
        self.assertEqual(list(backup.parent.iterdir()), [backup])

    def test_upgrade_preserves_edits_and_rejects_same_tree(self):
        previous = self.prior()
        (self.target / "aura-board/art.svg").write_text("a new draft")
        before = install.inventory(self.target)
        with self.assertRaisesRegex(ValueError, "Local changes"):
            install.install(self.target, previous=previous)
        with self.assertRaisesRegex(ValueError, "separate"):
            install.install(self.target, previous=self.target)
        self.assertEqual(install.inventory(self.target), before)
        self.assertFalse((self.root / "aura-backups").exists())

    def test_upgrade_partial_failure(self):
        previous = self.prior()
        rename = Path.rename

        def fail(path, dest):
            if dest == self.target / "aura-board" and path.parent.name.startswith(
                ".install-aura-"
            ):
                raise OSError("simulated upgrade failure")
            return rename(path, dest)

        with (
            patch.object(Path, "rename", fail),
            self.assertRaisesRegex(OSError, "simulated"),
        ):
            install.install(self.target, ["aura", "aura-board"], previous=previous)
        self.assertEqual(install.inventory(self.target), install.inventory(previous))

    def test_alias(self):
        self.target.mkdir()
        (self.target / "aura").symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            install.install(self.target)
        self.assertTrue((self.target / "aura").is_symlink())

    def test_rollback(self):
        self.target.mkdir()
        (self.target / "my-older-skill").mkdir()
        rename = Path.rename

        def fail(path, dest):
            if dest == self.target / "aura-board":
                raise OSError("simulated failure")
            return rename(path, dest)

        with (
            patch.object(Path, "rename", fail),
            self.assertRaisesRegex(OSError, "simulated"),
        ):
            install.install(self.target, ["aura", "aura-board"])
        self.assertEqual(list(self.target.iterdir()), [self.target / "my-older-skill"])

    def test_codex_home(self):
        env = dict(os.environ, CODEX_HOME=str(self.root))
        subprocess.run(
            [
                sys.executable,
                "-B",
                str(ROOT / "tools/install.py"),
                "--skill",
                "aura-voice",
            ],
            cwd=self.root,
            env=env,
            check=True,
            capture_output=True,
        )
        self.assertTrue((self.root / "skills/aura-voice/SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
