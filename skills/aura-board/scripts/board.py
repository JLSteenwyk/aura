# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.64.0"]
# ///
"""Board Studio. Use an isolated local browser for projects, evidence and galleries."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import struct
import sys
import zipfile
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import Error, sync_playwright

HERE = Path(__file__).resolve().parent.parent / "assets/studio"
LIMIT = 48 * 1024 * 1024
TYPES = {
    ".png": "image/png",
    ".webp": "image/webp",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".svg": "image/svg+xml",
    ".woff2": "font/woff2",
    ".ttf": "font/ttf",
    ".otf": "font/otf",
    ".woff": "font/woff",
}
SETS = (
    "standard",
    "boards",
    "directions",
    "pair",
    "four",
    "portrait",
    "compact",
    "wide",
    "master",
    "compare",
    "campaign",
    "system",
    "object",
    "web",
    "cover",
    "ticket",
    "applications",
    "overview",
)
SIZE_NAMES = {
    "1600x2000": "Portrait",
    "1200x1350": "Compact",
    "1600x900": "Wide",
    "2880x2482": "Master",
}


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def read(path):
    if path.stat().st_size > LIMIT:
        raise ValueError(f"Input exceeds 48 MiB: {path.name}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise TypeError(f"Expected a JSON object in {path.name}")
    return data


def local(root, path):
    """Keep attachments under the chosen export boundary, including on file://."""
    if not isinstance(path, str) or not path or Path(path).is_absolute():
        raise ValueError("Supply a relative path to a project file.")
    resolved = (root / path).resolve(strict=True)
    if not resolved.is_relative_to(root.resolve(strict=True)) or not resolved.is_file():
        raise ValueError("File must stay inside the project folder.")
    return resolved


def project(src):
    data = read(src)
    total = 0
    if not isinstance(data.get("assets", {}), dict):
        raise TypeError("Use an object of named assets.")
    for slot, asset in data.get("assets", {}).items():
        if not isinstance(asset, dict):
            raise TypeError(f"Check the attachment for {slot}")
        if "path" not in asset:
            continue
        if "data" in asset:
            raise ValueError(f"Supply only one source for {slot}.")
        path = local(src.parent, asset.pop("path"))
        mime = TYPES.get(path.suffix.lower())
        if not mime or mime.startswith("font/") != (slot in ("display", "text")):
            raise ValueError(f"Wrong file type for {slot}")
        count = path.stat().st_size
        total += count
        if count > 10 * 1024 * 1024 or total > LIMIT:
            raise ValueError("Use files up to 10 MiB each in a project up to 48 MiB.")
        asset["data"] = f"data:{mime};base64," + base64.b64encode(
            path.read_bytes()
        ).decode("ascii")
        asset.setdefault("name", path.name)
    if len(dump(data).encode()) > LIMIT:
        raise ValueError("The editable project exceeds 48 MiB.")
    return data


@contextmanager
def output(dest):
    dest = dest.expanduser().absolute()
    if os.path.lexists(dest):
        raise ValueError(f"Choose a new output folder. {dest} exists.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent, prefix=".board-") as tmp:
        stage = Path(tmp) / "export"
        stage.mkdir()
        yield stage
        if os.path.lexists(dest):
            raise ValueError("Destination appeared during rendering.")
        stage.rename(dest)


def check_png(data, expected=None, limit=None):
    if (
        data[:8] != b"\x89PNG\r\n\x1a\n"
        or data[12:16] != b"IHDR"
        or data[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82"
        or len(data) < 45
    ):
        raise ValueError("A selected image is not a complete PNG.")
    dims = struct.unpack(">II", data[16:24])
    if not min(dims) or (expected and tuple(expected) != dims):
        raise ValueError(f"PNG measures {dims}. Expected {expected}.")
    if limit and len(data) > limit:
        raise ValueError(f"PNG exceeds the {limit} byte limit.")
    return dims


def slug(label):
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")[:52] or "image"


def checked_file(path, meta):
    data = path.read_bytes()
    if "bytes" in meta and meta["bytes"] != len(data):
        raise ValueError(f"File length differs from proof for {path.name}")
    if "sha256" in meta and hashlib.sha256(data).hexdigest() != meta["sha256"]:
        raise ValueError(f"File digest differs from proof for {path.name}")
    return data


def selected(paths, root=None):
    """Read explicit frames or a rendered master with numbered panels. No folder crawl."""
    for src in paths:
        folder = src.parent.resolve()
        boundary = root.resolve() if root else folder
        if not folder.is_relative_to(boundary):
            raise ValueError("Put all proof files under --root.")
        data = read(src)
        if "sizes" in data:
            for size, group in data["sizes"].items():
                if not re.fullmatch(r"[1-9][0-9]{0,4}x[1-9][0-9]{0,4}", size):
                    raise ValueError(f"Invalid size in {src.name}")
                expected = list(map(int, size.split("x")))
                frames = group["frames"]
                for frame in frames:
                    if frame["pixelSize"] != expected:
                        raise ValueError("Frame dimensions disagree inside the proof.")
                    name = frame["file"]
                    if not isinstance(name, str) or Path(name).is_absolute():
                        raise ValueError("Use relative image paths.")
                    path = local(boundary, str(folder.relative_to(boundary) / name))
                    label = frame["label"].replace("-", " ").capitalize()
                    title = SIZE_NAMES.get(size, label) if len(frames) == 1 else label
                    yield (
                        title,
                        frame.get("alt") or label,
                        "layout",
                        checked_file(path, frame),
                        expected,
                    )
        elif "panels" in data and "pages" not in data:
            yield (
                "Master",
                "Full identity board",
                "layout",
                checked_file(local(folder, "board.png"), data.get("master", {})),
                data.get("master", {}).get("pixelSize"),
            )
            for i, panel in enumerate(data["panels"], 1):
                if panel["index"] != i:
                    raise ValueError("Panel sequence has changed.")
                path = local(folder, f"panel-{i:02d}.png")
                yield (
                    panel["label"],
                    panel["label"],
                    "panel",
                    checked_file(path, panel),
                    panel["pixelSize"],
                )
        else:
            raise ValueError(f"Use a frames or render proof.json, got {src.name}")


def write_png(folder, meta, data, limit):
    width, height = check_png(data, [meta["width"], meta["height"]], limit)
    dst = folder / meta["file"]
    dst.parent.mkdir(exist_ok=True)
    with dst.open("xb") as f:
        f.write(data)
    return {
        **meta,
        "width": width,
        "height": height,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def custom(args, images):
    files = []
    for i, (title, desc, kind, data, expected) in enumerate(
        selected(args.proofs, args.root), 1
    ):
        w, h = check_png(data, expected, args.max_bytes)
        name = f"{i:02d}-{slug(title)}-{w}x{h}.png"
        meta = {
            "file": ("panels/" if kind == "panel" else "") + name,
            "width": w,
            "height": h,
            "title": title,
            "alt": desc,
            "kind": kind,
        }
        files.append(write_png(images, meta, data, args.max_bytes))
    return files


def required(data):
    if not all(
        isinstance(data.get(k), str) and data[k].strip() for k in ("name", "headline")
    ):
        raise ValueError("Supply a name and headline.")


def render(page, src, out, which, limit):
    data = project(src)
    required(data)
    page.evaluate(
        """async data=>{
      window.runState=AuraProject.use(await AuraProject.prepare(data));
    }""",
        data,
    )
    value = page.evaluate("runState.value")
    (out / "project.aura.json").write_text(dump(value), encoding="utf-8")
    items = page.evaluate("which=>AuraExport.items(which)", which)
    return save_rendered(page, out, items, limit), value["name"]


def compare(page, args, out):
    """Prove distinct art directions at equal scale with invariant content."""
    if not 2 <= len(args.projects) <= 3:
        raise ValueError("Compare two or three projects.")
    labels = [s.strip() for s in args.labels]
    if (
        len(labels) != len(args.projects)
        or len({s.casefold() for s in labels}) != len(labels)
        or any(not 1 <= len(s) <= 32 or not s.isprintable() for s in labels)
    ):
        raise ValueError("Give each project a different label of 1 to 32 characters.")
    page.evaluate("names=>{window.studies=[];window.labels=names}", labels)
    first = {}
    for i, src in enumerate(args.projects):
        data = project(src)
        required(data)
        if not i:
            first = data
        value = page.evaluate(
            """async data=>{
          const state=AuraProject.use(await AuraProject.prepare(data));
          studies.push(state);
          return state.value;
        }""",
            data,
        )
        name = f"{chr(65 + i)}-{slug(labels[i])}.aura.json"
        (out / name).write_text(dump(value), encoding="utf-8")
    files = save_rendered(
        page, out, ["compare"] + ["direction"] * len(labels), args.max_bytes
    )
    if len({row["sha256"] for row in files[1:]}) != len(labels):
        raise ValueError(
            "Two proofs are identical. Change the design before comparing."
        )
    return files, first["name"]


def save_rendered(page, out, items, limit):
    files = []
    for index, kind in enumerate(items):
        row = page.evaluate(
            """async ([id,i])=>{
            const {data,report,meta}=window.studies?
              await AuraExport.study(studies,labels,i):await AuraExport.render(runState,id,i);
            const uri=await new Promise((ok,fail)=>{
                const r=new FileReader();
                r.onload=()=>ok(r.result);
                r.onerror=()=>fail(Error('Failed to encode image'));
                r.readAsDataURL(data);
            });
            return {meta,report,base64:uri.split(',')[1]};
        }""",
            [kind, index],
        )
        body = base64.b64decode(row["base64"], validate=True)
        file = write_png(out / "images", row["meta"], body, limit)
        file["review"] = row["report"]
        files.append(file)
        print(file["file"], f"{len(body):,} bytes", flush=True)
        for message in file["review"]["issues"]:
            print("  Review ·", message)
    return files


def package(page, out, name, note, files):
    if not files:
        raise ValueError("No frames were selected.")
    folder = out / "images"
    public = [
        {k: r[k] for k in ("file", "title", "alt", "kind", "width", "height")}
        for r in files
    ]
    html = page.evaluate(
        "input=>AuraGallery(input)", {"name": name, "note": note, "files": public}
    )
    (folder / "index.html").write_text(html, encoding="utf-8")
    # Catch truncated or unreadable files, and broken relative links before release.
    page.goto((folder / "index.html").as_uri())
    page.evaluate(
        """async expected=>{
      const links=[...document.querySelectorAll('a[data-kind]')];
      if(links.length!==expected.length)throw Error('Gallery count differs');
      for(const link of links){
        link.click();
        const el=document.querySelector('#hero');
        await el.decode();
        const info=expected.find(i=>i.file===link.getAttribute('href'));
        if(!info||el.naturalWidth!==info.width||el.naturalHeight!==info.height||
          document.querySelector('#go').href!==el.src||el.src!==link.href)throw Error('Review '+info?.file);
      }
    }""",
        public,
    )
    paths = ["index.html"] + [row["file"] for row in files]
    with zipfile.ZipFile(
        out / "images.zip", "x", compression=zipfile.ZIP_DEFLATED
    ) as z:
        for path in paths:
            item = zipfile.ZipInfo(path, (1980, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            z.writestr(
                item,
                (folder / path).read_bytes(),
                compress_type=zipfile.ZIP_STORED
                if path.endswith(".png")
                else zipfile.ZIP_DEFLATED,
            )
    with zipfile.ZipFile(out / "images.zip") as z:
        if z.namelist() != paths or any(
            z.read(path) != (folder / path).read_bytes() for path in paths
        ):
            raise ValueError("Archive and verified files differ.")
    proof = {"format": "aura-handoff/1", "root": "images", "files": files}
    (out / "proof.json").write_text(dump(proof), encoding="utf-8")
    print(f"Verified {len(files)} PNGs, the viewer and images.zip.")


def run(args):
    with output(args.out) as out, sync_playwright() as automation:
        browser = automation.chromium.launch(headless=True)
        try:
            with browser.new_context(
                offline=True,
                accept_downloads=False,
                service_workers="block",
                reduced_motion="reduce",
            ) as ctx:
                page = ctx.new_page()
                page.goto((HERE / "index.html").as_uri())
                page.evaluate("async()=>await window.auraReady")
                if args.mode == "inspect":
                    if (
                        len(args.sources) > 12
                        or sum(p.stat().st_size for p in args.sources) > LIMIT
                    ):
                        raise ValueError("Select up to 12 inputs and 48 MiB total.")
                    report = page.evaluate(
                        "sources=>AuraSignals.collect(sources)",
                        [read(p) for p in args.sources],
                    )
                    (out / "candidates.json").write_text(dump(report), encoding="utf-8")
                    print(
                        f"{len(report['colors'])} color and {len(report['families'])} family candidates. Inspect the sources before use."
                    )
                    return
                (out / "images").mkdir()
                if args.mode == "render":
                    files, name = render(
                        page, args.project, out, args.set, args.max_bytes
                    )
                elif args.mode == "compare":
                    files, name = compare(page, args, out)
                else:
                    files, name = custom(args, out / "images"), args.name.strip()
                note = args.note
                if note is None:
                    note = (
                        "Direction studies for review. No direction has been selected."
                        if args.mode == "compare"
                        or getattr(args, "set", "") in ("directions", "compare")
                        else "Independent identity study. The layouts and mockups are proposals."
                    )
                package(page, out, name, note, files)
        finally:
            browser.close()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode", required=True)
    scan = sub.add_parser(
        "inspect", help="compare saved observations or resolved tokens offline"
    )
    scan.add_argument("sources", type=Path, nargs="+")
    make = sub.add_parser("render", help="render one editable board project")
    make.add_argument("project", type=Path)
    make.add_argument("--set", choices=SETS, default="standard")
    gallery = sub.add_parser(
        "gallery",
        help="assemble existing Aura frames or render proofs without redrawing",
    )
    gallery.add_argument("proofs", nargs="+", type=Path)
    gallery.add_argument(
        "--root",
        type=Path,
        help="project boundary for relocated proofs with relative paths",
    )
    gallery.add_argument("--name", required=True)
    studies = sub.add_parser(
        "compare",
        help="review two or three editable directions on a matched poster and card",
    )
    studies.add_argument("projects", type=Path, nargs="+")
    studies.add_argument(
        "--labels",
        nargs="+",
        required=True,
        help="one short direction name per project, in order",
    )
    for cmd in [make, gallery, studies]:
        cmd.add_argument("--note", help="short public note below the gallery")
        cmd.add_argument("--max-bytes", type=int, help="optional maximum per image")
    for cmd in [scan, make, gallery, studies]:
        cmd.add_argument("--out", required=True, type=Path, help="new folder")
    args = cli.parse_args()
    if getattr(args, "max_bytes", None) is not None and args.max_bytes < 1:
        cli.error("Supply a positive byte limit.")
    run(args)
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    try:
        main()
    except (
        Error,
        ValueError,
        OSError,
        KeyError,
        TypeError,
        AttributeError,
        zipfile.BadZipFile,
    ) as e:
        sys.exit(f"Aura Board Studio · {e}")
