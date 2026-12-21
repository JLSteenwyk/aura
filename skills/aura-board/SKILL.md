---
name: aura-board
description: Make, edit or resize an identity page, brand board, six-panel showcase or visual style tile from a website, existing assets or a selected direction. Use for exact PNG layouts, editable Board Studio projects, or packaging a custom board for offline review.
---

# Aura · Identity board

Deliver the actual artwork. A board lets someone recognize a brand at a glance. A cover makes a single opening statement. A guide teaches another person how to make the next piece. Match the request and stop at its intended boundary.

## Decide what can change

- **Existing brand.** Read the nearest relevant brand record, the actual marks and the supplied site or files. Confirm which site is the subject and which references describe layout. Find a specific cue worth carrying through, such as an italic interruption, a product silhouette or a distinctive crop. Preserve exact language, logo proportions, colors and type roles that are documented. Identify your own additions in the notes. Proceed with a faithful study.
- **Partial identity.** Lock the supplied pieces. Name the open decision. When a mark is missing, use an honest typeset name for a study. Ask for an original if fidelity depends on it. Never redraw a definitive mark from memory.
- **New identity or material redesign.** Show **two or three** visual directions using matched real content and the same two applications. State the gain and cost of each, recommend one, then pause for selection **before a complete board**. A user who delegates the choice or asks for an independent finished draft can receive the full proposal now. Keep the unchosen options separate.
- **Adaptation.** Keep the original intact. Work from its layers or cleanly separable panels. If only one flattened image exists, fit it on a deliberate ground. Honor the requested count and sizes.

## Find the idea before the grid

Decide what a customer will recognize and what they need to do. Look at the first and smallest encounters side by side. Derive a graphic move from the subject and make it recur with a change of scale or function. A record groove can become the large poster drawing, then shrink to a ticket edge. A printer can show two real inks overlapping on a proof slip. Write the equivalent for this particular brand.

Cover the name with your hand. If you could swap in a peer's name without changing anything else, revisit the imagery, wording or composition. Remove flourishes that exist only to fill a tile. Alternate quieter areas with one strong visual event. Vary the scale, density, light and use of the edge. Rehearse one difficult crop or long name early.

## Choose a production path

1. **Editable six-panel study.** Open [Board Studio](assets/studio/index.html) locally, or read [the project format and commands](references/studio.md) and use [board.py](scripts/board.py) to build the files yourself. Use this for a lockup, headline, two type roles, four swatches, physical application and screen. Start from a fresh project for a real subject. Load its actual logo, licensed faces, art and relevant captures. The built-in drawings are starting points for exploration. Replace any unrelated device. A supplied application photograph replaces the illustrated scene.
2. **Custom composition.** Choose native artwork or HTML for bespoke pacing, complex typography, exact page reconstruction, unusual panel counts or objects. Start from [grid.css](assets/grid.css) only if appropriate. With Aura installed, use the sibling `aura/scripts/studio.py` and optionally `board.py gallery` to retain the original PNGs in an offline viewer. A single `<main data-board>` with six direct `<section data-panel="Descriptive label">` children at `--width 1440 --scale 2` gives a 2880 × 2482 master plus six 1376 × 774 panels. On a separate sized layout add `data-frame="identity"` and `data-alt`. Use `data-zone` on groups that should stay apart and `data-read="headline"` or `data-read="label"` on critical text.

Do not make the user populate a tool when the inputs are available to you. Preserve the editable source and show the rendered proof. In a mixed request, reuse the same artwork and decisions across the guide, cover and applications.

## Give each panel a job

| Question | Visible proof |
| --- | --- |
| What should I recognize? | Original lockup with deliberate clear space and a ground that preserves its edges. |
| What is being said? | A real headline, precise line breaks and an image or gesture connected to the offer. |
| How does it sound in type? | Identifiable glyphs with role and face labels. Show an accent in its actual word. |
| Which colors work together? | Exact values, useful foregrounds and weight by use. Label proposed names separately from official ones. |
| What can I hold? | A plausible object for this audience, with legible applied art, coherent lighting and believable material. Check the flat art first. |
| What can I do? | A page, transaction, sign or service moment with a real action. Preserve original captures. Distinguish a proposed screen. |

Change the order or subjects when the work calls for it. A service may benefit from a case file and an appointment reminder. A product may lead with its silhouette. Keep internal QA, evidence and process text out of the artwork.

## Choose the dimensions

Keep the master and include one **1600 × 2000** portrait PNG by default. A specific count, size or master-only request takes precedence. Recompose from source.

| Arrangement | Each PNG | Composition |
| --- | --- | --- |
| Portrait | 1600 × 2000 | Two columns by three rows. Give a photograph space by varying the split. |
| Wide | 1600 × 900 | Three columns by two rows. Reconsider the reading order. |
| Pair | 1200 × 1350 | One overview, then an application. Check them together. |
| Four | 1600 × 900 | Signature with headline, physical piece, type with color, digital example. Preview two by two. |

## Inspect and hand over

1. Read the image at about 360 px across before zooming. Check the mark, headline, swatch codes and action. If the accent disappears, simplify its surroundings. If labels crowd, stack them or move them onto a clear strip. Aim for at least 4.5 to 1 contrast on small labels. Inspect the weakest point behind text on imagery.
2. Open the exported files at full size. Check glyphs, registration marks, dates, edges, object perspective, source proportions, clipping and seams. Review any reported warnings, fix the source and render again. Confirm dimensions, ordering and any requested byte ceiling. Inspect a pair or quartet both assembled and separately.
3. Lead with the requested image or comparison, then a viewer and download when useful. Separate editable work, raw assets and private observations from finished images. Note the source, one consequential design choice, any substitutes and any unresolved permission or approval. A study is a proposal until accepted.
