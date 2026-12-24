"""python3 sound.py motion.json out.wav first last     steps, wind, cloth and landings made from the events of the run (60 fps frames)"""
import sys, json, wave, numpy as np; from scipy.signal import butter, sosfilt
J = json.load(open(sys.argv[1])); A, B = map(int, sys.argv[3:5]); R = 48000; n = int((B - A) / 60 * R); g = np.random.default_rng(3); out = np.zeros((n, 2))
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=R, output='sos'), x, axis=0)
def put(t, x, v, pan=0.):
    i = int(t * R); k = min(len(x), n - i)
    if i >= 0 and k > 0: out[i:i + k, 0] += x[:k] * v * (1 - .5 * pan); out[i:i + k, 1] += x[:k] * v * (1 + .5 * pan)
def hit(d, lo, hi, dec): t = np.arange(int(d * R)) / R; return band(g.normal(size=len(t)), lo, hi) * np.exp(-t * dec) * np.minimum(1, t / .002)
def thud(f, d): t = np.arange(int(d * R)) / R; return np.sin(2 * np.pi * (f * t + f * .5 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 16)
def norm(x): return x / np.abs(x).max()
z = np.array([q[3] for q in J['z']]); y = np.array([q[1] for q in J['z']]); sp = np.hypot(z, np.gradient(y) * 60); t = np.arange(n) / R; s = np.interp(t, (np.arange(len(sp)) - A) / 60, sp); wind = np.stack([band(g.normal(size=n), 180, 1100), band(g.normal(size=n), 180, 1100)], 1); out += wind / np.abs(wind).max() * (.05 + .03 * (s / 4.4) ** 2 + .012 * np.sin(t * .9))[:, None]; far = band(g.normal(size=n), 45, 160); out += (far / np.abs(far).max() * .10)[:, None]
side = 1
for f, e, *_, w in J['log']:
    q = (f - A) / 60; v = g.uniform(.8, 1.15)
    if e == 'step': side = -side; put(q, norm(hit(.13, 700 * v, 5200, 42)), .20, side * .2); put(q, norm(thud(95 * v, .12)), .22, side * .2); put(q + .035, norm(hit(.10, 1800, 7000, 50)), .07, side * .2)
    if e == 'touch': put(q, norm(hit(.10, 300, 2600, 48)), .30)
    if e == 'trick': d = .62; u = np.linspace(0, 1, int(d * R)); x = band(g.normal(size=len(u)), 350, 1500) * np.sin(np.pi * u) ** 2; put(q + .05, norm(x), .26); put(q, norm(hit(.16, 300, 3500, 30)), .3); put(q, norm(thud(75, .2)), .3)
    if e == 'land': put(q, norm(thud(62, .32)), .62); put(q, norm(hit(.24, 250, 3800, 22)), .42); put(q + .05, norm(hit(.35, 1500, 6500, 12)), .10)
    if e in ('climb', 'vault'): put(q, norm(hit(.22, 900, 4200, 15)), .10)
out = np.tanh(out * 1.25); k = int(.25 * R); out[:k] *= np.linspace(0, 1, k)[:, None]; k = int(.6 * R); out[-k:] *= np.linspace(1, 0, k)[:, None]
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((out / max(1, np.abs(out).max()) * .92 * 32767).astype('<i2').tobytes()); print('peak', round(float(np.abs(out).max()), 2), 'seconds', n / R)
