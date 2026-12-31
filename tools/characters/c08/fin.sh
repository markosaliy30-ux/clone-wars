cd "$(dirname "$0")"
ZOOM=.72 nice node shot.js 3:face:16,3:face:0.1,3:face:180;for i in 0 1 2;do mv s$i.png t$i.png;done
ZOOM=.72 nice node shot.js 1:face:12,0:face:12,2:face:12,3:full:20:2400:3200,3:face:-60
nice node shot.js 3:full:20;mv s0.png t3.png
ZOOM=.72 nice node shot.js 1:face:12;v/bin/python - <<'P'
import cv2,numpy as np
b=cv2.imread('s3.png')[850:1150,1350:1650];cv2.imwrite('sleeve.png',np.clip(b.astype('f4')*2.6,0,255));cv2.imwrite('s3.png',cv2.imread('s3.png')[450:1750,550:1850])
r=lambda p:cv2.resize(cv2.imread(p),(700,700),interpolation=3)
cv2.imwrite('review.png',np.vstack([np.hstack([r('face.png')]+[r(f't{i}.png') for i in range(4)]),np.hstack([r(f's{i}.png') for i in range(5)])]))
P
