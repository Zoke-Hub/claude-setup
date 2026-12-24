#!/usr/bin/env python3
"""Find a logo's rotational symmetry and true centre, and average its repeats into one sharper image.  (logo-recreation by Zoke)

    symmetry.py <image> --radius <px> [--centre x,y] [--order n] [--annulus 0.08,0.70] [--half 0.8] [--out dir]
    symmetry.py --average out.png a/sym.png b/sym.png        (combine two sources measured with the same radius)

--radius is your unit of measure "R": any clear radius in the image (outer ring, outer edge of the art).
Every later measurement is expressed in R. --annulus is the band (in R) used for scoring; keep text rings
out of it, because lettering does not repeat. --order 1 skips the search (wordmarks, lopsided marks) and
writes a plain enlarged view about --centre. Writes sym.png (covers +-half*R) and sym.json.
"""
import argparse, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from lib import load, sample, symmetrise

ap = argparse.ArgumentParser()
ap.add_argument("image", nargs="?"); ap.add_argument("--radius", type=float); ap.add_argument("--centre"); ap.add_argument("--order", type=int)
ap.add_argument("--annulus", default="0.08,0.70"); ap.add_argument("--half", type=float, default=0.8); ap.add_argument("--out"); ap.add_argument("--average", nargs="+")
a = ap.parse_args()
if a.average:
    out, *srcs = a.average
    Image.fromarray(np.mean([np.asarray(Image.open(s).convert("RGB")).astype(float) for s in srcs], axis=0).astype(np.uint8)).save(out)
    print("wrote", out); sys.exit()
if not a.image or not a.radius: ap.error("image and --radius are required")

raw = Image.open(a.image)
UP = 3                                                     # upsample first so sub-pixel sampling stays smooth
big = np.asarray(Image.fromarray(load(a.image).astype(np.uint8)).resize((raw.width * UP, raw.height * UP), Image.LANCZOS)).astype(np.float32)
R = a.radius
c0 = [float(v) for v in a.centre.split(",")] if a.centre else [raw.width / 2, raw.height / 2]
lo, hi = [float(v) for v in a.annulus.split(",")]

def scores(cx, cy, orders, N):
    """Score each repeat count at one centre. Samples only the scored band, and a turn that several counts share only once."""
    u = (np.arange(N) + 0.5) / N * 2 - 1; X, Y = np.meshgrid(u * a.half, u * a.half); ann = (np.hypot(X, Y) > lo) & (np.hypot(X, Y) < hi)
    X, Y = np.meshgrid(u * a.half * R * UP, u * a.half * R * UP); X, Y = X[ann], Y[ann]; turns, out = {}, {}
    for n in orders:
        acc = np.zeros((len(X), 3), np.float32)
        for k in range(n):
            g = math.gcd(k, n); key = (k // g, n // g)
            if key not in turns:
                t = 2 * math.pi * k / n; ca, sa = math.cos(t), math.sin(t)
                turns[key] = sample(big, cx * UP + X * ca - Y * sa, cy * UP + X * sa + Y * ca)
            acc += turns[key]
        s = acc / n
        out[n] = float((s.max(1) - s.min(1)).var() + s.mean(1).var())        # colour + tone contrast survives only where copies line up
    return out

span = max(3.0, 0.14 * R); steps = np.linspace(-span, span, 13)
counts = [] if a.order == 1 else [a.order] if a.order else list(range(2, 13))
base = scores(*c0, [1], 96)[1] if counts else 1
found = [(scores(c0[0] + dx, c0[1] + dy, counts, 96), dx, dy) for dx in steps for dy in steps] if counts else []
results = {n: max((s[n], dx, dy) for s, dx, dy in found) for n in counts}
# Averaging n unrelated copies keeps about 1/n of the contrast; a true n-fold repeat keeps nearly all of it.
# q rescales that to 0 (no better than chance) .. 1 (perfect repeat), so different counts can be compared.
q = {n: (v[0] / base - 1 / n) / (1 - 1 / n) for n, v in results.items()}
best = max(q.values(), default=0)
order = a.order or max(n for n, v in q.items() if v >= 0.8 * best)
if q: print("repeat score by count (0 = chance, 1 = perfect):", {n: round(v, 2) for n, v in q.items()})
if not a.order and best < 0.5:
    order = 1; print("No rotational symmetry found (best score %.2f, need 0.5). Writing a plain enlarged view; measure it directly." % best)
_, dx, dy = results.get(order, (0, 0, 0))
cx, cy = c0[0] + dx, c0[1] + dy
if order > 1:                                              # refine the centre: coarse step, then quarter-pixel
    for step, reach in ((span / 6, 1), (0.5, 2), (0.25, 2)):
        _, cx, cy = max((scores(cx + i * step, cy + j * step, [order], 200)[order], cx + i * step, cy + j * step) for i in range(-reach * 2, reach * 2 + 1) for j in range(-reach * 2, reach * 2 + 1))
N = 1200
sym = np.clip(symmetrise(big, cx * UP, cy * UP, R * UP, order, N, a.half), 0, 255).astype(np.uint8)
out, n = Path(a.out or Path(a.image).with_suffix("")), 2
while not a.out and (out / "sym.png").exists(): out = Path(a.image).with_suffix("").with_name(f"{Path(a.image).stem}_{n}"); n += 1    # never over an earlier result
out.mkdir(parents=True, exist_ok=True)
Image.fromarray(sym).save(out / "sym.png")
meta = dict(image=str(a.image), centre=[round(cx, 2), round(cy, 2)], radius=R, order=order, half=a.half, N=N, px_per_R=N / 2 / a.half)
(out / "sym.json").write_text(json.dumps(meta, indent=2))
print(f"order {order}, centre ({cx:.2f}, {cy:.2f}) px  ->  {out / 'sym.png'}")
