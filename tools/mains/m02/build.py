import os,sys
LOD=sys.argv[1];os.environ['LOD']=LOD
exec(open('base.py').read())
import pickle,cv2,bmesh
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter1d as gf
from armuv import *
from dbg import tri
CF={'ultra':dict(head=.80,cards=2300,tex=2048,ct=2048,small=512,arm=.245,robe=.58,pants=.21,skirt=.30,feet=.12,trim=1,seg=1,teeth=.55),
    'high':dict(head=.38,cards=1150,tex=2048,ct=2048,small=512,arm=.135,robe=.32,pants=.12,skirt=.17,feet=.07,trim=.55,seg=1,teeth=.3),
    'medium':dict(head=.155,cards=600,tex=1024,ct=1024,small=256,arm=.30,robe=.13,pants=.055,skirt=.07,feet=.035,trim=.34,seg=0,teeth=.22),
    'low':dict(head=.065,cards=330,tex=512,ct=512,small=128,arm=.15,robe=.072,pants=.024,skirt=.035,feet=.02,trim=.22,seg=0,teeth=.12)}[LOD]
rng=np.random.RandomState(7);nzv=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
S0=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
SH=.022                                                       # sandal sole thickness
V[:,1]+=SH
for j_ in joint:joint[j_]=joint[j_]+np.array([0,SH,0])
YS=1.055+SH;nj=joint['joint-neck']
def noise3(p,f,sd,o=3):
    from mathutils import noise
    return np.array([noise.fractal(Vector(x*f+sd),1.2,2.,o) for x in p])
EB=[f'{b}2_{s}' for s in 'lr' for b in('upperarm','lowerarm','hand')];BN2=BN+EB;NB_=len(BN2);bi2={b:i for i,b in enumerate(BN2)}
WM2=np.c_[WM,np.zeros((len(V),6))]
parts=[]
def add(n,v,f,uv,w,mat,**k):
    w=np.asarray(w,float)
    if w.shape[1]<NB_:w=np.c_[w,np.zeros((len(w),NB_-w.shape[1]))]
    parts.append(dict(n=n,v=np.asarray(v,float),f=f,uv=uv,w=w/np.maximum(w.sum(1,keepdims=True),1e-9),mat=mat,**k))
def ident(a,b=None):                                          # blender <-> y-up
    return np.c_[a[:,0],-a[:,2],a[:,1]]
C=ident
# ================= arms (first pair in place, second pair = same mesh with a relaxed claw, rigid fingers)
fing=[b for b in BN if b.startswith(('thumb','index','middle','ring','pinky'))]
def posed_fingers():
    """curl the fingers of the bind pose with plain skinning; returns new V"""
    out=V.copy()
    for sd,s in((1,'l'),(-1,'r')):
        P_=lambda n:RT(n+'_'+s);wr=P_('hand');kn=nzv(P_('index_01')-P_('pinky_01'));ax=nzv(P_('middle_01')-wr);kn=nzv(kn-(kn@ax)*ax);pn=np.cross(ax,kn);pn*=-np.sign(pn[1])      # palm faces down in the bind pose
        def Rm(axis,a):return np.array(Matrix.Rotation(a,3,Vector(axis)))
        sg=1 if Rm(kn,.3)@ax@pn>0 else -1
        G_={b:(np.eye(3),np.zeros(3)) for b in BN}
        for fi_,(fg,cu) in enumerate((('index',(.24,.36,.24)),('middle',(.31,.42,.28)),('ring',(.38,.46,.30)),('pinky',(.44,.46,.30)),('thumb',(.10,.15,.18)))):
            M_,t_=np.eye(3),np.zeros(3)
            for j,c in zip(('01','02','03'),cu):
                h_=P_(f'{fg}_{j}');axis=kn if fg!='thumb' else nzv(np.cross(nzv(P_('thumb_03')-P_('thumb_01')),pn)*1.)
                sg_=sg if fg!='thumb' else (1 if Rm(axis,.3)@nzv(P_('thumb_03')-P_('thumb_01'))@pn>0 else -1)
                sp=Rm(pn,(.05,.01,-.02,-.05,0)[fi_]*(1 if np.cross(pn,ax)@kn>0 else -1)) if j=='01' else np.eye(3)
                r=sp@Rm(axis,sg_*c);hh=M_@h_+t_;M2=M_@r;M_,t_=M2,hh-M2@h_;G_[f'{fg}_{j}_{s}']=(M_,t_)
        ix=np.where((WM[:,[bi[b] for b in fing if b.endswith('_'+s)]].sum(1)>1e-4))[0]
        o=np.zeros((len(ix),3))
        for b in BN:
            w=WM[ix,bi[b]]
            if w.max()>0:M_,t_=G_[b];o+=w[:,None]*(V[ix]@M_.T+t_)
        out[ix]=o
    return out
VP=posed_fingers()
hb=[bi[b] for b in BN if b.startswith(('hand','thumb','index','middle','ring','pinky'))];hw=WM[:,hb].sum(1);la=WM[:,[bi['lowerarm_l'],bi['lowerarm_r']]].sum(1)
def dwr(i):
    s='l' if V[i,0]>0 else 'r';a,b=RT('lowerarm_'+s),RT('hand_'+s);return ((V[i]-a)@(b-a))/((b-a)@(b-a))
PI,PAD=440,36
for pair in(0,1):
    for sd,s in((1,'l'),(-1,'r')):
        fs=armfaces(sd,.10) if pair==0 else [i for i in armfaces(sd,.14) if all(AWt[j]>.36 for j in F[i]) or V[F[i],1].mean()<RT('upperarm_l')[1]-.075];ids=np.unique(np.concatenate([F[i] for i in fs]));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids))
        w=la[ids]+hw[ids];u,sm,_=armparam(V[ids],w,sd,V,joint,bi,RT);u_all=dict(zip(ids,u));s_all=dict(zip(ids,sm));k=pair*2+(sd<0);uv=[]
        for i in fs:
            if all(hw[j]>.5 for j in F[i]) or min(dwr(j) for j in F[i])>.985:
                t=handcrop(Tt[FT[i]])
                uv.append(np.c_[t[:,0],t[:,1]*.5])
            else:
                a=np.array([u_all[j] for j in F[i]]);a=np.where(a-a[0]>.5,a-1,np.where(a-a[0]<-.5,a+1,a));a-=np.floor(a.mean())
                y=(np.array([s_all[j] for j in F[i]])-S0A)/(S1A-S0A);uv.append(np.c_[(k*512+PAD+np.clip(a,-.08,1.08)*PI)/2048,1-np.clip(y,.002,.998)*.5])
        if pair==0:vv,ww=V[ids],WM2[ids]
        else:
            vv=to2(VP[ids],sd);g=WM[ids];ww=np.zeros((len(ids),NB_));ww[:,bi2['upperarm2_'+s]]=g[:,bi['upperarm_'+s]];ww[:,bi2['lowerarm2_'+s]]=g[:,bi['lowerarm_'+s]];ww[:,bi2['hand2_'+s]]=g[:,hb].sum(1);ww[:,bi['spine_03']]=np.maximum(0,1-ww.sum(1))
        add('arms',vv,[list(re[F[i]]) for i in fs],uv,ww,'hand',ratio=CF['arm'],sub=CF['seg'],ao=1)
# weights for anything worn on the torso: nearest skin, the lower arms' own weights included
bt=np.array([i for i in bodyv if WM[i,armb].sum()<.9]);a2p=[];a2w=[]
for q,sd in zip(parts[2:4],(1,-1)):
    k_=np.linalg.norm(q['v']-to2(RT('upperarm_l' if sd>0 else 'upperarm_r'),sd),axis=1)<.13;a2p.append(q['v'][k_]);a2w.append(q['w'][k_])
src_p=np.vstack([V[bt]]+a2p);src_w=np.vstack([WM2[bt]]+a2w);kt_t=cKDTree(src_p)
def adjm(n,f):
    from scipy.sparse import coo_matrix,diags
    e=np.array([(q[a-1],q[a]) for q in f for a in range(len(q))]);e=np.vstack([e,e[:,::-1]]);m=coo_matrix((np.ones(len(e)),e.T),shape=(n,n)).tocsr();m.data[:]=1;return diags(1/np.maximum(np.asarray(m.sum(1)).ravel(),1))@m
def wfrom(v,k=8,kt=kt_t,sw=src_w,f=None,it=0):
    d,i=kt.query(v,k=k);g=1/(d+.004);w=(sw[i]*g[...,None]).sum(1)/g.sum(1)[:,None]
    if it:
        M=adjm(len(v),f)
        for _ in range(it):w=.5*w+.5*(M@w)
    return w
# ================= robe
r=np.load('s_robe.npz');v=r['v']+[0,SH,0];f=[[int(x) for x in q if x>=0] for q in r['f']];v+=nm(v,f)*.002
rbv=v;rbf=f;rbn=nm(v,f);bvR=BVHTree.FromPolygons(v.tolist(),f);wR=wfrom(v,10,f=f,it=26);ktR=cKDTree(v)
def triuv(v,f,n,sc):
    o=[]
    for q in f:
        a=np.abs(n[q].mean(0));p=v[q]
        o.append((p[:,[0,1]] if a[2]>=max(a[0],a[1]*.8) else p[:,[2,1]] if a[0]>=a[1] else p[:,[0,2]])*sc)
    return o
from collections import defaultdict
def bloops(f):
    de=set((q[k-1],q[k]) for q in f for k in range(len(q)));nx={a:b for a,b in de if (b,a) not in de};L=[];sn=set()
    for a in nx:
        if a in sn:continue
        l=[a];sn.add(a);c=nx[a]
        while c in nx and c not in sn:l.append(c);sn.add(c);c=nx[c]
        if len(l)>12:L.append(l)
    return L
LL=bloops(f);cen=[v[l].mean(0) for l in LL];neckL=LL[int(np.argmax([c[1] for c in cen]))];holes=[l for l,c in zip(LL,cen) if abs(c[0])>.05];print('loops',[(len(l),c.round(2).tolist()) for l,c in zip(LL,cen)])
def smooth_path(p,n,it=6,closed=False):
    p=np.asarray(p,float);
    for _ in range(it):p=(.5*p+.25*(np.roll(p,1,0)+np.roll(p,-1,0))) if closed else np.vstack([p[:1],.5*p[1:-1]+.25*(p[:-2]+p[2:]),p[-1:]])
    q=np.vstack([p,p[:1]]) if closed else p;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.linspace(0,s[-1],n+(1 if closed else 0));o=np.stack([np.interp(t,s,q[:,k]) for k in range(3)],1);return (o[:-1] if closed else o),s[-1]
def sweep(path,nrmv,width,prof,closed=False,uvs=14,shift=0.):
    """flat band along a path. prof = list of (across -1..1, height m); returns v,f,uv"""
    n=len(path);tg=nzv(np.roll(path,-1,0)-np.roll(path,1,0));
    if not closed:tg[0]=nzv(path[1]-path[0]);tg[-1]=nzv(path[-1]-path[-2])
    nr=nzv(nrmv-(nrmv*tg).sum(1)[:,None]*tg);bn=np.cross(nr,tg);width=np.broadcast_to(width,(n,));m=len(prof)
    v=np.stack([path+bn*((a+shift)*width/2)[:,None]+nr*h for a,h in prof],1).reshape(-1,3);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))];f=[];uv=[];pa=np.r_[0,np.cumsum([np.hypot((prof[k+1][0]-prof[k][0])*np.mean(width)/2,prof[k+1][1]-prof[k][1]) for k in range(m-1)])]
    for i in range(n if closed else n-1):
        j=(i+1)%n;s1=s[i+1] if i+1<n else s[i]+np.linalg.norm(path[0]-path[-1])
        for k in range(m-1):f.append([i*m+k,j*m+k,j*m+k+1,i*m+k+1]);uv.append(np.array([[s[i],pa[k]],[s1,pa[k]],[s1,pa[k+1]],[s[i],pa[k+1]]])*uvs)
    if not closed:
        for i in(0,n-1):q=[i*m+k for k in range(m)];q=q if i else q[::-1];f.append(q);uv.append(np.c_[np.linspace(0,.1,m),np.zeros(m)])
    return v,f,uv
def flipchk(v,f,ref):                                             # make faces look away from ref
    n=nm(v,f);d=((v-ref)*n).sum();return f if d>0 else [q[::-1] for q in f]
TR=lambda n:max(6,int(n*CF['trim']))
RND=[(-1,0),(-.92,.0035),(-.5,.0055),(0,.006),(.5,.0055),(.92,.0035),(1,0)] if CF['trim']>.5 else [(-1,0),(-.8,.0045),(.8,.0045),(1,0)]
# ---- cross-over lines, as x(y) on the front
nl=v[neckL];zc=nj[2]+.012
def side_pt(sd):
    q=nl[(nl[:,0]*sd>0)];return q[np.argmax(q[:,0]*sd-(np.abs(q[:,2]-zc)>.03)*9)]
pL,pR=side_pt(1),side_pt(-1);YB=YS+.018;print('neck sides',pL,pR)
def front_line(p0,xe,n=40):
    t=np.linspace(0,1,n);y=p0[1]+(YB-p0[1])*t;x=p0[0]+(xe-p0[0])*(t**.92);x=x+np.sign(p0[0])*.012*np.sin(np.pi*t);return x,y
def on_front(x,y,off=0.):
    o=[]
    for a,b in zip(x,y):
        h=bvR.ray_cast(Vector((a,b,1.)),Vector((0,0,-1.)));o.append([a,b,(h[0].z if h[0] is not None else np.nan)+off])
    o=np.array(o);z=o[:,2];k=np.isfinite(z);o[:,2]=np.interp(np.arange(len(z)),np.where(k)[0],z[k]);return o
ncn=np.array([0,nl[:,2].mean()]);nan_=np.arctan2(nl[:,0],nl[:,2]-ncn[1]);_o=np.argsort(nan_);_g=np.linspace(-np.pi,np.pi,181)[:-1]
_rr=np.interp(_g,nan_[_o],np.hypot(nl[:,0],nl[:,2]-ncn[1])[_o],period=2*np.pi);_hh=np.interp(_g,nan_[_o],nl[_o,1],period=2*np.pi);_rr=gf(_rr,3,mode='wrap');_hh=gf(_hh,3,mode='wrap')
def back_arc(p0,sd):                                             # smooth neck line, from just past the nape to the side
    t=np.linspace(np.pi*1.10,np.arctan2(abs(p0[0]),p0[2]-ncn[1]),40);r_=np.interp(t*sd,_g,_rr,period=2*np.pi);return np.c_[sd*r_*np.sin(t),np.interp(t*sd,_g,_hh,period=2*np.pi),ncn[1]+r_*np.cos(t)]
def lapel(sd,inset,xe):
    p0=(pL if sd>0 else pR).copy();x,y=front_line(p0,xe);arc=back_arc(p0,sd)
    fr=on_front(x,y);k0=np.argmax(y<p0[1]-.055)
    # blend from the shoulder down on to the chest
    a=arc[-1];m=fr[k0];seg_=np.linspace(0,1,12)[1:-1,None];mid=a*(1-seg_)+m*seg_;mid[:,2]+=.030*np.sin(np.pi*seg_[:,0]**.8);mid[:,1]+=.012*np.sin(np.pi*seg_[:,0])
    out=[]
    for q in mid:
        h=bvR.find_nearest(Vector(q));out.append(np.array(h[0]) if h[3]<.05 else q)
    p=np.vstack([arc,np.array(out),fr[k0:]]);return p
def band(sd,xe,width,lift,shift,mat,n):
    lift+=dict(ultra=0,high=0,medium=.0025,low=.005)[LOD]
    p,L=smooth_path(lapel(sd,0,xe),n,10);nn=np.array([np.array(bvR.find_nearest(Vector(q))[1]) for q in p])
    for _ in range(8):nn[1:-1]=.5*nn[1:-1]+.25*(nn[:-2]+nn[2:])
    # rest the band on the cloth: both edges and the middle must clear it
    nn=nzv(nn);p=p+nn*lift;vv,ff,uu=sweep(p,nn,width,RND,shift=shift*sd)
    for i,q in enumerate(vv):
        h=bvR.find_nearest(Vector(q));sd_=(q-np.array(h[0]))@np.array(h[1])
        if h[3]<.03 and sd_<lift*.6 and np.linalg.norm(q-np.array(h[0]))<.03:vv[i]=q+np.array(h[1])*(lift*.6-sd_)
    hh=np.tile([x[1] for x in RND],n)
    for i,q in enumerate(vv):                                        # and no edge may float off the shoulders
        h=bvR.find_nearest(Vector(q));k=np.array(h[0]);sd_=(q-k)@np.array(h[1]);mx=lift+hh[i]+.003
        if h[3]<.07 and sd_>mx and np.linalg.norm(q-k-np.array(h[1])*sd_)<.006:vv[i]=q-np.array(h[1])*(sd_-mx)
    m=len(RND);G=vv.reshape(n,m,3)
    G[2:-2]=.25*G[1:-3]+.5*G[2:-2]+.25*G[3:-1];vv=G.reshape(-1,3);w_=wfrom(vv,6,ktR,wR);w_=gf(w_.reshape(n,m,-1),n/26,axis=0,mode='nearest').reshape(n*m,-1)
    ff=flipchk(vv,ff,np.array([0,1.3,.0]));add(mat[1],vv,ff,uu,w_,mat[0],ao=1,edge=np.vstack([G[:,0],G[:,-1]]),er=.006)
XE=.128
band(-1,XE,.044,.003,.55,('black','lapel'),TR(64));band(1,-XE,.044,.0075,.55,('black','lapel'),TR(64))
band(-1,XE,.022,.0015,-1.15,('ivory','inner'),TR(56));band(1,-XE,.022,.003,-1.15,('ivory','inner'),TR(56))
def xl(sd,y):
    x,yy=front_line(pL if sd>0 else pR,-XE*sd);return np.interp(-y,-yy,x)
fm=[]
for q in f:
    c=v[q].mean(0);inV=c[2]>nj[2]+.01 and rbn[q].mean(0)[2]>.1 and xl(-1,c[1])<c[0]<xl(1,c[1]);fm.append(int(inV))
add('robe',v,f,triuv(v,f,rbn,6),wR,['robe','ivory'],mi=fm,ratio=CF['robe'],ao=1,hin=1,edge=np.vstack([v[l] for l in holes]),er=.018)
# ---- dark lining behind the armholes, so nothing shows through when an arm drops
Cg=np.load('g_col.npz');gv=Cg['v']+[0,SH,0];gf_=Cg['f'];gn=nm(gv,gf_);hp_=np.vstack([v[l] for l in holes]);dg=cKDTree(hp_).query(gv)[0]
A1=RT('upperarm_l');ax_=nzv(RT('lowerarm_l')-A1);gm=np.c_[np.abs(gv[:,0]),gv[:,1:]];A2=to2(A1,1);t1=(gm-A1)@ax_;t2=(gm-A2)@ax_;up_=gm[:,1]>.5*(A1[1]+A2[1])-.55*(gm[:,0]-.17)
ok_=(dg<.10)&(gm[:,0]>.06)&np.where(up_,t1<.040,t2<.065);lf_=[q for q in gf_ if ok_[q].all()]
from scipy.sparse import coo_matrix as _cm;from scipy.sparse.csgraph import connected_components as _cc
_e=np.array([(q[a-1],q[a]) for q in lf_ for a in range(len(q))]);_l=_cc(_cm((np.ones(len(_e)),_e.T),shape=(len(gv),)*2))[1];_n=np.bincount(_l[_e[:,0]],minlength=_l.max()+1);lf_=[q for q in lf_ if _n[_l[q[0]]]>800]
ids=np.unique(np.concatenate(lf_));re=-np.ones(len(gv),int);re[ids]=np.arange(len(ids))
lv=gv[ids]-gn[ids]*.004;lf_=[list(re[q]) for q in lf_]
tg_=np.where(up_,t1,t2)[ids];g_=S0(-.005,.04,tg_)[:,None];lw_=wfrom(lv,8,ktR,wR)*(1-g_)+wfrom(lv,6)*g_;add('lining',lv,lf_,triuv(lv,lf_,gn[ids],7),lw_,'black',ratio=CF['robe']*.6,ao=1)
# ---- armhole bindings
for l in holes:
    p,L=smooth_path(v[l],TR(54),4,True);c=p.mean(0);nn=nzv(p-c);j=ktR.query(p)[1];nn=nzv(nn*1.+rbn[j]*.55)
    vv,ff,uu=sweep(p+nn*.0025,nn,.017,RND if CF['trim']>.5 else [(-1,-.002),(0,.004),(1,-.002)],True);ff=flipchk(vv,ff,c);add('trim',vv,ff,uu,wfrom(vv,6,ktR,wR),'black',ao=1)
# ================= trousers
pv,pf,pu=pickle.load(open('s_pants.pkl','rb'));TOPP=1.075;hem=.088;lo_=pv[:,1].min();t=np.clip((.88-pv[:,1])/(.88-lo_),0,1);pv=pv.copy();pv[:,1]=np.where(pv[:,1]<.88,.88-(.88-hem)*t,pv[:,1]);pv[:,1]+=SH
lw=[bi['foot_l'],bi['foot_r'],bi['ball_l'],bi['ball_r']];lb=np.array([i for i in bodyv if WM[i,armb].sum()<.05 and V[i,1]<1.15]);LWm=WM2[lb].copy()
for a,b in(('foot_l','calf_l'),('foot_r','calf_r'),('ball_l','calf_l'),('ball_r','calf_r')):LWm[:,bi[b]]+=LWm[:,bi[a]];LWm[:,bi[a]]=0
wP=wfrom(pv,20,cKDTree(V[lb]),LWm,pf,40);uvp=[]
for t,right in pu:
    a=np.clip(t[:,0],0,1.0);uvp.append(np.c_[(a+right)*.5*.998+.0005,t[:,1]])
add('pants',pv,pf,uvp,wP,'pants',ratio=CF['pants'],ao=1,hin=1)
# ================= skirt of the robe
q=np.load('s_skirt.npz');sv=q['v']+[0,SH,0];sf=[list(map(int,x)) for x in q['f']];sn=nm(sv,sf)
if ((sv-[0,0,.02])*sn)[:,[0,2]].sum()<0:sf=[x[::-1] for x in sf];sn=-sn
NTs,NYs=int(q['NT']),int(q['NY']);
_r=np.random.RandomState(12);_t=np.abs(gf(_r.randn(NTs),1.1));_t=_t/_t.max()*.030+np.clip(gf(_r.randn(NTs),5),0,1)*.05                # torn, frayed hem
for _k in range(9):sv[(NYs-1-_k)*NTs+np.arange(NTs),1]+=_t*(1-_k/9)**1.3
ktP=cKDTree(pv);wS=wfrom(sv,12,ktP,wP,sf,20);G_=np.arange(NTs*NYs).reshape(NYs,NTs)
suv=[];gx=np.linspace(0,1.25,NTs);gy=np.linspace(0,.27,NYs)
for x in sf:suv.append(np.c_[gx[np.array(x)%NTs],-gy[np.array(x)//NTs]]*6)
add('skirt',sv,sf,suv,wS,'robe',ratio=CF['skirt'],ao=1,hin=1,edge=np.vstack([sv[-NTs:],sv[NTs-1::NTs]]),er=.022)
def edge(ix,w,n,closed=False):
    p,_=smooth_path(sv[ix],n,3);nn=sn[ix][np.linspace(0,len(ix)-1,n).round().astype(int)];vv,ff,uu=sweep(p+nn*.001,nn,w,[(-1,-.002),(-.8,.003),(.8,.003),(1,-.002)]);j=cKDTree(sv).query(vv)[1];ff=flipchk(vv,ff,np.array([0,.9,.02]));add('trim',vv,ff,uu,wS[j],'black',ao=1)
edge(G_[:,-1],.024,TR(30))
# ================= sash
al=[tuple(map(int,[0,0]))];bvS=BVHTree.FromPolygons(np.vstack([sv,rbv]).tolist(),sf+[[x+len(sv) for x in t] for t in rbf])
NA=TR(120);th=np.linspace(0,2*np.pi,NA,endpoint=False);ys_=np.linspace(-.050,.050,19 if CF['trim']>.5 else 7);cc=np.array([0,.02]);R_=np.zeros(NA)
for yy in np.linspace(-.05,.05,7):
    for i,a in enumerate(th):
        h=bvS.ray_cast(Vector((np.sin(a)*.6,YS+yy,cc[1]+np.cos(a)*.6)),Vector((-np.sin(a),0,-np.cos(a))))
        if h[0] is not None:R_[i]=max(R_[i],.6-h[3])
R_=gf(np.maximum(R_,gf(R_,4,mode='wrap')),1.5,mode='wrap')+.004;vv=[]
for yy in ys_:
    t=(yy+.05)/.1;wrap=np.abs(np.sin(np.pi*3*(t+.05*np.sin(th*2+1)))) if CF['trim']>.5 else np.full(NA,.6);r_=R_+.0065*wrap**.6*np.clip(min(t,1-t)*12,0,1)+.0018*np.sin(th*9+t*9);r_=np.where(min(t,1-t)<.01,R_-.006,r_);vv.append(np.c_[r_*np.sin(th),np.full(NA,YS+yy)+.004*np.sin(th*3+1),cc[1]+r_*np.cos(th)])
ny=len(ys_);sash_v=np.vstack(vv);ff=[[k*NA+i,k*NA+(i+1)%NA,(k+1)*NA+(i+1)%NA,(k+1)*NA+i] for k in range(ny-1) for i in range(NA)];uu=[np.array([[i,k*20/ny],[i+1,k*20/ny],[i+1,(k+1)*20/ny],[i,(k+1)*20/ny]])*[7./NA,.05] for k in range(ny-1) for i in range(NA)]
ff=flipchk(sash_v,ff,np.array([0,YS,.02]));wK=wfrom(sash_v,16,cKDTree(V[bt]),WM2[bt]);wK[:]=wK*.35+wK.mean(0)*.65;add('sash',sash_v,ff,uu,wK,'black',ao=1);wk1=wK[[int(NA*ny/2)]]
# ---- knot, stub loops and two hanging tails
KX=.030;kz=float(np.interp(KX,sash_v[:,0][(sash_v[:,2]>.05)][np.argsort(sash_v[:,0][(sash_v[:,2]>.05)])],sash_v[:,2][(sash_v[:,2]>.05)][np.argsort(sash_v[:,0][(sash_v[:,2]>.05)])]));K0=np.array([KX,YS,kz+.004])
def blob(c,ax,sz,nu,nv,crease=0,pw=.62):
    o=[];u=np.linspace(0,2*np.pi,nu,endpoint=False);w=np.linspace(-np.pi/2,np.pi/2,nv);sp=lambda x,p:np.sign(x)*np.abs(x)**p
    for b in w:
        for a in u:
            x,y,z=sp(np.cos(b),pw)*sp(np.cos(a),pw),sp(np.sin(b),pw),sp(np.cos(b),pw)*sp(np.sin(a),pw);k=1+crease*np.cos(x*7+y*4);o.append([x*sz[0]*k,y*sz[1]*k,z*sz[2]*k])
    o=np.array(o)@np.array(ax)+c;f=[[k*nu+i,k*nu+(i+1)%nu,(k+1)*nu+(i+1)%nu,(k+1)*nu+i] for k in range(nv-1) for i in range(nu)];return o,flipchk(o,f,np.array(c)),[np.array([[i/nu,k/nv],[(i+1)/nu,k/nv],[(i+1)/nu,(k+1)/nv],[i/nu,(k+1)/nv]])*[1.6,.8] for k in range(nv-1) for i in range(nu)]
def rot2(a):c,s=np.cos(a),np.sin(a);return [[c,s,0],[-s,c,0],[0,0,1]]
nu,nv=(28,16) if CF['trim']>.5 else(10,6)
o,f_,u_=blob(K0+[0,0,.012],rot2(.30),(.030,.037,.023),nu,nv,.045);add('sash',o,f_,u_,np.tile(wk1,(len(o),1)),'black',ao=1)
bvK=BVHTree.FromPolygons(np.vstack([sv,sash_v,pv]).tolist(),sf+[[x+len(sv) for x in t] for t in ff]+[[x+len(sv)+len(sash_v) for x in t] for t in pf])
def tail(x0,x1,L,w,sd,bow,n):
    t=np.linspace(0,1,n);x=x0+(x1-x0)*t**.8+.010*np.sin(t*5+sd)*t;y=YS-.012-L*t;z=[]
    for a,b in zip(x,y):
        z.append(max(bvK.ray_cast(Vector((a+e,b,1.)),Vector((0,0,-1.)))[0].z for e in(-.018,0,.018)))
    z=np.array(z);z=np.maximum(z,gf(z,1.5));z[0]=max(z[0],K0[2]);z=gf(z,1.2,mode='nearest')+.006+bow*np.sin(np.pi*np.minimum(1,t*1.5))+.004*np.sin(t*11+sd)*t;p=np.c_[x,y,z];nn=np.tile([0,.12,1.],(n,1))+np.c_[.55*np.sin(t*6+sd*2)*t,0*t,0*t]
    v,f,u=sweep(p,nzv(nn),w*(.62+.38*np.minimum(1,t*3)),[(-1,-.0015),(-.97,.0018),(-.35,.0035),(.35,.001),(.97,.0022),(1,-.0015),(0,-.003),(-1,-.0015)]);f=flipchk(v,f,p.mean(0)-[0,0,.0]);
    w_=np.zeros((len(v),NB_));tt=np.repeat(t,8);w_+=wk1*(1-tt)[:,None];j=ktP.query(v,k=8)[1];w_+=wP[j].mean(1)*tt[:,None];add('sash',v,f,u,w_,'black',ao=1)
tail(KX-.006,-.018,.42,.062,1.,.014,TR(34));tail(KX+.012,.088,.33,.060,2.6,.018,TR(30))
for sg_,ang in((1,.42),(-1,2.75)):                                        # short loops either side
    n=TR(16);t=np.linspace(0,1,n);a=t*2*np.pi;R0=np.array([np.cos(ang),np.sin(ang)*.55-.12]);d=.056*np.sin(t*np.pi)**.8;p=np.c_[K0[0]+R0[0]*d,K0[1]+R0[1]*d,K0[2]+.010+.013*np.cos(t*np.pi)*np.sin(t*np.pi)**.5]
    nn=np.gradient(p,axis=0);nn=np.c_[-nn[:,2]*R0[0],-nn[:,2]*R0[1],nn[:,0]*R0[0]+nn[:,1]*R0[1]];v_,f2_,u2_=sweep(p,nzv(nn),.046,[(-1,0),(-.9,.002),(.9,.002),(1,0),(.9,-.002),(-.9,-.002),(-1,0)]);add('sash',v_,f2_,u2_,np.tile(wk1,(len(v_),1)),'black',ao=1)
# ================= feet: black cloth tabi on flat sandals
exec(open('feet.py').read())
# ================= head, hair
exec(open('headpart.py').read())
exec(open('finish.py').read())
