export const patterns = {
  RegularHex: 'Hexagons',
  Triangles: 'Triangles',
  Rhombi: 'Rhombi',
  OctagonDiamond: 'Octagons',
  Masonry: 'Masonry',
  Herringbone: 'Herringbone',
  Smooth: 'Smooth',
}
export const fonts = {
  Medieval: ['MedievalSharp', 'medievalsharp/MedievalSharp.ttf', 0.12],
  Serif: ['DejaVu Serif Bold', 'DejaVuSerif-Bold.ttf', 0],
  Almendra: ['Almendra Bold Italic', 'almendra/Almendra-BoldItalic.ttf', 0.1],
  Uncial: ['Uncial Antiqua', 'uncialantiqua/UncialAntiqua-Regular.ttf', 0.08],
  Pirata: ['Pirata One', 'pirataone/PirataOne-Regular.ttf', 0.08],
}
// Approximate Bambu Lab shades from SpoolmanDB, with finish tuned for the viewer lighting.
export const colors = {
  BambuGreen: { name: 'Bambu Green', type: 'PLA Basic', hex: '#00AE42' },
  BrightGreen: { name: 'Bright Green', type: 'PLA Basic', hex: '#BECF00' },
  JadeWhite: { name: 'Jade White', type: 'PLA Basic', hex: '#FFFFFF' },
  IvoryWhite: {
    name: 'Ivory White',
    type: 'PLA Matte',
    hex: '#FFFCF4',
    roughness: 0.94,
  },
  NeonCity: {
    name: 'Neon City',
    type: 'PLA Silk Multi-Color',
    hex: '#0047BB',
    second: '#BB22A3',
    roughness: 0.36,
    metalness: 0.25,
  },
  TitanGray: {
    name: 'Titan Gray',
    type: 'PLA Silk+',
    hex: '#5F6367',
    roughness: 0.36,
    metalness: 0.3,
  },
  BlackWalnut: {
    name: 'Black Walnut',
    type: 'PLA Wood',
    hex: '#4F3F24',
    roughness: 0.91,
    grain: true,
  },
  RedGranite: {
    name: 'Red Granite',
    type: 'PLA Marble',
    hex: '#AD4E38',
    roughness: 0.84,
    flecks: true,
  },
  TranslucentRed: {
    name: 'Red',
    type: 'PLA Translucent',
    hex: '#B50011',
    roughness: 0.42,
    translucent: true,
  },
  MatteWhite: {
    name: 'White',
    type: 'PETG Matte',
    hex: '#FFFFFF',
    roughness: 0.98,
  },
}
