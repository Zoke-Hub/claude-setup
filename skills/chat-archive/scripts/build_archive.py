#!/usr/bin/env python3
"""Readable archive of a long Claude Code session, kept inside the project so it can be revisited any time.

    python3 ~/.claude/skills/chat-archive/scripts/build_archive.py [session-id] [--project DIR] [--out FOLDER]
        # (re)builds <project>/chat-archive/<title>.html; the project is the folder the session runs in (default: cwd);
        # --out writes the archive to FOLDER instead (e.g. for a session that wasn't opened in a project folder)

Whenever it runs, at any point in a chat, it archives the WHOLE session from the first message: it reads the full saved
transcript (~/.claude/projects/<folder>/<session>.jsonl), which keeps everything, compactions included.

The desktop app only loads the end of a very long session, and Claude Code deletes old transcripts after ~30 days,
so this writes everything that was said into one self-contained HTML page, laid out as exchanges:
  - each exchange opens with the person's message (typed, sent while Claude was working, or a note sent from a review
    board), shown as a tinted card, with pasted text folded when it is long
  - then Claude's final reply of that exchange, in full
  - between them, one folded "Claude's working" block: Claude's in-between updates, the steps behind the reply
    (commands, files read and written) and any automatic messages (background tasks finishing, other chats reporting,
    slash commands), which are never shown as the person's
  - files Claude sent stay visible as links above the reply, and every Artifact link is kept
  - the context summaries written when the conversation was compacted, folded
  - day links at the top, then a sticky bar: a day picker that follows the scroll, a search over the person's messages,
    Expand all / Collapse all and a Dark / Light switch (dark by default, the choice kept in localStorage), plus a
    back-to-top button
Pictures that were looked at are linked by path, not embedded, so the page stays small.
It also keeps a gzip copy of the raw transcript next to the page (raw/), which never expires.
"""
import base64, gzip, hashlib, hmac, html, json, os, re, shutil, sys
from datetime import datetime, timezone
from pathlib import Path

_p = sys.argv.index("--project") + 1 if "--project" in sys.argv else 0
_o = sys.argv.index("--out") + 1 if "--out" in sys.argv else 0
ROOT = Path(sys.argv[_p]).expanduser().resolve() if _p else Path.cwd().resolve()   # the folder the session runs in
HERE = Path(sys.argv[_o]).expanduser().resolve() if _o else ROOT / "chat-archive"  # where the archive is written
HERE.mkdir(parents=True, exist_ok=True)
# Claude Code keeps this project's transcripts in ~/.claude/projects/<project path with every non-alphanumeric -> "-">
PROJ = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
# session: pass its id as the first argument, or the most recently updated transcript is used
_args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("-") and i not in (_p, _o)]
if not _args and not list(PROJ.glob("*.jsonl")):
    sys.exit(f"No Claude Code sessions found for {ROOT} (looked in {PROJ}). Run this from the folder the session was opened in, or pass --project.")
SESSION = _args[0] if _args else max(PROJ.glob("*.jsonl"), key=lambda q: q.stat().st_mtime).stem
SRC = PROJ / f"{SESSION}.jsonl"

def title():
    try: return json.loads((PROJ / SESSION / "custom-title.json").read_text())["customTitle"]
    except Exception: return "Claude session"

def local_time(ts):
    try: return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%a %d %b %Y, %H:%M")
    except Exception: return ts or ""

def strip_reminders(t):
    t = re.sub(r"<system-reminder>.*?</system-reminder>", "", t, flags=re.S)
    return t.strip()

def link(path, label=None):
    """file link relative to this page when the file is under the project; plain text otherwise"""
    p = Path(path)
    label = label or p.name
    try:
        rel = os.path.relpath(p, HERE)
        if str(p).startswith(str(ROOT)):
            exists = p.exists()
            return f'<a href="{html.escape(rel)}">{html.escape(label)}</a>' + ("" if exists else ' <span class="gone">(moved or deleted)</span>')
    except Exception:
        pass
    return f'<code title="{html.escape(str(p))}">{html.escape(label)}</code> <span class="gone">(temporary file)</span>'

URL = re.compile(r"(https://claude\.ai/(?:code/)?artifact/[A-Za-z0-9-]+)")
def fmt(text):
    """light markdown: code, bold, links, paragraphs and lists"""
    t = html.escape(text)
    pres = []                       # code blocks are kept aside so nothing below touches them
    def keep(m):
        pres.append(m.group(2).rstrip("\n")); return f"\n\nPREBLOCK{len(pres) - 1}END\n\n"
    t = re.sub(r"```(\w*)\n(.*?)```", keep, t, flags=re.S)
    t = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*\n]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r'(?<!href=")(?<!">)(https?://[^\s<)]+)', r'<a href="\1">\1</a>', t)
    t = re.sub(r"^#{1,4} (.+)$", r"\n\n<h4>\1</h4>\n\n", t, flags=re.M)
    def table(m):   # a markdown table: header row, |---| row, body rows
        rows = [r.strip().strip("|").split("|") for r in m.group(0).strip("\n").split("\n")]
        if len(rows) < 2 or not all(re.fullmatch(r"\s*:?-{2,}:?\s*", c) for c in rows[1]): return m.group(0)
        cell = lambda tag, r: "<tr>" + "".join(f"<{tag}>{c.strip()}</{tag}>" for c in r) + "</tr>"
        return ("\n\n<table><thead>" + cell("th", rows[0]) + "</thead><tbody>"
                + "".join(cell("td", r) for r in rows[2:]) + "</tbody></table>\n\n")
    t = re.sub(r"(?:^[ \t]*\|.*\|[ \t]*(?:\n|$)){2,}", table, t, flags=re.M)
    t = re.sub(r"^[ \t]*[-*] (.+)$", r"<li>\1</li>", t, flags=re.M)
    # one list, even with blank lines between its items, set apart as its own block (never inside a paragraph)
    t = re.sub(r"<li>.*?</li>(?:\n*<li>.*?</li>)*", lambda m: "\n\n<ul>" + m.group(0).replace("\n", "") + "</ul>\n\n", t)
    blocks = [p.strip("\n") for p in re.split(r"\n{2,}", t) if p.strip()]
    t = "".join(p if p.startswith(("<ul>", "<h4>", "<table>", "PREBLOCK")) else f"<p>{p}</p>" for p in blocks).replace("\n", "<br>")
    for i, p in enumerate(pres): t = t.replace(f"PREBLOCK{i}END", f"<pre>{p}</pre>", 1)
    return t

CHEV = '<svg class="chev" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><path d="M6 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PASTE = re.compile(r'<pasted_content id="[^"]*">\n?(.*?)\n?</pasted_content(?: id="[^"]*")?>', re.S)

def fmt_person(text):
    """the person's words: pasted text kept as a quote, folded when it runs long"""
    blocks = []
    def keep(m):
        blocks.append(m.group(1)); return f"\n\nPASTEDBLOCK{len(blocks) - 1}END\n\n"
    t = fmt(PASTE.sub(keep, text))
    for i, b in enumerate(blocks):
        n = b.strip().count("\n") + 1
        if n <= 12: rep = f'<blockquote class="paste">{fmt(b.strip())}</blockquote>'
        else: rep = f'<details class="paste"><summary>{CHEV}Pasted text · {n} lines</summary><blockquote>{fmt(b.strip())}</blockquote></details>'
        t = t.replace(f"<p>PASTEDBLOCK{i}END</p>", rep).replace(f"PASTEDBLOCK{i}END", rep)
    return t

FOLIO_NOTE = "[folio: "   # the Folio mod's note in the person's slot ("[folio: folded history] …")
FOLIO_END = "[folio: end of folded history]"

def split_folio(txt):
    """Folio's note and the person's own words after it: a one-line note ends at its line; a long one (its first line
    the bare heading) runs to its end mark, or to the end of the text when it has none"""
    first, _, after = txt.partition("\n")
    if first.strip() not in ("[folio: folded history]", "[folio: folded history]:"):
        return first, after.strip()
    if FOLIO_END in txt:
        note, _, rest = txt.partition(FOLIO_END)
        return note + FOLIO_END, rest.strip()
    return txt, ""

def auto_label(tag, text):
    if tag == "task-notification":
        s = re.search(r"<summary>(.*?)</summary>", text, re.S)
        if s: return s.group(1).strip()
        st = re.search(r"<status>(.*?)</status>", text)
        return "Background task " + (st.group(1).strip() if st else "update")
    if tag == "side-sessions-event": return "Sessions started from this chat reported back"
    if tag == "cross-session-message":
        n = re.search(r'name="([^"]*)"', text)
        return f'Message from the chat "{n.group(1)}"' if n else "Message from another chat"
    if tag == "ci-monitor-event": return "Pull request update"
    return tag.replace("-", " ").replace("_", " ").capitalize()

def auto_item(label, raw=None):
    body = f'<div class="auto-line">Automatic message · <span class="al">{html.escape(label)}</span></div>'
    if raw:
        body += f'<details class="raw"><summary>{CHEV}Show it</summary><pre>{html.escape(raw[:4000])}{" …" if len(raw) > 4000 else ""}</pre></details>'
    return body

def classify(txt):
    """what a message in the person's slot really is: ('you' | 'board' | 'auto', html)"""
    cm = re.search(r"<command-name>(.*?)</command-name>.*?<command-args>(.*?)</command-args>", txt, re.S)
    if cm: return "auto", auto_item("Command: " + f"{cm.group(1)} {cm.group(2)}".strip())
    if txt.startswith("[Artifact comment sent to Claude]"):
        q = re.search(r"=== BEGIN ARTIFACT COMMENT (\S+) ===\n(.*?)\n=== END ARTIFACT COMMENT \1 ===", txt, re.S)
        if q: return "board", fmt("\n".join(l[2:] if l.startswith("> ") else l.lstrip(">") for l in q.group(2).split("\n")))
        return "board", fmt(txt)
    m = re.match(r"<([a-z][a-z0-9_-]*)[\s>]", txt)
    if m and m.group(1) != "pasted_content":
        return "auto", auto_item(auto_label(m.group(1), txt), txt)
    return "you", fmt_person(txt)

def tool_line(b):
    n, i = b.get("name", ""), b.get("input", {}) or {}
    if n == "Bash": return "Ran: " + html.escape(i.get("description") or i.get("command", "")[:120])
    if n == "Read": return "Read " + link(i.get("file_path", ""))
    if n in ("Write", "Edit"): return ("Wrote " if n == "Write" else "Edited ") + link(i.get("file_path", ""))
    if n == "Agent": return "Sub-agent: " + html.escape(i.get("description", ""))
    if n in ("WebSearch", "WebFetch"): return n + ": " + html.escape(str(i.get("query") or i.get("url") or "")[:140])
    if n == "ArtifactData": return f"Board database: {html.escape(i.get('action',''))} {html.escape(i.get('collection','') or '')}"
    if n == "Artifact": return "Artifact: " + html.escape(i.get("action", "publish")) + " " + html.escape(Path(i.get("file_path", "") or "").name)
    if n == "Skill": return "Used skill: " + html.escape(i.get("skill", ""))
    if n.startswith("mcp__"): return "Tool: " + html.escape(n.split("__")[-1])
    return html.escape(n)

def esc(s): return html.escape(s or "")

def build():
    """the transcript as items in order: (kind, ts, html); kind is you, board, auto, claude, file, summary or log"""
    items, log = [], []
    seen_mid = set()
    def flush_log():
        if log:
            items.append(("log", None, "".join(f"<li>{x}</li>" for x in log)))
            log.clear()
    def add(kind, ts, body):
        """every item but the work log goes through here: the steps gathered so far are written first, in their place"""
        flush_log()
        items.append((kind, ts, body))
    def person(ts, txt, note="", is_queued=False):
        kind, body = classify(txt)
        if kind == "you" and is_queued: kind = "queued"                  # stays in the turn it arrived in
        add(kind, ts, body + (note if kind != "auto" else ""))
    def queued(ts, txt):
        """a message sent while Claude was working, shown once however many times the transcript repeats it"""
        if txt in seen_mid: return
        seen_mid.add(txt)
        person(ts, txt, '<div class="note">sent while Claude was working</div>', is_queued=True)
    def person_text(ts, txt):
        """the person's words in a text block: Folio's note on the chat's folded chunks, which arrives in the person's
        slot, split off first as an automatic message (folded); command echoes and interrupt marks dropped"""
        txt = strip_reminders(txt)
        if txt.startswith(FOLIO_NOTE):
            note, txt = split_folio(txt)
            add("auto", ts, auto_item("Folio's note on the chat's folded chunks", note))
        return "" if txt.startswith(("<local-command", "[Request interrupted")) else txt
    for line in open(SRC, encoding="utf-8"):
        try: d = json.loads(line)
        except Exception: continue
        t, ts = d.get("type"), d.get("timestamp")
        msg = d.get("message") or {}
        c = msg.get("content")
        if t == "attachment":
            a = d.get("attachment") or {}
            if isinstance(a, dict) and a.get("type") == "queued_command" and isinstance(a.get("prompt"), str):
                key = a["prompt"].strip()
                if key and not key.startswith("<"): queued(ts, key)
            continue
        if t == "user":
            if d.get("isCompactSummary"):
                txt = c if isinstance(c, str) else " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                add("summary", ts, fmt(strip_reminders(txt)))
                continue
            if isinstance(c, list):
                is_result = any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c)
                texts, pics = [], 0
                for b in c:
                    if not isinstance(b, dict): continue
                    if b.get("type") == "tool_result":           # messages typed while Claude was working arrive inside tool results
                        rc = b.get("content")
                        rt = rc if isinstance(rc, str) else " ".join(x.get("text", "") for x in (rc or []) if isinstance(x, dict) and x.get("type") == "text")
                        for m in re.finditer(r"The user sent a new message while you were working:\n(.*?)\n\nThis is how Claude Code surfaces", rt, re.S):
                            queued(ts, m.group(1).strip())
                    elif b.get("type") == "text" and not d.get("isMeta"):
                        txt = person_text(ts, b.get("text", ""))
                        if txt: texts.append(txt)
                    elif b.get("type") == "image" and not is_result and not d.get("isMeta"):
                        pics += 1
                note = f'<div class="note">{pics} picture{"s" if pics != 1 else ""} attached</div>' if pics else ""
                if texts: person(ts, "\n\n".join(texts), note)
                elif pics: add("you", ts, note)
            elif isinstance(c, str) and not d.get("isMeta"):
                txt = person_text(ts, c)
                if txt: person(ts, txt)
        elif t == "assistant" and isinstance(c, list):
            for b in c:
                if b.get("type") == "text" and b.get("text", "").strip():
                    add("claude", ts, fmt(b["text"]))
                elif b.get("type") == "tool_use":
                    i = b.get("input", {}) or {}
                    if b.get("name") == "SendUserFile":
                        files = " · ".join(link(p) for p in i.get("files", []))
                        add("file", ts, files + (f'<div class="cap">{esc(i.get("caption"))}</div>' if i.get("caption") else ""))
                    else:
                        log.append(tool_line(b))
    flush_log()
    return items

def dedupe(items):
    seen, out = set(), []
    for it in items:
        key = (it[0], it[1], it[2]) if it[0] != "log" else None
        if key and key in seen: continue
        if key: seen.add(key)
        out.append(it)
    # a re-logged block can leave its work log orphaned between two copies: drop logs that follow nothing new
    clean = []
    for it in out:
        if it[0] == "log" and clean and clean[-1][0] == "log": continue
        clean.append(it)
    # keep time order (re-logged copies were appended later in the file)
    order, last = [], ""
    for it in clean:
        if it[1]: last = it[1]
        order.append((last, len(order), it))
    order.sort(key=lambda x: (x[0], x[1]))
    return [x[2] for x in order]

def turns(items):
    """blocks in order: ('turn', {...}) or ('summary', ts, html). A turn opens at a message from the person; automatic
    messages and Claude's work join the turn they arrive in."""
    blocks, cur = [], None
    for kind, ts, body in items:
        if kind == "queued" and cur is not None and cur["person"]:
            cur["queued"].append((ts, body)); continue                  # sent while Claude was working: same exchange
        if kind == "queued": kind = "you"
        if kind in ("you", "board"):
            cur = {"ts": ts, "person": (kind, ts, body), "events": [], "cont": False, "queued": []}
            blocks.append(("turn", cur))
        elif kind == "summary":
            blocks.append(("summary", ts, body)); cur = None
        else:
            if cur is None:
                cur = {"ts": ts, "person": None, "events": [], "cont": bool(blocks), "queued": []}
                blocks.append(("turn", cur))
            if cur["ts"] is None: cur["ts"] = ts
            cur["events"].append((kind, ts, body))
    return blocks

def plural(n, word): return f"{n} {word}{'' if n == 1 else 's'}"

def tm(ts): return f'<time>{esc(local_time(ts)[-5:])}</time>' if ts else ""

def icon(name, cls="ic"): return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'

def render_turn(t, n, day):
    ev = t["events"]
    out = [f'<section class="turn" id="x{n}" data-day="{day}">']
    num = f'<a class="num" href="#x{n}" title="Link to this exchange">#{n}</a>'
    if t["person"]:
        kind, ts, body = t["person"]
        who = "You" if kind == "you" else "Board note"
        out.append(f'<div class="{kind}"><div class="who"><span class="role">{who}</span>{tm(ts)}{num}</div><div class="txt">{body}</div></div>')
        for qts, qbody in t.get("queued", []):
            out.append(f'<div class="you"><div class="who"><span class="role">You</span>{tm(qts)}</div><div class="txt">{qbody}</div></div>')
    elif t["cont"]:
        out.append(f'<div class="cont">Continued after the context summary{num}</div>')
    fi = max((j for j, e in enumerate(ev) if e[0] == "claude"), default=-1)
    prev = max((j for j, e in enumerate(ev) if e[0] == "claude" and j < fi), default=-1)
    after_auto = fi >= 0 and any(e[0] == "auto" for e in ev[prev + 1:fi])
    # when the last reply came after a background task, the answer given before the first automatic message shows too
    first_auto = min((j for j, e in enumerate(ev) if e[0] == "auto"), default=-1)
    pre = max((j for j, e in enumerate(ev) if e[0] == "claude" and j < first_auto), default=-1) if after_auto and first_auto >= 0 else -1
    shown = {j for j in (pre, fi) if j >= 0}
    hidden = [e for j, e in enumerate(ev) if j not in shown and e[0] != "file"]
    if hidden:
        steps = sum(e[2].count("<li>") for e in hidden if e[0] == "log")
        updates = sum(1 for e in hidden if e[0] == "claude")
        autos = [e for e in hidden if e[0] == "auto"]
        if steps or updates:
            parts = [plural(steps, "step")] if steps else []
            if updates: parts.append(plural(updates, "update"))
            if autos: parts.append(plural(len(autos), "automatic message"))
            label = "Claude's working · " + ", ".join(parts)
        elif len(autos) == 1:
            m = re.search(r'<span class="al">(.*?)</span>', autos[0][2]); label = "Automatic message · " + (m.group(1) if m else "")
        else:
            label = plural(len(autos), "automatic message")
        inner = []
        for kind, ts, body in hidden:
            if kind == "claude": inner.append(f'<div class="mid"><div class="who-s">Claude, on the way{tm(ts)}</div>{body}</div>')
            elif kind == "log": inner.append(f'<ul class="steps">{body}</ul>')
            elif kind == "auto": inner.append(f'<div class="auto">{body}{tm(ts)}</div>')
        out.append(f'<details class="work"><summary>{CHEV}{label}</summary><div class="inner">{"".join(inner)}</div></details>')
    files = [e for e in ev if e[0] == "file"]
    if files:
        out.append(f'<div class="files"><div class="who-s">{icon("file")}Files sent</div>' + "".join(f'<div class="file">{e[2]}</div>' for e in files) + "</div>")
    if pre >= 0:
        _, ts, body = ev[pre]
        out.append(f'<div class="claude"><div class="who"><span class="role">Claude</span>{tm(ts)}</div><div class="txt">{body}</div></div>')
    if fi >= 0:
        _, ts, body = ev[fi]
        tag = '<span class="tag">after a background task</span>' if after_auto else ""
        out.append(f'<div class="claude"><div class="who"><span class="role">Claude</span>{tm(ts)}{tag}</div><div class="txt">{body}</div></div>')
    out.append("</section>")
    return "".join(out)

# Two themes, both AA for text (body text 11-16:1, muted 5.6-7.6:1, labels and links 5.6-9.8:1). Graphite and paper
# neutrals; teal marks the person, clay marks Claude. Dark is the default; the toggle's choice is kept in localStorage
# and the system's colour scheme never overrides it.
CSS = """
:root,:root[data-theme="dark"]{color-scheme:dark;--bg:#131518;--bar:rgba(19,21,24,.92);--surf:#1b1e22;--surf2:#23272c;
--line:#2c3137;--line2:#3a4048;--text:#e8e5df;--muted:#a2a8b0;--faint:#8a9099;--you:#18302d;--you-line:#24514a;
--you-lab:#7fcdbf;--board:#272a1a;--board-line:#454a2a;--board-lab:#c9d38a;--cl-lab:#e2aa6c;--rule:#c48a4c;
--link:#e8b47a;--link-you:#8fd6c9;--focus:#7fcdbf;--code:rgba(255,255,255,.06);--hl:#6b5520}
:root[data-theme="light"]{color-scheme:light;--bg:#f6f5f1;--bar:rgba(246,245,241,.92);--surf:#ffffff;--surf2:#eeece6;
--line:#dcd8cf;--line2:#c6c1b6;--text:#1c1e21;--muted:#575d66;--faint:#6a7079;--you:#e1efeb;--you-line:#b9d9d1;
--you-lab:#1d6559;--board:#ecefdc;--board-line:#cfd5ae;--board-lab:#4f5a14;--cl-lab:#8c4a12;--rule:#b8732f;
--link:#94500f;--link-you:#1d6559;--focus:#24786b;--code:rgba(0,0,0,.05);--hl:#f3d98b}
:root{--s1:4px;--s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--s7:48px;--s8:64px;
--sans:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
--mono:ui-monospace,"Cascadia Code","SF Mono",Consolas,Menlo,monospace}
*{box-sizing:border-box} [hidden]{display:none!important}
html{scroll-padding-top:var(--barh,72px)}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 var(--sans);-webkit-font-smoothing:antialiased}
.wrap{max-width:880px;margin:0 auto;padding:0 var(--s5)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.ic{width:16px;height:16px;flex:none;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
a{color:var(--link);text-underline-offset:2px;text-decoration-thickness:1px}
:focus-visible{outline:2px solid var(--focus);outline-offset:2px;border-radius:4px}
/* header */
header.top{padding:var(--s7) 0 var(--s5)}
h1{font-size:28px;line-height:1.2;font-weight:650;letter-spacing:-.01em;margin:0 0 var(--s2);text-wrap:balance}
.meta{font-size:14px;color:var(--muted);margin:0}
.how{font-size:14px;line-height:1.55;color:var(--faint);max-width:68ch;margin:var(--s3) 0 0}
.days{display:flex;flex-wrap:wrap;gap:var(--s2);margin:var(--s5) 0 0;padding:0;list-style:none}
.days a{display:inline-flex;align-items:center;gap:var(--s2);min-height:32px;padding:0 var(--s3);border:1px solid var(--line);
border-radius:6px;background:var(--surf);color:var(--text);font-size:13px;text-decoration:none;white-space:nowrap;
transition:border-color .15s ease,background-color .15s ease}
.days a:hover{border-color:var(--line2);background:var(--surf2)}
.days .n{color:var(--faint);font-variant-numeric:tabular-nums}
/* sticky bar */
.bar{position:sticky;top:0;z-index:10;background:var(--bar);border-bottom:1px solid var(--line);
-webkit-backdrop-filter:saturate(1.2) blur(10px);backdrop-filter:saturate(1.2) blur(10px)}
.bar .wrap{display:flex;align-items:center;gap:var(--s2);padding-top:var(--s3);padding-bottom:var(--s3)}
.ctl{display:inline-flex;align-items:center;gap:var(--s2);height:40px;padding:0 var(--s3);border:1px solid var(--line);
border-radius:8px;background:var(--surf);color:var(--text);font:500 14px var(--sans);cursor:pointer;white-space:nowrap;
transition:border-color .15s ease,background-color .15s ease,color .15s ease}
.ctl:hover{border-color:var(--line2);background:var(--surf2)}
select.ctl{padding-right:var(--s6);appearance:none;-webkit-appearance:none;max-width:210px;text-overflow:ellipsis;
background-image:linear-gradient(45deg,transparent 50%,var(--muted) 50%),linear-gradient(135deg,var(--muted) 50%,transparent 50%);
background-position:calc(100% - 17px) 18px,calc(100% - 12px) 18px;background-size:5px 5px;background-repeat:no-repeat}
select.ctl option{background:var(--surf);color:var(--text)}
.search{position:relative;flex:1 1 200px;min-width:0}
.w.open{background:var(--code);border-radius:3px;padding:0 2px}
.kf{position:fixed;right:var(--s4);bottom:var(--s4);z-index:20;display:flex;align-items:center;gap:var(--s2);padding:var(--s2);
border:1px solid var(--line);border-radius:10px;background:var(--surf);box-shadow:0 6px 24px rgba(0,0,0,.25)}
.kf input{height:36px;width:160px;padding:0 var(--s3);border:1px solid var(--line);border-radius:8px;background:var(--bg);
color:var(--text);font:inherit}
.kf input:focus-visible{outline:2px solid var(--focus);outline-offset:-1px;border-color:transparent}
.kf .qs{position:static;line-height:36px}
.search .ic{position:absolute;left:var(--s3);top:12px;color:var(--faint);pointer-events:none}
.search input{width:100%;height:40px;padding:0 var(--s3) 0 36px;border:1px solid var(--line);border-radius:8px;
background:var(--surf);color:var(--text);font:16px var(--sans);transition:border-color .15s ease}
.search input::placeholder{color:var(--faint)}
.search input:hover{border-color:var(--line2)}
.search input:focus-visible{outline:2px solid var(--focus);outline-offset:-1px;border-color:transparent}
.search input::-webkit-search-cancel-button{cursor:pointer}
.qs{position:absolute;right:var(--s3);top:0;line-height:40px;font-size:12px;color:var(--faint);pointer-events:none;
font-variant-numeric:tabular-nums;background:var(--surf);padding-left:var(--s2)}
.search input:not(:placeholder-shown)~.qs{right:32px}
.grp{display:inline-flex;gap:var(--s1)}
.seg{display:inline-flex;padding:3px;gap:2px;border:1px solid var(--line);border-radius:8px;background:var(--surf)}
.seg button{display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 var(--s3);border:0;border-radius:5px;
background:transparent;color:var(--muted);font:500 13px var(--sans);cursor:pointer;transition:background-color .15s ease,color .15s ease}
.seg button:hover{color:var(--text)}
.seg button[aria-pressed="true"]{background:var(--surf2);color:var(--text);box-shadow:inset 0 0 0 1px var(--line2)}
/* days and exchanges */
h2.day{display:flex;align-items:baseline;gap:var(--s3);margin:var(--s8) 0 var(--s4);padding-bottom:var(--s2);
border-bottom:1px solid var(--line);font-size:15px;font-weight:650;letter-spacing:.01em;color:var(--text)}
main>h2.day:first-child{margin-top:var(--s6)}
h2.day .n{font-size:13px;font-weight:400;color:var(--faint)}
.turn{padding:var(--s6) 0;content-visibility:auto;contain-intrinsic-size:auto 360px}
.turn+.turn{border-top:1px solid var(--line)}
h2.day+.turn{padding-top:var(--s3)}
.turn>*+*{margin-top:var(--s3)}
.who{display:flex;align-items:baseline;gap:var(--s2);font-size:12px;line-height:1.3;color:var(--faint);margin-bottom:var(--s2)}
.role{font-weight:650;letter-spacing:.06em;text-transform:uppercase}
.who time,.who-s time{font-variant-numeric:tabular-nums}
.num{margin-left:auto;color:var(--faint);text-decoration:none;font-variant-numeric:tabular-nums}
.num:hover{color:var(--text);text-decoration:underline}
.you,.board{margin-left:auto;width:fit-content;max-width:min(100%,64ch);min-width:min(100%,240px);background:var(--you);
border:1px solid var(--you-line);border-radius:12px 12px 4px 12px;padding:var(--s3) var(--s4);overflow-wrap:anywhere}
.you .role{color:var(--you-lab)} .you a{color:var(--link-you)}
.board{background:var(--board);border-color:var(--board-line)} .board .role{color:var(--board-lab)}
.you+.you{margin-top:var(--s2)}
.claude{border-left:2px solid var(--rule);padding:0 0 0 var(--s4);overflow-wrap:anywhere}
.claude .role{color:var(--cl-lab)}
.claude .txt{max-width:72ch}
.tag{font-size:12px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:0 var(--s2);letter-spacing:0}
.cont{display:flex;gap:var(--s2);font-size:13px;color:var(--faint);font-style:italic}
/* folded blocks */
details>summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:var(--s2)}
details>summary::-webkit-details-marker{display:none}
.chev{flex:none;transition:transform .15s ease-out} details[open]>summary>.chev{transform:rotate(90deg)}
details.work>summary{min-height:32px;padding:0 var(--s3);border:1px solid var(--line);border-radius:999px;
font-size:13px;color:var(--muted);transition:border-color .15s ease,color .15s ease,background-color .15s ease}
details.work>summary:hover{border-color:var(--line2);color:var(--text);background:var(--surf)}
details.work[open]>summary{background:var(--surf);color:var(--text)}
details.work .inner{margin-top:var(--s2);padding:var(--s4);background:var(--surf);border:1px solid var(--line);border-radius:8px;
font-size:14px;line-height:1.55;color:var(--muted)}
details.work .inner>*+*{margin-top:var(--s4)}
details.work .inner>.mid+.steps{margin-top:var(--s2)}
.who-s{display:flex;align-items:center;gap:var(--s2);font-size:12px;font-weight:600;color:var(--faint);margin-bottom:var(--s1)}
.mid{color:var(--text);max-width:72ch}
ul.steps{margin:0;padding:0;list-style:none;font:12.5px/1.6 var(--mono);color:var(--muted)}
ul.steps li{position:relative;padding-left:var(--s4);overflow-wrap:anywhere}
ul.steps li::before{content:"";position:absolute;left:2px;top:.75em;width:5px;height:1px;background:var(--faint)}
ul.steps code{font-size:1em;background:none;padding:0}
.auto{display:flex;flex-wrap:wrap;gap:0 var(--s2);font-size:13px}
.auto>*{flex:0 1 auto} .auto details.raw{flex-basis:100%;order:1}
table{display:block;max-width:100%;overflow-x:auto;border-collapse:collapse;font-size:14px;line-height:1.5;margin:var(--s3) 0}
th,td{border:1px solid var(--line);padding:var(--s1) var(--s2);text-align:left;vertical-align:top;overflow-wrap:normal;min-width:3ch}
th{background:var(--surf2);font-weight:600}
.auto-line{color:var(--muted)} .al{color:var(--text)}
details.raw>summary{font-size:12px;color:var(--faint)} details.raw pre{max-height:320px;overflow:auto;margin-top:var(--s1)}
.files{font-size:14px;background:var(--surf);border:1px solid var(--line);border-radius:8px;padding:var(--s3) var(--s4)}
.file+.file{margin-top:var(--s1)}
blockquote.paste,details.paste blockquote{margin:var(--s2) 0;padding:var(--s1) var(--s3);border-left:2px solid var(--you-line);font-size:15px}
details.paste{margin:var(--s2) 0;font-size:14px} details.paste>summary{color:var(--you-lab);font-weight:500}
details.summary{background:var(--surf);border:1px dashed var(--line2);border-radius:8px;padding:var(--s3) var(--s4);
font-size:15px;margin:var(--s5) 0}
details.summary>summary{font-size:13px;font-weight:600;color:var(--muted)}
details.summary .txt{margin-top:var(--s3)}
.note,.cap{font-size:12px;color:var(--faint);margin-top:var(--s2)}
.gone{font-size:11px;color:var(--faint)}
code{font:.875em var(--mono);background:var(--code);padding:1px 5px;border-radius:4px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--code);border:1px solid var(--line);padding:var(--s3);
border-radius:6px;font:13px/1.5 var(--mono);margin:var(--s2) 0}
pre code{background:none;padding:0}
p{margin:0 0 var(--s3)} p:last-child{margin-bottom:0} ul{margin:var(--s1) 0 var(--s3);padding-left:var(--s5)}
h4{font-size:15px;font-weight:650;margin:var(--s4) 0 var(--s1)}
::highlight(q){background:var(--hl);color:var(--text)}
.empty{padding:var(--s8) 0;text-align:center;color:var(--muted)}
footer{padding:var(--s7) 0;font-size:13px;color:var(--faint);border-top:1px solid var(--line);margin-top:var(--s6)}
.totop{position:fixed;right:var(--s5);bottom:var(--s5);z-index:10;width:44px;height:44px;justify-content:center;padding:0;
border-radius:999px;box-shadow:0 4px 16px rgba(0,0,0,.25);transition:opacity .2s ease-out,transform .2s ease-out,border-color .15s ease}
.totop.off{opacity:0;transform:translateY(8px);pointer-events:none}
@media (max-width:900px){.seg .lbl{display:none}.seg button{padding:0 var(--s2)}}
@media (max-width:720px){.wrap{padding:0 var(--s4)}.bar .wrap{flex-wrap:wrap}.search{order:-1;flex-basis:100%}
select.ctl{flex:1 1 auto;max-width:none}.grp .lbl{display:none}.grp .ctl{width:40px;justify-content:center;padding:0}
h1{font-size:23px}header.top{padding-top:var(--s6)}
.days{flex-wrap:nowrap;overflow-x:auto;margin-right:calc(-1 * var(--s4));padding-right:var(--s4);padding-bottom:var(--s1);scrollbar-width:thin}.you,.board{max-width:100%}.totop{right:var(--s4);bottom:var(--s4)}}
@media (pointer:coarse){.ctl,.search input{height:44px}.seg button{height:36px}.search .ic{top:14px}.qs{line-height:44px}}
@media (prefers-reduced-motion:reduce){.chev,.totop{transition:none}.totop.off{transform:none}}
"""

SPRITE = """<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></symbol>
<symbol id="i-moon" viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></symbol>
<symbol id="i-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></symbol>
<symbol id="i-expand" viewBox="0 0 24 24"><path d="M7 4l5 5 5-5M7 15l5 5 5-5"/></symbol>
<symbol id="i-collapse" viewBox="0 0 24 24"><path d="M7 9l5-5 5 5M7 20l5-5 5 5"/></symbol>
<symbol id="i-up" viewBox="0 0 24 24"><path d="M12 19V5M5 12l7-7 7 7"/></symbol>
<symbol id="i-file" viewBox="0 0 24 24"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/></symbol>
</defs></svg>"""

# set before the first paint so the page never flashes the other theme
HEAD_JS = """<script>try{document.documentElement.dataset.theme=localStorage.getItem('chat-archive-theme')==='light'?'light':'dark'}catch(e){}</script>"""

JS = """<script>(()=>{const d=document,root=d.documentElement,K='chat-archive-theme';
const themeBtns=d.querySelectorAll('[data-set-theme]');
const setTheme=t=>{root.dataset.theme=t;themeBtns.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.setTheme===t)))};
themeBtns.forEach(b=>b.addEventListener('click',()=>{setTheme(b.dataset.setTheme);try{localStorage.setItem(K,b.dataset.setTheme)}catch(e){}}));
setTheme(root.dataset.theme==='light'?'light':'dark');
d.querySelectorAll('[data-open]').forEach(b=>b.addEventListener('click',()=>{const o=b.dataset.open==='1';
d.querySelectorAll('main details:not(.raw)').forEach(x=>{x.open=o})}));
const bar=d.querySelector('.bar'),sel=d.getElementById('day'),q=d.getElementById('q'),qs=d.getElementById('qs'),
empty=d.getElementById('empty'),top=d.querySelector('.totop'),main=d.querySelector('main');
const heads=[...d.querySelectorAll('h2.day')],turns=[...d.querySelectorAll('main .turn')],sums=[...d.querySelectorAll('main details.summary')];
const setBarH=()=>root.style.setProperty('--barh',bar.offsetHeight+8+'px');setBarH();addEventListener('resize',setBarH);
sel.addEventListener('change',()=>{const h=d.getElementById(sel.value);if(h)h.scrollIntoView({block:'start'})});
let tick=false;const onScroll=()=>{tick=false;const y=bar.getBoundingClientRect().bottom+16;let cur=null;
for(const h of heads){if(h.hidden)continue;if(h.getBoundingClientRect().top<=y)cur=h;else break}
if(!cur)cur=heads.find(h=>!h.hidden);if(cur&&sel.value!==cur.id)sel.value=cur.id;top.classList.toggle('off',scrollY<innerHeight)};
addEventListener('scroll',()=>{if(!tick){tick=true;requestAnimationFrame(onScroll)}},{passive:true});onScroll();
top.addEventListener('click',()=>{scrollTo(0,0)});
const personText=t=>[...t.querySelectorAll(':scope>.you>.txt,:scope>.board>.txt')];
let idx=null;const index=()=>idx||(idx=turns.map(t=>personText(t).map(e=>e.textContent).join('\\n').toLowerCase()));
const total=turns.filter(t=>t.querySelector(':scope>.you,:scope>.board')).length;
const mark=v=>{if(!(window.CSS&&CSS.highlights&&window.Highlight))return;CSS.highlights.delete('q');if(!v)return;const rs=[];
for(const t of turns){if(t.hidden||rs.length>=3000)continue;for(const e of personText(t)){const w=d.createTreeWalker(e,NodeFilter.SHOW_TEXT);let x;
while((x=w.nextNode())){const s=x.data.toLowerCase();let i=s.indexOf(v);while(i>-1){const r=new Range();r.setStart(x,i);r.setEnd(x,i+v.length);rs.push(r);i=s.indexOf(v,i+v.length)}}}}
CSS.highlights.set('q',new Highlight(...rs))};
let last='';const run=()=>{const v=q.value.trim().toLowerCase();if(v===last)return;last=v;const T=index();let n=0;
turns.forEach((t,i)=>{const hit=!v||T[i].includes(v);t.hidden=!hit;if(hit&&v)n++});sums.forEach(s=>{s.hidden=!!v});
heads.forEach(h=>{let e=h.nextElementSibling,any=false;while(e&&!e.matches('h2.day')){if(e.matches('.turn')&&!e.hidden){any=true;break}e=e.nextElementSibling}h.hidden=!any});
qs.textContent=v?(n?n+' of '+total:'none'):'';empty.hidden=!(v&&!n);if(v)empty.querySelector('b').textContent=q.value.trim();
mark(v);if(v&&main.getBoundingClientRect().top<0)main.scrollIntoView({block:'start'});onScroll()};
let deb;q.addEventListener('input',()=>{clearTimeout(deb);deb=setTimeout(run,120)});
q.addEventListener('keydown',e=>{if(e.key==='Escape'&&q.value){q.value='';run()}});
d.addEventListener('keydown',e=>{if(e.key==='/'&&!/^(INPUT|TEXTAREA|SELECT)$/.test(d.activeElement.tagName)&&!e.ctrlKey&&!e.metaKey&&!e.altKey){e.preventDefault();q.focus()}});
main.addEventListener('click',e=>{const a=e.target.closest('a.num');if(!a||!q.value)return;e.preventDefault();q.value='';run();
const t=d.getElementById(a.getAttribute('href').slice(1));if(t){t.scrollIntoView({block:'start'});history.replaceState(null,'',a.getAttribute('href'))}});
})()</script>"""

# ---- private words -------------------------------------------------------------------------------------------------
# The page never holds a private word in plain text: the setup pack's owner code (when this computer holds its check,
# house-private/setup-pack-owner.json), API keys, tokens, private keys, passwords and email addresses. Each is simply left
# out, with no mark, count or button, so a reader of a shared page can't tell anything was taken out. Where the owner
# code is known (found in the chat, or given in OWNER_CODE), the words ride along locked with it (PBKDF2-SHA256, the
# setup pack's own lock: an HMAC-SHA256 stream and tag), and Ctrl+Shift+U opens a small field for the code that puts
# them back, in the browser only. The raw transcript copy beside the page is not changed.
SECRETS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    re.compile(r"\b(?:sk-ant-[\w-]{16,}|sk-(?:proj-)?[A-Za-z0-9_-]{20,}|gh[opsur]_[A-Za-z0-9]{20,}|github_pat_\w{20,}"
               r"|xox[abprs]-[\w-]{10,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|hf_[A-Za-z0-9]{20,}|glpat-[\w-]{20,})"),
    re.compile(r"(?i)\bbearer ([A-Za-z0-9._~+/-]{20,}=*)"),
    re.compile(r"(?i)\b(?:password|passwd|pwd|secret|api[_-]?key|token)[\"']?\s?[:=]\s?[\"']?([^\s\"'<>,;]{4,})"),
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
]
CANDIDATE = re.compile(r"[^\s'\"`<>(),;]{5,32}")

def owner_check():
    try: c = json.loads((Path.home() / ".claude/house-private/setup-pack-owner.json").read_text(encoding="utf-8"))["check"]
    except Exception: return None
    return bytes.fromhex(c["salt"]), int(c["rounds"]), c["tag"]

def owner_keys(code, salt, rounds):
    k = hashlib.pbkdf2_hmac("sha256", code.encode("utf-8"), salt, rounds, dklen=64)
    return k[:32], k[32:]

def is_code(word, chk):
    salt, rounds, tag = chk
    return hmac.compare_digest(hmac.new(owner_keys(word, salt, rounds)[1], b"setup-pack owner check", "sha256").hexdigest(), tag)

def find_code(texts, chk):
    """the owner code, if the chat holds it: each word shaped like one is tried against the check (slow on purpose);
    words already tried are remembered only as salted hashes (~/.claude/chat-archive/tried.json), never as text, together
    with a fingerprint of the check they failed: when the owner code changes, the list starts again, so a word tried
    against the old code is tried against the new one. The file is written only when the list grew."""
    given = os.environ.get("OWNER_CODE", "")
    if given and is_code(given, chk): return given
    store = Path.home() / ".claude/chat-archive/tried.json"
    check = hashlib.sha256(chk[2].encode("utf-8")).hexdigest()[:16]     # which check, without keeping its tag itself
    try: memo = json.loads(store.read_text(encoding="utf-8"))
    except Exception: memo = {}
    if not isinstance(memo, dict) or memo.get("check") != check or "salt" not in memo:
        memo = {"check": check, "salt": os.urandom(16).hex(), "no": []}
    no = set(memo["no"]); tried = len(no); salt = bytes.fromhex(memo["salt"]); found = None
    seen = set()
    for t in texts:
        for w in CANDIDATE.findall(t):
            w = w.strip(".!?:")[:32] if not w.startswith("!") else w.rstrip(".?:")
            if w in seen or len(w) < 5 or any(ch in w for ch in "/\\:.@&") or not re.search(r"\d", w) or not re.search(r"[A-Za-z]", w): continue
            if not (re.search(r"[!#$%^*?~+=]", w) or (re.search(r"[a-z]", w) and re.search(r"[A-Z]", w))): continue
            seen.add(w)
            h = hashlib.sha256(salt + w.encode("utf-8")).hexdigest()
            if h in no: continue
            if is_code(w, chk): found = w; break
            no.add(h)
        if found: break
    if len(no) > tried:
        memo["no"] = sorted(no)
        try: store.parent.mkdir(parents=True, exist_ok=True); store.write_text(json.dumps(memo), encoding="utf-8")
        except OSError: pass
    return found

def lock(words, code, chk):
    data = json.dumps(words, ensure_ascii=False).encode("utf-8")
    salt, nonce, rounds = os.urandom(16), os.urandom(16), chk[1]
    ek, mk = owner_keys(code, salt, rounds)
    stream = b"".join(hmac.new(ek, nonce + i.to_bytes(8, "big"), "sha256").digest() for i in range((len(data) + 31) // 32))
    ct = bytes(a ^ b for a, b in zip(data, stream))
    tag = hmac.new(mk, nonce + ct, "sha256").hexdigest()
    b64 = lambda b: base64.b64encode(b).decode()
    return {"salt": b64(salt), "nonce": b64(nonce), "rounds": rounds, "ct": b64(ct), "tag": tag}

def redact(doc):
    """every private word in the page's text and attributes, outside its scripts and styles, left out with no mark"""
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", doc, flags=re.S)
    texts = [html.unescape(re.sub(r"<[^>]+>", " ", p)) for i, p in enumerate(parts) if i % 2 == 0]
    chk = owner_check()
    code = find_code(texts, chk) if chk else None
    words = []
    if code: words.append(code)
    for t in texts:
        for rx in SECRETS:
            for m in rx.finditer(t):
                w = m.group(m.lastindex or 0)                  # a pattern with a group hides only the group
                if w not in words and len(w) >= 4: words.append(w)
    if not words: return doc, None
    words.sort(key=len, reverse=True)
    esc_words = [(html.escape(w, quote=False), i) for i, w in enumerate(words)]
    def text_node(s):
        for e, i in esc_words:
            if e in s: s = s.replace(e, f'\x00{i}\x00')
        # with the owner code known, an empty span where the word was, for the unlock to fill: nothing shows, so a reader
        # can't tell anything was taken out. Without it nothing can fill a span, so the word is simply dropped.
        return re.sub(r"\x00(\d+)\x00", (lambda m: f'<span class="w" data-w="{m.group(1)}"></span>') if code else "", s)
    def tag_node(s):
        for e, _ in esc_words:
            for f in (e, html.escape(e, quote=True)):
                if f in s: s = s.replace(f, "")
        return s
    out = []
    for i, p in enumerate(parts):
        if i % 2: out.append(p); continue
        out.append("".join(tag_node(x) if x.startswith("<") else text_node(x) for x in re.split(r"(<[^>]+>)", p)))
    return "".join(out), (lock(words, code, chk) if code else None)

def page(items):
    # The page shows no sign of what was left out: no count, no button, no marks. Where the owner code is known, the words
    # ride along locked, and Ctrl+Shift+U (on a Mac also Cmd+Shift+U) opens a small field for the code that puts them back.
    doc, payload = redact(page_html(items))
    if payload:
        form = ('<form id="kf" class="kf" hidden><label class="sr" for="kc">Code</label><input id="kc" type="password" autocomplete="off">'
                '<span id="km" class="qs" aria-live="polite"></span></form>')
        doc = doc.replace("</body>", f'{form}<script type="application/json" id="pd">{json.dumps(payload)}</script>{UNLOCK_JS}</body>', 1)
    return doc

UNLOCK_JS = """<script>(()=>{const d=document,P=d.getElementById('pd'),f=d.getElementById('kf');
if(!P||!f)return;const L=JSON.parse(P.textContent),u=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),msg=d.getElementById('km'),inp=d.getElementById('kc');
d.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.shiftKey&&!e.altKey&&e.key.toLowerCase()==='u'){e.preventDefault();f.hidden=!f.hidden;msg.textContent='';if(!f.hidden)inp.focus()}
else if(e.key==='Escape'&&!f.hidden){f.hidden=true;inp.value=''}});
f.addEventListener('submit',async e=>{e.preventDefault();const S=crypto.subtle;if(!S)return;
msg.textContent='…';try{const enc=new TextEncoder(),base=await S.importKey('raw',enc.encode(inp.value),'PBKDF2',false,['deriveBits']);
const k=new Uint8Array(await S.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:u(L.salt),iterations:L.rounds},base,512));
const H=key=>S.importKey('raw',key,{name:'HMAC',hash:'SHA-256'},false,['sign']),nonce=u(L.nonce),ct=u(L.ct);
const mac=new Uint8Array(await S.sign('HMAC',await H(k.slice(32)),new Uint8Array([...nonce,...ct])));
if([...mac].map(x=>x.toString(16).padStart(2,'0')).join('')!==L.tag){msg.textContent='✕';return}
const ek=await H(k.slice(0,32)),out=new Uint8Array(ct.length);for(let i=0;i*32<ct.length;i++){const c=new Uint8Array(8);new DataView(c.buffer).setBigUint64(0,BigInt(i));
const s=new Uint8Array(await S.sign('HMAC',ek,new Uint8Array([...nonce,...c])));for(let j=0;j<32&&i*32+j<ct.length;j++)out[i*32+j]=ct[i*32+j]^s[j]}
const W=JSON.parse(new TextDecoder().decode(out));d.querySelectorAll('span.w[data-w]').forEach(x=>{x.textContent=W[+x.dataset.w];x.classList.add('open')});
inp.value='';f.hidden=true}catch(err){msg.textContent='✕'}})})()</script>"""

def page_html(items):
    T = title()
    blocks = turns(items)
    # first pass: each block's day, and how many exchanges the person opened that day
    days, per_day, day = [], {}, None
    for b in blocks:
        ts = b[1]["ts"] if b[0] == "turn" else b[1]
        if ts: day = local_time(ts)[:15]
        days.append(day)
        if day and b[0] == "turn" and b[1]["person"]: per_day[day] = per_day.get(day, 0) + 1
    out, chips, opts, ids, n = [], [], [], {}, 0
    for b, dd in zip(blocks, days):
        if dd and dd not in ids:
            ids[dd] = k = f"d{len(ids) + 1}"
            c = per_day.get(dd, 0)
            out.append(f'<h2 class="day" id="{k}"><span>{esc(dd)}</span><span class="n">{plural(c, "exchange")}</span></h2>')
            chips.append(f'<li><a href="#{k}">{esc(dd[:10])}<span class="n">{c}</span></a></li>')
            opts.append(f'<option value="{k}">{esc(dd)}</option>')
        if b[0] == "summary":
            out.append(f'<details class="summary"><summary>{CHEV}Context summary, written when the conversation was compacted{tm(b[1])}</summary><div class="txt">{b[2]}</div></details>')
        else:
            n += 1
            out.append(render_turn(b[1], n, ids.get(dd, "")))
    n_you = sum(1 for i in items if i[0] in ("you", "queued"))
    n_board = sum(1 for i in items if i[0] == "board")
    n_reply = sum(1 for b in blocks if b[0] == "turn" and any(e[0] == "claude" for e in b[1]["events"]))
    counts = plural(n_you, "message") + " from you" + (f" · {plural(n_board, 'board note')}" if n_board else "") + f" · {plural(n_reply, 'reply')} from Claude".replace("replys", "replies")
    seen_days = [x for x in days if x]
    span = "" if not seen_days else seen_days[0] if seen_days[0] == seen_days[-1] else f"{seen_days[0]} to {seen_days[-1]}"
    return f"""<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(T)} · chat archive</title>{HEAD_JS}<style>{CSS}</style></head><body>{SPRITE}
<header class="top" id="top"><div class="wrap"><h1>{esc(T)}</h1>
<p class="meta">{counts}{" · " + esc(span) if span else ""}</p>
<p class="how">Your messages are on the right, Claude's final reply under each. Steps, in-between updates and automatic messages are folded under "Claude's working". Search covers your messages (press /); a match's # number shows it in place.</p>
<ul class="days" aria-label="Days">{''.join(chips)}</ul></div></header>
<div class="bar"><div class="wrap">
<label class="sr" for="day">Jump to day</label><select id="day" class="ctl">{''.join(opts)}</select>
<div class="search" role="search">{icon("search")}<label class="sr" for="q">Search your messages</label><input id="q" type="search" placeholder="Search your messages" autocomplete="off" spellcheck="false" aria-describedby="qs"><span id="qs" class="qs" aria-live="polite"></span></div>
<div class="grp"><button type="button" class="ctl" data-open="1" title="Expand all">{icon("expand")}<span class="lbl">Expand all</span></button><button type="button" class="ctl" data-open="0" title="Collapse all">{icon("collapse")}<span class="lbl">Collapse all</span></button></div>
<div class="seg" role="group" aria-label="Theme"><button type="button" data-set-theme="dark" aria-pressed="true" title="Dark theme">{icon("moon")}<span class="lbl">Dark</span></button><button type="button" data-set-theme="light" aria-pressed="false" title="Light theme">{icon("sun")}<span class="lbl">Light</span></button></div>
</div></div>
<div class="wrap"><main>{''.join(out)}</main>
<p class="empty" id="empty" hidden>None of your messages contain “<b></b>”.</p>
<footer>End of the archive. Built {datetime.now().strftime('%d %b %Y, %H:%M')} from the session transcript; re-run the chat-archive skill to update it.</footer></div>
<button type="button" class="ctl totop off" aria-label="Back to top" title="Back to top">{icon("up")}</button>
{JS}</body></html>"""

if __name__ == "__main__":
    items = dedupe(build())
    T = re.sub(r"[^\w\- ]+", "", title()).strip() or "session"
    out = HERE / f"{T} - chat archive.html"
    out.write_text(page(items), encoding="utf-8")
    raw = HERE / "raw"; raw.mkdir(exist_ok=True)
    gz = raw / f"{SESSION}.jsonl.gz"
    with open(SRC, "rb") as fi, gzip.open(gz, "wb", compresslevel=6) as fo: shutil.copyfileobj(fi, fo)
    print(out, f"{out.stat().st_size/1e6:.1f} MB ·", sum(1 for i in items if i[0] in ("you", "queued")), "messages from you ·", gz.name, f"{gz.stat().st_size/1e6:.0f} MB")
