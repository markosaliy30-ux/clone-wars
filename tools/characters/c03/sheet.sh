cd "$(dirname "$0")"; timeout 140 nice node shot.js $1; v/bin/python - <<'P'
import cv2,numpy as np,glob,os
f=[x for x in ('s0.png','s1.png','s2.png','s3.png') if os.path.exists(x)]
a=[cv2.resize(cv2.imread(x),(900,900)) [:770] for x in f]
while len(a)<4:a.append(a[0]*0)
cv2.imwrite('cmp.png',np.vstack([np.hstack(a[:2]),np.hstack(a[2:4])]))
P
