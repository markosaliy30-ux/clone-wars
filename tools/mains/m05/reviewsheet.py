import subprocess,cv2,numpy as np
J=[('3:eye:0.1','Ultra front'),('3:eye:30','Ultra 30'),('3:eye:80','Ultra side'),('3:cuff:','Ultra back'),('3:full:20','Ultra full'),('3:hand:','Ultra cuff'),('0:hand:','Low cuff'),('2:eye:','High'),('1:eye:','Medium'),('0:eye:','Low')]
J[3]=('3:bust:180','Ultra back');J[5]=('3:cuff:','Ultra cuff');J[6]=('0:cuff:','Low cuff');a=[]
for k in range(0,10,4):
    subprocess.run(['bash','sh.sh',','.join(j+':600:600' for j,_ in J[k:k+4]),'.9'])
    for i,(_,n) in enumerate(J[k:k+4]):
        x=cv2.imread(f's{i}.png');[cv2.putText(x,n,(12,30),0,.8,c,t,16) for c,t in(((0,0,0),4),((255,255,255),2))];a.append(x)
cv2.imwrite('review.png',np.vstack([np.hstack(a[:5]),np.hstack(a[5:])]))
