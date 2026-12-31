cd "$(dirname "$0")"; export OMP_NUM_THREADS=1
OMP_NUM_THREADS=1 nice v/bin/python tex.py 2>&1|grep -v WARN;for l in "ultra low" "high medium";do bash all.sh "$l">/dev/null;done
grep -hE 'Error|TRIS|MB$' b_ultra.log b_high.log b_medium.log b_low.log
v/bin/python - <<'P'
import cv2,numpy as np,subprocess
def shot(j):
    subprocess.run(['nice','node','shot.js',j],timeout=200);return [cv2.resize(cv2.imread(f's{i}.png'),(900,900))[:770] for i in range(len(j.split(',')))]
A=shot('3:face:21,3:face:0,3:bust:155');B=shot('3:full,1:face:12,0:face:12');C=shot('2:face:12,3:feet,3:face:-60')
f=cv2.resize(cv2.imread('face.png'),(770,770))
h=lambda l:np.hstack([cv2.resize(x,(int(x.shape[1]*600/x.shape[0]),600)) for x in l])
a=h([f]+A+[B[0]]);b=h([B[1],B[2]]+C);w=max(a.shape[1],b.shape[1]);p=lambda x:np.hstack([x,np.zeros((600,w-x.shape[1],3),'u1')])
cv2.imwrite('review.png',np.vstack([p(a),p(b)]))
P
cat > credits.txt <<'C'
Hoodie: elvs_hooded_sweat_jacket1, Elvaerwyn, CC BY (reshaped, retextured)
Trainers: culturalibre_sneakers, culturalibre (original by yanix), CC BY (recoloured)
Cargo trousers: cortu_cargo_pants, Cortu, CC0 (recoloured)
Body base, hands, rig: MakeHuman / MPFB, CC0
Face base: ICT FaceKit, USC ICT, MIT
C
