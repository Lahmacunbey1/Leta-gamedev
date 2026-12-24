"""Turns the bundled mannequin into a dressed runner and bakes every part as a point cache (PC2), so motion blur works.
Needs bpy and numpy. import figure; figure.build('motion.json', 'cache', materials)
motion.json: {bones: [names], frames: [all bone world matrices, column by column, y up]} at 60 fps; materials: dict with suit top shorts sock shoe sole beanie mask dark pack pack2"""
import sys, os, json, struct, math, numpy as np, bpy
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from clip_inspect import read, array
GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/human_parkour.glb')
conv = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
def body():
    g, B = read(GLB); sk = g['skins'][0]; V, F, J, W = [], [], [], []; o = 0
    for n in g['nodes']:
        if 'mesh' not in n or 'skin' not in n: continue
        for p in g['meshes'][n['mesh']]['primitives']:
            a = p['attributes']; v = array(g, B, a['POSITION']); w = array(g, B, a['WEIGHTS_0']); w = w / w.sum(1, keepdims=True); V.append(v); J.append(array(g, B, a['JOINTS_0']).astype(int)); W.append(w); F.append(array(g, B, p['indices']).astype(int).reshape(-1, 3) + o); o += len(v)
    V, F, J, W = map(np.concatenate, (V, F, J, W)); ibm = array(g, B, sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); names = [g['nodes'][i]['name'].replace('.', '') for i in sk['joints']]; D = np.zeros((len(V), len(names))); np.add.at(D, (np.arange(len(V))[:, None], J), W); bind = np.linalg.inv(ibm)
    P = np.einsum('vj,jab,vb->va', D, bind @ ibm, np.c_[V, np.ones(len(V))])[:, :3]; return P, F, D, ibm, names
def mesh(name, V, F, mats, mi=None, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata(V.tolist(), [], [list(map(int, f)) for f in F]); m.update(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o)
    for x in mats: m.materials.append(x)
    if mi is not None: m.polygons.foreach_set('material_index', np.asarray(mi, 'i4'))
    m.polygons.foreach_set('use_smooth', [smooth] * len(m.polygons)); return o
def tri(o):
    m = o.data; V = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', V); N = np.zeros_like(V); m.vertices.foreach_get('normal', N); return V.reshape(-1, 3), N.reshape(-1, 3), [tuple(p.vertices) for p in m.polygons]
def sub(V, F, keep, *more):
    F = [f for f in F if all(keep[i] for i in f)]; ids = np.unique(np.concatenate([np.array(f) for f in F])); m = -np.ones(len(V), int); m[ids] = np.arange(len(ids)); return V[ids], [tuple(m[i] for i in f) for f in F], *[x[ids] for x in more]
def neighbours(n, F):
    E = set(); [E.add((min(a, b), max(a, b))) for f in F for a, b in zip(f, f[1:] + f[:1])]; E = np.array(sorted(E)); deg = np.bincount(E.ravel(), minlength=n)[:, None].astype(float); cnt = {}
    def lap(X): S = np.zeros_like(X); np.add.at(S, E[:, 0], X[E[:, 1]]); np.add.at(S, E[:, 1], X[E[:, 0]]); return S / np.maximum(deg, 1)
    fe = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): k = (min(a, b), max(a, b)); fe[k] = fe.get(k, 0) + 1
    rim = np.zeros(n, bool); [rim.__setitem__(list(k), True) for k, c in fe.items() if c == 1]; return lap, rim
def pc2(o, path, S, start):
    with open(path, 'wb') as f: f.write(b'POINTCACHE2\0' + struct.pack('<iiffi', 1, S.shape[1], 0., 1., S.shape[0])); f.write(S.astype('<f4').tobytes())
    m = o.modifiers.new('cache', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = path; m.frame_start = start; m.interpolation = 'LINEAR'
PARTS, LAST = [], {}                                                                                  # after build(): (name, points in bind pose, weights, looseness, faces, material index) for a real-time export
def build(bake, folder, mat):
    PARTS.clear()
    os.makedirs(folder, exist_ok=True); P, F, D, ibm, names = body(); data = json.load(open(bake)); fr = np.array(data['frames']).reshape(len(data['frames']), -1, 4, 4).transpose(0, 1, 3, 2); order = [data['bones'].index(n) for n in names]; SK = np.einsum('fjab,jbc->fjac', fr[:, order], ibm)
    # one skin instead of separate mannequin parts
    o = mesh('tmp', P, F, []); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .0085; s = o.modifiers.new('s', 'CORRECTIVE_SMOOTH' if 0 else 'SMOOTH'); s.factor = .5; s.iterations = 7; dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new('skin', m); V, N, Q = tri(q); bpy.data.objects.remove(o)
    kd = KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); W = np.zeros((len(V), D.shape[1]))
    for i, v in enumerate(V):
        h = kd.find_n(v, 8); w = np.array([1 / (x[2] + .004) ** 2 for x in h]); W[i] = (D[[x[1] for x in h]] * w[:, None]).sum(0) / w.sum()
    lap, _ = neighbours(len(V), Q)
    for _ in range(4): W = .5 * W + .5 * lap(W)
    ix = {n: i for i, n in enumerate(names)}; G = lambda *p: W[:, [i for n, i in ix.items() if any(x in n for x in p)]].sum(1); torso = G('hips', 'spine'); arm = G('upper_arm', 'forearm', 'hand', 'finger', 'thumb', 'f_'); head = G('head', 'neck'); leg = G('thigh', 'shin', 'foot', 'toe'); foot = G('foot', 'toe'); y = V[:, 1]; x = V[:, 0]; ax = np.abs(x)
    print('body', len(V), 'height', y.min(), y.max(), 'front +z', V[head > .5][:, 2].min(), V[head > .5][:, 2].max())
    out = []; skin = lambda X, w: (LAST.update(X=X, w=w, free=None), np.einsum('fjab,vb->fjva', SK, np.c_[X, np.ones(len(X))]) if 0 else np.stack([np.einsum('vab,vb->va', np.einsum('vj,jab->vab', w, S), np.c_[X, np.ones(len(X))])[:, :3] for S in SK]))[1]
    def soft(X, w, Fc, free, f0, damp, lim):                                                        # loose cloth: every point is a spring on its place on the body, the hem the softest
        T = skin(X, w); LAST['free'] = free; lp, _ = neighbours(len(X), Fc); O = T.copy(); d = np.zeros_like(X); v = np.zeros_like(X); k = (2 * math.pi * f0) ** 2; h = 1 / 60; ph = X[:, 0] * 19 + X[:, 1] * 9
        for i in range(1, len(T)):
            a = (T[min(i + 1, len(T) - 1)] - 2 * T[i] + T[i - 1]) / h / h; a = np.clip(a, -60, 60); vel = (T[i] - T[i - 1]) / h; wind = -vel * 1.2 + np.stack([np.sin(i * .37 + ph), .5 * np.sin(i * .53 + ph * 1.3), np.cos(i * .31 + ph)], -1) * np.linalg.norm(vel, axis=1, keepdims=True) * 1.9
            for _ in range(2): v += (-k * d - 2 * damp * 2 * math.pi * f0 * v - .3 * a + wind) * h / 2; d += v * h / 2
            d = .75 * d + .25 * lp(d); n = np.linalg.norm(d, axis=1, keepdims=True); d *= np.minimum(1, lim / np.maximum(n, 1e-6)); O[i] = T[i] + d * free[:, None]
        nr = X - X.mean(0); return O
    def add(name, S, Fc, mats, mi=None, thick=0, start=0):
        PARTS.append((name, LAST['X'], LAST['w'], LAST['free'], Fc, mi)); o = mesh(name, conv(S[0]), Fc, mats, mi); pc2(o, os.path.abspath(f'{folder}/{name}.pc2'), conv(S), start)
        if thick: t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = thick; t.offset = 1
        out.append(o); return o
    add('skin', skin(V, W), Q, [mat['suit']])
    hip = V[(G('hips') > .6)][:, 1].mean(); crotch = V[(ax < .02) & (torso + leg > .8)][:, 1].min(); sh = V[G('shoulder') > .5][:, 1].max(); print('hip', hip, 'crotch', crotch, 'shoulder', sh)
    def shell(keep, off, it=6):
        X, Fc, n, w = sub(V, Q, keep, N, W); lp, rim = neighbours(len(X), Fc); X = X + n * off(X)[:, None]
        for i in range(it): Y = lp(X); X = np.where(rim[:, None], X, .5 * X + .5 * Y)
        return X, Fc, w
    hem = crotch + .03; t0 = lambda X: np.clip((X[:, 1] - hem) / (sh - hem), 0, 1); X, Fc, w = shell((y > hem) & (arm < .42) & (head < .35) & (y < sh + .03), lambda X: .017 + .032 * (1 - t0(X)), 45); u = t0(X); e = np.clip((.62 - u) / .62, 0, 1); c = np.array([0, 0, X[:, 2].mean()]); ax_, az = np.maximum(np.abs(X[:, 0]), 1e-4), X[:, 2] - c[2]; rr = np.sqrt((ax_ / .198) ** 2 + (az / .150) ** 2); g = np.where((rr < 1) & (u < .62), 1 + (1 / rr - 1) * np.minimum(1, e * 3), 1); X[:, 0] *= g; X[:, 2] = c[2] + az * g; w2 = w.copy(); legs = [i for n, i in ix.items() if 'thigh' in n]; mv = w2[:, legs].sum(1) * .55; w2[:, legs] *= .45; w2[:, ix['DEF-hips']] += mv; add('top', soft(X, w2, Fc, np.clip(1.15 - u * 1.5, 0, 1), 3.0, .5, .06), Fc, [mat['top']], thick=.004)
    knee = V[G('shin') > .5][:, 1].max(); hs = knee + .02; keep = (y > hs) & (y < hip + .03) & (arm < .3) & (torso + leg > .8); lo = lambda X: np.clip((hip - X[:, 1]) / (hip - hs), 0, 1); X, Fc, w = shell(keep, lambda X: .004 + .044 * lo(X) ** 1.2, 9); add('shorts', soft(X, w, Fc, lo(X) ** 1.5, 3.4, .35, .055), Fc, [mat['shorts']], thick=.004)
    ank = V[foot > .5][:, 1].max(); X, Fc, w = shell((y > ank - .05) & (y < ank + .13) & (leg > .8), lambda X: .006 + 0 * X[:, 0], 3); add('socks', skin(X, w), Fc, [mat['sock']], thick=.003)
    X, Fc, w = shell((foot > .45) & (y < ank + .012), lambda X: .013 + .004 * (X[:, 1] < .03), 5); X[:, 1] = np.maximum(X[:, 1], .001); c = np.array([X[list(f)][:, 1].mean() for f in Fc]); add('shoes', skin(X, w), Fc, [mat['shoe'], mat['sole']], (c < .026).astype(int), thick=.004)
    top = V[head > .8][:, 1].max(); brow = top - .085; X, Fc, w = shell((head > .6) & (y > brow - .035 * (V[:, 2] < 0)), lambda X: .014 + 0 * X[:, 0], 4); add('beanie', skin(X, w), Fc, [mat['beanie']], thick=.004)
    X, Fc, w = shell((head > .75) & (V[:, 2] > .03) & (y < brow + .01) & (y > top - .235), lambda X: .012 + 0 * X[:, 0], 6); zf = X[:, 2].max(); eye = [(abs(abs(X[list(f)][:, 0].mean()) - .034) < .02) and abs(X[list(f)][:, 1].mean() - (brow - .035)) < .008 for f in Fc]; add('mask', skin(X, w), Fc, [mat['mask'], mat['dark']], np.array(eye).astype(int), thick=.003)
    # backpack: a soft box hung on the upper back, with its own delay
    import bmesh; b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bm = bpy.data.meshes.new('b'); b.to_mesh(bm); t = bpy.data.objects.new('b', bm); bpy.context.collection.objects.link(t); s = t.modifiers.new('s', 'SUBSURF'); s.levels = 4; k = t.modifiers.new('k', 'CAST'); k.factor = -.35; X, _, Fc = tri(bpy.data.objects.new('bb', bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())))); bpy.data.objects.remove(t); X = X / np.linalg.norm(X, axis=1, keepdims=True); X = np.sign(X) * np.abs(X) ** .5; X = X / np.abs(X).max(0); back = V[(torso > .8) & (ax < .05) & (y > sh - .2)][:, 2].min(); X = np.stack([X[:, 0] * .145 * (1 - .12 * X[:, 1]), X[:, 1] * .215 + sh - .23, X[:, 2] * .085 + back - .075], -1); X[:, 2] += .006 * np.sin(X[:, 1] * 23)
    w = np.zeros((len(X), W.shape[1])); w[:, ix['DEF-spine002']] = .45; w[:, ix['DEF-spine003']] = .55; S = soft(X, w, Fc, np.clip((sh - X[:, 1]) / .4, .1, .6), 2.8, .3, .06); mi = [0 if X[list(f)][:, 1].mean() > sh - .30 else 1 for f in Fc]; add('pack', S, Fc, [mat['pack'], mat['pack2']], mi)
    kd2 = KDTree(len(V)); [kd2.insert(p, i) for i, p in enumerate(V)]; kd2.balance()
    for sd in (1, -1):                                                                              # straps laid over the chest and the shoulder
        A = []
        for i in range(26): t = i / 25; a = -1.25 + 3.7 * t; yy = sh - .17 + .19 * math.sin(max(0, min(math.pi, (a + 1.25) / 3.7 * math.pi))) * 1.02; zz = back + (V[(torso > .8)][:, 2].max() - back) * t; j = kd2.find((sd * (.105 - .02 * t), yy, zz))[1]; A.append((V[j] + N[j] * .034, N[j], W[j]))
        C = np.array([a[0] for a in A]); 
        for _ in range(4): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:])
        n = np.array([a[1] for a in A]); tg = np.gradient(C, axis=0); sdv = np.cross(tg, n); sdv /= np.linalg.norm(sdv, axis=1, keepdims=True); X = np.concatenate([C + sdv * .022, C - sdv * .022]); w = np.concatenate([[a[2] for a in A]] * 2); Fc = [(i, i + 1, i + 27, i + 26) for i in range(25)]; add('strap' + 'LR'[sd < 0], skin(X, w), Fc, [mat['pack2']], thick=.008)
    return data
