# lowest posed shoe vertex per level, whole Idle
import bpy,numpy as np,sys
for l in('ultra','high','medium','low'):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'out/{l}.glb');s=bpy.context.scene;r=[]
    o=[x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('shoes')][0]
    for f in np.linspace(*bpy.data.actions[0].frame_range,9):
        s.frame_set(int(round(f)));e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)@np.array(e.matrix_world)[:3,:3].T+np.array(e.matrix_world)[:3,3];r.append(v[:,2].min())
    print('SHOE',l,'min over idle',round(min(r),4),'max',round(max(r),4))
