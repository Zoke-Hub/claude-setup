#!/usr/bin/env python3
"""Find a browser that can draw a page without a window: Chrome, Edge, Brave or Chromium, or a private copy that a tool keeps for itself.
Prints its program file (exit 1 when there is none). `--ensure` first gets HyperFrames' private copy where nothing is found (needs Node).
Standard library only, Python 3.9 or newer. The same file sits in every skill that draws pages; the setup pack's tests keep them alike."""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# the browser list (one list everywhere: the setup pack's tests/test_browsers.py compares every copy)
BROWSERS = (("Google Chrome", "Google/Chrome/Application/chrome.exe"), ("Microsoft Edge", "Microsoft/Edge/Application/msedge.exe"),
            ("Brave Browser", "BraveSoftware/Brave-Browser/Application/brave.exe"), ("Chromium", "Chromium/Application/chrome.exe"))
BROWSER_COMMANDS = ("google-chrome", "google-chrome-stable", "microsoft-edge", "microsoft-edge-stable", "brave-browser", "chromium", "chromium-browser")
BROWSER_COPIES = (".cache/hyperframes/chrome", ".cache/puppeteer", ".cache/ms-playwright", "Library/Caches/ms-playwright", "AppData/Local/ms-playwright")

def find_browser():
    """the program file of a browser for drawing without a window, or '': named in CHROME, an installed one, then a tool's private copy"""
    home = Path.home()
    named = os.environ.get("CHROME") or os.environ.get("CHROMIUM_PATH") or ""
    if named and Path(named).is_file(): return named
    if sys.platform == "darwin":
        spots = [top / "Applications" / f"{app}.app/Contents/MacOS/{app}" for app, _ in BROWSERS for top in (Path("/"), home)]
    else:
        tops = [os.environ[k] for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA") if os.environ.get(k)]
        spots = [Path(top) / exe for _, exe in BROWSERS for top in tops]
    for p in spots:
        if p.is_file(): return str(p)
    for c in BROWSER_COMMANDS:
        if shutil.which(c): return shutil.which(c)
    number = lambda p: [int(x) for x in re.findall(r"\d+", str(p))]
    for folder in BROWSER_COPIES:
        for name in ("chrome-headless-shell", "chrome-headless-shell.exe", "headless_shell", "Google Chrome for Testing", "Chromium", "chrome", "chrome.exe"):
            found = sorted((p for p in (home / folder).rglob(name) if p.is_file() and os.access(p, os.X_OK)), key=number)
            if found: return str(found[-1])
    return ""
# end of the browser list

def ensure():
    """a browser that is here already, else HyperFrames' private copy (kept in its own cache, never in Applications)"""
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not find_browser() and npx:
        subprocess.run([npx, "--yes", "hyperframes", "browser", "ensure"], stdout=sys.stderr, timeout=900, cwd=str(Path.home()))
    return find_browser()


NONE = "no browser found for drawing pages. Get a private copy (nothing is added to Applications): npx --yes hyperframes browser ensure"

if __name__ == "__main__":
    hit = ensure() if "--ensure" in sys.argv[1:] else find_browser()
    print(hit or NONE, file=sys.stdout if hit else sys.stderr)
    sys.exit(0 if hit else 1)
