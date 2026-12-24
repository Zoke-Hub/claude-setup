"""PreToolUse hook (Bash, PowerShell): a command that deletes renders for good is blocked (exit 2). The rule it keeps:
never delete renders, previews or preview stills (house note keep-every-render.md). A render is anything in a "Render" or
"Renders" folder, a RENDERS.md, or a numbered media file (r01_name.mp4). Reading, copying, moving and sending to the
Recycle Bin pass, and so does anything in a temp folder. It reads the command's text, so it stops slips, not every way
a script could delete a file. Any error lets the command through."""
import json
import re
import sys

RENDER = re.compile(r"(^|/)renders?(/|$)|(^|/)renders\.md$|(^|/)r\d{2,}[a-z]?_[^/]*(\.(png|jpe?g|webp|gif|mp4|mov|webm|mkv|avi|wav|mp3|html)|\*)$", re.I)
TEMP = re.compile(r"(^|/)(tmp|temp|scratchpad)(/|$)|\$\{?(env:)?(tmp|temp|tmpdir)\b", re.I)
DELETE = {"rm", "rmdir", "unlink", "shred", "del", "erase", "rd", "ri", "remove-item"}
PREFIX = {"sudo", "command", "env", "time", "nohup", "xargs", "then", "do", "else", "&", "{", "("}
CODE_DELETE = re.compile(r"\b(os\.(remove|unlink|rmdir)|shutil\.rmtree|rmtree|fs\w*\.(rm|unlink|rmdir)(Sync)?|(rm|unlink|rmdir)Sync)\s*\(|\.unlink\(|\[(System\.)?IO\.(File|Directory)\]::Delete|\.Delete\(\)", re.I)
INTERPRETER = re.compile(r"\b(python[\d.]*|py|node|deno|bun|ruby|perl|bash|sh|pwsh|powershell)(\.exe)?\b", re.I)
HEREDOC = re.compile(r"^(?P<line>[^\n]*<<-?\s*(['\"]?)(?P<end>\w+)\2[^\n]*)\n(?P<body>.*?)^\s*(?P=end)[ \t]*$", re.S | re.M)
WORD = re.compile(r"\"[^\"]*\"|'[^']*'|[^\s\"']+")


def words(part):
    """the words of one command, quotes taken off, adjoining pieces joined"""
    out, last = [], -1
    for m in WORD.finditer(part):
        w = m.group().strip("\"'")
        if m.start() == last and out: out[-1] += w
        else: out.append(w)
        last = m.end()
    return [w.replace("\\", "/") for w in out]


def split(cmd):
    """the separate commands, cut at ; & | and line ends outside quotes"""
    parts, cur, q = [], "", ""
    for c in cmd:
        if q: q = "" if c == q else q
        elif c in "\"'": q = c
        elif c in ";|&\n": parts.append(cur); cur = ""; continue
        cur += c
    return parts + [cur]


def is_render(path, cwd):
    whole = path if re.match(r"^(/|~|\$|[A-Za-z]:)", path) else cwd.rstrip("/") + "/" + path
    return bool(RENDER.search(whole)) and not TEMP.search(whole)


def blocked(cmd, cwd=""):
    """the render this command would delete, else None"""
    cwd, code = cwd.replace("\\", "/"), []

    def body(m):                                               # a heredoc is text, unless a program runs it
        if INTERPRETER.search(m["line"]): code.append(m["body"])
        return m["line"]
    shell = HEREDOC.sub(body, cmd)
    code += [m.group(2) for m in re.finditer(r"\s-(?:c|e|Command)\s+([\"'])(.*?)\1", shell, re.S)]
    if "[" in shell: code.append(re.sub(r"(?m)^\s*(git|echo|printf)\b.*$", "", shell))
    for text in code:
        if CODE_DELETE.search(text):
            for s in re.findall(r"[\"']([^\"'\n]+)[\"']", text):
                if is_render(re.sub(r"/+", "/", s.replace("\\", "/")), ""): return s
    for part in split(shell):
        w = words(part)
        while w and (w[0].lower() in PREFIX or re.match(r"^\w+=", w[0])): w.pop(0)
        if not w: continue
        prog = re.sub(r"\.exe$", "", w[0].split("/")[-1].lower())
        if prog in ("cd", "pushd", "set-location", "sl") and len(w) > 1:
            cwd = w[-1] if re.match(r"^(/|~|\$|[A-Za-z]:)", w[-1]) else cwd.rstrip("/") + "/" + w[-1]
        elif prog in DELETE or prog == "find" and ("-delete" in w or "rm" in w):
            args = [x for x in w[1:] if not x.startswith("-")]
            if prog == "find": args = args[:1] if any(is_render(a, cwd) for a in args[:1]) else [a for a in args if RENDER.search(a)]
            for a in args:
                for one in a.split(","):
                    if one and is_render(one, cwd): return one
        elif prog in ("get-childitem", "gci", "ls", "dir", "find") and re.search(r"\|\s*(xargs\s+(-\S+\s+)*)?(remove-item|ri|rm|del)\b", shell, re.I):
            for a in w[1:]:
                if not a.startswith("-") and is_render(a, cwd): return a
    return None


if __name__ == "__main__":
    try:
        d = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
        hit = blocked((d.get("tool_input") or {}).get("command") or "", d.get("cwd") or "")
    except Exception:
        sys.exit(0)
    if hit:
        sys.stderr.write(f"Blocked: this would delete a render for good ({hit}). Every render and preview is kept: give the new one the next number, "
                         "or move the old one to a Backup folder. If the user asked for it to go, send it to the Recycle Bin or Trash instead.\n")
        sys.exit(2)
