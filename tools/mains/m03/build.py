import bpy,json,sys,os,numpy as np
from mathutils import Matrix,Vector,Quaternion
from scipy.spatial import cKDTree
from cfgm import *
import coat as CO
LOD=sys.argv[1];lv=dict(ultra=0,high=1,medium=2,low=3)[LOD]
CF=dict(tex=(2048,2048,1024,512)[lv],ct=(1024,1024,512,256)[lv])
HS=1.085
bpy.ops.wm.read_factory_settings(use_empty=True)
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
targ('caucasian',1);targ('avg',.35);targ('muscle',.3);targ('tall',.0)
G=np.array(G);bodyv=np.unique(np.concatenate([F[i] for i in np.where(G=='body')[0]]))
V[:,1]-=V[bodyv,1].min();k=.1021;V*=k;print('height',V[bodyv,1].max())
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

BOOT=('packs/shoes01/clothes/culturalibre_male_boots','male_boots.obj','culturalibre_male_boots.mhclo')
_dy=cloth(*BOOT)[0][:,1].min();V[:,1]-=_dy
for _j in joint:joint[_j]=joint[_j]-np.array([0,_dy,0])
nj=joint['joint-neck'];SS=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def bdec(v,f,n):                       # decimate to n triangles, positions only
    me=bpy.data.meshes.new('d');me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f]);ob=bpy.data.objects.new('d',me);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob
    c=sum(len(q)-2 for q in f)
    if n<c:m=ob.modifiers.new('m','DECIMATE');m.ratio=n/c;bpy.ops.object.modifier_apply(modifier=m.name)
    a=np.array([x.co for x in ob.data.vertices]);b=[list(p.vertices) for p in ob.data.polygons];bpy.data.objects.remove(ob);return a,b
# ---------- head, shared Emilio design
D=np.load('ict.npz');HZ=np.load(EH+'/head.npz');v0=D['v'].astype(float);Vs=HZ['smirk'].astype(float)
eL,eR=joint['joint-l-eye'],joint['joint-r-eye'];ey=(Vs[21451:22221].mean(0)+Vs[23021:23791].mean(0))/2
s=.01*HS;off=(eL+eR)/2-ey*s;off[0]=0
def H(x): return x*s+off
mat=D['mat'];Fq=D['F'];Tq=D['T'];hm=(mat<=1)
hF=[[a for a in q if a>=0] for q in Fq[hm]];hT=[[a for a in q if a>=0] for q in Tq[hm]];hM=mat[hm];yv=v0[:,1]
hF11=[q for q in hF if max(q)<11248]
hd=np.zeros(len(BN));hd[bi['head']]=1
# ---------- clothes
PV,PF,PU,PW=cloth('packs/pants01/clothes/toigo_wool_pants','pants_wool.obj','toigo_wool_pants.mhclo');PV=PV+nm(PV,PF)*(.012-.006*SS(.5,.75,PV[:,1]))[:,None]
Hy=H(Vs)
CP,INF=CO.make(dict(V=V,joint=joint,cloth=cloth,nm=nm,WM=WM,bi=bi,BN=BN,HP=lambda y:H(np.array([[0,y,0.]]))[0,1],PANTS=(PV,PW)),LOD,Hy,hF11)
yb,yh,zf,ytop=[INF[k] for k in('yb','yh','zf','ytop')]
def folds(p):
    p=np.asarray(p);o=np.zeros(len(p));sd=np.where(p[:,0]>0,1,-1);S_,E_,A_=[np.where(sd[:,None]>0,joint['joint-l-'+n],joint['joint-r-'+n]) for n in('shoulder','elbow','hand')]
    ab,bc=E_-S_,A_-E_;L1=np.linalg.norm(ab,axis=1);L2=np.linalg.norm(bc,axis=1);t1=((p-S_)*ab).sum(1)/L1;t2=((p-E_)*bc).sum(1)/L2;al=np.where(t2>0,L1+t2,np.minimum(t1,L1));arm=SS(.03,.09,t1)
    r=p-np.where((t2>0)[:,None],E_+bc*(t2/L2)[:,None],S_+ab*(t1/L1)[:,None])
    n1=noise3(np.c_[al*3.4+r[:,1]*2.2,r[:,0]*.9+sd*3,r[:,2]*.9],9,3.,2);n2=noise3(np.c_[al*7+r[:,2]*3,r[:,1]*1.4+sd*5,r[:,2]*1.4],9,8.,2)
    g=.35+.65*np.exp(-((al-L1)/.10)**2)+.55*np.exp(-((al-L1-L2+.10)/.07)**2);o+=arm*g*(.0065*(1-2.2*np.abs(n1))+.0028*n2)
    b1=noise3(p*[1.7,.35,1.7],9,12.,2);b2=noise3(np.c_[p[:,0]*.9+p[:,1]*.9,p[:,1]*.5,p[:,2]*.8],9,20.,2);cn=SS(yb+.20,yb+.02,p[:,1]) if 0 else 1-SS(yb+.02,yb+.20,p[:,1])
    o+=(1-arm)*(.0055*cn*(1-2*np.abs(b1))+.0032*b2*(1-SS(nj[1]-.05,nj[1]-.01,p[:,1])));return o
def noise3(p,f,sd,o=3):
    from mathutils import noise
    return np.array([noise.fractal(Vector(x*f+sd),1.2,2.,o) for x in p])
for q in CP:
    k=dict(nodec=1)
    if q['n']=='coat':k=dict(grow=1)
    if q.get('flat'):k['flat']=1
    add(q['n'],q['v'],q['f'],q['uv'],q['w'],q['mat'],**k)
# boots: keep the shaft below the turned cuff, add a plain rim
v,f,uv,w=cloth(*BOOT);BT_=.262;kf=[i for i,q in enumerate(f) if v[q,1].max()<BT_]
_p=list(range(len(v)))
def _r(i):
    while _p[i]!=i:_p[i]=_p[_p[i]];i=_p[i]
    return i
for i in kf:
    for x in f[i][1:]:_p[_r(x)]=_r(f[i][0])
_g={}
for i in kf:_g.setdefault(_r(f[i][0]),[]).append(i)
_k=[g for g in _g.values() if min(v[f[i],1].min() for i in g)<.12];print('boot pieces',len(_g),'kept',len(_k));kf=sorted(sum(_k,[]));f=[f[i] for i in kf];uv=[uv[i] for i in kf];ids=np.unique(np.concatenate(f));re=-np.ones(len(v),int);re[ids]=np.arange(len(ids));v=v[ids];w=w[ids];f=[[int(re[a]) for a in q] for q in f]
shoe_min=v[:,1].min();add('shoes',v,f,uv,w,'shoe');bv,bw=v,w;RAD={}
for sg in(1,-1):
    k=(v[:,0]*sg>0)&(v[:,1]>BT_-.022);c=v[k].mean(0);t=np.arctan2(v[k,0]-c[0],v[k,2]-c[2]);r=np.hypot(v[k,0]-c[0],v[k,2]-c[2]);n=(36,28,18,12)[lv];tt=np.linspace(0,2*np.pi,n);rr=np.zeros(24);np.maximum.at(rr,((t+np.pi)/(2*np.pi)*24).astype(int)%24,r);g=np.where(rr>0)[0];rr=np.interp(np.arange(24),g,rr[g],period=24);R_=np.interp(((tt+np.pi)%(2*np.pi))/(2*np.pi)*24-.5,np.arange(-24,48),np.tile(rr,3));RAD[sg]=(c,R_,tt)
    pr=[(-.040,-.002),(-.036,.0045),(-.004,.0055),(.002,.003),(.0,-.004),(-.02,-.016)]
    vv=np.concatenate([np.c_[c[0]+np.sin(tt)*(R_+o),np.full(n,BT_-.008+h),c[2]+np.cos(tt)*(R_+o)] for h,o in pr]);ff,ft=CO.grid(len(pr),n,(.45,.45,.05,.05));_,j=cKDTree(bv).query(vv);add('rim',vv,ff,ft,bw[j],'strap',nodec=1)
v,f,uv,w=PV.copy(),PF,PU,PW
for sg in(1,-1):
    c,R_,tt=RAD[sg];k=(v[:,0]*sg>0);g=(1-SS(BT_-.005,BT_+.085,v[:,1]))*k;d=v-c;rr=np.hypot(d[:,0],d[:,2]);t=np.arctan2(d[:,0],d[:,2])%(2*np.pi);lim=np.interp(t,tt,R_)-.005;fc=np.where(rr>lim,lim/np.maximum(rr,1e-4),1);fc=1+(fc-1)*g;v[:,0]=np.where(k,c[0]+d[:,0]*fc,v[:,0]);v[:,2]=np.where(k,c[2]+d[:,2]*fc,v[:,2])
    v[:,1]+=0
kf=[i for i,q in enumerate(f) if v[q,1].max()>BT_-.05 and v[q,1].min()<pe_+.10] if 0 else [i for i,q in enumerate(f) if v[q,1].max()>BT_-.05 and v[q,1].min()<joint['joint-pelvis'][1]-.035];f=[f[i] for i in kf];uv=[uv[i] for i in kf]
ids=np.unique(np.concatenate(f));re=-np.ones(len(v),int);re[ids]=np.arange(len(ids));_d=np.median([np.linalg.norm(uv[i][1]-uv[i][0])/np.linalg.norm(v[q[1]]-v[q[0]]) for i,q in enumerate(f)]);print('pants uv per m',_d);uv=[u*(2.6/_d) for u in uv];add('pants',v[ids],[[int(re[a]) for a in q] for q in f],uv,w[ids],'pants')
# hands only
hb=[bi[b] for b in BN if any(b.startswith(x) for x in('hand','thumb','index','middle','ring','pinky'))]
hw=WM[:,hb].sum(1);la=WM[:,[bi['lowerarm_l'],bi['lowerarm_r']]].sum(1)
def dwr(i):
    s='l' if V[i,0]>0 else 'r';a,b=joint[f'joint-{s}-elbow'],joint[f'joint-{s}-hand'];return (V[i]-a)@(b-a)/((b-a)@(b-a))
hf=[i for i in np.where(G=='body')[0] if all(hw[j]>.5 or (la[j]>.4 and dwr(j)>.70) for j in F[i])]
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

# ---------- head mesh
ss=SS
bv_,bf_,bt_,(RM,lo_b,hi_b,tb_)=CO.blindfold(Vs,hF11,LOD);add('blindfold',H(bv_),bf_,bt_,np.tile(hd,(len(bv_),1)),'blind',nodec=1)
hw_=np.zeros((len(v0),len(BN)));t=ss(-12,-5.5,yv);u=ss(-17,-12.5,yv);hw_[:,bi['head']]=t;hw_[:,bi['neck_01']]=(1-t)*u;hw_[:,bi['spine_03']]=(1-t)*(1-u)
hy=Hy;rn_=np.hypot(hy[:,0],hy[:,2]-nj[2]);cv_=ytop-.045
fa=[i for i in range(len(hF)) if hy[hF[i],1].max()>cv_ and not (hy[hF[i],1].max()<ytop+.02 and rn_[hF[i]].max()>.076)]
ids=np.unique(np.concatenate([hF[i] for i in fa]));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids));ids_h=ids
_yb=np.arange(len(Vs));_t=np.arctan2(Vs[:,0],Vs[:,2]);_lo=np.interp(_t,tb_,lo_b);_hi=np.interp(_t,tb_,hi_b);_e=np.zeros(len(Vs),bool);_e[6706:7441]=1;_e[cKDTree(Vs[:11248]*[-1,1,1]).query(Vs[6706:7441])[1]]=1
_in=SS(_lo+.25,_lo+.8,Vs[:,1])*(1-SS(_hi-.8,_hi-.25,Vs[:,1]))*(~_e);hy=H(Vs*(1-_in[:,None]*np.array([1,0,1])*.45/np.maximum(np.hypot(Vs[:,0],Vs[:,2]),3)[:,None]))   # skin sinks a little under the cloth
add('head',hy[ids],[list(re[hF[i]]) for i in fa],[D['vt'][hT[i]]-[hM[i],0] for i in fa],hw_[ids],['face','back'],mi=[int(hM[i]) for i in fa])
# eyes stay under the cloth, simple balls on every level
for a,b,sd in((21451,22221,1),(23021,23791,-1)):
    e=Vs[a:b];n1,n2=(12,6) if lv<2 else (8,4);vv=[[0,0,1.]];fe=[]
    for i in range(1,n2):
        for j in range(n1):th=i/n2*1.9;p_=j/n1*6.283;vv.append([np.sin(th)*np.cos(p_),np.sin(th)*np.sin(p_),np.cos(th)])
    for j in range(n1):fe.append([0,1+j,1+(j+1)%n1])
    for i in range(n2-2):
        for j in range(n1):a0=1+i*n1;fe.append([a0+j,a0+n1+j,a0+n1+(j+1)%n1,a0+(j+1)%n1])
    lo_,hi_=e.min(0),e.max(0);rr_=(hi_[0]-lo_[0])/2;cc=(lo_+hi_)/2;cc[2]=lo_[2]+rr_-.6;d=np.array(vv);an=np.arccos(np.clip(d[:,2],-1,1))/np.radians(70);n=np.hypot(d[:,0],d[:,1])+1e-9;q_=np.c_[.5+.5*np.minimum(an,.99)*d[:,0]/n,.5+.5*np.minimum(an,.99)*d[:,1]/n]
    add('eye',H(d*rr_*.97+cc),fe,[q_[z] for z in fe],np.tile(hd,(len(d),1)),'eye',nodec=1)
# blindfold
# ---------- white buzz cut: thin shells over the scalp
sys.path.insert(0,EH);import skin
hf=skin.hairfield(v0[:11248]);ear=np.zeros(11248,bool);ear[6706:7441]=1;ear[cKDTree(Vs[:11248]*[-1,1,1]).query(Vs[6706:7441])[1]]=1
UV0=huv(v0[:11248]);hq=[q for q in hF11 if hf[q].max()>-.45 and not ear[q].all() and UV0[q].min()>0 and UV0[q].max()<1]
ids=np.unique(np.concatenate(hq));re=-np.ones(11248,int);re[ids]=np.arange(len(ids));hN=nm(Vs[:11248],hF11)
NL=(4,4,3,2)[lv];hv_,hf_=bdec(Vs[ids],[[int(re[a]) for a in q] for q in hq],(4200,2600,1900,1000)[lv])
_,j=cKDTree(Vs[ids]).query(hv_,k=3);wj=1/(_+1e-4);wj/=wj.sum(1,keepdims=True);sm_=lambda A:(A[ids][j]*wj[...,None]).sum(1)
hn_=sm_(hN);hn_/=np.linalg.norm(hn_,axis=1,keepdims=True);m0=sm_(v0[:11248]);u_=huv(m0);hs_=(hf[ids][j]*wj).sum(1)
ln=(.20+.30*ss(2,9,m0[:,1]))*ss(-.6,1.1,hs_)                         # cm: short sides, a bit longer on top
bt=np.interp(np.arctan2(hv_[:,0],hv_[:,2]),tb_,hi_b);bl_=np.interp(np.arctan2(hv_[:,0],hv_[:,2]),tb_,lo_b);press=ss(bt+.35,bt-.1,hv_[:,1]) if 0 else (1-ss(bt-.15,bt+.5,hv_[:,1]))*ss(bl_-.0,bl_+.5,hv_[:,1])
_y=hv_[:,1];_dp=ss(bl_+.15,bl_+.7,_y)*(1-ss(bt-.7,bt-.15,_y));hf_=[q for q in hf_ if not all((_y[i]>bl_[i]+.75 and _y[i]<bt[i]-.75) for i in q)]
for L_ in range(NL):
    k_=L_ if NL==4 else (0,1,3)[L_] if NL==3 else (0,2)[L_];x=hv_+hn_*(.07+(.03+ln*(k_/3)**.9)*(1-press*.93)+(.03 if lv>1 else 0)*(1-press)-_dp*(.35 if lv>1 else .22))[:,None]
    tl=np.array([(k_%2)*.5,(1-k_//2)*.5]);add('hair',H(x),hf_,[(u_[q]*.5+tl) for q in hf_],np.tile(hd,(len(x),1)),'cap' if k_==0 else 'hair',cn=hn_,nodec=1)
if lv<2:                                                              # tiny upright tufts for the outline
    rng=np.random.RandomState(3);n=(3200,1600)[lv];A_=np.array([[q[0],q[a],q[a+1]] for q in hf_ for a in range(1,len(q)-1)]);ar=np.linalg.norm(np.cross(hv_[A_[:,1]]-hv_[A_[:,0]],hv_[A_[:,2]]-hv_[A_[:,0]]),axis=1)*(hs_[A_].min(1)>.5)*(press[A_].max(1)<.05);pk=rng.choice(len(A_),n,p=ar/ar.sum());b=rng.dirichlet([1,1,1],n);B=lambda a:(a[A_[pk]]*b[...,None]).sum(1)
    p=B(hv_);N=B(hn_);l=B(ln[:,None]);uu=B(u_);d=N+rng.randn(n,3)*.28;t=np.cross(N,rng.randn(n,3));t/=np.linalg.norm(t,axis=1,keepdims=True);w_=.15;x=np.stack([p-t*w_,p+t*w_,p+t*w_+d*l*1.08,p-t*w_+d*l*1.08],1).reshape(-1,3)
    fs_=[[4*i,4*i+1,4*i+2,4*i+3] for i in range(n)];tl=np.array([.5,0]);uc=[]
    for i in range(n):c=np.clip(uu[i],.06,.94)*.5+tl;uc.append(c+np.array([[-.007,-.006],[.007,-.006],[.007,.006],[-.007,.006]]))
    add('hair',H(x),fs_,uc,np.tile(hd,(len(x),1)),'hair',cn=np.repeat(N,4,0),nodec=1)
# ================= blender
sc=bpy.context.scene;sc.render.fps=30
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
        t=nt.nodes.new('ShaderNodeTexImage');t.image=img(nr,min(sz,(2048,1024,512,256)[lv]),True);k=nt.nodes.new('ShaderNodeNormalMap');k.inputs[0].default_value=ns;nt.links.new(t.outputs[0],k.inputs[1]);nt.links.new(k.outputs[0],b.inputs['Normal'])
    m.use_backface_culling=n in('face','back','hands','eye');return m
ct=CF['ct'];tx=CF['tex'];M=dict(face=mk('face','face','face_n',.6,sz=tx,ns=.8),back=mk('back','back','back_n' if lv<2 else None,.6,sz=(1024,1024,512,256)[lv]),eye=mk('eye','eye',None,.08,sz=128),hair=mk('hair','hair',None,.8,alpha=True,sz=(2048,1536,1024,640)[lv]),
 coat=mk('coat','coat','coat_n',.9,sz=tx,ns=.5),blind=mk('blindfold','blind','blind_n',.93,sz=(512,512,256,256)[lv],ns=.6),gold=mk('gold',None,None,.27,1.,(.83,.55,.19)),enamel=mk('enamel',None,None,.22,0,(.010,.008,.026)),glow=mk('glow',None,None,.4,0,(.20,.05,.42)),strap=mk('strap',None,None,.5,0,(.013,.012,.014)),
 pants=mk('pants','pants','pants_n',.9,sz=ct),shoe=mk('shoes','shoe','shoe_n',.48,sz=ct),hand=mk('hands',f'hand_{LOD}',None,.55,sz=ct))
M['cap']=M['hair'].copy();M['cap'].name='cap'
_b=M['glow'].node_tree.nodes['Principled BSDF'];_b.inputs['Emission Color'].default_value=(.30,.05,1.,1);_b.inputs['Emission Strength'].default_value=1.5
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
    if q.get('grow'):
        if lv<2:ap('SUBSURF',levels=1,render_levels=1)
        co=np.array([x.co for x in ob.data.vertices]);nn=np.array([x.normal for x in ob.data.vertices]);yp=np.c_[co[:,0],co[:,2],-co[:,1]];co+=nn*(folds(yp)*(1 if lv<2 else .6))[:,None];ob.data.vertices.foreach_set('co',co.astype('f4').ravel());ob.data.update()
    NT=dict(coat=(99999,9000,2900,1300),head=(99999,11500,7200,3600),pants=(2600,2600,1500,700),shoes=(9000,5500,2000,900),hands=(99999,99999,1500,800)).get(q['n'],(10**9,)*4)[lv]
    c_=sum(len(x.vertices)-2 for x in ob.data.polygons)
    if q['n']=='head' and NT<c_:
        vg=ob.vertex_groups.new(name='dec');V_=Vs[ids_h];kp=np.clip(.45*(V_[:,2]>1.5)+.5*((V_[:,2]>4)&(np.abs(V_[:,0])<4)&(V_[:,1]<2)&(V_[:,1]>-6))+.75*((V_[:,2]>7)&(np.abs(V_[:,0])<3.6)&(V_[:,1]<-1.8)&(V_[:,1]>-5))+.35*(np.abs(V_[:,0])>6.6)*(V_[:,1]>-3)*(V_[:,1]<4)-.5*((V_[:,1]>1.8)&(V_[:,1]<7)&(V_[:,2]>4)&(np.abs(V_[:,0])<5)),0,.85)
        for i_,k_ in enumerate(kp):vg.add([i_],float(1-k_),'REPLACE')
        ap('DECIMATE',ratio=NT/c_,vertex_group='dec',vertex_group_factor=.6);ob.vertex_groups.remove(ob.vertex_groups['dec'])
    elif NT<c_:ap('DECIMATE',ratio=NT/c_)
    tr_=sum(len(x.vertices)-2 for x in ob.data.polygons);tot+=tr_;print('  ',q['n'],tr_)
    ob.parent=ao;x=ob.modifiers.new('arm','ARMATURE');x.object=ao;obs.append(ob)
# merge duplicates (eyes, studs)
for n in('eye','hair','gold','glow','cuff','rim'):
    o=[x for x in list(bpy.data.objects) if x.type=='MESH' and x.name.split('.')[0]==n];bpy.ops.object.select_all(action='DESELECT')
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
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'out/{LOD}.glb'),export_format='GLB',export_image_format='WEBP',export_image_quality=(80,80,80,80)[lv],export_animations=True,export_yup=True,export_tangents=False)
print(os.path.getsize(f'out/{LOD}.glb')/1e6,'MB')
