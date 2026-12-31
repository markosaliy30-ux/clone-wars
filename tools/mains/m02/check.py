import bpy,numpy as np,json
ref={}
def rest(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f);a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    return a,{b.name:(b.parent.name if b.parent else '') for b in a.data.bones}
_,R=rest('../../chars/c08/out/high.glb');s=json.load(open('mh/rig.json'))
E=[f'{b}2_{x}' for x in 'lr' for b in('upperarm','lowerarm','hand')]
for l in('ultra','high','medium','low'):
    a,B=rest(f'out/{l}.glb');std={k:v for k,v in B.items() if k not in E};sc=bpy.context.scene
    act=bpy.data.actions;mats=sorted({m.name for o in bpy.data.objects if o.type=='MESH' for m in o.data.materials});lo=[]
    mv=0;p0=None
    sh=[o for o in bpy.data.objects if o.name.startswith('shoes')][0];top=0
    for f in np.linspace(*act[0].frame_range,9):
        sc.frame_set(int(round(f)));dg=bpy.context.evaluated_depsgraph_get()
        for o in bpy.data.objects:
            if o.type!='MESH':continue
            e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)@np.array(e.matrix_world)[:3,:3].T+np.array(e.matrix_world)[:3,3]
            if o is sh:lo.append(v[:,2].min())
            if o.name.startswith('hair'):top=max(top,v[:,2].max())
        p=np.array([b.head[:] for b in a.pose.bones]);mv=max(mv,0 if p0 is None else np.abs(p-p0).max());p0=p if p0 is None else p0
    print(l,'bones',len(B),'standard identical to c08:',std==R,'and rig.json:',{k:v['parent'] for k,v in s.items()}==std,'extra parents',{k:B[k] for k in E if k in B},'actions',[x.name for x in act],'idle motion cm',round(mv*100,1),'sole',round(min(lo),4),round(max(lo),4),'height',round(top,3),mats,'meshes',sum(o.type=='MESH' for o in bpy.data.objects))
