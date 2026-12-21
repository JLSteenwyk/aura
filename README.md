# Aura

[![Aura · 28 agent skills for brand identity](brand/aura-preview.png)](https://jlsteenwyk.com/aura/)

**Aura is a collection of 28 open-source brand design skills for Claude Code, Codex and OpenCode.** Start with a website, a folder of artwork or a single idea. Compare visual directions, build an editable brand board and give your team practical guidelines for using it.

[Explore Aura](https://jlsteenwyk.com/aura/) · [Try Board Studio](https://jlsteenwyk.com/aura/skills/aura-board/assets/studio/) · [Browse the skills](https://jlsteenwyk.com/aura/skills/) · [Download the offline kit](https://github.com/JLSteenwyk/aura/releases/latest)

## Try it in a minute

[Open the Overtone comparison](https://jlsteenwyk.com/aura/skills/aura-board/assets/studio/#overtone). Look at the small tickets first. Which one would you recognize from its poster? Choose **Open B**, change the headline and switch to **Pair** to see the two sheets together. No sign-in or installation is required.

[![Three Overtone posters with matching tickets for one concert](examples/overtone/directions.png)](https://jlsteenwyk.com/aura/work/overtone/)

**Save project** keeps an editable file with the selected originals. **Export** produces PNGs or a ZIP with a local viewer. The browser tools work on your device. Keep editable projects private when they contain restricted artwork or fonts.

## Install

Run the [Skills CLI](https://github.com/vercel-labs/skills) from your project. Choose your assistant and the skills you need.

```sh
npx skills@latest add JLSteenwyk/aura
```

Start a new session. Use `$aura` in Codex, `/aura` for a direct Claude Code installation or ask OpenCode to use the aura skill by name. The project guide and each of the 27 specialists can work independently.

For the Claude Code plugin, use the marketplace command instead.

```text
/plugin install aura --marketplace JLSteenwyk/aura
```

Use `/aura:aura` with the plugin. See the [installation guide](INSTALL.md) for manual setup, updates and removal. To use the browser tools offline, extract the [full kit](https://github.com/JLSteenwyk/aura/releases/latest) and open `Start-here.html`.

## See how it works

| Start with | Try | Look for |
| --- | --- | --- |
| A new idea | [Nightjar](https://jlsteenwyk.com/aura/examples/nightjar/review.html) | Compare three posters and their tickets. Reveal the design notes, ask for a revision or choose a direction. Inspect the [editable artwork](https://jlsteenwyk.com/aura/examples/nightjar/directions.html). |
| An existing mark and two inks | [Print workshop](https://jlsteenwyk.com/aura/examples/foldline/studies/workshop.html) | Compare a roller and a paper flower on matching posters and counter passes. The original mark stays fixed. |
| Some fixed assets | [Foldline](https://jlsteenwyk.com/aura/examples/foldline/board.html) | Change the inks on the [shop page](https://jlsteenwyk.com/aura/examples/foldline/shop.html). Find the same idea on the [flat artwork](https://jlsteenwyk.com/aura/examples/foldline/flat.html) and in the [manual](https://jlsteenwyk.com/aura/examples/foldline/manual.html). |
| A public brand | [Tacit Labs study](examples/website.md) | Compare the glyphs on a homepage and an article at two widths. Decide which conventions still need owner evidence. |

**[Test a small logo](https://jlsteenwyk.com/aura/skills/aura-logo/assets/proof/index.html)**. Check the crease in the two Foldline marks at 16 pixels, then load your own files. Compare the [PNG proof](examples/foldline/studies/mark-proof.png) with the [live signatures](https://jlsteenwyk.com/aura/examples/foldline/studies/specimen.html#marks).

**[Try an object with your own artwork](https://jlsteenwyk.com/aura/skills/aura-mockups/assets/wrap/index.html)**. Turn the Daymark tins to inspect the seam, switch to one tin and try a logo. You can open [the scene](examples/daymark/scene.png) or download the [first](examples/daymark/label-1.png) and [second](examples/daymark/label-2.png) labels as input examples. The editor works inside the standalone `aura-mockups` folder too.

Nightjar, Foldline, Overtone and Daymark are fictional. Tacit Labs is an independent, dated study. The [credits](CREDITS.md) identify the sources and limits of each example.

Find the [12-page brand manual](output/pdf/Foldline.pdf), [interactive examples](https://jlsteenwyk.com/aura/#work) and [research notes](RESEARCH.md).

## Use the skills

Open the [brief builder](https://jlsteenwyk.com/aura/Start-here.html#brief) or use the extracted kit offline. Choose a starting point and output. For a website, specify whether it is the subject, creative inspiration or a layout reference, then paste the generated prompt into a conversation with the skills available. The builder keeps drafts only in the current page. Attach files or name their project folder in that conversation.

If the skills are already installed, start a new session and type `$aura` in Codex. Otherwise, follow the [installation guide](INSTALL.md). At the Aura root the local installer takes two commands.

```sh
python3 tools/install.py --dry-run
python3 tools/install.py
```

Pick a single specialist with `--skill aura-board` or copy any skill folder intact. For a direct Claude Code installation, use `/aura`. To try the full kit as a local [Claude Code plugin](https://code.claude.com/docs/en/plugins), launch `claude --plugin-dir "/path/to/Aura"` and use `/aura:aura` or `/aura:aura-board`. Use one installation path per host. No hosted plugin or external account is required to browse the examples.

## A website to an identity page

1. Ask `$aura-extract` to identify the subject, inspect the page and document actual type, colors and artwork. The [evidence workflow](skills/aura/references/evidence.md) keeps positions and examples alongside the findings.
2. Choose **New** in Board Studio. Import the saved observations or resolved tokens under **Palette**. Assign a color after checking its source. Place the original logo, permitted fonts and relevant images under **Artwork**. The assistant can also construct this [project directly](skills/aura-board/references/studio.md).
3. Ask `$aura-board` to carry one distinctive idea into a physical and a digital encounter. For a custom object or layout, author it in its native format and package the finished PNGs in an offline viewer. For a new identity, compare the options before selecting a direction.

## Image dimensions

For boards, the [brief builder](Start-here.html#brief) keeps an editable master and adds a 1600 × 2000 px portrait image by default. Choose a wide sheet at 1600 × 900, a pair at 1200 × 1350 each, four images at 1600 × 900 each, or the master alone. You can also specify custom pixel dimensions directly. The [local renderer](skills/aura/references/tools.md#exact-image-dimensions) checks the final image sizes.

## Three starting prompts

**Start fresh**

> $aura I'm opening a neighborhood print shop. Interview me one question at a time. Show me two or three different identities on the same invitation and pickup slip. Wait for my choice before making the board, guidelines and book.

**Keep the existing identity**

> $aura Work from my logo, old guide and current site. Keep the logo intact. The other company's board is a layout reference. Show me any conflicts, then make a six-panel board and a practical guide for a new designer.

**Study a public site**

> $aura-extract Study https://www.tacitlabs.co/ and an article from the same site on desktop and phone. Check the rendered fonts. Cite observations, separate inferences and flag gaps. Stop after the study.

For a new identity, Aura presents two or three comparable visual directions and pauses for a choice. A known identity can go directly to the requested piece. A direction choice authorizes only the agreed work. The user can explicitly delegate selection for a proposed first draft.

## Choose the deliverable

| Need | Ask for | Inspect a finished example |
| --- | --- | --- |
| Show the look | `$aura-board` | [Six-panel PNG](examples/foldline/proof/board.png), separate panels and [editable layout](https://jlsteenwyk.com/aura/examples/foldline/board.html) |
| Help someone use it | `$aura-guidelines` | [Working guide](examples/foldline/guidelines.md), [CSS](examples/foldline/system/tokens.css) and [visual reference](https://jlsteenwyk.com/aura/examples/foldline/system/reference.html) |
| Teach the system | `$aura-book` | [Editable manual](https://jlsteenwyk.com/aura/examples/foldline/manual.html) and [12-page digital PDF](output/pdf/Foldline.pdf) |
| Produce all three | `$aura` with “all three” | One brief, shared masters and the three outputs above |
| Apply an established system | One of the [specialists](https://jlsteenwyk.com/aura/skills/) | [Campaign](https://jlsteenwyk.com/aura/examples/foldline/studies/campaign.html), [print report with Iris](https://jlsteenwyk.com/aura/examples/foldline/studies/press.html) or [motion study](https://jlsteenwyk.com/aura/examples/foldline/studies/specimen.html#motion) |
| Check a handoff | `$aura-audit` or `$aura-assets` | [Findings](examples/foldline/studies/audit.md), [placement guide](https://jlsteenwyk.com/aura/examples/foldline/handoff/index.html) and [contractor archive](examples/foldline/delivery/kit.zip) |

An open-ended package defaults to a board, a short guide, editable sources and reusable values. A review stays a review. The full book, new logo, campaign and release are separate decisions.

## Return for the next job

Keep one folder per subject. Keep the current record, editable masters, evidence and previous editions there. On the next request, identify the brand and the item you need. Aura can read that local history without a service. An existing project convention works too.

Try the difference between a project decision and an exception. This local example uses Python 3.10+ with no dependencies. Run from the Aura root. Use a new destination each time.

```sh
python3 skills/aura/scripts/aura.py check examples/foldline/brand.json
python3 skills/aura/scripts/aura.py build examples/foldline/brand.json --mode approved --scope counter --out scratch/counter
```

Compare the result with the [project values](examples/foldline/system/tokens.json). The counter inherits 14 project values and adds one. An older campaign blue stays out of both. Review builds include candidates and internal notes. Curate anything leaving the project separately.

## Go deeper

- [Evidence from a website or file set](skills/aura/references/evidence.md) and [choosing a direction](skills/aura/references/direction.md)
- [Brand memory](skills/aura/references/memory.md), [artwork and production](skills/aura/references/production.md) and [local tools](skills/aura/references/tools.md)
- [Working with Iris](skills/aura/references/iris.md) and the [plotting credits](CREDITS.md)
- [Tests, reproduction steps and limits](tests/README.md)

The skills are instructions for a capable assistant. They can work without the optional scripts. A rendered proof requires a renderer. Public website study requires browsing or supplied captures. Final print decisions require the intended production process.

## Contributing and license

Aura is by [Jacob L. Steenwyk](https://jlsteenwyk.com/), creator of [Iris](https://jlsteenwyk.com/iris/). See the [contribution guide](https://github.com/JLSteenwyk/aura/blob/main/CONTRIBUTING.md) and [citation](CITATION.cff).

The [MIT license](LICENSE) covers Aura’s original code, skills, documentation and fictional examples. Fonts retain their own licenses. See [credits](CREDITS.md) for third-party materials and sources.
