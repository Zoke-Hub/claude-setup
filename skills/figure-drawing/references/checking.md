# Measuring and checking

Drawing in code is drawing blind until it is rendered, and once you have typed the coordinates you can no
longer see the drawing fresh: asked what it shows, you answer with what you meant. These checks get past that.

## Before drawing: read and measure the reference

Write this down for each pose before the first mark:

1. **What the pose does**, in one sentence (what the viewer should notice first).
2. **The big shape**, as one or two simple forms, and **the line of action**.
3. **The turn of each mass** against the viewer (palm toward, back toward, edge-on, pointing at the viewer; the
   head's turn and tilt; the ribcage's and pelvis's angles).
4. **The unit**: the head for a figure; the face or palm length for a hand. Measure everything else as a ratio
   to it.
5. **Landmarks**, read off the reference's pixels: the extreme points; the bony points where the skeleton sits
   near the skin (knuckles, wrist bones, elbow, shoulder corner, hip corner, knee, ankle); every change of
   direction. Place each new landmark relative to one already fixed.
6. **The angles** that carry the pose (`figure.md` § Angles carry the pose), each as a line between two
   landmarks.
7. **How this pose differs from the average** (`hands.md`, `figure.md`, `head.md`), measured. That difference
   is the likeness; keep it.
8. **The parts list**: every part and every joint, contact and gap, each with a sentence about its shape (not a
   box): *"the index finger points down at the string, its tip hidden behind the thumb; the other three curl
   under the palm and show only as three short arcs"*. A list of nouns gives a drawing of nouns stuck together;
   name the junctions.
9. **The acceptance list**: what a viewer must see (the action, what touches what, the parts). Fix it now and
   judge every round against it, not against the previous round.

Measuring tools that work on an image:

- **Pixel scans**: walk a row or column and note where the colours change. That is a plumb line and a held-up
  pencil without the guessing. Limit each scan to one feature.
- **Plumb lines and level lines**: a true vertical or horizontal through one landmark; note every other
  landmark it passes, and check the same on the drawing. Verticals and horizontals are judged far more
  reliably than diagonals.
- **Angles**: the angle of a line between two landmarks, on the reference and on the drawing.
- **Negative shapes**: the gaps (between fingers, between arm and body, between thumb and index finger). You
  have no expectation of how an odd gap should look, so you see it honestly. When a gap is wrong, fix the form
  around it.
- **The envelope**: the smallest polygon (6 sides or fewer to start) touching the extreme points; everything
  fits inside it, and nothing of the reference may stick out.

Sampling an edge every few pixels copies the noise into the outline and gives a lumpy shape. Take positions
and extremes from measurement; build the shape from a few deliberate control points with one continuous
curvature and a decision about where it is thickest.

## After each stage: the side-by-side sheet

One image, the reference and the drawing **at the same scale**:

- the reference, the drawing, and the drawing laid over the reference (or the two outlines in two colours,
  with their overlap in a third);
- a 4x crop of each hand, face or other small part, reference above drawing;
- the drawing mirrored, blurred (squint) and as a flat silhouette: mirroring shows proportion drift you have
  stopped seeing, blur shows the masses, the silhouette shows fused forms and tangents.

`scripts/side_by_side.py` makes it from two images. Ask of each part: is its sentence in the parts list true
of the drawing? Where it is not, write one line on what the reference does and one on what the drawing does.

Judge "is this clause true", never "is this better than last time": comparing each round with the previous one
signs off on work that improved and is still wrong.

## Your eye finds problems; a measurement decides

Proportions judged by eye from a side-by-side go wrong in both directions: a head that looks 10% too big turns
out 3% wide. So anything raised by eye (yours, a reviewer's, the user's notes) is a question until a measurement on
both images confirms it. Measure, then move the mark. Never read a coordinate off the tick marks of a zoomed
crop; scan the pixels.

## The blind read

A fresh agent that has not seen the reference, the code or your notes is shown **only the rendered drawing**
(under a neutral file name) and asked to describe, as a paragraph: what the figure or hand is doing, what
touches what, which way each part faces, and the expression. Ask it the same about the reference. Then compare.

- Ask it to describe, never to judge: asked "is anything wrong", it excuses everything as style.
- It varies from run to run: where the first read is unclear, run it again and keep only what both say.
- Run it on part crops too (a hand alone): a hand can read at full size and read as a paw or a claw at 4x.
- A wrong reading ("a claw", "a bunch of bananas", "a paw") is a true diagnosis: that part's stage failed.
- A right reading only proves the part is recognisable, not that it is right.
- Never draw toward its vocabulary; aim at the reference's measured shape.

## The critic

Where the side-by-side leaves a doubt, a second fresh agent sees both images, told which is which, and is asked for the **few** worst ways the drawing
falls short as a drawing of the same thing, naming the part and what each image does there. No style comments,
no praise, no guesses about how it was made or how to fix it.

- Asked for N items it returns N, and about a quarter are invented: ask for few, and measure each one on both
  images before acting.
- Write each claim that does not survive measuring in a short "refuted" list with the measurement, and give
  that list to the next round's critic, so it is not raised again.

## Correcting

- Fix a fault at the stage that made it: a wrong proportion goes back to the block-in, a wrong turn to
  construction, a lumpy curve to shape. Only a small local slip gets a patch.
- Fix a contradiction before an omission; fix a misread part before an inexact one.
- Never correct by drawing over: a second, bolder line makes the error more visible. Redraw the segment.
- Log each round: what changed, what the blind read said, which clauses became true. A plateau feels like
  progress from inside; the log shows it.
- If the same fault returns after a round that addressed it, and it still measures true, stop and say what it
  stopped on.
- Before showing anything, every clause of the acceptance list is true on the side-by-side sheet and in the
  blind read.
