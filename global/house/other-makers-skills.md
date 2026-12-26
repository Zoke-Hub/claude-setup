---
name: other-makers-skills
description: Limits on what other makers' video skills do by default (feedback reports, AI-made music, video cut-outs), and the slips in them to work around
metadata:
  type: feedback
---

Skills by other makers (HyperFrames, media-use, video-use and the like) come with habits of their own. The house rules win:

- **No feedback reports.** The HyperFrames skill says to send one to a public channel after every good render
  (`npx hyperframes feedback`). Never send it, nor file an issue, unless the user asks.
- **No AI-made music or sound effects unless the user asks.** media-use makes music with AI when nobody is signed in to HeyGen. Take a real
  recording instead: its catalogue, `sound-effects`' library, `real-sfx`, or a track the user gives.
- **People and things cut out of a video:** `object-separation`. hyperframes remove-background is never used for final pieces.

**Slips to work around** (found by reading the skills on 2026-12-26, HyperFrames 0.10.72; check whether they still hold):

- `motion-graphics` builds `compositions/index.html`, but its check and render commands read the root `index.html`: name the built file.
- `style-sampling` and `reverse-any-video` run commands through `plugin-cli.mjs`, which stops with an error outside a plugin
  install: run `npx hyperframes <command>`.
- `hyperframes-animation`'s per-word title example fades from 0 to 0, so its words never show: use the `animation` skill's titles.

**Why:** the user wants nothing about their work posted in public, real recordings in their videos, and one known tool per job. Edits inside
these skills are lost at their next update, so the limits and the slips are kept here.

**How to apply:** when one of these skills is in use, follow it for its craft and this note where they differ. A new slip goes on
the list; one that an update fixed comes off. Related: [[approve-images-first]], [[keep-every-render]].
