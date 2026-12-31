cd "$(dirname "$0")"; export OMP_NUM_THREADS=1
nice v/bin/python tex.py 2>&1|grep -v WARN;nice bash all.sh;ZOOM=.7 nice node shot.js 3:face:16,3:face:0.1:900:900,1:face:12,0:face:12
v/bin/python olay.py 2>&1|grep -vE 'WARN|INFO|^[IW]0'
v/bin/python -c "
import cv2,numpy as np
a=cv2.imread('olay.png');b=np.hstack([cv2.resize(cv2.imread(f's{i}.png'),(675,675)) for i in(1,2,3)]);cv2.imwrite('t.png',np.vstack([a,b]))"
