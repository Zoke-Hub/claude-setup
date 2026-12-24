---
name: project-notes
description: Notes kept between chats (memory) are grouped by project in their index, hold only the current state, and are filed as they are written - update the note that covers it, else start one and list it; finished history goes to an archive folder
metadata:
  type: feedback
---

Notes that only grow stop being read: the current state gets buried under old ones, and every chat pays for the whole file.

**Filing a new fact, every time:**
1. Look in the index (`MEMORY.md`) under its project. A note that covers it already: change that note, replacing what is no
   longer true. Never add a dated line under an old state.
2. No note covers it: a new file, one topic, with a description that says when to open it, listed in the index under its
   project. A new project gets its own heading.
3. One home per fact. A state, a version or a list of what waits lives in one note; the others link to it.
4. Something finished or replaced: move it to `archive/` beside the notes, with its date in the name, never deleted. The
   archive isn't listed in the index; it is there to search.
5. A note that passes about 6 KB, or holds two topics, is split or trimmed the next time it is touched, its history to the
   archive.

**The index** is short, since every chat loads it: a heading per project saying when to open the group, one line per note.
Open the group for the job at hand and leave the rest closed.

**Why:** a release note had grown to hundreds of dated lines while its own title still gave a state from weeks before.

**How to apply:** on every save, and when a clean-up touches a project's notes. Where a project has no `archive/`, make it when
the first note goes in. Related: [[general-rules-only]], [[keep-every-render]].
