import bpy,sys,numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='out/high.glb');bpy.context.scene.frame_set(1)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name=='Icosphere'];bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();c=Vector((0,1.15,1.67))
for y in np.arange(1.50,1.60,.008):
    d=(Vector((-.01,.12,y))-c).normalized();p=c.copy();h=[]
    for _ in range(5):
        k=bpy.context.scene.ray_cast(dg,p,d)
        if not k[0]:break
        h.append((k[4].name,round(k[1].y,3),round(k[1].z,3)));p=k[1]+d*.0004
    print(round(y,3),h)
