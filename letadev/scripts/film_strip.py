#!/usr/bin/env python3
"""Frame strip from a film. Needs ffmpeg.
film_strip.py FILM OUTPUT.jpg [--start s] [--end s] [--frames n] [--columns n] [--width px] [--crop x,y,w,h] [--zoom k] [--compare OLD_FILM]"""
import argparse, math, subprocess, sys

def length(f):
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True,check=True).stdout)

def chain(a, start, end, columns, rows):
    n = columns*rows
    f = [f'fps={n/(end-start):.5f}']
    if a.crop:
        x,y,w,h = a.crop.split(',')
        f.append(f'crop={w}:{h}:{x}:{y}')
    f.append(f'scale=iw*{a.zoom}:-2' if a.crop and a.zoom!=1 else f'scale={a.width}:-2')
    f.append(f'tile={columns}x{rows}:padding=4:color=0x20242c')
    return ','.join(f)

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('film'); p.add_argument('output')
p.add_argument('--start',type=float,default=0); p.add_argument('--end',type=float)
p.add_argument('--frames',type=int,default=12); p.add_argument('--columns',type=int,default=4)
p.add_argument('--width',type=int,default=480); p.add_argument('--crop'); p.add_argument('--zoom',type=float,default=1)
p.add_argument('--compare',help='puts the same frames of an older film underneath')
a = p.parse_args()
end = a.end if a.end else length(a.film)-0.05
columns = min(a.columns,a.frames) if not a.compare else a.frames
rows = 1 if a.compare else math.ceil(a.frames/columns)
k = ['ffmpeg','-v','error','-y','-ss',str(a.start),'-t',str(end-a.start),'-i',a.film]
if a.compare:
    k += ['-ss',str(a.start),'-t',str(end-a.start),'-i',a.compare]
    z = chain(a,a.start,end,columns,rows)
    k += ['-filter_complex',f'[0:v]{z}[a];[1:v]{z}[b];[a][b]vstack=2[o]','-map','[o]']
else:
    k += ['-vf',chain(a,a.start,end,columns,rows)]
sys.exit(subprocess.run(k+['-frames:v','1','-q:v','3',a.output]).returncode)
