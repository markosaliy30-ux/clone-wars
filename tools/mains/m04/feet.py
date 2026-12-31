import bpy,numpy as np
for l in('ultra','high','medium','low'):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'out/{l}.glb');s=bpy.context.scene;r=[];tp=[]
    for f in np.linspace(*bpy.data.actions[0].frame_range,9):
        s.frame_set(int(round(f)))
        for n,a,k in(('shoes',r,np.min),('hair',tp,np.max)):
            o=[x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith(n)][0];e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)@np.array(e.matrix_world)[:3,:3].T+np.array(e.matrix_world)[:3,3];a.append(k(v[:,2]))
    print('FEET',l,'min',round(min(r),4),'max',round(max(r),4),'top of hair',round(max(tp),3),'actions',[a.name for a in bpy.data.actions],'loop',bpy.data.actions[0].frame_range[:])
