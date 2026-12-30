#!/usr/bin/env python3
"""Holds: which lines are said again, found by the shape of their sound, so it works in any language and needs no transcript.
Needs: numpy, scipy, voice.py.
Gives: for every line start, the places before it that sound the same, and how surely.

  repeats.py REC.mp4          # the pairs it finds

A take that failed is said again from its start, or from a few words back. So the beginning of every line (after a pause of 0.12 s or more)
is laid over all that was said in the 60 s before it, stretched in time where one was said slower. What counts as alike is taken from the recording itself:
how close two lines of this voice, in this room, come by chance.
"""
import sys
import numpy as np
from scipy.fft import dct
import voice

STEP = 2                          # features every 20 ms
BACK = 60.0                       # how far back a line is looked for (s)
AT = (19, 29, 39, 54, 74)         # lengths laid over: 0.4, 0.6, 0.8, 1.1 and 1.5 s

def features(v):
    """the shape of the sound (20 cepstra and how they move), evened out for the voice and the room"""
    hz = lambda m: 700 * (10 ** (m / 2595) - 1); mel = lambda f: 2595 * np.log10(1 + f / 700)
    edge = np.floor((512 + 1) * hz(np.linspace(mel(100), mel(7000), 42)) / voice.R).astype(int); bank = np.zeros((40, 257), np.float32)
    for m in range(40):
        a, b, c = edge[m], max(edge[m + 1], edge[m] + 1), max(edge[m + 2], edge[m + 1] + 2)
        bank[m, a:b] = np.linspace(0, 1, b - a, endpoint=False); bank[m, b:c] = np.linspace(1, 0, c - b, endpoint=False)
    fr = np.lib.stride_tricks.sliding_window_view(v.x, voice.WIN)[::voice.HOP * STEP]; w = np.hanning(voice.WIN).astype(np.float32); out = []
    for i in range(0, len(fr), 20000):
        p = np.abs(np.fft.rfft(fr[i:i + 20000] * w, 512)) ** 2; out.append(dct(np.log(p @ bank.T + 1e-9), type=2, norm="ortho", axis=1)[:, 1:21])
    c = np.concatenate(out).astype(np.float32); on = v.voice[::STEP][:len(c)]
    c = (c - c[on].mean(0)) / (c[on].std(0) + 1e-6); d = np.zeros_like(c); d[2:-2] = (c[4:] - c[:-4]) / 2
    f = np.concatenate([c, d * .7], 1); return f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-6)

def lines(v, least=0.12):
    """[(start, end)] of the voice between pauses of at least this long"""
    p = v.pauses(least); e = [0.0] + [t for q in p for t in q] + [len(v.x) / voice.R]
    return [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a >= .12]

def lay_over(f, now, back):
    """each line start in `now` laid over every place of the `back` steps before it, at its own speed (0.5 to 2 times)
    -> mean distance [line, length, place] and where that path began [line, length, place], for the lengths in AT"""
    n = len(now); place = now[:, None] - back + np.arange(back); ok = place >= 0; past = f[np.maximum(place, 0)]; keep, began = [], []
    cost = begin = None
    for i in range(AT[-1] + 1):
        d = 1 - np.einsum("nwk,nk->nw", past, f[np.minimum(now + i, len(f) - 1)]); d[~ok] = 9
        if i == 0: cost, begin = d.copy(), np.broadcast_to(np.arange(back), d.shape).copy()
        else:
            c1, c2 = np.full_like(cost, np.inf), np.full_like(cost, np.inf); c1[:, 1:] = cost[:, :-1]; c2[:, 2:] = cost[:, :-2]; c0 = cost + .15; c2 += .1
            b1, b2 = np.zeros_like(begin), np.zeros_like(begin); b1[:, 1:] = begin[:, :-1]; b2[:, 2:] = begin[:, :-2]
            m = np.minimum(np.minimum(c0, c1), c2); begin = np.where(m == c1, b1, np.where(m == c0, begin, b2)); cost = d + m
        if i in AT: keep.append(cost / (i + 1)); began.append(begin.copy())
    return np.stack(keep, 1), np.stack(began, 1)

def find(v, f=None, L=None, most=3):
    """-> [(the place said before, the line that says it again, how far below chance at each length in AT, talk between in s)], best first"""
    f = features(v) if f is None else f; L = lines(v) if L is None else L; T = STEP * voice.HOP / voice.R
    fr = np.array([max(0, int(round((a * voice.R - voice.WIN / 2) / (voice.HOP * STEP)))) for a, _ in L]); long = np.array([(b - a) / T for a, b in L]); back = int(BACK / T); out = []
    said = np.concatenate([[0], np.cumsum(v.voice)]) * voice.HOP / voice.R; talk = lambda k: said[min(k * STEP, v.n)]; on = np.concatenate([v.voice[::STEP], [False] * 4])
    C, B = [], []
    for k in range(0, len(fr), 24):
        c, b = lay_over(f, fr[k:k + 24], back); C.append(c); B.append(b)
    C, B = np.concatenate(C), np.concatenate(B); seen = C[:, :, ::7]; seen = [x[np.isfinite(x) & (x < 3)] for x in (seen[:, q].ravel() for q in range(len(AT)))]
    mid = np.array([np.median(x) for x in seen]); spread = np.array([np.median(x) - np.percentile(x, 16) for x in seen]) + 1e-6
    for j in range(len(fr)):
        z = (mid[:, None] - C[j]) / spread[:, None]                                       # [length, end place]
        own = []
        for q in range(len(AT)):                                                            # and against this line's own chance matches
            c = C[j, q]; c = c[np.isfinite(c) & (c < 3)]; md = np.median(c) if len(c) > 50 else mid[q]; own.append((md, max(md - np.percentile(c, 16), spread[q] * .5) if len(c) > 50 else spread[q]))
        fits = [q for q in range(len(AT)) if AT[q] <= max(long[j] + 3, AT[0])]              # not past the line's own end
        last = back - np.array(AT)[:, None] * .6; z[np.arange(back) > last] = -9            # nor into itself
        best = z[fits].max(0); got = []
        while len(got) < most:
            e = int(best.argmax())
            if best[e] < 1.5: break
            q = fits[int(z[fits, e].argmax())]; s0 = int(B[j, q, e]); k = fr[j] - back + s0; near = np.abs(np.arange(back) - e) < 15; best[near] = -9
            if k < 0 or not on[max(0, k):k + 5].any() or any(abs(k - g) < 15 for g in got): continue
            row = [float(z[r][(B[j, r] >= s0 - 5) & (B[j, r] <= s0 + 5)].max(initial=-3)) if r in fits else -3.0 for r in range(len(AT))]
            out.append((k * T, float(L[j][0]), row, float(talk(fr[j]) - talk(k)), float(C[j, q, e]), float((own[q][0] - C[j, q, e]) / own[q][1]))); got.append(k)
    return out

def sure(r):
    """how likely (0 to 1) it really is the same words: learned from recordings whose words were known (score.py's notes say how to redo it)"""
    return float(1 / (1 + np.exp(-(max(r[2]) * WEIGHT[0] + r[5] * WEIGHT[1] + WEIGHT[2]))))

WEIGHT = (.38, .68, -6.16)

if __name__ == "__main__":
    import time
    t = time.time(); v = voice.listen(sys.argv[1]); R = sorted(find(v), key=lambda r: -max(r[2]))[:40]; print(f"{time.time()-t:.1f} s")
    for a, b, z, talk, *_ in R: print(f"{a:8.2f} {b:8.2f}  talk between {talk:5.1f} s  " + " ".join(f"{x:5.1f}" for x in z))
