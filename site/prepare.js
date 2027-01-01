// Publish only the two visible parts per exterior. Magnet width doesn't change the surface.
import { rmSync, mkdirSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs'
import { patterns, fonts, wraps, reliefs } from './options.js'
mkdirSync('public/licenses', { recursive: true })
writeFileSync('public/.nojekyll', '')
for (const file of ['qr.js', 'qr-encoder.js', 'measurements.js']) copyFileSync(file, 'public/' + file)
// Keep stale generated models out of incremental builds.
for (const part of ['Base', 'Lid'])
  rmSync('public/Chainmail' + part + '.bin', { force: true })
// Crop a representative section of the same artwork used by CAD.
for (const [key, [, x, folder = 'interlace', y = 0]] of Object.entries(wraps)) {
  const svg = readFileSync('../cad/' + folder + '/' + key + '-wrap.svg', 'utf8')
  const preview = svg.replace(/<svg[^>]*>/,
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + (x - 30) +
    ' ' + (y - 15) + ' 60 30" preserveAspectRatio="xMidYMid slice">')
  writeFileSync('public/' + key + '.svg', preview)
}
for (const key of Object.keys(reliefs))
  copyFileSync('../cad/relief/' + key + '.png', 'public/' + key + '.png')
for (const key of Object.keys(patterns)) {
  for (const part of ['Base', 'Lid']) {
    const data = readFileSync('../cad/models/' + key + '/' + part + '4.stl')
    const vertices = [],
      indices = [],
      map = new Map()
    for (let i = 0; i < data.readUInt32LE(80); i++) {
      for (let j = 0; j < 3; j++) {
        const pos = 96 + i * 50 + j * 12
        const xyz = [0, 4, 8].map((d) => data.readFloatLE(pos + d))
        const id = xyz.join(',')
        if (!map.has(id)) {
          map.set(id, vertices.length / 3)
          vertices.push(...xyz)
        }
        indices.push(map.get(id))
      }
    }
    writeFileSync(
      'public/' + key + part + '.bin',
      Buffer.concat([
        Buffer.from(new Uint32Array([vertices.length]).buffer),
        Buffer.from(new Float32Array(vertices).buffer),
        Buffer.from(new Uint32Array(indices).buffer),
      ]),
    )
  }
}
for (const [key, [, path]] of Object.entries(fonts)) {
  const src = key === 'Serif' ? 'fonts/' : '../cad/fonts/'
  copyFileSync(src + path, 'public/' + key + '.ttf')
  copyFileSync(
    src +
      (key === 'Serif' ? 'LICENSE_DEJAVU' : path.split('/')[0] + '/OFL.txt'),
    'public/licenses/' + key + '.txt',
  )
}
for (const lib of [
  'three',
  'manifold-3d',
  'opentype.js',
  '@fontsource-variable/dm-sans',
  '@fontsource-variable/lora',
]) {
  copyFileSync(
    'node_modules/' + lib + '/LICENSE',
    'public/licenses/' + lib.split('/').pop() + '.txt',
  )
}
