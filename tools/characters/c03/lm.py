import mediapipe as mp,cv2,numpy as np
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
im=cv2.imread('face.png')
d=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='fl.task'),output_facial_transformation_matrixes=True,output_face_blendshapes=True))
r=d.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)))
L=np.array([[p.x,p.y,p.z] for p in r.face_landmarks[0]])*1125
np.save('lm.npy',L);print(L.shape,r.facial_transformation_matrixes[0])
print([(b.category_name,round(b.score,2)) for b in r.face_blendshapes[0] if b.score>.15])
for p in L: cv2.circle(im,(int(p[0]),int(p[1])),2,(0,255,0),-1)
cv2.imwrite('lm.png',im)
