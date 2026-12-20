#!/usr/bin/env python3
"""Install one or more Aura skills locally, preserving any existing edits."""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp

SKILLS = Path(__file__).resolve().parents[1] / "skills"
DEFAULT = Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex")) / "skills"


def relevant(p: Path) -> bool:
    return p.name not in {
        ".DS_Store",
        "__pycache__",
        ".ruff_cache",
    } and p.suffix not in {".pyc", ".pyo"}


def inventory(folder: Path) -> dict[str, str]:
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"Expected a real folder at {folder}")
    files = {}

    def visit(base):
        for entry in sorted(base.iterdir()):
            if not relevant(entry):
                continue
            if entry.is_symlink():
                raise ValueError(f"Can't verify a symbolic link at {entry}")
            if entry.is_dir():
                visit(entry)
            elif entry.is_file():
                files[entry.relative_to(folder).as_posix()] = hashlib.sha256(
                    entry.read_bytes()
                ).hexdigest()
            else:
                raise ValueError(f"Unexpected file type at {entry}")

    visit(folder)
    return files


def available(path):
    found = sorted(
        p.name
        for p in path.iterdir()
        if re.fullmatch(r"aura(?:-[a-z][a-z0-9-]*)?", p.name)
        and (p / "SKILL.md").is_file()
    )
    if not found:
        raise ValueError(f"No Aura skills in {path}")
    return found


def install(dest: Path, names=(), *, source=SKILLS, dry_run=False, previous=None):
    dest = dest.expanduser().absolute()
    all_names = available(source)
    chosen = sorted(set(names or all_names))
    unknown = set(chosen) - set(all_names)
    if unknown:
        raise ValueError("Unknown Aura skill(s) " + ", ".join(sorted(unknown)))
    if os.path.lexists(dest) and not dest.is_dir():
        raise ValueError(f"Expected a skills directory at {dest}")
    if previous is not None:
        previous = previous.expanduser().resolve(strict=True)
        if (
            previous == dest.resolve()
            or dest.resolve() in previous.parents
            or previous in dest.resolve().parents
        ):
            raise ValueError(
                "Use a separate, clean copy of the previous skills folder."
            )
        old_names = set(available(previous))
    pending, existing, conflicts, originals = {}, [], [], {}
    for name in chosen:
        first, target = source / name, dest / name
        manifest = inventory(first)
        if os.path.lexists(target):
            current = inventory(target)
            if current == manifest:
                existing.append(name)
            elif (
                previous is not None
                and name in old_names
                and inventory(previous / name) == current
            ):
                if (
                    first.resolve() == target.resolve()
                    or target.resolve() in first.resolve().parents
                ):
                    raise ValueError(f"Use an independent install folder for {name}.")
                pending[name] = manifest
                originals[name] = current
            else:
                conflicts.append(name)
        elif first.resolve() in target.resolve().parents:
            raise ValueError(f"Cannot install inside the skill itself at {target}")
        else:
            pending[name] = manifest
    if conflicts:
        raise ValueError(
            "Local changes in "
            + ", ".join(conflicts)
            + ". Compare them or use --dest for a separate copy. Nothing was installed."
        )
    if dry_run or not pending:
        return list(pending), existing
    dest.mkdir(parents=True, exist_ok=True)
    finished = []
    with TemporaryDirectory(dir=dest, prefix=".install-aura-") as staging:
        stage = Path(staging)
        for name, manifest in pending.items():
            for location in manifest:
                path = stage / name / location
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source / name / location, path)
            if inventory(stage / name) != manifest:
                raise ValueError(f"Changed during copy: {name}")
        # A permanent backup lives outside skill discovery and on the same volume.
        saved = []
        if originals:
            home = dest.resolve().parent / "aura-backups"
            home.mkdir(exist_ok=True)
            if home.is_symlink() or home.resolve() == dest.resolve():
                raise ValueError(f"Use a separate backup directory at {home}")
            backup = Path(mkdtemp(dir=home, prefix="before-upgrade-"))
            print(f"Preserving prior versions at {backup}")
        try:
            for name, manifest in pending.items():
                final = dest / name
                if name in originals:
                    if inventory(final) != originals[name]:
                        raise ValueError(f"Changed before upgrade: {final}")
                    final.rename(backup / name)
                    saved.append(name)
                    if inventory(backup / name) != originals[name]:
                        raise ValueError(f"Changed during upgrade: {final}")
                if os.path.lexists(final):
                    raise ValueError(f"Destination changed during install: {final}")
                (stage / name).rename(final)
                finished.append(name)
                if inventory(final) != manifest:
                    raise ValueError(f"Verification failed at {final}")
        except BaseException:
            for name in reversed(finished):
                target = dest / name
                try:
                    if (
                        target.is_dir()
                        and not target.is_symlink()
                        and inventory(target) == pending[name]
                    ):
                        target.rename(stage / name)
                except (ValueError, OSError) as err:
                    print(
                        f"Check the changed installation at {target}: {err}",
                        file=sys.stderr,
                    )
            for name in reversed(saved):
                # Never discard an interrupted update or replace a concurrent edit.
                target = dest / name
                try:
                    if not os.path.lexists(target):
                        (backup / name).rename(target)
                except OSError as err:
                    print(f"Could not restore {target}: {err}", file=sys.stderr)
                if os.path.lexists(backup / name):
                    print(f"Original preserved at {backup / name}", file=sys.stderr)
            raise
    return list(pending), existing


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--skill",
        action="append",
        help="Full skill name, such as aura-board. Repeat for more. Default is all.",
    )
    p.add_argument(
        "--dest",
        type=Path,
        default=DEFAULT,
        help="Parent skills directory. Defaults to CODEX_HOME/skills or ~/.codex/skills.",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Check for changes without writing files.",
    )
    p.add_argument(
        "--list", action="store_true", help="Print the available skill names and exit."
    )
    p.add_argument(
        "--upgrade-from",
        type=Path,
        metavar="OLD_SKILLS",
        help="Only replace folders identical to this clean previous skills directory. Keep backups beside the destination.",
    )
    args = p.parse_args()
    try:
        if args.list:
            print("\n".join(available(SKILLS)))
            return 0
        dest = args.dest.expanduser().absolute()
        pending, existing = install(
            dest, args.skill, dry_run=args.dry_run, previous=args.upgrade_from
        )
    except (ValueError, OSError) as error:
        print(f"Aura: {error}", file=sys.stderr)
        return 1
    verb = "Would add" if args.dry_run else "Added and verified"
    if args.upgrade_from:
        verb = (
            "Would install or update"
            if args.dry_run
            else "Installed or updated and verified"
        )
    print(f"{verb} {len(pending)}. Already identical {len(existing)}. Folder {dest}")
    if pending:
        print(", ".join(pending))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
