# Building a scene in HyperFrames, with the house moves

Open this for any title, chart, card, map or text animation built as a HyperFrames page. The starter meets the HyperFrames
contract and `house_motion.js` makes the moves by the rules in `easing.md`, so for a scene of text, shapes and pictures you
need neither the HyperFrames skills nor your own word splitting, counters or highlight bars. Open `hyperframes-core` only for
sound or video in the page, sub-compositions or variables.

## The order (S = this skill's `scripts/`)

1. Voiceover: `beats.py words.json assets "head:title=Three rivers" "avon=Avon" "esk=Esk"` writes `beats.js` and `beats.json`, on whole
   frames, and lists the pauses to hold on.
2. `node S/new_scene.cjs <folder> --seconds 8 --font title.ttf --text-font body.ttf --beats beats.js [--size --paper --ink]`.
   Put `beats.json` in its `assets/` too: the check finds it there.
3. Write the body and the build function. Use final positions and full-size elements; the helper hides and moves them.
   Mark elements for the check: `data-beat="avon"` on what a beat brings in, `data-cover` on anything that must fill the frame
   (a background photo, the camera's world).
4. `node S/check_motion.cjs <folder>` (2 s) until it passes, then `npx hyperframes check` once.
5. Look once: `npx hyperframes snapshot <folder> --no-end --at 0,0.6,1.8,4,7.9` takes all the moments in one go and makes one
   labelled `contact-sheet.jpg` (two when there are more than nine). Read the sheet, not the single stills. `--zoom '#id'` for one element.
6. Render when it is wanted: `npx hyperframes render <folder> --fps 25 --quality draft --resolution 1080p -o rNN_name.mp4`, then
   `check_render.py rNN_name.mp4 --beats beats.json` (needs numpy).

## The moves

```html
<h1 id="head" data-beat="head">Three rivers feed the lake</h1>
<div id="bar" data-beat="avon"></div>
<svg viewBox="0 0 1920 1080"><path id="axis" d="M200 862 H1100"/><path id="head1" d="M-22 -14 L0 0 L-22 14"/><g id="cap"/></svg>
<script>
House.scene("main", h => {
  h.title("#head", -0.5)                       // under way on frame 0: the first frame is never empty
  h.draw("#axis", -0.15, { tip: "#head1" })     // begun, and still seen to grow
  h.fill("#bar", BEATS.avon.t)
})
</script>
```

Every call is `h.<move>(selector or element, start in seconds, options)` and returns the time it ends. `d` is the written length:
on screen it is ×1.5 and at least 0.75 s (0.6 s for `draw`, and for a `slide` that isn't text); `exact: true` uses it as it is. `curve` is a name (`house`, `land` strong ease-out,
`draw`, `camera`, `push`, `linear`) or `[x1, y1, x2, y2]`. Choose it for the move; the defaults are starting points.

| Call | What it does | Options (defaults) |
|---|---|---|
| `title` | words unfold from their baseline | `d` 0.6, `gap` 0.045 |
| `paragraph` | the same, line by line | `d` 0.6, `gap` 0.12 |
| `slide` | a photo or piece comes in from `x`, `y` px away, turned `turn`°, fading | `d` 0.6, `curve` land, `fade: false` |
| `fade` | opacity to `to` | `to` 1, `d` 0.5 |
| `move` | any change: `to` / `from` of `x y turn scale sx sy opacity blur`; a second move goes on from the first | `d` 0.6 |
| `draw` | an SVG line grows, its cap and `tip` on the moving end; draw the tip at 0,0 pointing right | `d` 0.6, `curve` draw |
| `fill` | a bar or block fills `from` bottom, left, top or right | `d` 0.5 |
| `count` | a number in fixed-width slots; it unfolds as it starts, so start it with its bar | `to`, `from` 0, `decimals`, `separator`, `prefix`, `suffix`, `d` 1.6, `show: true` before it starts |
| `highlight` | one bar per text line wipes behind the phrase; call it on a span | `color` (`--mark`), `ink` text colour once passed, `d` 1.0 |
| `camera` | world point `x`, `y` to the frame's middle at `zoom`; give the first one `from: {x, y, zoom}`. A push towards something ends with that thing at or near the middle and clearly the main one; begin it once what it leaves has finished. Asked for slow, keep the zoom small (1.4× over 3 s read as slow, 2× as brisk) | `d` 1.2, `curve` camera |

- `House.scene("main", {hold: 12}, h => …)` shows Posterize Time's held frames. `h.tl` takes your own GSAP tweens beside these.
- `BEATS.<name>.t` is the beat's time, `.said` the word's own.
- **Text under a camera, a slide or a slow scale** is outlined, never live: `node S/outline_text.cjs spec.json assets/glyphs.js --words`
  with `{"cap": ["Font.ttf", "The words"]}` (a third item `{"lnum": true}` gives even-height figures), load `glyphs.js`, then
  `const c = h.outlined("#cap", "cap", {x, y, size, anchor, fill})` into an SVG group and `h.title(c, 1)`.
- `window.__moves.main` lists every move as authored (start, end, curve, values): an After Effects exporter reads its keys there.
- What the check can't see: whether a curve suits its move, whether a growing line or a push reads as one, the spacing, and sub-compositions (check each file on its own).
