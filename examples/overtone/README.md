# Overtone

A fictional listening room is selling tickets to one show at the Lyric. The visitor sees an announcement, buys a ticket and takes home a record. Can they recognize the same night at each encounter?

[Compare the three editable studies](../../skills/aura-board/assets/studio/index.html#overtone) · [Open the board](../../skills/aura-board/assets/studio/index.html) · [View the portrait PNG](portrait.png)

![Three posters and matching tickets for Live at the Lyric, Friday 18 June at 8 PM. Soundcheck uses vibrating lines, House lights shows a microphone under two lights, and Box office uses interleaved bands.](directions.png)

## Make a decision

Look first at the small cards. Pick the one you would recognize from across the room. Then look at its poster. Can you find the date and read the name of the event?

- **A · Soundcheck.** A stack of vibrating lines runs off the edge. The silhouette survives on a small ticket and the sleeve feels connected to the grooves of the disc. The finest lines can merge when reduced.
- **B · House lights.** The microphone and the empty stage give the evening a setting. On a ticket the light narrows to one small figure. A change of venue may need a new illustration.
- **C · Box office.** Sharp lettering and alternating bands borrow from admission graphics. The ticket is easy to distinguish by color. The event copy has to do more of the storytelling.

For a recurring listening series, I would take **Soundcheck** into a sleeve proof and check the fine lines in print. For a single performance where the venue is the attraction, House lights has a stronger case. These are design judgments for a fictional brief.

## Try the selected direction

Choose **Open A**, change the headline and switch between Portrait, Pair and Four. Watch where the type has to wrap. Use **360 px** and the reading check before export. The portable project keeps the exact artwork used for that direction.

[![Board Studio showing a six-panel Overtone identity, an editable brief and three layout previews.](studio.png)](../../skills/aura-board/assets/studio/index.html)

The [portrait](portrait.png) presents the chosen study. The display specimen uses Bricolage Grotesque. DM Sans sets ordinary text and IBM Plex Mono labels the hex values. The subtle grain, wave, emblem, sleeve, record, shadows and device mockups are drawn locally. The phone and desktop are proposed layouts.

## Rebuild the studies

The inputs are [Soundcheck](project.aura.json), [House lights](house-lights.json) with its original [stage illustration](stage.svg), and [Box office](box-office.json). The second input uses a relative artwork path. The editor's built-in demo and the CLI's saved project both embed that file. The [editor guide](../../skills/aura-board/references/studio.md) explains the format and browser dependency.

From the kit root, choose two new output directories. The comparison writes the editable studies beside a separate, flattened review ZIP. The second command continues with the example's working selection.

```sh
BOARD=skills/aura-board/scripts/board.py
P=examples/overtone
uv run --script "$BOARD" compare "$P/project.aura.json" "$P/house-lights.json" "$P/box-office.json" --labels Soundcheck "House lights" "Box office" --out scratch/listening-room
uv run --script "$BOARD" render scratch/listening-room/A-soundcheck.aura.json --set boards --out scratch/soundcheck
```

For a different kind of direction proof, [Foldline](../foldline/studies/workshop.html) uses the same logo, inks and copy in two original poster and pass compositions. The editable HTML contains the vector artwork. [Nightjar](../nightjar/review.html) adds a review page for discussing the tradeoffs.
