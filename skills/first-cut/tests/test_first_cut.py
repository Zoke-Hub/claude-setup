#!/usr/bin/env python3
"""Tests for first-cut. Synthetic audio only, no project recordings, CPU, fast.

  py -3.12 tests/test_first_cut.py          (Windows)   |   python3.12 tests/test_first_cut.py   (Mac)

Covers the handover's list: a pause is cut, a repeat is found, LOOK never cuts, cuts land on whole
frames, the part option (--from/--to), and nothing is overwritten. Prints PASS/FAIL per test and a count.
"""
import subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS)); sys.dont_write_bytecode = True
import voice, repeats, first_cut

R = voice.R
rng = np.random.default_rng(0)

def tone(dur, freqs):
    """a pitched, harmonic-rich buzz that voice.py hears as a voice; freqs sweeps the pitch across the segment."""
    n = int(dur * R); t = np.arange(n) / R
    f = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(freqs)), freqs)
    phase = 2 * np.pi * np.cumsum(f) / R
    x = sum(a * np.sin(h * phase) for h, a in enumerate([1, .6, .4, .25, .15], 1))
    return (0.3 * x / np.max(np.abs(x))).astype(np.float32)

def sil(dur):
    return rng.normal(0, 3e-4, int(dur * R)).astype(np.float32)

def write_wav(path, x):
    pcm = np.clip(x, -1, 1); pcm = (pcm * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(pcm.tobytes())

def build_clip(path):
    """A clip of distinct spoken-like lines separated by pauses, with line B said again identically.
    Returns the list of (start, end, kind) segments so tests can check against the real geometry."""
    melodies = {
        "A": [140, 190, 160], "B": [230, 120, 200, 150], "C": [110, 170, 130],
        "D": [260, 180, 240], "E": [150, 210, 170, 130], "F": [200, 140, 220],
    }
    plan = [("sil", .6), ("A", 1.4), ("sil", .4), ("B", 1.5), ("sil", .4),
            ("B", 1.5), ("sil", .4), ("C", 1.4), ("sil", .5), ("D", 1.4),
            ("sil", .4), ("E", 1.5), ("sil", .4), ("F", 1.4), ("sil", .6)]
    parts, segs, t = [], [], 0.0
    cache = {}
    for kind, dur in plan:
        if kind == "sil":
            x = sil(dur)
        else:
            if kind not in cache:
                cache[kind] = tone(dur, melodies[kind])
            x = cache[kind]
            dur = len(x) / R
        segs.append((t, t + len(x) / R, kind)); parts.append(x); t += len(x) / R
    write_wav(path, np.concatenate(parts))
    return segs

# ---- test helpers ------------------------------------------------------------
results = []
def check(name, ok, detail=""):
    results.append(ok); print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"  — {detail}" if detail and not ok else ""))

def overlaps(a, b, c, d): return a < d and c < b

# ---- tests -------------------------------------------------------------------
def test_pause_cut(wav, segs):
    cuts, total = first_cut.find(wav, "tight")
    sils = [(a, b) for a, b, k in segs if k == "sil" and b - a > 0.35]
    hit = any(k in ("pause", "quiet") and any(overlaps(i, j, a, b) for a, b in sils) for i, j, k, s in cuts)
    check("a pause is cut", hit, f"{len(cuts)} cuts, none over a >0.35s silence")

def test_repeat_found(wav, segs):
    v = voice.listen(wav); R_ = repeats.find(v)
    bs = [(a, b) for a, b, k in segs if k == "B"]
    (b1a, b1b), (b2a, b2b) = bs[0], bs[1]
    # a match whose 'said before' sits in the first B and whose repeating line starts at the second B
    linked = any(b1a - .3 <= place <= b1b + .3 and b2a - .4 <= line <= b2a + .4 for place, line, *_ in R_)
    check("a repeat is found", linked, f"{len(R_)} matches, none link B->B")

def test_look_never_cuts(tmp):
    src = tmp / "fake.wav"  # only its path is read by read_list; build is not run here
    lst = tmp / "r01_cuts.txt"
    lst.write_text(f"# source: {src.as_posix()}\n# track: 0\n"
                   "CUT   1.00   2.00  pause\n"
                   "LOOK  3.00   4.00  um\n"
                   "KEEP  5.00   6.00  again\n", encoding="utf-8")
    _, _, rows, _ = first_cut.read_list(lst)
    only_cut = rows == [(1.0, 2.0)]
    kept = first_cut.pieces(rows, None, 10.0, 25)  # the 3-4s LOOK region must survive
    look_survives = any(i / 25 <= 3.5 <= j / 25 for i, j in kept)
    check("LOOK and KEEP never cut (only CUT removed)", only_cut and look_survives,
          f"rows={rows}, kept={kept}")

def test_frames_on_sound():
    rows = [(1.03, 2.07), (4.11, 4.93)]
    keep = first_cut.pieces(rows, None, 10.0, 25)
    ints = all(isinstance(i, int) and isinstance(j, int) for i, j in keep)
    spaced = all(j - i >= 2 for i, j in keep)
    # a kept piece keeps at most one frame of handle into a cut (floor before sound, ceil after) and no more
    ov = lambda a, b, c, d: max(0.0, min(b, d) - max(a, c))
    clear = all(ov(i / 25, j / 25, x, y) <= 1 / 25 + 1e-6 for i, j in keep for x, y in rows)
    check("cuts land on whole frames, clear of removed sound", ints and spaced and clear,
          f"keep={keep}")

def test_part_option(wav):
    a, b = 3.0, 8.0
    cuts, total = first_cut.find(wav, "tight", 0, a, b - a)
    inside = all(a - .2 <= i and j <= b + .2 for i, j, k, s in cuts)
    check("--from/--to limits cuts to the part", inside and len(cuts) > 0,
          f"{len(cuts)} cuts, some outside [{a},{b}]")

def test_nothing_overwritten(tmp):
    out = tmp / "out"; out.mkdir()
    (out / "r01_cuts.txt").write_text("x", encoding="utf-8")
    (out / "r02_cuts.txt").write_text("x", encoding="utf-8")
    nxt = first_cut.next_name(out, "cuts.txt")
    ok = nxt.name == "r03_cuts.txt" and not nxt.exists()
    check("nothing overwritten (next number taken)", ok, f"next={nxt.name}")

def test_build_naming(wav, tmp):
    out = tmp / "buildcheck"; out.mkdir()
    lst = out / "r01_cuts.txt"
    lst.write_text(f"# source: {wav.as_posix()}\n# track: 0\n# pace: tight\nCUT   1.00   1.50  pause\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPTS / "first_cut.py"), "build", str(lst), "--no-preview"],
                       capture_output=True, text=True)
    xmls = list(out.glob("*_premiere.xml")); nm = xmls[0].name if xmls else ""
    pre = nm.split("_")[0]
    ok = len(xmls) == 1 and nm.count("_") == 1 and pre[:1] == "r" and pre[1:].isdigit()
    check("build output named rNN_premiere.xml (no double prefix)", ok,
          f"rc={r.returncode}, files={[p.name for p in xmls]}, err={r.stderr[-160:]}")

def main():
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d); wav = tmp / "clip.wav"
        segs = build_clip(wav)
        print("first-cut tests (synthetic audio):")
        test_pause_cut(wav, segs)
        test_repeat_found(wav, segs)
        test_look_never_cuts(tmp)
        test_frames_on_sound()
        test_part_option(wav)
        test_build_naming(wav, tmp)
        test_nothing_overwritten(tmp)
    passed = sum(results); total = len(results)
    print(f"\n{passed}/{total} passed, {total - passed} failed")
    sys.exit(0 if passed == total else 1)

if __name__ == "__main__":
    main()
