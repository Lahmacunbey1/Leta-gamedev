// Thumbs, keys and mouse become: x, y (stick, -1..1, y forward), look() in radians, take() = { jump, trick } once per press, held
const { min, hypot, abs } = Math;
export class Input {
  constructor($) {
    this.x = this.y = 0; this.held = false; this.touch = matchMedia('(pointer: coarse)').matches; this.q = { jump: 0, trick: null }; this.dx = this.dy = 0; const st = $('stick'), nub = st.firstElementChild, R = 50; let sid = null, sx = 0, sy = 0; const cams = new Map(), keys = new Set();
    this.t = false; this.W = innerWidth; this.H = innerHeight; const X = e => this.t ? e.clientY : e.clientX, Y = e => this.t ? this.H - e.clientX : e.clientY;                                     // the picture may be turned a quarter; thumbs turn with it
    const rest = this.rest = () => { st.style.left = '104px'; st.style.top = this.H - 104 + 'px'; nub.style.transform = ''; st.classList.remove('live') }; rest();
    const swing = (id, e) => { const o = cams.get(id); if (!o) return; const s = 5.2 / min(this.W, 620); this.dx += (X(e) - o[0]) * s; this.dy += (Y(e) - o[1]) * s * .72; o[0] = X(e); o[1] = Y(e) };
    const cv = document.querySelector('canvas'); 
    cv.addEventListener('pointerdown', e => { e.preventDefault(); try { cv.setPointerCapture(e.pointerId) } catch { } if (e.pointerType !== 'mouse' && X(e) < this.W * .44 && sid === null) { sid = e.pointerId; sx = X(e); sy = Y(e); st.style.left = sx + 'px'; st.style.top = sy + 'px'; st.classList.add('live') } else cams.set(e.pointerId, [X(e), Y(e)]) });
    cv.addEventListener('pointermove', e => { if (e.pointerId === sid) { let x = X(e) - sx, y = Y(e) - sy; const l = hypot(x, y); if (l > R * 1.35) { sx += x * (1 - R * 1.35 / l); sy += y * (1 - R * 1.35 / l); st.style.left = sx + 'px'; st.style.top = sy + 'px' } const n = min(1, l / R) / (l || 1), dz = l < 6 ? 0 : 1; this.x = x * n * dz; this.y = -y * n * dz; nub.style.transform = `translate(${x * n * R}px,${y * n * R}px)` } else swing(e.pointerId, e) });
    const up = e => { if (e.pointerId === sid) { sid = null; this.x = this.y = 0; rest() } cams.delete(e.pointerId) }; for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) cv.addEventListener(n, up);
    const btn = (b, down, up) => { let o = null; b.addEventListener('pointerdown', e => { e.preventDefault(); try { b.setPointerCapture(e.pointerId) } catch { } o = [X(e), Y(e)]; b.classList.add('down'); down(e) }); b.addEventListener('pointermove', e => { if (o) b.moved?.(e, o) }); for (const n of ['pointerup', 'pointercancel']) b.addEventListener(n, e => { if (!o) return; b.classList.remove('down'); up(e, o); o = null }) };
    // the jump thumb can steer the camera while it holds
    btn($('jump'), e => { this.q.jump = 1; this.held = true; cams.set('j', [X(e), Y(e)]) }, () => { this.held = false; cams.delete('j') }); $('jump').moved = e => swing('j', e);
    let fired = false; const dir = (x, y) => abs(x) > abs(y) ? x > 0 ? 'right' : 'left' : y > 0 ? 'down' : 'up'; btn($('flip'), () => { fired = false; this.held = true }, () => { this.held = false; if (!fired) this.q.trick = 'tap' }); $('flip').moved = (e, o) => { const x = X(e) - o[0], y = Y(e) - o[1]; if (!fired && hypot(x, y) > 16) { fired = true; this.q.trick = dir(x, y) } };
    const K = () => { const h = (...k) => k.some(x => keys.has(x)) ? 1 : 0; let x = h('KeyD', 'ArrowRight') - h('KeyA', 'ArrowLeft'), y = h('KeyW', 'ArrowUp') - h('KeyS', 'ArrowDown'); const l = hypot(x, y) || 1, w = h('ShiftLeft', 'ShiftRight') ? .4 : 1; this.x = x / l * w; this.y = y / l * w };
    addEventListener('keydown', e => { if (/^(Arrow|Space)/.test(e.code)) e.preventDefault(); if (e.repeat) return; keys.add(e.code); if (e.code === 'Space') { this.q.jump = 1; this.held = true } if (e.code === 'KeyE' || e.code === 'KeyF') this.q.trick = 'tap'; if (e.code === 'KeyQ') this.q.trick = 'down'; K() }); addEventListener('keyup', e => { keys.delete(e.code); if (e.code === 'Space') this.held = false; K() });
    const clear = () => { keys.clear(); cams.clear(); sid = null; this.x = this.y = 0; this.held = false; rest() }; addEventListener('blur', clear); document.addEventListener('visibilitychange', clear); for (const n of ['contextmenu', 'gesturestart', 'dblclick']) addEventListener(n, e => e.preventDefault(), { passive: false }); document.addEventListener('touchmove', e => e.preventDefault(), { passive: false });
  }
  frame(turned, W, H) { this.t = turned; this.W = W; this.H = H; this.rest() }
  look() { const r = { x: this.dx, y: this.dy }; this.dx = this.dy = 0; return r }
  take() { const r = this.q; this.q = { jump: 0, trick: null }; return r }
}
