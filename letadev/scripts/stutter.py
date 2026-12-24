#!/usr/bin/env python3
"""Stutter report from frame times. Input: one time (ms) per line, or "ms;cause" / "ms,cause".
    stutter.py frames.txt [--target 60] [--image output.png] [--seconds]     --seconds: input is in seconds, not ms
The number to watch isn't the average budget the mean of the worst one percent and the spike count."""
import argparse, re, sys
from collections import Counter
import numpy as np
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); p.add_argument('--target', type=float, default=60); p.add_argument('--image'); p.add_argument('--seconds', action='store_true')
a = p.parse_args(); t = []; cause = []
for l in open(a.file, encoding='utf-8'):
    m = re.match(r'\s*([0-9]*\.?[0-9]+)\s*[;,]?\s*(.*)', l)
    if m: t.append(float(m.group(1))*(1000 if a.seconds else 1)); cause.append(m.group(2).strip())
t = np.array(t)
if len(t) < 30: sys.exit('at least 30 frames needed, found %d' % len(t))
budget = 1000/a.target; s = np.sort(t)[::-1]; worst = s[:max(1, len(t)//100)].mean(); med = float(np.median(t))
local = np.array([np.median(t[max(0, i-15):i+16]) for i in range(len(t))]); spikes = np.nonzero((t > local*1.6) & (t > budget*1.15))[0]
diff = np.abs(np.diff(t)); groups = np.split(spikes, np.nonzero(np.diff(spikes) > 3)[0]+1) if len(spikes) else []
print('frames %d, length %.1f s, target %.1f ms' % (len(t), t.sum()/1000, budget)); print('median %.1f ms  mean %.1f  worst 1%% %.1f  longest %.1f' % (med, t.mean(), worst, s[0]))
print('frames over budget %.1f%%, mean frame-to-frame change %.2f ms' % (100*(t > budget*1.05).mean(), diff.mean())); print('spikes %d (%.1f per minute)' % (len(groups), len(groups)/(t.sum()/60000)))
if len(groups) > 2:
    when = np.cumsum(t)/1000; gaps = np.diff([when[k[0]] for k in groups]); print('between spikes %.2f s (deviation %.2f)%s' % (gaps.mean(), gaps.std(), ': regular spacing, look for a timer or garbage collection' if gaps.std() < .15*gaps.mean() else ''))
for k in sorted(groups, key=lambda k: -t[k].max())[:6]: j = k[np.argmax(t[k])]; print('  at %.2f s  %.1f ms  %s' % (t[:j].sum()/1000, t[j], cause[j]))
c = Counter(n for i, n in enumerate(cause) if n and i in set(spikes))
if c: print('causes:', ', '.join('%s ×%d' % v for v in c.most_common(5)))
print('verdict:', 'smooth' if len(groups)/(t.sum()/60000) < 2 and worst < budget*1.3 else 'average is fine, isolated stutters' if med <= budget*1.05 else 'slow overall: reduce the budget first')
if a.image:
    import cv2
    W, H = min(1800, max(600, len(t)*2)), 300; im = np.full((H, W, 3), 22, np.uint8); top = max(budget*3, np.percentile(t, 99.5)*1.1); y = lambda v: int(H-8-(H-20)*min(1, v/top))
    for i, v in enumerate(t): x = int(i*W/len(t)); cv2.line(im, (x, H-8), (x, y(v)), (70, 80, 240) if i in set(spikes) else (120, 190, 110), max(1, W//len(t)))
    cv2.line(im, (0, y(budget)), (W, y(budget)), (230, 230, 230), 1); cv2.putText(im, '%.1f ms' % budget, (6, y(budget)-5), 0, .42, (230, 230, 230), 1); cv2.imwrite(a.image, im)
