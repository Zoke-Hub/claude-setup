#!/usr/bin/env python3
"""Frames of videos, and stills, on one captioned sheet that is read whole in one look.

Holds: the sheet Claude looks at to check a render, a cut, a round against the one before it, or a set of stills.
Needs: Pillow (or the cut-out venv, which has it) and ffmpeg.
Gives: <out>/<name>_1.jpg, _2.jpg ... with their paths printed. Nothing is overwritten: a taken name gets the next number.

  frames_sheet.py r03.mp4 --at 0 1.2 4.4                      these moments (seconds, or 1:04.5)
  frames_sheet.py r03.mp4 --frames 10 60 95                   these frame numbers
  frames_sheet.py r03.mp4 --count 12                          12 evenly spread, the first and last frame with them
  frames_sheet.py r03.mp4 --from 2 --to 3 --every 0.1         a stretch, step by step
  frames_sheet.py r02.mp4 r03.mp4 --at 1.2 4.4                two rounds: a row for each, the same moments under each other
  frames_sheet.py r03.mp4 --at 4.4 --crop 680,460,300,480     close up: x,y,width,height in pixels (0 to 1: shares of the picture)
  frames_sheet.py stills/*.png                                stills, each under its name
"""
import argparse, glob, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    for p in ("Scripts/python.exe", "bin/python"):
        venv = Path.home() / ".claude/venvs/cutout" / p
        if venv.exists() and not os.environ.get("FRAMES_SHEET_VENV"):
            sys.exit(subprocess.run([str(venv), *sys.argv], env={**os.environ, "FRAMES_SHEET_VENV": "1"}).returncode)
    sys.exit("frames_sheet.py needs Pillow: pip install pillow")

SIDE, GAP, CAP = 1560, 8, 24         # a picture larger than this is shrunk before Claude sees it
STILLS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp", ".gif"}
FONTS = ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def tool(name):
    for p in (shutil.which(name), "/opt/homebrew/opt/ffmpeg-full/bin/" + name, "/opt/homebrew/bin/" + name, "/usr/local/bin/" + name):
        if p and os.path.exists(p): return p
    sys.exit(name + " isn't installed here")


def seconds(text):
    if not re.fullmatch(r"(\d+:){0,2}\d+(\.\d+)?", text): raise argparse.ArgumentTypeError(f"{text!r} is not a time: 4.4 or 1:04.5")
    t = 0.0
    for part in text.split(":"): t = t * 60 + float(part)
    return t


def facts(video):
    """(frames a second, length in seconds, frames) of a video's picture"""
    r = subprocess.run([tool("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate,nb_frames,duration:format=duration", "-of", "default=nw=1", str(video)],
                       capture_output=True, text=True)
    d = {}
    for line in r.stdout.splitlines():
        k, _, v = line.partition("=")
        if v not in ("", "N/A"): d.setdefault(k, v)
    if "avg_frame_rate" not in d or d["avg_frame_rate"].startswith("0"): sys.exit(f"{video}: no picture could be read ({r.stderr.strip().splitlines()[-1] if r.stderr.strip() else 'not a video'})")
    a, _, b = d["avg_frame_rate"].partition("/")
    fps, length = float(a) / float(b or 1), float(d.get("duration", 0))
    return fps, length, int(d.get("nb_frames", 0)) or max(1, round(length * fps))


def frame(video, n, fps):
    """frame n (from 0) as a picture; the seek lands just before it, so rounding never takes its neighbour"""
    r = subprocess.run([tool("ffmpeg"), "-v", "error", "-ss", f"{max(0, (max(0, n - round(10 * fps)) - 0.4) / fps):.5f}", "-i", str(video), "-vf", f"fps={fps}:start_time=0,select=gte(n\\,{min(n, round(10 * fps))})", "-frames:v", "1", "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True)
    if not r.stdout: return None
    import io
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def cropped(im, box):
    if not box: return im
    x, y, w, h = [v * s if max(box) <= 1 else v for v, s in zip(box, (im.width, im.height) * 2)]
    x, y = min(max(0, x), im.width - 1), min(max(0, y), im.height - 1)
    return im.crop((round(x), round(y), round(min(im.width, x + max(1, w))), round(min(im.height, y + max(1, h)))))


def shown(path):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):                             # a cut-out: on mid grey, so light and dark edges both show
        im = im.convert("RGBA"); im = Image.alpha_composite(Image.new("RGBA", im.size, (150, 150, 150, 255)), im)
    return im.convert("RGB")


def pages(rows, cols):
    """rows of (caption, picture) laid out on sheets no larger than SIDE; every picture of a sheet at one scale, never enlarged past 3 times"""
    w = (SIDE - GAP * (cols + 1)) // cols
    k = min(3, w / max(im.width for r in rows for _, im in r))
    k = min(k, (SIDE - 2 * GAP - CAP) / max(im.height for r in rows for _, im in r))
    font = next((ImageFont.truetype(f, 17) for f in FONTS if os.path.exists(f)), ImageFont.load_default())
    out, y, sheet, draw = [], SIDE, None, None
    for r in rows:
        small = [(c, im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)) for c, im in r]
        h = max(im.height for _, im in small) + CAP + GAP
        if y + h > SIDE:
            if sheet: out.append(sheet.crop((0, 0, SIDE, y)))
            sheet, y = Image.new("RGB", (SIDE, max(SIDE, h + GAP)), (232, 232, 232)), GAP
            draw = ImageDraw.Draw(sheet)
        cell = max(im.width for _, im in small) + GAP
        for i, (c, im) in enumerate(small):
            while c and draw.textlength(c, font=font) > cell - GAP and len(c) > 4: c = c[:-2].rstrip(" …") + "…"
            draw.text((GAP + i * cell, y), c, fill=(20, 20, 20), font=font)
            sheet.paste(im, (GAP + i * cell, y + CAP))
        y += h
    return out + [sheet.crop((0, 0, GAP + sum(im.width + GAP for _, im in small) if len(rows) == 1 else SIDE, y))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="videos and stills")
    ap.add_argument("--at", nargs="+", type=seconds, default=[]); ap.add_argument("--frames", nargs="+", type=int, default=[]); ap.add_argument("--count", type=int)
    ap.add_argument("--from", dest="start", type=seconds, default=0.0); ap.add_argument("--to", type=seconds); ap.add_argument("--every", type=seconds, help="a frame every so many seconds")
    ap.add_argument("--crop", help="x,y,width,height, in pixels or as shares"); ap.add_argument("--cols", type=int); ap.add_argument("--out", default="."); ap.add_argument("--name", default="sheet")
    a = ap.parse_args()
    files = [Path(p) for f in a.files for p in (sorted(glob.glob(f)) if not os.path.exists(f) and re.search(r"[*?\[]", f) else [f])]
    gone = [str(f) for f in files if not f.is_file()]
    if gone or not files: sys.exit("not found: " + ", ".join(gone or a.files))
    try: box = [float(v) for v in a.crop.split(",")] if a.crop else None
    except ValueError: box = []
    if box is not None and len(box) != 4: sys.exit("--crop takes four numbers: x,y,width,height")
    videos, stills = [f for f in files if f.suffix.lower() not in STILLS], [f for f in files if f.suffix.lower() in STILLS]
    same = len({f.name for f in videos}) < len(videos)
    rows, wide = [], 0
    for v in videos:
        fps, length, total = facts(v)
        end = min(a.to, length) if a.to is not None else length
        if a.at or a.frames: want = a.frames + [round(t * fps) for t in a.at]
        elif a.every: want = [round((a.start + i * a.every) * fps) for i in range(int((end - a.start) / a.every + 1e-6) + 1)]
        else:
            n, f0, f1 = max(1, a.count or 12), round(a.start * fps), max(round(a.start * fps), round(end * fps) - 1)
            want = [round(f0 + (f1 - f0) * i / max(1, n - 1)) for i in range(n)]
        if len(want) > 160: sys.exit(f"{len(want)} frames is too many for sheets: ask for a shorter stretch or a longer step")
        past = [n for n in want if n >= total]
        if past: print(f"{v.name} ends at {(total - 1) / fps:.2f} s (frame {total - 1}): {len(past)} asked for after that, shown as its last frame")
        want = [min(n, total - 1) for n in want]
        with ThreadPoolExecutor(4) as pool: got = list(pool.map(lambda n: frame(v, n, fps), want))
        if None in got: sys.exit(f"{v.name}: frame {want[got.index(None)]} could not be read")
        label = (v.parent.name + "/" if same else "") + v.stem
        row = [(f"{n / fps:.2f} s  f{n}" + (f"  {label}" if len(videos) > 1 else ""), cropped(im, box)) for n, im in zip(want, got)]
        rows.append(row); wide = max(wide, len(row))
    if stills: rows.append([(s.name, cropped(shown(s), box)) for s in stills]); wide = max(wide, len(stills))
    shape = rows[0][0][1].width / rows[0][0][1].height
    cols = min(wide, a.cols or (len(videos) > 1 and wide <= 5 and wide) or (3 if shape > 1.2 else 6 if shape < 0.8 else 4))
    # two or more videos: the same moments stay under each other, so their rows are cut at the same places and interleaved
    parts = [[r[i:i + cols] for i in range(0, len(r), cols)] for r in rows]
    laid = [p[i] for i in range(max(map(len, parts))) for p in parts if i < len(p)] if len(videos) > 1 else [q for p in parts for q in p]
    os.makedirs(a.out, exist_ok=True); n = 1
    for s in pages(laid, cols):
        while (Path(a.out) / f"{a.name}_{n}.jpg").exists(): n += 1
        p = Path(a.out) / f"{a.name}_{n}.jpg"; s.save(p, quality=90); print(p.resolve())


if __name__ == "__main__":
    main()
