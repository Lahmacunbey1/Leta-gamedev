"""Boils simulated cloth down to something a phone can run: a few dozen shapes per garment and a small network that mixes them from the wearer's motion.
  python3 drape_learn.py SETUP.json OUT.bin
  python3 drape_learn.py --mirror PLAY BODY.npz OUT      the same play seen in a mirror: left and right change places. Twice the lessons for nothing, and no lean to one side; run drape_feel.mjs on it too and name it in SETUP as feel_mirror
SETUP: {glb, play, feel, hips, shapes, test: [episodes left out], garments: [{name, part, joints, cut: npz with X w (simulated) XF FF wF (drawn), sims: [npz with Y G a]}]}
Prints how far the result is from the simulation on play it never saw; without that number the network is a guess."""
import sys, os, json, gzip, struct, time, numpy as np; from multiprocessing import Pool
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix, diags
def four(w): q = -np.sort(-w, 1); w = np.maximum(0, w - q[:, 4:5]); return w / w.sum(1, keepdims=True)       # four bones a point: all lose what the fifth had, so nothing steps where one bone takes over from another
def even(w, F, X, wide):                                                                                 # bone weights spread over the cloth (wide: metres). Neighbours that follow different bones tear as soon as a shift is a little off; the shapes put back whatever the smoother skinning moves
    E = np.unique(np.sort(np.concatenate([F[:, [a, (a + 1) % 4]] for a in range(4)]), 1), axis=0); n = len(w); A = coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); A = diags(.5 / np.maximum(1, np.asarray(A.sum(1)).ravel())) @ A; w = w.astype(float)
    for _ in range(int(4 * (wide / np.median(np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1))) ** 2)): w = .5 * w + A @ w
    return four(w)
def mirror(play, body, out):                                                                            # bone matrices are column-major, as three.js writes them
    J = json.load(open(play + '.json')); nm = J['names']; san = lambda x: x.replace('.', ''); B = np.load(body); bn = [san(str(x)) for x in B['names']]; other = lambda x: x[:-1] + dict(L='R', R='L')[x[-1]] if x[-1] in 'LR' else x
    G = np.fromfile(play + '.bin', '<f4').reshape(-1, len(nm), 4, 4).transpose(0, 1, 3, 2).astype(float); O = G.copy(); M = np.diag([-1., 1, 1, 1]); ibm = {n: i for n, i in zip(bn, B['ibm'])}; at = {san(n): i for i, n in enumerate(nm)}
    for n, i in at.items():
        o = other(n)
        if n in ibm and o in ibm: O[:, i] = M @ G[:, at[o]] @ ibm[o] @ M @ np.linalg.inv(ibm[n])
    O.transpose(0, 1, 3, 2).astype('<f4').tofile(out + '.bin'); json.dump(J, open(out + '.json', 'w'))
def back(Y, G, X, w, ibm, j, N=None):                                                                    # the simulated cloth (N: and its normals), carried back to the pose it was cut in: what the shapes must add before skinning
    G = G[:, j].astype(float) @ ibm; Xh = np.c_[X, np.ones(len(X))]; O, Q = [], []
    for lo in range(0, len(Y), 50):
        M = np.einsum('vj,fjab->fvab', w, G[lo:lo + 50, :, :3], optimize=True); R = M[..., :3]; Rt = np.swapaxes(R, 2, 3); I = np.linalg.inv(Rt @ R + .02 * np.eye(3)); O.append((I @ (Rt @ (Y[lo:lo + 50] - np.einsum('fvab,vb->fva', M, Xh))[..., None]) * 1.02)[..., 0].astype('f4'))       # where skinning flattens the cloth (inside of an elbow) the way back is damped
        if N is not None: q = (I @ (Rt @ N[lo:lo + 50][..., None]))[..., 0]; Q.append((q / (np.linalg.norm(q, axis=2, keepdims=True) + 1e-9)).astype('f4'))
    return np.concatenate(O) if N is None else (np.concatenate(O), np.concatenate(Q))
def rest(sim, X, w, ibm, j): q = np.load(sim); return back(q['Y'], q['G'], X, w, ibm, j), int(q['a'])
def near(X, w, other=None): return np.c_[X, .06 * w] if other is None else np.c_[X * (-1, 1, 1), .06 * w[:, other]]       # neighbours belong to the same limb: the insides of two trouser legs touch and must not mix. other: seen in a mirror
def shapes(D, k, m, seed=0):                                                                           # the k shapes that say most, points weighted by the cloth they stand for
    r = np.random.default_rng(seed); A = D.reshape(len(D), -1) * np.repeat(np.sqrt(m), 3)[None].astype('f4'); Q = np.linalg.qr(A.T @ r.normal(size=(len(A), k + 12)).astype('f4'))[0]
    for _ in range(3): Q = np.linalg.qr(A.T @ np.linalg.qr(A @ Q)[0])[0]
    U, s, Vt = np.linalg.svd(A @ Q, full_matrices=False); B = (Vt @ Q.T)[:k]; return U[:, :k] * s[:k], B / np.repeat(np.sqrt(m), 3)[None], (s[:k] ** 2).sum() / (A ** 2).sum()
def glbN(b, g, first, n): a = g['accessors'][g['meshes'][0]['primitives'][0]['attributes']['NORMAL']]; v = g['bufferViews'][a['bufferView']]; o = 28 + struct.unpack('<I', b[12:16])[0] + v.get('byteOffset', 0) + a.get('byteOffset', 0) + first * 12; return np.frombuffer(b, '<f4', n * 3, o).reshape(-1, 3)
class Net:
    def __init__(n, sizes, seed=0): r = np.random.default_rng(seed); n.r = r; n.W = [r.normal(size=(b, a)).astype('f4') * np.sqrt((2 if i < len(sizes) - 2 else .3) / a).astype('f4') for i, (a, b) in enumerate(zip(sizes, sizes[1:]))]; n.b = [np.zeros(b, 'f4') for b in sizes[1:]]; n.s = [[np.zeros_like(p), np.zeros_like(p)] for p in n.W + n.b]; n.t = 0
    def run(n, x, keep=False):
        H = [x]
        for i, (W, b) in enumerate(zip(n.W, n.b)): x = x @ W.T + b; x = np.where(x > 0, x, .1 * x) if i < len(n.W) - 1 else x; H.append(x)
        return H if keep else x
    def learn(n, x, y, w, lr, decay):
        H = n.run(x, True); e = (H[-1] - y) * w; g = e / len(x); GW, Gb = [], []
        for i in range(len(n.W) - 1, -1, -1): GW.append(g.T @ H[i]); Gb.append(g.sum(0)); g = g @ n.W[i]; g = g * np.where(H[i] > 0, 1, .1).astype('f4') if i else g
        n.t += 1; P = n.W + n.b
        for j, (p, G) in enumerate(zip(P, GW[::-1] + Gb[::-1])): m, v = n.s[j]; m *= .9; m += .1 * G; v *= .999; v += .001 * G * G; p -= (lr * (m / (1 - .9 ** n.t)) / (np.sqrt(v / (1 - .999 ** n.t)) + 1e-8)).astype('f4'); p -= lr * decay * p if p.ndim > 1 else 0
        return float((e * e).sum(1).mean())
class Mix:                                                                                               # a straight line first, a small network for what the line can't say. Alone, a network learns the lessons by heart
    def __init__(m, X, Z, w, wide, epochs, bend=800.): A = np.c_[np.ones(len(X)), X].astype(float); m.S = np.linalg.solve(A.T @ A + bend * np.eye(A.shape[1]), A.T @ Z).astype('f4'); m.n, _ = train(X, Z - m.line(X), w, [X.shape[1], wide, Z.shape[1]], epochs)
    def line(m, X): return X @ m.S[1:] + m.S[0]
    def run(m, X): return m.line(X) + m.n.run(X)
def train(X, Z, w, sizes, epochs, seed=0, noise=.8):
    n = Net(sizes, seed); r = n.r; N = len(X); B = 192; T = epochs * (N // B); i = 0
    for e in range(epochs):
        o = r.permutation(N)
        for a in range(0, N - B + 1, B): q = o[a:a + B]; lr = 2.2e-3 * min(1, i / 300) * .5 * (1 + np.cos(np.pi * i / T)) + 1e-5; l = n.learn(X[q] + r.normal(size=(B, X.shape[1])).astype('f4') * noise, Z[q], w, lr, .02); i += 1
    return n, l
if __name__ == '__main__' and sys.argv[1] == '--mirror': mirror(*sys.argv[2:5])
elif __name__ == '__main__':
    S = json.load(open(sys.argv[1])); K = S['shapes']; b = open(S['glb'], 'rb').read(); glb = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); first = glb['meshes'][0]['extras']; J = json.load(open(S['play'] + '.json')); ep = {n: (a, c) for n, a, c in J['eps']}; body = np.load(S['body']); names = [str(x) for x in body['names']]; ibm = body['ibm']; other = [names.index(o_) if (o_ := x[:-1] + dict(L='R', R='L').get(x[-1], x[-1])) in names else i for i, x in enumerate(names)]; nz = lambda w: np.nonzero(w.max(0) > 1e-5)[0]; blob = b''; H = dict(hips=S['hips'], k=K + 1, garments=[]); P_, N_ = [], []; at = 0
    def put(a): global blob; o = len(blob); blob += np.asarray(a, '<f4').tobytes(); return o
    for g in S['garments']:
        t0 = time.time(); c = np.load(g['cut']); X, XF, FF = c['X'], c['XF'], c['FF']; wF = even(c['wF'], FF, XF, S.get('even', .035)); w = four(np.einsum('vn,vnj->vj', *(lambda d, k: ((lambda v: v / v.sum(1, keepdims=True))(1 / (d + 1e-5)), wF[k]))(*cKDTree(near(XF, c['wF'])).query(near(X, c['w']), 3)))); j = nz(np.r_[w, wF]); D, ix, who = [], [], []
        with Pool(S.get('cores', os.cpu_count())) as pool: done = pool.starmap(rest, [(s, X, w[:, j], ibm[j], j) for s in g['sims']])
        parts = [Dq for Dq, _ in done]
        for Dq, a in done: D.append(Dq); ix += list(range(a, a + len(Dq))); who += [next(n for n, (x, k) in ep.items() if x <= a < x + k)] * len(Dq)
        D = np.concatenate(D); ix = np.array(ix); who = np.array(who); held = np.isin(who, S['test']); q = X[c['F']]; ar = .5 * np.linalg.norm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]), axis=1); m = np.zeros(len(X)); [np.add.at(m, c['F'][:, k], ar / 4) for k in range(4)]; m = m / m.sum(); twin = 'feel_mirror' in S; src = np.zeros(len(D), int)
        if twin: d, k = cKDTree(near(X, c['w'], other)).query(near(X, c['w']), 4); v = np.exp(-(d / .008) ** 2) + 1e-9; v = (v / v.sum(1, keepdims=True)).astype('f4'); D = np.concatenate([D] + [np.einsum('vn,fvnc->fvc', v, D[i:i + 200][:, k]) * np.array((-1, 1, 1), 'f4') for i in range(0, len(D), 200)]); src = np.repeat((0, 1), len(ix)); ix = np.r_[ix, ix]; who = np.r_[who, who]; held = np.r_[held, held]
        mean = D.mean(0); D -= mean; Z, B, ex = shapes(D, K, m); B = B.reshape(K, -1, 3)
        print(g['name'], len(D), 'frames', len(X), 'points; the shapes hold', round(ex * 100, 1), '% of the movement', round(time.time() - t0), 's', flush=True)
        n = np.stack([np.fromfile(f"{q}.{g['name']}.bin", 'f4').reshape(sum(k for _, _, k in J['eps']), -1) for q in [S['feel']] + ([S['feel_mirror']] if twin else [])])[src, ix]; mu, sd = n.mean(0), n.std(0) + .02; f = np.clip((n - mu) / sd, -5, 5).astype('f4'); amp = Z.std(0); z = (Z / amp).astype('f4'); lw = (amp / np.sqrt((amp ** 2).sum())).astype('f4') ** .7
        if 'keep' in S: np.savez(f"{S['keep']}.{g['name']}.npz", f=f, z=z, amp=amp, lw=lw, who=who, ix=ix, src=src, held=held, B=B, m=m, mean=mean)
        wide, laps = S.get('wide', 96), S.get('epochs', 14); err = lambda net, q: np.sqrt(((D[q] - np.einsum('fk,kvc->fvc', net.run(f[q]) * amp, B)) ** 2).sum(2) @ m)
        if held.any() and S.get('check', True):
            net = Mix(f[~held], z[~held], lw, wide, laps); q = np.nonzero(held)[0][::3]; p = np.nonzero(~held)[0][::9]; still = np.sqrt((D[q] ** 2).sum(2) @ m); own = np.sqrt(((D[q] - np.einsum('fk,kvc->fvc', Z[q], B)) ** 2).sum(2) @ m); e = err(net, q); print('  off the simulation, mm: seen', round(err(net, p).mean() * 1e3, 1), ' never seen', round(e.mean() * 1e3, 1), 'p95', round(np.percentile(e, 95) * 1e3, 1), '| shapes alone', round(own.mean() * 1e3, 1), '| no cloth motion at all', round(still.mean() * 1e3, 1), '|', {k: round(e[who[q] == k].mean() * 1e3, 1) for k in S['test']}, round(time.time() - t0), 's', flush=True)
        net = Mix(f, z, lw, wide, laps); line = np.c_[np.zeros(f.shape[1]), net.S[1:]].T; line0 = np.r_[0., net.S[0]]; net = net.n
        # to the drawn mesh: every fine point follows the simulated ones around it; its normal follows too
        d, k = cKDTree(near(X, c['w'])).query(near(XF, c['wF']), 7); h = np.median(cKDTree(X).query(X, 2)[0][:, 1]); v = np.exp(-(d / (.62 * h)) ** 2) + 1e-9; v /= v.sum(1, keepdims=True); up = lambda A: np.einsum('vn,vnc->vc', v, A[k]); 
        def nrm(Y): q = Y[FF]; n = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); N = np.zeros_like(Y); [np.add.at(N, FF[:, k], n) for k in range(4)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
        # … but it is the posed cloth that is refined, not the shift: the fine points have weights of their own, and a shift made for the neighbours' weights crumples where limbs meet
        r = np.random.default_rng(1); own = np.nonzero(src == 0)[0]; pick = np.sort(r.choice(own, min(len(own), S.get('fine', 900)), replace=False)); starts = np.cumsum([0] + [len(q_) for q_ in parts]); DF, NF = np.empty((2, len(pick), len(XF), 3), 'f4')
        for si, s_ in enumerate(g['sims']):
            t = np.nonzero((pick >= starts[si]) & (pick < starts[si + 1]))[0]
            if len(t): q_ = np.load(s_); fr = pick[t] - starts[si]; Yp = np.stack([up(y) for y in q_['Y'][fr]]); DF[t], NF[t] = back(Yp, q_['G'][fr], XF, wF[:, j], ibm[j], j, np.stack([nrm(y) for y in Yp]))
        zz = z[pick]
        if twin: d2, k2 = cKDTree(near(XF, c['wF'], other)).query(near(XF, c['wF']), 4); v2 = np.exp(-(d2 / (.4 * h)) ** 2) + 1e-9; v2 = (v2 / v2.sum(1, keepdims=True)).astype('f4'); DF, NF = [np.concatenate([Q_] + [np.einsum('vn,fvnc->fvc', v2, Q_[i:i + 100][:, k2]) * np.array((-1, 1, 1), 'f4') for i in range(0, len(Q_), 100)]) for Q_ in (DF, NF)]; zz = np.r_[zz, z[pick + len(own)]]
        A = np.c_[np.ones(len(zz)), zz]; BF = np.linalg.solve(A.T @ A + 2 * np.diag([0] + [1] * K), A.T @ DF.reshape(len(zz), -1)).reshape(K + 1, -1, 3); mF, BF = BF[0], BF[1:]
        n0 = nrm(XF); NN = NF - n0; So = np.linalg.solve(A.T @ A + 4 * np.diag([0] + [1] * K), A.T @ NN.reshape(len(NN), -1)).reshape(K + 1, -1, 3); sgn = np.sign((n0 * glbN(b, glb, first[g['part']], len(XF))).sum(1)).mean(); So *= 1 if sgn > 0 else -1; print('  normals agree', round(sgn, 2))
        o = np.argsort(-wF, 1)[:, :4]; at4 = {n_: glb['accessors'][glb['meshes'][0]['primitives'][0]['attributes'][n_]] for n_ in ('JOINTS_0', 'WEIGHTS_0')}
        for n_, a_ in at4.items(): v_ = glb['bufferViews'][a_['bufferView']]; dt, sz = {5121: ('u1', 1), 5123: ('<u2', 2), 5126: ('<f4', 4)}[a_['componentType']]; assert 'byteStride' not in v_ or v_['byteStride'] == 4 * sz; q_ = (o if n_ == 'JOINTS_0' else np.take_along_axis(wF, o, 1)).astype(dt).tobytes(); w0 = 28 + struct.unpack('<I', b[12:16])[0] + v_.get('byteOffset', 0) + a_.get('byteOffset', 0) + first[g['part']] * 4 * sz; b = b[:w0] + q_ + b[w0 + len(q_):]
        W = [np.concatenate([np.zeros((1, wide), 'f4'), net.W[-1]]) if i == len(net.W) - 1 else x for i, x in enumerate(net.W)]; bi = [np.concatenate([[1.], x]) if i == len(net.W) - 1 else x for i, x in enumerate(net.b)]; Pk = np.concatenate([mF[None], BF]); sp = np.abs(Pk).reshape(K + 1, -1).max(1) / 127; sn = np.maximum(np.abs(So).reshape(K + 1, -1), 0).max(1) / 127; sn = np.minimum(sn, 1.6 / 127)
        P_.append(np.clip(np.round(Pk / sp[:, None, None]), -127, 127)); N_.append(np.clip(np.round(So / sn[:, None, None]), -127, 127)); H['garments'].append(dict(name=g['name'], joints=g['joints'], first=first[g['part']], count=len(XF), at=at, k=K + 1, **{'in': f.shape[1]}, mean=put(mu), std=put(sd), layers=[[put(np.concatenate([w_.ravel(), b_])), *w_.shape] for w_, b_ in zip(W, bi)], line=[put(np.concatenate([line.ravel(), line0])), K + 1, f.shape[1]], sp=sp.tolist(), sn=sn.tolist(), amp=[0.] + [float(np.sqrt((b_ ** 2).sum(1) @ m)) for b_ in B * amp[:, None, None]])); at += len(XF)
    Wd = 1024; h = -(-at // Wd); px = np.full((2 * (K + 1), h * Wd, 4), 128, 'u1')
    for i, A in enumerate((P_, N_)): px[i::2, :at, :3] = np.concatenate(A, 1) + 128
    H.update(w=Wd, h=h, shapes=len(blob)); js = json.dumps(H, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(S.get('glb_out', S['glb']), 'wb').write(b); open(sys.argv[2], 'wb').write(gzip.compress(struct.pack('<I', len(js)) + js + blob + px[..., :3].transpose(0, 2, 1).tobytes(), 9, mtime=0)); print(sys.argv[2], round(os.path.getsize(sys.argv[2]) / 1e6, 1), 'MB')      # x, y and z apart: packs a quarter tighter
