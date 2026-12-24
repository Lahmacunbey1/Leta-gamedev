// Living layers on top of any clip of character.js: weight, breath, balance, gaze, and no two strides alike.
//   const life = new Layers(THREE, c, p); every frame before p.update: life.gaze(yaw, pitch)       c = Character, p = Parkour or null (needed only for balance at edges)
// Nothing here is keyed. Springs are pushed by the body's own change of velocity, so a hard landing bends more than a soft one.
const { sin, cos, min, max, abs, exp, PI, atan2 } = Math, clamp = (x, a, b) => min(b, max(a, x)), wrap = a => atan2(sin(a), cos(a));
const wob = (t, s) => (sin(t * 1.31 + s) + sin(t * 2.17 + s * 2.3) + sin(t * .73 + s * 4.1)) / 3;                                              // slow, never repeating
export class Layers {
  constructor(T, c, p, s = {}) {
    this.T = T; this.c = c; this.p = p; this.s = { weight: 1, vary: 1, breath: 1, ...s }; const B = n => c.model.getObjectByName(T.PropertyBinding.sanitizeNodeName(n)); this.b = { up: ['L', 'R'].map(n => B('DEF-upper_arm.' + n)), lo: ['L', 'R'].map(n => B('DEF-forearm.' + n)), mid: B('DEF-spine.002'), neck: B('DEF-neck') };
    this.q = new T.Quaternion(); this.r = new T.Quaternion(); this.a = new T.Vector3(); this.sp = Object.fromEntries(['bow', 'tilt', 'drop', 'lag', 'twist'].map(n => [n, { x: 0, v: 0 }])); this.old = null; this.v = [0, 0, 0]; this.t = 0; this.effort = 0; this.br = 0; this.edge = 0; this.gy = this.gp = 0; this.wy = this.wp = 0; this.yaw = c.yaw; this.om = 0; c.layers = (k, dt) => this.#run(k, dt);
  }
  gaze(yaw, pitch) { this.wy = yaw; this.wp = pitch }
  #turn(b, x, y, z, a) { if (!b || abs(a) < 1e-4) return; b.parent.getWorldQuaternion(this.r); this.a.set(x, y, z).applyQuaternion(this.r.invert()).normalize(); b.quaternion.premultiply(this.q.setFromAxisAngle(this.a, a)); b.updateMatrixWorld(true) }
  #spring(n, f, z, dt, kick, lim) { const o = this.sp[n], w = 2 * PI * f, m = Math.ceil(dt * 120), h = dt / m; o.v += kick; for (let i = 0; i < m; i++) { o.v += (-w * w * o.x - 2 * z * w * o.v) * h; o.x += o.v * h } if (abs(o.x) > lim) { o.x = clamp(o.x, -lim, lim); o.v *= .5 } return o.x }
  #run(k, dt) {
    const { c, p, b, s } = this, r = c.root.position, fx = sin(c.yaw), fz = cos(c.yaw), D = c.drive, posed = !!D?.pose, hands = !!D?.hands; c.root.updateMatrixWorld(true); this.t += dt;
    // change of velocity since the last frame, in the body's own directions
    let dx = 0, dy = 0, dz = 0; const o = this.old; if (o && Math.hypot(r.x - o[0], r.y - o[1], r.z - o[2]) < 1) { const v = [(r.x - o[0]) / dt, (r.y - o[1]) / dt, (r.z - o[2]) / dt]; dx = v[0] - this.v[0]; dy = v[1] - this.v[1]; dz = v[2] - this.v[2]; this.v = v } else this.v = [0, 0, 0]; this.old = [r.x, r.y, r.z];
    const om = wrap(c.yaw - this.yaw) / dt; this.yaw = c.yaw; const dom = clamp(om - this.om, -6, 6); this.om = om; const f = clamp(dx * fx + dz * fz, -4, 4), l = clamp(dx * fz - dz * fx, -4, 4), u = clamp(dy, -4, 11), W = s.weight * (posed ? .25 : 1);
    const bow = this.#spring('bow', 2.3, .62, dt, u * .62 * W, .42), tilt = this.#spring('tilt', 2.1, .6, dt, -l * .34 * W, .22), drop = this.#spring('drop', 2.0, .42, dt, -u * .95 * W, .60), lag = this.#spring('lag', 2.5, .5, dt, f * .55 * W, .45), twist = this.#spring('twist', 2.4, .55, dt, -dom * .16 * W, .28);
    this.acc = (this.acc || 0) + ((!D && c.state === 'floor' ? clamp(f / dt / 7, -1.2, 1.2) : 0) - (this.acc || 0)) * (1 - exp(-dt * 9)); const drive = this.acc > 0 ? this.acc * (.30 - .20 * clamp(c.speed / 5, 0, 1)) : this.acc * .16;       // a runner falls into the first steps and sits back to brake
    const run = clamp(c.speed / 5, 0, 1), floor = !D && c.state === 'floor', still = 1 - clamp(c.speed / 1.5, 0, 1), rx = fz, rz = -fx;
    // weight: the trunk folds over a landing, the head arrives later and stays level
    if (!posed) { this.#turn(k.spine, rx, 0, rz, bow * .40 + drive * W * .6); this.#turn(k.head, rx, 0, rz, -drive * W * .3); this.#turn(b.mid, rx, 0, rz, bow * .35); this.#turn(k.chest, rx, 0, rz, bow * .25); this.#turn(k.chest, fx, 0, fz, tilt); this.#turn(k.chest, 0, 1, 0, twist); this.#turn(k.head, rx, 0, rz, -bow * .62); this.#turn(k.head, fx, 0, fz, -tilt * .7 - c.lean.rotation.z * .55); this.#turn(k.head, 0, 1, 0, -twist * .5) }
    if (!posed && !hands) for (let i = 0; i < 2; i++) { const e = i ? -1 : 1; this.#turn(b.up[i], fx, 0, fz, -drop * .55 * e * -1); this.#turn(b.up[i], rx, 0, rz, lag + bow * -.35); this.#turn(b.lo[i], rx, 0, rz, -abs(drop) * .35 + lag * .5) }
    // no two strides alike: slow drift in lean, shoulder line and arm swing
    if (floor && s.vary) { const v = s.vary * (.35 + .65 * run), t = this.t; this.#turn(k.spine, rx, 0, rz, wob(t * 1.1, 1) * .030 * v); this.#turn(k.chest, fx, 0, fz, wob(t * 1.4, 2) * .035 * v); this.#turn(k.chest, 0, 1, 0, wob(t * 1.2, 5) * .045 * v); for (let i = 0; i < 2; i++) { this.#turn(b.up[i], rx, 0, rz, wob(t * 1.7, 7 + i * 3) * .11 * v); this.#turn(b.lo[i], rx, 0, rz, wob(t * 1.9, 11 + i * 3) * .13 * v) } this.#turn(k.chest, 0, 1, 0, clamp(om * .035, -.12, .12)) }
    // breath deepens with effort and shows most when standing still again
    this.effort += ((D ? 1 : run) - this.effort) * (1 - exp(-dt * .3)); this.br += dt * (1.5 + this.effort * 3.6); if (!D) { const a = sin(this.br) * (.016 + .055 * this.effort) * (.3 + .7 * still) * s.breath; this.#turn(k.chest, rx, 0, rz, -a); this.#turn(k.head, rx, 0, rz, a * .7); for (let i = 0; i < 2; i++) this.#turn(b.up[i], fx, 0, fz, a * .5 * (i ? -1 : 1)) }
    // balance at a drop
    let e = 0; if (floor && p) { const y = c.y - 1, t = c.y + .3; if (p.top(r.x + .42, r.z, t) < y || p.top(r.x - .42, r.z, t) < y || p.top(r.x, r.z + .42, t) < y || p.top(r.x, r.z - .42, t) < y) e = 1 } this.edge += (e * still - this.edge) * (1 - exp(-dt * 5));
    if (this.edge > .01) { const t = this.t; this.#turn(b.up[0], fx, 0, fz, (.62 + .12 * wob(t * 3, 1)) * this.edge); this.#turn(b.up[1], fx, 0, fz, -(.62 + .12 * wob(t * 3, 4)) * this.edge); this.#turn(k.spine, fx, 0, fz, .05 * wob(t * 2.4, 2) * this.edge) }
    // eyes lead: neck and head first, a little chest
    const off = wrap(this.wy - c.yaw), g = D ? (posed ? 0 : .35) : .55 + .45 * still; this.gy += ((abs(off) > 2.2 ? 0 : clamp(off, -1.25, 1.25)) * g - this.gy) * (1 - exp(-dt * 4)); this.gp += (clamp(this.wp - .22, -.5, .6) * g - this.gp) * (1 - exp(-dt * 4)); if (!posed) { this.#turn(k.chest, 0, 1, 0, this.gy * .20); this.#turn(b.neck, 0, 1, 0, this.gy * .16); this.#turn(k.head, 0, 1, 0, this.gy * .30); this.#turn(k.head, rx, 0, rz, this.gp * .5) }
  }
}
