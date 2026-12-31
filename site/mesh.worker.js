import Module from 'manifold-3d'
import wasm from 'manifold-3d/manifold.wasm?url'
import opentype from 'opentype.js'
import { fonts } from './options.js'
import { GRIP_FLOOR_Y } from './grip-geometry.js'

const cache = new Map()
async function file(name) {
  if (!cache.has(name)) {
    cache.set(
      name,
      fetch(new URL(name, root))
        .then((response) => {
          if (!response.ok) throw Error('Asset unavailable')
          return response.arrayBuffer()
        })
        .catch((e) => {
          cache.delete(name)
          throw e
        }),
    )
  }
  return cache.get(name)
}

async function part(name) {
  const data = await file(name + '.bin')
  const size = new Uint32Array(data, 0, 1)[0]
  return {
    numProp: 3,
    vertProperties: new Float32Array(data, 4, size),
    triVerts: new Uint32Array(data, 4 + 4 * size),
  }
}

// Flatten TrueType quadratic curves before cutting the two halves in assembly coordinates.
function contours(font, text) {
  if ([...text].some((c) => !font.charToGlyphIndex(c))) throw Error('glyph')
  const paths = []
  let row
  for (const cmd of font.getPath(text, 0, 0, 100, { kerning: true }).commands) {
    if (cmd.type === 'Z') continue
    if (cmd.type === 'M') {
      row = []
      paths.push(row)
    }
    if (cmd.type === 'Q') {
      const [x, y] = row.at(-1)
      for (let i = 1; i < 8; i++) {
        const t = i / 8,
          s = 1 - t
        row.push([
          s * s * x + 2 * t * s * cmd.x1 + t * t * cmd.x,
          s * s * y - 2 * t * s * cmd.y1 - t * t * cmd.y,
        ])
      }
    }
    row.push([cmd.x, -cmd.y])
  }
  return paths
}
let engine
async function engrave(parts, text, key) {
  const font = opentype.parse(await file(key + '.ttf'))
  const paths = contours(font, text)
  engine ??= Module({ locateFile: () => wasm }).then((m) => {
    m.setup()
    return m
  })
  const { Manifold, Mesh, CrossSection } = await engine
  const objects = []
  function keep(obj) {
    objects.push(obj)
    return obj
  }
  function fit(shape) {
    const {
      min: [x, y],
      max: [r, t],
    } = shape.bounds()
    const s = Math.min(38 / (r - x), 9.4 / (t - y))
    return keep(
      keep(shape.translate([-(x + r) / 2, -(y + t) / 2])).scale([s, s]),
    )
  }
  try {
    let shape = fit(keep(new CrossSection(paths, 'NonZero')))
    const weight = fonts[key][2]
    if (weight) shape = fit(keep(shape.offset(weight, 'Round')))
    const cutter = keep(
      keep(keep(shape.extrude(2)).rotate([90, 0, 0])).translate([
        0, GRIP_FLOOR_Y, 14.8,
      ]),
    )
    const lidTool = keep(
      keep(cutter.rotate([180, 0, 0])).translate([0, 0, 29.6]),
    )
    return parts.map((part, i) => {
      const solid = keep(new Manifold(new Mesh(part)))
      const cut = keep(solid.subtract(i ? lidTool : cutter))
      if (!(solid.volume() > cut.volume())) throw Error('Empty cut')
      const { vertProperties, triVerts } = cut.getMesh()
      return { vertProperties, triVerts }
    })
  } finally {
    objects.reverse().forEach((o) => o.delete())
  }
}
self.onmessage = async ({ data: { id, pattern, text, font, base } }) => {
  try {
    // Dev and production workers have different paths relative to the document.
    root = base
    const parts = await Promise.all(
      ['Base', 'Lid'].map((p) => part(pattern + p)),
    )
    if (text) {
      try {
        self.postMessage({ id, parts: await engrave(parts, text, font) })
        return
      } catch (e) {
        console.warn(e)
        self.postMessage({
          id,
          parts,
          error:
            e.message === 'glyph'
              ? 'This font is missing a character. Try a different font.'
              : 'Could not engrave this text. Showing a plain grip.',
        })
        return
      }
    }
    self.postMessage({ id, parts })
  } catch (e) {
    console.error(e)
    self.postMessage({ id, error: 'Could not load the model. Please refresh.' })
  }
}
let root
