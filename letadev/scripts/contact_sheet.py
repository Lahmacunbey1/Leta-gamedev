#!/usr/bin/env python3
"""Lays drawings out at one size on one page; look-alike and plain ones stand out at once.
    contact_sheet.py OUTPUT.jpg IMAGE... [--size 300] [--columns 6] [--normal nh.png | _n.png] [--background 24,30,44]
--normal: normal map file. A name in the same folder (nh.png) or a suffix replacing the extension (_n.png). R right, G up; light from upper left."""
import argparse, os, cv2, numpy as np
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('output'); p.add_argument('image', nargs='+'); p.add_argument('--size', type=int, default=300); p.add_argument('--columns', type=int, default=6)
p.add_argument('--normal'); p.add_argument('--background', default='24,30,44')
a = p.parse_args(); background = np.float32([float(v)/255 for v in a.background.split(',')][::-1]); tiles = []
for f in a.image:
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    if im is None: print('could not open:', f); continue
    im = im.astype(np.float32)/(65535 if im.dtype == np.uint16 else 255)
    if im.ndim == 2: im = np.dstack([im]*3)
    al = im[..., 3:] if im.shape[2] == 4 else np.ones((*im.shape[:2], 1), np.float32); color = im[..., :3]
    if a.normal:
        beside = os.path.join(os.path.dirname(f), a.normal); n = cv2.imread(beside if os.path.exists(beside) else os.path.splitext(f)[0]+a.normal, cv2.IMREAD_UNCHANGED)
        if n is not None:
            n = cv2.resize(n[..., :3].astype(np.float32)/255, color.shape[1::-1]); nx, ny = n[..., 2]*2-1, n[..., 1]*2-1; nz = np.sqrt(np.clip(1-nx*nx-ny*ny, .05, 1))
            color = np.clip(color*(.28+1.15*np.clip(nx*-.55+ny*.66+nz*.51, 0, None))[..., None], 0, 1)
    f_ = color*al+background*(1-al); s = (a.size-12)/max(f_.shape[:2]); f_ = cv2.resize(f_, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    c = np.tile(background, (a.size, a.size, 1)).astype(np.float32); y, x = (a.size-f_.shape[0])//2, (a.size-f_.shape[1])//2; c[y:y+f_.shape[0], x:x+f_.shape[1]] = f_
    c = (c*255).clip(0, 255).astype(np.uint8); name = os.path.basename(f); name = os.path.basename(os.path.dirname(f)) if len({os.path.basename(r) for r in a.image}) < len(a.image)*.5 else os.path.splitext(name)[0]
    cv2.putText(c, name[:int(a.size/8)], (5, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (235, 235, 235), 1, cv2.LINE_AA); tiles.append(c)
while len(tiles) % a.columns: tiles.append(np.tile((background*255).astype(np.uint8), (a.size, a.size, 1)))
cv2.imwrite(a.output, np.vstack([np.hstack(tiles[i:i+a.columns]) for i in range(0, len(tiles), a.columns)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(a.output, len(a.image), 'drawings')
