"""python3 sheet.py OUT_FOLDER [name ...]   renders every prop at one size, so the plain ones stand out"""
import sys; from props import *
for n in sys.argv[2:] or ALL:
    s = reset(560, 560, 40); light(); g = grp(); ALL[n](g)
    if n == 'boat': [box((.16, 1.3, .22), (x, 0, -.05), WOOD, g) for x in (-.9, .9)]; g.location.z = .1
    if n == 'crane': crate(g, (3.45, 0, 0)); beam((3.45, 0, 1.2), (3.45, 0, 4.0), .03, IRON, g); [beam((3.45 + x, y, .7), (3.45, 0, 1.2), .025, IRON, g) for x in (-.4, .4) for y in (-.4, .4)]
    bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in s.objects if o.type == 'MESH' for c in o.bound_box]
    d = Vector((.62, -1, .52)).normalized() if n != 'gate' else Vector((.35, -1, .3)).normalized(); mid = (Vector([min(p[i] for p in P) for i in range(3)]) + Vector([max(p[i] for p in P) for i in range(3)])) / 2
    c = camera(mid, mid + d * 40, 1); q = c.rotation_euler.to_matrix().transposed(); U = [q @ (p - mid) for p in P]; a = [min(u[i] for u in U) for i in (0, 1)]; b = [max(u[i] for u in U) for i in (0, 1)]
    c.data.ortho_scale = max(b[0] - a[0], b[1] - a[1]) * 1.16; c.location += c.rotation_euler.to_matrix() @ Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
    lo = min(p.z for p in P if True); box((200, 200, .1), (0, 0, max(lo, -.3) - .05 if n in ('gate',) else -.06), mat('#E3D9C3', .95, 0, .03, .4, 0, True), bevel=0)
    shot(f'{sys.argv[1]}/{n}.png')
