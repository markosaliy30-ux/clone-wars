import bpy,numpy as np,json
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
P=json.load(open('campose.json'));bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='out/ultra.glb');bpy.context.scene.frame_set(0);dg=bpy.context.evaluated_depsgraph_get()
q=Quaternion((P['q'][3],*P['q'][:3]));f=np.tan(np.radians(P['fov']/2));o=P['pos'];b=lambda v:Vector((v[0],-v[2],v[1]))
for px,py in((672,338),(668,332),(676,345),(640,345)):
    d=q@Vector(((px/450-1)*f,-(py/450-1)*f,-1));O,D=b(o),b(d).normalized();h=[]
    for x in bpy.data.objects:
        if x.type!='MESH' or not x.parent:continue
        e=x.evaluated_get(dg);m=e.data;V=[x.matrix_world@v.co for v in m.vertices];t=BVHTree.FromPolygons(V,[p.vertices[:] for p in m.polygons]);s=O.copy()
        for _ in range(6):
            r=t.ray_cast(s,D)
            if r[0] is None:break
            p=m.polygons[r[2]];uv=np.mean([m.uv_layers[0].data[l].uv[:] for l in p.loop_indices],0);n=np.mean([m.corner_normals[l].vector[:] for l in p.loop_indices],0)
            h.append(((r[0]-O).length,x.name,m.materials[p.material_index].name,r[2],uv.round(3).tolist(),'n.view',round(float(-Vector(n)@D),2)));s=r[0]+D*1e-5
    print('PX',px,py);[print('  H',*a) for a in sorted(h)[:6]]
