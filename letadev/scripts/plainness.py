#!/usr/bin/env python3
"""Ranks drawings from plain to detailed. It picks what to look at, it doesn't judge (dark detail on dark also looks plain).
    plainness.py IMAGE... [--top 25] [--output rank.json]
Columns: detail share (clear lines, hatches, grilles), widest gap (relative to object size), empty surface share."""
import argparse, json, os, cv2, numpy as np
from multiprocessing import Pool
def measure(f):
    b = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    if b is None or b.ndim < 3: return None
    if b.shape[2] == 3: b = np.dstack([b, np.full(b.shape[:2], 255, b.dtype)])
    k = 300/max(b.shape[:2]); s = cv2.resize(b, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(np.float32)/255
    A = (s[..., 3] > .9).astype(np.uint8); inner = cv2.erode(A, np.ones((5, 5), np.uint8))
    if inner.sum() < 400: return None
    g = np.zeros(A.shape, np.float32); norm = np.maximum(.2, cv2.GaussianBlur(A.astype(np.float32), (0, 0), 4))
    for c in range(3): q = np.where(A > 0, s[..., c], 0).astype(np.float32); g = np.maximum(g, np.abs(q-cv2.GaussianBlur(q, (0, 0), 4)/norm))
    det = (g > .085) & (inner > 0); u = cv2.distanceTransform(((~det)*A).astype(np.uint8), cv2.DIST_L2, 3); size = np.sqrt(inner.sum())
    return dict(file=f, detail=float(det.sum()/inner.sum()), gap=float(np.percentile(u[inner > 0], 95)/size), empty=float((u > .045*size)[inner > 0].mean()))
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('image', nargs='+'); p.add_argument('--top', type=int, default=25); p.add_argument('--output')
    a = p.parse_args()
    with Pool(min(4, os.cpu_count() or 2)) as h: R = [r for r in h.imap(measure, a.image, chunksize=4) if r]
    R.sort(key=lambda r: -(r['empty']+r['gap']-.35*r['detail'])); print('%-4s %-46s %8s %8s %6s' % ('rank', 'file', 'detail', 'gap', 'empty'))
    for i, r in enumerate(R[:a.top]): print('%-4d %-46s %8.2f %8.3f %6.2f' % (i+1, '/'.join(r['file'].split('/')[-2:])[-46:], r['detail'], r['gap'], r['empty']))
    if a.output: json.dump(R, open(a.output, 'w'), indent=1)
