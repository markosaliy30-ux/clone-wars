# find stray spikes: long triangles in the posed glb? here: coat verts far from neighbours, by hem/cuff
import bpy,sys,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=sys.argv[1]);bpy.context.scene.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type!='MESH':continue
    e=o.evaluated_get(dg);m=e.to_mesh();c=np.array([e.matrix_world@v.co for v in m.vertices]);r=np.array([v.co for v in o.data.vertices])
    E=np.array([x.vertices[:] for x in m.edges]);L=np.linalg.norm(c[E[:,0]]-c[E[:,1]],axis=1);L0=np.linalg.norm(r[E[:,0]]-r[E[:,1]],axis=1);k=np.where((L>2.2*L0)&(L>.03))[0]
    print(o.name,len(m.vertices),c.min(0).round(3),c.max(0).round(3),'stretched',len(k),[c[E[i]].round(2).tolist() for i in k[:6]])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];print('bones',len(a.data.bones),'actions',[x.name for x in bpy.data.actions])
