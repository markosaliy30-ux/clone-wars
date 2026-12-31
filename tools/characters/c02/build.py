import bpy,json,sys,os,numpy as np
from mathutils import Matrix,Vector,Quaternion
from scipy.spatial import cKDTree
LOD=sys.argv[1]
CF={'ultra':dict(head=.9,cloth=1.,cards=5200,cap=1,tex=2048,ct=1024,wr=1),
    'high':dict(head=.42,cloth=.7,cards=3000,cap=0,tex=2048,ct=1024,wr=1),
    'medium':dict(head=.2,cloth=.215,cards=1100,cap=0,tex=1024,ct=512,wr=0),
    'low':dict(head=.075,cloth=.13,cards=260,cap=0,tex=512,ct=256,wr=0)}[LOD]
from cfg import *
PL=(dict(ultra=2,high=2,medium=1,low=1) if PANTS=='cargo' else dict(ultra=1,high=1,medium=0,low=0))[LOD]
rng=np.random.RandomState(7)
from cfg import *
import hairgen as HG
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
for n_,w_ in BODY:targ(n_,w_)
G=np.array(G);bodyv=np.unique(np.concatenate([F[i] for i in np.where(G=='body')[0]]))
V[:,1]-=V[bodyv,1].min()-SOLE*10;k=.1;V*=k;print('height',V[bodyv,1].max())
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
    s=np.array([sc.get(0,.1),sc.get(1,.1),sc.get(2,.1)]);v=[];w=[]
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
if TOP=='hoodie':v,f,uv,w=cloth(P+'shirts02/clothes/elvs_hooded_sweat_jacket1','ladieshoodiedown1.obj','elvs_hooded_sweat_jacket1.mhclo')
else:v,f,uv,w=cloth(P+'shirts01/clothes/toigo_fisherman_sweater','sweater_fisherman.obj','toigo_fisherman_sweater.mhclo')

if TOP=='hoodie':   # drop the thin draw cords and zip pull: they crumple once the cloth is smoothed
    O_=np.array([[float(x) for x in l.split()[1:4]] for l in open(P+'shirts02/clothes/elvs_hooded_sweat_jacket1/ladieshoodiedown1.obj') if l[:2]=='v '])
    import cords;cd=cords.cords(O_,f)
    k_=[i for i,q in enumerate(f) if not cd[q].any()];ku=np.unique(np.concatenate([f[i] for i in k_]));rm=-np.ones(len(v),int);rm[ku]=np.arange(len(ku));print('cord verts',cd.sum(),'faces cut',len(f)-len(k_))
    rg_=np.unique([x for q in f if cd[q].any() for x in q if not cd[x]]).astype(int)
    f=[[int(rm[x]) for x in f[i]] for i in k_];uv=[uv[i] for i in k_];v=v[ku];w=w[ku]
    for sd_ in(-1,1):      # close the eyelets
        r_=np.array([x for x in rg_ if np.sign(O_[x,0]+.025)==sd_ and O_[x,1]>4.3 and rm[x]>=0],int);print('eyelet',len(r_))
        if 2<len(r_)<20:
            c_=O_[r_]-O_[r_].mean(0);_,_,Vt_=np.linalg.svd(c_);n_=np.cross(Vt_[0],Vt_[1]);o_=np.argsort(np.arctan2(c_@Vt_[1],c_@Vt_[0]));o_=o_ if n_[2]>0 else o_[::-1]
            f.append([int(rm[x]) for x in r_[o_]]);uv.append(np.tile(uv[0][:1],(len(r_),1)))
nj=joint['joint-neck'];adj=[set() for _ in v]
for q in f:
    for a in range(len(q)):adj[q[a]].add(q[a-1]);adj[q[a-1]].add(q[a])
adj=[np.array(list(x)) for x in adj]
SS=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
aw=w[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand','clav'))]].sum(1)
yy=v[:,1]/nj[1];k_=(1-SS(.86,.93,yy))*(1-SS(.1,.5,aw))+.35*SS(.5,.9,aw)
for _ in range(26):v=v+(k_*.6)[:,None]*(np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)])-v)
lo=(1-SS(.70,.86,yy))*(1-SS(.1,.5,aw));cz=np.array([0,0,.02]);v=v+(v-cz)*np.array([.05,0,.10])*lo[:,None]
if TOP=='hoodie':t_=SS(nj[1]-.035,nj[1]+.055,v[:,1])*(1-SS(.4,.8,aw));v[:,0]*=1-.24*t_;v[:,1]+=.028*t_;bk=v[:,2]<nj[2];v[:,2]+=np.where(bk,.02,0)*t_


# loose straight drape: the garment hangs from the chest like a box
def drape(v,aw,top,gain,n=72):
    from scipy.ndimage import gaussian_filter1d as gf
    c=np.array([0,0,.01]);tor=aw<.45;q=v-c;th=np.arctan2(q[:,0],q[:,2]);rr=np.hypot(q[:,0],q[:,2]);bi_=((th+np.pi)/(2*np.pi)*n).astype(int)%n
    band=tor&(v[:,1]>top-.13)&(v[:,1]<top-.02)&(np.abs(v[:,0])<.19);env=np.zeros(n)
    np.maximum.at(env,bi_[band],rr[band]);k=np.where(env>0)[0];env=np.interp(np.arange(n),k,env[k],period=n)
    env=gf(env,4,mode='wrap')*gain
    u=(th+np.pi)/(2*np.pi)*n-.5;tgt=np.interp(u,np.arange(-n,2*n),np.tile(env,3))
    w_=(1-SS(.25,.5,aw))*(1-SS(top-.07,top+.03,v[:,1]));f_=1+(np.maximum(tgt/np.maximum(rr,1e-6),1)-1)*w_
    # flatten the front of the chest to the same smooth curve
    ch=(1-SS(.2,.45,aw))*SS(top-.24,top-.14,v[:,1])*(1-SS(top-.02,top+.05,v[:,1]));f_=np.where(rr>tgt,1+(tgt/np.maximum(rr,1e-6)-1)*ch,f_)
    v=v.copy();v[:,0]=q[:,0]*f_+c[0];v[:,2]=q[:,2]*f_+c[2];return v
v=drape(v,aw,nj[1]-.10,1.03)
from scipy.ndimage import minimum_filter1d as mf
ta=((np.arctan2(v[:,0],v[:,2]-.01)+np.pi)/(2*np.pi)*48).astype(int)%48;hm_=np.full(48,9.);tz=aw<.2;np.minimum.at(hm_,ta[tz],v[tz,1]);hm_=mf(hm_,3,mode='wrap')[ta]
goal=joint['joint-pelvis'][1]-.055;v[:,1]+=(goal-hm_)*(1-SS(.2,.45,aw))*(1-SS(0,.25,v[:,1]-hm_))
for _ in range(6):v=v+(k_*.5)[:,None]*(np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)])-v)
if TOP=='hoodie':   # stitched tab over the foot of the neck opening
    ko=O_[ku];ti_=np.where((ko[:,2]>.8)&(np.abs(ko[:,0]+.03)<.10)&(ko[:,1]>3.75)&(ko[:,1]<4.05))[0];TABP=v[ti_];print('tab',len(ti_),TABP.min(0),TABP.max(0))
BC=v+nm(v,f)*.01;BCn=nm(v,f)
add('hoodie',v,f,[u*(16 if TOP=='hoodie' else 9) for u in uv],w,'knit',grow=.010,wr=1)
if TOP=='hoodie':
    gn_=nm(v,f);gp_=v+gn_*.010;tk_=cKDTree(gp_[:,:2][gp_[:,2]>0]);gi_=np.where(gp_[:,2]>0)[0];c0_=np.array([TABP[:,0].mean(),TABP[:,1].max()+.017]);nx_,ny_=(9,7) if PL else (5,4);TV_=[];TW_=[]
    for j in range(ny_):
        for i in range(nx_):
            a_,b_=2*i/(nx_-1)-1,2*j/(ny_-1)-1;x_=c0_+[a_*.0125*(1-.10*b_**4),b_*.021*(1-.10*a_**4)];dd_,jj=tk_.query(x_,k=6);z_=gp_[gi_[jj],2].max();TV_.append([x_[0],x_[1],z_]);TW_.append(w[gi_[jj[0]]])
    TV_=np.array(TV_);z_=TV_[:,2].reshape(ny_,nx_)
    for _ in range(4):
        zp=np.pad(z_,1,mode='edge');z_=np.maximum(z_,0)*.4+.15*(zp[2:,1:-1]+zp[:-2,1:-1]+zp[1:-1,2:]+zp[1:-1,:-2])
    ed_=np.zeros((ny_,nx_));ed_[[0,-1]]=1;ed_[:,[0,-1]]=1;TV_[:,2]=(z_+.0075-.010*ed_).ravel()
    add('tab',TV_,[[j*nx_+i,j*nx_+i+1,(j+1)*nx_+i+1,(j+1)*nx_+i] for j in range(ny_-1) for i in range(nx_-1)],[np.array([[i,j],[i+1,j],[i+1,j+1],[i,j+1]])*.12 for j in range(ny_-1) for i in range(nx_-1)],np.array(TW_),'knit',nodec=1)
if PANTS=='cargo':v,f,uv,w=cloth(P+'pants01/clothes/cortu_cargo_pants','cargo_pants.obj','cortu_cargo_pants.mhclo')
else:v,f,uv,w=cloth(P+'pants02/clothes/elvs_jeans_bootcut','mens_elv_jeans1f.obj','elvs_jeans_bootcut.mhclo')
print('pants',len(v),v.min(0),v.max(0));add('pants',v,f,uv,w,'pants',grow=.004)
v,f,uv,w=cloth(P+'shoes02/clothes/culturalibre_sneakers','sneakers.obj','culturalibre_sneakers.mhclo');print('shoes',len(v),v.min(0));add('shoes',v,f,uv,w,'shoe')
shoe_min=v[:,1].min()
W_ok=WM[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand'))]].sum(1)<.3
tf=[i for i in np.where(G=='body')[0] if all(abs(V[j,0])<.19 and nj[1]-.24<V[j,1]<nj[1]+.09 and W_ok[j] for j in F[i])]
ids=np.unique(np.concatenate([F[i] for i in tf]));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids));bn=nm(V,[F[i] for i in np.where(G=='body')[0]])
if TOP=='hoodie':add('tee',V[ids]+bn[ids]*.011,[list(re[F[i]]) for i in tf],[Tt[FT[i]]*20 for i in tf],WM[ids],'knit')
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
for n_,x_ in(('eyeBlink_L',.12),('eyeBlink_R',.12)):Vs=Vs+x_*D['E'][En.index(n_)]
eL,eR=joint['joint-l-eye'],joint['joint-r-eye'];ey=(Vs[21451:22221].mean(0)+Vs[23021:23791].mean(0))/2
s=.01*1.04;print('eye dist MH',eL[0]-eR[0]);off=(eL+eR)/2-ey*s;off[0]=0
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
# hair
hF11=[q for q in hF if max(q)<11248];hN=nm(Vs[:11248],hF11);h=HG.scalp_mask(v0[:11248])
ear=(np.arange(11248)>=6706)&(np.arange(11248)<=7440);ear=ear|ear[Q['m'][:11248].clip(0,11247)];h[ear]=0
tr=np.array([[q[0],q[a],q[a+1]] for q in hF11 if np.mean(h[q])>.5 for a in range(1,len(q)-1)])
cq=[q for q in hF11 if min(h[q])>.6];ids=np.unique(np.concatenate(cq));re=-np.ones(11248,int);re[ids]=np.arange(len(ids))
# scalp layer: dark, hugging the skull, so no skin shows between cards
edge=ss(.6,1,h[ids]);cv=Vs[ids]+hN[ids]*(.05+.45*edge)[:,None]
def suv(q):
    p=Vs[q]-[0,4,0];x=np.c_[np.arctan2(p[:,0],p[:,2])*3,p[:,1]*.32];x[:,0]-=np.round((x[:,0]-x[0,0])/(6*np.pi))*6*np.pi;return x
add('cap',H(cv),[list(re[q]) for q in cq],[suv(q) for q in cq],np.tile(hd,(len(ids),1)),'cap')
HL=dict(ultra=(1.,16,1.,110),high=(.62,12,1.2,80),medium=(.27,9,1.75,44),low=(.115,6,2.6,20))[LOD]
HL=dict(ultra=(.42,10,1.,0),high=(.36,8,1.2,0),medium=(.18,6,1.6,0),low=(.10,5,2.3,0))[LOD]
RL=dict(ultra=(215,6,1.,28500),high=(120,6,1.12,11500),medium=(60,5,1.35,4200),low=(26,4,1.7,1000))[LOD]
toI=lambda p:(p-off)/s
hr=np.random.RandomState(11);nh=int(STYLE['n']*HL[0])
C_,lay,_=HG.grow(dict(STYLE,laym=.6,tip=(-16,2.5),bt=8),v0,Vs[:11248],hN,tr,h,toI(BC),BCn,nh,HL[1],hr,HL[2])
if LOD=='low':lay=lay*.8
M_=[HG.mesh(*HG.cards(STYLE,C_,lay,hr,HL[1],HL[2],Vs,hN,tiles=(np.where(hr.rand(nh)<.6,0,1) if LOD=='low' else None)))]
import ring
rr_=np.random.RandomState(5);Cr,_,_=HG.grow(dict(STYLE,lay0=.55,strat=1,tip=(-22,7.5)),v0,Vs[:11248],hN,tr,h,toI(BC),BCn,RL[0],0,rr_,1);M_.append(ring.ringlets(Cr,rr_,RL[1],RL[2],budget=RL[3]))
# parting: a thin line of scalp
zz=np.linspace(-1,1,14);tp_=np.where(np.abs(Vs[:11248,0])<1.2)[0];tp_=tp_[Vs[tp_,1]>9];pk_=cKDTree(Vs[tp_][:,1:]);cc_=[]
for a_ in np.linspace(np.radians(43),np.radians(100),14):
    d_=np.array([0,np.sin(a_),np.cos(a_)]);k_=np.argmax((Vs[tp_]-[0,4,0])@d_-3*np.abs((Vs[tp_]-[0,4,0])@np.array([0,np.cos(a_),-np.sin(a_)])));cc_.append(Vs[tp_][k_]*[0,1,1]+d_*.56)
cc_=np.array(cc_);
for _ in range(2):cc_[1:-1]=.5*cc_[1:-1]+.25*(cc_[2:]+cc_[:-2])
hw_p=.13*np.clip(np.linspace(1.6,.3,14),0,1)[:,None]*[1,0,0];pv_=np.stack([cc_-hw_p,cc_+hw_p],1).reshape(-1,3)
add('part',H(pv_),[[2*j,2*j+1,2*j+3,2*j+2] for j in range(13)],[np.full((4,2),.5)]*13,np.tile(hd,(28,1)),'part',nodec=1)
# looser, see-through locks over the ringlets for fluff
nf=dict(ultra=150,high=110,medium=90,low=100)[LOD];Cf_,lf_,_=HG.grow(dict(STYLE,lay0=.8 if PL else .5,laym=1.05,strat=1),v0,Vs[:11248],hN,tr,h,toI(BC),BCn,nf,0,rr_,1)
M_.append(HG.mesh(*HG.cards(STYLE,Cf_,lf_,rr_,dict(ultra=12,high=10,medium=8,low=7)[LOD],dict(ultra=1.,high=1.1,medium=1.25,low=1.6)[LOD],Vs,hN,tiles=np.where(rr_.rand(nf)<(.35 if LOD in('ultra','high') else .7),1,3))))
if STYLE['fringe']:
    Cf=HG.fringe(Vs[:11248],hN,hr,HL[3],LOD);M_.append(HG.mesh(*HG.cards(dict(STYLE,taper=.35,wave=(.12,5)),Cf,np.ones(len(Cf)),hr,max(4,HL[1]//2),1,Vs,hN,tiles=hr.choice([1,2,2,3],len(Cf)),width=1.5*HL[2]**.7,roll=.2)))
for mi_,(hv_,hn_,hf_,hu_) in enumerate(M_):
    hv_,hn_,hf_,hu_=HG.face_out(hv_,hn_,hf_,hu_)
    y=hv_[:,1];hw2=np.zeros((len(hv_),len(BN)));a_=HG.ss(-13,-5,y);b_=HG.ss(-19,-12,y);hw2[:,bi['head']]=a_;hw2[:,bi['neck_01']]=(1-a_)*b_;hw2[:,bi['spine_03']]=(1-a_)*(1-b_)
    add('hair',H(hv_),hf_,hu_,hw2,'hair',cn=hn_,nodec=1)
# lashes
if LOD!='low':
    lf=[(q,t) for q,t in zip(Fq[mat==11],Tq[mat==11])];st_=2 if LOD=='medium' else 1
    eyc=(Vs[21451:22221,1].mean()+Vs[23021:23791,1].mean())/2;lf=[x for x in lf if Vs[x[0][x[0]>=0],1].mean()>eyc-.1]
    lF=[[a for a in q if a>=0] for q,_ in lf];lT=[D['vt'][[a for a in t if a>=0]]-[6,0] for _,t in lf];ids=np.unique(np.concatenate(lF));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids))
    add('lash',H(Vs[ids]),[list(re[q]) for q in lF],lT,np.tile(hd,(len(ids),1)),'lash',nodec=LOD!='medium')
# hoops hanging from the lobes
def tube(P_,r,k,closed=True):
    P_=np.asarray(P_);n=len(P_);v=[];tg=np.roll(P_,-1,0)-np.roll(P_,1,0) if closed else np.gradient(P_,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    c=P_.mean(0);u=np.cross(tg,[1,0,0] if abs(tg[:,0]).max()<.8 else [0,1,0]);u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9;w=np.cross(tg,u)
    for i in range(n):
        for j in range(k):t=2*np.pi*j/k;v.append(P_[i]+r*(u[i]*np.cos(t)+w[i]*np.sin(t)))
    f=[[i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j] for i in range(n if closed else n-1) for j in range(k)]
    return np.array(v),f
hn_=dict(ultra=36,high=26,medium=18,low=10)[LOD]
for l in (6720,int(Q['m'][6720])):
    sg=np.sign(Vs[l,0]);t=np.linspace(0,2*np.pi,hn_,endpoint=False);R_=1.25;c=Vs[l]+[sg*.12,.35-R_,-.05]
    pt=c+R_*np.c_[np.sin(t)*.45*sg,np.cos(t),np.sin(t)*.89];o,fs=tube(pt,.075,6 if LOD!='low' else 4)
    add('stud',H(o),fs,[np.zeros((4,2)) for q in fs],np.tile(hd,(len(o),1)),'stud',nodec=1)
if GLASSES:
    import glasses as GL
    g_=GL.build(np.array(TRACE)*.75,np.load('p.npy'),Vs,Vs[6766],n={'ultra':40,'high':28,'medium':22,'low':15}[LOD])
    for nme,(gv,gf) in((k_,g_[k_]) for k_ in('frame','lens')):add(nme,H(gv),gf,[np.zeros((len(q),2)) for q in gf],np.tile(hd,(len(gv),1)),'lens' if nme=='lens' else 'frame',nodec=1)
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
ct=CF['ct'];M=dict(face=mk('face','face','face_n',.52,sz=CF['tex'],ns=.8),back=mk('back','back',None,.6,sz=256),eye=mk('eye','eye',None,.08,sz=512),hair=mk('hair','hair',None,.92,alpha=True,sz=max(ct,512)),cap=mk('cap','cap','cap_n',.98,sz=512,ns=.8),
 knit=mk('hoodie','knit','knit_n' if TOP=='hoodie' else 'rib_n',.96,sz=512,ns=.35 if TOP=='hoodie' else .8),pants=mk('pants','pants','pants_n',.88,sz=ct),shoe=mk('shoes','shoe',None,.6,sz=ct),hand=mk('hands',f'hand_{LOD}',None,.55,sz=ct),stud=mk('stud',None,None,.2,1.,(.80,.78,.76)),lash=mk('lash','lash',None,.9,alpha=True,sz=1024 if LOD in('ultra','high') else 512),frame=mk('frame',None,None,.22,0,(.006,.006,.007)),part=mk('parting',None,None,.7,0,tuple((np.load('tone.npy')[::-1]*.72/255)**2.2)),lens=mk('lens',None,None,.03,0,(1,1,1)))
M['hair'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12;M['cap'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12
M['lens'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.05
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
    if 'cn' in q:me.normals_split_custom_set_from_vertices(C(np.asarray(q['cn'])).tolist())
    bpy.context.view_layer.objects.active=ob
    def ap(t,**k):
        x=ob.modifiers.new('m',t)
        for a,c in k.items():setattr(x,a,c)
        bpy.ops.object.modifier_apply(modifier=x.name)
    if q['n']=='tee' and TOP!='hoodie':me.clear_geometry() if 0 else None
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
        if q['n']=='pants' and PL:ap('SUBSURF',levels=PL,render_levels=PL)
        co=np.array([x.co for x in ob.data.vertices]);nn=np.array([x.normal for x in ob.data.vertices]);dd=np.full(len(co),q['grow'])
        if q.get('wr') and CF['wr']:
            sq=co*[.8,.7,1.4];nz=noise3(sq,9.,5.,2);rd=1-np.abs(nz)*2.2;dd=dd+.0045*rd-.001
        co+=nn*dd[:,None];ob.data.vertices.foreach_set('co',co.astype('f4').ravel());ob.data.update()
    r=1 if q.get('nodec') or q['n']=='eye' else CF['head' if q['n'] in('head','cap','lash') else 'cloth']
    if q['n']=='hoodie' and CF['wr']:r=min(1,(17000 if LOD=='ultra' else 8600)/sum(len(x.vertices)-2 for x in ob.data.polygons))
    if q['n']=='shoes' and LOD=='high':r=.6
    if q['n']=='pants':r=min(1,dict(ultra=7000,high=4300,medium=2500,low=900)[LOD]/sum(len(x.vertices)-2 for x in ob.data.polygons))
    if q['n']=='shoes' and LOD=='ultra':r=.7
    if r<1:ap('DECIMATE',ratio=max(r,.24 if (q['n']=='hands' and LOD=='low') else r))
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
for o in bpy.data.objects:
    if o.type=='MESH': o.data.validate()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'out/{LOD}.glb'),export_format='GLB',export_image_format='WEBP',export_image_quality=78,export_animations=True,export_yup=True,export_tangents=False)
print(os.path.getsize(f'out/{LOD}.glb')/1e6,'MB')
