---
name: aura-directions
description: Design two or three distinct brand concepts, creative territories or style alternatives as comparable visual proofs. Use when a visual direction still needs choosing.
---

# Aura · Creative directions

Turn a subjective choice into a useful comparison. Start from the closest brief, confirmed constraints and intended application. A locked mark stays fixed. If a missing answer would make the alternatives meaningless, ask just that question.

## Run a controlled comparison

Freeze the brand name, headline, essential facts, CTA, canvas, placement, audience and polish. Choose a revealing second size or use, such as a ticket versus a station poster. Establish the decision in advance. “Find the correct door quickly” can favor a different option from “want to keep this print.”

Develop **two or three** distinct premises by default. Sketch them separately before refining a favorite. For each premise, decide what the viewer encounters first, what happens next, what visual device carries it and when that device disappears. Vary at least two structural choices such as hierarchy, image-making method, type structure, geometry or distribution of negative space. A hue change alone belongs in a palette comparison.

For a fictional dusk walk, one route can stage the landscape at twilight, one can turn sound into a graphic signal, and one can invite collecting natural history prints. At pocket size the landscape may need a silhouette, the graphic call may survive intact, and the specimen may need an abbreviated label. Build equivalents for the actual brief.

## Make the difference visible

Describe each proposal as an action the design takes. For a print workshop, a roller shows what a beginner does. A flower made from the logo's folded edge gives the participant a keepsake. Both should carry the same workshop name and time. Try swapping the type or removing the picture. If the premise survives only in its caption, redraw that option.

For editable Board Studio projects, the optional sibling `aura-board/scripts/board.py compare` accepts two or three files and `--labels` in order. It checks the shared copy, renders a poster and small card per project, and keeps the full board for later. See `aura-board/references/studio.md`. The editor also accepts saved projects under **Compare → Compare files**. For another placement or a reviewer who needs notes and a reply draft, use the comparison page below. Avoid treating three built-in layout variations as three finished identities.

## Present the choice

- Deliver real rendered alternatives with neutral labels and the same text in the same role. Use matched scale and equally considered applications. Include the second placement when it would change the recommendation. Keep loose tests visibly distinct from finished mockups.
- Before explaining them, look at the proofs without captions. Note what is read first, which existing cue survives, and what fails under the constraint. For a comparison request give the originals and a side-by-side. Provide useful alt descriptions.
- State each premise in one line, one observed advantage and one cost. Distinguish your design reading from audience evidence. Recommend a direction against the agreed job. For a hybrid request, name a dominant system and test the borrowed element on it.

### Make the comparison portable

For a useful offline review, copy [the input example](assets/round.json) into the working project. Replace its illustrative details and supply the actual PNG, JPEG or WebP proofs beneath that folder. Use two or three entries. The IDs are their order in this file. For one placement, remove `secondary` throughout. The recommendation is optional. From the skill folder use Python 3.10+.

```sh
python scripts/compare.py "$P/round.json" --out "$P/review.html"
```

This embeds the selected files, their metadata and your written assessment in one page. Use only material suitable for the intended reviewer. Check each proof at both scales. Rotate the order and verify that notes follow the artwork. Design notes are hidden initially and still readable in the file. Keep confidential reasoning elsewhere. The page drafts a reply locally. Only the user's actual response can settle the next step.

## Decide what happens next

**Pause for the user's selection before a full board or book** for a new identity. Ask what to carry forward, change or discard. Do not turn a recommendation into approval. If explicitly asked to decide and finish, proceed with a labeled working choice and preserve the alternatives separately. A faithful reconstruction needs no speculative round.
