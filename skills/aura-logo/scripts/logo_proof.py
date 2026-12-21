# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.64.0"]
# ///
"""Compare one or two supplied logos on a 1× pixel grid. Writes a single PNG."""

from __future__ import annotations

import argparse
import os
import re
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import Error, sync_playwright

APP = Path(__file__).resolve().parents[1] / "assets/proof/index.html"
TYPES = {
    ".svg": "image/svg+xml",
    ".webp": "image/webp",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}


def capture(browser, paths, size, paper, dst):
    if len(paths) not in (1, 2) or not 12 <= size <= 64:
        raise ValueError("Use one or two images and a size from 12 to 64")
    if not re.fullmatch(r"#[A-Fa-f0-9]{6}", paper):
        raise ValueError("Choose an opaque color such as #f8f6ef")
    if dst.suffix.lower() != ".png" or os.path.lexists(dst):
        raise ValueError("Choose a new PNG output path")
    assets = []
    for path in paths:
        mime = TYPES.get(path.suffix.lower())
        if not mime or not path.is_file():
            raise ValueError(f"Expected a local SVG, WebP, PNG or JPEG at {path}")
        assets.append(
            {"name": path.name, "mimeType": mime, "buffer": path.read_bytes()}
        )
    with browser.new_context(
        offline=True,
        service_workers="block",
        accept_downloads=True,
        reduced_motion="reduce",
    ) as context:
        p = context.new_page()
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.goto(APP.as_uri())
        p.wait_for_selector("body[data-ready=true]")
        for slot, file in zip("AB", assets):
            p.locator("#file-" + slot).set_input_files(file)
            p.wait_for_selector("body[data-ready=true]")
            if p.get_attribute("body", "data-result") != "ok":
                raise ValueError(p.text_content("#msg"))
        if p.locator('.card[data-filled="true"]').count() != len(assets):
            raise ValueError("Check supplied marks")
        for selector, value in [("#size", str(size)), ("#color", paper)]:
            p.locator(selector).evaluate(
                "(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}", value
            )
        with p.expect_download() as download:
            p.click("#save")
        with TemporaryDirectory() as tmp:
            proof = Path(tmp) / "proof.png"
            download.value.save_as(proof)
            body = proof.read_bytes()
    if errors:
        raise ValueError(errors[0])
    if body[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", body[16:24]) != (
        1040,
        158 + 356 * len(paths),
    ):
        raise ValueError("Unexpected dimensions in the raster proof")
    dst.parent.mkdir(exist_ok=True, parents=True)
    with dst.open("xb") as file:
        file.write(body)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("--second", type=Path, help="optional comparison artwork")
    p.add_argument(
        "--size", type=int, default=16, help="square in pixels, from 12 to 64"
    )
    p.add_argument("--paper", default="#fff5df", help="background hex color")
    p.add_argument("--out", type=Path, required=True, help="new PNG path")
    args = p.parse_args()
    paths = [args.image] + ([args.second] if args.second else [])
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True)
        try:
            capture(b, paths, args.size, args.paper, args.out)
        finally:
            b.close()
    print(f"Saved 1× raster at {args.size}px on {args.paper} to {args.out}")
    for slot, path in zip("AB", paths):
        print(slot, path.name)


if __name__ == "__main__":
    try:
        main()
    except (Error, ValueError, OSError) as error:
        sys.exit(f"Aura: {error}")
