import bpy;from body import *
bpy.ops.wm.read_factory_settings(use_empty=True)
ao=make_rig();pose_idle(ao,0);A=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
M=np.array([np.array(ao.pose.bones[b].matrix@ao.data.bones[b].matrix_local.inverted()) for b in BN])
M=np.linalg.inv(A)@M@A;np.save('poseM.npy',M)
print('height',V[bodyv,1].max(),{k:v.round(3) for k,v in joint.items() if k in('joint-neck','joint-pelvis','joint-l-shoulder','joint-l-elbow','joint-l-hand','joint-l-upper-leg','joint-l-knee','joint-l-ankle','joint-spine-1','joint-l-eye','joint-head')})
b=V[bodyv];
for y in(.8,.85,.9,.95,1.,1.05,1.1,1.2,1.3,1.4):
    k=b[(np.abs(b[:,1]-y)<.012)&(np.abs(b[:,0])<.22)];print(y,k[:,0].max().round(3),k[:,2].min().round(3),k[:,2].max().round(3))
print('unposed w',(WM[bodyv].sum(1)<.5).sum());p=lbs(V,WM,M);b=p[bodyv];print('posed ext',b.min(0),b.max(0))
