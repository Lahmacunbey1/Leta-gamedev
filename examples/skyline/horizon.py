"""python3 horizon.py OUT      everything beyond reach, painted once all the way round: cumulus sky, sea haze, river mouth, the far town -> sky.jpg (elevation -20..90 degrees, 1/1.4 of its light). numpy only"""
import sys, numpy as np; from PIL import Image
OUT = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 4096; H = round(W * 110 / 360); g = np.random.default_rng(8); SUN = np.array([-.66, .70, .24]); SUN /= np.linalg.norm(SUN); EYE = 74.
az = (np.arange(W) + .5) / W * 2 * np.pi - np.pi; el = np.radians(90 - (np.arange(H) + .5) / H * 110); A, E = np.meshgrid(az, el); D = np.stack([np.cos(E) * np.cos(A), np.sin(E), np.cos(E) * np.sin(A)], -1); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mix = lambda a, b, t: np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]
TAB = g.random((256, 256, 32)).astype('f4')
def vn(p):                                                                                               # value noise in 3D from a table
    i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + TAB[(i[..., 0] + a) & 255, (i[..., 1] + b) & 255, (i[..., 2] + c) & 31] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return r
def fbm(p, n):
    r = 0; a = 1.; s = 0
    for k in range(n): r = r + a * vn(p * 2.03 ** k + k * 17.3); s += a; a *= .5
    return r / s
s = D @ SUN; up = np.clip(D[..., 1], 0, 1); sky = mix((.175, .240, .345), (.070, .118, .225), ss(up ** .62, .10, .80)) + (np.clip(s, 0, 1) ** 6)[..., None] * np.array((.20, .23, .25)) + (np.clip(s, 0, 1) ** 60)[..., None] * np.array((.5, .45, .35))
# cumulus: march a layer 900..1900 m, light from the sun by one step towards it
rows = D[:, 0, 1] > .012; Dc = D[rows]; shape = Dc.shape[:2]; T = np.ones(shape, 'f4'); C = np.zeros(shape + (3,), 'f4'); base, top, N = 1000., 1900., 18; m = Dc @ SUN; ph = .75 + .5 * np.clip(m, 0, 1) ** 3
def dens(p, n, up=0.):
    h = ((p[..., 1] - base) / (top - base)).clip(0, 1); cov = fbm(np.stack([p[..., 0], p[..., 2], 0 * h], -1) * .00052 + 3.1, 4); d = fbm(p * np.array([.0021, .0026, .0021]) + 9, n); return np.clip((cov * 1.25 + d * .62 - 1.0 - .26 * h ** 1.3 - up) * 7, 0, 1) * ss(h, 0, .07) * (1 - ss(h, .75, 1))
J = g.random(shape).astype('f4')                                                                          # every pixel starts at its own depth: no steps in the clouds, only fine grain
for k in range(N):
    y = base + (top - base) * (k + J) / N; t = (y - EYE) / Dc[..., 1]; p = Dc * t[..., None] + np.array([500, 0, -900.]); ok = T > .02; q = p[ok]; d = dens(q, 6, .22 * ss(Dc[..., 1][ok], .30, .75)); step = (top - base) / N / np.maximum(Dc[..., 1][ok], .12) * .010; a = 1 - np.exp(-d * step * 1.0); lit = np.exp(-1.5 * dens(q + SUN * 90, 4) - .9 * dens(q + SUN * 230, 3)); h = ((y - base) / (top - base))[ok]; col = np.array((1.22, 1.20, 1.16)) * (lit * ph[ok] * (.55 + .45 * h))[..., None] + np.array((.150, .195, .275)) * (.95 + .5 * h)[..., None]; C[ok] += (T[ok] * a)[..., None] * col; T[ok] *= 1 - a
    print(k, float(T.mean()), flush=True) if k % 7 == 0 else 0
k_ = lambda a: (a + np.roll(a, 1, 1) + np.roll(a, -1, 1) + np.pad(a, ((1, 0),) + ((0, 0),) * (a.ndim - 1), 'edge')[:-1] + np.pad(a, ((0, 1),) + ((0, 0),) * (a.ndim - 1), 'edge')[1:]) / 5
C, T = k_(C), k_(T); far = np.exp(-(base / np.maximum(Dc[..., 1], .012)) / 22000.)[..., None]; cl = C * far + (1 - T)[..., None] * (1 - far) * np.array((.23, .30, .41)); sky[rows] = sky[rows] * T[..., None] + cl
ci = fbm(np.stack([D[..., 0] / np.maximum(D[..., 1], .05) * 1.3, D[..., 2] / np.maximum(D[..., 1], .05) * .35, 0 * E], -1) + 40, 5); sky += (ss(ci, .52, .8) * ss(up, .08, .3) * .07)[..., None]
# the ground, seen from the roofs: blocks, parks, the river mouth, all sinking into haze
gy = D[..., 1] < -.0005; t = np.where(gy, EYE / np.maximum(-D[..., 1], 5e-4), 0); x, z = D[..., 0] * t, D[..., 2] * t + 38; r = np.hypot(x, z); P = np.stack([x, z, 0 * x], -1)
tn = .5 * np.floor(vn(P * .0016 + 5) * 5); x_, z_ = x, z; x, z = x_ * np.cos(tn) - z_ * np.sin(tn), x_ * np.sin(tn) + z_ * np.cos(tn); bl = 19.; iz = np.floor(z / bl); z0 = iz; x = x + 53 * np.mod(z0 * .618, 1); wd = 1 + 1.2 * np.mod(z0 * .381, 1); ix = np.floor(x / bl / wd); hsh = lambda a, b, k: np.mod(np.sin(a * 127.1 + b * 311.7 + k * 74.7) * 43758.5453, 1); v = hsh(ix, iz, 1.); fx, fz = np.mod(x / bl / wd, 1), np.mod(z / bl, 1); road = (fx < .22) | (fz < .22); side = (fz < .40) & ~road; roof = mix((.30, .27, .24), (.17, .17, .18), v); roof = np.where((hsh(ix, iz, 2.) > .8)[..., None], np.array((.34, .20, .15)), roof); roof = np.where((hsh(ix, iz, 3.) > .9)[..., None], np.array((.50, .50, .49)), roof); c = np.where(road[..., None], np.array((.095, .10, .105)), roof); c = np.where(side[..., None], c * .45, c)
x, z = x_, z_; av = np.array((.165, .155, .145)); c = mix(c, av, ss(r, 500, 1700)); park = ss(fbm(P * .0028 + 7, 4), .56, .60); c = mix(c, np.array((.075, .105, .045)) * (.8 + .5 * vn(P * .08))[..., None], park)
riv = 250 + 60 * np.sin(x * .0085 + .6) + .06 * x; b2 = 900 + 260 * np.sin(x * .0018 + 2.) - .25 * x; w = np.maximum(np.maximum(ss(-np.abs(z - riv), -47, -43), ss(-np.abs(z - b2), -190, -180)), ss(z + .35 * x, 3300, 3400)); c = mix(c, np.array((.20, .28, .36)), w)
hz = 1 - np.exp(-np.maximum(r - 150, 0) / 2600.); haze = np.array((.118, .160, .235)); c = mix(c * .80, haze, hz)
# a row of far towers on the edge of the sky
img = np.where(gy[..., None], c, sky)
for k in range(130):
    a = g.uniform(-np.pi, np.pi); d = g.uniform(900, 3200); h = g.uniform(25, 60) if g.random() < .8 else g.uniform(70, 170); w_ = g.uniform(14, 34) / d; e1 = np.arctan2(h - EYE, d); e0 = -np.arctan2(EYE, d); i0, i1 = int((a - w_ / 2 + np.pi) / 2 / np.pi * W), int((a + w_ / 2 + np.pi) / 2 / np.pi * W) + 1; j0, j1 = [int((90 - np.degrees(e)) / 110 * H) for e in (e1, e0)]; i0 = max(0, i0); f = 1 - np.exp(-(d - 150) / 2600.); shade = .5 + .5 * max(0, np.cos(a) * -.66 + np.sin(a) * .24) ; mid = (i0 + i1) // 2; q = np.array((.20, .22, .24)); img[j0:j1, i0:mid] = q * (.75 + shade) * (1 - f) + haze * f; img[j0:j1, mid:i1] = q * .6 * (1 - f) + haze * f
band = np.exp(-np.abs(np.degrees(E)) / 1.6); img = mix(img, haze * 1.04, band * .80)
a = (img / 1.4).clip(0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055); Image.fromarray((a * 255 + g.random(a.shape)).clip(0, 255).astype('u1')).save(OUT + '/sky.jpg', quality=88)
