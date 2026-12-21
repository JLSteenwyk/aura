---
name: aura-mockups
description: Visualize a brand on physical objects such as packaging, cards, signage or apparel. Use for mockup scenes, production constraints and transferable flat artwork.
---

# Aura · Mockups

Choose two constraints that reveal whether the identity travels, such as a two-ink ticket and a large window, or a soft fabric and a glossy carton. Honor a specified object. Use real dimensions or label the assumed scale. A phone floating beside a business card tells little about whether either works.

## Design the flat piece first

Set the live area, safe area, fold, trim, seams, material, ink count and actual copy. Fit the real mark without warping it in the flat art. Work from a supplier drawing when available. A presentation approximation must not become a production dieline. Use plausible specimen copy with invented claims, addresses, barcodes and dates explicitly identified outside the artwork. Never substitute a decorative code for a working one.

## Stage the object

Pick a camera angle that reveals the relevant surface. Set a physical clue to scale. Use one coherent light direction and distinguish contact shadows from cast shadows. Paper needs an edge and a near-contact shadow. On a cylinder, account for compression toward the sides, surface occlusion and highlights. On fabric the ink follows the folds. For flat surfaces map artwork to the four true corners. A perspective transform changes the view of the object, not the underlying master.

Place exact marks, copy and icons from editable source. If using a generated blank scene, inspect it for false lettering, implausible geometry or extra features before compositing. For clean technical proof a restrained straight-on scene is often more useful than simulated photography. Do not pass a visualization off as a photograph of a manufactured product.

## A straight cylindrical tin

When this object fits the brief, use the bundled [local editor](assets/wrap/index.html) or [render script](scripts/wrap.py). Keep its folder together. From this skill folder, with a local Playwright Chromium installation, substitute the actual art paths and fresh output paths.

```sh
uv run --script scripts/wrap.py --art logo.svg --kind logo --paper '#FFF5DF' --ground moss --out first-look
uv run --script scripts/wrap.py --art first.png --second second.png --kind wrap --second-angle 180 --out seam
```

The second example shows a rear view. Render both fronts first. A full wrap is a 2∶1 field, front centered and seam at the edges. Mismatched proportions add unprinted paper. A mark keeps its own ratio. The tool outputs 2000 × 1000 flat PNGs, a 2250 × 1800 scene and a working record. It retains neither editable lettering nor production specifications in those PNGs. Keep the source beside them. Inspect the outer quarters at several angles. The example art in `assets/wrap/art.js` belongs to fictional Daymark. Use `--demo` only for that example. See `--help` for angles, mark scale and grounds.

## Match the object to the brief

For a listening room, verify the sleeve cover at actual size, then check the same title and time on the small ticket. For a firm handling cases, the working file and correspondence may be more revealing than a bag. Favor an object used in the customer encounter. The optional Board Studio print and record scenes share their flat artwork. Its `print` slot accepts a finished custom still. When a supplied still replaces the illustration, review the actual still against its own source art. The editor cannot replace text baked into a photo.

## Review at two scales

Compare the isolated artwork with the scene. Check reading order, apparent size, edge clearance, fold crossings, ink opacity, registration, surface continuity and objects hiding key text. Enlarge the smallest mark and inspect the tightest corner. Verify functional codes separately at intended size. For packaging, retain supplied required information and flag missing specifications.

Deliver the hero scene, a detail if needed and the flat assets. Name assumptions, omitted production steps and the one test a fabricator should run. With the main Aura skill available, export separate `data-panel` surfaces using `scripts/studio.py render`. Otherwise save independent artboards from the chosen design tool.
