"""python3 seagate.py OUT first|finished [first last step] [width]   One request, two answers: "a gate for the harbour"."""
import sys; from props import *
FPS, N = 20, 120

def first(f):
    """what a first working version looks like: opens on the frame of the press, at one speed, all together"""
    t = max(0, min(1, (f - 10) / 20)) - max(0, min(1, (f - 80) / 20)); return t

def scene(kind):
    A = {}; light('#A9CBD2', .6, rot=(48, 0, -38), power=4.0)
    if kind == 'first':
        g = '#8E8E8E'; box((60, 60, .2), (0, 0, -.1), mat('#A6A6A6', .9, 0, 0, 1, 0, False), bevel=0); m = mat(g, .8, 0, 0, 1, 0, False); d = mat('#6F7A86', .8, 0, 0, 1, 0, False)
        [box((4, 1.4, 5), (s * 4.3, 0, 2.5), m, bevel=0) for s in (-1, 1)]; box((4.6, 1.4, .9), (0, 0, 4.55), m, bevel=0); A['L'] = [box((2.3, .4, 4.2), (s * 1.15, 0, 2.1), d, bevel=0) for s in (-1, 1)]; box((60, .1, 30), (0, 20, 0), mat('#B9C4C9', 1, 0, 0, 1, 0, False), bevel=0); return A
    box((60, 24, .2), (0, -11.6, -.1), mat('#D8CBB0', .95, 0, .07, .5), bevel=0); p = grp(); A['g'] = gate(p); random.seed(2)
    for s in (-1, 1):
        for y in (-.45, .5): box((6.6, .3, 4.9), (s * 5.75, y, 2.45), '#6B716F', p)
        for i in range(6):
            for k in range(4): box((1.35, 1.35, .8), (s * (4.4 + k * 1.38 + .5 * (i % 2)), .05, .4 + i * .82), STONE if (i * 3 + k) % 5 else '#8E938D', p, (0, 0, random.uniform(-1, 1)), .05)
        box((8, 1.6, .3), (s * 7.6, 0, 5.05), LIME, p, bevel=.05); box((.05, .06, 2.4), (s * 4.7, -.68, 1.3), WET, p)
        for x in (4.6, 5.9): lathe([(.13, 0), (.13, .05), (.2, .1), (.2, .2)], IRON, p, (s * x, -.7, .55), (90, 0, 0), 10)
    for i in range(7): rock(random.uniform(.12, .34), (random.choice((-1, 1)) * random.uniform(3.3, 6), random.uniform(-1.6, -1.1), 0), STONE if i % 3 else SALT, None, i)
    q = grp(None, (4.6, -2.1, 0), (0, 0, -20)); crate(q); crate(grp(None, (5.2, -1.4, 0), (0, 0, 15)))
    sea = mat('#2F8791', .18, 0, .1, .3, 0, False); box((300, 80, .1), (0, 41, -.16), sea, bevel=0); box((500, .1, 160), (0, 85, 10), mat('#F5C48C', glow=1.1), bevel=0)      # what the gate was hiding
    k = grp(None, (8.6, 34, -.2)); rock(5.5, (0, 0, -1.2), STONE, k, 3, .6); g = grp(k, (0, 0, 1.2), scale=.95); lighthouse(g); b = grp(None, (2.0, 12, -.35), (0, 0, 25)); boat(b); A['boat'] = b
    l = bpy.data.lights.new('in', 'AREA'); l.energy = 900; l.size = 5; l.color = lin('#FFC98F')[:3]; o = link(bpy.data.objects.new('in', l)); o.location = (0, 7, 5.5); o.rotation_euler = (math.radians(-62), 0, 0); A['puff'] = []
    for i in range(42):
        m = bpy.data.materials.new('p'); m.use_nodes = True; T = m.node_tree; pr = T.nodes['Principled BSDF']; pr.inputs['Base Color'].default_value = (1, 1, 1, 1); pr.inputs['Roughness'].default_value = 1; w = T.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .35; mm = T.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'
        T.links.new(w.outputs['Facing'], mm.inputs[0]); mm.inputs[1].default_value = -1; mm.inputs[2].default_value = 1; mu = T.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; T.links.new(mm.outputs[0], mu.inputs[0]); T.links.new(mu.outputs[0], pr.inputs['Alpha'])
        o = rock(1, (0, 0, -9), m, None, i, .9, 3); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.visible_shadow = False
        side = 1 if i % 2 else -1; A['puff'].append((o, mu.inputs[1], 38 + (i % 6) * .7, random.uniform(.1, 3.9), side, random.uniform(.5, 1.5), random.uniform(.6, 1.3)))
    return A

def simulate():
    T = [Spring(0, 3.2, .75) for _ in range(4)]; L = Spring(0, .62, .92); crack = Spring(0, 3, .4); lev = Spring(0, 3, .5); sh = Spring(0, 7, .16); out = []; was = 0
    for f in range(N):
        t = [T[i].to(1 if 14 + i * 5 <= f < 104 + i * 2 else 0, 1 / FPS) for i in range(4)]                    # locks, one after another
        c = crack.to(1 if 38 <= f < 96 else 0, 1 / FPS); x = L.to(1.0 if 50 <= f < 80 else 0, 1 / FPS) if f < 80 else max(0, 1 - ((f - 80) / 15) ** 2)      # pressure lets go, a pause, then the weight moves; shutting it falls home
        kick = 90 if f in (14, 19, 24, 29) else 160 if f == 38 else 420 if f == 95 else 0; s = sh.to(0, 1 / FPS, kick); out.append(dict(f=f, t=t, c=c, x=x, l=lev.to(1 if 8 <= f < 82 else 0, 1 / FPS), s=s))
    return out

def pose(A, kind, q, cam):
    f = q['f']
    if kind == 'first':
        for o, s in zip(A['L'], (-1, 1)): o.location.x = s * (1.15 + 2.1 * first(f))
        return
    g = A['g']; cam[0].location = cam[1] + Vector((0, 0, q['s'] * .012))
    for l, s in zip(g['leaves'], (-1, 1)): l.location.x = s * (.05 * q['c'] + 2.02 * q['x']); l.location.z = .006 * q['s']
    order = [1, 3, 0, 2]                                                                                       # tongues come as (left low, left high, right low, right high)
    for i, t in enumerate(g['tongues']): s = -1 if i < 2 else 1; t.location.x = s * (2.05 + .62 * q['t'][order[i]])
    g['lever'].rotation_euler.x = math.radians(105 * q['l']); A['boat'].rotation_euler.x = .05 * math.sin(f / N * math.tau * 2); A['boat'].location.z = -.35 + .05 * math.sin(f / N * math.tau * 2 + 1)
    for o, al, f0, z, s, v, r in A['puff']:
        t = (f - f0) / FPS
        if t < 0 or t > 1.25: o.location = (0, 0, -9); continue
        k = 1 - math.exp(-3.2 * t); o.location = (s * (.08 + .75 * v * k), -.45 - 1.15 * v * k, z + .55 * t * t + .1); R = (.1 + .42 * k) * r; o.scale = (R, R, R); al.default_value = .42 * ease(t / .06) * (1 - ease(t / 1.25))

if __name__ == '__main__':
    a = sys.argv; f0, f1, st = (int(v) for v in a[3:6]) if len(a) > 5 else (0, N, 1); W = int(a[6]) if len(a) > 6 else 480; reset(W, W, 14 if a[2] != 'first' else 12); A = scene(a[2]); Q = simulate(); c = camera((.05, 0, 2.55), (-2.6, -12.2, 3.1), lens=48); cam = (c, c.location.copy())
    for f in range(f0, f1, st): pose(A, a[2], Q[f], cam); shot(f'{a[1]}/{f:03d}.png')
