# The storybook style

One object in the middle of strong, grainy paper: flat shapes, hardly any outline, shade made of dots, an old storybook serif. Warm and retro, like a
printed picture book.

**Chosen on purpose, never a default.** Use it when the person asks for it or picks it from looks they were shown. Never mix it with the scribbly style
(`drawn-scribbly.md`) in one video. Where this file differs from the skill's general rules, this file wins for these scenes only:

| General rule | Here |
|---|---|
| Titles unfold word by word from the baseline | Words write themselves on from left to right |
| No overshoot | A figure standing up from a page goes about 5% over, for one drawing |
| Text is perfectly still once it lands | The shapes stay still; the edge, the grain and the paper shimmer |

The rest holds: 25 fps, words on the voice, the first frame never empty, hard cuts in and out, a sound for each arrival.

**How sure this is:** approved by the owner, full-screen scene and on-screen pieces, except the drawn hands. All of it was made and looked at, the on-screen pieces over real footage.

## When it fits

What happened, or how things are said to be: origins, history, rules, a character's story, one long metaphor carried through a video.
For jokes, lists and how somebody works, the scribbly style fits better.

| The line | The picture |
|---|---|
| Rules, a law, "how it is done" | A book that opens, its rules writing themselves |
| Meeting a character | The figure stands up from the page |
| Growth, patience | One garden for the whole video: seed, watering, full bloom |
| Types of people, a choice of three | Old trade cards, one each |
| Before and after | A single sprout in bare earth, then a full wall of flowers |

These show how the thinking goes. Find the topic's own object first, and never redraw another studio's scene.

## Look

- **Ground:** one strong colour as printed paper: coarse grain, faint lighter patches, a few small flecks. **The grain lies over the drawings too**, so all of it
  looks printed on one sheet. It is weaker on light areas, or cream pages look dirty.
- **Colours:** the ground, one very dark tone in place of black, a cream, and two warm ones. Something small in the one colour that stands out from the
  rest pulls the eye. Pick them for the topic; the example's teal, plum, cream, ochre and coral are its own.
- **Shapes:** solid and flat, edges only slightly rough, almost no outline. Thin lines only for small detail and ornament.
- **Shade:** dots that thin out from an edge or a fold (the gutter, hair, the side of an arm). Never a smooth gradient. The dots do here what the black strokes do
  in the scribbly style. Keep them fine.
- **Letters:** an old storybook serif, slightly uneven, 1 to 2 degrees off level. The example uses Almendra (free, its licence beside it). Scrolls, leaves and
  frames round it, the left and right side not perfect mirrors.
- **Drawn hands are the weak spot:** the ones made so far (the loop's pointing hands, the sleeper's) don't look good, and the approval of this style did not include them. End
  an arrow in a plain or leaf-shaped tip, and keep a figure's hands out of sight. Where one is needed, draw it first as a large still with `figure-drawing` and have it approved.
- **Layout:** one object, centred, with a lot of empty ground. A small joke may hide in the ornament.

## Motion

Counted in drawings, 12 a second. The video itself stays 25 fps, and footage is never stepped. **The paper has its own slower clock:** a new grain every
2 drawings, about 6 a second, also when nothing moves.

| What | How |
|---|---|
| The object arrives | Drops in from above over 3 drawings, a touch too low, then sits |
| A book or box opens | 7 drawn angles, one drawing each, in real perspective, while it slides over to stay centred |
| Ornament | Grows outwards from one point over 11 drawings |
| A word | Written on from the left over 5 drawings, each on its own word |
| A figure stands up from the page | 16, 50, 84, 105, 100% of its height, from its foot |
| Acting (arms up, a yawn) | One drawing per pose, 4 poses, 2 drawings on each |
| At rest | Three versions of the same drawing in turn: only edge and grain change |

- **Pace:** the whole example takes 5 seconds: closed, open, four pieces of text, the figure, its yawn. With a voice, the words set the times.
- **Hold before the surprise:** let the page be read for about half a second before the figure comes up.
- **The words here wipe on** along the line. If the person wants them drawn stroke by stroke, as in the scribbly style, `handwriting.py` needs strokes made for this font.

## On screen, over a person

Tested on a real talking shot, a presenter in the middle of a busy, colourful room. **The object acts the line out; words on paper are only one of the ways.**

| Idea | How it goes | Good for | Example |
|---|---|---|---|
| **Cards dealt** | Old picture cards land one per phrase, then turn over one after the other | choices, kinds of people, "I don't know which" | `example_storybook_over.py cards` |
| **Marks behind the head** | Question marks and stars burst out from behind them while the picture punches in 10%, and go back in | a question, a silence, a surprise | `example_storybook_over.py marks` |
| **The turning loop** | Two phrases on dark and cream paper strips, joined by two curved arrows; then the ring turns half way and they swap places | an argument that goes in a circle | `example_storybook_over.py loop` |

- **When and how long:** one piece at a time, 1.5 to 4 seconds, in on its word, out in 3 drawings.
- **Keep the face clear.** Cards and strips start under the chin; the marks go behind the head.
- **Without the paper ground** each piece carries its own grain (about .07) and dotted shade at an edge. That is enough to look printed.
- **On busy footage** marks need the dark edge round them; pale things on a cream card need a colour behind them.
- **A turn is drawn in perspective** at 6 angles (0, 28, 62, 118, 152, 180), one drawing each, skipping the edge-on one. The ring of strips also jumps its middle, where they
  would lie over each other.
- **Set words with real gaps:** `line()` in the example measures them. By eye they ran together.
- **Captions off** while it is up, if it carries the words. Colours and letters are the drawn scenes' own.

**Behind the person** needs a mask for every frame (`object-separation`; about 7 s a frame on a CPU, so only for the seconds it is needed). **Look at the mask itself
first:** in the test it held only the hair, and marks showed on the face. Where everything below the hairline is the person, filling down from it mended that
(`np.maximum.accumulate(masks, axis=1)`).

## Build it

Code in `scripts/drawn/`, run with the cut-out venv's Python. Everything is drawn in code, at 4K, and written at 1080p.

1. Copy `example_storybook.py` into the project's folder and add `scripts/drawn/` to its path. It is a whole working scene: the book, its frame, the words, the figure, the paper.
2. Draw each piece as a function on a `Layer` (`fill`, `line`, `text`, `stipple` with `towards` for the shade; points in 1920 x 1080), one function per pose.
   Look at a still before moving anything.
3. Anything that turns is drawn at each angle through one perspective function (`turned`), never squeezed flat.
4. Set on which drawing each piece starts, from the voice: seconds x 12. The paper goes on last, over everything.
5. Render with `shoot`, then check.

**Over footage:** `example_storybook_over.py`. `shoot_over` lays the drawings over the clip, or behind the person with `behind` and `masks`, and keeps its sound; `shoot_clear` writes the
drawings alone with transparency (ProRes 4444), to lay over the cut in Premiere. Use `clear()` as the empty frame.

In After Effects it should be Posterize Time at 12 on the drawings, and the paper as a texture on its own clock at about 6. Not tried.

## Check

- Every drawing of an opening or a turn, one by one (`frames_sheet.py --every 0.08`): nothing of the inside shows past the closed cover, no sliver at a
  corner, no step at the spine. This is where the example went wrong twice.
- A close up: dots fine, cream still clean.
- `check_render.py`: it notes movement at the end, which is the paper. The edges and the first frame must pass.
