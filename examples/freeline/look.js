// How things look: the quarter (baked sun and sky light, tiling surfaces), the sky, and the runner's cloth.
import * as T from 'three';
export const SUNC = new T.Color(1, .925, .80), HAZE = 'vec3(.475,.59,.72)';
// AgX with the film's "medium high contrast" look
T.ShaderChunk.tonemapping_pars_fragment = T.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', 'vec3 CustomToneMapping( vec3 color ) { vec3 c = AgXToneMapping( color ); c = pow( max( c, vec3( 0. ) ), vec3( 1.20 ) ) * 1.16; float l = dot( c, vec3( .2126, .7152, .0722 ) ); return clamp( mix( vec3( l ), c, 1.14 ), 0., 1. ); }');
const image = u => new Promise((a, b) => { const i = new Image(); i.onload = () => a(i); i.onerror = () => b(new Error(u)); i.src = u });
async function tiles(url, n, size, srgb, aniso) {
  const im = await image(url), k = im.width, c = document.createElement('canvas'); c.width = c.height = size; const x = c.getContext('2d', { willReadFrequently: true }), d = new Uint8Array(size * size * 4 * n);
  for (let i = 0; i < n; i++) { x.drawImage(im, 0, i * k, k, k, 0, 0, size, size); d.set(x.getImageData(0, 0, size, size).data, i * size * size * 4); await 0 }
  const t = new T.DataArrayTexture(d, size, size, n); t.format = T.RGBAFormat; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t;
}
export const lite = { value: 0 };                                             // 1 = weak phone: no small bumps, no rain streaks
export async function city(R, sun) {
  const [meta, buf, tA, tN, li] = await Promise.all([fetch('city.json').then(r => r.json()), fetch('city.bin').then(r => r.arrayBuffer()), tiles('tex.jpg', 6, 1024, true, Math.min(4, R.capabilities.getMaxAnisotropy())), tiles('nor.jpg', 6, 512, false, 1), image('light.jpg')]);
  const n = meta.verts, g = new T.BufferGeometry(); let o = 0; const at = (C, k, c, norm) => { const a = new C(buf, o, k * c); o += a.byteLength; return new T.BufferAttribute(a, c, norm) };
  g.setAttribute('position', at(Float32Array, n, 3)); g.setAttribute('uva', at(Float32Array, n, 2)); g.setAttribute('uvl', at(Uint16Array, n, 2, true)); g.setAttribute('normal', at(Int8Array, n, 4, true)); g.setAttribute('tint', at(Uint8Array, n, 4, true)); g.setIndex(at(Uint32Array, meta.index, 1));
  const L = new T.Texture(li); L.colorSpace = T.NoColorSpace; L.generateMipmaps = false; L.minFilter = L.magFilter = T.LinearFilter; L.needsUpdate = true;
  const m = new T.MeshLambertMaterial(); m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uLite: lite, tA: { value: tA }, tN: { value: tN }, tL: { value: L }, uSunW: { value: sun } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uva, uvl; attribute vec4 tint; varying vec2 vA, vL; varying vec3 vT, vG, vW; flat varying float vK;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvA = uva; vL = uvl; vT = tint.rgb * 2.008; vK = floor(tint.a * 255. + .5); vG = normal; vW = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform highp sampler2DArray tA, tN; uniform sampler2D tL; uniform vec3 uSunW; uniform float uLite; varying vec2 vA, vL; varying vec3 vT, vG, vW; flat varying float vK;`).replace('#include <map_fragment>', `
      float sc = vK < .5 ? .4 : vK < 1.5 ? .3333 : vK < 2.5 ? .5319 : vK < 3.5 ? .5 : vK < 4.5 ? .625 : 1.; vec2 q = vec2(vA.x, -vA.y) * sc; vec3 G = normalize(vG); bool wall = abs(G.y) < .5;
      diffuseColor.rgb = texture(tA, vec3(q, vK)).rgb * vT; float far = distance(cameraPosition, vW); vec2 ax = dFdx(vA), ay = dFdy(vA); float lod = 10. + .5 * log2(max(1e-12, max(dot(ax, ax), dot(ay, ay)))); if (vK < 2.5) { float big = textureLod(tA, vec3(vA.yx * .043, 3.), lod - 4.54).r; big *= far < 60. ? textureLod(tA, vec3(vA * .13 + .37, 3.), lod - 2.94).g : .84; diffuseColor.rgb *= .42 + .80 * big; }
      if (wall && vK < 3.5 && far < 70. && uLite < .5) { vec2 k = vec2(.31, .021); float st = textureLod(tA, vec3(vA * k, 3.), lod - 1.7).g; diffuseColor.rgb *= mix(1., smoothstep(.70, .90, st), .38); }
      vec3 nt = vec3(0., 0., 1.); if (far < 26. && uLite < .5) nt = mix(textureLod(tN, vec3(q, vK), lod - 1. + log2(sc)).xyz * 2. - 1., nt, smoothstep(16., 26., far)); vec3 tx = wall ? normalize(cross(vec3(0., 1., 0.), G)) : vec3(1., 0., 0.), ty = wall ? vec3(0., 1., 0.) : vec3(0., 0., 1.); vec3 Nw = normalize(G * nt.z + (tx * nt.x + ty * nt.y) * .9); vec3 Lm = texture2D(tL, vL).rgb; Lm.gb *= Lm.gb;`)
    .replace('#include <lights_fragment_begin>', `
      float sh = 1.;
      #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
        DirectionalLightShadow ds = directionalLightShadows[ 0 ]; sh = getShadow( directionalShadowMap[ 0 ], ds.shadowMapSize, ds.shadowIntensity, ds.shadowBias, ds.shadowRadius, vDirectionalShadowCoord[ 0 ] );
      #endif
      float g0 = max(.12, dot(G, uSunW)), bump = clamp(dot(Nw, uSunW) / g0, 0., 1.9); vec3 E = vec3(1.464, 1.354, 1.171) * Lm.r * bump * sh + vec3(.44, .56, .76) * (Lm.g * .95 + .05) * (.86 + .14 * Nw.y) + vec3(.40, .345, .28) * Lm.b;
      vec3 H = normalize(uSunW + normalize(cameraPosition - vW)); if (vK > 4.5) E += vec3(1.2) * pow(max(0., dot(Nw, H)), 60.) * Lm.r / max(diffuseColor.r, .05);
      reflectedLight.directDiffuse = diffuseColor.rgb * E;`).replace('#include <lights_fragment_maps>', '').replace('#include <lights_fragment_end>', '').replace('#include <opaque_fragment>', `outgoingLight = mix(${HAZE}, outgoingLight, exp(-far / 620.));\n#include <opaque_fragment>`);
  };
  // cut into blocks: what is behind the camera is skipped, and near blocks are drawn first, so hidden walls cost nothing
  const P = g.attributes.position.array, I = g.index.array, K = g.attributes.tint.array, cells = new Map(), group = new T.Group();
  for (let i = 0; i < I.length; i += 6) { let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, z0 = 1e9, z1 = -1e9; for (const j of [I[i], I[i + 1], I[i + 2], I[i + 5]]) { x0 = Math.min(x0, P[j * 3]); x1 = Math.max(x1, P[j * 3]); y0 = Math.min(y0, P[j * 3 + 1]); y1 = Math.max(y1, P[j * 3 + 1]); z0 = Math.min(z0, P[j * 3 + 2]); z1 = Math.max(z1, P[j * 3 + 2]) } const w = Math.max(x1 - x0, z1 - z0), near = Math.hypot((x0 + x1) / 2, (z0 + z1) / 2 - 38) < 62, bit = near && y1 - y0 < .06 && w < .16, s = near ? 15 : 34, k = w > 60 ? 'ground' : (bit ? 'bit' : near ? 'n' : 'f') + Math.floor((x0 + x1) / 2 / s) + ',' + Math.floor((z0 + z1) / 2 / s); let c = cells.get(k); if (!c) cells.set(k, c = { t: [], b: new T.Box3() }); for (let j = 0; j < 6; j++) c.t.push(I[i + j]); c.b.min.min(new T.Vector3(x0, y0, z0)); c.b.max.max(new T.Vector3(x1, y1, z1)) }
  let at_ = 0; const J = new Uint32Array(I.length), bits = []; for (const c of cells.values()) { c.o = at_; J.set(c.t, at_); at_ += c.t.length } const ix = new T.BufferAttribute(J, 1);
  for (const [k, c] of cells) { const q = new T.BufferGeometry(); for (const n in g.attributes) q.setAttribute(n, g.attributes[n]); q.setIndex(ix); q.setDrawRange(c.o, c.t.length); q.boundingBox = c.b; q.boundingSphere = c.b.getBoundingSphere(new T.Sphere()); const M = new T.Mesh(q, m); M.receiveShadow = true; M.matrixAutoUpdate = false; if (k[0] === 'b') bits.push(M); if (k === 'ground') M.renderOrder = 1; group.add(M) }
  const order = [...group.children]; // three sorts by origin, and every block shares one: sort them here instead
  const near = p => { for (const M of order) { const b = M.geometry.boundingBox; M.userData.d = k3(b, p); if (M.renderOrder < 1 || M.userData.o) { M.renderOrder = Math.min(.9, M.userData.d / 400); M.userData.o = 1 } } for (const M of bits) M.visible = M.userData.d < 30 }, k3 = (b, p) => b.distanceToPoint(p);
  return { mesh: group, meta, near };
}
export async function sky() {
  const t = new T.Texture(await image('sky.jpg')); t.colorSpace = T.SRGBColorSpace; t.wrapS = T.RepeatWrapping; t.generateMipmaps = false; t.minFilter = T.LinearFilter; t.needsUpdate = true;
  const m = new T.ShaderMaterial({ uniforms: { t: { value: t } }, side: T.BackSide, depthWrite: false, vertexShader: 'varying vec3 d; void main() { d = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }', fragmentShader: 'uniform sampler2D t; varying vec3 d; void main() { vec3 n = normalize(d); vec2 u = vec2(.5 + atan(n.z, n.x) / 6.2831853, (degrees(asin(clamp(n.y, -1., 1.))) + 20.) / 110.); gl_FragColor = vec4(textureLod(t, u, 0.).rgb * 1.4, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const M = new T.Mesh(new T.SphereGeometry(10, 48, 32), m); M.frustumCulled = false; M.renderOrder = 5; return M;
}
// parts: skin, top, shorts, socks, shoes, beanie, mask, pack, straps
const A = [[.020, .020, .024], [.68, .61, .48], [.030, .125, .145], [.76, .75, .71], [.82, .28, .03], [.68, .33, .03], [.82, .81, .77], [.030, .125, .145], [.024, .025, .028], [.024, .025, .028]], B = [[0, 0, 0], [.57, .13, .04], [0, 0, 0], [0, 0, 0], [.80, .78, .72], [0, 0, 0], [.008, .008, .01], [.024, .025, .028], [0, 0, 0], [0, 0, 0]];
export function dress(root) {
  let mesh; root.traverse(o => { if (o.isSkinnedMesh) mesh = o }); const g = mesh.geometry; g.setAttribute('part', g.attributes.color); g.deleteAttribute('color'); g.setAttribute('bind', g.attributes.position.clone());
  const u = { cA: { value: A.map(c => new T.Color(...c)) }, cB: { value: B.map(c => new T.Color(...c)) }, sway: { value: [new T.Vector3(), new T.Vector3(), new T.Vector3()] }, uTime: { value: 0 }, uWind: { value: 0 }, uSky: { value: 1 } };
  const vert = s => s.replace('#include <common>', '#include <common>\nattribute vec4 part; attribute vec3 bind; uniform vec3 sway[3]; uniform float uTime, uWind; varying vec3 vB, vWN; varying vec3 vP;').replace('#include <skinning_vertex>', '#include <skinning_vertex>\nfloat id = floor(part.x * 255. + .5); vB = bind; vP = vec3(id, part.y, part.z); if (part.y > .001) { vec3 s = id < 1.5 ? sway[0] : id < 2.5 ? sway[1] : sway[2]; float ph = bind.x * 19. + bind.y * 9.; transformed += s * part.y + (id < 2.5 ? .012 : .0) * uWind * part.y * vec3(sin(uTime * 17. + ph), .4 * sin(uTime * 23. + ph * 1.3), cos(uTime * 14. + ph)); }');
  const m = new T.MeshLambertMaterial({ side: T.DoubleSide, shadowSide: T.DoubleSide }); m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); s.vertexShader = vert(s.vertexShader).replace('#include <defaultnormal_vertex>', '#include <defaultnormal_vertex>\nvWN = normalize(mat3(modelMatrix) * objectNormal);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform vec3 cA[10], cB[10]; uniform float uSky; varying vec3 vB, vWN, vP; float h3(vec3 p) { p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fold; float kind;`).replace('#include <map_fragment>', `
      kind = floor(vP.x + .5); int k = int(kind); vec3 c = cA[k]; if (kind == 1.) c = mix(c, cB[1], step(1.045, vB.y) * step(vB.y, 1.125)); else if (kind == 4.) c = mix(c, cB[4], step(vB.y, .027)); else if (kind == 7.) c = mix(c, cB[7], step(vB.y, 1.235)); else c = mix(c, cB[k], step(.5, vP.z));
      if (kind == 7.) { float zip = abs(vB.y - 1.30 - .01 * sin(vB.x * 20.)); c = mix(c, vec3(.55, .30, .03), step(zip, .0035)); } if (kind == 3.) c *= .86 + .14 * step(.5, fract(vB.y * 160.)); if (kind == 5.) c *= .72 + .28 * smoothstep(.1, .5, abs(fract(atan(vB.x, vB.z) * 12.) - .5));
      bool cloth = kind == 1. || kind == 2. || kind == 0.; fold = cloth ? 1.4 * n3(vB * vec3(30., 11., 30.)) : .5 * n3(vB * 60.); c *= .84 + .16 * fold; diffuseColor.rgb = c;`)
    .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{ vec3 px = dFdx(vViewPosition), py = dFdy(vViewPosition); float a = kind == 1. || kind == 2. ? .012 : .004; float dx = dFdx(fold) * a, dy = dFdy(fold) * a; vec3 r1 = cross(py, normal), r2 = cross(normal, px); float det = dot(px, r1); normal = normalize(abs(det) * normal - sign(det) * (dx * r1 + dy * r2)); }')
    .replace('#include <lights_fragment_end>', 'vec3 W = normalize(vWN) * (gl_FrontFacing ? 1. : -1.); float up = W.y * .5 + .5; reflectedLight.indirectDiffuse += diffuseColor.rgb * mix(vec3(.26, .235, .20), vec3(.46, .58, .78), up) * uSky; float rim = pow(1. - saturate(dot(normal, normalize(vViewPosition))), 3.); reflectedLight.indirectDiffuse += vec3(.16, .20, .27) * rim * uSky * (kind == 0. ? .55 : .3);');
  };
  mesh.material = m; mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; const d = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking }); d.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = vert(s.vertexShader) }; mesh.customDepthMaterial = d; return { mesh, u };
}
