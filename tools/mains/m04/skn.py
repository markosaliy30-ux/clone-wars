import numpy as np,cv2
from skin import skin
V=np.load('head.npz')['V'].astype(float)
import os
if not os.path.exists('ao.npy'):
    from skin import vertex_ao;np.save('ao.npy',vertex_ao(V,np.load('ict.npz')))
skin('tex',V,np.load('ao.npy'),seed=41,tone=(207,156,122),red=.9,mottle=.6,lips=(172,106,98),lip_amt=.6,brow_col=(24,18,15),brow_thick=1.12,brow_arch=-.1,stubble=.30,stubble_col=(60,54,52),hair_col=(24,19,17),scalp=.9,hairline=-.1,fade=.35,freckles=.15,moles=((-2.6,-1.9,.05),(-5.2,.9,.04)))
t=cv2.imread('tex/face.png').astype('f4');tone=np.median(t[900:1100,300:700].reshape(-1,3),0);print('tone',tone,np.load('tex/tone.npy'))
s=cv2.imread('packs/system/skins/young_caucasian_male/young_lightskinned_male_diffuse.png').astype('f4');s=cv2.resize(s[int(.79*2048):,int(.34*2048):int(.76*2048)],(1024,512));k=np.array([122,156,207.])*1.0/np.median(s.reshape(-1,3),axis=0);cv2.imwrite('tex/hand.png',np.clip(s*k,0,255))

from skin import _base
from scipy.ndimage import distance_transform_edt,binary_erosion
for n in('face','back'):
    ok=binary_erosion(_base(2048)[n]['ok'],iterations=3);ix=distance_transform_edt(~ok,return_distances=False,return_indices=True)
    for x in(n,n+'_n'):cv2.imwrite(f'tex/{x}.png',cv2.imread(f'tex/{x}.png')[tuple(ix)])
