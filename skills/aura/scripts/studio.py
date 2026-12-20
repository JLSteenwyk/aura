# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.64.0", "pypdf==7.4.2"]
# ///
"""Observe public design evidence or render local boards, sized images and manuals."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import Error, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeout

sys.dont_write_bytecode = True
from evidence import report as visual_report
from records import read

from output import new_folder, save


def script(name):
    return Path(__file__).with_name(name + ".js").read_text(encoding="utf-8")


def manifest(path, obj):
    save(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def public_url(url):
    info = urlsplit(url)
    if (
        info.scheme not in ("http", "https")
        or not info.hostname
        or info.username is not None
        or info.password is not None
    ):
        raise ValueError("supply an HTTP(S) page without credentials")
    return info._replace(query="", fragment="").geturl()


def rendered_fonts(page, samples):
    """CDP can report which glyph fonts Chromium actually used on a text node's parent."""
    session = page.context.new_cdp_session(page)
    try:
        session.send("DOM.enable")
        session.send("CSS.enable")
        root = session.send("DOM.getDocument", {"depth": 0})["root"]["nodeId"]
        for row in samples:
            if not row["example"]:
                continue
            info = session.send(
                "DOM.querySelector", {"nodeId": root, "selector": row["locator"]}
            )
            if not info["nodeId"]:
                continue
            try:
                result = session.send(
                    "CSS.getPlatformFontsForNode", {"nodeId": info["nodeId"]}
                )
                row["glyphFonts"] = result.get("fonts", [])
            except Error:
                row["glyphFonts"] = None
    finally:
        session.detach()


def settle(page, render):
    return page.evaluate(script("settle"), {"render": render, "wait": 9000})


def observe(browser, args, out):
    url = public_url(args.url)
    report = {
        "requested": url,
        "captured": datetime.now(timezone.utc).isoformat(),
        "note": "Observed in fresh Chromium with reduced motion. Samples are leads, not approved standards.",
        "views": {},
    }
    for label, w, h in (("desktop", 1440, 1000), ("phone", 390, 844)):
        with browser.new_context(
            viewport={"width": w, "height": h},
            is_mobile=label == "phone",
            has_touch=label == "phone",
            reduced_motion="reduce",
            accept_downloads=False,
            service_workers="block",
        ) as ctx:
            page = ctx.new_page()
            notices = []
            response = page.goto(args.url, wait_until="domcontentloaded", timeout=45000)
            if response is None or not response.ok:
                raise ValueError(
                    f"cannot view public page, HTTP {response.status if response else 'unknown'}"
                )
            try:
                page.wait_for_load_state("load", timeout=10000)
            except PlaywrightTimeout:
                notices.append("Load timed out. Inspect visible assets and state.")
            ready = settle(page, False)
            if not ready["stable"] or ready["missingImages"] or ready["failedFonts"]:
                notices.append("Incomplete or changing assets. Review the screenshot.")
            page.screenshot(
                path=out / (label + ".png"), animations="disabled", timeout=20000
            )
            view = page.evaluate(script("observe"))
            try:
                rendered_fonts(page, view["samples"])
            except Error:
                notices.append("Some actual fonts unavailable. Check fallbacks.")
            report["views"][label] = {
                "url": public_url(page.url),
                "width": w,
                "height": h,
                "notices": notices,
                **ready,
                **view,
            }
            print(
                label,
                view["title"][:100],
                len(view["samples"]),
                "sampled groups",
                *notices,
            )
    manifest(out / "observations.json", report)
    visual_report([out], out / "evidence.html")


def check_pdf(path, panels):
    from pypdf import PdfReader

    pdf = PdfReader(path)
    if len(pdf.pages) != len(panels):
        raise ValueError(f"expected {len(panels)} pages, found {len(pdf.pages)}")
    pages = []
    for n, (p, panel) in enumerate(zip(pdf.pages, panels), 1):
        w, h = float(p.mediabox.width), float(p.mediabox.height)
        if abs(panel["width"] * 0.75 - w) > 2 or abs(panel["height"] * 0.75 - h) > 2:
            raise ValueError(
                f"page {n}: @page size differs from its panel ({w} × {h} pt)"
            )
        pages.append(
            {
                "page": n,
                "points": [w, h],
                "characters": len((p.extract_text() or "").strip()),
            }
        )
    return pages


def rehearse(page, args, out, failures):
    plans = read(args.trials)
    if not isinstance(plans, list) or not 1 <= len(plans) <= 40:
        raise ValueError("use a list of 1–40 text trials")
    report = {
        "source": args.source.name,
        "width": args.width,
        "note": "Internal copy trials. Only declared neighbors checked. Inspect actual proofs.",
        "trials": [],
    }
    errors = 0
    for i, plan in enumerate(plans, 1):
        if not (
            isinstance(plan, dict)
            and set(plan) == {"label", "target", "replacement", "maxLines", "avoid"}
            and all(
                isinstance(plan[k], str) and plan[k].strip()
                for k in ("target", "label")
            )
            and isinstance(plan["replacement"], str)
            and type(plan["maxLines"]) is int
            and plan["maxLines"] > 0
            and isinstance(plan["avoid"], list)
            and all(isinstance(k, str) and k.strip() for k in plan["avoid"])
        ):
            raise ValueError(
                f"trial {i}: expected label, target, replacement, maxLines and avoid"
            )
        if i > 1:
            # Reset the complete document, including rich text and all sibling positions.
            page.reload(wait_until="load", timeout=35000)
            ready = settle(page, True)
            if not ready["stable"] or ready["missingImages"] or ready["failedFonts"]:
                raise ValueError("page failed to reload cleanly")
        checks = page.evaluate(script("rehearse"), plan)
        frame = page.locator("[data-panel]").nth(checks["index"])
        filename = f"trial-{i:02d}.png"
        frame.screenshot(path=out / filename, animations="disabled")
        if failures:
            raise ValueError("\n".join(dict.fromkeys(failures)))
        row = {**plan, **checks, "image": filename}
        if checks["before"]["issues"] or checks["after"]["issues"]:
            errors += 1
        msg = " | ".join(checks["after"]["issues"]) or "within tested bounds"
        lines = checks["after"]["lines"]
        unit = "line" if lines == 1 else "lines"
        print(f"{i}. {plan['label']} · {lines} {unit} · {msg}")
        report["trials"].append(row)
    report["flagged"] = errors
    manifest(out / "rehearsal.json", report)
    print(f"{errors} of {len(plans)} trials flagged for review")
    return int(bool(errors))


def measure_panel(png, panel, scale):
    if png[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("panel capture is not a PNG")
    actual = struct.unpack(">II", png[16:24])
    panel["pixelSize"] = list(actual)
    panel["bytes"] = len(png)
    panel["sha256"] = hashlib.sha256(png).hexdigest()
    expected = (round(panel["width"] * scale), round(panel["height"] * scale))
    edges = [
        panel["x"],
        panel["y"],
        panel["x"] + panel["width"],
        panel["y"] + panel["height"],
    ]
    fractional = any(
        abs(n - round(n)) > 0.01 for edge in edges for n in (edge, edge * scale)
    )
    if fractional or actual != expected:
        message = f"Panel {panel['index']} · inspect crop edges. Use whole CSS and output pixel bounds."
        if actual != expected:
            message += f" PNG is {actual[0]} × {actual[1]}, expected about {expected[0]} × {expected[1]}."
        return message
    return None


def size_pair(value):
    match = re.fullmatch(
        r"([1-9][0-9]{0,3})\s*[xX×]\s*([1-9][0-9]{0,3})", value.strip()
    )
    if not match:
        raise argparse.ArgumentTypeError("specify final pixels as WIDTHxHEIGHT")
    pair = tuple(map(int, match.groups()))
    if any(n < 160 or n > 8192 for n in pair):
        raise argparse.ArgumentTypeError("use dimensions from 160 to 8192 pixels")
    return pair


def write_frames(page, frames, dest, size, limit):
    """Capture independent, authored layouts without scaling the artwork."""
    dest.mkdir()
    for frame, el in zip(frames, page.locator("[data-frame]").all(), strict=True):
        slug, number = frame["label"], frame["index"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", slug):
            raise ValueError(
                f"Frame {number} needs a short data-frame name like cover-1"
            )
        filename = f"{number:02d}-{slug}.png"
        png = el.screenshot(path=dest / filename, animations="disabled")
        notice = measure_panel(png, frame, 1)
        if notice or tuple(frame["pixelSize"]) != size:
            raise ValueError(notice or f"Unexpected dimensions in {filename}")
        if limit and len(png) > limit:
            raise ValueError(f"{filename} is {len(png)} bytes. The limit is {limit}.")
        frame.update(file=f"{dest.name}/{filename}", bytes=len(png))


def export_sizes(browser, args, out):
    sizes = {}
    order = None
    for size in args.size:
        key = f"{size[0]}x{size[1]}"
        if key in sizes:
            continue
        proof = render(browser, args, out, frame_size=size)
        names = [frame["label"] for frame in proof["frames"]]
        if order is not None and names != order:
            raise ValueError(
                f"Frame order or names changed at {key}. Export different sets separately."
            )
        order = names
        sizes[key] = proof
        print(f"{key} · {len(names)} frames")
    manifest(
        out / "proof.json",
        {
            "source": args.source.name,
            "browser": browser.version,
            "sizes": sizes,
        },
    )


def render(browser, args, out, *, frame_size=None):
    path = args.source.resolve(strict=True)
    if path.suffix.lower() not in (".html", ".htm"):
        raise ValueError("use an authored local HTML page")
    width, height = frame_size or (args.width, 1000)
    scale = 1 if frame_size else args.scale
    if not 160 <= width <= 8192 or not 0.25 <= scale <= 4:
        raise ValueError("width must be 160–8192 and scale .25–4")
    with browser.new_context(
        viewport={"width": width, "height": height},
        reduced_motion="reduce",
        service_workers="block",
        accept_downloads=False,
        offline=True,
        device_scale_factor=scale,
    ) as ctx:
        page = ctx.new_page()
        failures = []
        page.on("pageerror", lambda e: failures.append(str(e)))
        page.on(
            "requestfailed",
            lambda r: failures.append("unavailable: " + r.url.split("?")[0][:220]),
        )

        def local(route):
            if urlsplit(route.request.url).scheme in ("file", "blob", "data"):
                route.continue_()
            else:
                route.abort()

        ctx.route("**/*", local)
        if args.book:
            page.emulate_media(media="print")
        page.goto(path.as_uri(), wait_until="load", timeout=35000)
        # Let one editable page support a gallery and fixed-size production artboards.
        if not getattr(args, "trials", None):
            page.evaluate(
                "document.documentElement.setAttribute('data-aura-export','')"
            )
        ready = settle(page, True)
        if not ready["stable"]:
            failures.append("layout did not settle")
        failures.extend(ready["missingImages"] + ready["failedFonts"])
        if getattr(args, "trials", None):
            if failures:
                raise ValueError("\n".join(dict.fromkeys(failures)))
            return rehearse(page, args, out, failures)
        proof = page.evaluate(script("check"), "frames" if frame_size else "panels")
        failures.extend(proof.pop("errors"))
        if failures:
            raise ValueError("\n".join(dict.fromkeys(failures)))
        panels = proof["panels"]
        for panel in panels:
            for sample in panel.get("readings", []):
                for issue in sample["issues"]:
                    print(f"Review · {panel['label']} · {sample['label']} · {issue}")
        if frame_size:
            write_frames(
                page, panels, out / f"{width}x{height}", frame_size, args.max_bytes
            )
            if failures:
                raise ValueError("\n".join(dict.fromkeys(failures)))
            return {"frames": panels, "loadedFonts": ready["loadedFonts"]}
        proof.update(
            {
                "source": path.name,
                "width": args.width,
                "scale": args.scale,
                "browser": browser.version,
                "loadedFonts": ready["loadedFonts"],
            }
        )
        if args.book:
            page.pdf(
                path=out / "book.pdf",
                prefer_css_page_size=True,
                print_background=True,
                tagged=True,
                outline=True,
            )
            proof["pages"] = check_pdf(out / "book.pdf", panels)
        else:
            board = page.locator("[data-board]")
            if board.count() > 1:
                raise ValueError("use one data-board container")
            if board.count() == 0:
                board = page.locator("body")
            if board.locator("[data-panel]").count() != len(panels):
                raise ValueError("all panels must belong to the board")
            if not board.evaluate("""el => {
              const b=el.getBoundingClientRect();
              return [...el.querySelectorAll('[data-panel]')].every(p=>{
                const r=p.getBoundingClientRect();
                return r.left>=b.left-1 && r.top>=b.top-1 && r.right<=b.right+1 && r.bottom<=b.bottom+1
              })
            }"""):
                raise ValueError("one or more panels extend beyond the capture area")
            composite = board.screenshot(path=out / "board.png", animations="disabled")
            proof["master"] = {
                "pixelSize": list(struct.unpack(">II", composite[16:24])),
                "bytes": len(composite),
                "sha256": hashlib.sha256(composite).hexdigest(),
            }
        proof["notices"] = []
        for i, frame in enumerate(page.locator("[data-panel]").all(), 1):
            png = frame.screenshot(
                path=out / f"panel-{i:02d}.png", animations="disabled"
            )
            notice = measure_panel(png, panels[i - 1], args.scale)
            if notice:
                proof["notices"].append(notice)
                print(notice)
        if failures:
            raise ValueError("\n".join(dict.fromkeys(failures)))
        manifest(out / "proof.json", proof)
        print(f"{len(panels)} panels and {'book.pdf' if args.book else 'board.png'}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode", required=True)
    obs = sub.add_parser(
        "observe", help="inspect a public web page in two isolated views"
    )
    obs.add_argument("url")
    art = sub.add_parser(
        "render", help="render trusted local HTML with external requests disabled"
    )
    art.add_argument("source", type=Path)
    art.add_argument("--width", type=int, default=1600)
    art.add_argument("--scale", type=float, default=2)
    art.add_argument(
        "--book", action="store_true", help="print CSS and PDF instead of a composite"
    )
    frames = sub.add_parser(
        "frames", help="render local data-frame elements at exact sizes"
    )
    frames.add_argument("source", type=Path)
    frames.add_argument(
        "--size",
        type=size_pair,
        required=True,
        action="append",
        help="final WIDTHxHEIGHT in pixels, repeat for multiple sizes",
    )
    frames.add_argument("--max-bytes", type=int, help="optional maximum bytes per PNG")
    frames.set_defaults(book=False)
    fit = sub.add_parser(
        "rehearse", help="try text replacements on local HTML without editing source"
    )
    fit.add_argument("source", type=Path)
    fit.add_argument("trials", type=Path, help="local JSON list of copy trials")
    fit.add_argument("--width", type=int, default=1280)
    fit.set_defaults(book=False, scale=1)
    for cmd in (obs, art, fit, frames):
        cmd.add_argument("--out", type=Path, required=True, help="new directory")
    args = cli.parse_args()
    if getattr(args, "max_bytes", None) is not None and args.max_bytes < 1:
        cli.error("--max-bytes must be positive")
    with new_folder(args.out) as folder, sync_playwright() as automation:
        browser = automation.chromium.launch(headless=True)
        try:
            task = {"observe": observe, "frames": export_sizes}.get(args.mode, render)
            result = task(browser, args, folder)
        finally:
            browser.close()
    print("Wrote", args.out)
    return result or 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (Error, ValueError, OSError) as e:
        sys.exit(f"Aura: {e}")
