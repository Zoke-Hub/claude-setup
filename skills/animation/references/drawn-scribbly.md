# The scribbly style

Flat crayon shapes, a few short black strokes, plain letters written on by hand, all in one loose pile on a pale ground. Quick, jokey, like a notebook.

**Chosen on purpose, never a default.** Use it when the person asks for it or picks it from looks they were shown. Never mix it with the storybook style
(`drawn-storybook.md`) in one video. Where this file differs from the skill's general rules, this file wins for these scenes only:

| General rule | Here |
|---|---|
| No overshoot | A piece pops in about 5% over its size, then settles |
| Titles unfold word by word | Every word is **written on**, stroke by stroke |
| Text is perfectly still once it lands | The shapes stay still; only the rough edge and the grain shimmer |

The rest holds: 25 fps, words on the voice, the first frame never empty, hard cuts in and out, a sound for each arrival.

**How sure this is:** approved by the owner, full-screen scene and on-screen pieces, except the drawn hands. All of it was made and looked at, the on-screen pieces over real footage; only the laugh is
known from finished videos alone.

## When it fits

How somebody thinks or works: jokes, lists, comparisons, a process, an opinion. Also a light look for a dry subject (contracts, settings, paperwork).
For what happened, origins and rules, the storybook style fits better.

Turn the line's **verb** into the picture; the words only name it. A scene has a busy picture or much text, not both.

| The line | The picture |
|---|---|
| A against B | The same person twice, a dashed line between |
| A plan that changes | A ride on a track, and the track itself bends or breaks on the word |
| "Every X gets its own Y" | A small table: picture, arrow, picture, one row per case |
| Less, quieter, smaller | A busy band pressed flat |
| A document, a script, a law | The page itself, its key line on a colour bar |
| A persona or a brand | The person as a boxed toy |
| What is inside a thing | It comes out of its box, the parts with labels |

These show how the thinking goes. Find the topic's own picture first, and never redraw another studio's scene.

## Look

- **Ground:** one pale, plain colour. No texture over the whole frame.
- **Colours:** about five: the pale ground, three strong flat ones and a near-black. Skin, hair and fur only on the characters. Pick them for the topic; the
  example's cream, teal, tomato and mustard are its own.
- **Shapes:** flat fills with a rough crayon edge and fine grain inside the colour. No gradients, no shadows.
- **Black line:** only short strokes where the form needs one: jaw, nose, a fold, fingers. **Never all the way round;** a full outline turns it into an
  ordinary cartoon. This matters most.
- **Characters:** simple: closed or round eyes, a line for the nose, a small or wide mouth, big ears.
- **Drawn hands are the weak spot:** the ones made so far don't look good, and the approval of this style did not include them. Leave hands out where the idea works without
  them (crop above them, an arrow, the object by itself). Where one is needed, draw it first as a large still with `figure-drawing` and have it approved before it is animated.
- **Letters:** a plain sans, near-black, with the same rough edge, tilted 2 to 5 degrees, in different sizes. Key words sit on a colour bar or a scalloped
  shape and may run slightly past it. Small drawn arrows join things.
- **Layout:** one overlapping pile with a lot of empty ground round it. Cards tilt a little, each its own way.

## Motion

Counted in drawings, 12 a second. The video itself stays 25 fps, and footage is never stepped.

| What | How |
|---|---|
| A card or shape arrives | 86, 97, 105, 103, 101, 100% of its size, one drawing each (half a second), turning in from 2 to 4 degrees off |
| A word | Written along the pen's path: 4 to 6 drawings for a short word, 8 to 10 for a long or key one |
| A colour bar | Wipes open from the left in 4 to 5 drawings; its word starts 2 or 3 drawings later |
| An arrow | Drawn from its tail in 5 drawings |
| Making room | Pieces already there slide aside over 8 drawings, just before the new one |
| Acting (a mouth opens, a hand comes up) | One drawing per pose, 3 or 4 poses, 3 drawings on each |
| At rest | Three versions of the same drawing in turn, 2 drawings on each: only edge and grain change |

- **Pace:** about 8 seconds for a title, two cards and a label. Five felt rushed. With a voice, the words set the times; never squeeze the writing to fit, show less.
- **Order:** the word, then the picture it names, then its reaction. One arrival at a time.
- **Words are written, always.** Not popped, not faded, not wiped.

## On screen, over a person

Tested on a real talking shot, a presenter in the middle of a busy, colourful room. **The drawing acts the line out; writing it is only one of the ways.** Ask what the
line *is* before reaching for words: a birthday is a hat and a cake, a label on somebody is a box.

| Idea | How it goes | Good for | Example |
|---|---|---|---|
| **Something put on them** | A hat drops onto the head in 5 drawings and stays on it | a role, a mood, an occasion | `example_scribbly_ideas.py cake` |
| **An object in front of them** | It comes up from the bottom edge, and its small parts act on the words (candles light on the number) | an event, a thing they talk about | `example_scribbly_ideas.py cake` |
| **The shot becomes an object** | A drawn box closes round them, what belongs to them packed beside them, a label under it | a persona, "what am I", a brand | `example_scribbly_ideas.py toy` |
| **The sticker** | A cloud grows open on the chest, the sentence is written as it is said, then it shrinks away in 3 drawings | the one line to remember | `example_scribbly_over.py` |
| **The laugh** (seen, not made) | One rough block of colour per "ha" out of the mouth, turning into letters | a laugh | |

- **When:** a laugh, a punchline, the line to remember. Ordinary talk stays clean, and one piece at a time.
- **Keep the face clear,** the mouth above all. Flames, confetti and hands count: look at the frame where everything is up. Starting under the chin is safe.
- **Hands will be covered.** If the gesture carries the joke, start a little later or sit lower.
- **How long:** 1.5 to 3.5 seconds. In on the word before the key word, so the key word itself is drawn as it is said. Out in 3 drawings.
- **Size:** a sticker about 45% of the frame's width, with its key word about 200 px high at 1080p. Small bits such as confetti at least 40 px, or they read as dirt.
- **The flat pale shape holds on busy footage** without a shadow or an outline. Strong flat colours too; two or three from the video's drawn scenes.
- **Drawings at 12 a second look right over footage at 25.** Something that sits on the person also moves at 12: `follow()` gives its place for each drawing, from a patch
  of forehead.
- **Captions off** while it is up, if it carries the words.

## Build it

Code in `scripts/drawn/`, run with the cut-out venv's Python. Everything is drawn in code, at 4K, and written at 1080p.

1. Copy `example_scribbly.py` into the project's folder and add `scripts/drawn/` to its path. It is a whole working scene: 8 s, two cards, four written texts.
2. Draw each piece as a function on a `Layer` (`fill`, `line`, `text`; points in 1920 x 1080), one function per pose. Look at a still before moving anything.
3. Set on which drawing each piece starts, from the voice: seconds x 12.
4. Put the pieces on in `draw(d)`: `over` with `pop(d, at)` for shapes, `wipe` for bars, `written(...)` for every word, with the same numbers as the word's `text`.
5. Render with `shoot`, then check.

**Over footage:** `example_scribbly_over.py` and `example_scribbly_ideas.py`. `shoot_over` lays the drawings on the clip and keeps its sound; `shoot_clear` writes the drawings alone
with transparency (ProRes 4444), to lay over the cut in Premiere. Use `clear()` as the empty frame.

**The font is Arial.** `handwriting.py` holds the pen strokes for all its letters, numbers and common signs, so any English text can be written. Arimo (free) and Liberation Sans have
the same shapes and fit too. Another font, accents or another script (Hindi, Malayalam) need their own strokes: the script stops and names the missing sign.

In After Effects it should be Roughen Edges on each layer and Posterize Time at 12 on the drawings only. Not tried.

## Check

- `frames_sheet.py` on each word while it is half written: no notches, no bits of a later stroke showing.
- Squint: is there a full outline anywhere? Take it off.
- `check_render.py`: it notes movement at the end, which is the shimmer. The edges and the first frame must pass.
- A close up beside an approved still: grain fine, letters not lumpy, a hand clear of the face it is near.
