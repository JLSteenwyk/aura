# How Aura is tested

A good result uses the right evidence, makes a visible choice and survives a real application. A passing script tells us only about the conditions it measures. The examples are here so another designer can challenge the judgment.

## Local checks on 20 December 2026

The complete and skills-only packages were unpacked into fresh directories. Codex CLI 0.179.0 reported all 28 skills enabled with interface metadata in a clean user directory and in the working installation. Claude Code 2.1.345 recognized all 28 in its strict local plugin check. These checks demonstrate discovery and loading of descriptions. Actual routing depends on the request and the host.

The Foldline board and the small-logo raster were rebuilt from an extracted kit. Both matched the supplied PNGs byte for byte on the same system. An additional offline Playwright WebKit 27.2 check covered the front page, mobile skill navigation, all six Nightjar detail views, the Foldline board, manual and guide, the press report and local SVG imports in the two editors. This is a sample on a second engine. It does not predict every browser or device.

## Board Studio checks

- The [editor tests](test_board.py) open a fresh offline browser, load a logo, illustration and face, import evidence, edit a color, undo and redo, save a project, start again and reopen the selected files. They exercise keyboard controls and narrow screens, compare the master's six regions against the individual renderings and inspect the actual browser ZIP contents.
- The comparison window is checked with the full set and an individual study from 320 × 568 to 1440 × 900, including short laptop screens. Editing the labels must produce the same PNG as drawing the full comparison again. Duplicate names keep export disabled until corrected.
- Two and three project comparisons check copy consistency and reject duplicate proofs. The tests confirm a selected file can be reopened separately. A requested byte ceiling, an invalid path or a changed source fingerprint must stop delivery without leaving a partial folder.
- The [custom layout tests](test_studio.py) check stretched images on the master and explicit lettering samples on multiple artboards. Transformed text, gradient grounds and photos still require inspection. The optional accessibility run covers the editor, project comparison, export controls and viewer.
- The [installer tests](test_install.py) exercise a verified upgrade, local edits, an interrupted update and readback. They use disposable copies only.

Manual checks included a 360 px review of the demo, a second identity with a supplied lockup, mixed headline and separate desktop and phone screenshots, and packaging existing exports from four independent website studies. The first desktop placement cropped the leading characters on a wide capture. The revised version gives each device its own space and preserves the capture's width. The 33 source PNGs used to check gallery packaging remain outside the kit.

## Five independent trials

These were formative AI trials with isolated inputs, separate from the authoring conversation. They test how another assistant interpreted the skill and the files it received. They cannot measure customer outcomes, taste or future automatic skill activation.

| Starting material | What happened | What to watch next |
| --- | --- | --- |
| A fictional print workshop, existing logo and resolved tokens. Only `aura-board` available. | The [two resulting studies](../examples/foldline/studies/workshop.html) preserved the original artwork and workshop copy. The assistant drew a roller and a folded-edge flower, tested them on passes and stopped for selection. | Rehearse real production limits before calling the proposal printable. |
| A new intergenerational workshop, locked navy wordmark, a coffee roaster's guide admired for its captions. Only `aura` available. | The assistant kept the wordmark, treated the guide as presentation inspiration, asked one decision-changing question and stopped. | Continue the interview with a different answer. The next question should change. |
| Twelve short briefs and skill descriptions, including a generic file rename and a data-only scatter plot. | The proposed routes distinguished faithful extraction, audit, critique, new design, small applications, guide and book. Both unrelated tasks were left outside Aura. | This was a routing judgment by an assistant. Check the host's actual skill selection separately. |
| Foldline source files, the four counter observations and a request for CSS without internal history. | The audit isolated one exact correction. The assistant kept the approximate image and archive color unverified. Its CSS matched a separate scoped build byte for byte. Input files stayed unchanged. | Try the same observation in a different scope. Absence of approval is insufficient evidence of a rule violation. |
| Foldline logo, artwork, colors and fonts, with just `aura-board` available. | A six-panel editable board and separate images were produced. A swatch label on the accent color became risky at reduced size, about 3.79 to 1. The skill now calls for a check at reading size and a quiet label area. | A big export can conceal a fragile decision. Repeat with different content and a different visual style. |

The portfolio board is a separate authored example. The [evidence study](../examples/website.md) documents another real finding. A fast screenshot of a live homepage missed a late background. The observer now waits within a time limit and flags some compositing risks. A separate export check caught fractional panel edges that admitted a strip of the gutter. The renderer records actual PNG dimensions and warns when an edge lands between pixels. The final check remains visual.

## Run locally

Use a disposable copy of the full kit and Python 3.12. From its root, create an isolated environment. Dependencies support development and browser checks. The skills themselves are plain files.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r tests/requirements.txt
python -m playwright install chromium --only-shell
python -B tools/build_readers.py --check
python -B tools/check_collection.py
python -B -m unittest discover -s tests -v
```

The browser tests use headless Chromium with fresh contexts, local files and an ephemeral loopback fixture. They do not visit Tacit Labs. For the optional automated accessibility scan, point `AURA_AXE` to a trusted local `axe.min.js`. Development used axe-core 4.14.1. Automated checks sample specific rendered states. They do not certify accessibility.

- **Decisions and output.** The record tests cover typed values, scope, alias chains, stale selections, owner evidence, changed artwork, malformed observations, proof differences, exact contrast thresholds, safe output folders and a reopened handoff.
- **Browser proofs.** The render tests exercise sizes, clipping, named collisions, missing assets, actual font use, offline rendering and page-count checks. The studio tests interact with prompts and examples at several widths.
- **Image dimensions.** The exact-size exporter renders a six-panel sheet and a second image at three common sizes and a custom width. Tests reopen each PNG, compare dimensions and bytes, and verify that a bad second size, stretched asset or exceeded byte limit leaves no partial output. The brief builder keeps a different size choice for each starting point and hides it when the request excludes a board.
- **Scientific figure.** Tests invert the scale on both SVGs and recover the values of all 11 plotted observations. They check shapes, row labels, units, the absent second measurement, the table and caption against the CSV.
- **Direction review.** Checks keep the recommendation hidden initially and notes bound to the right artwork after reordering. An undecided or revision-only response must never become a direction selection.
- **Small logos.** The alternate Foldline F leaves a completely open pixel in the crease at 16 px. The test samples it and checks each alpha value in six magnifications. It also tries single and paired inputs, replacement, recovery and offline export.
- **Mockups.** The cylinder trial maps a banded test image to known angles and measures the color reaching the center. It checks the visible-half guide, aspect-ratio warnings, SVG placement, recovery after a malformed file and whether the two flat labels survive a PNG round trip.
- **Distribution.** The collection checks compare skills with gallery entries, follow local links and verify the example exports. Installer tests run in temporary directories. Validate Claude Code metadata locally with `claude plugin validate . --strict` if available. See the [public site checks](https://github.com/JLSteenwyk/aura/blob/main/site/README.md) for the separate browser and metadata tests.

## Package a local copy

The [contents list](../tools/contents.txt) is explicit. Review paths there when adding new files. Keep project work outside the kit. A missing input, duplicate name or redirected path stops the build. A new file beside the examples stays out unless added to the list. Content edits inside a listed file are included. Review them before sharing.

```sh
python -B tools/bundle.py --out scratch/edition
```

The command writes `Aura-kit.zip`, `Aura-skills.zip` and `SHA256SUMS` into a new directory. It compares every archived member to the source. The tests also extract the skills-only package into a clean folder, run the installer twice and check all 28 skill directories. The full archive includes the sources and test suite. Neither archive contains the original presentation references or raw website captures.

## Reproduce the artwork

The following commands create new proof directories using the browser environment. They assume the current working directory is the Aura root.

```sh
python skills/aura-directions/scripts/compare.py examples/nightjar/round.json --out scratch/review.html
python skills/aura-logo/scripts/logo_proof.py examples/foldline/art/mark.svg --second examples/foldline/art/mark-small.svg --out scratch/mark-proof.png
python skills/aura-mockups/scripts/wrap.py --demo --out scratch/tins
python skills/aura/scripts/studio.py render examples/foldline/board.html --width 1440 --scale 2 --out scratch/board
python skills/aura/scripts/studio.py render examples/nightjar/directions.html --width 1440 --scale 2 --out scratch/nightjar
python skills/aura/scripts/studio.py render examples/foldline/studies/campaign.html --width 1600 --scale 1 --out scratch/social
python skills/aura/scripts/studio.py render examples/foldline/manual.html --book --width 1280 --scale 1 --out scratch/book
```

For a fresh PDF, use an independent renderer such as `pdftoppm -png -scale-to 1200 scratch/book/book.pdf scratch/book/page`. Read the copy, compare all 12 pages against the source and check type, reading order, links, clipping and scaling. The included edition was visually checked from rasterized PDF pages. It is a screen proof. A physical run or formal accessibility certification needs separate review.

The [counter audit](../examples/foldline/studies/audit.md) and [copy rehearsal](../examples/foldline/studies/slide-test.md) deliberately return 1 on the sample inputs. Keep those cases. Changing a report to silence the finding invalidates the exercise.

These optional development commands **regenerate tracked example files**. Run in a disposable copy with `uv` and the corresponding Chromium build installed. Check the brand asset digests against the saved masters after regeneration. Review differences before updating a record.

```sh
uv run --script tools/render_identity.py
uv run --script tools/foldline_art.py
uv run --script tools/press_figure.py
uv run --script tools/build_readers.py
```

The reader pages are generated from the Markdown in the kit. Edit those sources first. A different browser, platform or font renderer can change rasterization. Compare meaning, layout and actual glyphs alongside file checks.

## Manual review by a second person

Try to break the work in a realistic way. Pick a second brand from a different industry, give only the primary logo and one short brief, and change one decision halfway through. Can the designer show where that change belongs and where it should stop? Then hand the result to someone unfamiliar with the project. Ask them to make the next small piece, find the correct master and explain a constraint in their own words. Record what they actually do. This reader study is a recommendation for future evaluation. It has not been run.
