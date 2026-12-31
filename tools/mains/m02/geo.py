exec(open('base.py').read())
import bmesh
from mathutils.bvhtree import BVHTree
print({n:RT(n).round(3).tolist() for n in('upperarm_l','lowerarm_l','hand_l','pelvis','neck_01','spine_03','thigh_l','calf_l','foot_l','ball_l')})
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mkob(n,v,f):
    me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f]);ob=bpy.data.objects.new(n,me);sc.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;return ob
def co(ob):
    a=np.empty(len(ob.data.vertices)*3,'f4');ob.data.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)
def ap(ob,t,**k):
    bpy.context.view_layer.objects.active=ob;x=ob.modifiers.new('m',t)
    for a,c in k.items():setattr(x,a,c)
    bpy.ops.object.modifier_apply(modifier=x.name)
def sub(fs,vv):
    ids=np.unique(np.concatenate([F[i] for i in fs]));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids));return vv[ids],[list(re[F[i]]) for i in fs],ids
def capped(v,f):
    ob=mkob('c',v,f);bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0);bmesh.ops.triangulate(bm,faces=[x for x in bm.faces if len(x.verts)>4]);bm.to_mesh(ob.data);bm.free();return ob
# ---- union torso for the robe, and a collision body
bv,bfc,_=sub(bf,V);obs=[mkob('b',bv,bfc)]
for sd in(1,-1):
    a,b,ids=sub(armfaces(sd,.35),V);obs.append(capped(to2(a,sd),b))
bpy.ops.object.select_all(action='DESELECT')
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();U=obs[0]
R=U.copy();R.data=U.data.copy();sc.collection.objects.link(R)
ap(R,'REMESH',mode='VOXEL',voxel_size=.009,use_smooth_shade=True)
ap(R,'SMOOTH',factor=.5,iterations=14)
v=co(R);f=[list(p.vertices) for p in R.data.polygons];n=nm(v,f);print('voxel',len(v),v.min(0),v.max(0))
v=v+n*.014
# ---- cut the robe
A1=RT('upperarm_l');ax1=RT('lowerarm_l')-A1;ax1/=np.linalg.norm(ax1);A2=to2(A1,1)
YS=1.055                                                   # sash centre height
nk=RT('neck_01');av=np.abs(v[:,0]);m=np.c_[av,v[:,1:]]
def seg(p,a,d):t=((p-a)@d);r=np.linalg.norm(p-a-t[:,None]*d,axis=1);return t,r
t1,r1=seg(m,A1,ax1);t2,r2=seg(m,A2,ax1)
c1=np.array([.93,.0,0])*1.;d1=np.array([.94,-.34,0]);t1b=(m-A1)@d1;d2=np.array([.90,-.42,.10]);d2/=np.linalg.norm(d2);t2b=(m-A2)@d2
near1=m[:,1]>A1[1]-.115-np.clip((m[:,0]-A1[0]),-.1,.1)*1.2
cut1=(t1b>-.006)&near1&(m[:,0]>.12)&(t1>-.06)
from scipy.spatial import cKDTree as KD
_a2=np.vstack([to2(sub(armfaces(sd,.35),V)[0],sd) for sd in(1,-1)]);_d2=KD(_a2).query(v)[0];_d0=KD(bv).query(v)[0]
cut2=(t2b>.022)&~near1&(m[:,0]>.10)&(_d2<_d0+.006)&(m[:,1]>A2[1]-.12)
neck=(v[:,1]-(nk[1]-.012)+.62*(v[:,2]-nk[2]))/np.hypot(1,.62)
neck=np.minimum(neck,.086-np.hypot(v[:,0],(v[:,2]-nk[2]-.012)*.95))
kill=cut1|cut2|(neck>0)|(v[:,1]<YS-.045)
keep=[i for i,q in enumerate(f) if not kill[q].any()]
ids=np.unique(np.concatenate([f[i] for i in keep]));re=-np.ones(len(v),int);re[ids]=np.arange(len(ids));v=v[ids];f=[list(re[f[i]]) for i in keep]
def largest(v,f):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components as cc
    e=np.array([(q[a-1],q[a]) for q in f for a in range(len(q))]);k,l=cc(coo_matrix((np.ones(len(e)),e.T),shape=(len(v),)*2));b=np.argmax(np.bincount(l));ids=np.where(l==b)[0];re=-np.ones(len(v),int);re[ids]=np.arange(len(ids));return v[ids],[list(re[q]) for q in f if l[q[0]]==b]
v,f=largest(v,f)
def loops(f):
    de=set((q[k-1],q[k]) for q in f for k in range(len(q)));nx={}
    for a,b in de:
        if (b,a) not in de:nx.setdefault(a,[]).append(b)
    L=[];nx={a:b[0] for a,b in nx.items()};sn=set()
    for a in nx:
        if a in sn:continue
        l=[a];sn.add(a);c=nx[a]
        while c!=a and c in nx and c not in sn:l.append(c);sn.add(c);c=nx[c]
        L.append(l)
    return L
# even out the jagged cut edges
for it in range(40):
    for l in loops(f) if it==0 else LL:v[l]=.5*v[l]+.25*(v[np.roll(l,1)]+v[np.roll(l,-1)])
    if it==0:LL=loops(f)
    if it%4==0:
        bd=np.zeros(len(v),bool);bd[np.concatenate(LL)]=1;nbs=[[] for _ in v]
        for q in f:
            for a in range(len(q)):nbs[q[a]].append(q[a-1]);nbs[q[a-1]].append(q[a])
        v2=np.array([v[x].mean(0) for x in nbs]);v=np.where(bd[:,None],v,.5*v+.5*v2)
LL=[l for l in LL if len(l)>12];print('robe',len(v),len(f),[ (len(l),v[l].mean(0).round(3).tolist()) for l in LL])
np.savez('g_robe.npz',v=v,f=np.array([q if len(q)==4 else q+[-1] for q in f]),bd=bd)
import pickle;pickle.dump(LL,open('g_loops.pkl','wb'))
uv_=co(U);np.savez('g_union.npz',v=uv_);pickle.dump([list(p.vertices) for p in U.data.polygons],open('g_unionf.pkl','wb'))
np.savez('g_col.npz',v=co(R),f=np.array([list(p.vertices) for p in R.data.polygons]))
