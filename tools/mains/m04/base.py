# body base, rig, cloth fitting (from chars/c08/build.py)
import json,numpy as np
V=[];F=[];G=[];Tt=[];FT=[];g=''
for l in open('mh/base.obj'):
    if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('vt '):Tt.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('g '):g=l.split()[1]
    elif l.startswith('f '):
        q=[x.split('/') for x in l.split()[1:]];F.append([int(a[0])-1 for a in q]);FT.append([int(a[1])-1 for a in q]);G.append(g)
V=np.array(V);Tt=np.array(Tt)
def targ(n,w):
    for l in open(f'mh/t/{n}.target'):
        if l[0]=='#' or not l.strip():continue
        a=l.split();V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
targ('caucasian',1);targ('avg',.3);targ('muscle',.62);targ('tall',.02)
G=np.array(G);BF=np.where(G=='body')[0];bodyv=np.unique(np.concatenate([F[i] for i in BF]))
V[:,1]-=V[bodyv,1].min();V*=.1;HEIGHT=V[bodyv,1].max()
joint={n:V[np.unique(np.concatenate([F[i] for i in np.where(G==n)[0]]))].mean(0) for n in set(G) if n.startswith('joint')}
rig=json.load(open('mh/rig.json'));W=json.load(open('mh/weights.json'))['weights'];BN=list(rig);bi={b:i for i,b in enumerate(BN)}
WM=np.zeros((len(V),len(BN)))
for b,l in W.items():
    if b in bi:
        for i,w in l: WM[i,bi[b]]=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-9)
def jp(e): return joint[e['cube_name']] if e['strategy']=='CUBE' else V[e['vertex_indices']].mean(0)
def nm(v,f):
    N=np.zeros_like(v)
    for q in f:
        for a in range(1,len(q)-1):
            n=np.cross(v[q[a]]-v[q[0]],v[q[a+1]]-v[q[0]]);N[[q[0],q[a],q[a+1]]]+=n
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def cloth(d,obj,mh):
    sc={};R=[];on=False
    for l in open(f'{d}/{mh}',errors='ignore'):
        a=l.split()
        if not a:continue
        if a[0] in('x_scale','y_scale','z_scale'):ax='xyz'.index(a[0][0]);sc[ax]=abs(V[int(a[1]),ax]-V[int(a[2]),ax])/(float(a[3]))
        elif a[0]=='verts':on=True
        elif on and (a[0].isdigit()):R.append(a)
        elif on:break
    s=np.array([sc[0],sc[1],sc[2]]);v=[];w=[]
    for a in R:
        if len(a)==1:i=int(a[0]);v.append(V[i]);w.append(WM[i])
        else:
            i=[int(x) for x in a[:3]];u=np.array([float(x) for x in a[3:6]]);o=np.array([float(x) for x in a[6:9]]) if len(a)>6 else 0
            v.append(u@V[i]+o*s);w.append(np.clip(u,0,None)@WM[i])
    f=[];ft=[];t=[]
    for l in open(f'{d}/{obj}',errors='ignore'):
        if l.startswith('vt '):t.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '):
            q=[x.split('/') for x in l.split()[1:]];f.append([int(a[0])-1 for a in q]);ft.append([int(a[1])-1 for a in q])
    t=np.array(t);w=np.array(w);w/=np.maximum(w.sum(1,keepdims=True),1e-9);return np.array(v),f,[t[q] for q in ft],w
SHOE=('packs/shoes02/clothes/culturalibre_sneakers','sneakers.obj','culturalibre_sneakers.mhclo')
_dy=cloth(*SHOE)[0][:,1].min();V[:,1]-=_dy
for _j in joint:joint[_j]=joint[_j]-np.array([0,_dy,0])
BV=nm(V,[F[i] for i in BF])
def adjac(n,f):
    a=[set() for _ in range(n)]
    for q in f:
        for k in range(len(q)):a[q[k]].add(q[k-1]);a[q[k-1]].add(q[k])
    return [np.array(sorted(x),int) for x in a]
SS=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
