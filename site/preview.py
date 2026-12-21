"""Render the public link card as a native browser screenshot."""

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        with browser.new_context(
            offline=True,
            service_workers="block",
            viewport={"width": 1200, "height": 630},
        ) as context:
            page = context.new_page()
            page.goto((ROOT / "site/preview.html").as_uri())
            page.evaluate(
                "async()=>{await document.fonts.ready;await document.images[0].decode()}"
            )
            page.screenshot(path=ROOT / "brand/aura-preview.png")
        browser.close()
