
# Animation easing: rules for motion graphics

Rules learned on client reels and approved by the user. Apply them to every animated graphic unless a brief says
otherwise. This file holds all of them: what the house notes on motion, voiceover timing, the first frame and spacing say is
in here (sections 2, 5, 9), so none of those needs opening too.

In a HyperFrames scene, `scripts/house_motion.js` already does what is marked **(helper)** below: call it instead of writing
it (`building-a-scene.md`). In anything else, build it as described.


## 1. The house curve

**Ease in 33 / ease out 90**, as the user calls it. It is a cubic-bezier with zero velocity at both keyframes:

| Where | Setting |
|---|---|
| After Effects (Keyframe Velocity) | first key **Outgoing influence 33%**, last key **Incoming influence 90%**, speed 0 on both |
| CSS / JS | `cubic-bezier(0.33, 0, 0.10, 1)` |
| Feel | quick start, long, soft settle into place |

**How the user's words map.** "Ease in 33" is how the move *leaves* the first keyframe. "Ease out 90" is how it *lands* on the last one. Do not flip it.

- The mapping was measured, not guessed. An area-chart reveal in a reference video was tracked frame by frame at 60 fps.
- The best fit was bezier (0.37, 0, 0.02, 1).
  - (0.33, 0, 0.10, 1) fits within **2.2% RMS**.
  - The reversed reading, (0.90, 0, 0.67, 1), is off by **49%**.

Progress values to sanity-check against:

| time | 10% | 25% | 50% | 75% | 90% | 100% |
|---|---|---|---|---|---|---|
| value | 4% | 40% | 83.5% | 97% | 99.6% | 100% |

Most of the movement happens in the first half; the second half is the settle.

### Where it fits
**Pick each move's curve for that move; the house curve is one option, not the answer to every move (user, 2026-10-22).** It suits:
- text, circles, bars, masks, wipes, spokes and lines
- particle gathering and dot swaps
- counters and highlighter sweeps
- focus pulls (soft-focus depth)
- **A-roll snap zooms** (where an editing skill adds them; see that skill for when and how far)

**Choosing a curve.** Choose for each move
(entering, exiting, how far it travels, how fast): for example a gentle ease-in for an exit that leaves the frame, or a
softer settle for a long camera travel. Linear is for continuous ambient drift that never stops (a slow rotation).
Never use overshoot, bounce or elastic: the user rejected them, along with out-only eases that land abruptly.


## 2. Timing

- **25 fps, always.** Do not change the frame rate to get smoothness. Smoothness comes from the curve plus frame-exact rendering: seek the scene to `i / 25` for every output frame.
- **Durations ×1.5, minimum 0.75 s** (photos, pieces and lines that draw on: 0.6 s; text always 0.75 s). The curve front-loads the move, so durations written for an in-out ease look rushed. **(helper)**

  Typical durations as written in scene code (×1.5 on screen):

  | Element | Written duration |
  |---|---|
  | word | 0.6 |
  | circle grow | 0.45 |
  | wipe | 0.4–0.55 |
  | count-up | 1.6 |
  | highlight | 0.7–1.3 |

- **Sync to the voice.** Under a voiceover, transcribe it first (word-timed, locally: the `local-transcribe` skill) and take
  every time from it, in A-roll seconds; `scripts/beats.py` turns words into beat frames. Keep the transcript with the animation.
  - A name or label lands on its spoken word, not before the sentence and not after it.
  - A title starts about 0.4 s before its word, so it has finished unfolding as the word is heard.
  - Things said in quick succession (a list of places) can come in as one overlapping burst over those words.
  - A pause in the read is a hold. If the voiceover is re-cut, retime the beats to the new words; never stretch the old timing.
  - When the user asks for things to arrive earlier, shift the cue. Example: "circles appear 0.5 s early" means cue = word start − 0.5.
- **The first frame is never empty.** Frame 0 already shows the shot taking shape: the title, a chart's axes and labels, the
  main objects, a first part of the data. Begin entrances 0.2–0.35 s *before* the scene's first frame, or take a moment early
  in the build where the layout reads and stretch only the opening, so the first voiceover beat and everything after it keep
  their frames. A short push-in can open the shot when the user asks for one.
- **Scene start mid-shot.** A hard cut, with the first frame already built. No wipes unless the user asks for one or the video's style works with it; then a circle wipe opens from the centre over the A-roll: clip the **whole stage** to the wipe circle, not just the background. Otherwise headers and other elements show over the presenter before the wipe reaches them.
- **Scene end.** Graphics end on an A-roll cut with a hard cut. No exit animation is needed at a cut.


## 3. Text animation

**Titles and single words unfold word by word from their baseline.** Each word starts as a flat line sitting on its
baseline and opens upward to full height: scale from about **58 % wide × 0 % tall to 100 %**, with opacity
0 → 100 %, on the default curve. Stagger is **~0.045 s** per word. **(helper)**

**Paragraphs unfold line by line** the same way: each line from about **40 % × 0 % to 100 %**, a quick start and a
soft settle, stagger **~0.1–0.15 s** per line (or ~0.018–0.03 s per word when a paragraph is split by word). **(helper)**

- Set `transform-origin` to the baseline (bottom of the line box), so the text grows up from where it sits.
- **Text scales only while it enters.** The unfold must end at exactly scale 1 with the transform removed; text never
  scales after it has landed (see section 4).
- Each word (or line) is its own `inline-block` span, at any depth of the text.
- **Typewriters** reveal letters without fading each one in.

Splitting rules:
- Do **not** put word spans directly inside a `display:flex` box. Flex items drop the spaces between them, so "30 min" becomes "30min". Wrap the text in a `<div>` first.
- Split highlight phrases **before** splitting the paragraph (highlight spans are handled at scene init).
- SVG `<text>` counts as one word.
- Exits: fade out on the same curve. Do not slide or fold words out.


## 4. No wiggle: text must be perfectly still once it lands

The user saw text "wiggle slightly after it animates in". There were three causes, and each has a fix:

| Cause | Fix |
|---|---|
| Labels inside circles were scaled with the circle, so they re-rasterised during the long settle | Labels are **separate fixed-width boxes** placed over the circle and centred on whole pixels. They are never children of a scaling element. |
| Fractional `translateY` or scale during the settle (sub-pixel text) | **(helper)** **Round translations to whole pixels**, snap the scale to exactly 1 above 0.998, transform `none` once landed |
| Opacity of 0.999 or a blur of 0.03 px keeps the layer alive | Snap opacity to exactly **1** above 0.996; quantise blur to 0.25 px and set it to `none` when sharp |

More rules:
- No `will-change` on text.
- No percentage padding on flex items that hold text. Chrome sizes them with zero padding, so long words overflow to one side.
- Centre labels on a circle by computing `left`/`top` from the measured box and rounding.
- Large moving text, such as a number flying into a chart cell: round the translate to whole pixels and quantise the scale to 1-px size steps, or outline it (below).

### Text under a camera move or a slow scale: outline it to paths

A slow push-in, pan or continuous scale makes **all live text jitter while the drawing moves smoothly**. Chrome (Skia)
snaps each text run's baseline to whole device pixels, in SVG `<text>` and HTML text alike, so shapes move by a fraction
of a pixel each frame and text moves in 1 px steps. Measured on a render (the title's ink centroid against the exact
camera path, frame by frame): live text's residual is a sawtooth (0.01, 0.11, 0.26, 0.40, then a jump to -0.53 …), the
same text as paths stays flat within ±0.1 px. Not fixes: un-rounding the camera values, `text-rendering:
geometricPrecision`. A camera on a CSS-transformed div with `will-change: transform` also flattens it, but scales a
bitmap; don't use it for text.

- **Any text that moves, scales or sits inside a moving camera group is outlined into SVG paths at build time**, with
  `scripts/outline_text.cjs` (fontkit, kerning and ligatures applied; usage in its header; `--words` for word-by-word builds). It writes
  `window.GLYPHS[key] = {d, adv, upm, asc, desc}` in font units; place each with
  `<path d=… transform="translate(x y) scale(size/upm, -size/upm)">`, anchors from `adv`.
- Live text is fine only in a frame that never moves.
- Word-by-word and line-by-line reveals still work: give each word or line its own key and animate its group.
- The outlines are for the browser render only: an After Effects export keeps live text, as its rules say.
- Check: step through a few frames of the move at 100 %: text and drawing move together, no 1 px hops.

**Verify before every render:** `scripts/check_motion.cjs <project>` reads every word on every frame ("0 words move after
landing") and names live text that travels. Where the page isn't HyperFrames, do the same by hand: once a word has landed its
box, opacity and blur don't change until it fades out, and in the last 1.6 s of a scene only intended motion remains.


## 5. Photos, pieces, lines and the camera

Photos and pieces **slide in from some distance, often turning a little as they land, on a strong ease-out**
(`cubic-bezier(0, 0, 0, 1)` or close: they leave at full speed and spend the move settling), in 15–30 frames. A
fade on the same span is the base; a style may cut them in with the motion and no fade. **(helper)** Several pieces are staggered
(background, then the main photo, then side pieces, then small props); the stagger and the length come from the
voiceover and the time the frame has. Some can slide out from behind a photo. Photos may scale during a camera push.
Grade each picture (curves, levels, tint) so pieces from different sources sit together on the paper.

**Lines draw on** wherever there is a line (stems, rings, rules, routes, axes): a draw of 15–30 frames that eases into
its end (about `cubic-bezier(0.4, 0, 0.2, 1)`; long routes can settle longer). **(helper)** An axis can grow in steps as the story
covers more of it.

**A growing line keeps its shape at its moving tip, and what rides on the tip is fixed to it** (user, across projects:
a connector's tip that tapers and fades as it extends; an arrow whose head lagged its line). While a line extends, it
is the real line, just shorter: its end taper (or a stroke's rounded, faded tip) sits at the moving tip on every
frame, never a flat cut made by revealing the finished line through a mask or a dash offset. Its start meets its
source fully (no gap to the dot, gear or box it comes from). Anything at its end (an arrowhead, a dot, a pen) is
parented to the tip, so it can never lag, lead or leave a gap. How:
- **Pen or brush strokes drawn as filled shapes** (tapered, wobbling): rebuild the stroke at the current length each
  frame, with its noise (wobble, swell, ragged edges) taken from the whole stroke's arc length, so the body is the same
  every frame and only the tip moves (no boil). Place the head at that frame's tip.
- **SVG strokes:** animate the path's own end point (or a trim of the path) and give the line its round or tapered cap
  at the end; a mask reveal is only for lines without an end shape.
- **After Effects:** Trim Paths End on the line, with the taper on the stroke (Taper, Length Units) so it travels
  with the end; the head parented to a null that follows the path's end, never keyed separately.

**Camera moves** start gently and settle long (about `cubic-bezier(0.47, 0, 0.26, 1)`); a push-in on a frame can be an
even S-curve (about `cubic-bezier(0.68, 0, 0.31, 1)`). Frame tight; no zoom-out dip mid-pan; two moves in a row become
one curved move; a slight drift on the first frame rather than a dead-still one; a section change can be a cut. Each move is one
smooth move from start to end: the camera holds or jumps only between two voiceover pieces or at a cut.

- **Keep it flowing across a frame change:** what's on the next stop starts while the camera is still arriving.
- **Each frame shows only its own elements:** nothing of the previous stop's content is in view; only background carries across.
- **Texture lies on the world plane:** the paper texture moves and zooms with the camera, just above the background paper and
  under the pieces, and covers the frame at every framing. The project's finish (grain, Posterize Time) is in the preview too:
  `ae-finishing-pass.md`.

These numbers are starting points: pick each move's curve and length for that move and its voiceover.

## 6. Highlighter (paper lines)

- **(helper)** **A solid bar wipes across the phrase**, one continuous bar per text line, not word-by-word fills. Per-word fills made the sweep step.
- The bars are measured with `getClientRects()` of the highlight span, **after** the words are split, because splitting can change the line breaks.
- The sweep runs across the total length of all lines on the same curve. A soft leading edge (about 22 px) appears only on the bar that is still filling.
- The bar sits behind the text, about 80% of the line height, starting about 13% from the top. A style can give it a crooked, roughened edge. Its colour comes from the project's palette; the text under it can turn from dark to light as the bar passes.
- Give sweeps enough time to glide: about 1.0–1.5 s written (×1.5 on screen) for a 60-character phrase. Cue the sweep on the spoken words.
- Use a highlight only where there is a lot of text, to pull attention to one word or line.


## 7. Numbers and counters

- **(helper)** Count up on the same curve: fast at first, then a long settle on the final value.
- Use **fixed-width digit slots** (the widest digit's width) so digits don't jitter while they change. Keep the decimal point fixed. When a tens digit appears, it grows to the left.
- Keep the number on screen as the hero, then FLIP it into its place in the next chart.
- Time any colour change on the number to when a wipe reaches it.


## 8. Graphic building blocks

- **Grow from a dot**: a small pin becomes a sphere, scaling from 0.12 to 1. The icon and label rise in about 0.1–0.2 s later.
- **Mask reveals** for bars and blocks (`clip-path: inset`), e.g. chart bars filling and timetable blocks filling from the bottom.
- **Focus pull**: whatever is not being talked about drops into soft focus (blur + fade back).
- **Wipes** (only when asked for, or when the style works with them): a circle wipe from the element being discussed (paper → slate cover, A-roll → graphic).
- **Particles**: dotted circles gather from scattered dots (per-particle curve) and drift linearly afterwards.
- **Swaps and paths**: items travel along a small arc (e.g. two items swapping places) with a 0.028 s stagger.


## 9. Spacing on the frame

Decide the groups first (a label with its value, a title with its subtitle, a chart with its caption). Every gap comes from one
small fixed scale; the gap between groups is always clearly larger than any gap inside them (two steps apart is a good start),
and the same kind of gap has the same value across the whole piece.


## 10. Before sending a preview

`check_motion.cjs` (or `check_render.py` on a finished video) covers the first frame, still text, uncovered edges, the frame rate
and the beats. Then look at one contact sheet of each scene for what no script sees: a curve that suits each move (no bounce,
elastic or overshoot), nothing showing over the A-roll before a wipe, spacing, and figures and quotes that trace back to the
source.
