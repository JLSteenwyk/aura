# Tacit Labs • A website study

An independent observation of [tacitlabs.co](https://www.tacitlabs.co/) made on 20 December 2026 UTC. Two first-party pages, two browser widths and no owner-supplied manual in this exercise. This is evidence for a designer reconstructing those surfaces. The brand owner has not reviewed the study.

## One question changes the design

**Should the homepage and article use the same heading style?** The rendered pages give a useful counterexample. The two headings share similar sizes at each width, yet the glyphs and line heights differ.

| Source and role | Rendered typeface | At 1440 × 1000 | At 390 × 844 |
| --- | --- | --- | --- |
| [Homepage](https://www.tacitlabs.co/), first `h1` in the hero | Marcin Antique Standard Book | 22.0 / 28.6 px | 16.1 / 20.9 px |
| [Announcement](https://www.tacitlabs.co/blog/announcing-tacit-labs-series-a), article `h1` | Merlo Original Regular | 22.0 / 30.8 px | 16.1 / 22.5 px |
| Header navigation on both pages, desktop link or phone menu label | Marcin Antique Standard Book | 14.0 / 19.6 px | 12.0 / 16.8 px |

Values show font size / line height in CSS pixels, rounded for reading. In each sample the PostScript name reported by Chromium for those letters supported the family choice. Header text and article title data came from the individual elements. Inspecting the entire header would have mixed the title and date.

## What the images added

- The [home](https://www.tacitlabs.co/) heading uses light `#F8F8EF` over a dark, textured image. Early capture showed a deceptively flat field. The later capture and foreground overlap flag are reasons to examine the local image. A contrast number calculated solely against the ancestor background would be misleading.
- The [article](https://www.tacitlabs.co/blog/announcing-tacit-labs-series-a) title uses dark `#21201F` over a pale field. An editorial image sits below it. Wide screens have a separate section index on the left. The header collapses to a menu on the phone. The two captured surfaces are ordinary public views with reduced motion.
- The unexpanded navigation links illustrate a second trap. Their computed foreground can differ from their painted appearance after blending. Check the actual pixels before calling the header light-on-light.

## What follows

**Working interpretation.** Use a restrained homepage title and a separate serif recipe for this kind of editorial article. Keep the texture in the image and the type easy to find. To produce a faithful study, retain the difference between the two heading roles. Ask for the authoritative artwork and font access before building a production kit. If a substitute is needed, compare line breaks and disclose the change.

**Still open.** Component breakpoints between these widths, a formal type scale, authorized logo variants, clearance rules, print colors and reuse rights remain unresolved. A second editorial page or official manual could change the interpretation. This sample says nothing about the approval state of a concept cover.

## Repeat the observation

From the `skills/aura` folder with the optional [browser dependencies](../skills/aura/references/tools.md#observe-a-public-page), set `P` to a fresh local study directory. Each command creates one new output folder.

```sh
uv run --script scripts/studio.py observe 'https://www.tacitlabs.co/' --out "$P/home"
uv run --script scripts/studio.py observe 'https://www.tacitlabs.co/blog/announcing-tacit-labs-series-a' --out "$P/article"
python scripts/evidence.py "$P/home" "$P/article" --out "$P/index.html"
```

Open `index.html`, compare the main headings, then choose the desktop measurement. Use **Locate** to see the text bounds in the screenshot. Switch to navigation to check whether the role is really equivalent. Keep the reports and screenshots internal. Compare the actual images, locators, `glyphFonts`, resolved styles and any notices. The site may have changed. The kit contains no Tacit artwork, captured text archive or commercial font files.
