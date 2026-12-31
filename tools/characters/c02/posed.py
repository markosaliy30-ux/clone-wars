# lowest point of the shoes, resting and through Idle, plus the number of head/tee points outside the hoodie
import bpy,sys,numpy as np
for l in('ultra','high','medium','low'):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'out/{l}.glb');sc=bpy.context.scene;r=[]
    sh=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('shoes')]
    raw=min(v.co.y if False else (o.matrix_world@v.co).z for o in sh for v in o.data.vertices)
    for fr in(0,24,48,72,96):
        sc.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get();r.append(min((o.matrix_world@v.co).z for o in sh for v in o.evaluated_get(dg).to_mesh().vertices))
    print('LOW',l,'rest',round(raw,4),'idle',np.round(r,4))
