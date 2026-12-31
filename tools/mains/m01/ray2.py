import bpy,sys,numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='out/high.glb');bpy.context.scene.frame_set(1)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name in('Icosphere',)];bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();c=Vector((0,1.15,1.72))
for y in np.arange(1.60,1.50,-.004):
    r=''
    for x in np.arange(-.05,.05,.004):
        d=(Vector((x,.14,y))-c).normalized();k=bpy.context.scene.ray_cast(dg,c,d);r+=(k[4].name[0] if k[0] else '.') if k[0] and k[2].dot(d)<0 else (k[4].name[0].upper() if k[0] else '.')
    print(round(y,3),r)
