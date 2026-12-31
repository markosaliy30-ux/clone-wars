# align render s0.png to portrait by eye corners + nose; draw portrait outline points on render, report proportions
import mediapipe as mp,cv2,numpy as np,sys
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
d=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='fl.task'),output_facial_transformation_matrixes=True))
def lm(im):
    r=d.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)));M=r.facial_transformation_matrixes[0]
    return np.array([[p.x,p.y] for p in r.face_landmarks[0]])*[im.shape[1],im.shape[0]],np.degrees([np.arctan2(M[0,2],M[2,2]),np.arcsin(-M[1,2])])
a=cv2.imread('face.png');b=cv2.imread(sys.argv[1] if len(sys.argv)>1 else 's0.png');A,ya=lm(a);B,yb=lm(b);print('yaw/pitch portrait',ya.round(1),'render',yb.round(1))
k=[33,133,362,263,168,6];M,_=cv2.estimateAffinePartial2D(B[k].astype('f4'),A[k].astype('f4'));w=cv2.warpAffine(b,M,(1125,1125));Bw=B@M[:,:2].T+M[:,2]
oval=[234,93,132,58,172,136,150,149,176,148,152,377,400,378,379,365,397,288,361,323]
e=np.linalg.norm(A[33]-A[263])
for n,i in dict(chin=152,mouthR=61,mouthL=291,upIn=13,loIn=14,lowlip=17,nose=2,jawR=172,jawL=397,cheekR=132,cheekL=361).items():print(n,'render minus portrait, % eye span',((Bw[i]-A[i])/e*100).round(1))
print('mouth width ratio',np.linalg.norm(B[61]-B[291])*np.linalg.norm(M[0,:2])/np.linalg.norm(A[61]-A[291]))
o=w.copy();cv2.polylines(o,[A[oval].astype(int)],False,(0,255,0),3);cv2.polylines(o,[Bw[oval].astype(int)],False,(0,0,255),3)
cv2.imwrite('olay.png',cv2.resize(np.hstack([a,o,cv2.addWeighted(a,.5,w,.5,0)]),None,fx=.6,fy=.6,interpolation=3))
