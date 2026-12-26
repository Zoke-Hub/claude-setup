# Holds: frames of an After Effects comp at chosen moments, saved as PNGs and waited for (AE's script ends before they're written).
# Needs: After Effects open with the project, and "Allow Scripts to Write Files" on. Runs through ae_run.sh / ae_run.ps1.
# Gives: <out folder>/rNN_<comp>_f<frame>.png (rNN_comp_… without --comp), their paths printed; nothing overwritten, nothing changed in the project.
"""ae_frames.py <out folder> --at 0 1.2 4.4 [--comp "Main"] [--timeout 120]

Without --comp: the comp that is open in After Effects. Times are seconds, put on the comp's nearest frame.
On AE_NOT_OPEN, AE_BUSY or AE_TIMEOUT, stop and tell the person what it says: AE is most likely waiting on a dialog."""
import argparse, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def whole(f):
    """the PNG is there and finished: its closing chunk is written"""
    try:
        with open(f, "rb") as h: h.seek(-12, 2); return h.read()[4:8] == b"IEND"
    except OSError: return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out"); ap.add_argument("--at", type=float, nargs="+", required=True); ap.add_argument("--comp", default="")
    ap.add_argument("--timeout", type=int, default=120); ap.add_argument("--runner", nargs="+", help=argparse.SUPPRESS)
    a = ap.parse_args(); out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    used = [int(m[1]) for f in out.iterdir() if (m := re.match(r"r(\d+)_", f.name))]
    tag = f"r{max(used, default=0) + 1:02d}_" + (re.sub(r"[^\w-]+", "-", a.comp).strip("-") or "comp")
    fd, cfg = tempfile.mkstemp(suffix=".json"); os.close(fd)
    Path(cfg).write_text(json.dumps({"comp": a.comp, "times": a.at, "out": out.as_posix(), "tag": tag}), encoding="utf-8")
    run = a.runner or (["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "ae_run.ps1")] if os.name == "nt" else ["/bin/zsh", str(HERE / "ae_run.sh")])
    p = subprocess.run([*run, str(HERE / "ae_frames.jsx"), "--timeout", str(a.timeout), "--set", f"__CONFIG='{Path(cfg).as_posix()}'"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    os.remove(cfg); lines = p.stdout.splitlines()
    for l in lines:
        if not l.startswith(("FRAME ", "FINISHED")): print(l)
    if p.returncode: print(p.stderr.strip()[:400], file=sys.stderr); sys.exit(p.returncode)
    want = [out / l[6:].strip() for l in lines if l.startswith("FRAME ")]; until = time.time() + a.timeout; seen = -1
    while (done := sum(map(whole, want))) < len(want) and time.time() < until:
        if done != seen: print(f"{done}/{len(want)} frames", flush=True); seen = done
        time.sleep(0.5)
    for f in want: print(f if whole(f) else f"NOT WRITTEN: {f}")
    sys.exit(0 if want and all(map(whole, want)) else 1)


if __name__ == "__main__": main()
