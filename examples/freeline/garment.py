"""Shorts cut like a pattern, not peeled off the skin: rings around the hips, a seam under the crotch, rings around each leg. Clean rows are what cloth needs to fold and swing"""
import numpy as np
from mathutils.kdtree import KDTree
prev0 = lambda V, n: range(len(V) - n, len(V))                                                     # the ring made last
ss = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1))
def shorts(P, D, names, top=1.035, crotch=.815, hem=.565, M=64, K=9, up=10, down=13, prof=None):
    ix = {n: i for i, n in enumerate(names)}; arm = D[:, [i for n, i in ix.items() if any(k in n for k in ('arm', 'hand', 'f_', 'thumb', 'shoulder'))]].sum(1); body = arm < .3
    def radius(c, y, a, side=0):                                                                  # how far the skin reaches from an axis, seen from every angle
        q = body & (np.abs(P[:, 1] - y) < .022) & ((P[:, 0] * side > -.004) if side else True); d = P[q][:, [0, 2]] - c; r = np.hypot(*d.T); b = np.arctan2(d[:, 1], d[:, 0]); w = np.cos(a[:, None] - b[None]); r = np.array([(r * np.where(k > .93, 1, 0) * k).max() for k in w]); r[r == 0] = np.median(r[r > 0])
        for _ in range(24 if side else 6): r = .5 * r + .25 * (np.roll(r, 1) + np.roll(r, -1))
        return r
    V, F = [], []; ang = np.arange(M) / M * 2 * np.pi + np.pi / 2                                  # 0 = front centre, then the right side (x < 0), back centre at M/2
    ys = np.linspace(top, crotch + .012, up)
    for i, y in enumerate(ys):
        q = body & (np.abs(P[:, 1] - y) < .03); c = np.array([0, (P[q][:, 2].min() + P[q][:, 2].max()) / 2]); r = radius(c, y, ang) + .009 + .012 * ss(i / (up - 1)); V += [[c[0] + r[j] * np.cos(ang[j]), y, c[1] + r[j] * np.sin(ang[j])] for j in range(M)]
        if i: a = (i - 1) * M; F += [(a + j, a + (j + 1) % M, a + M + (j + 1) % M, a + M + j) for j in range(M)]
    last = (up - 1) * M; f, b = np.array(V[last]), np.array(V[last + M // 2]); seam = []
    for k in range(1, K + 1): u = k / (K + 1); V.append((b * (1 - u) + f * u) - np.array([0, .020 * np.sin(np.pi * u), 0])); seam.append(len(V) - 1)
    for side in (-1, 1):
        ring = [last + j for j in range(M // 2 + 1)] + seam if side < 0 else [last + j % M for j in range(M // 2, M + 1)] + seam[::-1]; T = np.array([V[i] for i in ring]); prev = ring; n = len(ring)
        for i in range(1, down + 1):
            u = i / down; y = crotch + (hem - crotch) * u; yb = max(y, .155 if prof is None else .118); q = body & (np.abs(P[:, 1] - yb) < .022) & (P[:, 0] * side > .01); c = (P[q][:, [0, 2]].min(0) + P[q][:, [0, 2]].max(0)) / 2; a0 = np.unwrap(np.arctan2(T[:, 2] - c[1], T[:, 0] - c[0])); even = np.linspace(a0[0], a0[0] + np.sign(a0[-1] - a0[0]) * 2 * np.pi, n, endpoint=False); a = a0 * (1 - ss(u * 2.2)) + even * ss(u * 2.2); r = radius(c, yb, a, side) + (.016 + .034 * u ** .9 if prof is None else prof(u))
            X = np.stack([c[0] + r * np.cos(a), np.full(n, y), c[1] + r * np.sin(a)], 1); w = ss(i / 3.2); X = np.where(True, (T - [0, crotch - y, 0]) * (1 - w) + X * w, 0); X[:, 0] = side * np.maximum(side * X[:, 0], .004); ids = list(range(len(V), len(V) + n)); V += X.tolist(); F += [(prev[j], prev[(j + 1) % n], ids[(j + 1) % n], ids[j]) for j in range(n)]; prev = ids
        for up_, in_ in ((.002, .006), (.028, .007)): L = np.array([V[i] for i in prev0(V, n)]); L[:, [0, 2]] -= in_ * (L[:, [0, 2]] - c) / np.hypot(*(L[:, [0, 2]] - c).T)[:, None]; L[:, 1] += up_; ids = list(range(len(V), len(V) + n)); V += L.tolist(); F += [(prev[j], prev[(j + 1) % n], ids[(j + 1) % n], ids[j]) for j in range(n)]; prev = ids
    X = np.array([np.asarray(v, float) for v in V]); n0 = up * M + K; sd = np.zeros(len(X)); half = (len(X) - n0) // 2; sd[n0:n0 + half] = -1; sd[n0 + half:] = 1; W = np.zeros((len(X), D.shape[1])); kd = {}
    for s in (-1, 0, 1): q = np.nonzero(body & ((P[:, 0] * s > -.002) if s else True))[0]; t = KDTree(len(q)); [t.insert(P[i], int(i)) for i in q]; t.balance(); kd[s] = t
    for i, p in enumerate(X): h = kd[sd[i]].find_n(p, 6); k = np.array([1 / (a[2] + .01) for a in h]); W[i] = (D[[a[1] for a in h]] * k[:, None]).sum(0) / k.sum()
    E = np.array(sorted({(min(a, b), max(a, b)) for q in F for a, b in zip(q, q[1:] + q[:1])})); deg = np.bincount(E.ravel(), minlength=len(X))[:, None]
    def lap(A): S = np.zeros_like(A); np.add.at(S, E[:, 0], A[E[:, 1]]); np.add.at(S, E[:, 1], A[E[:, 0]]); return S / deg
    for _ in range(14): W = .4 * W + .6 * lap(W)
    for s, o in ((-1, 'L'), (1, 'R')):
        for b in ('DEF-thigh', 'DEF-shin'): i = ix[b + o]; q = sd == s; W[q, ix['DEF-hips']] += W[q, i]; W[q, i] = 0
    rim = np.arange(M); keep = X.copy()
    for _ in range(3): Y = lap(X); X = .6 * X + .4 * Y; X[rim] = keep[rim]; X[X.shape[0] - 0:] = 0
    q = np.isclose(keep[:, 1], hem); edge = keep[:, 1] < hem + .031; X[edge] = keep[edge]; free = np.clip((.90 - X[:, 1]) / (.90 - hem), 0, 1) ** 1.3; return X, F, W, free
