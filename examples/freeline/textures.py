"""python3 textures.py OUT      tiling surfaces made from periodic noise (numpy only): tex.jpg = 6 colour tiles in a column, nor.jpg = their normals"""
import sys, numpy as np; from PIL import Image
OUT = sys.argv[1]; N = 1024; g = np.random.default_rng(5); fx, fy = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N); R = np.hypot(fx, fy); R[0, 0] = 1
def noise(lo, hi, p=1.6, ax=1., ay=1.):                                                                 # periodic because it is built from whole waves
    r = np.hypot(fx * ax, fy * ay); r[0, 0] = 1; a = np.where((r >= lo) & (r <= hi), r ** -p, 0); x = np.fft.ifft2(np.fft.fft2(g.normal(size=(N, N))) * a).real; return (x - x.mean()) / x.std()
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mix = lambda a, b, t: np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]
def cells(n, jit=1.):                                                                                    # periodic voronoi: distance and a random number per cell
    p = g.random((n, n, 2)) * jit; v = g.random((n, n)); y, x = np.mgrid[0:N, 0:N] / N * n; D = np.full((N, N), 9.); V = np.zeros((N, N))
    for j in (-1, 0, 1):
        for i in (-1, 0, 1): cx, cy = np.floor(x).astype(int) + i, np.floor(y).astype(int) + j; q = p[cy % n, cx % n]; d = np.hypot(cx + q[..., 0] - x, cy + q[..., 1] - y); m = d < D; D = np.where(m, d, D); V = np.where(m, v[cy % n, cx % n], V)
    return D, V
def normal(h, k): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.stack([-dx, dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
X, Y = np.meshgrid(np.arange(N) / N, 1 - np.arange(N) / N); T = []
# roof, 2.5 m: tar and chippings
D, V = cells(74); D2, V2 = cells(150); st = ss(-D, -.42 * (.4 + V), -.25 * (.4 + V)) * (V > .35); s2 = ss(-D2, -.40, -.2) * (V2 > .6); base = mix((.30, .275, .245), (.20, .185, .165), ss(noise(2, 40), -.6, 1.4)); base *= (1 + .07 * noise(60, 500, .3))[..., None]; c = mix(base, np.stack([.24 + .36 * V, .22 + .34 * V, .19 + .31 * V], -1), st * .52); c = c * (1 - s2[..., None] * .5) + s2[..., None] * .5 * .8 * np.stack([.2 + .4 * V2] * 3, -1); T.append((c, normal(st * 1.3 + s2 * .6 + .12 * noise(50, 400, .6), 1.1)))
# concrete wall, 3 m: board marks, pores, a joint every 1.5 m
c = mix((.56, .54, .50), (.43, .41, .375), ss(noise(2, 30, 1.8), -.7, 1.3)); c *= (1 + .045 * noise(80, 500, .2) + .03 * noise(6, 200, 1., .12, 1.))[..., None]; D, V = cells(60); po = ss(-D, -.16 * V, -.03) * (V > .72); h = .1 * noise(30, 400, .8) - po * 1.6; j = np.minimum(np.abs((X * 2) % 1 - .5), 9) * 1.5; k = np.abs((Y * 2) % 1 - .5) * 1.5; jn = ss(-np.minimum(j, k), -.011, -.006); hole = np.zeros((N, N))
for a in (.12, .38, .62, .88):
    for b in (.12, .38, .62, .88): hole = np.maximum(hole, ss(-np.hypot(X - a, Y - b) * 3, -.022, -.016))
c = mix(c, (.12, .115, .105), jn * .8); c = mix(c, (.16, .15, .14), np.maximum(hole * .75, po * .5)); T.append((c, normal(h - jn * 5 - hole * 4, .8)))
# brick, 1.88 m wide (8 stones), 24 courses of 7.8 cm
row = np.floor(Y * 24); u = X * 8 + (row % 2) * .5; bx = np.floor(u) % 8; a = (u % 1) * .235; b = (Y * 24 % 1) * .078; e = np.minimum(np.minimum(a, .235 - a), np.minimum(b, .078 - b)) + .0011 * noise(20, 120, .6); m = ss(e, .0035, .0065); v = g.random((24, 8))[row.astype(int) % 24, bx.astype(int)]; v2 = g.random((24, 8))[row.astype(int) % 24, bx.astype(int)]; c = mix((.33, .115, .065), (.50, .215, .12), v); c = mix(c, (.20, .085, .06), (v2 > .88) * .8); c *= (1 + .10 * noise(40, 400, .6) + .05 * noise(3, 20))[..., None]; c = mix(np.array((.43, .40, .36)) * (1 + .08 * noise(60, 400, .4))[..., None], c, m); T.append((c, normal(m * 2.4 + .18 * noise(40, 400, .7) + v2 * .5, 1.)))
# plain, 2 m: paint, metal, anything tinted by its own colour
c = np.ones((N, N, 3)) * (.86 + .05 * noise(2, 60, 1.6) + .025 * noise(100, 500, .2))[..., None]; D, V = cells(26); ch = ss(noise(5, 120, 1.3), 1.7, 2.1); c = mix(c, (.55, .47, .40), ch * .7); T.append((c.clip(0, 1), normal(.12 * noise(20, 300, .9) - ch * 1.2, .8)))
# wood staves, 1.6 m: ten boards
b = np.floor(X * 10); f = X * 10 % 1; v = g.random(10)[b.astype(int) % 10]; gr = noise(3, 400, .9, .05, 1.); gr = gr * .5 + .5 * np.roll(gr, 211, 1) * (b % 2 * 2 - 1); e = ss(np.minimum(f, 1 - f), .02, .06); c = mix((.36, .215, .115), (.24, .135, .07), ss(gr, -1, 1.3)) * (.75 + .5 * v)[..., None]; c = mix((.05, .035, .025), c, e); T.append((c, normal(e * 3 + gr * .3, .8)))
# window, one frame per tile
fr = (np.minimum(X, 1 - X) < .055) | (np.minimum(Y, 1 - Y) < .045) | (np.abs(X - .5) < .02) | (np.abs(Y - .62) < .016); gl = mix((.045, .065, .08), (.22, .29, .36), ss(Y + .25 * X + .06 * noise(1, 5), .5, 1.2)); cu = ss(-np.abs(X - .5), -.5, -.36); gl = mix(gl, (.32, .30, .26), (1 - cu) * .55 * (Y < .95)); c = np.where(fr[..., None], np.array((.62, .60, .55)) * (1 + .05 * noise(20, 200))[..., None], gl); T.append((c, normal(fr * 3. + 0, .8)))
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
for i, (c, n) in enumerate(T): print(i, 'mean', c.reshape(-1, 3).mean(0).round(3))
Image.fromarray((np.concatenate([srgb(c.clip(0, 1)) for c, _ in T]) * 255).astype('u1')).save(f'{OUT}/tex.jpg', quality=86)
im = Image.fromarray(((np.concatenate([n for _, n in T]) * .5 + .5) * 255).astype('u1')).resize((512, 512 * 6), Image.LANCZOS); im.save(f'{OUT}/nor.jpg', quality=88, subsampling=0)
