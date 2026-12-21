# Local tools

Run commands from the main `aura` skill folder. Use absolute paths for project inputs and **new output directories** in the working project. The tools do not replace previous exports. Adapt to the host's available tooling. The examples below assume the shell variable `P` points to the chosen project.

## Check decisions

The local record helper uses Python 3.10+ with the standard library. [Brand memory](memory.md) describes the format. Read `--help` on each command for details.

```sh
python scripts/aura.py check "$P/brand.json"
python scripts/aura.py contrast '#0C3F32' '#FFF5DF' --role text
python scripts/aura.py build "$P/brand.json" --mode review --out "$P/review-01"
python scripts/aura.py build "$P/brand.json" --mode approved --scope counter --out "$P/counter-01"
python scripts/aura.py diff "$P/earlier.json" "$P/brand.json" --scope counter
python scripts/aura.py audit "$P/brand.json" "$P/counter.json" --scope counter
```

The build creates `tokens.json`, `tokens.css`, `reference.html` and `report.json`. Review mode also writes an internal `BRAND.md`. This output is a starting specimen. Author the client-facing rules and artwork separately. `diff` compares the active graph, including changes through aliases, plus affected sections. It does not compare arbitrary rendered files.

Audit inputs have `brand` ID, `edition`, `scope` and a nonempty `observations` list. Each row needs `token` path, `at` locator, `method` of `source`, `computed` or `approximate` and `value` in the declared type and units. `audit` checks those observations only. Exact differences flag possible deviations. Unapproved values and approximate observations stay unverified. Review units, exceptions and applicability before declaring a violation. The check, contrast and audit commands return nonzero for issues. Review builds can include failing pairs.

For handoff, first select permissible files into a clean folder. `pack` includes every file in that folder. It creates `kit.zip` plus `files.json` in a new destination and verifies a clean extraction. Write the inventory **outside** that folder. It rejects hidden files, symbolic links and case collisions and records relative paths, byte counts and SHA-256. Verify the extracted copy against the original manifest. It cannot decide permissions or identify every kind of embedded metadata.

```sh
python scripts/aura.py pack "$P/kit" --out "$P/delivery"
python scripts/aura.py inventory "$P/kit" > "$P/files.json"
python scripts/aura.py inventory "$P/reopened-kit" --verify "$P/files.json"
```

## Observe a public page

Optional browser helpers use `uv run --script` with pinned dependencies. With the user's network policy and available tools, use a fresh headless Playwright context. If Chromium is missing, use `uv run --no-project --with playwright==1.64.0 playwright install chromium --only-shell` where appropriate. In another environment install the script's listed dependencies and invoke with its Python. Follow project-specific browser rules. If unavailable, perform the [evidence checks](evidence.md) manually.

```sh
uv run --script scripts/studio.py observe 'https://example.org/' --out "$P/evidence/home"
```

One public URL per run. No existing browser profile. Do not supply private links containing tokens. This is a normal browser visit, including page resources. It is not a crawler or an isolation boundary for hostile pages. The report contains visible text snippets and page locators. Keep it internal. Open `evidence.html` locally. Choose a role, then follow a measurement to its row. **Locate** outlines the sampled element in the original viewport. Rows outside the crop need a separate look. The two images and `observations.json` preserve the underlying sample grouped by role, language and style. The first sample in any group may differ from its neighbors. Compare individual text nodes before generalizing. Inspect actual text, overlays, `notices`, `glyphFonts` and the saved images. An empty glyph list or unavailable font data is inconclusive. `surfaceHint` can be wrong. `complexSurface` flags some image overlaps and compositing conditions, including false positives. Always inspect the rendered pair.

To compare two page captures, put them under a common folder and build a new index there. This reads the local files without visiting the site again. Keep the relative paths together. Check that each automatic match serves the same job. A homepage title and an article heading may have different roles even when their tags agree. Images, approximate dimensions and SVG paint hints require interpretation.

```sh
uv run --script scripts/studio.py observe 'https://example.org/article' --out "$P/evidence/article"
python scripts/evidence.py "$P/evidence/home" "$P/evidence/article" --out "$P/evidence/index.html"
```

Substitute a real first-party page and article in these commands. URLs saved in the observations omit query strings and fragments. Note any meaningful state or locale separately in a private record.

## From evidence to an editable board

With `aura-board` installed next to `aura`, see [Board Studio](../../aura-board/references/studio.md). Run these examples from the `aura` folder. `P` is an absolute path to the project. The first command reads local evidence, the second renders a project you have prepared, and the third packages separate custom layouts and a master. Each has a different purpose.

```sh
uv run --script ../aura-board/scripts/board.py inspect "$P/evidence/home/observations.json" "$P/evidence/article/observations.json" --out "$P/candidates"
uv run --script ../aura-board/scripts/board.py render "$P/project.json" --out "$P/review"
uv run --script ../aura-board/scripts/board.py gallery "$P/images/proof.json" "$P/board-01/proof.json" --name "Independent study" --out "$P/gallery"
```

Read `candidates.json` for the role, source, headline context and glyphs. Select the values manually and supply permitted artwork. The board and gallery folder each contain a checked viewer and `images.zip`. A project saved by Board Studio can embed original files. Keep that separate from a shareable image export.

## Render

For trusted, locally authored HTML use local files, relative paths and `data-panel` on each independent section. Do not run untrusted input code. External requests are disabled. Keep independent panels unnested. The renderer adds `data-aura-export` to the root HTML element after the page loads. Use `html[data-aura-export]` in CSS for exact artboard sizes or to hide controls outside the artwork. Keep a shared source for the preview and export. A single `data-board` wrapper can define the composite crop. Use `data-zone` on sibling groups that must stay disjoint. For intentionally cropped type only, mark that specific element `data-bleed`. Avoid sticky elements, in-page scrollers, dynamic dates and autoplay animations. Keep meaningful static states under reduced motion.

```sh
uv run --script scripts/studio.py render "$P/board.html" --out "$P/board-01" --width 1440 --scale 2
uv run --script scripts/studio.py render "$P/manual.html" --book --width 1280 --scale 1 --out "$P/book-01"
```

`--width` controls CSS viewport pixels. `--scale` affects PNG density. The tool checks missing resources, common text bounds, marked overlaps and document width. It saves the composite or book, numbered PNGs and `proof.json`. Compare each `pixelSize` with its intended size and read `notices`. Fractional panel edges can admit gutter pixels as a browser rounds the crop outward. Use whole CSS pixel positions and sizes at the export width, choose a compatible scale, then inspect the four edges of each PNG. For print, match the CSS `@page` size to one fixed panel, zero margins and no outer gutters. Set page breaks between sections. The helper checks count and page geometry. Print-style screenshots are not PDF renders. Inspect the actual PDF pages independently, for example with `pdftoppm -png -scale-to 1200 book.pdf page`. See [production](production.md) for visual review.

### Inspect the smallest lettering

Mark critical text with `data-read="headline"` or `data-read="label"`. The browser records the local CSS size and estimates its size on a 360 px wide composite in `readings` within the corresponding panel or frame. It flags headlines under 11 px and labels under 8 px for review. These thresholds are working prompts. A transformed run requires a visual check. Contrast is reported only for simple opaque text on its own solid fill. A null value means inspect the painted result. Mark the text itself, especially when a child uses a different font.

The custom renderer checks stretched image boxes, including on master panels. Use the original proportions or a deliberate fit. New PNG proofs include SHA-256 values and file lengths to catch stale assets during packaging.

## Exact image dimensions

Use `frames` for one finished image or an ordered set. It renders trusted local HTML at each requested width and height. One CSS pixel maps to one output pixel. Keep the existing master and use a separate responsive layout. Start with the original text, artwork and real fonts. Use a short lowercase `data-frame` name with hyphens. Describe each image in `data-alt` or `aria-label` for the handoff.

```html
<!doctype html>
<html lang="en"><meta charset="utf-8"><title>Study</title>
<style>
  body { margin: 0 }
  [data-frame] {
    width: 100vw; height: 100vh; box-sizing: border-box;
    position: relative; overflow: hidden; container-type: size;
  }
  h1 { font: 600 11cqw/1 system-ui; margin: 8cqw }
  @media (orientation: landscape) { h1 { font-size: 9cqw } }
</style>
<section data-frame="cover" data-alt="2026 index cover">
  <h1 data-zone="title">2026 Index</h1>
</section></html>
```

```sh
uv run --script scripts/studio.py frames "$P/layouts.html" --size 1600x2000 --size 1600x900 --out "$P/images"
```

Repeat `--size` for the same sequence at several dimensions. Use separate runs when the number or order changes. A pair has two sibling frames at `--size 1200x1350`. A set of four has four siblings at `--size 1600x900`. Each is its own file. A six-panel board is **one** frame. On a copy of the board with the updated `aura-board/assets/grid.css`, set `<main data-board data-frame="identity">`, keep the six `data-panel` children and adapt their contents using container units. The ordinary `render` command remains available for the original master.

Each size folder holds numbered PNGs. `proof.json` records their order, relative paths, pixel sizes, bytes and descriptions. Add `--max-bytes` with a positive integer to enforce a known per-image limit. The command checks frame geometry, obvious image stretching, unavailable assets, clipped text and overlapping `data-zone` groups. An error leaves the destination uncreated. Inspect every result around 360 px across and at full size. A deliberate `object-fit: cover` crop still needs a person to judge what it hides.

## Optional specialist tools

With the corresponding specialist installed, open its `SKILL.md` for inputs and commands. Each runs independently.

- `aura-directions` embeds matched visual alternatives in a portable review page.
- `aura-logo` compares marks in a local browser and exports a 1× raster proof.
- `aura-board` supplies a six-panel CSS grid for the 1440 px master and separate sized layouts.
- `aura-mockups` curves a flat label around a tin and exports both views.

## Try replacement copy

Use this optional check on trusted, locally authored screen layouts with `data-panel`. It works with the screen layout, without the export attribute. Select a real text element and separately identify the neighbors that need clearance. In a local `trials.json`, give each selector a unique match on its page.

```json
[
  {
    "label": "Long venue name",
    "target": "#ticket .venue",
    "replacement": "Central Printmaking Workshop",
    "maxLines": 1,
    "avoid": ["#ticket .time", "#ticket .stub"]
  }
]
```

```sh
uv run --script scripts/studio.py rehearse "$P/board.html" "$P/trials.json" --width 1280 --out "$P/rehearsal-01"
```

This replaces the selected element's content with plain text in an isolated browser. Select the smallest relevant node to retain other styling. It resets the page before each trial, checks the original and replacement against the specified line limit, clipping ancestors, panel bounds and named neighbors, and saves trial PNGs with `rehearsal.json`. A flagged trial exits 1 and retains the review images. Recheck fixes at the same size. Keep tests out of the deliverable.

It estimates horizontal line counts from text rectangles. It cannot assess kerning, every collision, vertical writing, contrast or actual PowerPoint, Keynote or Slides rendering. Validate native files in the target application.
