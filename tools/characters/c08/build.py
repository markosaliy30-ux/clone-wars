import bpy,json,sys,os,numpy as np
from mathutils import Matrix,Vector,Quaternion
from scipy.spatial import cKDTree
LOD=sys.argv[1]
CF={'ultra':dict(head=1.,cloth=1.,cards=3300,cap=1,tex=2048,ct=1024,wr=1),
    'high':dict(head=.5,cloth=.7,cards=1500,cap=0,tex=2048,ct=1024,wr=1),
    'medium':dict(head=.2,cloth=.32,cards=900,cap=0,tex=1024,ct=512,wr=0),
    'low':dict(head=.075,cloth=.13,cards=400,cap=0,tex=512,ct=256,wr=0)}[LOD]
PL=dict(ultra=2,high=2,medium=1,low=1)[LOD]
rng=np.random.RandomState(7)
# ---------- body base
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
targ('caucasian',1);targ('avg',.35);targ('heavy',.1);targ('muscle',.55);targ('tall',.22)
G=np.array(G);bodyv=np.unique(np.concatenate([F[i] for i in np.where(G=='body')[0]]))
V[:,1]-=V[bodyv,1].min();k=.1;V*=k;print('height',V[bodyv,1].max())
joint={n:V[np.unique(np.concatenate([F[i] for i in np.where(G==n)[0]]))].mean(0) for n in set(G) if n.startswith('joint')}
rig=json.load(open('mh/rig.json'));W=json.load(open('mh/weights.json'))['weights'];BN=list(rig);bi={b:i for i,b in enumerate(BN)}
WM=np.zeros((len(V),len(BN)))
for b,l in W.items():
    if b in bi:
        for i,w in l: WM[i,bi[b]]=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-9)
def jp(e): return joint[e['cube_name']] if e['strategy']=='CUBE' else V[e['vertex_indices']].mean(0)
parts=[]
def add(n,v,f,uv,w,mat,**k): parts.append(dict(n=n,v=np.asarray(v),f=f,uv=uv,w=w,mat=mat,**k))
def nm(v,f):
    N=np.zeros_like(v)
    for q in f:
        for a in range(1,len(q)-1):
            n=np.cross(v[q[a]]-v[q[0]],v[q[a+1]]-v[q[0]])
            N[[q[0],q[a],q[a+1]]]+=n
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def cloth(d,obj,mh):
    sc={};R=[];on=False
    for l in open(f'{d}/{mh}'):
        a=l.split()
        if not a: 
            continue
        if a[0] in('x_scale','y_scale','z_scale'):
            ax='xyz'.index(a[0][0]);sc[ax]=abs(V[int(a[1]),ax]-V[int(a[2]),ax])/(float(a[3]))
        elif a[0]=='verts':on=True
        elif on and (a[0].isdigit()):
            R.append(a)
        elif on:break
    s=np.array([sc[0],sc[1],sc[2]]);v=[];w=[]
    for a in R:
        if len(a)==1:i=int(a[0]);v.append(V[i]);w.append(WM[i])
        else:
            i=[int(x) for x in a[:3]];u=np.array([float(x) for x in a[3:6]]);o=np.array([float(x) for x in a[6:9]]) if len(a)>6 else 0
            v.append(u@V[i]+o*s);w.append(np.clip(u,0,None)@WM[i])
    f=[];ft=[];t=[]
    for l in open(f'{d}/{obj}'):
        if l.startswith('vt '):t.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '):
            q=[x.split('/') for x in l.split()[1:]];f.append([int(a[0])-1 for a in q]);ft.append([int(a[1])-1 for a in q])
    t=np.array(t);w=np.array(w);w/=np.maximum(w.sum(1,keepdims=True),1e-9);return np.array(v),f,[t[q] for q in ft],w
P='packs/'
_sv=cloth(P+'shoes02/clothes/culturalibre_sneakers','sneakers.obj','culturalibre_sneakers.mhclo')[0];_dy=_sv[:,1].min();V[:,1]-=_dy
for _j in joint:joint[_j]=joint[_j]-np.array([0,_dy,0])
def noise3(p,f,sd,o=3):
    from mathutils import noise
    return np.array([noise.fractal(Vector(x*f+sd),1.2,2.,o) for x in p])
v,f,uv,w=cloth(P+'shirts02/clothes/elvs_hooded_sweat_jacket1','ladieshoodiedown1.obj','elvs_hooded_sweat_jacket1.mhclo')

nj=joint['joint-neck'];adj=[set() for _ in v]
for q in f:
    for a in range(len(q)):adj[q[a]].add(q[a-1]);adj[q[a-1]].add(q[a])
adj=[np.array(list(x)) for x in adj]
SS=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
aw=w[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand','clav'))]].sum(1)
yy=v[:,1]/nj[1];k_=(1-SS(.80,.88,yy))*(1-SS(.1,.5,aw))+.35*SS(.5,.9,aw)+.75*SS(.02,.2,aw)*(1-SS(.6,.9,aw))*(1-SS(.80,.87,yy))
k_=np.minimum(k_,1)
for _ in range(26):v=v+(k_*.6)[:,None]*(np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)])-v)
lo=(1-SS(.70,.86,yy))*(1-SS(.1,.5,aw));cz=np.array([0,0,.02]);v=v+(v-cz)*np.array([.05,0,.10])*lo[:,None]
t_=SS(nj[1]-.035,nj[1]+.055,v[:,1])*(1-SS(.4,.8,aw));v[:,0]*=1-.24*t_;v[:,1]+=.028*t_;bk=v[:,2]<nj[2];v[:,2]+=np.where(bk,.02,0)*t_

wa=np.array([w[a].mean(0) if len(a) else w[i] for i,a in enumerate(adj)]);od=np.abs(wa-w).sum(1);io=np.where((np.abs(v[:,0])>.2)&(od>.25))[0];print('weight outliers',[(v[i].round(2).tolist(),od[i].round(2)) for i in io][:6])
for _ in range(4):w=.5*w+.5*np.array([w[a].mean(0) if len(a) else w[i] for i,a in enumerate(adj)])
w/=w.sum(1,keepdims=True)
# close pinholes in the source mesh (open loops of up to 8 edges)
nx_={}
de=set((q[k-1],q[k]) for q in f for k in range(len(q)))
for a,b in de:
    if (b,a) not in de:nx_[b]=a
sn=set()
for a in list(nx_):
    if a in sn:continue
    lp=[a];c_=nx_[a]
    while c_ in nx_ and c_!=a and len(lp)<9:lp.append(c_);c_=nx_[c_]
    sn|=set(lp)
    if c_==a and 3<=len(lp)<=8:f.append(lp);uvm={i:t for q,u in zip(f[:-1],uv) for i,t in zip(q,u) if i in lp};uv.append(np.array([uvm[i] for i in lp]));print('closed hole',len(lp),v[lp].mean(0).round(2))
add('hoodie',v,f,[u*16 for u in uv],w,'knit',grow=.007,wr=1)
v,f,uv,w=cloth(P+'pants01/clothes/cortu_cargo_pants','cargo_pants.obj','cortu_cargo_pants.mhclo');print('pants',len(v),v.min(0),v.max(0));add('pants',v,f,uv,w,'pants',grow=.002)
v,f,uv,w=cloth(P+'shoes02/clothes/culturalibre_sneakers','sneakers.obj','culturalibre_sneakers.mhclo');print('shoes',len(v),v.min(0));add('shoes',v,f,uv,w,'shoe')
shoe_min=v[:,1].min()
W_ok=WM[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand'))]].sum(1)<.3
tf=[i for i in np.where(G=='body')[0] if all(abs(V[j,0])<.19 and nj[1]-.24<V[j,1]<nj[1]+.09 and W_ok[j] for j in F[i])]
ids=np.unique(np.concatenate([F[i] for i in tf]));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids));bn=nm(V,[F[i] for i in np.where(G=='body')[0]])
add('tee',V[ids]+bn[ids]*.011,[list(re[F[i]]) for i in tf],[Tt[FT[i]]*20 for i in tf],WM[ids],'knit')
# hands only
hb=[bi[b] for b in BN if any(b.startswith(x) for x in('hand','thumb','index','middle','ring','pinky'))]
hw=WM[:,hb].sum(1);la=WM[:,[bi['lowerarm_l'],bi['lowerarm_r']]].sum(1)
def dwr(i):
    s='l' if V[i,0]>0 else 'r';a,b=joint[f'joint-{s}-elbow'],joint[f'joint-{s}-hand'];return (V[i]-a)@(b-a)/((b-a)@(b-a))
hf=[i for i in np.where(G=='body')[0] if all(hw[j]>.5 or (la[j]>.4 and dwr(j)>.72) for j in F[i])]
def crop(t): return np.c_[(t[:,0]-.34)/.42,(t[:,1])/.21]
ids=np.unique(np.concatenate([F[i] for i in hf]));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids))
add('hands',V[ids],[list(re[F[i]]) for i in hf],[crop(Tt[FT[i]]) for i in hf],WM[ids],'hand')
# wrist: fade the skin-pack texture into plain hand tone under the cuff
import cv2
_t=cv2.imread('tex/hand.png').astype('f4');_wm=np.zeros(_t.shape[:2],'f4');_hm=np.zeros(_t.shape[:2],'u1');_sz=np.array([_t.shape[1],_t.shape[0]])
for i in hf:
    p_=crop(Tt[FT[i]]);p_=(np.c_[p_[:,0],1-p_[:,1]]*_sz).round().astype(np.int32);w_=1-np.clip((np.mean([dwr(j) for j in F[i]])-.97)/.16,0,1)
    cv2.fillConvexPoly(_hm,p_,1)
    if w_>0:cv2.fillConvexPoly(_wm,p_,float(w_));cv2.polylines(_wm,[p_],True,float(w_),9)
_ref=np.median(_t[(_hm>0)&(_wm==0)],0);_wm=np.clip(cv2.GaussianBlur(_wm,(0,0),5)*1.15,0,1)[...,None];cv2.imwrite(f'tex/hand_{LOD}.png',_t*(1-_wm)+_ref*_wm)
_iy,_ix=np.unravel_index(np.argmax(cv2.GaussianBlur(_wm[...,0],(0,0),12)),_wm.shape[:2]);_pt=np.array([(_ix+.5)/_sz[0],1-(_iy+.5)/_sz[1]]);_h=[q for q in parts if q['n']=='hands'][0];_n=0
for i_,q_ in enumerate(_h['uv']):
    if q_.min()<0 or q_.max()>1:_h['uv'][i_]=np.tile(_pt,(len(q_),1))+(q_-q_.mean(0))*.02;_n+=1
print('wrist faces remapped',_n,'of',len(_h['uv']),_pt)
# ---------- head
D=np.load('ict.npz');Q=np.load('ref.npz');Vs=Q['Vs'].astype(float);v0=D['v'].astype(float);hv=np.load('hv.npy')
En=list(D['En'])
En_=lambda n:D['E'][En.index(n)]
pf=np.load('p.npy');ec=dict(zip(En,pf[-len(En):]))
for n_,x_ in(('eyeBlink_L',.36),('eyeBlink_R',.36),('mouthLowerDown_L',-.95),('mouthLowerDown_R',-.95),('mouthUpperUp_L',-.2),('mouthUpperUp_R',-.2),('mouthStretch_L',.05),('mouthStretch_R',.05)):Vs=Vs+x_*En_(n_)
S0=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
x,y,z=Vs.T.copy();ax_=np.abs(x);G_=lambda cx,cy,cz,r:np.exp(-((ax_-cx)**2+(y-cy)**2+(z-cz)**2)/(2*r*r))
fc=(z>-6)*1.                                             # proportions measured with olay.py
o_=np.maximum(ax_-4.2,0);nx=ax_-o_*.11*S0(-13,-9,y)
nx*=1-.02*S0(1.5,-4.5,y)*S0(-14,-9.5,y)
mw=np.exp(-(np.maximum(ax_-1.2,0)/2.6)**2-((y+2.4)/1.9)**2)*(z>5);nx*=1--.05*mw
ny=np.where(y<3.8,np.where(y>-9,3.8+(y-3.8)*.972,y+(3.8+(-9-3.8)*.972+9)),y);ny=y+(ny-y)*S0(-15,-9.5,y);ny=ny-.9*np.maximum(ax_-5.2,0)*S0(-8.5,-11.5,y);ny=np.where(ny>8,8+(ny-8)*.93,ny)
# jaw corner out and down, cheeks flatter, brow ridge softer
jc=G_(6.0,-4.6,.8,1.5);nx+=.34*jc;ny-=.15*jc
ck=G_(4.4,-1.2,8.2,1.9);nz=z-.42*ck;nx-=.22*ck
nz-=.42*G_(2.6,5.3,10.2,1.4)
ch=G_(1.3,-7.6,9.5,1.3);nx+=.12*ch
Vs=np.c_[np.sign(x)*nx,ny,nz]
eL,eR=joint['joint-l-eye'],joint['joint-r-eye'];ey=(Vs[21451:22221].mean(0)+Vs[23021:23791].mean(0))/2
s=.01*1.10;print('eye dist MH',eL[0]-eR[0]);off=(eL+eR)/2-ey*s;off[0]=0
def H(x): return x*s+off
mat=D['mat'];Fq=D['F'];Tq=D['T'];hm=(mat<=1)
hF=[[a for a in q if a>=0] for q in Fq[hm]];hT=[[a for a in q if a>=0] for q in Tq[hm]];hM=mat[hm]
yv=v0[:,1]
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
hw_=np.zeros((len(v0),len(BN)));t=ss(-12,-5.5,yv+.35*np.maximum(-v0[:,2],0)*0);u=ss(-17,-12.5,yv);hw_[:,bi['head']]=t;hw_[:,bi['neck_01']]=(1-t)*u;hw_[:,bi['spine_03']]=(1-t)*(1-u)
for mi,nme in((0,'face'),(1,'back')):
    ix=[i for i in range(len(hF)) if hM[i]==mi and min(yv[hF[i]])>-17.2]
    if mi==0:HFi=ix
hy=H(Vs);cut=lambda p:p[...,1]-(nj[1]-.028)-(-.55*(p[...,2]-nj[2])*1.0)
fa=[i for i in range(len(hF)) if cut(hy[hF[i]]).max()>-.045]
ids=np.unique(np.concatenate([hF[i] for i in fa]));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids))
ids_h=ids;add('head',H(Vs[ids]),[list(re[hF[i]]) for i in fa],[D['vt'][hT[i]]-[hM[i],0] for i in fa],hw_[ids],['face','back'],mi=[int(hM[i]) for i in fa])
hd=np.zeros(len(BN));hd[bi['head']]=1
# eyes
for a,b,sd in((21451,22221,1),(23021,23791,-1)):
    e=Vs[a:b];c=e.mean(0);fe=[[x-a for x in q if x>=0] for q in Fq[(mat==(4 if sd>0 else 6))]]
    if LOD in('medium','low'):
        fe2=[];n1,n2=(14,8) if LOD=='medium' else (8,5);r=1.5;vv=[[0,0,r]]
        for i in range(1,n2):
            for j in range(n1):th=i/n2*1.9;p=j/n1*6.283;vv.append([r*np.sin(th)*np.cos(p),r*np.sin(th)*np.sin(p),r*np.cos(th)])
        for j in range(n1):fe2.append([0,1+j,1+(j+1)%n1])
        for i in range(n2-2):
            for j in range(n1):a0=1+i*n1;fe2.append([a0+j,a0+n1+j,a0+n1+(j+1)%n1,a0+(j+1)%n1])
        lo_,hi_=e.min(0),e.max(0);rr_=(hi_[0]-lo_[0])/2;cc=(lo_+hi_)/2;cc[2]=lo_[2]+rr_;e=np.array(vv)/1.5*rr_+cc;fe=fe2
    gz=np.array([-.035*sd,-.03,1]);gz/=np.linalg.norm(gz);d=(e-c)/np.linalg.norm(e-c,axis=1,keepdims=True);rx=np.array([1,0,0])-gz*gz[0];rx/=np.linalg.norm(rx);ry=np.cross(gz,rx)
    an=np.arccos(np.clip(d@gz,-1,1))/np.radians(70);n=np.hypot(d@rx,d@ry)+1e-9;uvv=np.c_[.5+.5*np.minimum(an,.99)*(d@rx)/n,.5+.5*np.minimum(an,.99)*(d@ry)/n]
    add('eye',H(e),fe,[uvv[q] for q in fe],np.tile(hd,(len(e),1)),'eye')
# hair field
nb=[set() for _ in range(11248)]
for q in hF:
    if max(q)<11248:
        for a in range(len(q)):nb[q[a]].add(q[a-1]);nb[q[a-1]].add(q[a])
isb=np.arange(len(v0))>=9409
h=hv.copy();ear=(np.arange(len(v0))>=6706)&(np.arange(len(v0))<=7440)
nape=-4.6
back=isb&(yv>nape)&~((v0[:,2]>-1.)&(yv<4));h=np.maximum(h,back)
h=np.where((yv>10.8),1,h);h[ear]=0;h[yv<nape-1]=0
h=h[:11248]
for _ in range(5):h=np.array([.4*h[i]+.6*np.mean([h[j] for j in nb[i]]) if nb[i] else h[i] for i in range(11248)])
h[ear[:11248]]=0
hN=nm(Vs[:11248],[q for q in hF if max(q)<11248])
top=ss(3.,10.5,Vs[:11248,1]);ln=(.25+.75*ss(-4.5,2,Vs[:11248,1]))*(.55+.75*top)*ss(.3,.95,h)
np.save('h.npy',h)
tr=[]
for q in hF:
    if max(q)<11248 and np.mean(h[q])>.4:
        for a in range(1,len(q)-1):tr.append([q[0],q[a],q[a+1]])
tr=np.array(tr)
# cap
cq=[q for q in hF if max(q)<11248 and np.mean(h[q])>.6];ids=np.unique(np.concatenate(cq));re=-np.ones(11248,int);re[ids]=np.arange(len(ids))
no=noise3(Vs[ids],1.1,3,2);cv=Vs[ids]+hN[ids]*(ln[ids]*ss(.62,1,h[ids])*(.62+.26*no)+.03)[:,None]-hN[ids]*.05*(ln[ids]<.05)[:,None]
def sph(p):
    p=p-[0,4,0];return np.c_[np.arctan2(p[:,0],p[:,2])*3,p[:,1]*.32]
def suv(q):
    x=sph(Vs[q]);x[:,0]-=np.round((x[:,0]-x[0,0])/(6*np.pi))*6*np.pi;return x
add('cap',H(cv),[list(re[q]) for q in cq],[suv(q) for q in cq],np.tile(hd,(len(ids),1)),'cap',sub=CF['cap'])
# cards
A=np.linalg.norm(np.cross(Vs[tr[:,1]]-Vs[tr[:,0]],Vs[tr[:,2]]-Vs[tr[:,0]]),axis=1)*(.5+h[tr].mean(1))
cz_=Vs[tr].mean(1);A=A*(1+dict(ultra=.4,high=.8,medium=3.,low=5.)[LOD]*ss(4.5,7.5,cz_[:,2])*ss(6,8.5,cz_[:,1]))
n=CF['cards'];pk=rng.choice(len(tr),n,p=A/A.sum());b=rng.dirichlet([1,1,1],n)
B=lambda a:(a[tr[pk]]*b.reshape(n,3,*([1]*(a.ndim-1)))).sum(1)
p=B(Vs[:11248]);N=B(hN);N/=np.linalg.norm(N,axis=1,keepdims=True)
SG=3 if LOD in('ultra','high') else 2
tp=ss(4.5,10,p[:,1]);fr=ss(3.5,8.5,p[:,2])*tp;bk=1-ss(-6,0,p[:,2])
L=(1.35+2.7*tp-.5*bk*(1-tp)+.4*fr)*(rng.uniform(.75,1.15,n)+fr*(rng.uniform(-.35,.4,n)+.45*noise3(p,1.3,77,2))+(0 if LOD in('ultra','high') else .15)*fr);L*=.3+.7*ss(-4.8,2.,p[:,1])
nap=1-ss(-4,0,p[:,1])
fl=np.stack([np.sign(p[:,0])*.12*(1-tp)+tp*(.35-(.95 if LOD in('ultra','high') else .6)*fr),-(1-tp)*1.-.15*fr,tp*(1.-.25*bk)-.22*(1-tp)],1)
clump=np.stack([noise3(p,.55,40+i*9,2) for i in range(3)],1);fl+=clump*(.3+.7*tp-.62*fr)[:,None]+rng.randn(n,3)*(.10+.12*tp)[:,None]
fl-=N*(fl*N).sum(1,keepdims=True);fl/=np.linalg.norm(fl,axis=1,keepdims=True)
lift=.20+.42*tp+.25*tp*clump[:,1]*(1-fr)-.1*fr;lift*=.45+.55*ss(-4.5,1,p[:,1])
kt=cKDTree(Vs[:11248]);size=(3500/n)**.42
wd=rng.uniform(.75,1.25,n)*size*(.8+.35*tp)
d=fl+N*lift[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True)
P0=p+N*(.05+.3*rng.rand(n)*(.4+.6*tp))[:,None]-d*.25;rows=[P0];x=P0;dirs=[d]
for i in range(SG):
    x=x+d*(L/SG)[:,None]
    dd_,ii=kt.query(x);nn_=hN[ii];sd=((x-Vs[ii])*nn_).sum(1);want=.22+.35*tp+.12*i
    x=x+nn_*np.maximum(want*(.35+.65*ss(-4.5,1,p[:,1]))-sd,0)[:,None]*(dd_<6)[:,None]
    dd_,ii=kt.query(x);nn_=hN[ii];sd=((x-Vs[ii])*nn_).sum(1);x=x-nn_*np.maximum(sd-(.5+1.1*tp+.15*i),0)[:,None]
    rows.append(x);d=d*.75+np.array([0,-1,0])*(.30+.25*fr)[:,None]*(i+1)/SG*1.4-nn_*.12*(1-fr)[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True)
rl=rng.uniform(-.45,.45,n)[:,None];tx=np.cross(fl,N);tx/=np.linalg.norm(tx,axis=1,keepdims=True);tx=tx*np.cos(rl)+N*np.sin(rl)
vv=np.stack([q for i,x in enumerate(rows) for q in(x-tx*wd[:,None]*(.5-.08*i),x+tx*wd[:,None]*(.5-.08*i))],1).reshape(-1,3)
tf_=fr>.35;ti=np.where(tf_&(rng.rand(n)<(.75 if LOD in('ultra','high') else .4)),3,rng.randint(0,3,n));u0=(ti%2)*.5;w0=(ti//2)*.5;K=2*(SG+1);fs_=[];uvc=[]
for i in range(n):
    for j in range(SG):
        o=K*i+2*j;fs_.append([o,o+1,o+3,o+2]);a_,b_=w0[i]+.004+.488*j/SG,w0[i]+.004+.488*(j+1)/SG;uvc.append(np.array([[u0[i]+.08,a_],[u0[i]+.42,a_],[u0[i]+.42,b_],[u0[i]+.08,b_]]))
cnn=np.repeat(N,K,0)+np.repeat(tx,K,0)*np.tile([-.35,.35],n*(SG+1))[:,None];cnn/=np.linalg.norm(cnn,axis=1,keepdims=True)
add('hair',H(vv),fs_,uvc,np.tile(hd,(K*n,1)),'hair',cn=cnn,nodec=1)
from teeth import teeth_part,TEETH_R
add(*teeth_part(D,Vs,H,hd,LOD))
# ================= blender
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
C=lambda p:np.c_[p[:,0],-p[:,2],p[:,1]]
import cv2
os.makedirs(f'tx_{LOD}',exist_ok=True)
def img(n,sz,nc=False):
    a=cv2.imread(f'tex/{n}.png',-1)
    if a.shape[0]>sz:a=cv2.resize(a,(int(a.shape[1]*sz/a.shape[0]),sz),interpolation=cv2.INTER_AREA)
    p=os.path.abspath(f'tx_{LOD}/{n}.png');cv2.imwrite(p,a);i=bpy.data.images.load(p)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def mk(n,col=None,nr=None,rough=.8,metal=0,rgb=(1,1,1),ns=1.,alpha=False,rt=None,sz=1024):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Base Color'].default_value=(*rgb,1)
    if col:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=img(col,sz);nt.links.new(t.outputs[0],b.inputs['Base Color'])
        if alpha:
            q=nt.nodes.new('ShaderNodeMath');q.operation='GREATER_THAN';q.inputs[1].default_value=.35;nt.links.new(t.outputs[1],q.inputs[0]);nt.links.new(q.outputs[0],b.inputs['Alpha'])
    if nr and LOD!='low':
        t=nt.nodes.new('ShaderNodeTexImage');t.image=img(nr,sz,True);k=nt.nodes.new('ShaderNodeNormalMap');k.inputs[0].default_value=ns;nt.links.new(t.outputs[0],k.inputs[1]);nt.links.new(k.outputs[0],b.inputs['Normal'])
    m.use_backface_culling=n in('face','back','hand','eye','cap');return m
ct=CF['ct'];M=dict(teeth=mk('teeth','teeth',None,.25,sz=128),face=mk('face','face','face_n',.6,sz=CF['tex'],ns=.8),back=mk('back','back',None,.6,sz=256),eye=mk('eye','eye',None,.08,sz=512),hair=mk('hair','hair',None,.62,alpha=True,sz=ct),cap=mk('cap','cap','cap_n',.98,sz=512,ns=.8),
 knit=mk('hoodie','knit','knit_n',.96,sz=512,ns=.35),pants=mk('pants','pants','pants_n',.88,sz=ct),shoe=mk('shoes','shoe',None,.6,sz=ct),hand=mk('hands',f'hand_{LOD}',None,.55,sz=ct),stud=mk('stud',None,None,.12,1.,(.92,.93,.95)))
ad=bpy.data.armatures.new('Rig');ao=bpy.data.objects.new('Rig',ad);sc.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
for b in BN:
    e=ad.edit_bones.new(b);hh_,tt_=jp(rig[b]['head']),jp(rig[b]['tail'])
    if b=='Root':hh_,tt_=np.zeros(3),np.array([0,0,.15])
    e.head=C(hh_[None])[0];e.tail=C(tt_[None])[0];e.roll=rig[b]['roll']
    if (e.tail-e.head).length<.005:e.tail=e.head+Vector((0,0,.03))
for b in BN:
    if rig[b]['parent'] and rig[b]['parent'] in bi:ad.edit_bones[b].parent=ad.edit_bones[rig[b]['parent']]
bpy.ops.object.mode_set(mode='OBJECT')
obs=[];tot=0
for q in parts:
    v=C(q['v']);me=bpy.data.meshes.new(q['n']);me.from_pydata(v.tolist(),[],[list(map(int,x)) for x in q['f']]);ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',np.concatenate(q['uv']).astype('f4').ravel())
    ms=q['mat'] if isinstance(q['mat'],list) else [q['mat']]
    for m in ms:me.materials.append(M[m])
    if 'mi' in q:me.polygons.foreach_set('material_index',q['mi'])
    ob=bpy.data.objects.new(q['n'],me);sc.collection.objects.link(ob);w=q['w']
    for i,b in enumerate(BN):
        ix=np.where(w[:,i]>.01)[0]
        if len(ix):
            vg=ob.vertex_groups.new(name=b)
            for x in ix:vg.add([int(x)],float(w[x,i]),'REPLACE')
    me.polygons.foreach_set('use_smooth',[not q.get('flat')]*len(me.polygons));me.update()
    if 'cn' in q:me.normals_split_custom_set_from_vertices(C(q['cn']).tolist())
    bpy.context.view_layer.objects.active=ob
    def ap(t,**k):
        x=ob.modifiers.new('m',t)
        for a,c in k.items():setattr(x,a,c)
        bpy.ops.object.modifier_apply(modifier=x.name)
    if q['n']=='tee':
        import bmesh
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=C(np.array([[0,nj[1]-.028,nj[2]]]))[0],plane_no=Vector((0,-.55,1)).normalized(),clear_outer=True)
        hp=hy[:11248];fr_=(hp[:,2]>nj[2]-.01);hp=hp[fr_];kt=cKDTree(hp[:,:2])
        for x in bm.verts:
            hgt=cut(np.array([x.co.x,x.co.z,-x.co.y]));t=float(np.clip(1+hgt/.05,0,1))
            if t>0 and -x.co.y>nj[2]-.01:
                d_,i_=kt.query([x.co.x,x.co.z],k=4);wz=1/(d_+1e-4);zt=(hp[i_,2]*wz).sum()/wz.sum()+.004
                if d_[0]<.02:x.co.y=x.co.y*(1-t)-zt*t
            if LOD in('medium','low'):                          # tuck the shirt under the neck at the sides
                sd_=float(np.clip((abs(x.co.x)-.035)/.025,0,1))*float(np.clip(1+hgt/.09,0,1));x.co.z-=.02*sd_;x.co.x*=1-.06*sd_
        bm.to_mesh(me);bm.free();me.update();M['knit']and 0
    if q.get('sub'):
        ap('SUBSURF',levels=1,render_levels=1);co=np.array([x.co for x in ob.data.vertices]);nn=np.array([x.normal for x in ob.data.vertices]);nz=noise3(co,190.,1.,2);co+=nn*(nz*.0022)[:,None];ob.data.vertices.foreach_set('co',co.astype('f4').ravel());ob.data.update()
    if q.get('grow'):
        if q.get('wr') and CF['wr']:ap('SUBSURF',levels=1,render_levels=1)
        if q['n']=='pants':ap('SUBSURF',levels=PL,render_levels=PL)
        co=np.array([x.co for x in ob.data.vertices]);nn=np.array([x.normal for x in ob.data.vertices]);dd=np.full(len(co),q['grow'])
        if q.get('wr') and CF['wr']:
            sq=co*[.8,.7,1.4];nz=noise3(sq,9.,5.,2);rd=1-np.abs(nz)*2.2;dd=dd+.0045*rd-.001
        co+=nn*dd[:,None];ob.data.vertices.foreach_set('co',co.astype('f4').ravel());ob.data.update()
    r=1 if q.get('nodec') or q['n']=='eye' else CF['head' if q['n'] in('head','cap') else 'cloth']
    if q['n']=='teeth':r=TEETH_R[LOD]
    if q['n']=='hoodie' and CF['wr']:r=.27 if LOD=='ultra' else .15
    if q['n']=='pants':r=1 if LOD!='low' else .6
    if q['n']=='shoes' and LOD=='ultra':r=.7
    if q['n']=='head' and LOD in('medium','low'):              # keep detail round the eyes, nose bridge and neck edge
        vg=ob.vertex_groups.new(name='dec');V_=Vs[ids_h];G2=lambda x0,y0,rx,ry:np.exp(-((np.abs(V_[:,0])-x0)/rx)**2-((V_[:,1]-y0)/ry)**2)*(V_[:,2]>3);kp=np.clip(.45*(V_[:,2]>1.5)+.4*G2(2.4,3.2,2.,1.8)+.7*G2(0,-2.5,3.6,1.6)+.35*(V_[:,1]<-9.5)*(np.abs(V_[:,0])>3.)+.6*(np.abs(V_[:,0])>6.6)*(V_[:,1]>-3)*(V_[:,1]<5)*(V_[:,2]>-2.5),0,.85)
        for i_,k_ in enumerate(kp):vg.add([i_],float(1-k_),'REPLACE')
        ap('DECIMATE',ratio=r,vertex_group='dec',vertex_group_factor=.6);ob.vertex_groups.remove(ob.vertex_groups['dec']);r=1
    if r<1:ap('DECIMATE',ratio=max(r,.35 if (q['n']=='hands' and LOD=='low') else r))
    if q['n']=='hoodie' and LOD!='ultra':                 # keep the hood lining clear of the neck
        hb=H(Vs[:11248]);nk_=np.where((Vs[:11248,1]<-6)&(hb[:,1]>nj[1]-.05))[0];hc=C(hb);hnb=C(hN);kn=cKDTree(hc[nk_]);cnt=0
        for x in ob.data.vertices:
            d_,j_=kn.query(x.co);j_=nk_[j_]
            if d_<.05:
                sd=float((np.array(x.co)-hc[j_])@hnb[j_])
                if -.03<sd<.012 and x.co.z>nj[1]-.02:x.co=x.co+Vector(hnb[j_]*(.012-sd));cnt+=1
        ob.data.update();print('lining moved',cnt)
    if q['n']=='hoodie':                                   # iron out faces the decimator folded over
        import bmesh
        for it_ in range(6):
            bm=bmesh.new();bm.from_mesh(ob.data);bm.normal_update();bad=set()
            for x in bm.faces:
                nb_=[y for g_ in x.verts for y in g_.link_faces if y is not x]
                if nb_ and x.normal.dot(sum((y.normal for y in nb_),Vector()).normalized())<-.05:bad|=set(x.verts)
            print('folded verts',len(bad))
            if not bad:bm.free();break
            for _ in range(8):bmesh.ops.smooth_vert(bm,verts=list(bad),factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
            bm.to_mesh(ob.data);bm.free();ob.data.update()
    tr_=sum(len(x.vertices)-2 for x in ob.data.polygons);tot+=tr_;print('  ',q['n'],tr_)
    ob.parent=ao;x=ob.modifiers.new('arm','ARMATURE');x.object=ao;obs.append(ob)
# merge duplicates (eyes, studs)
for n in('eye',):
    o=[x for x in list(bpy.data.objects) if x.type=='MESH' and x.name.startswith(n)];bpy.ops.object.select_all(action='DESELECT')
    for x in o:x.select_set(True)
    bpy.context.view_layer.objects.active=o[0];bpy.ops.object.join()
print(LOD,'TRIS',tot)
# ---------- idle
pb=ao.pose.bones
for b in pb:b.rotation_mode='QUATERNION'
up=bpy.context.view_layer.update
def aim(b,d,tw=0):
    d=Vector(d).normalized();up();m=pb[b].matrix.copy();cur=m.to_3x3()@Vector((0,1,0));q=cur.rotation_difference(d);R=Matrix.Rotation(tw,3,d)@q.to_matrix()@m.to_3x3().normalized();mm=R.to_4x4();mm.translation=m.translation;pb[b].matrix=mm;up()
def rot(b,ax,a):
    up();m=pb[b].matrix.copy();R=Matrix.Rotation(a,3,Vector(ax))@m.to_3x3().normalized();mm=R.to_4x4();mm.translation=m.translation;pb[b].matrix=mm;up()
ao.animation_data_create();act=bpy.data.actions.new('Idle');ao.animation_data.action=act
n=120
for fr in range(0,n+1,12):
    a=2*np.pi*fr/n;sc.frame_set(fr)
    for b in pb:b.matrix_basis=Matrix()
    br=np.sin(a);sw=np.sin(a+.8)
    rot('spine_02',(1,0,0),-.012*br);rot('spine_03',(1,0,0),-.018*br);rot('spine_01',(0,1,0),.008*sw)
    rot('neck_01',(1,0,0),.016*br);rot('head',(0,0,1),.03*np.sin(a));rot('head',(1,0,0),.012*sw)
    for s_,x in(('l',1),('r',-1)):
        fd=(Vector(pb['foot_'+s_].bone.tail_local)-Vector(pb['foot_'+s_].bone.head_local));fd=Matrix.Rotation(-.12*x,3,'Z')@fd
        aim('thigh_'+s_,(.075*x,-.035,-1));aim('calf_'+s_,(.055*x,.05,-1));aim('foot_'+s_,fd)
        aim('upperarm_'+s_,(.27*x,.03,-1+.0*br));aim('lowerarm_'+s_,(.10*x,-.26-.012*br,-1));aim('hand_'+s_,(.05*x,-.2,-1),tw=.0)
        up();wr=pb['hand_'+s_].head;P_=lambda n:Vector(pb[n+'_'+s_].head)
        pl=(P_('index_01')-P_('pinky_01')).normalized()            # knuckle line
        pn=pl.cross((P_('middle_01')-wr).normalized())*(-x)          # towards the palm, checked below
        if pn.dot(Vector((-x,0,0)))<0:pn=-pn
        want=Vector((-x,.25,0));tw=0
        for fg,c,sp in(('index',.30,.05),('middle',.38,0),('ring',.44,-.04),('pinky',.48,-.09)):
            d0=(P_('middle_01')-wr).normalized();ac=c*.75
            for jn in('01','02','03'):
                aim(f'{fg}_{jn}_{s_}',d0*np.cos(ac)+pn*np.sin(ac)+pl*sp);ac+=c
        d0=(P_('middle_01')-wr).normalized()
        aim('thumb_01_'+s_,d0*.8+pl*.45+pn*.35);aim('thumb_02_'+s_,d0*.93+pl*.2+pn*.3);aim('thumb_03_'+s_,d0*.95+pl*.02+pn*.35)
    up();dz=pb['ball_l'].bone.head_local.z-pb['ball_l'].head.z;m=pb['pelvis'].matrix.copy();m.translation.z+=dz;pb['pelvis'].matrix=m;up()
    for b in pb:
        b.keyframe_insert('rotation_quaternion',frame=fr);
        if b.name=='pelvis':b.keyframe_insert('location',frame=fr)
sc.frame_start=0;sc.frame_end=n;sc.frame_set(0)
for o in bpy.data.objects:
    if o.type=='MESH': o.data.validate()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'out/{LOD}.glb'),export_format='GLB',export_image_format='WEBP',export_image_quality=88,export_animations=True,export_yup=True,export_tangents=False)
print(os.path.getsize(f'out/{LOD}.glb')/1e6,'MB')
