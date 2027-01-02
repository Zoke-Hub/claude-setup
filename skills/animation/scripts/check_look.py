# Holds: two brightness checks: text against what is behind it, and the jump in brightness at each cut (a flash).
# Needs: Python 3.10+ with numpy, and ffmpeg on the PATH.
# Gives: one PASS / NOTE / FAIL line per text box or cut; exit code 1 when a check fails.
"""check_look.py text <video or still> --box x,y,w,h [--at 2.4]     is the background quiet enough behind this text?
check_look.py cuts <video> [--at 4.2 9.6]                          does a cut flash? (finds the cuts itself without --at)

Brightness is 0 (black) to 100 (white), as the picture looks in grey. Boxes are in the picture's own pixels, drawn close round the text."""
import argparse, subprocess, sys
from pathlib import Path
try: import numpy as np
except ImportError: sys.exit("This Python has no numpy; use the cut-out venv's Python.")

DARK, LIGHT, BUSY, FLASH = 25, 80, 6, 30     # behind light text at most; behind dark text at least; spread that reads as busy; a jump that reads as a flash


def probe(v):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate", "-of", "csv=p=0", str(v)], capture_output=True, text=True).stdout.strip().split(",")
    if len(p) < 3: sys.exit(f"{Path(v).name} has no picture ffmpeg can read.")
    n, d = (int(x) for x in p[2].split("/")[:2]); return int(p[0]), int(p[1]), n / (d or 1)


def frames(v, vf, w, h, pix, at=None):
    seek = ["-ss", str(at)] if at is not None else []; one = ["-frames:v", "1"] if at is not None else []
    b = subprocess.run(["ffmpeg", "-v", "error", *seek, "-i", str(v), "-vf", vf, *one, "-f", "rawvideo", "-pix_fmt", pix, "-"], capture_output=True).stdout
    c = 3 if pix == "rgb24" else 1; n = len(b) // (w * h * c); return np.frombuffer(b[:n * w * h * c], np.uint8).reshape(n, h, w, c).astype(float)


def grey(rgb): return rgb @ [0.299, 0.587, 0.114] / 2.55


def light(rgb):                              # relative luminance, for the contrast ratio
    c = rgb / 255; c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return c @ [0.2126, 0.7152, 0.0722]


def split(g):
    """the grey level that best parts the letters from what is behind them"""
    h = np.bincount(np.clip(g, 0, 100).astype(int).ravel(), minlength=101).astype(float); w = h.cumsum(); m = (h * np.arange(101)).cumsum()
    with np.errstate(divide="ignore", invalid="ignore"): s = (m[-1] * w / w[-1] - m) ** 2 / (w * (w[-1] - w))
    return int(np.nanargmax(np.where(np.isfinite(s), s, -1)))


def text(a):
    W, H, _ = probe(a.video); x, y, w, h = a.box
    if x < 0 or y < 0 or x + w > W or y + h > H: sys.exit(f"The box goes outside the picture ({W}x{H}).")
    got = frames(a.video, f"crop={w}:{h}:{x}:{y}", w, h, "rgb24", a.at if a.at is not None else 0)
    if not len(got): sys.exit("No frame at that time.")
    g, l = grey(got[0]), light(got[0]); t = split(g); high = g > t; letters = high if high.mean() < 0.5 else ~high      # letters cover less than half of their box
    if min(letters.mean(), 1 - letters.mean()) < 0.01: sys.exit("No text found in that box.")
    near = letters.copy()                    # the letters' soft edges belong to neither side
    for _ in range(2): near[1:] |= near[:-1]; near[:-1] |= near[1:]; near[:, 1:] |= near[:, :-1]; near[:, :-1] |= near[:, 1:]
    if (~near).sum() < 50: sys.exit("The box is too tight: leave a little background round the text.")
    ink, back = np.median(g[letters]), g[~near]; is_light = ink > np.median(back); worst = np.percentile(back, 97 if is_light else 3); li, lw = np.median(l[letters]), np.percentile(l[~near], 97 if is_light else 3)
    ratio = (max(li, lw) + 0.05) / (min(li, lw) + 0.05); mid = back.mean() > DARK if is_light else back.mean() < LIGHT; busy = back.std() > BUSY
    level = "FAIL" if ratio < 3 or (mid and busy) else "NOTE" if ratio < 4.5 or mid or busy else "PASS"
    print(f"{level}  {'light' if is_light else 'dark'} text at {ink:.0f} on a background of {back.mean():.0f} ({'brightest' if is_light else 'darkest'} part {worst:.0f}, spread {back.std():.0f}); contrast {ratio:.1f} to 1 at its worst")
    if level != "PASS": print(f"      wanted: {'at most ' + str(DARK) if is_light else 'at least ' + str(LIGHT)} behind it, calm, and 4.5 to 1. A flat mid-tone colour may stay if the contrast holds.")
    return level == "FAIL"


def cuts(a):
    _, _, fps = probe(a.video); g = grey(frames(a.video, "scale=96:54", 96, 54, "rgb24")); d = np.abs(np.diff(g, axis=0)).mean((1, 2)); b = g.mean((1, 2))
    if a.at: at = [min(max(round(t * fps), 1), len(b) - 1) for t in a.at]
    else:
        usual = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); at = list(np.flatnonzero((d > 8) & (d > 5 * usual + 2)) + 1)
    if not at: print("PASS  no cuts found"); return 0
    for c in at:
        was, now = b[max(c - 1, 0)], b[c]; jump = now - was; level = "NOTE" if abs(jump) > FLASH else "PASS"
        print(f"{level}  cut at {c / fps:.2f} s (frame {c}): {was:.0f} to {now:.0f}" + (f", {'flashes bright' if jump > 0 else 'drops dark'}: bring the graphic about {abs(jump) - FLASH:.0f} or more towards the shot" if level == "NOTE" else ""))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="job", required=True)
    p = sub.add_parser("text"); p.add_argument("video"); p.add_argument("--box", required=True, type=lambda s: [int(v) for v in s.split(",")]); p.add_argument("--at", type=float)
    p = sub.add_parser("cuts"); p.add_argument("video"); p.add_argument("--at", type=float, nargs="+")
    a = ap.parse_args()
    if not Path(a.video).is_file(): sys.exit(f"No file at {a.video}.")
    if a.job == "text" and len(a.box) != 4: sys.exit("--box is x,y,w,h.")
    return int(text(a) if a.job == "text" else cuts(a))


if __name__ == "__main__": sys.exit(main())
