# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.64.0"]
# ///
"""Render the bundled cylinder scene with one or two local designs. No server."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import Error, sync_playwright

APP = Path(__file__).resolve().parents[1] / "assets/wrap/index.html"


def inputs(args):
    if args.demo and args.second:
        raise ValueError("choose either the demo or supplied artwork")
    paths = [] if args.demo else [args.art] + ([args.second] if args.second else [])
    if not args.demo and len(paths) == 1 and args.second_angle:
        raise ValueError("second angle requires a second item")
    if not 35 <= args.size <= 145:
        raise ValueError("mark size must be 35–145 percent")
    if args.kind == "wrap" and args.size != 100:
        raise ValueError("--size applies to a logo only")
    if not re.fullmatch(r"#[a-fA-F0-9]{6}", args.paper):
        raise ValueError("paper must have six hex digits after #")
    for f in paths:
        if not f.is_file() or f.suffix.lower() not in (
            ".png",
            ".jpg",
            ".jpeg",
            ".webp",
            ".svg",
        ):
            raise ValueError(f"Use a local PNG, JPEG, WebP or SVG image: {f}")
    for angle in (args.angle, args.second_angle):
        if abs(angle) > 180:
            raise ValueError("rotation must be between -180 and 180")
    return paths


def control(page, selector, value):
    page.locator(selector).evaluate(
        """(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}""",
        str(value),
    )


def capture(page, selector, path, expected):
    with page.expect_download(timeout=60000) as download:
        page.click(selector)
    download.value.save_as(path)
    with path.open("rb") as fp:
        header = fp.read(24)
    if (
        header[:8] != b"\x89PNG\r\n\x1a\n"
        or struct.unpack(">II", header[16:24]) != expected
    ):
        raise ValueError(f"wrong dimensions in {path.name}")


def render(browser, args, paths, out):
    proof = {
        "format": "aura/wrap/1",
        "ground": args.ground,
        "items": [],
        "note": "Digital presentation. Confirm supplier dimensions and physical samples separately.",
    }
    with browser.new_context(
        offline=True,
        accept_downloads=True,
        service_workers="block",
        reduced_motion="reduce",
        viewport={"width": 1280, "height": 960},
    ) as context:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("requestfailed", lambda r: errors.append(r.url.split("?")[0]))
        page.goto(APP.as_uri())
        page.wait_for_selector("body[data-ready=true]")
        if args.demo and page.text_content("#render-status"):
            raise ValueError("check the bundled example font")
        if len(paths) == 1:
            page.click("#one")
        page.click(f'[data-ground="{args.ground}"]')
        for i in range(len(paths) or 2):
            page.click("#tin-b" if i else "#tin-a")
            angle = args.second_angle if i else args.angle
            record = {"angle": angle}
            if paths:
                f = paths[i]
                payload = f.read_bytes()
                kind = {
                    ".png": "image/png",
                    ".webp": "image/webp",
                    ".svg": "image/svg+xml",
                }.get(f.suffix.lower(), "image/jpeg")
                page.select_option("#kind", args.kind)
                page.locator("#file").set_input_files(
                    {"name": f.name, "mimeType": kind, "buffer": payload}
                )
                page.wait_for_selector(
                    "body[data-upload=ready],body[data-upload=error]"
                )
                if page.locator("body").get_attribute("data-upload") != "ready":
                    raise ValueError(f"artwork did not load: {f.name}")
                control(page, "#paper", args.paper)
                if args.kind == "logo":
                    control(page, "#size", args.size)
                record.update(
                    source=f.name,
                    sha256=hashlib.sha256(payload).hexdigest(),
                    kind=args.kind,
                    paper=args.paper,
                )
                if args.kind == "logo":
                    record.update(size=args.size)
                record["note"] = page.text_content("#art-status")
                print(f.name, record["note"])
            else:
                record["demo"] = page.text_content("#label-name")
            control(page, "#angle", angle)
            page.wait_for_selector("body[data-ready=true]")
            label = f"label-{i + 1}.png"
            capture(page, "#save-label", out / label, (2000, 1000))
            proof["items"].append({**record, "flat": label})
        capture(page, "#save-scene", out / "scene.png", (2250, 1800))
        if errors:
            raise ValueError("Browser reported an error: " + errors[0])
    (out / "proof.json").write_text(
        json.dumps(proof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def run(args):
    paths = inputs(args)
    dest = args.out.absolute()
    if os.path.lexists(dest):
        raise ValueError("choose a new output folder")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with (
        TemporaryDirectory(dir=dest.parent, prefix=".wrap-") as temp,
        sync_playwright() as pw,
    ):
        out = Path(temp) / "scene"
        out.mkdir()
        browser = pw.chromium.launch(headless=True)
        try:
            render(browser, args, paths, out)
        finally:
            browser.close()
        if os.path.lexists(dest):
            raise ValueError("output appeared during render")
        out.rename(dest)
    print(f"Saved scene and {len(paths) or 2} flat proofs in {dest}")


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    primary = p.add_mutually_exclusive_group(required=True)
    primary.add_argument("--art", type=Path, help="one local SVG, PNG, JPEG or WebP")
    primary.add_argument("--demo", action="store_true", help="two fictional tea labels")
    p.add_argument("--second", type=Path, help="second item for a pair")
    p.add_argument("--kind", choices=["logo", "wrap"], default="logo")
    p.add_argument("--paper", default="#fff5df", help="base paper color in opaque sRGB")
    p.add_argument(
        "--size",
        default=100,
        type=int,
        help="mark placement scale in percent, 35 to 145",
    )
    p.add_argument(
        "--angle", default=0, type=int, help="first label in degrees (-180 to 180)"
    )
    p.add_argument("--second-angle", default=0, type=int)
    p.add_argument(
        "--ground", choices=["chalk", "mist", "moss", "apricot"], default="chalk"
    )
    p.add_argument("--out", type=Path, required=True)
    return p


if __name__ == "__main__":
    try:
        run(parser().parse_args())
    except (ValueError, OSError, Error) as err:
        sys.exit(f"Aura: {err}")
