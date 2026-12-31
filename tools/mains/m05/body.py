import bpy
import json,numpy as np,os
from mathutils import Matrix,Vector,Quaternion
P='packs/'
V=[];F=[];G=[];Tt=[];FT=[];g=''
for l in open('mh/base.obj'):
    if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('vt '):Tt.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('g '):g=l.split()[1]
    elif l.startswith('f '):
        q=[x.split('/') for x in l.split()[1:]];F.append([int(a[0])-1 for a in q]);FT.append([int(a[1])-1 for a in q]);G.append(g)
V=np.array(V);Tt=np.array(Tt)
def targ(n,w):
    for l in open(f'mh/t/{n}.target'):
        if l[0]=='#' or not l.strip():continue
        a=l.split();V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
targ('caucasian',1);targ('avg',.35);targ('heavy',.06);targ('muscle',.62);targ('tall',.07)
G=np.array(G);bodyv=np.unique(np.concatenate([F[i] for i in np.where(G=='body')[0]]))
V[:,1]-=V[bodyv,1].min();V*=.1
joint={n:V[np.unique(np.concatenate([F[i] for i in np.where(G==n)[0]]))].mean(0) for n in set(G) if n.startswith('joint')}
rig=json.load(open('mh/rig.json'));W=json.load(open('mh/weights.json'))['weights'];BN=list(rig);bi={b:i for i,b in enumerate(BN)}
WM=np.zeros((len(V),len(BN)))
for b,l in W.items():
    if b in bi:
        for i,w in l: WM[i,bi[b]]=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-9)
def cloth(d,obj,mh):
    sc={};R=[];on=False
    for l in open(f'{d}/{mh}'):
        a=l.split()
        if not a:continue
        if a[0] in('x_scale','y_scale','z_scale'):
            ax='xyz'.index(a[0][0]);sc[ax]=abs(V[int(a[1]),ax]-V[int(a[2]),ax])/(float(a[3]))
        elif a[0]=='verts':on=True
        elif on and (a[0].isdigit()):R.append(a)
        elif on:break
    s=np.array([sc[0],sc[1],sc[2]]);v=[];w=[]
    for a in R:
        if len(a)==1:i=int(a[0]);v.append(V[i]);w.append(WM[i])
        else:
            i=[int(x) for x in a[:3]];u=np.array([float(x) for x in a[3:6]]);o=np.array([float(x) for x in a[6:9]]) if len(a)>6 else 0
            v.append(u@V[i]+o*s);w.append(np.clip(u,0,None)@WM[i])
    f=[];ft=[];t=[]
    for l in open(f'{d}/{obj}'):
        if l.startswith('vt '):t.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '):
            q=[x.split('/') for x in l.split()[1:]];f.append([int(a[0])-1 for a in q]);ft.append([int(a[1])-1 for a in q])
    t=np.array(t);w=np.array(w);w/=np.maximum(w.sum(1,keepdims=True),1e-9);return np.array(v),f,[t[q] for q in ft],w
SHOE=(P+'shoes02/clothes/punkduck_tennis_shoes','tennisshoes.obj','punkduck_tennis_shoes.mhclo')
_dy=cloth(*SHOE)[0][:,1].min();V[:,1]-=_dy
for _j in joint:joint[_j]=joint[_j]-np.array([0,_dy,0])
def jp(e): return joint[e['cube_name']] if e['strategy']=='CUBE' else V[e['vertex_indices']].mean(0)
def nm(v,f):
    N=np.zeros_like(v)
    for q in f:
        for a in range(1,len(q)-1):
            n=np.cross(v[q[a]]-v[q[0]],v[q[a+1]]-v[q[0]]);N[[q[0],q[a],q[a+1]]]+=n
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
C=lambda p:np.c_[p[:,0],-p[:,2],p[:,1]]          # y-up to Blender
Ci=lambda p:np.c_[p[:,0],p[:,2],-p[:,1]]
# ---- rig and idle in Blender
def make_rig(extra=()):
    import bpy
    ad=bpy.data.armatures.new('Rig');ao=bpy.data.objects.new('Rig',ad);bpy.context.scene.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
    for b in BN:
        e=ad.edit_bones.new(b);h,t=jp(rig[b]['head']),jp(rig[b]['tail'])
        if b=='Root':h,t=np.zeros(3),np.array([0,0,.15])
        e.head=C(h[None])[0];e.tail=C(t[None])[0];e.roll=rig[b]['roll']
        if (e.tail-e.head).length<.005:e.tail=e.head+Vector((0,0,.03))
    for b in BN:
        if rig[b]['parent'] and rig[b]['parent'] in bi:ad.edit_bones[b].parent=ad.edit_bones[rig[b]['parent']]
    for n,h,t,p in extra:
        e=ad.edit_bones.new(n);e.head=C(np.array(h)[None])[0];e.tail=C(np.array(t)[None])[0];e.parent=ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in ao.pose.bones:b.rotation_mode='QUATERNION'
    return ao
def pose_idle(ao,a):
    import bpy
    pb=ao.pose.bones;up=bpy.context.view_layer.update
    def aim(b,d,tw=0):
        d=Vector(d).normalized();up();m=pb[b].matrix.copy();cur=m.to_3x3()@Vector((0,1,0));q=cur.rotation_difference(d);R=Matrix.Rotation(tw,3,d)@q.to_matrix()@m.to_3x3().normalized();mm=R.to_4x4();mm.translation=m.translation;pb[b].matrix=mm;up()
    def rot(b,ax,a):
        up();m=pb[b].matrix.copy();R=Matrix.Rotation(a,3,Vector(ax))@m.to_3x3().normalized();mm=R.to_4x4();mm.translation=m.translation;pb[b].matrix=mm;up()
    for b in pb:b.matrix_basis=Matrix()
    br=np.sin(a);sw=np.sin(a+.8)
    rot('spine_02',(1,0,0),-.012*br);rot('spine_03',(1,0,0),-.018*br);rot('spine_01',(0,1,0),.008*sw)
    rot('neck_01',(1,0,0),.016*br);rot('head',(0,0,1),.03*np.sin(a));rot('head',(1,0,0),.012*sw)
    for s_,x in(('l',1),('r',-1)):
        fd=(Vector(pb['foot_'+s_].bone.tail_local)-Vector(pb['foot_'+s_].bone.head_local));fd=Matrix.Rotation(-.12*x,3,'Z')@fd
        aim('thigh_'+s_,(.085*x,-.035,-1));aim('calf_'+s_,(.065*x,.05,-1));aim('foot_'+s_,fd)
        aim('upperarm_'+s_,(.385*x,.03,-1));aim('lowerarm_'+s_,(.19*x,-.26-.012*br,-1));aim('hand_'+s_,(.05*x,-.2,-1))
        up();wr=pb['hand_'+s_].head;P_=lambda n:Vector(pb[n+'_'+s_].head)
        pl=(P_('index_01')-P_('pinky_01')).normalized();pn=pl.cross((P_('middle_01')-wr).normalized())*(-x)
        if pn.dot(Vector((-x,0,0)))<0:pn=-pn
        for fg,c,sp in(('index',.30,.05),('middle',.38,0),('ring',.44,-.04),('pinky',.48,-.09)):
            d0=(P_('middle_01')-wr).normalized();ac=c*.75
            for jn in('01','02','03'):
                aim(f'{fg}_{jn}_{s_}',d0*np.cos(ac)+pn*np.sin(ac)+pl*sp);ac+=c
        d0=(P_('middle_01')-wr).normalized()
        aim('thumb_01_'+s_,d0*.8+pl*.45+pn*.35);aim('thumb_02_'+s_,d0*.93+pl*.2+pn*.3);aim('thumb_03_'+s_,d0*.95+pl*.02+pn*.35)
    up();dz=pb['ball_l'].bone.head_local.z-pb['ball_l'].head.z;m=pb['pelvis'].matrix.copy();m.translation.z+=dz;pb['pelvis'].matrix=m;up()
def lbs(v,w,M):                                        # M: bones x4x4, y-up
    T=np.tensordot(w,M,1);return np.einsum('nij,nj->ni',T[:,:3,:3],v)+T[:,:3,3]
def unlbs(v,w,M):
    T=np.tensordot(w,M,1);return np.linalg.solve(T[:,:3,:3],(v-T[:,:3,3])[...,None])[...,0]
