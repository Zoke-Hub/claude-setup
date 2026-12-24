#!/usr/bin/env python3
"""Holds: reading transcripts and matching spoken words to written ones, for the other scripts here (not run by itself).
Needs: Python 3.10+, transcripts made by local_transcribe.py.
Gives: find_files, load, sentences, stamp, tokens, matches, fresh.
"""
import difflib
import json
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

UNITS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
SCALES = {"hundred": 100, "thousand": 1000, "million": 10 ** 6, "billion": 10 ** 9, "trillion": 10 ** 12}
SIGNS = {"%": "percent", "$": "dollars", "€": "euros", "£": "pounds", "₹": "rupees", "&": "and"}


def utf8() -> None:
    """Printing must not fail on a Windows console that isn't UTF-8."""
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")


def find_files(items: list[str]) -> list[Path]:
    """Each item is a transcript, a folder of transcripts, an edit folder, or a clip already transcribed."""
    out: list[Path] = []
    for item in items:
        p = Path(item).expanduser().resolve()
        if p.is_dir():
            here = next((d for d in (p / "transcripts", p / "edit" / "transcripts", p) if d.is_dir() and any(d.glob("*.json"))), None)
            if not here:
                sys.exit(f"no transcripts in {p}: run local_transcribe.py on the clips first")
            out += sorted(f for f in here.glob("*.json") if not ((m := re.fullmatch(r"(.+)\.[\d.]+-[\d.]+", f.stem)) and (here / f"{m[1]}.json").exists()))
        elif p.suffix.lower() == ".json" and p.is_file():
            out.append(p)
        elif p.is_file():
            t = p.parent / "edit" / "transcripts" / f"{p.stem}.json"
            if not t.is_file():
                sys.exit(f"{p.name} has no transcript yet ({t}): run local_transcribe.py on it first")
            out.append(t)
        else:
            sys.exit(f"not found: {p}")
    return list(dict.fromkeys(out))


def load(path: Path) -> dict:
    """{"name", "path", "source", "words": [{"text", "start", "end"}]}, spoken words only."""
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        words = [{"text": w["text"], "start": w["start"], "end": w["end"]} for w in d["words"]
                 if w.get("type", "word") == "word" and w["text"].strip()]
    except (ValueError, KeyError, TypeError):
        sys.exit(f"{path} is not a transcript from local_transcribe.py")
    return {"name": path.stem, "path": path, "source": d.get("source"), "words": words}


def ends_sentence(text: str) -> bool:
    return text.rstrip("\"')]”’").endswith((".", "?", "!", "…", "।"))


def sentences(words: list[dict], gap: float) -> list[list[dict]]:
    """Words grouped into lines: a new one after a sentence ends or after a pause of `gap` seconds."""
    lines: list[list[dict]] = []
    for w in words:
        if not lines or ends_sentence(lines[-1][-1]["text"]) or w["start"] - lines[-1][-1]["end"] >= gap:
            lines.append([])
        lines[-1].append(w)
    return lines


def stamp(t: float, fps: float | None = None) -> str:
    """Seconds, or HH:MM:SS:FF when a frame rate is given."""
    if not fps:
        return f"{t:.2f}"
    base, f = round(fps), round(t * fps)
    return f"{f // base // 3600:02d}:{f // base // 60 % 60:02d}:{f // base % 60:02d}:{f % base:02d}"


def fresh(path: Path) -> Path:
    """The path itself, or the next free name_2, name_3: a result is never overwritten."""
    n, p = 2, path
    while p.exists():
        p = path.with_name(f"{path.stem}_{n}{path.suffix}")
        n += 1
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _plain(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    return "".join(c for c in text if c.isalnum() or c == "." or unicodedata.category(c)[0] == "M").strip(".")


def _value(run: list[str]) -> str:
    """'five point six' -> 5.6, 'eight thousand' -> 8000, 'twenty twenty six' -> 2026."""
    if "point" in run:
        i = run.index("point")
        return f"{_value(run[:i])}.{''.join(_value([x]) for x in run[i + 1:])}"
    total, part, last = 0.0, 0.0, 0.0
    for w in run:
        if w == "and":
            continue
        if w in SCALES:
            if w == "hundred" and not (part >= 100):
                part = (part or 1) * 100
            else:
                total, part = total + (part or 1) * SCALES[w], 0.0
            last = 0.0
            continue
        v = float(UNITS.get(w, TENS.get(w, w)) if not w.replace(".", "", 1).isdigit() else w)
        if part and last >= 10 and v >= 10:            # a year read in two halves
            part *= 100
        part, last = part + v, v
    n = total + part
    return str(int(n)) if n == int(n) else str(round(n, 6))


def tokens(texts: list[str]) -> list[tuple[str, int, int]]:
    """(key, first word, last word) for matching: no case or punctuation, and one spelling per number."""
    parts: list[tuple[str, int, bool]] = []            # word, its index, punctuation after it
    for i, raw in enumerate(texts):
        text, after = raw.strip(), []
        if text[:1] in SIGNS and any(c.isdigit() for c in text):
            after, text = [SIGNS[text[0]]], text[1:]
        for sign, name in SIGNS.items():
            if sign in text:
                text = text.replace(sign, f" {name} ")
        bits = [b for b in re.split(r"[\s\-–—/]+", re.sub(r"(?<=\d),(?=\d)", "", text)) if _plain(b)]
        for b in bits:
            parts.append((_plain(b), i, b[-1] in ",.;:?!…"))
        parts += [(a, i, False) for a in after]
    out, k = [], 0
    number = lambda w: w in UNITS or w in TENS or w.replace(".", "", 1).isdigit()
    while k < len(parts):
        if not number(parts[k][0]) and parts[k][0] not in SCALES:
            out.append((parts[k][0], parts[k][1], parts[k][1]))
            k += 1
            continue
        j = k + 1
        while j < len(parts) and not parts[j - 1][2]:
            prev, w = parts[j - 1][0], parts[j][0]
            more = j + 1 < len(parts) and number(parts[j + 1][0]) and not parts[j][2]
            pointed = any(p[0] == "point" for p in parts[k:j])
            if w == "point" and more and not pointed:
                pass
            elif pointed:
                if UNITS.get(w, 10) > 9:
                    break
            elif w in SCALES:
                pass
            elif w == "and" and prev in SCALES and more:
                pass
            elif not number(w) or w.isdigit() and prev not in SCALES and prev != "and":
                break
            elif prev in SCALES or prev == "and" or prev in TENS and (UNITS.get(w, 99) < 10 or w in TENS):
                pass
            elif prev in UNITS and UNITS[prev] >= 10 and (w in TENS or UNITS.get(w, 0) >= 10):
                pass
            else:
                break
            j += 1
        run = [p[0] for p in parts[k:j]]
        first = parts[k][1]
        if run[0] in SCALES and out and out[-1][0] == "a":                # "a hundred" is 100
            first = out.pop()[1]
        out.append((run[0] if run == [run[0]] and run[0][0].isdigit() else _value(run), first, parts[j - 1][1]))
        k = j
    return out


@lru_cache(maxsize=None)
def alike(a: str, b: str) -> float:
    """1 for the same word, less for a misheard one, 0 for a different one."""
    if a == b:
        return 1.0
    if a[0].isdigit() or b[0].isdigit() or min(len(a), len(b)) < 3:
        return 0.0
    r = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    return r if r >= 0.6 else 0.0


def matches(want: list[str], said: list[tuple[str, int, int]], least: float) -> list[tuple[float, int, int]]:
    """Every place `want` is said, as (score, first token, last token), best first and never overlapping. Words said in
    between or left out cost a little, so a changed or misheard line is still found."""
    m = len(want)
    if not m or not said:
        return []
    row = [(-0.6 * i, 0) for i in range(m + 1)]        # best score up to want[i], and where that match began
    ends = []
    for j, (key, _, _) in enumerate(said):
        new = [(0.0, j + 1)]
        for i in range(1, m + 1):
            s = alike(want[i - 1], key)
            hit = (row[i - 1][0] + (s if s else -0.7), row[i - 1][1])
            new.append(max(hit, (row[i][0] - 0.4, row[i][1]), (new[i - 1][0] - 0.6, new[i - 1][1]), key=lambda x: x[0]))
        row = new
        if row[m][0] / m >= least and row[m][1] <= j:
            ends.append((row[m][0] / m, row[m][1], j))
    out: list[tuple[float, int, int]] = []
    for e in sorted(ends, key=lambda x: (-x[0], x[2])):
        if all(e[2] < o[1] or e[1] > o[2] for o in out):
            out.append(e)
    return out
