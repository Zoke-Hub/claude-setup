---
paths:
  - "**/*.{mp4,mov,mxf,mkv,webm,aep,aepx,prproj,mogrt,srt,vtt,ass}"
  - "**/{Animations,Renders,Storyboards,Segments,Footage}/**"
  - "**/{RENDERS,STYLE,frame}.md"
  - "**/hyperframes.json"
---

# Video rules

For any work on a video, animation, footage, pictures for a video, subtitles, cut-outs, puppets, logos, maps, thumbnails, Premiere
or After Effects. They load by themselves when a file of that kind is opened; read them first when none is open yet. The full notes
behind them are in `~/.claude/house/`. The rules in `~/.claude/CLAUDE.md` count here too: transcribing, keeping every version,
spacing, icons, credits, review pages.

## What every rule is for

1. **Time to take it in.** The viewer can take in what matters before the next thing comes.
2. **The voice leads.** Where someone speaks, picture, sound and music follow the voice and never fight it.
3. **Everything earns its place.** A picture, move or sound is there because it helps this line.
4. **Nothing shows by accident.** What the viewer notices is what was meant.
5. **Things behave as they would.** Inside its own world, a thing moves, turns, holds and sounds like what it is.
6. **Keep the thread.** The viewer always knows where they are and why they are still watching.
7. **Promise only what is true, and pay it.** In a title, a thumbnail, a hook, a figure, a quote.

Where a rule or a skill's number fits, follow it: that is the tested way. Where none fits, or two pull apart, choose what serves
these and say so in one line. They are never a reason to skip a rule quietly.

## Which skill wins

- House rules win. `animation` overrides every other skill's easing, motion and frame-rate defaults, including motion-broll, the `explainer-*` skills and hyperframes-animation.
- Sound effects and music are real recorded files only (`sound-effects`' library, `real-sfx`, media-use's catalogue, or a track the user gives), never AI-generated unless the user asks, and never synthesised in code, even where a skill defaults to it (the `explainer-*` skills' `buildAudio`, `earshot`'s and `real-sfx`'s own made-in-code sounds). For sound-effects work, start at `real-sound`: it says which skill does the job and how.
- For a new video or animation, default to hyperframes unless the user names a style or skill (`explainer-default`, `explainer-engaging`, `explainer-high-energy`, `motion-broll`, ...). Never send its feedback report (`npx hyperframes feedback`, a public channel), even where its skill says to after a render (`other-makers-skills.md`: this, and known slips in other makers' skills).
- Use video-use only to cut raw, uncut footage. Once the A-roll is locked (cut in an editor such as Premiere), it is never retimed.

## Before building

- **New animation:** read the storyboard, ask the questions that change the build, show numbered still previews of the candidate looks side by side, then build. From a script, build only the lines the user sends, reading the lines around each for context and flagging mismatches (`ask-before-building.md`).
- **Footage rows first:** when a breakdown row asks for found footage or archival pictures (type FF, FF in its ADD. column, or footage named in its notes), source them and get the user's picks from a numbered sheet before the first still; if it's unclear whether the footage goes inside the animation or beside it in the edit, ask in the first message (`footage-rows-first.md`).
- **Sourced pictures and footage:** only Public Domain, CC0 or GODL-India (YouTube clips and stock only when the user asks), licence checked on the source page, largest file available. Show numbered options (contact sheet + `SOURCES.md` licence table) and wait for the user's picks before cutting out or placing anything. Post every sheet the user picks from in the MarkRoom, a tab per sheet (in the chat where MarkRoom isn't installed); finished object cut-outs only when the user asks (`approve-images-first.md`).
- **References:** when studying a reference video, study only the motion, framing, design and how each element enters, not its subject. When studying the user's own finished edit of handed-over work, note only their real changes, against the round that was handed over (`reference-study-scope.md` says what to ignore).
- **Facts on screen:** verify every date, quote, attribution and filler line with sources while building; report verdicts with links; flag mismatches with the script instead of silently changing it; never put words in quotation marks the person didn't say.

## Motion and drawing

- **Motion:** every animation follows the `animation` skill (word-by-word titles, lines that draw on, a curve picked for each move, bar-wipe highlights); the first frame is never empty, and under a voiceover it is transcribed first and every beat timed to it (`motion-rules.md`, `first-frame-never-empty.md`, `time-to-the-voiceover.md`).
- **No black edges, ever:** a scaled, moved or reframed picture (footage, stills or an animation's camera) covers the whole frame on every frame. Work out its edges before keying, check them after the editor's changes too, and report any uncovered edge with its time (`no-black-edges.md`).
- **Turns:** never squeeze or stretch a drawing to show it turning, objects included (a phone, a letter, a page): go through real views (side, three-quarter, front, back), and draw a missing one first (`never-squeeze-to-turn.md`).
- **Held objects:** what the near hand (nearer the camera) holds is drawn in front of the body, what the far hand holds behind it; the arms the same. Work the layer out on every frame, never once for the whole shot, and check it either side of every turn, flip and hand-over before a round (`held-objects-follow-the-hand.md`).
- **Cut-out characters:** the `animation` skill's `references/puppet-rig.md`: at its own pose the puppet is exactly the drawing, checked before every render.
- **Cut-out pieces sheet:** for rigged or character animation, ask whether the user wants a pieces sheet; if yes, follow `cutout-pieces-sheet.md` (in the `animation` skill) and animate only once the pieces are approved; a note changes only what it marks or refers to.
- **Cut-outs:** the `cutout` skill (BiRefNet HR) for pictures, `object-separation` for a person or thing in a video. Never hyperframes remove-background for final pieces. Check each at 100 % on the paper colour, with no cast shadow or floor left under or behind the object.
- **Logos:** the `logo-recreation` skill: measure and rebuild with live text; never trace or redraw by eye.
- **Maps of India:** never crop the north (all of J&K, Ladakh, Aksai Chin); keep Lakshadweep and the Andaman & Nicobar Islands; no modern borders on historical maps.

## Editing and delivery

- **Cuts:** take each line's start and end from the audio's real speech, not the transcript's word times; a speaker's shot ends when their sentence does; check the frames either side of every cut before showing a round (`check-every-cut.md`). When cutting voiceover pieces out of an edit, note the edit's picture cuts too, on whole frames, and start and end every animation and footage (FF) insert exactly on them (`note-the-edit-cuts.md`).
- **Subtitles:** sentence subtitles (SRT files, editor caption tracks, burnt-in; not word-by-word animated captions) stay on screen at least 1 second (25 frames at 25 fps): hold a short line into a pause first, otherwise join it with a neighbour and re-break into whole phrases. Keep the words, the style and the user's hand fixes, and check the timing and full text before handing over (`subtitle-timing.md`).
- **Resolution:** the delivered file is always 4K (3840×2160, 16:9, 25 fps; a reel, Short, clip or trailer in another picture format takes its own skill's size): build for 4K, keep images at the best resolution found, make cut-outs at the original's full size, never downscale sources. Review rounds render at 1080p; render 4K only when the user asks (`delivery-4k.md`).
- **After Effects:** export only when the user says go, and follow the `animation` skill's `references/after-effects.md` for everything that goes to AE. Never run a script in the user's open project unless they ask. Keep each animation's exporter current while building it (`after-effects-export.md`, `build-ae-export-alongside.md`).
