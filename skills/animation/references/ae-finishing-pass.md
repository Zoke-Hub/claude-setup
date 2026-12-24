# A project's finishing pass and texture, in After Effects and in the HTML preview

*By Zoke.* Open this when a project has a finish over everything (grain, Posterize Time, chromatic aberration) or a texture,
to build it in the preview while animating or to export it. Measured in AE; the numbers are the recipe.

- **The project's finishing pass, as one adjustment layer on top, with native effects** (for example Add Grain and
  Posterize Time; a chromatic aberration gets its own adjustment layer directly under it, see below): the editor gives the settings per project (`L.applyFinish()` builds it; read them from the comp that matters,
  since a project can hold two versions, such as a colour-grain template). The previews carry the same finish, measured:
  - **Posterize Time** at rate r shows, at comp time t, the scene at `floor(t × r) / r`, counted from the comp's start whatever
    the adjustment layer's in point, and keys are read at that exact sub-frame time. Outside the layer's span, time runs true.
    In a preview, draw each frame at that time.
  - **Add Grain, any settings** (every control tested): render it once in AE, per settings, and use that frame as the plate;
    it is one fixed field for a given size and settings, the same in every comp. Then match its Blending Mode. Mode numbers are
    the menu's order (scripts can't read the names). All five matched AE in Chrome, mean under 0.25 of 255, a rare few pixels up
    to 5. Plate = AE on flat grey 128 (mode 4: on black), kept in full colour:

    | Mode | What it does | In a browser (SVG `feImage` + `feComposite arithmetic`, c = 128 / 255, sRGB) |
    |---|---|---|
    | 1 | Strong in darks, none on white, pattern flipped: out = L − g(1 − L) | k1 1, k2 1 − c, k3 −1, k4 c |
    | 2 | Strong in lights, none on black: out = L + gL | k1 1, k2 1 − c, k3 0, k4 0 |
    | 3 | Plain addition, same strength on every level: out = L + g, clipped | k1 0, k2 1, k3 1, k4 −c |
    | 4 | One-sided, lightens darks: screen of a plate rendered on black | `mix-blend-mode: screen` |
    | 5 | Strongest in midtones, none at black or white | `mix-blend-mode: overlay` |

    - Strength: **Intensity** is linear. **Size** enlarges the grain and multiplies strength with it (2 → ×2, 4 → ×4). **Softness**
      blurs the grain, strength unchanged (0 = single pixels). **Aspect Ratio** stretches it sideways above 1. **Presets** (14) each set
      the R, G, B strengths and grain size; those are the base Intensity multiplies. **Random Seed** gives a different field.
    - **Monochromatic on:** one pattern, at the preset's channel ratio, and the per-channel controls do nothing. **Off:** separate
      R, G, B patterns, about 1.7× stronger; Red / Green / Blue Intensity and Highlights etc. work, Saturation pulls it towards
      mono. **Tint** colours the grain through the channel strengths.
    - **Shadows / Midtones / Highlights** scale strength along a straight line: Shadows at black, Midtones at Midpoint, Highlights at
      white. At 1 / 1 / 1 Midpoint does nothing. Other values need a strength curve in the preview (not built or tested yet).
    - **Animation Speed** runs 0 to 1: 0 is static, 0.5 a new field every 2 frames, 1 a new field every frame. Animate Smoothly changed
      nothing at 1. Moving grain needs a loop of plates, not one (not built or tested yet).
    - **Blend with Original** (Amount) only protects colours near its Matching Color. Viewing Mode must be Final Output.
    - A 1080p review shows 4K grain weaker (about 61 % at Size 1), since pixels average.
  - **VR Chromatic Aberrations** (`Mettle SkyBox Chromatic Aberrat`, bundled with AE) on its own adjustment layer, directly under
    the finishing layer (`L.chroma()`, called by `L.applyFinish` from a `chroma.settings` entry). It **needs GPU rendering**: under
    Mercury Software Only it draws only a red "This effect requires GPU acceleration" banner, so the project must be Metal / CUDA
    (`L.chroma` switches it). Set the properties by matchName, `…Aberrat-0009` Auto VR Properties, `-0002` Frame Layout, `-0010` /
    `-0011` Horizontal / Vertical FOV, `-0003` Point of Interest, `-0004/5/6` Aberration R / G / B, `-0007` Falloff Distance,
    `-0008` Falloff Invert (defaults R −10, B 10, Falloff Distance 50). Measured at Frame Layout 1, FOV 360 × 180, 8 bpc:
    - It treats the frame as a 360 × 180 panorama and moves each channel straight towards or away from the Point of Interest **on
      that sphere** (the angle around the POI never changes). Flattened, that's mostly radial but bent, with sideways parts away
      from the centre lines. Positive Aberration = outward, negative = inward; linear in the amount; every channel alike.
    - Output at angle θ (radians) from the POI samples the channel at θ · (1 − a·e^(−1.387·θ^2.2)), **a = 0.00895 × Aberration**.
      It peaks about 34° out and is gone by 120°: strongest a third of the way to the edge and fading towards it, unlike a lens
      aberration. At ±2 on a 4K frame: 1.8 px at 100 px from the POI, **4.2 px at its peak, 364 px out** (4.7 px vertically,
      409 px out), 1.9 px at 700, 0.6 at 900, 0.15 at 1080, about 0 beyond.
    - Falloff Distance hardly matters from 0 to 8. Falloff Invert turns it into a ring (none in the middle, signs flipped) and a
      Horizontal FOV of 180 roughly doubles and spreads it; neither is modelled. It's static: Posterize Time doesn't touch it.
    - The top and bottom rows are the panorama's poles: AE smears them sideways (strong on fine detail, fading over ~100 rows).
    - **In a browser:** the move is fixed, so precompute maps (`make_chroma.py`) and apply them with an SVG filter
      (`Finish.chroma(el)`, chained before the grain). Chrome's `feDisplacementMap` takes the **nearest pixel** (round(x + d)), so
      each moved channel is 4 whole-pixel taps blended by fraction maps with `feComposite arithmetic`: exact bilinear. Chrome vs AE
      at 4K: mean 0.24–0.33 of 255, 99.9 % under 3; 1080p reviews about 1.1–1.4, most of it the browser's own downscale of the picture. The pole smear isn't matched (the top and bottom few
      rows stay put). Study: `ae-study/chroma-test/FINDINGS.md` (the editor's study folder).
  - **Vivid Light**, where a style uses it, in a browser: colour burn with 2t below mid grey, colour dodge with 2t − 1 above, stacked at
    the layer's opacity. AE scales the texture first and blends after, so split it after the camera's scale: two copies, each
    with an SVG `feComponentTransfer` table (`0 1 1` for burn, `0 0 1` for dodge). Splitting the file beforehand goes wrong when zooming.
  - **A shrinking texture** needs smoothing a browser's own scaling doesn't give: it stays too strong on zoom-outs. Draw it as a
    repeating fill on a frame-sized canvas from halved copies of the tile, blending the two nearest sizes. That also means no edge can show.
  - Compare against AE with a lossless render (`--format png-sequence`): plain headless Chrome stills can capture before the plate loads.

**The texture lies on the world plane.** The texture file changes per project and style; the placement doesn't:
- **Parented to the camera** (the camera null, or the frame's push-in null), so it pans and zooms with the pieces, as if
  the camera filmed one flat sheet. Never fixed to the screen.
- **No edge ever shows:** either one still sized to cover the widest framing with a margin (at 100 % under a push-in that
  only zooms in; scaled up under a camera that pulls out, keeping about 90 px spare at the widest), or a tile with
  **CC RepeTile** expanded in every direction far enough for the whole camera path (thousands of pixels on a long strip).
  Check coverage at every frame from the camera's keys before handing over.
- **Where in the stack:** usually just above the background paper (and its patterns), under the pieces, so the paper is
  textured and the cut-outs stay clean; a second, lighter copy can sit higher (over a map's land, under its labels and
  routes). Sometimes it goes on top of everything.
- **Blend and opacity belong to the texture and the style,** not to this rule: ask for them per project. (One finished style used Vivid Light at 20–50 %, for that texture only.)
- **Where the camera zooms in and out a lot** (8–12×, say), key the texture's Scale on the same keys as the
  camera's zooms so it is never too small or too big on screen; on ordinary moves it just rides the camera.
- **A tile must be seamless:** a plain texture repeated with CC RepeTile shows a line at each join (tested). Make the tile
  seamless first, or overlap copies with feathered Subtract masks, as one finished comp does (120 px feather).
- `L.texture()` reads the camera on every frame to set the RepeTile expansion, and `L.applyFinish()` adds texture and finishing layer from the project's settings file.
- In the preview HTML the same: the texture is a tiled layer inside the camera's world group, not a screen overlay.
