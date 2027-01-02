# Four checks on how an animation looks

Run them on a render before it is shown. Each says when it applies, how to check and how to fix. The numbers in 2 and 3 are starting
points from outside this house: where an approved look breaks one, the look wins.

Scripts run with the cut-out venv's Python, from this skill's `scripts/`.

## 1. Does it feel like a slide show?

**For:** any animation of more than one scene, and any single scene over about 5 s.

**Check.** Make a sheet (`frames_sheet.py r03.mp4 --count 12`) and read `check_render.py`'s "moves" line. It is a slide show when two or more are true:
- scenes only fade or slide in, wait, and go;
- every scene is built alike: small label, title, text, one picture in the same places;
- the only movement is a slow zoom on a photo;
- every change of scene uses the same transition;
- everything arrives together and then nothing happens while the voice goes on.

The last test: would this frame work unchanged as a company slide?

**Fix, in this order.** Don't add movement for its own sake.
1. **Find the verb in the line** (grows, splits, runs out, moves from A to B) and make the picture do it. "Prices doubled": the coin stack doubles, not a title saying so.
2. **Carry one thing across the change.** The dot on the map becomes the first point of the chart; the camera travels to the next part of the same world.
3. **Spread the arrivals over the voice,** each on its word, so something new answers each phrase.
4. **Change the distance.** After a wide scene, go close to one detail.
5. Only then look at transitions.

A still hold on purpose (a pause in the voice, a verdict) is not a slide show.

## 2. Is the background quieter than the text?

**For:** every text over a picture, footage, texture or gradient.

**Check.** `check_look.py text r03.mp4 --at 2.4 --box 130,160,900,150` (the box close round the text, in the video's own pixels). Aim for:

| Text | Brightness behind it | And |
|---|---|---|
| light | at most about 25 of 100 | nothing behind as bright as the letters |
| dark | at least about 80 of 100 | nothing behind as dark as the letters |

Contrast at least 4.5 to 1 at the worst spot. A flat mid-tone colour (a highlight bar, an orange card) may stay if the contrast holds; a **busy** mid-tone may not.
If the background moves, check its worst moment, not the first.

**Fix, the least visible first.**
1. Move the text to a calm part of the picture, or move the picture under it.
2. Darken or lighten only the area behind the text: a wide, soft gradient whose edge can't be seen, never a grey box.
3. Take contrast out of that area (Curves or Levels; a slight blur on a photo).
4. Put the text on paper or a card of the video's own world.
5. No glow and no hard shadow on the letters to rescue them.

## 3. Does the cut to the graphic flash?

**For:** a graphic between presenter shots, and two graphics in a row.

**Check.** On the edit or a preview with the shots either side: `check_look.py cuts edit.mp4` (or `--at 12.4` for one cut). It compares the brightness of the last
frame before a cut and the first one after. A jump of more than about 30 of 100 is worth looking at. Check the cut back to the presenter as well.
With only the graphic at hand, ask for a still of the shot before and after it.

**Fix.** Change the graphic, never the presenter's grade:
1. Take its background towards the shot: a cream page from 92 to about 75, or a dark page up from 5 to about 15.
2. Keep its colours and only add a soft falloff to the edges, so the frame's average drops.
3. Or open on a darker or closer part of the graphic and let it brighten as it builds.

After a fix run check 2 again, since the text's background has changed. A flash on purpose (a camera shutter, a reveal) stays.

## 4. Is there time to read before the cut?

**For:** every animation that ends on a cut. Footage and a drift that never stops are left alone.

**Check.** `check_render.py r03.mp4 --end 0.4`: its "end" line says whether the last part holds still. The last move should land about **20% of the animation's length
before its end, and never less than 0.4 s**: 1 s for a 5 s graphic. `--end 1` checks that one. Then read the last words aloud once: if they don't fit in the hold, it is too short.

**Fix.**
1. Start the last move earlier, where the voice allows it. A beat that is tied to a word stays on its word.
2. Shorten the last move, not below 0.75 s on screen for text.
3. Say less on screen at the end.
4. Ask for the cut to come later. Never move the edit's cut yourself.

If the last word is spoken right at the end, the word wins: let its move begin before the word, and say in the handoff that the hold is short.
