"""python3 mocap.py BASE.glb MOVES.json OUT.glb [CACHE]     real motion capture -> clips of your own character
Reads CMU recordings (BVH, free for research and commercial projects), moves them onto the DEF- skeleton of human_parkour.glb and appends them to the glb.
MOVES.json = [{ "name": "M_Run", "file": "127_08", "from": 40, "to": 120, "fps": 120, "loop": true }, …]
  file     subject_trial of the CMU archive, fetched once from the BVH mirror into CACHE
  fps      the real frame rate. BVH headers of this archive all say 120, many recordings are 60. A body in the air must fall with 9.81 m/s²: every flight prints what its frames say
  loop     one cycle; what is left between its last and first frame is spread over the cycle, it stays on the spot (character.js measures its speed)
  flight   [a, b] frames without ground contact: the arc g/2 (t-a)(b-t) is taken out, the game puts its own arc back in, so the clip fits any height and length
  heading  "travel" (default) | "back": which way the runner looks at the start, seen from the direction of travel      reverse: a back flip played backwards is a front flip      mirror: swap left and right
  settle   "landing": the body faces the way it flies when the feet arrive, not only at the end of the clip (side flips)
Every clip that isn't a loop carries root.position (0, up, forward) in metres: rootMotion in character.js. Extras per clip: flight and contacts in seconds."""
import sys, os, json, struct, urllib.request, numpy as np
MIRROR = 'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/%03d/%s.bvh'; UNIT = .056444; G = 9.81; RATE = 60
# ---- rotations
def axis(a, d): d = np.radians(d); c, s, o, z = np.cos(d), np.sin(d), np.ones_like(d), np.zeros_like(d); return np.moveaxis(np.array({'X': [[o, z, z], [z, c, -s], [z, s, c]], 'Y': [[c, z, s], [z, o, z], [-s, z, c]], 'Z': [[c, -s, z], [s, c, z], [z, z, o]]}[a]), -1, 0)
def q2m(q): x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.moveaxis(np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]), (0, 1), (-2, -1))
def m2q(m):
    m = np.asarray(m); t = np.stack([1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2], 1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]], -1); k = t.argmax(-1); s = m + np.swapaxes(m, -1, -2); d = m - np.swapaxes(m, -1, -2)
    c = np.stack([np.stack([t[..., 0], s[..., 0, 1], s[..., 0, 2], d[..., 2, 1]], -1), np.stack([s[..., 0, 1], t[..., 1], s[..., 1, 2], d[..., 0, 2]], -1), np.stack([s[..., 0, 2], s[..., 1, 2], t[..., 2], d[..., 1, 0]], -1), np.stack([d[..., 2, 1], d[..., 0, 2], d[..., 1, 0], t[..., 3]], -1)], -2); q = np.take_along_axis(c, k[..., None, None], -2)[..., 0, :]; return q / np.linalg.norm(q, axis=-1, keepdims=True)
def between(a, b): a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def even(q): q = q.copy(); s = np.sign((q[1:] * q[:-1]).sum(-1)); s[s == 0] = 1; q[1:] *= np.cumprod(s, 0)[..., None]; return q
def smooth(x, s): r = int(3 * s + 1); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); p = np.concatenate([np.repeat(x[:1], r, 0), x, np.repeat(x[-1:], r, 0)]); return np.apply_along_axis(lambda c: np.convolve(c, k, 'valid'), 0, p)
# ---- the recording
def bvh(f):
    head, body = open(f).read().split('MOTION'); J, st, cur = [], [], -1
    for w in map(str.split, head.splitlines()):
        if not w: continue
        if w[0] in ('ROOT', 'JOINT', 'End'): J.append(dict(n=w[1] if w[0] != 'End' else J[cur]['n'] + '_end', p=st[-1] if st else -1, c=[])); cur = len(J) - 1
        elif w[0] == '{': st.append(cur)
        elif w[0] == '}': st.pop(); cur = st[-1] if st else -1
        elif w[0] == 'OFFSET': J[cur]['o'] = np.array([float(x) for x in w[1:4]])
        elif w[0] == 'CHANNELS': J[cur]['c'] = w[2:]
    M = np.array([[float(x) for x in l.split()] for l in body.strip().splitlines()[2:]]); n = len(M); k = 0; P, R = [], []
    for j in J:
        r = np.repeat(np.eye(3)[None], n, 0); o = np.repeat(j['o'][None], n, 0).copy()
        for c in j['c']:
            if c.endswith('position'): o[:, 'XYZ'.index(c[0])] = M[:, k] if j['p'] < 0 else o[:, 'XYZ'.index(c[0])] + M[:, k]
            else: r = r @ axis(c[0], M[:, k])
            k += 1
        if j['p'] < 0: R.append(r); P.append(o)
        else: R.append(R[j['p']] @ r); P.append(P[j['p']] + np.einsum('nij,nj->ni', R[j['p']], o))
    nm = [j['n'] for j in J]; return nm, np.array(P) * UNIT, np.array(R)                                  # frame 0 of these files is a T-pose: the reference
SEG = [('Hips', 'Spine1', .45, .5), ('Neck1', 'Head_end', .08, .5)] + [(s + a, s + b, m, k) for s in ('Left', 'Right') for a, b, m, k in (('UpLeg', 'Leg', .12, .43), ('Leg', 'Foot', .047, .43), ('Foot', 'ToeBase', .013, .5), ('Arm', 'ForeArm', .027, .44), ('ForeArm', 'Hand', .022, .5))]
def com(nm, P): return sum(m * (P[nm.index(a)] * (1 - k) + P[nm.index(b)] * k) for a, b, m, k in SEG) / sum(s[2] for s in SEG)
# ---- the glb
def read(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), bytearray(b[28 + n:])
def values(g, B, i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; w = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); t = {5126: 'f4', 5123: 'u2', 5121: 'u1', 5122: 'i2', 5120: 'i1'}[a['componentType']]; x = np.frombuffer(bytes(B[o:o + a['count'] * w * np.dtype(t).itemsize]), t).reshape(-1, w).astype(float); return x / {'i2': 32767., 'u2': 65535., 'i1': 127., 'u1': 255.}[t] if a.get('normalized') else x
def add(g, B, x, kind):
    x = np.asarray(x, 'f4'); B += b'\0' * (-len(B) % 4); g['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes)); B += x.tobytes(); a = dict(bufferView=len(g['bufferViews']) - 1, componentType=5126, count=len(x), type=kind)
    if kind == 'SCALAR': a.update(min=[float(x.min())], max=[float(x.max())])
    g['accessors'].append(a); return len(g['accessors']) - 1
PAIR = {'DEF-hips': 'Hips', 'DEF-spine.001': 'LowerBack', 'DEF-spine.002': 'Spine', 'DEF-spine.003': 'Spine1', 'DEF-neck': 'Neck', 'DEF-head': 'Head'}
for a, s in (('L', 'Left'), ('R', 'Right')): PAIR.update({f'DEF-shoulder.{a}': s + 'Shoulder', f'DEF-upper_arm.{a}': s + 'Arm', f'DEF-forearm.{a}': s + 'ForeArm', f'DEF-hand.{a}': s + 'Hand', f'DEF-thigh.{a}': s + 'UpLeg', f'DEF-shin.{a}': s + 'Leg', f'DEF-foot.{a}': s + 'Foot', f'DEF-toe.{a}': s + 'ToeBase'})
NEXT = {'Arm': 'ForeArm', 'ForeArm': 'Hand', 'UpLeg': 'Leg', 'Leg': 'Foot'}; KID = {'upper_arm': 'forearm', 'forearm': 'hand', 'thigh': 'shin', 'shin': 'foot'}
class Rig:
    def __init__(s, g):
        N = g['nodes']; s.N = N; s.id = {n.get('name'): i for i, n in enumerate(N)}; s.par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; s.T = [np.array(n.get('translation', [0, 0, 0]), float) for n in N]; s.Q = [np.array(n.get('rotation', [0, 0, 0, 1]), float) for n in N]; s.W = {}; s.X = {}
        def go(i): p = s.par.get(i); R, x = (np.eye(3), np.zeros(3)) if p is None else go(p) if p not in s.W else (s.W[p], s.X[p]); s.W[i] = R @ q2m(s.Q[i]); s.X[i] = x + R @ s.T[i]; return s.W[i], s.X[i]
        for i in range(len(N)): go(i) if i not in s.W else 0
        s.order = sorted((s.id[b] for b in PAIR), key=s.depth); s.leg = np.linalg.norm(s.T[s.id['DEF-shin.L']]) + np.linalg.norm(s.T[s.id['DEF-foot.L']])
    def depth(s, i):
        d = 0
        while i in s.par: i = s.par[i]; d += 1
        return d
    def solve(s, D, hips):                                                                                # D: world turn of every source joint since the T-pose
        W, L, X = {}, {}, {}; n = len(hips)
        for i in s.order:
            b = s.N[i]['name']; p = s.par[i]; W[i] = D[PAIR[b]] @ (s.A[b] @ s.W[i]); C = [p]
            while C[-1] not in W and C[-1] in s.par and C[-1] not in s.order: C.append(s.par[C[-1]])
            Rp = W[p] if p in W else np.repeat(s.W[p][None], n, 0); L[b] = np.swapaxes(Rp, 1, 2) @ W[i]; X[i] = hips if b == 'DEF-hips' else X[p] + np.einsum('nij,j->ni', Rp, s.T[i])
        return L, {s.N[i]['name']: X[i] for i in X}
def clip(rig, nm, P, R, m):
    ix = nm.index; a, b = m.get('from', 1), m.get('to', P.shape[1] - 1); fps = m['fps']; Y = P[:, :, 1]
    if m.get('mirror'):
        F = np.diag([-1., 1, 1]); sw = [ix(n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right') if n[:2] not in ('LH', 'RH', 'LT', 'RT') else {'L': 'R', 'R': 'L'}[n[0]] + n[1:]) for n in nm]; P = (P @ F)[sw]; R = (F @ R @ F)[sw]
    c = com(nm, P); trav = c[b] - c[a]; trav[1] = 0; yaw = np.arctan2(trav[0], trav[2]) if np.linalg.norm(trav) > .5 and not m.get('look') else 0
    if m.get('look') or np.linalg.norm(trav) <= .5: f = R[ix('Hips'), a] @ R[ix('Hips'), 0].T @ np.array([0, 0, 1.]); yaw = np.arctan2(f[0], f[2])
    if m.get('heading') == 'back': yaw += np.pi
    yaw += np.radians(m.get('turn', 0)); Z = axis('Y', np.array([-np.degrees(yaw)]))[0]; ref = R[:, 0]; fr = np.arange(a, b + 1)
    if m.get('reverse'): fr = fr[::-1]
    # the T-pose of the recording and the bind pose of the rig, limb by limb
    if not hasattr(rig, 'A'):
        rig.A = {}
        for t, s_ in PAIR.items():
            k = t[4:].split('.')[0]
            if k in KID: i = rig.id[t]; j = rig.id[t.replace(k, KID[k])]; side = s_[:4] if s_[0] == 'L' else s_[:5]; u = P[ix(side + NEXT[s_[len(side):]]), 0] - P[ix(s_), 0]; u = u if not m.get('mirror') else u; rig.A[t] = between(rig.X[j] - rig.X[i], u)
            else: rig.A[t] = np.eye(3)
    D = {n: Z @ R[ix(n), fr] @ ref[ix(n)].T for n in set(PAIR.values())}; k = rig.leg / (np.linalg.norm(P[ix('LeftLeg'), 0] - P[ix('LeftUpLeg'), 0]) + np.linalg.norm(P[ix('LeftFoot'), 0] - P[ix('LeftLeg'), 0])); o = [c[fr[0]][0], 0, c[fr[0]][2]]; hip = (P[ix('Hips'), fr] - o) @ Z.T * k; cc = (c[fr] - o) @ Z.T * k
    hip = hip + D['Hips'] @ (rig.X[rig.id['DEF-hips']] - (rig.X[rig.id['DEF-thigh.L']] + rig.X[rig.id['DEF-thigh.R']]) / 2 - k * (P[ix('Hips'), 0] - (P[ix('LeftUpLeg'), 0] + P[ix('RightUpLeg'), 0]) / 2)) # the two hip centres don't sit at the same place in the pelvis
    t = np.arange(len(fr)) / fps; ta = tb = None
    if 'flight' in m: fa, fb = [(x - a if not m.get('reverse') else b - x) / fps for x in m['flight']]; ta, tb = min(fa, fb), max(fa, fb)
    # to 60 frames a second, slightly smoothed: the markers tremble
    q = {n: m2q(D[n]) for n in D}; T = np.arange(0, t[-1] + 1e-6, 1 / RATE); s = m.get('smooth', .9) * fps / RATE; res = lambda x: np.stack([np.interp(T, t, y) for y in smooth(x, s).T], 1); D = {n: q2m((lambda z: z / np.linalg.norm(z, axis=1, keepdims=True))(res(even(q[n])))) for n in q}; hip, cc = res(hip), res(cc)
    arc = np.where((T > ta) & (T < tb), G / 2 * (T - ta) * (tb - T), 0) * k if ta is not None else np.zeros(len(T))
    if m.get('loop'): v = (cc[-1, 2] - cc[0, 2]) / T[-1]; fwd = v * T
    else: fwd = smooth(cc[:, 2:3], .10 * RATE)[:, 0]; fwd = fwd - fwd[0]
    if ta is not None and not m.get('loop'): i, j = np.searchsorted(T, (ta, tb)); j = min(j, len(T) - 1); fwd[i:j + 1] = cc[i, 2] - cc[0, 2] + (cc[j, 2] - cc[i, 2]) * (T[i:j + 1] - T[i]) / (T[j] - T[i]); fwd = smooth(fwd[:, None], 1.5)[:, 0]
    body = hip.copy(); body[:, 1] -= arc; body[:, 2] -= fwd; side = smooth(cc[:, :1], .25 * RATE)[:, 0]; body[:, 0] -= side
    if ta is not None:                                                                                    # nobody jumps perfectly straight: what the body turned by the end is taken back on the way
        x = D['Hips'][:, :, 0]; yw = lambda i: np.arctan2(-x[i, 2], x[i, 0]); end = j if m.get('settle') == 'landing' else len(T) - 1; w = np.clip((T - ta) / (T[end] - ta), 0, 1); w = w * w * (3 - 2 * w); y0 = yw(0); dy = np.arctan2(np.sin(yw(end) - y0), np.cos(yw(end) - y0)); Y_ = axis('Y', -np.degrees(y0 + dy * w)); D = {n: Y_ @ D[n] for n in D}; body = np.einsum('nij,nj->ni', Y_, body)
    L, X = rig.solve(D, body)
    low = np.min([X[f'DEF-{b_}.{s_}'][:, 1] - rig.X[rig.id[f'DEF-{b_}.{s_}']][1] for b_ in ('foot', 'toe') for s_ in 'LR'], 0); ground = np.ones(len(T), bool) if ta is None else (T < ta) | (T > tb); fix = np.percentile(low[ground], 25 if m.get('loop') else 20); body[:, 1] -= fix
    if m.get('loop'):                                                                                      # close the cycle
        n = len(T) - 1; f = lambda i: np.concatenate([m2q(L[b_][i]) * np.sign((m2q(L[b_][i]) * m2q(L[b_][0])).sum()) for b_ in L]); w = (np.arange(n + 1) / n)[:, None]
        e = body[-1] - body[0]; body = body - e * w; print('   loop error: hips %.3f m' % np.linalg.norm(e), end=' '); worst = 0
        for b_ in L: q_ = even(m2q(L[b_])); q0 = q_[0] * np.sign((q_[0] * q_[-1]).sum()); worst = max(worst, 2 * np.degrees(np.arccos(min(1, abs((q0 * q_[-1]).sum()))))); d = (q0 - q_[-1]); q_ = q_ + d * w; q_ = q_ * 1.; L[b_] = q2m(q_ / np.linalg.norm(q_, axis=1, keepdims=True))
        print('worst joint %.1f deg, %.2f m/s, %.2f cycles/s' % (worst, v, 1 / T[-1]))
    return T, L, body, fwd, (ta, tb), k
def main():
    base, moves, out = sys.argv[1:4]; cache = sys.argv[4] if len(sys.argv) > 4 else '.'; g, B = read(base); rig = Rig(g); H = {c['target']['node']: g['animations'][0]['samplers'][c['sampler']]['output'] for c in g['animations'][0]['channels'] if c['target']['path'] == 'rotation' and 'f_' in g['nodes'][c['target']['node']]['name'] or 'thumb' in g['nodes'][c['target']['node']]['name']}
    hipn = rig.id['DEF-hips']; Rr = rig.W[rig.par[hipn]]; xr = rig.X[rig.par[hipn]]; fingers = {n: values(g, B, a)[0] for n, a in H.items() if len(values(g, B, a)[0]) == 4}
    names = {m['name'] for m in json.load(open(moves))}; g['animations'] = [a for a in g['animations'] if a['name'] not in names]
    for m in json.load(open(moves)):
        f = os.path.join(cache, m['file'] + '.bvh')
        if not os.path.exists(f): urllib.request.urlretrieve(MIRROR % (int(m['file'].split('_')[0]), m['file']), f)
        nm, P, R = bvh(f); print(m['name'], m['file']); T, L, body, fwd, fl, k = clip(rig, nm, P, R, m); an = dict(name=m['name'], channels=[], samplers=[], extras=dict(flight=[None if x is None else round(float(x), 4) for x in fl], source='CMU ' + m['file']))
        if fl[0] is not None: c_ = com(nm, P)[slice(*m['flight']), 1]; n_ = np.arange(len(c_)) / m['fps']; print('   flight %.3f s, falls with %.1f m/s² (9.81 if fps is right), travel %.2f m, length %.2f s' % (fl[1] - fl[0], -2 * np.polyfit(n_, c_, 2)[0], fwd[-1], T[-1]))
        ti = add(g, B, T[:, None], 'SCALAR'); t2 = add(g, B, [[0.], [T[-1]]], 'SCALAR')
        def ch(node, path, x, kind, tt=ti): an['samplers'].append(dict(input=tt, output=add(g, B, x, kind), interpolation='LINEAR')); an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=node, path=path)))
        if not m.get('loop'): ch(rig.par[hipn], 'translation', np.stack([0 * fwd, 0 * fwd, fwd], 1), 'VEC3')
        ch(hipn, 'translation', (body - xr) @ Rr, 'VEC3')
        for b_ in L: ch(rig.id[b_], 'rotation', even(m2q(L[b_])), 'VEC4')
        for n, v in fingers.items(): ch(n, 'rotation', [v, v], 'VEC4', t2)
        g['animations'].append(an)
    g['buffers'][0]['byteLength'] = len(B); js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); B += b'\0' * (-len(B) % 4); open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(B)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)); print('bytes', os.path.getsize(out))
if __name__ == '__main__': main()
