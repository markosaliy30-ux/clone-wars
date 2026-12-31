import bpy,json,sys,os,numpy as np
from mathutils import Matrix,Vector,Quaternion
from scipy.spatial import cKDTree
LOD=sys.argv[1]
CF={'ultra':dict(head=1.,cloth=1.,ns=(1,430,620,15),tex=2048,ct=1024,wr=1,hr=1024,teeth=.45,sw=.42),
    'high':dict(head=.5,cloth=.6,ns=(1.15,230,330,11),tex=2048,ct=1024,wr=1,hr=1024,teeth=.22,sw=.24),
    'medium':dict(head=.2,cloth=.32,ns=(1.45,120,150,8),tex=1024,ct=512,wr=0,hr=512,teeth=.09,sw=.36),
    'low':dict(head=.085,cloth=.14,ns=(2.1,58,60,6),tex=512,ct=256,wr=0,hr=512,teeth=.04,sw=.15)}[LOD]
from cfg import *
PL=dict(ultra=1,high=1,medium=0,low=0)[LOD]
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
targ('f_caucasian',1);targ('f_avg',.85);targ('f_thin',.15);targ('f_tall',.12)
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
_sv=cloth(P+'shoes02/clothes/culturalibre_sneakers','sneakers.obj','culturalibre_sneakers.mhclo')[0];_dy=_sv[:,1].min()-dict(ultra=.0003,high=.0003,medium=-.0002,low=-.0028)[LOD];V[:,1]-=_dy
for _j in joint:joint[_j]=joint[_j]-np.array([0,_dy,0])
import glob,os
SD=P+'shirts01/clothes/toigo_fisherman_sweater';ob_=[os.path.basename(x) for x in glob.glob(SD+'/*.obj')][0];mh_=[os.path.basename(x) for x in glob.glob(SD+'/*.mhclo')][0]
v,f,uv,w=cloth(SD,ob_,mh_)
nj=joint['joint-neck'];adj=[set() for _ in v]
for q in f:
    for a in range(len(q)):adj[q[a]].add(q[a-1]);adj[q[a-1]].add(q[a])
adj=[np.array(list(x)) for x in adj]
SS=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
aw=w[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand','clav'))]].sum(1)
yy=v[:,1]/nj[1];k_=(1-SS(.90,.97,yy))*(1-SS(.1,.5,aw))+.3*SS(.5,.9,aw)
fe_={}
for q in f:
    for a in range(len(q)):
        e_=tuple(sorted((q[a],q[a-1])));fe_[e_]=fe_.get(e_,0)+1
bd=np.zeros(len(v),bool)
for e_,c_ in fe_.items():
    if c_==1:bd[list(e_)]=True
k_[bd]*=.15
def lap(v,k,n):
    for _ in range(n):v=v+(k*.6)[:,None]*(np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)])-v)
    return v
# close stray small holes
import collections
ed_=collections.defaultdict(list)
for q in f:
    for a in range(len(q)):
        e_=(q[a-1],q[a])
        if fe_[tuple(sorted(e_))]==1:ed_[e_[1]].append(e_[0])
seen=set();loops=[]
for st in list(ed_):
    if st in seen:continue
    lp=[st];seen.add(st);c_=st
    while ed_.get(c_):
        nx_=[x for x in ed_[c_] if x not in seen]
        if not nx_:break
        c_=nx_[0];seen.add(c_);lp.append(c_)
    loops.append(lp)
print('loops',[(len(l),v[l].mean(0).round(2).tolist(),np.ptp(v[l],axis=0).round(2).tolist()) for l in loops])
for l in loops:
    if len(l)<9:f.append(l[::-1] if False else l);uv.append(np.zeros((len(l),2)))
pv_,pf_,_,_=cloth(P+'pants02/clothes/punkduck_male_classic_jeans','male-classic-jeans.obj','punkduck_male_classic_jeans.mhclo')
v=lap(v,k_,60 if len(v)>3000 else 30)
# loose straight cut: fill the torso out to a relaxed oval
ty=(1-SS(.88,.96,yy))*(1-SS(.05,.4,aw));cz=np.array([0,0,.005])
lw=1-SS(.62,.90,yy);rad=np.hypot(v[:,0]/(.150+.028*lw),(v[:,2]-cz[2])/(.110+.030*lw));gr=np.where(rad<1,1/np.maximum(rad,.3),1);gr=1+(np.clip(gr,1,1.7)-1)*ty;v[:,0]*=gr;v[:,2]=(v[:,2]-cz[2])*gr+cz[2]
v=lap(v,k_*(~bd),8)
# longer hem that clears the jeans, lower crew neck, roomier sleeves
hem=v[(aw<.1),1].min();t_=1-SS(hem,hem+.28,v[:,1]);t_*=(1-SS(.05,.4,aw));v[:,1]-=.05*t_
pn_=nm(pv_,pf_);kt_=cKDTree(pv_)
for _ in range(2):
    d_,i_=kt_.query(v);e_=((v-pv_[i_])*pn_[i_]).sum(1);k=(aw<.3)&(e_<.009)&(v[:,1]<pv_[:,1].max()+.02);v[k]+=(pn_[i_]*[1,0,1]*(.009-e_)[:,None])[k];v=lap(v,.5*(aw<.3)*(~bd)*(v[:,1]<pv_[:,1].max()+.06),2)
ct0=nj[1]-.055;u_=np.clip((v[:,1]-ct0)/(v[:,1].max()-ct0),0,1)*(1-SS(.5,.8,aw));fr=SS(-.05,.05,v[:,2]-nj[2]);v[:,1]-=u_*(.022+.030*fr);v[:,0]*=1+.10*u_;v[:,2]+=u_*np.where(v[:,2]>nj[2],.008,-.008)
v+=nm(v,f)*(.003*SS(.75,1,w[:,[bi['lowerarm_l'],bi['lowerarm_r']]].sum(1)))[:,None]
HEM=v[(aw<.1),1].min();GROW=.006;swn=nm(v,f);SWV=v+swn*(GROW+.004);SWN=swn
v_sw=v.copy()
print('sweater',v.min(0),v.max(0),len(v),'neck',nj)
def suvw(q):
    p=v[q];arm=aw[q].mean()>.5
    if arm:
        s_='l' if p[:,0].mean()>0 else 'r';a,b_=joint[f'joint-{s_}-shoulder'],joint[f'joint-{s_}-hand'];ax=(b_-a)/np.linalg.norm(b_-a);e1=np.cross(ax,[0,0,1]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1);d=p-a;an=np.arctan2(d@e2,d@e1);an=an-np.round((an-an[0])/6.2832)*6.2832;return np.c_[an*.055/.10,(d@ax)/.10]
    an=np.arctan2(p[:,0],p[:,2]);an=an-np.round((an-an[0])/6.2832)*6.2832;return np.c_[an*.16/.10,p[:,1]/.10]
add('sweater',v,f,[suvw(q) for q in f],w,'swe',grow=GROW,wr=1)
v,f,uv,w=cloth(P+'pants02/clothes/punkduck_male_classic_jeans','male-classic-jeans.obj','punkduck_male_classic_jeans.mhclo');print('pants',len(v),v.min(0),v.max(0));kp=[i for i in range(len(f)) if v[f[i],1].min()<HEM+.022];add('pants',v,[f[i] for i in kp],[uv[i] for i in kp],w,'pants',grow=.004)
v,f,uv,w=cloth(P+'shoes02/clothes/culturalibre_sneakers','sneakers.obj','culturalibre_sneakers.mhclo');print('shoes',len(v),v.min(0));
hemL=pv_[:,1].min()
for sd_ in(1,-1):
    k=(pv_[:,1]<hemL+.05)&(pv_[:,0]*sd_>0);c_=pv_[k][:,[0,2]].mean(0);q=pv_[k][:,[0,2]]-c_;a_=np.arctan2(q[:,1],q[:,0]);r_=np.hypot(*q.T);bn=((a_+np.pi)/6.2832*20).astype(int)%20;mr=np.array([r_[bn==i].min() if (bn==i).any() else r_.min() for i in range(20)])
    k=np.where((v[:,0]*sd_>0)&(v[:,1]>hemL-.012))[0];q=v[k][:,[0,2]]-c_;a_=np.arctan2(q[:,1],q[:,0]);r_=np.hypot(*q.T);R_=mr[((a_+np.pi)/6.2832*20).astype(int)%20]-.007;f_=np.minimum(1,R_/np.maximum(r_,1e-6));v[k[:,None],[0,2]]=c_+q*f_[:,None]
kp=[i for i in range(len(f)) if v[f[i],1].min()<hemL+.035];add('shoes',v,[f[i] for i in kp],[uv[i] for i in kp],w,'shoe')
shoe_min=v[:,1].min()
# hands only
hb=[bi[b] for b in BN if any(b.startswith(x) for x in('hand','thumb','index','middle','ring','pinky'))]
hw=WM[:,hb].sum(1);la=WM[:,[bi['lowerarm_l'],bi['lowerarm_r']]].sum(1)
def dwr(i):
    s='l' if V[i,0]>0 else 'r';a,b=joint[f'joint-{s}-elbow'],joint[f'joint-{s}-hand'];return (V[i]-a)@(b-a)/((b-a)@(b-a))
hf=[i for i in np.where(G=='body')[0] if all(hw[j]>.5 or (la[j]>.4 and dwr(j)>.84) for j in F[i])]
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
for n_,x_ in BLINK:Vs=Vs+x_*D['E'][En.index(n_)]
g_=lambda t,w:np.exp(-(t/w)**4)
i6_=np.array(I68)
if RELAX:                       # take part of the fitted grin back out
    pe_=np.load('p.npy')[6+len(D['I']):]
    for n_,c_ in zip(En,pe_):
        f_=next((RELAX[k] for k in RELAX if k in n_),0)
        if f_:
            m_=n_[:-1]+('R' if n_[-1]=='L' else 'L') if n_[-2:] in('_L','_R') else n_
            cs=(c_+pe_[En.index(m_)])/2;Vs=Vs-f_*cs*D['E'][En.index(n_)]
if NOSE!=1:
    w_=g_(Vs[:,1]-.2,2.2)*g_(Vs[:,0],2.3)*np.clip((Vs[:,2]-8.6)/1.2,0,1)*(np.arange(len(Vs))<9409);Vs[:,0]*=1-(1-NOSE)*w_
if LIPS!=1:
    mc=Vs[i6_[48:68]].mean(0);dy=Vs[:,1]-mc[1];w_=g_(Vs[:,0]-mc[0],2.7)*g_(dy,1.35)*np.clip((Vs[:,2]-7)/1.5,0,1)*(np.arange(len(Vs))<9409);Vs[:,1]+=dy*(LIPS-1)*w_;Vs[:,2]+=.10*w_*np.clip(np.abs(dy)/.25,0,1)
if TAPER:                       # slimmer jaw and chin
    yc=Vs[i6_[8],1];u_=np.clip((-.5-Vs[:,1])/(-.5-yc),0,1);u_=u_*u_*(3-2*u_)*np.clip((Vs[:,1]-(yc-4.5))/3.5,0,1)*(np.arange(len(Vs))<13294);Vs[:,0]*=1-TAPER*u_
es_=np.linalg.norm(Vs[i6_[36]]-Vs[i6_[45]]);mw_=np.linalg.norm(Vs[i6_[48]]-Vs[i6_[54]])/es_
if MOUTHW:
    mc=Vs[i6_[48:60]].mean(0);w_=g_(Vs[:,0]-mc[0],3.6)*g_(Vs[:,1]-mc[1],2.0)*np.clip((Vs[:,2]-6)/2,0,1)*(np.arange(len(Vs))<14062)
    for _ in range(4):Vs[:,0]*=1-(1-MOUTHW/(np.linalg.norm(Vs[i6_[48]]-Vs[i6_[54]])/es_))*w_
if CLOSE:                       # bring the inner lips together
    U_=Vs[i6_[60:65]];W_=Vs[i6_[[60,67,66,65,64]]];fl_=lambda Q,x:np.interp(x,Q[np.argsort(Q[:,0]),0],Q[np.argsort(Q[:,0]),1])
    x_=Vs[:,0];yu=fl_(U_,x_);yl=fl_(W_,x_);md=(yu+yl)/2;gp=np.maximum(yu-yl,0)/2+.035*g_(x_-U_[2,0],2.0);k_=(np.arange(len(Vs))<13294)&(Vs[:,2]>7)
    up_=Vs[:,1]>md;ds=np.where(up_,np.maximum(Vs[:,1]-yu,0),np.maximum(yl-Vs[:,1],0));fa_=np.exp(-(ds/.65)**2)*k_;Vs[:,1]+=np.where(up_,-gp,gp)*fa_*g_(x_-U_[2,0],2.4)
print('SHAPE mouth/eye',round(float(mw_),3),'->',round(float(np.linalg.norm(Vs[i6_[48]]-Vs[i6_[54]])/es_),3),'inner gap',round(float(Vs[i6_[62],1]-Vs[i6_[66],1]),3),'chin',round(float(2*np.abs(Vs[:6706][np.abs(Vs[:6706,1]-Vs[i6_[8],1]-1.2)<.25][:,0]).max()/es_),3))

eL,eR=joint['joint-l-eye'],joint['joint-r-eye'];ey=(Vs[21451:22221].mean(0)+Vs[23021:23791].mean(0))/2
s=.01*.985;print('eye dist MH',eL[0]-eR[0]);off=(eL+eR)/2-ey*s;off[0]=0
def H(x): return x*s+off
mat=D['mat'];Fq=D['F'];Tq=D['T'];hm=(mat<=1)
hF=[[a for a in q if a>=0] for q in Fq[hm]];hT=[[a for a in q if a>=0] for q in Tq[hm]];hM=mat[hm]
yv=v0[:,1]
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
hw_=np.zeros((len(v0),len(BN)));t=ss(-12,-5.5,yv+.35*np.maximum(-v0[:,2],0)*0);u=ss(-17,-12.5,yv);hw_[:,bi['head']]=t;hw_[:,bi['neck_01']]=(1-t)*u;hw_[:,bi['spine_03']]=(1-t)*(1-u)
for mi,nme in((0,'face'),(1,'back')):
    ix=[i for i in range(len(hF)) if hM[i]==mi and min(yv[hF[i]])>-17.2]
    if mi==0:HFi=ix
hy=H(Vs)
top_=SWV[(np.abs(SWV[:,0])<.05)&(SWV[:,2]>nj[2]),1].max();print('neckline front y',top_)
# keep the neck strictly inside the collar ring
cl=[l for l in loops if len(l)>8 and abs(v_sw[l].mean(0)[0])<.02 and v_sw[l].mean(0)[1]>1.3][0];cr=v_sw[cl];zc=cr[:,2].mean()
an_=np.arctan2(cr[:,0],cr[:,2]-zc);o_=np.argsort(an_);an_=an_[o_];rc_=np.hypot(cr[:,0],cr[:,2]-zc)[o_];yc_=cr[o_,1]
PA=np.r_[an_-6.28319,an_,an_+6.28319];pr=np.tile(rc_,3);py_=np.tile(yc_,3)
A_=np.arctan2(hy[:,0],hy[:,2]-zc);R_=np.hypot(hy[:,0],hy[:,2]-zc);RC=np.interp(A_,PA,pr);YC=np.interp(A_,PA,py_)
lowm=np.zeros(len(hy),bool);lowm[:11248]=yv[:11248]<-8
t_=np.clip((YC+.030-hy[:,1])/.025,0,1);t_=t_*t_*(3-2*t_)*lowm;tr_=np.minimum(R_,RC-.004-.10*np.clip(YC-hy[:,1],0,.06));f_=1+(tr_/np.maximum(R_,1e-6)-1)*t_
hy[:,0]*=f_;hy[:,2]=(hy[:,2]-zc)*f_+zc;Vs=(hy-off)/s
fa=[i for i in range(len(hF)) if (hy[hF[i],1]-YC[hF[i]]).max()>-.05 or max(yv[hF[i]])>-9]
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
    an=np.arccos(np.clip(d@gz,-1,1))/np.radians(76);n=np.hypot(d@rx,d@ry)+1e-9;uvv=np.c_[.5+.5*np.minimum(an,.99)*(d@rx)/n,.5+.5*np.minimum(an,.99)*(d@ry)/n]
    add('eye',H(e),fe,[uvv[q] for q in fe],np.tile(hd,(len(e),1)),'eye')
# hair field
nb=[set() for _ in range(11248)]
for q in hF:
    if max(q)<11248:
        for a in range(len(q)):nb[q[a]].add(q[a-1]);nb[q[a-1]].add(q[a])
isb=np.arange(len(v0))>=9409
h=hv.copy();ear=(np.arange(len(v0))>=6706)&(np.arange(len(v0))<=7440)
nape=-4.2
back=isb&(yv>nape)&~((v0[:,2]>-1.)&(yv<4));h=hv.copy();h_0=hv[:11248].copy();fz_=np.clip((v0[:11248,2]-0.)/2,0,1)
h[ear]=0;h[yv<nape-1]=0
h=h[:11248]
for _ in range(5):h=np.array([.4*h[i]+.6*np.mean([h[j] for j in nb[i]]) if nb[i] else h[i] for i in range(11248)])
h[ear[:11248]]=0
h=h*(1-fz_)+h_0*fz_
hN=nm(Vs[:11248],[q for q in hF if max(q)<11248])
import glasses as GL
p_=np.load('p.npy');Sr=Q['Sr'];vz=Q['vis']
def pick(hx,hy_,zmin=.3,n=11248):
    k=np.where(vz[:n]>zmin)[0];return k[np.argmin(np.hypot(Sr[k,0]-hx*.75,Sr[k,1]-hy_*.75))]
px=[Vs[pick(*q)][[0,2]] for q in PART];print('parting x,z',px)
def partx(z):
    (x0,z0),(x1,z1)=px;t=np.clip((z-z0)/(z1-z0+1e-6),0,1.3);return x0*(1-t)+x1*t if abs(z1-z0)>.5 else x0
tr=[]
for q in hF:
    if max(q)<11248 and np.mean(h[q])>.42:
        for a in range(1,len(q)-1):tr.append([q[0],q[a],q[a+1]])
tr=np.array(tr)
# cap: shaped, combed from the parting
TH=.64;pxv=partx(Vs[:11248,2]);dp=np.abs(Vs[:11248,0]-pxv);lift=dict(ultra=.015,high=.06,medium=.08,low=.09)[LOD]+.12*ss(.66,.86,h)+.38*ss(.0,1.6,dp)*ss(.62,1,h)
capv=list(Vs[:11248]+hN*lift[:,None]);capd=list(dp);cpb=list(Vs[:11248]);ek={};cf=[]
def cross(i,j):
    k=(min(i,j),max(i,j))
    if k not in ek:
        t=(TH-h[i])/(h[j]-h[i]+1e-12);ek[k]=len(capv);capv.append(capv[i]*(1-t)+capv[j]*t);capd.append(dp[i]*(1-t)+dp[j]*t);cpb.append(cpb[i]*(1-t)+cpb[j]*t)
    return ek[k]
for q in hF:
    if max(q)>=11248 or max(h[q])<=TH:continue
    o=[]
    for a in range(len(q)):
        i,j=q[a-1],q[a]
        if (h[i]>TH)!=(h[j]>TH):o.append(cross(i,j))
        if h[j]>TH:o.append(j)
    if len(o)>2:cf.append(o)
capv=np.array(capv);capd=np.array(capd);cpb=np.array(cpb);ids=np.unique(np.concatenate(cf));re=-np.ones(len(capv),int);re[ids]=np.arange(len(ids))
def suv(q):
    a=np.arctan2(cpb[q,2]+1,np.maximum(cpb[q,1]-2,-6)+7)+.075*np.minimum(capd[q],9);return np.c_[a*2.2,np.clip(capd[q]/13,0,.99)]
add('cap',H(capv[ids]),[list(re[q]) for q in cf],[suv(q) for q in cf],np.tile(hd,(len(ids),1)),'cap')
# collision surface in head units
SWc=(SWV-off)/s
VC=Vs[:11248].copy();ei=[i for i in range(6706,7441) if nb[i]]          # ears replaced by a smooth patch so hair does not bump over them
el_=[list(nb[i]) for i in ei]
for _ in range(300):VC[ei]=np.array([VC[a].sum(0)/len(a) for a in el_])
cN=hN.copy();a_=VC[ei]*[1,.12,.35]-[0,0,-.3];cN[ei]=a_/np.linalg.norm(a_,axis=1,keepdims=True);VC[ei]+=cN[ei]*.3
hv_ok=Vs[:11248,1]>-13;CP=np.vstack([VC[hv_ok],SWc]);CN=np.vstack([cN[hv_ok],SWN]);isH=np.r_[np.ones(hv_ok.sum(),bool),np.zeros(len(SWc),bool)]
ct_=cKDTree(CP)
# head outline without ears: radius by height and angle, used to stop hair bulging
from scipy.ndimage import map_coordinates,gaussian_filter
io_=np.array([i for i in range(11248) if not 6706<=i<=7440]);qo=Vs[io_];RG=np.zeros((31,48))
for a_i in range(31):
    k=np.abs(qo[:,1]-(a_i*.5-3))<.7;an=np.arctan2(qo[k][:,0],qo[k][:,2]+1);r0=np.hypot(qo[k][:,0],qo[k][:,2]+1)
    for b_i in range(48):
        dn=np.abs((an-(b_i/48*2*np.pi-np.pi)+np.pi)%(2*np.pi)-np.pi);g=dn<.14;RG[a_i,b_i]=r0[g].max() if g.any() else (r0[np.argmin(dn)] if len(r0) else 0)
RG=gaussian_filter(RG,(1.2,1.),mode=('nearest','wrap'))
def tuck(E,ex):
    a=np.arctan2(E[:,0],E[:,2]+1);r=np.hypot(E[:,0],E[:,2]+1);R0=map_coordinates(RG,[np.clip((E[:,1]+3)/.5,0,30),(a+np.pi)/(2*np.pi)*48],order=1,mode='grid-wrap')
    al=R0+ex+1.0*np.clip(1.5-E[:,1],0,99);k=(E[:,1]>-7)&(E[:,1]<9)&(r>al);f=np.where(k,(al+.12*(r-al))/np.maximum(r,1e-6),1);E=E.copy();E[:,0]*=f;E[:,2]=(E[:,2]+1)*f-1;return E
def sdf(P):
    d,i=ct_.query(P,k=6,workers=1);w=1/(d+.05)**2;w/=w.sum(1,keepdims=True)
    n=(CN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    e=(((P[:,None]-CP[i])*CN[i]).sum(2)*w).sum(1);return e,n,d[:,0]
def push(P,off_):
    for _ in range(2):
        e,n,d=sdf(P);k=(e<off_)&(d<7);P=P+np.where(k[:,None],n*np.clip(off_-e,0,4)[:,None],0)
    return P
WS=np.abs(Vs[:6706][np.abs(Vs[:6706,1]-2)<.6][:,0]).max()/7.05
def grow(n0,layer0,wd,tiles,seg,r,edge=False):
    n=int(n0*1.5);layer=np.resize(layer0,n)
    A=np.linalg.norm(np.cross(Vs[tr[:,1]]-Vs[tr[:,0]],Vs[tr[:,2]]-Vs[tr[:,0]]),axis=1)
    c=Vs[tr].mean(1);A=A*np.where(c[:,1]>4,1.35,.55)*(.4+h[tr].mean(1))*np.where((h[tr].mean(1)<.8)&(c[:,2]>1),3.2,1)
    if edge:hm_=h[tr].mean(1);A=np.linalg.norm(np.cross(Vs[tr[:,1]]-Vs[tr[:,0]],Vs[tr[:,2]]-Vs[tr[:,0]]),axis=1)*((hm_>.50)&(hm_<.74)&(c[:,2]>1.5)&(c[:,1]>2.5))
    # stratified pick so coverage stays even
    cu=np.cumsum(A)/A.sum();pk=np.searchsorted(cu,(np.arange(n)+r.rand(n))/n).clip(0,len(tr)-1)
    b=r.dirichlet([1,1,1],n);p=(Vs[tr[pk]]*b[...,None]).sum(1);N=(hN[tr[pk]]*b[...,None]).sum(1);N/=np.linalg.norm(N,axis=1,keepdims=True)
    # a share of roots sits right along the parting
    m=0 if edge else n//4;zz=r.uniform(min(px[0][1],8.5)-13,px[0][1]-.2,m);tp=np.where((np.abs(Vs[:11248,0]-pxv)<.8)&(h>.42)&(Vs[:11248,1]>5))[0]
    j=tp[np.argmin(np.abs(Vs[tp,2][None]-zz[:,None])+r.rand(m,len(tp))*.5,axis=1)];p[:m]=Vs[j];N[:m]=hN[j]
    x0=partx(p[:,2]);sg=np.where(p[:,0]-x0>=0,1.,-1.);sg[:m]=np.where(r.rand(m)<.5,1,-1);p[:m,0]=x0[:m]+sg[:m]*(PARTW+r.rand(m)*.45)
    root=p.copy();front=(root[:,2]>.8+r.randn(n)*1.4)
    tgx=sg*np.where(front,r.uniform(6.8,11.2,n),r.uniform(-2.5,10.5,n));L=HLEN*r.uniform(.86,1.0,n)*np.where(root[:,1]<4,.80,1);ST=44;ds=L/ST
    lat=np.c_[sg,np.where(front,-.32,-.15),np.where(front,-.80,-.85)]
    bk=ss(-1,-7,root[:,2]) if False else np.clip((-1-root[:,2])/5,0,1);lat[:,0]*=(1-.75*bk);lat[:,1]-=1.2*bk
    d=lat-(lat*N).sum(1)[:,None]*N;d/=np.linalg.norm(d,axis=1,keepdims=True)
    rjit=np.random.RandomState(n).rand(n)
    P=[p+N*(layer*.35)[:,None]];q=P[0]
    for i in range(ST):
        y=q[:,1];g=np.zeros((n,3));on=np.clip((y+1)/6,0,1)           # 1 on the skull, 0 below the ears
        g[:,1]=-(.16+.34*(1-on))
        lo=1-on
        zt=np.where(front,np.interp(y,[-14,-8,-4,2],[6.4,4.2,-.6,-.4]),-6.8);g[:,2]+=lo*np.clip((zt-q[:,2])*.07,-.30,.30)
        tgx_=np.sign(tgx)*np.minimum(np.abs(tgx),WS*np.interp(y,[-11,-3,3],[11.5,8.7,7.7]));wantx=np.where(y>-9,np.where(front,sg*np.maximum(np.abs(tgx_),7.3*WS),tgx_),tgx);g[:,0]+=lo*np.clip((wantx-q[:,0])*.05,-.2,.2)
        d=d*.80+g;d/=np.linalg.norm(d,axis=1,keepdims=True);q=q+d*ds[:,None]
        # keep the face clear
        fz=front&(q[:,1]>-9)&(q[:,1]<9.5);lim=WS*np.interp(q[:,1],[-9,-4,0,4,7,9.5],[6.2,7.1,7.3,6.5,5.2,2.6])+np.where(q[:,0]>0,np.interp(q[:,1],[-9,-5,0,3.5],[.4,1.5,1.2,0]),0);ax_=np.abs(q[:,0]);k=fz&(ax_<lim)&(q[:,2]>2);q[k,0]=(sg*(ax_*.62+lim*.38))[k]
        k=fz&(q[:,2]>6.2)&(q[:,1]<7);q[k,2]=q[k,2]*.6+6.2*.4
        e,nn,dd=sdf(q);tgt=layer*np.clip(i/6,.35,1)
        k=(e<tgt)&(dd<7);q=q+np.where(k[:,None],nn*np.clip(tgt-e,0,3)[:,None],0)
        k=(e>tgt)&(y>3)&(dd<4);q=q-np.where(k[:,None],nn*((e-tgt)*.6)[:,None],0)
        mg=np.interp(q[:,1],[-6,-2,1,4],[6,3.2,1.9,.9]);k=(e>tgt+mg)&(q[:,1]>-6)&(dd<9);q=q-np.where(k[:,None],nn*((e-tgt-mg)*.35)[:,None],0)
        cx=WS*np.interp(q[:,1],[-9,-5,0,4,8],[11.2,9.6,8.8,8.5,8.3])-.3*rjit;ax2=np.abs(q[:,0]);k=(ax2>cx)&(q[:,1]>-9);fs_=.4*np.clip((7-q[:,1])/5,0,1);q[k,0]=(np.sign(q[:,0])*(ax2*(1-fs_)+cx*fs_))[k]
        v_=q-P[-1];d=v_/(np.linalg.norm(v_,axis=1,keepdims=True)+1e-9);P.append(q)
    P=np.array(P)                                                      # steps,n,3
    for _ in range(16):P[1:-1]=.5*P[1:-1]+.25*(P[:-2]+P[2:])
    # waves, coherent between neighbours
    t=np.linspace(0,1,ST+1)[:,None];az=np.arctan2(root[:,0],root[:,2]);sl=np.cumsum(np.r_[np.zeros((1,n)),np.linalg.norm(np.diff(P,axis=0),axis=2)],0)
    ph=az*2.3+layer*2.4+r.randn(n)*.16;am=WAVE*np.clip((t-WON)/.35,0,1)**.8*r.uniform(.6,1.25,n)
    rad_=P*np.array([1,0,1])-np.array([0,0,-1.]);rad_/=np.linalg.norm(rad_,axis=2,keepdims=True)+1e-6;tn_=np.cross(rad_,[0,1,0])
    w_=np.sin(sl*2*np.pi/WLEN+ph);P=P+tn_*(am*w_)[...,None]+rad_*(am*.45*np.cos(sl*2*np.pi/WLEN+ph))[...,None]
    P=P+tn_*((r.randn(n)*.5)[None]*t**2)[...,None]
    sel=np.round(np.linspace(0,ST,seg+1)).astype(int);P=P[sel];tt=sel/ST
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9
    V_=[];UV=[];NR=[];Fc=[];base=0
    fl=P.reshape(-1,3);e,nn,dd=sdf(fl);nn=nn.reshape(P.shape);rr=P*np.array([1,.25,1])-np.array([0,.8,-1.]);rr/=np.linalg.norm(rr,axis=2,keepdims=True)+1e-9
    k=np.clip((P[...,1:2]+2)/6,0,1)*.8;nr=nn*k+rr*(1-k);nr/=np.linalg.norm(nr,axis=2,keepdims=True)
    tw=(r.randn(n)*(.22 if PL else .08))[None,:,None]
    S=np.cross(T,nr);S/=np.linalg.norm(S,axis=2,keepdims=True)+1e-9;S=S+nr*tw;hw__=(wd*r.uniform(.8,1.15,n))[None,:,None]*(.62+.38*np.clip(tt/.25,0,1))[:,None,None]*.5
    for sd in(-1,1):
        E=(P+S*hw__*sd).reshape(-1,3);e,ne,dd=sdf(E);m_=np.repeat(np.clip(tt*7,.3,1),n)*np.tile(layer,len(tt))*.75
        kk=(e<m_)&(dd<6);E=E+np.where(kk[:,None],ne*np.clip(m_-e,0,3)[:,None],0);k3=(E[:,1]>2.5)&(e>m_+.12)&(dd<4);E=E-np.where(k3[:,None],ne*((e-m_-.12)*.85)[:,None],0)
        E=tuck(E,.55+np.tile(layer,len(tt))*.75);V_.append(E.reshape(P.shape));NR.append(nr+S*sd*.35)
    V_=np.stack(V_,2);keep=np.ones(n,bool)
    if 1:
        # sparse levels: no wide card may start on or cross bare forehead (test along the card, not only at its corners)
        hk=np.where(hv_ok)[0];kh=cKDTree(Vs[:11248][hk])
        for u in np.linspace(0,1,5):
            for w_ in np.linspace(0,1,4):
                Z=(V_[:-1]*(1-w_)+V_[1:]*w_);Z=Z[:,:,0]*(1-u)+Z[:,:,1]*u;d_,i_=kh.query(Z.reshape(-1,3));i_=hk[i_].reshape(Z.shape[:2])
                bad=(Z[...,1]>2)&(Z[...,2]>2.5)&(np.abs(Z[...,0])<5.6)&(h[i_]<dict(ultra=.18,high=.50,medium=.42,low=.30)[LOD]);keep&=~bad.any(0)
    kk_=np.where(keep)[0];print('cards kept',len(kk_),'of',n,'want',n0)
    if len(kk_)>n0:keep[np.random.RandomState(5).permutation(kk_)[n0:]]=False
    NR=np.stack(NR,2);NR/=np.linalg.norm(NR,axis=3,keepdims=True)    # seg+1,n,2,3
    V_=V_.transpose(1,0,2,3).reshape(-1,3);NR=NR.transpose(1,0,2,3).reshape(-1,3)
    til=np.array(tiles)[r.randint(0,len(tiles),n)];fl_=r.rand(n)<.5;U=[]
    m=(seg+1)*2
    for i in range(n):
        if not keep[i]:continue
        a,b_=til[i]*.25+.012,til[i]*.25+.238
        if fl_[i]:a,b_=b_,a
        for g_ in range(seg):
            z=i*m+g_*2;Fc.append([z,z+1,z+3,z+2]);v0_,v1_=1-tt[g_]*.995,1-tt[g_+1]*.995;U.append(np.array([[a,v0_],[b_,v0_],[b_,v1_],[a,v1_]]))
    return V_,NR,Fc,U
mul,nd,nw,seg=CF['ns'];seg+=SEGX.get(LOD,0);r_=np.random.RandomState(11)
hvv=[];hnn=[];hff=[];huu=[];o_=0
ne_=max(8,int(nw*.17));nw-=ne_
for n_,l0,l1,wd,ti in((nd,.35,.85,2.7,(0,1)),(nw//2,.8,1.25,2.0,(0,1,2,3)),(nw-nw//2,1.15,1.65,1.7,(2,3)),(ne_,.10,.45,1.15 if PL else .9,(2,3))):
    a,b_,c_,u_=grow(n_,r_.uniform(l0,l1,n_),wd*mul,ti,seg,r_,edge=n_==ne_ and l0<.2);hvv.append(a);hnn.append(b_);hff+=[[x+o_ for x in q] for q in c_];huu+=u_;o_+=len(a)
hvv=np.vstack(hvv);hnn=np.vstack(hnn)
yh=hvv[:,1];w3=np.zeros((len(hvv),len(BN)));t_=ss(-10,-3,yh);u_=ss(-17,-10,yh);w3[:,bi['head']]=t_;w3[:,bi['neck_01']]=(1-t_)*u_*.7;w3[:,bi['spine_03']]=(1-t_)*(1-u_*.7)
print('hair cards',nd+nw,'y',yh.min())
add('hair',H(hvv),hff,huu,w3,'hair',cn=hnn,nodec=1)
# ---- lashes
if LOD!='low':
    lf=[(q,t) for q,t in zip(Fq[mat==11],Tq[mat==11])]
    eyc=(Vs[21451:22221,1].mean()+Vs[23021:23791,1].mean())/2;lf=[x for x in lf if Vs[x[0][x[0]>=0],1].mean()>eyc-.1]
    lF=[[a for a in q if a>=0] for q,_ in lf];lT=[D['vt'][[a for a in t if a>=0]]-[6,0] for _,t in lf];ids=np.unique(np.concatenate(lF));re2=-np.ones(len(v0),int);re2[ids]=np.arange(len(ids))
    # curl the lashes up and out from the lid edge
    sg3=lambda P:np.stack([np.interp(np.linspace(0,3,60),np.arange(4),P[:,k]) for k in range(3)],1)
    lid=np.vstack([sg3(Vs[i6_[36:40]]),sg3(Vs[i6_[42:46]])]);dl_,_=cKDTree(lid).query(Vs[ids]);LV=Vs[ids].copy();dl_=np.clip(dl_-.03,0,.9);LV[:,1]+=dl_*LCURL;LV[:,2]+=.09+.45*dl_
    add('lash',H(LV),[list(re2[q]) for q in lF],lT,np.tile(hd,(len(ids),1)),'lash',**(dict(ratio=.5) if LOD=='medium' else dict(nodec=1)))
# ---- teeth
if TEETH:
    import teethrow
    a,f_,u_=teethrow.part(Vs,D,LOD,TOFF);add('teeth',H(a),f_,u_,np.tile(hd,(len(a),1)),'teeth',nodec=1)
def torus(c,e1,e2,R1,R2,t,n1,n2):
    vs=[];fs=[];nx=np.cross(e1,e2)
    for i in range(n1):
        a=i/n1*2*np.pi;rd=e1*np.cos(a)+e2*np.sin(a);o=c+e1*np.cos(a)*R1+e2*np.sin(a)*R2
        for j in range(n2):z=j/n2*2*np.pi;vs.append(o+(rd*np.cos(z)+nx*np.sin(z))*t)
    for i in range(n1):
        for j in range(n2):fs.append([i*n2+j,((i+1)%n1)*n2+j,((i+1)%n1)*n2+(j+1)%n2,i*n2+(j+1)%n2])
    return np.array(vs),fs
n1,n2={'ultra':(32,10),'high':(24,8),'medium':(16,6),'low':(10,4)}[LOD]
# ---- hoops
if HOOP:
    lb=6727
    for mm in(lb,Q['m'][lb]):
        sx=np.sign(Vs[mm,0]);e1=np.array([.80*sx,0,.60]);e2=np.array([0,1.,0]);c=Vs[mm]+np.array([.10*sx,.12-HOOP['r'],.05])
        a,f_=torus(c,e1,e2,HOOP['r']*.86,HOOP['r'],HOOP['t'],n1,n2);add('hoop',H(a),f_,[np.zeros((4,2)) for q in f_],np.tile(hd,(len(a),1)),'metal',nodec=1)
# ---- glasses
if TRACE:
    g_=GL.build(np.array(TRACE)*.75,p_,Vs,Vs[6766],n={'ultra':40,'high':28,'medium':26,'low':18}[LOD],gap=GAP,scale=.92)
    for nme,mt in(('frame','frame'),('lens','lens')):
        a,f_=g_[nme];add(nme,H(a),f_,[np.zeros((len(q),2)) for q in f_],np.tile(hd,(len(a),1)),mt,nodec=1)
# ---- necklace
if NECKLACE:
    j=pick(*NECKLACE,zmin=.05);y0=Vs[j,1];print('necklace y',y0,'neckline',(top_-off[1])/s)
    y0=max(y0,(top_-off[1])/s+.35);cz=-1.5;pts=[];cand=np.where((Vs[:11248,1]<-7)&(Vs[:11248,1]>-17))[0]
    for i in range(48):
        a=i/48*2*np.pi;dr=np.array([np.sin(a),0,np.cos(a)]);yt=y0+(1-np.cos(a))*.5*6.2
        P2=Vs[cand];rel=P2-[0,0,cz];ra=rel@dr;sdv=np.abs(rel@np.cross([0,1,0],dr));k=np.zeros(len(P2),bool);o_n=np.where((ra>0)&(sdv<1.6))[0];k[o_n[np.argsort((np.abs(P2[o_n,1]-yt)+.5*sdv[o_n]))[:4]]]=True
        pts.append(np.array([0,yt,cz])+dr*((ra[k].max() if k.any() else 7)+.06))
    pts=np.array(pts)
    for _ in range(3):pts=.5*pts+.25*(np.roll(pts,1,0)+np.roll(pts,-1,0))
    pts+= (pts-[0,0,cz])*np.array([1,0,1])/np.linalg.norm((pts-[0,0,cz])*[1,0,1],axis=1,keepdims=True)*.05
    vs=[];fs=[];nk=4 if LOD in('ultra','high') else 3
    for i in range(48):
        rd=(pts[i]-[0,0,cz])*[1,0,1];rd/=np.linalg.norm(rd)
        for jn in range(nk):z=jn/nk*6.283;vs.append(pts[i]+(rd*np.cos(z)+np.array([0,1,0])*np.sin(z))*.04)
    for i in range(48):
        for jn in range(nk):fs.append([i*nk+jn,((i+1)%48)*nk+jn,((i+1)%48)*nk+(jn+1)%nk,i*nk+(jn+1)%nk])
    a,f_=torus(pts[0]+np.array([0,-.17,.03]),np.array([1.,0,0]),np.array([0,1.,0]),.05,.07,.07,8,5);fs+=[[x+len(vs) for x in q] for q in f_];vs=np.vstack([vs,a])
    wn=np.zeros((len(vs),len(BN)));wn[:,bi['neck_01']]=.6;wn[:,bi['spine_03']]=.4
    add('chain',H(vs),fs,[np.zeros((len(q),2)) for q in fs],wn,'metal',nodec=1)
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
ct=CF['ct'];M=dict(face=mk('face','face','face_n',.52,sz=CF['tex'],ns=.8),back=mk('back','back',None,.52,sz=256),eye=mk('eye','eye',None,.08,sz=512),hair=mk('hair','hair',None,.62,alpha=True,sz=CF['hr']),cap=mk('cap','cap','cap_n',.7,sz=512,ns=.8),
 swe=mk('sweater','swe','swe_n',.95,sz=512,ns=.8),pants=mk('pants','pants','pants_n',.9,sz=ct),shoe=mk('shoes','shoe',None,.6,sz=ct),hand=mk('hands',f'hand_{LOD}',None,.55,sz=ct),
 metal=mk('metal',None,None,.2,1.,tuple(c**2.2 for c in HOOP['col'])),frame=mk('frame',None,None,.22,0,(.006,.006,.007)),teeth=mk('teeth','teeth',None,.3,sz=512),gums=mk('gums',None,None,.35,0,(.42,.10,.10)),lash=mk('lash','lash',None,.9,alpha=True,sz=1024 if PL else 512),lens=mk('lens',None,None,.03,0,(.9,.95,1.)))
bl=M['lens'];bl.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.07;bl.surface_render_method='BLENDED'
ad=bpy.data.armatures.new('Rig');ao=bpy.data.objects.new('Rig',ad);sc.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
for b in BN:
    e=ad.edit_bones.new(b);hh_,tt_=jp(rig[b]['head']),jp(rig[b]['tail'])
    if b=='Root':hh_,tt_=np.zeros(3),np.array([0,0,.15])
    e.head=C(hh_[None])[0];e.tail=C(tt_[None])[0];e.roll=rig[b]['roll']
    if (e.tail-e.head).length<.005:e.tail=e.head+Vector((0,0,.03))
for b in BN:
    if rig[b]['parent'] and rig[b]['parent'] in bi:ad.edit_bones[b].parent=ad.edit_bones[rig[b]['parent']]
bpy.ops.object.mode_set(mode='OBJECT')
SWT=dict(ultra=20000,high=9200,medium=4900,low=2000)
tris0=lambda o:sum(len(x.vertices)-2 for x in o.data.polygons)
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
        if q.get('wr') and CF['wr'] and len(ob.data.polygons)<9000:ap('SUBSURF',levels=1,render_levels=1)
        if q['n']=='pants' and PL:ap('SUBSURF',levels=PL,render_levels=PL)
        co=np.array([x.co for x in ob.data.vertices]);nn=np.array([x.normal for x in ob.data.vertices]);dd=np.full(len(co),q['grow'])
        if q.get('wr') and CF['wr']:
            sq=co*[.8,.7,1.4];nz=noise3(sq,9.,5.,2);rd=1-np.abs(nz)*2.2;dd=dd+.0045*rd-.001
        co+=nn*dd[:,None];ob.data.vertices.foreach_set('co',co.astype('f4').ravel());ob.data.update()
    r=1 if q.get('nodec') or q['n']=='eye' else CF['head' if q['n'] in('head','cap') else 'cloth']
    if q['n']=='sweater':r=min(1,SWT[LOD]/tris0(ob))
    if q['n']=='cap' and LOD=='high':r=1
    if q['n']=='cap' and LOD=='medium':r=.3
    if q.get('ratio'):r=q['ratio']
    if q['n']=='pants':r=min(1,dict(ultra=6200,high=4000,medium=2400,low=1100)[LOD]/tris0(ob))
    if q['n']=='shoes' and LOD=='ultra':r=.52
    if r<1:ap('DECIMATE',ratio=max(r,.35 if (q['n']=='hands' and LOD=='low') else r))
    tr_=sum(len(x.vertices)-2 for x in ob.data.polygons);tot+=tr_;print('  ',q['n'],tr_)
    ob.parent=ao;x=ob.modifiers.new('arm','ARMATURE');x.object=ao;obs.append(ob)
# merge duplicates (eyes, studs)
for n in('eye','hoop'):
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
