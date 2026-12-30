import { MathUtils, Spherical } from 'three'

// Ease in and out on a shared, fixed-duration clock, independent of frame rate.
export const VIEW_DURATION = 1200
export function viewProgress(elapsed) {
  const t = MathUtils.clamp(elapsed / VIEW_DURATION, 0, 1)
  return t * t * (3 - 2 * t)
}

// Follow the shortest orbit around the model. Interpolate zoom proportionally
// so the camera never travels through the box or appears to stop at long range.
export function interpolateOrbit(from, to, t) {
  const angle = MathUtils.euclideanModulo(to.theta - from.theta + Math.PI, 2 * Math.PI) - Math.PI
  return new Spherical(
    from.radius * Math.pow(to.radius / from.radius, t),
    MathUtils.lerp(from.phi, to.phi, t),
    from.theta + angle * t,
  )
}
