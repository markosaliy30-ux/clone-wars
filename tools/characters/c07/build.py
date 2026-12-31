import bpy,json,sys,os,numpy as np
from mathutils import Matrix,Vector,Quaternion
from scipy.spatial import cKDTree
from cfg import C as CC
LOD=sys.argv[1]
CF={'ultra':dict(head=1.,cloth=1.,cards=5200,cap=1,tex=2048,ct=1024,wr=1),
    'high':dict(head=.45,cloth=.55,cards=3000,cap=0,tex=2048,ct=1024,wr=1),
    'medium':dict(head=.2,cloth=.32,cards=1100,cap=0,tex=1024,ct=512,wr=0),
    'low':dict(head=.075,cloth=.13,cards=260,cap=0,tex=512,ct=256,wr=0)}[LOD]
PL=dict(ultra=2,high=2,medium=1,low=1)[LOD]
RL=dict(ultra=(1300,13,1.),high=(670,11,1.35),medium=(300,8,2.3),low=(265,5,3.))[LOD]
rng=np.random.RandomState(CC['seed'])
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
targ('african',.4);targ('caucasian',.6);targ('avg',.8);targ('muscle',.2);targ('tall',.0 if CC['seed']==11 else .06)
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
yy=v[:,1]/nj[1];k_=(1-SS(.80,.88,yy))*(1-SS(.1,.5,aw))+.35*SS(.5,.9,aw)
for _ in range(26):v=v+(k_*.6)[:,None]*(np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)])-v)
lo=(1-SS(.70,.86,yy))*(1-SS(.1,.5,aw));cz=np.array([0,0,.02]);v=v+(v-cz)*np.array([.05,0,.10])*lo[:,None]
t_=SS(nj[1]-.035,nj[1]+.055,v[:,1])*(1-SS(.4,.8,aw));v[:,0]*=1-.24*t_;v[:,1]+=.028*t_;bk=v[:,2]<nj[2];v[:,2]+=np.where(bk,.02,0)*t_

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
for n_,x_ in(('eyeBlink_L',CC['blink']),('eyeBlink_R',CC['blink'])):Vs=Vs+x_*D['E'][En.index(n_)]
eL,eR=joint['joint-l-eye'],joint['joint-r-eye'];ey=(Vs[21451:22221].mean(0)+Vs[23021:23791].mean(0))/2
s=.01*1.105;print('eye dist MH',eL[0]-eR[0]);off=(eL+eR)/2-ey*s;off[0]=0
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
add('head',H(Vs[ids]),[list(re[hF[i]]) for i in fa],[D['vt'][hT[i]]-[hM[i],0] for i in fa],hw_[ids],['face','back'],mi=[int(hM[i]) for i in fa])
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
h=hv.copy();ear=(np.arange(len(v0))>=6706)&(np.arange(len(v0))<=7440);ear=ear|ear[Q['m']]
nape=-4.2
back=isb&(yv>nape)&~((v0[:,2]>-1.)&(yv<4));h=np.maximum(h,back)
h=np.where((yv>10.8),1,h);h[ear]=0;h[yv<nape-1]=0
h=h[:11248]
for _ in range(5):h=np.array([.4*h[i]+.6*np.mean([h[j] for j in nb[i]]) if nb[i] else h[i] for i in range(11248)])
h[ear[:11248]]=0
hN=nm(Vs[:11248],[q for q in hF if max(q)<11248])
top=ss(1,11,Vs[:11248,1]);ln=(1.4+CC['hairtop']*top)*ss(.25,.9,h)
np.save('h.npy',h)
tr=[]
for q in hF:
    if max(q)<11248 and np.mean(h[q])>.4:
        for a in range(1,len(q)-1):tr.append([q[0],q[a],q[a+1]])
tr=np.array(tr)
# cap
cq=[q for q in hF if max(q)<11248 and np.mean(h[q])>.6];ids=np.unique(np.concatenate(cq));re=-np.ones(11248,int);re[ids]=np.arange(len(ids))
no=noise3(Vs[ids],1.1,3,2);cv=Vs[ids]+hN[ids]*(ln[ids]*ss(.62,1,h[ids])*(.30+.12*no)*dict(medium=.6,low=.45).get(LOD,1)+.03)[:,None]-hN[ids]*.05*(ln[ids]<.05)[:,None]
def suv(q):
    # azimuthal map from the crown, 4.5 cm per tile, no pole pinch
    p=Vs[q]-[0,4,-1];th=np.arccos(np.clip(p[:,1]/np.linalg.norm(p,axis=1),-1,1));ph=np.arctan2(p[:,0],p[:,2]);return np.c_[np.sin(ph)*th,np.cos(ph)*th]*2.
add('cap',H(cv),[list(re[q]) for q in cq],[suv(q) for q in cq],np.tile(hd,(len(ids),1)),'cap',sub=0)
# ringlets: helical ribbons round a drooping centre line
VH=Vs[:11248];KT=cKDTree(VH)
def push(c,m):
    d,i=KT.query(c);o=((c-VH[i])*hN[i]).sum(1);return c+hN[i]*(np.clip(o,m,m+.3)-o)[:,None]
ns=RL[1]
def ringlets(p,N,d,L,rad,turn,width,droop,layer):
    n=len(p);t=np.linspace(0,1,ns+1);cen=np.zeros((n,ns+1,3));cen[:,0]=p+N*layer[:,None]*.6;Nc=np.zeros_like(cen);Nc[:,0]=N
    q=cen[:,0].copy();step=(L/ns)[:,None];dd=d.copy()
    for j in range(1,ns+1):
        dd=dd+np.array([0,-1,0])*(droop/ns)[:,None];dd/=np.linalg.norm(dd,axis=1,keepdims=True);q=push(q+dd*step,rad*.45+layer*min(1,.6+j/5)+.06);cen[:,j]=q;Nc[:,j]=hN[KT.query(q)[1]]*.7+Nc[:,j-1]*.3
    ax=np.gradient(cen,axis=1);ax/=np.linalg.norm(ax,axis=2,keepdims=True)+1e-9
    Nc/=np.linalg.norm(Nc,axis=2,keepdims=True);e1=np.cross(ax,Nc);e1/=np.linalg.norm(e1,axis=2,keepdims=True)+1e-9;e2=np.cross(ax,e1)
    ph=rng.rand(n)*6.283;sg=rng.choice([-1,1],n)
    a=ph[:,None]+sg[:,None]*turn[:,None]*6.283*t[None];R_=(rad[:,None]*((.35+.65*np.minimum(1,t*2.5))*(1-.5*t**3))[None])[...,None]
    o=e1*np.cos(a)[...,None]+(e2*.35+ax*.75)*np.sin(a)[...,None];c=cen+o*R_
    tg=np.gradient(c,axis=1);tg/=np.linalg.norm(tg,axis=2,keepdims=True)+1e-9;wd=np.cross(tg,Nc+o*.25+rng.randn(n,1,3)*.12);wd/=np.linalg.norm(wd,axis=2,keepdims=True)+1e-9
    w=(width[:,None]*(.75+.25*np.sin(np.pi*np.minimum(1,t*1.2)))*(1-.2*t**4))[...,None]*.5
    v=np.stack([c-wd*w,c+wd*w],2).reshape(-1,3);nn=(o*.55+Nc*.8);nn/=np.linalg.norm(nn,axis=2,keepdims=True);nn=np.repeat(nn,2,1).reshape(n,-1,3) if 0 else np.stack([nn,nn],2).reshape(-1,3)
    ti=rng.randint(0,4,n);f=[];uv=[];m=2*(ns+1)
    for i in range(n):
        for j in range(ns):
            b0=i*m+2*j;f.append([b0,b0+1,b0+3,b0+2]);u0,u1=t[j]*.98+.01,t[j+1]*.98+.01;y0,y1=ti[i]*.25+.008,ti[i]*.25+.242;uv.append(np.array([[u0,y0],[u0,y1],[u1,y1],[u1,y0]]))
    add('hair',H(v),f,uv,np.tile(hd,(len(v),1)),'hair',cn=nn,nodec=1)
A=np.linalg.norm(np.cross(Vs[tr[:,1]]-Vs[tr[:,0]],Vs[tr[:,2]]-Vs[tr[:,0]]),axis=1)*(.6+.7*h[tr].mean(1))
n=RL[0];k_=RL[2];m0=n*9;pk=rng.choice(len(tr),m0,p=A/A.sum());b=rng.dirichlet([1,1,1],m0)
# farthest-point pick: even cover over crown, front and sides
pc=(VH[tr[pk]]*b[...,None]).sum(1);wf=.8+.4*np.clip((pc[:,1]-4)/7,0,1);sel=[0];dm=np.linalg.norm(pc-pc[0],axis=1)
for _ in range(n-1):j=int(np.argmax(dm*wf));sel.append(j);dm=np.minimum(dm,np.linalg.norm(pc-pc[j],axis=1))
pk=pk[sel];b=b[sel]
B=lambda a:(a[tr[pk]]*b.reshape(n,3,*([1]*(a.ndim-1)))).sum(1)
p=B(VH);N=B(hN);N/=np.linalg.norm(N,axis=1,keepdims=True);L0=np.maximum(B(ln),.8)
tp=np.clip((p[:,1]-3)/8,0,1);swirl=np.cross(N,[0,1,0]);cr=np.array([0,14.,-2.5]);fl=p-cr;fl-=N*(fl*N).sum(1)[:,None];fl/=np.linalg.norm(fl,axis=1,keepdims=True)+1e-9
d=fl*.75+N*.10+rng.randn(n,3)*.3
eV=VH[ear[:11248]];de=cKDTree(eV).query(p)[0];L0=L0*(.38+.62*ss(.4,3.,de));kp=de>.55
d/=np.linalg.norm(d,axis=1,keepdims=True)
side=np.clip((L0-1.2)/2.5,0,1)
p,N,d,L0,side=[x[kp] for x in(p,N,d,L0,side)];n=len(p)
ringlets(p,N,d,L0*rng.uniform(.4,.72,n),(.26+.36*side)*rng.uniform(.7,1.35,n),(1.15+.6*side)*rng.uniform(.8,1.25,n),(.30+.14*side)*k_*rng.uniform(.75,1.3,n),rng.uniform(.1,.6,n),L0*rng.uniform(*dict(medium=(.24,.52),low=(.3,.5)).get(LOD,(.14,.52)),n))
# fringe: curls that fall over the forehead
fr=[t_ for t_ in tr if VH[t_,2].mean()>5.2 and .42<h[t_].mean()<.985 and abs(VH[t_,0]).max()<6.8]
nf=int(dict(ultra=105,high=80,medium=46,low=26)[LOD]*CC['fringe']);fr=np.array(fr);pk=rng.choice(len(fr),nf);b=rng.dirichlet([1,1,1],nf)
B2=lambda a:(a[fr[pk]]*b.reshape(nf,3,1)).sum(1);p=B2(VH);N=B2(hN);N/=np.linalg.norm(N,axis=1,keepdims=True)
d=N*.3+np.array([0,-.8,.3])+rng.randn(nf,3)*.3;d/=np.linalg.norm(d,axis=1,keepdims=True)
ringlets(p,N,d,CC['flen']*rng.uniform(.45,.95,nf),rng.uniform(.42,.82,nf),rng.uniform(1.1,1.7,nf),.27*min(k_,1.5)*rng.uniform(.7,1.2,nf),rng.uniform(.6,1.6,nf),rng.uniform(.05,.5,nf))
# studs
S=Q['Sr'];er=np.where(ear&(Vs[:,0]>0)&(Q['vis']>.3))[0];j=er[np.argmin(np.hypot(S[er,0]-CC['stud'][0],S[er,1]-CC['stud'][1]))]
for mm in(j,Q['m'][j]):
    nn=np.array([np.sign(Vs[mm,0])*.85,-.05,.45]);nn/=np.linalg.norm(nn);a=np.cross(nn,[0,1,0]);a/=np.linalg.norm(a);c=np.cross(nn,a);o=[];r=CC['studr']
    for rr,z in((r,.02),(r,.12),(r*.6,.2)):
        for i in range(8):t=i*np.pi/4;o.append(Vs[mm]+nn*(z+.03)+rr*(a*np.cos(t)+c*np.sin(t)))
    fs=[[x*8+i,x*8+(i+1)%8,(x+1)*8+(i+1)%8,(x+1)*8+i] for x in(0,1) for i in range(8)]+[[16+i for i in range(8)]]
    if (np.cross(np.array(o[1])-o[0],np.array(o[8])-o[0])@(np.array(o[0])-Vs[mm]))<0:fs=[q[::-1] for q in fs]
    add('stud',H(np.array(o)),fs,[np.zeros((len(q),2)) for q in fs],np.tile(hd,(24,1)),'stud',nodec=1,flat=1)
# ================= blender
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
C=lambda p:np.c_[p[:,0],-p[:,2],p[:,1]]
import cv2
os.makedirs(f'tx_{LOD}',exist_ok=True)
def img(n,sz,nc=False):
    a=cv2.imread(f'tex/{n}.png',-1)
    if n=='face' and LOD in('medium','low'):
        yy=np.arange(2048)[:,None,None];w=np.clip((yy-1440)/170,0,1);w=w*w*(3-2*w);a=(a*(1-w)+cv2.imread('tex/back.png').reshape(-1,3).mean(0)*w).astype('u1')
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
    b.inputs['Specular IOR Level'].default_value=.22 if n in('hair','cap') else .5;m.use_backface_culling=n in('face','back','hand','eye','cap');return m
ct=CF['ct'];M=dict(face=mk('face','face','face_n',.52,sz=CF['tex'],ns=.8),back=mk('back','back',None,.6,sz=256),eye=mk('eye','eye',None,.08,sz=512),hair=mk('hair','hair',None,.58,alpha=True,sz=ct),cap=mk('cap','cap','cap_n',.75,sz=512,ns=.8),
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
    if q['n']=='hoodie' and CF['wr']:r=.23 if LOD=='ultra' else .13
    if q['n']=='pants':r=1 if LOD!='low' else .6
    if q['n']=='shoes' and LOD=='ultra':r=.55
    if r<1:ap('DECIMATE',ratio=max(r,.35 if (q['n']=='hands' and LOD=='low') else r))
    tr_=sum(len(x.vertices)-2 for x in ob.data.polygons);tot+=tr_;print('  ',q['n'],tr_)
    ob.parent=ao;x=ob.modifiers.new('arm','ARMATURE');x.object=ao;obs.append(ob)
# merge duplicates (eyes, studs)
for n in('eye','stud','hair'):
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
# feet on the ground: lift the finished model (not the Root bone) by the depth of the soles
_up=-float(shoe_min)
for o in bpy.data.objects:
    if o.type=='MESH':o.data.transform(Matrix.Translation((0,0,_up)))
bpy.ops.object.select_all(action='DESELECT');ao.select_set(True);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
_ht={b.name:(b.head.copy(),b.tail.copy()) for b in ad.edit_bones if b.name!='Root'}
for _b,(_h0,_t0) in _ht.items():ad.edit_bones[_b].head=_h0+Vector((0,0,_up));ad.edit_bones[_b].tail=_t0+Vector((0,0,_up))
bpy.ops.object.mode_set(mode='OBJECT');sc.frame_set(0)
for o in bpy.data.objects:
    if o.type=='MESH': o.data.validate()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'out/{LOD}.glb'),export_format='GLB',export_image_format='WEBP',export_image_quality=85,export_animations=True,export_yup=True,export_tangents=False)
print(os.path.getsize(f'out/{LOD}.glb')/1e6,'MB')
