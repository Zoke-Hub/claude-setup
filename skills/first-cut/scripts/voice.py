#!/usr/bin/env python3
"""Holds: where a voice sounds in a whole recording, by listening alone, so it works in any language.
Needs: ffmpeg, numpy, scipy.
Gives: every 10 ms: is there a voice, how loud, how pitched; and the pauses between, each with what is in it (quiet, breath, noise).

  voice.py REC.mp4            # a summary, and the longest pauses
  import voice; v = voice.listen("REC.mp4"); v.pauses(0.15)

Loudness alone isn't enough: a soft word ending is as quiet as a breath. So it listens for pitch, which a voice has and a breath doesn't,
as well as for loud sounds. The levels are taken from the 30 s around each moment, so a change of distance or gain doesn't matter.
"""
import subprocess, sys
import numpy as np
from scipy.ndimage import percentile_filter

R, HOP, WIN = 16000, 160, 512     # 10 ms steps, 32 ms windows
PITCH = 0.6                       # how clearly pitched a moment must be to count as voice

def load(path, track=0, start=None, length=None):
    pos = (["-ss", str(start)] if start else []) + (["-t", str(length)] if length else [])
    raw = subprocess.run(["ffmpeg", "-v", "error", *pos, "-i", str(path), "-map", f"0:a:{track}", "-af", "aresample=async=1:min_hard_comp=0.005:first_pts=0",
                          "-ac", "1", "-ar", str(R), "-f", "f32le", "-"], check=True, capture_output=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, np.float32)

def db(p): return 10 * np.log10(p + 1e-12)

class Voice:
    def __init__(self, x):
        self.x = x; n = max(0, (len(x) - WIN) // HOP + 1); self.n = n
        w = np.hanning(WIN).astype(np.float32); wn = np.fft.irfft(np.abs(np.fft.rfft(w, 1024)) ** 2)
        lev, pit, flat = np.empty(n, np.float32), np.empty(n, np.float32), np.empty(n, np.float32)
        frames = np.lib.stride_tricks.sliding_window_view(x, WIN)[::HOP] if n else np.empty((0, WIN))
        for i in range(0, n, 20000):
            f = frames[i:i + 20000]; f = f - f.mean(1, keepdims=True); lev[i:i + len(f)] = db((f ** 2).mean(1))
            p = np.abs(np.fft.rfft(f * w, 1024)) ** 2; ac = np.fft.irfft(p)
            pit[i:i + len(f)] = ((ac[:, 40:200] / (ac[:, :1] + 1e-12)) / (wn[40:200] / wn[0])).max(1)      # 80-400 Hz
            b = p[:, 13:384] + 1e-12; flat[i:i + len(f)] = np.exp(np.log(b).mean(1)) / b.mean(1)           # 200 Hz-6 kHz: 1 = hiss, 0 = tone
        self.level, self.pitch, self.flat = lev, pit, flat
        s = lev[::20]; size = min(151, max(3, len(s)))                                                    # 30 s around, 5 times a second
        up = lambda q: np.repeat(percentile_filter(s, q, size=size, mode="nearest"), 20)[:n]
        self.lo, self.hi = up(5), up(95)
        v = ((pit > PITCH) & (lev > np.maximum(self.lo + 8, self.hi - 32))) | (lev > np.maximum(self.lo + 10, self.hi - 18))
        self.voice = np.convolve(v, np.ones(3), "same") >= 2                                              # drop single specks

    def t(self, i): return (i * HOP + WIN / 2) / R
    def at(self, t): return int(np.clip(round((t * R - WIN / 2) / HOP), 0, self.n))

    def pauses(self, least=0.15):
        """[(start, end)] in seconds, where no voice sounds for at least this long; the file's own start and end count too"""
        d = np.diff(np.concatenate([[0], (~self.voice).astype(int), [0]]))
        out = [(self.t(a) if a else 0.0, self.t(b) if b < self.n else len(self.x) / R) for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0])]
        return [p for p in out if p[1] - p[0] >= least]

    def inside(self, a, b):
        """what a pause holds: quiet, breath (a soft hiss of 0.12-1 s) or noise (louder things that aren't a voice)"""
        i, j = self.at(a), self.at(b)
        if j - i < 5: return "quiet"
        up = self.level[i:j] - self.lo[i:j]; hiss = (up > 6) & (self.flat[i:j] > .08) & (self.pitch[i:j] < PITCH)
        if (up > 25).mean() > .1: return "noise"
        d = np.diff(np.concatenate([[0], hiss.astype(int), [0]])); runs = np.where(d == -1)[0] - np.where(d == 1)[0]
        return "breath" if len(runs) and runs.max() >= 12 else "quiet"

def listen(path, track=0, start=None, length=None): return Voice(load(path, track, start, length))

if __name__ == "__main__":
    v = listen(sys.argv[1]); p = v.pauses(); L = len(v.x) / R
    print(f"{L/60:.1f} min, a voice in {v.voice.mean()*100:.0f}% of it, {len(p)} pauses of 0.15 s or more, {sum(b-a for a, b in p):.0f} s in all")
    for a, b in sorted(p, key=lambda q: q[0] - q[1])[:12]: print(f"  {a:8.2f} - {b:8.2f}  {b-a:5.2f} s  {v.inside(a, b)}")
