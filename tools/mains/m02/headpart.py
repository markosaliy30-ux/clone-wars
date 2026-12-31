D=np.load('ict.npz');v0=D['v'].astype(float);En=list(D['En']);HZ=np.load('../emilio_head/head.npz')
Vs=HZ['neutral'].astype(float)
GRIN=dict(mouthSmile=1.08,mouthUpperUp=.50,mouthLowerDown=.30,mouthStretch=.85,mouthDimple=.55,jawOpen=.045,cheekSquint=.70,eyeSquint=.85,eyeBlink=.24,browDown=1.15,browInnerUp=-.10,browOuterUp=-.12)
GRIN={k+x:w for k,w in GRIN.items() for x in(('_L','_R') if k!='jawOpen' else('',))}
for k,x in GRIN.items():Vs=Vs+x*D['E'][En.index(k)]
_x,_y,_z=Vs.T;_g=np.exp(-((np.abs(_x)-1.5)/1.3)**2-((_y-5.4)/1.0)**2)*(_z>6)*(np.arange(len(Vs))<11248);Vs=Vs-np.c_[np.sign(_x)*.24*_g*np.minimum(1,np.abs(_x)),.16*_g,-.10*_g]      # brows drawn together
eL,eR=joint['joint-l-eye'],joint['joint-r-eye'];ey=(Vs[21451:22221].mean(0)+Vs[23021:23791].mean(0))/2
s=.01*1.08;off=(eL+eR)/2-ey*s;off[0]=0
H=lambda x:x*s+off
mat=D['mat'];Fq=D['F'];Tq=D['T'];hm=(mat<=1);hF=[[a for a in q if a>=0] for q in Fq[hm]];hT=[[a for a in q if a>=0] for q in Tq[hm]];hM=mat[hm];yv=v0[:,1];ss=S0
hw_=np.zeros((len(v0),NB_));t=ss(-12,-5.5,yv);u=ss(-17,-12.5,yv);hw_[:,bi['head']]=t;hw_[:,bi['neck_01']]=(1-t)*u;hw_[:,bi['spine_03']]=(1-t)*(1-u)
hy=H(Vs)
# neck base: blend on to the robe's own weights and stay inside the cloth
bvR2=bvR;d_,i_=ktR.query(hy[:14062]);
for i in range(9409+4700):
    if i>=len(hy) or yv[i]>-9.5 or i>=11248:continue
    h=bvR.find_nearest(Vector(hy[i]));q=np.array(h[0]);sg=(hy[i]-q)@np.array(h[1])
    if h[3]<.06 and sg>-.007:hy[i]=hy[i]-np.array(h[1])*(sg+.007)*S0(-9.5,-12.5,yv[i])
fa=[i for i in range(len(hF)) if min(yv[hF[i]])>-17.6];ids=np.unique(np.concatenate([hF[i] for i in fa]));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids));ids_h=ids
hy_ext=hy.copy()
add('head',hy[ids],[list(re[hF[i]]) for i in fa],[D['vt'][hT[i]]-[hM[i],0] for i in fa],hw_[ids],['face','back'],mi=[int(hM[i]) for i in fa])
hd=np.zeros(NB_);hd[bi['head']]=1
for a,b,sd in((21451,22221,1),(23021,23791,-1)):
    e=Vs[a:b];c=e.mean(0);fe=[[x-a for x in q if x>=0] for q in Fq[(mat==(4 if sd>0 else 6))]]
    if LOD in('medium','low'):
        fe=[];n1,n2=(14,8) if LOD=='medium' else (8,5);r=1.5;vv=[[0,0,r]]
        for i in range(1,n2):
            for j in range(n1):th=i/n2*1.9;p=j/n1*6.283;vv.append([r*np.sin(th)*np.cos(p),r*np.sin(th)*np.sin(p),r*np.cos(th)])
        for j in range(n1):fe.append([0,1+j,1+(j+1)%n1])
        for i in range(n2-2):
            for j in range(n1):a0=1+i*n1;fe.append([a0+j,a0+n1+j,a0+n1+(j+1)%n1,a0+(j+1)%n1])
        lo_,hi_=e.min(0),e.max(0);rr_=(hi_[0]-lo_[0])/2;cc=(lo_+hi_)/2;cc[2]=lo_[2]+rr_;e=np.array(vv)/1.5*rr_+cc
    gz=np.array([-.03*sd,.085,1]);gz/=np.linalg.norm(gz);d=nzv(e-c);rx=nzv(np.array([1,0,0])-gz*gz[0]);ry=np.cross(gz,rx)
    an=np.arccos(np.clip(d@gz,-1,1))/np.radians(70);n=np.hypot(d@rx,d@ry)+1e-9;uvv=np.c_[.5+.5*np.minimum(an,.99)*(d@rx)/n,.5+.5*np.minimum(an,.99)*(d@ry)/n]
    add('eye',H(e),fe,[uvv[q] for q in fe],np.tile(hd,(len(e),1)),'eye')
LCUT=lambda ax:np.where(ax>4.55,99,3.25)
if 0:                                                          # card lashes clump under the grin; the lash line is painted instead
    q_=[x[x>=0] for x in Fq[mat==11]];from scipy.sparse import coo_matrix as _cm;from scipy.sparse.csgraph import connected_components as _cc;e_=np.array([(a[i-1],a[i]) for a in q_ for i in range(len(a))]);l_=_cc(_cm((np.ones(len(e_)),e_.T),shape=(len(v0),)*2))[1]
    top_=[c for c in np.unique(l_[e_[:,0]]) if v0[l_==c,1].max()>3.8];use_=[top_[0],top_[1],top_[len(top_)//2],top_[len(top_)//2+1]];lf=(mat==11)&np.isin(l_[Fq[:,0]],use_);lF=[[a for a in q if a>=0] for q in Fq[lf]];lT=[D['vt'][[a for a in q if a>=0]]-[6,0] for q in Tq[lf]];ids=np.unique(np.concatenate(lF));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids))
    add('lash',H(Vs[ids]),[list(re[q]) for q in lF],lT,np.tile(hd,(len(ids),1)),'lash',ratio=.5 if LOD=='medium' else 1)
from teeth import teeth_part,TEETH_R
n_,tv_,tf_,tu_,tw_,tm_=teeth_part(D,Vs,H,hd,LOD,shift=(0,-.05,.10));add(n_,tv_,tf_,tu_,tw_,tm_,ratio=CF['teeth'])
# lower row
sel=(Fq[:,0]>=20079)&(Fq[:,0]<=20618);lf=[q[q>=0] for q in Fq[sel]]
if len(lf):
    ids=np.unique(np.concatenate(lf));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids));z1=Vs[ids,2].max();add('teeth',H(Vs[ids]+[0,.10,.05]),[list(re[q]) for q in lf],[np.c_[np.clip((z1-Vs[q,2])/3.2,.03,.99),np.full(len(q),.25)] for q in lf],np.tile(hd,(len(ids),1)),'teeth',ratio=CF['teeth'])
# ---- hair: short, dark, choppy, pushed back off the forehead, faded sides
nb=[set() for _ in range(11248)]
for q in hF:
    if max(q)<11248:
        for a in range(len(q)):nb[q[a]].add(q[a-1]);nb[q[a-1]].add(q[a])
ear=(np.arange(11248)>=6706)&(np.arange(11248)<=7440);h=ss(-.15,.75,HZ['hair'][:11248].astype(float))
for _ in range(3):h=np.array([.5*h[i]+.5*np.mean([h[j] for j in nb[i]]) if nb[i] else h[i] for i in range(11248)])
h[ear]=0;hF1=[q for q in hF if max(q)<11248];hN=nm(Vs[:11248],hF1);Y=Vs[:11248,1]
top=ss(5.5,10.5,Y);fade=ss(-1.5,6.5,Y)
tr=np.array([[q[0],q[a],q[a+1]] for q in hF1 if min(h[q])>.80 for a in range(1,len(q)-1)])
cq=[q for q in hF1 if min(h[q])>.70];ids=np.unique(np.concatenate(cq));re=-np.ones(11248,int);re[ids]=np.arange(len(ids))
no=noise3(Vs[ids],1.1,3,2);cv_=Vs[ids]+hN[ids]*(dict(ultra=0,high=0,medium=.14,low=.34)[LOD]*ss(.80,1,h[ids])+-.10+.17*ss(.72,.97,h[ids])+(.08*fade[ids]+.75*top[ids]*(.8+.3*no))*ss(.75,1,h[ids]))[:,None]
def suv(q):
    p=Vs[q]-[0,4,0];x=np.c_[np.arctan2(p[:,0],p[:,2])*3,p[:,1]*.32];x[:,0]-=np.round((x[:,0]-x[0,0])/(6*np.pi))*6*np.pi;return x
add('cap',H(cv_),[list(re[q]) for q in cq],[suv(q) for q in cq],np.tile(hd,(len(ids),1)),'cap',ratio=dict(ultra=.8,high=.4,medium=.25,low=.16)[LOD])
A=np.linalg.norm(np.cross(Vs[tr[:,1]]-Vs[tr[:,0]],Vs[tr[:,2]]-Vs[tr[:,0]]),axis=1)*(.4+h[tr].mean(1))*(.25+ss(1,8,Vs[tr].mean(1)[:,1])*1.3)
n=CF['cards'];pk=rng.choice(len(tr),n,p=A/A.sum());b=rng.dirichlet([1,1,1],n);B=lambda a:(a[tr[pk]]*b.reshape(n,3,*([1]*(a.ndim-1)))).sum(1)
p=B(Vs[:11248]);N=nzv(B(hN));SG=3 if LOD in('ultra','high') else 2;tp=ss(5.5,10,p[:,1]);fr=ss(1.,7.,p[:,2])*tp;fd=ss(-1.5,6.5,p[:,1]);edge_=1-ss(.82,1.,B(h))
# choppy clumps: every root follows the nearest of ~70 lock centres
nc=74;ci=rng.choice(n,nc,replace=False);cl=cKDTree(p[ci]).query(p)[1];cr=np.random.RandomState(4);cj=cr.randn(nc,3);cL=cr.uniform(.72,1.3,nc)
sd_=np.sign(p[:,0]+.2);fl=np.stack([p[:,0]*.055*tp+sd_*.05*(1-tp),-(1-tp)*1.+.20*fr,-tp*1.0-.30*(1-tp)],1)+cj[cl]*(.10+.24*tp)[:,None]+rng.randn(n,3)*(.06+.06*tp)[:,None]
fl=nzv(fl-N*(fl*N).sum(1,keepdims=True));L=(.55+.65*fd+2.5*tp+.55*fr)*cL[cl]*rng.uniform(.8,1.12,n)*(1-.45*edge_)
lift=.10+.16*fd+.42*tp+.38*fr;d=nzv(fl+N*lift[:,None]);size=(2700/n)**.45;wd=rng.uniform(.75,1.25,n)*size*(.62+.38*tp)*(1-.55*edge_)*(1-.35*(1-fd));kt=cKDTree(Vs[:11248])
P0=p+N*(.03+.25*rng.rand(n)*tp)[:,None]-d*.2;rows=[P0];x=P0
for i in range(SG):
    x=x+d*(L/SG)[:,None];dd_,ii=kt.query(x);nn_=hN[ii];sd=((x-Vs[ii])*nn_).sum(1);want=.08+.12*fd+.55*tp+.10*i*tp;x=x+nn_*np.maximum(want-sd,0)[:,None]*(dd_<6)[:,None]
    mx=.12+.22*fd+1.35*tp+.45*fr+.25*i*tp;x=x-nn_*np.maximum(sd-mx,0)[:,None];rows.append(x);d=nzv(d*.8-nn_*(.16*tp)[:,None]+fl*.25+np.array([0,.0,0]))
# pull lock tips together
for i in range(1,SG+1):
    k=i/SG
    for c in range(nc):
        m=cl==c
        if m.any():rows[i][m]+=(rows[i][m].mean(0)-rows[i][m])*(.30*k*tp[m])[:,None]
rl=rng.uniform(-.4,.4,n)[:,None];tx=nzv(np.cross(fl,N));tx=tx*np.cos(rl)+N*np.sin(rl)
vv=np.stack([q for i,x in enumerate(rows) for q in(x-tx*wd[:,None]*(.5-.09*i),x+tx*wd[:,None]*(.5-.09*i))],1).reshape(-1,3)
ti=np.where((tp>.5)&(rng.rand(n)<.35),3,rng.randint(0,3,n));u0=(ti%2)*.5;w0=(ti//2)*.5;K=2*(SG+1);fs_=[];uvc=[]
for i in range(n):
    for j in range(SG):
        o=K*i+2*j;fs_.append([o,o+1,o+3,o+2]);a_,b_=w0[i]+.004+.488*j/SG,w0[i]+.004+.488*(j+1)/SG;uvc.append(np.array([[u0[i]+.08,a_],[u0[i]+.42,a_],[u0[i]+.42,b_],[u0[i]+.08,b_]]))
cn=nzv(np.repeat(N,K,0)+np.repeat(tx,K,0)*np.tile([-.35,.35],n*(SG+1))[:,None]);add('hair',H(vv),fs_,uvc,np.tile(hd,(K*n,1)),'hair',cn=cn)
