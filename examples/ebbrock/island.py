"""python3 island.py OUT [first last step] [width]   The map: one tide, low at frame 0, high at the middle. Loops."""
import sys, numpy as np; from props import *
N = 80; X0, X1, Y0, Y1, D = -10, 9, -6.6, 6.6, .075
WAY = [(-9.2, -3.6), (-7.2, -3.7), (-5.2, -2.7), (-3.4, -2.9), (-1.6, -2.1), (-.3, -1.5)]
PAD = [(-9.0, -3.6, .9, .42), (-.1, -1.4, .8, .42), (1.0, -3.0, .65, .4), (-1.5, 1.9, 1.35, .42), (4.6, 2.2, .85, 2.75), (2.0, .6, .6, 1.5), (3.3, .5, .6, 1.5), (2.7, 1.9, .55, 1.55), (3.1, -3.35, .5, .04), (4.4, -2.75, .5, .04), (2.35, -4.25, .45, .02)]   # x, y, radius, height
rnd = np.random.default_rng(4); G = rnd.random((64, 64))
def nz(x, y):
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: G[a % 64, b % 64]
    return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v
fb = lambda x, y: nz(x, y) * .55 + nz(x * 2.1 + 9, y * 2.1) * .3 + nz(x * 4.3, y * 4.3 + 5) * .15
st = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
def way(x, y):
    d = np.full(np.shape(x), 9.)
    for (a, b), (c, e) in zip(WAY, WAY[1:]): t = np.clip(((x - a) * (c - a) + (y - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2), 0, 1); d = np.minimum(d, np.hypot(x - a - t * (c - a), y - b - t * (e - b)))
    return d
def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); w = fb(x * .55, y * .55) - .5
    blob = lambda cx, cy, rx, ry, k=.9: 1 - np.hypot((x - cx) / rx, (y - cy) / ry) + w * k
    h = -.95 + .25 * w + .72 * st(blob(-.8, -.8, 8.2, 5.2) * 1.8)                         # sand banks that dry at low water
    h += .62 * st(blob(1.4, .4, 5.4, 3.9) * 5); h += 1.12 * st(blob(3.1, 1.2, 3.3, 2.1, .6) * 9); h += 1.2 * st(blob(4.7, 2.2, 1.7, 1.35, .5) * 7)
    h = np.maximum(h, -1 + 1.45 * st(blob(-10, -4.2, 2.6, 2.3, .7) * 4)); h += .07 * (fb(x * 2, y * 2) - .5)
    for a, b, r, z in PAD: k = st((r * 1.35 - np.hypot(x - a, y - b)) / (r * .4)); h = h * (1 - k) + z * k
    return np.maximum(h, .06 - 1.3 * np.clip(way(x, y) - .24, 0, 1) ** .8 * 1.3)
H = lambda x, y: float(height(x, y))
level = lambda t: .0 - .30 * math.cos(math.tau * t); dusk = lambda t: ease((.5 - .5 * math.cos(math.tau * t)) * 1.25 - .2)

def terrain():
    xs, ys = np.arange(X0, X1 + D / 2, D), np.arange(Y0, Y1 + D / 2, D); x, y = np.meshgrid(xs, ys); jx, jy = (rnd.random(x.shape) - .5) * D * .55, (rnd.random(x.shape) - .5) * D * .55
    jx[:, [0, -1]] = 0; jy[[0, -1]] = 0; x, y = x + jx, y + jy; z = height(x, y); ny, nx = x.shape; v = np.stack([x, y, z], -1).reshape(-1, 3); i = np.arange(nx * ny).reshape(ny, nx)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); q = v[f]; n = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); n /= np.linalg.norm(n, axis=1, keepdims=True); c = q.mean(1); s = n[:, 2]; h = c[:, 2]
    C = lambda k: np.array(lin(k)[:3]); col = np.tile(C('#8C7B5A'), (len(f), 1)); g = fb(c[:, 0] * 1.4, c[:, 1] * 1.4)
    def put(m, k): col[m] = C(k)
    put(h > -.36, '#C2AB7C'); put(h > .2, '#DCC99C'); put((h > .36) & (g > .46), '#93A05F'); put((h > .36) & (g > .58), '#7C9155'); put(h > 1.2, '#7F9458'); put((h > 1.2) & (g > .55), '#6B8450'); put((h > .3) & (h < .6) & (g < .3), SALT)
    cl = (s < .72) & (h > .1); band = np.sin((h + .12 * g) * 17); put(cl, '#8B8A80'); put(cl & (band > .15), '#A9A69A'); put(cl & (band > .72), SALT)                  # salt seams run through the cliffs
    wd = way(c[:, 0], c[:, 1]); put((wd < .27) & (h < .5), '#8E8F88'); put((wd < .2) & (g > .5) & (h < .5), '#A7A79E')
    col *= (.92 + .16 * rnd.random(len(f)))[:, None]
    d = bpy.data.meshes.new('land'); d.from_pydata(v.tolist(), [], f.tolist()); a = d.attributes.new('c', 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', np.c_[col, np.ones(len(f))].astype('f').ravel())
    m = bpy.data.materials.new('land'); m.use_nodes = True; t = m.node_tree; e = t.nodes.new('ShaderNodeAttribute'); e.attribute_name = 'c'; p = t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .95; t.links.new(e.outputs['Color'], p.inputs['Base Color'])
    d.materials.append(m); link(bpy.data.objects.new('land', d)); rim = [i[0], i[:, -1], i[-1][::-1], i[:, 0][::-1]]
    for r in rim:                                                       # cut sides of the model: soil layers
        P = v[r]
        for k0, k1, cc in ((0, .16, '#A58E63'), (.16, .55, '#77705F'), (.55, 1, '#565652')):
            vv, zb = [], -1.75
            for k in (k0, k1): vv += [(px, py, pz + (zb - pz) * k) for px, py, pz in P]
            m_ = len(P); mesh(vv, [(j, j + 1, m_ + j + 1, m_ + j) for j in range(m_ - 1)], mat(cc, .95, 0, .1, .8, 0, False))
    return xs, ys

class Sea:
    def __init__(s):
        k = .06; s.xs, s.ys = np.linspace(X0, X1, int((X1 - X0) / k)), np.linspace(Y0, Y1, int((Y1 - Y0) / k)); s.x, s.y = np.meshgrid(s.xs, s.ys); s.h = height(s.x, s.y); s.n = fb(s.x * 1.7, s.y * 1.7)
        ny, nx = s.x.shape; i = np.arange(nx * ny).reshape(ny, nx); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); s.v = np.stack([s.x, s.y, 0 * s.x], -1).reshape(-1, 3)
        d = s.d = bpy.data.meshes.new('sea'); d.from_pydata(s.v.tolist(), [], f.tolist()); d.attributes.new('c', 'FLOAT_COLOR', 'POINT'); d.polygons.foreach_set('use_smooth', [True] * len(f)); s.o = link(bpy.data.objects.new('sea', d))
        m = bpy.data.materials.new('sea'); m.use_nodes = True; t = m.node_tree; L = t.links.new; e = t.nodes.new('ShaderNodeAttribute'); e.attribute_name = 'c'; p = t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .16
        L(e.outputs['Color'], p.inputs['Base Color']); L(e.outputs['Alpha'], p.inputs['Alpha']); z = s.z = t.nodes.new('ShaderNodeTexNoise'); z.noise_dimensions = '4D'; z.inputs['Scale'].default_value = 3.2; b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .16
        q = t.nodes.new('ShaderNodeTexCoord'); L(q.outputs['Object'], z.inputs['Vector']); L(z.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal']); d.materials.append(m); s.side = []
        for r in (i[0], i[:, -1], i[-1], i[:, 0]):
            n = len(r); o = mesh([(0, 0, 0)] * n + [tuple(a) for a in s.v[r]], [(j, j + 1, n + j + 1, n + j) for j in range(n - 1)], s.wall()); s.side.append((o, r))
    def wall(s):
        m = mat('#1F6470', .3, 0, .04, 1, 0, False); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .86; return m
    def set(s, t):
        L = level(t); w = .012 * np.sin(s.x * 3.1 + s.y * 1.3 + math.tau * 4 * t) + .01 * np.sin(s.y * 4.2 - s.x * 1.1 - math.tau * 3 * t); z = L + w; s.v[:, 2] = z.ravel(); s.d.vertices.foreach_set('co', s.v.astype('f').ravel())
        dep = z - s.h; k = 1 - np.exp(-np.clip(dep, 0, 9) * 3.0); a, b, c = (np.array(lin(q)[:3]) for q in ('#63BDB4', '#1C6478', '#F4F3EC')); col = a + (b - a) * k[..., None]; al = .30 + .66 * k
        fo = np.clip(1 - np.abs(dep - .02) / (.03 + .05 * s.n), 0, 1); ring = np.clip(1 - np.abs(dep - .15 - .035 * np.sin(math.tau * 4 * t + s.n * 9)) / .016, 0, 1) * (s.n > .46) * .6; fo = np.clip(np.maximum(fo * 1.5, ring), 0, 1); col = col + (c - col) * fo[..., None]; al = np.maximum(al, fo * .95)
        s.d.attributes['c'].data.foreach_set('color', np.concatenate([col, al[..., None]], -1).astype('f').ravel()); s.d.update(); s.z.inputs['W'].default_value = 1.2 * math.sin(math.tau * t)
        for o, r in s.side:
            V = s.v[r]; lo = np.minimum(s.h.ravel()[r], V[:, 2]); o.data.vertices.foreach_set('co', np.concatenate([np.c_[V[:, :2], lo], V]).astype('f').ravel()); o.data.update()

def shed(p):
    """Both ends of the road have a roof, so no cart ever waits in the spray."""
    for x in (-1.5, 1.5):
        for y in (-1.2, 1.2): beam((x, y, 0), (x, y, 2.3), .22, WOOD, p)
    for s in (-1, 1):
        box((3.2, .12, 2.1), (0, s * 1.25, 1.1), '#B7A98B', p)
        for i in range(8): box((.46, 1.62, .08), (-1.6 + i * .457, s * .72, 2.75 + (.03 if i % 2 else 0)), RUST if (i * 3 + s) % 7 else TEAL, p, (-s * 33, 0, 0))
    box((3.6, .2, .14), (0, 0, 3.22), IRON, p)

def build():
    terrain(); S = .17; A = {}
    P = lambda f, x, y, a=0, s=S, dz=0: (lambda g: (g, f(g)))(grp(None, (x, y, H(x, y) + dz), (0, 0, a), s))
    A['light'] = P(lighthouse, 4.6, 2.2, 12, .21); P(hut, 2.0, .6, -14, .185); P(lambda g: hut(g, TEAL), 3.35, .45, 16, .17); P(lambda g: hut(g, '#8A6A4B'), 2.75, 1.95, -35, .165)
    for i, (x, y, a) in enumerate(((3.1, -3.35, 22), (4.4, -2.75, -10), (2.35, -4.25, 8))): P(lambda g: hut(g, [RUST, '#8A6A4B', TEAL][i]), x, y, a, .185, 0)
    P(pans, -1.5, 2.45, 8, .21); P(lambda g: pans(g, 3), -1.45, 1.45, 8, .21); A['crane'] = P(crane, 1.0, -3.0, -70, .2); A['bell'] = P(bell, -4.6, -4.1, 30, .23)
    P(shed, -9.05, -3.6, -3, .2); P(shed, -.05, -1.38, 28, .2)
    for i, (x, y) in enumerate(((1.55, -2.3), (1.8, -2.15), (1.66, -2.52))): P(crate, x, y, i * 23, .2)
    for i, (x, y, r) in enumerate(((.4, .5, .26), (.85, .85, .2), (.15, .95, .18), (-.35, .35, .15))): heap(r, r * 1.05, (x, y, H(x, y) - .02), SALT, None, i)
    k = 0; random.seed(5)
    while k < 34:
        x, y = random.uniform(.4, 6.4), random.uniform(-1.4, 3.4); h = H(x, y); s = max(abs(H(x + .12, y) - h), abs(H(x, y + .12) - h))
        if h > .42 and s < .07 and all(math.hypot(x - a, y - b) > r * 1.0 for a, b, r, _ in PAD) and way(x, y) > .5 and y > -.9 - .1 * x: P(lambda g: pine(g, k), x, y, 0, random.uniform(.17, .3)); k += 1
    for i in range(46):
        x, y = random.uniform(-8.5, 8), random.uniform(-6, 6); h = H(x, y)
        if -.8 < h < .25 and way(x, y) > .6: rock(random.uniform(.08, .3), (x, y, h), STONE if i % 3 else '#A9A69A', None, i, .8)
    for i in range(1, 15):                                                  # posts mark the road when it is under water
        t = i / 15 * (len(WAY) - 1); j = int(t); a, b = Vector(WAY[j]), Vector(WAY[j + 1]); q = a + (b - a) * (t - j); n = Vector((-(b - a).y, (b - a).x)).normalized() * .3; x, y = q + n
        if abs(x + 9) > 1 and x < -.9: beam((x, y, -.4), (x, y, .52), .05, WOOD); box((.075, .075, .1), (x, y, .5), RUST if i % 2 else SALT, bevel=.005)
    for i in range(12): x, y = 1.45 + .0 * i, -3.25 - .2 * i; box((.62, .17, .05), (x + .35, y, .42), WOOD, None, (0, 0, (i % 3 - 1) * 2), .006); [beam((x + .1 + .5 * s, y, -.95), (x + .1 + .5 * s, y, .43), .06, WET) for s in (0, 1) if i % 3 == 1]
    A['boats'] = [(*P(boat, x, y, a, .2)[:1], x, y, i) for i, (x, y, a) in enumerate(((2.55, -5.15, 80), (.6, -4.9, 100), (-3.0, -4.6, 25), (6.4, -3.9, 150), (-4.2, 3.6, -20)))]
    c = grp(scale=.17); A['cart'] = (c, cart(c)); A['gulls'] = []
    for i in range(5): g = grp(); w = mat(SALT, .8, 0, 0, 1, 0, False); mesh([(0, -.05, 0), (0, .07, 0), (.22, .0, .06)], [(0, 1, 2)], w, g); mesh([(0, -.05, 0), (0, .07, 0), (-.22, .0, .06)], [(0, 1, 2)], w, g); A['gulls'].append(g)
    A['sea'] = Sea(); A['sun'], A['sky'] = light(rot=(50, 0, -52)); A['pts'] = []
    for x, y, z, e in ((1.95, .2, 1.95, 5), (3.4, .1, 1.9, 5), (2.6, 1.6, 1.95, 4), (3.2, -3.8, .75, 6), (4.45, -3.1, .75, 6), (2.15, -4.4, .75, 5), (4.6, 1.9, 4.5, 16), (.0, -1.45, .8, 6), (-9.0, -3.6, .85, 6)):
        l = bpy.data.lights.new('p', 'POINT'); l.color = lin(LAMP)[:3]; l.shadow_soft_size = .08; o = link(bpy.data.objects.new('p', l)); o.location = (x, y, z); A['pts'].append((l, e))
    m = A['ray'] = bpy.data.materials.new('ray'); m.use_nodes = True; T = m.node_tree; p = T.nodes['Principled BSDF']; T.nodes.remove(p); e = T.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = lin('#FFD89A'); tr = T.nodes.new('ShaderNodeBsdfTransparent'); mx = T.nodes.new('ShaderNodeMixShader'); A['mix'] = mx.inputs[0]
    at = T.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'k'; mu = T.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; A['gain'] = mu.inputs[1]; T.links.new(at.outputs['Fac'], mu.inputs[0]); T.links.new(mu.outputs[0], mx.inputs[0]); T.links.new(tr.outputs[0], mx.inputs[1]); T.links.new(e.outputs[0], mx.inputs[2]); T.links.new(mx.outputs[0], T.nodes['Material Output'].inputs[0])
    A['beam'] = r = grp(None, (4.76, 2.2, 4.42))
    for s in (1, -1): o = mesh([(0, 0, 0), (6.5 * s, -.55, -.1), (6.5 * s, .55, -.1)], [(0, 1, 2)], m, r); d = o.data.attributes.new('k', 'FLOAT', 'POINT'); d.data.foreach_set('value', [1, 0, 0]); o.visible_shadow = False
    return A

def pose(A, f):
    t = (f % N) / N; L, k = level(t), dusk(t); A['sea'].set(t)
    for g, x, y, i in A['boats']:
        h = H(x, y); z = L - .035; fl = ease((z - h) / .08); g.location.z = max(z, h); b = math.tau * (4 * t + i * .3); g.rotation_euler.x = fl * .05 * math.sin(b) + (1 - fl) * .24 * (1 if i % 2 else -1); g.rotation_euler.y = fl * .03 * math.cos(b)
    b = A['bell'][1]; gz = H(-4.6, -4.1); up = max(0, (L - gz) / .23 - .55); b['float'].location.z = min(up, .65); b['bell'].rotation_euler.x = .3 * math.sin(math.tau * 10 * t) * ease((up - .3) * 3)
    c, q = A['cart']; u = ((t + .5) % 1 - .27) / .46; g = max(0, min(1, u)); g = g * .8 + .2 * ease(g); s = g * (len(WAY) - 1); j = min(int(s), len(WAY) - 2); a, e = Vector(WAY[j]), Vector(WAY[j + 1]); r = s - j; d = (e - a)
    dn = Vector(WAY[min(j + 2, len(WAY) - 1)]) - e if r > .5 and j < len(WAY) - 2 else a - Vector(WAY[j - 1]) if r < .5 and j else d; w = abs(r - .5); d = d.normalized() * (1 - w) + dn.normalized() * w; x, y = a + (e - a) * r
    c.location = (x, y, max(H(x, y), .03) + .008 * math.sin(s * 40)); c.rotation_euler.z = math.atan2(d.y, d.x); [setattr(o.rotation_euler, 'y', s * 13) if False else None for o in q['wheels']]
    for o in q['wheels']: o.rotation_euler = (0, s * 12, 0)
    for i, g in enumerate(A['gulls']): a = math.tau * (t + i * .09) + i * .4; R = 2.6 + .5 * (i % 3); g.location = (3.4 + R * math.cos(a), .6 + R * .7 * math.sin(a), 4.3 + .25 * i + .15 * math.sin(3 * a)); g.rotation_euler = (0, .35, a); g.scale = (1, 1, 1 + 2.2 * math.sin(math.tau * 10 * t + i))
    A['crane'][1]['turn'].rotation_euler.z = .5 * math.sin(math.tau * t); mixc = lambda a, b: [p + (q - p) * k for p, q in zip(lin(a), lin(b))]
    s, w = A['sun'], A['sky']; s.data.energy = 3.9 - 2.7 * k; s.data.color = mixc('#FFE6C4', '#FF9A5E')[:3]; s.rotation_euler.x = math.radians(48 + 24 * k); w.inputs[0].default_value = mixc('#9CC0CF', '#6C86BE'); w.inputs[1].default_value = .62 + .12 * k
    for l, e in A['pts']: l.energy = e * k
    A['gain'].default_value = .5 * k; A['beam'].rotation_euler.z = math.tau * t * 1.0 + .6

if __name__ == '__main__':
    a = sys.argv; f0, f1, st_ = (int(v) for v in a[2:5]) if len(a) > 4 else (0, N, 1); W = int(a[5]) if len(a) > 5 else 800
    sc = reset(W, int(W * .66), int(a[6]) if len(a) > 6 else 14); sc.render.film_transparent = True; A = build(); d = Vector((-.24, -1, .84)).normalized(); camera((-.45, .0, .2), Vector((-.45, .0, .2)) + d * 60, 22.6)
    for f in range(f0, f1, st_): pose(A, f); shot(f'{a[1]}/{f:03d}.png')
