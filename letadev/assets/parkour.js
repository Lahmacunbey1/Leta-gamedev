// Rooftop parkour on top of character.js (three.js r180). It looks ahead, picks a move and bends the clip so hands and feet meet the real edge.
//   const c = new Character(THREE, gltf), p = new Parkour(c, boxes)       gltf: human_parkour.glb      boxes: [{x0, x1, y0, y1, z0, z1}, …] roofs, walls, vents, bars
//   every frame, instead of c.update: p.update(dt, {x, z, run, jump})     with auto: true the runner needs only a direction; with auto: false moves wait for jump
//   flips: p.trick = 'front' | 'double' | 'back' | 'webster' | 'side' | 'full' for the next jump over a gap or drop; p.flip('front') on flat ground
//   c.onEvent also gives 'trick' and 'vault' | 'climb' | 'wallrun' | 'slide' | 'leap' | 'catch' | 'drop' | 'roll' | 'touch' (a hand or foot meets an edge) | 'lost' (fell too far: put the runner back and call p.reset(x, y, z, yaw))
// Boxes are axis aligned. Heights and lengths are metres and belong to a 1.8 m body.
const { min, max, abs, hypot, sin, cos, atan2, sqrt } = Math;
const clamp = (x, a, b) => min(b, max(a, x)), ss = x => (x = clamp(x, 0, 1), x * x * (3 - 2 * x)), lerp = (a, b, t) => a + (b - a) * t;
// ClimbUp_1m_RM: the edge sits .68 m ahead of the root at the start and 1 m above it; hands arrive at .13 s, the foot stands on top from .27 s
const CLIMB = { edge: .68, hand: .13, off: .22, foot: .27, end: .66 };

const ROLL = { start: .42, end: .9 };                                      // Roll_RM: hands reach the ground at .42 s, the body is up on its feet at .9 s

// Flips. Poses are metres from the hip centre: x left, y up, z forward. The turn is fast while tucked and slow while open, as in a real body.
const POSE = {
  reach: { curl: -.15, head: -.15, feet: { L: [.1, -.74, -.32], R: [-.1, -.72, .12] }, hands: { L: [.2, .95, .22], R: [-.2, .95, .22] } },
  tuck: { curl: 1.0, head: .55, feet: { L: [.12, -.24, .16], R: [-.12, -.26, .18] }, hands: { L: [.17, -.02, .46], R: [-.17, -.04, .47] } },
  split: { curl: .55, head: .3, feet: { L: [.12, -.62, -.42], R: [-.12, -.42, .42] }, hands: { L: [.5, .25, .2], R: [-.42, .1, .4] } },
  straddle: { curl: .7, head: .2, feet: { L: [.3, -.36, .3], R: [-.3, -.36, .3] }, hands: { L: [.3, -.02, .4], R: [-.3, -.02, .4] } },
  open: { curl: .25, head: .35, feet: { L: [.13, -.74, .2], R: [-.12, -.7, .3] }, hands: { L: [.5, .42, .22], R: [-.5, .42, .22] } },
  land: { curl: .5, head: -.1, feet: { L: [.13, -.6, .1], R: [-.13, -.56, .22] }, hands: { L: [.42, .1, .3], R: [-.42, .1, .3] } } };
export const TRICKS = { front: { pitch: 1, mid: 'tuck' }, double: { pitch: 2, mid: 'tuck' }, back: { pitch: -1, mid: 'tuck' }, webster: { pitch: 1, mid: 'split' }, side: { roll: 1, mid: 'straddle' }, full: { pitch: 1, twist: 1, mid: 'tuck' } };
const mix = (a, b, t) => { const v = (p, q) => p.map((x, i) => lerp(x, q[i], t)); return { curl: lerp(a.curl, b.curl, t), head: lerp(a.head, b.head, t), feet: { L: v(a.feet.L, b.feet.L), R: v(a.feet.R, b.feet.R) }, hands: { L: v(a.hands.L, b.hands.L), R: v(a.hands.R, b.hands.R) } } };
const TURN = (() => { const s = [0]; for (let i = 0; i < 60; i++) { const u = (i + .5) / 60; s.push(s[i] + .35 + 1.9 * ss((u - .1) / .2) * (1 - ss((u - .68) / .2))) } return u => { const i = min(59, u * 60 | 0); return lerp(s[i], s[i + 1], u * 60 - i) / s[60] } })();
function flip(name, u) { const K = TRICKS[name], a = u < .34 ? mix(POSE.reach, POSE[K.mid], ss((u - .08) / .24)) : u < .84 ? mix(POSE[K.mid], POSE.open, ss((u - .6) / .2)) : mix(POSE.open, POSE.land, ss((u - .84) / .16)), t = TURN(u) * 2 * Math.PI; a.w = ss(u / .1); return { pose: a, spin: { pitch: (K.pitch || 0) * t + .12 * (1 - u) * ss(u / .1), roll: (K.roll || 0) * t, twist: (K.twist || 0) * 2 * Math.PI * ss((u - .15) / .65) } } }

export class Parkour {
  constructor(character, boxes, s = {}) {
    this.c = character; this.boxes = boxes; this.move = null; this.air = 0; this.ask = 0; this.lead = 1;
    this.s = { auto: true, step: .35, vault: 1.3, vaultDepth: 1.1, wall: 2.7, body: 1.75, slide: .8, gap: 4.4, up: .7, grab: 1.9, down: 7, g: 13, roll: 2.4, coyote: .12, buffer: .15, tempo: 1.3, ...s };
    // the feet see the roof they are on; what is beyond the edge is handled here, not by the leg solver
    character.s.ground = (x, z) => { const y = character.y, t = this.top(x, z, y + this.s.step); return character.state === 'flight' ? t : t < y - this.s.step ? y : t };
  }
  top(x, z, limit) { let t = -Infinity; for (const b of this.boxes) if (x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1 && b.y1 <= limit + 1e-3 && b.y1 > t) t = b.y1; return t }
  // nearest box on the way whose height range meets y0..y1: distance to its near and far side
  hit(x, z, dx, dz, y0, y1, reach) {
    let r = null; for (const b of this.boxes) {
      if (b.y1 <= y0 || b.y0 >= y1) continue; let t0 = -Infinity, t1 = Infinity;
      for (const [o, d, a, e] of [[x, dx, b.x0 - .2, b.x1 + .2], [z, dz, b.z0 - .2, b.z1 + .2]]) { const m = abs(d) < 1e-6 ? null : [(a - o) / d, (e - o) / d]; if (!m) { if (o < a || o > e) t0 = Infinity; continue } t0 = max(t0, min(...m)); t1 = min(t1, max(...m)) }
      t0 += .2; t1 -= .2; if (t0 <= t1 && t0 > -.05 && t0 < reach && (!r || t0 < r.t)) r = { b, t: t0, far: t1 } } return r;
  }
  #look(d, run) {
    const { c, s } = this, { x, z } = c.root.position, y = c.y, v = max(c.speed, 1), reach = .75 + v * .16, h = this.hit(x, z, d.x, d.z, y + s.step, y + s.body, reach + 1.2);
    let e = -1; for (let q = 0; q <= .5 + v * .05; q += .04) if (this.top(x + d.x * q, z + d.z * q, y + s.step) < y - s.step) { e = q; break }
    if (h && (e < 0 || h.t < e + .15) && this.top(x + d.x * (h.t - .1), z + d.z * (h.t - .1), y + s.step) > y - s.step) {     // a wall beyond a gap belongs to the leap, not to the climb
      const up = h.b.y1 - y;
      if (h.b.y0 - y >= s.slide) { if (h.t < .55 + v * .13) return this.#slide(d, h); return null }                       // a bar, a pipe, a sign: go under it
      const near = .72 + v * .055;                                                                                            // start where the clip starts, or the body gets flung at the edge
      if (h.t > (up <= s.vault ? near : reach) || this.hit(x, z, d.x, d.z, h.b.y1 + .05, h.b.y1 + 1, h.t + .5)) return null;                           // too far, or something stands on top
      const behind = this.top(x + d.x * (h.far + .75), z + d.z * (h.far + .75), y + s.step);
      if (up <= s.vault && h.far - h.t <= s.vaultDepth && behind > y - 1.2) return this.#climb(d, h.t, h.b, { over: h.far, floor: behind });
      if (up <= s.vault) return this.#climb(d, h.t, h.b); if (up <= s.wall && run) return this.#wall(d, h.t, h.b); return null;
    }
    return e >= 0 && e < .2 + v * .03 ? this.#leap(d, e) : null;
  }
  // ---- moves: each one is a function of its own time that returns the drive for character.js
  #start(name, step) { this.move = { name, t: 0, step }; this.c.onEvent?.(name, this.c.root.position, 1); return true }
  // short boxes are stepped on without hands: from there an arm can't reach the top anyway
  #carry(t) { this.move.t = t; return this.move.step(t, 0) }                                                  // the rest of the frame belongs to the next move; dropping it shows as a one frame stop
  #climb(d, dist, box, over) {
    const { c, s } = this, top = box.y1, x = c.root.position.x, z = c.root.position.z, y = c.y, h = top - y, rm = c.rootMotion.ClimbUp_1m_RM, err = CLIMB.edge - dist, v0 = c.speed, k = s.tempo, C = CLIMB; c.blend(.12); let hand = false, foot = false;                                       // the clip plants its left hand; the right one only helps
    const leave = over ? .44 : C.end, up = rm(leave), xL = dist - C.edge + up.fwd, fall = over ? max(.24, sqrt(2 * max(.05, top - .35 - over.floor) / s.g)) : 0, land = over ? clamp(xL + fall * clamp(v0, 3.3, 5), over.over + .4, over.over + 1) : 0;
    this.#start(over ? 'vault' : 'climb', (t, dt) => {
      const q = t * k; if (!hand && q > C.hand) { hand = true; c.onEvent?.('touch', { x: x + d.x * dist, y: top, z: z + d.z * dist }, .6) } if (!foot && q > C.foot) { foot = true; c.onEvent?.('touch', { x: x + d.x * (dist + .2), y: top, z: z + d.z * (dist + .2) }, .8) }
      if (q <= leave) {
        const m = rm(q), w = ss(q / .25), wy = ss(q / C.foot), f = -err * w + m.fwd, spd = lerp(v0, 2.5 * k, w), on = ss((q - .06) / .08) * (1 - ss((q - C.off) / .12)), H = n => { const i = n === 'L' ? 1 : -1; return { x: x + d.x * (dist + .05) + d.z * .2 * i, y: top + .035, z: z + d.z * (dist + .05) - d.x * .2 * i, w: on * ss((h - .55) / .25) * (n === 'L' ? 1 : over ? 0 : .5) } };
        return { solid: box, clip: 'ClimbUp_1m_RM', t: q, x: x + d.x * f, z: z + d.z * f, y: y + m.up + (h - 1) * wy, speed: spd, hands: { L: H('L'), R: H('R') } };
      }
      if (!over) return { done: true, y: top, speed: max(2.5 * k, min(v0, c.s.runSpeed)) };
      const u = (q - leave) / k / fall; if (u >= 1) return { done: true, y: over.floor, speed: clamp((land - xL) / fall, 2.6, 6), power: s.g * fall };
      const f = lerp(xL, land, u), ya = y + up.up + h - 1; return { solid: box, clip: 'ClimbUp_1m_RM', t: lerp(leave, C.end, ss(u)), x: x + d.x * f, z: z + d.z * f, y: lerp(ya, over.floor, u * u * .85 + u * .15) + .12 * sin(Math.PI * min(1, u * 1.4)) * (u < .714), speed: (land - xL) / fall };
    }); return true;
  }
  #wall(d, dist, box) {
    const { c } = this, top = box.y1, x = c.root.position.x, z = c.root.position.z, y = c.y, v0 = c.speed, rise = top - 1 - y, T = .2 + rise * .17, near = dist - CLIMB.edge + .12, R = c.gait.run; c.blend(.1); let n = 0;
    this.#start('wallrun', t => {
      const u = t / T; if (u >= 1) { c.root.position.set(x + d.x * near, y + rise, z + d.z * near); c.y = y + rise; c.speed = 2.6; this.move = null; this.#climb(d, dist - near, box); return this.#carry(t - T) }
      if (n < 2 && u > .3 + n * .4) { n++; c.onEvent?.('touch', { x: x + d.x * dist, y: y + .4 + rise * u, z: z + d.z * dist }, .7) }
      return { clip: c.s.run, t: ((c.phase + R.mid + t * 1.9) % 1 + 1) % 1 * R.d, x: x + d.x * near * (1 - (1 - u) ** 1.7), z: z + d.z * near * (1 - (1 - u) ** 1.7), y: y + rise * (u * u * .35 + u * .65), speed: lerp(v0, 2.6, u), pitch: -.42 * ss(u * 2.2) * (1 - ss((u - .7) / .3)) };
    }); return true;
  }
  #slide(d, h) {
    const { c, s } = this, x = c.root.position.x, z = c.root.position.z, y = c.y, v0 = max(c.speed, 3.4); let f = 0, v = v0, out = -1; c.blend(.12);
    let end = h.far; for (let i = 0; i < 6; i++) { const n = this.hit(x + d.x * (end + .02), z + d.z * (end + .02), d.x, d.z, y + s.step, y + 1.5, .9); if (!n || n.b.y0 - y < s.slide) break; end += n.far + .02 }
    this.#start('slide', (t, dt) => {
      v = out < 0 ? max(3.1, v - 2.2 * dt) : min(4, v + 3 * dt); f += v * dt; if (out < 0 && t > .42 && f > end + .1) { out = t; c.blend(.08) } const p = { x: x + d.x * f, z: z + d.z * f, y, speed: v, floor: true };
      if (this.top(p.x, p.z, y + s.step) < y - s.step) return { done: true, fall: true, y, speed: v };
      if (out >= 0) { const q = .2 + (t - out) * 1.25; return q > .47 ? { done: true, y, speed: v } : { clip: 'Slide_Exit', t: q, ...p } } return t < .5 ? { clip: 'Slide_Start', t: t * 1.35, ...p } : { clip: 'Slide_Loop', t: (t - .5) % 2, ...p };
    }); return true;
  }
  // find the next roof, then choose the jump that lands on it; the arc is computed, not hoped for
  // flat ground: a flip needs no gap, only room
  flip(name, height = 1.05) { const { c, s } = this; if (this.move || c.state !== 'floor') return false; const vy = sqrt(2 * s.g * height), T = 2 * vy / s.g, v = clamp(c.speed, 2.5, 5), d = { x: sin(c.yaw), z: cos(c.yaw) }, q = c.root.position; if (abs(this.top(q.x + d.x * v * T, q.z + d.z * v * T, c.y + s.step) - c.y) > .05 || this.hit(q.x, q.z, d.x, d.z, c.y + s.step, c.y + 2, v * T + .4)) return false; this.trick = name; this.#jump(d, { D: v * T, dy: 0, top: c.y, T, vy, v }); return true }
  #leap(d, e) {
    const { c, s } = this, { x, z } = c.root.position, y = c.y, v0 = max(c.speed, 2.2); let goal = null;
    for (let q = e + .1; q < e + s.gap; q += .06) {
      const t = this.top(x + d.x * q, z + d.z * q, y + s.grab); if (t < y - s.down) continue; const dy = t - y;
      if (dy <= s.up) { let in_ = 0; while (in_ < 2.4 && abs(this.top(x + d.x * (q + in_ + .1), z + d.z * (q + in_ + .1), t + .1) - t) < .05) in_ += .1; if (in_ < .2 || this.hit(x + d.x * q, z + d.z * q, d.x, d.z, t + .1, t + 1.6, in_ + .15)) continue; const D = clamp(v0 * (2.6 + sqrt(max(0, 6.76 - 2 * s.g * dy))) / s.g, q + min(in_, .35), q + in_), a = this.#arc(D, dy, v0); if (a && a.v < 6.8) { goal = { D, dy, top: t, ...a }; break } }
      else { const D = q - CLIMB.edge + .06, a = D > .15 && this.#arc(D, dy - 1, v0); if (a && a.v < 6.6) { goal = { D, dy: dy - 1, top: t, grab: q - D, ...a }; break } }
    }
    if (!goal) return false; if (this.trick && !goal.grab && goal.T < .72) { const vy = goal.dy < -.5 ? 3.9 : 4.9, T = (vy + sqrt(vy * vy - 2 * s.g * goal.dy)) / s.g; Object.assign(goal, { vy, T, v: goal.D / T }) } this.#jump(d, goal); return true
  }
  #jump(d, goal) {
    const { c, s } = this, { x, z } = c.root.position, y = c.y, { D, dy, T, vy, v, top, grab } = goal, trick = !grab && T > .5 && this.trick; this.trick = null; const L = c.gait.run, foot = this.lead = -this.lead; c.blend(.12); const tuck = T > .62, rolls = !grab && !trick && (s.g * T - vy) ** 2 / 2 / s.g > s.roll; let dive = false;
    this.#start(trick ? 'trick' : grab ? 'catch' : dy < -1.2 ? 'drop' : 'leap', t => {
      if (t >= T) { const land = { done: true, y: y + dy, speed: min(v, 5.2), power: s.g * T - vy }; if (!grab && !rolls) return { ...land, trick }; c.root.position.set(x + d.x * D, y + dy, z + d.z * D); c.y = y + dy; c.speed = v; this.move = null; if (grab) { this.#climb(d, grab, this.boxes.find(b => b.y1 === top && x + d.x * (D + grab + .1) >= b.x0 && x + d.x * (D + grab + .1) <= b.x1 && z + d.z * (D + grab + .1) >= b.z0 && z + d.z * (D + grab + .1) <= b.z1)); return this.#carry(t - T) } this.#roll(d, v); return this.#carry(t - T) }
      if (rolls && t > T - .2) { if (!dive) { dive = true; c.blend(.16) } return { clip: 'Roll_RM', t: ROLL.start - (T - t), x: x + d.x * v * t, z: z + d.z * v * t, y: y + vy * t - s.g * t * t / 2, speed: v } }        // the roll begins in the air: arms reach for the ground first
      if (trick) { const u = t / T; return { clip: c.s.run, t: ((foot > 0 ? .30 : .80) + L.mid) % 1 * L.d, x: x + d.x * v * t, z: z + d.z * v * t, y: y + vy * t - s.g * t * t / 2, speed: v, ...flip(trick, u) } }
      const u = t / T, q = foot > 0 ? .30 : .80, mid = !trick && tuck && u > .3 && u < .72; if (mid !== this.move.mid) { this.move.mid = mid; if (t > 0) c.blend(.16) }
      return { clip: mid ? 'NinjaJump_Idle_Loop' : c.s.run, t: mid ? t : ((q + L.mid + (u - .5) * .22) % 1 + 1) % 1 * L.d, x: x + d.x * v * t, z: z + d.z * v * t, y: y + vy * t - s.g * t * t / 2, speed: v, pitch: lerp(.1, -.1, u) + (mid ? .12 : 0) };
    }); return true;
  }
  #arc(D, dy, v0) { let T = D / v0, vy = (dy + this.s.g * T * T / 2) / T; vy = clamp(vy, max(1.4, dy > 0 ? sqrt(2 * this.s.g * (dy + .22)) : 0), 5.3); const k = vy * vy - 2 * this.s.g * dy; if (k < 0) return null; T = (vy + sqrt(k)) / this.s.g; return { T, vy, v: D / T } }
  #roll(d, v) {
    const { c, s } = this, x = c.root.position.x, z = c.root.position.z, y = c.y, { start: a, end: b } = ROLL, D = (b - a) / 1.05, out = min(v, 3.8); if (this.c.drive?.clip !== 'Roll_RM') c.blend(.12); c.onEvent?.('touch', c.root.position, 1);
    let room = 0; while (room < 3 && abs(this.top(x + d.x * (room + .3), z + d.z * (room + .3), y + .1) - y) < .05 && !this.hit(x, z, d.x, d.z, y + s.step, y + 1, room + .5)) room += .1; const k = min(1, max(room, .8) / ((v + out) / 2 * D));
    this.#start('roll', t => { const q = a + t * 1.05, f = (v * t + (out - v) * t * t / 2 / D) * k; return q >= b ? { done: true, y, speed: out * k } : { clip: 'Roll_RM', t: q, x: x + d.x * f, z: z + d.z * f, y, floor: true, speed: lerp(v, out, t / D) * k } }); return true;
  }
  #fall(d, v) {                                                              // walked off an edge: a free fall that finds its own floor
    const { c, s } = this; let { x, z } = c.root.position, y = c.y, vy = 0; c.blend(.2); this.#start('fall', (t, dt) => { vy -= s.g * dt; const ny = y + vy * dt, f = this.top(x, z, y); x += d.x * v * dt; z += d.z * v * dt; if (ny <= f) { if (vy * vy / 2 / s.g > s.roll) { c.root.position.set(x, f, z); c.y = f; this.move = null; this.#roll(d, v); return this.#carry(0) } return { done: true, y: f, speed: v, power: -vy } } y = ny; if (vy < -24 && !this.lost) { this.lost = true; c.onEvent?.('lost', c.root.position, -vy) } return { clip: 'NinjaJump_Idle_Loop', t: t % 2, x, z, y, speed: v } });
  }

  reset(x, y, z, yaw = 0) { const c = this.c; this.move = null; this.lost = false; this.air = 0; c.drive = null; c.state = 'floor'; c.root.position.set(x, y, z); c.y = y; c.yaw = yaw; c.speed = 0; c.vy = 0; c.blend(.1) }

  update(dt, g = {}) {
    if (!(dt > 0)) return; dt = min(dt, .05); const { c, s } = this, m = hypot(g.x || 0, g.z || 0); this.ask = g.jump ? s.buffer : this.ask - dt;
    if (!this.move && (c.state === 'floor' || c.state === 'drive')) {
      const d = m > .1 && c.speed > .3 ? { x: sin(c.yaw), z: cos(c.yaw) } : null, { x, z } = c.root.position, on = this.top(x, z, c.y + s.step) >= c.y - s.step; this.air = on ? 0 : this.air + dt;
      if (d && (s.auto ? g.run || this.ask > 0 : this.ask > 0) && this.#look(d, g.run)) this.ask = 0; else if (!on && this.air > s.coyote) this.#fall(d || { x: sin(c.yaw), z: cos(c.yaw) }, c.speed);
      else if (d) { const w = this.hit(x, z, d.x, d.z, c.y + s.step, c.y + s.body, .42); if (w) c.speed = min(c.speed, max(0, (w.t - .3) * 8)) }                       // nothing fits: don't run into the wall
      if (!this.move && d && on && this.top(x + d.x * .3, z + d.z * .3, c.y + s.step) < c.y - s.step) c.speed = min(c.speed, m > .1 && g.run ? c.speed * .8 : 1);             // toes at an edge with no roof in reach
    }
    if (this.move) {
      const M = this.move; M.t += dt; const r = M.step(M.t, dt); 
      if (r.done) { this.move = null; c.drive = null; c.y = r.y; c.speed = r.speed; c.phase = Math.round(c.phase * 2) / 2 + .02; c.blend(r.power ? .16 : .14); if (r.power) { c.dip.v = -r.power * (r.trick ? .55 : .4); c.onEvent?.('land', c.root.position, r.power) } if (r.fall) this.#fall({ x: sin(c.yaw), z: cos(c.yaw) }, r.speed); return c.update(dt, { ...g, jump: false }) }
      c.drive = { yaw: c.yaw, pitch: 0, ...r }; return c.update(dt, {});
    }
    c.drive = null; c.update(dt, { ...g, jump: g.jump && this.ask > 0 });                                                                                                      // nothing to climb or cross: an ordinary jump
  }
}
