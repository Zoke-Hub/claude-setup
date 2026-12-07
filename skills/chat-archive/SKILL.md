---
name: chat-archive
description: Save a whole Claude Code session as a readable HTML archive (every message, reply, file sent and artifact link, plus a gzip of the raw transcript that never expires). Whenever it is asked for, at any point in a chat, it archives the entire session from the first message. Use in long sessions at milestones and before/after a compaction, or when the user wants to keep, revisit, export or scroll back through a whole chat.
---

# Chat archive

The desktop app stops loading the start of very large sessions, its Export refuses very large sessions, and Claude
Code deletes transcripts after about 30 days. This keeps a permanent, readable copy.

**It always archives the whole session, from the first message.** Whenever it is asked for, at any point in a chat,
early or late, it reads the session's full saved transcript (`~/.claude/projects/<folder>/<session>.jsonl`), which keeps
everything, compactions included, and rebuilds the page from all of it. Nothing that scrolled out of view or was
compacted is missed.

```bash
python3.12 ~/.claude/skills/chat-archive/scripts/build_archive.py                     # this session, from its folder
python3.12 ~/.claude/skills/chat-archive/scripts/build_archive.py --out ~/Documents/chat-archives   # save it elsewhere
python3.12 ~/.claude/skills/chat-archive/scripts/build_archive.py <session-id> --project <folder>
```

- Run it from the folder the session was opened in (or pass `--project`): transcripts live in
  `~/.claude/projects/<that folder's path, non-alphanumerics -> "-">/`. With no session id, the most recently updated
  transcript there is used, which is the current session.
- Writes `<project>/chat-archive/<session title> - chat archive.html` and `chat-archive/raw/<session>.jsonl.gz`.
- **`--out <folder>`** writes the page and `raw/` to that folder instead. Use it when the session wasn't opened in a
  project folder, so the archive lands somewhere permanent rather than a temporary or home folder; ask the user where
  if they haven't said.
- **The page is laid out as exchanges:**
  - each one opens with the person's message (a board note shows as "Board note"), then Claude's final reply to it;
  - everything between (Claude's in-between messages, tool steps and automatic messages) is folded into one "Claude's
    working" block. Automatic messages (task notices, other chats, Folio's notes) are labelled as automatic, never shown
    as the person's;
  - day links (with each day's count of exchanges) at the top, then a sticky bar: a day picker that follows the
    scroll, a search that filters the exchanges by the person's messages (`/` to focus, Esc to clear; a match's `#`
    number shows it in place), Expand all / Collapse all, and a Dark / Light switch, plus a back-to-top button;
  - two themes, both WCAG AA for text: dark by default, the choice kept in the browser's `localStorage` (the system's
    colour scheme never overrides it). System fonts only, inline SVG icons, motion off under `prefers-reduced-motion`;
  - Claude's markdown is drawn as paragraphs, lists, headings, code blocks and tables.
- **Private words never show (the rule for every chat archive):**
  - **What is left out:** the setup pack's owner code, API keys and tokens, private keys, passwords and email addresses.
    They are left out of the page with no mark, count or button, so whoever is given the page can't tell anything was
    taken out.
  - **Finding the owner code:** where this computer holds its check (`~/.claude/house-private/setup-pack-owner.json`),
    the builder finds the code in the chat by trying code-shaped words against that check. Words already tried are
    remembered only as salted hashes, in `~/.claude/chat-archive/tried.json`. `OWNER_CODE` in the environment may also
    give it.
  - **Bringing them back:** the words ride along locked with the code (PBKDF2-SHA256, the setup pack's own lock).
    Ctrl+Shift+U opens a small field for the code, which puts them back in the browser, and only with that code.
  - **The raw transcript copy** (`raw/*.jsonl.gz`) stays as it is: one transcript, not locked. Share only the page.
  - **Never** print, log or repeat a left-out word while building or checking an archive.
- Re-run it whenever you want it current; it rewrites the HTML from the full transcript.
- Standard library only; any Python 3.8+ works (on a Mac `python3.12` or `/usr/bin/python3`, on Windows `py -3.12`).
- In long sessions (many renders, images, compactions), re-run it at milestones without being asked.
