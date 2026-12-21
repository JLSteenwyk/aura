# Credits and materials

Aura was developed with Codex as a companion to Iris, Jacob L. Steenwyk’s scientific plotting skills. The request for comparable visual directions before a new identity is expanded comes from the project owner. The [research notes](RESEARCH.md) distinguish that preference from published evidence.

## Identities

- **Aura.** The [Swatches logo](brand/swatches.svg) fans seven colors around a common pin. [Canopy](brand/canopy.svg) and [Afterglow](brand/afterglow.svg) share the same geometry. The [compact mark](brand/mark.svg) uses four swatches and wider gaps for small placements. Use the [dark](brand/swatches-ink.svg) or [reversed](brand/swatches-reverse.svg) full fan in one color. The [render script](tools/render_identity.py) updates the bundled examples.
- **Foldline.** Fictional printer. The F, original vector devices, signature typeset with Fraunces, fold studies, ink simulation and copy are examples. The [artwork script](tools/foldline_art.py) builds the masters. The [logo proof](skills/aura-logo/assets/proof/index.html) embeds three of those SVGs for local testing. It ships with the Bricolage Grotesque [font notice](skills/aura-logo/assets/proof/bricolage-OFL.txt). Approval records, workshop logistics, alternative businesses, customer circumstances and dates in that case are simulated. A digital simulation cannot certify ink on stock.
- **Overtone.** A fictional listening room. The mark, wave drawing, [stage illustration](examples/overtone/stage.svg), ticket, display studies, record and screen compositions form an original design exercise. The [editor](skills/aura-board/assets/studio/index.html) uses local browser drawing and bundled fonts. No recording, venue booking or live shop is implied.
- **Daymark.** Two fictional tea tins. The [label artwork](skills/aura-mockups/assets/wrap/art.js), [cylinder and lighting model](skills/aura-mockups/assets/wrap/scene.js) and [local editor](skills/aura-mockups/assets/wrap/index.html) were created for Aura. The standalone editor includes the same Bricolage Grotesque file and [license](skills/aura-mockups/assets/wrap/bricolage-OFL.txt). The package details and weights are illustrative.
- **Nightjar.** Fictional bird walks. The poster artwork was developed during this project's earlier direction study. The pocket tickets extend the same artwork to a second size. Event information is illustrative. No direction is selected.
- **Foldline workshop.** The [poster and pass studies](examples/foldline/studies/workshop.html) extend the fictional printer with a roller illustration and a flower derived from its mark. Both are proposals.
- **Tacit Labs.** An independent study of a [public homepage](https://www.tacitlabs.co/) and [article](https://www.tacitlabs.co/blog/announcing-tacit-labs-series-a), observed 20 December 2026 UTC. The kit contains [the observations](examples/website.md) and an illustrative type comparison. Commercial type files, private presentation references and raw captures are excluded. No owner review or endorsement is implied.

## Type

Local web fonts are distributed with the corresponding SIL Open Font License 1.1 notices. The included Latin files cover only part of the scripts and languages a project may need. Inspect real glyphs, fallback and shaping before extending them. Keep the notices with the files. See the [OFL FAQ](https://openfontlicense.org/ofl-faq/).

| Family | Package used for this edition | Included notice |
| --- | --- | --- |
| [Bricolage Grotesque](https://fontsource.org/fonts/bricolage-grotesque/about) | `@fontsource-variable/bricolage-grotesque` 5.3.2 | [Project authors](brand/bricolage-OFL.txt) |
| [Fraunces](https://fontsource.org/fonts/fraunces) | `@fontsource-variable/fraunces` 5.3.2 | [Project authors](examples/fonts/fraunces-OFL.txt) |
| [DM Sans](https://fontsource.org/fonts/dm-sans) | `@fontsource-variable/dm-sans` 5.3.1 | [Project authors](examples/fonts/dm-sans-OFL.txt) |
| [IBM Plex Mono](https://fontsource.org/fonts/ibm-plex-mono) | `@fontsource/ibm-plex-mono` 5.3.2 | [IBM](examples/fonts/ibm-plex-mono-OFL.txt) |

The standalone Board Studio carries its own copies of the four faces with each license beside the matching file. Files added to a saved project by its user have their own usage terms. Check them separately.

## Figure and methods

The [press report](examples/foldline/studies/press.html) uses six simulated print jobs. The [CSV](examples/foldline/studies/proofs.csv) and [plot source](tools/press_figure.py) support inspection of every plotted mark. One second reading is missing. The figures describe only this example. They provide no estimate of a printing process's performance.

The two original SVG layouts were generated in Python 3.12.9 with Matplotlib 3.11.2, seaborn 0.13.2 and pypubfigs 1.2.0, the Python implementation of ggpubfigs. The figure uses the Iris workflow. Aura handles page composition, context and reading sizes. The gallery works without an Iris installation.

- [Steenwyk and Rokas, 2021](https://doi.org/10.1128/MRA.00871-21) describe ggpubfigs palettes and publication themes in *Microbiology Resource Announcements*.
- [Hunter, 2007](https://doi.org/10.1109/MCSE.2007.55) describes Matplotlib in *Computing in Science & Engineering*.
- [Waskom, 2021](https://doi.org/10.21105/joss.03021) describes seaborn in the *Journal of Open Source Software*.

## Production notes

The browser proofs use fresh headless Chromium contexts through Playwright. The PDF was printed from the same editable HTML, then independently rendered and inspected. The reader pages use markdown-it-py. Development libraries are installed separately. See [verification notes](tests/README.md) for what the checks cover.

## License

The [MIT license](LICENSE) applies to Aura’s original code, skills, documentation and fictional examples. The font licenses above and the terms for third-party materials continue to apply. Website observations do not confer rights to third-party artwork or imply an endorsement. For client work, confirm the approved masters and their permitted uses with the owner.
