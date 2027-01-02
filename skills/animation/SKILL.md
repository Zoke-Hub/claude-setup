---
name: animation
description: House rules for every animation, in one place - how things move (a curve picked per move, the house curve cubic-bezier(0.33, 0, 0.10, 1), 25 fps, titles word by word, photo entrances, no wiggle, bar-wipe highlights, counters), timing to the voiceover, first frame never empty, spacing, cut-out puppets (pieces, ball joints, limbs under cloth, walks), After Effects export (clean editable projects, keys as authored, native effects, the script runner), a project's finishing pass matched between the HTML preview and AE (Posterize Time, Add Grain, texture, chromatic aberration), and what finished videos showed about animation (one graphic world per video, chapter cards inside it, the device for what can't be filmed, a sound for every element). Use whenever building, animating, timing, reviewing or exporting any animated graphic, title, chart, map, collage, puppet or AE project.
---

# Animation

One skill for how animations are built, moved, rigged and exported.

**Do only what's asked, one step at a time.** If the ask is easing for one title, read the easing rules and do that. Don't also rig, export or restyle anything unless asked.

**House rules win** over any other skill's easing, motion and frame-rate defaults (motion-graphics, motion-broll, the explainer skills, hyperframes-animation).

## For this job, run and read this

Read the row's file before the first tween, the first cut or the first ExtendScript line; the rest stays closed. Scripts are in
`scripts/`, each with `--help`, so run them without reading their code; the puppet ones, `check_render.py`, `check_look.py` and `frames_sheet.py` run with the cut-out venv's Python
(`~/.claude/venvs/cutout/`: `Scripts/python.exe` on Windows, `bin/python` on a Mac), which has the numpy and OpenCV they need.

| The job | Run | Read |
|---|---|---|
| A title, chart, card, map or text animation in HyperFrames | `new_scene.cjs` starts the scene with the house moves in it (`house_motion.js`); `check_motion.cjs` checks every frame in 2 s | `references/building-a-scene.md`; `references/easing.md` as well when a move isn't one of the helper's, or a brief is about the motion itself |
| Any motion built another way (own code, Remotion, a review of someone's motion) | `check_render.py <video>` | `references/easing.md`: curves, timing, text, photos, lines, camera, highlights, counters, spacing |
| Timing to a voiceover | `beats.py`: spoken words to beat frames | `references/easing.md` section 2 |
| Checking a finished video: first frame, black edges, frame rate, what moves when | `check_render.py <video> [--beats beats.json]` | |
| Several moments of a HyperFrames page or any HTML still at once | `npx hyperframes snapshot <project or page.html> --no-end --at 0,1.2,3.4`: labelled contact sheets, so no sheet to build | |
| **Looking at frames:** moments of a render, two rounds under each other, a close up, a folder of stills | `frames_sheet.py r03.mp4 --at 0 1.2 4.4` (`r02.mp4 r03.mp4` for two rounds, `--count 12`, `--from 2 --to 3 --every 0.1`, `--crop x,y,w,h`): one captioned sheet, never built by hand | |
| Before a round is shown: does it feel like a slide show, is the background quieter than the text, does the cut flash, is there time to read | `check_look.py text` / `cuts` measure the brightness; `check_render.py` the still end | `references/look-checks.md` |
| A cut-out character: pieces, joints, cloth, walks | `pieces_sheet.py`; `joint_limits.py` reads every joint on every frame | `references/puppet-rig.md` |
| Text that moves, scales or sits under a camera | `outline_text.cjs` | `references/easing.md` section 4 |
| Exporting to After Effects, or keeping an exporter current while building | `ae_frames.py <folder> --at 0 1.2`: frames of the open comp, to compare with the preview | `references/after-effects.md` |
| Writing or running any ExtendScript | `ae_run.sh` (Mac), `ae_run.ps1` (Windows): never a bare DoScript; `ae_safe.jsx` is their wrapper | `references/ae-scripts.md` |
| A project's finish (grain, Posterize Time, chromatic aberration) or its texture, in the preview and in AE | | `references/ae-finishing-pass.md`, and the project's finish kit if it has one |
| **A drawn style, only when it was asked for or picked:** scribbly (crayon shapes, words written on by hand) or storybook (printed paper, an object that opens). Two separate styles, never mixed | `drawn/example_scribbly.py`, `drawn/example_storybook.py`: whole working scenes to start from; `example_scribbly_over.py`, `example_scribbly_ideas.py`, `example_storybook_over.py`: pieces over a person in footage | `references/drawn-scribbly.md` or `references/drawn-storybook.md`, not both; its differences from the rules below count for its own scenes only |
| Planning a video's animations: how much, which device, the graphic world, chapter cards, history through a person | | `references/from-the-studies.md` |

The notes in `references/house/` are the decisions these files were built from, with their reasons. Everything in them is in the
files above.

## The rules that always apply

**Time to take it in, and the voice leads**

- Under a voiceover, transcribe first: a name lands on its word, a title starts about 0.4 s before its word, pauses are holds.
- Titles unfold word by word from the baseline, paragraphs line by line; text is perfectly still once it lands.
- Gaps inside a group are smaller than gaps between groups.

**Things behave as they would**

- 25 fps, durations ×1.5, a curve picked for each move; the house curve only where it suits. Never bounce, elastic or overshoot.
- A growing line is the real line, shorter: its taper or tip shape travels with the moving end every frame (never a flat masked cut), its start meets its source, and an arrowhead or dot on its end is parented to that tip.
- A puppet at its own pose is exactly the drawing; ball joints never bigger than the distance to the drawn edge; one dark per figure.
- Every element that arrives gets a sound chosen to the object.

**Nothing shows by accident**

- In HTML / HyperFrames, text that moves, scales or sits under a camera move is outlined to SVG paths (`scripts/outline_text.cjs`): live text snaps to whole pixels and jitters during slow moves.
- The first frame is never empty. Every animation enters and leaves on a hard cut.
- A project's finishing pass looks the same in the HTML preview as in AE: build it into the preview while animating (Posterize Time's held frames, the grain plate, the texture, a chromatic aberration's maps), not only at export. In AE, each is native, on adjustment layers on top: the finishing layer, then a chromatic aberration directly under it.

**Keep the thread**

- One graphic world per video, built from references around the topic; chapter cards built inside it.

**The editor can work on with it**

- After Effects: export only when told to go, a fresh project each time, assets collected beside the `.aep`, keys as authored with AE's own easing, whole frames, native effects, live text.
