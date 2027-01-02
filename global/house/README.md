# House notes

The full notes behind the rules in `~/.claude/CLAUDE.md` and `~/.claude/rules/video.md`, for every project. Find the group for
the job at hand and open the notes that fit; leave the rest. Notes link to each other with [[name]]. Keep this list in step when
adding a note: under the group of the job that needs it.

**Video: before building (a new animation, a script, pictures to find)**
- [Ask before building](ask-before-building.md) — storyboard → questions → numbered still previews → build; from a script, build only the lines sent, read the lines around them, flag mismatches
- [Footage rows first](footage-rows-first.md) — a breakdown row asking for found footage or archival pictures gets them sourced, posted and picked before the first still; the animation is planned around the picks
- [Approve images first](approve-images-first.md) — numbered contact sheet + licence table, posted in the MarkRoom (every pick sheet goes there, finished object cut-outs don't); wait for picks before any cut-out or use
- [Reference study scope](reference-study-scope.md) — study a reference's motion, framing, design and entrances only, not its subject; in the user's own finished edit, only their real changes
- [Verify facts on screen](verify-facts-on-screen.md) — check every date, quote and claim with sources while building; flag script mismatches
- [Other makers' skills](other-makers-skills.md) — HyperFrames, media-use and the like: no feedback reports, no AI-made music unless asked, the tool for video cut-outs, and their known slips

**Video: motion and drawing (anything that moves)**
- [Motion rules](motion-rules.md) — titles unfold word by word from the baseline, paragraphs line by line, photos slide in from some distance on a strong ease-out, staggered; each move's curve picked for it (house curve only where it suits); bar-wipe highlights
- [First frame never empty](first-frame-never-empty.md) — frame 0 opens on a partly built shot; the opening is retimed so later beats keep their frames
- [Time to the voiceover](time-to-the-voiceover.md) — transcribe the voiceover first; a name lands on its spoken word, a title starts a little before it, pauses are holds
- [No black edges](no-black-edges.md) — a scaled, moved or reframed picture covers the whole frame on every frame; work out its edges before keying, check the smallest and most-moved frames, and read back the editor's later changes too
- [Never squeeze to turn](never-squeeze-to-turn.md) — a turn goes through real side, three-quarter and front drawings, at most about 5 % narrowing beside a change; objects too
- [Held objects follow the hand](held-objects-follow-the-hand.md) — a prop in the near hand is in front of the body, in the far hand behind; the layer is worked out per frame from the hand, the view and any flip
- [Cut-out pieces sheet](cutout-pieces-sheet.md) — rigged/character animation: ask if a pieces sheet is wanted; if yes, every piece shaped on purpose and shown once, pulled apart in place, approved before animating; show the current state unchanged when asked

**Video: editing and delivery (cuts, subtitles, exports, After Effects)**
- [Check every cut](check-every-cut.md) — line edges from the audio, not the transcript; a speaker's shot ends on their real end of speech (never their next sentence starting); every cut checked on its frames: no stray frame, no doubled or clipped word
- [Note the edit's cuts](note-the-edit-cuts.md) — voiceover pieces cut from an edit carry the edit's picture cuts too; every animation and FF insert starts and ends exactly on them, no frames of the neighbouring shot before or after
- [Subtitle timing](subtitle-timing.md) — sentence subtitles stay on at least 1 second: hold into a pause, otherwise club with a neighbour and re-break into whole phrases; soft character limit, in sync, same words; not for word-by-word animated captions
- [4K delivery](delivery-4k.md) — deliver 3840×2160 at 25 fps; review rounds at 1080p; 4K renders only on request; sources and cut-outs at full resolution
- [After Effects export](after-effects-export.md) — only on the user's go; fresh project; assets collected into a Footage folder beside the project; editable layers; motion keyed as authored from the animation's data, never sampled and fitted (2 keys a move with AE easing; arcs = 2 keys on a curved motion path; long curves = motion path with continuous middle keys; every key, in / out point, marker and section start on a whole frame, no roving keys; following = keys, not expressions; one camera null with Anchor = zoom point; one Position, no split X / Y; no stray end keys), steady motion 2 linear keys, never a key per frame; typewriter / letter builds = one Range Selector with 2 keys, eased in AE to the reveal's curve (linear only for a steady rate); movement by transform properties (path keys only for a real change of shape); ambient motion as native expressions with Slider Controls; no Posterize Time unless asked; effects made with AE's built-in effects, stills stay stills unless asked; chained `?:` written as if / else in ExtendScript
- [Build the AE export alongside](build-ae-export-alongside.md) — keep each animation's After Effects exporter current while building, so the AE file is a quick re-run

**Interfaces and frames (layout, icons)**
- [Spacing shows groups](spacing-groups.md) — gaps inside a group are smaller than gaps between groups, from one fixed scale, in interfaces and animation frames
- [Icons over emojis](icons-over-emojis.md) — interfaces and graphics use real icons (SVG, an icon set) sized and centred with their text, not emojis or symbols; soft: a chosen style that calls for emojis wins

**Review pages (posting a round, reading notes)**
- [Dashboard means the MarkRoom](dashboard-means-markroom.md) — any review page is the MarkRoom (image + video tabs, Version dropdown)
- [Read the MarkRoom's overall notes](markroom-read-overall-notes.md) — every round, read the marks AND the whole-image/video notes on every board; reply to and close both

**Working with the person (questions, waiting, sessions)**
- [Notify when waiting](notify-when-waiting.md) — work stopped on the person's input: send a notification and open with what's needed, numbered, with the suggested answer
- [Answer buttons are complete](answer-buttons-complete.md) — a reply button sends at once, so its message is a whole answer; never a half-sentence for the user to finish
- [Ask when stuck](ask-when-stuck.md) — a blocked step not fixed in 1–2 minutes: stop, say what's needed, ask, wait
- [Ask before new sessions](ask-before-new-sessions.md) — keep work in the chat it was asked in; move a task to another session or sub-chat only when the user says so, or ask first
- [Big jobs, one lead](big-jobs-one-lead.md) — three or more separate pieces: the main chat plans and checks, one agent does each piece, one layer only
- [Small changes directly](small-changes-directly.md) — a few lines in a known place: make it in the chat with a quick check, not through a subagent
- [Look, then say](look-then-say.md) — how the person's computer, app or settings are now is looked up before it is stated; the rest is said as a guess; nothing is called a leftover before looking for why it is there
- [No personal assumptions](no-personal-assumptions.md) — never infer the user's language, nationality, culture, beliefs or tastes from their work; suggestions come from what they asked for and said

**Keeping things (renders, notes, archives, deleting)**
- [Keep every render](keep-every-render.md) — never overwrite or delete renders or previews; numbered rNN outputs + RENDERS.md log; dated handoff notes, old ones archived as superseded
- [Project notes](project-notes.md) — notes kept between chats: grouped by project in the index, only the state now in each, filed as they are written, history to an archive
- [Keep a chat archive](keep-chat-archive.md) — run the chat-archive skill at milestones; it always archives the whole session
- [Check symlinks before deleting](check-symlinks-before-deleting.md) — check for links before any delete, and re-point them before writing into a copied folder

**Rules, skills and tools (writing or changing one)**
- [General rules only](general-rules-only.md) — a rule the user asks for is written for every project: no project names, subjects, files, numbers or anecdotes; project-only notes go in that project's memory
- [Learnings, not data](learnings-not-data.md) — a skill or tool built from studying the owner's data holds only the rules and patterns learned; the data itself (per-item numbers, tables, curves, examples with stats) stays in the study folders and the owner's private edition
- [Protected tools](protected-tools.md) — MarkRoom, PulseWise, Folio, logo-recreation and animation (formerly after-effects-translation): changed freely on the author's own computer, fixes only on anyone else's; FolioPacks are data

**Code, tests and releases (finishing a round, packing, pushing)**
- [Test once](test-once.md) — checks by risk: what changed once, the full suite once at the end; briefs give the goal, not every step; visual rounds and release tests keep their own rules
- [Check what was reported](check-what-was-reported.md) — make the reported fault happen, fix it, do the same again and look at the real result before saying "fixed"; after one failed fix, record what happens first
- [Clean-up check](cleanup-check.md) — after a feature or a finished round, once per round before any push: the nine-step check (scope since the code's ledger, baseline tests, script pass, read only the changed parts for nine kinds of problem, confirm, fix in order, prove against the baseline, ledger line); code kept in area files with a MAP.md
- [Hold until approved](hold-until-approved.md) — nothing of a piece is packed, sent, published or pushed while it still waits for the person's answer or approval
- [Releases reach every package](release-every-package.md) — a change several packages or editions share goes into every one that carries it, in the same release, each tested with a first install and an update over edited, deleted and added files; a package left out is named and asked about; ask when unsure
