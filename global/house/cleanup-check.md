---
name: cleanup-check
description: After a feature lands or a round of work is finished, run a clean-up check in nine steps - scope, baseline tests, a script pass, reading the changed parts for nine kinds of problem, a confirmed list, fixes in a set order, a full test against the baseline, and a ledger line; code is kept in area files with a map so a change only opens what it needs
metadata:
  type: feedback
---

Work built in rounds leaves things behind: code nothing calls, a second copy of logic, pieces no screen shows, timers
never stopped, comments that no longer match. Each makes the next change slower and riskier. A clean-up check finds and
fixes them, once per round, without losing anything that works.

## When, and who decides

- After a feature lands or a round of work is finished (a UI redesign above all): ask whether to run the check, as the
  turn's closing question with a button that is a whole answer. Once per round, on everything the round changed, and
  before any push or release.
- Where the owner has a standing answer (their Personal section or private notes), follow it and don't ask again. A
  project with its own rule (for example "only when I say") decides when.

## The nine steps

1. **Scope.** Open the code's own ledger file. Take its last baseline (a pushed or tagged commit, or a saved copy) and
   list what changed since. Files the last check marked *not covered* count as new. No baseline: everything is new; say
   so. Size it: *small* (a few screens, one area: do it inline), *medium* (a reviewer who didn't write it, where a
   fresh read is worth it), *large* (split by area among reviewers and builders, one lead; findings that cross areas get an owner before work starts).
2. **Baseline.** Before changing anything, run the tests on the code as it stands. Note every failure and its cause (a
   stale test or a real bug). The backup, the brief, the lists and the tests themselves live in the project, never in a
   temp or chat folder.
3. **Script pass.** Run the project's clean-up script over the whole code: unused names, files and styles; messages and
   keys with one end missing; repeated blocks; timers and listeners never stopped; dated markers; tests naming things
   that are gone; files over the size limit; motion in the changed lines. Its output is candidates, not findings.
4. **Read.** Read the changed parts, the function around each, and the older code they call, read, copy or sit beside
   (found through the code's map or by search). Never read whole files for this. Look for nine kinds:
   - **dead code:** never called or reached, or behind a switch that is always off;
   - **duplicates:** the same work in two places, the same job done by different code, the same value or list kept twice;
   - **unused things:** components, styles, assets, options, permissions, stored keys, messages;
   - **needless complexity:** anything that can be removed or flattened with no caller noticing;
   - **implicit state machines:** a mode held in several flags, timers or maybe-empty values: list its states, what
     moves it, and the concrete way it goes wrong;
   - **loose ends:** something started and not stopped on every path; an error nobody catches;
   - **leftovers with a date:** one-time moves, old-version fallbacks, test hooks, traces: each gets the version it
     can go in;
   - **unfinished or dropped plans:** a greyed or "coming soon" item, a setting nothing uses, a program installed for a
     plan that changed. Read the keep list again each time: is its reason still true? Before a release, each one is
     connected, removed or asked about. Large tools are installed only after a small proof that the plan works;
   - **stale words:** comments, help, docs and names that no longer match; private details in anything that ships;
   - **tests:** stale, flaky, testing what was removed, or missing for a changed behaviour.
   For an interface, also run the `ui-ux-design` skill's motion clean-up, but only when the script found motion in the
   changed lines, or on an interface's first clean-up. Video and animation renders are not part of this.
5. **Confirm and list.** Confirm each finding at the source: search the name as text across code, tests, pages,
   configs, installers and other tools, and think of names built at run time. Then one line each: id, kind, where
   (file, function, line), evidence, **sure** (high / medium / low), **risk** (none / changes what the person sees /
   needs a live check), **call** (*do* / *maybe* / *leave*) and the fix. Mark findings in older code reached through
   the new code.
6. **Decide.** Under the standing answer: fix every *do* and *maybe*; ask, together in one question at the end, only
   about fixes whose risk is "changes what the person sees". *Leave* items and anything put off go in the code's backlog
   file with the reason. Without a standing answer, the person picks from the list.
7. **Fix.** In this order: bugs (smallest change), removals, loose ends and state machines, duplicates and simpler code,
   words, then **splits**. One owner per file. After a group that changes behaviour or removes code, run the tests
   for the areas touched. A fix that changes behaviour gets
   a test that fails when the fix is undone. A style or markup that moved is compared before and after by script.
   Edit by hand, never by a scripted replace; afterwards check that only the intended files changed.
   **Splits** are part of every clean-up, never put off: every file the script finds over 800 lines is split in this
   round, along its areas (see "Code in area files"), once the other fixes are in. A split only moves code: whole
   sections go unchanged into the new files (a partial class, a module or an include, whatever the language allows),
   a script checks that no line was lost or changed, and the tests or a before-and-after comparison of the output
   prove nothing behaves differently. Each new file gets its header and the map is rebuilt in the same step. Where a
   file can't be cut without splitting one state machine or one long function, that piece stays whole and the reason
   goes in the ledger line.
8. **Prove.** Run the full tests once, on the build that will ship, and compare with the baseline: nothing that passed
   may fail. Do the live checks in one pass.
9. **Record.** One short line in the code's ledger file: date, baseline before and after, what was covered and **not
   covered**, counts (found / fixed / put off), tests. Update the backlog file and the code's map. A backlog item is
   re-confirmed at the source before it is used again; one put off three times is decided with the person (do it or
   drop it).

## Code in area files

- **Areas.** One area per file: one thing a person would name when asking for a change. The file can be described in
  one line without "and".
- **Size.** Aim for 300 to 600 lines. Over 800, the script reports it and the same clean-up splits it (step 7).
  Never cut one state machine or one long function across two files.
- **Names.** Named for the area in the owner's words, larger part first, so related files sort together; a folder per
  larger part past about a dozen files.
- **Shared helpers and state.** A helper moves to a shared file only when a second area uses it. Every piece of state
  has one owning file; others use it through that file's named functions.
- **Header and map.** Each file opens with three lines: what it holds, what it needs, what it gives. One `MAP.md` at the
  top of the code, built by script from the headers: each area, its file, the load order, and which tests cover it,
  plus a short "to change X, open Y" list.
- **Working with it.** For any change, open the map, then only the file it names and the files its header says it needs.
  A builder's brief names the files from the map. Tests are named after areas.
- **Splitting.** A split is a move, never a change: no fix, rename or tidy-up in the same step; it is its own build,
  proved unchanged before anything else is touched. Where a big file is one closed block whose pieces share variables
  and nothing joins files, first cut it into ordered part files that a small script joins back byte for byte; make the
  parts really separate files later, one at a time, where the gain is worth a full retest.
