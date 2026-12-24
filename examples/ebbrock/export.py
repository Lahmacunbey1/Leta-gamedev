"""python3 export.py OUT_FOLDER   writes every prop as a GLB; moving parts stay separate, named nodes"""
import sys, os, kit; from props import *
kit.FLAT[0] = True
for n, f in ALL.items():
    s = reset(8, 8, 1); root = grp(); root.name = n; parts = f(root) or {}
    for k, v in parts.items():
        for i, o in enumerate(v if isinstance(v, list) else [v]): o.name = f'{n}_{k}' + (f'_{i}' if isinstance(v, list) else '')
    keep = {o for v in parts.values() for o in (v if isinstance(v, list) else [v])}; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); groups = {}
    for o in [o for o in s.objects if o.type == 'MESH' and not o.hide_render and o not in keep]:              # join what never moves on its own
        p = o.parent
        while p and p not in keep and p is not root: p = p.parent
        groups.setdefault(p or root, []).append(o)
    for o in keep: 
        if o.type == 'MESH': continue
    for p, obs in groups.items():
        b = bmesh.new(); mats = []
        for o in obs:
            d = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); d.transform(p.matrix_world.inverted() @ o.matrix_world); m = o.data.materials[0]
            if m not in mats: mats.append(m)
            d.polygons.foreach_set('material_index', [mats.index(m)] * len(d.polygons)); b.from_mesh(d)
        d = bpy.data.meshes.new(p.name); b.to_mesh(d); b.free(); [d.materials.append(m) for m in mats]; q = bpy.data.objects.new(p.name + '_mesh', d); link(q, p)
    for obs in groups.values(): [bpy.data.objects.remove(o) for o in obs]
    P = f'{sys.argv[1]}/{n}.glb'; bpy.ops.export_scene.gltf(filepath=P, export_format='GLB', export_apply=True, export_animations=False)
    tri = sum(len(o.data.polygons) and sum(len(q.vertices) - 2 for q in o.data.polygons) for o in s.objects if o.type == 'MESH'); print('PROP', n, os.path.getsize(P) // 1024, 'KB', tri, 'triangles', [o.name for o in keep])
