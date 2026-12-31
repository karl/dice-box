// Object-space marble inclusions, shared by the viewer and WebGL regression test.
export const graniteShader = `
float graniteSpeckle(vec3 printPoint) {
  vec3 p = printPoint / 0.7;
  vec3 cell = floor(p);
  vec3 local = fract(p);
  // Each sphere is centred anywhere in its cell, not just the middle.
  // A cell boundary must not cut off an inclusion; inspect the closest
  // neighbour on each axis too (2^3 cells). The maximum filtered radius
  // is .165 + .24 < .5, so farther neighbours cannot contribute.
  vec3 dir = 2.0 * step(vec3(.5), local) - 1.0;
  float pixelRadius = max(length(dFdx(p)), length(dFdy(p))) * .5;
  float edge = clamp(pixelRadius, .012, .24);
  float fleck = 0.0;
  for (int x = 0; x < 2; ++x) {
    for (int y = 0; y < 2; ++y) {
      for (int z = 0; z < 2; ++z) {
        vec3 offset = vec3(float(x), float(y), float(z)) * dir;
        vec3 c = cell + offset;
        float seed = fract(sin(dot(c, vec3(179.2, 83.1, 193.3))) * 43758.5453);
        if (seed >= .25) {
          vec3 centre = fract(sin(vec3(
            dot(c, vec3(127.1, 311.7, 74.7)),
            dot(c, vec3(269.5, 183.3, 246.1)),
            dot(c, vec3(113.5, 271.9, 124.6))
          )) * 43758.5453);
          float radius = mix(.105, .165, seed);
          float d = length(local - offset - centre);
          float speck = 1.0 - smoothstep(max(0.0, radius - edge), radius + edge, d);
          // Same anti-aliasing and sub-pixel suppression as before.
          speck *= min(1.0, radius * radius / max(pixelRadius * pixelRadius, .0001));
          fleck = max(fleck, speck);
        }
      }
    }
  }
  return fleck;
}
`;
