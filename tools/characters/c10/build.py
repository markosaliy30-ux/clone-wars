import bpy,json,sys,os,numpy as np
from mathutils import Matrix,Vector,Quaternion
from scipy.spatial import cKDTree
LOD=sys.argv[1]
CF={'ultra':dict(head=.88,cloth=1.,cards=5200,cap=1,tex=2048,ct=1024,wr=1),
    'high':dict(head=.5,cloth=.7,cards=3000,cap=0,tex=2048,ct=1024,wr=1),
    'medium':dict(head=.2,cloth=.32,cards=1100,cap=0,tex=1024,ct=512,wr=0),
    'low':dict(head=.075,cloth=.13,cards=260,cap=0,tex=512,ct=256,wr=0)}[LOD]
PL=0
C4=False
NS=dict(ultra=225,high=136,medium=180,low=118)[LOD] if C4 else dict(ultra=900,high=620,medium=420,low=240)[LOD]
TR={'ultra': 0.5, 'high': 0.25}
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
targ('f_asian',.6);targ('f_caucasian',.4);targ('f_avg',1);targ('f_tall',.2)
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
        elif a[0].startswith('l_shear_'):
            ax='xyz'.index(a[0][-1]);sc[ax]=abs(V[int(a[1]),ax]-V[int(a[2]),ax])/abs(float(a[3])-float(a[4]))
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
v,f,uv,w=cloth(P+'shirts02/clothes/elvs_male_shirt_untucked_bd1','mens_shirt_untuck_elvbhp1f.obj','elvs_male_shirt_untucked_bd1.mhclo')

# drop loose bits (buttons) and remember where they were
par=list(range(len(v)))
def fd(i):
    while par[i]!=i:par[i]=par[par[i]];i=par[i]
    return i
for q in f:
    for a in q[1:]:par[fd(a)]=fd(q[0])
rt=np.array([fd(i) for i in range(len(v))]);u_,cnt=np.unique(rt,return_counts=True);BT=[v[rt==x].mean(0) for x,c_ in zip(u_,cnt) if c_<150];kp=np.isin(rt,u_[cnt>=150]);print('loose bits',len(BT))
if BT:
    re_=np.cumsum(kp)-1;kf=[i for i,q in enumerate(f) if kp[q[0]]];f=[[int(re_[a]) for a in f[i]] for i in kf];uv=[uv[i] for i in kf];vo=v[kp];v=v[kp];w=w[kp];BI=cKDTree(v).query(np.array(BT))[1]
nj=joint['joint-neck'];SS=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
adj=[set() for _ in v];ec={}
for q in f:
    for a in range(len(q)):
        adj[q[a]].add(q[a-1]);adj[q[a-1]].add(q[a]);k=tuple(sorted((q[a],q[a-1])));ec[k]=ec.get(k,0)+1
bd=np.zeros(len(v),bool)
for k,n in ec.items():
    if n==1:bd[list(k)]=1
adj=[np.array(list(x)) for x in adj]
aw=w[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand','clav'))]].sum(1);yy=v[:,1]/nj[1]
k_=(1-SS(.90,.98,yy))*(1-SS(.1,.5,aw))*(~bd)+.25*SS(.5,.9,aw)*(~bd)
for _ in range(24):v=v+(k_*.6)[:,None]*(np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)])-v)
tor=aw<.12;ys_=np.linspace(v[:,1].min(),nj[1]*.86,40);sg_=(ys_[1]-ys_[0])*1.2
for ax_,c0 in((0,0.),(2,float(v[tor,2].mean()))):
    Wd=[]
    for y0_ in ys_:
        kk=tor&(np.abs(v[:,1]-y0_)<sg_);
        Wd.append((np.percentile(np.abs(v[kk,ax_]-c0),97) if kk.sum()>5 else np.nan))
    Wd=np.array(Wd);Wd=np.interp(ys_,ys_[~np.isnan(Wd)],Wd[~np.isnan(Wd)]);line=np.interp(ys_,[ys_[0],ys_[8],ys_[-1]],[max(Wd[0],Wd[-1]*.97)]*1+[max(Wd[8],Wd[-1]*.98)]+[Wd[-1]]);env=np.maximum(Wd,line);env=np.convolve(np.pad(env,4,mode='edge'),np.ones(9)/9,'valid');fc=np.interp(v[:,1],ys_,env/Wd);v[:,ax_]=c0+(v[:,ax_]-c0)*(1+(fc-1)*(1-SS(.05,.4,aw))*(1-SS(.86,.92,yy))*(.9 if ax_==0 else .0))
lo=(1-SS(.72,.95,yy))*(1-SS(.1,.5,aw));cz=np.array([0,0,.01]);v=v+(v-cz)*np.array([.02,0,.02])*lo[:,None]
n_=nm(v,f);v=v+n_*(.004*lo+.005*SS(.5,.9,aw))[:,None]

if C4:
    rr_=np.hypot(v[:,0],v[:,2]-nj[2]);t_=(1-SS(.085,.15,rr_))*SS(nj[1]-.10,nj[1]-.02,v[:,1]);fr_=SS(-.02,.05,v[:,2]-nj[2]);v[:,1]-=t_*(.012+.030*fr_);v[:,0]*=1+.10*t_;v[:,2]+=.012*t_*fr_
hem=v[:,1].min();lw=(1-SS(hem+.0,hem+.16,v[:,1]))*(1-SS(.1,.5,aw));pass

pv,pf,_,_=cloth(P+'pants02/clothes/punkduck_male_classic_jeans','male-classic-jeans.obj','punkduck_male_classic_jeans.mhclo');pn=nm(pv,pf);SP_=[];SN_=[]
gg=[(a,b) for a in np.linspace(0,1,7) for b in np.linspace(0,1,7)]
for q in pf:
    if len(q)==4 and pv[q,1].max()>hem-.05:
        for a,b in gg:
            w4=np.array([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b]);SP_.append(w4@pv[q]);SN_.append(w4@pn[q])
SP_=np.array(SP_);SN_=np.array(SN_);SN_/=np.linalg.norm(SN_,axis=1,keepdims=True);pt_=cKDTree(SP_)
for _ in range(4):
    d_,i_=pt_.query(v);sd_=((v-SP_[i_])*SN_[i_]).sum(1);g_=(aw<.1)&(d_<.08)&(v[:,1]<hem+.2);push_=np.maximum(.022-sd_,0)*g_
    mv=SN_[i_]*push_[:,None];mv[:,1]=0;v=v+mv
    for _ in range(2):v[g_]=(.6*v+.4*np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)]))[g_]*[1,0,1]+v[g_]*[0,1,0]
print('top',v.min(0),v.max(0),len(v),'neck',nj);TV,TF,WTOP=v,f,w
add('top',v,f,uv,w,'top',grow=.002,wr=1)
v,f,uv,w=cloth(P+'pants02/clothes/punkduck_male_classic_jeans','male-classic-jeans.obj','punkduck_male_classic_jeans.mhclo');td_,ti0=cKDTree(TV).query(v);n0=nm(TV,TF);sd0=((v-TV[ti0])*n0[ti0]).sum(1);k0=v[:,1]>TV[:,1].min()-.01;pin=np.clip(sd0+.016,0,None)*SS(TV[:,1].min()-.015,TV[:,1].min()+.02,v[:,1])*k0*(np.abs(n0[ti0,1])<.8);v=v-n0[ti0]*pin[:,None];print('pants',len(v),v.min(0),v.max(0));add('pants',v,f,uv,w,'pants',grow=.004)
v,f,uv,w=cloth(P+'shoes02/clothes/culturalibre_sneakers','sneakers.obj','culturalibre_sneakers.mhclo');print('shoes',len(v),v.min(0));hm_=pv[:,1].min();kf=[i for i,q in enumerate(f) if v[q,1].max()<hm_+.022];f=[f[i] for i in kf];uv=[uv[i] for i in kf];add('shoes',v,f,uv,w,'shoe')
shoe_min=v[:,1].min()
# hands only
hb=[bi[b] for b in BN if any(b.startswith(x) for x in('hand','thumb','index','middle','ring','pinky'))]
hw=WM[:,hb].sum(1);la=WM[:,[bi['lowerarm_l'],bi['lowerarm_r']]].sum(1)
def dwr(i):
    s='l' if V[i,0]>0 else 'r';a,b=joint[f'joint-{s}-elbow'],joint[f'joint-{s}-hand'];return (V[i]-a)@(b-a)/((b-a)@(b-a))
hf=[i for i in np.where(G=='body')[0] if all(hw[j]>.5 or (la[j]>.4 and dwr(j)>.72) for j in F[i])]
def crop(t):
    u=np.c_[(t[:,0]-.34)/.42,(t[:,1])/.21]
    return u if ((u>0)&(u<1)).all() else np.full_like(u,0)+[.5,.06]
ids=np.unique(np.concatenate([F[i] for i in hf]));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids))
add('hands',V[ids],[list(re[F[i]]) for i in hf],[crop(Tt[FT[i]]) for i in hf],WM[ids],'hand')
# ---------- head
D=np.load('ict.npz');Q=np.load('ref.npz');Vs=Q['Vs'].astype(float);v0=D['v'].astype(float);hv=np.load('hv.npy')
En=list(D['En'])
for n_,x_ in(('eyeBlink_L',dict(ultra=.24,high=.25,medium=.35,low=.37)[LOD]),('eyeBlink_R',dict(ultra=.24,high=.25,medium=.35,low=.37)[LOD])):Vs=Vs+x_*D['E'][En.index(n_)]
EX=(6.9 if C4 else 7.3);ek=(np.arange(len(Vs))<11248)&(Vs[:,2]<1.)&(np.abs(Vs[:,0])>EX);Vs[ek,0]=np.sign(Vs[ek,0])*(EX+(np.abs(Vs[ek,0])-EX)*.4)
eL,eR=joint['joint-l-eye'],joint['joint-r-eye'];ey=(Vs[21451:22221].mean(0)+Vs[23021:23791].mean(0))/2
s=.0603/(Vs[21451:22221].mean(0)[0]-Vs[23021:23791].mean(0)[0]);print('scale',s);print('eye dist MH',eL[0]-eR[0]);off=(eL+eR)/2-ey*s;off[0]=0
def H(x): return x*s+off
mat=D['mat'];Fq=D['F'];Tq=D['T'];hm=(mat<=1)
hF=[[a for a in q if a>=0] for q in Fq[hm]];hT=[[a for a in q if a>=0] for q in Tq[hm]];hM=mat[hm]
yv=v0[:,1]
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
hw_=np.zeros((len(v0),len(BN)));t=ss(-12,-5.5,yv+.35*np.maximum(-v0[:,2],0)*0);u=ss(-17,-12.5,yv);hw_[:,bi['head']]=t;hw_[:,bi['neck_01']]=(1-t)*u;hw_[:,bi['spine_03']]=(1-t)*(1-u)
for mi,nme in((0,'face'),(1,'back')):
    ix=[i for i in range(len(hF)) if hM[i]==mi and min(yv[hF[i]])>-17.2]
    if mi==0:HFi=ix
hy=H(Vs);rn_=np.hypot(hy[:,0],hy[:,2]-nj[2]+.0);sk_=(np.arange(len(hy))<11248)&(hy[:,1]<nj[1]+.05);hy[:,1]-=sk_*np.clip(rn_-.062,0,None)*1.3*(1-SS(-.005,.05,hy[:,2]-nj[2]));from scipy.spatial import cKDTree as KT
tn=nm(TV,TF);rd_=TV-np.array([0,0,nj[2]]);rd_[:,1]=.0;up_=TV[:,1]>nj[1]-.09;inn=up_&((tn*rd_).sum(1)<0);tk0=np.where(~inn)[0];tk=KT(TV[tk0]);td,ti_=tk.query(hy);ti_=tk0[ti_];sd=((hy-TV[ti_])*tn[ti_]).sum(1)
near_=(td<.035)&(hy[:,1]<nj[1]-.005);push=near_&(sd>-.005);hy=hy-tn[ti_]*((sd+.005)*push)[:,None]*(1-SS(nj[1]-.03,nj[1]-.005,hy[:,1]))[:,None]
und=near_&(~bd[ti_]);Hh=hy
fa=[i for i in range(len(hF)) if not(und[hF[i]].all())]
if True or 1:fa=[i for i in range(len(hF)) if not(und[hF[i]].all() and hy[hF[i],1].max()<nj[1]-.05 and (np.abs(hy[hF[i],0]).min()>.07 or hy[hF[i],2].max()<nj[2]))]
ids=np.unique(np.concatenate([hF[i] for i in fa]));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids))
add('head',hy[ids],[list(re[hF[i]]) for i in fa],[D['vt'][hT[i]]-[hM[i],0] for i in fa],hw_[ids],['face','back'],mi=[int(hM[i]) for i in fa])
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
h=hv.copy();ear=(np.arange(len(v0))>=6706)&(np.arange(len(v0))<=7440);ear=ear|ear[Q['m']]
nape=-4.2
back=isb&(yv>nape)&~((v0[:,2]>-1.)&(yv<4));h=np.maximum(h,back)
h=np.where((yv>11.5),1,h);h[ear]=0;h[yv<nape-1]=0
h=h[:11248]
for _ in range(5):h=np.array([.4*h[i]+.6*np.mean([h[j] for j in nb[i]]) if nb[i] else h[i] for i in range(11248)])
h[ear[:11248]]=0
hN=nm(Vs[:11248],[q for q in hF if max(q)<11248])
ln=np.full(11248,1.);np.save('h.npy',h)
tr=[]
for q in hF:
    if max(q)<11248 and np.mean(h[q])>.4:
        for a in range(1,len(q)-1):tr.append([q[0],q[a],q[a+1]])
tr=np.array(tr)
# cap
cq=[q for q in hF if max(q)<11248 and np.mean(h[q])>.3];ids=np.unique(np.concatenate(cq));re=-np.ones(11248,int);re[ids]=np.arange(len(ids))
cv=Vs[ids]+hN[ids]*(-.13+(.13+(.32 if C4 else .42))*ss(.42,.97,h[ids])*ss(-.05,.7,np.abs(Vs[ids,0])+3*(Vs[ids,2]<0)))[:,None]
def sph(p):
    p=p-[0,4,0];return np.c_[np.arctan2(p[:,0],p[:,2])*3,p[:,1]*.32]
def suv(q):
    x=sph(Vs[q]);x[:,0]-=np.round((x[:,0]-x[0,0])/(6*np.pi))*6*np.pi;return x
add('cap',H(cv),[list(re[q]) for q in cq],[suv(q) for q in cq],np.tile(hd,(len(ids),1)),'cap',sub=0)
exec(open('strands.py').read())
exec(open('extras.py').read())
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
ct=CF['ct'];M=dict(face=mk('face','face','face_n',.52,sz=CF['tex'],ns=.8),back=mk('back','back',None,.6,sz=256),eye=mk('eye','eye',None,.08,sz=512),hair=mk('hair','hair',None,.9,alpha=True,sz=ct),cap=mk('cap','cap','cap_n',.98,sz=512,ns=.8),
 braid=mk('braid','braid','braid_n',.5,sz=512),lash=mk('lash','lash',None,.8,alpha=True,sz=512),gold=mk('gold',None,None,.28,1.,(.86,.66,.36)),button=mk('button',None,None,.35,0,(.62,.60,.57)),placket=mk('placket',None,None,.93,0,(.42,.42,.415)),top=mk('top','top','top_n',.93,sz=1024 if LOD in('ultra','high') else ct,ns=.8),pants=mk('pants','pants','pants_n',.88,sz=ct),shoe=mk('shoes','shoe',None,.6,sz=ct),hand=mk('hands','hand',None,.55,sz=ct),stud=mk('stud',None,None,.12,1.,(.92,.93,.95)))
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
    if q.get('sub'):
        ap('SUBSURF',levels=1,render_levels=1);co=np.array([x.co for x in ob.data.vertices]);nn=np.array([x.normal for x in ob.data.vertices]);nz=noise3(co,190.,1.,2);co+=nn*(nz*.0022)[:,None];ob.data.vertices.foreach_set('co',co.astype('f4').ravel());ob.data.update()
    if q.get('grow'):
        if q.get('wr') and CF['wr']:ap('SUBSURF',levels=1,render_levels=1)
        if q['n']=='pants':PL and ap('SUBSURF',levels=PL,render_levels=PL)
        co=np.array([x.co for x in ob.data.vertices]);nn=np.array([x.normal for x in ob.data.vertices]);dd=np.full(len(co),q['grow'])
        if q.get('wr') and CF['wr']:
            sq=co*[.8,.7,1.4];nz=noise3(sq,9.,5.,2);rd=1-np.abs(nz)*2.2;dd=dd+.0045*rd-.001
        co+=nn*dd[:,None];ob.data.vertices.foreach_set('co',co.astype('f4').ravel());ob.data.update()
    r=1 if q.get('nodec') or q['n']=='eye' else CF['head' if q['n'] in('head','cap') else 'cloth']
    if q['n']=='top' and CF['wr']:r=TR[LOD]
    if q['n']=='pants':r=1 if LOD in('ultra','high') else .55 if LOD=='medium' else .25
    if q['n']=='shoes' and LOD=='ultra':r=.7
    if r<1:ap('DECIMATE',ratio=max(r,.35 if (q['n']=='hands' and LOD=='low') else r))
    tr_=sum(len(x.vertices)-2 for x in ob.data.polygons);tot+=tr_;print('  ',q['n'],tr_)
    ob.parent=ao;x=ob.modifiers.new('arm','ARMATURE');x.object=ao;obs.append(ob)
# merge duplicates (eyes, studs)
for n in('eye','lash','gold'):
    o=[x for x in list(bpy.data.objects) if x.type=='MESH' and x.name.startswith(n)];bpy.ops.object.select_all(action='DESELECT')
    for x in o:x.select_set(True)
    if not o:continue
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
_up=-float(shoe_min)-(.001 if LOD=='low' else 0)
for o in bpy.data.objects:
    if o.type=='MESH':o.data.transform(Matrix.Translation((0,0,_up)))
bpy.ops.object.select_all(action='DESELECT');ao.select_set(True);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
_ht={b.name:(b.head.copy(),b.tail.copy()) for b in ad.edit_bones if b.name!='Root'}
for _b,(_h0,_t0) in _ht.items():ad.edit_bones[_b].head=_h0+Vector((0,0,_up));ad.edit_bones[_b].tail=_t0+Vector((0,0,_up))
bpy.ops.object.mode_set(mode='OBJECT');sc.frame_set(0)
for o in bpy.data.objects:
    if o.type=='MESH': o.data.validate()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'out/{LOD}.glb'),export_format='GLB',export_image_format='WEBP',export_image_quality=88,export_animations=True,export_yup=True,export_tangents=False)
print(os.path.getsize(f'out/{LOD}.glb')/1e6,'MB')
