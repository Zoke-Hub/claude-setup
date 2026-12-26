// Holds: the house moves for a HyperFrames page (window.House): titles, paragraphs, slides, lines, counters, highlights, camera.
// Needs: gsap on the page before it; the scene id = the root's data-composition-id. new_scene.cjs copies this file into a scene.
// Gives: one paused timeline whose picture is a pure function of time, and window.__moves[id], every move as authored (for an exporter).
//
// House.scene('main', async h => { h.title('#t', 0); h.draw('#axis', 0.4, {tip: '#dot'}); })
// Every call is described in references/building-a-scene.md. Times in seconds; `d` is the written length: on screen it is
// d x 1.5, at least 0.75 s (0.6 s for a line drawn or a picture slid in), unless exact: true. Starts and ends snap to whole frames. A start before 0 is fine: the move is
// then under way on frame 0.
(function () {
  'use strict'
  const CURVES = {
    house: [0.33, 0, 0.10, 1], land: [0, 0, 0, 1], draw: [0.4, 0, 0.2, 1],
    camera: [0.47, 0, 0.26, 1], push: [0.68, 0, 0.31, 1], linear: [0, 0, 1, 1],
  }
  const NEUTRAL = { x: 0, y: 0, turn: 0, sx: 1, sy: 1, opacity: 1, blur: 0 }
  const NS = 'http://www.w3.org/2000/svg'

  function bezier(c) {
    const [x1, y1, x2, y2] = c
    if (x1 === y1 && x2 === y2) return p => p
    const at = (a, b, s) => 3 * a * s * (1 - s) * (1 - s) + 3 * b * s * s * (1 - s) + s * s * s
    return p => {
      if (p <= 0) return 0
      if (p >= 1) return 1
      let lo = 0, hi = 1, s = p
      for (let i = 0; i < 40; i++) { if (at(x1, x2, s) < p) lo = s; else hi = s; s = (lo + hi) / 2 }
      return at(y1, y2, s)
    }
  }
  const isSvg = el => el instanceof SVGElement && !(el instanceof SVGSVGElement)
  const nameOf = el => el.id ? '#' + el.id : el.dataset && el.dataset.beat ? el.dataset.beat : (el.textContent || el.tagName).trim().slice(0, 40)

  // Each word of an element becomes its own inline-block span, at any depth, spaces kept.
  function splitWords(root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nodes = []
    while (walker.nextNode()) nodes.push(walker.currentNode)
    for (const n of nodes) {
      if (!n.textContent.trim() || n.parentElement.closest('.hw')) continue
      const flex = getComputedStyle(n.parentElement).display.includes('flex')
      const into = flex ? document.createElement('div') : document.createDocumentFragment()   // flex drops the spaces
      for (const bit of n.textContent.split(/(\s+)/)) {
        if (!bit) continue
        if (/^\s+$/.test(bit)) { into.append(' '); continue }
        const w = document.createElement('span')
        w.className = 'hw'; w.style.display = 'inline-block'; w.textContent = bit; into.append(w)
      }
      n.replaceWith(into)
    }
    return [...root.querySelectorAll('.hw')]
  }
  function baselineOf(word) {                       // distance from the word box's top to its baseline
    const probe = document.createElement('span')
    probe.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline'
    word.append(probe)
    const y = probe.getBoundingClientRect().bottom - word.getBoundingClientRect().top
    probe.remove(); return y
  }
  function lineGroups(items, topOf) {
    const lines = []
    for (const it of items) {
      const top = topOf(it), last = lines[lines.length - 1]
      if (last && Math.abs(last.top - top) < 6) last.items.push(it); else lines.push({ top, items: [it] })
    }
    return lines.map(l => l.items)
  }

  class Scene {
    constructor(id, opts) {
      this.id = id; this.root = [...document.querySelectorAll('[data-composition-id]')].find(e => e.dataset.compositionId === id)
      if (!this.root) throw new Error(`House.scene: no element has data-composition-id="${id}"`)
      this.fps = opts.fps || 25; this.hold = opts.hold || 0
      this.duration = Number(this.root.dataset.duration)
      if (!this.duration) throw new Error('House.scene: the root needs data-duration')
      this.states = new Map(); this.draws = []; this.log = []
      this.tl = gsap.timeline({ paused: true })     // your own GSAP tweens may go here too
    }
    el(t) {
      const e = typeof t === 'string' ? this.root.querySelector(t) || document.querySelector(t) : t
      if (!e) throw new Error(`House: nothing on the page matches ${t}`)
      return e
    }
    frame(t) { return Math.round(t * this.fps) / this.fps }
    span(at, o, d, least = 0.75) {
      const len = o.exact ? (o.d ?? d) : Math.max((o.d ?? d) * 1.5, least), a = this.frame(at)
      return [a, Math.max(this.frame(a + len), a + 1 / this.fps)]
    }
    curve(o, name) {
      const c = o.curve || name, v = Array.isArray(c) ? c : CURVES[c]
      if (!v) throw new Error(`House: no curve called ${c}; use ${Object.keys(CURVES).join(', ')} or [x1, y1, x2, y2]`)
      return v
    }
    record(kind, el, a, b, curve, values) {
      this.log.push({ kind, el: typeof el === 'string' ? el : nameOf(el), start: a, end: b, curve, ...values })
    }
    state(el) {
      if (!this.states.has(el)) {
        this.states.set(el, { ch: {}, origin: null, svg: isSvg(el), base: isSvg(el) ? el.getAttribute('transform') || '' : '',
          text: !isSvg(el) && !el.querySelector('img,video,svg,canvas') && !!el.textContent.trim() })
      }
      return this.states.get(el)
    }
    // one eased change of some channels (x, y, turn, sx, sy, opacity, blur) between two times
    change(el, a, b, curve, from, to) {
      const st = this.state(el), ease = bezier(curve)
      for (const k of Object.keys(to)) {
        const list = st.ch[k] || (st.ch[k] = [])
        const prev = list.filter(m => m.a <= a).sort((p, q) => p.a - q.a).pop()
        list.push({ a, b, ease, from: from && k in from ? from[k] : prev ? prev.to : NEUTRAL[k], to: to[k] })
        list.sort((p, q) => p.a - q.a)
      }
    }
    paint(el, st, t) {
      const v = {}
      for (const [k, list] of Object.entries(st.ch)) {
        let val = list[0].from
        for (const m of list) if (t >= m.a) val = m.from + (m.to - m.from) * m.ease(Math.min((t - m.a) / (m.b - m.a), 1))
        v[k] = val
      }
      let { x = 0, y = 0, turn = 0, sx = 1, sy = 1 } = v
      if (st.text) { x = Math.round(x); y = Math.round(y) }
      if (!st.world && Math.abs(sx - 1) < 0.002) sx = 1
      if (!st.world && Math.abs(sy - 1) < 0.002) sy = 1
      const still = !x && !y && !turn && sx === 1 && sy === 1
      if (st.svg) {
        const [ox, oy] = st.origin || (st.origin = this.svgCentre(el))
        const tr = still ? '' : `translate(${x + ox} ${y + oy}) rotate(${turn}) scale(${sx} ${sy}) translate(${-ox} ${-oy})`
        el.setAttribute('transform', `${st.base} ${tr}`.trim())
      } else {
        if (st.origin) el.style.transformOrigin = `${st.origin[0]}px ${st.origin[1]}px`
        el.style.transform = still ? 'none' : `translate(${x}px, ${y}px) rotate(${turn}deg) scale(${sx}, ${sy})`
      }
      if ('opacity' in v) el.style.opacity = v.opacity > 0.996 ? 1 : v.opacity < 0.004 ? 0 : v.opacity
      if ('blur' in v) { const q = Math.round(v.blur * 4) / 4; el.style.filter = q ? `blur(${q}px)` : 'none' }
    }
    svgCentre(el) { const b = el.getBBox(); return [b.x + b.width / 2, b.y + b.height / 2] }
    render(time) {
      const t = this.hold ? Math.floor(time * this.hold + 1e-6) / this.hold : time     // Posterize Time's held frames
      for (const [el, st] of this.states) this.paint(el, st, t)
      for (const f of this.draws) f(t)
    }

    // ---- text
    unfold(units, a, o, d, gap, sx) {
      const curve = this.curve(o, 'house'); let end = a
      units.forEach((words, i) => {
        const [s, e] = this.span(a + i * gap, o, d); end = Math.max(end, e)
        const box = words.map(w => w.getBoundingClientRect())
        const cx = (Math.min(...box.map(r => r.left)) + Math.max(...box.map(r => r.right))) / 2
        words.forEach((w, j) => {
          const st = this.state(w)
          st.origin = st.svg ? [w.houseCentre ?? this.svgCentre(w)[0], 0] : [cx - box[j].left, baselineOf(w)]
          this.change(w, s, e, curve, { sx, sy: 0, opacity: 0 }, { sx: 1, sy: 1, opacity: 1 })
        })
      })
      return end
    }
    words(target) {
      const el = this.el(target)
      return isSvg(el) || el instanceof SVGSVGElement ? [...el.querySelectorAll('.hw')] : splitWords(el)
    }
    title(target, at, o = {}) {
      const w = this.words(target), end = this.unfold(w.map(x => [x]), at, o, 0.6, o.gap ?? 0.045, 0.58)
      this.record('title', target, this.frame(at), end, this.curve(o, 'house'), { words: w.length }); return end
    }
    paragraph(target, at, o = {}) {
      const lines = lineGroups(this.words(target), w => w.getBoundingClientRect().bottom)
      const end = this.unfold(lines, at, o, 0.6, o.gap ?? 0.12, 0.4)
      this.record('paragraph', target, this.frame(at), end, this.curve(o, 'house'), { lines: lines.length }); return end
    }
    // Text as paths, from outline_text.cjs --words: for text that moves, scales or rides a camera. Returns the group.
    outlined(parent, key, { x = 0, y = 0, size = 48, anchor = 'start', fill = 'currentColor', id } = {}) {
      const g = (window.GLYPHS || {})[key]
      if (!g) throw new Error(`House.outlined: no glyphs called "${key}"; run outline_text.cjs and load its file first`)
      const s = size / g.upm, left = x - (anchor === 'middle' ? g.adv * s / 2 : anchor === 'end' ? g.adv * s : 0)
      const group = document.createElementNS(NS, 'g')
      if (id) group.id = id
      group.dataset.text = g.text || key; group.setAttribute('fill', fill)
      for (const w of g.words || [{ d: g.d, x: 0, adv: g.adv }]) {
        const holder = document.createElementNS(NS, 'g'), word = document.createElementNS(NS, 'g'), p = document.createElementNS(NS, 'path')
        holder.setAttribute('transform', `translate(${left + w.x * s} ${y})`)
        p.setAttribute('d', w.d); p.setAttribute('transform', `scale(${s} ${-s})`)
        word.setAttribute('class', 'hw'); word.houseCentre = w.adv * s / 2
        word.append(p); holder.append(word); group.append(holder)
      }
      this.el(parent).append(group); return group
    }

    // ---- pieces, camera
    move(target, at, o = {}) {
      const el = this.el(target), picture = o.kind === 'slide' && !el.textContent.trim() && !el.closest('text') && !el.querySelector('.hw')
      const [a, b] = this.span(at, o, 0.6, picture ? 0.6 : 0.75), curve = this.curve(o, 'house')
      const wide = v => { if (!v) return v; const { scale, ...r } = v; return scale === undefined ? r : { ...r, sx: scale, sy: scale } }
      const to = wide(o.to || {}), from = wide(o.from)
      for (const k of Object.keys(from || {})) if (!(k in to)) to[k] = NEUTRAL[k]
      if (o.origin) this.state(el).origin = o.origin
      this.change(el, a, b, curve, from, to); this.record(o.kind || 'move', el, a, b, curve, { from: o.from, to: o.to }); return b
    }
    slide(target, at, o = {}) {
      const from = { x: o.x || 0, y: o.y || 0, turn: o.turn || 0 }
      if (o.fade !== false) from.opacity = 0
      return this.move(target, at, { ...o, d: o.d ?? 0.6, curve: o.curve || 'land', from, to: {}, kind: 'slide' })
    }
    fade(target, at, o = {}) {
      const to = o.to ?? 1
      return this.move(target, at, { ...o, d: o.d ?? 0.5, from: { opacity: o.from ?? 1 - to }, to: { opacity: to }, kind: 'fade' })
    }
    // Frames world point (x, y) at the middle of the picture at `zoom`; the first call may give `from`.
    camera(target, at, o = {}) {
      const el = this.el(target), W = Number(this.root.dataset.width), H = Number(this.root.dataset.height)
      const place = p => ({ x: W / 2 - p.x * p.zoom, y: H / 2 - p.y * p.zoom, sx: p.zoom, sy: p.zoom })
      const [a, b] = this.span(at, o, 1.2), curve = this.curve(o, 'camera'), to = { x: W / 2, y: H / 2, zoom: 1, ...o }
      const st = this.state(el); st.origin = [0, 0]; st.text = false; st.world = true
      this.change(el, a, b, curve, o.from ? place({ x: W / 2, y: H / 2, zoom: 1, ...o.from }) : undefined, place(to))
      this.record('camera', el, a, b, curve, { from: o.from, to: { x: to.x, y: to.y, zoom: to.zoom } }); return b
    }

    // ---- lines, bars, numbers, highlights
    // The line itself, shorter: its cap sits on the moving tip, and `tip` (a head, a dot, drawn at 0,0 pointing right) rides it.
    draw(target, at, o = {}) {
      const el = this.el(target), len = el.getTotalLength(), [a, b] = this.span(at, o, 0.6, 0.6)
      const curve = this.curve(o, 'draw'), ease = bezier(curve), tip = o.tip && this.el(o.tip)
      this.draws.push(t => {
        const n = len * ease(Math.min(Math.max((t - a) / (b - a), 0), 1)), on = t >= a && n > 0
        el.style.visibility = on ? '' : 'hidden'
        if (n >= len) el.removeAttribute('stroke-dasharray'); else el.setAttribute('stroke-dasharray', `${n} ${len + 100}`)
        if (!tip) return
        tip.style.visibility = on ? '' : 'hidden'
        const p = el.getPointAtLength(n), q = el.getPointAtLength(Math.max(n - 2, 0)), r = el.getPointAtLength(Math.min(2, len))
        const dir = n > 2 ? [p.x - q.x, p.y - q.y] : [r.x, r.y].map((v, i) => v - [p.x, p.y][i])
        tip.setAttribute('transform', `translate(${p.x} ${p.y}) rotate(${Math.atan2(dir[1], dir[0]) * 180 / Math.PI})`)
      })
      this.record('draw', el, a, b, curve, { length: Math.round(len) }); return b
    }
    // A bar or block fills from one side.
    fill(target, at, o = {}) {
      const el = this.el(target), [a, b] = this.span(at, o, 0.5), curve = this.curve(o, 'house'), ease = bezier(curve)
      const side = ['top', 'right', 'bottom', 'left'].indexOf(o.from || 'bottom')
      if (side < 0) throw new Error('House.fill: from is top, right, bottom or left')
      this.draws.push(t => {
        const cut = [0, 0, 0, 0]; cut[(side + 2) % 4] = 100 * (1 - ease(Math.min(Math.max((t - a) / (b - a), 0), 1)))
        el.style.clipPath = cut[(side + 2) % 4] ? `inset(${cut.map(v => v + '%').join(' ')})` : 'none'
      })
      this.record('fill', el, a, b, curve, { from: o.from || 'bottom' }); return b
    }
    // Counts in fixed-width slots; the box is as wide as the widest value from the start, so nothing jitters.
    // It unfolds like a title as it starts; `show: true` keeps the starting value on screen before that.
    count(target, at, o = {}) {
      const el = this.el(target), [a, b] = this.span(at, o, 1.6), curve = this.curve(o, 'house'), ease = bezier(curve)
      const from = o.from ?? 0, to = o.to, dec = o.decimals ?? 0, sep = o.separator ?? ''
      if (typeof to !== 'number') throw new Error('House.count: give `to`, a number')
      const say = v => { const [w, f] = Math.abs(v).toFixed(dec).split('.'); return (v < 0 ? '-' : '') + w.replace(/\B(?=(\d{3})+$)/g, sep) + (f ? '.' + f : '') }
      const css = document.createElement('span'); css.style.cssText = 'display:inline-block;visibility:hidden'; el.textContent = ''; el.append(css)
      const wide = c => { css.textContent = c; return css.getBoundingClientRect().width }
      const digit = Math.ceil(Math.max(...'0123456789'.split('').map(wide))), widths = {}
      const slot = c => /\d/.test(c) ? digit : widths[c] ?? (widths[c] = Math.ceil(wide(c)))
      const full = [from, to].map(say).map(s => [...s].reduce((n, c) => n + slot(c), 0)); css.remove()
      const add = (text, style) => { const s = document.createElement('span'); s.style.cssText = 'display:inline-block;white-space:pre;' + style; s.textContent = text; el.append(s); return s }
      if (o.prefix) add(o.prefix, '')
      const num = add('', `width:${Math.max(...full)}px;text-align:right`); num.dataset.counter = '1'
      if (o.suffix) add(o.suffix, '')
      if (!o.show) {                                 // it unfolds from its baseline as it starts to count
        num.textContent = '0'; const box = el.getBoundingClientRect(), r = [el.firstChild, el.lastChild].map(c => c.getBoundingClientRect())
        this.state(el).origin = [(r[0].left + r[1].right) / 2 - box.left, baselineOf(el)]; num.textContent = ''
        this.change(el, a, Math.min(a + this.frame(0.9), b), CURVES.house, { sx: 0.58, sy: 0, opacity: 0 }, { sx: 1, sy: 1, opacity: 1 })
      }
      this.draws.push(t => {
        const text = say(from + (to - from) * ease(Math.min(Math.max((t - a) / (b - a), 0), 1)))
        if (num.dataset.value === text) return
        num.dataset.value = text; num.textContent = ''
        for (const c of text) { const s = document.createElement('span'); s.style.cssText = `display:inline-block;text-align:center;width:${slot(c)}px`; s.textContent = c; num.append(s) }
      })
      this.record('count', el, a, b, curve, { from, to }); return b
    }
    // One solid bar per text line, wiped across the whole phrase behind the text, with a soft leading edge.
    highlight(target, at, o = {}) {
      const el = this.el(target), [a, b] = this.span(at, o, 1.0), curve = this.curve(o, 'house'), ease = bezier(curve)
      const words = splitWords(el), pad = o.pad ?? 6
      el.style.position = 'relative'
      const host = document.createElement('span'); host.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0;z-index:-1'
      el.style.zIndex = 0; el.style.isolation = 'isolate'; el.prepend(host)
      const o0 = host.getBoundingClientRect()
      const bars = lineGroups(words, w => w.getBoundingClientRect().bottom).map(line => {
        const r = line.map(w => w.getBoundingClientRect()), l = Math.min(...r.map(q => q.left)) - pad, w = Math.max(...r.map(q => q.right)) + pad - l
        const top = Math.min(...r.map(q => q.top)), h = Math.max(...r.map(q => q.bottom)) - top, bar = document.createElement('span')
        bar.style.cssText = `position:absolute;left:${Math.round(l - o0.left)}px;top:${Math.round(top - o0.top + h * 0.13)}px;height:${Math.round(h * 0.8)}px;width:${Math.round(w)}px;background:${o.color || 'var(--mark, #ffd84d)'}`
        host.append(bar); return { bar, w }
      })
      const total = bars.reduce((n, x) => n + x.w, 0)
      let before = 0
      const reach = lineGroups(words, w => w.getBoundingClientRect().bottom).flatMap((line, i) => {       // where the sweep meets each word
        const x0 = bars[i].bar.getBoundingClientRect().left, done = before; before += bars[i].w
        return line.map(w => { const q = w.getBoundingClientRect(); return [w, done + q.left + q.width / 2 - x0] })
      })
      this.draws.push(t => {
        let left = total * ease(Math.min(Math.max((t - a) / (b - a), 0), 1))
        for (const { bar, w } of bars) {
          const n = Math.min(Math.max(left, 0), w); left -= w
          bar.style.visibility = n > 0 ? '' : 'hidden'
          const m = n >= w ? 'none' : `linear-gradient(90deg, #000 ${Math.max(n - 22, 0)}px, transparent ${n}px)`
          bar.style.webkitMaskImage = m; bar.style.maskImage = m
        }
        const swept = total * ease(Math.min(Math.max((t - a) / (b - a), 0), 1))
        if (o.ink) for (const [w, x] of reach) w.style.color = swept > x ? o.ink : ''        // the text turns as the bar passes it
      })
      this.record('highlight', el, a, b, curve, { lines: bars.length }); return b
    }
  }

  async function scene(id, opts, build) {
    if (typeof opts === 'function') { build = opts; opts = {} }
    await Promise.all([...document.fonts].map(f => f.load().catch(() => null))); await document.fonts.ready
    const h = new Scene(id, opts || {})
    await build(h)
    const clock = { _t: 0, get t() { return this._t }, set t(v) { this._t = v; h.render(v) } }
    h.tl.fromTo(clock, { t: 0 }, { t: h.duration, duration: h.duration, ease: 'none' }, 0)
    h.render(0)
    window.__moves = Object.assign(window.__moves || {}, { [id]: h.log })
    window.__timelines = window.__timelines || {}; window.__timelines[id] = h.tl
    return h
  }
  window.House = { scene, bezier, CURVES }
})()
