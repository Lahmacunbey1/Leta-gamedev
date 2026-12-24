#!/usr/bin/env python3
"""Runs long production jobs. Reads from files what is done: after a shutdown the same command continues.
    job_queue.py jobs.json [--workers 3] [--log queue.log] [--status]        to stop: touch jobs.json.stop
jobs.json: [{"name":"rock_01", "command":["blender","-b","rock.py","--","1"], "output":["out/rock_01.png"], "input":["rock.py"], "big":false, "after":["common"]}, ...]
A job counts as done when all its outputs exist and are newer than its inputs. Only one "big" job runs at a time (memory). A failing job is tried after more."""
import argparse, json, os, subprocess, threading, time
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('jobs'); p.add_argument('--workers', type=int, default=2); p.add_argument('--log', default='queue.log'); p.add_argument('--tries', type=int, default=2); p.add_argument('--status', action='store_true', help='print the state without running')
a = p.parse_args(); I = json.load(open(a.jobs, encoding='utf-8')); name = {i['name']: i for i in I}; m = lambda f: os.path.getmtime(f) if os.path.exists(f) and os.path.getsize(f) else 0
def is_done(i): c = i.get('output', []); return bool(c) and all(m(f) for f in c) and min(m(f) for f in c) >= max([m(g) for g in i.get('input', [])] or [0])
if a.status: k = [i['name'] for i in I if not is_done(i)]; print('%d jobs, %d done, left: %s' % (len(I), len(I)-len(k), ' '.join(k[:40]))); raise SystemExit
lock = threading.Lock(); running = set(); failed = {}; big = [0]; g = open(a.log, 'a', buffering=1, encoding='utf-8'); write = lambda s: (g.write(time.strftime('%d.%m %H:%M:%S ')+s+'\n'), print(s, flush=True))
def pick():
    for i in I:
        if i['name'] in running or failed.get(i['name'], 0) >= a.tries or is_done(i) or (i.get('big') and big[0]): continue
        if all(o not in name or is_done(name[o]) for o in i.get('after', [])): return i
def workers():
    while not os.path.exists(a.jobs+'.stop'):
        with lock:
            i = pick()
            if i: running.add(i['name']); big[0] += bool(i.get('big'))
            elif not running: return
        if not i: time.sleep(.5); continue
        t = time.time(); code = -1; last = ''
        try: r = subprocess.run(i['command'], capture_output=True, text=True, cwd=i.get('folder')); code = r.returncode; last = (r.stderr or r.stdout).strip().split('\n')[-1][:160]
        except Exception as h: last = repr(h)[:160]
        with lock:
            running.discard(i['name']); big[0] -= bool(i.get('big')); good = is_done(i)
            if not good: failed[i['name']] = failed.get(i['name'], 0)+1
        write('%s %s %.0f s%s' % ('ok' if good else 'FAILED', i['name'], time.time()-t, '' if good else ' code %d: %s' % (code, last)))
write('started: %d jobs, %d already done' % (len(I), sum(is_done(i) for i in I))); T = [threading.Thread(target=workers) for _ in range(a.workers)]; [t.start() for t in T]; [t.join() for t in T]; k = [i['name'] for i in I if not is_done(i)]; write('stopped: %s' % ('all done' if not k else '%d left: %s' % (len(k), ' '.join(k[:20]))))
