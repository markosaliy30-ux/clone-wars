exec(open('base.py').read())
import pickle
from dbg import shade
from scipy.ndimage import gaussian_filter1d as gf
from scipy.spatial import cKDTree as KD
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.gravity=(0,-9.81,0)
C_=np.load('g_col.npz');cv,cf=C_['v'],C_['f']
def mkob(n,v,f):
    me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f]);ob=bpy.data.objects.new(n,me);sc.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;return ob
def col(ob,th=.004):
    bpy.context.view_layer.objects.active=ob;ob.modifiers.new('c','COLLISION');ob.collision.thickness_outer=th;ob.collision.cloth_friction=8
def simulate(ob,pin,frames,shrink,bend=.3,mass=.25,dist=.004,selfc=False,smooth=0,ten=20,vary=None):
    g=ob.vertex_groups.new(name='pin')
    for i,w in enumerate(pin):
        if w>0:g.add([i],float(w),'REPLACE')
    if vary is not None:
        g2=ob.vertex_groups.new(name='sh')
        for i,w in enumerate(vary):g2.add([i],float(w),'REPLACE')
    m=ob.modifiers.new('cl','CLOTH');c=m.settings;c.vertex_group_mass='pin';c.quality=9;c.mass=mass;c.tension_stiffness=c.compression_stiffness=ten;c.shear_stiffness=ten*.5;c.bending_stiffness=bend;c.air_damping=2;c.shrink_min=shrink
    if vary is not None:c.vertex_group_shrink='sh';c.shrink_min=0;c.shrink_max=shrink
    c.tension_damping=c.compression_damping=15;m.collision_settings.distance_min=dist;m.collision_settings.collision_quality=4;m.collision_settings.use_self_collision=selfc;m.collision_settings.self_distance_min=.004
    m.point_cache.frame_start=1;m.point_cache.frame_end=frames;sc.frame_start=1;sc.frame_end=frames
    for fr in range(1,frames+1):sc.frame_set(fr)
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();a=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)
YS=1.055
co_=mkob('col',cv,cf);col(co_)
r=np.load('g_robe.npz');v=r['v'];f=[list(q[q>=0]) for q in r['f']];LL=pickle.load(open('g_loops.pkl','rb'))
bl=np.zeros(len(v),bool);bl[np.concatenate(LL)]=1;d=KD(v[bl]).query(v)[0]
pin=np.clip(1-d/.03,0,1);pin=np.maximum(pin,np.clip((YS+.045-v[:,1])/.02,0,1))
if 'robe' in sys.argv:
    # extra length above the sash so the cloth blouses over it
    w=np.clip((v[:,1]-YS-.03)/.02,0,1)*np.clip((1.40-v[:,1])/.12,.35,1)
    ob=mkob('robe',v,f);v1=simulate(ob,pin,45,-.10,bend=.6,vary=w);np.savez('s_robe.npz',v=v1,f=r['f'],bd=bl);print('robe',np.abs(v1-v).max())
    shade([(cv,cf,(130,160,200)),(v1,f,(60,60,170))],'d2.png',h=.75,c=(0,1.27,.02))
# ---- hull radius round the hips, as a function of the angle
c0=np.array([0,0,.025]);b=V[bodyv]
def hull(y0,y1,n=96,ex=0):
    q=b[(b[:,1]>y0)&(b[:,1]<y1)&(np.abs(b[:,0])<.3)]-c0
    if y0>.9:q=q[np.abs(q[:,0])<.22]
    th=np.linspace(0,2*np.pi,n,endpoint=False);D=np.c_[np.sin(th),np.cos(th)];h=(q[:,[0,2]]@D.T).max(0)
    # support function -> radius
    R=np.array([min(h[j]/max(D[i]@D[j],1e-3) for j in range(n) if D[i]@D[j]>.05) for i in range(n)]);return R+ex
def lerpR(R,t):n=len(R);return np.interp(t/(2*np.pi)*n,np.arange(n+1),np.r_[R,R[0]],period=n)
if 'pants' in sys.argv:
    # two wide tubes sharing a crotch: grid per leg, waist ring split at the middle
    NY,NT=120,132;TOP=YS+.02;CR=RT('thigh_l')[1]-.085;HEM=.055
    legs=[]
    ys=np.r_[np.linspace(TOP,CR,38),np.linspace(CR,HEM,NY-38+1)[1:]]
    Rw=hull(YS-.03,YS+.03,ex=.006);Rh=hull(.86,1.0,ex=.03)
    hipx,knx,anx=RT('thigh_l'),RT('calf_l'),RT('foot_l')
    P=np.zeros((NY,NT,3));tt=np.linspace(0,2*np.pi,NT,endpoint=False)
    for k,y in enumerate(ys):
        if y>=CR:
            u=(TOP-y)/(TOP-CR);e=ss_(u) if 0 else u*u*(3-2*u)
            # D shaped half ring: outer arc then the inner wall on x=0
            R=Rw*(1-min(1,u*2))+Rh*min(1,u*2)
            na=int(NT*.72);a=np.linspace(0,np.pi,na);r_=lerpR(R,a)+.011*u*np.cos(a*12);arc=np.c_[r_*np.sin(a),np.full(na,y),r_*np.cos(a)+c0[2]]
            z=np.linspace(arc[-1,2],arc[0,2],NT-na+2)[1:-1];q=np.vstack([arc,np.c_[np.full(len(z),.0),np.full(len(z),y),z]])
            q[:,0]=np.maximum(q[:,0],0);P[k]=q;last=q
        else:
            u=(CR-y)/(CR-HEM);c=(hipx+(knx-hipx)*np.clip((hipx[1]-y)/(hipx[1]-knx[1]),0,1)) if y>knx[1] else knx+(anx-knx)*np.clip((knx[1]-y)/(knx[1]-anx[1]),0,1)
            c=np.array([np.interp(y,[HEM,.50,CR],[.203,.170,.135]),y,c[2]+.01]);na=int(NT*.72);a=np.r_[np.linspace(0,np.pi,na),np.linspace(np.pi,2*np.pi,NT-na+2)[1:-1]]
            rr=.121+.010*np.sin(u*np.pi)+.006*np.cos(a*9+1);rr=np.where(np.sin(a)<0,np.minimum(rr,(c[0]-.006)/np.maximum(-np.sin(a),1e-3)),rr);cir=np.c_[c[0]+rr*np.sin(a),np.full(NT,y),c[2]+rr*1.08*np.cos(a)]
            e=min(1,u/.42);e=e*e*(3-2*e);q=last*(1-e)+cir*e;q[:,1]=y;P[k]=q
    v=P.reshape(-1,3);f=[[k*NT+j,(k+1)*NT+j,(k+1)*NT+(j+1)%NT,k*NT+(j+1)%NT] for k in range(NY-1) for j in range(NT)]
    q=v[np.array(f[0])];
    # mirror, weld the shared middle wall by dropping it: faces with every vertex on x=0 are removed
    v2=np.vstack([v,v*[-1,1,1]]);n=len(v);f2=f+[[x+n for x in q[::-1]] for q in f];f2=[q for q in f2 if not all(abs(v2[x,0])<1e-6 for x in q)]
    uv=np.zeros((len(v),2));sl=np.linspace(0,1,NT,endpoint=False);uv[:,0]=np.tile(sl,NY);uv[:,1]=np.repeat(1-(TOP-ys)/(TOP-HEM),NT)
    kt=KD(v2);pairs=kt.query_pairs(1e-5);mp=np.arange(len(v2))
    for a,b_ in pairs:mp[max(a,b_)]=min(a,b_)
    f3=[[mp[x] for x in q] for q in f2];f3u=[(q,[u for u in q]) for q in f2]
    ids=np.unique(np.concatenate(f3));re=-np.ones(len(v2),int);re[ids]=np.arange(len(ids));vv=v2[ids];fs=[];fu=[]
    for q,(o,_) in zip(f3,f3u):
        if len(set(q))<3:continue
        t=np.array([uv[x%n] for x in o]);
        if t[:,0].max()-t[:,0].min()>.5:t[t[:,0]<.5,0]+=1
        t[:,0]=t[:,0]*.5+(.5 if o[0]>=n else 0) if 0 else t[:,0];fs.append([re[x] for x in q]);fu.append((t,o[0]>=n))
    # orientation
    from mathutils import Vector as Vc
    pin=np.clip((vv[:,1]-(TOP-.035))/.02,0,1);ob=mkob('pants',vv,fs)
    v1=simulate(ob,pin,60,-.03,bend=2.5,mass=.3,ten=45)
    pickle.dump((v1,fs,fu),open('s_pants.pkl','wb'));print('pants',len(v1),np.abs(v1-vv).max(),v1.min(0),v1.max(0))
    pv,pf=v1,fs
if 'skirt' in sys.argv:
    pv,pf,_=pickle.load(open('s_pants.pkl','rb'));sc.collection.objects.unlink(co_);
    po=mkob('pc',pv,pf);col(po,.003)
    NT,NY=170,52;TOP=YS+.01;HEM=.785;Rw=hull(YS-.03,YS+.03,ex=.012)
    # outside of the trousers near the hip
    q=pv[(pv[:,1]>.76)&(pv[:,1]<1.02)]-c0;th=np.linspace(0,2*np.pi,96,endpoint=False);D=np.c_[np.sin(th),np.cos(th)];h=(q[:,[0,2]]@D.T).max(0);Rh=np.array([min(h[j]/max(D[i]@D[j],1e-3) for j in range(96) if D[i]@D[j]>.05) for i in range(96)])+.012
    a0,a1=np.radians(-38),np.radians(360+14)                       # the ends overlap across the front
    a=np.linspace(a0,a1,NT);P=np.zeros((NY,NT,3))
    for k,y in enumerate(np.linspace(TOP,HEM,NY)):
        u=min(1,(TOP-y)/.09);u=u*u*(3-2*u);R=lerpR(Rw*(1-u)+Rh*u,a%(2*np.pi));lift=.010*np.clip((a-np.radians(300))/np.radians(50),0,1);g=max(0,(TOP-.05-y)/.20);w0=a+.10*g*np.sin(a*3+1);rr=R+lift+.030*g+u*(.0035*np.cos(w0*17+1.3*np.sin(a*2))+.0065*g*np.cos(w0*9+1.1*np.sin(a*3))+.003*g*np.sin(w0*23));y=y+.006*g*np.sin(a*5+.6)
        P[k]=np.c_[rr*np.sin(a),np.full(NT,y),rr*np.cos(a)+c0[2]]
    v=P.reshape(-1,3);f=[[k*NT+j,(k+1)*NT+j,(k+1)*NT+j+1,k*NT+j+1] for k in range(NY-1) for j in range(NT-1)]
    v1=v
    np.savez('s_skirt.npz',v=v1,f=np.array(f),NT=NT,NY=NY);print('skirt',np.abs(v1-v).max(),v1.min(0),v1.max(0))
    r=np.load('s_robe.npz');shade([(r['v'],r['f'],(60,60,170)),(pv,pf,(190,200,210)),(v1,f,(60,60,150))],'d3.png',h=1.5,c=(0,.75,.02),S=900)
