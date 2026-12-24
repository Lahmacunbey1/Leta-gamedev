"""python3 film.py motion.json OUT first last step [width samples side]     renders the line with Cycles; frames are 60 per second, use step 2 for 30"""
import sys, os, json, math, random, time, numpy as np, bpy, bmesh
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../letadev/scripts')); import figure
BAKE, OUT, A, B, ST = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); WI, SP = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (720, 20); SIDE = len(sys.argv) > 8; os.makedirs(OUT, exist_ok=True); random.seed(4); rnd = random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; SUN = Vector((-.55, .38, .74)).normalized()
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes, t.links, t.nodes['Principled BSDF'], t.nodes['Material Output']
class N:                                                                                             # small helper: write shader maths as calls
    def __init__(s, t): s.t = t; s.p = t.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    def n(s, k, **i):
        x = s.t.nodes.new('ShaderNode' + k)
        for a, v in i.items():
            if a[0] == '_': setattr(x, a[1:], v); continue
            q = x.inputs[int(a[1:])] if a[0] == 'i' and a[1:].isdigit() else x.inputs[a]
            if hasattr(v, 'links') or isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, q)
            else: q.default_value = v
        return x
    def noise(s, sc, d=4, r=.55, v=None): return s.n('TexNoise', Vector=v or s.p, Scale=sc, Detail=min(d, 3), Roughness=r).outputs[0]
    def ramp(s, f, a, b): x = s.n('MapRange', _interpolation_type='SMOOTHSTEP', i0=f, i1=a, i2=b); return x.outputs[0]
    def mix(s, f, a, b):
        x = s.t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'
        for q, v in zip((x.inputs[0], x.inputs[6], x.inputs[7]), (f, a, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, q)
            else: q.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v
        return x.outputs[2]
    def m(s, op, a, b=0.): return s.n('Math', _operation=op, i0=a, i1=b).outputs[0]
HAZE = (.50, .62, .76)
def finish(h, L, bs, out, col, rough=.9, bump=None, bs_=.3, dist=.01, haze=True):
    if isinstance(col, tuple): bs.inputs['Base Color'].default_value = (*col, 1)
    else: L.new(col, bs.inputs['Base Color'])
    if isinstance(rough, float): bs.inputs['Roughness'].default_value = rough
    else: L.new(rough, bs.inputs['Roughness'])
    if bump is not None: b = h.n('Bump', Strength=bs_, Distance=dist, Height=bump); L.new(b.outputs[0], bs.inputs['Normal'])
    if haze: d = h.n('CameraData').outputs['View Distance']; f = h.m('SUBTRACT', 1., h.m('POWER', 2.718, h.m('MULTIPLY', d, -1 / 800.))); e = h.n('Emission', Color=(*HAZE, 1), Strength=.95); x = h.n('MixShader', i0=f, i1=bs.outputs[0], i2=e.outputs[0]); L.new(x.outputs[0], out.inputs[0])
def concrete(name, base, dark, joints=None, speck=0., leafy=False):
    m, t, _, L, bs, out = nodes(name); h = N(t); c = h.mix(h.ramp(h.noise(.55, 6, .6), .35, .7), base, dark); c = h.mix(h.m('MULTIPLY', h.ramp(h.noise(3.2, 8, .7), .5, .72), .45), c, tuple(x * .62 for x in dark)); bump = h.noise(55, 5, .7)
    if speck: v = h.n('TexVoronoi', Vector=h.p, Scale=speck); s = h.n('SeparateColor', i0=v.outputs['Color']); sz = h.m('LESS_THAN', v.outputs['Distance'], h.m('MULTIPLY', s.outputs[1], .62)); g = h.mix(s.outputs[0], (.20, .17, .15), (.74, .70, .64)); c = h.mix(h.m('MULTIPLY', sz, .8), c, g); bump = h.m('ADD', h.m('MULTIPLY', bump, .3), h.m('MULTIPLY', sz, .5))
    # rain streaks run down every upright face
    q = h.n('SeparateXYZ', i0=h.p); st = h.n('CombineXYZ', X=q.outputs[0], Y=q.outputs[1], Z=h.m('MULTIPLY', q.outputs[2], .09)); up = h.n('SeparateXYZ', i0=h.n('NewGeometry').outputs['Normal']); wall = h.m('LESS_THAN', h.m('ABSOLUTE', up.outputs[2]), .5); c = h.mix(h.m('MULTIPLY', h.m('MULTIPLY', h.ramp(h.noise(3.1, 6, .65, st.outputs[0]), .52, .74), .55), wall), c, tuple(x * .38 for x in dark))
    if joints:
        g = None
        for i, w in enumerate(joints):
            if not w: continue
            f = h.m('PINGPONG', h.m('ADD', q.outputs[i], .31 * w), w / 2); l = h.m('LESS_THAN', f, .011); g = l if g is None else h.m('MAXIMUM', g, l)
        c = h.mix(h.m('MULTIPLY', g, .75), c, (.10, .095, .09)); bump = h.m('SUBTRACT', h.m('MULTIPLY', bump, .4), g)
    finish(h, L, bs, out, c, .92, bump, .35, .012); return m
def brick(name, a, b, mortar=(.42, .39, .35), sc=1.):
    m, t, _, L, bs, out = nodes(name); h = N(t); q = h.n('SeparateXYZ', i0=h.p); nr = h.n('SeparateXYZ', i0=h.n('NewGeometry').outputs['Normal']); top = h.m('GREATER_THAN', h.m('ABSOLUTE', nr.outputs[2]), .5); uv = h.n('CombineXYZ', X=h.m('ADD', q.outputs[0], h.m('MULTIPLY', q.outputs[1], 1.)), Y=h.m('ADD', q.outputs[2], h.m('MULTIPLY', q.outputs[1], top))); k = h.n('TexBrick', Vector=uv.outputs[0], Color1=(*a, 1), Color2=(*b, 1), Mortar=(*mortar, 1), Scale=1., i5=.009 * sc); k.inputs['Brick Width'].default_value = .235 * sc; k.inputs['Row Height'].default_value = .078 * sc
    c = h.mix(h.m('MULTIPLY', h.ramp(h.noise(.9, 7, .65), .45, .75), .6), k.outputs[0], tuple(x * .35 for x in a)); finish(h, L, bs, out, c, .9, h.m('ADD', h.m('MULTIPLY', k.outputs[1], -1.), h.m('MULTIPLY', h.noise(60), .3)), .5, .01); return m
def plain(name, col, rough=.8, var=.25, sc=6., metal=0., bump=None, haze=True, d=.004):
    m, t, _, L, bs, out = nodes(name); h = N(t); c = h.mix(h.m('MULTIPLY', h.ramp(h.noise(sc, 6, .6), .4, .75), var), col, tuple(x * .4 for x in col)); bs.inputs['Metallic'].default_value = metal; finish(h, L, bs, out, c, rough, bump and h.noise(bump, 3), .4, d, haze); return m
def fabric(name, col, fold=9., weave=900., rough=.85, second=None):
    m, t, _, L, bs, out = nodes(name); h = N(t); g = h.n('TexCoord').outputs['Generated']; f = h.noise(fold, 3, .45, g); w = h.noise(weave / 5, 1, .5, g); c = h.mix(h.m('MULTIPLY', h.ramp(f, .55, .35), .30), col, tuple(x * .5 for x in col))
    if second: q = h.n('SeparateXYZ', i0=g); c = h.mix(h.m('MULTIPLY', h.m('GREATER_THAN', q.outputs[2], second[1]), h.m('LESS_THAN', q.outputs[2], second[2])), c, second[0])
    finish(h, L, bs, out, c, rough, h.m('ADD', f, h.m('MULTIPLY', w, .05)), .75, .035, False); bs.inputs['Sheen Weight'].default_value = .25; return m
M = dict(roof=concrete('roof', (.31, .285, .25), (.20, .185, .165), None, 34.), white=concrete('white', (.60, .575, .52), (.44, .42, .38), (1.55, 1.55, 0)), slab=concrete('slab', (.50, .48, .45), (.38, .365, .34), (2.4, 2.4, 1.2), 0), brick=brick('brick', (.36, .115, .06), (.47, .19, .10)), brick2=brick('brick2', (.40, .27, .18), (.50, .36, .25)), steel=plain('steel', (.32, .34, .35), .42, .5, 5, .8, 40.), rust=plain('rust', (.27, .10, .045), .85, .6, 7, .1, 60.), tar=plain('tar', (.045, .047, .05), .75, .4, 3, 0, 70.), wood=plain('wood', (.33, .19, .09), .8, .6, 9, 0, 30.), glass=plain('glass', (.05, .075, .09), .12, .3, .5), teal=plain('teal', (.03, .24, .25), .6, .35, 4), yellow=plain('yellow', (.75, .42, .03), .55, .3, 7), land=plain('land', (.10, .125, .055), 1., .6, .06), bark=plain('bark', (.10, .07, .05), .95, .5, 5), leafA=plain('leafA', (.52, .20, .025), .7, .5, 2.), leafB=plain('leafB', (.60, .33, .04), .7, .5, 2.), pine=plain('pine', (.035, .085, .04), .8, .6, 2.), paint=plain('paint', (.78, .76, .70), .8, .4, 3.))
mat = dict(suit=fabric('suit', (.018, .018, .021), 14, rough=.55), top=fabric('top', (.66, .59, .46), 5., second=((.55, .12, .035), .30, .42)), shorts=fabric('shorts', (.030, .115, .135), 9.), sock=fabric('sock', (.75, .74, .70), 30.), shoe=fabric('shoe', (.80, .27, .03), 22., rough=.6), sole=plain('sole', (.78, .76, .70), .6, .2, 30, haze=False), beanie=fabric('beanie', (.62, .30, .03), 40.), mask=plain('mask', (.80, .79, .75), .35, .08, 8, haze=False), dark=plain('dk', (.008, .008, .01), .2, 0, haze=False), pack=plain('pack', (.030, .115, .135), .6, .12, 9, bump=140., haze=False, d=.002), pack2=plain('pack2', (.022, .023, .026), .55, .1, 9, bump=140., haze=False, d=.002))
def box(x0, x1, y0, y1, z0, z1, m, bev=.02, top=None):                                                  # three.js axes in, Blender axes out
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = ((v.co.x + .5) * (x1 - x0) + x0, -((-v.co.y + .5) * (z1 - z0) + z0), (v.co.z + .5) * (y1 - y0) + y0)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, affect='EDGES', profile=.6)
    me = bpy.data.meshes.new('box'); bm.normal_update(); me.materials.append(M[m]); 
    if top: me.materials.append(M[top]); [setattr(f, 'material_index', 1) for f in bm.faces if f.normal.z > .9]
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('box', me); sc.collection.objects.link(o); return o
def cyl(x, y, z, r, h, m, r2=None, n=28):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h); me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); me.materials.append(M[m]); o = bpy.data.objects.new('c', me); o.location = (x, -z, y + h / 2); sc.collection.objects.link(o); [setattr(p, 'use_smooth', len(p.vertices) == 4) for p in me.polygons]; return o
# ---- the line itself (same numbers as course.js)
import re; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'course.js')).read(); R = {m[0]: list(map(float, m[1:])) for m in re.findall(r"n: '(\w+)', x0: ([-.\d]+), x1: ([-.\d]+), y0: ([-.\d]+), y1: ([-.\d]+), z0: ([-.\d]+), z1: ([-.\d]+)", src)}
for n, (x0, x1, y0, y1, z0, z1) in R.items():
    if n.startswith('roof'):
        w = 'brick' if n in ('roofA', 'roofC') else 'brick2'; box(x0, x1, y0, y1, z0, z1, w, .03, 'roof'); box(x0 - .08, x1 + .08, y1 - .34, y1 - .1, z0 - .08, z1 + .08, 'slab', .015)
        for s, xx in ((-1, x0), (1, x1)):
            box(xx - (.34 if s > 0 else 0), xx + (.34 if s < 0 else 0), y1, y1 + .55, z0, z1, w, .015); box(xx - (.42 if s > 0 else .08), xx + (.42 if s < 0 else .08), y1 + .55, y1 + .64, z0, z1, 'slab', .02)
            for k in range(int((z1 - z0) / 2.6)):
                for f in range(4): box(xx - .03 if s > 0 else xx - .05, xx + .05 if s > 0 else xx + .03, y1 - 2.6 - f * 3, y1 - 1.1 - f * 3, z0 + .8 + k * 2.6, z0 + 2. + k * 2.6, 'glass', 0)
        box(x0, x1, y1 - .001, y1 + .012, z1 - .32, z1, 'slab', .004); box(x0, x1, y1 - .001, y1 + .012, z0, z0 + .32, 'slab', .004)
box(*R['parapetA'][:2], 0, .95, *R['parapetA'][4:], 'white', .035); x0, x1, y0, y1, z0, z1 = R['stair']; box(x0, x1, -14, y1, z0, z1, 'white', .03, 'slab')
v = R['vent']; box(v[0], v[1], v[2] + .1, v[3] - .03, v[4], v[5], 'steel', .025); box(v[0] - .04, v[1] + .04, v[3] - .05, v[3], v[4] - .04, v[5] + .04, 'steel', .012)
for i in range(16): box(v[0] + .12 + i * .165, v[0] + .2 + i * .165, v[2] + .25, v[3] - .16, v[4] - .012, v[4] + .01, 'tar', 0)
c = R['curb']; box(*c, 'white', .03)
# paint on the stair wall: three swinging bands, somebody's one good afternoon
for k, m in enumerate(('teal', 'yellow', 'rust')):
    vs = []; fs = []
    for i in range(61): t = i / 60; xx = -4.3 + 7.3 * t; yy = -.95 + k * .30 + .42 * math.sin(t * 5.2 + .5) * (1 - .15 * k); vs += [(xx, -(z0 - .004), yy), (xx, -(z0 - .004), yy + .27)]
    me = bpy.data.meshes.new('p'); me.from_pydata(vs, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(60)]); me.materials.append(M[m]); sc.collection.objects.link(bpy.data.objects.new('p', me))
def pipe(P, r, m):
    cu = bpy.data.curves.new('pipe', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; s = cu.splines.new('POLY'); s.points.add(len(P) - 1); [setattr(q, 'co', (p[0], -p[2], p[1], 1)) for q, p in zip(s.points, P)]; cu.materials.append(M[m]); sc.collection.objects.link(bpy.data.objects.new('pipe', cu))
def ac(x, y, z): box(x - .5, x + .5, y + .12, y + .95, z - .4, z + .4, 'paint', .03); q = cyl(x, y + .95, z, .3, .03, 'tar'); box(x - .5, x + .5, y, y + .12, z - .3, z - .2, 'tar', 0); box(x - .5, x + .5, y, y + .12, z + .2, z + .3, 'tar', 0); pipe([(x + .4, y + .3, z + .4), (x + .4, y + .3, z + .8), (x + .4, y + .04, z + .8), (x + .4, y + .04, z + 3)], .03, 'steel')
def tank(x, y, z, r=1.05): [box(x + a * r * .6 - .05, x + a * r * .6 + .05, y, y + 1.5, z + b * r * .6 - .05, z + b * r * .6 + .05, 'rust', 0) for a in (-1, 1) for b in (-1, 1)]; cyl(x, y + 1.5, z, r, 1.7, 'wood', n=40); [cyl(x, y + 1.6 + k * .42, z, r + .015, .035, 'rust', n=40) for k in range(4)]; cyl(x, y + 3.2, z, r + .1, .6, 'rust', .05, 40)
def shed(x0, x1, y, z0, z1, h, m='brick', d=True): box(x0, x1, y, y + h, z0, z1, m, .02); box(x0 - .1, x1 + .1, y + h, y + h + .12, z0 - .1, z1 + .1, 'slab', .015); d and box((x0 + x1) / 2 - .45, (x0 + x1) / 2 + .45, y, y + 2, z0 - .03, z0 + .02, 'tar', .005)
ac(-3.6, 0, 1.4); ac(-3.6, 0, 3.); shed(3.1, 5.6, 0, 1.5, 4.8, 2.4, 'paint'); tank(-4., -1.7, 17); ac(3.4, -1.7, 11); ac(3.4, -1.7, 18.6); shed(-5.6, -3., -1.7, 9.5, 12.5, 2.3, 'brick'); tank(5.2, -1.7, 29.4); ac(-3.5, -1.7, 26.4); shed(-6.6, -3.8, -2.6, 48, 52, 2.6, 'paint'); tank(3.9, -2.6, 56, 1.2); ac(-5, -2.6, 58.5); shed(2.6, 5.6, -2.6, 66, 70, 2.5, 'brick'); ac(2, .5, 36.4) if 0 else None
pipe([(-4.4, .1, -8), (-4.4, .1, 6.1)], .05, 'rust'); pipe([(4.3, -1.6, 8.2), (4.3, -1.6, 21)], .06, 'steel'); pipe([(3.2 + .1, -1.6, 32.9), (3.2 + .1, 1.6, 32.9), (3.2 + .1, 1.6, 34)], .05, 'steel'); pipe([(5.3, -2.5, 44.2), (5.3, -2.5, 71)], .06, 'rust')
for x, y, z in ((-4.2, .5, 39), (4.8, -1.7, 20.5), (-4.6, 0, 5)): pipe([(x, y, z), (x, y + 3.2, z)], .02, 'steel'); [pipe([(x - .5 + k * .07, y + 3 - k * .2, z), (x + .5 - k * .07, y + 3 - k * .2, z)], .009, 'steel') for k in range(4)]
# ---- leaves, in heaps by the edges and thin in the middle
def cards(name, m, size, n, place, droop=.6):
    V, F = [], []
    for _ in range(n):
        p, q = place(); s = size * rnd(.6, 1.3); a = Matrix.Rotation(rnd(0, 6.3), 3, 'Z') @ Matrix.Rotation(rnd(-droop, droop), 3, 'X') @ Matrix.Rotation(rnd(-droop, droop), 3, 'Y'); i = len(V); V += [Vector(p) + (q @ (a @ Vector(c)) if q else a @ Vector(c)) for c in ((-s * .5, 0, 0), (0, -s * .32, s * .12), (s * .55, 0, 0), (0, s * .32, s * .12))]; F.append((i, i + 1, i + 2, i + 3))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(M[m]); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def ground():
    n, r = random.choice([(k, r) for k, r in R.items() if k.startswith('roof') or k == 'stair']); e = rnd(0, 1); x = rnd(r[0] + .4, r[1] - .4); z = rnd(r[4] + .1, r[5] - .1)
    if e < .6: x = (r[0] + .4 + abs(random.gauss(0, .5))) if rnd(0, 1) < .5 else (r[1] - .4 - abs(random.gauss(0, .5)))
    if n == 'roofA' and z > 6.1: z = rnd(-8, 6)
    return (x, -z, r[3] + .008), None
cards('leaves1', 'leafA', .085, 2600, ground, .25); cards('leaves2', 'leafB', .085, 2600, ground, .25)
# ---- the town around, the hills behind
def tree(kind):
    if kind == 'pine':
        def pl(): t = rnd(0, 1) ** .7; r = (1 - t) * 1.9 * (.75 + .25 * math.sin(t * 60)); a = rnd(0, 6.3); rr = r * rnd(.3, 1); return (rr * math.cos(a), rr * math.sin(a), 1 + t * 8.5 - rr * .35), None
        o = cards('pine', 'pine', .55, 3800, pl, .8)
    else:
        blobs = [(rnd(-1.1, 1.1), rnd(-1.1, 1.1), rnd(3, 6.6), rnd(.8, 1.5)) for _ in range(11)]
        def pl(): b = random.choice(blobs); v = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized() * b[3] * rnd(.6, 1); return (b[0] + v.x, b[1] + v.y, b[2] + v.z), None
        o = cards('tree', kind, .3, 4600, pl, 1.4)
    t = cyl(0, 0, 0, .16, 5, 'bark', .05); t.location = (0, 0, 2.5); bpy.context.view_layer.update(); me = o.data; b = bmesh.new(); b.from_mesh(me); tm = t.data.copy(); tm.transform(t.matrix_world); k = len(b.faces); b.from_mesh(tm); b.faces.ensure_lookup_table(); me.materials.append(M['bark']); [setattr(f, 'material_index', 1) for f in b.faces[k:]]; b.to_mesh(me); bpy.data.objects.remove(t); bpy.data.objects.remove(o); return me
TR = [tree('pine'), tree('leafA'), tree('leafB'), tree('pine')]
def plant(x, z, y, s): o = bpy.data.objects.new('t', random.choice(TR)); o.location = (x, -z, y); o.scale = (s, s, s * rnd(.9, 1.25)); o.rotation_euler.z = rnd(0, 6.3); sc.collection.objects.link(o)
GY = -14; box(-900, 900, GY - .5, GY, -300, 900, 'land', 0); box(-60, 60, GY - .1, GY + .02, -40, 130, 'slab', 0)
def house(x, z, w, d, h):
    y = GY + h; m = random.choice(('brick', 'brick2', 'paint', 'slab', 'brick')); box(x - w / 2, x + w / 2, GY, y, z - d / 2, z + d / 2, m, 0, 'roof' if m != 'slab' else 'tar'); box(x - w / 2 - .1, x + w / 2 + .1, y - .4, y - .1, z - d / 2 - .1, z + d / 2 + .1, 'slab', 0)
    for s in (-1, 1): box(x + s * w / 2 - .18, x + s * w / 2 + .18, y - .1, y + .5, z - d / 2, z + d / 2, m, 0); box(x - w / 2, x + w / 2, y - .1, y + .5, z + s * d / 2 - .18, z + s * d / 2 + .18, m, 0)
    V, F = [], []
    for s in range(3):
        L = w if s == 0 else d
        for k in range(int(L / 2.3)):
            for f in range(int(h / 3)):
                a = -L / 2 + 1.2 + k * 2.3; b = y - 2.7 - f * 3; i = len(V)
                V += [(x + a + p, -(z - d / 2 - .02), b + q) for p, q in ((0, 0), (1.2, 0), (1.2, 1.6), (0, 1.6))] if s == 0 else [(x + (s * 2 - 3) * (w / 2 + .02), -(z + a + p), b + q) for p, q in ((0, 0), (1.2, 0), (1.2, 1.6), (0, 1.6))]; F.append((i, i + 1, i + 2, i + 3))
    if F: me = bpy.data.meshes.new('w'); me.from_pydata(V, [], F); me.materials.append(M['glass']); sc.collection.objects.link(bpy.data.objects.new('w', me))
    if rnd(0, 1) < .45: shed(x - 1.5, x + 1, y, z - 1, z + 1.6, 2.2, random.choice(('paint', 'brick')))
    if rnd(0, 1) < .6: ac(x + rnd(-2, 2), y, z + rnd(-3, -1.5))
    if rnd(0, 1) < .3: tank(x + rnd(-1.5, 1.5), y, z + 2)
def saw(x, z, w, d, h):                                                                                 # a factory hall with a saw-tooth roof
    box(x - w / 2, x + w / 2, GY, GY + h, z - d / 2, z + d / 2, 'brick', 0); n = int(w / 3.4); V, F = [], []
    for k in range(n): a = x - w / 2 + k * w / n; b = a + w / n; i = len(V); y = GY + h; V += [(a, -(z - d / 2), y), (b, -(z - d / 2), y), (b, -(z - d / 2), y + 1.7), (a, -(z + d / 2), y), (b, -(z + d / 2), y), (b, -(z + d / 2), y + 1.7)]; F += [(i, i + 1, i + 2), (i + 5, i + 4, i + 3), (i, i + 2, i + 5, i + 3), (i + 1, i + 4, i + 5, i + 2)]
    me = bpy.data.meshes.new('s'); me.from_pydata(V, [], F); me.materials.append(M['rust']); sc.collection.objects.link(bpy.data.objects.new('s', me))
for r in range(3):
    for i in range(15):
        for s in (-1, 1): z = -12 + i * 14 + rnd(-2, 2); x = s * (14.5 + r * 15 + rnd(-1.5, 2)); house(x, z, rnd(9, 12), rnd(9, 12), rnd(8.5, 13.2 - r * 1.2) if r == 0 else rnd(7, 12.5))
for i in range(9): house(rnd(-7, 7), 82 + i * 15, rnd(10, 16), 11, rnd(6.5, 10.5) - i * .2)
saw(-24, 178, 34, 22, 11); saw(20, 215, 40, 24, 11); [cyl(x, GY, z, 1.5, h, 'brick', 1.05) for x, z, h in ((6, 168, 36), (12, 172, 33), (-34, 150, 27))]
for i in range(210): s = random.choice((-1, 1)); z = rnd(-10, 330); x = s * rnd(13, 120) if z < 200 else rnd(-150, 150); plant(x if abs(x) > 60 or z > 150 or 1 else 0, z, GY, rnd(1., 1.55))
def hills(dist, hgt, seed, m):
    from mathutils import noise as nz; V, F = [], []; nx, ny = 170, 26
    for j in range(ny):
        for i in range(nx): x = (i / (nx - 1) - .5) * 1500; t = j / (ny - 1); n = nz.fractal(Vector((x * .0045 + seed, t * 1.6, seed)), .9, 2.1, 7); e = nz.noise(Vector((x * .0021, seed * 3, 0))); V.append((x, -(dist + t * 260), GY + max(-3, math.sin(min(1, t * 1.25) * math.pi / 2) ** 1.3 * hgt * (1 + .75 * n + .5 * e))))
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]; me = bpy.data.meshes.new('h'); me.from_pydata(V, [], F); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; sc.collection.objects.link(bpy.data.objects.new('h', me))
m, t, _, L, bs, out = nodes('hill'); h = N(t); sl = h.n('SeparateXYZ', i0=h.n('NewGeometry').outputs['Normal']); c = h.mix(h.ramp(h.m('ADD', sl.outputs[2], h.m('MULTIPLY', h.noise(.03, 8, .7), .55)), .98, 1.2), (.30, .285, .27), (.075, .12, .045)); finish(h, L, bs, out, c, 1., h.noise(.05, 9, .7), 1., 9.); hills(360, 85, 3.1, m); hills(520, 135, 8.7, m)
# ---- light
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; h = N(t); d = h.n('TexCoord').outputs['Generated']; q = h.n('SeparateXYZ', i0=d); z = h.m('MAXIMUM', q.outputs[2], .035); pl = h.n('CombineXYZ', X=h.m('DIVIDE', q.outputs[0], z), Y=h.m('DIVIDE', q.outputs[1], z)); sky = h.mix(h.ramp(q.outputs[2], -.02, .55), (.52, .66, .82), (.085, .21, .50)); cl = h.n('TexNoise', Vector=pl.outputs[0], Scale=.55, Detail=9, Roughness=.56, Distortion=.25).outputs[0]; cl2 = h.n('TexNoise', Vector=h.n('VectorMath', _operation='ADD', i0=pl.outputs[0], i1=(.16, -.1, 0)).outputs[0], Scale=.55, Detail=9, Roughness=.56, Distortion=.25).outputs[0]
f = h.m('MULTIPLY', h.ramp(cl, .53, .68), h.ramp(q.outputs[2], .03, .16)); col = h.mix(h.ramp(h.m('SUBTRACT', cl, cl2), -.10, .10), (.62, .67, .75), (1.25, 1.22, 1.16)); t.links.new(h.mix(f, sky, col), t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = 1.05
def freeze_sky(size=2048):                                                                              # the clouds are drawn once into a picture; working them out for every ray cost more than everything else
    p = os.path.abspath(OUT + '/sky_%d.exr' % os.getpid()); s2 = bpy.data.scenes.new('sky'); s2.world = w; c = bpy.data.cameras.new('s'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; k = bpy.data.objects.new('s', c); k.rotation_euler = (math.pi / 2, 0, -math.pi / 2); s2.collection.objects.link(k); s2.camera = k; s2.render.engine = 'CYCLES'; s2.cycles.samples = 4; s2.render.resolution_x = size; s2.render.resolution_y = size // 2; s2.render.image_settings.file_format = 'OPEN_EXR'; s2.view_settings.view_transform = 'Raw'; s2.render.filepath = p; bpy.ops.render.render(write_still=True, scene='sky'); bpy.data.scenes.remove(s2); im = bpy.data.images.load(p); e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = im; t.links.new(e.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = 1.
freeze_sky()
l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.6; l.angle = math.radians(.7); l.color = (1, .925, .80); o = bpy.data.objects.new('sun', l); o.rotation_euler = SUN.to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o)
# ---- runner, kicked-up leaves, camera
data = figure.build(BAKE, os.environ.get('CACHE', OUT + '/cache'), mat); lf = bpy.data.meshes.new('lf'); lf.from_pydata([(-.045, 0, 0), (0, -.028, .01), (.05, 0, 0), (0, .028, .01)], [], [(0, 1, 2, 3)]); lf.materials.append(M['leafB'])
for e in data['log']:
    if e[1] not in ('land', 'trick', 'step') : continue
    for i in range(14 if e[1] == 'land' else 7 if e[1] == 'trick' else 2):
        o = bpy.data.objects.new('k', lf); sc.collection.objects.link(o); a = rnd(0, 6.3); s = rnd(.4, 1.6) * (1 if e[1] != 'step' else .6); vz = rnd(.8, 2.4) * (1 if e[1] != 'step' else .6); r0 = [rnd(0, 6) for _ in range(3)]
        for k in range(0, 61, 5): u = k / 60; z = e[3] + .02 + max(0, vz * u - 2.4 * u * u); o.location = (e[2] + math.cos(a) * s * u * .7, -(e[4] + math.sin(a) * s * u * .7), z); o.rotation_euler = [r + 7 * min(u, vz / 2.4) for r in r0]; o.keyframe_insert('location', frame=e[0] + k); o.keyframe_insert('rotation_euler', frame=e[0] + k)
        o.hide_render = False
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); cam = bpy.data.cameras.new('cam'); cam.sensor_fit = 'VERTICAL'; cam.angle = math.radians(62); cam.clip_end = 3000; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co; co.rotation_mode = 'QUATERNION'; pq = None
for i, m in enumerate(data['cam']):
    if i < A - 2 or i > B + 2: continue
    m = C @ Matrix([m[k::4] for k in range(4)]); p, qn, _ = m.decompose()
    if pq and pq.dot(qn) < 0: qn.negate()
    pq = qn.copy(); co.location = p; co.rotation_quaternion = qn; co.keyframe_insert('location', frame=i); co.keyframe_insert('rotation_quaternion', frame=i)
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = WI; r.resolution_y = WI * 16 // 9; r.use_motion_blur = True; r.motion_blur_shutter = .9; r.use_persistent_data = True; y = sc.cycles; y.samples = SP; y.use_adaptive_sampling = True; y.adaptive_threshold = .06; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_prefilter = 'FAST'; y.use_fast_gi = True; y.fast_gi_method = 'REPLACE'; y.ao_bounces_render = 1; sc.world.light_settings.distance = 6; y.max_bounces = 3; y.diffuse_bounces = 2; y.glossy_bounces = 1; y.caustics_reflective = y.caustics_refractive = False; y.use_light_tree = False; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', '4')); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .05; r.image_settings.file_format = 'PNG'
for f in range(A, B, ST):
    p = f'{OUT}/{f:05d}.png'
    if os.path.exists(p) and os.path.getsize(p): continue
    t0 = time.time(); sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True); print('frame', f, round(time.time() - t0, 1), flush=True)
