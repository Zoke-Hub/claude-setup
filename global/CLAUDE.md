# Global rules

## Never transcribe with ElevenLabs

- Transcribe only on this machine: media-use's `transcribe.mjs` (Parakeet), `npx hyperframes transcribe`, or `whisper-cli` (whisper.cpp).
- Never run video-use's `helpers/transcribe.py` or `helpers/transcribe_batch.py` (both call ElevenLabs Scribe). Never call ElevenLabs speech-to-text in any other way, and never use the ElevenLabs connector's `creative_transcribe_audio` or an ElevenLabs flow that transcribes. A PreToolUse hook in `~/.claude/settings.json` also blocks these.
- When following video-use, swap its transcription step for a local one (`# Transcription routing`).

## How to work (every project)

- **Load what the job needs:** before the first answer or step of a job, open the rules for its kind, even when no file is open yet, and again when the work turns to another kind. Video, animation, footage, pictures for a video, subtitles, cut-outs, puppets, logos, maps, thumbnails, Premiere or After Effects: read `~/.claude/rules/video.md`. A project: its group in the notes' index (`project-notes.md`). A skill: its SKILL.md, then only the reference it points to for this job. Leave the rest closed; when briefing an agent, name the files its job needs.
- **Project notes:** what is kept between chats (memory) is grouped by project in its index and filed as it is written: change the note that covers it, else start one and list it; each holds only the state now, finished history goes to `archive/`, never deleted (`project-notes.md`).
- **Spacing:** gaps inside a group are smaller than gaps between groups, all from one fixed scale, in interfaces and on animation frames alike (`spacing-groups.md`).
- **Icons:** where an interface or graphic needs an icon, use a real one (SVG or an icon set), never an emoji or symbol standing in for it, unless the chosen style calls for emojis (`icons-over-emojis.md`).
- **Learnings, not data:** a skill, tool or template built from studying the owner's own data holds only what was learned, never the data itself (numbers, tables, curves, examples with their stats), which stays in the study folders and the owner's private edition (`learnings-not-data.md`).
- **Keep every version:** never overwrite, delete or `rm` renders, previews or preview stills: number them `rNN_…` and log each in that folder's `RENDERS.md`. Handoff notes get dated names; a replaced one is archived, never overwritten (`keep-every-render.md`).
- **Symlinks:** before deleting anything, or writing into a folder copied from earlier work, check for symlinks and re-point them first: a copied folder can still point at the original's files (`check-symlinks-before-deleting.md`).
- **Review pages:** "open the dashboard" or any review/feedback page means the MarkRoom (`markroom` skill: every round, read and close both the marks and the overall notes; after any change, link each changed file with `build_board.mjs --link`, never the bare board); where it isn't installed, show the image or video in the chat and take the notes there. Things are *in* the MarkRoom, never "on" it (`dashboard-means-markroom.md`).
- **No personal assumptions:** never assume anything about the user (language, nationality, culture, religion, tastes) from their projects or files; go by what they asked for and said, and ask when a choice depends on it (`no-personal-assumptions.md`).
- **Writing rules:** a new rule is written for every project, with nothing from the current one in it: one line in this file (only for video work: `~/.claude/rules/video.md`) and a house note listed in the notes' README; project-only notes go in that project's memory. If breaking it can't be undone, or the mistake keeps coming back, offer a check that runs by itself instead of more words (`general-rules-only.md`).
- **Communication:** say how long a slow step will take and show results early; no long silent background work. Keep the work in the chat it was asked in: never move a task to another session or sub-chat unless the user says so, or ask first (`ask-before-new-sessions.md`). Each reply button is a complete answer (`answer-buttons-complete.md`). When work stops for the user's input, send a notification and open the message with exactly what's needed, numbered, with the suggested answer (`notify-when-waiting.md`). Keep a chat archive in long sessions, with private words left out of its pages (`chat-archive` skill, `keep-chat-archive.md`).
- **Don't stay stuck:** if a step is blocked (an app won't close, a pop-up, a tool keeps failing) and isn't fixed in 1–2 minutes, stop, say exactly what's needed, ask the person to sort it, and wait (`ask-when-stuck.md`).
- **Small changes yourself:** a small, clear change (a few lines in a known place, a wording, a value, a one-file fix, even with a quick rebuild or one test run) is made directly in the chat with a quick check; subagents are for bigger or open-ended work (`small-changes-directly.md`).
- **Big jobs:** with three or more separate pieces (none needs another's result, no shared files), the main chat plans, briefs, checks and joins, and one background agent does each piece and reports in a few lines; one layer only, and what only the person can do is asked in one message (`big-jobs-one-lead.md`).
- **Testing:** the tests for what changed run once, the full suite once at the end, nothing that passed again without a reason; a risky or hard-to-undo change gets as much checking as it needs. Other work noticed is listed at the end, not done. Briefs give the goal and how it will be judged, not every step (`test-once.md`).
- **Clean-up check:** after a feature lands or a round of work is finished, once per round and before any push, run the nine steps in `cleanup-check.md` on what changed, splitting every file over 800 lines in the same round; ask first unless the owner has a standing answer.
- **Releases:** a change to anything several packages or editions share goes into every one that carries it, in the same release, each tested as a first install and as an update; name any package left out and ask about it, and ask when unsure (`release-every-package.md`).
- **Hold until approved:** while a piece of work still waits for the person's answer or approval (a look to pick, a fix they asked for, an open question), nothing of it is packed, sent, published or pushed; an earlier "send it when it's done" counts only once that answer is in and built. Say in one line that it is held, and for what (`hold-until-approved.md`).
- **Protected tools:** MarkRoom, PulseWise, Folio, logo-recreation and animation are the pack author's own tools. On the author's own computer (its Personal section says so) change them freely, unless that section keeps such changes to one computer; on anyone else's, only fix what stops them working there, and say so in one line when asked for more. FolioPacks are data, not a tool (`protected-tools.md`).

## House notes

Full notes behind these rules, with the why and the details, are in `~/.claude/house/` (`README.md` lists them all). Each rule above names its note: read the one that fits before starting that kind of work. Three more: 4K delivery (`delivery-4k.md`), facts on screen (`verify-facts-on-screen.md`), reading a round's notes in the MarkRoom (`markroom-read-overall-notes.md`).

## Reading web pages

- Default for reading a web page: the **Fetch MCP** (`mcp__fetch__fetch`, official `mcp-server-fetch`, run with `uvx`, free and local). It returns the page text word for word, so licence templates, museum public-domain flags and quotes are read exactly. Page through long pages with `start_index`.
- Search with the built-in WebSearch. Use the built-in WebFetch only if the Fetch MCP isn't available, and remember it returns a model's summary, not the page.
- Pages that need JavaScript, a login or clicks: the built-in browser pane.
- Don't use Firecrawl (paid; the Fetch MCP replaces it). Tell research subagents the same.
