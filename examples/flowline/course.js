// The rooftop line: boxes, which trick goes where, and the camera. Used by the preview and by the Blender film.
export const boxes = [
  { n: 'roofA', x0: -5, x1: 6, y0: -14, y1: 0, z0: -9, z1: 8 }, { n: 'parapetA', x0: -5, x1: 6, y0: 0, y1: .95, z0: 6.2, z1: 8 },
  { n: 'roofB', x0: -6, x1: 5, y0: -14, y1: -1.7, z0: 8, z1: 21.4 }, { n: 'vent', x0: -1.3, x1: 1.5, y0: -1.7, y1: -.75, z0: 14.2, z1: 14.9 },
  { n: 'roofC', x0: -4.5, x1: 7, y0: -14, y1: -1.7, z0: 24, z1: 33 }, { n: 'stair', x0: -4.5, x1: 3.2, y0: -1.7, y1: .5, z0: 33, z1: 41.5 },
  { n: 'roofD', x0: -7, x1: 6, y0: -14, y1: -2.6, z0: 44, z1: 72 }, { n: 'curb', x0: -7, x1: 6, y0: -2.6, y1: -1.75, z0: 63.2, z1: 63.9 }];
export const tricks = [[7.2, 'front'], [20, 'side'], [40.4, 'full']], flat = [[27.2, 'webster'], [54.5, 'front']];
export function director(p, c) { let a = 0, b = 0; return () => { const z = c.root.position.z; if (a < tricks.length && z > tricks[a][0] - 1.6) p.trick = tricks[a++][1]; if (b < flat.length && z > flat[b][0] && p.flip(flat[b][1])) b++ } }
