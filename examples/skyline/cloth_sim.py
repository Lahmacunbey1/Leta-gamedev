"""python3 cloth_sim.py DATA tee|leg EPISODE...     Blender solves the shirt or the trousers on recorded play (cloth_play.mjs), frame by frame -> DATA/e_<episode>_<garment>.npz for letadev/scripts/drape_learn.py
DATA holds body.npz, cut_tee.npz, cut_leg.npz (runner.py) and play.bin, play.json. About .6 s a frame on one core; run a few episodes side by side, one core each. Needs bpy 5.3 or later.
Printed: how far the cloth moves from plain skinning (mean, 99 %, most), stretch, and how much of it is more than 2 mm inside a body part (worst)"""
import sys, os, time, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../letadev/scripts'); import bpy, drape; from mathutils import Matrix
D, gar = sys.argv[1:3]; tee = gar == 'tee'; b = np.load(D + '/body.npz'); c = np.load(f'{D}/cut_{gar}.npz'); names = [str(x) for x in b['names']]; ibm, V, W = b['ibm'], b['V'], b['W']; X, F, w = c['X'], c['F'], c['w']; J = json.load(open(D + '/play.json')); jn = [n.replace('.', '') for n in J['names']]; PB = np.memmap(D + '/play.bin', '<f4').reshape(-1, len(jn), 4, 4); order = [jn.index(n) for n in names]; ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); y, ax = X[:, 1], np.abs(X[:, 0])
P = drape.body_parts(V, W, ibm, names, {'DEF-f_': 'DEF-hand', 'DEF-thumb': 'DEF-hand', 'DEF-toe': 'DEF-foot'}, only=['DEF-hips', 'DEF-thigh', 'DEF-spine', 'DEF-neck', 'DEF-shoulder', 'DEF-upper_arm', 'DEF-forearm', 'DEF-hand'] if tee else ['DEF-hips', 'DEF-spine001', 'DEF-thigh', 'DEF-shin', 'DEF-foot', 'DEF-hand'], detail=170)
# the shirt hangs from its collar and shoulders and leaves room for the trousers under its hem; the trousers hang from the waist, elastic holds the cuffs
if tee: pin = ss(y, 1.475, 1.53) * (1 - ss(ax, .10, .19)); gapm = [.022 if names[i][4:8] in ('hips', 'thig') else .004 for i, _, _ in P]; hold = np.ones(len(X)); reach = np.where(ax > .24, .02 + .05 * ss(ax, .24, .46), .015 + .16 * ss(y, 1.42, .86))
else: pin = ss(y, .985, 1.03); gapm = [.006] * len(P); hold = np.maximum(.8, 9 * (1 - ss(y, .118, .150))); reach = np.minimum(.012 + .10 * ss(y, .98, .62), .016 + .10 * ss(y, .12, .36))
bind = np.linalg.inv(ibm); UP = {'DEF-spine001': 'DEF-hips', 'DEF-spine002': 'DEF-spine001', 'DEF-spine003': 'DEF-spine002', 'DEF-neck': 'DEF-spine003', 'DEF-head': 'DEF-neck', 'DEF-shoulder': 'DEF-spine003', 'DEF-upper_arm': 'DEF-shoulder', 'DEF-forearm': 'DEF-upper_arm', 'DEF-hand': 'DEF-forearm', 'DEF-thigh': 'DEF-hips', 'DEF-shin': 'DEF-thigh', 'DEF-foot': 'DEF-shin', 'DEF-toe': 'DEF-foot'}
def parent(n):
    if n in UP: return UP[n]
    s = n[-1] if n[-1] in 'LR' else ''; q = n[:-1] if s else n
    if q in UP: return UP[q] if UP[q] in names else UP[q] + s
    if q[-2:] in ('02', '03'): return q[:-1] + str(int(q[-1]) - 1) + s
    return 'DEF-hand' + s if q.startswith(('DEF-f_', 'DEF-thumb')) else None
par = [names.index(parent(n)) if parent(n) else -1 for n in names]
def world(L):
    G = [None] * len(L)
    def f(i):
        if G[i] is None: G[i] = L[i] if par[i] < 0 else f(par[i]) @ L[i]
        return G[i]
    return np.stack([f(i) for i in range(len(L))])
def ease(A, B, n):                                                                                       # from the pose the clothes were cut on into the first pose, so nothing starts inside the body
    la, lb = [[G[i] if par[i] < 0 else np.linalg.inv(G[par[i]]) @ G[i] for i in range(len(G))] for G in (A, B)]; O = []
    for t in range(n):
        f = ss(t / (n - 1), 0, 1); L = []
        for a, e in zip(la, lb): m = np.eye(4); m[:3, :3] = np.array(Matrix(a[:3, :3]).to_quaternion().slerp(Matrix(e[:3, :3]).to_quaternion(), f).to_matrix()); m[:3, 3] = a[:3, 3] * (1 - f) + e[:3, 3] * f; L.append(m)
        O.append(world(L))
    return O
nz = np.nonzero(w.max(0) > 1e-4)[0]; Xh = np.c_[X, np.ones(len(X))]; skin = lambda S: sum(w[:, j, None] * (Xh @ S[j, :3].T) for j in nz)
for name in sys.argv[3:]:
    _, f0, n = next(e for e in J['eps'] if e[0] == name); G = np.array(PB[f0:f0 + n])[:, order].transpose(0, 1, 3, 2).astype(float); G0 = G[0].copy(); yaw = np.arctan2(*(G0[0] @ np.linalg.inv(bind[0]))[[0, 2], 2]); R = np.eye(4); R[0, 0] = R[2, 2] = np.cos(yaw); R[0, 2] = np.sin(yaw); R[2, 0] = -np.sin(yaw); st = np.stack([R @ m for m in bind]); st[:, :3, 3] += G0[0, :3, 3] - st[0, :3, 3]; ALL = ease(st, G0, 45) + [G0] * 8 + list(G); lead = 53
    C = drape.Cloth(X, F, pin, hold=hold, reach=reach, parts=P, margins=gapm, stretch=2e-7, bend=2e-5, density=.16, substeps=8, iterations=6, friction=.35, damp=.6, drag=1.1); S = np.stack(ALL) @ ibm; C.start(skin(S[0]), ALL[0]); E = np.zeros(len(C.m.edges) * 2, 'i4'); C.m.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); L0 = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); Y, mv, sr, dp = [], [], [], []; t0 = time.time()
    for f in range(len(ALL)):
        t = skin(S[f]); q = C.step(t, ALL[f]).copy()
        if f < lead: continue
        Y.append(q.astype('f4')); mv.append(np.linalg.norm(q - t, axis=1))
        if f % 6 == 0:
            sr.append(np.linalg.norm(q[E[:, 0]] - q[E[:, 1]], axis=1) / L0)
            for bn, p, fc in P: k = (np.c_[q, np.ones(len(X))] @ np.linalg.inv(ALL[f][bn]).T)[:, :3]; tt = p[fc]; nn = np.cross(tt[:, 1] - tt[:, 0], tt[:, 2] - tt[:, 0]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12; dp.append(np.minimum((k @ nn.T - np.einsum('ij,ij->i', nn, tt[:, 0])).max(1), 0))
    mv, sr, dp = np.stack(mv), np.stack(sr), np.concatenate(dp); np.savez(f'{D}/e_{name}_{gar}.npz', Y=np.stack(Y), G=G.astype('f4'), a=f0); print(name, gar, len(Y), 'frames', round((time.time() - t0) / len(ALL), 2), 's each | moved', mv.mean().round(3), np.percentile(mv, 99).round(3), mv.max().round(3), '| stretch', np.percentile(sr, [1, 50, 99]).round(2), '| inside', (dp < -.002).mean().round(5), dp.min().round(3), flush=True)
