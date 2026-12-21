---
name: aura-assets
description: Prepare a branded asset kit with masters, colorways, sizes, formats, rights notes and a checked manifest. Use for logo exports, packaging and delivery.
---

# Aura · Asset kit

Start with the recipient and their actual uses. Identify the active version, source of truth, permitted variants, output sizes, backgrounds and production constraints. Work from a copy or new output folder. Preserve originals and maintain separate folders for each brand.

## Make an intentional kit

Inventory editable masters, approved derivatives, linked files, fonts, images, guidance, licenses and unresolved items. Check asset identity independently of its filename. Two identical names can hide different art. Two different names can be byte-identical. Deduplicate by content only when doing so preserves variant roles, links and credits.

Choose formats for the target. Retain paths in vector marks and preserve an editable lettering source separately when permitted. Show positive, reverse and one-ink applications only when allowed. Avoid a combinatorial pile of speculative sizes. Give each file a purpose, for example `foldline-mark-reverse-32.png` for a specific dark placement. Include an index a recipient can understand without the design tool.

Keep references, browser captures, rejected routes, unpublished material, system files and private metadata out of handoff archives. Public display does not establish permission to redistribute. For unavailable assets, give the authoritative link and acquisition or substitution guidance. Include license notices for bundled fonts. Never silently outline a file someone needs to edit.

## Separate working and presentation files

Open a saved `.aura.json` only as working material. It may contain the full logo, original photography and licensed font bytes. Confirm permission for each before giving the source to someone else. Give a viewer the cleared PNGs, accurate descriptions and a short status note. Check the filenames, visible details and credits too.

For a custom Aura board, the optional sibling `aura-board/scripts/board.py gallery` accepts the exact `proof.json` files from `studio.py frames` and `render`. Use a public-facing name and note, then check the extracted gallery. The tool preserves the PNG bytes and checks available dimensions and digests. Keep the raw observations and unselected studies elsewhere.

## Validate the handoff

Reopen standalone SVGs without project styles. Check intrinsic dimensions, viewBox, external references, color, counters, edge clipping and alpha over contrasting backgrounds. Inspect raster exports at 1×. Verify PDF text, links, page order and placed size when relevant. Check actual effective resolution against supplier requirements before promising print readiness.

List relative paths, format, dimensions where applicable, placement, status, source, rights and content digest. With the main Aura skill, `scripts/aura.py inventory` helps confirm local file integrity. Otherwise create a manifest in the project's format and verify the files against it. A checksum match establishes byte identity only.

Package only the explicitly selected files. The optional `aura/scripts/aura.py pack` command archives an already curated directory, creates a separate file list and reopens a temporary copy. Never point it at an unreviewed project. Extract a copy into a fresh directory, check links and open the primary item offline. Record external dependencies. Return the verified kit, index and any exclusions. Sending it to others is a separate action.
