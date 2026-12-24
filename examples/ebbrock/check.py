"""python3 check.py   Measures what the eye misses before the long render: loop seams, crate landing, foot sliding."""
from kit import *
import lift, seagate, diver
Q = lift.simulate(); xa = lift.R * math.cos(math.radians(lift.A0)); off = {}
for q in Q:
    r = math.radians(q['a']); off[q['f']] = (lift.R * math.cos(r) + q['ax'] + xa, lift.R * math.sin(r) + q['ay'] - lift.R * math.sin(math.radians(lift.A0)))
print('crate from wagon centre (cm):', {f: tuple(round(v * 100, 1) for v in off[f]) for f in (76, 79, 82, 84, 86, 88)})
def seam(S, keys): d = [max(abs(a[k] - b[k]) for k in keys) for a, b in zip(S, S[1:] + S[:1])]; return round(d[-1], 4), round(max(d[:-1]), 4)
print('lift seam vs largest step:', {k: seam(Q, [k]) for k in ('a', 'l', 'j', 'ax', 'ay')}); G = seagate.simulate(); print('gate seam vs largest step:', {k: seam(G, [k]) for k in ('x', 'c', 'l', 's')})
reset(64, 64, 1); A = diver.build(); diver.simulate(A); P = []
for f in range(diver.N): diver.frame(A, f); e = A['arm'].evaluated_get(bpy.context.evaluated_depsgraph_get()); P.append([((e.matrix_world @ e.pose.bones['DEF-toe.' + s].head).copy(), (e.matrix_world @ e.pose.bones['DEF-shin.' + s].tail).copy()) for s in 'LR'])
W = diver.PER / diver.N
for i, s in enumerate('LR'):
    D = [k for k in A['down'][i][:-1]]; print('foot', s, 'frames down', len(D), 'slide per frame (mm):', [round(abs(P[(k + 1) % diver.N][i][1].y - P[k][i][1].y - W) * 1000) for k in D], 'lowest toe (cm)', round(min(p[i][0].z for p in P) * 100, 1), 'largest ankle step (cm)', round(max((P[(k + 1) % 32][i][1] - P[k][i][1]).length for k in range(32)) * 100))
S = A['S']; print('pack/lamp swing', [round(max(x[k] for x in S) - min(x[k] for x in S), 3) for k in (0, 1)], 'seam', [round(abs(S[-1][k] - S[0][k]), 3) for k in (0, 1)], 'largest', [round(max(abs(a[k] - b[k]) for a, b in zip(S, S[1:])), 3) for k in (0, 1)])
