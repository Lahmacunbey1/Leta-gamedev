#!/usr/bin/env python3
"""Measures glTF/GLB animation clips without playing them. Needs only numpy.

  python3 clip_inspect.py file.glb                 all clips: length, frames, loop gap, travel speed
  python3 clip_inspect.py file.glb Walk_Loop ...   details of the chosen ones: contacts, joint angles
Options: --left/--right foot bone name, --toe-left/--toe-right, --hips (give them if they aren't found)

'ground': backward speed of the planted foot = the speed the clip must travel at (m/s).
          Move the character at that speed or set playback to  real speed / ground;  otherwise feet slide.
'gap'   : joint that differs most between first and last frame (degrees). Above 2 a loop shows its seam.
The up axis is taken as +Y (glTF convention).
"""
import sys, json, struct, re, argparse, os, base64
import numpy as np
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def read(path):
    d=open(path,'rb').read()
    if d[:4]!=b'glTF':
        g=json.loads(d); return g,[base64.b64decode(b['uri'].split(',',1)[1]) if b['uri'].startswith('data:') else open(os.path.join(os.path.dirname(path),b['uri']),'rb').read() for b in g['buffers']]
    n=struct.unpack('<I',d[12:16])[0]; g=json.loads(d[20:20+n]); return g,[d[28+n:]]
def array(g,B,i):
    a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); c=NC[a['type']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride') or t.itemsize*c; buf=B[bv['buffer']]
    r=np.lib.stride_tricks.as_strided(np.frombuffer(buf,t,offset=o,count=((a['count']-1)*st)//t.itemsize+c),(a['count'],c),(st,t.itemsize)).astype(float)
    if a.get('normalized'): r=np.maximum(r/np.iinfo(t).max,-1)
    return r
def Rm(q):
    x,y,z,w=np.moveaxis(q,-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def sample(g,B,an,fps=60):
    """resamples a clip -> (time, world matrices [frame,node,4,4], local rotations)"""
    S=an['samplers']; T=max(g['accessors'][s['input']]['max'][0] for s in S); t0=min(g['accessors'][s['input']]['min'][0] for s in S)
    n=max(2,int(round((T-t0)*fps))+1); t=np.linspace(t0,T,n); N=len(g['nodes'])
    tr=np.zeros((n,N,3)); ro=np.zeros((n,N,4)); sc=np.ones((n,N,3))
    for i,d in enumerate(g['nodes']): tr[:,i]=d.get('translation',[0,0,0]); ro[:,i]=d.get('rotation',[0,0,0,1]); sc[:,i]=d.get('scale',[1,1,1])
    for c in an['channels']:
        i=c['target'].get('node'); p=c['target']['path']
        if i is None or p=='weights': continue
        s=S[c['sampler']]; k=array(g,B,s['input'])[:,0]; v=array(g,B,s['output'])
        if s.get('interpolation')=='CUBICSPLINE': v=v.reshape(-1,3,v.shape[-1])[:,1]
        j=np.clip(np.searchsorted(k,t,'right')-1,0,max(0,len(k)-2)); 
        if len(k)==1: r=np.repeat(v,n,0)
        else:
            u=np.clip((t-k[j])/np.maximum(k[j+1]-k[j],1e-9),0,1)[:,None]
            if s.get('interpolation')=='STEP': u=(u>=1)*1.
            a,b=v[j],v[j+1]
            if p=='rotation': b=np.where((a*b).sum(1,keepdims=True)<0,-b,b)
            r=a*(1-u)+b*u
        if p=='rotation': ro[:,i]=r/np.linalg.norm(r,axis=1,keepdims=True)
        elif p=='translation': tr[:,i]=r
        else: sc[:,i]=r
    L=np.zeros((n,N,4,4)); L[...,3,3]=1; L[...,:3,:3]=Rm(ro)*sc[...,None,:]; L[...,:3,3]=tr
    for i,d in enumerate(g['nodes']):
        if 'matrix' in d: L[:,i]=np.array(d['matrix']).reshape(4,4).T
    W=np.zeros_like(L); done=set()
    def walk(i,P):
        W[:,i]=L[:,i] if P is None else W[:,P]@L[:,i]
        for c in g['nodes'][i].get('children',[]): walk(c,i)
    children={c for d in g['nodes'] for c in d.get('children',[])}
    for i in range(N):
        if i not in children: walk(i,None)
    return t,W,ro
def find(g,patterns,side):
    name=[d.get('name','') for d in g['nodes']]; ek=set(j for s in g.get('skins',[]) for j in s['joints']) or range(len(name))
    y=(r'(left|(^|[._\-: ])l([._\- ]|$)|[._]l$|_l_)' if side=='left' else r'(right|(^|[._\-: ])r([._\- ]|$)|[._]r$|_r_)') if side else ''
    for p in patterns:
        for i in ek:
            if re.search(p,name[i],re.I) and (not y or re.search(y,name[i],re.I)) and not re.search(r'ik|ctrl|control|pole',name[i],re.I): return i
def angle(a,b,c):
    u=b-a; v=c-b; return np.degrees(np.arccos(np.clip((u*v).sum(1)/np.linalg.norm(u,axis=1)/np.linalg.norm(v,axis=1),-1,1)))
def trimmed(x): x=np.sort(x); return x[int(len(x)*.2):int(np.ceil(len(x)*.8))].mean()     # drop the ends (touch-down and lift-off)
def measure(g,B,an,K):
    t,W,ro=sample(g,B,an); P=W[...,:3,3]; r=dict(name=an.get('name','?'),length=t[-1]-t[0],frames=len(t))
    ek=sorted(set(j for s in g.get('skins',[]) for j in s['joints'])); 
    if ek: r['gap']=float(np.degrees(2*np.arccos(np.clip(np.abs((ro[0,ek]*ro[-1,ek]).sum(1)),0,1))).max())
    h=P[:,K['hips']]; r['root']=h[-1]-h[0]; r['bounce']=np.ptp(h[:,1]); dt=t[1]-t[0]; ground=[]; r['foot']={}
    r['root'][1]=0
    for y in('left','right'):
        f,p=P[:,K[y]],P[:,K['toe_'+y]] if K.get('toe_'+y) is not None else P[:,K[y]]
        ha,hp=f[:,1]-np.min(f[:,1]),p[:,1]-np.min(p[:,1]); low=np.minimum(ha,hp)
        vp,va=np.gradient(p,dt,axis=0),np.gradient(f,dt,axis=0); v=np.where((hp<=.02)[:,None]|(hp<ha)[:,None],vp,va); v[:,1]=0   # speed of the point that touches the ground; while the heel lands the toe still swings
        down=low<.025*max(.5,np.ptp(P[0,ek,1]) if ek else 1.7)/1.7
        hv=np.linalg.norm(v,axis=1); ground.append(v[down]); d=np.diff(down.astype(int)); r['foot'][y]=dict(share=down.mean(),on=t[1:][d>0],off=t[1:][d<0],speed=trimmed(hv[down]) if down.any() else 0)
    q=np.concatenate(ground); r['ground']=trimmed(np.linalg.norm(q,axis=1)) if len(q) else 0
    r['P']=P; r['t']=t; return r
def bones(g,o):
    A=dict(hips=['pelvis','hips?$','^hip','root']); K=dict(hips=find(g,A['hips'],None))
    for y in('left','right'):
        K[y]=find(g,['^(?!.*(toe|ball)).*foot','ankle'],y); K['toe_'+y]=find(g,['ball','toe(?!.*end)'],y)
        K['shin_'+y]=find(g,['calf','shin','lowerleg','leg(?!.*up)(?!.*thigh)'],y); K['thigh_'+y]=find(g,['thigh','upperleg','upleg'],y)
        K['upper_'+y]=find(g,['upperarm','upper_arm','(?<!fore)(?<!lower)arm'],y); K['fore_'+y]=find(g,['lowerarm','forearm','lower_arm'],y); K['hand_'+y]=find(g,['hand$','hand[._]?[lr]$','hand(?!.*(thumb|index|middle|ring|pinky))','wrist'],y)
    name={d.get('name'):i for i,d in enumerate(g['nodes'])}
    for k,v in o.items():
        if v: K[k]=name[v]
    return K
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('file'); a.add_argument('clip',nargs='*')
    for x in('left','right','toe-left','toe-right','hips'): a.add_argument('--'+x)
    o=a.parse_args(); g,B=read(o.file); K=bones(g,dict(left=o.left,right=o.right,toe_left=o.toe_left,toe_right=o.toe_right,hips=o.hips))
    if any(K[k] is None for k in('hips','left','right')): sys.exit('bones not found, pass them by hand. Names: '+', '.join(d.get('name','?') for d in g['nodes']))
    name=lambda i:'-' if i is None else g['nodes'][i].get('name'); print('bones:',{k:name(v) for k,v in K.items() if k in('hips','left','right','toe_left','shin_left','hand_left')})
    print(f"{'clip':32}{'len s':>6}{'frm':>5}{'gap°':>7}{'grnd m/s':>9}{'root m':>7}{'bounce cm':>10}{'contact%':>10}")
    for an in g.get('animations',[]):
        if o.clip and an.get('name') not in o.clip: continue
        r=measure(g,B,an,K); print(f"{r['name'][:31]:32}{r['length']:6.2f}{r['frames']:5}{r.get('gap',0):7.1f}{r['ground']:9.2f}{np.linalg.norm(r['root']):7.2f}{r['bounce']*100:10.1f}{r['foot']['left']['share']*100:5.0f}/{r['foot']['right']['share']*100:.0f}")
        if o.clip:
            P=r['P']
            for y in('left','right'):
                f=r['foot'][y]; print(f"   {y}: lands {np.round(f['on'],2).tolist()} lifts {np.round(f['off'],2).tolist()}")
                for n,(x,z,w) in dict(knee=('thigh_'+y,'shin_'+y,y),elbow=('upper_'+y,'fore_'+y,'hand_'+y)).items():
                    if None not in(K[x],K[z],K[w]): q=angle(P[:,K[x]],P[:,K[z]],P[:,K[w]]); print(f"   {y} {n}: min {q.min():.0f}°, max {q.max():.0f}° (t={r['t'][q.argmax()]:.2f})")
