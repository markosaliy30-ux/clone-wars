pb=ao.pose.bones
for b in pb:b.rotation_mode='QUATERNION'
up=bpy.context.view_layer.update
def aim(b,d,tw=0):
    d=Vector(d).normalized();up();m=pb[b].matrix.copy();cur=m.to_3x3()@Vector((0,1,0));q=cur.rotation_difference(d);R=Matrix.Rotation(tw,3,d)@q.to_matrix()@m.to_3x3().normalized();mm=R.to_4x4();mm.translation=m.translation;pb[b].matrix=mm;up()
def rot(b,ax,a):
    up();m=pb[b].matrix.copy();R=Matrix.Rotation(a,3,Vector(ax))@m.to_3x3().normalized();mm=R.to_4x4();mm.translation=m.translation;pb[b].matrix=mm;up()
ao.animation_data_create();act=bpy.data.actions.new('Idle');ao.animation_data.action=act
n=120
for fr in range(0,n+1,12):
    a=2*np.pi*fr/n;sc.frame_set(fr)
    for b in pb:b.matrix_basis=Matrix()
    br=np.sin(a);sw=np.sin(a+.8)
    rot('spine_02',(1,0,0),-.012*br);rot('spine_03',(1,0,0),-.018*br);rot('spine_01',(0,1,0),.008*sw)
    rot('neck_01',(1,0,0),.016*br);rot('head',(0,0,1),.03*np.sin(a));rot('head',(1,0,0),.012*sw)
    for s_,x in(('l',1),('r',-1)):
        fd=(Vector(pb['foot_'+s_].bone.tail_local)-Vector(pb['foot_'+s_].bone.head_local));fd=Matrix.Rotation(-.12*x,3,'Z')@fd
        aim('thigh_'+s_,(.075*x,-.035,-1));aim('calf_'+s_,(.055*x,.05,-1));aim('foot_'+s_,fd)
        aim('upperarm_'+s_,(.27*x,.03,-1+.0*br));aim('lowerarm_'+s_,(.10*x,-.26-.012*br,-1));aim('hand_'+s_,(.05*x,-.2,-1),tw=.0)
        up();wr=pb['hand_'+s_].head;P_=lambda n:Vector(pb[n+'_'+s_].head)
        pl=(P_('index_01')-P_('pinky_01')).normalized()            # knuckle line
        pn=pl.cross((P_('middle_01')-wr).normalized())*(-x)          # towards the palm, checked below
        if pn.dot(Vector((-x,0,0)))<0:pn=-pn
        want=Vector((-x,.25,0));tw=0
        for fg,c,sp in(('index',.30,.05),('middle',.38,0),('ring',.44,-.04),('pinky',.48,-.09)):
            d0=(P_('middle_01')-wr).normalized();ac=c*.75
            for jn in('01','02','03'):
                aim(f'{fg}_{jn}_{s_}',d0*np.cos(ac)+pn*np.sin(ac)+pl*sp);ac+=c
        d0=(P_('middle_01')-wr).normalized()
        aim('thumb_01_'+s_,d0*.8+pl*.45+pn*.35);aim('thumb_02_'+s_,d0*.93+pl*.2+pn*.3);aim('thumb_03_'+s_,d0*.95+pl*.02+pn*.35)
    up();dz=pb['ball_l'].bone.head_local.z-pb['ball_l'].head.z;m=pb['pelvis'].matrix.copy();m.translation.z+=dz;pb['pelvis'].matrix=m;up()
    for b in pb:
        b.keyframe_insert('rotation_quaternion',frame=fr);
        if b.name=='pelvis':b.keyframe_insert('location',frame=fr)
sc.frame_start=0;sc.frame_end=n;sc.frame_set(0)
for o in bpy.data.objects:
    if o.type=='MESH': o.data.validate()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'out/{LOD}.glb'),export_format='GLB',export_image_format='WEBP',export_image_quality=(80,84,85,85)[LQ],export_animations=True,export_yup=True,export_tangents=False)
print(os.path.getsize(f'out/{LOD}.glb')/1e6,'MB')
