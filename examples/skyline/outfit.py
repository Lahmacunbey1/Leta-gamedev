"""The runner's clothes, cut like patterns: a boxy T-shirt with dropped half sleeves and parachute trousers gathered at the ankle.
Every hem is a clean row of points (cloth that is peeled off a body mesh has ragged ones). import outfit; outfit.tee(V, Q, W, names), outfit.trousers(V, W, names)   -> points, faces, weights, distance to the nearest hem"""
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
ss = lambda x, a=0., b=1.: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
HEM, SL = .835, .455                                                                                     # bottom of the shirt, end of the sleeve (T pose)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def nets(f, o, h):                                                                                       # surface nets: one point per cell the surface passes, so rows stay rows
    s = f < 0; n = f.shape; C = np.zeros([k - 1 for k in n] + [3]); cnt = np.zeros([k - 1 for k in n]); E = []
    for ax in range(3):
        a = [slice(None)] * 3; b = [slice(None)] * 3; a[ax] = slice(0, -1); b[ax] = slice(1, None); fa, fb = f[tuple(a)], f[tuple(b)]; x = (fa < 0) != (fb < 0); i = np.argwhere(x); t = fa[x] / (fa[x] - fb[x]); p = i.astype(float); p[:, ax] += t; o1, o2 = [k for k in range(3) if k != ax]
        for d1 in (0, -1):
            for d2 in (0, -1): c = i.copy(); c[:, o1] += d1; c[:, o2] += d2; ok = (c >= 0).all(1) & (c < np.array(cnt.shape)).all(1); np.add.at(C, tuple(c[ok].T), p[ok]); np.add.at(cnt, tuple(c[ok].T), 1)
        E.append((ax, i, fa[x] < 0))
    m = cnt > 0; ids = -np.ones(cnt.shape, int); ids[m] = np.arange(m.sum()); V = o + C[m] / cnt[m][:, None] * h; F = []
    for ax, i, inside in E:
        o1, o2 = (ax + 1) % 3, (ax + 2) % 3; q = []
        for d1, d2 in ((-1, -1), (0, -1), (0, 0), (-1, 0)): c = i.copy(); c[:, o1] += d1; c[:, o2] += d2; q.append(c)
        ok = np.all([(c >= 0).all(1) & (c < np.array(cnt.shape)).all(1) for c in q], 0); q = np.stack([ids[tuple(c[ok].T)] for c in q], 1); q[~inside[ok]] = q[~inside[ok]][:, ::-1]; F.append(q)
    return V, np.concatenate(F)
def edges(F): e = np.concatenate([np.sort(F[:, [i, (i + 1) % F.shape[1]]], 1) for i in range(F.shape[1])]); u, c = np.unique(e, axis=0, return_counts=True); return u, u[c == 1]
def lap_(E, n):
    d = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]
    def f(X): S = np.zeros_like(X); np.add.at(S, E[:, 0], X[E[:, 1]]); np.add.at(S, E[:, 1], X[E[:, 0]]); return S / d
    return f
def loops(B):                                                                                            # open edges -> ordered rings
    nb = {}; [nb.setdefault(a, []).append(b) or nb.setdefault(b, []).append(a) for a, b in B.tolist()]; left = set(nb); R = []
    while left:
        s = min(left); r = [s]; left.discard(s)
        while True:
            k = [q for q in nb[r[-1]] if q in left]
            if not k: break
            r.append(k[0]); left.discard(k[0])
        R.append(r)
    return R
def normals(X, F): N = np.zeros_like(X); [np.add.at(N, F[:, k], np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]) + (np.cross(X[F[:, 2]] - X[F[:, 0]], X[F[:, 3]] - X[F[:, 0]]) if F.shape[1] > 3 else 0)) for k in range(F.shape[1])]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def weights(X, V, W, names, k=8, soft=14, E=None):
    t = KDTree(len(V)); [t.insert(p, i) for i, p in enumerate(V)]; t.balance(); w = np.zeros((len(X), W.shape[1]))
    for i, p in enumerate(X): h = t.find_n(p, k); q = np.array([1 / (a[2] + .01) for a in h]); w[i] = (W[[a[1] for a in h]] * q[:, None]).sum(0) / q.sum()
    lp = lap_(E, len(X))
    for _ in range(soft): w = .4 * w + .6 * lp(w)
    return w
def turn(X, F, r, inward, up):                                                                           # a hem: the edge folded back inside, two more rows
    n = len(r); prev = r; c = X[r].mean(0)
    for k, (a, b) in enumerate(((.0035, .001), (.004, .020))): Y = X[r] + inward * a + up * b; ids = list(range(len(X), len(X) + n)); X = np.concatenate([X, Y]); F = np.concatenate([F, [(prev[j], prev[(j + 1) % n], ids[(j + 1) % n], ids[j]) for j in range(n)]]); prev = ids
    return X, F
def tee(V, Q, W, names, h=.0085):
    ix = {n: i for i, n in enumerate(names)}; G = lambda *p: W[:, [i for n, i in ix.items() if any(x in n for x in p)]].sum(1); arm = G('upper_arm', 'forearm', 'hand', 'f_', 'thumb'); tree = BVHTree.FromPolygons(V.tolist(), Q.tolist())
    y0 = HEM - 3.5 * h; o = np.array([-.60, y0, -.30]); n = (int(1.2 / h), int((1.66 - y0) / h), int(.56 / h)); g = np.stack(np.meshgrid(*[o[k] + np.arange(n[k]) * h for k in range(3)], indexing='ij'), -1); x, y, z = np.moveaxis(g, -1, 0); ax = np.abs(x)
    # the body as a distance, only where it can matter
    near = (y > 1.0) & (ax < .54); d = np.full(n, .2); p = g[near]; r = np.zeros(len(p))
    for i, q in enumerate(p): a = tree.find_nearest(q.tolist(), .12); r[i] = .12 if a[0] is None else a[3] * (1 if (np.array(q) - np.array(a[0])).dot(np.array(a[1])) > 0 else -1)
    d[near] = r; body = d - (.013 + .012 * ss(ax, .16, .30))
    # hangs straight down from chest and shoulder blades: wide, boxy, a little wider at the hem; the arm falls into a dropped sleeve
    t = ss(y, 1.36, HEM); a = .186 + .026 * t; b = .143 + .018 * t; c = -.004 - .020 * ss(y, 1.1, 1.35); e = 2.6; k = (np.abs(x / a) ** e + np.abs((z - c) / b) ** e) ** (1 / e); tube = (k - 1) * np.minimum(a, b); tube = np.maximum(tube, y - 1.36 - .02)
    u = ss(ax, .14, SL); cy = 1.440 - .012 * u; cz = -.064; ra, rb = .074 + .022 * u, .076 + .010 * u; sl = (np.sqrt(((y - cy) / ra) ** 2 + ((z - cz) / rb) ** 2) - 1) * np.minimum(ra, rb); sl = np.maximum(sl, .13 - ax)
    f = smin(smin(body, tube, .030), sl, .045); X, F = nets(f, o, h)
    # cut: hem and sleeves on a row, the neck by a tilted plane
    nk = np.array([0, 1., .42]); nk /= np.linalg.norm(nk); pn = np.array([0, 1.530, -.03]); D = np.where(np.abs(X[:, 0]) < .165, (X - pn) @ nk, -1.); keep = (X[:, 1] > HEM - .5 * h) & (np.abs(X[:, 0]) < SL + .5 * h) & (D < .0); F = F[keep[F].all(1)]; l = np.zeros(len(X), bool)
    lab = np.arange(len(X)); E, _ = edges(F)
    for _ in range(400):
        q = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); l2 = lab.copy(); np.minimum.at(l2, E[:, 0], q); np.minimum.at(l2, E[:, 1], q)
        if (l2 == lab).all(): break
        lab = l2
    big = np.bincount(lab[F[:, 0]]).argmax(); F = F[lab[F[:, 0]] == big]; u = np.unique(F); m = -np.ones(len(X), int); m[u] = np.arange(len(u)); X, F = X[u], m[F]; E, B = edges(F); lp = lap_(E, len(X)); rl = loops(B); print('tee', len(X), 'hems', [len(r) for r in rl], [X[r].mean(0).round(2).tolist() for r in rl])
    rim = np.zeros(len(X), bool); rim[B.ravel()] = True; kind = np.full(len(X), -1)
    for i, r in enumerate(rl): kind[r] = 0 if X[r][:, 1].mean() < 1 else 1 if abs(X[r][:, 0].mean()) > .2 else 2
    for it in range(26):                                                                                 # iron it; the hems stay in their planes, and even along themselves
        Y = .45 * X + .55 * lp(X); X = np.where(rim[:, None], X, Y)
        for r in rl:
            k = kind[r[0]]; q = X[r]; q = .5 * q + .25 * (np.roll(q, 1, 0) + np.roll(q, -1, 0)); c = q.mean(0); inn = lp(X)[r]; q = .8 * q + .2 * (inn if k == 2 else q)
            if k == 0: q[:, 1] = HEM; q[:, [0, 2]] = q[:, [0, 2]] + (inn[:, [0, 2]] - q[:, [0, 2]]) * .5
            elif k == 1: q[:, 0] = np.sign(c[0]) * SL; q[:, [1, 2]] += (inn[:, [1, 2]] - q[:, [1, 2]]) * .5
            else: q -= ((q - pn) @ nk)[:, None] * nk
            X[r] = q
    # never inside the body: at least 8 mm away
    for i, q in enumerate(X):
        a = tree.find_nearest(q.tolist(), .05)
        if a[0] is not None: s = (q - np.array(a[0])) @ np.array(a[1]); X[i] = q + np.array(a[1]) * (.008 - s) if s < .008 and abs(q[0]) < .52 else q
    he = np.min([np.where(True, np.abs(X[:, 1] - HEM), 0), np.abs(np.abs(X[:, 0]) - SL), np.abs((X - pn) @ nk)], 0); N = normals(X, F)
    band = (1 - ss(np.abs((X - pn) @ nk), .015, .024)) * (np.hypot(X[:, 0], X[:, 2] + .02) < .17); X += N * (.0022 * band)[:, None]                                 # the rib collar is thicker
    for r in rl: k = kind[r[0]]; X, F = turn(X, F, r, -N[r], np.array([0, 1., 0]) if k == 0 else np.array([-np.sign(X[r][0, 0]), 0, 0]) if k == 1 else -nk); he = np.concatenate([he, np.zeros(len(X) - len(he)) + .0])
    E, _ = edges(F); w = weights(X, V, W, names, E=E); legs = [ix[b + s] for b in ('DEF-thigh', 'DEF-shin') for s in 'LR']; w[:, ix['DEF-hips']] += w[:, legs].sum(1); w[:, legs] = 0; return X, F, w, he
def trousers(V, W, names, up=16, down=66, M=96, K=13):
    import garment; cuff = .118
    def prof(u): return .013 + .036 * ss(u, .05, .42) + .012 * ss(u, .45, .80) - .054 * ss(u, .885, .955)       # narrow at the hip, wide from the knee down, pulled in above the ankle
    X, F, w, free = garment.shorts(V, W, names, top=1.045, hem=.078, up=up, down=down, M=M, K=K, prof=prof); X = np.asarray(X); F = np.array(F); s = np.sign(X[:, 0]); y = X[:, 1]
    a = np.arctan2(X[:, 2] + .045, X[:, 0] * s - .085); bump = lambda v, lo, hi, e: ss(v, lo - e, lo + e) * (1 - ss(v, hi - e, hi + e)); N = normals(X, F); out = np.sign((N * np.stack([X[:, 0] - s * .09, 0 * y, X[:, 2] + .03], 1)).sum(1).mean()); N *= out
    pocket = bump(y, .555, .735, .006) * bump(a, -.62, .50, .05); flap = bump(y, .690, .742, .005) * bump(a, -.68, .56, .05); X += N * (.007 * pocket + .0045 * flap + .0035 * bump(y, 1.005, 1.06, .004))[:, None]
    he = np.minimum(np.abs(y - .078), np.abs(1.045 - y)); return X, F, w, he
# ---- head: a tube scarf pulled up over the nose and wraparound glasses. Radii are read off the body, so both sit on any head
def around(V, W, names, y, a, soft=.012):                                                                # how far the head or neck reaches at height y in direction a (0 = front)
    k = (W[:, [i for i, n in enumerate(names) if 'head' in n or 'neck' in n]].sum(1) > .3) & (np.abs(V[:, 1] - y) < soft); P = V[k]; c = P[:, 2].mean() if len(P) else 0.
    d = np.stack([np.sin(a), np.cos(a)]); r = P[:, [0, 2]] @ d; t = np.abs(P[:, 0] * d[1] - P[:, 2] * d[0]); q = (r > 0) & (t < .016); return np.percentile(r[q], 85) if q.sum() > 2 else np.nan
def loft(R, weights, close=True):
    m, n = R.shape[:2]; F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n if close else n - 1)]; return R.reshape(-1, 3), F, weights
def headwear(V, W, names):
    hd = names.index('DEF-head'); top = V[W[:, hd] > .8][:, 1].max(); from scipy.spatial import cKDTree; kd = cKDTree(V); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    A = np.linspace(-np.pi, np.pi, 72, endpoint=False); Y = np.linspace(0, 1, 34); ys = np.linspace(top - .34, top - .06, 29); G = np.array([[around(V, W, names, y, a) for a in A] for y in ys])
    for _ in range(3): bad = np.isnan(G); G[bad] = np.nanmean(np.stack([np.roll(G, k, ax) for k in (1, -1) for ax in (0, 1)]), 0)[bad]
    for _ in range(3): G = .5 * G + .25 * (np.roll(G, 1, 1) + np.roll(G, -1, 1)); G[1:-1] = .5 * G[1:-1] + .25 * (G[2:] + G[:-2])
    def rad(y, a): j = (a + np.pi) / (2 * np.pi) * 72; j0 = int(np.floor(j)) % 72; f = j - np.floor(j); return np.interp(y, ys, G[:, j0] * (1 - f) + G[:, (j0 + 1) % 72] * f)
    nose = lambda x, y: .017 * np.exp(-(x / .013) ** 2) * ss(y, top - .192, top - .168) * (1 - .55 * ss(y, top - .165, top - .125)) + .004 * np.exp(-(x / .030) ** 2 - ((y - top + .205) / .012) ** 2)
    R = np.zeros((34, 72, 3)); mean = np.nanmean
    for j, a in enumerate(A):
        c = np.cos(a); hi = top - .146 + .046 * ss(abs(a), .85, 1.45) - .012 * ss(abs(a), 2.2, 2.8); lo = top - .312 + .012 * c
        for i, u in enumerate(Y):
            y = lo + (hi - lo) * u; slack = 1 - ss(y, top - .27, top - .19); r = min(rad(y, a), .078 + .022 * abs(c) + .10 * ss(y, top - .27, top - .22)) + .0065 + slack * (.010 + .0055 * np.sin(y * 210 + 1.7 * np.sin(a * 2 + .6) + .8 * np.sin(a * 5))) + .0012 * np.sin(y * 330 + 2.2 * np.sin(a * 3)) * (1 - slack); R[i, j] = (np.sin(a) * r, y, np.cos(a) * r + nose(np.sin(a) * r, y) * (c > 0))
    X, F, _ = loft(R, None); d, ix = kd.query(X, k=4); k = 1 / (d + .004); w = (W[ix] * (k / k.sum(1, keepdims=True))[..., None]).sum(1); scarf = ('mask', X, w, np.zeros(len(X)), F, None)
    # glasses: one curved lens, a rim, two arms that disappear under the beanie
    B = np.linspace(-2.05, 2.05, 82); rows = np.linspace(-1, 1, 11); L = np.zeros((11, 82, 3))
    for j, a in enumerate(B):
        s = abs(a); half = .0215 * (1 - ss(s, .80, 1.28)) + .0042; half *= 1 - .22 * np.exp(-(a / .10) ** 2); mid = top - .127 + .004 * ss(s, .7, 1.4); r0 = rad(top - .127, a)
        for i, u in enumerate(rows): y = mid + half * u - .006 * (u < 0) * abs(u) * np.exp(-((s - .42) / .22) ** 2); r = r0 + .0125 - .0025 * u * u + .006 * np.exp(-(a / .16) ** 2) - .006 * ss(s, 1.3, 2.0); L[i, j] = (np.sin(a) * r, y, np.cos(a) * r)
    X, F, _ = loft(L, None, False); w = np.zeros((len(X), W.shape[1])); w[:, hd] = 1; edge = np.maximum(np.abs(np.repeat(rows, 82)), ss(np.tile(np.abs(B), 11), 1.02, 1.16)); return [scarf, ('pack', X, w, edge, F, None)]
