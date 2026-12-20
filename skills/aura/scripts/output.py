"""Build in a sibling folder and only promote a complete export."""

import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


def save(path, text):
    Path(path).write_text(text, encoding="utf-8")


@contextmanager
def new_folder(output):
    dest = Path(output).absolute()
    if os.path.lexists(dest):
        raise ValueError(f"choose a new output path, {dest} exists")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".aura-", dir=dest.parent) as temporary:
        work = Path(temporary) / "build"
        work.mkdir()
        yield work
        if os.path.lexists(dest):
            raise ValueError(f"output appeared while building, {dest}")
        work.rename(dest)
