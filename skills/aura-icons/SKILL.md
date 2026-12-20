---
name: aura-icons
description: Design a branded icon set or pictogram system with a common grid, optical corrections, individual vector files and size proofs.
---

# Aura · Icons

Start from meanings. Write the action or object next to each intended symbol. Identify the two most confusable meanings and solve those first. A set of individually appealing glyphs can still fail as a language.

## Build a common drawing system

Name the native display sizes, baseline, viewBox, optical padding, key shapes, stroke weight, corner treatment, joins and fill policy. A square and a circle with identical bounds can look different in size. Compare mass, internal openings and center of gravity beside each other. For crisp strokes consider the pixel grid at the actual render size. Redraw the small size if reducing the large one collapses a gap.

Design from a common primitive, such as the radius or angled cut of a brand symbol. Keep the metaphor clearer than the decorative reference. Avoid repurposing a protected mark as a navigation glyph. Mirror only symbols whose direction changes with the reading context. Check whether the subject or meaning would change when mirrored.

## Compare in context

Render the full family at native size, enlarged, reversed and inside the intended controls. Test the closest pair with labels hidden as a design check, then restore visible labels where ambiguity matters. Distinguish active, disabled and error states with additional cues. Check necessary strokes against the adjacent surface. The glyph can be smaller than its interactive target.

For an icon-only control give the control an accessible action name. Hide a decorative icon next to an equivalent label from assistive technology. Verify sprite IDs, viewBoxes, references, stroke scaling and edge clipping. A standalone SVG should open without the surrounding CSS.

Deliver named individual SVGs, an optical proof sheet, a map of names to intended meanings, state guidance and source. Include a sprite or component implementation only when useful. Distinguish visual inspection from a test with actual users.
