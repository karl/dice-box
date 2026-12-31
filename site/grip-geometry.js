// Millimetres, matching CAD Dimensions in cad/parameters.py.
export const GRIP_FACE_Y = -14.932
export const GRIP_ENGRAVING_DEPTH = 0.8
export const GRIP_FLOOR_Y = GRIP_FACE_Y + GRIP_ENGRAVING_DEPTH

export function isGripFloor(x, y, z) {
  return Math.abs(Math.abs(y) - Math.abs(GRIP_FLOOR_Y)) < 0.002 &&
    Math.abs(x) < 19.1 && z > 10
}
