# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.64.0"]
# ///
"""Run the original parametric drawings in a clean offline canvas."""

import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        with browser.new_context(
            offline=True, service_workers="block", reduced_motion="reduce"
        ) as ctx:
            page = ctx.new_page()
            page.goto((ROOT / "tools/halos.html").as_uri() + "?build")
            icon = page.evaluate(
                "() => makeAura(document.createElement('canvas'),0,600).toDataURL('image/png')"
            )
            (ROOT / ".claude-plugin/icon.png").write_bytes(
                base64.b64decode(icon.split(",", 1)[1])
            )
            for i, name in enumerate(("light", "leaf", "ember")):
                data = page.evaluate(
                    """i=>makeAura(document.createElement("canvas"),i,1320).toDataURL('image/webp',.96)""",
                    i,
                )
                mime, body = data.split(",", 1)
                if mime != "data:image/webp;base64":
                    raise ValueError("WebP output unavailable")
                (ROOT / f"brand/{name}.webp").write_bytes(base64.b64decode(body))
        browser.close()


if __name__ == "__main__":
    main()
