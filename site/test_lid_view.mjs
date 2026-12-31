import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { PerspectiveCamera, Vector3, BufferGeometry, BufferAttribute, Mesh, MeshBasicMaterial, Raycaster } from 'three'
import { CAMERA_FOV, getViewPose, baseClearance, readView, removeRetiredViewOptions } from './view-layout.js'

const file = readFileSync(new URL('./public/RegularHexLid.bin', import.meta.url))
const view = new DataView(file.buffer, file.byteOffset, file.byteLength)
const n = view.getUint32(0,true)
const positions = new Float32Array(n)
for(let k=0;k<n;k++) positions[k]=view.getFloat32(4+4*k,true)
const indices = new Uint32Array((file.length-4-4*n)/4)
for(let k=0;k<indices.length;k++) indices[k]=view.getUint32(4+4*n+4*k,true)
const geo=new BufferGeometry()
geo.setAttribute('position',new BufferAttribute(positions,3))
geo.setIndex(new BufferAttribute(indices,1))
const lid=new Mesh(geo,new MeshBasicMaterial())
lid.rotation.x=-Math.PI/2
lid.position.z=-23
lid.updateMatrixWorld()
const pos=geo.attributes.position
const centres=[-70.8,-51.6,-29.1,-8,15.1,40,66.8]

for (const [width,height] of [[320,290],[390,360],[390,780],[820,650],[1200,520]]) {
  const pose=getViewPose('lid',width,height)
  assert.equal(pose.open,1)
  assert.equal(pose.focus,1)
  const target=new Vector3(...pose.target)
  const camera=new PerspectiveCamera(CAMERA_FOV,width/height,.5,2000)
  camera.position.copy(new Vector3(...pose.direction).setLength(pose.distance).add(target))
  camera.lookAt(target)
  camera.updateMatrixWorld()
  let minX=1,maxX=-1,minY=1,maxY=-1
  for(let i=0;i<pos.count;i++){
    const p=new Vector3().fromBufferAttribute(pos,i).applyMatrix4(lid.matrixWorld).project(camera)
    minX=Math.min(minX,p.x);maxX=Math.max(maxX,p.x)
    minY=Math.min(minY,p.y);maxY=Math.max(maxY,p.y)
  }
  assert.ok(minX>-.95 && maxX<.95 && minY>-.95 && maxY<.95, [width,height,minX,maxX,minY,maxY])
  assert.ok(maxX-minX>1.35, 'Lid too small')
  // Screen ordering matches the physical left-to-right dice row.
  const left=new Vector3(-70,2.8,-23).project(camera)
  const right=new Vector3(66,2.8,-23).project(camera)
  const above=new Vector3(0,2.8,-23-3.4).project(camera)
  const below=new Vector3(0,2.8,-23+6.9).project(camera)
  assert.ok(left.x < right.x && above.y > below.y)
  // Check the visible area directly on the actual engraving floors.
  const hits=centres.map(()=>[0,0])
  const ray=new Raycaster()
  for(let j=0;j<indices.length;j+=3){
    const tri=[0,1,2].map(k=>new Vector3().fromBufferAttribute(pos,indices[j+k]))
    if(!tri.every(p=>Math.abs(p.z-2)<.001 && Math.abs(p.y)<10.1 && Math.abs(p.x)<78.1))continue
    const centre=tri[0].clone().add(tri[1]).add(tri[2]).divideScalar(3)
    if(centre.y<0)continue // dice motifs, not labels
    const k=centres.reduce((best,x,i)=>Math.abs(x-centre.x)<Math.abs(centres[best]-centre.x)?i:best,0)
    const area=tri[1].clone().sub(tri[0]).cross(tri[2].clone().sub(tri[0])).length()/2
    const world=centre.applyMatrix4(lid.matrixWorld)
    ray.set(camera.position,world.clone().sub(camera.position).normalize())
    const first=ray.intersectObject(lid)[0]
    hits[k][0]+=area
    if(first && first.point.distanceTo(world)<.01)hits[k][1]+=area
  }
  assert.ok(hits.every(([all,visible])=>all>0 && visible/all>.60),hits)
  assert.ok(baseClearance(width,height)>0)
  console.log(width+'×'+height,'lid fits, correct orientation, visible dice cut areas',hits.map(([a,b])=>Math.round(100*b/a)+'%').join(' '))
}
for(const view of ['open','closed','grip']) assert.equal(getViewPose(view,800,600).focus,0)

const q=new URLSearchParams('pattern=Rhombi&view=lid&contrast=on')
assert.equal(readView(q),'lid')
removeRetiredViewOptions(q)
assert.equal(q.toString(),'pattern=Rhombi&view=lid')
for(const view of ['closed','open','grip','lid']) assert.equal(readView(new URLSearchParams({view})),view)
assert.equal(readView(new URLSearchParams('view=invalid')),'closed')
const html=readFileSync(new URL('./index.html',import.meta.url),'utf8')
assert.ok(html.includes('id="lid"') && !html.includes('id="contrast"'))
assert.deepEqual([...html.matchAll(/<button id="(closed|open|grip|lid)"/g)].map(m=>m[1]), ['closed','open','lid','grip'])
console.log('Four views, legacy links, and removed readability control verified')
