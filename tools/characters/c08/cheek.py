import mediapipe as mp,cv2,numpy as np
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
d=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='fl.task')))
for f in('face.png','s0.png'):
    im=cv2.imread(f);L=d.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))).face_landmarks[0];o=[]
    for n,k in dict(cheekR=50,cheekL=280,nose=4,forehead=9,chin=199).items():
        x,y=int(L[k].x*im.shape[1]),int(L[k].y*im.shape[0]);c=np.median(im[y-8:y+8,x-8:x+8].reshape(-1,3),axis=0)[::-1];o.append(f'{n} {c.astype(int)} r/g {c[0]/c[1]:.2f} g/b {c[1]/c[2]:.2f}')
    print(f,' | '.join(o))
