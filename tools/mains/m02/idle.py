pb=ao.pose.bones
for b in pb:b.rotation_mode='QUATERNION'
up=bpy.context.view_layer.update
def aim(b,d,tw=0):
    d=Vector(d).normalized();up();m=pb[b].matrix.copy();cur=m.to_3x3()@Vector((0,1,0));q=cur.rotation_difference(d);R=Matrix.Rotation(tw,3,d)@q.to_matrix()@m.to_3x3().normalized();mm=R.to_4x4();mm.translation=m.translation;pb[b].matrix=mm;up()
def rot(b,ax,a):
    up();m=pb[b].matrix.copy();R=Matrix.Rotation(a,3,Vector(ax))@m.to_3x3().normalized();mm=R.to_4x4();mm.translation=m.translation;pb[b].matrix=mm;up()
def standard(fr,n,abd=.27):
    a=2*np.pi*fr/n;br=np.sin(a);sw=np.sin(a+.8)
    rot('spine_02',(1,0,0),-.012*br);rot('spine_03',(1,0,0),-.018*br);rot('spine_01',(0,1,0),.008*sw)
    rot('neck_01',(1,0,0),.016*br);rot('head',(0,0,1),.03*np.sin(a));rot('head',(1,0,0),.012*sw)
    for s_,x in(('l',1),('r',-1)):
        fd=(Vector(pb['foot_'+s_].bone.tail_local)-Vector(pb['foot_'+s_].bone.head_local));fd=Matrix.Rotation(-.12*x,3,'Z')@fd
        aim('thigh_'+s_,(.075*x,-.035,-1));aim('calf_'+s_,(.055*x,.05,-1));aim('foot_'+s_,fd)
        aim('upperarm_'+s_,(abd*x,.05,-1));aim('lowerarm_'+s_,((abd-.17)*x,-.26-.012*br,-1));aim('hand_'+s_,((abd-.22)*x,-.2,-1))
        up();wr=pb['hand_'+s_].head;P_=lambda n:Vector(pb[n+'_'+s_].head)
        pl=(P_('index_01')-P_('pinky_01')).normalized();pn=pl.cross((P_('middle_01')-wr).normalized())*(-x)
        if pn.dot(Vector((-x,0,0)))<0:pn=-pn
        for fg,c,sp in(('index',.30,.05),('middle',.38,0),('ring',.44,-.04),('pinky',.48,-.09)):
            d0=(P_('middle_01')-wr).normalized();ac=c*.75
            for jn in('01','02','03'):aim(f'{fg}_{jn}_{s_}',d0*np.cos(ac)+pn*np.sin(ac)+pl*sp);ac+=c
        d0=(P_('middle_01')-wr).normalized();aim('thumb_01_'+s_,d0*.8+pl*.45+pn*.35);aim('thumb_02_'+s_,d0*.93+pl*.2+pn*.3);aim('thumb_03_'+s_,d0*.95+pl*.02+pn*.35)
def second(fr,n):
    # relaxed: elbow about 35 degrees, hands low and a little forward, palms in
    a=2*np.pi*fr/n
    for s_,x in(('l',1),('r',-1)):
        b=np.sin(a-.6-.5*(x<0))
        aim('upperarm2_'+s_,(.31*x,-.33,-.88+.006*b));aim('lowerarm2_'+s_,(.13*x,-.80,-.55+.02*b));aim('hand2_'+s_,(.02*x,-.74,-.66+.02*b));up()
        kn=Vector(pb['index_01_'+s_].bone.head_local)-Vector(pb['pinky_01_'+s_].bone.head_local);h=pb['hand2_'+s_];R=h.matrix.to_3x3()@h.bone.matrix_local.to_3x3().inverted();k=R@kn;d=(h.matrix.to_3x3()@Vector((0,1,0))).normalized()
        w=Vector((-.12*x,-.35,1.));k=(k-d*k.dot(d)).normalized();w=(w-d*w.dot(d)).normalized();rot('hand2_'+s_,tuple(d),float(np.arctan2(d.dot(k.cross(w)),k.dot(w))))
if 'parts' in globals():
    ao.animation_data_create();act=bpy.data.actions.new('Idle');ao.animation_data.action=act;n=120
    for fr in range(0,n+1,12):
        sc.frame_set(fr)
        for b in pb:b.matrix_basis=Matrix()
        standard(fr,n,.38);second(fr,n);rot('head',(1,0,0),.105)
        up();dz=pb['ball_l'].bone.head_local.z-pb['ball_l'].head.z;m=pb['pelvis'].matrix.copy();m.translation.z+=dz+.005;pb['pelvis'].matrix=m;up()
        for b in pb:
            b.keyframe_insert('rotation_quaternion',frame=fr)
            if b.name=='pelvis':b.keyframe_insert('location',frame=fr)
    sc.frame_start=0;sc.frame_end=n;sc.frame_set(0)
