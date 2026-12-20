# Foldline • Working guide

Edition 02 · 11 December 2026 · Fictional two-ink print studio

[See the six-panel proof](proof/board.png) / [Edit the board](board.html) / [Read the illustrated manual](manual.html) / [Try the inks](shop.html)

## Help someone order their first poster

Show an event organizer what the two inks do together before asking for an order. Use the two plates to demonstrate the overlap. Offer a physical sample for the final decision. A visitor should be able to leave with the time and location even if the illustration is covered.

| When | Copy to try | What to preserve |
| --- | --- | --- |
| Introducing the method | Two inks. Three colors. | Show where the third color comes from. |
| Giving a next step | Bring a sketch to Studio 4 on Saturday at 10:30. | Keep the object, location and time together. |
| Explaining a delay | Your prints need another day to dry. Pick them up on Friday after 2 pm. | Explain what changed. Give a new time only once confirmed. |

All logistics here are part of the example. Replace them before real use.

## Place the mark

Use the full [pine signature](art/foldline.svg) on oat for first contact. On dark pine choose the [oat signature](art/foldline-reverse.svg). Keep at least the width of the F’s upright stem free on each side. Use the [compact](art/mark.svg) or [reversed](art/mark-reverse.svg) F beside the name or on returning visits. Preserve proportions.

At a 16 px square, the full signature reduces the name to a smudge. Place the [small cut](art/mark-small.svg) on oat there. Put the full name beside it in live text or the accessible name. Check the [size tests](studies/specimen.html#marks) at normal zoom. The clear space and small-size choice are working rules in this demonstration, subject to production testing.

## Set the inks

| Screen sRGB | Purpose | Check |
| --- | --- | --- |
| Pine `#0C3F32` | Primary ink, text, essential symbols, dark backgrounds | Pine on oat and oat on pine each measure 10.93 to 1. |
| Oat `#FFF5DF` | Paper ground and reversed type | Leave it open around instructions. |
| Coral `#FC5B42` | Decorative petals, large fields and ink effects | At 2.89 to 1 against oat keep it off text, controls and meaningful lines. |

These ratios use opaque pairs and apply to the exact colors. Recheck altered surfaces. Label each ink and keep pressed controls visibly filled. The overlap is a screen simulation. Confirm inks on the actual stock and agree on bleed, finish and registration with the printer.

## Set the line

Use the bundled Latin web fonts and [local declarations](../fonts/fonts.css). The following specimen is for a 1280 px wide page. Use an 8 px spacing unit and anchor the signature, headline and footer to the same left edge. Start with 64 px outer margins at this size. Reflow the line before shrinking the words.

| Role | Family and fallback | Size, weight, leading and tracking |
| --- | --- | --- |
| Invitation | Fraunces, Georgia, serif | 88 px, 560, 0.94, -0.046 em. Italic emphasis at 500. |
| Instructions | DM Sans, Arial, sans-serif | 24 px, 500, 1.45, normal |
| Job labels | IBM Plex Mono, monospace | 18 px, 400, 1.25, normal |

For the phone use the [shop](shop.html) as the size reference. Check 018, 10:30, accents and long words. Verify the actual glyphs and reflow for other scripts. The OFL notices for [Fraunces](../fonts/fraunces-OFL.txt), [DM Sans](../fonts/dm-sans-OFL.txt) and [IBM Plex Mono](../fonts/ibm-plex-mono-OFL.txt) travel with the font files.

## Carry the idea across pieces

- Start with a rounded [petal or full flower](art/flower.svg). Leave a visible overlap at the center. Keep that detail when cropping the outer petals.
- Run the [repeat](art/tile.svg) across a sample back. Use it as a strip on a sign. Omit it behind job numbers. Compare the [flat artwork](flat.html) to the staged print pieces. Both read [one source](objects.js).
- Start the [screen proof](shop.html) with both layers. Fade only the changing layer over 220 ms. Skip the fade for reduced motion.
- On a pickup slip, keep the number in pine. See the correction on page 07 of the [manual](manual.html). Even if coral is available in the master palette, that use breaks the counter brief.

## What governs this edition

The simulated owner supplied the F and three colors. Decision `identity` in [the project record](brand.json) selects 14 project values, including roles, type and motion. `pickup` adds one counter-only value. The legacy blue is an observation without current approval. The script wordmark was declined to preserve quick recognition. Proposed applications and measurements are examples.

Reuse the [project CSS](system/tokens.css) or [typed values](system/tokens.json). Keep the internal review folder separate. For an actual launch, confirm whether a first-time buyer can explain the overlap, proof the paper and verify every event detail.
