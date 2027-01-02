# What's new in the setup pack

Each build of the setup pack has its own stamp, in its heading here. On a computer that has the pack, `sync.py news` lists
the entries newer than the build installed there, so this list works even when the version number stays the same.

## Build 2027-01-02.134609 · version 2027-01-02.134609

- **Folio:** the saved chat now holds the whole chat: messages you send while Claude is still working, and the pictures you send (kept small). Custom can fold from 100k up, a chat you come back to after a long break folds first, and keep-warm also works while a question waits for you.
- **MarkRoom:** in a narrow window the picture can be made bigger: drag its lower edge, or scroll up over the notes.
- **Animation, two drawn styles:** scribbly (crayon shapes, words written on by hand) and storybook (printed paper, an object that opens), each with working scenes to start from. They are used only when you ask for one or pick it.
- **Animation, two checks:** one reads every joint of a puppet on every frame and says which bends too far, and when; one measures whether the background stays quieter than the text and whether a cut flashes.
- **The video rules** start with seven principles, with the rules grouped under them.
- **New rule, check what was reported:** before Claude calls a visible fix done, it makes the fault happen the way you described it, changes it, and looks at the real result.
- **New rule, look, then say:** how your computer, app or settings are is looked up before it is stated, and a guess is called a guess.
- **Clearer messages:** a longer job opens with how long it will take, and whatever is left open is written in everyday words.

## Build 2027-01-01.005257 · version 2027-01-01.005257

- **MarkRoom:** a tidier player with a Mute button (Shift + M: it stays muted until you press it again) and the speed in its own menu. The notes panel keeps your choice of Open, Done or All and This tab or All tabs, also when the board loads again, and lists the last round's notes too. All tabs shows the newest notes first.
- **PulseWise Go 0.9.8:** when the app opens straight on one computer, a swipe from the edge goes back to all computers.

## Build 2026-12-30.230830 · version 2026-12-30.230830

- **MarkRoom:** an animation's file is named A19_r12, and a storyboard shares one tab with its animation; Claude can't post a new version while a note of yours has no answer; a clearer window, with Claude's answers as message bubbles, and the notes and the timeline can be made larger by dragging their edge. "This tab" lists the notes of all its versions, and Send takes every open note shown. Boards you have go on as they are.
- **PulseWise:** a chat goes by its project's folder, never by a name like "spare-StqQQZ".
- **Folio:** ask Claude to make a setting your default, and every new chat starts with it.
- **The setup cleans up after itself:** what it downloads to a temp folder is deleted at the end, also when it is stopped halfway.
- **Pictures are drawn by a windowless browser first:** the skills that draw pages (logos, brand identity, page checks, maps) use a build that can't open a window, so nothing shows in the Dock or the taskbar while they work. An installed Chrome, Edge, Brave or Chromium is only used where there is none, always with a temporary profile, never yours. On a Mac the setup gets the windowless build by itself.
- **New rule, hold until approved:** while a piece of work still waits for your answer or approval, Claude packs, sends, publishes or pushes nothing of it.

## Build 2026-12-30.060014 · version 2026-12-30.060014

- **New skill first-cut:** makes the first cut of a raw talking recording, in any language: pauses, breaths and clear "um"s come out, and it points out lines that were said again. It cuts by the sound, not by a transcript, and gives you a list to decide in, a preview and a file for Premiere. Ask for "a first cut of this recording".
- **MarkRoom:** compare any two rounds, the one you selected always on the left; move a whole range on the timeline by its middle; and each action has one key, with + to add a second. Some keys changed: V picks Move and Space plays, H and K no longer do, and a tap on E switches the marks on or off. Keys you changed yourself stay. "Notes on the whole image" is now "Overall notes".
- **PulseWise and PulseWise Go 0.9.7:** answer Claude's question from your phone, with the same options as on the computer. The page now fits a tablet, upright or on its side, and in a notification a stopped beat shows as stopped. Both parts are needed: updating the setup brings them together. The Android app is 0.7.
- **PulseWise:** a chat where Claude only stopped, without asking anything, says "Needs you" for 5 minutes, then leaves the bar quietly.

## Build 2026-12-29.220337 · version 2026-12-29.220337

- **MarkRoom** has a new window: a bigger picture, two rounds of a file compared with a slider or side by side, a timeline with the sound and the cuts that zooms down to single frames, guides, copying or saving a frame, and a window to change its shortcuts.
- **PulseWise:** a list no longer stays on the bar, "waiting for your reply", after you have answered.
- **PulseWise Go 0.9.5:** where you also use Tailscale for other things, PulseWise Go can keep it open when PulseWise Live closes (`pulsewise_go.py keep-tailscale on`); off unless you switch it on. Taking PulseWise Go off a Windows computer gives Tailscale its own start at the sign-in back.

## Build 2026-12-29.173729 · version 2026-12-29.173729

- **PulseWise Live 0.9.9 for Windows:** it brings PulseWise Go with it, and that brings Tailscale, so none of them has to open when you sign in. "Open at login" is still in its menu, and off unless you turned it on. The Mac keeps 0.9.7 for now.
- **PulseWise Go 0.9.4:** no longer starts at every sign-in, once PulseWise Live is 0.9.9 or newer. On Windows, where PulseWise Go installed Tailscale, Tailscale's own start at the sign-in goes too; taking PulseWise Go off the computer puts it back.

## Build 2026-12-29.014356 · version 2026-12-29.014356

- **PulseWise Live 0.9.8 for Windows:** where it is set up, it opens by itself when a chat begins to work, and closes when you quit the Claude app. Quit it yourself and it stays closed until you open it, or until Claude has been restarted. The Mac keeps 0.9.7 for now.
- **PulseWise Go 0.9.3:** set up for away from home, Tailscale opens and closes with PulseWise Live. One you opened yourself is left alone. When a phone can't reach a computer, it says that Claude may be closed there.

## Build 2026-12-28.223424 · version 2026-12-28.223424

- **PulseWise Go 0.9.2:** in the phone's settings, all three squares of the Colour choice can be seen in light mode.

## Build 2026-12-28.212048 · version 2026-12-28.212048

- **PulseWise Go comes with PulseWise Live:** one yes installs both, and updates keep both new: the progress in a pill on the screen and on your phone.
  Right after the install the code to scan is in the pill's menu, for a phone on the same Wi-Fi. Setup then asks once whether it should also
  work away from home. Whoever has PulseWise Live already gets PulseWise Go with this update.
- **PulseWise Live 0.9.7 for Mac and Windows:** the menu always has PulseWise Go, and its code page opens in a window of its own instead of the browser.
- **No more questions about Chrome:** still pictures are drawn with Chrome, Edge, Brave or Chromium, wherever it is installed. Where there is none, setup
  gets a private copy by itself, outside Applications. A browser you removed is never asked for or put back.

## Build 2026-12-28.193729 · version 2026-12-28.193729

- **PulseWise Live 0.9.6 for Windows:** the pill stays on the taskbar while the Start menu or the menu of its button is open.
- **PulseWise:** a chat that waits for your answer says so everywhere until you answer, with a row of its own, "Waiting for your answer". Claude is told
  the bar is on screen only while it really is.

## Build 2026-12-28.035646 · version 2026-12-28.035646

- **PulseWise Go (new, optional):** PulseWise's progress on a phone, with notifications. It comes from the tools' own page, not with this setup; the
  summary at the end says how to get it.
- **PulseWise Live 0.9.5 for Windows:** its menu has "Open PulseWise Go" with the code to scan, where PulseWise Go is installed.
- **PulseWise:** its chats' files now also say what an opened beat holds, for PulseWise Go.

## Build 2026-12-27.130918 · version 2026-12-27.130918

- **MarkRoom:** its keyboard shortcuts can be changed: ask Claude for the keys you want, and updates keep them. Fit is 0 again by default. N plays a video
  at 2× only while it plays: a pause goes back to normal.
- **Interfaces:** `ui-ux-design`'s page check no longer calls a button nameless when a label names it.

## Build 2026-12-27.000820 · version 2026-12-27.000820

- **Big jobs:** with three or more separate pieces, the main chat plans and checks and one agent does each piece; smaller work stays in the chat.

## Build 2026-12-26.120704 · version 2026-12-26.120704

- **PulseWise Live on a Mac, 0.9.4 built again:** a click on the very top line of the screen opens the list after it was tucked away, and with the
  menu bar and Dock both hidden a zoomed window leaves the pill in its place, while a game or a video player filling the screen sends it to the corner.

## Build 2026-12-26.105846 · version 2026-12-26.105846

- **PulseWise:** with no time left to show, the % stands beside the bar.
- **PulseWise Live on a Mac, 0.9.4:** the list shows every chat and scrolls, a finished chat goes when it is archived, and with the menu bar and Dock both hidden a zoomed
  window no longer sends the pill to the corner.
- **On a Mac:** the transcription notes name `python3.12`; the Mac's own `python3` is too old for the scripts.

## Build 2026-12-26.090050 · version 2026-12-26.090050

- **PulseWise:** a truer time left, shown in the row over the bar; a click in its panel no longer makes scrolling jump.
- **MarkRoom:** works in small windows, reads odd frame rates right, says when the last Send went, and saved copies are whole.

## Build 2026-12-26.082012 · version 2026-12-26.082012

- **Tools:** the setup installs MarkRoom and PulseWise, without a question; PulseWise Live stays a choice. Folio is no longer part of it: it is
  installed on its own from the tools page, like RollCall and Spine. A Folio already on a computer stays.
- **Install in the Claude app:** the setup finds the app's own `claude` command, so the tools go in without lines to type by hand.
- **Rules:** CLAUDE.md and the video rules are shorter, with the detail in the notes they name. New limits on other makers' skills: no
  HyperFrames feedback reports, no AI-made music or sound unless asked, YouTube and stock footage only when asked.
- **Animation:** photos and drawn lines may be as short as 0.6 s; text keeps 0.75 s. A steady move is always two keys in After Effects.
- **Interfaces:** `ui-ux-design` settles 13 more points where its parts disagreed (forms, focus rings, contrast, delete dialogs, scores).

## Build 2026-12-26.030232 · version 2026-12-26.030232

- **Folio:** a very long chat keeps being saved and folded, whatever its length; one that had stopped catches up by itself. When a save fails,
  the panel says so, and the panel draws much faster in a long chat.
- **PulseWise:** Nudge renews the time left with the counts, for the whole list and each open point.

## Build 2026-12-24.233717 · version 2026-12-24.233717

- **Transcripts:** `local-transcribe` reads a clip out, finds every take of a line with its cut points on the real sound, cuts a voiceover
  piece with its word times, and checks a script against what was said. Transcripts themselves are as before. An update now brings this skill up to date too;
  a copy you changed yourself stays yours.
- **Interface reviews:** `ui-ux-design` has a page check: stills at several widths, light and dark, with contrast, text and button sizes
  measured. Its longest notes are split, so a review opens one short file.
- **Animation:** a HyperFrames scene starts with the house moves in it, and every frame is checked for drifting text, an empty first frame
  and beats that miss their word. `frames_sheet.py` puts frames of videos, or stills, on one captioned sheet.
- **Logo recreation:** finding a mark's symmetry is about 3.5 times faster, and `--order 1` works for lopsided marks.
- **MarkRoom:** a long video goes on a board after one encode instead of up to four.

## Build 2026-12-24.180430 · version 2026-12-24.180430

- **Video rules in their own file:** the rules only video work needs moved from CLAUDE.md to `~/.claude/rules/video.md`. Claude
  loads them when a video file is opened, and reads them first for any video work, so other chats start lighter. A video rule
  you changed yourself stays in your CLAUDE.md as you wrote it.
- **Project notes:** what Claude keeps between chats is now grouped by project, holds only the current state, and is filed as it
  is written; finished history goes to an archive, never deleted.
- **House notes:** their list is grouped by job, each group saying when to open it.
- **Clean-ups:** a clean-up check now splits every code file over 800 lines by area in the same round.
- **Updates:** where you changed one rule in CLAUDE.md, only that rule stays as you wrote it; the ones beside it take the pack's
  update. The check at the end of an update no longer calls your own rules a difference.
- **PulseWise:** its panel scrolls after you click in it, instead of jumping back to the top, and its time left goes by what was
  measured, so one odd step no longer shows hours for a job that is minutes from done.
- **Folio:** after a fold, every rule set in the chat stays in view, and what you are working on is kept in full. In Automatic it
  folds a little before the ceiling, so a long reply no longer runs far past it.

## Build 2026-12-24.165834 · version 2026-12-24.165834

- **PulseWise Live for Windows 0.9.3:** Nudge and the button that tucks the list away now sit down the right side of the open list,
  instead of along its top. The Mac app is unchanged.

## Build 2026-12-24.122217 · version 2026-12-24.122217

- **Owner's code on the Mac:** on an owner's Mac the code window now floats on the screen, as it does on Windows, instead of
  opening in the side panel.

## Build 2026-12-24.093449 · version 2026-12-24.093449

- **Renders are protected:** a small check now stops Claude when a command would delete a render or preview for good. Copying,
  moving and the Trash or Recycle Bin still work. Setup adds it on Windows and Mac; delete `~/.claude/hooks/keep-renders.py`
  to turn it off.

## Build 2026-12-24.082800 · version 2026-12-24.082800

- **First stills:** where a video has no set look yet, the first stills differ in style, styles are never ranked against each
  other, and a look that is set stays as it is.
- **Wipes:** scenes start on a hard cut; a wipe comes only when you ask for one or the video's style works with it.
- **Rules that hold by themselves:** when breaking a rule can't be undone, or the same mistake keeps coming back, Claude offers
  an automatic check instead of more written rules.
- **Updates:** a line of the pack in your own CLAUDE.md sections that you never changed now takes its new words; one you changed
  or removed stays as you left it.
- **Owner's code:** on an owner's computer one right code counts for 30 minutes, in every chat, and a timer keeps the time.

## Build 2026-12-23.185616 · version 2026-12-23.185616

- **PulseWise Live for the Mac:** this setup file now carries the Mac app too (0.9.2, macOS 14 or newer, Apple silicon and
  Intel), beside the Windows one. A chat that finishes stays green in the pill until it is opened, for up to 2 hours, on
  both systems.
- **Lighter rules for Opus 5.6:** a new rule says to test once by risk and to give the goal, not every step. Rules said
  twice or against each other are settled: where to take a cut's edges from, and the size of vertical clips.
- **Skills:** the animation, cutout, figure-drawing, logo-recreation and markroom skills lose old history, doubled lines and
  dead pointers. Picture searches are told to stay narrow.
- **PulseWise:** truer times after a list is cut short, and shorter notes to Claude.

## Build 2026-12-23.073708 · version 2026-12-23.073708

- **New skill figure-drawing:** people, hands, heads and poses drawn in code come out right: pose first, measured against a
  reference, checked side by side before you see them. It never sets the look.
- **Two new rules:** a held object follows the hand that holds it (near hand in front of the body, far hand behind), and a
  drawing is never squeezed to show it turning.
- **PulseWise Live (optional):** a small app that shows PulseWise's progress in a pill on the screen: on Windows,
  and on a Mac where the setup file carries its Mac version.
  Setup asks, with no as the default. It isn't registered with Apple or Microsoft, so the computer may warn about it.

## Build 2026-12-22.101201 · version 2026-12-22.101201

- **Checking cuts:** loudness alone can miss a word's soft ending, so the house note now says to listen for the voice itself, leave
  about 0.1 s after it, and never split audio on loudness before transcribing.
- **PulseWise:** Nudge writes nothing in the chat, and a bar no longer stays on "waiting" over a last count that was never sent.
- **Updates:** a line the pack adds to a section your CLAUDE.md already has now arrives with an update; one you removed stays removed.

## Build 2026-12-22.040624 · version 2026-12-22.040624

- **Rules:** eleven of the longest global rules are shorter, with their details in the house notes they name; the list of
  house notes no longer repeats every file name. No rule was dropped.
- **Folio and PulseWise:** ready for Opus 5.6 and Sonnet 5.6 (window, prices, estimates by model), and PulseWise reminds
  Claude less often.
- **MarkRoom:** its skill loads less than half as much text each time; the rest is in files read when needed.

## Build 2026-12-22.033038 · version 2026-12-22.033038

- **PulseWise:** a step Claude ticks done without first marking it started is now ticked when the turn ends, so the
  bar no longer stays open over a finished list; a step not started yet shows its estimate ("estimate 8 min") instead
  of a time counting down.

## Build 2026-12-18.053138 · version 2026-12-18.053138

- **Clean-up rule:** the house clean-up check is now a nine-step method (scope since the last check, baseline tests, a
  script pass, nine kinds of problem, fixes in a set order, a ledger line), with code kept in area files and a map.
- **Setup:** an update says the rules block was merged only when the merge changed something; older setup zips in
  Downloads or Desktop are described as they are handled (listed for you to decide); unused code for memory and project
  files removed; the update rules have their own test.
- **MarkRoom:** videos attach to notes like pictures; "Whole video:" in Copy all notes; clearing a text mark's words
  keeps the note; a shorter cue; fixes from a full clean-up.
- **PulseWise and Folio:** fixes from a full clean-up (scroll hold, other chats' time left, late keep-warm and fold-note
  costs, saving notes kept per session, stylesheet keywords no longer hidden as codes).

## Build 2026-12-15.234452 · version 2026-12-15.234452

- **PulseWise:** the task list survives an app restart and a compaction; the turn's end leaves steps that never
  started open, Claude's own unfinished count shows as waiting rather than running, and Claude is told when it ticks a
  step whose listed parts were left empty.

## Build 2026-12-15.070640 · version 2026-12-15.070640

- **The owner's edition** (full setup file only): its tool lock installs with a Mac's own python3 (3.9), and it now
  blocks a shell command only when a locked tool is what the command writes to; commands that only read a locked file,
  quote its path, or write a note that mentions it go through.

## Build 2026-12-12.195636 · version 2026-12-12.195636

- **PulseWise:** a step can no longer be ticked done if it never started; Claude has to start it with its count first.

## Build 2026-12-12.181016 · version 2026-12-12.181016

- **MarkRoom:** video tabs get a playback speed menu (0.25× to 2×, pitch kept) and N toggles 2× and back.

## Build 2026-12-12.075202 · version 2026-12-12.075202

- **New skill real-sound:** the one place to start for sound effects. It says whether `real-sfx` (your own libraries,
  frame-exact placing, levels) or `sound-effects` (bundled CC0 kit, beat grid, measured loudness pass, licence check)
  does the job, and holds the rules both follow. Both stay installed as they were. The sound line in CLAUDE.md points
  at it.
- **Shorter CLAUDE.md:** the Motion, Cut-out characters, Cut-out pieces sheet, Review pages and After Effects lines are
  now short pointers to the `animation` and `markroom` skills, which already held every detail (checked clause by
  clause; the two the skill only implied, a limb never past the cloth's side and a different camera ease only where a
  move needs it, are now written into it). The rules are unchanged; every chat reads about 5,400 fewer characters.
- **Folio (claude-tools 389697d):**
  - every fold goes deep, down to what never folds, and the newest work kept word for word is sized to the model's
    window (4%, between 10k and 40k); on a smaller window the fold points come down so a fold starts before Claude
    Code would compact;
  - keeps the prompt cache warm while you're away: a tiny check-in 55 minutes after a reply, at most 3 in a row (a
    setting, on by default);
  - small-window mode: on a window of 200k or less Folio picks the setting itself and keeps its own part to 5%;
  - the real saving is counted request by request, in plain tokens too, with each fold's payback in a fold list;
  - Suggestions lists ways to cut what every message reads again, each shown in full before **Do it** changes
    anything, with a backup and **Undo**; **Got it** puts a row away.
- **PulseWise (claude-tools 0856ebc):** one time-left wording everywhere ("6 min left"), an opened point's own time
  left, a hover note on where the time left comes from; the band scrolls after a click in the desktop app; "Listed
  below" waits its turn and adds up; where the app has no wrap_up tool, a turn's end still ticks the points whose
  work is over; quieter hover notes.

Restart Claude Code after the update.

## Build 2026-12-08.181010 · version 2026-12-08.181010

- **Folio (claude-tools a3d5350):**
  - the panel shows the real saving: what the chat would have cost with Claude Code's own compaction, less what it
    really cost, every cost counted at each model's own prices, with Folio's own cost in its hover note;
  - deeper folds after an hour idle and at the fold point, using only summaries already made;
  - pictures count in a fold's size, and the newest work keeps its pictures after a fold;
  - the fold point says what the whole context comes to then ("about 680k in context");
  - the brief closes done items (follow-ups for you stay open) and says "To-dos";
  - each task shows how much of it is folded; opening a task hides the others; empty chunks are hidden;
  - big chats no longer slow the panel or copy their transcript at every start; spare backups are moved to the bin
    only after you say yes;
  - the footer reads "Folio · ↓".
- **PulseWise:** every point's parts are laid out with the list, a beat stays still until its work starts, and a point
  laid out ahead shows its size beside "not started".

Restart Claude Code after the update.

## Build 2026-12-07.080854 · version 2026-12-07.080854

- **Folio (claude-tools bdbaa48):**
  - a bolder panel: the foldable figure large, with the mode lines as short hover notes;
  - "chunks" everywhere, older chats included;
  - two records of one chat join even after a fold;
  - the context never reads 0 after a fold.
- **MarkRoom:**
  - hold E to hide marks (a mark drawn while E is held stays shown), Shift+E toggles;
  - tabs past the row's edge get a fade, chevrons and a thin scroll bar.
- **PulseWise:** a press anywhere on Done or Other pulses works, and its highlight matches the button.
- **chat-archive:** a page built without the owner code keeps no sign of where private words were taken out.

Restart Claude Code after the update.

## Build 2026-12-07.054338 · version 2026-12-07.054338

- **chat-archive, a new look:** a dark theme by default, with a Dark / Light switch, and a sticky bar holding a day
  picker, a search over your messages, Expand all / Collapse all, and back to top.
- **chat-archive pages never hold private words:** owner codes, API keys, tokens, passwords and email addresses are left
  out with no trace, so a page you give someone shows nothing was removed. Only the owner code brings them back.
- **PulseWise (claude-tools ffd41b8):**
  - the time left reads right when a job's steps are uneven;
  - Other pulses draws its chevron like Done's;
  - a click anywhere on either button opens its list.

  Restart Claude Code after the update.

## Build 2026-12-07.042342 · version 2026-12-07.042342

- **chat-archive pages read as a conversation:** each exchange shows your message, then Claude's final reply to it.
  Claude's in-between messages, tool steps and automatic messages (task notices, other chats, Folio's notes) are
  folded into one "Claude's working" block, and are never shown as yours. Day links and Expand all / Collapse all
  buttons sit at the top.

## Build 2026-12-05.203440 · version 2026-12-05.203440

- **PulseWise (claude-tools 9839efb):** on Windows the PulseWise logo is drawn a little smaller, so it looks the same
  size there as on a Mac. Restart Claude Code after the update.

## Build 2026-12-05.130348 · version 2026-12-05.130348

- **PulseWise (claude-tools e2c227a):** opening a beat or Other pulses is instant again: the credit lockup's outlined
  words are drawn far lighter (the same shapes), as the app redraws every picture on each click. Restart Claude Code
  after the update.

## Build 2026-12-05.120854 · version 2026-12-05.120854

- **PulseWise (claude-tools 93c038c):** when one job's steps are a point's sub-tasks, each sub-task shows once, as a
  segment of the opened beat's bar with its step's count, instead of also as a list with no numbers. Restart Claude
  Code after the update.

## Build 2026-12-05.114201 · version 2026-12-05.114201

- **PulseWise's bars draw again (claude-tools 3270333):** build 092512 embedded a font in PulseWise's and Folio's
  pictures, and the desktop drew those pictures as plain text, without the bars. No picture carries a font now; their
  text is in the system fonts, as before. MarkRoom keeps IBM Plex Sans and JetBrains Mono. Restart Claude Code after the
  update.

## Build 2026-12-05.092512 · version 2026-12-05.092512

- **The tools, as on GitHub today (claude-tools c8c8050):** one logo lockup in Folio, PulseWise and MarkRoom (the bare
  mark, the name in Bespoke Sans and the credit in Hubot Sans, bundled with each tool), and one interface font (IBM Plex
  Sans, with JetBrains Mono for MarkRoom's timecodes and file names) wherever a tool draws its own text. PulseWise's
  beat names sit under their own beats, an agent whose title names several points fills each of them, and the
  "Done · N" chevron is a drawn icon. Restart Claude Code after the update to load them.

## Build 2026-12-05.011704 · version 2026-12-05.011704

- **The tools always come from the latest on GitHub:** a setup install or update now checks Folio, PulseWise and
  MarkRoom (where installed from GitHub) against claude-tools and reinstalls any whose files changed, even when its
  version number stayed the same. Restart Claude Code afterwards to load them.
- **An update never removes what's already on your computer:** a skill, note, CLAUDE.md line or list entry the pack
  doesn't ship stays exactly as it is. A CLAUDE.md line that names a retired skill but holds words of your own keeps
  them: only the old skill's name changes. Lists such as your own skills keep their extra entries. The end of every
  setup lists what is only on this computer (kept), with each path.

## Build 2026-12-04.212648 · version 2026-12-04.212648

- **Folio's folder structure is yours to change:** ask Claude to change how projects are laid out. It asks whether the
  change is for this project or all projects, settles a few questions with you, and shows the new structure in chat
  before saving it on your yes. Work/ stays as it is, and no folder is made until something goes in it. With nothing
  changed, the rule is as before.

## Build 2026-12-04.093038 · version 2026-12-04.093038

- **PulseWise and Folio as they are on GitHub today:** PulseWise puts unplanned work (a retry, a re-encode, an extra
  upload) on the bar as its own part, points long foreground commands at the helper, asks about a part that has stalled,
  keeps codes, keys and tokens out of everything it sends or writes, and says once when it needs a restart to load an
  update. Folio sets unlock codes apart with its other private items.
- **The tools, from the Mac's notes (2026-12-04):** Folio keeps one record for a chat that Claude Code carries on under a
  new session id (records already split are joined once), and a fold keeps every tool result linked to its call, so a
  finished call no longer shows as running and the "messages weren't loaded" notice stops (chats folded before are mended
  once). PulseWise shows each piece of work once (a job takes over Claude's count), keeps timers and waits off the bar,
  keeps the bar while counted work runs, and shortens labels only by cutting. MarkRoom publishes on the new
  claude-artifacts server and has a calm two-row header. Each tool has its new mark beside its name and credit.
- **Two new house rules:** "No black edges" (a scaled or moved picture covers the whole frame on every frame) and
  "Learnings, not data" (a skill holds what was learned, never the data it was learned from).
- **animation:** "A long story block works" no longer quotes one video's result.
- **The pack builder** warns about any table (.csv, .tsv, .xlsx) inside a skill folder, the breakdown template excepted.
- **Mac:** remove the "From the Mac (2026-11-07…)" paragraph from `house-private/setup-pack.md`; the `--fill` marker bug it
  warns about is fixed (the fill step skips text inside `@@…@@` markers), so your copy matches the master again.

## Build 2026-12-02.174539 · version 2026-12-02.174539

- **The tools as they are on GitHub today** (c7e016c): Folio keeps Claude Code's window at a million in Automatic, and
  PulseWise keeps the bar true at every reply.
- **The owner's edition** (full setup file only): its own skills updated.

## Build 2026-12-02.173623 · version 2026-12-02.173623

- **This build carries the changes below** (builds 2026-12-02.160336 and 2026-11-30.204059 were setup files only).
- **Folio keeps Claude Code's window at a million** in Automatic: it saves `/autocompact 1000000` as a chat opens, so
  Claude Code's own 'auto' can't lower it later and Claude Code never compacts before Folio folds (the tools as they
  are on GitHub today).

## Build 2026-12-02.160336 · version 2026-12-02.160336

- **Updates fix lines that point at a retired skill.** When a skill is merged into others, an update now also replaces
  any line of this computer's CLAUDE.md sections that still names it with the new pack's line of the same label, so
  CLAUDE.md never points at a skill the update has just moved to the backup. Other lines stay as you have them.
- **A new house rule: small changes yourself.** A small, clear change (a few lines in a known place, a wording, a value,
  a one-file fix, even with a quick rebuild or one test run) is made directly in the chat with a quick check, not handed
  to a subagent (`small-changes-directly.md`, and a line in CLAUDE.md).
- **PulseWise keeps the bar true at every reply.** Claude reads the bar's jobs and its agents' state before anything
  else, ticks the points whose work is really finished and refreshes the counts of the running ones; PulseWise never
  ticks a point itself. Any extra work an agent decides on (a rerun, a side check, a fix) gets its own step as it starts.
- **The owner's edition** (full setup file only): its own skills updated.

## Build 2026-11-30.204059 · version 2026-11-30.204059

- **Setup uses less of your plan's limit.** The setup chat stays small: it asks your questions and writes the report,
  and hands the long install, its clean-up list and the tests to a background agent on a smaller model (Sonnet). Long
  commands run in the background and only their summary lines are read, so the chat no longer re-reads whole logs.

## Build 2026-11-30.133518 · version 2026-11-30.133518

- **Only the general setup comes to your computer.** The setup builder (`make_pack.py`, its prompt, changelog and
  templates) and the pack owner's own notes about building and locking setup files are no longer part of the general
  pack. An update moves the copies an older setup file left here to the backup folder, and the owner's old notes too,
  including ones an older update kept in `~/.claude/house-private/`. A file you changed is listed for you to decide.
  Your install records stay in `~/.claude/setup-pack/`.
- **One UI / UX skill.** The 13 separate UI / UX skills are now one, `ui-ux-design`, which opens only the part a job
  needs: design and layout, interaction, usability and accessibility audits, worst-case data, and motion. An update
  moves the 13 old ones to the backup folder.
- **PulseWise as it is on GitHub today:** follow-ups to an agent get through in auto mode, a finished job closes all its
  steps, a sub-task list sent again replaces the old one, an agent doing several points gets one progress job per point,
  and a beat an agent's job reports shows the whole job's %.

## Build 2026-11-27.205541 · version 2026-11-27.205541

- **This setup file carries the changes above** (build 2026-11-27.184752): the new note-the-edit-cuts house rule, Folio
  starting new chats on the settings picked last, and PulseWise's bug-hunt parts, one-thing beats and real-unit counts.

## Build 2026-11-27.184752 · version 2026-11-27.184752

- **A new house rule: note the edit's cuts.** When voiceover pieces are cut out of an edit, the edit's picture cuts around
  each piece are noted too, and every animation and footage (FF) insert starts and ends exactly on them, so no few frames
  of the neighbouring shot show before or after (`note-the-edit-cuts.md`, and a line in CLAUDE.md's Cuts rule).
- **The tools as they are on GitHub today:** Folio starts a new chat on the settings picked last; PulseWise lays out parts
  only for two or more named things, and test steps count their checks.

## Build 2026-11-27.071514 · version 2026-11-27.071514

- **This setup file carries the changes above** (build 2026-11-27.071403): the three tools as they are on GitHub today
  (MarkRoom's own rules and Windows fixes, PulseWise's four aims, list layout and fold-down chevron, Folio's work-shaped
  folders) and the setup guide without its outdated lines.

## Build 2026-11-27.071403 · version 2026-11-06.073618

- **The three tools work the same without the setup pack** (a GitHub install gets these from the tools' own update,
  dated 2026-11-27):
  - **MarkRoom** carries its own rules: "the dashboard" means the MarkRoom, things are *in* it, each changed file gets
    its own link; every pick sheet goes in it, a tab per sheet; new boards in `Work/MarkRoom/<name>`. On Windows its
    notes script no longer needs `PYTHONUTF8`, and boards build from PowerShell too.
  - **PulseWise** tells Claude what the bar is for in four plain aims, lays out each new list with a small model, fills
    a listed sub-task with the job that does it, keeps the heading over the bar, and folds down to one row with a
    chevron in its top-right corner.
  - **Folio**'s folder rule shapes folders to each person's work and keeps every version; FolioPack opens faster on big
    projects.
- **The setup guide and prompts** no longer list "independent steps in parallel" and "long jobs on the progress bar" as
  house rules (PulseWise carries them now), and describe the bar as it is: a heading over it and the point under way,
  no time left.

## Build 2026-11-27.030814 · version 2026-11-27.030814

- **MarkRoom** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-26):
  - One board for several chats in a project: each tab's Send reaches the chat that posted it.
  - A whole-file note counts on its tab, in the Version list and in the close-tab message.
  - A note's colour: a note with no marks takes the colour picked; changing it in the note box changes the note and its
    timeline marker, not its marks.
  - A first click on a mark picks its note, a second click picks that one mark, and Delete removes just it.
- **PulseWise** (same, dated 2026-11-26): each task list gets a heading over the bar; a task's parts are sub-tasks with
  their own counts, shown when you open its beat (a bar split per part, or a list); every task is counted from its
  start; Claude is told about work done twice.

## Build 2026-11-25.055932 · version 2026-11-25.055932

- **This setup file carries the house rule "Footage rows first"** (below), which the setup file before it didn't
  have yet.

## Build 2026-11-25.054844 · version 2026-11-06.073618

- **New house rule, "Footage rows first"** (`footage-rows-first.md`): when a breakdown row asks for found footage or
  archival pictures (type FF, FF in its ADD. column, or footage named in its notes), Claude sources them before the
  first still, posts the numbered sheet in the MarkRoom, waits for the picks and plans the animation around them. If
  it's unclear whether the footage goes inside the animation or beside it in the edit, it asks first. CLAUDE.md, the
  house README and "Ask before building" point to it.

## Build 2026-11-25.053034 · version 2026-11-25.053034

- **MarkRoom** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-25, later):
  - Notes move along the video timeline: drag a pin to move its moment, or a range note's in or out end to move that
    end; Shift + drag slides the whole range. Range notes show an in and an out wedge, each pointing outward.
  - When the tabs are wider than the board, the tab row keeps the open tab in view as the board opens or updates.
- **PulseWise** (same, dated 2026-11-25): a point not yet done is drawn as big as Claude's estimate for it, so the
  points ahead show the work they hold.

## Build 2026-11-25.041240 · version 2026-11-25.041240

- **Folio** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-25): FolioPack's Saves to box reads "Enter path here", and the line under it reads "Default path:" and the
  default folder, which still glides when it is too long.
- **MarkRoom** (same, dated 2026-11-25):
  - A tab's Version dropdown lists its files newest first by when each was added, so "· latest" is always the newest.
  - Boards publish on the Claude app's runtime 0.2.96: on its newer runtimes 0.2.98 and 0.2.99, Send notes to Claude is
    refused. A board already on one of those needs one republish to move back.

## Build 2026-11-24.214028 · version 2026-11-24.214028

- **Folio** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-24, later and later still):
  - FolioPack shows a loading box when a look through the project takes over 2 seconds: what it is doing, the time
    since it started, a bar, and each step with its count and its own time.
  - It looks through a big project faster, and Close stops a look. The default folder's whole path shows under Saves
    to, gliding when it is too long.
  - A pack carries a MarkRoom board's files and notes, never the board's link; the other computer makes its own board.
  - Pressing Automatic runs `/autocompact 1000000`, and Watch puts back what was there before.
- **MarkRoom:** a board of several files no longer shows a count of its images and videos beside its name, and the
  Marker tool's key is M (it was P).

## Build 2026-11-24.114652 · version 2026-11-24.114652

- **Folio** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-24): a call whose text is one of Folio's "[Folio stripped this …]" notes (an old call copied from context
  into a new message, brief or file) is refused, and Claude is told to write the text out, recalling the part first if
  it needs the words; reading, searching and Folio's own tools are left alone.

## Build 2026-11-23.210018 · version 2026-11-23.210018

- **Folio** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-23, later): FolioPack lists a project by its own folders, with the Renders folder as it is kept (Drafts, then
  Final, each with its animations), and opens faster: Haiku sorts at low effort and isn't asked again for 6 hours about
  files it gave no answer for.

## Build 2026-11-23.183626 · version 2026-11-06.073618

- **animation skill:** a growing line is the real line, shorter: its taper or tip shape travels with the moving end on
  every frame (never a flat masked cut), its start meets its source, and an arrowhead or dot on its end is parented to
  that tip. The rule is in the skill's short list, `references/easing.md` (section 5) and
  `references/house/motion-rules.md`.
- **Folio** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-23): a project-folders rule in every chat (Animations, Renders by stage and animation, Segments, References,
  Work, a README at the top), and Claude offers to tidy a project that has drifted, moving files only on a yes; a copy
  of each chat's Folio files in the project's Work folder; FolioPacks saved in `Work/Folio/Folio packs` by default; the
  note on where a project keeps its files now follows the rule; FolioPack no longer hangs on a chat whose quoted script
  is full of JSON.
- **PulseWise** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-23): Claude's own count stands aside when a point's background jobs report its work, and one slow call (an
  upload, a publish, a render) no longer sinks its beat.

## Build 2026-11-21.192858 · version 2026-11-06.073618

- **A new house rule, "Notify when waiting"** (`house/notify-when-waiting.md`, and a line in CLAUDE.md's Communication
  rule): when work stops because it needs the person's input, Claude sends a notification and opens its message with
  exactly what's needed, numbered, with the suggested answer.
- **Folio** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-21): a redesign of how Folio keeps a chat: parts and tasks, a ledger of rules, decisions and values, a
  folded history with a fixed budget, folds in real tokens between a ceiling and a floor, faster recall, a log, and a
  reworked panel. Each chat's saved data upgrades the first time it loads, keeping every part's number.

## Build 2026-11-20.232941 · version 2026-11-06.073618

- **animation skill:** text that moves, scales or sits under a camera move in an HTML / HyperFrames animation is
  outlined to SVG paths at build time with the new `scripts/outline_text.cjs` (fontkit, kerning and ligatures), since
  live text snaps to whole pixels and jitters during slow moves. The rule is in `references/easing.md` (section 4 and
  the checklist) and in the skill's short list.
- **MarkRoom** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-20): the save status beside "Notes on the whole image" is a short word that is never cut off, with its full
  sentence on hover; a failed save shows its whole message under the heading.
- **PulseWise** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-20): a stopped command or agent ends the jobs it reported with, and a job silent for 2 hours leaves the bar;
  each job lands on its own agent's beat, with the progress lines added to agents' briefs by PulseWise itself; steps
  count what is inside them; names read better; short lists aren't asked for an estimate; hover boxes no longer stay
  up after the pointer leaves.

## Build 2026-11-20.130316 · version 2026-11-20.130316

- **Folio** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-19): as a chat starts, Folio reads where the project already keeps renders, editing projects, references
  and sound, and tells Claude to save new files of each kind there; it never moves a file. Auto-save, backup and
  scratch folders don't count; the `projectLayout` setting turns it off.

## Build 2026-11-19.125247 · version 2026-11-06.073618

- **PulseWise** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-19): Claude counts its own work on each point, so a beat fills from real counts (no more empty "no count"
  part); servers and watchers stay off the bar; a command and the job its script starts show as one bar; list
  changes show at once; a long name gets a short label from Haiku; each new list gets Claude's estimate, logged
  against the real times in `~/.claude/progress/eta-log.jsonl`; Other pulses shows every local chat on this computer
  and finds the app's chat records where the Store app keeps them now, so finished chats leave once seen.
- **Setup guide:** its PulseWise lines say so, that Other pulses covers every local chat, and that PulseWise now uses
  a little Claude usage (short notes, and a Haiku call for an overlong name).

## Build 2026-11-19.083758 · version 2026-11-19.083758

- **MarkRoom** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-19): a link to a live round opens it when the link opens a closed board; a new round comes forward only in
  the tab on screen or a related tab (`build_board.mjs --for "<tab>"`), elsewhere it only shows a notice; the Version
  list sits at the far right of the header. Boards get the new page from their next republish.

## Build 2026-11-17.003707 · version 2026-11-06.073618

- **Rules:** a MarkRoom file link is the one the skill's `build_board.mjs --link <file id>` prints: `#open-<file id>`,
  or a plain `#<file id>` on a board whose published page is older than `#open-` links (such a page opened the first
  tab for them). CLAUDE.md's review-pages line and `dashboard-means-markroom.md` say so.
- **MarkRoom** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-17): the page carries its version, `--published` records which one a board runs, and the current page also
  opens a plain `#<file id>`, a live round included.

## Build 2026-11-15.125802 · version 2026-11-15.125802

- **Windows:** the Bonjour note no longer offers a Bonjour update, which turned out not to stop the "Local Security
  Authority" pop-up: 3.1.0.1, the newest, is blocked too. The note now shows wherever Bonjour's name-lookup add-in is
  in Windows' name-lookup list and LSA protection is on, whatever the version, and gives the two `regsvr32 /u` lines
  (the user's to run as administrator) or uninstalling Bonjour.
- **PulseWise** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-15): a job's counts land on its own point (a job run through a shell or interpreter is matched to its
  command by the script it runs or its name), and every name the bar shows is kept to 32 characters, summarised.
- **Folio** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-15): the Custom slider's knob is larger, sits on the track's centre and covers the rounded end at the
  lowest and highest stops; the fill blends from blue to amber between 500k and 550k, and nothing lags a drag.

## Build 2026-11-14.203815 · version 2026-11-06.073618

- **Rules:** the owner code may be used again only within 30 minutes of when it was typed in the chat; after that,
  Claude asks for it again. Only the time counts (`locked-needs-the-code.md`).
- **Folio** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-14): a fold leaves one short line in the chat, and Claude gets the folded history in a context block of its
  own. FolioPack's "This chat" also lists files made or used by shell commands (renders above all), and renders are
  grouped under their animation's name.

## Build 2026-11-14.130117 · version 2026-11-14.130117

- **PulseWise** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-14): the beats' click and hover areas line up with the beats again, and the bars are pressed level with
  where they are drawn.

## Build 2026-11-14.011914 · version 2026-11-06.073618

- **Rules:** a new, soft one: where an interface or graphic needs an icon, use a real one (SVG or an icon set, sized
  and centred with its text) rather than an emoji, emoticon or symbol; a style that calls for emojis wins
  (`icons-over-emojis.md`).
- **MarkRoom** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update, dated
  2026-11-14): Claude replies to each note as soon as its change is made, and marks the notes done once the new round
  is up. Each note's state is kept in its own fields, and moving a mark after a reply opens the note again.
- **Setup file builder:** the PROMPT.md beside a new zip gets the build's date, so the two sort together in a folder.

## Build 2026-11-13.095559 · version 2026-11-06.073618

- **Rules:** the clean-up check also looks for implicit state machines: a mode or lifecycle spread over several flags,
  timers or maybe-empty values, each listed with its states and how it can go wrong (`cleanup-check.md`).
- **The three tools** (in a setup file that carries them; a GitHub install gets them from the tools' own update, dated
  2026-11-13):
  - **MarkRoom:** the tool bar's dividers are centred and both drawn; Alt/Option + arrows switch tabs (← / →) and
    versions (↑ / ↓), and moving a tab is Alt/Option + Shift + ← / →. Failed note saves are retried, words in the
    whole-file note survive Claude replying, empty drafts are dropped, undo goes to its own file, and a lost
    connection reconnects.
  - **Folio:** after `/clear` nothing from the old chat comes back; "Folding…" and "Packing…" never stick; new output is
    saved word for word while older parts are summarised; recalled and pinned answers are looked up again once newer
    parts could change them, and Unpin sticks.
  - **PulseWise:** a job that stops reporting waits instead of failing, with no false "Stopped" toast or flash; a turn
    that ends with points open reads "waiting for your reply"; dead jobs don't come back on reload. The progress helper
    treats `sys.exit(0)` as done.

## Build 2026-11-12.074024 · version 2026-11-12.074024

- **Owner's edition:** a line in the Personal section that ends in `<!-- this machine only -->` (a note about one
  computer's hardware or paths) stays on that computer: the builder leaves it out of both the Mac's and Windows'
  sections, and names any Personal line about "this PC" or "this Mac" that isn't marked. The Personal section also has
  three lines it lacked on one computer.

## Build 2026-11-12.050711 · version 2026-11-06.073618

- **Rules:** the owner code. A code typed recently in the same chat, for the same work, can be used again for a rebuild
  right after; one given a long time ago is asked for again (`locked-needs-the-code.md`).
- **MarkRoom** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update): a board
  you come back to opens where you left it (file, zoom, spot, a video's moment), and switching video versions of the same
  length keeps the playhead even when their beat labels differ.
- **Windows:** the bootstrap checks Bonjour's version. A Bonjour older than 3.1.0.1 is what brings up the "Local
  Security Authority" pop-up at start-up; Claude now offers the update to 3.1.0.1 (one winget line, with an
  administrator prompt), which stops it. With 3.1.0.1 or newer the note no longer shows.

## Build 2026-11-07.232208 · version 2026-11-06.073618

- **Rules:** a new working rule, **Releases**: a change that several packages or editions share goes into every one
  that carries it, in the same release, each tested as a first install and as an update over edited, deleted and added
  files (`release-every-package.md`).

## Build 2026-11-07.225800 · version 2026-11-07.225800

- **MarkRoom** (in a setup file that carries the tools; a GitHub install gets it from the tools' own update): dragging
  the playhead on a video's timeline shows the frames as it goes, and so do held arrow keys and the −1f / +1f buttons.
  Clicking or dragging on the timeline, or dragging a tab, never selects text. New boards keep a keyframe every half
  second in their review videos, so the preview keeps up with the drag.
- **Your own changes** stay through an update in the owner's edition too, for every file its last install recorded:
  the new version is parked beside it, as in the general edition. A pack file you deleted stays deleted, and
  `sync.py news` now says so instead of listing it as new.

## Build 2026-11-07.220800 · version 2026-11-06.073618

- **The tools from GitHub** update through the tools repo's `UPDATE.md`: only the tools whose files changed, and also
  when an update keeps their version number (`claude plugin update` alone missed those).

## Build 2026-11-07.215142 · version 2026-11-06.073618

- **Updates:** setup first checks whether this computer has the pack already. If it does, it shows what's new, keeps the
  choices made before (transcription languages, Higgsfield), writes only the files that are new or changed, skips the
  one-time steps unless something in them changed, and ends with a short update report.
- **What's new:** `sync.py news` lists what a setup file changes on this computer: these entries and the files, by area.
- **The ElevenLabs block hook on Windows** now runs without a shell (exec form). In a chat that started before Git was
  installed it no longer blocks every command until the app restarts. The older entry is converted.
- **Settings:** an update saves its changes to `settings.json` again. Before, only a first install did, so changes to
  an existing settings file (the hook above, among others) never reached a computer that already had the pack.
- **Line endings:** every text file the pack writes uses LF on every system, a `CLAUDE.md` or `settings.json` an older
  pack left with Windows line ends is converted, and the video-use path patch applies again on Windows.
- **yt-dlp** is installed without its own second copy of FFmpeg.
- **HeyGen's skills:** a file that is an older copy from HeyGen is updated instead of being kept as yours; a newer one is
  kept and named as newer. Only files HeyGen never published count as your own changes.
- **HeyGen's retired skills** (hyperframes-animation, -audio, -core, -creative, -keyframes, -studio and motion-graphics)
  are now HeyGen's last version before it retired them, from 21 October 2026.
- **earshot's tool** installs with `sync.py earshot`, asked about with the first questions, at the version the pack was
  checked with.
- **The cut-out test** uses a CC0 museum photo that comes with the pack.
- **watch on Windows:** a fallback when WhisperX's model download fails with a symlink error.
- **real-sfx** is set up without its made-in-code UI sounds, which the house rules never use.
- **Clean-up** never lists the Claude app's own synced-skills folder.
- **Rules:** whenever Claude changes something in a MarkRoom, its message links straight to the file that changed.
- **Building a setup file:** notes that point at files outside `~/.claude` are flagged, so a setup file stays complete
  on its own.
- **The tools from GitHub:** MarkRoom's links open the file that changed; PulseWise files a background job under the point
  it was started for, and on Windows flashes the Claude app's taskbar button when long work finishes while the app is
  behind other windows; Folio's context bar names each part's tokens below and above the fold-back line, and the room
  left before the fold.
