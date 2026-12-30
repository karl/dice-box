import assert from 'node:assert/strict'
import { Spherical, Vector3 } from 'three'
import { VIEW_DURATION, viewProgress, interpolateOrbit } from './view-transition.js'
const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} != ${b}`)
assert.equal(viewProgress(-10), 0)
assert.equal(viewProgress(0), 0)
assert.equal(viewProgress(VIEW_DURATION / 2), 0.5)
assert.equal(viewProgress(VIEW_DURATION), 1)
assert.equal(viewProgress(VIEW_DURATION * 2), 1)
assert.ok(viewProgress(VIEW_DURATION / 4) < 0.25)
assert.ok(viewProgress(VIEW_DURATION * 3 / 4) > 0.75)
const from = new Spherical(260, 1.2, 3.1), to = new Spherical(61, 1.5, -3.1)
const mid = interpolateOrbit(from, to, 0.5)
near(mid.radius, Math.sqrt(260 * 61))
near(mid.theta, Math.PI)
near(mid.phi, 1.35)
for (const [t, endpoint] of [[0, from], [1, to]]) {
  assert.ok(new Vector3().setFromSpherical(interpolateOrbit(from, to, t)).distanceTo(new Vector3().setFromSpherical(endpoint)) < 1e-9)
}
// An interrupted transition starts exactly where the previous one left off.
const resumed = interpolateOrbit(mid, from, 0)
near(resumed.radius, mid.radius)
near(resumed.theta, mid.theta)
near(resumed.phi, mid.phi)
console.log('Shared easing, exact endpoints, shortest orbit and interrupted pose passed')
