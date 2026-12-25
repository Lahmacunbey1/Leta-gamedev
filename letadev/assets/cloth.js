// Real cloth on a skinned figure, light enough for a phone: a coarse net of points is simulated, the fine mesh follows it in the vertex shader.
//   const cloth = new Cloth(THREE, skinnedMesh, [{ pick: i => part[i] === 1, top: 1.16, bottom: .84, rows: 7, cols: 16, ... }], { legs: [['DEF-thigh.L', 'DEF-shin.L', r0, r1], ...] })
//   cloth.patch(shader) inside onBeforeCompile of the material AND of customDepthMaterial; every frame, after the pose is final: cloth.step(dt)     cloth.reset() after a teleport
// sleeve: { axis: 'x', side, top: -.24, bottom: -.37, cols: 8 or fewer }: hangs along the arm of a T pose instead of down the body
// garment: { pick(i), side (0, 1 or -1: which x), top, bottom (bind pose heights, row 0 is sewn on), rows, cols, soft: [Hz at the top, Hz at the hem], lim (m), gap (kept off the legs), press (how far it may sink towards the body), legs: [indices of capsules] }
const { min, max, abs, sin, cos, atan2, sqrt, exp, PI, hypot, floor, round } = Math, clamp = (x, a, b) => min(b, max(a, x));
export class Cloth {
  constructor(T, mesh, garments, { legs = [], hips = 'DEF-hips', wind = [.7, 0, .3] } = {}) {
    this.T = T; this.mesh = mesh; this.wind = wind; this.time = 0; this.on = false; const g = mesh.geometry, P0 = g.attributes.position, J = g.attributes.skinIndex, W = g.attributes.skinWeight, nV = P0.count, san = n => T.PropertyBinding.sanitizeNodeName(n), bone = n => mesh.skeleton.bones.findIndex(b => b.name === san(n));
    const cage = new Float32Array(nV * 4), WD = this.WD = max(...garments.map(q => q.cols)); let base = 0; this.G = []; const X = [], wt = [];
    for (const q of garments) {
      const sl = q.axis === 'x', P = sl ? { getX: i => P0.getY(i) * q.side, getY: i => -P0.getX(i) * q.side, getZ: i => P0.getZ(i) } : P0;
      const ids = []; for (let i = 0; i < nV; i++) if (q.pick(i) && (!q.side || P0.getX(i) * q.side > 0) && P.getY(i) < q.top + .03) ids.push(i); const h = (q.top - q.bottom) / (q.rows - 1), C = [];
      for (let r = 0; r < q.rows; r++) { const y = q.top - r * h; let x0 = 9, x1 = -9, z0 = 9, z1 = -9; for (const i of ids) if (abs(P.getY(i) - y) < h * .8) { x0 = min(x0, P.getX(i)); x1 = max(x1, P.getX(i)); z0 = min(z0, P.getZ(i)); z1 = max(z1, P.getZ(i)) } C.push([(x0 + x1) / 2, (z0 + z1) / 2]) }
      const uv = ids.map(i => { const v = (q.top - P.getY(i)) / h, r = clamp(v, 0, q.rows - 1.001), k = floor(r), f = r - k, cx = C[k][0] * (1 - f) + C[k + 1][0] * f, cz = C[k][1] * (1 - f) + C[k + 1][1] * f; return [((atan2(P.getX(i) - cx, P.getZ(i) - cz) / 2 / PI + 1) % 1) * q.cols, clamp(v, 0, q.rows - 1)] });
      ids.forEach((i, k) => cage.set([uv[k][0], uv[k][1], base, q.cols], i * 4));
      for (let r = 0; r < q.rows; r++) for (let c = 0; c < q.cols; c++) { let sw = 0, x = 0, y = 0, z = 0; const m = new Map(); ids.forEach((i, k) => { let du = abs(uv[k][0] - c); du = min(du, q.cols - du); const d = du * du + (uv[k][1] - r) ** 2, w = exp(-d * 5) + 1e-9; if (d > 4) return; sw += w; x += P.getX(i) * w; y += P.getY(i) * w; z += P.getZ(i) * w; for (let j = 0; j < 4; j++) { const b = J.getComponent(i, j), v = W.getComponent(i, j) * w; if (v) m.set(b, (m.get(b) || 0) + v) } }); const p = new T.Vector3((sl ? -y * q.side : x) / sw, (sl ? x * q.side : y) / sw, z / sw).applyMatrix4(mesh.bindMatrix); X.push(p.x, p.y, p.z); const t = [...m].sort((a, b) => b[1] - a[1]).slice(0, 4), s = t.reduce((a, b) => a + b[1], 0); while (t.length < 4) t.push([t[0][0], 0]); wt.push(...t.map(([b, v]) => [b, v / s])) }
      this.G.push({ soft: [6, 1.8], lim: .15, gap: .01, press: .02, legs: [], ...q, base, h, first: X.length / 3 - q.rows * q.cols }); base += q.rows + 1;
    }
    const n = this.n = X.length / 3, F = k => new Float32Array(n * k); this.X = Float32Array.from(X); this.B = Uint16Array.from(wt.map(x => x[0])); this.Wt = Float32Array.from(wt.map(x => x[1])); this.used = [...new Set(this.B)]; this.p = F(3); this.v = F(3); this.t = F(3); this.o = F(3); this.N = F(3); this.M = new Map(this.used.map(b => [b, new Float32Array(12)])); this.rest = new Float32Array(n * 2);
    // rest lengths: to the next column, to the next row
    for (const q of this.G) for (let r = 0; r < q.rows; r++) for (let c = 0; c < q.cols; c++) { const i = q.first + r * q.cols + c, a = q.first + r * q.cols + (c + 1) % q.cols, b = i + q.cols, d = (i, j) => hypot(X[i * 3] - X[j * 3], X[i * 3 + 1] - X[j * 3 + 1], X[i * 3 + 2] - X[j * 3 + 2]); this.rest[i * 2] = d(i, a); if (r < q.rows - 1) this.rest[i * 2 + 1] = d(i, b) }
    this.legs = legs.map(([a, b, r0, r1]) => ({ a: mesh.skeleton.bones[bone(a)], b: mesh.skeleton.bones[bone(b)], r0, r1, A: new T.Vector3(), D: new T.Vector3(), L: 1 })); this.hips = mesh.skeleton.bones[bone(hips)]; this.hipI = bone(hips); this.H = new T.Vector3(); this.up = new T.Vector3(); this.im = new T.Matrix4(); this.im2 = new T.Matrix4();
    g.setAttribute('cage', new T.BufferAttribute(cage, 4)); this.data = new Float32Array(WD * base * 4); this.tex = new T.DataTexture(this.data, WD, base, T.RGBAFormat, T.FloatType); this.tex.minFilter = this.tex.magFilter = T.NearestFilter; this.tex.needsUpdate = true; this.uniform = { value: this.tex };
  }
  reset() { this.on = false }
  // where the body wants the cloth
  #targets() {
    const { n, X, B, Wt, t, M } = this, sk = this.mesh.skeleton; for (const b of this.used) { const e = this.im.multiplyMatrices(sk.bones[b].matrixWorld, sk.boneInverses[b]).elements, m = M.get(b); m[0] = e[0]; m[1] = e[4]; m[2] = e[8]; m[3] = e[12]; m[4] = e[1]; m[5] = e[5]; m[6] = e[9]; m[7] = e[13]; m[8] = e[2]; m[9] = e[6]; m[10] = e[10]; m[11] = e[14] }
    for (let i = 0; i < n; i++) { const x = X[i * 3], y = X[i * 3 + 1], z = X[i * 3 + 2]; let a = 0, b = 0, c = 0; for (let j = i * 4; j < i * 4 + 4; j++) { const w = Wt[j]; if (!w) continue; const m = M.get(B[j]); a += w * (m[0] * x + m[1] * y + m[2] * z + m[3]); b += w * (m[4] * x + m[5] * y + m[6] * z + m[7]); c += w * (m[8] * x + m[9] * y + m[10] * z + m[11]) } t[i * 3] = a; t[i * 3 + 1] = b; t[i * 3 + 2] = c }
    // outward direction of every point: across its own net
    for (const q of this.G) { const { rows: R, cols: C, first: f } = q; for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) { const i = (f + r * C + c) * 3, a = (f + r * C + (c + 1) % C) * 3, b = (f + r * C + (c + C - 1) % C) * 3, d = (f + min(r + 1, R - 1) * C + c) * 3, e = (f + max(r - 1, 0) * C + c) * 3, ux = t[a] - t[b], uy = t[a + 1] - t[b + 1], uz = t[a + 2] - t[b + 2], vx = t[e] - t[d], vy = t[e + 1] - t[d + 1], vz = t[e + 2] - t[d + 2]; const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = sqrt(x * x + y * y + z * z) || 1; this.N[i] = x / l; this.N[i + 1] = y / l; this.N[i + 2] = z / l } }
    for (const l of this.legs) { l.a.getWorldPosition(l.A); l.b.getWorldPosition(l.D).sub(l.A); l.L = l.D.lengthSq() }
  }
  step(dt) {
    const { p, v, t, o, N, G, n, data, rest } = this; if (!(dt > 0)) return; this.#targets(); const jump = this.on && hypot(t[0] - o[0], t[1] - o[1], t[2] - o[2]) > 1.2; if (!this.on || jump) { p.set(t); o.set(t); v.fill(0); this.on = true }
    { const m = this.M.get(this.hipI); m ? this.up.set(m[1], m[5], m[9]).normalize() : this.up.set(0, 1, 0) } const ux = this.up.x, uy = this.up.y, uz = this.up.z, S = clamp(round(dt * 75), 1, 4), h = dt / S; this.time += dt; const T = this.time, gust = 1 + .5 * sin(T * .7) + .3 * sin(T * 1.9 + 1), wx = this.wind[0] * gust, wy = this.wind[1], wz = this.wind[2] * gust, G0 = 6;
    for (let s = 1; s <= S; s++) {
      const k = s / S;
      for (const q of G) {
        const { rows: R, cols: C, first: f, lim, legs, gap, press } = q;
        for (let r = 1; r < R; r++) { const u = (r - 1) / (R - 2), w = 2 * PI * (q.soft[0] + (q.soft[1] - q.soft[0]) * sqrt(u)), w2 = w * w, dm = 2 * .22 * w; for (let c = 0; c < C; c++) {
          const i = (f + r * C + c) * 3, tx = o[i] + (t[i] - o[i]) * k, ty = o[i + 1] + (t[i + 1] - o[i + 1]) * k, tz = o[i + 2] + (t[i + 2] - o[i + 2]) * k, vx = (t[i] - o[i]) / dt, vy = (t[i + 1] - o[i + 1]) / dt, vz = (t[i + 2] - o[i + 2]) / dt, nx = N[i], ny = N[i + 1], nz = N[i + 2];
          const ax = wx - v[i], ay = wy - v[i + 1], az = wz - v[i + 2], an = ax * nx + ay * ny + az * nz, sp = min(9, sqrt(ax * ax + ay * ay + az * az)), fl = sin(T * 14 + c * 1.05 - r * .9) * sin(T * 8.3 - c * .7 + r * .5) * sp * 2.4 * u, press_ = clamp(an, -9, 9) * 2.6 + fl;       // air: pushes on the surface, slips along it, and flutters at speed
          v[i] += (w2 * (tx - p[i]) + dm * (vx - v[i]) + press_ * nx + .7 * ax + G0 * ux) * h; v[i + 1] += (w2 * (ty - p[i + 1]) + dm * (vy - v[i + 1]) + press_ * ny + .7 * ay + G0 * (uy - 1)) * h; v[i + 2] += (w2 * (tz - p[i + 2]) + dm * (vz - v[i + 2]) + press_ * nz + .7 * az + G0 * uz) * h;
        } }
        // positions, then what cloth can't do: stretch, go through legs, sink into the body
        const a0 = f * 3, a1 = (f + R * C) * 3; this.q ??= new Float32Array(p.length); const Q = this.q; for (let i = a0; i < a1; i++) Q[i] = p[i]; for (let i = a0; i < a0 + C * 3; i++) p[i] = o[i] + (t[i] - o[i]) * k; for (let i = a0 + C * 3; i < a1; i++) p[i] += v[i] * h;
        for (let it = 0; it < 2; it++) {
          for (let r = 1; r < R; r++) for (let c = 0; c < C; c++) { const i = f + r * C + c, up = i - C, rt = f + r * C + (c + 1) % C; this.#link(up, i, rest[up * 2 + 1], r === 1 ? 0 : .5, .82, 1.02); this.#link(i, rt, rest[i * 2], .5, .6, 1.12) }
          for (let r = 1; r < R; r++) for (let c = 0; c < C; c++) {
            const i = (f + r * C + c) * 3, tx = o[i] + (t[i] - o[i]) * k, ty = o[i + 1] + (t[i + 1] - o[i + 1]) * k, tz = o[i + 2] + (t[i + 2] - o[i + 2]) * k; let x = p[i] - tx, y = p[i + 1] - ty, z = p[i + 2] - tz; const d = x * N[i] + y * N[i + 1] + z * N[i + 2]; if (d < -press) { const m = -press - d; x += N[i] * m; y += N[i + 1] * m; z += N[i + 2] * m } const l = sqrt(x * x + y * y + z * z), L = lim * (.35 + .65 * r / (R - 1)); if (l > L) { const m = L / l; x *= m; y *= m; z *= m } p[i] = tx + x; p[i + 1] = ty + y; p[i + 2] = tz + z;
            for (const j of legs) { const b = this.legs[j], bx = p[i] - b.A.x, by = p[i + 1] - b.A.y, bz = p[i + 2] - b.A.z, a = clamp((bx * b.D.x + by * b.D.y + bz * b.D.z) / b.L, 0, 1.05), cx = bx - b.D.x * a, cy = by - b.D.y * a, cz = bz - b.D.z * a, dd = sqrt(cx * cx + cy * cy + cz * cz) || 1e-5, rr = (b.r0 + (b.r1 - b.r0) * a + gap) * (q.full ? 1 : .72 + .28 * min(1, a * 3.5)); if (dd < rr) { const m = (rr - dd) / dd; p[i] += cx * m; p[i + 1] += cy * m; p[i + 2] += cz * m } }
          }
        }
        const fr = 1 / h; for (let i = a0; i < a1; i++) v[i] = clamp((p[i] - Q[i]) * fr, -14, 14);
      }
    }
    o.set(t); const d = this.d ??= new Float32Array(p.length); for (const q of G) for (let r = 0; r < q.rows; r++) for (let c = 0; c < q.cols; c++) { const f = q.first + r * q.cols, i = (f + c) * 3, a = (f + (c + 1) % q.cols) * 3, b = (f + (c + q.cols - 1) % q.cols) * 3, e = r ? i - q.cols * 3 : i, g = r < q.rows - 1 ? i + q.cols * 3 : i; for (let j = 0; j < 3; j++) d[i + j] = r ? .4 * (p[i + j] - t[i + j]) + .17 * (p[a + j] - t[a + j] + p[b + j] - t[b + j]) + .13 * (p[e + j] - t[e + j] + p[g + j] - t[g + j]) : 0 }       // the net is coarse: its zigzag is not a fold
    // to the shader: how far each point is from its place, in the mesh's own space, and how squeezed the cloth is there
    const E = this.im2.copy(this.mesh.matrixWorld).invert().elements; for (const q of G) for (let r = 0; r < q.rows; r++) for (let c = 0; c < q.cols; c++) { const i = q.first + r * q.cols + c, a = i * 3, x = d[a], y = d[a + 1], z = d[a + 2], b = ((q.base + r) * this.WD + c) * 4, rt = (q.first + r * q.cols + (c + 1) % q.cols) * 3; data[b] = E[0] * x + E[4] * y + E[8] * z; data[b + 1] = E[1] * x + E[5] * y + E[9] * z; data[b + 2] = E[2] * x + E[6] * y + E[10] * z; const sq = 1 - hypot(p[a] - p[rt], p[a + 1] - p[rt + 1], p[a + 2] - p[rt + 2]) / rest[i * 2]; data[b + 3] += (clamp(sq * 2.2, 0, 1) - data[b + 3]) * min(1, dt * 14); if (r === q.rows - 1) for (let j = 0; j < 4; j++) data[b + this.WD * 4 + j] = data[b + j] }
    this.tex.needsUpdate = true;
  }
  #link(i, j, L, wi, lo, hi) { const p = this.p; i *= 3; j *= 3; const x = p[j] - p[i], y = p[j + 1] - p[i + 1], z = p[j + 2] - p[i + 2], d = sqrt(x * x + y * y + z * z) || 1e-6, w = d > L * hi ? L * hi : d < L * lo ? L * lo : d; if (w === d) return; const e = (d - w) / d, a = e * wi, b = e * (1 - wi); p[i] += x * a; p[i + 1] += y * a; p[i + 2] += z * a; p[j] -= x * b; p[j + 1] -= y * b; p[j + 2] -= z * b }
  // vertex shader: position, normal (so folds catch light) and vSq, 0..1, how squeezed the cloth is
  patch(s) {
    s.uniforms.tCage = this.uniform; const D = 'vec4 cg0 = vec4(0.); if (cage.w > .5) cg0 = cageAt(cage.xy);';
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 cage; uniform highp sampler2D tCage; varying float vSq;
vec4 cageAt(vec2 q) { float W = cage.w; vec2 f = fract(q); int b = int(cage.z + .5), y = int(q.y), x = int(mod(floor(q.x), W)), x1 = int(mod(floor(q.x) + 1., W)); f = f * f * (3. - 2. * f) * .5 + f * .5; return mix(mix(texelFetch(tCage, ivec2(x, b + y), 0), texelFetch(tCage, ivec2(x1, b + y), 0), f.x), mix(texelFetch(tCage, ivec2(x, b + y + 1), 0), texelFetch(tCage, ivec2(x1, b + y + 1), 0), f.x), f.y); }`)
      .replace('#include <skinnormal_vertex>', `#include <skinnormal_vertex>
#ifdef USE_SKINNING
  if (cage.w > .5) { vec3 cn = normalize(objectNormal), cu = normalize((skinMatrix * (cage.w < 9. ? vec4(position.x > 0. ? -1. : 1., 0., 0., 0.) : vec4(0., 1., 0., 0.))).xyz), ct = normalize(cross(cu, cn)); float vm = cage.y; vec3 a = cageAt(cage.xy + vec2(.5, 0.)).xyz - cageAt(cage.xy - vec2(.5, 0.) + vec2(cage.w, 0.)).xyz, b = cageAt(vec2(cage.x, vm + .45)).xyz - cageAt(vec2(cage.x, max(0., vm - .45))).xyz; objectNormal = normalize(cn - ct * dot(a, cn) / .062 + cu * dot(b, cn) / .05); }
#endif`).replace('#include <skinning_vertex>', `#include <skinning_vertex>
  ${D} transformed += cg0.xyz; vSq = cg0.w;`);
  }
}
