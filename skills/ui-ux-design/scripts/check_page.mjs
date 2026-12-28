#!/usr/bin/env node
// Holds: one call that shows a page at several widths, light and dark, and measures what can be measured on it.
// Needs: Node 22+, Chrome, Edge, Brave, Chromium or a private copy (run without a window); headless_browser.mjs and page_measure.js beside it.
// Gives: rNN_sheet*.png (all views), rNN_<view>.png (full page), rNN_measured.json, and the faults in the terminal.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { openBrowser, sleep } from "./headless_browser.mjs";

const HELP = `check_page.mjs <page.html or http address> --out <folder> [options]

  --widths 1280,390,320   window widths in px (default). 640 is the same as 1280 at 200 % zoom.
  --height 800            window height (default 800, phones 844)
  --dark media            how the page turns dark: media (the system setting, default), none,
                          or what to put on <html>: data-theme=dark or .dark
  --do "click:#menu"      before measuring, in order, can be given again: click:<css>, hover:<css>, focus:<css>,
                          type:<css>=<text>, key:<Escape|Enter|Tab|ArrowDown>, wait:<ms>, js:<code>
  --mouse                 a narrow window here is a panel on a computer, not a phone
  --also "?state=empty"   the same page in another state (its ?query or #hash), or another page; can be given again.
                          One sheet for all, and controls that move between states are named
  --only "<css>"          stills of one element (a panel, a dialog); the measuring stays on the whole page
  --longer                every word text grows as a translation would; shows what stops fitting
  --quick                 faults only, no stills
  --name <word>           added to the file names

Prints faults first, then things to look at, then what the page uses. Nothing is overwritten: each run takes the next rNN.`;

const stop = (text) => { console.error(text); process.exit(1); };
const args = process.argv.slice(2);
if (!args.length || args.includes("--help") || args.includes("-h")) { console.log(HELP); process.exit(args.length ? 0 : 1); }
const o = { widths: "1280,390,320", dark: "media", do: [], also: [] };
let target;
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (!a.startsWith("--")) { if (target) stop(`Two pages given (${target}, ${a}); one at a time.`); target = a; continue; }
  const k = a.slice(2);
  if (["quick", "longer", "mouse"].includes(k)) o[k] = true;
  else if (["out", "widths", "height", "dark", "only", "name", "do", "also"].includes(k)) {
    const v = args[++i]; if (v === undefined) stop(`${a} needs a value; see --help.`);
    if (k === "do" || k === "also") o[k].push(v); else o[k] = v;
  } else stop(`${a} is not an option; see --help.`);
}
if (!target) stop("Name the page: a file or an http address.");
const address = (target) => {
  if (/^https?:\/\//i.test(target)) return target;
  const [file, tail = ""] = target.replace(/^file:\/+/i, (m) => (process.platform === "win32" ? "" : "/")).split(/(?=[?#])(.*)/s);
  if (!fs.existsSync(file)) stop(`There is no page at ${file}.`);
  return pathToFileURL(path.resolve(file)).href + tail;
};
const states = [["", address(target)]];
for (const a of o.also) {
  const word = a.replace(/^.*[=\/\\]/, "").replace(/[^\w-]+/g, "-").replace(/^-|-$/g, "") || `state${states.length + 1}`;
  let name = word;
  for (let n = 2; states.some(([s]) => s === name); n++) name = `${word}-${n}`;
  states.push([name, /^[?#]/.test(a) ? address(target.replace(/[?#].*$/s, "") + a) : address(a)]);
}
const widths = o.widths.split(",").map(Number);
if (widths.some((w) => !(w >= 200 && w <= 4000))) stop(`--widths takes numbers from 200 to 4000, like 1280,390; got "${o.widths}".`);
if (!o.out && !o.quick) stop("Say where the stills go: --out <folder> (or --quick for the faults alone).");

const steps = o.do.map((s) => { const m = s.match(/^(click|hover|focus|type|key|wait|js):(.*)$/s); if (!m) stop(`--do "${s}" is not a step; see --help.`); return [m[1], m[2]]; });
const measure = fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), "page_measure.js"), "utf8");
const out = o.out && path.resolve(o.out);
let round = "";
if (out) {
  fs.mkdirSync(out, { recursive: true });
  const last = Math.max(0, ...fs.readdirSync(out).map((f) => +(f.match(/^r(\d+)_/)?.[1] || 0)));
  round = `r${String(last + 1).padStart(2, "0")}_${o.name ? o.name.replace(/[^\w-]+/g, "-") + "_" : ""}`;
}

const LONGER = `(() => { const w = document.createTreeWalker(document.body, 4), t = []; while (w.nextNode()) t.push(w.currentNode);
  for (const n of t) { const s = n.data.trim(); if (!/\\p{L}{2}/u.test(s) || n.parentElement.closest("script, style, noscript, svg, code, pre, textarea")) continue;
    const add = Math.ceil(s.length * (s.length <= 10 ? 1 : s.length <= 20 ? 0.7 : s.length <= 50 ? 0.5 : 0.3)); let x = ""; const words = s.split(/\\s+/).filter((q) => /\\p{L}{2}/u.test(q));
    for (let i = 0; x.length < add; i++) x += " " + words[i % words.length]; n.data = n.data.replace(s, s + x); } })()`;

async function act(page, [what, arg]) {
  const spot = async (css) => {
    const r = await page.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(css)}); if (!e) return null; e.scrollIntoView({ block: "center", behavior: "instant" }); const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
    if (!r) throw new Error(`--do ${what}: nothing on the page matches ${css}`);
    return r;
  };
  const mouse = (type, x, y, more = {}) => page.send("Input.dispatchMouseEvent", { type, x, y, ...more });
  if (what === "wait") return sleep(+arg || 300);
  if (what === "js") await page.evaluate(arg);
  else if (what === "key") {
    const codes = { Escape: 27, Enter: 13, Tab: 9, ArrowDown: 40, ArrowUp: 38, ArrowLeft: 37, ArrowRight: 39 };
    for (const type of ["keyDown", "keyUp"]) await page.send("Input.dispatchKeyEvent", { type, key: arg, code: arg, windowsVirtualKeyCode: codes[arg] || 0, ...(arg === "Enter" && type === "keyDown" ? { text: "\r" } : {}) });
  } else {
    const css = what === "type" ? arg.split("=")[0] : arg, [x, y] = await spot(css);
    if (what === "focus" || what === "type") await page.evaluate(`document.querySelector(${JSON.stringify(css)}).focus()`);
    if (what === "type") await page.send("Input.insertText", { text: arg.slice(css.length + 1) });
    if (what === "hover" || what === "click") await mouse("mouseMoved", x, y);
    if (what === "click") for (const type of ["mousePressed", "mouseReleased"]) await mouse(type, x, y, { button: "left", clickCount: 1 });
  }
  await sleep(350);
}

const views = [];
let errors = [];
const browser = await openBrowser().catch((e) => stop(`The browser would not start: ${e.message}.`));
try {
  const light = {};
  for (const [state, url] of states)
  for (const scheme of o.dark === "none" ? ["light"] : ["light", "dark"]) {
    for (const width of widths) {
      if (scheme === "dark" && (width < 360 && widths.length > 1 || light.same)) continue;
      const page = await browser.page(), phone = width < 768 && !o.mouse, height = +o.height || (phone ? 844 : 800);
      await page.send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: phone });
      if (phone) await page.send("Emulation.setTouchEmulationEnabled", { enabled: true });
      await page.send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme === "dark" && o.dark === "media" ? "dark" : "light" }] });
      await page.goto(url);
      if (scheme === "dark" && o.dark !== "media") {
        const [k, v] = o.dark.split("=");
        await page.evaluate(o.dark.startsWith(".") ? `document.documentElement.classList.add(${JSON.stringify(o.dark.slice(1))})` : `document.documentElement.setAttribute(${JSON.stringify(k)}, ${JSON.stringify(v || "")})`);
        await sleep(350);
      }
      for (const s of steps) await act(page, s);
      if (o.longer) await page.evaluate(LONGER);
      const structure = !views.some((v) => v.state === state) && !o.longer;
      if (structure) await act(page, ["key", "Shift"]); // the page now counts as used by keyboard, so :focus-visible answers
      const m = await page.evaluate(`${measure}\nmeasurePage({ touch: ${phone}, structure: ${structure} })`);
      const view = { name: `${state ? state + "_" : ""}${width}_${scheme}`, state, width, scheme, ...m };
      if (scheme === "light") light[state + width] = m.paint;
      else if (!state && m.paint === light[width]) { light.same = true; await page.close(); continue; }
      if (!o.quick) {
        let clip = { width: Math.min(width, 4000), height: Math.min(m.height, 8000) };
        if (o.only) {
          const r = await page.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(o.only)}); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left + scrollX, y: r.top + scrollY, width: r.width, height: r.height }; })()`);
          if (!r || !r.width || !r.height) throw new Error(`--only: nothing to see at ${o.only}`);
          clip = r;
        }
        view.file = path.join(out, `${round}${view.name}${o.longer ? "_longer" : ""}.png`);
        view.size = [Math.round(clip.width), Math.round(clip.height)];
        await page.shot(view.file, clip);
      }
      errors.push(...page.errors);
      views.push(view); await page.close();
    }
  }

  // ---- the views side by side, at a size read in one look
  const sheets = [];
  if (!o.quick) {
    const rows = []; let row = [];
    for (const v of views) { if (row.length && row.reduce((s, x) => s + x.size[0], 0) + v.size[0] > 2600) { rows.push(row); row = []; } row.push(v); }
    rows.push(row);
    for (const [i, r] of rows.entries()) {
      const PAD = 20, total = r.reduce((s, v) => s + v.size[0], 0), k = Math.min(1, (1560 - PAD * (r.length + 1)) / total);
      const tall = Math.min(1500, Math.ceil(Math.max(...r.map((v) => v.size[1] * k)))), wide = Math.ceil(total * k + PAD * (r.length + 1)), page = await browser.page();
      const html = `<body style="margin:0;background:#8a8f98;font:14px system-ui;color:#fff;display:flex;gap:${PAD}px;padding:12px ${PAD}px;align-items:flex-start">${r.map((v) => `<div style="width:${v.size[0] * k}px;flex:none"><div style="height:24px;white-space:nowrap">${v.state} ${v.width} px ${v.scheme}${v.size[1] * k > tall + 1 ? ", cut below" : ""}</div><div style="height:${Math.min(tall, v.size[1] * k)}px;overflow:hidden"><img src="${pathToFileURL(v.file).href}" style="width:100%;display:block"></div></div>`).join("")}`;
      const tmp = path.join(out, `.sheet_${process.pid}_${i}.html`), file = path.join(out, `${round}sheet${o.longer ? "_longer" : ""}${rows.length > 1 ? i + 1 : ""}.png`);
      fs.writeFileSync(tmp, `<!doctype html><meta charset="utf-8">${html}`);
      try {
        await page.send("Emulation.setDeviceMetricsOverride", { width: wide, height: tall + 48, deviceScaleFactor: 1, mobile: false });
        await page.goto(pathToFileURL(tmp).href, 100);
        await page.shot(file);
      } finally { fs.rmSync(tmp, { force: true }); }
      sheets.push(file);
    }
  }

  // ---- the report: one line per fault, with the views it was seen in
  const merged = new Map();
  for (const v of views) for (const f of v.found) {
    if (o.longer && !/sideways|cut off|spills|shortened|on top|control heights|squashed|tight/.test(f.kind)) continue; // only what longer words can change
    const key = `${f.kind}|${f.where}|${f.say.replace(/\d+(\.\d+)?/g, "#")}`;
    if (!merged.has(key)) merged.set(key, { ...f, views: [], times: 0 });
    const m = merged.get(key); if (!m.views.includes(v.name)) m.views.push(v.name);
    if (m.views[0] === v.name) m.times++;
  }
  for (const v of views.filter((x) => x.state && x.scheme === "light" && !o.do.length)) {
    const first = views.find((x) => !x.state && x.width === v.width && x.scheme === "light");
    for (const [id, name, x, y] of v.places) {
      const was = first?.places.find((p) => p[0] === id); if (!was || /^\/|^$/.test(id)) continue;
      const by = Math.max(Math.abs(was[2] - x), Math.abs(was[3] - y));
      if (by > 2 && by < 80) merged.set(`moves|${id}|${v.name}`, { kind: "moves between states", where: name, say: `${by} px from where it is in the first state`, note: true, once: false, views: [v.name], times: 1 });
    }
  }
  const listed = [...merged.values()], every = views.length;
  const print = (note, title) => {
    const some = listed.filter((f) => f.note === note); if (!some.length) { if (!note) console.log("\nFAULTS: none measured."); return; }
    console.log(`\n${title} (${some.length})`);
    for (const kind of [...new Set(some.map((f) => f.kind))]) {
      const of = some.filter((f) => f.kind === kind), show = of.slice(0, 10);
      console.log(`${kind}${of.length > 1 ? ` (${of.length})` : ""}`);
      for (const f of show) console.log(`  ${f.where}${f.times > 1 ? ` (${f.times} of them)` : ""}: ${f.say}${f.once || f.views.length === every ? "" : `  [${f.views.join(", ")}]`}`);
      if (of.length > show.length) console.log(`  and ${of.length - show.length} more${out ? " in the json" : ""}`);
    }
  };
  console.log(`${target}: ${views.map((v) => `${v.name} (${v.height} px high)`).join(", ")}${light.same ? "; no dark look (dark is the same as light)" : ""}`);
  print(false, "FAULTS");
  print(true, "TO LOOK AT, may be meant");
  errors = [...new Set(errors)];
  if (errors.length) console.log(`\nERRORS on the page (${errors.length})\n  ${errors.slice(0, 5).join("\n  ")}`);
  const f = views[0].facts;
  console.log(`\nIN USE at ${views[0].width} px`);
  for (const [k, v] of Object.entries(f)) if (Array.isArray(v) ? v.length : v) console.log(`  ${k}: ${Array.isArray(v) ? v.slice(0, 16).join(", ") : v}`);
  if (views[0].unmeasured) console.log(`  not measured: contrast of ${views[0].unmeasured} text(s) over a picture; judge them on the still`);
  if (out) {
    const json = path.join(out, `${round}measured${o.longer ? "_longer" : ""}.json`);
    fs.writeFileSync(json, JSON.stringify({ page: target, views: views.map(({ paint, found, places, ...v }) => v), found: listed, errors }, null, 1), { flag: "wx" });
    console.log(`\nLook at: ${sheets.join("  ") || "(no stills)"}\nFull stills and ${path.basename(json)} are beside it.`);
  }
} catch (e) {
  console.error(`Stopped: ${e.message.split("\n")[0]}.`); process.exitCode = 1;
} finally { await browser.close(); }
