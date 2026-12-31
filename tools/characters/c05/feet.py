import sys
M="for o in bpy.data.objects:\n    if o.type=='MESH': o.data.validate()"
N="""# feet on the ground: lift the finished model (not the Root bone) by the depth of the soles
_up=-float(shoe_min)
for o in bpy.data.objects:
    if o.type=='MESH':o.data.transform(Matrix.Translation((0,0,_up)))
bpy.ops.object.select_all(action='DESELECT');ao.select_set(True);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
_ht={b.name:(b.head.copy(),b.tail.copy()) for b in ad.edit_bones if b.name!='Root'}
for _b,(_h0,_t0) in _ht.items():ad.edit_bones[_b].head=_h0+Vector((0,0,_up));ad.edit_bones[_b].tail=_t0+Vector((0,0,_up))
bpy.ops.object.mode_set(mode='OBJECT');sc.frame_set(0)
"""
for f in sys.argv[1:]:
    s=open(f).read();assert s.count(M)==1 and '_up=' not in s,f;open(f,'w').write(s.replace(M,N+M));print('patched',f)
