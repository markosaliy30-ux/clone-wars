import bpy,numpy as np,json
from body import BN,Ci
from quick import shade;import cv2
ims=[]
for l in('ultra','high','medium','low'):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'out/{l}.glb');ao=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];b=[x.name for x in ao.data.bones];ms=[o for o in bpy.data.objects if o.type=='MESH' and o.name!='Icosphere'];sc=bpy.context.scene
    print(l,'std bones',sum(x in b for x in BN),'/',len(BN),'extra',len(set(b)-set(BN)),'actions',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions],'mats',sorted({m.name for o in ms for m in o.data.materials}))
    for fr in(0,24,48,72,96):
        sc.frame_set(int(fr*sc.render.fps/30));dg=bpy.context.evaluated_depsgraph_get();mm=[];lo=9;hi=-9
        for o in ms:
            e=o.evaluated_get(dg);me=e.to_mesh();v=Ci(np.array([o.matrix_world@x.co for x in me.vertices]));mm.append((o.name,v,[list(p.vertices) for p in me.polygons]));lo=min(lo,v[:,1].min());hi=max(hi,v[:,1].max())
        if fr in(0,48):print('  frame',fr,'y',round(lo,4),round(hi,4))
        if l=='ultra' and fr in(24,72):
            for y in(90,205):ims.append(shade([(v,f) for n,v,f in mm if not n.startswith('hair')],y,900,cols=[(60,60,220) if n.startswith(('belt','headband')) else (235,235,235) for n,v,f in mm if not n.startswith('hair')]))
cv2.imwrite('q.png',np.hstack(ims))
