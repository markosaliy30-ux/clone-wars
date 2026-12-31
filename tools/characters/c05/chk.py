import bpy,numpy as np,sys
for l in('ultra','high','medium','low'):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'out/{l}.glb');dg=bpy.context.evaluated_depsgraph_get();o=[x for x in bpy.data.objects if x.type=='MESH' and len(x.data.vertices)>50 and x.parent];r=[]
    for f in(0,30,60,90):
        bpy.context.scene.frame_set(f);dg.update();r.append(min((x.matrix_world@v.co).z for x in o for v in x.evaluated_get(dg).data.vertices))
    print('CHK',l,'lowest point',np.round(r,4),[a.name for a in bpy.data.actions],sorted(m.name for m in bpy.data.materials),sum(len(p.vertices)-2 for x in o for p in x.data.polygons))
