// Exercise the exact built worker and its WASM with a local file-backed worker
// shim; no browser or WebGL is required. Usage: node site/test_grip_worker.mjs docs
import assert from 'node:assert/strict'
import { fonts } from './options.js'
import { readFile, readdir } from 'node:fs/promises'
import { resolve, join } from 'node:path'
import { runInThisContext } from 'node:vm'
const dir = resolve(process.argv[2] || 'docs')
const worker = (await readdir(join(dir,'assets'))).find(s => /^mesh\.worker-.*\.js$/.test(s))
assert.ok(worker)
const filename = join(dir,'assets',worker)
const code = await readFile(filename,'utf8')
let reply
globalThis.self = {location: {href:'https://local.test/assets/'+worker},postMessage: value => {reply=value}}
globalThis.importScripts = () => {throw Error('Unexpected importScripts')}
const previousFetch=globalThis.fetch
const previousProcess=globalThis.process
globalThis.fetch=async url=>{
  const u=new URL(url)
  const bytes=await readFile(join(dir,u.pathname.slice(1)))
  if (u.pathname.endsWith('.wasm')) return new Response(bytes,{headers:{'Content-Type':'application/wasm'}})
  return new Response(bytes)
}
try {
  // Vite bundles worker-specific browser code; avoid Emscripten selecting
  // its Node-only loader in the shim.
  globalThis.process=undefined
  runInThisContext(code,{filename})
  for (const font of Object.keys(fonts)) {
    reply=null
    await self.onmessage({data:{id:1,pattern:'RegularHex',text:'Karl',font,base:'https://local.test/'}})
    assert.ok(reply && !reply.error,reply?.error)
    const counts=reply.parts.map(({vertProperties:v,triVerts:f},i)=>{
      const floorY=(i?1:-1)*14.132
      let count=0
      for(let j=0;j<f.length;j+=3) if ([f[j],f[j+1],f[j+2]].every(k=>
        Math.abs(v[k*3+1]-floorY)<0.0001 && Math.abs(v[k*3])<19.1 && v[k*3+2]>10)) count++
      return count
    })
    assert.ok(counts.every(n=>n>0),font+': '+counts)
    console.log(font,counts,'0.8 mm floor verified')
  }
} finally {
  globalThis.process=previousProcess
  globalThis.fetch=previousFetch
}
