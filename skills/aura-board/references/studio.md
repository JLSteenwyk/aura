# Board Studio

[Open the local editor](../assets/studio/index.html) in a current browser. The editor works from the extracted folder, without a server. It opens a fictional concert example. Select **Try 3 directions** to compare a wave drawing, an illustrated stage and a graphic ticket. **New** starts a blank study. **Open** accepts a saved `.aura.json`. Save before closing. Undo and imported observations live only in the tab.

## Choose what to make

- **For a known brand**, open its editable project or make a fresh one. Place its own artwork and preserve the supplied copy. A poster and a card are useful only if those encounters fit the brand.
- **For a new brand**, prepare two or three deliberate design systems. Use **Compare → Compare files** and select two or three saved projects together, or use the comparison command below. Use **All** and the letter tabs to inspect them. Rename the options for a reviewer, export their ZIP or open one to continue editing. The same event details must appear in each file. The editor's **Compare** mode and `--set directions` show three compositions of one set of ingredients. These are useful early sketches. Go beyond them when exploring a new identity.
- **For a custom layout**, keep the native source. Use the gallery command below to package its exports without rerendering them.

## In the editor

1. **Content** sets the name, headline, secondary copy, action, credit and physical concept. A line break shapes the headline where the composition allows it. The sound mark belongs to Overtone. Placing a logo or renaming the example removes it.
2. **Palette** sets four swatches in order of ink, paper, accent and tint. A swatch name is editable. The logo background can be the first or second swatch. The second face sets supporting text by default. Enter a complete **Accent word** in the headline to limit that face to the matching word. The first face then sets supporting text. Avoid synthetic substitutes for a documented italic.
3. **Import values** reads saved Aura `observations.json` and resolved `tokens.json`. Expand the headline and artwork clues. Use a captured headline only after checking the wording. Choosing one carries the accent word into the project when available. Inspect the source and role, then select a destination and a color. Look for utility colors and font fallback. Color samples found only on a dialog or possible consent notice are shown later. A face with at most one third of the observed glyphs in each retained page example has a small-share hint. It could still be an intentional accent. Inspect the exact word before deciding. A type name doesn't supply a font license or its bytes. Imported evidence stays outside the saved project.
4. **Artwork** accepts the logo, hero, existing physical mockup, desktop and phone captures and two local font files. Use **Show full artwork** for a transparent plate. Use **Fill the crop** with the focus controls for photography. A supplied capture stands alone if its partner is missing. Inspect tall captures and choose the intended viewport first.
5. Check the preview sizes and **360 px** view. Choose **Pair** or **Four** for a combined 16∶9 preview. Exporting that view gives separate images at their intended sizes. The **Reading check** reports a review estimate for primary text after scaling and selected solid color pairs. The label and headline prompts at 8 and 11 px are heuristics. Zoom in on all supplied images and small mockup text. If the swatches cannot support the lettering, the renderer may add black or white for readability. Inspect these utility inks. A measured pair cannot validate overlays or an entire design.
6. **Save project** embeds all selected files, including the original fonts. Keep it private unless redistribution is cleared. **Export** gives a PNG or a ZIP with rendered images and a local gallery. Inspect the public labels and visible text. A ZIP excludes project JSON, private evidence, font files and history. Extract it before opening `index.html`.

## Make a project in code

Run from the `aura-board` skill folder. Set `P` to an absolute project directory. Use Python 3.10+ with Playwright 1.64.0, or use uv as shown. The CLI uses a fresh offline Chromium context. If the browser is missing, first install it with `uv run --no-project --with playwright==1.64.0 playwright install chromium --only-shell`. Each command writes to a **new** folder.

Here is a complete minimal input for `$P/concert.json`. It renders with the included fonts. Replace all illustrative content for a real assignment.

```json
{
  "format": "aura-board/1",
  "name": "Overtone",
  "headline": "Live at\nthe Lyric",
  "detail": "Friday 18 June  /  8 PM",
  "action": "Get tickets",
  "address": "Overtone Live",
  "display": "Bricolage Grotesque",
  "text": "DM Sans",
  "object": "record",
  "style": "signal",
  "mark": true,
  "seed": 18,
  "colors": [
    {"name":"Ink","hex":"#19182A"},
    {"name":"Paper","hex":"#F8F3E7"},
    {"name":"Vermilion","hex":"#FF502B"},
    {"name":"Iris","hex":"#BCB6FA"}
  ]
}
```

```sh
uv run --script scripts/board.py render "$P/concert.json" --out "$P/board-01"
```

The result includes `images/index.html`, individual PNGs, `images.zip`, `proof.json` with dimensions, checksums and checks, and an editable `project.aura.json`. Open the last one in the editor even if the CLI input referenced external files. For an enforced per-image budget add, for example, `--max-bytes 5000000`. A failed check leaves the destination uncreated. A reading prompt is advisory.

### Optional inputs

A name and headline are required to render. Keep the name within 64 characters, headline within 90, detail within 70, action within 34 and address within 64. Omitted swatches and faces use neutral study defaults. Choose the subject's actual values. Use `#RRGGBB` for four opaque swatches in the order above. If the subject needs different roles, art-direct a custom sheet.

| Property | Meaning |
| --- | --- |
| `style` | `signal` for left-led type and right-hand art, `fold` for a caption under art, `block` for capitals and a vertical split. `seed` is a variation from 1 through 99 for generated art. |
| `display`, `text` | Bundled names are Bricolage Grotesque, DM Sans, Fraunces and IBM Plex Mono. Uploaded faces override the corresponding name. Use the correct cut of a family. |
| `emphasis` | A single word in the headline, such as `"of"`. The second face renders its occurrences. Verify mixed styles and glyphs at full size. |
| `paper`, `object` | `light` or `dark` logo field. `print` for a print and cards, `record` for a sleeve and disc. A supplied `print` image replaces that staged scene. |
| `artFit`, `focus` | `cover` or `contain` for the hero. Each focus pair gives horizontal and vertical percentages of the available crop, from the top left. `[50,0]` centers horizontally and preserves the top. |
| `assets` | Named attachments under the input's own directory. Use relative `path` objects for the CLI or embedded files saved by the editor. Omit unused slots. |

For example, add these properties inside the project object when you have the corresponding authorized files. Use the actual face names. The browser **Open** dialog reads embedded projects only.

```json
{
  "artFit": "contain",
  "focus": {"print":[60,50], "screen":[50,0], "phone":[50,0]},
  "assets": {
    "logo": {"path":"art/signature.svg"},
    "visual": {"path":"art/plate.svg"},
    "print": {"path":"art/still.webp"},
    "screen": {"path":"art/home.png"},
    "phone": {"path":"art/home-small.png"},
    "display": {"path":"fonts/display.woff2","family":"Display name"},
    "text": {"path":"fonts/text.otf","family":"Text name"}
  }
}
```

Use PNG, JPEG, WebP or static self-contained SVG and WOFF2, WOFF, TTF or OTF. Supply outlined logos where exact letterforms matter. An image attachment may include an `alt` string of up to 320 characters. The editor calls this **Public image description**. Include only reviewer-facing content because it travels with the image gallery. Keep images within 50 megapixels and files within 10 MiB each. The saved project including base64 must fit 48 MiB. Only place assets cleared for their intended use.

### Review evidence or compare options

```sh
uv run --script scripts/board.py inspect "$P/home/observations.json" "$P/about/observations.json" --out "$P/values"
uv run --script scripts/board.py compare "$P/a.json" "$P/b.json" --labels "Soundcheck" "House lights" --out "$P/round-01"
```

`inspect` reads one to twelve saved observations or resolved token files and writes `candidates.json`. Read the context, locator, source, viewport, type samples and warnings. Check official assets first. HTML classes and counts alone do not determine a brand rule.

`compare` takes **two or three** different projects with the same name, headline, detail, address and action. A line break may vary. Supply one short, unique label per project. It rejects changed facts and identical rendered options. Deliver the shared comparison and the separate 1200 × 1350 poster-and-card proofs. Retain the lettered editables for the next step. Wait for selection on a new identity unless the user delegated that choice. Render the selected file to continue.

### Choose a set

Pass `--set` to `render`. Only the requested set is exported.

| Set | Files |
| --- | --- |
| `standard` (default) | Portrait, master and six individual panels. |
| `boards` | Portrait, compact, wide, master and six panels. |
| `portrait`, `compact`, `wide` or `master` | One PNG at 1600 × 2000, 1200 × 1350, 1600 × 900 or 2880 × 2482 respectively. |
| `pair` | Two 1200 × 1350 sheets. The first holds the mark, headline, type and swatches. The second holds the physical and digital uses. |
| `four` | Four 1600 × 900 sheets, identity, physical, system and digital. |
| `directions` or `compare` | Three sketches from one project with a shared comparison, or the comparison alone. |
| `campaign`, `object`, `system`, `web`, `overview` or `applications` | One selected detail sheet. |
| `cover` or `ticket` | The flat front or small card used by the illustrated scene. These are visualizations. Confirm dimensions, stock and bleed with the producer before print. |

### Package an authored layout

```sh
uv run --script scripts/board.py gallery "$P/sheets/proof.json" "$P/master/proof.json" --name "Identity study" --note "Independent study with proposed applications." --out "$P/review-01"
```

Use proofs from the companion `aura/scripts/studio.py frames` or `render` commands, in reading order. The files must stay within their proof folders, or under a common explicit `--root` for relocated paths. The gallery uses the existing pixels and accessible descriptions. It checks the supplied dimensions, lengths and fingerprints when available, reopens every image and verifies the ZIP. Retain the original editable layout separately. Review the caption, alt text and public note before sharing.
