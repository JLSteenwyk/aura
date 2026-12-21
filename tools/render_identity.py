# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.64.0"]
# ///
"""Keep the standalone tools and browser proofs in sync with the Swatches masters."""

from pathlib import Path
import re
import shutil

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "brand"
STUDIO = ROOT / "skills/aura-board/assets/studio"


def sync_marks():
    shutil.copyfile(BRAND / "mark.svg", STUDIO / "mark.svg")
    symbol = (BRAND / "mark.svg").read_text().strip().split(">", 1)[1]
    symbol = symbol.replace('fill="#241e32"', 'fill="currentColor"')
    inline = '<svg aria-hidden="true" width="36" height="34" viewBox="4 0 584 588">' + symbol
    for asset in ("aura-logo/assets/proof", "aura-mockups/assets/wrap"):
        page = ROOT / "skills" / asset / "index.html"
        html, count = re.subn(
            r'(?<=<div class="stamp">)<svg .*?</svg>(?=Aura</div>)',
            lambda _: inline,
            page.read_text(),
            flags=re.S,
        )
        if count != 1:
            raise ValueError(f"Expected one header logo in {page}")
        page.write_text(html)


def main():
    sync_marks()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        with browser.new_context(
            offline=True, service_workers="block", reduced_motion="reduce",
            viewport={"width": 600, "height": 600},
        ) as context:
            page = context.new_page()
            page.goto((ROOT / "Start-here.html").as_uri())
            page.evaluate("""async () => {
                const mark = document.querySelector('#swatches');
                const preview = mark.cloneNode();
                await preview.decode();
                document.body.replaceChildren(preview);
                preview.style.cssText = 'display:block;width:600px;height:600px;margin:0';
            }""")
            page.screenshot(path=ROOT / ".claude-plugin/icon.png")
            page.set_viewport_size({"width": 1440, "height": 915})
            page.goto((STUDIO / "index.html").as_uri())
            page.wait_for_selector('html[data-ready="true"]')
            page.evaluate("async () => await document.fonts.ready")
            page.screenshot(path=ROOT / "examples/overtone/studio.png")
        browser.close()


if __name__ == "__main__":
    main()
