#!/usr/bin/env python3
"""Takes only the clips you need from a large animation GLB and drops unused data. Needs only numpy.

  python3 clip_extract.py source.glb output.glb Idle_Loop Walk_Loop Sprint_Loop
  python3 clip_extract.py source.glb output.glb --add other.glb:Slide_Loop ...   (adds clips from the same skeleton)
  --rename    maps Unreal style bone names (pelvis, calf_l, index_01_l) to the ones in human.glb (DEF-hips, DEF-shin.L, ...)
              use it with --add when two packs share one skeleton under different names, such as the two Quaternius libraries
  --no-images  drops textures      --no-model  skeleton and clips only
Constant channels shrink to two keys, rotations are stored in 16 bits. The source licence must allow changes and sharing.
"""
import sys, json, struct, argparse, copy, os
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from clip_inspect import read, array, NC, CT
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('source'); a.add_argument('output'); a.add_argument('clip',nargs='*'); a.add_argument('--add',nargs='*',default=[]); a.add_argument('--rename',action='store_true'); a.add_argument('--no-images',action='store_true'); a.add_argument('--no-model',action='store_true')
o=a.parse_args(); g,B=read(o.source); n=copy.deepcopy(g); data=bytearray(); n['bufferViews']=[]; n['accessors']=[]; n['animations']=[]; cache={}
def embed(b,tgt=None):
    while len(data)%4: data.append(0)
    v={'buffer':0,'byteOffset':len(data),'byteLength':len(b)}; data.extend(b)
    if tgt: v['target']=tgt
    n['bufferViews'].append(v); return len(n['bufferViews'])-1
def acc(i,tgt=None):
    if i in cache: return cache[i]
    s=g['accessors'][i]; d=array({**g,'accessors':[{**s,'normalized':False}]},B,0); t=np.dtype(CT[s['componentType']]); d=d.astype(t); w=d.shape[1]*t.itemsize
    if tgt==34962 and w%4: d=np.pad(d.view('u1').reshape(len(d),-1),((0,0),(0,4-w%4)))      # vertex data is aligned to 4 bytes
    v={k:x for k,x in s.items() if k not in('byteOffset','bufferView')}; v['bufferView']=embed(d.tobytes(),tgt)
    if tgt==34962 and w%4: n['bufferViews'][-1]['byteStride']=w+4-w%4
    n['accessors'].append(v); cache[i]=len(n['accessors'])-1; return cache[i]
def write(d,kind,ct=5126,norm=False,mm=False):
    v={'bufferView':embed(d.astype(CT[ct]).tobytes()),'componentType':ct,'count':len(d),'type':kind}
    if norm: v['normalized']=True
    if mm: v['min']=[float(d.min())]; v['max']=[float(d.max())]
    n['accessors'].append(v); return len(n['accessors'])-1
if o.no_model:
    for d in n['nodes']: d.pop('mesh',None); d.pop('skin',None)
    for k in('meshes','materials','textures','images','samplers'): n.pop(k,None)
for m in n.get('meshes',[]):
    for p in m['primitives']:
        p['attributes']={k:acc(i,34962) for k,i in p['attributes'].items()}
        if 'indices' in p: p['indices']=acc(p['indices'],34963)
        if 'targets' in p: p['targets']=[{k:acc(i,34962) for k,i in t.items()} for t in p['targets']]
for s in n.get('skins',[]):
    if 'inverseBindMatrices' in s: s['inverseBindMatrices']=acc(s['inverseBindMatrices'])
if o.no_images:
    for k in('textures','images','samplers'): n.pop(k,None)
    for m in n.get('materials',[]):
        for k in('normalTexture','occlusionTexture','emissiveTexture','extensions'): m.pop(k,None)
        for k in('baseColorTexture','metallicRoughnessTexture'): m.get('pbrMetallicRoughness',{}).pop(k,None)
for im in n.get('images',[]):
    if 'bufferView' in im:
        v=g['bufferViews'][im['bufferView']]; q=v.get('byteOffset',0); im['bufferView']=embed(B[v['buffer']][q:q+v['byteLength']])
name={d.get('name'):i for i,d in enumerate(g['nodes'])}
UE={'pelvis':'hips','spine_01':'spine.001','spine_02':'spine.002','spine_03':'spine.003','neck_01':'neck','Head':'head','clavicle':'shoulder','upperarm':'upper_arm','lowerarm':'forearm','hand':'hand','thigh':'thigh','calf':'shin','foot':'foot','ball':'toe'}
def rename(b):
    if not b or b in name: return b
    if b in UE: return 'DEF-'+UE[b]
    p=b.rsplit('_',1); side={'l':'.L','r':'.R'}.get(p[-1])
    if side and p[0] in UE: return 'DEF-'+UE[p[0]]+side
    q=p[0].split('_')
    return f"DEF-{'' if q[0]=='thumb' else 'f_'}{q[0]}.{q[1]}{side}" if side and len(q)==2 and q[1].isdigit() else b
def take(h,H,nm,new):
    an=next((x for x in h.get('animations',[]) if x.get('name')==nm),None)
    if an is None: sys.exit(f"no such clip: {nm}. Available: "+', '.join(x.get('name','?') for x in h.get('animations',[])))
    out={'name':new,'channels':[],'samplers':[]}; times={}; T=max(h['accessors'][s['input']]['max'][0] for s in an['samplers'])
    for c in an['channels']:
        nd=h['nodes'][c['target']['node']].get('name'); nd=rename(nd) if o.rename else nd; p=c['target']['path']; s=an['samplers'][c['sampler']]
        if nd not in name: lost.add(nd); continue
        k=array(h,H,s['input']); v=array(h,H,s['output']); ip=s.get('interpolation','LINEAR')
        if ip=='LINEAR' and np.ptp(v,0).max()<1e-4:
            d=g['nodes'][name[nd]]; r=np.array(d.get(p,{'rotation':[0,0,0,1],'scale':[1,1,1],'translation':[0,0,0]}[p]))
            if np.abs(v[0]-r).max()<1e-4: continue            # same as the rest pose
            k=np.array([[0.],[T]]); v=v[[0,0]]
        q=k.astype('f4').tobytes()
        if q not in times: times[q]=write(k,'SCALAR',mm=True)
        w=write(np.round(np.clip(v,-1,1)*32767),'VEC4',5122,True) if p=='rotation' and ip!='CUBICSPLINE' else write(v,'VEC%d'%v.shape[1])
        out['channels'].append({'sampler':len(out['samplers']),'target':{'node':name[nd],'path':p}}); out['samplers'].append({'input':times[q],'output':w,'interpolation':ip})
    n['animations'].append(out)
lost=set()
for k in o.clip: take(g,B,k,k)
files={}
for e in o.add:
    y,k=e.rsplit(':',1); h=files.setdefault(y,None) or read(y); files[y]=h; take(h[0],h[1],k,k)
n['buffers']=[{'byteLength':len(data)}]
while len(data)%4: data.append(0)
j=json.dumps({k:v for k,v in n.items() if v!=[] },separators=(',',':'),ensure_ascii=False).encode(); j+=b' '*(-len(j)%4)
open(o.output,'wb').write(b'glTF'+struct.pack('<II',2,28+len(j)+len(data))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(data),0x4E4942)+data)
print(o.output,round(os.path.getsize(o.output)/1024),'KB',len(n['animations']),'clips')
if lost: print('bones without a match (their motion was dropped):',', '.join(sorted(str(x) for x in lost)))
