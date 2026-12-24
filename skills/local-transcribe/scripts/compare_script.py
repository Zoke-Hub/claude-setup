#!/usr/bin/env python3
"""Holds: a written script checked against what was really said.
Needs: a script (.txt, .md, .docx, or another transcript .json) and transcripts from local_transcribe.py.
Gives: each script line as said, changed (with the words that differ), or missing, with its time and every take; and what
was said that isn't in the script.

  compare_script.py script.docx edit                 # prints what differs, and the counts
  compare_script.py script.txt reel.mp4 --out check.csv   # also every line as a table (.csv, or .md to read)

Numbers match however they are written ("8,000" and "eight thousand"). Names the transcriber misheard show up as changed.
"""
import argparse
import csv
import difflib
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from transcript_words import ends_sentence, find_files, fresh, load, matches, sentences, stamp, tokens, utf8

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def script_lines(path: Path) -> list[str]:
    """The script's sentences, without headings, comments and markdown signs."""
    if not path.is_file():
        sys.exit(f"script not found: {path}")
    if path.suffix.lower() == ".json":                                  # another transcript: a new cut against the old one
        return [" ".join(w["text"] for w in s) for s in sentences(load(path)["words"], 0.5)]
    if path.suffix.lower() == ".docx":
        try:
            root = ElementTree.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
        except (zipfile.BadZipFile, KeyError, ElementTree.ParseError):
            sys.exit(f"{path.name} can't be read as a Word file")
        text = "\n".join("".join(x.text or "" for x in p.iter(W + "t")) for p in root.iter(W + "p"))
    elif path.suffix.lower() in (".txt", ".md"):
        text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8-sig"), flags=re.S)
        if path.suffix.lower() == ".md":
            text = re.sub(r"^#.*$", "", text, flags=re.M)
            text = re.sub(r"^\s*(?:[-*>]|\d+\.)\s+|[*_`]", "", text, flags=re.M)
    else:
        sys.exit("the script must be .txt, .md, .docx or a transcript .json")
    out = []
    for para in text.splitlines():
        out += [s for s in re.split(r"(?<=[.?!…।])[\"')\]”’]*\s+", para.strip()) if tokens(s.split())]
    return out


def differences(line: str, words: list[dict]) -> str:
    """'said "teams" for "groups"; left out "very"; added "really"'."""
    a, b = line.split(), [w["text"] for w in words]
    ta, tb = tokens(a), tokens(b)
    out = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, [x[0] for x in ta], [x[0] for x in tb], autojunk=False).get_opcodes():
        old = " ".join(a[ta[i][1]:ta[j - 1][2] + 1]) if j > i else ""
        new = " ".join(b[tb[k][1]:tb[m - 1][2] + 1]) if m > k else ""
        if op == "replace":
            out.append(f'said "{new}" for "{old}"')
        elif op == "delete":
            out.append(f'left out "{old}"')
        elif op == "insert":
            out.append(f'added "{new}"')
    return "; ".join(out)


def main() -> None:
    utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", type=Path)
    ap.add_argument("files", nargs="+", help="clips, transcripts or an edit folder")
    ap.add_argument("--least", type=float, default=0.55, help="how much of a line must match to count (default 0.55)")
    ap.add_argument("--fps", type=float, help="print HH:MM:SS:FF at this frame rate instead of seconds")
    ap.add_argument("--out", type=Path, help="also write every line to this .csv or .md (never overwrites)")
    a = ap.parse_args()
    lines = script_lines(a.script.expanduser().resolve())
    if not lines:
        sys.exit("no lines in the script")
    ts = [load(f) for f in find_files(a.files)]
    said = [tokens([w["text"] for w in t["words"]]) for t in ts]
    used = [set() for _ in ts]
    table, chosen, places, at = [], [], [], (0, -1)
    starts = [{x[1] for x in keys} for keys in said]                                    # where the line before was said
    for n, line in enumerate(lines, 1):
        want = [k for k, _, _ in tokens(line.split())]
        found = []
        for k, keys in enumerate(said):
            for s, i, j in matches(want, keys, a.least):
                found.append((s, k, keys[i][1], keys[j][2]))
        if len(want) < 4 and len(found) > 1:                            # "Right." is said everywhere: the next one along
            best = max(f[0] for f in found)
            found = sorted((f for f in found if f[0] > best - 0.01 and f[1] == at[0] and f[2] >= at[1]), key=lambda f: f[2])[:1]
        top = max((f[0] for f in found), default=0)
        found = [f for f in found if f[0] >= top - 0.25]
        chosen.append(None)
        row = {"line": n, "script": line, "result": "missing", "clip": "", "start": "", "end": "", "takes": "", "difference": ""}
        if found:
            def order(f: tuple) -> tuple:                               # the closest wording, then the next one along
                ahead = f[1] == at[0] and f[2] > at[1]
                return round(f[0], 2), ahead, -abs(f[2] - at[1]) if ahead else 0
            s, k, i, j = max(found, key=order)
            before = at[1] + 1 if at[0] == k else -1                    # one or two words put in front ("But a hard wall")
            if want and i in starts[k] and 1 <= i - before <= 2 and before >= 0:
                i = before
            else:
                back = next((b for b in (1, 2) if i - b >= 0 and ends_sentence(ts[k]["words"][i - b - 1]["text"])), 0) if i > 1 else 0
                if back and not any(ends_sentence(w["text"]) for w in ts[k]["words"][i - back:i]):
                    i -= back
            ws, at = ts[k]["words"][i:j + 1], (k, j)
            chosen[-1] = (k, i, j)
            diff = differences(line, ws)
            row |= {"result": "changed" if diff else "said", "clip": ts[k]["name"], "start": stamp(ws[0]["start"], a.fps),
                    "end": stamp(ws[-1]["end"], a.fps), "difference": diff}
        table.append(row)
        places.append(sorted(f[1:] for f in found))
    for n, row in enumerate(table):                                     # a take is not where another line was said
        others = [c for k, c in enumerate(chosen) if c and k != n]
        takes = [p for p in places[n] if p == chosen[n] or not any(p[0] == c[0] and p[1] <= c[2] and p[2] >= c[1] for c in others)]
        for k, i, j in takes:
            used[k].update(range(i, j + 1))
        if len(takes) > 1:
            row["takes"] = ", ".join(f"{ts[k]['name']} {stamp(ts[k]['words'][i]['start'], a.fps)}" for k, i, _ in takes)
    count = {r: sum(x["result"] == r for x in table) for r in ("said", "changed", "missing")}
    print(f"{len(lines)} script lines: {count['said']} said as written, {count['changed']} changed, {count['missing']} missing")
    for r in table:
        if r["result"] != "said" or r["takes"]:
            print(f"{r['line']}. {r['result'].upper()} " + (f"{r['clip']} {r['start']}-{r['end']} " if r["clip"] else "") + f'"{r["script"]}"')
            if r["difference"]:
                print(f"    {r['difference']}")
            if r["takes"]:
                print(f"    takes: {r['takes']}")
    extra = []
    for t, taken in zip(ts, used):
        run: list[int] = []
        for i in range(len(t["words"]) + 1):
            if i < len(t["words"]) and i not in taken:
                run.append(i)
                continue
            if len(run) >= 3:
                for s in (s for s in sentences([t["words"][x] for x in run], 1.0) if len(s) >= 3):
                    extra.append((t["name"], s))
            run = []
    if extra:
        print(f"not in the script ({len(extra)}):")
        for name, s in extra:
            print(f"  {name} {stamp(s[0]['start'], a.fps)}-{stamp(s[-1]['end'], a.fps)} {' '.join(w['text'] for w in s)}")
    if a.out:
        out = fresh(a.out.expanduser().resolve())
        if out.suffix.lower() == ".md":
            cell = lambda x: str(x).replace("|", "\\|")
            md = [f"# {a.script.stem}: {count['said']} said as written, {count['changed']} changed, {count['missing']} missing", "",
                  "| Line | Script | Result | Where | What differs | Takes |", "|---|---|---|---|---|---|"]
            md += [f"| {r['line']} | {cell(r['script'])} | {r['result']} | {r['clip']} {r['start']}{'-' if r['clip'] else ''}{r['end']} | "
                   f"{cell(r['difference'])} | {r['takes']} |" for r in table]
            md += ["", "## Said, but not in the script", ""]
            md += [f"- {n} {stamp(s[0]['start'], a.fps)}-{stamp(s[-1]['end'], a.fps)}: {' '.join(w['text'] for w in s)}" for n, s in extra] or ["Nothing."]
            out.write_text("\n".join(md) + "\n", encoding="utf-8")
            print(f"saved: {out}")
            return
        with out.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, list(table[0]))
            w.writeheader()
            w.writerows(table)
            for name, s in extra:
                w.writerow({"result": "not in script", "clip": name, "start": stamp(s[0]["start"], a.fps),
                            "end": stamp(s[-1]["end"], a.fps), "difference": " ".join(x["text"] for x in s)})
        print(f"saved: {out}")


if __name__ == "__main__":
    main()
