---
name: aura-logo
description: Design or refine an original brand mark, wordmark or responsive logo family and test it across sizes, backgrounds and production constraints. Preserve locked artwork.
---

# Aura · Logo

Start with the toughest real use. An embroidered chest mark, an app icon, a two-color package and a long bilingual name pose different problems. Check the exact spelling, case and diacritics. Inspect any master paths, type and protected combinations before drawing.

## Choose a construction

For an established mark, place the original vector with its native proportions and permitted colorway. Respect clear space, background rules and approved partner combinations. A raster sample cannot establish exact contours. If no master exists, show a labeled reconstruction only when the task calls for it. Never quietly auto-trace a screenshot and certify the result.

For a new identity, try different organizing ideas in one color before refining. A distinctive letter joint, a useful negative space or a concrete action can carry more meaning than a category pictogram. Compare wordmark alone with symbol plus name. Test whether the name is doing the work. Check the silhouette for unintended forms, then inspect counters, joins, overshoots, weight, optical centering and letter spacing by adjacent pair. Align by apparent edges. Explain any optical departure from geometry.

## Proof before making rules

1. Show the primary mark on light and dark fields. Include a one-ink proof. Reverse the mark deliberately, watching negative spaces fill in. Test the actual smallest use at native size alongside a large version. A digital test might use 16, 24, 32 and 128 CSS pixels, adjusted to the intended use.
2. Name the first size at which a detail, counter or descriptor fails in this proof. Compare a permitted simplification or alternate lockup. Distinguish the observed breakpoint from a proposed minimum. Print, embroidery and vinyl require their own physical tests.
3. Use an internal landmark such as a stem width to propose clearance if none is documented. Show a competing element just outside and just inside it. Never invent a retrospective construction grid.

Return an editable master, appropriate vector exports, transparent raster proofs where needed and a usage strip. Retain a live lettering source separately from outlined distribution artwork when licensing permits. Validate viewBox, tight edges, transparency and a standalone reopen. Note font dependencies, third-party inspiration and unresolved clearance. A visual similarity check cannot establish trademark availability.

## Try an actual small placement

For a square icon or favicon, open [the offline comparison](assets/proof/index.html) or run the [optional helper](scripts/logo_proof.py) with Playwright Chromium. Replace the examples with one or two trusted, self-contained static files. From this skill folder, choose a new output path.

```sh
uv run --script scripts/logo_proof.py full.svg --second compact.svg --size 16 --paper '#FFF5DF' --out proof.png
```

Read the live images at normal zoom. Compare the separate 1× raster and magnification. The test fits the whole input including its padding into a square. The PNG shows raster samples. Identify A and B in the companion notes. Test the deployed placement and density separately. A wide header or tall sign needs its own aspect ratio.
