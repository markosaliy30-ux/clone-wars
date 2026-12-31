import subprocess,cv2,numpy as np,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));yaw=sys.argv[1]
def go(j):subprocess.run(['nice','timeout','110','node','shot.js',j],check=True);return [cv2.imread(f's{i}.png') for i in range(j.count(',')+1)]
a=go(f'3:face:{yaw},3:face:0.01,3:bust:180,3:full:20,3:face:60');b=go(f'1:face:{yaw},0:face:{yaw},1:full:20,0:full:20,1:face:-60')
f=lambda i:cv2.resize(i[:765,68:833],(600,600),interpolation=cv2.INTER_AREA)
p=cv2.resize(cv2.imread('face.png'),(600,600),interpolation=cv2.INTER_AREA)
A=[p]+[f(i) for i in a];B=[f(i) for i in b]
for im,t in zip(A+B,['Portrait','Ultra, portrait angle','Ultra front','Ultra back','Ultra full','Ultra side','Medium','Low','Medium full','Low full','Medium side']):
    cv2.putText(im,t,(14,586),0,.8,(0,0,0),4,cv2.LINE_AA);cv2.putText(im,t,(14,586),0,.8,(255,255,255),2,cv2.LINE_AA)
cv2.imwrite('review.png',np.vstack([np.hstack(A),np.hstack(B+[np.zeros_like(p)])]))
