import bpy,numpy as np,sys,json,struct
for d in sys.argv[1:]:
    for l in('ultra','high','medium','low'):
        b=open(f'{d}/{l}.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);tri=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'])
        bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'{d}/{l}.glb');dg=bpy.context.evaluated_depsgraph_get();o=[x for x in bpy.data.objects if x.type=='MESH' and x.parent and any(m and m.name.startswith('shoe') for m in x.data.materials)];r=[]
        for f in(0,30,60,90):bpy.context.scene.frame_set(f);dg.update();r.append(min((x.matrix_world@v.co).z for x in o for v in x.evaluated_get(dg).data.vertices))
        print('CHK',d,l,tri,'bones',len(j['skins'][0]['joints']),[a['name'] for a in j['animations']],'MB',round(len(b)/1e6,2),'shoe',np.round([min(r),max(r)],4).tolist(),flush=True)
