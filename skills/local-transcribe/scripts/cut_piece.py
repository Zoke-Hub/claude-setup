#!/usr/bin/env python3
"""Holds: cutting a voiceover piece out of a longer recording, with its word times counted from the piece's start.
Needs: ffmpeg, the recording, and its transcript from local_transcribe.py (the piece is not transcribed again).
Gives: <out>.wav, and <out>_words.json {"source", "from", "to", "words": [{"text", "start", "end"}]}; prints the words.

  cut_piece.py pace.wav 172.58 176.60 Segments/A10/A10_vo
  cut_piece.py pace.wav "They paid twice ... for the same thing" Segments/A11/A11_vo    # on the line's real edges

Give the edit's own cut times when the piece sits in an edit; give a line when it doesn't. Words a cut goes through are named.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from find_line import hits
from speech_sound import edges
from transcript_words import find_files, fresh, load, utf8


def main() -> None:
    utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recording", type=Path)
    ap.add_argument("where", nargs="+", help='start and end in seconds, or the line: "first words ... last words"')
    ap.add_argument("out", help="path and name without an ending")
    ap.add_argument("--transcript", help="when it isn't in the recording's own edit/transcripts folder")
    ap.add_argument("--audio-track", type=int, default=0)
    a = ap.parse_args()
    if not a.recording.is_file():
        sys.exit(f"not found: {a.recording}")
    t = load(find_files([a.transcript or str(a.recording)])[0])
    words = t["words"]
    if len(a.where) == 1:
        found = hits(a.where[0], t, 0.6)
        if not found:
            sys.exit(f'"{a.where[0]}" is not said in {t["name"]}')
        if len(found) > 1 and found[1][0] > found[0][0] - 0.05:
            sys.exit("said more than once, give the times: " + ", ".join(f"{words[i]['start']:.2f}-{words[j]['end']:.2f}" for _, i, j in found))
        e = edges(a.recording, words, found[0][1], found[0][2], a.audio_track)
        start, end = e["cut_in"], e["cut_out"]
    else:
        try:
            start, end = (float(x) for x in a.where)
        except ValueError:
            sys.exit("give a start and an end in seconds, or one line in quotes")
    if end <= start:
        sys.exit("the end is not after the start")
    inside = [w for w in words if start <= (w["start"] + w["end"]) / 2 < end]
    if not inside:
        sys.exit(f"nothing is said between {start:.2f} and {end:.2f}")
    wav = fresh(Path(f"{a.out}.wav").expanduser().resolve())
    r = subprocess.run(["ffmpeg", "-v", "error", "-n", "-ss", f"{start:.3f}", "-i", str(a.recording), "-t", f"{end - start:.3f}",
                        "-map", f"0:a:{a.audio_track}", "-af", "aresample=async=1:min_hard_comp=0.005:first_pts=0", "-c:a", "pcm_s16le", str(wav)], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode:
        sys.exit(f"ffmpeg could not cut it: {(r.stderr.strip().splitlines() or ['no reason given'])[-1]}")
    piece = [{"text": w["text"], "start": round(max(0.0, w["start"] - start), 3), "end": round(min(end, w["end"]) - start, 3)} for w in inside]
    out = fresh(wav.with_name(f"{wav.stem}_words.json"))
    out.write_text(json.dumps({"source": str(a.recording.resolve()), "from": round(start, 3), "to": round(end, 3), "words": piece},
                              indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"saved: {wav}  ({end - start:.2f} s, from {start:.2f} to {end:.2f})\nsaved: {out}")
    print(" ".join(f"{w['text']}[{w['start']:.2f}-{w['end']:.2f}]" for w in piece))
    for w in (inside[0], inside[-1]):
        if w["start"] < start - 0.08 or w["end"] > end + 0.08:
            print(f"the cut goes through \"{w['text']}\" ({w['start']:.2f}-{w['end']:.2f}): check it by ear")


if __name__ == "__main__":
    main()
