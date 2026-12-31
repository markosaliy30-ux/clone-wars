
import subprocess,cv2,numpy as np,os,sys
rows=[]
for lv,nm in((3,'Ultra'),(0,'Low')):
    r=[]
    for p,t in(('punch','straight punch'),('armsup','arms raised'),('kick','high front kick'),('stance','wide low stance')):
        subprocess.run(['node','shot.js',f'{lv}:pose:30:640:800,{lv}:pose:75:640:800,{lv}:pose:-150:640:800'],env={**os.environ,'WHO':'p_'+p},stdout=subprocess.DEVNULL)
        a=[cv2.imread(f's{i}.png')[60:760,60:580] for i in range(3)];cv2.putText(a[0],f'{nm} {t}',(12,30),0,.8,(0,0,0),4,16);cv2.putText(a[0],f'{nm} {t}',(12,30),0,.8,(255,255,255),2,16);r.append(np.hstack(a))
    rows+=[np.hstack(r[:2]),np.hstack(r[2:])]
cv2.imwrite('poses.png',np.vstack(rows))
