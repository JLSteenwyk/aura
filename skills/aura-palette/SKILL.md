---
name: aura-palette
description: Develop a brand color system, tint ramp or functional palette. Test intended text and graphic pairings in context. Use for branded colors, not general scientific chart analysis.
---

# Aura · Palette

Start from color jobs. Retain exact locked values, color space and source. Separate printed or published specifications from sampled raster colors, proposed tints and CSS in use. Do not infer a swatch's importance from pixel area alone.

## Assign roles

Build a surface, primary text, secondary text, action, boundary and accent only where the work needs them. Keep an identity swatch distinct from its use as ink, fill or focus. Anchor any ramp in the supplied value and check perceived order, hue shift and loss of chroma. OKLCH is useful for generating candidates. Check the target gamut and test the actual exported values. Avoid overwriting a fixed swatch to improve a neighboring role.

Show the colors in a real heading, paragraph, action, disabled or selected state as relevant. Test light and dark contexts separately. Reserve space for quiet surfaces. Reusing a campaign accent as both error and primary action can change meaning. Pair state or category with text, shape or pattern.

For a board study, inspect the surfaces behind each swatch label. If a tool introduces pure black or white to preserve contrast, review that utility ink separately from the identity colors. Confirm the site or token value before assigning a name. A useful demonstration shows the action color doing its job on an actual control.

## Measure what touches

For solid opaque sRGB pairs use the unrounded [WCAG contrast calculation](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html). Check 4.5 to 1 for ordinary text, 3 to 1 for qualifying large text (18 pt regular or 14 pt bold) and 3 to 1 for necessary non-text cues against adjacent colors where applicable. Logos and decorative details have different scopes. Explicitly mark untested cases. Composite transparency on the actual layers first. For imagery and gradients inspect the weakest area behind the text across crops, states and breakpoints. A ratio for two endpoints is insufficient.

When a pair fails, show the smallest viable repair. Keep the pink identity block, move the caption to ink, and retest. Do not silently alter a locked palette or promise comprehensive accessibility. For print, label RGB proofs as simulations and request the actual substrate, profile and proof before specifying a conversion.

Deliver weighted swatches, role table, background pairings, intended uses, exceptions, measured outcomes and source values. With the main Aura skill, use `python scripts/aura.py contrast '#112233' '#ffffff'` from its folder or declare pairs in brand memory. For a scientific figure preserve Iris category assignments, axes and redundant cues.
