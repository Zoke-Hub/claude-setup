# Holds: a voiceover's words turned into named beats on whole frames.
# Needs: Python 3.10+ and a word-timed transcript (local-transcribe, hyperframes or whisper JSON).
# Gives: beats.json and beats.js (window.BEATS.<name>.t in seconds, .f in frames), and a table with the pauses to hold on.
"""beats.py <transcript.json> <out folder> "name=spoken words" ...

  "paris=Paris"          the beat lands on the first "Paris" after the beat before it
  "paris=Paris@2"        on the second "Paris" of the whole transcript
  "head:title=Three"     a title: starts 0.4 s before its word
  "dots=the dots:-0.5"   half a second before the first of these words
Times count from --start (where this animation begins in the voiceover, in seconds). Matching ignores case and punctuation."""
import argparse, json, re, sys, unicodedata
from pathlib import Path


def stop(msg): sys.exit(msg)


def words_of(data):
    """[(text, start, end)] from any of the usual layouts"""
    if isinstance(data, dict) and "words" not in data and "segments" in data:
        data = [w for s in data["segments"] for w in s.get("words", [])]
    items = data.get("words", []) if isinstance(data, dict) else data
    out = []
    for w in items:
        text = w.get("text", w.get("word", "")).strip()
        if w.get("type", "word") == "word" and text and "start" in w: out.append((text, float(w["start"]), float(w["end"])))
    return out


def plain(s): return "".join(c for c in s.lower() if c.isalnum() or unicodedata.category(c)[0] == "M")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("transcript"); ap.add_argument("out"); ap.add_argument("beats", nargs="+")
    ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--fps", type=float, default=25)
    ap.add_argument("--pause", type=float, default=0.35, help="list pauses at least this long")
    a = ap.parse_args()
    f = Path(a.transcript)
    if not f.is_file(): stop(f"No transcript at {f}.")
    W = words_of(json.loads(f.read_text(encoding="utf-8")))
    if not W: stop(f"{f.name} has no timed words in it.")
    keys = [plain(w[0]) for w in W]; found, pos = {}, 0
    for item in a.beats:
        m = re.fullmatch(r"(\w+)(:title)?=(.+?)(?:@(\d+))?(?::(-?[\d.]+))?", item)
        if not m: stop(f'Can\'t read "{item}". It looks like "paris=Paris" or "head:title=Three things".')
        name, title, phrase, nth, shift = m.groups(); want = [plain(x) for x in phrase.split() if plain(x)]
        hits = [i for i in range(len(keys) - len(want) + 1) if keys[i:i + len(want)] == want]
        if nth: hits = hits[int(nth) - 1:int(nth)]
        else: hits = [i for i in hits if i >= pos][:1]
        if not hits:
            where = "" if nth or not pos else f' after "{W[pos - 1][0]}" ({W[pos - 1][1]:.2f} s); use @N to pick one said earlier'
            stop(f'"{phrase}" (beat {name}) isn\'t said{where}.')
        i = hits[0]; pos = i + 1; said = W[i][1] - a.start
        frame = round((said + (float(shift) if shift else -0.4 if title else 0)) * a.fps)
        found[name] = {"t": round(frame / a.fps, 3), "f": frame, "said": round(said, 3), "until": round(W[i + len(want) - 1][2] - a.start, 3),
                       "words": " ".join(w[0] for w in W[i:i + len(want)])}
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); body = json.dumps(found, indent=1, ensure_ascii=False)
    (out / "beats.json").write_text(body + "\n", encoding="utf-8"); (out / "beats.js").write_text(f"window.BEATS = {body}\n", encoding="utf-8")
    for n, b in found.items(): print(f'{n:14} frame {b["f"]:5}  {b["t"]:7.2f} s   said {b["said"]:.2f}  "{b["words"]}"' + ("   already under way at frame 0" if b["f"] < 0 else ""))
    gaps = [(p[2] - a.start, q[1] - a.start) for p, q in zip(W, W[1:]) if q[1] - p[2] >= a.pause and q[1] > a.start]
    if gaps: print("pauses (hold): " + ", ".join(f"{x:.2f}-{y:.2f}" for x, y in gaps[:20]))
    print(f"last word ends {W[-1][2] - a.start:.2f} s; {out / 'beats.js'}")


if __name__ == "__main__": main()
