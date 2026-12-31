# base garment shapes: loose tubes round the body, voxel-merged into clean quad sheets, cut open at neck, cuffs and hems
from body import *
import bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)
J=joint;SH=.045
bf=[F[i] for i in np.where(G=='body')[0]];BNm=nm(V,bf)
def tube(c,ax,rx,rz,n=40,cap=True):
    """rings: centres c, frames ax (list of (u,v)), radii"""
    v=[];f=[];t=np.linspace(0,2*np.pi,n,endpoint=False)
    for p,(u,w),a,b in zip(c,ax,rx,rz):v+=list(np.array(p)+np.cos(t)[:,None]*a*np.array(u)+np.sin(t)[:,None]*b*np.array(w))
    for i in range(len(c)-1):
        for j in range(n):f.append([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j])
    f.append(list(range(n))[::-1]);f.append([(len(c)-1)*n+j for j in range(n)]);return np.array(v),f
def obj(ms,n):
    v=[];f=[];o=0
    for a,b in ms:v.append(a);f+=[[x+o for x in q] for q in b];o+=len(a)
    me=bpy.data.meshes.new(n);me.from_pydata(C(np.vstack(v)).tolist(),[],[list(map(int,q)) for q in f]);ob=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob
    bm=bmesh.new();bm.from_mesh(me);
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();return ob
def remesh(ob,s,sm):
    m=ob.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=s;bpy.ops.object.modifier_apply(modifier='r')
    m=ob.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=sm;bpy.ops.object.modifier_apply(modifier='s')
    me=ob.data;return Ci(np.array([x.co for x in me.vertices])),[list(p.vertices) for p in me.polygons]
def prune(v,f,keep):
    f=[q for q in f if keep(v[q].mean(0),v[q])]
    # biggest connected piece
    par=np.arange(len(v))
    def fd(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for q in f:
        for a in q[1:]:par[fd(a)]=fd(q[0])
    r=np.array([fd(q[0]) for q in f]);u,c=np.unique(r,return_counts=True);b=u[c.argmax()];f=[q for q,k in zip(f,r) if k==b]
    ids=np.unique(np.concatenate(f));re=-np.ones(len(v),int);re[ids]=np.arange(len(ids));return v[ids],[[int(re[a]) for a in q] for q in f]
X=np.array([1.,0,0]);Z=np.array([0,0,1.])
def prof(y,pad):                                         # body outline at a height
    b=V[bodyv];k=b[(np.abs(b[:,1]-y)<.015)&(np.abs(b[:,0])<.215)&(WM[bodyv][:,[bi[x] for x in BN if x.startswith(('hand','lowerarm','upperarm'))]].sum(1)<.4)]
    return k[:,0].max()+pad,(k[:,2].min()-pad,k[:,2].max()+pad)
def loft(ys,pads,extra=lambda y:0):
    c=[];rx=[];rz=[]
    for y,p in zip(ys,pads):
        a,(z0,z1)=prof(y,p);c.append([0,y,(z0+z1)/2]);rx.append(a+extra(y));rz.append((z1-z0)/2+extra(y)*.8)
    return tube(c,[(X,Z)]*len(ys),rx,rz)
def limb(js,t,r,n=36,flat=1.):
    js=[np.array(j) for j in js];L=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(js,js[1:])])];ts=np.linspace(t[0],t[1],14);c=[];fr=[];rr=[]
    for u in ts:
        s=u*L[-1];p=np.array([np.interp(s,L,[j[k] for j in js]) for k in range(3)])
        if s<0:p=js[0]+(js[1]-js[0])/L[1]*s
        q=np.array([np.interp(min(max(s,.0)+.03,L[-1]),L,[j[k] for j in js]) for k in range(3)])-np.array([np.interp(max(min(s,L[-1])-.03,0),L,[j[k] for j in js]) for k in range(3)]);q/=np.linalg.norm(q)
        if s>=L[-1]:q=(js[-1]-js[-2])/np.linalg.norm(js[-1]-js[-2]);p=js[-1]+q*(s-L[-1])
        a=np.cross(q,Z);a/=np.linalg.norm(a);b=np.cross(a,q);c.append(p);fr.append((a,b));rr.append(np.interp(u,np.linspace(t[0],t[1],len(r)),r))
    return tube(c,fr,rr,[x*flat for x in rr],n)
W_arm=WM[:,[bi[x] for x in BN if x.startswith(('hand','lowerarm','thumb','index','middle','ring','pinky'))]].sum(1)
def bodypart(sel,pad):
    f=[q for q in bf if all(sel[a] for a in q)];ids=np.unique(np.concatenate(f));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids));return V[ids]+BNm[ids]*pad,[[int(re[a]) for a in q] for q in f]
# ---------- jacket
nj=J['joint-neck'];ys=np.r_[.70,.78,.86,.94,1.0,1.045,1.1,1.18,1.26,1.34,1.40]
hem=.785;belt=1.045
j=[(V+BNm*.014,bf)]
j.append(loft(ys,[.062,.058,.053,.044,.036,.030,.034,.040,.036,.026,.018]))
for s in'lr':
    a,b,c=[J[f'joint-{s}-{k}'] for k in('shoulder','elbow','hand')]
    j.append(limb([a,b,c],(-.02,1.02),[.055,.080,.083,.083,.081,.080,.079]))
ob=obj(j,'j');v,f=remesh(ob,.0085,14)
def armt(p,s):
    a,b=J[f'joint-{s}-elbow'],J[f'joint-{s}-hand'];return (p-a)@(b-a)/((b-a)@(b-a))
neckc=nj+np.array([0,.0,.0])
def armtv(p,s):
    a,b=J[f'joint-{s}-elbow'],J[f'joint-{s}-hand'];return (p-a)@(b-a)/((b-a)@(b-a))
def bnd(f):
    e={}
    for q in f:
        for i in range(len(q)):k=(min(q[i-1],q[i]),max(q[i-1],q[i]));e[k]=e.get(k,0)+1
    return np.array([k for k,c in e.items() if c==1])
def snap(v,f,flds,sel):
    b=np.unique(bnd(f));v=v.copy()
    for fn,sl in zip(flds,sel):
        i=b[sl(v[b])]
        for _ in range(4):
            p=v[i];s0=fn(p);g=np.stack([(fn(p+np.eye(3)[k]*1e-4)-s0)/1e-4 for k in range(3)],1);v[i]=p-g*(s0/((g*g).sum(1)+1e-9))[:,None]
    return v
def relax_open(v,f,sl):
    E=bnd(f);v=v.copy();nb={}
    for a,b in E:nb.setdefault(a,[]).append(b);nb.setdefault(b,[]).append(a)
    i=[k for k in nb if len(nb[k])==2 and sl(v[k][None])[0]]
    for _ in range(12):
        n={k:.5*v[k]+.25*(v[nb[k][0]]+v[nb[k][1]]) for k in i}
        for k in i:v[k]=n[k]
    return v
def keepj(c,q):
    s='l' if c[0]>0 else 'r'
    if armt(c,s)>.80 and abs(c[0])>.25:return False
    if c[1]<hem:return False
    if abs(c[0])<.12 and c[1]>1.30:                       # neckline: high round the back, small V in front
        r=abs(c[0]);
        if c[2]<nj[2]+.005:
            if c[1]>nj[1]+.002-.10*max(0,r-.055):return False
        else:
            top=nj[1]+.002+(c[2]-nj[2])*-.55              # side line falling forward
            vy=1.462+r*1.75                               # V, point just below the collarbones
            if c[1]>min(vy,top):return False
        if c[1]>nj[1]+.004:return False
    sl=prof(.88,0)[1];zm=(sl[0]+sl[1])/2
    if c[1]<hem+.185 and abs(c[2]-zm)<.0050 and abs(c[0])>.12:return False   # side vents
    return True
v,f=prune(v,f,keepj);v=snap(v,f,[lambda p:.80-np.where(p[:,0]>0,armtv(p,'l'),armtv(p,'r')),lambda p:p[:,1]-hem],[lambda p:np.abs(p[:,0])>.25,lambda p:(np.abs(p[:,0])<.3)&(p[:,1]<hem+.02)]);v=relax_open(v,f,lambda p:p[:,1]>1.40);print('jacket',len(v),len(f),v.min(0),v.max(0));np.savez('g_jacket.npz',v=v,f=np.array(f))
# ---------- trousers
bpy.ops.wm.read_factory_settings(use_empty=True)
legw=WM[:,[bi[x] for x in BN if x.startswith(('foot','ball'))]].sum(1)
t=[loft([.90,.95,1.0,1.05,1.10,1.14],[.012,.014,.014,.012,.012,.012])]
t.append((V+BNm*.010,bf))
for s in'lr':
    a,b,c=[J[f'joint-{s}-{k}'] for k in('upper-leg','knee','ankle')];sg=1 if s=='l' else -1
    a=a+np.array([.004*sg,0,0]);t.append(limb([a,b+[0,0,-.01],c+[0,0,-.005]],(.02,1.03),[.092,.104,.104,.100,.095],flat=1.08))
ob=obj(t,'t');v,f=remesh(ob,.0095,14)
v,f=prune(v,f,lambda c,q:c[1]<1.095 and c[1]>.195);v=snap(v,f,[lambda p:p[:,1]-(.190+.0*p[:,2]),lambda p:1.09-p[:,1]],[lambda p:p[:,1]<.2,lambda p:p[:,1]>1]);print('trousers',len(v),len(f),v.min(0),v.max(0));np.savez('g_trousers.npz',v=v,f=np.array(f))
