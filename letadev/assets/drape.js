// Clothes that were simulated in Blender, live in the browser. scripts/drape.py solves the cloth on recorded play, scripts/drape_learn.py boils thousands of frames down to a few dozen shapes and a small network
// that knows, from how the body moves now and moved a moment ago, how much of each shape to show. Folds, weight and lag are the simulation's; the cost is a fraction of a millisecond, whatever the number of polygons.
//   const d = await Drape.load(THREE, skinnedMesh, 'drape.bin')     d.patch(shader) in onBeforeCompile of the material and of customDepthMaterial
//   every frame, after the pose is final: d.step(dt)                d.reset() after a teleport
//   given the renderer, load() mixes the shapes once per frame in a pass of its own (points of cloth, not pixels), and picture and shadow just read the result: a third of the work
//   d.G[i].motion: how fast garment i moves on the body, m/s (its rustle), d.speed: air past it
//   d.solids = [{ a: bone, b: bone, r }, …]: capsules (forearms, hands) no cloth may enter, whatever the network says
const { exp, min, max, hypot, abs } = Math, TAU = [.05, .15, .45];
// what the cloth feels: joints of the wearer, which way is down, wind of its own speed, turning and jolts, each with three memories. M: 16 numbers per bone (world), names: bones
export class Feel {
  constructor(joints, hips) { this.J = joints; this.h = hips; this.n = joints.length * 6 + 15; this.r = new Float32Array(this.n); this.m = TAU.map(() => new Float32Array(this.n)); this.out = new Float32Array(this.n * 4); this.p = [0, 0, 0]; this.v = [0, 0, 0]; this.a = [0, 0, 0]; this.R = new Float32Array(9); this.on = false }
  step(M, dt) {
    const { J, h, r, p, v, a, R } = this; let o = 0; const c = (b, i, j) => M[b * 16 + j * 4 + i];
    for (const [k, q] of J) for (let j = 0; j < 2; j++) for (let i = 0; i < 3; i++) r[o++] = c(q, 0, i) * c(k, 0, j) + c(q, 1, i) * c(k, 1, j) + c(q, 2, i) * c(k, 2, j);
    const P = [c(h, 0, 3), c(h, 1, 3), c(h, 2, 3)], fresh = !this.on; if (fresh) { this.p = [...P]; v.fill(0); a.fill(0) } const q = this.p, w = [0, 0, 0], ev = 1 - exp(-dt / .02), ea = 1 - exp(-dt / .03);
    for (let i = 0; i < 3; i++) { const nv = max(-14, min(14, (P[i] - q[i]) / dt)), o_ = v[i]; v[i] += (nv - v[i]) * (fresh ? 1 : ev); a[i] += (max(-45, min(45, (v[i] - o_) / dt)) - a[i]) * (fresh ? 0 : ea) }
    if (!fresh) { const S = (i, j) => { let s = 0; for (let k = 0; k < 3; k++) s += c(h, i, k) * R[k * 3 + j]; return s }; w[0] = (S(2, 1) - S(1, 2)) / 2 / dt; w[1] = (S(0, 2) - S(2, 0)) / 2 / dt; w[2] = (S(1, 0) - S(0, 1)) / 2 / dt } for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) R[j * 3 + i] = c(h, i, j); this.p = P;
    const sp = hypot(...v), into = (x, y, z, s) => { for (let i = 0; i < 3; i++) r[o++] = (c(h, 0, i) * x + c(h, 1, i) * y + c(h, 2, i) * z) * s }; into(0, -1, 0, 1); into(...v, .2); into(...v, .04 * sp); into(...w, .15); into(...a, .06);
    this.out.set(r); this.m.forEach((m, k) => { const e = fresh ? 1 : 1 - exp(-dt / TAU[k]); for (let i = 0; i < this.n; i++) m[i] += (r[i] - m[i]) * e; this.out.set(m, this.n * (k + 1)) }); this.on = true; return this.out }
}
export class Drape {
  static async load(T, mesh, url, renderer) { let b = await (await fetch(url)).arrayBuffer(); const u = new Uint8Array(b, 0, 2); if (u[0] === 31 && u[1] === 139) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); return new Drape(T, mesh, b, renderer) }
  constructor(T, mesh, buf, renderer) {
    const hl = new DataView(buf).getUint32(0, true), H = this.H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))), at = 4 + hl, F = (o, n) => new Float32Array(buf.slice(at + o, at + o + n * 4)); this.T = T; this.mesh = mesh; const sk = mesh.skeleton, bone = n => sk.bones.findIndex(b => b.name === n || b.name === T.PropertyBinding.sanitizeNodeName(n)); this.used = new Set(); this.M = new Float32Array(sk.bones.length * 16);
    this.G = H.garments.map(g => { const J = g.joints.map(q => q.map(bone)), h = bone(H.hips); J.flat().concat(h).forEach(i => this.used.add(i)); const q = { ...g, feel: new Feel(J, h), mean: F(g.mean, g.in), std: F(g.std, g.in), W: g.layers.map(([o, r, c]) => ({ w: F(o, r * c), b: F(o + r * c * 4, r), r, c, y: new Float32Array(r) })), S: g.line && F(g.line[0], g.line[1] * (g.line[2] + 1)), z: new Float32Array(g.k), motion: 0 }; q.x = new Float32Array(g.in); return q });
    // shapes: one texel for the shift and one for the turn of the normal, per point and shape
    const K = H.k, w = H.w, h = H.h, n_ = w * h, src = new Uint8Array(buf, at + H.shapes, n_ * 2 * K * 3), px = new Uint8Array(n_ * 2 * K * 4); for (let l = 0; l < 2 * K; l++) for (let c = 0; c < 3; c++) { const a = (l * 3 + c) * n_; for (let i = 0, o = l * n_ * 4 + c; i < n_; i++, o += 4) px[o] = src[a + i] } this.tex = new T.DataArrayTexture(px, w, h, 2 * K); this.tex.format = T.RGBAFormat; this.tex.type = T.UnsignedByteType; this.tex.minFilter = this.tex.magFilter = T.NearestFilter; this.tex.generateMipmaps = false; this.tex.needsUpdate = true;
    this.zs = new Float32Array(K * 4 * this.G.length); this.zt = new T.DataTexture(this.zs, K, this.G.length, T.RGBAFormat, T.FloatType); this.zt.minFilter = this.zt.magFilter = T.NearestFilter; const n = mesh.geometry.attributes.position.count, id = new Float32Array(n).fill(-1); for (let g = 0; g < this.G.length; g++) for (let i = 0; i < this.G[g].count; i++) id[this.G[g].first + i] = this.G[g].at + i + g * 1e6 / 4; mesh.geometry.setAttribute('drape', new T.BufferAttribute(id, 1));
    this.solids = []; this.u = { tShape: { value: this.tex }, tZ: { value: this.zt }, uSolid: { value: Array.from({ length: 12 }, () => new T.Vector4(0, -99, 0, 0)) }, uFlap: { value: new T.Vector4() } };
    this.R = renderer && (renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float')) ? renderer : null; if (this.R) {
      this.rt = new T.WebGLRenderTarget(w, h, { count: 2, type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false, generateMipmaps: false }); this.u.tP = { value: this.rt.textures[0] }; this.u.tQ = { value: this.rt.textures[1] }; const ends = this.G.map(g => g.at + g.count);
      const m = new T.RawShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, uniforms: { tShape: this.u.tShape, z: { value: this.zs } }, vertexShader: 'in vec3 position; void main() { gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `precision highp float; precision highp int; uniform highp sampler2DArray tShape; uniform vec4 z[${K * this.G.length}]; layout(location = 0) out vec4 P; layout(location = 1) out vec4 Q;
void main() { ivec2 q = ivec2(gl_FragCoord.xy); int i = q.y * ${w} + q.x, g = 0; ${ends.slice(0, -1).map(e => `if (i >= ${e}) g += ${K};`).join(' ')} P = Q = vec4(0.); for (int k = 0; k < ${K}; k++) { vec2 c = z[g + k].xy; P.xyz += (texelFetch(tShape, ivec3(q, k * 2), 0).xyz * 255. - 128.) * c.x; Q.xyz += (texelFetch(tShape, ivec3(q, k * 2 + 1), 0).xyz * 255. - 128.) * c.y; } }` });
      const tri = new T.BufferGeometry(); tri.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); this.quad = new T.Mesh(tri, m); this.quad.frustumCulled = false; this.cam = new T.Camera() }
    this.time = 0; this.speed = 0; this.reset();
  }
  reset() { for (const g of this.G) g.feel.on = false }
  step(dt) {
    if (!(dt > 0)) return; const B = this.mesh.skeleton.bones, { M, zs, H } = this; for (const i of this.used) M.set(B[i].matrixWorld.elements, i * 16); let mv = 0;
    this.G.forEach((g, gi) => { mv = 0; const f = g.feel.step(M, dt), x = g.x; for (let i = 0; i < g.in; i++) x[i] = max(-5, min(5, (f[i] - g.mean[i]) / g.std[i])); let y = x;
      g.W.forEach((L, l) => { const o = L.y, { w, b, r, c } = L, last = l === g.W.length - 1; for (let i = 0; i < r; i++) { let s = b[i]; const k = i * c; for (let j = 0; j < c; j++) s += w[k + j] * y[j]; o[i] = last ? s : s > 0 ? s : .1 * s } y = o }); if (g.S) { const S = g.S, c = g.in, b = g.k * c; for (let i = 0; i < g.k; i++) { let s = S[b + i]; const k = i * c; for (let j = 0; j < c; j++) s += S[k + j] * x[j]; y[i] += s } }
      for (let k = 0; k < g.k; k++) { mv += ((y[k] - g.z[k]) * g.amp[k]) ** 2; g.z[k] = y[k]; const o = (gi * H.k + k) * 4; zs[o] = y[k] * g.sp[k]; zs[o + 1] = y[k] * g.sn[k] } g.motion += (min(6, mv ** .5 / dt) - g.motion) * min(1, dt * 22) });
    if (this.R) { const R = this.R, t = R.getRenderTarget(), ac = R.autoClear; R.autoClear = false; R.setRenderTarget(this.rt); R.render(this.quad, this.cam); R.setRenderTarget(t); R.autoClear = ac } else this.zt.needsUpdate = true;
    const v = this.G[0].feel.v; this.speed = hypot(...v); this.time += dt; this.u.uFlap.value.set(this.time % 628.318, min(1.5, max(0, this.speed - 1.5) / 6), 0, 0);       // what stands away from the body shivers in the wind
    const p = this.pa ??= new this.T.Vector3(); this.solids.slice(0, 6).forEach((s, i) => { p.setFromMatrixPosition(s.a.matrixWorld); this.u.uSolid.value[i * 2].set(p.x, p.y, p.z, s.r); p.setFromMatrixPosition(s.b.matrixWorld); this.u.uSolid.value[i * 2 + 1].set(p.x, p.y, p.z, s.g ?? -1) });
  }
  // vertex shader: the shift goes in before skinning, so it turns with the limb; vDr = how far the cloth stands from its place
  patch(s, normals = true) {
    Object.assign(s.uniforms, this.u); const K = this.H.k, w = this.H.w;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute float drape; ${this.R ? 'uniform highp sampler2D tP, tQ;' : 'uniform highp sampler2DArray tShape; uniform highp sampler2D tZ;'} uniform vec4 uSolid[12], uFlap; vec3 dP = vec3(0.), dN = vec3(0.); int dG = -1;
void drapeAt() { if (drape < -.5) return; int i = int(drape + .5); dG = i / 250000; i -= dG * 250000; ivec2 q = ivec2(i % ${w}, i / ${w}); ${this.R ? `dP = texelFetch(tP, q, 0).xyz; ${normals ? 'dN = texelFetch(tQ, q, 0).xyz;' : ''}` : `for (int k = 0; k < ${K}; k++) { vec2 z = texelFetch(tZ, ivec2(k, dG), 0).xy; dP += (texelFetch(tShape, ivec3(q, k * 2), 0).xyz * 255. - 128.) * z.x; ${normals ? 'dN += (texelFetch(tShape, ivec3(q, k * 2 + 1), 0).xyz * 255. - 128.) * z.y;' : ''} }`} float fl = uFlap.y * smoothstep(.02, .11, length(dP)); if (fl > .01) { vec3 k1 = vec3(17., 46., 11.), k2 = vec3(-29., 31., 23.); float p1 = dot(position, k1) + uFlap.x * 41., p2 = dot(position, k2) + uFlap.x * 57. + sin(uFlap.x * 3.1); dP += normal * fl * (.0042 * sin(p1) + .0026 * sin(p2)); ${normals ? 'dN -= fl * (.0042 * cos(p1) * k1 + .0026 * cos(p2) * k2);' : ''} } }`)
      .replace('#include <beginnormal_vertex>', `drapeAt(); vec3 objectNormal = normalize(normal + dN);
#ifdef USE_TANGENT
vec3 objectTangent = vec3(tangent.xyz);
#endif`).replace('#include <begin_vertex>', `${normals ? '' : 'if (dG < 0) drapeAt();'} vec3 transformed = position + dP;`)
      .replace('#include <project_vertex>', `if (dG >= 0) { vec4 wp = modelMatrix * vec4(transformed, 1.); vec3 sh = vec3(0.); for (int i = 0; i < 6; i++) { vec4 a = uSolid[i * 2], b = uSolid[i * 2 + 1]; if (a.w <= 0. || (b.w > -.5 && int(b.w + .5) != dG)) continue; vec3 ab = b.xyz - a.xyz, d = wp.xyz + sh - a.xyz - ab * clamp(dot(wp.xyz - a.xyz, ab) / dot(ab, ab), 0., 1.); float l = length(d); sh += d / max(l, 1e-4) * max(0., a.w - l); } if (dot(sh, sh) > 0.) transformed += (transpose(mat3(modelMatrix)) * sh); }
#include <project_vertex>`);
  }
}
