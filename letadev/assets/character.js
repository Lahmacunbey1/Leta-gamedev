// Skinned character controller for three.js (tested with r180). It measures the clips itself; speed, phase and foot contact are never typed in.
//   const c = new Character(THREE, gltf, { walk: 'Walk_Loop', run: 'Sprint_Loop', idle: 'Idle_Loop' }); scene.add(c.root);
//   every frame: c.update(dt, { x, z, run, jump })     x,z: wanted world direction (length 0–1)      one-shot: c.play('Punch_Cross')
//   c.onEvent = (name, pos, power) => …   'step' | 'jump' | 'land' | 'done'   attach dust, sound and shake here
//   c.drive = {clip, t, x, y, z, yaw, speed, pitch, hands, plant: [{n: 'L', x, y, z, w}]} lets another script move the body (parkour.js does); null gives control back
// Conventions: +Y up, model faces +Z. For another skeleton pass its bone names in `bones`.
const { min, max, abs, exp, hypot, atan2, sin, cos, PI, sqrt } = Math;
const clamp = (x, a, b) => min(b, max(a, x)), ss = x => (x = clamp(x, 0, 1), x * x * (3 - 2 * x)), lerp = (a, b, t) => a + (b - a) * t;
const wrap = a => atan2(sin(a), cos(a)), spring = (o, target, f, s, dt) => { const w = 2 * PI * f, n = Math.ceil(dt * 120), h = dt / n; for (let i = 0; i < n; i++) { o.v += (-2 * s * w * o.v - w * w * (o.x - target)) * h; o.x += o.v * h } return o.x };
const NAMES = { hips: 'DEF-hips', spine: 'DEF-spine.001', chest: 'DEF-spine.003', head: 'DEF-head', thighL: 'DEF-thigh.L', shinL: 'DEF-shin.L', footL: 'DEF-foot.L', toeL: 'DEF-toe.L', thighR: 'DEF-thigh.R', shinR: 'DEF-shin.R', footR: 'DEF-foot.R', toeR: 'DEF-toe.R' };

export class Character {
  constructor(T, gltf, s = {}) {
    this.T = T; this.s = { idle: 'Idle_Loop', walk: 'Walk_Loop', run: 'Sprint_Loop', takeoff: 'Jump_Start', air: 'Jump_Loop', land: 'Jump_Land', walkSpeed: 1.4, runSpeed: 4.4, accel: 5, brake: 8, turn: 9, jump: 0.5, cadence: 165, ground: () => 0, ...s };
    this.root = new T.Group(); this.lean = new T.Group(); this.root.add(this.lean); this.model = gltf.scene; this.lean.add(this.model);
    this.k = {}; for (const [a, n] of Object.entries({ ...NAMES, ...s.bones })) { const b = this.model.getObjectByName(T.PropertyBinding.sanitizeNodeName(n)); if (!b) throw new Error('missing bone: ' + n); this.k[a] = b }
    this.boneList = []; this.model.traverse(o => { if (o.isBone) this.boneList.push(o); if (o.isMesh) o.frustumCulled = false });
    this.mx = new T.AnimationMixer(this.model); this.a = {};
    this.rootMotion = {};                                                    // clips named _RM or M_ (scripts/mocap.py): their travel is taken out and handed to whoever drives them
    this.flight = {}; for (const c of gltf.animations) if (c.userData?.flight?.[0] != null) this.flight[c.name] = c.userData.flight;
    for (let c of gltf.animations) { const j = c.tracks.findIndex(t => t.name === 'root.position'); if (/_RM$|^M_/.test(c.name) && j >= 0) { const e = c.tracks[j].createInterpolant(); this.rootMotion[c.name] = t => { const p = e.evaluate(t); return { up: p[1], fwd: p[2] } }; c = c.clone(); c.tracks.splice(j, 1) } const a = this.mx.clipAction(c); a.play(); a.setEffectiveWeight(0); this.a[c.name] = a }
    for (const x of ['idle', 'walk', 'run', 'takeoff', 'air', 'land']) if (!this.a[this.s[x]]) throw new Error('missing clip: ' + this.s[x]);
    const V = () => new T.Vector3(), Q = () => new T.Quaternion(); this.v = [...Array(9)].map(V); this.q = [...Array(5)].map(Q);
    this.last = this.boneList.map(Q); this.raw = this.boneList.map(Q); this.rawHips = V(); this.ext = this.boneList.map(Q); this.shown = this.boneList.map(Q); this.limbs = this.boneList.map((b, i) => [i, /shoulder|upper_?arm|forearm/i.test(b.name) ? 17 : /thigh|shin/i.test(b.name) ? 22 : /hand|foot|toe/i.test(b.name) ? 26 : /head|neck/i.test(b.name) ? 16 : 0]).filter(x => x[1]); this.wv = this.boneList.map(V); this.kp = [V(), V(), V(), V()]; this.gt = 9; this.gs = .2;
    this.model.updateMatrixWorld(true); const S = this.k; this.thighLen = S.shinL.getWorldPosition(V()).distanceTo(S.thighL.getWorldPosition(V())); this.shinLen = S.footL.getWorldPosition(V()).distanceTo(S.shinL.getWorldPosition(V()));
    // how the feet stand when the figure just stands: the target of every planted step
    this.a[this.s.idle].setEffectiveWeight(1); this.a[this.s.idle].time = 0; this.mx.update(0); this.model.updateMatrixWorld(true); this.stance = Object.fromEntries(['L', 'R'].map(n => [n, { p: S['foot' + n].getWorldPosition(V()), q: S['foot' + n].getWorldQuaternion(Q()) }])); this.a[this.s.idle].setEffectiveWeight(0);
    this.gait = { walk: this.#measure(this.s.walk), run: this.#measure(this.s.run) };
    this.feet = ['L', 'R'].map(n => ({ n, locked: false, pos: V(), pad: V(), offset: V(), last: V(), down: false }));
    this.yaw = 0; this.speed = 0; this.phase = 0; this.vy = 0; this.y = 0; this.state = 'floor'; this.t = 0; this.action = null; this.yx = { x: 0, v: 0 }; this.yz = { x: 0, v: 0 }; this.dip = { x: 0, v: 0 }; this.look = { x: 0, v: 0 }; this.mv = { x: 0, v: 0 }; this.sinceSpeed = 0; this.first = true;
  }
  // The clip's true speed, the middle of left contact and each foot's contact range, found by sampling.
  #measure(name) {
    const a = this.a[name], d = a.getClip().duration, N = 96, r = { name, d }, P = { L: [], R: [] }, v = this.v[0]; a.setEffectiveWeight(1);
    for (let i = 0; i < N; i++) { a.time = i / N * d; this.mx.update(0); this.model.updateMatrixWorld(true); for (const n of 'LR') { const f = this.k['foot' + n].getWorldPosition(v).clone(), u = this.k['toe' + n].getWorldPosition(v).clone(); P[n].push([f.y, u.y, u.z, f.z]) } }
    a.setEffectiveWeight(0); const hz = []; r.down = {};
    for (const n of 'LR') { const p = P[n], m0 = min(...p.map(x => x[0])), m1 = min(...p.map(x => x[1])); const b = p.map(x => min(x[0] - m0, x[1] - m1) < .025); r.down[n] = b; p.forEach((x, i) => { const j = (i + 1) % N, e = x[1] - m1 <= .02 || x[1] - m1 < x[0] - m0 ? 2 : 3; if (b[i] && b[j]) hz.push((x[e] - p[j][e]) * N / d) }) }
    hz.sort((x, y) => x - y); const core = hz.slice(hz.length * .2 | 0, Math.ceil(hz.length * .8)); r.speed = core.reduce((x, y) => x + y, 0) / core.length;   // drop the ends (touch-down and lift-off)
    r.foot = min(...P.L.map(x => x[0]), ...P.R.map(x => x[0])); r.toe = min(...P.L.map(x => x[1]), ...P.R.map(x => x[1])); r.stride = r.speed * d;                                   // stride: distance covered per cycle (m)
    const mid = b => { let x = 0, y = 0; b.forEach((o, i) => { if (o) { x += cos(i / N * 2 * PI); y += sin(i / N * 2 * PI) } }); return (atan2(y, x) / 2 / PI + 1) % 1 }; r.mid = mid(r.down.L); return r;
  }
  #transition(duration) { this.gt = 0; this.gs = duration; this.ext.forEach((q, i) => q.copy(this.shown[i])) }     // the old pose keeps moving and melts into the new one ("dead blending")
  play(name, { speed = 1, fadeIn = .18, fadeOut = .22, start = 0, end = 1, lockMove = true } = {}) { if (!this.a[name]) throw new Error('missing clip: ' + name); if (this.state !== 'floor') return false; this.action = { name, speed, fadeOut, t: start * this.a[name].getClip().duration, end: end * this.a[name].getClip().duration, lockMove }; this.#transition(fadeIn); return true }
  get busy() { return !!this.action || !!this.drive }
  // the root turns by a, the body on screen doesn't: for moves that end facing the other way
  about(a) {
    this.yaw += a; const { q, k } = this, P = k.hips.parent.getWorldQuaternion(q[0]), Y = q[1].setFromAxisAngle(this.v[0].set(0, 1, 0), -a), i = this.boneList.indexOf(k.hips); q[2].copy(P).invert().multiply(Y).multiply(P); for (const l of [this.last, this.ext, this.shown, this.raw]) l[i].premultiply(q[2]);
    for (const p of [this.kp[0], this.kp[1], this.rawHips, k.hips.position]) p.applyQuaternion(q[2]); this.wv[i].applyQuaternion(q[2]);
  }
  blend(duration = .15) { this.#transition(duration) }

  update(dt, g = {}) {
    if (!(dt > 0)) return; dt = min(dt, .05); g = { ...g, x: g.x || 0, z: g.z || 0 }; const { s, a, gait, root, k } = this, m = min(1, hypot(g.x, g.z)), D_ = this.drive, onFloor = !D_ && this.state === 'floor', v0 = this.speed, yaw0 = this.yaw;
    if (D_) { this.state = 'drive'; this.action = null; for (const f of this.feet) { f.locked = false; f.down = false } } else if (this.state === 'drive') this.state = 'floor';
    // speed and heading: what is wanted, then mass
    const want = this.action?.lockMove ? 0 : m < .08 ? 0 : (g.run ? s.runSpeed : s.walkSpeed) * m;
    if (!D_ && m >= .08 && !this.action?.lockMove) { const d = wrap(atan2(g.x, g.z) - this.yaw), r = s.turn * (onFloor ? lerp(1, .55, ss(this.speed / s.runSpeed)) : .25) * dt; this.yaw += clamp(d * min(1, dt * 12), -r, r); this.speed *= 1 - .6 * dt * 6 * ss((abs(d) - .8) / 1.6) }
    if (onFloor) { const d = want - this.speed; this.speed += clamp(d, -s.brake * dt, s.accel * dt) }
    // jump
    if (g.jump) this.jumpAsk = .14; else this.jumpAsk = (this.jumpAsk || 0) - dt; this.t += dt;
    if (onFloor && this.jumpAsk > 0 && !this.action) { this.state = 'crouch'; this.t = 0; this.jumpAsk = 0; this.#transition(.09) }
    if (this.state === 'crouch' && this.t > .11) { this.state = 'flight'; this.t = 0; this.vy = sqrt(2 * 9.8 * s.jump * 1.35); this.duration = 2 * this.vy / (9.8 * 1.35); for (const f of this.feet) f.locked = false; this.#transition(.14); this.onEvent?.('jump', root.position, 1) }
    if (this.state === 'flight') { this.vy -= 9.8 * 1.35 * dt; this.y += this.vy * dt; const z = s.ground(root.position.x, root.position.z); if (this.y <= z && this.vy < 0) { const power = -this.vy; this.hard = clamp(power / 9, .3, 1); this.y = z; this.state = this.speed > .7 ? 'floor' : 'land'; this.t = 0; this.dip.v = -power * .55; this.phase = Math.round(this.phase * 2) / 2 + .02; this.#transition(this.state === 'land' ? .07 : .16); this.onEvent?.('land', root.position, power) } }
    if (this.state === 'land' && (this.t > .8 || want > .5 && this.t > .12)) { this.state = 'floor'; this.#transition(.25) }
    if (D_) { root.position.x = D_.x; root.position.z = D_.z; this.y = D_.y; this.yaw = D_.yaw; this.speed = D_.speed }
    else root.position.x += sin(this.yaw) * this.speed * dt; if (!D_) root.position.z += cos(this.yaw) * this.speed * dt; root.rotation.y = this.yaw;
    if (this.state !== 'flight' && !D_) { const z = s.ground(root.position.x, root.position.z); this.y += (z - this.y) * (1 - exp(-14 * dt)) } root.position.y = this.y;
    // clip blend: walk and run share one phase and stride follows speed, so feet don't slide
    const Y = gait.walk, K = gait.run, w = clamp((this.speed - Y.speed * 1.15) / (K.speed - Y.speed * 1.15), 0, 1), kw = ss(w * 1.35), cycle0 = lerp(Y.stride, K.stride, kw), natural = this.speed * 120 / lerp(s.cadence, s.cadence + 25, ss((this.speed - 4) / 4));
    const cycle = lerp(cycle0, clamp(natural, cycle0 * .68, cycle0 * 1.1), kw); this.ratio = cycle / cycle0;                                   // if the clip's stride is too long for this speed it is shortened and cadence stays human
    const f0 = this.phase; if (this.state === 'floor' || this.state === 'crouch') this.phase += this.speed * dt / cycle; const mv = clamp(spring(this.mv, ss(this.speed / .55), 1.9, 1, dt), 0, 1);                       // idle/walk weight is spread over time, so hard braking doesn't pop
    for (const x of Object.values(a)) x.setEffectiveWeight(0);
    const put = (name, t, wt) => { const x = a[name]; x.time = clamp(t, 0, x.getClip().duration - 1e-4); x.setEffectiveWeight(wt) }, at = (o) => ((this.phase + o.mid) % 1 + 1) % 1 * o.d; this.clock = (this.clock || 0) + dt;
    if (D_) put(D_.clip, D_.t, 1);
    else if (this.action) { const i = this.action; i.t += dt * i.speed; put(i.name, i.t, 1); if (i.t >= i.end) { this.action = null; this.#transition(i.fadeOut); this.onEvent?.('done', root.position, 0) } }
    else if (this.state === 'crouch') put(s.takeoff, this.t * 1.55, 1);
    else if (this.state === 'flight') put(s.takeoff, .17 + 1.1 * clamp(this.t / this.duration, 0, 1) ** 1.2, 1);
    else if (this.state === 'land') { put(s.land, .06 + this.t, this.hard); put(s.idle, this.clock % a[s.idle].getClip().duration, 1 - this.hard) }
    else { const L = a[s.idle].getClip().duration; put(s.idle, this.clock % L, 1 - mv); put(s.walk, at(Y), mv * (1 - kw)); put(s.run, at(K), mv * kw) }
    // The mixer doesn't rewrite bones whose value is unchanged: added rotations would stay and pile up. Restore the raw pose first.
    if (!this.first) { this.boneList.forEach((b, i) => b.quaternion.copy(this.raw[i])); k.hips.position.copy(this.rawHips) }
    this.mx.update(0); this.boneList.forEach((b, i) => this.raw[i].copy(b.quaternion)); this.rawHips.copy(k.hips.position);
    // transition: the old pose's velocity dies out, the new pose takes over
    const B = this.boneList, [q0, q1, q2, q3] = this.q; this.gt += dt; const al = ss(this.gt / this.gs);
    if (this.gt < this.gs && !this.first) B.forEach((b, i) => { const wv = this.wv[i].multiplyScalar(exp(-dt * 12)), n = wv.length(); if (n > 1e-4) this.ext[i].premultiply(q0.setFromAxisAngle(this.v[0].copy(wv).divideScalar(n), n * dt)); q1.copy(this.ext[i]).slerp(b.quaternion, al); b.quaternion.copy(q1) });
    B.forEach((b, i) => { if (this.gt >= this.gs) { q0.copy(b.quaternion).multiply(q2.copy(this.last[i]).invert()); if (q0.w < 0) q0.set(-q0.x, -q0.y, -q0.z, -q0.w); const n = 2 * Math.acos(min(1, q0.w)), z = sqrt(max(1e-12, 1 - q0.w * q0.w)); this.wv[i].set(q0.x, q0.y, q0.z).multiplyScalar(n > 1e-4 ? min(n / dt, 14) / z : 0) } this.last[i].copy(b.quaternion) });
    const kl = k.hips, H = this.kp; if (this.first) { H[0].copy(kl.position) } if (this.gt - dt < 1e-6 && !this.first) H[1].copy(H[0]); if (this.gt < this.gs && !this.first) kl.position.lerpVectors(H[1], this.v[0].copy(kl.position), al); H[0].copy(kl.position);
    if (this.spun) { this.lean.position.set(0, 0, 0); this.lean.rotation.set(0, 0, 0); this.spun = false }
    // body: leans with acceleration, banks into turns; the landing dip dies on a spring
    const acc = D_ ? 0 : (this.speed - v0) / dt, omega = wrap(this.yaw - yaw0) / dt, yb = this.state === 'flight' ? 0 : 1;
    this.lean.rotation.x = spring(this.yx, D_ ? D_.pitch || 0 : yb * clamp(acc * .03, -.2, .16), D_ ? 4 : 2.2, .9, dt); this.lean.rotation.z = spring(this.yz, -yb * clamp(this.speed * omega / 9.8 * .8, -.3, .3), 2.4, 1, dt); spring(this.dip, 0, 2.6, .85, dt); this.lean.position.y = max(-.3, this.dip.x);
    const gaze = m >= .08 ? clamp(wrap(atan2(g.x, g.z) - this.yaw), -1, 1) * .55 : 0; spring(this.look, gaze, 2.5, 1, dt); if (abs(this.look.x) > 1e-3) { k.chest.rotateY(this.look.x * .35); k.head.rotateY(this.look.x * .65) }
    this.layers?.(k, dt, this);                                               // small additive motion of your own (breath, balance, gaze): rotate bones here, the raw pose is restored every frame
    root.updateMatrixWorld(true);
    if (D_) { for (const f of this.feet) f.offset.set(0, 0, 0); this.lowered = 0; if (D_.floor) { const low = min(...['footL', 'footR', 'toeL', 'toeR'].map(n => k[n].getWorldPosition(this.v[0]).y)) - D_.y - .012; if (low < 0) { this.lean.position.y -= low; root.updateMatrixWorld(true) } } this.#reach(D_, dt); if (D_.pose) this.#pose(D_.pose); if (D_.spin) this.#spin(D_.spin); if (D_.plant) for (const f of D_.plant) if (f.w > .01) this.#plantOne(f); if (D_.hands && (D_.pose || D_.spin)) this.#hands(D_.hands) } else { this.#plantFeet(dt, f0, mv, kw, cycle); if (this.feet.some(f => (f.up || 0) + (f.back || 0) > .002)) this.#reach({}, dt) } if (s.wide) this.#clear(s.wide, D_); this.#drag(dt, D_); this.first = false;
  }
  // no limb turns faster than muscles allow; what is on screen is what the next transition starts from
  #drag(dt, d) {
    if (!this.first && (d || this.state === 'floor')) { let n = 0; for (const [i, w] of this.limbs) { const m = (!d ? w < 18 ? 20 : 32 : d.hands && w === 17 ? 24 : w) * dt, a = this.shown[i], b = this.boneList[i].quaternion, g = a.angleTo(b); if (g > m) { b.copy(this.q[0].copy(a).slerp(b, m / g)); n++ } } if (n) this.root.updateMatrixWorld(true) }
    this.boneList.forEach((b, i) => this.shown[i].copy(b.quaternion));
  }
  // arms stay outside the clothes: the trunk is an elliptic tube, wide = [half width, half depth] in metres with everything worn on it
  #clear(e, d) {
    const V = this.cV ??= Array.from({ length: 8 }, () => new this.T.Vector3()), [h, c, X, Z, S, p, g, u] = V, { k } = this, P = m => this.model.getObjectByName(this.T.PropertyBinding.sanitizeNodeName(m)); k.hips.getWorldPosition(h); k.chest.getWorldPosition(c); u.subVectors(c, h); const L = u.length(); u.divideScalar(L);
    P('DEF-shoulder.L').getWorldPosition(X); P('DEF-shoulder.R').getWorldPosition(p); X.sub(p); X.addScaledVector(u, -X.dot(u)).normalize(); Z.crossVectors(X, u);
    for (const n of 'LR') {
      const w = 1 - ss(d?.hands?.[n]?.w || 0); if (w < .01) continue; const up = P('DEF-upper_arm.' + n), B = ['DEF-forearm.', 'DEF-hand.', 'DEF-f_middle.02.'].map(m => P(m + n)); up.getWorldPosition(S); let mx = .004, gx = 0, gz = 0, bp = null;
      for (let i = 0; i < 5; i++) {                                         // elbow, middle of the forearm, wrist, palm, fingers
        const b = B[i >> 1] || B[1]; b.getWorldPosition(p); if (i & 1) p.add(B[(i >> 1) + 1]?.getWorldPosition(g) || p).multiplyScalar(.5); g.subVectors(p, h); const y = g.dot(u), f = ss((y + .30) / .12) * (1 - ss((y - L * .55) / (L * .4))); if (f < .01) continue; const r = i < 2 ? .045 : .03, x = g.dot(X), z = g.dot(Z), A = e[0] + r, C = e[1] + r, q = hypot(x / A, z / C); if (q >= 1) continue;
        const sx = n === 'L' ? 1 : -1, nx = x / A + sx * .5 * (1 - q), nz = z / C, l = hypot(nx, nz) || 1, D = (1 - q) * min(A, C) * f * w; if (D > mx) { mx = D; gx = nx / l * D; gz = nz / l * D; bp = (this.cP ??= new this.T.Vector3()).copy(p) } }
      if (!bp) continue; g.copy(bp).addScaledVector(X, gx).addScaledVector(Z, gz).sub(S).normalize(); bp.sub(S).normalize(); const [q0, q1] = this.q; q0.setFromUnitVectors(bp, g); up.getWorldQuaternion(q1).premultiply(q0); up.parent.getWorldQuaternion(q0).invert(); up.quaternion.copy(q0.multiply(q1)); up.updateMatrixWorld(true) } }
  // hands that really touch: drive.hands = { L: {x, y, z, w}, R: … }, w is how much of the arm follows. drive.solid = a box {x0, x1, y0, y1, z0, z1} the feet pass over, not through
  #reach(d, dt) {
    const g = this.v[8], b = d.solid;
    for (const f of this.feet) {                                          // near the top the foot is lifted over the edge, further down it is pushed back out of the wall
      const F = this.k['foot' + f.n].getWorldPosition(this.v[2]), U = this.k['toe' + f.n].getWorldPosition(this.v[1]), sx = sin(this.yaw), sz = cos(this.yaw); let up = 0, back = 0; const n = f.n;
      if (b) for (const p of [F, U]) { const side = min(p.x - b.x0, b.x1 - p.x, p.z - b.z0, b.z1 - p.z), low = b.y1 + .04 - p.y; if (side < -.1 || low <= 0 || p.y < b.y0) continue; const deep = min(abs(sx) > .1 ? (sx > 0 ? p.x - b.x0 : p.x - b.x1) / sx : 9, abs(sz) > .1 ? (sz > 0 ? p.z - b.z0 : p.z - b.z1) / sz : 9), wall = ss((low - .12) / .3); up = max(up, low * (1 - wall) * ss((side + .1) / .16)); back = max(back, wall * max(0, deep + .03)) }
      const e = 1 - exp(-dt * 38); up = f.up = (f.up || 0) + (up - (f.up || 0)) * e; back = f.back = (f.back || 0) + (back - (f.back || 0)) * e;
      if (up + back > .001) { g.copy(F); g.y += up; g.x -= sx * back; g.z -= sz * back; this.#limb(this.k['thigh' + n], this.k['shin' + n], this.k['foot' + n], g, 1, true) }
    }
    if (d.hands && !d.pose && !d.spin) this.#hands(d.hands);
  }
  #hands(o) {
    const g = this.v[8]; for (const n of 'LR') { const h = o[n], P = m => this.model.getObjectByName(this.T.PropertyBinding.sanitizeNodeName(m + n)); if (h && h.w > .01 && P('DEF-hand.')) this.#limb(P('DEF-upper_arm.'), P('DEF-forearm.'), P('DEF-hand.'), g.set(h.x, h.y, h.z), h.w) }
  }
  // a pose written in the body's own frame: metres from the hip centre, x left, y up, z forward. { w, curl, head, feet: {L: [x,y,z], R}, hands: {L, R} }
  #pose(o) {
    const g = this.v[8], P = m => this.model.getObjectByName(this.T.PropertyBinding.sanitizeNodeName(m)), { k } = this, w = o.w, at = p => { k.thighL.getWorldPosition(g); const x = g.x, y = g.y, z = g.z; k.thighR.getWorldPosition(g); const s = sin(this.yaw), c = cos(this.yaw); return g.set((g.x + x) / 2 + c * p[0] + s * p[2], (g.y + y) / 2 + p[1], (g.z + z) / 2 - s * p[0] + c * p[2]) };
    const X = this.pX ??= new this.T.Vector3(), Y = this.pY ??= new this.T.Vector3(), bend = (b, a) => { const [q0, q1] = this.q; q0.setFromAxisAngle(X.set(cos(this.yaw), 0, -sin(this.yaw)), a * w); b.getWorldQuaternion(q1).premultiply(q0); b.parent.getWorldQuaternion(q0).invert(); b.quaternion.copy(q0.multiply(q1)); b.updateMatrixWorld(true) };
    bend(k.spine, (o.curl || 0) * .3); bend(P('DEF-spine.002'), (o.curl || 0) * .35); bend(k.chest, (o.curl || 0) * .35); bend(P('DEF-neck'), (o.head || 0) * .5); bend(k.head, (o.head || 0) * .5);
    for (const n of 'LR') { const i = n === 'L' ? 1 : -1, s = sin(this.yaw), c = cos(this.yaw); if (o.feet) this.#limb(k['thigh' + n], k['shin' + n], k['foot' + n], at(o.feet[n]), w, true, Y.set(s + c * .22 * i, .35, c - s * .22 * i)); if (o.hands) this.#limb(P('DEF-upper_arm.' + n), P('DEF-forearm.' + n), P('DEF-hand.' + n), at(o.hands[n]), w, false, Y.set(c * i - s * .5, -.5, -s * i - c * .5)) }
  }
  // the whole body turns about its centre of mass, not about its feet. { pitch, roll, twist } in radians
  #spin(o) { const L = this.lean, e = this.pE ??= new this.T.Euler(0, 0, 0, 'YXZ'), c = this.pX ??= new this.T.Vector3(), h = 1.0; e.set(o.pitch || 0, o.twist || 0, o.roll || 0); L.quaternion.setFromEuler(e); c.set(0, h, 0).applyQuaternion(L.quaternion); L.position.set(-c.x, h - c.y, -c.z); this.root.updateMatrixWorld(true); this.spun = true }
  #limb(up, lo, end, goal, w, leg, pole) {
    const [A, D, F, H, d1, d2, d3, pl] = this.v; up.getWorldPosition(A); lo.getWorldPosition(D); end.getWorldPosition(F); end.getWorldQuaternion(this.q[3]); const a = A.distanceTo(D), b = D.distanceTo(F);
    H.lerpVectors(F, goal, w); d1.subVectors(H, A); const L = clamp(d1.length(), abs(a - b) + .08, (a + b) * .998); d1.normalize(); pl.subVectors(D, A).addScaledVector(d1, -pl.dot(d1)); if (pole) { d2.copy(pole).addScaledVector(d1, -pole.dot(d1)).normalize(); pl.normalize().multiplyScalar(1 - w).addScaledVector(d2, w) } else if (leg) { d2.set(sin(this.yaw), 0, cos(this.yaw)); d2.addScaledVector(d1, -d2.dot(d1)).normalize(); pl.addScaledVector(d2, max(0, .1 - pl.dot(d2))) } pl.normalize(); const c = clamp((a * a + L * L - b * b) / (2 * a * L), -1, 1); H.copy(A).addScaledVector(d1, a * c).addScaledVector(pl, a * sqrt(1 - c * c));
    this.#aim(up, d2.subVectors(D, A), d3.subVectors(H, A)); lo.getWorldPosition(D); end.getWorldPosition(F); this.#aim(lo, d2.subVectors(F, D), d3.copy(A).addScaledVector(d1, L).sub(D)); if (!pole) { end.parent.getWorldQuaternion(this.q[4]).invert(); end.quaternion.copy(this.q[4].multiply(this.q[3])); end.updateMatrixWorld(true) }
  }
  // drive.plant = [{ n, x, y, z, w, flat, yaw, tip, pole }]: ankle in the world, flat = how much the sole follows yaw and tip (toes up = negative), pole = where the knee points
  #plantOne(f) {
    const { k } = this, foot = k['foot' + f.n], [q0, q1, q2] = this.q; this.#limb(k['thigh' + f.n], k['shin' + f.n], foot, this.v[8].set(f.x, f.y, f.z), f.w, true, f.pole ? (this.pY ??= new this.T.Vector3()).set(...f.pole) : undefined); if (!f.flat) return;
    q0.setFromAxisAngle(this.v[0].set(0, 1, 0), f.yaw ?? this.yaw); q1.setFromAxisAngle(this.v[0].set(1, 0, 0), f.tip || 0); q0.multiply(q1).multiply(this.stance[f.n].q); foot.getWorldQuaternion(q1).slerp(q0, f.flat); foot.parent.getWorldQuaternion(q2).invert(); foot.quaternion.copy(q2.multiply(q1)); foot.updateMatrixWorld(true);
  }
  #contact(o, n, f) { const N = 96, b = o.down[n]; return b[Math.floor((((f + o.mid) % 1 + 1) % 1) * N) % N] }
  #plantFeet(dt, f0, mv, kw, cycle) {
    const { k, s, root, v } = this, [A, D, F, H, d1, d2, d3, pl, fw] = v, grounded = this.state === 'floor' && !this.action && !(this.state === 'floor' && this.gt < .05);
    let lower = 0; const goals = [];
    for (const f of this.feet) {
      const foot = k['foot' + f.n]; foot.getWorldPosition(F); const o = kw > .5 ? this.gait.run : this.gait.walk, plant = grounded ? (mv < .3 ? this.speed < .25 : this.#contact(o, f.n, this.phase)) : false;
      if (plant && !f.down && mv > .3) this.onEvent?.('step', F.clone().setY(s.ground(F.x, F.z)), clamp(this.speed / s.runSpeed, 0, 1)); f.down = plant;
      const H_ = F.clone(); if (mv > 0 && this.state === 'floor' && !this.action) { k.hips.getWorldPosition(A); fw.set(sin(this.yaw), 0, cos(this.yaw)); H_.addScaledVector(fw, H_.clone().sub(A).dot(fw) * (this.ratio - 1)) }
      const gd = clamp(s.ground(F.x, F.z) - root.position.y, -.3, .4), g0 = f.g ?? gd; f.g = grounded ? g0 + (gd - g0) * (1 - exp(-dt * 16)) : gd * exp(-dt * 30); H_.y += f.g;             // eased: an ankle that swings past the rim of a box must not jump up to its top
      if (this.state !== 'flight' && this.dip.x < 0) H_.y -= max(-.3, this.dip.x);                                                                  // the body sinks, the foot stays down
      if (!plant) f.spent = false; if (plant && !f.locked && !f.spent) { f.locked = true; f.pos.copy(H_).add(f.offset) } else if (f.locked && (!plant || hypot(f.pos.x - H_.x, f.pos.z - H_.z) > .3)) { f.locked = false }
      if (f.locked) f.offset.set(f.pos.x - H_.x, 0, f.pos.z - H_.z); else f.offset.multiplyScalar(exp(-dt * 11)).setY(0);                              // after unlocking the difference melts, no pop
      H_.add(f.offset); const toe = k['toe' + f.n].getWorldPosition(D).y - F.y + H_.y, floor = root.position.y + f.g + clamp(s.ground(H_.x, H_.z) - s.ground(F.x, F.z), -.02, .02) + this.gait.walk.toe; if (toe < floor) H_.y += floor - toe;      // toes never enter the ground
      goals.push(H_); const thigh = k['thigh' + f.n].getWorldPosition(A), flat = hypot(thigh.x - H_.x, thigh.z - H_.z), L = (this.thighLen + this.shinLen) * .998, ext = thigh.y - H_.y - sqrt(max(.01, L * L - flat * flat)); if (ext > .07) { f.locked = false; f.spent = true } if (this.state !== 'flight') lower = max(lower, ext);
    }
    this.lowered = lerp(this.lowered || 0, min(.07, lower), 1 - exp(-dt * 25)); if (this.lowered > 1e-3) { this.lean.position.y -= this.lowered; root.updateMatrixWorld(true) }
    this.feet.forEach((f, i) => { const thigh = k['thigh' + f.n], shin = k['shin' + f.n], foot = k['foot' + f.n]; foot.getWorldPosition(F);
      foot.getWorldQuaternion(this.q[3]); thigh.getWorldPosition(A); shin.getWorldPosition(D); d1.subVectors(goals[i], A); const L = clamp(d1.length(), .1, (this.thighLen + this.shinLen) * .9985); d1.normalize();
      pl.subVectors(D, A).addScaledVector(d1, -pl.dot(d1)); fw.set(sin(this.yaw), 0, cos(this.yaw)); fw.addScaledVector(d1, -fw.dot(d1)).normalize(); pl.addScaledVector(fw, max(0, .07 - pl.dot(fw))).normalize();      // the knee always bends forward; no flip on a straight leg
      const c = clamp((this.thighLen ** 2 + L * L - this.shinLen ** 2) / (2 * this.thighLen * L), -1, 1); H.copy(A).addScaledVector(d1, this.thighLen * c).addScaledVector(pl, this.thighLen * sqrt(1 - c * c));
      this.#aim(thigh, d2.subVectors(D, A), d3.subVectors(H, A)); shin.getWorldPosition(D); foot.getWorldPosition(F); this.#aim(shin, d2.subVectors(F, D), d3.copy(A).addScaledVector(d1, L).sub(D));
      foot.parent.getWorldQuaternion(this.q[4]).invert(); foot.quaternion.copy(this.q[4].multiply(this.q[3])); foot.updateMatrixWorld(true) });
  }
  #aim(b, a, c) { const [q0, q1] = this.q; q0.setFromUnitVectors(a.normalize(), c.normalize()); b.getWorldQuaternion(q1).premultiply(q0); b.parent.getWorldQuaternion(q0).invert(); b.quaternion.copy(q0.multiply(q1)); b.updateMatrixWorld(true) }
}
