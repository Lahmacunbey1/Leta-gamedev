"""python3 horizon.py OUT [width samples]     everything too far to reach, drawn once all the way round: sky, clouds, two rows of hills, trees, the rest of the town -> sky.jpg (elevation -20..90 degrees)"""
import sys, os, math, random, numpy as np
OUT = sys.argv[1]; W, SP = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (4096, 24); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../flowline/film.py')).read().split('# ---- the line itself')[0]; sys.argv = ['x', '-', OUT + '/tmp', '0', '0', '1']; __file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../flowline/film.py'); exec(src)
film = open(__file__).read(); part = lambda a, b: film[film.index(a):film.index(b)]
def ac(*a): pass
def tank(x, y, z, r=1.05): cyl(x, y + 1.5, z, r, 1.7, 'wood'); cyl(x, y + 3.2, z, r + .1, .6, 'rust', .05)
def shed(x0, x1, y, z0, z1, h, m='brick', d=True): box(x0, x1, y, y + h, z0, z1, m, 0)
exec(part('def cards', 'def ground')); exec(part('def tree(kind)', 'GY = -14')); GY = -14; exec(part('def house', 'def saw'))
box(-900, 900, GY - .5, GY, -900, 900, 'land', 0); Z0 = 38
for i in range(330):
    a = rnd(0, 2 * math.pi); r = rnd(104, 290); x, z = r * math.cos(a), r * math.sin(a) + Z0
    if abs(x) < 95 and -60 < z < 118: continue
    house(x, z, rnd(9, 15), rnd(9, 13), rnd(5.5, 11))
for i in range(900): a = rnd(0, 2 * math.pi); r = 95 + 250 * rnd(0, 1) ** .8; plant(r * math.cos(a), r * math.sin(a) + Z0, GY, rnd(1., 1.6))
[cyl(x, GY, z, 1.7, h, 'brick', 1.1) for x, z, h in ((-120, 190, 34), (150, 80, 36), (-160, 20, 30), (60, -140, 32))]
def hills(dist, hgt, seed, m):
    from mathutils import noise as nz; V = []; nx, ny = 900, 40
    for j in range(ny):
        for i in range(nx):
            a = i / nx * 2 * math.pi; t = j / (ny - 1); q = Vector((math.cos(a) * dist * .0045 * .9 + seed, math.sin(a) * dist * .0045 * .9 - seed, t * 1.2)); n = nz.fractal(q, .9, 2.1, 7); e = nz.noise(q * .45); r = dist + t * 260; V.append((math.cos(a) * r, -(math.sin(a) * r + Z0), GY + max(-3, math.sin(min(1, t * 1.25) * math.pi / 2) ** 1.3 * hgt * 1.4 * (1 + .75 * n + .6 * e))))
    F = [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + (i + 1) % nx, j * nx + (i + 1) % nx) for j in range(ny - 1) for i in range(nx)]; me = bpy.data.meshes.new('h'); me.from_pydata(V, [], F); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('h', me); sc.collection.objects.link(o)
exec(part("m, t, _, L, bs, out = nodes('hill')", '# ---- light')); exec(part("w = bpy.data.worlds.new('w')", 'def freeze_sky')); exec(part("l = bpy.data.lights.new('sun'", '# ---- runner'))
c = bpy.data.cameras.new('s'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_end = 3000; k = bpy.data.objects.new('s', c); k.location = (0, -Z0, 3.); k.rotation_euler = (math.pi / 2, 0, -math.pi / 2); sc.collection.objects.link(k); sc.camera = k; r = sc.render; r.engine = 'CYCLES'; r.resolution_x = W; r.resolution_y = W // 2; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, 70 / 180, 1; y = sc.cycles; y.samples = SP; y.use_denoising = True; y.max_bounces = 2; r.image_settings.file_format = 'OPEN_EXR'; sc.view_settings.view_transform = 'Raw'; r.filepath = OUT + '/sky.exr'; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(OUT + '/sky.exr'); im.colorspace_settings.name = 'Non-Color'; a = np.zeros(im.size[0] * im.size[1] * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3] / 1.4; a = a.clip(0, 1); s = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055); from PIL import Image; Image.fromarray((s * 255 + np.random.default_rng(1).random(s.shape)).clip(0, 255).astype('u1')).save(OUT + '/sky.jpg', quality=88); print(im.size[:], os.path.getsize(OUT + '/sky.jpg'))
