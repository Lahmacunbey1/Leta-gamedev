"""The things of Ebbrock. Every builder starts with its one sentence and returns the moving parts by name. Units: metres."""
from kit import *

def lighthouse(p):
    """It leans because the miners took the salt from under one side, and it is still propped, not repaired."""
    rock(2.6, (0, 0, -.5), STONE, p, 3, .45); g = grp(p, (0, 0, .35), (0, 6, 0))
    lathe([(1.5, 0), (1.55, .25), (1.38, .3)], STONE, g, seg=12, bevel=.03)
    for a, b, r, s, c in ((.3, 2.5, 1.32, 1.16, SALT), (2.5, 4.1, 1.18, 1.04, RUST), (4.1, 6.3, 1.03, .86, SALT)): lathe([(r, a), (s, b)], c, g, seg=12, bevel=.02)
    for h, r in ((2.5, 1.2), (4.1, 1.07)): lathe([(r, h - .05), (r + .05, h), (r, h + .05)], IRON, g, seg=12)
    lathe([(.86, 6.3), (1.28, 6.5), (1.28, 6.62)], LIME, g, seg=12, bevel=.02)
    for i in range(12):
        a = i / 12 * math.tau; x, y = 1.2 * math.cos(a), 1.2 * math.sin(a); cyl(.025, .5, (x, y, 6.86), IRON, g, seg=6)
        b = a + math.tau / 12; beam((x, y, 7.1), (1.2 * math.cos(b), 1.2 * math.sin(b), 7.1), .04, IRON, g)
        if i % 2: beam((.62 * math.cos(a), .62 * math.sin(a), 6.6), (.62 * math.cos(a), .62 * math.sin(a), 7.6), .06, IRON, g)
    lamp = lathe([(.36, 6.7), (.42, 7.1), (.36, 7.5)], mat(LAMP, glow=9), g, seg=12); lathe([(.95, 7.6), (.8, 7.75), (.12, 8.35), (.05, 8.8)], RUST, g, seg=12, bevel=.02)
    box((.62, .3, 1.15), (0, -1.33, .88), STONE, g); box((.46, .1, .98), (0, -1.47, .82), TEAL, g); cyl(.03, .06, (.14, -1.54, .8), LAMP, g, (90, 0, 0))
    for i in range(3): box((.9 - .1 * i, .32, .16), (0, -1.95 + .24 * i, -.02 + .15 * i), STONE, g, bevel=.03)
    for h, a in ((2, -.9), (3.3, -1.7), (5.2, -1.2)):
        r = 1.36 - .08 * h; q = grp(g, (r * math.cos(a), r * math.sin(a), h), (0, 0, math.degrees(a) + 90)); box((.36, .16, .52), (0, 0, 0), STONE, q); box((.22, .1, .38), (0, -.06, 0), mat(LAMP, glow=2.5), q)
    for y, t in ((-.9, 3.6), (0, 4.6), (.9, 3.6)): beam((3.1, y * 1.5, -.35), (1.2, y * .5, t), .2, WOOD, p); box((.5, .5, .2), (3.15, y * 1.5, -.35), STONE, p)
    beam((2.55, -1.2, .75), (2.55, 1.2, .75), .13, WOOD, p); return dict(lamp=lamp)

def hut(p, roof=RUST, lit=True):
    """The high-water line is painted on its legs, and everything the owner values hangs above it."""
    for x in (-1.3, 1.3):
        for y in (-1, 1): beam((x * 1.12, y * 1.15, 0), (x, y, 2.1), .2, WOOD, p); beam((x * 1.125, y * 1.155, 0), (x * 1.06, y * 1.075, 1.0), .225, WET, p)
    for y in (-1.06, 1.06): beam((-1.38, y, .5), (1.3, y, 1.8), .1, WOOD, p)
    beam((1.36, -1.08, .5), (1.32, 1.04, 1.8), .1, WOOD, p)
    for i in range(9): box((.36, 3.1 + .12 * ((i * 7) % 3 - 1), .1), (-1.6 + i * .4, -.15, 2.15), WOOD, p, bevel=.015)
    b = grp(p, (0, .1, 2.2)); W = '#C9BFA6'
    for i in range(7): box((2.5, 2.0, .235), (0, 0, .13 + i * .24), W if i != 3 else '#B7A98B', b, bevel=.02)
    mesh([(-1.25, -1, 1.7), (-1.25, 1, 1.7), (-1.25, .15, 2.75), (1.25, -1, 1.7), (1.25, 1, 1.7), (1.25, .15, 2.75)], [(0, 1, 2), (3, 4, 5), (0, 2, 5, 3), (1, 2, 5, 4), (0, 1, 4, 3)], W, b)
    for s, y0, z0 in ((-1, -1.28, 1.52), (1, 1.2, 1.5)):
        A, B = Vector((0, y0, z0)), Vector((0, .15, 2.86)); a = math.degrees(math.atan2(B.z - A.z, B.y - A.y))
        for i in range(7):
            c = roof if not (s < 0 and i == 4) else TEAL; q = (A + B) / 2; box((.42, (B - A).length, .07), (-1.29 + i * .43, q.y, q.z + (.03 if i % 2 else 0)), c, b, (a, 0, 0), .012)
    box((3.0, .2, .12), (0, .15, 2.92), IRON, b, bevel=.03); cyl(.11, 1.1, (.8, .55, 2.9), IRON, b); lathe([(.2, 0), (.03, .16)], IRON, b, (.8, .55, 3.47), seg=10)
    box((.66, .1, 1.3), (-.55, -1.03, .72), TEAL, b); box((.8, .08, .1), (-.55, -1.05, 1.42), WOOD, b); cyl(.03, .08, (-.32, -1.1, .7), LAMP, b, (90, 0, 0))
    box((.7, .1, .6), (.55, -1.02, .95), WOOD, b); box((.54, .1, .44), (.55, -1.05, .95), mat(LAMP, glow=3.2) if lit else IRON, b); box((.05, .12, .46), (.55, -1.06, .95), WOOD, b); box((.56, .12, .05), (.55, -1.06, .95), WOOD, b)
    for x in (-.8, -.35): beam((x, -2.3, 0), (x, -1.62, 2.2), .07, WOOD, p)
    for i in range(6): beam((-.8, -2.2 + i * .11, .3 + i * .36), (-.35, -2.2 + i * .11, .3 + i * .36), .06, WOOD, p)
    for i, (z, c) in enumerate(((1.75, RUST), (1.5, SALT), (1.68, RUST))): x = .7 + i * .28; beam((x, -1.55, 2.1), (x, -1.55, z), .025, IRON, p); rock(.13, (x, -1.55, z), c, p, i, 1, 2)
    return {}

def crane(p):
    """Built by people with timber and no money: its counterweight is a cage of the rock it lifts."""
    for i, (x, y, s) in enumerate(((-.6, -.55, 1.15), (.6, -.5, 1.05), (-.55, .6, 1.1), (.6, .6, 1.2))): box((s, s, .5), (x, y, .2), STONE, p, (0, 0, i * 3 - 4), .06)
    base = grp(p, (0, 0, .45)); lathe([(.75, 0), (.75, .16), (.6, .2)], IRON, base, seg=16, bevel=.02); turn = grp(base, (0, 0, .2))
    for y in (-.32, .32): beam((-.5, y, 0), (.05, y, 3.3), .2, WOOD, turn); beam((.55, y, 0), (.05, y, 3.3), .2, WOOD, turn); beam((-.28, y, 1.35), (.33, y, 1.35), .13, WOOD, turn); beam((-.62, y, .08), (.68, y, .08), .2, WOOD, turn)
    cyl(.09, .95, (.05, 0, 3.3), IRON, turn, (90, 0, 0))
    drum = grp(turn, (.02, 0, .85)); cyl(.2, .5, (0, 0, 0), WOOD, drum, (90, 0, 0)); [cyl(.3, .05, (0, y, 0), IRON, drum, (90, 0, 0)) for y in (-.24, .24)]; cyl(.03, 1.1, (0, 0, 0), IRON, drum, (90, 0, 0)); beam((0, -.55, 0), (.3, -.55, 0), .05, IRON, drum); beam((.3, -.55, 0), (.3, -.75, 0), .05, WOOD, drum)
    jib = grp(turn, (.05, 0, 3.3))
    for y in (-.2, .2): beam((-1.7, y, 0), (3.5, y * .4, .1), .15, WOOD, jib)
    for i in range(5): x = -1 + i * .95; w = .21 - .03 * max(0, x) ; beam((x, -w, .03), (x + .45, w, .04), .07, WOOD, jib)
    beam((0, 0, .1), (0, 0, .95), .13, WOOD, jib); beam((0, 0, .92), (3.3, 0, .16), .035, IRON, jib); beam((0, 0, .92), (-1.6, 0, .08), .035, IRON, jib)
    cyl(.17, .1, (3.4, 0, .08), IRON, jib, (90, 0, 0), 16)
    cage = grp(jib, (-1.55, 0, -.1)); [beam((x, y, -.95), (x, y, .1), .06, IRON, cage) for x in (-.36, .36) for y in (-.36, .36)]; [box((.84, .84, .06), (0, 0, z), IRON, cage) for z in (-.95, -.05)]
    for i in range(7): rock(.23, (.2 * math.cos(i * 2.4), .2 * math.sin(i * 2.4), -.75 + .09 * i), SALT, cage, i, .9)
    return dict(base=base, turn=turn, jib=jib, drum=drum)

def crate(p, loc=(0, 0, 0)):
    g = grp(p, loc); box((.8, .8, .66), (0, 0, .35), '#B98C5E', g, bevel=.01)
    for z in (.06, .35, .64): [box((.9, .05, .13), (0, y, z), WOOD, g) for y in (-.42, .42)]; [box((.05, .9, .13), (x, 0, z), WOOD, g) for x in (-.42, .42)]
    for x in (-.4, .4): [box((.1, .07, .74), (x, y, .36), IRON, g) for y in (-.44, .44)]
    heap(.36, .22, (0, 0, .67), SALT, g); return g

def bell(p):
    """Nobody rings it: the rising water lifts a float, and the float rings the bell."""
    P = [(1.05 * math.cos(a), 1.05 * math.sin(a), 0) for a in (-.5, 1.6, 3.7)]; T = (0, 0, 3.0)
    for i, q in enumerate(P): beam(q, (q[0] * .06, q[1] * .06, 3.05), .17, WOOD, p); beam(q, tuple(q[k] + (T[k] - q[k]) * .3 for k in range(3)), .195, WET, p); rock(.34, q, STONE, p, i + 2, .6)
    m = [tuple(q[k] + (T[k] - q[k]) * .42 for k in range(3)) for q in P]; [beam(m[i], m[(i + 1) % 3], .1, WOOD, p) for i in range(3)]
    lathe([(.26, 2.95), (.26, 3.05), (.05, 3.35)], IRON, p, seg=10); b = grp(p, (0, 0, 2.8)); beam((0, 0, 0), (0, 0, .2), .06, IRON, b)
    lathe([(.08, 0), (.2, -.05), (.26, -.3), (.32, -.52), (.45, -.68), (.43, -.72), (.3, -.6)], mat('#B5863B', .35, .85), b, seg=20, smooth=True)
    f = grp(p, (0, 0, 0)); beam((0, 0, .55), (0, 0, 2.05), .05, IRON, f); rock(.1, (0, 0, 2.05), IRON, f, 1, 1); lathe([(.08, .2), (.36, .3), (.4, .5), (.36, .7), (.08, .8)], RUST, f, seg=14, smooth=True); lathe([(.405, .46), (.405, .56)], SALT, f, seg=14)
    lathe([(.14, 1.28), (.18, 1.3), (.18, 1.38), (.14, 1.4)], IRON, p, seg=12); return dict(bell=b, float=f)

def boat(p):
    """Three owners, three repairs: every patch is a different paint."""
    S = [(-2.0, .08, .95, .5), (-1.6, .42, .72, .18), (-.8, .72, .6, .02), (.2, .78, .58, 0), (1.1, .68, .62, .04), (1.8, .5, .74, .14)]; v, f = [], []
    for k in (1, .86):
        for x, w, h, z in S: v += [(x * (.98 if k < 1 else 1), y * w * k, z + (h - z) * t + (0 if k == 1 else .07 * (1 - t))) for y, t in ((-1, 1), (-.86, .5), (-.4, .08), (.4, .08), (.86, .5), (1, 1))]
    n = len(S) * 6
    for i in range(len(S) - 1):
        for j in range(5): a = i * 6 + j; f += [(a, a + 1, a + 7, a + 6), (n + a, n + a + 6, n + a + 7, n + a + 1)]
        for j in (0, 5): a = i * 6 + j; f.append((a, a + 6, n + a + 6, n + a))
    for e in (0, len(S) - 1): f += [(e * 6 + j, e * 6 + j + 1, n + e * 6 + j + 1, n + e * 6 + j) for j in range(5)] ; f.append(tuple(e * 6 + j for j in range(6)))
    mesh(v, f, TEAL, p)
    for s in (-1, 1):
        for i in range(len(S) - 1): a, b = S[i], S[i + 1]; beam((a[0], s * a[1], a[2] + .02), (b[0], s * b[1], b[2] + .02), .1, SALT, p)
    box((.7, .04, .2), (.25, -.735, .4), RUST, p, (14, 0, -1)); box((.5, .04, .18), (1.05, -.67, .36), LIME, p, (14, 0, 9)); box((.42, .04, .16), (-.75, -.68, .4), WOOD, p, (14, 0, -7))
    for x, w in ((-.9, 1.25), (.2, 1.42), (1.15, 1.2)): box((.26, w, .06), (x, 0, .44), WOOD, p)
    beam((-.35, 0, .1), (-.35, 0, 2.7), .1, WOOD, p, True); beam((-.35, 0, 2.35), (1.7, .12, 1.15), .08, WOOD, p, True)
    A, B = Vector((-.3, 0, 2.2)), Vector((1.66, .12, 1.05)); n = 9; P = [A + (B - A) * i / n for i in range(n + 1)]
    for i in range(n): r = .17 * math.sin((i + .9) / (n + .8) * math.pi) + .05; o = beam(P[i], P[i + 1] + (B - A) * .01, r * 2, LIME if i != 5 else RUST, p, True)
    for i in (2, 4, 7): o = beam(P[i] - (B - A) * .012, P[i] + (B - A) * .012, .40, IRON, p, True)
    beam((-.35, 0, 2.66), (-1.95, 0, .95), .025, IRON, p)
    for s in (-1, 1): beam((-.7, s * .3, .52), (1.7, s * .45, .62), .05, WOOD, p); box((.42, .15, .03), (1.75, s * .46, .63), WOOD, p)
    return {}

def pans(p, n=3):
    """You read the days in it from left to right: sea, brine, salt."""
    C = [mat('#3E8F95', .12, 0, .05), mat('#D58C7C', .18, 0, .06), mat(SALT, .9)]
    box((n * 1.7 + .3, 3.7, .16), (0, 0, .05), '#A99F8A', p, bevel=.05)
    for i in range(n):
        for j in range(2):
            x, y = (i - (n - 1) / 2) * 1.7, (j - .5) * 1.75; c = C[min(2, i + (j and i == 0))]; box((1.5, 1.55, .06), (x, y, .15), c, p, bevel=0)
            if c is C[2]: heap(.42, .4, (x - .3, y + .3, .17), SALT, p, i + j); heap(.26, .25, (x + .35, y - .3, .17), SALT, p, i + j + 5)
    for i in range(n + 1): box((.17, 3.6, .26), ((i - n / 2) * 1.7, 0, .16), STONE, p, bevel=.03)
    for y in (-1.77, 0, 1.77): box((n * 1.7 + .15, .17, .26), (0, y, .16), STONE, p, bevel=.03)
    for i in range(1, n): x = (i - n / 2) * 1.7; box((.24, .5, .05), (x, -.9, .42), WOOD, p); box((.06, .42, .34), (x, -.9, .3), RUST, p); beam((x, -.9, .4), (x, -.9, .78), .05, IRON, p); beam((x, -1.05, .78), (x, -.75, .78), .05, IRON, p)
    beam((n * .85 - .55, -.7, .2), (n * .85 - .1, -.05, 1.25), .06, WOOD, p); box((.55, .05, .22), (n * .85 - .6, -.75, .22), WOOD, p, (0, 0, 55)); return {}

def cart(p):
    """Its wheels are as tall as its load, because the causeway is never quite dry."""
    w = []
    for s in (-1, 1):
        q = grp(p, (0, s * .78, .8))
        for i in range(24): a, b = i / 24 * math.tau, (i + 1) / 24 * math.tau; beam((.75 * math.cos(a), 0, .75 * math.sin(a)), (.75 * math.cos(b), 0, .75 * math.sin(b)), .1, IRON if i % 6 else RUST, q)
        for i in range(8): a = i / 8 * math.tau; beam((0, 0, 0), (.72 * math.cos(a), 0, .72 * math.sin(a)), .06, WOOD, q)
        cyl(.13, .2, (0, 0, 0), IRON, q, (90, 0, 0)); w.append(q)
    beam((0, -.8, .8), (0, .8, .8), .09, IRON, p); body = grp(p, (0, 0, .92)); box((1.9, 1.15, .1), (0, 0, 0), WOOD, body)
    for s in (-1, 1):
        for z in (.18, .4): box((2.05, .07, .19), (0, s * .6, z), WOOD if z < .3 else '#B98C5E', body, (s * 6, 0, 0))
        for x in (-.8, 0, .8): box((.1, .09, .56), (x, s * .65, .26), IRON, body)
        beam((.9, s * .42, .02), (2.7, s * .33, -.12), .09, WOOD, body)
    box((.07, 1.15, .42), (-1, 0, .26), WOOD, body); box((.07, 1.15, .42), (1, 0, .26), WOOD, body); h = heap(.62, .62, (0, 0, .2), SALT, body, 2); h.scale = (1.45, .88, 1)
    beam((2.68, -.42, -.12), (2.68, .42, -.12), .07, WOOD, body); beam((-.98, .5, .1), (-.98, .5, 1.5), .06, IRON, body); beam((-.98, .5, 1.5), (-1.3, .5, 1.5), .05, IRON, body)
    l = grp(body, (-1.28, .5, 1.48)); lathe([(.03, 0), (.12, -.08), (.12, -.1)], IRON, l, seg=8); lathe([(.085, -.1), (.1, -.22), (.085, -.34)], mat(LAMP, glow=8), l, seg=8); lathe([(.12, -.34), (.12, -.38)], IRON, l, seg=8); return dict(wheels=w, lamp=l, body=body)

def gate(p):
    """Thick leaves with a wedge edge: the harder the sea pushes, the tighter it shuts."""
    F = STONE; box((7.6, 1.7, .3), (0, 0, -.15), F, p, bevel=.04); L = []
    for s in (-1, 1):
        for i in range(5): box((1.3 + .12 * (i % 2), 1.45, .82), (s * 3.05, 0, .41 + i * .83), F, p, (0, 0, s * (i % 3 - 1) * .7), .05)
        box((.22, 1.0, 4.0), (s * 2.3, 0, 2), IRON, p)
        for z in (1.0, 3.0): box((.5, .62, .46), (s * 2.52, -.52, z), IRON, p, bevel=.04); [cyl(.045, .06, (s * (2.52 + dx), -.85, z + dz), LIME, p, (90, 0, 0), 6) for dx in (-.17, .17) for dz in (-.15, .15)]
    box((7.7, 1.55, .85), (0, 0, 4.6), F, p, bevel=.06); box((4.9, .5, .16), (0, -.6, 4.08), IRON, p); box((4.7, .7, .07), (0, 0, .03), IRON, p)
    for i in range(9): box((.27, .5, .02), (-2.15 + i * .54, -1.15, .02), LAMP if i % 2 else IRON, p, (0, 0, 24), 0)
    tongues = []
    for s in (-1, 1):
        l = grp(p, (0, 0, 0)); x = s * 1.12
        box((2.2, .5, 3.85), (x, 0, 2.02), RUST, l, bevel=.05); box((.16, .62, 3.85), (s * .09, 0, 2.02), IRON, l, bevel=.03)
        for z in (.55, 2.02, 3.5): box((2.05, .16, .24), (x + s * .05, -.31, z), '#A34424', l, bevel=.03); [cyl(.05, .05, (x + s * dx, -.41, z), LIME, l, (90, 0, 0), 6) for dx in (-.8, -.27, .27, .8)]
        box((.24, .14, 3.7), (s * 2.02, -.3, 2.02), '#A34424', l, bevel=.03); beam((s * .35, -.33, .75), (s * 1.9, -.33, 1.85), .14, '#A34424', l); beam((s * .35, -.33, 3.3), (s * 1.9, -.33, 2.2), .14, '#A34424', l)
        for x2, z, w, h in ((.5, .35, .5, .14), (1.4, .28, .35, .1)): box((w, .02, h), (s * x2, -.262, z), WET, l, bevel=0)
        L.append(l)
        for z in (1.0, 3.0): t = grp(p, (s * 2.05, -.5, z)); box((.95, .22, .2), (0, 0, 0), mat('#B9BDB8', .35, .8), t, bevel=.03); tongues.append(t); box((.34, .34, .36), (s * 1.62, -.44, z), IRON, l, bevel=.04)
    box((.5, .3, .72), (3.35, -.86, 1.35), IRON, p, bevel=.04); box((.36, .06, .24), (3.35, -1.02, 1.5), TEAL, p); beam((3.35, -.86, 1.7), (3.35, -.8, 4.2), .07, IRON, p)
    lever = grp(p, (3.35, -1.02, 1.2)); beam((0, 0, 0), (0, -.12, .28), .05, LIME, lever); rock(.06, (0, -.13, .3), RUST, lever, 1, 1)
    lamp = lathe([(.14, 0), (.17, .1), (.1, .25)], mat(LAMP, glow=5), p, (0, -.75, 4.2), (90, 0, 0), 12); return dict(leaves=L, tongues=tongues, lever=lever, lamp=lamp)

def pine(p, seed=0):
    """All of them bow the same way, so the player always knows where the wind comes from."""
    q = Vector((0, 0, 0)); 
    for i in range(4): n = q + Vector((.12 + .16 * i, .03 * math.sin(seed + i), .62)); beam(q, n, .17 - .03 * i, WOOD, p); q = n
    for i in range(4): rock(.62 - .1 * i, q + Vector((.42 - .27 * i, .1 * math.sin(seed * 3 + i * 2), -.42 + .27 * i)), '#4E6B4C' if i % 2 else '#5E7B52', p, seed + i, .55)

ALL = dict(lighthouse=lighthouse, hut=hut, crane=crane, bell=bell, boat=boat, pans=pans, cart=cart, gate=gate)
