// Rooftop parkour on top of character.js (three.js r180). It looks ahead, picks a move and bends the clip so hands and feet meet the real edge.
//   const c = new Character(THREE, gltf), p = new Parkour(c, boxes)       gltf: human_parkour.glb      boxes: [{x0, x1, y0, y1, z0, z1}, …] roofs, walls, vents, bars
//   every frame, instead of c.update: p.update(dt, {x, z, run, jump})     with auto: true the runner needs only a direction; with auto: false moves wait for jump
//   flips: p.trick = 'front' | 'double' | 'back' | 'webster' | 'side' | 'full' for the next jump over a gap or drop; p.flip('front') on flat ground
//   c.onEvent also gives 'trick' and 'vault' | 'climb' | 'wallrun' | 'slide' | 'leap' | 'catch' | 'drop' | 'roll' | 'touch' (a hand or foot meets an edge) | 'lost' (fell too far: put the runner back and call p.reset(x, y, z, yaw))
//   free control, s = { free: true }: jump really flies (steer in the air, hold for height), walls stop you, edges are caught, a second press kicks off a wall; p.update(dt, {x, z, run, jump, held, trick: 'front'})
//   vaults and climbs still happen by themselves while running at something low; events also 'grab' | 'kick' | 'wallside'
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
    this.s = { auto: true, step: .35, vault: 1.3, vaultDepth: 1.1, wall: 2.7, body: 1.75, slide: .8, gap: 4.4, up: .7, grab: 1.9, down: 7, g: 13, roll: 2.4, coyote: .12, buffer: .15, tempo: 1.3, free: false, hop: 5.1, flipHop: 5.9, steer: 11, ...s }; this.g = {}; this.R = .27;
    // the feet see the roof they are on; what is beyond the edge is handled here, not by the leg solver
    character.s.ground = (x, z) => { const y = character.y, t = this.top(x, z, y + this.s.step); return character.state === 'flight' ? t : t < y - this.s.step ? y : t };
  }
  top(x, z, limit) { let t = -Infinity; for (const b of this.boxes) if (x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1 && b.y1 <= limit + 1e-3 && b.y1 > t) t = b.y1; return t }
  // nearest box on the way whose height range meets y0..y1: distance to its near and far side
  hit(x, z, dx, dz, y0, y1, reach) {
    let r = null; const ix = abs(dx) < 1e-6 ? 0 : 1 / dx, iz = abs(dz) < 1e-6 ? 0 : 1 / dz;                                          // plain numbers only: this runs hundreds of times a frame, arrays here become stutter
    for (const b of this.boxes) {
      if (b.y1 <= y0 || b.y0 >= y1) continue; const ax = b.x0 - .2 - x, bx = b.x1 + .2 - x, az = b.z0 - .2 - z, bz = b.z1 + .2 - z; let t0 = -Infinity, t1 = Infinity;
      if (ix) { const u = ax * ix, v = bx * ix; t0 = u < v ? u : v; t1 = u < v ? v : u } else if (ax > 0 || bx < 0) continue;
      if (iz) { const u = az * iz, v = bz * iz; t0 = max(t0, u < v ? u : v); t1 = min(t1, u < v ? v : u) } else if (az > 0 || bz < 0) continue;
      t0 += .2; t1 -= .2; if (t0 <= t1 && t0 > -.05 && t0 < reach && (!r || t0 < r.t)) r = { b, t: t0, far: t1 } } return r;
  }
  // direction straight into the wall the runner is heading for, if the approach isn't too shallow
  #square(d, y0, y1, reach) { const { x, z } = this.c.root.position, h = this.hit(x, z, d.x, d.z, y0, y1, reach); if (!h) return d; const b = h.b, e = h.t - .02, px = x + d.x * e, pz = z + d.z * e, gx = max(b.x0 - px, px - b.x1), gz = max(b.z0 - pz, pz - b.z1), n = gx > gz ? { x: Math.sign(d.x), z: 0 } : { x: 0, z: Math.sign(d.z) }; if (n.x * d.x + n.z * d.z < .6) return null; this.face = atan2(n.x, n.z); return n }
  // a roof edge with a parapet on it is one wall: the box that carries the real edge
  #edge(x, z, d, b, reach) { for (let i = 0; i < 3; i++) { const h = this.hit(x, z, d.x, d.z, b.y1 + .02, b.y1 + .4, reach); if (!h || h.b === b) break; b = h.b } return b }
  #look(d, run) {
    if (this.s.free) { this.face = null; d = this.#square(d, this.c.y + this.s.step, this.c.y + this.s.body, 2.2 + this.c.speed * .16); if (!d) return null }
    const { c, s } = this, { x, z } = c.root.position, y = c.y, v = max(c.speed, 1), reach = .75 + v * .16, h = this.hit(x, z, d.x, d.z, y + s.step, y + s.body, reach + 1.2), under = h && h.b.y0 - y >= s.slide; if (h && s.free && !under) h.b = this.#edge(x, z, d, h.b, h.t + .3);
    let e = -1; for (let q = 0; q <= .5 + v * .05; q += .04) if (this.top(x + d.x * q, z + d.z * q, y + s.step) < y - s.step) { e = q; break }
    if (h && (e < 0 || h.t < e + .15) && this.top(x + d.x * (h.t - .1), z + d.z * (h.t - .1), y + s.step) > y - s.step) {     // a wall beyond a gap belongs to the leap, not to the climb
      const up = h.b.y1 - y;
      if (under) { if (h.t < .55 + v * .13 && !this.hit(x, z, d.x, d.z, y + s.step, y + .75, h.far + .6)) return this.#slide(d, h); return null }                       // a bar, a pipe, a sign: go under it
      const near = .72 + v * .055;                                                                                            // start where the clip starts, or the body gets flung at the edge
      if (h.t > (up <= s.vault ? near : reach) || this.hit(x, z, d.x, d.z, h.b.y1 + .05, h.b.y1 + 1, h.t + .5)) return null;                           // too far, or something stands on top
      const behind = this.top(x + d.x * (h.far + .75), z + d.z * (h.far + .75), y + s.step);
      if (up <= s.vault && h.far - h.t <= s.vaultDepth && behind > y - 1.2) return this.#climb(d, h.t, h.b, { over: h.far, floor: behind });
      if (up <= s.vault) return this.#climb(d, h.t, h.b); if (up <= s.wall && run) return this.#wall(d, h.t, h.b); return null;
    }
    if (s.free) return null;
    return e >= 0 && e < .2 + v * .03 ? this.#leap(d, e) : null;
  }
  // ---- moves: each one is a function of its own time that returns the drive for character.js
  #start(name, step) { this.move = { name, t: 0, step, face: this.face }; this.face = null; this.c.onEvent?.(name, this.c.root.position, 1); return true }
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
  // ---- free flight: real velocity, steering, walls, edges. A flip always ends as the feet arrive, because its pace follows the predicted landing
  launch(vx, vz, vy, trick) { const c = this.c; if (this.move?.name !== 'air') c.blend(.13); this.lead = -this.lead; this.#air(vx, vz, vy, trick); return true }
  #time(x, z, y, vx, vz, vy) { const g = this.s.g; for (let t = .06; t < 2.4; t += .06) { const Y = y + vy * t - g * t * t / 2; if (vy - g * t < 0) { const f = this.top(x + vx * t, z + vz * t, Y + .7); if (f >= Y) return t } } return 2.4 }
  #push(x, z, y0, y1, R = this.R) { let hit = null; for (let k = 0; k < 2; k++) for (const b of this.boxes) { if (b.y1 <= y0 || b.y0 >= y1) continue; const l = x - (b.x0 - R), r = b.x1 + R - x, n = z - (b.z0 - R), f = b.z1 + R - z; if (l <= 0 || r <= 0 || n <= 0 || f <= 0) continue; const m = min(l, r, n, f); if (m === l) { x -= l; hit = { b, x: -1, z: 0 } } else if (m === r) { x += r; hit = { b, x: 1, z: 0 } } else if (m === n) { z -= n; hit = { b, x: 0, z: -1 } } else { z += f; hit = { b, x: 0, z: 1 } } } return { x, z, hit } }
  #air(vx, vz, vy, trick, late = 0) {
    const { c, s } = this, L = c.gait.run, foot = this.lead; let { x, z } = c.root.position, y = c.y, peak = y, u = 0, tr = trick, ut = 0, rem = this.#time(x, z, y, vx, vz, vy), T0 = rem, mid = false, side = null, was = 0, dive = false, bank = 0, spinV = 0, rise = null; const up0 = vy, F = n => c.k['foot' + n].getWorldPosition(c.v[8]), fl = F('L').clone(), fr = F('R').clone(), push_ = !late && vy > 3 ? (fl.y < fr.y ? { n: 'L', x: fl.x, y: fl.y, z: fl.z } : { n: 'R', x: fr.x, y: fr.y, z: fr.z }) : null; let push = push_, near = push && (c.state === 'floor' || abs(push.y - y) < .2); let reach_ = null; if (this.kicked) { const K = this.kicked, a = hypot(fl.x - K.x, fl.z - K.z) < hypot(fr.x - K.x, fr.z - K.z) ? 'L' : 'R'; push = { n: a, ...K }; near = true; this.kicked = null }
    this.#start(tr ? 'trick' : late ? 'fall' : 'jump', (t, dt) => {
      const g = this.g, m = hypot(g.x || 0, g.z || 0), wx = m > .1 ? g.x / max(1, m) : 0, wz = m > .1 ? g.z / max(1, m) : 0, sp = hypot(vx, vz); dt = max(dt, 1e-5);
      if (late && t < s.coyote && this.ask > 0) { this.ask = 0; return { again: () => this.launch(vx, vz, g.trick ? s.flipHop : s.hop, g.trick) } }
      if (g.trick && !tr && !side) { const k = this.#time(x, z, y, vx, vz, vy); if (k > .42) { tr = g.trick; ut = 0; this.move.name = 'trick'; c.blend(.12); c.onEvent?.('trick', c.root.position, 1) } }
      // steering: strong enough to choose the landing, too weak to stop in the air
      if (m > .1 && !side) { const top = max(sp, 3.4), a = s.steer * dt * (tr ? .7 : 1); let nx = vx + wx * a, nz = vz + wz * a; const n = hypot(nx, nz); if (n > top) { nx *= top / n; nz *= top / n } vx = nx; vz = nz } else if (!side) { vx *= 1 - .5 * dt; vz *= 1 - .5 * dt }
      let G = s.g; if (vy > 0 && !g.held && !tr && !late && t > .07) G *= 2.1; if (side) { side.t += dt; G *= vy > 0 ? .8 : .16 + side.t * .5; vy = max(vy, -2.2) }
      vy -= G * dt; vy = max(vy, -26); const y1 = y + vy * dt, px = x, pz = z; x += vx * dt; z += vz * dt;
      // walls
      const P = this.#push(x, z, y1 + .32, y1 + 1.55); x = P.x; z = P.z; const H = P.hit || (side && this.#push(x + -side.x * .1, z + -side.z * .1, y1 + .5, y1 + 1.4).hit);
      if (H) {
        const into = -(vx * H.x + vz * H.z), wish = -(wx * H.x + wz * H.z), along = hypot(vx, vz) > .1 ? sqrt(max(0, sp * sp - into * into)) : 0, d = { x: -H.x, z: -H.z }; H.b = this.#edge(x, z, d, H.b, this.R + .3); const reach = H.b.y1 - y1;
        const clear = !this.hit(x, z, d.x, d.z, H.b.y1 + .05, H.b.y1 + 1.1, 1.1) && this.top(x + d.x * (this.R + .3), z + d.z * (this.R + .3), H.b.y1 + .02) >= H.b.y1 - .02;
        if (this.ask > 0 && (reach > 1 || !clear) && t > .1) { this.ask = 0; const tx = vx + into * H.x, tz = vz + into * H.z, w = wx * H.x + wz * H.z; c.root.position.set(x, y1, z); c.y = y1; c.onEvent?.('kick', { x: x - H.x * this.R, y: y1 + .3, z: z - H.z * this.R }, 1); this.kicked = { x: x - H.x * (this.R - .1), y: y1 + .42, z: z - H.z * (this.R - .1), flat: .8, yaw: atan2(-H.x, -H.z), tip: -1.1 }; return { again: () => { return this.launch(tx * .8 + H.x * 4 + wx * .8, tz * .8 + H.z * 4 + wz * .8, g.trick ? 5.6 : 5.2, g.trick) } } }
        if (clear && reach > .3 && reach < 1.95 && (wish > .3 || into > 1.5) && (vy < 3.4 || reach < 1.2) && !(tr && ut > .1 && ut < .75)) { c.root.position.set(x, y1, z); c.y = y1; return { again: () => this.#hang(d, H.b, vy) } }
        if (!tr && !side && !rise && !this.rose && clear && reach >= 1.95 && reach < 3.1 && wish > .6 && vy > -2.5) { rise = { t: 0, a: atan2(d.x, d.z), n: 0 }; this.rose = true; vy = max(vy, 4.7); this.move.name = 'wallrun'; c.blend(.1); c.onEvent?.('wallrun', c.root.position, 1) }
        if (!tr && !rise && (reach > 1.95 || !clear) && along > 2.4 && wish > -.4 && !side && vy < 3.5 && vy > -4 && !this.sided) { side = { x: H.x, z: H.z, t: 0 }; this.sided = true; vy = max(vy, 2.1); c.blend(.14); this.move.name = 'wallside'; c.onEvent?.('wallside', c.root.position, 1) }
        if (into > 0) { vx += into * H.x; vz += into * H.z }
      }
      if (rise && ((rise.t += dt) > .42 || vy < .6)) { rise = null; c.blend(.16); this.move.name = 'jump' }
      if (side && (!H || side.t > 1.05 || hypot(vx, vz) < 1.8 || wx * side.x + wz * side.z > .6)) { side = null; this.move.name = 'jump'; c.blend(.2) }
      // floor, with a little forgiveness at the edge
      let f = this.top(x, z, max(y, y1) + (vy < 0 ? .33 : .02)); /* almost on top counts: the floor code lifts the last bit softly */ if (vy < 0 && f < y1) for (const [ox, oz] of [[.2, 0], [-.2, 0], [0, .2], [0, -.2]]) { const q = this.top(x + ox, z + oz, y + .02); if (q >= y1 && q > f) { f = q; x += ox * .6; z += oz * .6; break } }
      const now = hypot(vx, vz); peak = max(peak, y1); if (vy <= 0 && y1 <= f) { this.sided = this.rose = false; const drop = peak - f, go = { x: sin(c.yaw), z: cos(c.yaw) }, fwd = max(0, vx * go.x + vz * go.z); if (tr && ut < .8 || !tr && drop > s.roll) { c.root.position.set(x, f, z); c.y = f; c.speed = fwd; return { again: () => this.#roll(fwd > 1 ? { x: vx / now, z: vz / now } : go, max(fwd, 2.4)) } } return { done: true, x, z, y: f > y + .03 ? max(y1, f - .33) : f, speed: fwd, power: -vy * (tr ? .9 : 1), trick: tr, foot: reach_ } }
      y = y1; if (vy < -23 && !this.lost) { this.lost = true; c.onEvent?.('lost', c.root.position, -vy) }
      // heading follows the flight, or the stick when hardly moving; a flip keeps its line
      const aim = side ? atan2(vx, vz) : now > .8 ? atan2(vx, vz) : m > .1 ? atan2(wx, wz) : c.yaw, back = tr && TRICKS[tr].pitch < 0; let turn = atan2(sin(aim - c.yaw), cos(aim - c.yaw)); if (back && abs(turn) > 1.6) turn = 0; const yaw = c.yaw + clamp(turn, -1, 1) * min(1, dt * (tr ? 4 : side ? 16 : 9)); spinV = turn;
      const out = { x, z, y, yaw, speed: now }; rem = max(.02, this.#time(x, z, y, vx, vz, vy));
      // the last foot stays where it pushed until the leg is long; before landing the front foot reaches for the spot it will stand on
      if (near && t < .13) out.plant = [{ ...push, w: 1 - ss((t - .045) / .085) }];
      else if (!tr && !side && !rise && vy < 0 && rem < .17) { const h = c.gait.walk.foot, tx = x + vx * rem, tz = z + vz * rem, fy = this.top(tx, tz, y + .33); if (fy > y - 3) { const sx = sin(yaw), sz = cos(yaw); if (!reach_) { const a = F('L'), da = (a.x - x) * sx + (a.z - z) * sz, b = F('R'), db = (b.x - x) * sx + (b.z - z) * sz; reach_ = now > 1.4 ? (da > db ? 'L' : 'R') : 'LR' } const w = ss((.17 - rem) / .15) * .9; out.plant = [...reach_].map(n => { const i = n === 'L' ? .1 : -.1, a = now > 1.4 ? .16 : 0; return { n, x: tx + sx * a + sz * i, y: fy + h, z: tz + sz * a - sx * i, w } }) } }
      if (tr) { ut += clamp((1 - ut) / rem, .85, 2.5) * dt; if (ut >= 1) ut = .999; return { ...out, clip: c.s.run, t: ((foot > 0 ? .30 : .80) + L.mid) % 1 * L.d, ...flip(tr, ut) } }
      if (rise) { was += dt * 2.3; const st = Math.floor(was * 2); if (st !== rise.n) { rise.n = st; c.onEvent?.('touch', { x: x + sin(rise.a) * this.R, y: y + .4, z: z + cos(rise.a) * this.R }, .7) } const q = atan2(sin(rise.a - c.yaw), cos(rise.a - c.yaw)); return { ...out, yaw: c.yaw + q * min(1, dt * 14), clip: c.s.run, t: ((L.mid + was) % 1) * L.d, pitch: -.42 * ss(rise.t / .12) } }
      if (side) { const lean = (sin(yaw) * side.z - cos(yaw) * side.x) > 0 ? 1 : -1; bank += (lean * .42 - bank) * min(1, dt * 12); was += max(now, 3) * dt / L.stride * 1.05; const st = Math.floor(was * 2); if (st !== side.st) { side.st = st; c.onEvent?.('touch', { x: x - side.x * this.R, y: y + .2, z: z - side.z * this.R }, .7) } return { ...out, clip: c.s.run, t: ((L.mid + was) % 1) * L.d, spin: { roll: bank }, hands: { [lean > 0 ? 'L' : 'R']: { x: x - side.x * (this.R - .03) + sin(yaw) * (.22 - .34 * ((side.t * 1.9) % 1)), y: y + 1.32 + .05 * sin(side.t * 9), z: z - side.z * (this.R - .03) + cos(yaw) * (.22 - .34 * ((side.t * 1.9) % 1)), w: .85 * ss(side.t / .15) * (1 - ss(((side.t * 1.9) % 1 - .75) / .25)) } } } }
      bank += (clamp(-spinV * .5, -.25, .25) - bank) * min(1, dt * 8); u = clamp(vy > 0 ? .5 - vy / up0 * .5 : .5 + .5 * t / (t + rem), 0, 1); if (late) u = .55;
      const deep = peak - y + (vy * vy) / 26 > s.roll + 1.2 && rem < .19 && y - this.top(x + vx * rem, z + vz * rem, y) < 6; if (deep && peak - (y - .5) > s.roll) { if (!dive) { dive = true; c.blend(.16) } return { ...out, clip: 'Roll_RM', t: max(.2, ROLL.start - rem) } } dive = false;
      const M = (late && t > .12) || (rem + t > .62 && u > .32 && rem > .24); if (M !== mid) { mid = M; c.blend(.17) } const q = foot > 0 ? .30 : .80;
      // an edge in reach: the hands go for it before the body arrives
      if (m > .1 && vy < 3.4) { const l = hypot(wx, wz), d = { x: wx / l, z: wz / l }, h = this.hit(x, z, d.x, d.z, y + .5, y + 1.6, 1.25); if (h) { const b = this.#edge(x, z, d, h.b, h.t + .3), up = b.y1 - y, ax = abs(max(b.x0 - x, x - b.x1)) > abs(max(b.z0 - z, z - b.z1)) && (x < b.x0 || x > b.x1); if (up > .6 && up < 2.3 && this.top(x + d.x * (h.t + .35), z + d.z * (h.t + .35), b.y1 + .02) >= b.y1 - .02) { const n = ax ? { x: Math.sign(d.x), z: 0 } : { x: 0, z: Math.sign(d.z) }, px = x + d.x * (h.t + .04), pz = z + d.z * (h.t + .04); if (n.x * sin(yaw) + n.z * cos(yaw) > .5) this.aimed = min(1, (this.aimed || 0) + dt * 7), out.hands = Object.fromEntries([['L', 1], ['R', -1]].map(([k, i]) => [k, { x: px + n.z * .2 * i, y: b.y1 + .04, z: pz - n.x * .2 * i, w: .85 * ss(this.aimed) * ss((1.25 - h.t) / .8) }])) } } } if (!out.hands) this.aimed = 0;
      const wave = mid ? sin(t * 5.2) : 0, open = mid ? ss((t - .1) / .35) * min(1, rem * 3) : 0;                                                   // long falls: arms look for balance
      return { ...out, clip: mid ? 'NinjaJump_Idle_Loop' : c.s.run, t: mid ? t % 2 : ((q + L.mid + (u - .5) * .26) % 1 + 1) % 1 * L.d, pitch: lerp(.12, -.12, u) + (mid ? .12 : 0) - clamp((wx * vx + wz * vz) / max(1, now) < -.2 ? .15 : 0, 0, .2), spin: abs(bank) > .01 || open > .01 ? { roll: bank + wave * .05 * open, pitch: lerp(.1, -.1, u) + (mid ? .1 : 0) } : null };
    }); this.move.air = true; return true;
  }
  // both hands on the edge, the body swings in and is pulled up until the climb clip fits
  #hang(d, box, vy) {
    const { c, s } = this, top = box.y1, x = c.root.position.x, z = c.root.position.z, y = c.y, dist = (d.x ? (d.x > 0 ? box.x0 - x : x - box.x1) : (d.z > 0 ? box.z0 - z : z - box.z1)), h = top - y, to = top - 1, T = h > 1.12 ? .20 + .26 * (h - 1) + .02 * max(0, -vy) : .001, near = dist - .52; this.sided = this.rose = false; this.face = atan2(d.x, d.z); c.blend(.13); c.onEvent?.('grab', { x: x + d.x * dist, y: top, z: z + d.z * dist }, min(1.4, .6 + max(0, -vy) * .1)); const v0 = clamp(vy, -4, 3), y0 = y, sag = min(.16, .06 + max(0, -vy) * .03) * ss((h - 1.1) / .4), F = n => { const p = c.k['foot' + n].getWorldPosition(c.v[8]); return [p.x, p.y, p.z] }, f0 = { L: F('L'), R: F('R') }, one = f0.L[1] > f0.R[1] ? 'R' : 'L'; let hit1 = false, hit2 = false;
    this.#start('hang', t => {
      const u = min(1, t / T), e = ss((u - .3) / .7) * .85 + u * .15, yy = lerp(y0, to, e) - sag * sin(Math.PI * min(1, u / .62)) ** 2 + v0 * t * (1 - u) ** 2, w = ss(t / .07); if (t >= T) { c.root.position.set(x + d.x * near, T > .01 ? to : y, z + d.z * near); if (T <= .01) c.root.position.set(x, y, z); c.y = T > .01 ? to : y; c.speed = 1.6; this.move = null; this.face = atan2(d.x, d.z); this.#climb(d, T > .01 ? dist - near : dist, box); return this.#carry(t - T) }
      const H = i => ({ x: x + d.x * (dist + .04) + d.z * .22 * i, y: top + .03, z: z + d.z * (dist + .04) - d.x * .22 * i, w }); return { clip: 'NinjaJump_Idle_Loop', t: .2, x: x + d.x * near * e, z: z + d.z * near * e, y: yy, speed: 1.6, hands: { L: H(1), R: H(-1) }, spin: { pitch: -.20 * sin(Math.PI * min(1, u * 1.1)), roll: (one === 'L' ? 1 : -1) * .07 * sin(Math.PI * u) },
        // the weight hangs from the arms, the soles take it on the wall: one foot stops the swing, the other steps up and pushes
        plant: ['L', 'R'].map(n => { const i = n === 'L' ? 1 : -1, a = n === one, v = a ? ss(t / .10) : ss((u - .30) / .34), hgt = a ? y0 + .28 : max(y0 + .42, lerp(y0, to, .55) + .50), g = [x + d.x * (dist - .15) + d.z * .13 * i, hgt, z + d.z * (dist - .15) - d.x * .13 * i], p = f0[n], hold = [p[0], lerp(p[1], y0 + .05, ss(t / .15)), p[2]]; if (v > .9 && (a ? !hit1 : !hit2)) { if (a) hit1 = true; else hit2 = true; c.onEvent?.('touch', { x: g[0], y: g[1], z: g[2] }, .5) } return { n, x: lerp(hold[0], g[0], v) - d.x * .1 * sin(Math.PI * v), y: lerp(hold[1], g[1], v), z: lerp(hold[2], g[2], v) - d.z * .1 * sin(Math.PI * v), w: 1, flat: v, yaw: atan2(d.x, d.z), tip: -1.0, pole: [d.x * .5 + d.z * .55 * i, .75, d.z * .5 - d.x * .55 * i] } }) };
    }); return true;
  }
  // ---- weight on the ground: turning back and stopping are steps, not a change of numbers
  #soles() { const F = n => { const p = this.c.k['foot' + n].getWorldPosition(this.c.v[8]); return { x: p.x, y: p.y, z: p.z } }, q = ((this.c.phase % 1) + 1) % 1; return { L: F('L'), R: F('R'), lead: q < .25 || q > .75 ? 'R' : 'L' } }     // lead: the foot in the air, it lands next
  #clear(d, far) { const { c, s } = this, { x, z } = c.root.position; for (let q = .3; q <= far; q += .3) if (abs(this.top(x + d.x * q, z + d.z * q, c.y + s.step) - c.y) > .06) return false; return !this.hit(x, z, d.x, d.z, c.y + s.step, c.y + s.body, far + .1) }
  #foot(n, a, b, u, lift, more) { const e = ss(u); return { n, x: lerp(a.x, b.x, e), y: lerp(a.y, b.y, e) + lift * sin(Math.PI * clamp(u, 0, 1)), z: lerp(a.z, b.z, e), w: 1, ...more } }
  #pivot(turn) {
    const { c } = this, v0 = c.speed, y0 = c.yaw, d = { x: sin(y0), z: cos(y0) }, S = v0 * .15; if (!this.#clear(d, S + .6)) return false; const { x, z } = c.root.position, y = c.y, f = this.#soles(), A = f.lead, B = A === 'L' ? 'R' : 'L', ia = A === 'L' ? 1 : -1, h = c.stance.L.p.y, T = .50, run = c.gait.run, ph = c.phase; if (abs(turn) > 2.3) turn = -ia * (turn * -ia > 0 ? abs(turn) : 2 * Math.PI - abs(turn)); 
    const dist = t => { const u = clamp(t / .30, 0, 1); return v0 * .30 * (u - u ** 3 + u ** 4 / 2) }, go = t => { const u = clamp((t - .22) / .28, 0, 1); return 3.3 * .28 * (u ** 3 - u ** 4 / 2) }, at = q => ({ x: x + d.x * q + d.z * .11 * ia, y: y + h, z: z + d.z * q - d.x * .11 * ia }), P0 = at(dist(.09) + .46), P1 = at(max(dist(.09) + .46, S + .34)), liftAt = { ...f[B] }; let down = false; c.blend(.12);
    let bend = 0, X = x, Z = z, last = 0; this.#start('pivot', (t, dt) => {
      const g = this.g, m = hypot(g.x || 0, g.z || 0), want = y0 + turn, live = want + (bend += ((m > .3 ? clamp(atan2(sin(atan2(g.x, g.z) - want), cos(atan2(g.x, g.z) - want)), -.8, .8) : 0) - bend) * min(1, dt * 9)), yaw = lerp(y0, live, ss((t - .05) / .37)), e = { x: sin(live), z: cos(live) }, s1 = dist(t), s2 = go(t), v = t < .3 ? v0 * (1 - ss(t / .3)) : 0, ds = s2 - last, px = x + d.x * s1 + (X += e.x * ds) - x, pz = z + d.z * s1 + (Z += e.z * ds) - z; last = s2;
      if (this.ask > 0 && t > .16 || t >= T) return { done: true, x: px, z: pz, y, speed: max(1.2, 3.3 * ss((t - .22) / .28)), foot: B, yaw };
      if (!down && t > .09) { down = true; c.onEvent?.('step', P0, 1) }
      const a = ss(t / .15) * (1 - ss((t - .32) / .18)), tx = -d.x * .34 * a, tz = -d.z * .34 * a, fx = sin(yaw), fz = cos(yaw), slide = ss((t - .09) / .18), G = { x: lerp(P0.x, P1.x, slide), y: P0.y, z: lerp(P0.z, P1.z, slide) }, ex = x + d.x * S + e.x * (go(T) + .28) - e.z * .09 * ia, ez = z + d.z * S + e.z * (go(T) + .28) + e.x * .09 * ia;
      const off = ss((t - .38) / .12), q = ph + lerp(0, ((B === 'L' ? 0 : .5) - .07 - ph % 1 + 2) % 1, ss(t / T));
      return { clip: c.s.run, t: (((q + run.mid) % 1) + 1) % 1 * run.d, x: px, z: pz, y: y - .15 * a, yaw, speed: max(v, 3.3 * ss((t - .22) / .28)), spin: { pitch: tx * fx + tz * fz, roll: -(tx * fz - tz * fx) },
        plant: [{ ...this.#foot(A, f[A], G, t / .09, .05), w: 1 - off, flat: ss(t / .09) * (1 - off), yaw: lerp(y0, live, ss((t - .14) / .3) * .7), tip: -.35 * (1 - ss((t - .07) / .08)) + .55 * ss((t - .28) / .14) }, this.#foot(B, liftAt, { x: ex, y: y + h, z: ez }, (t - .11) / .37, .20, { flat: ss((t - .2) / .2), yaw, tip: .3 * (1 - ss((t - .3) / .15)) })] };
    }); return true;
  }
  #halt() {
    const { c } = this, v0 = c.speed, yaw = c.yaw, d = { x: sin(yaw), z: cos(yaw) }, S = v0 * .18; if (!this.#clear(d, S + .35)) return false; const { x, z } = c.root.position, y = c.y, f = this.#soles(), A = f.lead, B = A === 'L' ? 'R' : 'L', T = .56, run = c.gait.run, ph = c.phase, dist = t => { const u = clamp(t / .36, 0, 1); return S * 2 * (u - u ** 3 + u ** 4 / 2) }, st = n => { const p = c.stance[n].p, q = S + p.z; return { x: x + d.x * q + d.z * p.x, y: y + p.y, z: z + d.z * q - d.x * p.x } }, PA = st(A), PB = st(B); let down = false; c.blend(.26);
    this.#start('halt', t => {
      const g = this.g, m = hypot(g.x || 0, g.z || 0), s1 = dist(t), v = t < .36 ? v0 * (1 - ss(t / .36)) : 0, px = x + d.x * s1, pz = z + d.z * s1; if (m > .15 && t > .05 || this.ask > 0 || t >= T) return { done: true, x: px, z: pz, y, speed: t >= T ? 0 : v };
      if (!down && t > .10) { down = true; c.onEvent?.('step', PA, .9) } const a = ss(t / .15) * (1 - ss((t - .24) / .30)), L = c.a[c.s.idle].getClip().duration;
      return { clip: c.s.idle, t: ((c.clock || 0) % L), x: px, z: pz, y: y - .10 * a, yaw, speed: v, spin: { pitch: -.24 * a, roll: (A === 'L' ? 1 : -1) * .05 * a }, plant: [{ ...this.#foot(A, f[A], PA, t / .10, .05), flat: ss(t / .1), tip: -.4 * (1 - ss((t - .08) / .1)) }, this.#foot(B, f[B], PB, (t - .16) / .30, .09, { flat: ss((t - .1) / .3), tip: .45 * sin(Math.PI * clamp((t - .06) / .3, 0, 1)) })] };
    }); return true;
  }
  #fall(d, v) {    if (this.s.free) { this.c.blend(.22); return this.#air(d.x * v, d.z * v, 0, null, 1) }
                                                              // walked off an edge: a free fall that finds its own floor
    const { c, s } = this; let { x, z } = c.root.position, y = c.y, vy = 0; c.blend(.2); this.#start('fall', (t, dt) => { vy -= s.g * dt; const ny = y + vy * dt, f = this.top(x, z, y); x += d.x * v * dt; z += d.z * v * dt; if (ny <= f) { if (vy * vy / 2 / s.g > s.roll) { c.root.position.set(x, f, z); c.y = f; this.move = null; this.#roll(d, v); return this.#carry(0) } return { done: true, y: f, speed: v, power: -vy } } y = ny; if (vy < -24 && !this.lost) { this.lost = true; c.onEvent?.('lost', c.root.position, -vy) } return { clip: 'NinjaJump_Idle_Loop', t: t % 2, x, z, y, speed: v } });
  }

  reset(x, y, z, yaw = 0) { const c = this.c; this.move = null; this.sided = this.rose = false; this.face = null; this.lost = false; this.air = 0; c.drive = null; c.state = 'floor'; c.root.position.set(x, y, z); c.y = y; c.yaw = yaw; c.speed = 0; c.vy = 0; c.blend(.1) }

  update(dt, g = {}) {
    if (!(dt > 0)) return; dt = min(dt, .05); const { c, s } = this, m = hypot(g.x || 0, g.z || 0); this.ask = g.jump || (s.free && g.trick) ? s.buffer : this.ask - dt; if (g.trick) this.want = g.trick; else if (this.ask <= 0) this.want = null; this.g = g;
    if (s.free && !this.move && this.ask > 0 && c.state === 'crouch') this.ask = 0;
    if (!this.move && (c.state === 'floor' || c.state === 'drive')) {
      const d = m > .1 && c.speed > .3 ? { x: sin(c.yaw), z: cos(c.yaw) } : null, { x, z } = c.root.position, on = this.top(x, z, c.y + s.step) >= c.y - s.step; this.air = on ? 0 : this.air + dt;
      if (s.free && !on && this.ask > 0 && this.air <= s.coyote || s.free && on && this.ask > 0 && (this.want || !(d && this.#look(d, true)))) {
        const w = this.want; this.ask = 0; this.want = null; this.face = null; const h = w ? s.flipHop : s.hop, v = c.speed > .6 || m > .1 ? max(c.speed, m > .1 ? 2.2 : 0) : 0, a = m > .1 && c.speed < 1.5 ? atan2(g.x, g.z) : c.yaw, bk = w && TRICKS[w].pitch < 0; c.onEvent?.(w ? 'trick' : 'jump', c.root.position, 1); this.sided = false; this.launch(sin(a) * (bk && v < 1 ? -1.3 : v), cos(a) * (bk && v < 1 ? -1.3 : v), h, w);
      } else if (this.move) this.ask = 0;
      else if (s.free && on && m > .3 && c.speed > 2.6 && abs(atan2(sin(atan2(g.x, g.z) - c.yaw), cos(atan2(g.x, g.z) - c.yaw))) > 2 && this.#pivot(atan2(sin(atan2(g.x, g.z) - c.yaw), cos(atan2(g.x, g.z) - c.yaw)))) this.ask = 0;
      else if (s.free && on && m < .1 && c.speed > 1.5 && c.speed < 3.4 && this.#halt()) this.ask = 0;
      else if (d && (s.auto ? g.run || this.ask > 0 : this.ask > 0) && this.#look(d, g.run)) this.ask = 0; else if (!on && this.air > s.coyote) this.#fall(d || { x: sin(c.yaw), z: cos(c.yaw) }, c.speed);
      else if (d) { const w = this.hit(x, z, d.x, d.z, c.y + s.step, c.y + s.body, .42); if (w) c.speed = min(c.speed, max(0, (w.t - .3) * 8)) }                       // nothing fits: don't run into the wall
      if (!this.move && d && on && !(s.free && c.speed > 2.4) && this.top(x + d.x * .3, z + d.z * .3, c.y + s.step) < c.y - s.step) c.speed = min(c.speed, m > .1 && g.run ? c.speed * .8 : 1);             // toes at an edge with no roof in reach
    }
    if (this.move) {
      const M = this.move; M.t += dt; let r = M.step(M.t, dt); for (let i = 0; i < 3 && r.again; i++) { this.move = null; r.again(); this.move.t = 1e-4; r = this.move.step(1e-4, 1e-4) }
      if (r.done) { this.move = null; if (r.x !== undefined && s.free) { c.root.position.x = r.x; c.root.position.z = r.z } c.drive = null; c.y = r.y; c.speed = r.speed; if (r.yaw !== undefined) c.yaw = r.yaw; c.phase = r.foot && r.foot !== 'LR' ? (r.foot === 'L' ? 0 : .5) - .07 : Math.round(c.phase * 2) / 2 + .02; c.blend(r.power ? .16 : .14); if (r.power) { c.dip.v = -r.power * (r.trick ? .55 : .4); c.onEvent?.('land', c.root.position, r.power) } if (r.fall) this.#fall({ x: sin(c.yaw), z: cos(c.yaw) }, r.speed); return c.update(dt, { ...g, jump: false }) }
      const F = this.move.face, near = F == null ? c.yaw : c.yaw + atan2(sin(F - c.yaw), cos(F - c.yaw)) * min(1, dt * 14);
      c.drive = { yaw: near, pitch: 0, ...r }; return c.update(dt, {});
    }
    c.drive = null; c.update(dt, { ...g, jump: !s.free && g.jump && this.ask > 0 }); if (s.free) { const q = c.root.position, P = this.#push(q.x, q.z, c.y + s.step, c.y + s.body); if (P.hit) { const nx = P.x - q.x, nz = P.z - q.z; const l = hypot(nx, nz), a = min(1, max(.07, 5 * dt) / max(l, 1e-6)); q.x += nx * a; q.z += nz * a; const go = -(sin(c.yaw) * P.hit.x + cos(c.yaw) * P.hit.z); if (go > .3) c.speed *= 1 - go * min(1, dt * 14) } }                                                                                                      // nothing to climb or cross: an ordinary jump
  }
}
