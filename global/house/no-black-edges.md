---
name: no-black-edges
description: A scaled, moved or reframed picture must cover the whole frame on every frame - never a black or empty edge; check before every round and every handover
metadata:
  type: feedback
---

**The rule:** whenever a picture is scaled, moved or reframed, it covers the whole frame on every frame. That covers
A-roll pushes and punch-ins, a reframe that moves Position, pans and zooms on footage or stills, a camera move in an
animation, and a nest or clip placed in a sequence. There is never a black, empty or transparent band at any edge, not
even for a few frames or a few pixels.

**Why:** an uncovered edge reads as a mistake at once, and it ships unnoticed. A thin band at the bottom of a frame
for a few seconds is easy to miss in review and stays in the published video. The editor's words: this can never
happen.

**How to apply:**
- Before keying a zoom or setting a position, work out the source's four edges in the frame:
  `position − anchor × source size × scale`, then the same plus `source size × scale`.
- Check the frame where the source is smallest and where it has moved furthest. That's usually a push's first frame,
  a pan's two ends, and every key in between.
- A source scaled to just fill the frame (a large camera frame at about half size in the timeline) has only a few
  percent to spare. A reframe that moves Position at the base scale must stay inside that spare picture. If the
  framing needs more room, add a little scale; never move past an edge.
- Read back what is really in the sequence, not only your own plan. The editor's later changes count too: scan every
  scaled clip (each clip's Motion, and the Transform effects on adjustment layers above it) and report any uncovered
  edge with its time.
- In renders, look at the edges of frames from every moving shot before showing a round.
