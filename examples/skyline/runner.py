"""python3 runner.py OUT      the runner of the high roofs: wide T-shirt with half sleeves, cargo trousers gathered at the ankle, beanie, tube scarf, glasses, trainers. Body from ../freeline/runner.py, clothes cut in outfit.py.
Also writes what the cloth simulation needs (cloth_sim.py): body.npz, cut_tee.npz, cut_leg.npz"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, '../freeline'); sys.path[:0] = [HERE, F, os.path.join(HERE, '../../letadev/scripts')]; import numpy as np, figure, garment, outfit
OUT_ = os.path.abspath(sys.argv[1])
def dress(PARTS, names, ibm):
    q = next(q for q in PARTS if q[0] == 'skin'); V, W, Q = q[1], q[2], np.array([f if len(f) == 4 else tuple(f) + (f[0],) for f in q[4]]); np.savez(OUT_ + '/body.npz', V=V, W=W, Q=Q, names=np.array(names), ibm=ibm); new = {}
    for part, name, fine, sim in (('top', 'tee', lambda: outfit.tee(V, Q, W, names), lambda: outfit.tee(V, Q, W, names, h=.0165)), ('shorts', 'leg', lambda: outfit.trousers(V, W, names), lambda: outfit.trousers(V, W, names, up=11, down=42, M=60, K=8))):
        X, F_, w, he = fine(); Xs, Fs, ws, _ = sim(); np.savez(f'{OUT_}/cut_{name}.npz', X=Xs, F=Fs, w=ws, XF=X, FF=F_, wF=w); new[part] = (part, X, w, np.clip(he / .1, 0, 1), [tuple(map(int, f)) for f in F_], None)
    return [new.get(q[0], q) for q in PARTS if q[0] not in ('pack', 'strapL', 'strapR', 'mask')] + outfit.headwear(V, W, names)
# how much sky every point can see: kept in the last colour channel
SKY = '''
from mathutils.bvhtree import BVHTree
from mathutils import Vector
part = np.round(C[:, 0] * 255).astype(int); tree = BVHTree.FromPolygons(V.tolist(), I.tolist()); alone = {k: BVHTree.FromPolygons(V.tolist(), I[part[I[:, 0]] == k].tolist()) for k in (1, 2)}        # clothes move over the body: its shade is not painted on them
rg = np.random.default_rng(3); H = rg.normal(size=(40, 3)); H /= np.linalg.norm(H, axis=1, keepdims=True); ao = np.zeros(len(V))
for i in range(len(V)):
    n = Vector(N[i]); p = Vector(V[i]) + n * .004; k = 0; cl = part[i] in alone; t = alone[part[i]] if cl else tree
    for h in H:
        h = Vector(h); h = -h if h.dot(n) < 0 else h; e = t.ray_cast(p, h, .35)[3]; k += 1 if e is None else min(1, e / .35) ** .7
    ao[i] = (.62 + .38 * k / len(H)) if cl else (.35 + .65 * k / len(H)) if part[i] in (3, 4) else k / len(H)
C[:, 3] = ao; print('sky seen', ao.min(), ao.mean())
'''
main = open(F + '/runner.py').read()
def r(a, b): global main; assert main.count(a) == 1, (main.count(a), a); main = main.replace(a, b)
r("for name, X, w, free, Fc, mi in figure.PARTS:", "figure.PARTS[:] = dress(figure.PARTS, names, ibm); FIRST = {}\nfor name, X, w, free, Fc, mi in figure.PARTS:")
r("if name in ('top', 'socks', 'beanie', 'mask'):", "if name in ('socks', 'beanie'):"); r("1 if name == 'shorts' else 3", "1 if name in ('shorts', 'top') else 3")
main = main.replace("OUT + '/runner.glb'", "OUT + '/runner_base.glb'"); r("shorts=4000", "shorts=10 ** 9"); r("top=5200", "top=10 ** 9"); r("skin=9000", "skin=30000"); r("shoes=3000", "shoes=7000"); r("beanie=1300", "beanie=4200"); r("mask=900", "mask=10 ** 9"); r("pack=1900", "pack=10 ** 9"); r("socks=900", "socks=1200")
r("cov = (x[:, 1] > .70) & (x[:, 1] < 1.02) & (ww[:, [i for i, n in enumerate(names) if 'hips' in n or 'spine' in n or 'thigh' in n]].sum(1) > .8)", "ax = np.abs(x[:, 0]); cov = (x[:, 1] > .15) & (x[:, 1] < 1.36) | (ax > .17) & (ax < .36) | (x[:, 1] >= 1.36) & (x[:, 1] < 1.44) & (ax < .36) | (x[:, 1] >= 1.44) & (x[:, 1] < 1.505) & (ax < .36) & ((ax > .135) | (x[:, 2] < -.085)) | (x[:, 1] < .05)")
r("top = np.argsort(-ww, 1)[:, :4]", "FIRST[name] = b; top = np.argsort(-ww, 1)[:, :4]"); r("g['meshes'] = [dict(name='runner',", "g['meshes'] = [dict(name='runner', extras=FIRST,"); r("# keep nodes, skin and clips; swap the mesh", SKY + "# keep nodes, skin and clips; swap the mesh")
exec(compile(main.replace('__file__', repr(F + '/runner.py')), F + '/runner.py', 'exec'))
