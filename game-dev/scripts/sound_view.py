#!/usr/bin/env python3
"""Waveform and spectrum picture of sounds, with measurements. Any format ffmpeg opens.
    sound_view.py OUTPUT.jpg SOUND... [--columns 5]
Printed: length, peak (dBFS), fall from peak to -20 dB (ms), tone share. Above 0.30 the sound slips into a single note (buzz, whistle)."""
import argparse, os, subprocess, cv2, numpy as np
from scipy.signal import stft
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('output'); p.add_argument('sound', nargs='+'); p.add_argument('--columns', type=int, default=5); a = p.parse_args(); SR = 44100; tiles = []
def tone(D):          # share of the strongest narrow band
    P = D**2; P = P[2:]; top = P.sum() or 1; e = np.argsort(P.sum(1))[::-1][:3]; return float(sum(P[max(0, i-1):i+2].sum() for i in e[:1])/top)
for f in a.sound:
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    if len(x) < 512: print('could not open or too short:', f); continue
    W, H = 330, 190; fr, tt, Z = stft(x, SR, nperseg=1024, noverlap=896); M = np.abs(Z); D = 20*np.log10(M+1e-6); fy = np.geomspace(60, 15000, H)[::-1]
    I = cv2.resize(np.stack([D[np.argmin(np.abs(fr-q))] for q in fy]).astype(np.float32), (W, H)); im = cv2.applyColorMap(((I-I.max()+72)/72*255).clip(0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
    for q in (100, 300, 1000, 3000, 10000): y = int(np.argmin(np.abs(fy-q))); cv2.line(im, (0, y), (5, y), (255, 255, 255), 1); cv2.putText(im, str(q), (8, y+4), 0, .32, (225, 225, 225), 1, cv2.LINE_AA)
    wv = np.full((64, W, 3), 20, np.uint8)
    for i in range(W): s = x[int(i*len(x)/W):int((i+1)*len(x)/W)+1]; cv2.line(wv, (i, int(40-22*min(1, s.max()))), (i, int(40-22*max(-1, s.min()))), (125, 220, 125), 1)
    e = np.sqrt(np.convolve(x*x, np.ones(220)/220, 'same')); k = int(e.argmax()); u = np.nonzero(e[k:] < e[k]*.1)[0]; peak = 20*np.log10(max(1e-6, np.abs(x).max())); fall = 1000*(u[0] if len(u) else len(x)-k)/SR; share = tone(M); name = os.path.splitext(os.path.basename(f))[0]
    cv2.putText(wv, name[:36], (4, 12), 0, .38, (255, 255, 255), 1, cv2.LINE_AA); print('%-28s %5.2f s  peak %6.1f dB  -20 dB %5.0f ms  tone %.2f%s' % (name[:28], len(x)/SR, peak, fall, share, '  SINGLE TONE' if share > .30 else '')); tiles.append(np.vstack([wv, im]))
while len(tiles) % a.columns: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(a.output, np.vstack([np.hstack(tiles[i:i+a.columns]) for i in range(0, len(tiles), a.columns)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
