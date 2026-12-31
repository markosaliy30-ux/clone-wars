import bpy,numpy as np,sys
for d,L in [(d,L) for d in sys.argv[1:] for L in('ultra','high','medium','low')]:
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'{d}/{L}.glb');dg=bpy.context.evaluated_depsgraph_get();bpy.context.scene.frame_set(0);dg.update()
    for x in bpy.data.objects:
        if x.type!='MESH' or not x.data.materials or not x.data.materials[0].name.startswith('hands'):continue
        m=x.evaluated_get(dg).data;u=m.uv_layers[0].data;V=np.array([x.matrix_world@v.co for v in m.vertices]);bad=[p for p in m.polygons if any(min(u[l].uv)<-1e-4 or max(u[l].uv)>1.0001 for l in p.loop_indices)]
        b=np.array([V[list(p.vertices)].mean(0) for p in bad]) if bad else np.zeros((0,3));print('UV',d,L,'faces',len(m.polygons),'outside texture',len(bad),'height range',b[:,2].min().round(3) if len(b) else '-',b[:,2].max().round(3) if len(b) else '-','hand top',V[:,2].max().round(3))
