"""python3 runner.py OUT      the dressed runner of the film as a skinned model for the browser: runner.glb with the bundled clips. COLOR_0 = part number, looseness, second material"""
import sys, os, json, struct, tempfile, numpy as np, bpy
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../letadev/scripts')); import figure
from garment import shorts
from clip_inspect import read, array
OUT = os.path.abspath(sys.argv[1]); P, F, D, ibm, names = figure.body(); bpy.ops.wm.read_factory_settings(use_empty=True)
d = tempfile.mkdtemp(); json.dump(dict(bones=names, frames=[np.linalg.inv(ibm).transpose(0, 2, 1).ravel().tolist()] * 2), open(d + '/bind.json', 'w')); figure.build(d + '/bind.json', d, {k: None for k in 'suit top shorts sock shoe sole beanie mask dark pack pack2'.split()})
SIZE = dict(skin=9000, top=5200, shorts=4000, socks=900, shoes=3000, beanie=1300, mask=900, pack=1900); ID = {n: i for i, n in enumerate(('skin', 'top', 'shorts', 'socks', 'shoes', 'beanie', 'mask', 'pack', 'strapL', 'strapR'))}
V, N, J, W, C, I = [], [], [], [], [], []; b = 0; ix = {n: i for i, n in enumerate(names)}; body = next(q for q in figure.PARTS if q[0] == 'skin'); X_, F_, W_, free_ = shorts(body[1], body[2], names); figure.PARTS[:] = [('shorts', X_, W_, free_, F_, None) if q[0] == 'shorts' else q for q in figure.PARTS]
for q in figure.PARTS:
    if q[0] == 'top': legs = [ix['DEF-thighL'], ix['DEF-thighR'], ix['DEF-shinL'], ix['DEF-shinR']]; q[2][:, ix['DEF-hips']] += q[2][:, legs].sum(1); q[2][:, legs] = 0      # the shirt hangs from the waist; what the thighs do to it is a matter for the cloth
for name, X, w, free, Fc, mi in figure.PARTS:
    if name in ('top', 'socks', 'beanie', 'mask'):                                            # clean hems: smooth the open edge along itself
        cnt = {}; [cnt.__setitem__(k, cnt.get(k, 0) + 1) for q in Fc for k in [tuple(sorted(e)) for e in zip(q, q[1:] + q[:1])]]; E = np.array([k for k, c in cnt.items() if c == 1]); X = X.copy(); rim = np.unique(E); lap, _ = figure.neighbours(len(X), Fc)
        for _ in range(60):
            s = np.zeros_like(X); n = np.zeros(len(X)); [np.add.at(s, E[:, i], X[E[:, 1 - i]]) for i in (0, 1)]; [np.add.at(n, E[:, i], 1) for i in (0, 1)]; X[rim] = .5 * X[rim] + .5 * s[rim] / n[rim, None]
        near = lap(np.isin(np.arange(len(X)), rim).astype(float)[:, None])[:, 0] > 0; near[rim] = False
        for _ in range(6): Y = lap(X); X[near] = Y[near]
    o = figure.mesh(name, X, Fc, []); m = o.modifiers.new('t', 'TRIANGULATE'); n = sum(len(f) - 2 for f in Fc)
    if name in SIZE and n > SIZE[name]: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = SIZE[name] / n
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); x = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', x); x = x.reshape(-1, 3); f = np.array([tuple(p.vertices) for p in me.polygons]); nr = np.zeros_like(x).ravel(); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3)
    if name.startswith('strap') and nr[:, 2][x[:, 2] > 0].mean() < 0: nr = -nr; f = f[:, ::-1]
    kd = KDTree(len(X)); [kd.insert(p, i) for i, p in enumerate(X)]; kd.balance(); ix = [[(h[1], 1 / (h[2] + 1e-3)) for h in kd.find_n(p, 1 if name == 'shorts' else 3)] for p in x]; ww = np.array([sum(w[i] * k for i, k in h) / sum(k for _, k in h) for h in ix]); fr = np.array([free[h[0][0]] if free is not None else 0 for h in ix]); sec = np.zeros(len(x))
    if mi is not None: c = np.array([X[list(q)].mean(0) for q in Fc]); kf = KDTree(len(c)); [kf.insert(p, i) for i, p in enumerate(c)]; kf.balance(); sec = np.array([mi[kf.find(p)[1]] for p in x])
    if name == 'skin': cov = (x[:, 1] > .70) & (x[:, 1] < 1.02) & (ww[:, [i for i, n in enumerate(names) if 'hips' in n or 'spine' in n or 'thigh' in n]].sum(1) > .8); f = f[~cov[f].all(1)]      # nobody sees the skin under shirt and shorts, and it can't poke through
    top = np.argsort(-ww, 1)[:, :4]; q = np.take_along_axis(ww, top, 1); q /= q.sum(1, keepdims=True); V.append(x); N.append(nr); J.append(top); W.append(q); C.append(np.stack([np.full(len(x), ID[name] / 255), fr, sec, np.ones(len(x))], -1)); I.append(f + b); b += len(x); print(name, n, '->', len(f), 'verts', len(x))
V, N, J, W, C, I = map(np.concatenate, (V, N, J, W, C, I)); g, B = read(figure.GLB)
# keep nodes, skin and clips; swap the mesh
sk = g['skins'][0]; used = {sk['inverseBindMatrices']} | {s[k] for a in g['animations'] for s in a['samplers'] for k in ('input', 'output')}; acc, bv, buf, mp = [], [], b'', {}
def put(raw, **a):
    global buf
    buf += b'\0' * (-len(buf) % 4); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(raw))); buf += raw; acc.append(dict(bufferView=len(bv) - 1, **a)); return len(acc) - 1
for i in sorted(used): a = dict(g['accessors'][i]); v = g['bufferViews'][a.pop('bufferView')]; o = v.get('byteOffset', 0) + a.pop('byteOffset', 0); nb = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a['type']]; it = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5126: 4}[a['componentType']]; st = v.get('byteStride') or nb * it; rows = np.lib.stride_tricks.as_strided(np.frombuffer(B[0], 'u1', offset=o), (a['count'], nb * it), (st, 1)); mp[i] = put(rows.tobytes(), **a)
sk['inverseBindMatrices'] = mp[sk['inverseBindMatrices']]
for a in g['animations']:
    for s in a['samplers']: s['input'] = mp[s['input']]; s['output'] = mp[s['output']]
f4 = lambda x: np.asarray(x, '<f4').tobytes(); n = len(V); at = dict(POSITION=put(f4(V), componentType=5126, count=n, type='VEC3', min=V.min(0).tolist(), max=V.max(0).tolist()), NORMAL=put(f4(N), componentType=5126, count=n, type='VEC3'), JOINTS_0=put(J.astype('u1').tobytes(), componentType=5121, count=n, type='VEC4'), WEIGHTS_0=put(f4(W), componentType=5126, count=n, type='VEC4'), COLOR_0=put(f4(C), componentType=5126, count=n, type='VEC4')); ind = put(I.astype('<u4').tobytes(), componentType=5125, count=I.size, type='SCALAR')
first = True
for q in g['nodes']:
    if 'mesh' in q:
        if first and 'skin' in q: q['mesh'] = 0; first = False
        else: q.pop('mesh'); q.pop('skin', 0)
g['meshes'] = [dict(name='runner', primitives=[dict(attributes=at, indices=ind, material=0)])]; g['materials'] = [dict(name='runner')]; [g.pop(k, 0) for k in ('images', 'textures', 'samplers')]; g['accessors'], g['bufferViews'], g['buffers'] = acc, bv, [dict(byteLength=len(buf))]
js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); buf += b'\0' * (-len(buf) % 4); open(OUT + '/runner.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(buf)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(buf), b'BIN\0') + buf); print('runner', n, 'verts', len(I), 'triangles', os.path.getsize(OUT + '/runner.glb') // 1024, 'KB')
