# checks: bones, Idle, and the lower arms posed together with the shoulders. python pose.py [lod]
import bpy,numpy as np,sys,json,math
from mathutils import Matrix,Vector
l=sys.argv[1] if len(sys.argv)>1 else 'ultra'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'out/{l}.glb');s=bpy.context.scene;ao=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];pb=ao.pose.bones;pb_=pb
up=bpy.context.view_layer.update
n_=len(pb);print('bones',n_,[a.name for a in bpy.data.actions])
src=open('idle.py').read().split("if 'parts'")[0];import os
ao.animation_data_clear()
exec(src)
P=[('hang',(.10,.10,-1),(.10,-.2,-1)),('out',(1,0,.05),(1,-.1,.1)),('fwd',(.2,-1,-.1),(.05,-1,.1)),('up',(.75,-.1,.7),(.5,-.2,.85)),('punch',(.1,-.9,-.3),(0,-1,.2))]
UP=[('down',(.27,.05,-1)),('down',(.4,0,-1)),('fwd',(.3,-1,0)),('up',(.5,-.1,.9)),('out',(1,.1,0))]
R=[]
import mathutils
act=bpy.data.actions.new('Idle');ao.animation_data_create();ao.animation_data.action=act
for i,((n,a,b),(m,u)) in enumerate(zip(P,UP)):
    for q in pb:q.rotation_mode='QUATERNION';q.matrix_basis=Matrix()
    standard(0,120,.40)
    if i==4:rot('spine_02',(0,0,1),.5);rot('spine_01',(1,0,0),.25)
    for s_,x in(('l',1),('r',-1)):
        if m!='down':aim('clavicle_'+s_,(1*x,.1,{'up':.6,'fwd':.05,'out':.1}[m]))
        aim('upperarm_'+s_,(u[0]*x,u[1],u[2]));aim('lowerarm_'+s_,(u[0]*x*.8,u[1]-.3,u[2]));aim('hand_'+s_,(u[0]*x*.8,u[1]-.3,u[2]))
        aim('upperarm2_'+s_,(a[0]*x,a[1],a[2]));aim('lowerarm2_'+s_,(b[0]*x,b[1],b[2]));aim('hand2_'+s_,(b[0]*x,b[1],b[2]))
    for q in pb:q.keyframe_insert('rotation_quaternion',frame=i*30);q.keyframe_insert('location',frame=i*30)
s.frame_start=0;s.frame_end=(len(P)-1)*30
for a in list(bpy.data.actions):
    if a!=act:bpy.data.actions.remove(a)
os.makedirs('site/models/pose',exist_ok=True);bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'site/models/pose/ultra.glb'),export_format='GLB',export_animations=True)
