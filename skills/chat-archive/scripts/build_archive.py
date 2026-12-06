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
  - a sticky row of day links and Expand all / Collapse all buttons
Pictures that were looked at are linked by path, not embedded, so the page stays small.
It also keeps a gzip copy of the raw transcript next to the page (raw/), which never expires.
"""
import gzip, html, json, os, re, shutil, sys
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
    t = re.sub(r"```(\w*)\n(.*?)```", lambda m: "<pre>" + m.group(2) + "</pre>", t, flags=re.S)
    t = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*\n]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r'(?<!href=")(?<!">)(https?://[^\s<)]+)', r'<a href="\1">\1</a>', t)
    t = re.sub(r"^#{1,4} (.+)$", r"<h4>\1</h4>", t, flags=re.M)
    t = re.sub(r"^\s*[-*] (.+)$", r"<li>\1</li>", t, flags=re.M)
    t = re.sub(r"(<li>.*?</li>\n?)+", lambda m: "<ul>" + m.group(0) + "</ul>", t, flags=re.S)
    t = "".join(f"<p>{p}</p>" if not p.startswith(("<pre>", "<ul>", "<h4>")) else p for p in re.split(r"\n{2,}", t))
    return t.replace("\n", "<br>")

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
    def folio_note(ts, txt):
        """Folio's note on the chat's folded parts arrives in the person's slot: an automatic message, folded"""
        flush_log()
        items.append(("auto", ts, auto_item("Folio's note on the chat's folded parts", txt)))
    def person(ts, txt, note=""):
        kind, body = classify(txt)
        flush_log()
        if kind == "you" and "sent while Claude was working" in note: kind = "queued"   # stays in the turn it arrived in
        items.append((kind, ts, body + (note if kind != "auto" else "")))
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
                if key and key not in seen_mid and not key.startswith("<"):
                    seen_mid.add(key)
                    person(ts, key, '<div class="note">sent while Claude was working</div>')
            continue
        if t == "user":
            if d.get("isCompactSummary"):
                flush_log()
                txt = c if isinstance(c, str) else " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                items.append(("summary", ts, fmt(strip_reminders(txt))))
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
                            key = m.group(1).strip()
                            if key not in seen_mid:
                                seen_mid.add(key)
                                person(ts, key, '<div class="note">sent while Claude was working</div>')
                    elif b.get("type") == "text" and not d.get("isMeta"):
                        txt = strip_reminders(b.get("text", ""))
                        if txt.startswith(FOLIO_NOTE):                   # Folio's note, not the person's words
                            note, txt = split_folio(txt)
                            folio_note(ts, note)
                        if txt and not txt.startswith(("<local-command", "[Request interrupted")): texts.append(txt)
                    elif b.get("type") == "image" and not is_result and not d.get("isMeta"):
                        pics += 1
                note = f'<div class="note">{pics} picture{"s" if pics != 1 else ""} attached</div>' if pics else ""
                if texts: person(ts, "\n\n".join(texts), note)
                elif pics: flush_log(); items.append(("you", ts, note))
            elif isinstance(c, str) and not d.get("isMeta"):
                txt = strip_reminders(c)
                if txt.startswith(FOLIO_NOTE):                         # Folio's note, then maybe the person's words
                    note, txt = split_folio(txt)
                    folio_note(ts, note)
                if txt and not txt.startswith(("<local-command", "[Request interrupted")):
                    person(ts, txt)
        elif t == "assistant" and isinstance(c, list):
            for b in c:
                if b.get("type") == "text" and b.get("text", "").strip():
                    flush_log()
                    items.append(("claude", ts, fmt(b["text"])))
                elif b.get("type") == "tool_use":
                    i = b.get("input", {}) or {}
                    if b.get("name") == "SendUserFile":
                        flush_log()
                        files = " · ".join(link(p) for p in i.get("files", []))
                        items.append(("file", ts, files + (f'<div class="cap">{esc(i.get("caption"))}</div>' if i.get("caption") else "")))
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

def render_turn(t):
    ev = t["events"]
    out = ['<section class="turn">']
    if t["person"]:
        kind, ts, body = t["person"]
        who = "You" if kind == "you" else "Board note"
        out.append(f'<div class="{kind}"><div class="who">{who} {tm(ts)}</div><div class="txt">{body}</div></div>')
        for qts, qbody in t.get("queued", []):
            out.append(f'<div class="you"><div class="who">You {tm(qts)}</div><div class="txt">{qbody}</div></div>')
    elif t["cont"]:
        out.append('<div class="cont">Continued after the context summary</div>')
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
            if kind == "claude": inner.append(f'<div class="mid"><div class="who-s">Claude, on the way {tm(ts)}</div>{body}</div>')
            elif kind == "log": inner.append(f'<ul class="steps">{body}</ul>')
            elif kind == "auto": inner.append(f'<div class="auto">{body} {tm(ts)}</div>')
        out.append(f'<details class="work"><summary>{CHEV}{label}</summary><div class="inner">{"".join(inner)}</div></details>')
    files = [e for e in ev if e[0] == "file"]
    if files:
        out.append('<div class="files"><div class="who-s">Files sent</div>' + "".join(f'<div class="file">{e[2]}</div>' for e in files) + "</div>")
    if pre >= 0:
        _, ts, body = ev[pre]
        out.append(f'<div class="claude"><div class="who">Claude {tm(ts)}</div><div class="txt">{body}</div></div>')
    if fi >= 0:
        _, ts, body = ev[fi]
        tag = ' <span class="tag">after a background task</span>' if after_auto else ""
        out.append(f'<div class="claude"><div class="who">Claude {tm(ts)}{tag}</div><div class="txt">{body}</div></div>')
    out.append("</section>")
    return "".join(out)

CSS = """
:root{--paper:#F5EAD8;--ink:#201E1D;--brown:#643312;--sage:#AFBC8A;--card:#fffaf1;--muted:#6f5f50;--line:#e3d5bf;
--you:#ebd9bc;--board:#e3e8d0;--rule:#9aa873;--s1:4px;--s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--s7:48px}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--paper:#1c1a18;--ink:#efe6d8;--brown:#d9a679;--card:#262320;
--muted:#a8998a;--line:#3a352f;--you:#352a1f;--board:#273023;--rule:#7f8c5e}}
:root[data-theme="dark"]{--paper:#1c1a18;--ink:#efe6d8;--brown:#d9a679;--card:#262320;--muted:#a8998a;--line:#3a352f;--you:#352a1f;--board:#273023;--rule:#7f8c5e}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.6 Georgia,"Times New Roman",serif}
.wrap{max-width:880px;margin:0 auto;padding:0 var(--s4)}
header.top{padding:var(--s6) 0 var(--s4)}
h1{font-size:30px;line-height:1.15;margin:0 0 var(--s2)}
.sub,.how{font:14px/1.5 system-ui,sans-serif;color:var(--muted);max-width:72ch}
.sub{margin-bottom:var(--s1)}
nav.bar{position:sticky;top:0;z-index:5;background:var(--paper);border-bottom:1px solid var(--line);padding:var(--s3) 0;
display:flex;flex-wrap:wrap;align-items:center;gap:var(--s2) var(--s4)}
nav .days{display:flex;flex-wrap:wrap;gap:var(--s1) var(--s3);font:13px/1.4 system-ui,sans-serif;flex:1 1 400px}
nav .days a{color:var(--brown);text-decoration:none;white-space:nowrap} nav .days a:hover{text-decoration:underline}
nav .acts{display:flex;gap:var(--s2)}
button{font:14px system-ui,sans-serif;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:8px;
padding:var(--s2) var(--s3);min-height:36px;cursor:pointer} button:hover{border-color:var(--brown)}
button:focus-visible,summary:focus-visible,a:focus-visible{outline:2px solid var(--brown);outline-offset:2px}
h2{font:600 14px/1.3 system-ui,sans-serif;color:var(--brown);margin:var(--s7) 0 var(--s4);padding-top:var(--s3);
border-top:1px solid var(--line);scroll-margin-top:150px}
.turn{margin:0 0 var(--s6)}
.turn>*+*{margin-top:var(--s3)}
.who{font:600 13px/1.3 system-ui,sans-serif;color:var(--muted);margin-bottom:var(--s1)}
.who-s{font:600 12px/1.3 system-ui,sans-serif;color:var(--muted);margin-bottom:var(--s1)}
time{font-weight:400;margin-left:var(--s1)}
.you,.board{margin-left:auto;max-width:min(100%,68ch);background:var(--you);border-radius:12px 12px 4px 12px;
padding:var(--s3) var(--s4);font:16px/1.55 system-ui,sans-serif;overflow-wrap:anywhere}
.board{background:var(--board)}
.claude{border-left:3px solid var(--rule);padding:var(--s1) 0 var(--s1) var(--s4);overflow-wrap:anywhere}
.claude .txt{max-width:72ch}
.tag{font:400 12px system-ui,sans-serif;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:0 var(--s2);margin-left:var(--s2)}
.cont{font:13px system-ui,sans-serif;color:var(--muted);font-style:italic}
details>summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:var(--s2)}
details>summary::-webkit-details-marker{display:none}
.chev{flex:none;transition:transform .15s} details[open]>summary>.chev{transform:rotate(90deg)}
@media (prefers-reduced-motion:reduce){.chev{transition:none}}
details.work{font:14px/1.5 system-ui,sans-serif;color:var(--muted)}
details.work>summary{padding:var(--s1) var(--s3);border:1px solid var(--line);border-radius:999px;background:var(--card)}
details.work .inner{margin-top:var(--s2);padding:var(--s3) var(--s4);border-left:1px dashed var(--line)}
.inner>*+*{margin-top:var(--s3)}
.mid{color:var(--ink);font:15px/1.55 Georgia,serif;opacity:.85;max-width:72ch}
ul.steps{margin:0;padding-left:var(--s5)} ul.steps li{margin:0}
.auto{font:13px/1.5 system-ui,sans-serif}
.auto-line{color:var(--muted)}
details.raw{margin-top:var(--s1)} details.raw pre{max-height:320px;overflow:auto}
.files{font:14px/1.5 system-ui,sans-serif;background:var(--card);border-left:3px solid var(--sage);border-radius:6px;padding:var(--s2) var(--s3)}
.file+.file{margin-top:var(--s1)}
blockquote.paste,details.paste blockquote{margin:var(--s2) 0;padding:var(--s1) var(--s3);border-left:2px solid var(--brown);font-size:15px}
details.paste{margin:var(--s2) 0;font-size:14px}
details.summary{background:var(--card);border:1px dashed var(--line);border-radius:10px;padding:var(--s3) var(--s4);
font-size:15px;margin:0 0 var(--s6)}
details.summary>summary{font:600 13px system-ui,sans-serif;color:var(--muted)}
details.summary .txt{margin-top:var(--s3)}
.note,.cap{font:12px system-ui,sans-serif;color:var(--muted);margin-top:var(--s1)}
.gone{font:11px system-ui,sans-serif;color:var(--muted)}
code{font:0.85em ui-monospace,Menlo,monospace;background:rgba(127,127,127,.14);padding:1px 4px;border-radius:4px}
pre{white-space:pre-wrap;background:rgba(127,127,127,.12);padding:var(--s2);border-radius:6px;font:13px/1.45 ui-monospace,Menlo,monospace}
a{color:var(--brown)} p{margin:0 0 var(--s2)} p:last-child{margin-bottom:0} ul{margin:var(--s1) 0 var(--s2)}
h4{font:600 15px system-ui,sans-serif;margin:var(--s3) 0 var(--s1)}
footer{padding:var(--s6) 0;font:13px system-ui,sans-serif;color:var(--muted)}
@media (max-width:600px){body{font-size:16px}.you,.board{max-width:100%}h1{font-size:24px}nav .days{flex-basis:100%}}
"""

JS = """<script>{document.querySelectorAll('button[data-open]').forEach(b=>b.addEventListener('click',()=>{
const o=b.dataset.open==='1';document.querySelectorAll('main details').forEach(d=>{d.open=o})}))}</script>"""

def page(items):
    T = title()
    blocks = turns(items)
    out, toc, day, k = [], [], None, 0
    for b in blocks:
        ts = b[1]["ts"] if b[0] == "turn" else b[1]
        dd = local_time(ts)[:15] if ts else None
        if dd and dd != day:
            day = dd; k += 1
            out.append(f'<h2 id="d{k}">{esc(dd)}</h2>'); toc.append(f'<a href="#d{k}">{esc(dd[:10])}</a>')
        if b[0] == "summary":
            out.append(f'<details class="summary"><summary>{CHEV}Context summary, written when the conversation was compacted {tm(b[1])}</summary><div class="txt">{b[2]}</div></details>')
        else:
            out.append(render_turn(b[1]))
    n_you = sum(1 for i in items if i[0] in ("you", "queued"))
    n_board = sum(1 for i in items if i[0] == "board")
    n_reply = sum(1 for b in blocks if b[0] == "turn" and any(e[0] == "claude" for e in b[1]["events"]))
    counts = plural(n_you, "message") + " from you" + (f" · {plural(n_board, 'board note')}" if n_board else "") + f" · {plural(n_reply, 'reply')} from Claude".replace("replys", "replies")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(T)} · chat archive</title><style>{CSS}</style></head><body><div class="wrap">
<header class="top"><h1>{esc(T)}</h1>
<div class="sub">Full chat archive · {counts} · built {datetime.now().strftime('%d %b %Y, %H:%M')} from the session transcript.</div>
<div class="how">Each exchange shows your message, then Claude's final reply. Claude's steps, in-between updates and automatic messages are folded under "Claude's working". Re-run the chat-archive skill to update this page.</div></header>
<nav class="bar" aria-label="Days"><div class="days">{''.join(toc)}</div><div class="acts"><button type="button" data-open="1">Expand all</button><button type="button" data-open="0">Collapse all</button></div></nav>
<main>{''.join(out)}</main>
<footer>End of the archive.</footer>
</div>{JS}</body></html>"""

if __name__ == "__main__":
    items = dedupe(build())
    T = re.sub(r"[^\w\- ]+", "", title()).strip() or "session"
    out = HERE / f"{T} - chat archive.html"
    out.write_text(page(items), encoding="utf-8")
    raw = HERE / "raw"; raw.mkdir(exist_ok=True)
    gz = raw / f"{SESSION}.jsonl.gz"
    with open(SRC, "rb") as fi, gzip.open(gz, "wb", compresslevel=6) as fo: shutil.copyfileobj(fi, fo)
    print(out, f"{out.stat().st_size/1e6:.1f} MB ·", sum(1 for i in items if i[0] in ("you", "queued")), "messages from you ·", gz.name, f"{gz.stat().st_size/1e6:.0f} MB")
