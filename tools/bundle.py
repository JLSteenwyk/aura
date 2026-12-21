"""Build and verify the local studio and the smaller skills-only archive."""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
LIST = "tools/contents.txt"
RUNNABLE = {"tools/install.py", "skills/aura/scripts/aura.py"}
EXTRA = {"LICENSE", "INSTALL.md", "tools/install.py"}
ARCHIVES = {"Aura-kit.zip": "Aura", "Aura-skills.zip": "Aura-skills"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def listed_files(root):
    """Only explicitly reviewed paths are eligible. Ignore unrelated local work."""
    root = root.resolve(strict=True)
    listing = root / LIST
    if listing.is_symlink() or listing.resolve() != listing:
        raise ValueError("Use the original contents list")
    names = listing.read_text(encoding="utf-8").splitlines()
    if names != sorted(names) or len(names) != len({n.casefold() for n in names}):
        raise ValueError("Check sort order, duplicate or case-colliding names")
    if not {LIST, "Start-here.html", "skills/aura/SKILL.md", *EXTRA} <= set(names):
        raise ValueError("Incomplete contents list")
    records = {}
    for name in names:
        if not re.fullmatch(r"[.a-zA-Z0-9_/+-]+", name) or any(
            part in ("", ".", "..")
            or (part.startswith(".") and part not in (".gitignore", ".claude-plugin"))
            for part in name.split("/")
        ):
            raise ValueError(f"Invalid relative name {name!r}")
        path = root / name
        if not path.is_file() or path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Missing or redirected input {name}")
        records[name] = digest(path.read_bytes())
    return records


def contents(files, archive):
    return {
        name: checksum
        for name, checksum in files.items()
        if archive == "Aura-kit.zip" or name.startswith("skills/") or name in EXTRA
    }


def write_one(root, files, path):
    prefix = ARCHIVES[path.name]
    expected = {}
    with zipfile.ZipFile(path, "x") as z:
        for name, checksum in files.items():
            body = (root / name).read_bytes()
            if digest(body) != checksum:
                raise ValueError(f"Changed input {name}")
            info = zipfile.ZipInfo(f"{prefix}/{name}", date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o100755 if name in RUNNABLE else 0o100644) << 16
            method = (
                zipfile.ZIP_STORED
                if name.endswith((".webp", ".png", ".woff2", ".zip"))
                else zipfile.ZIP_DEFLATED
            )
            z.writestr(info, body, compress_type=method, compresslevel=9)
            expected[info.filename] = checksum
    with zipfile.ZipFile(path) as z:
        if z.namelist() != list(expected):
            raise ValueError(f"Archive listing differs from source in {path.name}")
        for name, checksum in expected.items():
            if digest(z.read(name)) != checksum:
                raise ValueError(f"Readback differs for {name}")
    return digest(path.read_bytes())


def bundle(out, root=ROOT):
    out = out.expanduser().absolute()
    root = root.resolve(strict=True)
    if os.path.lexists(out):
        raise ValueError("Choose an unused output directory")
    files = listed_files(root)
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent, prefix=".aura-kit-") as tmp:
        stage = Path(tmp) / "verified"
        stage.mkdir()
        lines = []
        for archive in ARCHIVES:
            chosen = contents(files, archive)
            result = write_one(root, chosen, stage / archive)
            lines.append(f"{result}  {archive}\n")
        (stage / "SHA256SUMS").write_text("".join(lines), encoding="utf-8")
        if listed_files(root) != files:
            raise ValueError("Inputs changed during packaging")
        if os.path.lexists(out):
            raise ValueError("Output appeared during packaging")
        stage.rename(out)
    return {name: len(contents(files, name)) for name in ARCHIVES}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path, help="new output directory")
    args = p.parse_args()
    try:
        for archive, count in bundle(args.out).items():
            print(f"Verified {count} files in {args.out / archive}")
    except (ValueError, OSError, zipfile.BadZipFile) as err:
        sys.exit(f"Aura: {err}")
