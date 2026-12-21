# Rehearsal on an editable 16:9 layout

A long title can cover the work it introduces. A longer job number can erase the label that gives it meaning. Here are two deliberately broken copy tests on the editable [manual](../manual.html). They use the screen layout at 1280 × 720 pixels. The page files and final PDF are untouched.

| Trial | Observation | Editorial decision |
| --- | --- | --- |
| [Longer headline](rehearsal/trial-01.png) | A second line runs through the first row of type. | The page already shows the invitation. Lead with the shorter subject. |
| [Shorter alternative](rehearsal/trial-02.png) | The title clears the specimen at the same type size. | Keep the one-line title. Use the body if additional context matters. |
| [Nine-digit ID](rehearsal/trial-03.png) | The number runs across “Collection.” The mark’s bounding box is flagged too. The visible letters are the critical collision. | If nine digits are genuine, reserve a separate row or recompose the slip. Never remove digits. |
| [Three-digit control](rehearsal/trial-04.png) | Another identifier of the original length fits. | This layout is reasonable for the three-digit example. A longer ID needs a different treatment. |
| [Instruction revision](rehearsal/trial-05.png) | A three-line version stays below the icon rail. | Check voice and meaning as well as fit. “Display” describes the designer’s job. Keep “Start with both inks” on the page. |

The [trial inputs](rehearsal.json) name independent text elements, maximum lines and specific neighbors. [Results](rehearsal/rehearsal.json) include original and replacement checks. The command deliberately exits 1 on these known failures. Run from Aura’s root in the [browser environment](../../../skills/aura/references/tools.md#try-replacement-copy) with a new local output path.

```sh
uv run --script skills/aura/scripts/studio.py rehearse examples/foldline/manual.html examples/foldline/studies/rehearsal.json --width 1280 --out copy-test
```

Rehearsal estimates text bounds in Chromium. A bounding box can include whitespace and the tool checks only named neighbors. Inspect full pages. A native PowerPoint or Slides template needs its own placeholder replacement, speaker note and export tests. These trials make no claims about native rendering.
