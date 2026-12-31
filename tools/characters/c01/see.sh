cd "$(dirname "$0")"; J="${1:-3:pose:17,3:zoom:2,3:face:-25,3:bust:175}"
for c in c01 c06; do (cd ../$c; PIT=-8.7 nice timeout 250 node shot.js $J 2>&1 | grep -v "404\|thumb"); done
v/bin/python - $(echo $J | tr ',' '\n' | wc -l) <<'P'
import cv2,numpy as np,sys
n=int(sys.argv[1]);R=[]
for d,r in(('../c01/',-7),('../c06/',11)):
    I=[cv2.imread(d+f's{i}.png') for i in range(n)];I[0]=cv2.warpAffine(I[0],cv2.getRotationMatrix2D((450,450),r,1),(900,900))
    R.append(np.hstack([cv2.resize(cv2.imread(d+'hi.png'),(900,900),interpolation=3)]+I))
f=min(1,2700/R[0].shape[1]);cv2.imwrite('both.png',cv2.resize(np.vstack(R),None,fx=f,fy=f,interpolation=cv2.INTER_AREA))
P
