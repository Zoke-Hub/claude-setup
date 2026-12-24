# Holds: the checks a finished video can answer by itself: first frame, uncovered edges, what moves when, the still end.
# Needs: Python 3.10+ with numpy, and ffmpeg / ffprobe on the PATH. Any video: HyperFrames, After Effects, a puppet render.
# Gives: one PASS / FAIL / NOTE line per check, with frame numbers; exit code 1 when a check fails.
"""check_render.py <video> [--beats beats.json] [--fps 25] [--end 0.4]

  file      size, frame rate (25 unless --fps says otherwise), length
  frame 0   what the first frame shows, against the fullest frame
  edges     black along an edge while the picture just inside it isn't: a scaled or moved picture leaving a gap
  moves     the stretches where something moves; with --beats, whether a change starts on each beat (within 2 frames)
  end       the last --end seconds hold still
For a HyperFrames page run check_motion.cjs first: it reads the page itself and is exact about words and beats."""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

try: import numpy as np
except ImportError: sys.exit("This Python has no numpy; use the cut-out venv's Python, or `pip install numpy`.")

W, H, D = 320, 180, 24                      # the small picture, and how deep inside the frame an edge is compared


def raw(video, vf, w, h, pix="gray"):
    """every frame of the filtered video, one array at a time"""
    n = w * h * (3 if pix == "rgb24" else 1)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-vf", vf, "-f", "rawvideo", "-pix_fmt", pix, "-"], stdout=subprocess.PIPE)
    while len(b := p.stdout.read(n)) == n: yield np.frombuffer(b, np.uint8).reshape((h, w, 3) if pix == "rgb24" else (h, w)).astype(np.int16)
    p.wait()


def ranges(frames, join=1):
    out = []
    for f in frames:
        if out and f - out[-1][1] <= join: out[-1][1] = f
        else: out.append([f, f])
    return out


def longest(on):
    """length of the longest unbroken run of True"""
    at = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(np.int8), [0]])))
    return int((at[1::2] - at[::2]).max()) if len(at) else 0


def show(rs, most=8): return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in rs[:most]) + (" ..." if len(rs) > most else "")


def filled(im):
    """share (%) of a picture that differs from its own most common colour"""
    q = im >> 3; key = (q[..., 0].astype(np.int32) << 10) | (q[..., 1] << 5) | q[..., 2]
    k = np.bincount(key.ravel()).argmax(); g = np.array([(k >> 10 & 31) << 3, (k >> 5 & 31) << 3, (k & 31) << 3])
    return float((np.abs(im - g).max(-1) > 20).mean() * 100)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--beats"); ap.add_argument("--fps", type=float, default=25); ap.add_argument("--end", type=float, default=0.4)
    a = ap.parse_args(); v = Path(a.video); bad = 0
    if not v.is_file(): sys.exit(f"No video at {v}.")
    if a.beats and not Path(a.beats).is_file(): sys.exit(f"No beats file at {a.beats}.")
    if not shutil.which("ffmpeg"): sys.exit("ffmpeg is not on the PATH.")
    def say(ok, name, text):
        nonlocal bad
        bad += ok is False; print(f"{'FAIL' if ok is False else 'PASS' if ok else 'NOTE'}  {name:8} {text}")
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate:stream_side_data=rotation", "-of", "json", str(v)], capture_output=True, text=True)
    streams = json.loads(p.stdout or "{}").get("streams")
    if not streams: sys.exit(f"{v.name} has no picture ffmpeg can read.")
    s = streams[0]; vw, vh = s["width"], s["height"]; turn = next((int(x["rotation"]) for x in s.get("side_data_list", []) if "rotation" in x), 0); vw, vh = (vh, vw) if turn % 180 else (vw, vh); n, d = map(int, s["avg_frame_rate"].split("/")); fps = n / (d or 1)

    small = list(raw(v, f"scale={W}:{H}", W, H, "rgb24")); N = len(small)
    if not N: sys.exit(f"{v.name} has no frames ffmpeg can read.")
    say(abs(fps - a.fps) < 0.01, "file", f"{vw}x{vh}, {fps:g} fps, {N} frames, {N / fps:.2f} s")
    fill = [filled(im) for im in small[::max(N // 12, 1)] + [small[-1]]]; most = max(fill); share = fill[0] / most * 100 if most else 0
    say(fill[0] > 0.3 and share >= 8, "frame 0", f"{fill[0]:.1f} % of the picture is drawn, {share:.0f} % of the fullest frame" + (": empty" if fill[0] <= 0.3 else ": nearly empty" if share < 8 else ""))

    clean = True
    for side, outer, inner, size in (("top", "iw:2:0:0", f"iw:2:0:{D}", (vw, 2)), ("bottom", "iw:2:0:ih-2", f"iw:2:0:ih-{D}", (vw, 2)),
                                     ("left", "2:ih:0:0", f"2:ih:{D}:0", (2, vh)), ("right", "2:ih:iw-2:0", f"2:ih:iw-{D}:0", (2, vh))):
        ax = 0 if size[1] == 2 else 1; hit = []
        for f, (o, i) in enumerate(zip(raw(v, "crop=" + outer, *size), raw(v, "crop=" + inner, *size))):
            o, i = o.min(ax), i.mean(ax)
            if longest((o <= 18) & (i - o > 25)) > 0.05 * len(o): hit.append(f)        # a gap is one long run; letters crossing the edge are short ones
        if hit: clean = False; say(False, "edges", f"{side}: black shows, frames {show(ranges(hit))}")
    if clean: say(True, "edges", "no black along any edge on any frame")

    moving = [f for f in range(1, N) if (np.abs(small[f] - small[f - 1]).max(-1) > 12).mean() > 0.0002]; runs = ranges(moving, 2)
    say(None, "moves", f"frames {show(runs, 14)}" if runs else "nothing moves")
    if a.beats:
        for name, b in json.loads(Path(a.beats).read_text(encoding="utf-8")).items():
            starts = [r[0] for r in runs]; near = min(starts, key=lambda x: abs(x - b["f"])) if starts else None
            if near is not None and abs(near - b["f"]) <= 2 or b["f"] <= 2: say(True, "beats", f"{name}: a change starts at frame {near if b['f'] > 2 else 0}, beat {b['f']}")
            elif any(x <= b["f"] <= y for x, y in runs): say(None, "beats", f"{name}: frame {b['f']} falls inside a move already running; look at it")
            else: say(False, "beats", f"{name}: nothing starts at frame {b['f']}" + (f" (nearest change: {near})" if near is not None else ""))
    tail = N - round(a.end * fps); late = [f for f in moving if f >= tail]
    say(None if late else True, "end", f"still moving in the last {a.end:g} s, frames {show(ranges(late))}: right only for motion meant to go on" if late else f"the last {a.end:g} s hold still")
    sys.exit(1 if bad else 0)


if __name__ == "__main__": main()
