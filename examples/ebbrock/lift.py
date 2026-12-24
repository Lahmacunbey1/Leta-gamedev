"""python3 lift.py OUT [first last step] [width]   The crane lifts a crate. Rope, jib and wagons are springs; the crate decides how they move. Loops."""
import sys; from props import *
FPS, N = 20, 130; R = 3.45; A0, A1 = -26, -154; ZB = .62                       # wagon bed height

def wagon(p):
    w = []; b = grp(p); box((1.7, 1.2, .12), (0, 0, .54), WOOD, b); [box((1.8, .1, .16), (0, s * .5, .44), IRON, b) for s in (-1, 1)]; [box((.09, 1.2, .16), (s * .82, 0, .64), RUST, b) for s in (-1, 1)]
    for x in (-.55, .55):
        for s in (-1, 1): q = grp(p, (x, s * .52, .26)); lathe([(.26, -.05), (.26, .05)], IRON, q, rot=(90, 0, 0), seg=16, bevel=.02); [beam((0, -s * -.06, 0), (.2 * math.cos(a), s * .06, .2 * math.sin(a)), .05, LIME, q) for a in (0, 2.1, 4.2)]; w.append(q)
    return b, w

def track(k, f0, f1): return ease((k - f0) / (f1 - f0))

def simulate():
    """every frame's numbers first, then the pictures; so a render can start anywhere"""
    out = []; turn, jib, lean = Spring(A0, 1.15, .95), Spring(0, 1.5, .28), Spring(0, 1.1, .4); sx, sy = Spring(0, .62, .16), Spring(0, .62, .16); ba, bb = Spring(0, 2.4, .3), Spring(0, 2.4, .3); L = Spring(2.2, 1.7, 1); pv = None; vv = Vector((0, 0))
    for k in range(-N, N):
        f = k % N; tg = A0 + (A1 - A0) * (track(f, 48, 69) - track(f, 98, 126)); held = 36 <= f < 90; load = ease((f - 33) / 6) * (f < 88)
        ln = 1.5 if f < 24 else 2.36 if f < 38 else 1.45 if f < 79 else 2.36 if f < 92 else 1.5                                    # rope: down, wait, up
        a = turn.to(tg, 1 / FPS); l = L.to(ln, 1 / FPS); j = jib.to(-3.2 * load, 1 / FPS); lean.to(1.5 * load, 1 / FPS); r = math.radians(a); piv = Vector((R * math.cos(r), R * math.sin(r))); v = (piv - pv) * FPS if pv is not None else Vector((0, 0)); ac = (v - vv) * FPS; pv, vv = piv, v
        on = held and 41 <= f < 88; g = .3; ax = sx.to(0, 1 / FPS, -ac.x * g); ay = sy.to(0, 1 / FPS, -ac.y * g)
        if f < 41 or f >= 88:
            if 28 <= f < 41 or 86 <= f < 94: sx.v *= .5; sy.v *= .5; sx.x *= .6; sy.x *= .6; ax, ay = sx.x, sy.x
        if 75 <= f < 88: sx.v *= .6; sy.v *= .6; sx.x *= .8; sy.x *= .8; ax, ay = sx.x, sy.x                 # the ground crew steadies it
        ca = ba.to(-.055 if f < 40 else 0, 1 / FPS); cb = bb.to(-.055 if f >= 88 else 0, 1 / FPS, -14 if f == 88 else 0)
        if k >= 0: out.append(dict(f=f, a=a, l=l, j=j, lean=lean.x, ax=ax, ay=ay, on=on, ca=ca, cb=cb, load=load))
    return out

def build():
    A = {}; light('#A9CBD2', .6, rot=(50, 0, -40), power=4.2); sand = mat('#E6D9BC', .95, 0, .06, .5); box((60, 32, .2), (0, -5, -.1), sand, bevel=0); box((160, 80, .1), (0, 51, -.14), mat('#2F8791', .25, 0, .08, .15, 0, False), bevel=0); box((160, .5, .04), (0, 11.2, -.03), SALT, bevel=0); c = grp(); A['crane'] = c; A['m'] = crane(c)
    ya = R * math.sin(math.radians(A0))
    for y in (ya - .52, ya + .52): box((40, .09, .07), (0, y, .02), IRON, bevel=.01)
    random.seed(3); [box((.24, 1.75, .06), (-14 + i * .75, ya, .0), WET, None, (0, 0, random.uniform(-3, 3)), .01) for i in range(38)]
    for i, (x, y, r, h) in enumerate(((-3.9, 3.4, 1.5, 1.5), (-2.2, 4.3, 1.2, 1.1), (3.9, 4.4, 1.8, 1.8), (6.1, 3.2, 1.1, .95))): heap(r, h, (x, y, 0), SALT, None, i)
    for i in range(16): x, y = random.uniform(-7, 7), random.uniform(-5, 5); (abs(y - ya) > 1.2 and math.hypot(x, y) > 2) and rock(random.uniform(.06, .2), (x, y, 0), STONE if i % 2 else SALT, None, i)
    h = grp(None, (.6, 6.4, 0), (0, 0, 10)); hut(h)
    for n in 'AB': g = grp(None, (0, ya, 0)); A[n] = (g, *wagon(g))
    A['load'] = crate(None); A['hook'] = h = grp(); lathe([(.09, .1), (.13, .2), (.09, .34)], IRON, h, seg=10); T = [(0, 0, .1), (0, 0, -.02), (.09, 0, -.1), (.02, 0, -.2), (-.08, 0, -.14)]; [beam(p, q, .05, IRON, h, True) for p, q in zip(T, T[1:])]
    A['rope'] = cyl(.022, 1, (0, 0, 0), IRON, None, seg=8); A['sl'] = [cyl(.017, 1, (0, 0, 0), IRON, None, seg=6) for _ in range(4)]; random.seed(9)
    A['salt'] = [(rock(random.uniform(.025, .055), (0, 0, -5), SALT, None, i, 1, 1), 41 if i < 22 else 88, random.uniform(0, math.tau), random.uniform(.3, 1.3), random.uniform(.2, 1.7), random.uniform(0, 5)) for i in range(48)]; return A

def rod(o, a, b): d = b - a; o.location = (a + b) / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.scale = (1, 1, d.length)

def pose(A, q):
    f, m, ya = q['f'], A['m'], R * math.sin(math.radians(A0)); r = math.radians(q['a']); m['turn'].rotation_euler.z = r; m['jib'].rotation_euler.y = -math.radians(q['j']) ; m['drum'].rotation_euler.y = q['l'] * 5; m['turn'].rotation_euler.y = math.radians(q['lean']) * .6
    bpy.context.view_layer.update(); tip = m['jib'].matrix_world @ Vector((3.45, 0, 0)); xa = R * math.cos(math.radians(A0))
    X = xa + 6.2 * (1 - ease(min(1, (f + 4) / 24)) if f < 40 else ease((f - 50) / 34) ** 1.3); Y = -xa - 6.2 * (1 - ease((f - 40) / 26) if f < 90 else ease((f - 96) / 34) ** 1.3)
    for n, x, dz in (('A', X, q['ca']), ('B', Y, q['cb'])):
        g, b, w = A[n]; g.location.x = x; b.location.z = dz
        for o in w: o.rotation_euler.y = x / .26
    hk = Vector((tip.x + q['ax'], tip.y + q['ay'], tip.z - q['l'] + .25)); tilt = (-q['ay'] * .32, q['ax'] * .32, 0); c = A['load']
    if q['on']: c.location = hk - Vector((0, 0, 1.0)); c.rotation_euler = (tilt[0], tilt[1], math.radians((q['a'] - A0) * .8 - 0)); c.location.z = max(c.location.z, ZB - .055 if f < 44 or f > 84 else 0)
    elif f < 41: c.location = (X, ya, ZB + q['ca']); c.rotation_euler = (0, 0, 0)
    else: c.location = (Y, ya, ZB + q['cb']); c.rotation_euler = (0, 0, math.radians((A1 - A0) * .8))
    h = A['hook']; h.location = hk; h.rotation_euler = tilt; rod(A['rope'], tip, hk + Vector((0, 0, .32))); bpy.context.view_layer.update(); M = c.matrix_world; top = M @ Vector((0, 0, 1.0)); taut = 31 <= f < 91
    for i, o in enumerate(A['sl']): s = Vector(((-1, 1)[i % 2] * .4, (-1, 1)[i // 2] * .44, .7)); e = hk - Vector((0, 0, .12)) if taut else M @ Vector((s.x * .55, s.y * .55, .93)); rod(o, M @ s, e)
    for o, f0, a, v, up, sp in A['salt']:
        t = (f - f0) / FPS; src = Vector((xa if f0 == 41 else Y, ya, ZB + (.05 if f0 == 41 else .75))); z = src.z + up * t * (.5 if f0 == 41 else 1.3) - 4.9 * t * t
        if t < 0 or t > 1.1: o.location = (0, 0, -9); continue
        s = .35 + v * .5 * t; o.location = (src.x + math.cos(a) * s, src.y + math.sin(a) * s, max(.02, z)); k = 1 - ease((t - .75) / .3); o.scale = (k, k, k); o.rotation_euler = (sp * t * 4, sp * t * 3, 0)

if __name__ == '__main__':
    a = sys.argv; f0, f1, st = (int(v) for v in a[2:5]) if len(a) > 4 else (0, N, 1); W = int(a[5]) if len(a) > 5 else 800; reset(W, int(W * .6), 14); A = build(); Q = simulate(); camera((0, .1, 2.0), (-4.2, -15.5, 6.4), lens=54)
    for f in range(f0, f1, st): pose(A, Q[f]); shot(f'{a[1]}/{f:03d}.png')
