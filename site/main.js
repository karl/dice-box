import { patternGroups, patterns, fonts, colors, wraps, reliefs } from './options.js'
import { viewer } from './viewer.js'
import { readView, removeRetiredViewOptions } from './view-layout.js'

const $ = (id) => document.getElementById(id)
const paths = {
  lid: 'M3 5h18v14H3zM6 12l3-4 3 4-3 4zM15 9h3v3h-3zM15 15h3',
  grip: 'M14 14l7 7M2 9a7 7 0 1 0 14 0 7 7 0 1 0-14 0M6 9h6M9 6v6',
  reset: 'M3 10a9 9 0 1 1 2 8M3 4v6h6',
  share:
    'M9 10l6-4m-6 8 6 4M8 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0m13-7a3 3 0 1 1-6 0 3 3 0 0 1 6 0m0 14a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  closed: 'M2 8l12-5 8 4-12 5zM2 8v8l8 5 12-6V7M10 12v9M2 12l8 5 12-6',
  open: 'M2 6l12-5 8 4-12 5zM2 13l8 5 12-6v4l-12 6-8-5zM2 13l7-3m13 2-6-3',
  expand: 'M9 4H4v5m11-5h5v5M9 20H4v-5m11 5h5v-5',
  close: 'M6 6l12 12M6 18 18 6',
  minus: 'M5 12h14',
  plus: 'M5 12h14M12 5v14',
  home: 'M3 9V4h5m8 0h5v5m0 6v5h-5M8 20H3v-5M8 12a4 4 0 1 0 8 0 4 4 0 1 0-8 0',
  down: 'M6 9l6 6 6-6',
  rotate: 'M7 8C-1 10 0 16 12 16s13-6 5-8M9 13l3 3-3 3M12 3v7',
  check: 'M5 12l5 5L20 7',
}
const icon = (key, size = 18) =>
  '<svg aria-hidden="true" width="' +
  size +
  '" height="' +
  size +
  '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="' +
  (key === 'check' ? 3 : 1.8) +
  '"><path d="' +
  paths[key] +
  '"/></svg>'
document
  .querySelectorAll('i[data-icon]')
  .forEach((el) => (el.innerHTML = icon(el.dataset.icon)))
const tiles = {
  RegularHex: [24, 14, 'M0 0h8l4 7-4 7H0M12 7h8l4-7m-4 7 4 7'],
  Triangles: [16, 14, 'M0 0h16L8 14 0 0'],
  Rhombi: [20, 12, 'M0 6 10 0l10 6-10 6z'],
  OctagonDiamond: [16, 16, 'M5 0h6l5 5v6l-5 5H5l-5-5V5Z'],
  Masonry: [24, 16, 'M0 0h24M0 8h24M0 0v8m12 0v8'],
  Herringbone: [
    32,
    32,
    Array.from({ length: 25 }, (_, n) => {
      const x = (n % 5) - 1,
        y = Math.floor(n / 5) - 1,
        mod = (x + y + 4) % 4
      if (mod % 2) return ''
      return 'M' + x * 8 + ' ' + y * 8 + (mod ? 'h8v16h-8z' : 'h16v8h-16z')
    }).join(''),
  ],
  DraconicArmour: [28, 36, 'M3 1h8l2 2v5l-5 5H6L1 8V3zM17 19h8l2 2v5l-5 5h-2l-5-5v-5z'],
  ArcaneLattice: [22, 22, 'M11 2a9 9 0 1 1 0 18 9 9 0 1 1 0-18zM11 5l1.5 4.5L17 11l-4.5 1.5L11 17l-1.5-4.5L5 11l4.5-1.5z'],
  ChainmailRaised: [16, 16, 'M2 6a6 6 0 1 1 8 8M7 14a6 6 0 0 1-5-5M0 8h4M12 8h4M8 0v4M8 12v4'],
  ChainmailDiagonal: [24, 24, 'M6 1a5 5 0 1 1-.01 0M18 13a5 5 0 1 1-.01 0M9 9q2-2 6 4q-2 4-6-4M9 21l6-6M21 9l-6 6'],
  WoodlandWeave: [24, 24, 'M0 12h24M12 12C4 12 3 5 2 3c7 0 10 4 10 9C20 12 21 5 22 3c-7 0-10 4-10 9M12 12C4 12 3 19 2 21c7 0 10-4 10-9C20 12 21 19 22 21c-7 0-10-4-10-9'],
  Smooth: [10, 10, ''],
}
function tile(key) {
  if (Object.hasOwn(reliefs, key))
    return '<span class="tile"><img alt="" src="./' + key + '.png" style="width:100%;height:100%;object-fit:cover"></span>'
  if (Object.hasOwn(wraps, key))
    return '<span class="tile"><span aria-hidden="true" class="wrap-art" style="mask-image:url(./' + key + '.svg);-webkit-mask-image:url(./' + key + '.svg)"></span></span>'
  const [w, h, d] = tiles[key]
  return (
    '<span class="tile"><svg aria-hidden="true"><defs><pattern id="t' +
    key +
    '" width="' +
    w +
    '" height="' +
    h +
    '" patternUnits="userSpaceOnUse" patternTransform="translate(3 3) ' +
    (key === 'Herringbone' ? 'rotate(45)' : '') +
    '"><path fill="none" stroke="currentColor" stroke-width="1.4" d="' +
    d +
    '"/></pattern></defs><rect width="100%" height="100%" fill="url(#t' +
    key +
    ')"/></svg></span>'
  )
}
const defaults = {
  pattern: 'RegularHex',
  font: 'Medieval',
  color: 'BambuGreen',
  text: '',
  view: 'closed',
}
const state = { ...defaults }
let scene
try {
  scene = viewer(document.querySelector('canvas'))
} catch (e) {
  $('status').textContent =
    'WebGL 2 is required. Enable graphics acceleration and reload.'
  throw e
}
const worker = new Worker(new URL('./mesh.worker.js', import.meta.url), {
  type: 'module',
})
let revision = 0,
  timer
function syncLink() {
  const url = new URL(location.href)
  url.hash = ''
  // Old shared links may contain the removed readability option.
  removeRetiredViewOptions(url.searchParams)
  for (const [key, initial] of Object.entries(defaults)) {
    if (state[key] === initial) url.searchParams.delete(key)
    else url.searchParams.set(key, state[key])
  }
  // Replace the current entry so Back doesn't replay every keystroke.
  if (url.href !== location.href) history.replaceState(history.state, '', url)
}

function update() {
  syncLink()
  const id = ++revision
  clearTimeout(timer)
  $('error').textContent = ''
  $('clear').hidden = !state.text
  $('count').textContent = state.text.length + ' / 30'
  $('status').textContent = state.text.trim() ? 'Engraving…' : 'Loading model…'
  timer = setTimeout(
    () =>
      worker.postMessage({
        ...state,
        id,
        text: state.text.trim(),
        base: new URL('.', location.href).href,
      }),
    state.text ? 180 : 0,
  )
}
worker.onmessage = ({ data }) => {
  if (data.id !== revision) return
  if (data.parts) scene.setParts(data.parts, state.pattern)
  $('status').textContent = data.parts ? '' : data.error
  $('error').textContent = data.error || ''
}
worker.onerror = () => {
  $('status').textContent = 'Preview unavailable. Please reload.'
}
function select(group, value) {
  if (group === 'patterns') $('current-pattern').textContent = patterns[value]
  for (const el of $(group).querySelectorAll('button'))
    el.setAttribute('aria-pressed', el.value === value)
}
function color(key) {
  state.color = key
  select('colors', key)
  scene.setColor(colors[key])
}
function show(view) {
  state.view = view
  for (const button of document.querySelectorAll('.toggle button'))
    button.setAttribute('aria-pressed', button.id === view)
  scene.setView(view)
}
function font(key) {
  state.font = key
  $('font').value = key
  $('font').style.fontFamily = key + ', serif'
}
for (const [title, keys] of patternGroups) {
  const heading = document.createElement('h4')
  heading.textContent = title
  $('patterns').append(heading)
  for (const key of keys) {
    const name = patterns[key]
    const b = document.createElement('button')
    b.value = key
    b.innerHTML =
      tile(key) + name + '<span class="check">' + icon('check', 13) + '</span>'
    b.onclick = () => {
      state.pattern = key
      select('patterns', key)
      update()
    }
    $('patterns').append(b)
  }
}
for (const [key, { name, type, hex, second }] of Object.entries(colors)) {
  const b = document.createElement('button')
  b.value = key
  const chip = document.createElement('span')
  chip.style.background = second
    ? `linear-gradient(115deg, ${hex} 20%, ${second} 80%)`
    : hex
  const label = document.createElement('span')
  const finish = document.createElement('small')
  finish.textContent = type
  label.append(name, finish)
  b.append(chip, label)
  b.onclick = () => {
    color(key)
    syncLink()
  }
  $('colors').append(b)
}
for (const [key, [name]] of Object.entries(fonts)) {
  const face = new FontFace(key, 'url(./' + key + '.ttf)')
  document.fonts.add(face)
  const opt = new Option(name, key)
  opt.style.fontFamily = key + ', serif'
  $('font').add(opt)
}
function apply(values) {
  Object.assign(state, defaults, values)
  select('patterns', state.pattern)
  $('text').value = state.text
  font(state.font)
  color(state.color)
  show(state.view)
  update()
}
function readLink() {
  const q = new URLSearchParams(location.search)
  if (q.get('pattern') === 'Chainmail') q.set('pattern', 'ChainmailRaised')
  const values = {
    view: readView(q),
    text: (q.get('text') || '').slice(0, 30),
  }
  for (const [key, choices] of Object.entries({
    pattern: patterns,
    color: colors,
    font: fonts,
  })) {
    if (Object.hasOwn(choices, q.get(key))) values[key] = q.get(key)
  }
  apply(values)
}
readLink()
window.onpopstate = readLink
for (const button of document.querySelectorAll('.toggle button'))
  button.onclick = () => {
    show(button.id)
    syncLink()
  }
$('home').onclick = scene.fit
$('plus').onclick = () => scene.zoom(0.8)
$('minus').onclick = () => scene.zoom(1.25)
$('reset').onclick = () => {
  apply({})
}
$('text').oninput = (e) => {
  state.text = e.target.value
  update()
}
$('clear').onclick = () => {
  state.text = $('text').value = ''
  update()
  $('text').focus()
}
$('font').onchange = (e) => {
  font(e.target.value)
  update()
}
$('expand').onclick = () => {
  const expanded = document.body.classList.toggle('expanded')
  $('expand').innerHTML = icon(expanded ? 'close' : 'expand')
  $('expand').title = expanded ? 'Exit expanded view' : 'Expand viewer'
  $('expand').setAttribute('aria-label', $('expand').title)
  document.querySelector('aside').inert = document.querySelector(
    'header',
  ).inert = expanded
}
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && document.body.classList.contains('expanded'))
    $('expand').click()
})
if (matchMedia('(pointer:coarse)').matches)
  $('zoomHint').textContent = 'Pinch to zoom'
$('share').onclick = () => {
  $('body').innerHTML =
    '<h2>Share design</h2><p>This link includes your grip text and design choices.</p><input aria-label="Design link" readonly><p><button id="copyLink">Copy link</button></p>'
  const field = $('body').querySelector('input')
  field.value = location.href
  $('modal').showModal()
  field.select()
  $('copyLink').onclick = async () => {
    try {
      await navigator.clipboard.writeText(field.value)
      $('copyLink').textContent = 'Copied!'
    } catch {
      field.select()
      $('copyLink').textContent = 'Select and copy the link above'
    }
  }
}
$('credits').onclick = () => {
  $('body').innerHTML =
    '<h2>Design credits</h2><p>Adapted from <a href="https://makerworld.com/en/models/980387">Nollva’s dice container</a> under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Updated shell, pockets, grip, tiles and wireframe lid.</p><p>Original dice icons by Lonnie Tapscott, The Noun Project, <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>.</p><p>Font and software licenses</p>' +
    [
      ...Object.keys(fonts),
      'dm-sans',
      'lora',
      'three',
      'opentype.js',
      'manifold-3d',
    ]
      .map(
        (k) =>
          '<a href="./licenses/' + k + '.txt">' + (fonts[k]?.[0] || k) + '</a>',
      )
      .join(' · ')
  $('modal').showModal()
}
