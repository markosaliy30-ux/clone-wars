cd "$(dirname "$0")"; export OMP_NUM_THREADS=1
nice bash all.sh "${1}" ; timeout 150 nice node shot.js $2
v/bin/python - <<'P'
import cv2,numpy as np,glob
f=sorted(glob.glob('s[0-9].png'));a=[cv2.resize(cv2.imread(x),(760,760)) for x in f][:4]
while len(a)<4:a.append(a[0]*0)
cv2.imwrite('cmp.png',np.vstack([np.hstack(a[:2]),np.hstack(a[2:])]))
P
