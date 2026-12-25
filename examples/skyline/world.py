"""python3 world.py OUT [bake size, samples]     builds the high roofs: city.bin + city.json (mesh, colliders) and the light bake. Uses the quads, atlas and baking of ../freeline/world.py
Axes are three.js axes: x left of the runner, y up, z forward. The street is 72 m below."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + '/../freeline/world.py').read(); part = lambda a, b=None: src[src.index(a) if a else 0:src.index(b) if b else len(src)]
exec(part(None, '# ---- the roofs')); GY = -72.
SUN = np.array([-.66, .70, .24]); SUN /= np.linalg.norm(SUN)
LAYER = dict(roof=0, wall=1, clad=2, plain=3, slat=4, glass=5, memb=6, tile=7, glow=8)
MAT = dict(gravel=('roof', (.575, .56, .57)), gravel2=('roof', (.40, .385, .375)), memb=('memb', (1, 1, 1)), memb2=('memb', (1.32, 1.32, 1.34)), paver=('tile', (1, 1, 1)), conc=('wall', (.62, .60, .58)), conc2=('wall', (.36, .355, .36)), clad=('clad', (.86, .89, .93)), clad2=('clad', (1.35, 1.38, 1.40)), maroon=('wall', (.185, .098, .100)), coping=('plain', (.085, .088, .096)), white=('plain', (.50, .49, .47)), steel=('plain', (.17, .18, .20)), pale=('plain', (.30, .31, .32)), aqua=('plain', (.25, .33, .39)), board=('plain', (.33, .30, .265)), corr=('plain', (.56, .53, .48)), duct=('plain', (.33, .315, .295)), dark=('plain', (.030, .033, .038)), rust=('plain', (.20, .085, .045)), soil=('roof', (.22, .19, .17)), rib=('slat', (.34, .35, .38)), slat=('slat', (1, 1, 1)), glass=('glass', (1, 1, 1)), glassB=('glass', (.62, .74, .90)), glassD=('glass', (.42, .45, .50)), glassO=('glass', (.80, .62, .48)), yellow=('plain', (.72, .42, .04)), red=('plain', (.55, .07, .04)), door=('plain', (.075, .080, .090)), street=('plain', (.10, .105, .11)), land=('plain', (.15, .165, .13)), park=('plain', (.09, .13, .045)), water=('plain', (.030, .050, .070)), townA=('wall', (.62, .56, .50)), townB=('wall', (.42, .40, .40)), townC=('wall', (.60, .40, .32)), pool=('plain', (.02, .02, .022)), lit=('glow', (1.25, .72, .22)), lit2=('glow', (.80, .62, .34)), exit=('glow', (.04, .62, .26)), gate=('glow', (2.0, .62, .10)))
TOP = {}; TANK = []; ROOF = {}; SLOPE = []; BARS = []
def tube(a, b, r, m, n=14, d=7):                                                                         # a round pipe between two points
    a, b = np.array(a, float), np.array(b, float); t = b - a; t /= np.linalg.norm(t); s = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); w = np.cross(s, t); R = lambda e: math.cos(e) * s + math.sin(e) * w
    for k in range(n): c0, c1 = R(k * 2 * math.pi / n), R((k + 1) * 2 * math.pi / n); q = quad(a + c1 * r, (c0 - c1) * r, b - a, m, d); q['n2'] = [tuple(c1), tuple(c0), tuple(c0), tuple(c1)]
def ring(a, t, r, m): a = np.array(a, float); t = np.array(t, float); tube(a - t * .035, a + t * .035, r, m, 14, 5)
def duct(P, r, m='duct', solid=True):                                                                    # straight runs joined by bends, a flange at each joint
    P = [np.array(p, float) for p in P]; B = r * 1.5; at = P[0]; e0, e1 = [(a - b) / np.linalg.norm(a - b) for a, b in ((P[0], P[1]), (P[-1], P[-2]))]; disc(P[0], e0, r); disc(P[-1], e1, r); [ring(q - e * .035, e, r * 1.09, 'steel') for q, e in ((P[0], e0), (P[-1], e1))]
    for i in range(1, len(P)):
        t = P[i] - P[i - 1]; L = np.linalg.norm(t); t /= L; e = P[i] if i == len(P) - 1 else P[i] - t * B; tube(at, e, r, m); [ring(at + (e - at) * k, t, r * 1.09, 'steel') for k in (.03, .5, .97)]
        lo, hi = np.minimum(at, e) - r * .86 * (1 - np.abs(t)), np.maximum(at, e) + r * .86 * (1 - np.abs(t))
        if solid: BOX.append(dict(n='duct', x0=lo[0], x1=hi[0], y0=lo[1], y1=hi[1], z0=lo[2], z1=hi[2]))
        if i < len(P) - 1:
            u = P[i + 1] - P[i]; u /= np.linalg.norm(u); c = P[i] - t * B + u * B; Q_ = [c - u * B * math.cos(q) + t * B * math.sin(q) for q in np.linspace(0, math.pi / 2, 6)]; [tube(x, y, r, m) for x, y in zip(Q_, Q_[1:])]; at = P[i] + u * B
        else: at = P[i]
def disc(p, t, r, m='duct', n=14):                                                                        # the closed end of a pipe
    p, t = np.array(p, float), np.array(t, float); s = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); w = np.cross(t, s); R = lambda k: (math.cos(k * 2 * math.pi / n) * s + math.sin(k * 2 * math.pi / n) * w) * r
    for k in range(0, n, 2): q = quad(p + R(k), R(k + 1) - R(k), -R(k), m, 6); q['q'] = p + R(k + 2); q['p'], q['u'] = p + R(k), R(k + 1) - R(k)
def slats(f, a, b, c, d, step=.14):                                                                      # louvres: a dark opening, then a bent blade every few centimetres
    decal(f, (a, b), (c, b), (c, d), (a, d), 'dark', .006); q = f; U, V_, N_ = q['u'] / q['lu'], q['v'] / q['lv'], np.cross(q['u'], q['v']); N_ /= np.linalg.norm(N_); n = int((d - b) / step)
    for i in range(n): y = b + (i + .25) * (d - b) / n; quad(q['p'] + U * a + V_ * y + N_ * .075, U * (c - a), V_ * step * .55 - N_ * .062, 'pale', 5)
    for e in (a, (a + c) / 2, c): quad(q['p'] + U * (e - .035) + V_ * b + N_ * .085, U * .07, V_ * (d - b), 'pale', 4)
def tower(n, x0, x1, z0, z1, y, w, top='gravel', lip=.30, e=.45, cope='coping'):                                         # a roof you can stand on: broad dark coping all round
    ROOF[n] = (x0, x1, z0, z1, y); t, _ = box(x0, x1, y - 3.4, y, z0, z1, 'coping' if 'glass' in w else w, top, 17, False); TOP[n] = t; BOX.append(dict(n='roof' + n, x0=x0, x1=x1, y0=GY, y1=y, z0=z0, z1=z1))
    for a, u in (((x0, z1), (x1 - x0, 0)), ((x1, z0), (x0 - x1, 0)), ((x1, z1), (0, z0 - z1)), ((x0, z0), (0, z1 - z0))): quad((a[0], GY, a[1]), (u[0], 0, u[1]), (0, y - 3.4 - GY, 0), w, .8)
    for k in (.4, 3.3): box(x0 - .10, x1 + .10, y - k - .22, y - k, z0 - .10, z1 + .10, 'coping', d=3)
    for c in ((x0 - .12, x1 + .12, z0 - .12, z0 + e), (x0 - .12, x1 + .12, z1 - e, z1 + .12), (x0 - .12, x0 + e, z0 + e, z1 - e), (x1 - e, x1 + .12, z0 + e, z1 - e)): box(c[0], c[1], y - .1, y + lip, c[2], c[3], cope, d=12, solid=True, name='coping', bottom=False); BOX[-1]['y0'] = y - .2
Y = lambda n: ROOF[n][4]
def deck(n, m, x0, x1, z0, z1, h, w='clad2', lip=.14, fins=False, top='gravel', cope='coping'):                                        # an upper level: plant room with its own gravel roof
    y = Y(n); t, s = box(x0, x1, y, y + h, z0, z1, w, top, 16, solid=True, name='deck'); ROOF[m] = (x0, x1, z0, z1, y + h); TOP[m] = t
    for c in ((x0 - .08, x1 + .08, z0 - .08, z0 + .3), (x0 - .08, x1 + .08, z1 - .3, z1 + .08), (x0 - .08, x0 + .3, z0 + .3, z1 - .3), (x1 - .3, x1 + .08, z0 + .3, z1 - .3)): box(c[0], c[1], y + h - .16, y + h + lip, c[2], c[3], cope, d=12, solid=True, name='coping'); BOX[-1]['y0'] = y
    if fins:
        for f in s[0]:
            k = int(f['lu'] / 1.5)
            for i in range(k): a = (i + .5) * f['lu'] / k; slats(f, a - .56, .34, a + .56, h - .34, .16) if i % 3 or h < 2.3 else door(f, a - .475)
    return s[0]
def plant(n, x0, x1, z0, z1, h, cap=.16, m='pale'):                                                      # an air handler: louvres on every side and a lid that sticks out
    y = Y(n); _, s = box(x0, x1, y + .1, y + h, z0, z1, m, m, 14, bottom=True); BOX.append(dict(n='plant', x0=x0, x1=x1, y0=y, y1=y + h, z0=z0, z1=z1)); box(x0 - cap, x1 + cap, y + h, y + h + .12, z0 - cap, z1 + cap, m, d=13, solid=True, name='lid', bottom=True); BOX[-1]['y0'] = y; box(x0 + .1, x1 - .1, y, y + .1, z0 + .1, z1 - .1, 'dark', d=4)
    for f in s[0]:
        if f['lu'] > 1.1: k = max(1, round(f['lu'] / 2.4)); w = f['lu'] / k; [slats(f, i * w + .16, .24, (i + 1) * w - .16, h - .28) for i in range(k)]
def wall(n, x0, x1, z0, z1, h, m='conc'): y = Y(n); box(x0, x1, y, y + h, z0, z1, m, solid=True, name='block'); box(x0 - .05, x1 + .05, y + h, y + h + .07, z0 - .05, z1 + .05, 'coping', d=12, solid=True, name='cap'); BOX[-1]['y0'] = y
def ramp(n, x, z, w, L, h, d='N'):                                                                       # a rooflight: slope with glass, climbed as small steps. d = the way up
    y = Y(n); X = lambda s, t: (dict(N=(x + s, z + t), S=(x + w - s, z + L - t), E=(x + t, z + w - s), W=(x + L - t, z + s))[d]); P3 = lambda s, t, k: np.array([X(s, t)[0], y + k, X(s, t)[1]])
    a, b, c, e = P3(0, 0, .06), P3(w, 0, .06), P3(w, L, h), P3(0, L, h); q = quad(b, a - b, c - b, 'steel', 16) if np.cross(a - b, c - b)[1] > 0 else quad(a, b - a, e - a, 'steel', 16); lu, lv = q['lu'], q['lv']
    for i in range(2): u0 = .14 + i * (lu - .14) / 2; decal(q, (u0, .14), (u0 + (lu - .14) / 2 - .14, .14), (u0 + (lu - .14) / 2 - .14, lv - .14), (u0, lv - .14), 'pool', .006)
    for k in range(1, 6): decal(q, (.1, k * lv / 6 - .02), (lu - .1, k * lv / 6 - .02), (lu - .1, k * lv / 6 + .02), (.1, k * lv / 6 + .02), 'steel', .010)
    def face(p, r, s, t):                                                                                # quads only: the triangle sides are flat fans with a doubled corner
        g = quad(p, r - p, t - p, 'coping', 8); g['q'] = s; return g
    lo = lambda s, t: P3(s, t, 0); f = face(lo(0, L), lo(w, L), P3(w, L, h), P3(0, L, h)); g = np.cross(f['u'], f['v']); out = P3(0, L + 1, 0) - P3(0, L, 0)
    if g @ out < 0: Q.pop(); face(lo(w, L), lo(0, L), P3(0, L, h), P3(w, L, h))
    for s, o in ((0, -1), (w, 1)):
        p = [lo(s, 0), lo(s, L), P3(s, L, h), P3(s, 0, .06)]; g = np.cross(p[1] - p[0], p[3] - p[0]); out = P3(s + o, 0, 0) - P3(s, 0, 0)
        if g @ out < 0: p = [p[1], p[0], p[3], p[2]]
        face(*p)
    climb(X, y, w, L, h)
def rail(n, x0, z0, x1, z1, h=1.02, m='steel'):
    y = Y(n); L = math.hypot(x1 - x0, z1 - z0); k = max(1, round(L / 1.5)); [tube((x0 + (x1 - x0) * t, y + b, z0 + (z1 - z0) * t), (x0 + (x1 - x0) * u, y + c, z0 + (z1 - z0) * u), .026, m, 6, 3) for t, u, b, c in [(0, 1, h, h), (0, 1, h * .52, h * .52)] + [(i / k, i / k, 0, h) for i in range(k + 1)]]; BOX.append(dict(n='rail', x0=min(x0, x1) - .04, x1=max(x0, x1) + .04, y0=y, y1=y + h + .02, z0=min(z0, z1) - .04, z1=max(z0, z1) + .04))
def beam(x0, x1, y, z0, z1, m='red'):                                                                    # a girder between two roofs
    box(x0, x1, y, y + .05, z0, z1, m, bottom=True, d=12); box(x0, x1, y - .34, y - .29, z0, z1, m, bottom=True, d=6); a, b = (x0 + x1) / 2, (z0 + z1) / 2; w = x1 - x0 < z1 - z0; box(*((a - .03, a + .03) if w else (x0, x1)), y - .30, y, *((z0, z1) if w else (b - .03, b + .03)), m, d=6); BOX.append(dict(n='beam', x0=x0, x1=x1, y0=y - .34, y1=y + .05, z0=z0, z1=z1))
def mast(n, x, z, h=5.): y = Y(n); tube((x, y, z), (x, y + h, z), .045, 'white', 8, 4); [tube((x - .5 + k * .08, y + h - .3 - k * .3, z), (x + .5 - k * .08, y + h - .3 - k * .3, z), .014, 'steel', 4, 3) for k in range(4)]; BOX.append(dict(n='mast', x0=x - .06, x1=x + .06, y0=y, y1=y + h, z0=z - .06, z1=z + .06))
def fan(n, x, z, r=.62, h=.7): y = Y(n); cyl(x, y, z, r, h, 'pale', n=20, d=9); cyl(x, y + h, z, r * .86, .02, 'dark', n=20); e = r * .84; BOX.append(dict(n='fan', x0=x - e, x1=x + e, y0=y, y1=y + h, z0=z - e, z1=z + e)); quad((x - r * .7, y + h + .01, z + r * .7), (r * 1.4, 0, 0), (0, 0, -r * 1.4), 'dark', 6); [tube((x - math.cos(a) * r, y + h + .03, z - math.sin(a) * r), (x + math.cos(a) * r, y + h + .03, z + math.sin(a) * r), .014, 'steel', 4, 3) for a in (0, .785, 1.57, 2.356)]
MARK = []
def mark(n, x, z, yaw, k, up=0.): MARK.append([x, round(Y(n) + up, 3), z, yaw, k])                                    # a stencil on the floor: a move to do from here
def side(n, w, a0, a1, y0, y1, m='conc2', d=8):                                                          # a panel on a wall of building n: w = N, S, E, W; a along the wall, y absolute
    x0, x1, z0, z1, _ = ROOF[n]; h = (0, y1 - y0, 0); return dict(N=lambda: quad((a0, y0, z1 + .012), (a1 - a0, 0, 0), h, m, d), S=lambda: quad((a1, y0, z0 - .012), (a0 - a1, 0, 0), h, m, d), E=lambda: quad((x1 + .012, y0, a1), (0, 0, a0 - a1), h, m, d), W=lambda: quad((x0 - .012, y0, a0), (0, 0, a1 - a0), h, m, d))[w]()
def axes(f): U, V_ = f['u'] / f['lu'], f['v'] / f['lv']; N_ = np.cross(U, V_); return f['p'], U, V_, N_
def boards(f, m='board', step=.235, out=.032):                                                           # clapboard: every board leans out over the one below
    p, U, V_, N_ = axes(f)
    for i in range(int(f['lv'] / step)): quad(p + V_ * i * step + N_ * out, U * f['lu'], V_ * step - N_ * out, m, 13); quad(p + V_ * i * step, U * f['lu'], N_ * out, 'dark', 4)
def corrugate(f, m='corr', step=.60, w=.24, out=.085):                                                   # broad pressed ribs, lying
    p, U, V_, N_ = axes(f)
    for i in range(int((f['lv'] - .12) / step)): y = .14 + i * step; quad(p + V_ * y, U * f['lu'], V_ * .06 + N_ * out, m, 8); quad(p + V_ * (y + .06) + N_ * out, U * f['lu'], V_ * w, m, 12); quad(p + V_ * (y + .06 + w) + N_ * out, U * f['lu'], V_ * .06 - N_ * out, m, 8)
def door(f, a, w=.95, h=2.05, m='door', sign=None):
    decal(f, (a - .07, 0), (a + w + .07, 0), (a + w + .07, h + .07), (a - .07, h + .07), 'steel', .012); decal(f, (a, .02), (a + w, .02), (a + w, h), (a, h), m, .018); decal(f, (a + w - .16, .98), (a + w - .08, .98), (a + w - .08, 1.10), (a + w - .16, 1.10), 'pale', .024); decal(f, (a + .1, .12), (a + w - .1, .12), (a + w - .1, .30), (a + .1, .30), 'steel', .024)
    p, U, V_, N_ = axes(f)
    if sign == 'exit':
        c = p + U * (a + w / 2) + V_ * (h + .34) + N_ * .05; q = quad(c - U * .36 - V_ * .13, U * .72, V_ * .26, 'steel', 8); decal(q, (.03, .03), (.69, .03), (.69, .23), (.03, .23), 'exit', .006); [decal(q, *z, 'white', .012) for z in (((.10, .11), (.30, .11), (.30, .15), (.10, .15)), ((.27, .07), (.36, .13), (.27, .19), (.27, .13)), ((.46, .06), (.60, .06), (.60, .20), (.46, .20)))]
    if sign == 'no':
        q = quad(p + U * (a + w / 2 - .17) + V_ * 1.42 + N_ * .03, U * .34, V_ * .34, 'white', 8); o = lambda r, e: (.17 + r * math.cos(e), .17 + r * math.sin(e))
        for k in range(12): e, g = k * math.pi / 6, (k + 1) * math.pi / 6; decal(q, o(.15, e), o(.15, g), o(.115, g), o(.115, e), 'red', .004)
        decal(q, (.075, .10), (.10, .075), (.265, .24), (.24, .265), 'red', .006)
def pipes(f, a, k=3, h=None, r=.055, gap=.17, m='duct'):                                                 # pipes climbing a wall, a bend over the edge, clamps
    p, U, V_, N_ = axes(f); h = h or f['lv']
    for i in range(k): b = p + U * (a + i * gap) + N_ * (r + .07); t = h - .25 - .18 * (i % 2); P_ = [b + V_ * .05, b + V_ * t, b + V_ * (t + .10) - N_ * .03, b + V_ * (t + .13) - N_ * (r + .08)]; [tube(x, y, r, m, 9, 6) for x, y in zip(P_, P_[1:])]; [ring(b + V_ * e, V_, r * 1.35, 'steel') for e in np.arange(.4, t, .8)]
def bigfan(n, x, z, r=.95, h=.42):                                                                       # a cooling fan: cowl, blades, guard
    y = Y(n); box(x - r - .12, x + r + .12, y, y + .16, z - r - .12, z + r + .12, 'steel', d=9); cyl(x, y + .16, z, r, h, 'pale', r2=r * .93, n=28, d=9, cap=False); cyl(x, y + .16 + h, z, r * .93, .05, 'steel', r2=r * 1.02, n=28, d=6); e = r * .9; BOX.append(dict(n='fan', x0=x - e, x1=x + e, y0=y, y1=y + h + .2, z0=z - e, z1=z + e)); quad((x - r * .7, y + h + .10, z + r * .7), (r * 1.4, 0, 0), (0, 0, -r * 1.4), 'dark', 6); T_ = y + .18 + h
    for k in range(6): a = k * math.pi / 3; c, s = math.cos(a), math.sin(a); quad((x + c * .14 - s * .13, T_ - .11, z + s * .14 + c * .13), (c * (r - .24), 0, s * (r - .24)), (s * .30, .09, -c * .30), 'steel', 6)
    cyl(x, T_ - .10, z, .16, .11, 'steel', n=12, d=5); quad((x - .11, T_ + .015, z + .11), (.22, 0, 0), (0, 0, -.22), 'steel', 4)
    for k in (.36, .64, .92): A_ = [2 * math.pi * i / 24 for i in range(25)]; [tube((x + math.cos(a) * r * k, T_ + .045, z + math.sin(a) * r * k), (x + math.cos(b) * r * k, T_ + .045, z + math.sin(b) * r * k), .008, 'pale', 3, 2) for a, b in zip(A_, A_[1:])]
    [tube((x - math.cos(a) * r, T_ + .04, z - math.sin(a) * r), (x + math.cos(a) * r, T_ + .04, z + math.sin(a) * r), .013, 'pale', 4, 3) for a in (.4, 1.45, 2.5)]
def planter(n, x0, x1, z0, z1, h=.95):
    y = Y(n); _, s = box(x0, x1, y, y + h, z0, z1, 'conc', 'soil', 15, solid=True, name='block'); r = .13
    for c in ((x0 - .04, x1 + .04, z0 - .04, z0 + r), (x0 - .04, x1 + .04, z1 - r, z1 + .04), (x0 - .04, x0 + r, z0 + r, z1 - r), (x1 - r, x1 + .04, z0 + r, z1 - r)): box(c[0], c[1], y + h - .07, y + h + .05, c[2], c[3], 'rust', d=14, bottom=True)
def lattice(n, x, z, h=9., w=.8):                                                                        # a telecom mast: four legs, cross bracing, panel antennas
    y = Y(n); C4 = [(x - w, z - w), (x + w, z - w), (x + w, z + w), (x - w, z + w)]; g = lambda i, t: np.array([x + (C4[i % 4][0] - x) * (1 - .45 * t), y + h * t, z + (C4[i % 4][1] - z) * (1 - .45 * t)]); k = 7
    for i in range(4):
        tube(g(i, 0), g(i, 1), .055, 'pale', 8, 4)
        for j in range(k): bar(g(i, j / k), g(i + 1, (j + 1) / k), .020, 'pale'); bar(g(i + 1, j / k), g(i, (j + 1) / k), .020, 'pale'); bar(g(i, (j + 1) / k), g(i + 1, (j + 1) / k), .020, 'pale')
    for i, a in enumerate((.3, 1.7, 3.2, 4.6, 5.5)): c, s = math.cos(a) * w * 1.15, math.sin(a) * w * 1.15; t = y + h * (.70 if i % 2 else .90); box(x + c - .11, x + c + .11, t, t + 1.5, z + s - .09, z + s + .09, 'white', d=6, bottom=True)
    BOX.append(dict(n='mast', x0=x - w - .05, x1=x + w + .05, y0=y, y1=y + h, z0=z - w - .05, z1=z + w + .05))
def flood(n, x, z, a=0.):                                                                                # a floodlight on a low stand
    y = Y(n); [bar((x + e, y, z), (x + e, y + .5, z), .015, 'steel') for e in (-.2, .2)]; box(x - .24, x + .24, y + .42, y + .74, z - .09, z + .09, 'dark', d=8, bottom=True); quad((x - .20, y + .46, z + .096), (.40, 0, 0), (0, .24, 0), 'white', 6); BOX.append(dict(n='lamp', x0=x - .24, x1=x + .24, y0=y, y1=y + .74, z0=z - .1, z1=z + .1))
def cowl(n, x, z, r=.17, h=.55): y = Y(n); cyl(x, y, z, r, h, 'pale', n=14, d=7); cyl(x, y + h, z, r * 1.6, .05, 'steel', n=14, d=5); cyl(x, y + h + .05, z, r * 1.6, .10, 'pale', r2=.03, n=14, d=6); e = r; BOX.append(dict(n='cowl', x0=x - e, x1=x + e, y0=y, y1=y + h + .15, z0=z - e, z1=z + e))
def acbox(n, x0, x1, z0, z1, h, m='pale'):                                                               # a big unit with a dark ribbed top
    y = Y(n); _, s = box(x0, x1, y + .08, y + h, z0, z1, m, 'rib', 16, solid=True, name='block', bottom=True); BOX[-1]['y0'] = y; box(x0 + .08, x1 - .08, y, y + .08, z0 + .08, z1 - .08, 'dark', d=4)
    for f in s[0]:
        L = f['lu']; k = max(1, round(L / 1.5)); w = L / k
        for i in range(k): [decal(f, (i * w + .10, a), ((i + 1) * w - .10, a), ((i + 1) * w - .10, a + .035), (i * w + .10, a + .035), 'dark', .005) for a in np.arange(.22, h - .35, .085)] if i % 2 == 0 else decal(f, (i * w + .06, .12), ((i + 1) * w - .06, .12), ((i + 1) * w - .06, h - .16), (i * w + .06, h - .16), 'aqua' if m == 'aqua' else 'duct', .005)
def seams(n, along='z', step=1.5, lift=.035, holes=()):                                                  # welded seams standing up from a membrane roof
    x0, x1, z0, z1, y = ROOF[n]; a0, a1 = (x0 + .6, x1 - .6) if along == 'z' else (z0 + .6, z1 - .6)
    for a in np.arange(a0 + step / 2, a1, step):
        for b0, b1 in (((z0, z1) if along == 'z' else (x0, x1)),): c = (a - .022, a + .022, b0 + .46, b1 - .46) if along == 'z' else (b0 + .46, b1 - .46, a - .022, a + .022); box(c[0], c[1], y, y + lift, c[2], c[3], 'memb2', d=5)
def patch(n, x0, x1, z0, z1, m='memb2'): t = TOP[n]; X0, _, _, Z1, _ = ROOF[n]; decal(t, (x0 - X0, Z1 - z1), (x1 - X0, Z1 - z1), (x1 - X0, Z1 - z0), (x0 - X0, Z1 - z0), m, .005)
def stairs(n, x, z, w, L, h, d='S'):                                                                     # open steel stairs, a rail on both sides
    y = Y(n); X = lambda s, t: (dict(N=(x + s, z + t), S=(x + w - s, z + L - t), E=(x + t, z + w - s), W=(x + L - t, z + s))[d]); k = round(h / .19); P3 = lambda s, t, u: np.array([X(s, t)[0], y + u, X(s, t)[1]])
    for i in range(k): t0 = i * L / k; (ax, az), (bx, bz) = X(.05, t0), X(w - .05, t0 + L / k + .03); u = (i + 1) * h / k; box(min(ax, bx), max(ax, bx), y + u - .045, y + u, min(az, bz), max(az, bz), 'steel', d=8, bottom=True)
    for s in (0, w - .05):
        for g in (0, .05): a, b = P3(s + g, 0, -.02), P3(s + g, L, h - .06); quad(a, b - a, (0, .24, 0), 'steel', 7); quad(b, a - b, (0, .24, 0), 'steel', 7)
        c = s + .025; [tube(P3(c, 0, e), P3(c, L, h + e), .022, 'steel', 6, 3) for e in (.55, 1.0)]; [bar(P3(c, t, h * t / L), P3(c, t, h * t / L + 1.), .015, 'steel') for t in np.linspace(.1, L - .1, 5)]
    climb(X, y, w, L, h)
def climb(X, y, w, L, h):                                                                                # the colliders of a slope: thin slices to walk on, walls behind and beside it
    k = max(3, math.ceil(h / .17))
    for i in range(k): (ax, az), (bx, bz) = X(0, i * L / k), X(w, L); BOX.append(dict(n='ramp', x0=min(ax, bx), x1=max(ax, bx), y0=y, y1=y + h * (i + .5) / k, z0=min(az, bz), z1=max(az, bz), soft=1))
    for s0, s1, t0, t1, g in [(0, w, L - .06, L, h)] + [(e, e + .05, i * L / 4, (i + 1) * L / 4, h * (i + .5) / 4) for i in range(1, 4) for e in (0, w - .05)]: (ax, az), (bx, bz) = X(s0, t0), X(s1, t1); BOX.append(dict(n='rampwall', x0=min(ax, bx), x1=max(ax, bx), y0=y, y1=y + g, z0=min(az, bz), z1=max(az, bz), back=1))
def slide(x0, x1, z0, z1, y1, y0, m='rib'):                                                              # a steep wall falling along +z: land on it and you slide
    t = quad((x0, y0, z1), (x1 - x0, 0, 0), (0, y1 - y0, z0 - z1), m, 15); SLOPE.append(dict(x0=x0, x1=x1, z0=z0, z1=z1, y0=y0, y1=y1, d=[0, 1])); L = t['lv']; [decal(t, (a - .03, 0), (a + .03, 0), (a + .03, L), (a - .03, L), 'coping', .02) for a in np.arange(.05, x1 - x0, 1.98)]; [decal(t, (0, b), (x1 - x0, b), (x1 - x0, b + .05), (0, b + .05), 'coping', .024) for b in (0, L * .5, L - .06)]
    box(x0, x1, GY, y0, z0, z1, 'conc2', d=2); BOX.append(dict(n='under', x0=x0, x1=x1, y0=GY, y1=y0 - .02, z0=z0, z1=z1)); [BOX.append(dict(n='slide', x0=x0, x1=x1, y0=y0, y1=y1 - (y1 - y0) * (i + 1) / 8 - .05, z0=z0 + (z1 - z0) * i / 8, z1=z0 + (z1 - z0) * (i + 1) / 8, soft=1)) for i in range(7)]
    h, L = y1 - y0, z1 - z0; q = quad((x0, y0, z0), (0, 0, L), (0, h, 0), 'conc2', 6); q['q'] = np.array((x0, y1, z0 + .001)); q = quad((x1, y0, z0), (0, h, 0), (0, 0, L), 'conc2', 6); q['q'] = np.array((x1, y0 + .001, z1))
def swing(x0, z0, x1, z1, y, feet):                                                                      # a bar over a gap; feet: where its posts stand (x, y, z), one for each end
    tube((x0, y, z0), (x1, y, z1), .024, 'yellow', 10, 6); BARS.append(dict(x0=x0, x1=x1, y=y, z0=z0, z1=z1))
    for (a, b), P_ in zip(((x0, z0), (x1, z1)), feet):
        for q in P_: tube(q, (a, y, b), .030, 'steel', 8, 4); box(q[0] - .10, q[0] + .10, q[1], q[1] + .03, q[2] - .10, q[2] + .10, 'steel', d=5)
def gate(n, x0, x1, z, h=2.7):                                                                           # an orange gate of light
    y = Y(n); [box(x - .07, x + .07, y, y + h, z - .07, z + .07, 'dark', d=6) for x in (x0, x1)]; [BOX.append(dict(n='post', x0=x - .07, x1=x + .07, y0=y, y1=y + h, z0=z - .07, z1=z + .07)) for x in (x0, x1)]; [bar((x + s, y, z), (x + s, y + h, z), .018, 'gate') for x, s in ((x0, .10), (x1, -.10))]; bar((x0, y + h, z), (x1, y + h, z), .035, 'gate'); [bar((x0, y + h - e, z), (x1, y + h - e, z), .006, 'gate') for e in (.12, .22, .32)]
# ---- the round: down over a glass slope, along the low grey roofs, back up through a yard. Twelve roofs, one loop, open everywhere
tower('A', -9, 9, -12, 16, 0, 'clad'); tower('T', -9, 9, 16.1, 19.7, -3.3, 'conc2', 'memb', lip=.12, e=.2); tower('B', -9, 10, 19.8, 41, -.6, 'maroon', 'gravel2'); tower('C', -7.6, 4, 46, 54, -6.2, 'glassD', 'gravel', cope='white'); tower('D', -12, 13, 58.6, 90, -9.0, 'conc2', 'memb'); tower('E', 16.6, 34, 64, 90, -9.6, 'maroon', 'gravel2')
tower('F', 16.4, 21.4, 38.1, 60.6, -8.5, 'conc2', 'memb', lip=.16, e=.25); tower('G', 13.6, 33, 18, 38, -6.2, 'maroon'); tower('H', 13.4, 33, -8, 14.4, -7.4, 'conc2', 'paver', lip=.12); tower('P', 13, 29, -28, -11.6, -3.4, 'glassD', 'memb'); tower('N', -9, 9.4, -38, -15.6, -1.4, 'conc2', cope='white'); tower('K', -17, -12.6, -24, 31, -1.0, 'glassD', cope='white')
tower('J', -31, -15.6, 61, 90, -8.2, 'clad'); tower('L', -9, 12, 93.6, 113, -8.4, 'glassB', 'gravel2')
# A: gravel, dark coping, a clear lane down the middle
deck('A', 'A2', 4, 9, 5.5, 14, 2.3, 'clad', fins=True); acbox('A2', 5.6, 7.8, 9, 12, 1.1); plant('A', -7.9, -5.5, -3, .8, 1.15); cowl('A', -7.4, 3); cowl('A', -6.4, 3.4); cowl('A', -7.0, 4.4); ramp('A', -8.2, 7.6, 2.4, 3.4, 1.15); duct([(8.3, .42, -10.6), (8.3, .42, 1.2), (8.3, 3.0, 1.2), (8.3, 3.0, 6.4)], .34); wall('A', -.6, 2.6, -2.2, -1.75, .85, 'conc2'); flood('A', 3.2, 15); mark('A', .3, 9.6, 0, 'side'); mark('A2', 6.7, 7.2, 0, 'front', 0); box(-8.4, -8.2, .02, .10, -11, 6, 'steel', d=6)
# T: the light well between the first two roofs
ramp('T', 4.6, 16.4, 3.0, 3.1, 2.3); [slats(side('B', 'S', a, a + 3.1, -3.0, -1.35, 'pale'), .1, .1, 3.0, 1.55) for a in (-7.4, -4.0, -.6)]; pipes(side('A', 'N', -8.6, 8.6, -3.2, -.5), 1.2, 4, 2.4); cowl('T', -7, 18); swing(-6.6, 17.9, -2.6, 17.9, 2.30, [[(-6.6, .30, 15.8), (-6.6, -.30, 20.02)], [(-2.6, .30, 15.8), (-2.6, -.30, 20.02)]])
# B: dark gravel with moss, a mast, a parapet, and the glass slope behind it
lattice('B', 6.6, 28.4); deck('B', 'B2', 3.4, 10, 33.4, 41, 2.3, 'conc', top='memb'); wall('B', -7.6, 2.6, 38.9, 39.35, .85, 'conc'); wall('B', -4.6, .4, 30.6, 31.1, .95, 'conc2'); plant('B', -7, -4.8, 23, 26.4, 1.15); cowl('B', 2.6, 23); cowl('B', 3.4, 23.8); duct([(9.2, -.2, 21.4), (9.2, -.2, 32.6)], .32); mark('B', -2.2, 27.4, 0, 'back'); flood('B', 2.8, 37.4); mark('B2', 6.4, 39, .4, 'double')
slide(-7.6, 2.6, 41.1, 46, -.95, -5.1); box(-15.6, -8.0, GY, 7.5, 40, 58, 'glassD', 'conc2', 3); BOX.append(dict(n='block', x0=-15.6, x1=-8.0, y0=GY, y1=7.5, z0=40, z1=58)); [box(-15.72, -7.88, y, y + .24, 39.88, 58.12, 'coping', d=3) for y in np.arange(-9, 8, 3.)]; [box(-8.0, -7.86, GY + 40, 7.5, z - .10, z + .10, 'coping', d=3) for z in np.arange(41, 58, 2.1)]
wall('C', -6.8, -2, 48.6, 49.05, .8, 'conc2'); cowl('C', 2.8, 47.6); mark('C', -1.4, 51.6, 0, 'dive')
# D: the grey roof
seams('D'); seams('D', 'x', 6.); [patch('D', *a) for a in ((-3.6, 1.2, 62, 65.4), (7, 11, 70, 73), (-9, -6, 80, 85), (1.5, 3.2, 86, 88.4))]; deck('D', 'D2', -12, -5.2, 64, 76, .85, 'memb2', lip=.05, top='memb'); seams('D2'); f = deck('D', 'D3', 6.6, 11.6, 61.6, 66.8, 2.6, 'board', lip=.10, top='memb'); [boards(g) for g in f]; door(quad((6.6 - .05, -9.0, 63), (0, 0, 2.2), (0, 2.4, 0), 'board', 12), .5, sign='no'); planter('D', -3.4, -.8, 70, 71.2); planter('D', 1.4, 4.0, 72.6, 73.8); planter('D', -3.4, -.8, 74.6, 75.8)
f = deck('D', 'D4', -3.2, 4.2, 80, 86, 2.6, 'conc', lip=.10, top='memb'); door(f[1], 4.9, sign='exit'); pipes(f[1], .8, 4); pipes(f[3], 1.4, 3); box(-3.5, 4.5, -6.62, -6.38, 79.7, 86.3, 'coping', d=10, bottom=True); BOX.append(dict(n='slab', x0=-3.5, x1=4.5, y0=-9.0, y1=-6.38, z0=79.7, z1=86.3)); [flood('D', *a) for a in ((-4.6, 78.6), (5.6, 78.6), (12, 69))]; [cowl('D', *a) for a in ((9, 76), (9.9, 76.6), (9.2, 77.5), (-9, 78))]; duct([(12.1, -8.6, 71), (12.1, -8.6, 88.6)], .34); acbox('D2', -10.6, -8, 67, 71, 1.1); mark('D', -2.1, 66, 0, 'kong'); mark('D4', .5, 84.6, 0, 'front', .02); swing(14.8, 77, 14.8, 81, -6.65, [[(12.8, -8.7, 77), (16.82, -9.3, 77)], [(12.8, -8.7, 81), (16.82, -9.3, 81)]]); mark('D', 9.6, 79, 1.57, 'bar')
# E: dark red walls in two steps, moss on the gravel
deck('E', 'E2', 22, 34, 74, 90, 2.4, 'maroon', top='gravel2'); deck('E2', 'E3', 26.6, 34, 79, 90, 2.35, 'maroon', top='gravel2'); wall('E', 18, 24, 69.4, 69.9, .95, 'maroon'); plant('E', 28, 32, 66, 69, 1.15); cowl('E', 26, 71); fan('E', 20, 84); fan('E', 20, 86); mast('E3', 32.6, 88, 6); acbox('E3', 28.4, 31, 83, 86, 1.1); mark('E3', 30, 80.6, 3.14, 'layout'); mark('E', 19, 73, 3.14, 'front')
# F: a narrow machine roof with four big fans; the wall at its end is climbed
[bigfan('F', *a) for a in ((18.0, 56), (19.8, 52.2), (18.0, 48.4), (19.8, 44.6))]; seams('F', 'x', 3.); duct([(21.0, -8.1, 41), (21.0, -8.1, 59.8)], .26, solid=False); mark('F', 18.9, 41.6, 3.14, 'climb')
# G: gravel, two steps up, units to run over
deck('G', 'G2', 13.6, 23, 24, 34, 2.3, 'maroon'); acbox('G', 26, 29, 27.4, 30.6, 1.15); wall('G', 25, 29.6, 33, 33.45, .9, 'conc2'); box(25.4, 26, -6.2, -5.65, 24.6, 25.8, 'conc', solid=True, name='block'); acbox('G', 26.6, 29.4, 21.2, 23.6, 1.2, 'duct'); plant('G2', 15, 17.4, 27, 31, 1.15); cowl('G', 31.6, 25); cowl('G', 31.6, 26.2); duct([(32.3, -5.85, 19), (32.3, -5.85, 36.6)], .30); mark('G2', 20.6, 26, 3.14, 'webster'); mark('G', 24.4, 20.4, 3.14, 'long')
# H: the yard: wet slabs, white walls with pipes, steel stairs to a landing, a ribbed wall above it
f = deck('H', 'HW', 29.4, 33, -8, 12, 2.6, 'corr', top='memb'); pipes(f[3], 5, 5, r=.07, gap=.24); pipes(f[3], 12.6, 3); door(f[3], 9.2, sign='no'); f = deck('H', 'H2', 13.4, 25, -8, 1.6, 2.6, 'conc', top='memb'); door(f[0], 2.2, sign='exit'); slats(f[0], 4.2, .5, 6.4, 1.9); stairs('H', 21.2, 1.7, 1.7, 3.9, 2.6, 'S'); f = deck('H2', 'H3', 13.4, 25, -8, -3.4, 2.4, 'corr', top='memb'); [corrugate(g) for g in f]; seams('H3'); cowl('H3', 16, -6); planter('H', 15, 17.4, 6.4, 8.2, .8); acbox('H', 14.4, 16.6, 10.6, 13, 1.15); rail('H2', 14, 1.4, 21, 1.4); BOX.append(dict(n='rail', x0=23.2, x1=25, y0=-4.8, y1=-3.76, z0=1.36, z1=1.44)); rail('H2', 23.2, 1.4, 25, 1.4); mark('H', 24.4, 11.6, 3.14, 'cork'); mark('H3', 19.2, -5.4, 3.14, 'full')
# P: the pale blue plant house, and the gate
f = deck('P', 'P2', 17.4, 25, -22.4, -16.4, 2.5, 'aqua', lip=.10, top='memb'); [slats(g, .5, .35, g['lu'] / 2 - .1, 2.1) or slats(g, g['lu'] / 2 + .1, .35, g['lu'] - .5, 2.1) for g in f]; duct([(27.6, -2.95, -13), (27.6, -2.95, -20), (27.6, -.2, -20), (24.9, -.2, -20)], .36); duct([(28.4, -2.95, -13), (28.4, -2.95, -26.4)], .36); gate('P', 14, 16.4, -19.4); seams('P'); cowl('P', 15, -26); plant('P', 18, 22, -27, -24.6, 1.15); mark('P2', 19, -19.4, -1.57, 'side'); mark('P', 21, -13.6, 3.14, 'climb')
# N: gravel with a pale coping
deck('N', 'N2', -9, -3, -35, -26, 2.3, 'conc', cope='white'); wall('N', 0, 6, -24.4, -23.95, .9, 'conc'); acbox('N', 4.4, 7.4, -34, -30.6, 1.15); ramp('N', 6, -20.6, 2.4, 3.2, 1.1); cowl('N', -7.6, -22); cowl('N', -6.8, -21.4); swing(-5.4, -13.8, -1.4, -13.8, .95, [[(-5.4, -1.1, -15.86), (-5.4, .30, -11.8)], [(-1.4, -1.1, -15.86), (-1.4, .30, -11.8)]]); mark('N', -3.4, -20, 0, 'bar'); mark('N2', -5.6, -28, 0, 'back')
# K: a long narrow terrace in the shade of a dark tower
box(-33, -17.1, GY, 6.4, -26, 33, 'glassD', 'conc2', 3); BOX.append(dict(n='block', x0=-33, x1=-17.1, y0=GY, y1=6.4, z0=-26, z1=33)); [box(-33.1, -16.98, y, y + .24, -26.1, 33.1, 'coping', d=3) for y in np.arange(-13, 7, 3.2)]; [box(-17.1, -16.94, GY + 40, 6.4, z - .10, z + .10, 'coping', d=3) for z in np.arange(-25, 33, 2.4)]; wall('K', -16.4, -13.4, 6, 6.45, .85, 'conc'); acbox('K', -16.4, -14.2, 13, 16.4, 1.15); wall('K', -16.4, -13.4, 22, 22.45, .95, 'conc'); cowl('K', -16.2, -6); cowl('K', -16.2, -5); plant('K', -16.6, -14.6, -14, -11, 1.15); mark('K', -14.4, 1, 0, 'full'); mark('K', -14.6, 27, 1.2, 'side')
deck('J', 'J2', -31, -24, 74, 90, 2.4, 'clad', fins=True); wall('J', -22.6, -17.4, 70, 70.45, .9); plant('J', -22, -18.6, 78, 81.6, 1.15); acbox('J2', -29, -26.4, 80, 84, 1.15); fan('J', -18, 86); fan('J', -20, 86); mark('J', -19, 66, 1.57, 'front'); duct([(-30.2, -7.8, 62), (-30.2, -7.8, 73.4)], .34)
deck('L', 'L2', 4, 12, 102, 113, 2.4, 'maroon'); wall('L', -6, .6, 98, 98.45, .95); ramp('L', -7.6, 101, 2.4, 3.4, 1.15); plant('L2', 7, 10, 106, 109.6, 1.15); fan('L', -6, 108); fan('L', -4, 108); mark('L', 1.6, 101, 3.14, 'back'); lattice('L2', 5.6, 111, 8, .7)
beam(-12.8, -8.8, .3, -4.6, -4.15, 'yellow'); beam(-15.8, -11.8, -8.55, 83, 83.45, 'yellow')
# lit rooms: down in the shade between the houses
for n, w in (('A', 'W'), ('B', 'W'), ('C', 'N'), ('D', 'S'), ('K', 'E'), ('N', 'N'), ('G', 'N'), ('E', 'S'), ('F', 'W'), ('P', 'N'), ('A', 'E'), ('H', 'N')):
    x0, x1, z0, z1, y = ROOF[n]; a0, a1 = (x0, x1) if w in 'NS' else (z0, z1)
    for fl in range(3, 15):
        for a in np.arange(a0 + .8, a1 - 2.2, 1.5):
            if rnd(0, 1) < .13: q = side(n, w, a, a + 1.42, y - 3 * fl - .9, y - 3 * fl + 1.2, 'lit' if rnd(0, 1) < .6 else 'lit2', .3); [decal(q, (e, 0), (e + .05, 0), (e + .05, 2.1), (e, 2.1), 'dark', .01) for e in (.45, .95)]
NEAR = len(Q)
# ---- all round: towers that stand higher, a low town far below, a river with docks
GR = quad((-560, GY, 620), (1120, 0, 0), (0, 0, -1120), 'street', .22)
def lie(x0, x1, z0, z1, m, h=.05): quad((x0, GY + h, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), m, .16)
def block(x, z, w, d, h, m, top='gravel2', den=.5):
    y = GY + h; _, s = box(x - w / 2, x + w / 2, GY, y, z - d / 2, z + d / 2, m, top, den)
    if h > 30:
        for a in (.03, .25, .5, .75): box(x - w / 2 - .25, x + w / 2 + .25, y - h * a - 1.2, y - h * a, z - d / 2 - .25, z + d / 2 + .25, 'coping', d=.4)
        box(x - w * .28, x + w * .28, y, y + 4.5, z - d * .28, z + d * .28, 'conc2', d=.6)
        for i in range(int(w / 6) + 1): e = x - w / 2 + i * w / (int(w / 6) + 1 - 1 or 1); [box(e - .18, e + .18, GY, y + .8, z + g - .18, z + g + .18, 'steel', d=.25) for g in (-d / 2, d / 2)]
        for i in range(int(d / 6) + 1): e = z - d / 2 + i * d / (int(d / 6) + 1 - 1 or 1); [box(x + g - .18, x + g + .18, GY, y + .8, e - .18, e + .18, 'steel', d=.25) for g in (-w / 2, w / 2)]
river = lambda x: 250 + 60 * math.sin(x * .0085 + .6) + .06 * x                                            # its middle; it is 90 m wide
XS = np.linspace(-560, 560, 41)
for a, b in zip(XS, XS[1:]): za, zb = river(a), river(b); quad((a, GY + .3, zb + 45 if 0 else max(za, zb) + 45), (b - a, 0, 0), (0, 0, -(90 + abs(za - zb))), 'water', .12)
WET = [(-150, -62, 150, 178), (58, 100, 20, 120), (-120, -92, -20, 90)]; [lie(*w, 'water', .3) for w in WET]
[lie(*w, 'park') for w in ((-240, -170, 60, 140), (120, 210, 140, 180), (-90, -50, -120, -70), (150, 260, -60, 10))]
BIG = [(-54, 14, 24, 26, 78, 'glassB'), (-58, 60, 22, 28, 70, 'glassD'), (-52, 108, 26, 24, 104, 'glass'), (-60, -34, 26, 30, 82, 'clad'), (62, 12, 24, 26, 112, 'glassB'), (46, -30, 22, 26, 104, 'glassD'), (50, 96, 24, 26, 92, 'glassB'), (-2, -72, 28, 28, 92, 'glassD'), (-40, -78, 24, 24, 78, 'maroon'), (40, -80, 26, 26, 90, 'glass'), (-92, 112, 22, 22, 70, 'conc2'), (88, 140, 20, 24, 62, 'clad'), (118, 60, 24, 24, 76, 'glassB'), (112, -30, 26, 22, 58, 'glassD'), (-140, 30, 22, 26, 64, 'glassB'), (-136, -50, 26, 24, 74, 'glassD')]
for x, z, w, d, h, m in BIG: w and block(x, z, w, d, h, m)
def rod(a, b, r, m, d=.35):                                                                              # a distant girder: four faces
    a, b = np.array(a, float), np.array(b, float); t = b - a; t /= np.linalg.norm(t); s = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); w = np.cross(s, t)
    for k in range(4): c0, c1 = [(math.cos(e) * s + math.sin(e) * w) * r * 1.3 for e in (k * math.pi / 2, (k + 1) * math.pi / 2)]; quad(a + c1, c0 - c1, b - a, m, d)
def pyramid(x, z, y, w, h):                                                                              # a roof of blue metal, ribs down its sides
    C_ = np.array([x, y + h, z]); c4 = [np.array(p, float) for p in ((x - w, y, z + w), (x + w, y, z + w), (x + w, y, z - w), (x - w, y, z - w))]; box(x - w - .6, x + w + .6, y - .8, y, z - w - .6, z + w + .6, 'white', d=.5)
    for a, b in zip(c4, c4[1:] + c4[:1]): q = quad(a, b - a, C_ - a, 'aqua', .6); q['q'] = C_ + (b - a) * .001; [rod(a + (b - a) * t, C_ + (a + (b - a) * t - C_) * .04, .09, 'pale', .3) for t in np.linspace(0, 1, 9)]
pyramid(62, 12, GY + 112, 12, 13); pyramid(-2, -72, GY + 92, 14, 17); rod((-2, GY + 108, -72), (-2, GY + 118, -72), .10, 'white')
def exo(x, z, w, d, h, lean, m='glassD', fl=3.9, sx=1):                                                  # a tower worn inside out: glass that leans back, girders and braces standing proud of it
    X0 = lambda t: x - sx * w / 2; X1 = lambda t: x + sx * (w / 2 - lean * max(0, (t - .30) / .70)); pt = lambda i, t, o=0.: np.array([(X0(t) - sx * o if i in (0, 3) else X1(t) + sx * o), GY + h * t, z + (d / 2 + o if i in (0, 1) else -d / 2 - o)]); T3 = (0, .30, .66, .86, 1.)
    for t0, t1 in zip(T3, T3[1:]):
        for i in range(4): i, k = (i, (i + 1) % 4) if sx > 0 else ((i + 1) % 4, i); a, b, c, e = pt(i, t0), pt(k, t0), pt(k, t1), pt(i, t1); q = quad(a, b - a, e - a, m, .5); q['q'] = c
    q = quad(pt(0 if sx > 0 else 1, 1), pt(1 if sx > 0 else 0, 1) - pt(0 if sx > 0 else 1, 1), (0, 0, -d), 'conc2', .5)
    n = int(h * .78 / fl)
    for j in range(n + 1):
        t = 1 - j * fl / h
        for i in range(4): rod(pt(i, t, .9), pt((i + 1) % 4, t, .9), .13 if j % 5 else .26, 'steel')
    for i in range(4):
        for e in (0, .25, .5, .75): f = lambda t: pt(i, t, .9) * (1 - e) + pt((i + 1) % 4, t, .9) * e; [rod(f(a), f(b), .24, 'pale' if e == 0 else 'steel') for a, b in zip((.22, .30), (.30, 1.04))]
        for j in range(0, n - 5, 5):
            a, b = 1 - j * fl / h, 1 - (j + 5) * fl / h; f = lambda t, e: pt(i, t, .95) * (1 - e) + pt((i + 1) % 4, t, .95) * e; rod(f(a, 0), f(b, .5), .16, 'steel'); rod(f(a, 1), f(b, .5), .16, 'steel')
    y = GY + h; c = (X0(1) + X1(1)) / 2; box(c - 2.4, c + 2.4, y, y + 7, z - 4, z + 4, 'pale', d=.6); [box(c + u - .8, c + u + .8, y, y + 10, z + v - .8, z + v + .8, 'steel', d=.5) for u in (-4.2, 4.2) for v in (-d * .36, d * .36)]; rod((c, y + 7, z), (c, y + 22, z), .14, 'white')
exo(14, 158, 34, 26, 150, 18); exo(-44, 176, 30, 24, 118, 12, sx=-1); BIG += [(14, 158, 40, 30), (-44, 176, 36, 28)]
for k, (w, h) in enumerate(((30, 66), (24, 84), (17, 98), (10, 108))): block(-20, 146 + k * 1.5, w, w * .8, h, 'clad' if k % 2 else 'glassB')       # a stepped one between them
BIG += [(-20, 148, 34, 30)]
taken = [(r[0] - 9, r[1] + 9, r[2] - 9, r[3] + 9) for r in ROOF.values()] + [(b[0] - b[2] / 2 - 7, b[0] + b[2] / 2 + 7, b[1] - b[3] / 2 - 7, b[1] + b[3] / 2 + 7) for b in BIG] + [(a - 4, b + 4, c - 4, d + 4) for a, b, c, d in WET] + [(-240, -170, 60, 140), (120, 210, 140, 180), (150, 260, -60, 10)]
for gx in np.arange(-430, 431, 23.):
    for gz in np.arange(-330, 520, 23.):
        x, z = gx + rnd(-3, 3), gz + rnd(-3, 3); w, d = rnd(11, 18), rnd(11, 18); far = math.hypot(x, z - 40)
        if abs(z - river(x)) < 45 + d / 2 + 6 or far > 430 or any(a < x < b and c < z < e for a, b, c, e in taken): continue
        h = rnd(7, 16) if rnd(0, 1) < .78 else rnd(18, 42); m = random.choice(('townA', 'townB', 'townC', 'conc2', 'townB') if h < 18 else ('glassD', 'conc2', 'glassB', 'clad', 'townB')); y = GY + h; box(x - w / 2, x + w / 2, GY, y, z - d / 2, z + d / 2, m, random.choice(('gravel2', 'gravel', 'conc2')), .3)
        if far < 260: a, b = x + rnd(-3, 3), z + rnd(-3, 3); box(a - 2, a + 2, y, y + 2.6, b - 2, b + 2, 'conc2', d=.4)
used = []
LEAF = False; T_ = TOP; TOP = {}
exec(part('# ---- light atlas: shelves').replace('sun=SUN.tolist()', 'sun=SUN.tolist(), slopes=SLOPE, bars=BARS, marks=MARK'))
