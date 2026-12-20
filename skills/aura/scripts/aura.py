#!/usr/bin/env python3
"""Local brand memory and proof tools. Run with Python 3.10 or newer."""

from __future__ import annotations

import argparse
import shutil
import sys
import unicodedata
import zipfile
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
from records import (
    THRESHOLDS,
    Brand,
    compare,
    contrast,
    css_name,
    digest,
    dump,
    new_record,
    read,
    require,
)

from output import new_folder, save


def inventory(root):
    base = Path(root)
    require(base.is_dir() and not base.is_symlink(), "use an actual folder")
    rows = []
    normalized = set()
    for p in sorted(base.rglob("*")):
        require(not p.is_symlink(), f"unpack symlink before handoff: {p}")
        name = p.relative_to(base).as_posix()
        require(
            not any(part.startswith(".") for part in p.relative_to(base).parts),
            f"review hidden item in handoff: {name}",
        )
        portable = unicodedata.normalize("NFC", name.casefold())
        require(portable not in normalized, f"case collision: {name}")
        require(
            chr(92) not in name and not any(ord(c) < 32 for c in name),
            f"nonportable archive path: {name}",
        )
        normalized.add(portable)
        if p.is_dir():
            continue
        require(p.is_file(), f"special file: {p}")
        rows.append({"path": name, "bytes": p.stat().st_size, "sha256": digest(p)})
    require(rows, "the handoff is empty")
    return {"format": "aura-files/1", "files": rows}


def pack(folder, output):
    """Package an already curated folder. Verify the exact extracted bytes."""
    base = Path(folder).resolve(strict=True)
    require(
        not Path(output).resolve().is_relative_to(base),
        "put the archive outside its input folder",
    )
    expected = inventory(folder)
    with new_folder(output) as tmp:
        archive = tmp / "kit.zip"
        with zipfile.ZipFile(
            archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=7
        ) as z:
            for item in expected["files"]:
                path = item["path"]
                info = zipfile.ZipInfo(path, (1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                with (
                    (base / path).open("rb") as f,
                    z.open(info, "w", force_zip64=item["bytes"] > 2**30) as entry,
                ):
                    shutil.copyfileobj(f, entry)
        with TemporaryDirectory(dir=tmp) as check:
            with zipfile.ZipFile(archive) as z:
                z.extractall(check)
            require(
                inventory(check) == expected, "archive differs from input inventory"
            )
        require(inventory(folder) == expected, "input changed while packing")
        save(tmp / "files.json", dump(expected))
    print(f"{len(expected['files'])} files verified · {output}/kit.zip")


def summary(brand, scope):
    lines = [
        f"# {brand.name}",
        f"Working record · edition {brand.edition} · {scope}",
        "Generated from brand.json. Edit the record and rebuild. Keep this file internal.",
    ]
    for label, info in brand.data["brief"].items():
        if info:
            lines.append("## " + label.capitalize())
            lines.append(
                info if isinstance(info, str) else "\n".join("- " + s for s in info)
            )
    if brand.data["decisions"]:
        lines.append("## Decision history")
        for row in brand.data["decisions"]:
            lines.append(
                f"- {row['on']} · {row['scope']} · **{row['state']}** · {row['note']} ({row['source']})"
            )
    allowed = brand.approved(scope)
    if brand.tokens:
        lines.append("## Current values")
        for name, t in brand.tokens.items():
            lines.append(
                f"- `{name}` · {t['use']} · {dump(brand.resolved[name]).strip().replace(chr(10), ' ')} · "
                f"{t['origin']} ({t['source']}) · {allowed.get(name, 'no approval here')}"
            )
    if brand.assets:
        lines.append("## Asset locations")
        for name, f in brand.assets.items():
            lines.append(f"- {name} · {f['usage']} · {f['location']} · {f['sharing']}")
    if brand.sources:
        lines.append("## Sources")
        for name, f in brand.sources.items():
            lines.append(
                f"- {name} · {f['kind']} · {f['date']} · {f['locator']} {f.get('note', '')}".rstrip()
            )
    return "\n\n".join(lines) + "\n"


def reference(brand, report):
    e = escape
    status = e(report["mode"] + " / " + report["scope"])
    parts = [
        f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(brand.name)} · {status}</title><link rel="stylesheet" href="tokens.css">
<style>
*{{box-sizing:border-box}}body{{margin:0 auto;padding:4% 6% 8%;max-width:80rem;font:100%/1.45 system-ui;color:#282527;background:#faf9f7}}
h1{{font:normal clamp(2rem,7vw,5.8rem)/1 Georgia,serif;margin:1rem 0;letter-spacing:-.045em}}h2{{margin-top:2.5rem;font-size:1.15rem}}
article{{display:grid;grid-template-columns:1fr 1fr;gap:1rem;padding:1rem 0;border-top:1px solid #c5c3bd;align-items:center}}
code,div,span,strong{{overflow-wrap:anywhere}}i{{display:block;width:100%;height:3em;box-shadow:inset 0 0 0 1px #7774}}
small{{display:block;font-size:.88rem;margin:.3rem 0;color:#585350}}.example{{padding:1rem;font-size:1.4rem}}
@media(max-width:560px){{article{{grid-template-columns:1fr}}}}
</style><body><header>{status} · {e(brand.edition)}</header><h1>{e(brand.name)}</h1>
<p>Values in this edition. Local font availability may change specimens. Pair checks cover declared solid sRGB colors only.</p><h2>Roles and values</h2>"""
    ]
    for name, r in report["values"].items():
        tok = brand.tokens[name]
        var = f"var({css_name(name)})"
        kind = tok["type"]
        sample = ""
        if kind == "color":
            sample = f'<i style="background:{var}"></i>'
        if kind == "fontFamily":
            sample = f'<span style="font-family:{var};font-size:1.55em">{e(brand.name)} · 01239</span><br>'
        val = e(dump(r["effective"]).strip())
        chain = " → ".join(r["via"])
        state = "approved here" if r["approval"] else "unapproved"
        parts.append(
            f"<article><div><strong>{e(tok['use'])}</strong><small>{e(chain)} · {r['origin']} · {state}</small></div><div>{sample}<code>{val}</code></div></article>"
        )
    if report["pairs"]:
        parts.append("<h2>Declared pair checks</h2>")
    for pair in report["pairs"]:
        ratio = pair["ratio"]
        result = "Pass" if pair["pass"] else "Review"
        # Numeric precision for display is independent of the test.
        parts.append(f"""<article><div>{e(pair["use"])}<small>{pair["role"]} · {ratio:.4f} to 1 · {result} at {pair["threshold"]} to 1</small></div>
        <div class="example" style="color:var({css_name(pair["fg"])});background:var({css_name(pair["bg"])})">Aa 0123</div></article>""")
    return "\n".join(parts) + "</body></html>\n"


def build(brand, folder, mode, scope):
    dtcg, css, report = brand.export(mode, scope)
    with new_folder(folder) as target:
        save(target / "tokens.json", dump(dtcg))
        save(target / "tokens.css", css)
        save(target / "report.json", dump(report))
        save(target / "reference.html", reference(brand, report))
        if mode == "review":
            save(target / "BRAND.md", summary(brand, scope))
    print(
        f"{mode} · {scope} · {len(report['values'])} tokens · {len(report['pairs'])} declared pair checks · {folder}"
    )
    print(
        f"Excluded {report['excludedTokenCount']} tokens and {report['excludedPairCount']} pairs"
    )
    for row in report["pairs"]:
        if not row["pass"]:
            print(f"Review {row['id']} at {row['ratio']:.4f} to 1")
    if not report["pairs"]:
        print("No contrast pairs tested")


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init", help="Create a new project directory")
    p.add_argument("folder", type=Path)
    p.add_argument("--id", required=True, help="lowercase project slug")
    p.add_argument("--name", required=True)
    p = sub.add_parser("contrast", help="Check one opaque sRGB pair")
    p.add_argument("foreground")
    p.add_argument("background")
    p.add_argument("--role", choices=THRESHOLDS, default="text")
    p = sub.add_parser(
        "inventory", help="List local files or verify against a previous inventory"
    )
    p.add_argument("folder", type=Path)
    p.add_argument("--verify", type=Path)
    p = sub.add_parser(
        "pack", help="zip a curated directory, reopen it and verify all files"
    )
    p.add_argument("folder", type=Path, help="only files selected for delivery")
    p.add_argument(
        "--out",
        required=True,
        type=Path,
        help="new output folder for kit.zip and files.json",
    )
    for cmd, desc in [
        ("check", "Validate memory, approvals and included assets"),
        ("build", "Export tokens and a visual reference"),
        ("diff", "Compare two editions, including resolved aliases"),
        ("audit", "Compare recorded observations with approvals"),
    ]:
        p = sub.add_parser(cmd, help=desc)
        p.add_argument("record", type=Path, help="brand.json")
        p.add_argument("--scope", default="project")
        if cmd == "diff":
            p.add_argument("other", type=Path)
        if cmd == "audit":
            p.add_argument("observations", type=Path)
        if cmd == "build":
            p.add_argument("--mode", choices=("review", "approved"), required=True)
            p.add_argument("--out", required=True, type=Path)
    return parser.parse_args()


def main():
    args = arguments()
    cmd = args.command
    if cmd == "init":
        data = new_record(args.name, args.id)
        Brand(data)
        with new_folder(args.folder) as p:
            save(p / "brand.json", dump(data))
        print(args.folder / "brand.json")
    elif cmd == "pack":
        pack(args.folder, args.out)
    elif cmd == "inventory":
        inv = inventory(args.folder)
        if args.verify:
            require(read(args.verify) == inv, "inventory changed")
            print(f"{len(inv['files'])} files match")
        else:
            print(dump(inv), end="")
    elif cmd == "contrast":
        pair = contrast(args.foreground, args.background, args.role)
        print(dump(pair), end="")
        return 0 if pair["pass"] else 1
    else:
        b = Brand(read(args.record))
        if cmd == "diff":
            print(dump(compare(b, Brand(read(args.other)), args.scope)), end="")
        if cmd == "audit":
            findings = b.audit(read(args.observations), args.scope)
            print(dump(findings), end="")
            return 0 if all(r["status"] == "pass" for r in findings["findings"]) else 1
        if cmd in ("check", "build"):
            b.verify_assets(args.record.parent)
            if cmd == "check":
                for scope in set(b.by_scope) | {args.scope}:
                    b.approved(scope)
                print(
                    f"{b.name} · edition {b.edition} · valid record · {len(b.tokens)} tokens"
                )
                print(f"{len(b.approved(args.scope))} approved in {args.scope}")
                results = b.checks(b.tokens)
                for r in results:
                    print(
                        f"{r['id']} · {r['ratio']:.4f} to 1 · {'pass' if r['pass'] else 'review'}"
                    )
                return 0 if all(r["pass"] for r in results) else 1
            build(b, args.out, args.mode, args.scope)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, TypeError, OverflowError, RecursionError) as e:
        sys.exit(f"Aura: {e}")
