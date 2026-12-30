#!/usr/bin/env python3
"""Holds: uh, um and hmm found by their sound: a small model of our own that knows the steady, half-open sound people hold while they think.
Needs: numpy, voice.py, repeats.py, um_model.npz beside it (made by train_ums.py).
Gives: find(v) -> [(start, end, sure?)]. Sure ones may be cut; the others are only named.

  ums.py REC.mp4
"""
import sys
from pathlib import Path
import numpy as np
import voice, repeats

S = repeats.STEP * voice.HOP / voice.R; AROUND = range(-9, 10, 3)      # what it hears of the moment: 0.18 s to each side
LEAST = 0.12
MODEL = Path(__file__).with_name("um_model.npz")

def inputs(v, f):
    n = len(f); at = lambda a: a[::repeats.STEP][:n]
    g = np.concatenate([f[:, :20] * 5, at((v.level - v.hi) / 20)[:, None], at(v.pitch)[:, None]], 1)
    return np.concatenate([np.roll(g, -o, 0) for o in AROUND], 1).astype(np.float32), at(v.voice)

def chance(w, m):
    h = np.maximum(0, w @ m["w0"] + m["b0"]); return 1 / (1 + np.exp(-np.clip(h @ m["w1"] + m["b1"], -30, 30)))[:, 0]

def runs(p, on, least):
    q = np.convolve(p, np.ones(5) / 5, "same"); d = np.diff(np.concatenate([[0], ((q > least) & on).astype(int), [0]]))
    return [(a * S, b * S, float(q[a:b].mean())) for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]) if (b - a) * S >= LEAST]

def alone(v, a, b):
    """an um is only cut by itself when a pause stands on at least one side of it, or a word next to it loses its end"""
    quiet = lambda i, j: (~v.voice[max(0, i):j]).sum() >= 5
    return quiet(v.at(a) - 12, v.at(a) + 2) or quiet(v.at(b) - 2, v.at(b) + 12)

def find(v, f=None):
    if not MODEL.exists(): return []
    m = np.load(MODEL); f = repeats.features(v) if f is None else f; w, on = inputs(v, f); p = chance(w, m)
    return [(a, b, bool(s >= m["sure"] and alone(v, a, b))) for a, b, s in runs(p, on, float(m["maybe"]))]

if __name__ == "__main__":
    for a, b, s in find(voice.listen(sys.argv[1])): print(f"{a:8.2f} {b:8.2f}  {'sure' if s else 'maybe'}")
