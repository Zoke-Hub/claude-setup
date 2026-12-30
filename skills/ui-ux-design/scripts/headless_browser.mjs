// Holds: starting Chrome or Edge without a window and talking to it (used by check_page.mjs).
// Needs: Node 22 or newer, and Chrome, Edge, Brave, Chromium or a chrome-headless-shell; set CHROME to name one.
// Gives: openBrowser() -> { page(): { send, evaluate, goto, shot, close }, close() }.
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
/** At most this long for something; the clock left over does not keep the program open. */
const within = (ms, promise) => Promise.race([promise, new Promise((r) => setTimeout(r, ms).unref())]);

function shellIn(folder, depth = 4) {
  let names = [];
  try { names = fs.readdirSync(folder, { withFileTypes: true }); } catch { return null; }
  names.sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));          // the newest version last
  for (const n of names) if (n.isFile() && /^(chrome-headless-shell|headless_shell)(\.exe)?$/.test(n.name)) return path.join(folder, n.name);
  if (depth) for (const n of names.reverse()) if (n.isDirectory()) { const f = shellIn(path.join(folder, n.name), depth - 1); if (f) return f; }
  return null;
}

// The browser list (one list everywhere: the setup pack's tests/test_browsers.py compares every copy).
const BROWSERS = [["Google Chrome", "Google/Chrome/Application/chrome.exe"], ["Microsoft Edge", "Microsoft/Edge/Application/msedge.exe"],
  ["Brave Browser", "BraveSoftware/Brave-Browser/Application/brave.exe"], ["Chromium", "Chromium/Application/chrome.exe"]];
const BROWSER_COMMANDS = ["google-chrome", "google-chrome-stable", "microsoft-edge", "microsoft-edge-stable", "brave-browser", "chromium", "chromium-browser"];
const BROWSER_COPIES = [".cache/hyperframes/chrome", ".cache/puppeteer", ".cache/ms-playwright", "Library/Caches/ms-playwright", "AppData/Local/ms-playwright"];

/** A headless-only build first: it can never show a window or an Alt+Tab entry. */
export function findBrowser() {
  const home = os.homedir(), env = process.env;
  if (env.CHROME) {
    if (fs.existsSync(env.CHROME)) return env.CHROME;
    throw new Error(`CHROME names a file that isn't there: ${env.CHROME}`);
  }
  for (const f of BROWSER_COPIES) {
    const found = shellIn(path.join(home, f));
    if (found) return found;
  }
  const spots = [];
  for (const base of [env.ProgramFiles, env["ProgramFiles(x86)"], env.LOCALAPPDATA]) {
    if (base) for (const [, exe] of BROWSERS) spots.push(path.join(base, exe));
  }
  for (const [app] of BROWSERS) {
    for (const root of ["/", home]) spots.push(path.join(root, "Applications", `${app}.app`, "Contents/MacOS", app));
  }
  for (const dir of (env.PATH || "").split(path.delimiter)) {
    for (const n of BROWSER_COMMANDS) spots.push(path.join(dir, n));
  }
  const hit = spots.find((s) => fs.existsSync(s));
  if (!hit) throw new Error("no browser found for drawing pages. Get a private copy: npx --yes hyperframes browser ensure");
  return hit;
}

export async function openBrowser() {
  if (typeof WebSocket === "undefined") throw new Error("this needs Node 22 or newer (it has WebSocket built in)");
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "check-page-"));
  const child = spawn(findBrowser(), ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run", "--disable-sync",
    "--mute-audio", "--hide-scrollbars", "--disable-gpu", "--allow-file-access-from-files", "about:blank"], { stdio: ["ignore", "ignore", "pipe"], windowsHide: true });
  const address = await new Promise((ok, no) => {
    let text = "";
    const timer = setTimeout(() => no(new Error("the browser did not start within 30 seconds")), 30000);
    child.stderr.on("data", (d) => { text += d; const m = text.match(/DevTools listening on (ws:\S+)/); if (m) { clearTimeout(timer); ok(m[1]); } });
    child.on("error", (e) => { clearTimeout(timer); no(e); });
    child.on("exit", () => { clearTimeout(timer); no(new Error("the browser closed while starting")); });
  }).catch((e) => {                                   // nothing left behind: neither the browser nor its folder
    child.kill();
    try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { /* still held: the system clears it */ }
    throw e;
  });
  const ws = new WebSocket(address);
  await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = () => no(new Error("could not talk to the browser")); });
  let last = 0;
  const waiting = new Map(), listeners = new Map();
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && waiting.has(m.id)) {
      const w = waiting.get(m.id); waiting.delete(m.id);
      if (m.error) w.no(new Error(m.error.message)); else w.ok(m.result);
    } else for (const f of listeners.get(m.sessionId) || []) f(m);
  };
  const send = (method, params = {}, sessionId) => new Promise((ok, no) => {
    const id = ++last;
    const timer = setTimeout(() => { waiting.delete(id); no(new Error(`the page did not answer (${method})`)); }, 60000); timer.unref();
    waiting.set(id, { ok: (v) => { clearTimeout(timer); ok(v); }, no: (e) => { clearTimeout(timer); no(e); } });
    ws.send(JSON.stringify({ id, method, params, sessionId }));
  });

  async function page() {
    const { targetId } = await send("Target.createTarget", { url: "about:blank" });
    const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
    const errors = [], heard = [];
    listeners.set(sessionId, [(m) => {
      heard.forEach((f) => f(m));
      if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description?.split("\n")[0] || m.params.exceptionDetails.text);
      if (m.method === "Log.entryAdded" && m.params.entry.level === "error") errors.push(`${m.params.entry.text} ${m.params.entry.url || ""}`.trim());
    }]);
    const say = (method, params) => send(method, params, sessionId);
    for (const d of ["Page", "Runtime", "Log"]) await say(`${d}.enable`);
    await say("Emulation.setFocusEmulationEnabled", { enabled: true }); // focus styles show although no window has the focus
    const p = {
      send: say, errors,
      async evaluate(code) {
        const r = await say("Runtime.evaluate", { expression: code, awaitPromise: true, returnByValue: true, userGesture: true });
        if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
        return r.result.value;
      },
      async goto(url, wait = 400) {
        const loaded = new Promise((ok) => heard.push((m) => m.method === "Page.loadEventFired" && ok()));
        const r = await say("Page.navigate", { url });
        if (r.errorText) throw new Error(`the page did not open (${r.errorText}): ${url}`);
        await within(20000, loaded);
        await p.evaluate("document.fonts.ready.then(() => 1)");
        await sleep(wait);
      },
      async shot(file, clip) {
        const r = await say("Page.captureScreenshot", { format: "png", captureBeyondViewport: !!clip, ...(clip ? { clip: { x: 0, y: 0, scale: 1, ...clip } } : {}) });
        fs.writeFileSync(file, Buffer.from(r.data, "base64"), { flag: "wx" });
      },
      close: () => send("Target.closeTarget", { targetId }),
    };
    return p;
  }

  async function close() {
    try { await within(800, send("Browser.close")); } catch { /* already gone */ }
    ws.close();
    if (child.exitCode === null) { await within(800, new Promise((r) => child.on("exit", r))); child.kill(); }
    for (let i = 0; i < 5; i++) { try { fs.rmSync(profile, { recursive: true, force: true }); break; } catch { await sleep(300); } }
  }
  return { page, close };
}
