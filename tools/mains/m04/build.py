import bpy,sys,os
from armour import *
from mathutils import Matrix,Quaternion,noise
from scipy.spatial import cKDTree
import cv2
from skin import hairfield
LOD=sys.argv[1];LQ=dict(ultra=3,high=2,medium=1,low=0)[LOD]
CF={'ultra':dict(head=.8,cards=2550,tex=2048,ct=1024,pl=2048),'high':dict(head=.46,cards=1500,tex=1024,ct=1024,pl=2048),'medium':dict(head=.17,cards=690,tex=1024,ct=512,pl=1024),'low':dict(head=.09,cards=380,tex=512,ct=256,pl=512)}[LOD]
rng=np.random.RandomState(7);parts=[]
def add(n,v,f,uv,w,mat,**k): parts.append(dict(n=n,v=np.asarray(v,float),f=[list(map(int,q)) for q in f],uv=uv,w=w,mat=mat,**k))
def noise3(p,f,sd,o=3): return np.array([noise.fractal(Vector(x*f+sd),1.2,2.,o) for x in p])
def lap(v,A,k,n):
    for _ in range(n):v=v+k[:,None]*(np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(A)])-v)
    return v
S=samplers();T_=S['torso'];nj=joint['joint-neck'];hy=H(Vs)
M_=armour(S,LQ);M_.pack()
def sub(fs):
    ids=np.unique(np.concatenate([F[i] for i in fs]));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids));return ids,[list(re[F[i]]) for i in fs]
def torso_pull(v,w,off):
    a=np.degrees(np.arctan2(v[:,0],v[:,2]));o=v.copy()
    for i in np.where(w>0)[0]:
        p=T_.P(np.clip(v[i,1],.98,1.5),a[i]);n=U([np.sin(a[i]*D2),0,np.cos(a[i]*D2)]);q=p+n*off;q[1]=v[i,1];o[i]=v[i]*(1-w[i])+q*w[i]
    return o
armw=lambda W,s='':W[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky')) and b.endswith(s)]].sum(1)
wsm=lambda w,A,n:w if n==0 else wsm((lambda q:q/q.sum(1,keepdims=True))(.5*w+.5*np.array([w[a].mean(0) if len(a) else w[i] for i,a in enumerate(A)])),A,n-1)
# ---------- T-shirt: human side only, its edge tucked under the plates
v,f,uv,w=cloth('packs/shirts01/clothes/toigo_basic_tucked_t-shirt','t_shirt_basic_tucked.obj','toigo_basic_tucked_t-shirt.mhclo');A=adjac(len(v),f);aw=armw(w)
v=lap(v,A,.5*(1-SS(.3,.7,aw))*(1-SS(1.44,1.52,v[:,1])),14);w=wsm(w,A,3)
v[:,1]=np.where(v[:,1]<1.27,1.27-(1.27-v[:,1])*1.5,v[:,1]);_l=1-SS(1.05,1.25,v[:,1]);v[:,0]*=1+.05*_l;v[:,2]*=1+.10*_l
add('tee',v,f,[u*7 for u in uv],w,'tee',grow=.0085,wr=.0042,sub=1,cut=[((.020,0,0),(1,0,0))],pull=1)
# ---------- pale long sleeve: right arm and collar
fr_=lambda i,s,a,b:(lambda A_,B_:(V[i]-A_)@(B_-A_)/((B_-A_)@(B_-A_)))(jp(rig[a+s]['head']),jp(rig[b+s]['head']))
la=WM[:,bi['lowerarm_r']]+WM[:,[bi[b] for b in BN if b.startswith('hand_r')]].sum(1);aR=armw(WM,'_r')
tl=np.array([fr_(i,'_r','lowerarm','hand') if la[i]>.3 and V[i,0]<0 else -1 for i in range(len(V))]);tu=np.array([fr_(i,'_r','upperarm','lowerarm') if V[i,0]<0 and aR[i]>.5 else -1 for i in range(len(V))])
fs=[i for i in BF if all(aR[j]>.55 and tl[j]<1.02 for j in F[i]) and max(tu[j] for j in F[i])>.12]
ids,ff=sub(fs);bn=BV[ids];A=adjac(len(ids),ff);v=V[ids];w=wsm(WM[ids],A,2);t=tl[ids]
v=lap(v,A,np.full(len(v),.5),5)+bn*(.0105+.004*np.exp(-((t-.80)/.12)**2)-.005*SS(.93,1.,t))[:,None]
w0,h0=jp(rig['lowerarm_r']['head']),jp(rig['hand_r']['head']);ad_=U(h0-w0)
add('sleeve',v,ff,[Tt[FT[i]]*26 for i in fs],w,'sleeve',grow=.0,wr=.0050,sub=2,cut=[(tuple(w0+(h0-w0)*.955),tuple(ad_))],cuff=(w0+(h0-w0)*.955,ad_))
W_ok=armw(WM)<.3
tf=[i for i in BF if all(-.19<V[j,0]<.10 and nj[1]-.2<V[j,1]<nj[1]+.09 and W_ok[j] for j in F[i])];ids,ff=sub(tf)
add('collar',V[ids]+BV[ids]*(.0035+.0065*SS(nj[1]-.075,nj[1]-.03,V[ids,1]))[:,None],ff,[Tt[FT[i]]*26 for i in tf],WM[ids],'sleeve',cut=[((.034,0,0),(1,0,0))],neck=1)
# ---------- trousers: left leg ends under the thigh ring
v,f,uv,w=cloth('packs/pants01/clothes/cortu_cargo_pants','cargo_pants.obj','cortu_cargo_pants.mhclo')
PV,PF=v.copy(),f
# side pocket of the trousers as a real flap: outline read from the pack's own UV picture
def uv3(U_):
    for q,t in zip(f,uv):
        if v[q,0].mean()>-.02:continue
        for a in range(1,len(q)-1):
            T3=np.array([t[0],t[a],t[a+1]]);m=np.c_[T3,np.ones(3)].T
            if abs(np.linalg.det(m))<1e-9:continue
            b_=np.linalg.solve(m,[U_[0],U_[1],1])
            if b_.min()>-1e-6:return b_@v[[q[0],q[a],q[a+1]]]
A0,B0=jp(rig['thigh_r']['head']),jp(rig['calf_r']['head']);rs=limb_samp(v,[q for q in f if v[q,0].mean()<-.01],A0,B0,(-1,0,0),(0,0,1),.1,1.,rmax=.2,sig=(1.2,1.5))
dl=U(B0-A0);e0=U(np.array([-1.,0,0])+dl*dl[0]);e1=np.cross(dl,e0);e1=e1 if e1[2]>0 else -e1;PK=(.434,.536,1-.344,1-.514);tA=[]
for u_ in PK[:2]:
    for v_ in PK[2:]:r=uv3((u_,v_))-A0;tA.append(((r@dl)/np.linalg.norm(B0-A0),np.degrees(np.arctan2(r@e1,r@e0))))
tA=np.array(tA);print('pocket',tA.round(2).tolist());t0_,t1_=tA[[0,2],0].mean(),tA[[1,3],0].mean();a0_,a1_=tA[:2,1].mean(),tA[2:,1].mean();PQ=Mach(LQ);sw=a0_>a1_
if sw:a0_,a1_=a1_,a0_
fl_=t0_+(t1_-t0_)*.34
PQ.plate(rs,[(t0_+.01,a0_,a1_),(t1_,a0_,a1_)],'thigh_r',off=.013,th=.017,bev=.004,crown=.004,mat='pants',name='p0',res=1.3);PQ.plate(rs,[(t0_,a0_-2,a1_+2),(fl_,a0_-2,a1_+2)],'thigh_r',off=.0185,th=.008,bev=.003,crown=.002,mat='pants',name='p1',res=1.3)
for q,(y0,y1) in zip(PQ.parts,((0,1),(0,.34))):
    uu=[np.c_[(PK[1]+(PK[0]-PK[1])*x[:,0]) if sw else (PK[0]+(PK[1]-PK[0])*x[:,0]),PK[2]+(PK[3]-PK[2])*(y0+(y1-y0)*x[:,1])] for x in q['uv'][1]];ww=np.zeros((len(q['v']),len(BN)));ww[:,bi['thigh_r']]=1;add('pocket',q['v'],q['f'],uu,ww,'pants',cn=q['n'],nodec=1)
add('pants',v,f,uv,w,'pants',grow=.002,sub=(1,1,2,2)[LQ],leg=1,wr=0)
v,f,uv,w=cloth(*SHOE)
# the pack's sock is dropped on the machine foot
A=adjac(len(v),f);lab=-np.ones(len(v),int);nl=0
for i in range(len(v)):
    if lab[i]<0:
        st=[i];lab[i]=nl
        while st:
            for j in A[st.pop()]:
                if lab[j]<0:lab[j]=nl;st.append(j)
        nl+=1
if LOD=='ultra':
    for l in range(nl):p=v[lab==l];print('shoe part',l,len(p),p.min(0).round(3),p.max(0).round(3)) if p[:,0].mean()>0 and len(p)>60 else 0
sock=[l for l in range(nl) if v[lab==l][:,1].max()>.17];kf=[i for i,q in enumerate(f) if not(lab[q[0]] in sock and v[q,0].mean()>0 and v[q,1].max()>.118)]
add('shoes',v,[f[i] for i in kf],[uv[i] for i in kf],w,'shoe')
# ---------- hand (human, right)
hb=[bi[b] for b in BN if any(b.startswith(x) for x in('hand','thumb','index','middle','ring','pinky'))];hw=WM[:,hb].sum(1)
hf=[i for i in BF if all(V[j,0]<0 and(hw[j]>.5 or (la[j]>.4 and tl[j]>.80)) for j in F[i])]
def crop(t): return np.c_[(t[:,0]-.34)/.42,(t[:,1])/.21]
ids,ff=sub(hf);huv=[crop(Tt[FT[i]]) for i in hf]
_t=cv2.imread('tex/hand.png').astype('f4');_wm=np.zeros(_t.shape[:2],'f4');_hm=np.zeros(_t.shape[:2],'u1');_sz=np.array([_t.shape[1],_t.shape[0]])
for i,u in zip(hf,huv):
    p_=(np.c_[u[:,0],1-u[:,1]]*_sz).round().astype(np.int32);w_=1-np.clip((np.mean([fr_(j,'_r','lowerarm','hand') for j in F[i]])-.97)/.16,0,1);cv2.fillConvexPoly(_hm,p_,1)
    if w_>0:cv2.fillConvexPoly(_wm,p_,float(w_));cv2.polylines(_wm,[p_],True,float(w_),9)
_ref=np.median(_t[(_hm>0)&(_wm==0)],0);_wm=np.clip(cv2.GaussianBlur(_wm,(0,0),5)*1.15,0,1)[...,None];cv2.imwrite(f'tex/hand_{LOD}.png',_t*(1-_wm)+_ref*_wm)
_iy,_ix=np.unravel_index(np.argmax(cv2.GaussianBlur(_wm[...,0],(0,0),12)),_wm.shape[:2]);_pt=np.array([(_ix+.5)/_sz[0],1-(_iy+.5)/_sz[1]])
for i_,q_ in enumerate(huv):
    if q_.min()<0 or q_.max()>1:huv[i_]=np.tile(_pt,(len(q_),1))+(q_-q_.mean(0))*.02
add('hands',V[ids],ff,huv,WM[ids],'hand')
# ---------- machine undersuit
hdw=WM[:,bi['head']];tt=np.array([fr_(i,'_l','thigh','calf') if V[i,0]>0 else 0 for i in range(len(V))]);lw=WM[:,[bi[b] for b in('thigh_l','calf_l','foot_l','ball_l')]].sum(1)
uf=[i for i in BF if all(hdw[j]<.35 and V[j,0]>(.010 if V[j,1]>nj[1]-.10 else -.004) and V[j,1]>.085 and (V[j,1]>1.01 or tt[j]>.2 and lw[j]>.6 or armw_[j]>.5) for j in F[i])] if (armw_:=armw(WM)) is not None else 0
ids,ff=sub(uf);fg=WM[ids][:,[bi[b] for b in BN if '_0' in b and b.endswith('_l') and b[:4]!='neck']].sum(1)
add('under',V[ids]-BV[ids]*((.0075,.0065,.0045,.0035)[LQ]*(1-.85*fg))[:,None],ff,[Tt[FT[i]]*13 for i in uf],WM[ids],'under')
# ---------- head
hT=[[a for a in q if a>=0] for q in D['T'][D['mat']<=1]];hM=D['mat'][D['mat']<=1];v0=D['v'].astype(float);yv=v0[:,1]
t=SS(-12,-5.5,yv);u=SS(-17,-12.5,yv);hw_=np.zeros((len(v0),len(BN)));hw_[:,bi['head']]=t;hw_[:,bi['neck_01']]=(1-t)*u;hw_[:,bi['spine_03']]=(1-t)*(1-u)
cut=lambda p:p[...,1]-(nj[1]-.028)-(-.55*(p[...,2]-nj[2]))
ang=np.degrees(np.arctan2(Vs[:,0],Vs[:,2]-ZC))
earL=EAR&(Vs[:,0]>0)
def machine(q):
    c=Vs[q].mean(0);a=np.degrees(np.arctan2(c[0],c[2]-ZC));return c[0]>0 if c[1]<-9.0 else c[1]<8.6 and seam(c[1])+(4.,3.2,2.2,2.2)[LQ]<a<178.5
fa=[i for i in range(len(hF)) if cut(hy[hF[i]]).max()>-.045 and max(hF[i])<11248 and not earL[hF[i]].all()]
mc=[machine(hF[i]) for i in fa];ids=np.unique(np.concatenate([hF[i] for i in fa]));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids));ids_h=ids
# skin and machine side do not share vertices; the machine side sits deeper so that no level pokes through the plates
nH=nm(hy[:11248],[q for q in hF if max(q)<11248]);im=np.unique(np.concatenate([hF[i] for i,m in zip(fa,mc) if m]));ip=np.unique(np.concatenate([hF[i] for i,m in zip(fa,mc) if not m]));r1=-np.ones(len(v0),int);r2=r1.copy();r1[ip]=np.arange(len(ip));r2[im]=len(ip)+np.arange(len(im));ids_h=np.r_[ip,im];sink=(.0045,.0035,.0015,.0008)[LQ]*SS(-13,-9,Vs[im,1])
add('head',np.vstack([hy[ip],hy[im]-nH[im]*sink[:,None]]),[list((r2 if m else r1)[hF[i]]) for i,m in zip(fa,mc)],[(np.c_[ang[hF[i]]/360*8,Vs[hF[i],1]/8] if m else D['vt'][hT[i]]-[hM[i],0]) for i,m in zip(fa,mc)],hw_[ids_h],['face','back','under'],mi=[2 if m else int(hM[i]) for i,m in zip(fa,mc)])
hd=np.zeros(len(BN));hd[bi['head']]=1
# ---------- hair
Vh=Vs[:11248];hq=[q for q in hF if max(q)<11248];hN=nm(Vh,hq);nb=adjac(11248,hq)
h=SS(-.25,.6,hairfield(v0[:11248],-.1));a_=ang[:11248];y_=Vh[:,1];h[EAR[:11248]]=0
lim=np.interp(a_,[0,3,40,74,78,112,125,180],[-99,8.7,8.9,8.0,6.6,6.0,4.6,3.6]);h=np.where((a_>1)&(y_<lim),0,h)
for _ in range(3):h=np.array([.4*h[i]+.6*h[nb[i]].mean() if len(nb[i]) else h[i] for i in range(11248)])
h[EAR[:11248]]=0;top=SS(3.,10.5,y_);ln=(.25+.75*SS(-4.5,2,y_))*(.55+.75*top)*SS(.3,.95,h)
tr=np.array([[q[0],q[a],q[a+1]] for q in hq if h[q].mean()>(.4 if y_[q].mean()>4 else .8) for a in range(1,len(q)-1)])
bd=S['band']
def under_band(p,k=.0):                                    # press hair flat where the blindfold runs
    a=np.degrees(np.arctan2(p[:,0],p[:,2]-ZC))%360;m,hh=band_mid(a);o=p.copy()
    for i in np.where((np.abs(p[:,1]-m)<hh*1.05+k))[0]:
        rr=np.hypot(p[i,0],p[i,2]-ZC);R=bd.r(p[i,1],a[i])/hs+BO(a[i])-.10
        if rr>R:o[i,0]*=R/rr;o[i,2]=ZC+(p[i,2]-ZC)*R/rr
    return o
BO=lambda a:.16+.34*SS(55,95,abs((a+180)%360-180))
cq=[q for q in hq if h[q].mean()>(.6 if y_[q].mean()>4 or LQ==0 else .97)];ids=np.unique(np.concatenate(cq));re=-np.ones(11248,int);re[ids]=np.arange(len(ids));no=noise3(Vh[ids],1.1,3,2)
cv=Vh[ids]+hN[ids]*(ln[ids]*SS(.62,1,h[ids])*(.52+.26*no)+.03)[:,None]
def suv(q):
    p=Vh[q]-[0,4,0];x=np.c_[np.arctan2(p[:,0],p[:,2])*3,p[:,1]*.32];x[:,0]-=np.round((x[:,0]-x[0,0])/(6*np.pi))*6*np.pi;return x
add('cap',H(under_band(cv)),[list(re[q]) for q in cq],[suv(q) for q in cq],np.tile(hd,(len(ids),1)),'cap')
n=CF['cards'];cz=Vh[tr].mean(1);A=np.linalg.norm(np.cross(Vh[tr[:,1]]-Vh[tr[:,0]],Vh[tr[:,2]]-Vh[tr[:,0]]),axis=1)*(.5+h[tr].mean(1))*(1+.9*SS(4.5,7.5,cz[:,2])*SS(6,8.5,cz[:,1]))*(.8+.2*SS(2,7,cz[:,1]))
pk=rng.choice(len(tr),n,p=A/A.sum());b=rng.dirichlet([1,1,1],n);B=lambda a:(a[tr[pk]]*b.reshape(n,3,*([1]*(a.ndim-1)))).sum(1)
p=B(Vh);N=B(hN);N/=np.linalg.norm(N,axis=1,keepdims=True);SG=(2,2,3,4)[LQ];tp=SS(4.5,10,p[:,1]);fr=SS(3.5,8.5,p[:,2])*tp;bk=1-SS(-6,0,p[:,2])
cl=np.stack([noise3(p,.42,40+i*9,2) for i in range(3)],1);L=(1.2+3.6*tp-.4*bk*(1-tp)+.3*fr)*rng.uniform(.7,1.2,n)*(1+.45*cl[:,2]);L*=.42+.58*SS(-4.8,3.5,p[:,1])
fl=np.stack([np.sign(p[:,0])*.12*(1-tp)+tp*(-.55+.5*p[:,0]*.12),-(1-tp)*1.-.1*fr,tp*(.75-.5*bk)-.22*(1-tp)],1);fl+=cl*(.35+1.1*tp)[:,None]+rng.randn(n,3)*(.10+.16*tp)[:,None]
fl-=N*(fl*N).sum(1,keepdims=True);fl/=np.linalg.norm(fl,axis=1,keepdims=True);lift=.18+.62*tp+.45*tp*cl[:,1];lift=np.maximum(lift,.1)*(.4+.6*SS(-4.5,3,p[:,1]))
kt=cKDTree(Vh);size=(3500/n)**.42;wd=rng.uniform(.75,1.25,n)*size*(.75+.35*tp);d=fl+N*lift[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True);P0=p+N*(.05+.3*rng.rand(n)*(.4+.6*tp))[:,None]-d*.25;rows=[P0];x=P0
for i in range(SG):
    x=x+d*(L/SG)[:,None];_,ii=kt.query(x);nn_=hN[ii];sd=((x-Vh[ii])*nn_).sum(1);want=.22+.35*tp+.12*i;x=x+nn_*np.maximum(want*(.35+.65*SS(-4.5,1,p[:,1]))-sd,0)[:,None]
    _,ii=kt.query(x);nn_=hN[ii];sd=((x-Vh[ii])*nn_).sum(1);x=x-nn_*np.maximum(sd-(.45+1.9*tp+.15*i),0)[:,None];x=under_band(x);rows.append(x);d=d*.75+np.array([0,-1,0])*(.22+.2*fr)[:,None]*(i+1)/SG*1.4-nn_*.12*(1-fr)[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True)
rl=rng.uniform(-.5,.5,n)[:,None];tx=np.cross(fl,N);tx/=np.linalg.norm(tx,axis=1,keepdims=True);tx=tx*np.cos(rl)+N*np.sin(rl)
vv=np.stack([q for i,x in enumerate(rows) for q in(x-tx*wd[:,None]*(.5-.08*i),x+tx*wd[:,None]*(.5-.08*i))],1).reshape(-1,3)
ti=np.where((tp>.35)&(rng.rand(n)<(.4 if LQ>1 else .2)),3,rng.randint(0,3,n));u0=(ti%2)*.5;w0_=(ti//2)*.5;K=2*(SG+1);fs_=[];uvc=[]
for i in range(n):
    for j in range(SG):o=K*i+2*j;fs_.append([o,o+1,o+3,o+2]);a0,b0=w0_[i]+.004+.488*j/SG,w0_[i]+.004+.488*(j+1)/SG;uvc.append(np.array([[u0[i]+.08,a0],[u0[i]+.42,a0],[u0[i]+.42,b0],[u0[i]+.08,b0]]))
cnn=np.repeat(N,K,0)+np.repeat(tx,K,0)*np.tile([-.35,.35],n*(SG+1))[:,None];cnn/=np.linalg.norm(cnn,axis=1,keepdims=True)
add('hair',H(vv),fs_,uvc,np.tile(hd,(K*n,1)),'hair',cn=cnn,nodec=1)
# ---------- blindfold and tails
na,nv=(28,48,84,120)[LQ],(4,5,8,11)[LQ];bv=[];bf=[];bu=[];rgF=np.random.RandomState(4);fold=[(rgF.uniform(.2,.8),rgF.uniform(0,360),rgF.uniform(50,120),rgF.uniform(.5,1)) for _ in range(9)]
for i in range(na):
    a=i*360/na;m,hh=band_mid(a);pinch=1-.45*np.exp(-(((a-180))/16)**2)
    for j in range(nv+1):
        s_=j/nv*2-1;y=m+s_*hh*pinch;r=bd.r(y,a)+hs*(BO(a)+sum(.085*k*np.exp(-(((j/nv-c0-.0012*(((a-ac+180)%360)-180))/.075)**2)-((((a-ac+180)%360)-180)/wd_)**2) for c0,ac,wd_,k in fold)+.05*np.sin(a*.21+s_*2)-.10*(abs(s_)>.99));d_=bd.dr(y,a);bv.append(bd.org(y)+d_*r)
for i in range(na):
    for j in range(nv):i2=(i+1)%na;bf.append([i*(nv+1)+j,i2*(nv+1)+j,i2*(nv+1)+j+1,i*(nv+1)+j+1]);bu.append(np.array([[i/na*7,j/nv*.55],[(i+1)/na*7,j/nv*.55],[(i+1)/na*7,(j+1)/nv*.55],[i/na*7,(j+1)/nv*.55]]))
# rolled edges
o=len(bv)
for i in range(na):
    for j in(0,nv):p_=bv[i*(nv+1)+j];d_=bd.dr(0,i*360/na);bv.append(p_-d_*.0042)
for i in range(na):
    i2=(i+1)%na
    bf.append([o+2*i,o+2*i2,i2*(nv+1),i*(nv+1)]);bf.append([i*(nv+1)+nv,i2*(nv+1)+nv,o+2*i2+1,o+2*i+1]);bu+=[np.zeros((4,2))+[[0,0],[.1,0],[.1,.02],[0,.02]]]*2
add('band',bv,bf,bu,np.tile(hd,(len(bv),1)),'band',nodec=1)
kn=bd.P(2.75,180)+np.array([0,.004,-.006])
def blob(c,r,n1,n2,sd):
    v=[];f=[];u=[]
    for i in range(n2+1):
        for j in range(n1):a,b_=j/n1*2*np.pi,i/n2*np.pi;v.append(c+np.array(r)*[np.sin(b_)*np.cos(a),np.cos(b_),np.sin(b_)*np.sin(a)]*(1+.12*np.sin(3*a+sd+2*b_)))
    for i in range(n2):
        for j in range(n1):f.append([i*n1+j,i*n1+(j+1)%n1,(i+1)*n1+(j+1)%n1,(i+1)*n1+j]);u.append(np.array([[j/n1,i/n2*.4],[(j+1)/n1,i/n2*.4],[(j+1)/n1,(i+1)/n2*.4],[j/n1,(i+1)/n2*.4]]))
    return v,f,u
v,f,u=blob(kn,(.017,.014,.011),(6,8,12,16)[LQ],(4,6,8,10)[LQ],.4);add('knot',v,f,u,np.tile(hd,(len(v),1)),'band',nodec=1)
ns,nw=(8,14,26,36)[LQ],(1,2,4,6)[LQ]
for sg,Lt,sp in((1,.50,.085),(-1,.42,.05)):
    v=[];f=[];u=[];W_=[];c=kn+np.array([sg*.010,-.004,-.002]);dr=U([sg*.75,-.25,-.75])
    for i in range(ns+1):
        s_=i/ns;y=c[1];wd_=.018+.030*SS(0,.22,s_);tw=sg*(.35+.5*np.sin(s_*5.2+(sg>0)));wa=np.array([np.cos(tw),0,np.sin(tw)]);nb_=U(np.cross(wa,dr))
        for j in range(nw+1):
            q=j/nw*2-1;e=c+wa*q*wd_*.5+nb_*(.0045*np.sin(q*4+s_*7+sg)*SS(0,.2,s_));
            if i==ns:e=e+dr*(.012*q*sg)
            v.append(e);wh=np.clip((y-1.60)/.10,0,1);ws=np.clip((1.62-y)/.12,0,1);ww=np.zeros(len(BN));ww[bi['head']]=wh;ww[bi['spine_03']]=ws*(1-wh);ww[bi['neck_01']]=max(0,1-ww.sum());W_.append(ww)
        zb=-.118-.035*SS(1.62,1.45,y)*0-.03;tg=U(np.array([sg*sp*(1.3+1.2*np.sin(s_*4)),-1,(-.155-.05*s_-.02*np.sin(s_*6+sg)-c[2])*7*Lt]));dr=U(dr*.72+tg*.28 if s_<.3 else dr*.6+tg*.4);c=c+dr*Lt/ns
    for i in range(ns):
        for j in range(nw):a=i*(nw+1)+j;f.append([a,a+1,a+nw+2,a+nw+1]);u.append(np.array([[i/ns*Lt*9,j/nw*.35],[i/ns*Lt*9,(j+1)/nw*.35],[(i+1)/ns*Lt*9,(j+1)/nw*.35],[(i+1)/ns*Lt*9,j/nw*.35]]))
    add('tail',v,f,u,np.array(W_),'band2',nodec=1)
# ---------- machine parts, one object per material
for mt in('plate','strip','spill','lens','lensd','cable'):
    ps=[q for q in M_.parts if q['mat']==mt];v=[];f=[];u=[];cn=[];w=[];o=0
    for q in ps:
        m=len(q['v']);v.append(q['v']);cn.append(q['n']);f+=[[a+o for a in x] for x in q['f']];o+=m
        u+=[M_.uv(q['uv'][0],x) for x in q['uv'][1]];ww=np.zeros((m,len(BN)))
        if isinstance(q['bone'],str):ww[:,bi[q['bone']]]=1
        else:
            for i,x in enumerate(q['bone']):
                for b_,k in x.items():ww[i,bi[b_]]+=k
        w.append(ww)
    if o:add(mt+'s',np.vstack(v),f,u,np.vstack(w),mt,cn=np.vstack(cn),nodec=1)
# ================= blender
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
C=lambda p:np.c_[p[:,0],-p[:,2],p[:,1]];C1=lambda p:Vector((p[0],-p[2],p[1]))
os.makedirs(f'tx_{LOD}',exist_ok=True)
def img(n,sz,nc=False):
    a=cv2.imread(f'tex/{n}.png',-1)
    if a.shape[0]>sz:a=cv2.resize(a,(int(a.shape[1]*sz/a.shape[0]),sz),interpolation=cv2.INTER_AREA)
    p=os.path.abspath(f'tx_{LOD}/{n}.png');cv2.imwrite(p,a);i=bpy.data.images.load(p)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def mk(n,col=None,nr=None,rough=.8,metal=0,rgb=(1,1,1),ns=1.,alpha=False,orm=None,sz=1024,em=None,emt=None,es=1.,spec=.5,cull=False,nsz=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];I=b.inputs;I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Base Color'].default_value=(*rgb,1);I['Specular IOR Level'].default_value=spec
    if col:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=img(col,sz);nt.links.new(t.outputs[0],I['Base Color'])
        if alpha:q=nt.nodes.new('ShaderNodeMath');q.operation='GREATER_THAN';q.inputs[1].default_value=.35;nt.links.new(t.outputs[1],q.inputs[0]);nt.links.new(q.outputs[0],I['Alpha'])
    if nr and LOD!='low':t=nt.nodes.new('ShaderNodeTexImage');t.image=img(nr,nsz or sz,True);k=nt.nodes.new('ShaderNodeNormalMap');k.inputs[0].default_value=ns;nt.links.new(t.outputs[0],k.inputs[1]);nt.links.new(k.outputs[0],I['Normal'])
    if orm:t=nt.nodes.new('ShaderNodeTexImage');t.image=img(orm,sz//2,True);k=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(t.outputs[0],k.inputs[0]);nt.links.new(k.outputs[1],I['Roughness']);nt.links.new(k.outputs[2],I['Metallic'])
    if em:I['Emission Color'].default_value=(*em,1);I['Emission Strength'].default_value=es
    if emt:t=nt.nodes.new('ShaderNodeTexImage');t.image=img(emt,64);nt.links.new(t.outputs[0],I['Emission Color'])
    m.use_backface_culling=cull;return m
if not os.path.exists('tex/plate.png') or LOD=='ultra':M_.paint('tex')
ct=CF['ct'];M=dict(face=mk('face','face','face_n',.6,sz=CF['tex'],nsz=CF['tex']//2,ns=.8,cull=True),back=mk('back','back',None,.6,sz=(256,512,1024,1024)[LQ],cull=True),under=mk('undersuit','under','under_n',.62,sz=512,spec=.4),hand=mk('hands',f'hand_{LOD}',None,.55,sz=ct,cull=True),
 hair=mk('hair','hair',None,.55,alpha=True,sz=ct,spec=.3),cap=mk('cap','cap','cap_n',.9,sz=512,ns=.8,spec=.25),tee=mk('tee','tee','tee_n',.95,sz=512,ns=.4,spec=.25),sleeve=mk('sleeve','sleeve','tee_n',.95,sz=512,ns=.4,spec=.25),pants=mk('pants','pants','pants_n',.88,sz=ct,spec=.3),shoe=mk('shoes','shoe',None,.6,sz=ct),
 band=mk('blindfold','band','band_n',.85,sz=512,ns=.7,spec=.3,cull=True),band2=mk('blindfold_tails','band','band_n',.85,sz=512,ns=.7,spec=.3),plate=mk('plate','plate','plate_n',.45,.75,orm='plate_r',sz=CF['pl'],cull=True),strip=mk('strip',rgb=(.01,.05,.06),rough=.4,em=(.0,.49,1.),es=1.12,cull=True),spill=mk('strip_spill',rgb=(.004,.03,.045),rough=.5,em=(1,1,1),emt='spill',es=1.),lensd=mk('eye_ring',rgb=(.05,0,0),rough=.08,em=(.045,0,0),es=1.),lens=mk('eye',rgb=(.3,0,0),rough=.10,em=(1.,.0,.0),es=.9,cull=True),cable=mk('cable',rgb=(.018,.019,.021),rough=.5,cull=True))
ad=bpy.data.armatures.new('Rig');ao=bpy.data.objects.new('Rig',ad);sc.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
for b in BN:
    e=ad.edit_bones.new(b);hh_,tt_=jp(rig[b]['head']),jp(rig[b]['tail'])
    if b=='Root':hh_,tt_=np.zeros(3),np.array([0,0,.15])
    e.head=C(hh_[None])[0];e.tail=C(tt_[None])[0];e.roll=rig[b]['roll']
    if (e.tail-e.head).length<.005:e.tail=e.head+Vector((0,0,.03))
for b in BN:
    if rig[b]['parent'] and rig[b]['parent'] in bi:ad.edit_bones[b].parent=ad.edit_bones[rig[b]['parent']]
bpy.ops.object.mode_set(mode='OBJECT')
import bmesh
obs=[];tot=0
CO=lambda ob:np.array([x.co for x in ob.data.vertices]);NO=lambda ob:np.array([x.normal for x in ob.data.vertices])
def put(ob,co):ob.data.vertices.foreach_set('co',co.astype('f4').ravel());ob.data.update()
C_i=lambda p:np.c_[p[:,0],p[:,2],-p[:,1]]
for q in parts:
    v=C(q['v']);me=bpy.data.meshes.new(q['n']);me.from_pydata(v.tolist(),[],q['f']);ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',np.concatenate(q['uv']).astype('f4').ravel())
    for m in(q['mat'] if isinstance(q['mat'],list) else [q['mat']]):me.materials.append(M[m])
    if 'mi' in q:me.polygons.foreach_set('material_index',q['mi'])
    ob=bpy.data.objects.new(q['n'],me);sc.collection.objects.link(ob);w=q['w']
    for i,b in enumerate(BN):
        ix=np.where(w[:,i]>.01)[0]
        if len(ix):
            vg=ob.vertex_groups.new(name=b)
            for x in ix:vg.add([int(x)],float(w[x,i]),'REPLACE')
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update()
    if 'cn' in q:me.normals_split_custom_set_from_vertices(C(np.asarray(q['cn'])).tolist())
    bpy.context.view_layer.objects.active=ob
    def ap(t,**k):
        x=ob.modifiers.new('m',t)
        for a,c in k.items():setattr(x,a,c)
        bpy.ops.object.modifier_apply(modifier=x.name)
    if q.get('sub'):
        L_=min(q['sub'],(0,1,2,2)[LQ]) if q['n']!='pants' else q['sub']
        if L_:ap('SUBSURF',levels=L_,render_levels=L_)
    if q['n'] in('tee','sleeve') and LQ:
        co=CO(ob);nn=NO(ob);p=C_i(co);z1=noise3(p*[1.,.75,1.],11.,5.,2);rd=1-np.abs(z1)*2.3;amp=q['wr']
        if q['n']=='sleeve':                              # folds gather at the elbow and the wrist
            A0,E0,W0=[jp(rig[b]['head']) for b in('upperarm_r','lowerarm_r','hand_r')];te=np.linalg.norm(p-E0,axis=1);tw=np.linalg.norm(p-W0,axis=1);k=.45+1.*np.exp(-(te/.07)**2)+.7*np.exp(-(tw/.07)**2);s_=np.where((p-E0)@U(W0-E0)>0,(p-E0)@U(W0-E0),-(p-E0)@U(A0-E0));th_=np.arctan2((p-E0)@[0,0,1],(p-E0)@U([1,.3,0]));rd=.8*rd*k+.42*k*np.sin(s_*150+1.7*np.sin(th_+s_*9)+6*noise3(p,8.,2.,2))*(.55+.45*np.sin(th_*1.+2.2+s_*14))
        else:
            pull=np.clip((p[:,1]-1.02)/.45,0,1);dg=np.sin((p[:,0]*.7-p[:,1]*.75)*70+4*noise3(p,5.,8.,2));rd=rd+.55*dg*(1-SS(-.06,0,p[:,0]))*np.clip((p[:,0]+.26)/.05,0,1)
        put(ob,co+nn*(q['grow']+amp*rd)[:,None])
    elif q.get('grow'):put(ob,CO(ob)+NO(ob)*q['grow'])
    if q.get('pull'):p=C_i(CO(ob));put(ob,C(torso_pull(p,SS(-.075,.004,p[:,0])*(1-SS(1.46,1.54,p[:,1])),.0055)))
    if q['n']=='tee':                                      # never closer than 9 mm to the body
        from mathutils.bvhtree import BVHTree
        bt=BVHTree.FromPolygons(V.tolist(),[F[i] for i in BF]);p=C_i(CO(ob));k=SS(.03,-.03,p[:,0])*.0045;pbt=BVHTree.FromPolygons(PV.tolist(),PF)
        for i in range(len(p)):
            c_,n_,_,d_=bt.find_nearest(Vector(p[i]))
            sd=(Vector(p[i])-c_).dot(n_)
            if sd<.0055+k[i]:p[i]+=np.array(n_)*(.0055+k[i]-sd)
            if p[i][1]<1.14 and p[i][0]<.03:              # hang over the waistband
                c_,n_,_,d_=pbt.find_nearest(Vector(p[i]));o_=np.array([c_.x,0,c_.z]);o_=U(o_);sd=(p[i]-np.array(c_))@o_
                if sd<.0075:p[i]+=o_*(.0075-sd)
        put(ob,C(p))
    if q.get('leg'):
        th=S['th'];p=C_i(CO(ob));p=torso_pull(p,SS(-.03,.03,p[:,0])*SS(1.0,1.03,p[:,1]),.0065);A0,B0=jp(rig['thigh_l']['head']),jp(rig['calf_l']['head']);dl=U(B0-A0);e0=U(np.array([1,0,0])-dl*dl[0]);e1=np.cross(dl,e0);e1=e1 if e1[2]>0 else -e1;t=(p-A0)@dl/np.linalg.norm(B0-A0);wL=np.where(p[:,0]>.01,SS(.14,.27,t),0)
        for i in np.where((wL>0)&(t<.6))[0]:
            r=p[i]-A0-dl*((p[i]-A0)@dl);an=np.degrees(np.arctan2(r@e1,r@e0));g=th.P(t[i],an);g=g+U(r)*.0075;p[i]=p[i]*(1-wL[i])+g*wL[i]
        put(ob,C(p));q['cut']=[(tuple(A0+(B0-A0)*.305),tuple(dl))];q['only']=lambda f_:f_.calc_center_median().x>.0
    if 'cut' in q:
        bm=bmesh.new();bm.from_mesh(me)
        for co,no in q['cut']:
            fs=[x for x in bm.faces if 'only' not in q or q['only'](x)];ge=set(fs)|{e for x in fs for e in x.edges}|{y for x in fs for y in x.verts};bmesh.ops.bisect_plane(bm,geom=list(ge),plane_co=C1(co),plane_no=C1(no),clear_outer=True)
        if q.get('neck'):
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=C1((0,nj[1]-.028+.026,nj[2])),plane_no=Vector((0,-.55,1)).normalized(),clear_outer=True);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=C1((0,nj[1]-.028-.032,nj[2])),plane_no=Vector((0,-.55,1)).normalized(),clear_inner=True);hp=hy[:11248];hp=hp[(hp[:,1]<nj[1]+.08)];kt=cKDTree(hp)
            for x in bm.verts:
                q_=np.array([x.co.x,x.co.z,-x.co.y]);t=float(np.clip(1+(cut(q_)-.026)/.05,0,1))
                if t>0:
                    d_,i_=kt.query(q_,k=5);wz=1/(d_+1e-4);z_=(hp[i_]*wz[:,None]).sum(0)/wz.sum();o_=U((q_-[0,0,nj[2]+.01])*[1,0,1]);z_=z_+o_*.0045
                    if d_[0]<.05:x.co.x=x.co.x*(1-t)+z_[0]*t;x.co.y=x.co.y*(1-t)-z_[2]*t
        bm.to_mesh(me);bm.free();me.update()
    if q['n'] in('tee','collar'):                             # stay outside the neck
        hp=hy[:11248];kt=cKDTree(hp);hn=nm(hp,hq);m0=.0075 if q['n']=='tee' else .0035;p=C_i(CO(ob))
        for _ in range(2):
            d_,j_=kt.query(p,k=3);n_=hn[j_].mean(1);sd=((p-hp[j_].mean(1))*n_).sum(1);m_=m0-.0055*SS(-.02,.012,p[:,0]) if q['n']=='tee' else np.full(len(p),m0);k_=(d_[:,0]<.03)&(sd<m_)&(sd>-.045)&(p[:,1]>1.42);p[k_]+=n_[k_]*(m_-sd)[k_][:,None]
        put(ob,C(p))
    r=dict(tee=(.5,.28,.28,.65),sleeve=(.55,.28,.27,.42),pants=(.7,1,.55,1),shoes=(.09,.18,.4,.6),hands=(.30,.42,.7,1),under=(.13,.26,.52,1),collar=(.5,.7,1,1),cap=(.2,.25,.4,1),head=(CF['head'],)*4).get(q['n'],(1,)*4)[LQ]
    if q['n']=='head' and LQ<2:
        vg=ob.vertex_groups.new(name='dec');V_=Vs[ids_h];kp=np.clip(.45*(V_[:,2]>1.5)+.7*np.exp(-(V_[:,0]/3.6)**2-((V_[:,1]+2.5)/1.8)**2)*(V_[:,2]>3)+.6*(V_[:,0]<-6.6)*(np.abs(V_[:,1]-1)<4)*(V_[:,2]>-2.5)-.5*(ang[ids_h]>25)-.4*(V_[:,1]>9),0,.85)
        for i_,k_ in enumerate(kp):vg.add([i_],float(1-k_),'REPLACE')
        ap('DECIMATE',ratio=r,vertex_group='dec',vertex_group_factor=.6);ob.vertex_groups.remove(ob.vertex_groups['dec']);r=1
    if r<1 and not q.get('nodec'):ap('DECIMATE',ratio=r)
    if q['n'] in('tee','sleeve','collar','pants') and LQ>1:ap('SOLIDIFY',thickness=.0022,offset=-1.,use_rim=True,use_rim_only=True)
    tr_=sum(len(x.vertices)-2 for x in ob.data.polygons);tot+=tr_;print('  ',q['n'],tr_)
    ob.parent=ao;x=ob.modifiers.new('arm','ARMATURE');x.object=ao;obs.append(ob)
for n in('band','tail'):
    o=[x for x in bpy.data.objects if x.type=='MESH' and x.name.split('.')[0] in((n,'knot') if n=='band' else(n,))]
    if len(o)>1:
        bpy.ops.object.select_all(action='DESELECT')
        for x in o:x.select_set(True)
        bpy.context.view_layer.objects.active=o[0];bpy.ops.object.join()
print(LOD,'TRIS',tot)
# ---------- idle (same as the roster)
exec(open('idle.py').read())
