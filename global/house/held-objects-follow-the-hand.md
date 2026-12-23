---
name: held-objects-follow-the-hand
description: a prop in the near hand is drawn in front of the body, in the far hand behind it, worked out on every frame
metadata:
  type: feedback
---

# Held objects follow the hand

A prop held in the near hand is in front of the body; in the far hand, behind. A near arm and hand are in front of the torso; a far arm, behind. Overlap is how a picture shows depth, so a near-hand prop drawn behind the body reads as wrong at once.

**Why it goes wrong:** code-drawn and rigged figures put a prop on one fixed layer when it is added (often behind the body so it never covers the face). That layer then ignores which hand holds it, the view, turns and mirroring.

**How to apply:**
- Give every held prop and every arm a layer that is worked out per frame from: which hand holds it, which side of the figure faces the camera in this view, and any flip.
- In a three-quarter or side view, the near side is the side facing the camera; a mirrored figure swaps near and far.
- When a prop changes hands, or the figure turns, the prop's layer changes on the frame the hand or the turn passes the body's centreline, not before or after.
- Before a round, check every prop and arm on the frames either side of each turn, flip and hand-over, and on one frame of every held pose.
- Examples: a case carried in the near hand while walking (in front of the hip); a phone raised by the far hand (behind the head's near edge); a file passed from one person to another (it moves from the giver's layer to the taker's as it crosses).

See also [[never-squeeze-to-turn]] and the `animation` skill's `references/puppet-rig.md`.
