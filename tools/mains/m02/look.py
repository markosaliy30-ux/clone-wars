exec(open('base.py').read())
for j in ['joint-neck','joint-l-shoulder','joint-l-elbow','joint-l-hand','joint-l-hip' if 'joint-l-hip' in joint else 'joint-pelvis','joint-pelvis','joint-l-knee','joint-l-ankle','joint-l-eye','joint-l-clavicle','joint-ground']:
    print(j,joint.get(j))
for b in BN:
    if not b.endswith('_r') and not any(b.startswith(x) for x in('thumb','index','middle','ring','pinky')): print(b,jp(rig[b]['head']).round(3),jp(rig[b]['tail']).round(3))
b=V[bodyv]
for y in np.arange(.8,1.6,.05):
    q=b[(abs(b[:,1]-y)<.015)&(abs(b[:,0])<.2)];print(round(y,2),q[:,0].max().round(3),q[:,2].min().round(3),q[:,2].max().round(3))
for p,o,m in(('pants01/clothes/toigo_harem_pants',0,0),('shoes02/clothes/elvs_male_flip_flop_sandals1',0,0),('shoes01/clothes/toigo_mj_cloth_shoes',0,0),('shoes02/clothes/punkduck_kill_bill_shoes',0,0),('shirts01/clothes/elvs_crude_t-shirt_male',0,0)):
    print(p,os.listdir('packs/'+p)); os.system(f"grep -hiE 'license|author' packs/{p}/*.mhclo | head -4")
import cv2
s=cv2.imread('packs/system/skins/young_caucasian_male/young_lightskinned_male_diffuse.png');cv2.imwrite('t0.png',cv2.resize(s,(900,900)))
# show arm uv
im=np.zeros((900,900,3),'u1')+30
for i in np.where(G=='body')[0]:
    w=WM[F[i]].mean(0);a=w[[bi[x] for x in BN if x.startswith(('upperarm','lowerarm'))]].sum()
    cv2.fillPoly(im,[(Tt[FT[i]]*[900,-900]+[0,900]).astype(np.int32)],(0,int(a*255),120) if V[F[i],0].mean()>0 else (120,int(a*255),0))
cv2.imwrite('t1.png',np.hstack([cv2.resize(s,(900,900)),im]))
