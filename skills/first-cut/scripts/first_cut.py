#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy"]
# ///
"""Holds: the first cut of a talking recording: pauses, breaths, ums and failed takes out, every cut placed on the sound.
Needs: ffmpeg, numpy, scipy, voice.py, repeats.py. A transcript only helps to read the list; no language is needed.
Gives, in --out: rNN_cuts.txt (the list to read and decide in), rNN_cuts.json, and with `build` a preview and a Premiere file.

  first_cut.py find  REC.mp4 --out DIR [--pace tight|natural|gentle] [--transcript T.json] [--track N] [--from S --to S]
  first_cut.py build DIR/r01_cuts.txt [--no-preview] [--no-xml]

In the list every line is one piece:   CUT   12.48  14.02  pause    (the words around it, with a transcript)
CUT goes. LOOK is a guess (a line that seems to be said again, an um it isn't sure of): it stays in until you have read or heard the place and
made it CUT, with the times you want. KEEP leaves a piece in. Add lines of your own: CUT 80.2 83.1 aside. Then build from the list.
Nothing is overwritten: every run takes the next number.
"""
import argparse, json, math, re, subprocess, sys
from fractions import Fraction
from pathlib import Path
from xml.sax.saxutils import escape
try: import numpy as np, scipy
except ImportError: raise SystemExit("numpy and scipy aren't here. Run it as `uv run " + __file__ + " ...`: uv fetches both for this script alone, and changes nothing else")
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import voice, repeats, ums

# a pause longer than `over` is shortened to `out` s after the last sound and `into` s before the next
PACE = {"tight": dict(over=.35, out=.10, into=.05), "natural": dict(over=.60, out=.18, into=.10), "gentle": dict(over=1.0, out=.30, into=.20)}
ALIKE = 0.35                      # how sure a repeat must be to be named; the best few a minute are named from half of that (repeats.sure)
FEW = 3
CHAIN = 15.0                      # a failed take and the next try start at most this much talking apart (s; the pauses between don't count)

def probe(path):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], check=True, capture_output=True, text=True, encoding="utf-8").stdout)
    vid = next((s for s in j["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None); aud = [s for s in j["streams"] if s["codec_type"] == "audio"]
    if not aud: raise SystemExit(f"{path}: no sound in it, so there is nothing to cut by")
    fps = Fraction(vid["r_frame_rate"]) if vid else Fraction(25)
    return dict(fps=fps, w=int(vid["width"]) if vid else 0, h=int(vid["height"]) if vid else 0, video=bool(vid), seconds=float(j["format"]["duration"]),
                rate=int(aud[0]["sample_rate"]), channels=int(aud[0].get("channels", 1)), tracks=len(aud))

def quiet(v):
    """the pauses, with a click or a knock alone between two of them counted in: under 0.25 s, and hardly pitched"""
    out = []
    for a, b in v.pauses(.15):
        if out and a - out[-1][1] < .25 and min(b - a, out[-1][1] - out[-1][0]) > .3 and (v.pitch[v.at(out[-1][1]):v.at(a)] > .75).mean() < .5: out[-1] = (out[-1][0], b)
        else: out.append((a, b))
    return out

def find(path, pace="tight", track=0, start=None, length=None):
    v = voice.listen(path, track, start, length); f = repeats.features(v); off = start or 0; P = PACE[pace]; total = len(v.x) / voice.R; cuts = []
    L = repeats.lines(v)
    # maybe a failed take: a line that sounds like one just before it. What would go is everything from the first try to the next. Never cut
    # by itself: people also repeat a phrase on purpose, and only the words tell the two apart
    again = sorted(((repeats.sure(r), r) for r in repeats.find(v, f, L) if r[3] <= CHAIN), key=lambda q: -q[0]); room = max(2, FEW * v.voice.sum() * voice.HOP / voice.R / 60)
    ends = set()
    for n, (p, (x, y, *_)) in enumerate(again):
        if (p >= ALIKE or n < room and p >= ALIKE / 2) and y not in ends: ends.add(y); cuts.append((x - P["into"], y - P["into"], "again", False))
    for a, b, sure in ums.find(v, f): cuts.append((a, b, "um", sure))
    for a, b in quiet(v):
        head, tail = a <= .02, b >= total - .02
        if b - a > P["over"] or head or tail:
            x, y = (0.0 if head else a + P["out"]), (total if tail else b - P["into"]); kind = v.inside(a, b)
            if y - x > .08: cuts.append((x, y, "pause" if kind == "quiet" else kind, kind != "noise"))
    return sorted((round(a + off, 3), round(b + off, 3), k, s) for a, b, k, s in cuts), total

def words_of(path):
    if not path: return []
    return [(w["start"], w["end"], w["text"].strip()) for w in json.loads(Path(path).read_text(encoding="utf-8"))["words"] if w.get("type", "word") == "word"]

def stutters(W):
    """one to five words said twice or more in a row, by the transcript -> [(first, the last time they are said)], all but the last to look at"""
    key = [re.sub(r"\W", "", w[2].lower()) for w in W]; out = []; k = 0
    while k < len(W):
        for n in (5, 4, 3, 2, 1):
            m = k
            while key[m:m + n] and all(key[m:m + n]) and key[m:m + n] == key[m + n:m + 2 * n]: m += n
            if m > k and W[m][0] - W[k][0] < 12: out.append((W[k][0], W[m][0])); k = m; break
        else: k += 1
    return out

def beside(W, a, b):
    if not W: return ""
    said = " ".join(w[2] for w in W if a - .05 <= (w[0] + w[1]) / 2 <= b + .05); before = " ".join([w[2] for w in W if (w[0] + w[1]) / 2 < a - .05][-4:]); after = " ".join([w[2] for w in W if (w[0] + w[1]) / 2 > b + .05][:4])
    return f"{before} [{said}] {after}"

def next_num(out):
    return max([int(m[1]) for p in out.glob("r*") if (m := re.match(r"r(\d+)_", p.name))] or [0]) + 1

def next_name(out, tail):
    return out / f"r{next_num(out):02d}_{tail}"

def read_list(path):
    src, track, rows = None, 0, []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("# source:"): src = line.split(":", 1)[1].strip()
        elif line.startswith("# track:"): track = int(line.split(":")[1])
        elif line.startswith("# part:"): pass
        elif line.startswith("CUT"):
            p = line.split(None, 4); rows.append((float(p[1]), float(p[2])))
    if not src: raise SystemExit(f"{path}: no '# source:' line")
    part = re.search(r"^# part: ([\d.]+) ([\d.]+)", Path(path).read_text(encoding="utf-8"), re.M)
    return src, track, sorted(rows), (float(part[1]), float(part[2])) if part else None

def pieces(rows, part, seconds, fps):
    """what stays, in whole frames: a piece starts on the frame before its sound and ends on the frame after it"""
    a, b = part or (0.0, seconds); keep, t = [], a
    for x, y in rows:
        if x > t: keep.append((t, min(x, b)))
        t = max(t, y)
    if t < b: keep.append((t, b))
    last = math.floor(seconds * fps + 1e-6); out = []
    for x, y in keep:
        i, j = math.floor(x * fps + 1e-6), min(math.ceil(y * fps - 1e-6), last)
        if out and i <= out[-1][1]: out[-1][1] = max(j, out[-1][1]); continue
        if j - i >= 2: out.append([i, j])
    return out

def xml(src, info, keep, name):
    fps = info["fps"]; base = round(fps); ntsc = "TRUE" if fps.denominator != 1 else "FALSE"; rate = f"<rate><timebase>{base}</timebase><ntsc>{ntsc}</ntsc></rate>"
    total = math.floor(info["seconds"] * fps); url = "file://localhost/" + re.sub(r"%2F", "/", __import__("urllib.parse", fromlist=["quote"]).quote(Path(src).resolve().as_posix().lstrip("/")))
    media = (f"<video><samplecharacteristics>{rate}<width>{info['w']}</width><height>{info['h']}</height></samplecharacteristics></video>" if info["video"] else "") + f"<audio><samplecharacteristics><depth>16</depth><samplerate>{info['rate']}</samplerate></samplecharacteristics><channelcount>{info['channels']}</channelcount></audio>"
    full = f'<file id="f1"><name>{escape(Path(src).name)}</name><pathurl>{escape(url)}</pathurl>{rate}<duration>{total}</duration><media>{media}</media></file>'; used = [False]
    def file():
        if used[0]: return '<file id="f1"/>'
        used[0] = True; return full
    tracks = (["v"] if info["video"] else []) + [f"a{c+1}" for c in range(min(info["channels"], 2))]
    def track(k):
        rows, t = [], 0
        for n, (i, j) in enumerate(keep, 1):
            links = "".join(f"<link><linkclipref>{q}-{n}</linkclipref><mediatype>{'video' if q == 'v' else 'audio'}</mediatype><trackindex>{1 if q == 'v' else q[1:]}</trackindex><clipindex>{n}</clipindex></link>" for q in tracks)
            st = "" if k == "v" else f"<sourcetrack><mediatype>audio</mediatype><trackindex>{k[1:]}</trackindex></sourcetrack>"
            rows.append(f'<clipitem id="{k}-{n}"><name>{escape(Path(src).name)}</name><duration>{total}</duration>{rate}<start>{t}</start><end>{t+j-i}</end><in>{i}</in><out>{j}</out>{file()}{st}{links}</clipitem>'); t += j - i
        return "<track>" + "".join(rows) + "</track>"
    length = sum(j - i for i, j in keep); video = track("v") if info["video"] else ""; audio = "".join(track(k) for k in tracks if k != "v")
    fmt = f"<format><samplecharacteristics>{rate}<width>{info['w']}</width><height>{info['h']}</height></samplecharacteristics></format>"
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="s1"><name>{escape(name)}</name><duration>{length}</duration>{rate}<media>'
            + (f"<video>{fmt}{video}</video>" if info["video"] else "") + f"<audio>{audio}</audio></media></sequence></xmeml>\n")

def preview(src, track, info, keep, out):
    fps = info["fps"]; R = 48000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-map", f"0:a:{track}", "-af", "aresample=async=1:min_hard_comp=0.005:first_pts=0", "-ac", "1", "-ar", str(R), "-f", "f32le", "-"], check=True, capture_output=True, stdin=subprocess.DEVNULL).stdout
    x = np.frombuffer(raw, np.float32); parts = []; ramp = np.linspace(0, 1, 240, dtype=np.float32)       # 5 ms, so a cut never clicks
    for i, j in keep:
        want = round(j * R / fps) - round(i * R / fps); p = x[round(i * R / fps):round(j * R / fps)].copy(); p = np.pad(p, (0, want - len(p)))
        if len(p) > 480: p[:240] *= ramp; p[-240:] *= ramp[::-1]
        parts.append(p)
    sound = ["-f", "f32le", "-ar", str(R), "-ac", "1", "-i", "-"]; data = np.concatenate(parts).tobytes()
    if info["video"]:
        script = out.with_suffix(".filter"); expr = "+".join(f"between(n,{i},{j-1})" for i, j in keep)
        script.write_text(f"[0:v]fps={fps},select='{expr}',setpts=N/({fps})/TB,scale=-2:540[v]", encoding="utf-8")
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(src), *sound, "-/filter_complex", str(script), "-map", "[v]", "-map", "1:a", "-r", str(fps), "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", str(out)]
        subprocess.run(cmd, input=data, check=True); script.unlink()
    else: subprocess.run(["ffmpeg", "-v", "error", "-y", *sound, "-c:a", "aac", "-b:a", "160k", str(out)], input=data, check=True)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="do", required=True)
    p = sub.add_parser("find"); p.add_argument("source"); p.add_argument("--out", required=True); p.add_argument("--pace", choices=PACE, default="tight"); p.add_argument("--transcript"); p.add_argument("--track", type=int, default=0)
    p.add_argument("--from", dest="a", type=float); p.add_argument("--to", dest="b", type=float)
    p = sub.add_parser("build"); p.add_argument("list"); p.add_argument("--no-preview", action="store_true"); p.add_argument("--no-xml", action="store_true"); a = ap.parse_args()
    if a.do == "find":
        info = probe(a.source); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); start, end = a.a or 0.0, min(a.b or info["seconds"], info["seconds"])
        cuts, total = find(a.source, a.pace, a.track, a.a, end - start if a.a or a.b else None); W = words_of(a.transcript)
        cuts = sorted(cuts + [(round(max(0.0, x - .05), 3), round(max(0.0, y - .05), 3), "stutter", False) for x, y in stutters([w for w in W if start <= w[0] < end])]); path = next_name(out, "cuts.txt")
        gone = sum(j - i for i, j, k, s in cuts if s); by = {}
        for i, j, k, s in cuts: by.setdefault((s, k), []).append(j - i)
        head = [f"# source: {Path(a.source).resolve().as_posix()}", f"# track: {a.track}"] + ([f"# part: {start} {end}"] if a.a or a.b else []) + [f"# pace: {a.pace}", f"# {total/60:.1f} min, {gone/60:.1f} min taken out: " + ", ".join(f"{len(v)} {k} {sum(v):.0f} s" for (s, k), v in sorted(by.items()) if s) + "; to look at: " + (", ".join(f"{len(v)} {k}" for (s, k), v in sorted(by.items()) if not s) or "nothing")]
        path.write_text("\n".join(head + [f"{'CUT ' if s else 'LOOK'}  {i:9.2f}  {j:9.2f}  {k:7} {beside(W, i, j)}".rstrip() for i, j, k, s in cuts]) + "\n", encoding="utf-8")
        path.with_suffix(".json").write_text(json.dumps([dict(start=i, end=j, kind=k, sure=bool(s)) for i, j, k, s in cuts]), encoding="utf-8"); print(path); print(head[-1][2:])
    else:
        src, track, rows, part = read_list(a.list); info = probe(src); keep = pieces(rows, part, info["seconds"], info["fps"]); base = Path(a.list)
        length = sum(j - i for i, j in keep) / info["fps"]; print(f"{len(keep)} pieces, {float(length)/60:.1f} min")
        n = next_num(base.parent)                                                          # one number shared by this build's files
        if not a.no_xml: p = base.parent / f"r{n:02d}_premiere.xml"; p.write_text(xml(src, info, keep, f"{Path(src).stem} first cut"), encoding="utf-8"); print(p)
        if not a.no_preview: p = base.parent / f"r{n:02d}_preview.{'mp4' if info['video'] else 'm4a'}"; preview(src, track, info, keep, p); print(p)

if __name__ == "__main__": main()
