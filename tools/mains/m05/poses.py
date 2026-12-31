# test poses: python poses.py LEVEL...  -> site/models/p_<pose>/<level>.glb (single-frame Idle) and clay sheet
import bpy,sys,os,numpy as np,cv2
from mathutils import Matrix,Vector
from quick import shade
CH=dict(upperarm='lowerarm',lowerarm='hand',thigh='calf',calf='foot',foot='ball',clavicle='upperarm',hand='middle_01')
def setup(l):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'out/{l}.glb');return [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
up=lambda:bpy.context.view_layer.update()
def aim(ao,b,d):
    pb=ao.pose.bones;up();s=b[-2:];c=pb[CH[b[:-2]]+s];h=pb[b].head.copy();cur=(c.head-h).normalized();R=cur.rotation_difference(Vector(d).normalized()).to_matrix();rot(ao,b,R)
def rot(ao,b,R):
    pb=ao.pose.bones;up();m=pb[b].matrix.copy();q=(R@m.to_3x3()).to_4x4();q.translation=m.translation;pb[b].matrix=q;up()
R_=lambda a,ax:Matrix.Rotation(np.radians(a),3,ax)
def fist(ao,s):
    pb=ao.pose.bones
    for f in('index','middle','ring','pinky'):
        for j,a in(('01',55),('02',75),('03',50)):
            up();b=pb[f'{f}_{j}_{s}'];h=(pb[f'pinky_01_{s}'].head-pb[f'index_01_{s}'].head).normalized();rot(ao,b.name,Matrix.Rotation(np.radians(a)*(1 if s=='r' else 1)*SG[s],3,h))
SG=dict(l=1,r=-1)
def legs(ao,p):
    for s in'lr':
        pb=ao.pose.bones;up();fd=pb['ball_'+s].bone.head_local-pb['foot_'+s].bone.head_local
        aim(ao,'thigh_'+s,p[s][0]);aim(ao,'calf_'+s,p[s][1]);aim(ao,'foot_'+s,p[s][2] if len(p[s])>2 else fd)
def arms(ao,p):
    for s in'lr':
        if len(p[s])>2:rot(ao,'clavicle_'+s,p[s][2])
        aim(ao,'upperarm_'+s,p[s][0]);aim(ao,'lowerarm_'+s,p[s][1]);aim(ao,'hand_'+s,p[s][1])
def tails(ao,a):                                              # loose ends hang down again, as the game's swing would do
    pb=ao.pose.bones
    for s in'lr':
        for i in(1,2,3):
            b=f'belttail_{s}_0{i}';up();y=(pb[b].tail-pb[b].head).normalized() if False else None
def punch(ao):
    rot(ao,'spine_02',R_(10,'Z'));rot(ao,'spine_03',R_(12,'Z'));rot(ao,'head',R_(-20,'Z'))
    legs(ao,dict(l=[(.10,-.62,-.78),(.02,.12,-1)],r=[(-.22,.55,-.8),(-.12,.42,-.9)]));arms(ao,dict(r=[(.10,-1,-.02),(.12,-1,.02),R_(12,'Z')],l=[(.25,.75,-.62),(-.03,-.98,.05)]));[fist(ao,s) for s in'lr']
def up2(ao):
    legs(ao,dict(l=[(.09,-.03,-1),(.07,.05,-1)],r=[(-.09,-.03,-1),(-.07,.05,-1)]));arms(ao,dict(l=[(.42,-.05,1),(.05,-.12,1),R_(-24,'Y')],r=[(-.42,-.05,1),(-.05,-.12,1),R_(24,'Y')]))
def kick(ao):
    rot(ao,'pelvis',R_(12,'X'));rot(ao,'spine_01',R_(4,'X'));rot(ao,'head',R_(-14,'X'))
    legs(ao,dict(l=[(.06,-1,.30),(.02,-.94,.42),(0,-.55,.85)],r=[(-.06,.02,-1),(-.06,.05,-1)]));arms(ao,dict(l=[(.45,-.25,-.8),(-.25,-.85,.55)],r=[(-.45,-.25,-.8),(.25,-.85,.55)]));[fist(ao,s) for s in'lr']
def stance(ao):
    legs(ao,dict(l=[(.82,-.35,-.62),(.05,.12,-1)],r=[(-.82,-.35,-.62),(-.05,.12,-1)]));arms(ao,dict(l=[(.3,.72,-.62),(-.05,-.98,.05)],r=[(-.3,.72,-.62),(.05,-.98,.05)]));[fist(ao,s) for s in'lr']
P=dict(punch=punch,armsup=up2,kick=kick,stance=stance)
if __name__=='__main__':
    lv=sys.argv[1].split(',');rows=[]
    for l in lv:
        for n,f in P.items():
            ao=setup(l);pb=ao.pose.bones;ao.animation_data_clear();[bpy.data.actions.remove(a) for a in list(bpy.data.actions)]
            for b in pb:b.matrix_basis=Matrix();b.rotation_mode='QUATERNION'
            f(ao);up();lo=min(pb['ball_l'].head.z-pb['ball_l'].bone.head_local.z,pb['ball_r'].head.z-pb['ball_r'].bone.head_local.z);m=pb['pelvis'].matrix.copy();m.translation.z-=lo;pb['pelvis'].matrix=m;up()
            for s in'lr':                                     # belt ends hang from the knot in front of whatever is below them
                for i in(1,2,3):
                    b=pb[f'belttail_{s}_0{i}'];t=pb['thigh_l'];
                    if n=='kick':rot(ao,b.name,Matrix.Rotation(np.radians([-34,-14,-4][i-1]),3,'X'))
                    elif n=='punch' and s=='l':rot(ao,b.name,Matrix.Rotation(np.radians([-24,-4,0][i-1]),3,'X'))
                    elif n=='stance':rot(ao,b.name,Matrix.Rotation(np.radians([-12,2,0][i-1]),3,'X'))
            dg=bpy.context.evaluated_depsgraph_get();mm=[]
            for o in bpy.data.objects:
                if o.type=='MESH' and o.name!='Icosphere' and not o.name.startswith(('hair','lash')):
                    me=o.evaluated_get(dg).to_mesh();v=np.array([o.matrix_world@x.co for x in me.vertices]);mm.append((o.name,np.c_[v[:,0],v[:,2],-v[:,1]],[list(p.vertices) for p in me.polygons]))
            cl=[(60,60,220) if a.startswith(('belt','headband')) else (150,205,150) if a.startswith('trous') else (150,175,225) if a.startswith(('head','hands')) else (240,240,240) for a,_,_ in mm]
            rows.append(np.hstack([shade([(v,f) for _,v,f in mm],y,620,1.0,250,cols=cl) for y in(25,90,-150)]))
            for b in pb:b.keyframe_insert('rotation_quaternion',frame=0);b.keyframe_insert('location',frame=0)
            ao.animation_data.action.name='Idle';ob=[o for o in bpy.data.objects if o.name=='Icosphere'];[bpy.data.objects.remove(o) for o in ob]
            os.makedirs(f'site/models/p_{n}',exist_ok=True);bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'site/models/p_{n}/{l}.glb'),export_format='GLB',export_animations=True)
    k=len(P);cv2.imwrite('pq.png',np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]))
