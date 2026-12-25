"""python3 stains.py OUT     large stains and rain streaks of every surface, worked out once into stain.jpg (same layout as light.jpg). The browser then reads one picture instead of three"""
import sys, numpy as np; from PIL import Image
O = sys.argv[1]; z = np.load(O + '/quads.npz'); S = int(z['S']); t = np.asarray(Image.open(O + '/tex.jpg').crop((0, 3072, 1024, 4096)), 'f4')[..., :2] / 255; t = np.where(t <= .04045, t / 12.92, ((t + .055) / 1.055) ** 2.4); M = [t]
while len(M[-1]) > 4: a = M[-1]; M.append((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4)
def tap(u, v, l, c):                                                                                     # wrapped, bilinear, from the level that fits
    m = M[int(np.clip(round(l), 0, len(M) - 1))][..., c]; n = len(m); x = u * n - .5; y = v * n - .5; i = np.floor(x).astype(int); j = np.floor(y).astype(int); a = x - i; b = y - j; return (m[j % n, i % n] * (1 - a) + m[j % n, (i + 1) % n] * a) * (1 - b) + (m[(j + 1) % n, i % n] * (1 - a) + m[(j + 1) % n, (i + 1) % n] * a) * b
ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); out = np.full((S, S), .8, 'f4')
for uv, (x, y, w, h), k, wall in zip(z['uv'], z['r'], z['k'], z['wall']):
    if k in (4, 5) or k > 7: continue
    x0, y0 = int(x - .5) - 1, int(y - .5) - 1; W, H = int(round(w)) + 3, int(round(h)) + 3; W = min(W, S - x0); H = min(H, S - y0); s = ((np.arange(W) + x0 + .5 - x) / max(w, 1e-3)).clip(0, 1)[None, :, None]; q = ((np.arange(H) + y0 + .5 - y) / max(h, 1e-3)).clip(0, 1)[:, None, None]; A = (uv[0] * (1 - s) + uv[1] * s) * (1 - q) + (uv[3] * (1 - s) + uv[2] * s) * q; den = max(1e-3, np.linalg.norm(uv[1] - uv[0]) / max(w, 1)); m = np.ones((H, W)); L = lambda sc: np.log2(max(1e-6, 1024 * sc * den))
    if k < 3 or k > 5: m = .42 + .80 * tap(A[..., 1] * .043, A[..., 0] * .043, L(.043), 0) * tap(A[..., 0] * .13 + .37, A[..., 1] * .13 + .37, L(.13), 1)
    if wall: m = m * (1 - .38 + .38 * ss(tap(A[..., 0] * .31, A[..., 1] * .021, L(.31), 1), .70, .90))
    out[y0:y0 + H, x0:x0 + W] = m / 1.25
Image.fromarray((out[::-1].clip(0, 1) * 255).astype('u1')).save(O + '/stain.jpg', quality=90); print('stains', out.min(), out.max())
