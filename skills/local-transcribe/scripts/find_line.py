#!/usr/bin/env python3
"""Holds: where a line is said, every take of it, and where it really starts and ends in the sound.
Needs: transcripts from local_transcribe.py; ffmpeg and the clips themselves for the sound times.
Gives: per take: the words heard, the sound's start and end, and cut points with a little air, on whole frames.

  find_line.py reel.mp4 "the most important part" "you can actually run this"
  find_line.py edit "We started small ... and it grew"      # from the first words to the last ones
  find_line.py reel.mp4 --range 12.4-17.9 --csv cuts.csv    # a stretch you already know, as a cut list
"""
import argparse
import csv
import sys
from pathlib import Path

from speech_sound import edges
from transcript_words import find_files, fresh, load, matches, stamp, tokens, utf8

LONGEST = 120.0          # seconds a "first words ... last words" line may run


def hits(line: str, t: dict, least: float) -> list[tuple[float, int, int]]:
    """(score, first word, last word) of every place the line is said."""
    said = tokens([w["text"] for w in t["words"]])
    ends = [[k for k, _, _ in tokens(p.split())] for p in line.replace("…", "...").split("...")]
    ends = [e for e in ends if e]
    if not ends:
        return []
    found = [(s, said[a][1], said[b][2]) for s, a, b in matches(ends[0], said, least)]
    if len(ends) == 1:
        return found
    tails = [(s, said[a][1], said[b][2]) for s, a, b in matches(ends[-1], said, least)]
    out = []
    for s, a, b in found:
        after = [x for x in tails if x[1] > b and t["words"][x[2]]["end"] - t["words"][a]["start"] < LONGEST]
        if after:
            z = max(after, key=lambda x: (round(x[0], 1), -x[1]))
            out.append((min(s, z[0]), a, z[2]))
    return out


def in_range(text: str, t: dict) -> tuple[float, int, int]:
    try:
        a, b = (float(x) for x in text.split("-"))
    except ValueError:
        sys.exit(f"--range takes two times in seconds, like 12.4-17.9, not {text}")
    inside = [i for i, w in enumerate(t["words"]) if a <= (w["start"] + w["end"]) / 2 <= b]
    if not inside:
        sys.exit(f"{t['name']}: nothing is said between {a} and {b}")
    return 1.0, inside[0], inside[-1]


def measure(t: dict, first: int, last: int, a: argparse.Namespace) -> dict:
    words = t["words"]
    row = {"clip": t["name"], "heard": " ".join(w["text"] for w in words[first:last + 1]),
           "word_start": words[first]["start"], "word_end": words[last]["end"]}
    clip = a.media or (Path(t["source"]) if t["source"] else None)
    if a.no_sound or not clip or not clip.is_file():
        row["note"] = "" if a.no_sound else "clip not found, so these are the transcript's times: give it with --media"
        return row
    try:
        e = edges(clip, words, first, last, a.audio_track)
    except RuntimeError as exc:
        row["note"] = f"sound not read ({exc}), so these are the transcript's times"
        return row
    fin, fout = int(e["cut_in"] * a.fps + 1e-6), -int(-e["cut_out"] * a.fps + 1e-6)
    if e["after"] < 1 / a.fps:
        fout = int(e["end"] * a.fps)
    if e["before"] < 1 / a.fps:
        fin = -int(-e["start"] * a.fps)
    row |= {"sound_start": round(e["start"], 2), "sound_end": round(e["end"], 2), "in_frame": fin, "out_frame": fout,
            "in": stamp(fin / a.fps, a.fps), "out": stamp(fout / a.fps, a.fps),
            "pause_before": round(e["before"], 2), "pause_after": round(e["after"], 2)}
    tight = [f"no pause {side}" for side, k in (("before it", "before"), ("after it", "after")) if e[k] < 0.05]
    row["note"] = ", ".join(tight) + ": check this cut by ear" if tight else ""
    return row


def main() -> None:
    utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="clips, transcripts or an edit folder, then the lines to find")
    ap.add_argument("--range", action="append", default=[], help="a stretch in seconds, 12.4-17.9 (one clip; repeatable)")
    ap.add_argument("--fps", type=float, default=25, help="frame rate for the cut points (default 25)")
    ap.add_argument("--media", type=Path, help="the clip, when it is no longer where the transcript says")
    ap.add_argument("--audio-track", type=int, default=0)
    ap.add_argument("--no-sound", action="store_true", help="transcript times only")
    ap.add_argument("--best", action="store_true", help="only the closest take of each line")
    ap.add_argument("--csv", type=Path, help="also write the cuts here (never overwrites)")
    a = ap.parse_args()
    paths = [x for x in a.files if Path(x).expanduser().exists()]
    lines = [x for x in a.files if x not in paths]
    if not paths:
        sys.exit("name a clip, a transcript or an edit folder first, then the lines in quotes")
    if not lines and not a.range:
        sys.exit("give the lines to find in quotes, or --range START-END")
    ts = [load(f) for f in find_files(paths)]
    rows, missing = [], 0
    jobs = [(line, None) for line in lines] + [(None, r) for r in a.range]
    for line, rng in jobs:
        if rng:
            found = [(t, *in_range(rng, t)) for t in ts]
        else:
            found = [(t, *h) for t in ts for h in hits(line, t, 0.6)]
            top = max((f[1] for f in found), default=0)
            found = [f for f in found if f[1] >= max(0.6, top - 0.2)]
            if a.best and found:
                found = [max(found, key=lambda f: f[1])]
        print(f'"{line}"' if line else f"{rng} s", "" if found else " NOT FOUND", sep="")
        if not found:
            missing += 1
            near = [(t, *h) for t in ts for h in hits(line, t, 0.35)]
            if near:
                t, s, i, j = max(near, key=lambda f: f[1])
                w = t["words"]
                print(f"  closest: {t['name']} {w[i]['start']:.2f}-{w[j]['end']:.2f} {' '.join(x['text'] for x in w[i:j + 1])}")
        for t, score, i, j in found:
            row = {"line": line or rng, **measure(t, i, j, a), "match": round(100 * score)}
            rows.append(row)
            print(f"  {t['name']}" + (f"  {row['match']}% match" if score < 0.995 else "") + f"  heard: {row['heard']}")
            if "in" in row:
                print(f"    sound {row['sound_start']:.2f}-{row['sound_end']:.2f} s | cut {row['in']} to {row['out']} "
                      f"(frames {row['in_frame']}-{row['out_frame']}) | pause {row['pause_before']:.2f} before, "
                      f"{row['pause_after']:.2f} after")
            else:
                print(f"    words {row['word_start']:.2f}-{row['word_end']:.2f} s")
            if row.get("note"):
                print(f"    {row['note']}")
    if a.csv and rows:
        out = fresh(a.csv.expanduser().resolve())
        cols = ["line", "clip", "match", "in", "out", "in_frame", "out_frame", "sound_start", "sound_end", "word_start",
                "word_end", "pause_before", "pause_after", "note", "heard"]
        with out.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, cols, restval="")
            w.writeheader()
            w.writerows(rows)
        print(f"saved: {out}")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
