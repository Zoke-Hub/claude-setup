#!/usr/bin/env python3
"""Holds: transcripts printed as readable lines with their times, one line per sentence or pause.
Needs: transcripts from local_transcribe.py (a file, a folder of them, an edit folder, or the clip itself).
Gives: "[start-end] text" lines; one file or many, the whole or a range.

  read_transcript.py reel.mp4                          # the clip's own transcript
  read_transcript.py edit --from 12 --to 40            # every transcript of an edit, 12 s to 40 s
  read_transcript.py reel.mp4 --from 12 --to 15 --words   # Each[12.00-12.24] word[12.24-12.40] with its times
  read_transcript.py reel.mp4 --words --shift -12 --frames 25   # times from a cut at 12 s, in frames
  read_transcript.py edit --with "price|paid|cost"      # only the lines that hold one of these words
"""
import argparse
import re
import sys

from transcript_words import find_files, load, sentences, stamp, utf8


def show(t: dict, a: argparse.Namespace, several: bool) -> None:
    words = [w for w in t["words"] if w["end"] > a.start and w["start"] < a.to]
    if several or not words:
        print(f"## {t['name']}" + ("" if words else "  (no speech here)"))
    if a.text:
        print(" ".join(w["text"] for w in words))
    else:
        at = (lambda t: f"f{round((t + a.shift) * a.frames)}") if a.frames else (lambda t: stamp(t + a.shift, a.fps))
        for line in sentences(words, a.gap):
            text = " ".join(w["text"] for w in line)
            if a.holds and not a.holds.search(text):
                continue
            if a.words:
                print(" ".join(f"{w['text']}[{at(w['start'])}-{at(w['end'])}]" for w in line))
            else:
                print(f"[{at(line[0]['start'])}-{at(line[-1]['end'])}] {text}")


def main() -> None:
    utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--from", dest="start", type=float, default=0.0, help="seconds")
    ap.add_argument("--to", type=float, default=float("inf"), help="seconds")
    ap.add_argument("--gap", type=float, default=0.5, help="a pause this long starts a new line (default 0.5 s)")
    ap.add_argument("--words", action="store_true", help="the start and end of each word")
    ap.add_argument("--with", dest="holds", help="only lines holding this word or pattern (a|b for several)")
    ap.add_argument("--shift", type=float, default=0.0, help="seconds added to every time (negative: times from a cut)")
    ap.add_argument("--text", action="store_true", help="the words only, no times")
    ap.add_argument("--fps", type=float, help="print HH:MM:SS:FF at this frame rate instead of seconds")
    ap.add_argument("--frames", type=float, metavar="FPS", help="print frame numbers at this frame rate")
    a = ap.parse_args()
    try:
        a.holds = re.compile(rf"(?<!\w)(?:{a.holds})(?!\w)", re.I) if a.holds else None
    except re.error as exc:
        sys.exit(f"--with is not a pattern: {exc}")
    files = find_files(a.files)
    for f in files:
        show(load(f), a, len(files) > 1)


if __name__ == "__main__":
    main()
