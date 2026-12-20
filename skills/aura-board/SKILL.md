---
name: aura-board
description: Compose a six-panel brand board or adapt an existing identity presentation to exact portrait and wide dimensions, with logo, type, palette and real applications.
---

# Aura · Identity board

Make the identity recognizable as a whole and useful panel by panel. Start with one chosen direction or documented brand. Verify whether supplied visual references govern the presentation, the subject or both. Preserve fixed artwork. If the request is collaborative discovery for a new identity, show two or three small visual routes on the same content and wait before building the final board. For an existing brand, proceed with the faithful study. For an independent draft, label the choice as a proposal.

## Give each panel a job

Use a two-column, three-row composition of landscape panels with even neutral gutters when the user wants the six-panel showcase. Choose an editorial sequence that reflects what needs proving.

| Sequence | Reading path |
| --- | --- |
| Application first | Isolated lockup → expressive campaign line → collateral detail → responsive web example → weighted palette → small mark in daily use |
| Standards first | Cover → mark variants and exclusion → type specimen → role-based swatches → poster series → homepage |
| Hybrid | Mark → signature gesture → type and voice → color pairings → physical piece → screen or service moment |

Vary full bleed and empty space, reading distance, light and dark, scale and density. Keep the gutters quiet. Eliminate decorative card frames and repeated presentation chrome unless they belong to the subject. Use the brand's actual words, a working date, product name or clear specimen label. Check that details carry across the ticket, announcement and page.

## Make the proof do work

A type specimen should reveal real words, figures, roles and weights. A palette should show useful combinations and exact known values. A logo study should demonstrate a genuine constraint, such as a reversed icon at small size. A mockup should show a plausible object with correct artwork placement. Test the brand where it has little room as well as where it can be expressive.

Build with editable text and precise logo assets. Use art-directed imagery and preserve original proportions. For the full Aura installation see `aura/references/production.md`. Its renderer can export HTML sections marked `data-panel` as a board and individual images. An equivalent native design tool works independently.

For a precise starting grid, copy [grid.css](assets/grid.css) into the working project. Use a single `<main data-board>` with six direct `<section data-panel="Descriptive label">` children. Set `--mat` to the gutter color. Design each panel in its own container. At `--width 1440 --scale 2` the grid yields a 2880 × 2482 composite and six 1376 × 774 images. Adapt the proportions if the brief requires it.

## Choose the image dimensions

Keep the original master. Include a **1600 × 2000 px** portrait PNG with the board by default. Respect explicit sizes, image counts and master-only requests. For an adaptation of existing work, return just the requested variants and preserve the originals.

| Arrangement | Each PNG | Composition |
| --- | --- | --- |
| Portrait | 1600 × 2000 · 4∶5 | Two columns and three rows. Give a photograph extra width by taking space from its neighbor. Stack swatches if their labels compete. |
| Wide | 1600 × 900 · 16∶9 | Three columns and two rows. Reset the reading order and line breaks. |
| Pair | 1200 × 1350 · 8∶9 | Lead with the overview. Follow with an application or related sheet. Preview both together at 16∶9. |
| Four | 1600 × 900 · 16∶9 | Build four independent images for a two-by-two view. For example, combine the signature and headline, show the object, pair type with color, then show the screen. |

Use the editable art. Shift the focal point, preserve logo and object proportions, and move or combine panels before shrinking text. If only a flattened board exists, fit it intact on a designed ground or work from cleanly separable panels. Avoid stretching and trimming meaningful edges.

For a separate sized layout, add `data-frame="identity"` to the `data-board` element in a copy. The supplied grid fills the viewport and switches to three columns for wide sheets. Compose each child in its own container. In the full suite, `studio.py frames` captures the complete sheet, while `studio.py render` retains the original board and panel workflow. Native artboards at the same final dimensions also work.

## Review the files

Measure the smaller labels at the size someone will actually see them. Include the swatch values themselves. A label that qualifies as large type on the export can become ordinary text in a reduced board. Aim for at least 4.5 to 1 on such labels. Where the color block will not support it, put the label on a quiet adjacent strip and retain the swatch. For textured or photographic backgrounds check the weakest area behind the lettering.

Inspect the composite and any ordered set around 360 px wide. Open individual exports at full size. Confirm each file’s pixel dimensions, byte count and edges. In a browser align the export grid to whole pixels. Correct spills, tiny labels, accidental seams, lost contrast and stale artwork in source. Separate upload images from the editable master, panel proofs and source notes. Label variants by dimensions and number sets in reading order. A visual demonstration cannot establish formal approval.
