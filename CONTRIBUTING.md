# Contributing to Aura

A useful change starts with a specific design decision. Include a short brief, what you expected, what happened and how someone else can check it. For visual changes, show the intended reading size alongside the full result.

## Where to edit

- Edit instructions in `skills/<name>/SKILL.md`. Each skill should still work when installed alone. Update its agent metadata when the name or purpose changes.
- Keep the examples and prompts in `docs/catalog.js` aligned with the skills. Public pages use the same prompts and instructions as the offline kit.
- Edit Markdown first and regenerate the reading edition with `python -B tools/build_readers.py`. The [public site](site/README.md) has a separate build.
- Add any new distributable files to `tools/contents.txt` in sorted order. The smaller package includes the 28 skill directories, installer, license and install guide.

## What to check

Follow [the test guide](tests/README.md). Include the checks you ran and any limits in your pull request. For browser work, test narrow screens, keyboard operation and the actual saved file. Check the data and rendering behind a visual claim. A screenshot alone cannot establish a color standard.

Use fictional inputs or material you have permission to redistribute. Do not include private briefs, client artwork, commercial fonts, personal information or unpublished captures. Explain the license and provenance of new assets in [CREDITS.md](CREDITS.md).

Aura’s original work is distributed under the [MIT license](LICENSE). Third-party font notices stay with the matching files.
