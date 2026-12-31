# contact sheet of seeded ICT identities (Cycles, clay)
import bpy,sys,numpy as np,cv2
D=np.load('ict.npz');v=D['v'].astype(float);I=D['I'].astype(float);m=D['mat']<=1
F=[[a for a in q if a>=0] for q in D['F'][m]]
seeds=eval(sys.argv[1]);amp=float(sys.argv[2])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=1
C=lambda p:np.c_[p[:,0],-p[:,2],p[:,1]]
ml=bpy.data.materials.new('c');ml.use_nodes=True;ml.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.55,.42,.35,1)
n=len(seeds)
for k,s in enumerate(seeds):
    r=np.random.RandomState(s);x=r.randn(100)*amp
    V=v+np.tensordot(x,I,1);
    for j,a in enumerate((0,.7)):
        q=V.copy();c,z=np.cos(a),np.sin(a);q=np.c_[q[:,0]*c+q[:,2]*z,q[:,1],-q[:,0]*z+q[:,2]*c]
        me=bpy.data.meshes.new('h');me.from_pydata((C(q)+[(k%6)*24,0,-(k//6*2+j)*34]).tolist(),[],F);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(ml);o=bpy.data.objects.new('h',me);sc.collection.objects.link(o)
nr=(n+5)//6*2
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=max(144,nr*34);co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);co.location=(60,-300,-(nr-1)*17-2);co.rotation_euler=(np.pi/2,0,0);sc.camera=co
for e,rt in((3,(.9,.2,-.5)),(1.2,(1.1,0,.9))):
    l=bpy.data.lights.new('s','SUN');l.energy=e;lo=bpy.data.objects.new('s',l);lo.rotation_euler=rt;sc.collection.objects.link(lo)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.25,.28,1)
sc.render.resolution_x=1300;sc.render.resolution_y=int(1300*nr*34/144);sc.render.filepath='/'.join(__file__.split('/')[:-1] or ['.'])+'/heads.png'
cam.ortho_scale=max(144,nr*34);bpy.ops.render.render(write_still=True)
