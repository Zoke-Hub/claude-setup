---
name: test-once
description: Check work once, by its risk - the tests for what changed once, the full suite once at the end, no re-runs of what passed; risky changes get as much checking as they need
metadata:
  type: feedback
---

Newer models already check their own work, and repeated checking is where long tasks lose their time.

- Run the tests for what changed, once, and the full suite once at the end. Don't benchmark, compare old and new, or run
  passed tests again unless something changed since, or the person asks.
- A risky change (one that is hard to undo, a release, a bug that is hard to reproduce) gets as much checking as it needs.
- Do what was asked. Other work noticed on the way goes in a list at the end, not into this change (a clean-up check is
  the place for the rest).
- Give the goal, the reason and how the result will be judged, and leave the steps open, in briefs for agents too. Spell
  out steps only where the order matters or a mistake can't be undone.

**Not covered by this:** visual review rounds, the frames either side of a cut, sync and edges, approvals, and the
first-install and update tests of a release. No automatic test tells whether a picture or a cut looks right, so those
stay as their own notes say.
