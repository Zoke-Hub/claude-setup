#!/usr/bin/env python3
"""Holds: how far a cut list is from an edit made by hand, to see whether a change of settings really helps.
Needs: the list, the recording, and the edit: a Premiere project (.prproj) that cuts that recording, or another list.
Gives: which of the editor's cuts were found, how close, what was cut that they kept, and the air they left at their cuts.

  score.py r01_cuts.txt EDIT.prproj [--from S --to S]
"""
import argparse, gzip, sys
from pathlib import Path
import xml.etree.ElementTree as X
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import first_cut, voice
TICK = 254016000000

def from_project(path, name):
    """what the project keeps of the recording called `name`: the sound clips' in and out, in seconds"""
    r = X.fromstring(gzip.open(path).read()); ob = {e.get("ObjectID"): e for e in r if e.get("ObjectID")}; keep = []
    ref = lambda e: ob.get(e.get("ObjectRef")) if e is not None else None
    for e in r.iter("AudioClipTrackItem"):
        s = ref(e.find(".//SubClip")); c = ref(s.find("Clip")) if s is not None else None
        if c is None or s.findtext("Name") != name or c.find(".//OutPoint") is None: continue
        i = c.find(".//InPoint"); keep.append((int(i.text) / TICK if i is not None else 0.0, int(c.find(".//OutPoint").text) / TICK))
    keep.sort(); return [(a[1], b[0]) for a, b in zip(keep, keep[1:]) if b[0] - a[1] > .02], (keep[0][0], keep[-1][1])

def compare(mine, theirs, v, a, b):
    m, t = np.zeros(int(b * 100) + 1, bool), np.zeros(int(b * 100) + 1, bool)
    for q, rows in ((m, mine), (t, theirs)):
        for x, y in rows: q[int(x * 100):int(y * 100)] = True
    th = [(x, y) for x, y in theirs if a <= x and y <= b]; near = lambda e, k: min((abs(e - r[k]) for r in mine), default=99)
    found = [m[int(x * 100):int(y * 100)].mean() for x, y in th]; vo = np.interp(np.arange(len(m)) / 100, (np.arange(v.n) * voice.HOP + voice.WIN / 2) / voice.R, v.voice.astype(float)) > .5
    s = slice(int(a * 100), int(b * 100)); extra = [(x, y) for x, y in mine if a <= x and y <= b and not t[int(x * 100):int(y * 100)].any()]
    return dict(theirs=len(th), found=sum(f > .5 for f in found), partly=sum(0 < f <= .5 for f in found), start_off=float(np.median([near(x, 0) for x, _ in th])), end_off=float(np.median([near(y, 1) for _, y in th])),
                extra=len(extra), extra_s=float(sum(y - x for x, y in extra)), speech_lost=float((m & ~t & vo)[s].sum() / 100), speech_left=float((t & ~m & vo)[s].sum() / 100), missed=[th[i] for i, f in enumerate(found) if f <= .5])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("list"); ap.add_argument("edit"); ap.add_argument("--from", dest="a", type=float); ap.add_argument("--to", dest="b", type=float); q = ap.parse_args()
    src, track, mine, _ = first_cut.read_list(q.list)
    if q.edit.endswith(".prproj"): theirs, (a, b) = from_project(q.edit, Path(src).name)
    else: theirs, (a, b) = first_cut.read_list(q.edit)[2], (0, first_cut.probe(src)["seconds"])
    r = compare(mine, theirs, voice.listen(src, track), q.a or a, q.b or b)
    print(f"the edit has {r['theirs']} cuts here: {r['found']} found, {r['partly']} partly; a found cut's start is {r['start_off']*1000:.0f} ms off, its end {r['end_off']*1000:.0f} ms (half are closer)")
    print(f"{r['extra']} cuts the edit doesn't have ({r['extra_s']:.0f} s); speech cut that the edit kept: {r['speech_lost']:.1f} s; speech left that the edit cut: {r['speech_left']:.1f} s")
    for x, y in r["missed"]: print(f"  not found: {x:.2f} - {y:.2f}")
