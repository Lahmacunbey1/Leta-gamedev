"""Ebbrock parts kit: one palette, one light, small mesh helpers. Runs on Blender's Python module (pip install bpy)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise

# Direction: a salt island the sea cuts off twice a day. Salt white, rust, sea teal, one warm lamp colour. Light from the left, low.
SALT, LIME, STONE, WOOD, WET, RUST, IRON, TEAL, LAMP = '#EDE8DC', '#D9D2C0', '#7F8683', '#9A7350', '#40352B', '#C2532D', '#33393D', '#2F7F86', '#FFC66B'
_m = {}; FLAT = [False]                       # FLAT[0] = True: plain colours only, for export

def reset(w, h, spp=32, look='AgX - Medium High Contrast'):
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); random.seed(7)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_denoising = True
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 32; c.use_adaptive_sampling = True; c.adaptive_threshold = .08; c.adaptive_min_samples = 6; c.debug_use_spatial_splits = False
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.use_persistent_data = True; s.render.image_settings.file_format = 'PNG'
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = look
    except TypeError: pass
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True
    return s

def lin(h, a=1):
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (a,)

def light(sky='#8FB3C4', strength=.55, sun='#FFE0B8', power=3.6, rot=(52, 0, -48), soft=4):
    b = bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value = lin(sky); b.inputs[1].default_value = strength
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = lin(sun)[:3]; l.angle = math.radians(soft)
    o = bpy.data.objects.new('sun', l); o.rotation_euler = [math.radians(a) for a in rot]; link(o); return o, b

def camera(at, frm, ortho=None, lens=50):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); link(o); c.clip_end = 500
    o.location = frm; o.rotation_euler = (Vector(at) - Vector(frm)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    else: c.lens = lens
    bpy.context.scene.camera = o; return o

def link(o, p=None):
    bpy.context.scene.collection.objects.link(o)
    if p: o.parent = p
    return o

def mat(col, rough=.75, metal=0, var=.16, scale=2.2, glow=0, dirt=True):
    """paint with uneven tone, darker in corners where dirt collects"""
    k = (col, rough, metal, var, scale, glow, dirt)
    if k in _m: return _m[k]
    m = bpy.data.materials.new(col); m.use_nodes = True; t = m.node_tree; n = t.nodes; p = n['Principled BSDF']; L = t.links.new
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; c = lin(col)
    if FLAT[0] and not glow: p.inputs['Base Color'].default_value = c; _m[k] = m; return m
    if glow: p.inputs['Emission Color'].default_value = c; p.inputs['Emission Strength'].default_value = glow; p.inputs['Base Color'].default_value = c
    else:
        g = n.new('ShaderNodeNewGeometry'); z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = scale; z.inputs['Detail'].default_value = 5
        tc = n.new('ShaderNodeTexCoord'); L(tc.outputs['Object'], z.inputs['Vector'])
        r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .68
        r.color_ramp.elements[0].color = tuple(x * (1 - var * 1.6) for x in c[:3]) + (1,); r.color_ramp.elements[1].color = tuple(min(1, x * (1 + var)) for x in c[:3]) + (1,)
        L(z.outputs[0], r.inputs[0]); out = r.outputs[0]
        if dirt:
            a = n.new('ShaderNodeAmbientOcclusion'); a.samples = 1; a.inputs['Distance'].default_value = .35
            mx = n.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .7; L(out, mx.inputs[1]); L(a.outputs['AO'], mx.inputs[2]); out = mx.outputs[0]
        L(out, p.inputs['Base Color'])
    _m[k] = m; return m

def mesh(verts, faces, m, p=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0, smooth=False):
    d = bpy.data.meshes.new('m'); d.from_pydata([tuple(v) for v in verts], [], faces); d.validate(); d.update()
    b = bmesh.new(); b.from_mesh(d); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(d); b.free()
    d.materials.append(m if not isinstance(m, str) else mat(m)); o = bpy.data.objects.new('m', d); link(o, p)
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    if smooth: d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    if bevel: q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = .6
    return o

def grp(p=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    o = bpy.data.objects.new('g', None); link(o, p); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = (scale,) * 3; return o

def box(s, loc, m, p=None, rot=(0, 0, 0), bevel=.02, taper=1):
    x, y, z = [a / 2 for a in s]; t = taper
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * t, -y * t, z), (x * t, -y * t, z), (x * t, y * t, z), (-x * t, y * t, z)]
    return mesh(v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, p, loc, rot, bevel)

def lathe(prof, m, p=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=16, smooth=False, bevel=0):
    """prof: [(radius, height)] turned around z"""
    v, f = [], []
    for r, h in prof: v += [(r * math.cos(i / seg * math.tau), r * math.sin(i / seg * math.tau), h) for i in range(seg)]
    for j in range(len(prof) - 1): f += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    f += [tuple(range(seg)), tuple(range(len(v) - seg, len(v)))]
    o = mesh(v, f, m, p, loc, rot, bevel); 
    if smooth: o.data.polygons.foreach_set('use_smooth', [len(q.vertices) == 4 for q in o.data.polygons])
    return o

def cyl(r, h, loc, m, p=None, rot=(0, 0, 0), seg=14, r2=None, bevel=.01): return lathe([(r, -h / 2), (r if r2 is None else r2, h / 2)], m, p, loc, rot, seg, seg > 10, bevel)

def beam(a, b, w, m, p=None, round_=False, bevel=.012):
    a, b = Vector(a), Vector(b); d = b - a; o = cyl(w / 2, d.length, (0, 0, 0), m, p, seg=10) if round_ else box((w, w, d.length), (0, 0, 0), m, p, bevel=bevel)
    o.location = (a + b) / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def rock(r, loc, m, p=None, seed=0, squash=.7, sub=2):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r); q = Vector((seed * 7.3, seed * 3.1, seed))
    for v in b.verts:
        n = v.co.normalized(); v.co = v.co * (1 + .55 * noise.noise(n * 1.3 + q) + .2 * noise.noise(n * 3.1 + q)); v.co.z *= squash
    d = bpy.data.meshes.new('r'); b.to_mesh(d); b.free(); d.materials.append(mat(m) if isinstance(m, str) else m); o = bpy.data.objects.new('r', d); link(o, p); o.location = loc; return o

def heap(r, h, loc, m, p=None, seed=0):
    v = [(0, 0, h)]; f = []; S = 18
    for j, k in enumerate((.3, .62, 1)):
        for i in range(S):
            a = i / S * math.tau; q = r * k * (1 + .13 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, seed + k)))); v.append((q * math.cos(a), q * math.sin(a), h * (1 - k) ** 1.0 * (.92 if j == 0 else 1)))
    f += [(0, 1 + i, 1 + (i + 1) % S) for i in range(S)]
    for j in range(2): f += [(1 + j * S + i, 1 + j * S + (i + 1) % S, 1 + (j + 1) * S + (i + 1) % S, 1 + (j + 1) * S + i) for i in range(S)]
    return mesh(v, f, m, p, loc)

class Spring:
    def __init__(s, x=0, f=1.5, d=.7): s.x, s.v, s.w, s.d = x, 0, math.tau * f, d
    def to(s, t, dt=1 / 24, push=0):
        for _ in range(8): h = dt / 8; s.v += (-2 * s.d * s.w * s.v - s.w ** 2 * (s.x - t) + push) * h; s.x += s.v * h
        return s.x

def gradient(low, high, strength):
    """sky that is warm at the horizon and cooler above"""
    t = bpy.context.scene.world.node_tree; b = t.nodes['Background']; c = t.nodes.new('ShaderNodeTexCoord'); x = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); t.links.new(c.outputs['Generated'], x.inputs[0]); t.links.new(x.outputs['Z'], r.inputs[0])
    r.color_ramp.elements[0].color = lin(low); r.color_ramp.elements[1].color = lin(high); r.color_ramp.elements[1].position = .42; t.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength

ease = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, x)))
def shot(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
