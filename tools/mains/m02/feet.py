def bob(n,v,f):
    me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f]);ob=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;return ob
def bco(ob):
    a=np.empty(len(ob.data.vertices)*3,'f4');ob.data.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)
def bap(ob,t,**k):
    bpy.context.view_layer.objects.active=ob;x=ob.modifiers.new('m',t)
    for a,c in k.items():setattr(x,a,c)
    bpy.ops.object.modifier_apply(modifier=x.name)
fb=[bi['foot_l'],bi['ball_l'],bi['calf_l']];fs=[i for i in bf if all(V[j,0]>.02 and V[j,1]<.36+SH for j in F[i])]
ids=np.unique(np.concatenate([F[i] for i in fs]));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids));ob=bob('ft',V[ids],[list(re[F[i]]) for i in fs])
bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.to_mesh(ob.data);bm.free()
bap(ob,'REMESH',mode='VOXEL',voxel_size=.0055);bap(ob,'SMOOTH',factor=.5,iterations=16);tv=bco(ob);tf=[list(p.vertices) for p in ob.data.polygons];tn=nm(tv,tf);tv=tv+tn*.0065
tv[:,1]=np.maximum(tv[:,1],SH+.001)
fk=cKDTree(V[bodyv]);fw=WM2[bodyv];w=wfrom(tv,10,fk,fw,tf,6);uvt=triuv(tv,tf,tn,7)
low=tv[tv[:,1]<SH+.03];h=cv2.convexHull((low[:,[0,2]]*1e4).astype(np.float32))[:,0]/1e4
from scipy.interpolate import interp1d
c=h.mean(0);a=np.arctan2(h[:,1]-c[1],h[:,0]-c[0]);o=np.argsort(a);n_=dict(ultra=64,high=44,medium=26,low=16)[LOD];
p,_=smooth_path(np.c_[h[o,0],np.zeros(len(h)),h[o,1]],n_,1,True);cc_=p.mean(0);tg=np.roll(p,-1,0)-np.roll(p,1,0);nn=nzv(np.cross(tg,[0,1,0]));nn*=np.sign((nn*(p-cc_)).sum());p=p+nn*.006
rows=[(p-nn*.002,0.),(p+nn*.0015,.004),(p+nn*.0015,SH*.45),(p-nn*.001,SH*.5),(p+nn*.001,SH*.55),(p+nn*.001,SH-.002),(p-nn*.002,SH+.002)];sv_=np.vstack([q+[0,y,0] for q,y in rows]);sv_=np.vstack([sv_,[cc_],[cc_+[0,SH+.002,0]]]);sf_=[[k*n_+i,k*n_+(i+1)%n_,(k+1)*n_+(i+1)%n_,(k+1)*n_+i] for k in range(6) for i in range(n_)]
sf_=flipchk(sv_[:7*n_],sf_,cc_+[0,SH/2,0]);m0=len(sv_)-2;flip=np.cross(sv_[sf_[0][1]]-sv_[sf_[0][0]],sv_[sf_[0][2]]-sv_[sf_[0][0]])
for i in range(n_):
    j=(i+1)%n_;t1=[m0,i,j];t2=[m0+1,6*n_+j,6*n_+i]
    for t_,s_ in((t1,-1),(t2,1)):
        y=np.cross(sv_[t_[1]]-sv_[t_[0]],sv_[t_[2]]-sv_[t_[0]])[1];sf_.append(t_ if y*s_>0 else t_[::-1])
wsole=wfrom(sv_,14,fk,fw,sf_,6)
# straps: from between the toes back to both sides, and one round the instep
bvF=BVHTree.FromPolygons(tv.tolist(),tf);tz=tv[:,2].max();toe=np.array([.192,0,tz-.052])
def strap(pts,wd,n):
    q=[]
    for x,z in smooth_path(np.array([[a,0,b] for a,b in pts]),n,3)[0][:,[0,2]]:
        h=bvF.ray_cast(Vector((x,.40,z)),Vector((0,-1,0)))
        q.append([x,(h[0].y if h[0] is not None else SH)+.0,z])
    q=np.array(q);nn=np.array([np.array(bvF.find_nearest(Vector(a))[1]) for a in q]);q=smooth_path(q,n,2)[0]
    v,f,u=sweep(q+nn*.0025,nn,wd,[(-1,-.001),(-.6,.0045),(.6,.0045),(1,-.001)]);return v,flipchk(v,f,np.array([.2,0,.05])),u
xs=lambda z,sd:(lambda q:q[np.argmax(q[:,0]*sd),0])(tv[(np.abs(tv[:,2]-z)<.012)&(tv[:,1]<SH+.03)])
zb=tz-.150;st=[strap([(toe[0],toe[2]),(.5*toe[0]+.5*xs(zb,sd),toe[2]-.045),(xs(zb,sd)-sd*.004,zb)],.017,TR(16)) for sd in(1,-1)]
for sd in(1,-1):
    M_=np.array([sd,1,1]);fl=lambda f:f if sd>0 else [q[::-1] for q in f]
    def mw(w):
        if sd>0:return w
        o=w.copy()
        for b in BN:
            if b.endswith('_l'):r_=b[:-2]+'_r';o[:,bi[b]],o[:,bi[r_]]=w[:,bi[r_]],w[:,bi[b]]
        return o
    add('tabi',tv*M_,fl(tf),uvt if sd>0 else [q[::-1] for q in uvt],mw(w),'black',ratio=CF['feet'],ao=1)
    add('sole',sv_*M_,fl(sf_),[np.asarray(sv_[q])[:,[0,2]]*8 for q in fl(sf_)],mw(wsole),'sole',ao=1,flatn=1)
    for v_,f_,u_ in st:add('strap',v_*M_,fl(f_),u_ if sd>0 else [q[::-1] for q in u_],mw(wfrom(v_,8,fk,fw)),'black',ao=1)
