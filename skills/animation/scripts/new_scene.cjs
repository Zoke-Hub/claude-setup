// Holds: a new HyperFrames scene folder that already meets the contract, with the house moves (house_motion.js) in it.
// Needs: Node 18+. Nothing is downloaded; the page loads gsap from the web, as HyperFrames' own starter does.
// Gives: <folder>/index.html (edit its style, body and build function), hyperframes.json, meta.json, assets/.
//
// node new_scene.cjs <folder> --seconds 8 [--size 1920x1080] [--paper "#f4efe6"] [--ink "#1d1b18"]
//                    [--font title.ttf] [--text-font body.ttf] [--beats beats.js]
const fs = require('fs'), path = require('path')

const HELP = fs.readFileSync(__filename, 'utf8').split('\n').slice(4, 6).map(l => l.replace('// ', '')).join('\n')
const stop = m => { console.error(m); process.exit(1) }
const args = process.argv.slice(2), opt = { size: '1920x1080', paper: '#f4efe6', ink: '#1d1b18' }
if (!args.length || args.includes('--help')) { console.log(HELP); process.exit(args.length ? 0 : 1) }
const folder = path.resolve(args[0])
for (let i = 1; i < args.length; i += 2) {
  const k = args[i].replace(/^--/, '')
  if (!['seconds', 'size', 'paper', 'ink', 'font', 'text-font', 'beats'].includes(k)) stop(`Unknown option ${args[i]}.\n${HELP}`)
  if (args[i + 1] === undefined) stop(`${args[i]} needs a value.`)
  opt[k] = args[i + 1]
}
const seconds = Math.round(Number(opt.seconds) * 25) / 25, size = /^(\d+)x(\d+)$/.exec(opt.size)
if (!(seconds > 0)) stop('Give the length: --seconds 8')
if (!size) stop('--size looks like 1920x1080')
if (fs.existsSync(folder) && fs.readdirSync(folder).length) stop(`${folder} already has files in it; give a new folder.`)
for (const k of ['font', 'text-font', 'beats']) if (opt[k] && !fs.existsSync(opt[k])) stop(`No such file: ${opt[k]}`)

fs.mkdirSync(path.join(folder, 'assets'), { recursive: true })
const bring = f => { const n = path.basename(f).replace(/\s+/g, '-'); fs.copyFileSync(f, path.join(folder, 'assets', n)); return 'assets/' + n }
fs.copyFileSync(path.join(__dirname, 'house_motion.js'), path.join(folder, 'assets', 'house_motion.js'))
const face = (name, f) => f ? `      @font-face { font-family: "${name}"; src: url("${bring(f)}"); }\n` : ''
const [, W, H] = size, id = 'main'
fs.writeFileSync(path.join(folder, 'index.html'), `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${W}, height=${H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script src="assets/house_motion.js"></script>${opt.beats ? `\n    <script src="${bring(opt.beats)}"></script>` : ''}
    <style>
${face('Title', opt.font)}${face('Text', opt['text-font'])}      :root { --paper: ${opt.paper}; --ink: ${opt.ink}; --mark: #ffd84d; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: var(--paper); }
      #root { position: relative; width: 100%; height: 100%; overflow: hidden; color: var(--ink); background: var(--paper);
        font-family: ${opt['text-font'] ? '"Text"' : opt.font ? '"Title"' : 'sans-serif'}; }
      h1 { font-family: ${opt.font ? '"Title"' : 'inherit'}; font-weight: ${opt.font ? 'normal' : 700}; }
      svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="${id}" data-start="0" data-duration="${seconds}" data-width="${W}" data-height="${H}">
    </div>
    <script>
      House.scene("${id}", h => {
      })
    </script>
  </body>
</html>
`)
fs.writeFileSync(path.join(folder, 'hyperframes.json'), JSON.stringify({ $schema: 'https://hyperframes.heygen.com/schema/hyperframes.json',
  paths: { blocks: 'compositions', components: 'compositions/components', assets: 'assets' } }, null, 2) + '\n')
fs.writeFileSync(path.join(folder, 'meta.json'), JSON.stringify({ id: path.basename(folder), name: path.basename(folder) }, null, 2) + '\n')
console.log(`${path.join(folder, 'index.html')}: ${W}x${H}, ${seconds} s, ${Math.round(seconds * 25)} frames at 25 fps`)
