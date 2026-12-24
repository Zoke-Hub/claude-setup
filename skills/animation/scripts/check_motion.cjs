// Holds: the house's frame-by-frame checks of a HyperFrames page, on the page itself, before any render.
// Needs: Node 18+, and hyperframes run once on this computer (its browser and runtime are used; nothing is downloaded).
// Gives: one PASS / FAIL / NOTE line per check, frame numbers for anything wrong; exit code 1 when a check fails.
//
// node check_motion.cjs <project folder> [--beats beats.json] [--fps 25] [--page index.html]
//   still     no text moves, changes size, opacity or blur again after it has landed (unless it is being animated on purpose)
//   live text live text that travels, scales or rides a camera: it jitters, outline it (outline_text.cjs --words)
//   frame 0   what the first frame shows, against the fullest frame
//   cover     every element marked data-cover (backgrounds, photos, the camera's world) reaches all four edges on every frame
//   beats     every element marked data-beat="name" first shows on that beat's frame (beats.py), within 1 frame (up from frame 0 is fine
//             for a beat in the first half second: the first frame is never empty)
const fs = require('fs'), path = require('path'), os = require('os'), http = require('http')

const stop = m => { console.error(m); process.exit(2) }
const args = process.argv.slice(2)
if (!args.length || args.includes('--help')) { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(0, 11).map(l => l.replace(/^\/\/ ?/, '')).join('\n')); process.exit(args.length ? 0 : 2) }
const root = path.resolve(args[0]), opt = { fps: '25', page: 'index.html' }
for (let i = 1; i < args.length; i += 2) {
  const k = args[i].replace(/^--/, '')
  if (!['beats', 'fps', 'page'].includes(k)) stop(`Unknown option ${args[i]}; --help lists them.`)
  if (args[i + 1] === undefined) stop(`${args[i]} needs a value.`)
  opt[k] = args[i + 1]
}
if (!fs.existsSync(path.join(root, opt.page))) stop(`No ${opt.page} in ${root}.`)
const beatsFile = opt.beats ? path.resolve(opt.beats) : [path.join(root, 'beats.json'), path.join(root, 'assets', 'beats.json')].find(f => fs.existsSync(f))
if (opt.beats && !fs.existsSync(beatsFile)) stop(`No such file: ${beatsFile}`)
const beats = beatsFile ? JSON.parse(fs.readFileSync(beatsFile, 'utf8')) : {}

function fromNpx(...names) {                       // the newest npx copy that has everything
  const caches = [path.join(os.homedir(), '.npm', '_npx')]
  for (const v of ['LOCALAPPDATA', 'APPDATA']) if (process.env[v]) caches.push(path.join(process.env[v], 'npm-cache', '_npx'))
  const found = []
  for (const c of caches) for (const d of fs.existsSync(c) ? fs.readdirSync(c) : []) {
    const m = path.join(c, d, 'node_modules')
    if (names.every(n => fs.existsSync(path.join(m, n)))) found.push([fs.statSync(path.join(m, names[0])).mtimeMs, m])
  }
  return found.sort((a, b) => b[0] - a[0]).map(f => f[1])[0]
}
const RUNTIME = 'hyperframes/dist/hyperframe.runtime.iife.js', modules = fromNpx(RUNTIME, 'puppeteer-core')
if (!modules) stop('HyperFrames is not on this computer yet: run `npx hyperframes --version` once, then this again.')
function findChrome(dir) {
  if (!fs.existsSync(dir)) return null
  const items = fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => b.name.localeCompare(a.name, 'en', { numeric: true }))
  for (const e of items) if (!e.isDirectory() && /^(chrome|chrome-headless-shell)(\.exe)?$/.test(e.name)) return path.join(dir, e.name)
  for (const e of items) if (e.isDirectory()) { const f = findChrome(path.join(dir, e.name)); if (f) return f }
  return null
}
const chrome = process.env.HYPERFRAMES_BROWSER_PATH || findChrome(path.join(os.homedir(), '.cache', 'hyperframes', 'chrome'))
if (!chrome) stop('No HyperFrames browser yet: run `npx hyperframes browser ensure` once, then this again.')

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.json': 'application/json', '.mjs': 'text/javascript' }
const server = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0])
  if (u === '/__runtime.js') { r.setHeader('content-type', TYPES['.js']); return r.end(fs.readFileSync(path.join(modules, RUNTIME))) }
  const f = path.join(root, u)
  if (path.relative(root, f).startsWith('..') || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; return r.end() }
  let b = fs.readFileSync(f); r.setHeader('content-type', TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream')
  if (path.relative(root, f) === path.normalize(opt.page)) b = b.toString().replace(/<head[^>]*>/i, m => m + '<script src="/__runtime.js"></script>')
  r.end(b)
})

// Runs in the page: seeks every frame and reads each text's and each marked element's box.
async function sweep(fps) {
  const seek = window.__player.renderSeek || window.__player.seek, total = Math.round(window.__player.getDuration() * fps)
  const top = document.querySelector('[data-composition-id]'), stage = top.getBoundingClientRect()
  const nameOf = e => e.id ? '#' + e.id : (e.closest('[data-text]')?.dataset.text || e.textContent.trim() || e.tagName).slice(0, 32)
  const hasText = e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())
  const texts = [...top.querySelectorAll('*')].filter(e => !/^(SCRIPT|STYLE|TEMPLATE|TITLE)$/.test(e.tagName) &&
    !e.closest('[data-counter]') && (e.matches('g.hw') || (hasText(e) && !e.querySelector(':scope > .hw'))))
  const covers = [...top.querySelectorAll('[data-cover]')], marks = [...top.querySelectorAll('[data-beat]')]
  const animated = [...top.querySelectorAll('[data-moves]')]
  const chain = new Map()
  const see = el => {
    let o = 1, blur = '', moved = false
    for (let e = el; e && e !== top.parentElement; e = e.parentElement) {
      let c = chain.get(e)
      if (!c) { const s = getComputedStyle(e); c = [s.visibility === 'hidden' || s.display === 'none' ? 0 : +s.opacity, s.filter === 'none' ? '' : s.filter]; chain.set(e, c) }
      o *= c[0]; blur += c[1]
    }
    return [o, blur]
  }
  const rows = texts.map(() => []), first = marks.map(() => null), gaps = covers.map(() => [])
  for (let f = 0; f < total; f++) {
    await seek.call(window.__player, f / fps); chain.clear()
    texts.forEach((e, i) => {
      const [o, b] = see(e), r = e.getBoundingClientRect()
      rows[i].push(o < 0.02 || r.width < 0.5 || r.height < 0.5 ? null : [r.x, r.y, r.width, r.height, Math.round(o * 1000) / 1000, b])
    })
    marks.forEach((e, i) => {
      if (first[i] !== null) return
      const parts = [e, ...e.querySelectorAll('*')].filter(x => !x.children.length)
      if (parts.some(x => { const r = x.getBoundingClientRect(); return see(x)[0] > 0.02 && (r.width > 0.5 || r.height > 0.5) && !/inset\(.*100%/.test(getComputedStyle(x).clipPath) })) first[i] = f
    })
    covers.forEach((e, i) => {
      if (see(e)[0] < 0.02) return
      const r = e.getBoundingClientRect(), g = Math.max(r.left - stage.left, r.top - stage.top, stage.right - r.right, stage.bottom - r.bottom)
      if (g > 0.5) gaps[i].push([f, Math.round(g)])
    })
  }
  return { total, moves: Object.values(window.__moves || {}).flat(), rows, gaps,
    texts: texts.map(e => ({ name: nameOf(e), word: e.textContent.trim().slice(0, 24), svg: e.matches('g.hw'), meant: animated.some(a => a.contains(e)) })),
    covers: covers.map(nameOf), marks: marks.map((e, i) => ({ beat: e.dataset.beat, el: nameOf(e), first: first[i] })) }
}
// Share of a picture that differs from its own most common colour.
async function filled(b64) {
  const img = await createImageBitmap(await (await fetch('data:image/png;base64,' + b64)).blob())
  const c = new OffscreenCanvas(320, 180).getContext('2d'); c.drawImage(img, 0, 0, 320, 180)
  const d = c.getImageData(0, 0, 320, 180).data, n = new Map()
  for (let i = 0; i < d.length; i += 4) { const k = (d[i] >> 3) << 10 | (d[i + 1] >> 3) << 5 | d[i + 2] >> 3; n.set(k, (n.get(k) || 0) + 1) }
  const k = [...n].sort((a, b) => b[1] - a[1])[0][0], g = [(k >> 10 & 31) << 3, (k >> 5 & 31) << 3, (k & 31) << 3]; let out = 0
  for (let i = 0; i < d.length; i += 4) if (Math.max(Math.abs(d[i] - g[0]), Math.abs(d[i + 1] - g[1]), Math.abs(d[i + 2] - g[2])) > 20) out++
  return out / (320 * 180) * 100
}
const ranges = fr => { const r = []; for (const f of fr) { const l = r[r.length - 1]; if (l && f - l[1] <= 1) l[1] = f; else r.push([f, f]) } return r.slice(0, 4).map(([a, b]) => a === b ? a : `${a}-${b}`).join(', ') + (r.length > 4 ? ' …' : '') }

async function main() {
  await new Promise(r => server.listen(0, '127.0.0.1', r))
  const browser = await require(path.join(modules, 'puppeteer-core')).launch({ executablePath: chrome, headless: 'shell', args: ['--no-sandbox', '--hide-scrollbars'] })
  let fails = 0; const say = (ok, name, text) => { if (ok === false) fails++; console.log(`${ok === false ? 'FAIL' : ok ? 'PASS' : 'NOTE'}  ${name.padEnd(9)} ${text}`) }
  try {
    const page = await browser.newPage(), errors = []
    page.on('pageerror', e => errors.push(e.message)); page.on('requestfailed', q => errors.push('not loaded: ' + q.url().slice(0, 120)))
    page.on('response', q => { if (q.status() >= 400 && !q.url().endsWith('favicon.ico')) errors.push(`${q.status()}: ${q.url().replace(/^http:\/\/127[^/]*/, '')}`) })
    const html = fs.readFileSync(path.join(root, opt.page), 'utf8'), dim = k => Number((new RegExp(`data-${k}="(\\d+)"`).exec(html) || [])[1])
    await page.setViewport({ width: dim('width') || 1920, height: dim('height') || 1080 })
    await page.goto(`http://127.0.0.1:${server.address().port}/${opt.page}`, { waitUntil: 'load' })
    await page.waitForFunction(() => window.__renderReady && Object.keys(window.__timelines || {}).length, { timeout: 20000 })
      .catch(() => { throw new Error('The page never became ready' + (errors.length ? ': ' + errors[0] : ': no timeline was registered on window.__timelines.')) })
    await page.evaluate(() => document.fonts.ready)
    // a timeline registered late is picked up a moment after: wait until a seek really moves one
    await page.waitForFunction(() => {
      const p = window.__player; (p.renderSeek || p.seek).call(p, p.getDuration() / 2)
      return Object.values(window.__timelines).some(t => typeof t.time !== 'function' || t.time() > 0)
    }, { timeout: 10000, polling: 50 }).catch(() => { throw new Error('Seeking the page moves no timeline: is the timeline paused and registered under the root\'s data-composition-id?') })
    const fps = Number(opt.fps), R = await page.evaluate(sweep, fps)
    for (const e of [...new Set(errors)].slice(0, 5)) say(false, 'page', e)

    // text: still after landing; live text on the move
    const moved = new Map(), live = new Map()
    R.texts.forEach((t, i) => {
      const s = R.rows[i], same = (a, b) => a && b && a[5] === b[5] && Math.abs(a[4] - b[4]) < 0.002 && [0, 1, 2, 3].every(k => Math.abs(a[k] - b[k]) < 0.06)
      let still = 0, landed = false
      for (let f = 1; f < s.length; f++) {
        if (same(s[f], s[f - 1])) { if (++still >= 3 && s[f][4] > 0.99) landed = true; continue }
        still = 0
        if (!s[f] || !s[f - 1] || !landed) { if (!s[f]) landed = false; continue }
        const inMove = R.moves.some(m => ['camera', 'move', 'slide', 'fade'].includes(m.kind) && f / fps >= m.start - 0.001 && (f - 1) / fps <= m.end + 0.001)
        const shape = [0, 1, 2, 3].some(k => Math.abs(s[f][k] - s[f - 1][k]) >= 0.06)
        const into = t.meant || inMove ? (shape && !t.svg ? live : null) : moved
        if (into) { if (!into.has(t.word)) into.set(t.word, []); into.get(t.word).push(f) }
      }
    })
    const list = m => [...m].slice(0, 6).map(([w, f]) => `"${w}" frames ${ranges(f)}`).join('; ') + (m.size > 6 ? `; ${m.size - 6} more` : '')
    say(!moved.size, 'still', moved.size ? `${moved.size} words move after landing: ${list(moved)}` : `0 of ${R.texts.length} words move after landing (${R.total} frames)`)
    if (live.size) say(false, 'live text', `travels or scales, so it will jitter; outline it: ${list(live)}`)

    // frame 0 against the fullest sampled frame
    const shots = []
    for (const f of [0, ...[0.25, 0.5, 0.75, 1].map(x => Math.round((R.total - 1) * x))]) {
      await page.evaluate(t => (window.__player.renderSeek || window.__player.seek).call(window.__player, t), f / fps)
      shots.push(await page.evaluate(filled, await page.screenshot({ encoding: 'base64' })))
    }
    const most = Math.max(...shots), share = most ? shots[0] / most * 100 : 0
    say(shots[0] > 0.3 && share >= 8, 'frame 0', `${shots[0].toFixed(1)} % of the picture is drawn, ${Math.round(share)} % of the fullest frame` + (shots[0] <= 0.3 ? ': empty' : share < 8 ? ': nearly empty' : ''))
    R.covers.forEach((n, i) => say(!R.gaps[i].length, 'cover', R.gaps[i].length ? `${n} leaves up to ${Math.max(...R.gaps[i].map(g => g[1]))} px uncovered, frames ${ranges(R.gaps[i].map(g => g[0]))}` : `${n} reaches every edge`))
    for (const m of R.marks) {
      const b = beats[m.beat]
      if (!b) { say(false, 'beats', `${m.el}: no beat called "${m.beat}" in ${beatsFile || 'beats.json (none found)'}`); continue }
      if (m.first === null) { say(false, 'beats', `${m.el} never shows (beat ${m.beat}, frame ${b.f})`); continue }
      const off = m.first - Math.max(b.f, 0)
      if (m.first === 0 && b.f > 0 && b.f <= 12) { say(true, 'beats', `${m.el} is up from frame 0, beat ${m.beat} is frame ${b.f}`); continue }
      say(Math.abs(off) <= 1, 'beats', `${m.el} shows on frame ${m.first}, beat ${m.beat} is frame ${b.f}` + (Math.abs(off) <= 1 ? '' : `: ${Math.abs(off)} frames ${off > 0 ? 'late' : 'early'}`))
    }
    const unused = Object.keys(beats).filter(b => !R.marks.some(m => m.beat === b))
    if (unused.length) say(null, 'beats', `no element carries data-beat for: ${unused.join(', ')}`)
  } finally { await browser.close(); server.close() }
  process.exit(fails ? 1 : 0)
}
main().catch(e => stop(e.message))
