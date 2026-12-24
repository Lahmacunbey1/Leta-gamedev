"""python3 world.py OUT [bake size, samples]     builds the quarter: city.bin + city.json (mesh, colliders), light.jpg (r: sun, g: sky light), detail textures, sky.jpg
Axes are three.js axes: x left of the runner, y up, z forward. Every quad is planar and knows where its light lives in the atlas."""
import sys, os, json, math, random, numpy as np
from PIL import Image
OUT = sys.argv[1]; LM = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 48; os.makedirs(OUT, exist_ok=True); random.seed(11); rnd = random.uniform; GY = -14.
SUN = np.array([-.55, .74, -.38]); SUN /= np.linalg.norm(SUN)
LAYER = dict(roof=0, wall=1, brick=2, plain=3, wood=4, window=5)
MAT = dict(roof=('roof', (1, 1, 1)), white=('wall', (1.1, 1.06, .98)), slab=('wall', (.86, .84, .80)), brick=('brick', (1, 1, 1)), brick2=('brick', (1.25, 1.7, 1.9)), brick3=('brick', (.72, .74, .85)), steel=('plain', (.40, .42, .43)), rust=('plain', (.36, .15, .075)), tar=('plain', (.075, .078, .083)), wood=('wood', (1, 1, 1)), teal=('plain', (.035, .27, .28)), yellow=('plain', (.80, .45, .05)), paint=('plain', (.78, .76, .70)), glass=('plain', (.07, .10, .12)), street=('plain', (.16, .16, .165)), win=('window', (1, 1, 1)), leafA=('plain', (.58, .23, .03)), leafB=('plain', (.68, .38, .05)), land=('plain', (.13, .16, .07)))
Q = []; BOX = []                                                                                        # quads: p0, edge u, edge v, material, light density, uv offset
def quad(p, u, v, m, d, hidden=False): p, u, v = (np.array(a, float) for a in (p, u, v)); Q.append(dict(p=p, u=u, v=v, m=m, d=d, lu=np.linalg.norm(u), lv=np.linalg.norm(v))); return Q[-1]
def box(x0, x1, y0, y1, z0, z1, m, top=None, d=14, solid=False, low=False, bottom=False, name=None):
    top = top or m; t = quad((x0, y1, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), top, d)
    cut = [(y1 - 3.6, y1, d * .6), (y0, y1 - 3.6, 2.5)] if low and y1 - y0 > 4 else [(y0, y1, d if not low else 2.5)]
    sides = []
    for a, b, k in cut:
        h = b - a; sides.append([quad((x0, a, z1), (x1 - x0, 0, 0), (0, h, 0), m, k), quad((x1, a, z0), (x0 - x1, 0, 0), (0, h, 0), m, k), quad((x1, a, z1), (0, 0, z0 - z1), (0, h, 0), m, k), quad((x0, a, z0), (0, 0, z1 - z0), (0, h, 0), m, k)])
    if bottom: quad((x0, y0, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), m, 4)
    if solid: BOX.append(dict(n=name or m, x0=x0, x1=x1, y0=y0, y1=y1, z0=z0, z1=z1))
    return t, sides
def cyl(x, y, z, r, h, m, r2=None, n=20, d=8, cap=True):
    r2 = r if r2 is None else r2; A = [2 * math.pi * i / n for i in range(n + 1)]
    for a, b in zip(A, A[1:]):
        p = np.array([x + r * math.cos(b), y, z + r * math.sin(b)]); u = np.array([x + r * math.cos(a), y, z + r * math.sin(a)]) - p; v = np.array([x + r2 * math.cos(b), y + h, z + r2 * math.sin(b)]) - p; q = quad(p, u, v, m, d); q['q'] = np.array([x + r2 * math.cos(a), y + h, z + r2 * math.sin(a)]); q['n2'] = [(math.cos(k), (r - r2) / h, math.sin(k)) for k in (b, a, a, b)]; q['off'] = (x + r * -b, 0)
def bar(a, b, r, m):                                                                                    # a thin pipe: four faces
    a, b = np.array(a, float), np.array(b, float); t = b - a; t /= np.linalg.norm(t); s = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); w = np.cross(s, t)
    for k in range(4): c0, c1 = [(math.cos(e) * s + math.sin(e) * w) * r * 1.3 for e in (k * math.pi / 2, (k + 1) * math.pi / 2)]; quad(a + c1, c0 - c1, b - a, m, 5)
def decal(q, a, b, c, d, m, lift=.004):                                                                 # a flat four-corner patch on a quad, in metres along its edges; borrows the quad's light
    q.setdefault('dec', []).append(([a, b, c, d], m, lift))
# ---- the roofs: x0, x1, z0, z1, height, wall, what the long sides carry
ROOF = dict(A=(-5, 6, -9, 8, 0, 'brick', 'E'), B=(-6, 5, 8, 21.4, -1.7, 'brick2', ''), C=(-4.5, 7, 24, 33, -1.7, 'brick', 'W'), D=(-7, 6, 44, 72, -2.6, 'brick2', ''), F=(-5, 8, 75.2, 90, -1.2, 'brick3', ''),
  E1=(9, 20, -8, 6, -1, 'brick3', ''), E2=(8.4, 18, 9, 20, .7, 'slab', ''), E3=(10, 22, 23, 37, -2.4, 'brick', 'E'), E4=(9, 19, 40, 53, -.9, 'brick2', ''), E5=(9, 21, 56, 70, -3.6, 'brick', ''), E6=(11, 23, 73, 88, -2.1, 'slab', ''),
  W1=(-19, -8.2, -6, 9, .9, 'brick2', ''), W2=(-18, -9, 12, 24, -1.2, 'brick', ''), W3=(-20, -7.6, 27, 42, -2.9, 'brick3', 'W'), W4=(-18, -10, 45, 58, -.5, 'slab', ''), W5=(-21, -10, 61, 73, -2.6, 'brick', ''), W6=(-19, -8, 76, 91, -3.5, 'brick2', ''),
  X1=(21.4, 32, 8, 21, -.6, 'brick2', 'E'), X2=(25, 36, 24, 38, -1.6, 'brick3', ''), X3=(22, 33, 41, 55, -2.2, 'brick', 'E'), Y1=(-32, -21, 8, 22, -.4, 'brick', 'W'), Y2=(-34, -23, 25, 40, -1.8, 'slab', 'W'), Y3=(-31, -21, 43, 57, -1.4, 'brick2', ''))
TOP = {}
for n, (x0, x1, z0, z1, y, w, par) in ROOF.items():
    t, s = box(x0, x1, GY, y, z0, z1, w, 'roof', 18, True, True, name='roof' + n); TOP[n] = t; BOX[-1]['y0'] = GY
    for f in s[1] if len(s) > 1 else []:                                                                # windows below the cornice
        L = f['lu']; H = f['lv']
        for k in range(int((L - 1) / 2.5)):
            for r in range(int(H / 3)): a = .5 + (L - int((L - 1) / 2.5) * 2.5) / 2 + k * 2.5 + .1; b = H - 2.2 - r * 3; b > .2 and decal(f, (a, b), (a + 1.3, b), (a + 1.3, b + 1.8), (a, b + 1.8), 'win')
    for a in (y - .42,): box(x0 - .1, x1 + .1, a, a + .26, z0 - .1, z1 + .1, 'slab', d=6)
    e = .3
    for c in ((x0, x1, z0, z0 + e), (x0, x1, z1 - e, z1), (x0, x0 + e, z0 + e, z1 - e), (x1 - e, x1, z0 + e, z1 - e)): box(c[0], c[1], y, y + .035, c[2], c[3], 'slab', d=14)
    for k in par: xx = x1 - .3 if k == 'E' else x0; box(xx, xx + .3, y, y + .82, z0, z1, w, solid=True, name='ledge'); box(xx - .06, xx + .36, y + .82, y + .92, z0, z1, 'slab', solid=True, name='ledge')
Y = lambda n: ROOF[n][4]
def wall(n, x0, x1, z0, z1, h, m='white', base=0.): y = Y(n) + base; r = box(x0, x1, y, y + h, z0, z1, m, solid=True, name='block'); return r
def cap(x0, x1, y, z0, z1): box(x0 - .07, x1 + .07, y, y + .09, z0 - .07, z1 + .07, 'slab', solid=True, name='cap')
def shed(n, x0, x1, z0, z1, h, m='brick', side='S'):
    y = Y(n); _, s = box(x0, x1, y, y + h, z0, z1, m, 'roof', solid=True, name='shed'); cap(x0, x1, y + h, z0, z1); f = s[0][dict(N=0, S=1, E=2, W=3)[side]]; c = f['lu'] / 2; decal(f, (c - .48, 0), (c + .48, 0), (c + .48, 2.05), (c - .48, 2.05), 'tar'); decal(f, (c - .4, .08), (c + .4, .08), (c + .4, 1.97), (c - .4, 1.97), 'teal' if m != 'paint' else 'rust', .008)
def vent(n, x, z, w=2.8, dd=.75, h=.95, turn=False):
    y = Y(n); a, b = (w, dd) if not turn else (dd, w); _, s = box(x, x + a, y, y + h, z, z + b, 'steel', solid=True, name='vent'); box(x - .04, x + a + .04, y + h - .06, y + h, z - .04, z + b + .04, 'steel')
    for f in s[0][2:] if turn else s[0][:2]:
        k = int((f['lu'] - .2) / .165)
        for i in range(k): decal(f, (.12 + i * .165, .22), (.2 + i * .165, .22), (.2 + i * .165, h - .16), (.12 + i * .165, h - .16), 'tar')
def ac(n, x, z):
    y = Y(n); box(x - .5, x + .5, y + .12, y + .95, z - .4, z + .4, 'paint', bottom=True); BOX.append(dict(n='ac', x0=x - .5, x1=x + .5, y0=y, y1=y + .95, z0=z - .4, z1=z + .4)); cyl(x, y + .95, z, .3, .03, 'tar'); [box(x - .5, x + .5, y, y + .12, z + k, z + k + .1, 'tar', d=6) for k in (-.3, .2)]
    q = Q[-1]; f = [quad((x - .3, y + .99, z + .3), (.6, 0, 0), (0, 0, -.6), 'tar', 10)]
def tank(n, x, z, r=1.05):
    y = Y(n); [box(x + a * r * .6 - .05, x + a * r * .6 + .05, y, y + 1.5, z + b * r * .6 - .05, z + b * r * .6 + .05, 'rust', d=8) for a in (-1, 1) for b in (-1, 1)]; cyl(x, y + 1.5, z, r, 1.7, 'wood', n=26, d=12); quad((x - r * .7, y + 1.5, z - r * .7), (r * 1.4, 0, 0), (0, 0, r * 1.4), 'wood', 6); [cyl(x, y + 1.6 + k * .42, z, r + .015, .04, 'rust', n=26, d=5) for k in range(4)]; cyl(x, y + 3.2, z, r + .1, .6, 'rust', .05, 26, d=12); e = r * .86; BOX.append(dict(n='tank', x0=x - e, x1=x + e, y0=y + 1.5, y1=y + 3.32, z0=z - e, z1=z + e)); TANK.append((x, y + 3.8, z))
TANK = []
def mast(n, x, z, h=3.4): y = Y(n); bar((x, y, z), (x, y + h, z), .025, 'steel'); [bar((x - .5 + k * .07, y + h - .2 - k * .2, z), (x + .5 - k * .07, y + h - .2 - k * .2, z), .012, 'steel') for k in range(4)]
def pipe(P, r, m): [bar(a, b, r, m) for a, b in zip(P, P[1:])]
def plank(x0, x1, y, z0, z1, m='wood'): box(x0, x1, y, y + .09, z0, z1, m, solid=True, name='plank', bottom=True)
# the film's line, down the middle
wall('A', -5, 6, 6.2, 8, .95); r = box(-4.5, 3.2, GY, .5, 33, 41.5, 'white', 'slab', 18, True, True, name='stair'); STAIR = r; vent('B', -1.3, 14.2); wall('D', -7, 6, 63.2, 63.9, .85)
ac('A', -3.6, 1.4); ac('A', -3.6, 3); shed('A', 3., 5.5, 1.5, 4.8, 2.4, 'paint'); tank('B', -4, 17); ac('B', 3.4, 11); ac('B', 3.4, 18.6); shed('B', -5.6, -3, 9.5, 12.5, 2.3); tank('C', 5.2, 29.4); ac('C', -3.5, 26.4); shed('D', -6.6, -3.8, 48, 52, 2.6, 'paint', 'E'); tank('D', 3.9, 56, 1.2); ac('D', -5, 58.5); shed('D', 2.6, 5.6, 66, 70, 2.5)
f = STAIR[1][0][1]                                                                                      # the wall that faces the runner carries the three bands
for k, m in enumerate(('teal', 'yellow', 'rust')):
    e = lambda t: (.25 + 7.2 * (1 - t), 1.45 + k * .32 + .42 * math.sin(t * 5.2 + .5) * (1 - .15 * k)); 
    for i in range(40): a, b = e((i + 1) / 40), e(i / 40); decal(f, a, b, (b[0], b[1] + .29), (a[0], a[1] + .29), m, .005)
# east
wall('E1', 9.6, 19.4, 1.2, 1.75, 1.); vent('E1', 12, -4.5); shed('E1', 16.4, 19.2, -6.6, -3.4, 2.5, 'slab'); ac('E1', 11, 4); plank(6, 9, -.45, -2.4, -1.6); wall('E2', 11, 15.8, 13.2, 14, 2.1); ac('E2', 9.6, 17.6); tank('E2', 16.4, 11.2); vent('E2', 10, 10.4, turn=True, w=2.4)
shed('E3', 17.4, 21, 30.5, 35, 2.6, 'brick2', 'W'); vent('E3', 12, 28); wall('E3', 10.6, 16.4, 33.6, 34.2, 1.05); ac('E3', 19.4, 25); tank('E3', 12.2, 25); [wall('E4', 11 + k * 1.9, 12 + k * 1.9, 44 + k * 1.9, 45 + k * 1.9, .7 + k * .55, 'white') for k in range(4)]; ac('E4', 10.4, 50.6); shed('E5', 10, 13, 57.4, 60.4, 2.4, 'paint'); wall('E5', 14.4, 20.4, 62.6, 63.2, .9); vent('E5', 16, 66.4); tank('E5', 19, 59); wall('E6', 13, 18.4, 79, 79.7, 1.9); shed('E6', 19, 22.2, 83, 87, 2.6, 'brick'); ac('E6', 12.6, 84); vent('E6', 14, 75.4)
# west
shed('W1', -18, -14.6, 3.4, 7.8, 2.7, 'brick'); vent('W1', -13.4, .4); ac('W1', -10, 6.6); ac('W1', -16.4, -3.6); wall('W1', -14, -8.8, 3.2, 3.75, .9); tank('W2', -16, 14.6); wall('W2', -15.6, -10, 18.6, 19.3, 1.6); vent('W2', -12.8, 14, turn=True, w=2.6); shed('W3', -11, -8.2, 29, 33, 2.5, 'paint', 'W'); wall('W3', -19, -12.6, 34.8, 35.5, 1.); ac('W3', -17.8, 29.4); vent('W3', -15, 38.6); tank('W3', -9.8, 39.4); shed('W4', -14.6, -11.4, 50, 54, 2.4, 'brick2'); ac('W4', -16.6, 47.4); wall('W4', -17.4, -12, 47.8, 48.3, .8) if 0 else None; vent('W4', -13.6, 46.4); shed('W5', -20, -17, 62.6, 66, 2.6, 'slab'); wall('W5', -16, -10.6, 66.6, 67.2, .95); tank('W5', -12.2, 63.2); ac('W5', -14, 70.6); [wall('W6', -17.6 + k * 2.3, -16.4 + k * 2.3, 80 + k * 1.6, 81.2 + k * 1.6, .8 + k * .5, 'white') for k in range(4)]; tank('W6', -10, 88); ac('W6', -17.4, 88)
wall('F', -4.4, 1.6, 80, 80.8, .95); shed('F', 3.6, 7, 82.6, 87, 2.7, 'brick2', 'W'); tank('F', -3, 86); vent('F', 2.6, 77.4)
shed('X1', 27, 31, 15, 19.4, 2.6, 'brick', 'W'); vent('X1', 23, 11.6); wall('X1', 22, 26, 16, 16.6, 1.); tank('X1', 29.6, 10.6); wall('X2', 26, 35, 30.4, 31, 1.2); ac('X2', 27.4, 26.4); shed('X2', 31.4, 35, 33, 37, 2.4, 'paint', 'W'); tank('X2', 33.6, 27); vent('X3', 25, 45); wall('X3', 23, 29, 49.4, 50, .9); ac('X3', 31, 43.4); tank('X3', 24.6, 52.6)
wall('Y1', -31, -25, 14.4, 15, 1.); shed('Y1', -25, -22, 17, 21, 2.5, 'paint', 'W'); ac('Y1', -29.6, 10.4); tank('Y1', -24.4, 10.6); vent('Y2', -30, 28.8); wall('Y2', -29, -23.6, 33.4, 34, 1.8); tank('Y2', -31.4, 36.4); shed('Y3', -30.4, -27.4, 45, 49, 2.5, 'brick', 'E'); vent('Y3', -26, 51); ac('Y3', -23, 45.6); wall('Y3', -27, -21.6, 54, 54.5, .8)
plank(-8.6, -5.6, .05, -3.6, -2.7) if 0 else None; plank(18, 21.4, -.3, 12, 12.8); plank(-21, -18, -.85, 16.2, 17); plank(-3, -2.1, -2.35, 41.5, 44) if 0 else None; plank(-23, -20, -2.35, 31, 31.8)
for n, x, z in (('B', 4.4, 20.5), ('A', -4.6, 5), ('E2', 9, 19.4), ('W1', -18.4, -5.4), ('D', 5.2, 45), ('E5', 20.4, 69.4), ('W4', -17.4, 57.4), ('F', 7.4, 89.4), ('X2', 25.6, 37.4), ('Y1', -31.4, 21.4), ('W3', -8.2, 41.4)): mast(n, x, z)
pipe([(-4.4, .1, -8), (-4.4, .1, 6.1)], .05, 'rust'); pipe([(4.6, -1.6, 8.4), (4.6, -1.6, 21)], .06, 'steel'); pipe([(5.6, -2.5, 44.4), (5.6, -2.5, 71)], .06, 'rust'); pipe([(-8.6, 1, -5.6), (-8.6, 1, 8.6)], .05, 'steel'); pipe([(10.4, -2.3, 23.6), (10.4, -2.3, 36.6)], .06, 'rust'); pipe([(-10.4, -2.5, 61.5), (-10.4, -2.5, 72.5)], .05, 'steel')
for a, b in (((-4.6, 3.2, 5), (-18.4, 4.1, -5.4)), ((4.4, 1.5, 20.5), (9, 3.9, 19.4)), ((5.2, .6, 45), (20.4, -.4, 69.4)), ((-17.4, 2.7, 57.4), (-8.2, .3, 41.4))):      # sagging cables
    a, b = np.array(a), np.array(b); P = [a + (b - a) * t - np.array([0, 1.1 * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, 13)]; pipe(P, .012, 'tar')
NEAR = len(Q)
# ---- the town around: same bricks, light at low density
GR = quad((-60, GY + .02, 130), (120, 0, 0), (0, 0, -190), 'street', 1.2); quad((-900, GY, 900), (1800, 0, 0), (0, 0, -1500), 'land', .1)
def house(x, z, w, d, h):
    y = GY + h; m = random.choice(('brick', 'brick2', 'paint', 'slab', 'brick', 'brick3')); _, s = box(x - w / 2, x + w / 2, GY, y, z - d / 2, z + d / 2, m, 'roof' if m != 'slab' else 'tar', 2.2)
    for f in s[0]:
        n = int((f['lu'] - .6) / 2.4); o = (f['lu'] - n * 2.4) / 2 + .5
        for k in range(n):
            for r in range(int(h / 3)): a = o + k * 2.4; b = h - 2.9 - r * 3; b > .2 and decal(f, (a, b), (a + 1.3, b), (a + 1.3, b + 1.8), (a, b + 1.8), 'win', .03)
    for q in ((x - w / 2 - .1, x + w / 2 + .1, z - d / 2 - .1, z - d / 2 + .25), (x - w / 2 - .1, x + w / 2 + .1, z + d / 2 - .25, z + d / 2 + .1), (x - w / 2 - .1, x - w / 2 + .25, z - d / 2, z + d / 2), (x + w / 2 - .25, x + w / 2 + .1, z - d / 2, z + d / 2)): box(q[0], q[1], y - .3, y + .45, q[2], q[3], 'slab', d=1.6)
    if rnd(0, 1) < .5: a, b = x + rnd(-2, 1), z + rnd(-2, 1); box(a - 1.2, a + 1.3, y, y + 2.2, b - 1.2, b + 1.4, random.choice(('paint', 'brick')), 'tar', 3)
    if rnd(0, 1) < .5: a, b = x + rnd(-3, 3), z + rnd(-3, 3); box(a - .5, a + .5, y, y + .9, b - .4, b + .4, 'paint', d=4)
    if rnd(0, 1) < .3: a, b = x + rnd(-2, 2), z + 2; cyl(a, y + 1.4, b, 1.1, 1.7, 'wood', n=12, d=3); cyl(a, y + 3.1, b, 1.2, .6, 'rust', .05, 12, d=3); [box(a + i * .6 - .06, a + i * .6 + .06, y, y + 1.4, b + j * .6 - .06, b + j * .6 + .06, 'rust', d=2) for i in (-1, 1) for j in (-1, 1)]
used = [(r[0], r[1], r[2], r[3]) for r in ROOF.values()] + [(-4.5, 3.2, 33, 41.5)]
free = lambda x, z, w, d: all(x + w / 2 + 2.6 < a or x - w / 2 - 2.6 > b or z + d / 2 + 2.6 < c or z - d / 2 - 2.6 > e for a, b, c, e in used)
for r in range(-6, 7):
    for i in range(-3, 17):
        w, d = rnd(9, 12), rnd(9, 12); x = r * 14.4 + rnd(-1.4, 1.4); z = i * 14 + rnd(-1.6, 1.6)
        if free(x, z, w, d) and abs(x) < 84: edge = max(0, 1 - max(0, abs(x) - 30) / 60); house(x, z, w, d, rnd(6.5, 10.5) if abs(x) < 48 and z < 110 else rnd(6, 12))
for x, z, h in ((6, 178, 38), (13, 183, 34), (-38, 150, 29), (52, 120, 31), (-66, 60, 30)): cyl(x, GY, z, 1.7, h, 'brick', 1.1, 18, d=1.6); cyl(x, GY + h, z, 1.25, .5, 'slab', None, 18, d=2)
# ---- light atlas: shelves
S = LM
def pack(k):
    x = y = h = 2; o = sorted(range(len(Q)), key=lambda i: -min(S - 6, max(3, math.ceil(Q[i]['lv'] * Q[i]['d'] * k)))); 
    for i in o:
        q = Q[i]; w = min(S - 6, max(3, math.ceil(q['lu'] * q['d'] * k))); H = min(S - 6, max(3, math.ceil(q['lv'] * q['d'] * k)))
        if x + w + 3 > S: x = 2; y += h; h = 0
        if y + H + 3 > S: return False
        q['r'] = (x + .5, y + .5, w - 1, H - 1); x += w + 3; h = max(h, H + 3)
    return True
lo, hi = .05, 3.
for _ in range(16):
    m = (lo + hi) / 2; lo, hi = (m, hi) if pack(m) else (lo, m)
pack(lo); print('quads', len(Q), 'near', NEAR, 'light scale', round(lo, 3), 'colliders', len(BOX), flush=True)
P, NN, U0, U1, C, K, I = [], [], [], [], [], [], []
def emit(pts, nrm, uv0, uv1, m, tint=1.):
    lay, col = MAT[m]; b = len(P); P.extend(pts); NN.extend(nrm if isinstance(nrm, list) else [nrm] * 4); U0.extend(uv0); U1.extend(uv1); C.extend([[min(255, c * tint * 127) for c in col]] * 4); K.extend([LAYER[lay]] * 4); I.extend([b, b + 1, b + 2, b, b + 2, b + 3])
for q in Q:
    n = np.cross(q['u'], q['v']); n /= np.linalg.norm(n); a, b = q['u'] / q['lu'], q['v'] / q['lv']; x, y, w, h = q['r']; p = q['p']; q['n'] = n; pts = [p, p + q['u'], q.get('q', p + q['u'] + q['v']), p + q['v']]
    wall_ = abs(n[1]) < .5; uv = [((c @ np.array([a[0], 0, a[2]]) if wall_ else c[0]), c[1] if wall_ else c[2]) for c in pts]
    if 'off' in q: o = -q['off'][0]; r0 = q['lu']; uv = [(o, pts[0][1]), (o + r0, pts[0][1]), (o + r0, pts[2][1]), (o, pts[2][1])]
    emit(pts, [tuple(v / np.linalg.norm(v)) for v in map(np.array, q['n2'])] if 'n2' in q else tuple(n), uv, [(x / S, y / S), ((x + w) / S, y / S), ((x + w) / S, (y + h) / S), (x / S, (y + h) / S)], q['m'])
SOLIDI = len(I)
at = lambda q, s, t, l: (q['p'] + q['u'] / q['lu'] * s + q['v'] / q['lv'] * t + q['n'] * l, ((q['r'][0] + q['r'][2] * s / q['lu']) / S, (q['r'][1] + q['r'][3] * t / q['lv']) / S))
for q in Q:
    for c, m, l in q.get('dec', []):
        g = [at(q, s, t, l) for s, t in c]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)] if m == 'win' else [(s, t) for s, t in c]; emit([a for a, _ in g], tuple(q['n']), uv, [b for _, b in g], m, rnd(.75, 1.1) if m == 'win' else 1.)
for n, q in TOP.items():                                                                                # leaves: in heaps by the edges, thin in the middle
    L, H = q['lu'], q['lv']
    for _ in range(int(L * H * .75)):
        s, t = rnd(.35, L - .35), rnd(.35, H - .35)
        if rnd(0, 1) < .62:
            if rnd(0, 1) < .5: s = min(L - .3, .38 + abs(random.gauss(0, .5))); s = s if rnd(0, 1) < .5 else L - s
            else: t = min(H - .3, .38 + abs(random.gauss(0, .5))); t = t if rnd(0, 1) < .5 else H - t
        p = q['p'] + q['u'] / L * s + q['v'] / H * t
        if any(b['x0'] - .06 < p[0] < b['x1'] + .06 and b['z0'] - .06 < p[2] < b['z1'] + .06 and b['y1'] > p[1] + .02 and b['y0'] < p[1] + .5 for b in BOX): continue
        a = rnd(0, 6.3); z = .085 * rnd(.6, 1.3); ca, sa = math.cos(a) * z, math.sin(a) * z; g = [at(q, s + i * ca - j * sa, t + i * sa + j * ca, .008 + k) for i, j, k in ((-.5, 0, .002), (0, -.32, rnd(0, .02)), (.55, 0, rnd(0, .012)), (0, .32, rnd(0, .02)))]; emit([x for x, _ in g], (0, 1, 0), [(0, 0)] * 4, [b for _, b in g], random.choice(('leafA', 'leafB')), rnd(.6, 1.15))
P, NN, U0, U1, C, K, I = np.array(P, 'f4'), np.array(NN, 'f4'), np.array(U0, 'f4'), np.array(U1, 'f4'), np.array(C), np.array(K), np.array(I, 'u4'); nv = len(P)
raw = b''.join([P.tobytes(), U0.tobytes(), np.round(U1 * 65535).clip(0, 65535).astype('<u2').tobytes(), np.c_[np.round(NN * 127), np.zeros(nv)].astype('i1').tobytes(), np.c_[C.clip(0, 255), K].astype('u1').tobytes(), I.tobytes()]); open(f'{OUT}/city.bin', 'wb').write(raw)
kites = [[*t] for t in TANK]; json.dump(dict(verts=nv, index=len(I), boxes=[{k: (round(v, 3) if k != 'n' else v) for k, v in b.items()} for b in BOX], tanks=[[round(float(v), 2) for v in t] for t in TANK], sun=SUN.tolist()), open(f'{OUT}/city.json', 'w')); print('verts', nv, 'bytes', len(raw), flush=True)
n = SOLIDI // 6 * 4; np.savez_compressed(f'{OUT}/quads.npz', uv=U0[:n].reshape(-1, 4, 2), r=np.array([q['r'] for q in Q], 'f4'), k=K[:n:4], wall=np.array([abs(q['n'][1]) < .5 for q in Q]), S=S)
if SPP == 0: sys.exit()
# ---- bake sun and sky light with Cycles
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('city'); n = SOLIDI // 6; V = P[:n * 4]; me.from_pydata(np.stack([V[:, 0], -V[:, 2], V[:, 1]], -1).tolist(), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]); uv = me.uv_layers.new(name='l'); uv.data.foreach_set('uv', U1[:n * 4].ravel()); o = bpy.data.objects.new('city', me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
mt = bpy.data.materials.new('m'); mt.use_nodes = True; T = mt.node_tree; T.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .39, .35, 1); T.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; im = bpy.data.images.new('b', S, S, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; tx = T.nodes.new('ShaderNodeTexImage'); tx.image = im; T.nodes.active = tx; me.materials.append(mt)
sc.render.engine = 'CYCLES'; y = sc.cycles; y.samples = SPP; y.use_denoising = False; y.max_bounces = 3; y.diffuse_bounces = 3; sc.render.bake.margin = 3; sc.render.bake.use_pass_color = False; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = math.pi; l.angle = math.radians(.7); so = bpy.data.objects.new('s', l); from mathutils import Vector
so.rotation_euler = Vector((SUN[0], -SUN[2], SUN[1])).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so); L = {}
import time
for name, sun, sky, ps in (('sun', 1, 0, {'DIRECT'}), ('sky', 0, 1, {'DIRECT', 'INDIRECT'}), ('bounce', 1, 0, {'INDIRECT'})):
    t0 = time.time(); l.energy = math.pi * sun; bg.inputs[1].default_value = sky; y.samples = 12 if name == 'sun' else SPP; bpy.ops.object.bake(type='DIFFUSE', pass_filter=ps); a = np.zeros(S * S * 4, 'f4'); im.pixels.foreach_get(a); L[name] = a.reshape(S, S, 4)[..., 0]; print(name, round(time.time() - t0), 's max', L[name].max(), 'mean', L[name].mean(), flush=True)
np.savez_compressed(f'{OUT}/bake.npz', **{k: v.astype('f2') for k, v in L.items()}, nl=0)
