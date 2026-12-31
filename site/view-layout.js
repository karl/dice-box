// Layout expressed in the same millimetres as the meshes.
export const LID_CENTRE_Z = -23
export const LID_FLOOR_Y = 2.8
export const CAMERA_FOV = 28
export function readView(query) {
  const value = query.get('view')
  return ['open', 'grip', 'lid'].includes(value) ? value : 'closed'
}
export function removeRetiredViewOptions(query) {
  query.delete('contrast')
}

export function lidDistance(width, height) {
  // A 180 mm lid fits across the available width with a comfortable margin.
  return Math.max(210, 425 * height / width)
}
export function getViewPose(view, width, height) {
  const lid = view === 'lid'
  const grip = view === 'grip'
  const open = view === 'open' || lid
  const distance = lid ? lidDistance(width, height)
    : grip ? Math.max(61, 110 * height / width + 15)
    : Math.max((width / height < 1 ? 450 : 475) * height / width, open ? 305 : 260)
  return {
    distance, open: Number(open), focus: Number(lid),
    target: lid ? [0, LID_FLOOR_Y, LID_CENTRE_Z] : [0, grip ? 14.8 : open ? 6 : 13, 0],
    direction: lid ? [0, 1, 0.055] : grip ? [0.045, 0.055, 1] : open ? [0.28, 1.6, 1] : [0.25, 0.32, 1],
  }
}
export function baseClearance(width, height) {
  // Move the base beyond the fitted camera frustum before hiding it.
  return lidDistance(width, height) * Math.tan(CAMERA_FOV * Math.PI / 360) + 45
}
