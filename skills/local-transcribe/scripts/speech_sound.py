#!/usr/bin/env python3
"""Holds: finding where a voice really starts and stops in the sound, for find_line.py (not run by itself).
Needs: ffmpeg, the clip the transcript came from.
Gives: edges(clip, words, first, last) -> the line's start and end on the sound, and the room around it.

A voice is heard by its level and by its pitch: a soft word ending can be as quiet as the room, but it still has a pitch.
"""
import array
import math
import subprocess
from collections.abc import Callable
from pathlib import Path

RATE, STEP = 16000, 160                 # 10 ms steps
AROUND = 12.0                           # seconds either side, to learn this room's and this voice's level
PAUSE = 0.15                            # a shorter silence can be inside a word (k, t, p)
LEAD, TAIL = 0.06, 0.10                 # air kept before the first sound and after the last one
SOFT, LOUD = 5, 16                      # dB over the room: voice if it also has a pitch / voice by its level alone
PITCHED = 0.50
HISS_END = ("s", "x", "z", "ce", "se", "ze", "sh", "ch", "f", "fe", "ge", "th")         # words that end in a hiss, with no pitch
HISS_START = ("s", "c", "z", "f", "ph", "h", "t", "j", "v")


def listen(clip: Path, track: int, start: float, end: float) -> array.array:
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", str(clip), "-t", f"{end - start:.3f}",
                        "-map", f"0:a:{track}", "-af", "aresample=async=1:min_hard_comp=0.005:first_pts=0", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                       capture_output=True, stdin=subprocess.DEVNULL)
    if r.returncode or not r.stdout:
        raise RuntimeError((r.stderr.decode("utf-8", "replace").strip().splitlines() or ["no sound there"])[-1])
    return array.array("h", r.stdout[:len(r.stdout) // 2 * 2])


def pitched(low: list[float], at: int) -> bool:
    """Does the 32 ms around this moment repeat at 80 to 400 Hz? `low` is the sound at 4 kHz."""
    x = low[max(0, at - 64):at + 64 + 50]
    if len(x) < 178:
        return False
    best = 0.0
    for lag in range(10, 51):
        a, b = x[:128], x[lag:lag + 128]
        e = math.sqrt(sum(v * v for v in a) * sum(v * v for v in b))
        best = max(best, sum(map(lambda p, q: p * q, a, b)) / e if e else 0.0)
    return best > PITCHED


def voiced(clip: Path, track: int, start: float, end: float) -> tuple[list[tuple[float, float]], Callable[[float, str, str], float]]:
    """The stretches of voice between start and end, joined over silences shorter than PAUSE; and a function giving the
    quietest moment near a time, for two words with no silence between them (their texts say whose a hiss is)."""
    t0 = max(0.0, start - AROUND)
    x = listen(clip, track, t0, end + AROUND)
    n = len(x) // STEP
    level = []
    for i in range(n):
        s = x[i * STEP:(i + 1) * STEP]
        level.append(10 * math.log10(sum(map(lambda v: v * v, s)) / STEP + 1))
    ranked = sorted(level)
    room, voice = ranked[n // 20], ranked[n * 19 // 20]
    loud, soft = min(room + LOUD, voice - 12), max(min(room + SOFT, voice - 12), voice - 40)
    loud = max(loud, soft)
    low = [sum(x[i:i + 4]) / 4 for i in range(0, len(x) - 3, 4)]
    a, b = max(0, int((start - t0) * 100)), min(n, int((end - t0) * 100) + 1)
    on = [level[i] > loud or level[i] > soft and pitched(low, i * STEP // 4 + 20) for i in range(a, b)]
    runs: list[list[float]] = []
    i = 0
    while i < len(on):
        j = i
        while j < len(on) and on[j]:
            j += 1
        if j - i >= 3:                                                    # a shorter speck is a click
            s, e = t0 + (a + i) / 100, t0 + (a + j) / 100
            if runs and s - runs[-1][1] < PAUSE:
                runs[-1][1] = e
            else:
                runs.append([s, e])
        i = max(j, i + 1)

    def hissing(k: int) -> bool:                                          # most of the sound above about 2.7 kHz: s, sh, f
        s = x[k * STEP:(k + 1) * STEP]
        return level[k] > soft and sum((q - p) ** 2 for p, q in zip(s, s[1:])) > sum(v * v for v in s)

    def quietest(t: float, left: str, right: str) -> float:
        k = max(2, min(n - 3, int((t - t0) * 100)))
        near = range(max(2, k - 12), min(n - 2, k + 13))
        if not near:
            return t
        best = min(near, key=lambda q: sum(level[q - 2:q + 3]) + abs(q - k) * 0.5)
        if left.lower().strip(" .,;:?!\"'").endswith(HISS_END) and not right.lower().strip(" \"'").startswith(HISS_START):
            h = next((q for q in range(best, min(n, best + 8)) if hissing(q)), None)
            while h is not None and h < min(n, best + 25) and hissing(h):   # the word's last "s" comes after a dip
                h += 1
            best = max(best, h or 0)
        return t0 + (best + 0.5) / 100

    return [(s, e) for s, e in runs], quietest


def edges(clip: Path, words: list[dict], first: int, last: int, track: int = 0) -> dict:
    """The line words[first..last] on the sound: "start", "end", "before" and "after" (seconds of silence there, 0 when
    the voice runs straight on), "cut_in", "cut_out"."""
    a, b = words[first], words[last]
    prev, nxt = (words[first - 1] if first else None), (words[last + 1] if last + 1 < len(words) else None)
    runs, quietest = voiced(clip, track, max(0.0, a["start"] - 2), b["end"] + 2)
    if not runs:
        raise RuntimeError("no voice found there")
    far = lambda r, t: max(r[0] - t, t - r[1], 0.0)
    i = min(range(len(runs)), key=lambda k: far(runs[k], min((a["start"] + a["end"]) / 2, a["start"] + 0.15)))
    j = min(range(len(runs)), key=lambda k: far(runs[k], max((b["start"] + b["end"]) / 2, b["end"] - 0.15)))
    j = max(i, j)
    while j + 1 < len(runs) and runs[j + 1][1] <= (nxt["start"] + 0.05 if nxt else b["end"] + 0.3) \
            and runs[j + 1][0] < b["end"]:                                # a word with a silence inside it
        j += 1
    start, end = runs[i][0], runs[j][1]
    before = start - (runs[i - 1][1] if i else max(0.0, a["start"] - 2))
    after = (runs[j + 1][0] if j + 1 < len(runs) else b["end"] + 2) - end
    if prev and prev["end"] - 0.08 > start and (prev["start"] + prev["end"]) / 2 > start:
        start, before = quietest(a["start"], prev["text"], a["text"]), 0.0                                   # no silence between the two words
    if nxt and nxt["start"] + 0.08 < end:
        end, after = quietest(nxt["start"], b["text"], nxt["text"]), 0.0
    return {"start": start, "end": end, "before": before, "after": after,
            "cut_in": start - min(LEAD, before / 2), "cut_out": end + min(TAIL, after / 2)}
