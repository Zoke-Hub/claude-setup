// Holds: measurePage(), the measurements check_page.mjs runs inside the page. Plain browser code, nothing imported.
// Needs: the page loaded and laid out; { touch, structure } in the options.
// Gives: { found: [{ kind, where, say, note }], facts: { sizes, fonts, weights, spacing, radii, ... } }.
/* eslint-disable no-unused-vars */
async function measurePage({ touch = false, structure = false } = {}) {
  const found = [], W = innerWidth;
  let once = false; // true while what is measured is the same at every size
  const add = (kind, el, say, note = false) => found.push({ kind, where: typeof el === "string" ? el : name(el), say, note, once });
  const round = (n) => Math.round(n * 10) / 10;
  const css = (() => { const m = new Map(); return (e) => { if (!m.has(e)) m.set(e, getComputedStyle(e)); return m.get(e); }; })();

  function name(el) {
    const own = (e) => e.id ? `#${e.id}` : e.tagName.toLowerCase() + (e.classList.length ? "." + [...e.classList].slice(0, 2).join(".") : "");
    let s = own(el);
    if (!el.id && !el.classList.length && el.parentElement && el.parentElement !== document.body) s = `${own(el.parentElement)} > ${s}`;
    const t = (el.innerText || el.value || el.placeholder || el.alt || "").trim().replace(/\s+/g, " ");
    return t ? `${s} "${t.length > 32 ? t.slice(0, 31) + "…" : t}"` : s;
  }

  // ---- what is on the page
  const shown = (e) => {
    const r = e.getBoundingClientRect(), c = css(e);
    if (r.width < 2 || r.height < 2 || c.visibility !== "visible") return false;
    if (e.checkVisibility && !e.checkVisibility({ opacityProperty: true })) return false;
    return !(c.position === "absolute" && (c.clip !== "auto" || c.clipPath.startsWith("inset(50%")));
  };
  const all = [...document.body.querySelectorAll("*")].filter((e) => !e.closest("svg *, script, style, noscript, template") && shown(e));
  const ownText = (e) => [...e.childNodes].filter((n) => n.nodeType === 3 && n.data.trim());
  const texts = all.filter((e) => ownText(e).length && !["OPTION", "TITLE"].includes(e.tagName));
  const textRect = (e) => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); };

  // ---- colour
  const ctx = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d", { willReadFrequently: true });
  const seen = new Map();
  const rgba = (v) => {
    if (!seen.has(v)) { ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = "#000"; ctx.fillStyle = v; ctx.fillRect(0, 0, 1, 1); const d = ctx.getImageData(0, 0, 1, 1).data; seen.set(v, [d[0], d[1], d[2], d[3] / 255]); }
    return seen.get(v);
  };
  const over = (a, b) => [0, 1, 2].map((i) => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const hex = (c) => "#" + c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, "0")).join("");
  const canvasColour = () => { const d = css(document.documentElement), c = rgba(d.backgroundColor); return c[3] ? c : (/dark/.test(d.colorScheme) && matchMedia("(prefers-color-scheme: dark)").matches ? [18, 18, 18, 1] : [255, 255, 255, 1]); };

  /** The colours behind an element: one, several for a gradient, or null when a picture is there. */
  function behind(el, from = el) {
    const layers = [], box = el.getBoundingClientRect();
    let ends = null;
    for (let e = from; e; e = e.parentElement) {
      const c = css(e), bg = rgba(c.backgroundColor), img = c.backgroundImage;
      if (img !== "none" && img !== "") {
        const stops = /gradient/.test(img) && !/url\(/.test(img) ? img.match(/(?:rgba?|hsla?|oklch|oklab|color|lab|lch)\([^()]*\)|#[0-9a-f]{3,8}/gi) : null;
        if (!stops) return null;
        ends = stops.map(rgba); layers.push(ends);
        if (ends.every((s) => s[3] > 0.99)) break;
      }
      const r = e.getBoundingClientRect(), under = e === document.body || !(box.left > r.right || box.right < r.left || box.top > r.bottom || box.bottom < r.top);
      if (bg[3] > 0 && under) { layers.push([bg]); if (bg[3] > 0.99) break; }
    }
    let base = [canvasColour()];
    for (const l of layers.reverse()) base = l.flatMap((a) => base.map((b) => over(a, b))).slice(0, 16);
    return base;
  }
  const fade = (e) => { let o = 1; for (; e; e = e.parentElement) o *= +css(e).opacity; return o; };
  const off = (e) => e.closest("[disabled], [aria-disabled=true], [inert]");

  let unmeasured = 0;
  const contrastOf = (el, colour, label, need) => {
    const back = behind(el);
    if (!back) { unmeasured++; return; }
    const c = rgba(colour), a = c[3] * fade(el);
    const worst = back.map((b) => [ratio(over([c[0], c[1], c[2], a], b), b), b]).sort((x, y) => x[0] - y[0])[0];
    if (worst[0] < need) add("contrast", el, `${Math.floor(worst[0] * 100) / 100}:1, needs ${need}:1 (${hex(over([c[0], c[1], c[2], a], worst[1]))} on ${hex(worst[1])}${label})`);
  };
  for (const e of texts) {
    if (off(e)) continue;
    const c = css(e), px = parseFloat(c.fontSize), big = px >= 24 || (px >= 18.66 && +c.fontWeight >= 700);
    if (c.webkitTextFillColor !== c.color && rgba(c.webkitTextFillColor)[3] === 0) { unmeasured++; continue; }
    contrastOf(e, c.color, `, ${round(px)} px`, big ? 3 : 4.5);
  }
  const fields = all.filter((e) => e.matches("input:not([type=hidden], [type=checkbox], [type=radio], [type=range], [type=color], [type=file], [type=submit], [type=button], [type=image]), textarea, select"));
  for (const e of fields) {
    if (off(e)) continue;
    const c = css(e);
    if (e.value) contrastOf(e, c.color, ", typed text", 4.5);
    else if (e.placeholder) contrastOf(e, getComputedStyle(e, "::placeholder").color, ", placeholder", 4.5);
    const out = e.parentElement && behind(e, e.parentElement), inside = behind(e);
    if (out && inside && out.length === 1 && inside.length === 1) {
      const line = parseFloat(c.borderBottomWidth) > 0 && c.borderBottomStyle !== "none" ? over(rgba(c.borderBottomColor), out[0]) : null;
      const best = Math.max(ratio(inside[0], out[0]), line ? ratio(line, out[0]) : 1);
      if (best < 3 && c.boxShadow === "none") add("field edge", e, `the field's edge is ${Math.floor(best * 100) / 100}:1 against what is around it (3:1 marks a field clearly)`, true);
    }
  }

  // ---- what is not text but says something: bars, switches, buttons drawn by an outline, icons
  for (const e of document.body.querySelectorAll("progress, meter, [role=progressbar], [role=meter]")) {
    if (!shown(e)) continue;
    const track = rgba(css(e).backgroundColor)[3] > 0.02 ? e : [...e.querySelectorAll("*")].find((k) => rgba(css(k).backgroundColor)[3] > 0.02);
    const fill = track && [...track.querySelectorAll("*")].find((k) => rgba(css(k).backgroundColor)[3] > 0.02 && k.getBoundingClientRect().width > 0);
    if (!fill) { unmeasured++; continue; }
    const f = behind(fill), t = behind(track);
    if (f && t && ratio(f[0], t[0]) < 3) add("bar", e, `its filled part is ${Math.floor(ratio(f[0], t[0]) * 100) / 100}:1 against the rest, needs 3:1 (${hex(f[0])} on ${hex(t[0])})`);
  }
  for (const e of all.filter((x) => x.matches("button, [role=button], [role=switch], a[href]") && !off(x))) {
    const c = css(e), at = e.parentElement && behind(e, e.parentElement), own = behind(e);
    if (!at || !own) continue;
    if (parseFloat(c.borderTopWidth) > 0 && c.borderTopStyle !== "none" && c.boxShadow === "none") {
      const best = Math.max(ratio(own[0], at[0]), ratio(over(rgba(c.borderTopColor), at[0]), at[0]));
      if (best > 1.05 && best < 2) add("faint outline", e, `the shape stands out at ${Math.floor(best * 100) / 100}:1 only (3:1 shows clearly)`, true);
    }
    const s = !e.innerText.trim() && e.querySelector("svg"), g = s && (s.querySelector("path, circle, line, rect, polyline, polygon, use") || s), paint = g && [getComputedStyle(g).stroke, getComputedStyle(g).fill].find((v) => /^(rgb|#|color|okl)/.test(v) && rgba(v)[3] > 0.02);
    if (paint) { const k = ratio(over(rgba(paint).slice(0, 3).concat(rgba(paint)[3] * fade(s)), own[0]), own[0]); if (k < 3) add("icon", e, `the icon is ${Math.floor(k * 100) / 100}:1, needs 3:1`); }
  }

  // ---- text
  const sizes = {}, fonts = {}, weights = {}, tally = (o, k, n = 1) => { o[k] = (o[k] || 0) + n; };
  for (const e of texts) {
    const c = css(e), px = parseFloat(c.fontSize), lh = parseFloat(c.lineHeight);
    tally(sizes, round(px)); tally(fonts, c.fontFamily.split(",")[0].replace(/["']/g, "").trim()); tally(weights, c.fontWeight);
    if (px < 12) add("small text", e, `${round(px)} px`);
    const chars = ownText(e).map((n) => n.data.trim()).join(" ").length;
    if (chars < 60 || !/block|flex|grid|list-item|table-cell/.test(c.display)) continue;
    const lines = new Set([...(() => { const r = document.createRange(); r.selectNodeContents(e); return r.getClientRects(); })()].map((r) => Math.round(r.top / 4))).size;
    const whole = e.innerText.trim().length;
    if (lines > 1 && whole / lines > 85) add("long lines", e, `about ${Math.round(whole / lines)} characters a line (45 to 75 reads best)`);
    if (lines > 1 && lh / px < 1.3 && px < 24) add("tight lines", e, `line height ${round(lh / px)} on ${round(px)} px text over ${lines} lines (1.4 to 1.65)`);
  }
  if (touch) for (const e of fields) if (parseFloat(css(e).fontSize) < 16) add("input zoom", e, `${css(e).fontSize} text: iPhones zoom the page on focus below 16 px`);

  // ---- things to press
  const CONTROL = "a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button], [role=link], [role=checkbox], [role=switch], [role=tab], [role=menuitem], [role=option], [onclick], [tabindex]:not([tabindex='-1'])";
  const controls = all.filter((e) => e.matches(CONTROL) && !off(e) && css(e).pointerEvents !== "none");
  const inSentence = (e) => css(e).display === "inline" && e.parentElement && ownText(e.parentElement).length;
  const need = touch ? 44 : 24, back = [scrollX, scrollY];
  for (const e of controls) {
    if (inSentence(e) || controls.some((o) => o !== e && o.contains(e))) continue;
    let r = e.getBoundingClientRect(), w = r.width, h = r.height;
    if (e.labels && /checkbox|radio/.test(e.type)) for (const l of e.labels) { const q = l.getBoundingClientRect(); w = Math.max(r.right, q.right) - Math.min(r.left, q.left); h = Math.max(h, q.height); }
    if (w >= need - 0.5 && h >= need - 0.5) continue;
    // A press area can be larger than what is drawn (a ::before, a wrapper): feel for it.
    e.scrollIntoView({ block: "center", inline: "center", behavior: "instant" });
    r = e.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    const reach = (dx, dy) => { let d = 0; for (let i = 1; i <= need / 2 + 1; i++) { const t = document.elementFromPoint(x + dx * i, y + dy * i); if (t && (t === e || e.contains(t) || [...(e.labels || [])].some((l) => l.contains(t)))) d = i; else break; } return d; };
    w = Math.max(w, reach(-1, 0) + reach(1, 0)); h = Math.max(h, reach(0, -1) + reach(0, 1));
    if (w < need - 1 || h < need - 1) add("press area", e, `${Math.round(w)} x ${Math.round(h)} px, ${touch ? "44 x 44 on touch" : "24 x 24 at the least"}`);
  }
  scrollTo({ left: back[0], top: back[1], behavior: "instant" });

  // ---- what doesn't fit
  const root = document.documentElement, scrolls = (e) => /auto|scroll/.test(css(e).overflowX);
  if (root.scrollWidth > W + 1) {
    const wide = all.filter((e) => e.getBoundingClientRect().right + scrollX > W + 1 && css(e).position !== "fixed" && !(() => { for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) if (/auto|scroll|hidden|clip/.test(css(p).overflowX)) return true; })());
    const outer = wide.filter((e) => !wide.includes(e.parentElement)).slice(0, 4);
    add("sideways scroll", "page", `${root.scrollWidth} px wide in a ${W} px window; pushed out by ${outer.map(name).join(", ") || "something outside the flow"}`);
  }
  const boxed = (e) => { const c = css(e); return rgba(c.backgroundColor)[3] > 0.02 || c.backgroundImage !== "none" || c.boxShadow !== "none" || ["Top", "Left", "Bottom", "Right"].some((s) => parseFloat(c[`border${s}Width`]) > 0 && c[`border${s}Style`] !== "none" && rgba(c[`border${s}Color`])[3] > 0.02); };
  for (const e of all) {
    const c = css(e), x = e.scrollWidth - e.clientWidth, y = e.scrollHeight - e.clientHeight;
    if (!e.innerText?.trim() || !e.clientWidth || e === document.body) continue;
    if (/hidden|clip/.test(c.overflowX) && x > 1 && (ownText(e).length || c.display === "block")) {
      if (c.textOverflow === "ellipsis" && ownText(e).length) add("shortened", e, `ends in "…", ${x} px hidden${e.title || e.closest("[title]") ? "" : "; no title or tooltip shows the rest"}`, true);
      else if (ownText(e).length) add("cut off", e, `${x} px of its text is hidden at the side`);
    }
    if (/hidden|clip/.test(c.overflowY) && y > 3) {
      if (c.webkitLineClamp !== "none") add("shortened", e, `clamped to ${c.webkitLineClamp} lines`, true);
      else if (texts.some((t) => e.contains(t) && textRect(t).bottom > e.getBoundingClientRect().bottom + 3 && textRect(t).top < e.getBoundingClientRect().bottom)) add("cut off", e, `${y} px of its height is hidden, through a line of text`);
    }
  }
  const flowText = texts.filter((e) => { for (let p = e; p && p !== document.body; p = p.parentElement) if (/fixed|sticky/.test(css(p).position)) return false; return true; }).slice(0, 500);
  const rects = flowText.map((e) => {
    const q = textRect(e); let r = { left: q.left, right: q.right, top: q.top, bottom: q.bottom };
    for (let p = e; p && p !== document.body; p = p.parentElement) if (/hidden|clip|auto|scroll/.test(css(p).overflowX)) { const b = p.getBoundingClientRect(); r = { left: Math.max(r.left, b.left), right: Math.min(r.right, b.right), top: Math.max(r.top, b.top), bottom: Math.min(r.bottom, b.bottom) }; }
    return { ...r, height: r.bottom - r.top };
  });
  flowText.forEach((e, i) => {
    let b = e; while (b && b !== document.body && !boxed(b)) b = /auto|scroll|hidden|clip/.test(css(b).overflowX) ? null : b.parentElement;
    if (!b || b === document.body || css(e).position === "absolute") return;
    const r = rects[i], q = b.getBoundingClientRect(), dx = Math.max(r.right - q.right, q.left - r.left), dy = Math.max(r.bottom - q.bottom, q.top - r.top);
    if (/auto|scroll|hidden|clip/.test(css(b).overflowX)) return;
    if (dx > 1.5 || dy > 4) add("spills out", e, `its text runs ${Math.round(Math.max(dx, dy))} px out of ${name(b).split(' "')[0]}`);
  });
  for (let i = 0; i < flowText.length; i++) for (let j = i + 1; j < flowText.length; j++) {
    const a = rects[i], b = rects[j], x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    if (x > 3 && y > 6 && !flowText[i].contains(flowText[j]) && !flowText[j].contains(flowText[i]) && y > 0.35 * Math.min(a.height, b.height)) add("on top of each other", flowText[i], `overlaps ${name(flowText[j])}`);
  }
  for (const e of all) if (e.tagName === "IMG" && e.naturalWidth && css(e).objectFit === "fill") {
    const r = e.getBoundingClientRect(), k = (r.width / r.height) / (e.naturalWidth / e.naturalHeight);
    if (k < 0.96 || k > 1.04) add("stretched picture", e, `drawn at ${Math.round(r.width)} x ${Math.round(r.height)} from ${e.naturalWidth} x ${e.naturalHeight}`);
  }
  for (const e of all) if (css(e).borderTopLeftRadius === "50%" && css(e).display !== "inline") {
    const r = e.getBoundingClientRect();
    if (Math.abs(r.width - r.height) > 2 && Math.min(r.width, r.height) < 120) add("squashed circle", e, `${Math.round(r.width)} x ${Math.round(r.height)} px`);
  }

  // ---- edges and gaps. An element's seen box: its own when it is drawn, else what is drawn inside it.
  const memo = new Map();
  const seenBox = (e) => {
    if (memo.has(e)) return memo.get(e);
    let r = null;
    const join = (q) => { if (q && q.width > 0.5 && q.height > 0.5) r = r ? { left: Math.min(r.left, q.left), right: Math.max(r.right, q.right), top: Math.min(r.top, q.top), bottom: Math.max(r.bottom, q.bottom) } : { left: q.left, right: q.right, top: q.top, bottom: q.bottom }; };
    const drawn = boxed(e) || /^(IMG|SVG|VIDEO|CANVAS|INPUT|SELECT|TEXTAREA|BUTTON|HR|TABLE)$/i.test(e.tagName);
    if (drawn) join(e.getBoundingClientRect());
    else {
      for (const n of ownText(e)) { const q = document.createRange(); q.selectNodeContents(n); join(q.getBoundingClientRect()); }
      for (const k of e.children) if (shownSet.has(k) && !/absolute|fixed/.test(css(k).position) && css(k).animationName === "none") { const q = seenBox(k); if (q) join({ ...q, width: q.right - q.left, height: q.bottom - q.top }); }
    }
    memo.set(e, r); return r;
  };
  const shownSet = new Set([...all, ...document.querySelectorAll("svg")]);
  const kidsOf = (e) => [...e.children].filter((k) => shownSet.has(k) && !/absolute|fixed|sticky/.test(css(k).position) && css(k).float === "none" && css(k).animationName === "none" && css(k).transform === "none").map((k) => ({ k, r: seenBox(k) })).filter((x) => x.r);
  const stacks = new Map();
  for (const e of [document.body, ...all]) {
    if (/^(SVG|TABLE|TBODY|THEAD|TR|SELECT|P|UL)$/i.test(e.tagName) && e.tagName !== "UL") continue;
    const kids = kidsOf(e);
    if (kids.length < 2) continue;
    const down = kids.every((x, i) => !i || x.r.top >= kids[i - 1].r.bottom - 1), across = kids.every((x, i) => !i || x.r.left >= kids[i - 1].r.right - 1);
    if (down) {
      const centred = kids.filter((x) => /center|right|end/.test(css(x.k).textAlign)).length > kids.length / 2 || /center|end/.test(css(e).alignItems) && css(e).display.includes("flex");
      const usual = (side) => { const c = {}; kids.forEach((x) => tally(c, Math.round(x.r[side]))); const [v, n] = Object.entries(c).sort((a, b) => b[1] - a[1])[0]; return n >= 2 || kids.length === 2 ? +v : null; };
      if (!centred) for (const side of ["left", "right"]) {
        const v = usual(side); if (v === null) continue;
        for (const x of kids) {
          if (side === "right" && !boxed(x.k)) continue;
          const d = Math.abs(x.r[side] - v), other = kids.find((o) => o !== x && Math.abs(o.r[side] - v) < 0.6);
          if (d > 2.4 && d <= 7 && other && (side === "left" || boxed(other.k))) add("edge not in line", x.k, `its ${side} edge is ${round(d)} px off ${name(other.k)}`);
        }
      }
      const gaps = kids.slice(1).map((x, i) => x.r.top - kids[i].r.bottom).filter((g) => g >= 0);
      if (gaps.length) stacks.set(e, gaps);
    } else if (across) {
      const ctl = kids.filter((x) => x.k.matches("button, input:not([type=checkbox], [type=radio]), select, a") && boxed(x.k)), h = ctl.map((x) => x.r.bottom - x.r.top);
      if (ctl.length > 1 && Math.max(...h) - Math.min(...h) > 1.9 && Math.max(...h) - Math.min(...h) <= 14) add("control heights", e, `controls side by side are ${[...new Set(h.map(round))].join(", ")} px high`);
      if (ctl.length > 1 && Math.max(...h) - Math.min(...h) < 1 && Math.max(...ctl.map((x) => x.r.top)) - Math.min(...ctl.map((x) => x.r.top)) > 1.9 && Math.max(...ctl.map((x) => x.r.top)) - Math.min(...ctl.map((x) => x.r.top)) < 12) add("edge not in line", e, "controls side by side sit at different heights");
    }
  }
  for (const [e, gaps] of stacks) for (const k of e.children) {
    if (!stacks.has(k) || boxed(k) || !gaps.length) continue;
    const inside = Math.max(...stacks.get(k)), i = kidsOf(e).findIndex((x) => x.k === k), near = [gaps[i - 1], gaps[i]].filter((g) => g !== undefined), out = Math.min(...near);
    if (near.length && inside > 11 && inside <= 64 && inside > out + 1 && k.getBoundingClientRect().height < 260) add("grouping", k, `gaps of ${Math.round(inside)} px inside it, only ${Math.round(out)} px to its neighbour: the group doesn't read as one`);
  }
  const spacing = {}, radii = {}, SIDES = ["padding-top", "padding-right", "padding-bottom", "padding-left", "margin-top", "margin-right", "margin-bottom", "margin-left", "row-gap", "column-gap"], odd = {};
  for (const e of all) {
    const m = e.computedStyleMap?.(); if (!m) break;
    for (const s of SIDES) {
      const v = m.get(s); if (!v || v.unit !== "px" || Math.abs(v.value) < 2) continue;
      const n = round(Math.abs(v.value)); tally(spacing, n);
      if (n % 2 || (n > 12 && n % 4)) (odd[n] ||= new Set()).add(e);
    }
    const r = css(e).borderTopLeftRadius; if (r !== "0px" && boxed(e)) tally(radii, r);
  }
  const list4 = Object.entries(odd).sort((a, b) => a[0] - b[0]).map(([n, set]) => `${n} px${set.size > 1 ? ` x${set.size}` : ""} (${name([...set][0]).split(' "')[0]})`);
  if (list4.length && structure) { once = true; add("off the scale", "gaps and paddings that are no step of 4", list4.slice(0, 12).join(", "), true); once = false; }

  // ---- how it is built (the same at every size, so asked for once)
  if (structure) {
    once = true;
    const label = (e) => (e.getAttribute("aria-label") || (e.getAttribute("aria-labelledby") || "").split(" ").map((i) => document.getElementById(i)?.innerText || "").join("") || [...(e.labels || [])].map((l) => l.innerText).join(" ").trim() || e.innerText || e.title || [...e.querySelectorAll("img[alt], svg title, svg[aria-label]")].map((x) => x.alt || x.textContent || x.getAttribute("aria-label")).join("")).trim();
    for (const e of controls) if (!e.matches("input, select, textarea") && !label(e)) add("no name", e, `${e.outerHTML.replace(/\s+/g, " ").slice(0, 70)}: a screen reader has nothing to say`);
    for (const e of [...fields, ...all.filter((x) => x.matches("[type=checkbox], [type=radio], [type=range]"))]) if (![...(e.labels || [])].some((l) => l.innerText.trim()) && !e.getAttribute("aria-label") && !e.getAttribute("aria-labelledby") && !e.title) add("no label", e, e.placeholder ? "only a placeholder, which goes as soon as someone types" : "no label");
    for (const e of all) {
      if (e.tagName === "IMG" && !e.hasAttribute("alt")) add("no alt text", e, e.getAttribute("src")?.slice(0, 50) || "");
      if (!e.matches(CONTROL) && css(e).cursor === "pointer" && css(e.parentElement).cursor !== "pointer" && !e.closest("label, a, button") && e.tagName !== "LABEL") add("not a real control", e, `a ${e.tagName.toLowerCase()} that looks pressable: no keyboard, no role`);
      if (/^(BUTTON|A|LABEL|H[1-6]|LI|SPAN|DIV|TH|TD)$/.test(e.tagName) && ownText(e).some((n) => /[\p{Emoji_Presentation}\u2600-\u27BF\u2190-\u21FF\u2B00-\u2BFF\u00D7]/u.test(n.data.trim()) && n.data.trim().length < 40)) add("symbol as icon", e, "an emoji or symbol where an icon belongs", true);
      const c = css(e), d = c.transitionDuration.split(",").map((s) => parseFloat(s) * 1000), p = c.transitionProperty;
      if (p === "all" && d[0] > 0) add("motion", e, "transition: all; name the properties");
      if (Math.max(...d) > 300) add("motion", e, `a ${Math.round(Math.max(...d))} ms transition (under 300 ms in an interface)`);
      if (c.animationIterationCount === "infinite" && c.animationName !== "none") add("motion", e, `loops for ever (${c.animationName}): only for real waiting`, true);
    }
    let level = 0;
    for (const h of all.filter((e) => /^H[1-6]$/.test(e.tagName))) { const n = +h.tagName[1]; if (level && n > level + 1) add("headings", h, `h${level} is followed by h${n}`); level = n; }
    if (!all.some((e) => e.tagName === "H1")) add("headings", "page", "no h1", true);
    if (!root.lang) add("page", "html", "no lang");
    if (!document.title.trim()) add("page", "head", "no title");
    if (!document.querySelector("main, [role=main]")) add("page", "body", "no main landmark", true);
    const vp = document.querySelector("meta[name=viewport]")?.content || "";
    if (!vp) add("page", "head", "no viewport meta: phones show it shrunk");
    if (/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0*)?\b/.test(vp)) add("page", "head", `zoom is blocked (${vp})`);
    const ids = {}; document.querySelectorAll("[id]").forEach((e) => tally(ids, e.id));
    for (const [i, n] of Object.entries(ids)) if (n > 1) add("page", `#${i}`, `the same id ${n} times`);
    let rules = "";
    for (const s of document.styleSheets) try { rules += [...s.cssRules].map((r) => r.cssText).join("\n"); } catch { /* another site's sheet */ }
    if (/@keyframes|transition/.test(rules) && !/prefers-reduced-motion/.test(rules)) add("motion", "styles", "things move, and nothing answers prefers-reduced-motion");

    // focus: does anything change when each control gets it?
    const still = document.head.appendChild(Object.assign(document.createElement("style"), { textContent: "*,*::before,*::after{transition:none!important;animation:none!important}" }));
    const look = (e) => { const c = getComputedStyle(e), b = getComputedStyle(e, "::before"), a = getComputedStyle(e, "::after"), w = getComputedStyle(e.parentElement); return [c.outlineStyle === "none" || c.outlineWidth === "0px" ? "" : c.outline, c.boxShadow, c.border, c.backgroundColor, c.color, c.textDecorationLine, b.boxShadow, b.border, a.boxShadow, a.border, w.boxShadow, w.outline, w.borderColor].join("|"); };
    const active = document.activeElement;
    for (const e of controls.filter((x) => x.tabIndex >= 0).slice(0, 60)) {
      e.blur(); const before = look(e); e.focus({ preventScroll: true });
      if (document.activeElement === e && look(e) === before) add("no focus ring", e, "nothing changes when the keyboard reaches it");
      e.blur();
    }
    active?.focus?.({ preventScroll: true }); still.remove();
  }
  const trail = (e) => { let s = ""; for (; e && e !== document.body; e = e.parentElement) { if (e.id) return `#${e.id}${s}`; s = `/${[...e.parentElement.children].indexOf(e)}${s}`; } return s; };
  const places = controls.map((e) => { const r = e.getBoundingClientRect(); return [trail(e), name(e), Math.round(r.left + scrollX), Math.round(r.top + scrollY)]; });
  const list = (o) => Object.entries(o).sort((a, b) => a[0] - b[0] || b[1] - a[1]).map(([k, n]) => `${k} x${n}`);
  const inner = all.filter((e) => /auto|scroll/.test(css(e).overflowY) && e.scrollHeight > e.clientHeight + 4).map((e) => name(e).split(' "')[0]);
  const paint = [css(document.body).backgroundColor, css(root).backgroundColor, ...texts.slice(0, 40).map((e) => css(e).color + (behind(e) || []).map(hex))].join();
  return { found, paint, places, unmeasured, height: Math.ceil(Math.max(root.scrollHeight, innerHeight)), facts: { sizes: list(sizes), fonts: list(fonts), weights: list(weights), spacing: list(spacing), radii: list(radii), "scrolls inside": inner, controls: controls.length } };
}
