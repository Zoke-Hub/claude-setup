---
name: figure-drawing
description: Draw people, hands, heads and poses that are anatomically right, in proportion and in perspective, when they are drawn in code (SVG, canvas, HyperFrames, cut-out puppet pieces) or by any other hand-placed method. Pose first, each pose its own drawing - gesture, then straight-line proportion checks against a measured reference, then volume and turn, then shape and line - with a side-by-side check against the reference and against real proportions before anything is shown. Teaches anatomy, proportion and perspective only; the look always comes from the project's style reference. Use whenever a hand, arm, figure, face, head or pose is to be drawn, redrawn or fixed, when a drawn hand or limb looks stretched, tube-like, pointy, mitten-like or stiff, or when a puppet needs new hand or body poses.
---

# Figure drawing

Drawing a person in code fails in a predictable way: the shapes come from what a hand or an arm is
*supposed* to look like, built from tubes, ovals and rounded rectangles, and every part lands roughly where it
belongs while the whole still reads as nobody's hand. This skill replaces that with the order a drawing class
teaches: find the action, fix the proportions with straight lines you can measure, build the volume, and only
then commit to curves and line. Each stage is checked against a reference before the next begins.

It teaches anatomy, proportion and perspective. **It never sets the look.** Line weight, colour, texture,
how stylised the forms are: all of that comes from the project's style reference and its own rules (for
animation work, the `animation` skill and the house notes). Where the style exaggerates (a big head, chunky
hands), the construction below still holds; the style changes the ratios, measured from the style reference,
not the structure.

## The rules that matter most

1. **Pose first, and each pose is its own drawing.** A hand that grips, a hand that points and a hand that
   hangs are three drawings, each built from its own gesture. Never take one drawn hand and bend, rotate or
   squash it into another pose: the fingers' overlaps, the visible planes and the foreshortening all change
   with the pose, and a bent copy keeps the wrong ones. Each view is its own drawing too: a figure or an object that
   turns goes through real side, three-quarter and front drawings, never one drawing squeezed.
2. **Work from a reference for the pose, measured, never from memory.** A photo of the pose (the user's own, or a
   Public Domain / CC0 picture found and approved the usual way), a frame of footage, or the style
   reference's own drawing of a similar pose. What you remember of a hand is the symbol of one, and the symbol
   is what failed. If there is no reference for a pose, ask for one or offer to source options before drawing.
3. **The averages are a check, never the scaffold.** The proportions in `references/` describe an average
   body. Build on landmarks measured from the reference, then compare with the average to ask whether a
   difference is the pose, the person, the style or a mistake. A passage you could follow with the reference
   covered up is being misused.
4. **Commit late:** gesture, straight lines, volume, curve, line, colour, in that order. A straight line has an
   angle and a length you can check; a curve can only be judged by eye. No curve goes in until the straight
   block-in has been checked against the reference.
5. **Form before edge.** Every shape describes a solid with thickness: a palm is a slab with a back, a front and
   sides; a finger is three short blocks; a forearm is wider at the elbow than the wrist. An outline with no
   volume behind it has nothing to correct it against.
6. **Joints are where figures fail, so name them.** List the joints and contacts before drawing (shoulder,
   elbow, wrist, knuckles, hip, knee, ankle, hand-on-object, foot-on-ground) and check each one; a drawing of
   correct parts stuck together without joints is the commonest failure.
7. **Never mirror, never twin.** Two hands, two arms, two legs are drawn separately, at different angles and
   depths. A mirrored or copied limb reads as a stamp.
8. **Your eye finds problems; a measurement decides.** Proportions judged by eye from a side-by-side go wrong
   in both directions. Measure a suspected fault on the reference and the drawing (pixels, ratios, angles)
   before moving anything.

## The stages, for one pose

| # | Stage | What you make | Check before moving on |
|---|---|---|---|
| 0 | **Read** | The reference chosen; one sentence on what the pose *does* (grips a string from above, palm down, fingers curled toward the viewer); the line of action; the turn of each mass against the viewer; the unit (head, or for a hand the face or palm length); the landmarks measured off the reference; the parts and joints list with a sentence about each shape | Every joint and contact in the list; the turn of every mass written down |
| 1 | **Gesture** | 3 to 8 loose strokes: the line of action, then each mass as one loop | The action reads at thumbnail size. If it doesn't read now, no later stage adds it |
| 2 | **Envelope and block-in** | The outer polygon touching the extreme points (6 sides or fewer to start), then straight chords between landmarks, each placed from one already fixed | Overlay on the reference at the same scale: every straight sits on the reference's edges; ratios match (`references/checking.md`) |
| 3 | **Construction** | The volumes: boxes, wedges, cylinders, turned the way stage 0 said; centre lines placed where the turn puts them, not down the middle; overlaps decided (which form is in front) | Each turn stated in words and visible; nothing drawn as a flat pad |
| 4 | **Shape** | The real silhouette, the curves breaking away from the straights where the reference does; each joint a break in the contour | Side-by-side at 4x magnification: same shape, said in words |
| 5 | **Line and fill, in the project's style** | Line weight, colour and finish taken from the style reference | The style matches the style reference; the anatomy still matches the pose reference |
| 6 | **Check and correct** | The side-by-side sheet and the blind read (below) | Every clause of the acceptance list true; corrections go back to the stage that made the fault |

Going back to a stage redoes every stage after it. Keep every part of a figure within one stage of the rest:
never a finished hand on a blocked-in arm.

## How it is drawn in code

- **Type every point from a measurement.** Read landmarks off the reference (pixel positions, ratios to the
  unit), name them once in one table, and build every path from those names. Never re-type a coordinate from
  memory.
- **No shape generators for body parts.** No `ellipse()` finger, no rounded-rect palm, no capsule limb, no loop
  that stamps five fingers. A primitive supplies a generic form at exactly the stage meant to find the
  particular one; that is how hands come out as tubes and sausages. Build each form as its own path from its
  own measured points. A helper that only measures (reads a position, a width, an angle) is fine.
- **One contour, one path.** A closed form (a fingernail, a knuckle crease, a nostril) is one closed path, not
  arcs meeting at corners. A heavy line needs *fewer* control points than a fine one: weight magnifies every
  kink.
- **Straight segments stay straight in the block-in** (polyline, no smoothing) so the corners can be checked.
- **Keep the stages as layers** (gesture, block-in, construction, shape, final) so any one can be switched on
  over the reference and the others.
- **Render and look after every stage**, at 4x on the part you are working on, beside the reference at the same
  scale. Drawing in code is drawing blind until it is rendered.

## Hands

Read `references/hands.md` before drawing any hand. In short: the palm is a box with thickness and the thumb a
separate wedge that dominates the hand; the fingers hang off a knuckle *arc*, not a straight line; each finger
is three segments with a step down at each joint, widest at the middle joint and ending blunt, never tapering
to a point; the hand is about as long as the face. Hands that hold something are drawn with the held object:
it carries on past the hand on both sides, the fingers wrap and reappear, and the forearm's contours end
inside the hand.

## Figures, heads, foreshortening

`references/figure.md`: the three rigid masses (head, ribcage, pelvis) and the pose as their three angles; the
shoulder girdle on the ribcage; limbs as segments that overlap at angled joints, widest at the root;
proportion by segments against the head; foreshortening by overlap, not thinning; pairs on different depth
planes; a small figure is still a whole figure.

`references/head.md`: the head as a solid (cranium, facial wedge, jaw), the turn decided before any feature,
and the average proportions to compare with.

## Checking

`references/checking.md` has the full method. Every drawing, before it is shown:

1. **A side-by-side sheet**: the reference, the drawing, and the drawing over the reference, at the same scale,
   plus a 4x crop of each hand or face. Look at it, then measure what looks off.
2. **A proportion check against real proportions**: the measured ratios on the drawing beside the reference's
   and beside the average (`references/figure.md`, `references/hands.md`), each difference explained as the
   pose, the person, the style or an error.
3. **A blind read** (for a new pose, not a small fix): a fresh agent sees only the rendered drawing (not the reference, not the code) and
   describes what the hand or figure is doing, as a paragraph. It must describe the same action as the
   reference. A wrong reading is a true diagnosis; a right one only proves it is recognisable.
4. **Fix at the stage that made the fault**, not with a patch on top: a wrong proportion goes back to the
   block-in, a wrong turn to construction.

## Cut-out puppets and swappable parts

Where a figure is a puppet (the `animation` skill's `references/puppet-rig.md` rules apply), hands and other
parts that change shape between poses are **separate swappable pieces, one drawing per pose**, not one hand
bent by the rig. Plan the joints where the anatomy bends (wrist, knuckle arc, elbow, shoulder, hip, knee),
with the overlapping volume drawn under the joint so a bend never opens a gap. At its own pose the puppet is
exactly the drawing.

## References

| File | Read when |
|---|---|
| `references/hands.md` | Any hand or foot |
| `references/figure.md` | Any body, arm, leg, torso, a turned or seated pose, foreshortening, cloth on a figure |
| `references/head.md` | Any head or face |
| `references/checking.md` | Measuring a reference, the side-by-side sheet, the blind read and the critic, how to correct |
| `references/sources.md` | Where these learnings came from |
