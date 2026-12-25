"""Cloth for games, solved in Blender (5.3 or later: the XPBD Solver node), frame by frame from recorded motion.
  c = Cloth(X, F, pin=..., hold=..., parts=body_parts(V, W, ibm, names))      X, F: the garment on the bind pose (quads); pin 1 = sewn to the body; hold: how strongly each point wants to go back to its place, as a frequency in Hz (elastic cuffs 5, a shirt that must not ride up 1); reach: how far each point may get from its place, in metres
  c.start(skinned, bones); for each frame: Y = c.step(skinned, bones, dt)     skinned: where plain skinning puts every point; bones: world matrix per bone; Y: where the cloth is
Why not the classic Cloth modifier: it only sees contacts a few millimetres away, so a running thigh slips through a trouser leg. This solver knows inside from outside: the body is a set of closed convex parts, one per bone, and a point that got in is brought out."""
import bpy, numpy as np
AX = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); z_up = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1); y_up = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)
def body_parts(V, W, ibm, names, merge=None, share=.3, shrink=0., only=None, detail=90):
    """closed convex parts, one per bone: [(bone index, points in the bone's space, faces)]"""
    from scipy.spatial import ConvexHull
    W = W.copy(); own = np.arange(len(names))
    for i, n in enumerate(names):
        for a, b in (merge or {}).items():
            if n.startswith(a) and n != b + n[-1] and b + n[-1] in names: j = names.index(b + n[-1]); W[:, j] += W[:, i]; W[:, i] = 0
    P = []
    for i, n in enumerate(names):
        q = W[:, i] > share
        if q.sum() < 30 or only and not any(n.startswith(s) for s in only): continue
        p = V[q]; t = np.arange(detail) + .5; a = np.arccos(1 - 2 * t / detail); o = np.pi * (1 + 5 ** .5) * t; p = p[np.unique((p @ np.stack([np.cos(o) * np.sin(a), np.sin(o) * np.sin(a), np.cos(a)])).argmax(0))]; h = ConvexHull(p);          # the outermost point in each of many directions
        u = h.vertices; m = -np.ones(len(p), int); m[u] = np.arange(len(u)); p = p[u]; f = m[h.simplices]; c = p.mean(0); s = np.einsum('ij,ij->i', np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), p[f[:, 0]] - c); f[s < 0] = f[s < 0][:, ::-1]
        if shrink: d = p - c; p = c + d * (1 - shrink / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-3))
        P.append((i, (np.c_[p, np.ones(len(p))] @ ibm[i].T)[:, :3], f))
    return P
class Cloth:
    def __init__(s, X, F, pin, hold=0., reach=None, parts=(), margins=None, mass=1., stretch=2e-7, bend=2e-5, friction=.35, damp=.6, drag=1.1, density=.16, wind=(0, 0, 0), substeps=8, iterations=6):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.X, s.F, s.n = X, np.asarray(F), len(X); s.drag, s.density, s.wind = drag, density, np.array(wind, float); s.parts = parts; s.reach = reach; m = s.m = bpy.data.meshes.new('cloth'); m.from_pydata(z_up(X).tolist(), [], s.F.tolist()); m.update(); o = s.o = bpy.data.objects.new('cloth', m); bpy.context.collection.objects.link(o)
        E = np.zeros(len(m.edges) * 2, 'i4'); m.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); L = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); hz = np.where(pin > .98, 1e3, np.maximum(hold, 14 * pin)); hold = hz > .05
        area = np.zeros(s.n); q = X[s.F]; a = .5 * np.linalg.norm(np.cross(q[:, 2] - q[:, 0], q[:, 3 if q.shape[1] > 3 else 1] - q[:, 1 if q.shape[1] > 3 else 0]), axis=1); [np.add.at(area, s.F[:, k], a / s.F.shape[1]) for k in range(s.F.shape[1])]; s.area = area; s.mass = np.maximum(area * density, 1e-7) * mass
        s.at = {}; s.put('velocity', 'FLOAT_VECTOR', np.zeros((s.n, 3))); s.put('external_force', 'FLOAT_VECTOR', np.zeros((s.n, 3))); s.put('mass', 'FLOAT', s.mass); s.put('static_friction', 'FLOAT', np.full(s.n, friction)); s.put('dynamic_friction', 'FLOAT', np.full(s.n, friction * .8)); s.put('radius', 'FLOAT', np.full(s.n, .0015))
        s.put('sim:prop:stretch:rest_length', 'FLOAT', L, 'EDGE'); s.put('sim:prop:stretch:compliance', 'FLOAT', np.full(len(E), stretch / s.mass.mean()), 'EDGE'); s.put('sim:prop:bend:rest_position', 'FLOAT_VECTOR', z_up(X)); s.put('sim:prop:bend:compliance', 'FLOAT', np.full(len(E), bend / s.mass.mean()), 'EDGE')
        s.put('sim:prop:pin:selection', 'BOOLEAN', hold); s.put('sim:prop_prev:pin:selection', 'BOOLEAN', hold); s.put('sim:prop:pin:position', 'FLOAT_VECTOR', z_up(X)); s.put('sim:prop_prev:pin:position', 'FLOAT_VECTOR', z_up(X)); s.put('sim:prop:pin:compliance', 'FLOAT', np.where(pin > .98, 0, 1 / (s.mass * (2 * np.pi * np.maximum(hz, .05)) ** 2))); s.put('sim:prop:damp:linear', 'FLOAT', np.full(s.n, damp))
        # the node tree: geometry, constraints and body parts packed into the solver's world
        g = bpy.data.node_groups.new('drape', 'GeometryNodeTree'); N, K = g.nodes, g.links; g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); inp, out = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
        def bundle(items, type_=None):
            b = N.new('NodeCombineBundle'); T = dict(str='STRING', float='FLOAT', bool='BOOLEAN'); items = ([('Type', type_)] if type_ else []) + items
            for k, v in items: b.bundle_items.new(T.get(type(v).__name__, 'BUNDLE' if k == 'previous' or getattr(v, 'bl_idname', '') == 'NodeSocketBundle' else 'GEOMETRY'), k)
            for (k, v), i in zip(items, b.inputs):
                if hasattr(v, 'bl_idname'): K.new(v, i)
                else: i.default_value = v
            return b.outputs[0]
        def info(ob): i = N.new('GeometryNodeObjectInfo'); i.transform_space = 'RELATIVE'; i.inputs['Object'].default_value = ob; i.inputs['As Instance'].default_value = True; return i.outputs['Geometry']
        W = [('cloth', inp.outputs[0]), ('stretch', bundle([('error_threshold', .001)], 'Blender.Constraint.EdgeLength')), ('bend', bundle([('error_threshold', .001)], 'Blender.Constraint.CrossEdgeLength')), ('pin', bundle([('error_threshold', .001)], 'Blender.Constraint.PinPosition')), ('damp', bundle([], 'Blender.Damping'))]; s.now, s.old = [], []
        for k, (b, p, f) in enumerate(parts):
            me = bpy.data.meshes.new('part'); me.from_pydata(z_up(p).tolist(), [], f.tolist()); me.update(); a, c = [bpy.data.objects.new(f'{t}{k}', me) for t in 'pq']; [bpy.context.collection.objects.link(x) for x in (a, c)]; s.now.append(a); s.old.append(c); W.append((f'c{k:02d}', bundle([('geometry', info(a)), ('margin', float(margins[k]) if margins is not None else .003), ('friction', float(friction)), ('deforming', False), ('previous', bundle([('geometry', info(c))]))], 'Blender.Collider.Mesh')))
        S = N.new('GeometryNodeXPBDSolver'); K.new(bundle(W), S.inputs['World']); S.inputs['Delta Time'].default_value = 1 / 60; S.inputs['Substeps'].default_value = substeps; S.inputs['Constraint Iterations'].default_value = iterations; S.inputs['Solver Path'].default_value = 'info'; s.S = S
        x = N.new('NodeSeparateBundle'); x.bundle_items.new('GEOMETRY', 'cloth'); K.new(S.outputs[0], x.inputs[0]); K.new(x.outputs[0], out.inputs[0]); mod = o.modifiers.new('x', 'NODES'); mod.node_group = g; s.mod = mod
    def put(s, name, type_, x, domain='POINT'):
        a = s.m.attributes.get(name) or s.m.attributes.new(name, type_, domain); a.data.foreach_set('vector' if type_ == 'FLOAT_VECTOR' else 'value', np.asarray(x, bool if type_ == 'BOOLEAN' else 'f4').ravel())
    def pose(s, obs, B):
        from mathutils import Matrix
        for o, (b, _, _) in zip(obs, s.parts): o.matrix_world = Matrix((AX @ B[b] @ AX.T).tolist())
    def start(s, T, B): s.Y = T.copy(); s.V = np.zeros_like(T); s.T = T.copy(); s.B = B.copy()
    def normals(s, Y): q = Y[s.F]; n = np.cross(q[:, 2] - q[:, 0], q[:, 3 if q.shape[1] > 3 else 1] - q[:, 1 if q.shape[1] > 3 else 0]); N = np.zeros_like(Y); [np.add.at(N, s.F[:, k], n) for k in range(s.F.shape[1])]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
    def step(s, T, B, dt=1 / 60, g=9.81):
        # weight, and air: it pushes on the face of the cloth much more than along it
        n = s.normals(s.Y); u = s.wind - s.V; un = np.einsum('ij,ij->i', u, n)[:, None]; sp = np.linalg.norm(u, axis=1, keepdims=True); f = .5 * 1.2 * s.area[:, None] * (s.drag * un * np.abs(un) * n + .06 * sp * u); lim = 160 * s.mass[:, None]; k = np.linalg.norm(f, axis=1, keepdims=True); f *= np.minimum(1, lim / np.maximum(k, 1e-12)); f[:, 1] -= g * s.mass
        s.m.vertices.foreach_set('co', z_up(s.Y).astype('f4').ravel()); s.put('velocity', 'FLOAT_VECTOR', z_up(s.V)); s.put('external_force', 'FLOAT_VECTOR', z_up(f)); s.put('sim:prop:pin:position', 'FLOAT_VECTOR', z_up(T)); s.put('sim:prop_prev:pin:position', 'FLOAT_VECTOR', z_up(s.T)); s.pose(s.now, B); s.pose(s.old, s.B); s.S.inputs['Delta Time'].default_value = dt; s.m.update(); s.o.update_tag()
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = s.o.evaluated_get(dg); m = e.data; Y = np.zeros(s.n * 3, 'f4'); m.vertices.foreach_get('co', Y); V = np.zeros(s.n * 3, 'f4'); m.attributes['velocity'].data.foreach_get('vector', V); s.Y, s.V = y_up(Y.reshape(-1, 3)).astype(float), y_up(V.reshape(-1, 3)).astype(float); 
        if s.reach is not None:                                          # how far a point may get from its place: nothing up to half of it, then harder and harder
            d = s.Y - T; l = np.linalg.norm(d, axis=1); r = np.maximum(s.reach, 1e-4); a = l / r; b = np.where(a < .5, a, .5 + .5 * np.tanh((a - .5) / .5)); k = np.where(l > 1e-9, b / np.maximum(a, 1e-9), 1)[:, None]; s.Y = T + d * k; u = (T - s.T) / dt; e = d / np.maximum(l, 1e-9)[:, None]; out = np.maximum(0, np.einsum('ij,ij->i', s.V - u, e)) * (1 - k[:, 0]); s.V = s.V - e * out[:, None]
        s.T, s.B = T.copy(), B.copy(); return s.Y
