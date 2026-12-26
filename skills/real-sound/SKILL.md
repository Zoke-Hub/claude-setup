---
name: real-sound
description: Start here for any sound-effects work on a video, animation, motion graphic, screen recording or HyperFrames render - adding SFX or a sound pass, whooshes, hits, risers, pops, clicks, typing or UI sounds, replacing synthesised sounds with real ones, landing cuts on the music's beat, setting loudness. It says which part does each job (real-sfx - your own real-recording libraries placed on the exact frame at the right level; sound-effects - a bundled CC0 kit with beat grid, cut-to-beat, a measured -16 LUFS pass and a licence check), holds the rules both follow (real recorded files only, never synthesised), and sends the checking to earshot.
---

# real-sound: one door to the sound skills

Two skills place sound effects, and they work differently. This one picks the right one for the job and holds what
both must do. Read the chosen skill's own SKILL.md before running it; this file doesn't repeat its steps.

## Rules for both

- **Real recorded files only.** Never synthesise sound effects or music in code, and generate them with AI only when the
  person asks for it. `real-sfx` always runs with
  `--ui library` (its UI pack is made in code). `sound-effects` downloads its runtime sounds and music into the project,
  never into a skill folder.
- **A project's own sound rules decide where and what.** Where a skill or house note holds a project's sound rules
  (where music goes and drops out, which elements get a sound), follow it; real-sound only does the placing. Keep the film's music and voice.
- **Claude can't hear.** Never say a pick sounds good. Measure, then give the moments to check with headphones;
  `earshot` ranks candidates and checks sync and levels.
- **One placing pass per video.** Don't run both skills' placing on the same video: the sounds would double.

## Which part does the job

| Job | Use |
| --- | --- |
| Sound a finished render, HyperFrames composition or screen recording from its cue list, its sound script or the picture | `real-sfx` (its Quick path) |
| Use your own sound libraries, match the levels of the sounds already there, take out synthesised sound baked into a render | `real-sfx` |
| Typing, clicks, toasts and scrolls in a screen recording | `real-sfx` (`ui_events.py`, `references/screencast.md`) |
| A motion graphic led by its music: beat grid, big moves on the beat, one sound per cue, -16 LUFS and true peak under -4 dBFS measured on the exported MP4 | `sound-effects` (`scripts/sound_pass.py`) |
| A licence check, `CREDITS.txt` and a swap page where the person picks other sounds | `sound-effects` |
| No sound library on this computer yet | `sound-effects`' bundled CC0 kit; or point `real-sfx` at it: `python scripts/setup.py init --library main="<skills folder>/sound-effects/sfx" --index` |
| Choose between sound files, check that a sound matches its name, read a render's sound against its cuts | `earshot` |
| Fades, crossfades or ducking of audio already placed in a HyperFrames composition | `hyperframes-audio` |

When both could do it: a video whose sound should come from your own libraries, or that already has sound of its own,
goes to `real-sfx`; a music-led piece where landing on the beat matters most goes to `sound-effects`.

## Afterwards

Report what the chosen skill's own report section asks for, then the moments to check by ear. On a computer where
`real-sfx`'s main library is `sound-effects`' `sfx/` folder, both pick from the same sounds.
