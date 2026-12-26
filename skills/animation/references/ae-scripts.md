# After Effects: the build framework and its scripts

*By Zoke.* Open this before writing or running any ExtendScript or an exporter. What the finished project must be is in
`after-effects.md`; the section numbers follow on from it.

## 8. The build framework

One framework builds one or more comps per project from each animation's own exporter. Its parts:

- **An exporter per animation** (`<animation>/tools/export_ae.mjs`, Node) reads the animation's scene data and guards the
  layout numbers it copies from its `index.html` (stops with an error if the HTML changed them), builds a list of layer
  specs in 4K units, checks every key (whole frames, 2 per move, in order, inside the comp), and writes a part
  (`parts/<id>.jsx`) holding that data plus the builder code. Builder code is ES3 (guarded: no arrows, let/const,
  template strings).
- **A shared ExtendScript library** with one call per job: a comp, text, shape, image, null, audio, marker, keys
  (cubic-bezier → AE ease, linear, hold), path keys, setting an ease, Roughen Edges, Drop Shadow, a slider, chromatic aberration (`L.chroma`), queued
  expressions (set after every layer exists), parenting (keeping values or screen place), footage folders, and checks.
  Shared JS helpers beside it: the frame rate, the ×2 factor, snapping to frames, colour conversion, the named curves,
  fonts and `roughenFor`.
- **A build step** runs the exporters, collects every file into `ae/<Name>/Footage/`, rewrites the parts to import the
  copies, and writes one master `build.jsx`. Register each new exporter there.
- **A test harness** opens After Effects, waits until it answers, and runs the master script through a guarded runner:
  it builds only into a new project, refuses if the open project isn't one of its own builds or has unsaved changes, and
  suppresses dialogs. It writes a report (layers, key counts, off-frame keys, missing footage) and saves check frames per
  comp at listed times. The harness can return while AE is still writing the check frames: look for them again (or do
  another step first) before comparing.
- **Check** the frames against the HTML at the same times (frames from the render with ffmpeg `-ss`, or the page's
  `#f=<frame>` still) side by side; fix and rebuild until they match. Log the build in `BUILDS.md`.
- **A layout number the HTML measures at run time** (a text's `getBBox().width` placing the next label, say) is measured once
  in Chrome from the page's own font: a scratch page with the same `@font-face` that writes the value into the DOM, read
  with `--headless=new --dump-dom`. Put it in the exporter as a named constant with where it came from; never use
  `sourceRectAtTime` during the build.
- **A cell or bar that fills only in part** (a waffle cell at 0.8): one shape layer with the ellipse and a rectangle of the
  filled width, then Merge Paths (Intersect), then the Fill; its ring stays on its own layer, as in the HTML.

## 9. ExtendScript pitfalls

**Run every script through the skill's runner, never a bare `DoScript`:** on a Mac `scripts/ae_run.sh <script.jsx> [--timeout s] [--set name=value]`, on Windows `powershell -ExecutionPolicy Bypass -File scripts/ae_run.ps1 <script.jsx> [--timeout s] [--set name=value]` (same flags, same exit codes). Both need AE's "Allow Scripts to Write Files and Access Network" preference on: with it off, every run ends in a timeout with an empty log. The editor
can't sit by AE to click OK. It suppresses AE's dialogs, catches every error and prints it as text, and refuses scripts with an
unguarded `alert()`, `confirm()` or `prompt()`, which nothing can suppress. It keeps a lock instead of pinging AE, because a second
script sent while one is waiting raises its own warning dialog. On exit 3 (not open, or an earlier script still running) or 4 (timed
out), AE is waiting on something: stop, tell the editor exactly what to click or close, and wait. Never send AE anything more
meanwhile. If any AE problem isn't fixed in 1–2 minutes, do the same.
- **On Windows each run brings AE to the front** (AE does it itself when a script is handed to it), which can pull the editor out of another app or virtual desktop. Say so before the first run, and put several steps in one script.
- **Never call `app.newProject()` on unsaved work:** AE opens a Save box that nothing suppresses. Use `$.global.__AE_NEW_PROJECT(/comp name pattern/)` from `ae_safe.jsx`; the runner refuses the raw call. `close(CloseOptions.DO_NOT_SAVE_CHANGES)` never asks.
- Closing a project can hang for a long time while a frame renders in the viewer, and a heavy comp may never finish. Ask the editor
  to close it; don't wait on it.
- `comp.saveFrameToPng` returns before the file is written: wait for the files, not the script's end. `scripts/ae_frames.py` saves
  a comp's frames at given times and waits for them.
- On a Mac `DoScript` answers 0, not the script's result; on Windows `AfterFX.com -r` returns before the script ends. Read results from a file.
- **Text presets go on by script with `L.preset()`** (no keys: their timing comes from the layer's in-point). A preset with compiled expressions doesn't run on AE's JavaScript engine, so use a Text Animator with the same look instead (`unfold` on `L.text()`: 2 keys on Offset). A script's `sourceRectAtTime()` can't confirm a preset's text shows: look at a rendered frame.
- **Setting a temporal ease turns both sides of a key Bezier.** Set the interpolation type again afterwards, or a linear side comes back eased (`L.keys()` does this now).
- **After every build, audit the keys against a list the exporter wrote**: counts, whole frames, no hold or roving keys, eases. Then compare AE's frames with the preview: the audit can't see hidden text or a wrong size.
- **In a `catch`, write `e.toString()`, never `"text" + e`.** AE can't turn its own errors into text that way: the handler itself fails with "Object of type Error found where a Number, Array, or Property is needed" and raises a dialog, even inside `try`.
- Reading `maxValue` on a dropdown effect property raises an error; a `File` log needs `lineFeed = "Unix"`.


- **A chained conditional `a ? b : c ? d : e` is misread** as `(a ? b : c) ? d : e`: write if / else. It once turned every
  linear key into Hold.
- ES3 only in builder code: `var`, `function`, no arrows, `let`/`const`, template strings, spread, classes.
- A new shape layer's Position defaults to the comp centre: set `[0,0]` when its paths are in comp pixels.
- A property reference goes stale once its layer gains more properties: queue expressions by property path and set them
  after every layer exists.
- `sourceRectAtTime` can be wrong while the script runs (fonts not settled): don't lay out from it.
- Deterministic noise in JavaScript needs 32-bit integer maths (`Math.imul`), or it silently returns a constant.
- An alert stops scripting until someone clicks it: wrap test queries in `app.beginSuppressDialogs()` and try/catch, write
  results to a file, never call methods that alert on the wrong property type (e.g. `keyRoving` on a non-spatial property).
- `setTemporalEaseAtKey` wants as many eases as the property has dimensions (Scale is 3-D even on a 2-D layer): try the
  lengths.
- Torn edges baked into paths need the source filter's fine noise for their white rims, or the rims read as outlines.

## 10. Why sampled exports put keys on the first and last frame

An exporter that checks each value on every frame of a window and thins the samples to the fewest keys within a tolerance
puts keys on a layer's ends in four ways:
1. The thinning always keeps the first and last sample, so every sampled property starts and ends with a key, even where
   nothing moves.
2. Windows that run from 0 to the comp's end (camera, line widths, fades) put those end keys on the layer's first and last
   frames.
3. Values kept a fixed size on screen while the camera zooms (line widths, label sizes) change whenever the camera moves,
   so they really are keyed across the whole layer. (Better: an expression dividing by the camera's scale, with a slider.)
4. Padding each move's window by a step adds a key just before and after every move.
This is why section 4 forbids sampling: write each move's own 2 keys from the data.
