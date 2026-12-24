"""python3 diver.py OUT [first last step] [width]   The tide diver runs the last stretch of the causeway. Two strides, loops exactly."""
import sys, os; from props import *
HERE = os.path.dirname(os.path.abspath(__file__)); GLB = os.path.join(HERE, '../../letadev/assets/human.glb')
FPS, N, CLIP = 25, 32, .6667; SPEED = 4.84; STRIDE = SPEED * CLIP; PER = STRIDE * 2       # ground speed measured with clip_inspect.py
WL = .045                                                                               # water over the stones

def build():
    A = {}; bpy.ops.import_scene.gltf(filepath=GLB); s = bpy.context.scene; arm = next(o for o in s.objects if o.type == 'ARMATURE'); body = [o for o in s.objects if o.type == 'MESH' and o.parent == arm or o.type == 'MESH' and o.vertex_groups][0]
    for o in list(s.objects):
        if o.type == 'MESH' and o is not body: o.hide_render = True
    s.render.fps = 60; act = next(a for a in bpy.data.actions if a.name.startswith('Sprint_Loop')); ad = arm.animation_data or arm.animation_data_create()
    for t in ad.nla_tracks: t.mute = True
    ad.action = act; A['ik'] = []
    for n in 'LR':                                                                      # the planted foot is held in the world; the clip alone lets it slide
        t = grp(); k = arm.pose.bones['DEF-shin.' + n].constraints.new('IK'); k.target = t; k.chain_count = 2; k.influence = 0; A['ik'].append((t, k))
    if hasattr(ad, 'action_slot') and act.slots: ad.action_slot = act.slots[0]
    A['arm'], A['r'] = arm, tuple(act.frame_range); me = body.data; n0 = len(me.materials); joint = next(i for i, m in enumerate(me.materials) if 'Joint' in m.name)
    for c in ('#2E6468', '#B8502F', '#23282B', '#33383B'): me.materials.append(mat(c, .62, .0, .1, 5, 0, False))
    G = {g.index: g.name for g in body.vertex_groups}                                    # repaint by body part: canvas suit, rust pads, black rubber
    for p in me.polygons:
        w = {}
        for v in p.vertices:
            for g in me.vertices[v].groups: w[G[g.group]] = w.get(G[g.group], 0) + g.weight
        b = max(w, key=w.get); p.material_index = n0 + (2 if p.material_index == joint else 3 if 'foot' in b or 'toe' in b else 1 if any(k in b for k in ('forearm', 'hand', 'f_', 'thumb', 'shin')) else 0)
    def on(bone): e = grp(); A.setdefault('ride', []).append((e, bone)); return e
    B = arm.data.bones; hd = B['DEF-head']; h0 = arm.matrix_world @ hd.head_local; h1 = arm.matrix_world @ hd.tail_local; c = (h0 + h1) / 2 + Vector((0, -.02, .03)); fw = Vector((0, -1, 0)); A['c'] = c; brass = mat('#B98A3E', .32, .85, .1, 6)
    e = on('DEF-head'); lathe([(.05, .225), (.13, .2), (.2, .12), (.225, .0), (.21, -.1), (.17, -.17), (.2, -.2), (.2, -.24)][::-1], brass, e, tuple(c), seg=24, smooth=True)
    for a, r in ((0, .105), (72, .07), (-72, .07)):
        d = Euler((0, 0, math.radians(a))).to_matrix() @ fw; q = grp(e, tuple(c + d * .2 + Vector((0, 0, .01)))); q.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); lathe([(r + .025, -.03), (r + .025, .025), (r, .04), (r - .005, .02)], brass, q, seg=18, smooth=True, bevel=.004)
        lathe([(r, .0), (r * .7, .03), (.01, .04)], mat('#FFD79A', glow=2.6 if a == 0 else 1.2), q, seg=18); [beam(Vector((math.cos(k), math.sin(k), 0)) * r + Vector((0, 0, .05)), Vector((-math.cos(k), -math.sin(k), 0)) * r + Vector((0, 0, .05)), .014, IRON, q) for k in (.785, 2.356)]
    ch = 'DEF-spine.003'; e = on(ch); m = (arm.matrix_world @ B[ch].head_local + arm.matrix_world @ B[ch].tail_local) / 2; A['m'] = m
    lathe([(.24, -.02), (.2, .06), (.17, .1)], brass, e, (c.x, c.y + .03, c.z - .33), seg=20, smooth=True); pk = A['pack'] = grp(e, tuple(m + Vector((0, .2, -.02))))                      # tanks ride on a spring
    for s_ in (-1, 1): lathe([(.03, -.27), (.085, -.23), (.09, 0), (.085, .22), (.04, .27), (.03, .32)], '#2F7F86', pk, (s_ * .1, .04, 0), seg=14, smooth=True); [lathe([(.094, z), (.094, z + .035)], IRON, pk, (s_ * .1, .04, 0), seg=14) for z in (-.15, .1)]
    box((.3, .05, .4), (0, -.045, 0), WET, pk); beam((.1, .04, .3), (-.1, .04, .3), .03, brass, pk, True)
    P = [Vector((0, .04, .3)), Vector((0, .15, .5)), Vector((0, .06, .6))]; [beam(a, b, .035, WET, pk, True) for a, b in zip(P, P[1:])]
    beam((-.17, .06, -.2), (-.17, .1, .95), .028, IRON, pk, True); beam((-.17, .1, .95), (-.17, .3, 1.0), .022, IRON, pk, True); ln = A['lamp'] = grp(pk, (-.17, .29, .985)); lathe([(.02, -.02), (.07, -.07), (.07, -.09)], IRON, ln, seg=10); lathe([(.05, -.09), (.06, -.16), (.05, -.23)], mat(LAMP, glow=14), ln, seg=10); lathe([(.07, -.23), (.07, -.26)], IRON, ln, seg=10)
    l = bpy.data.lights.new('l', 'POINT'); l.energy = 14; l.color = lin(LAMP)[:3]; l.shadow_soft_size = .06; link(bpy.data.objects.new('l', l), ln).location = (0, .1, -.16)
    # the world repeats every two strides, so the loop has no seam
    A['w'] = w = grp(); random.seed(8); X = 1.75; stones = []
    for iy in range(int(PER / .62)):
        x = -X
        while x < X - .1: wd = min(random.uniform(.5, .95), X - x); stones.append((x + wd / 2, (iy + .5) * PER / int(PER / .62), wd, random.uniform(.0, .07), random.choice((STONE, '#8E938D', '#757B78')))); x += wd
    side = [(random.choice((-1, 1, 1)) * random.uniform(2.4, 7), random.uniform(0, PER), random.uniform(.15, .55), i) for i in range(16)]
    for k in range(-5, 3):
        y0 = k * PER
        for x, y, wd, z, c_ in stones: box((wd - .03, .59, .3), (x, y + y0, -.15 + z), mat(c_, .45, 0, .16, 1.5), w, bevel=.035)
        for x, y, r, i in side: (x > 0 or r < .3) and rock(r, (x, y + y0, -.12), STONE if i % 3 else SALT, w, i, .7)
        for s_, y in ((1, 1.2), (1, 1.2 + STRIDE)): beam((s_ * 2.0, y + y0, -.5), (s_ * 2.0, y + y0, 1.55), .13, WOOD, w); beam((s_ * 2.0, y + y0, -.5), (s_ * 2.0, y + y0, .5), .145, WET, w); box((.18, .18, .26), (s_ * 2.0, y + y0, 1.45), RUST if y < 2 else SALT, w); beam((s_ * 2.0, y + y0, 1.62), (s_ * 2.0, y + y0, 1.7), .05, IRON, w)
    m = bpy.data.materials.new('wt'); m.use_nodes = True; T = m.node_tree; p = T.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = lin('#1E6A74'); p.inputs['Roughness'].default_value = .07; p.inputs['Alpha'].default_value = .5; z = T.nodes.new('ShaderNodeTexNoise'); z.noise_dimensions = '4D'; z.inputs['Scale'].default_value = 2.6; z.inputs['Detail'].default_value = 3; b = T.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .22
    q = T.nodes.new('ShaderNodeTexCoord'); mp = T.nodes.new('ShaderNodeMapping'); T.links.new(q.outputs['Object'], mp.inputs[0]); T.links.new(mp.outputs[0], z.inputs['Vector']); T.links.new(z.outputs[0], b.inputs['Height']); T.links.new(b.outputs[0], p.inputs['Normal']); A['wm'] = (mp.inputs['Location'], z.inputs['W']); A['wmat'] = (z,)
    box((160, 160, .001), (0, 30, WL), m, bevel=0); box((160, 160, .1), (0, 30, -.75), mat('#155560', .9, 0, 0, 1, 0, False), bevel=0)
    isl = grp(None, (-17, 47, 0)); rock(9, (0, 0, -1.5), STONE, isl, 3, .55); rock(6, (9, 3, -1.2), STONE, isl, 6, .5); g = grp(isl, (-.5, 0, 3.2), scale=1.15); lighthouse(g)
    light('#D79A7C', .75, '#FFC08A', 5.0, (62, 0, -62), 3); gradient('#F0B283', '#4F7FA3', .85); A['drops'] = []
    for i in range(110):
        m = mat('#DDEFEE', .1, 0, 0, 1, .12, False); o = rock(1, (0, 0, -9), m, None, i, 1, 1); A['drops'].append((o, i % 4, random.uniform(0, math.tau), random.uniform(.5, 1.0), random.uniform(1.0, 2.7), random.uniform(.008, .026)))
    A['rings'] = [mesh([((1 + .07 * (i // 32)) * math.cos(i % 32 / 32 * math.tau), (1 + .07 * (i // 32)) * math.sin(i % 32 / 32 * math.tau), 0) for i in range(64)], [(i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i) for i in range(32)], mat('#DDEFEE', .3, 0, 0, 1, 0, False)) for _ in range(4)]; return A

def frame(A, f, lock=True):
    t = (f % (N // 2)) / (N // 2); a, b = A['r']; q = a + (b - a) * t; bpy.context.scene.frame_set(int(q), subframe=q % 1)
    for i, (e, k) in enumerate(A['ik']):
        k.influence = 0
        if lock and 'plan' in A: p, w = A['plan'][i][f % (N // 2)]; e.location = p; k.influence = w
    bpy.context.view_layer.update()

def plan_feet(A):
    """find each contact in the clip, then let the ankle travel exactly with the ground during it and blend out over two frames"""
    n = N // 2; W = PER / N; P = []
    for f in range(n): frame(A, f, False); e = A['arm'].evaluated_get(bpy.context.evaluated_depsgraph_get()); P.append([((e.matrix_world @ e.pose.bones['DEF-toe.' + s].head).copy(), (e.matrix_world @ e.pose.bones['DEF-shin.' + s].tail).copy()) for s in 'LR'])
    A['plan'], A['down'] = [], []
    for i in (0, 1):
        lo = min(p[i][0].z for p in P); D = [f for f in range(n) if P[f][i][0].z < lo + .03]; s = next(f for f in D if (f - 1) % n not in D); m = len(D); mid = (m - 1) / 2; ay = sum(P[(s + j) % n][i][1].y for j in range(m)) / m; row = [(P[f][i][1], 0) for f in range(n)]
        for j in range(-2, m + 2): f = (s + j) % n; q = P[f][i][1].copy(); w = 1 if 0 <= j < m else (.67 if j in (-1, m) else .33); q.y = ay + (j - mid) * W; row[f] = (q, w)
        A['plan'].append(row); A['down'].append([(s + j) % n for j in range(m)])

def simulate(A):
    """pack and lamp swing: springs driven by the measured chest path, run until they repeat"""
    plan_feet(A); Z, F = [], []
    for f in range(N // 2):
        frame(A, f); e = A['arm'].evaluated_get(bpy.context.evaluated_depsgraph_get()); Z.append((e.matrix_world @ e.pose.bones['DEF-spine.003'].head).copy()); F.append([(e.matrix_world @ e.pose.bones['DEF-toe.' + s].head).copy() for s in 'LR'])
    n = len(Z); az = [(Z[(i + 1) % n].z - 2 * Z[i].z + Z[i - 1].z) * FPS ** 2 for i in range(n)]; p, l, S = Spring(0, 3.3, .3), Spring(0, 1.9, .22), []
    for k in range(n * 40): i = k % n; a = p.to(0, 1 / FPS, -az[i] * .8); b = l.to(0, 1 / FPS, az[i] * 5 * (1 if (k // n) % 2 else .75)); S.append((a, b))
    hit = []
    for s in (0, 1): h = [q[s].z for q in F]; i = A['down'][s][0]; hit.append((i, F[i][s]))
    print('contacts', [(i, tuple(round(c, 2) for c in v)) for i, v in hit], 'chest', round(min(z.z for z in Z), 2), round(max(z.z for z in Z), 2)); A['S'], A['hit'] = S[-N:], [(hit[k % 2][0] + (k // 2) * n, hit[k % 2][1]) for k in range(4)]

def pose(A, f):
    frame(A, f); e = A['arm'].evaluated_get(bpy.context.evaluated_depsgraph_get()); W = A['arm'].matrix_world
    for g, b in A['ride']: g.matrix_world = W @ e.pose.bones[b].matrix @ A['arm'].data.bones[b].matrix_local.inverted() @ W.inverted()
    a, b = A['S'][f % N]; pk = A['pack']; pk.location = A['m'] + Vector((0, .2, -.02 + max(-.06, min(.06, a)))); pk.rotation_euler.x = a * 1.5; A['lamp'].rotation_euler = (max(-.7, min(.7, b)), 0, 0)
    y = f / N * PER; A['w'].location.y = y; A['wm'][0].default_value = (0, -y, 0); u = f / N
    for o, i, an, v, up, r in A['drops']:
        f0, h = A['hit'][i]; t = ((f - f0) % N) / FPS; z = WL + up * t - 4.9 * t * t
        if t > .8 or z < WL - .02: o.location = (0, 0, -9); continue
        o.location = (h.x + math.cos(an) * v * t * .8, h.y + SPEED * t * .45 + math.sin(an) * v * t * .9, z); o.scale = (r, r, r * (1 + 2 * abs(up - 9.8 * t) / 3))
    for k, o in enumerate(A['rings']):
        f0, h = A['hit'][k]; t = ((f - f0) % N) / FPS; R = .1 + .75 * t; o.location = (h.x, h.y + SPEED * t, WL + .002 if t < .75 else -9); o.scale = (R, R, max(.05, 1 - t / .75) * 2)

if __name__ == '__main__':
    a = sys.argv; f0, f1, st = (int(v) for v in a[2:5]) if len(a) > 4 else (0, N, 1); W = int(a[5]) if len(a) > 5 else 800; reset(W, int(W * .6), 16); A = build(); simulate(A); camera((-.2, .2, 1.08), (-2.9, -5.7, 1.75), lens=46)
    for f in range(f0, f1, st): pose(A, f); shot(f'{a[1]}/{f:03d}.png')
