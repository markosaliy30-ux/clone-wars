import cv2,sys,numpy as np
n=int(sys.argv[2]);c=int(sys.argv[3]);s=int(sys.argv[4]) if len(sys.argv)>4 else 700
a=[cv2.imread(f'{sys.argv[1]}{i}.png') for i in range(n)];h=s;a=[cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h),interpolation=3) for x in a]
w=max(x.shape[1] for x in a);a=[cv2.copyMakeBorder(x,0,0,0,w-x.shape[1],0) for x in a]
while len(a)%c:a.append(a[0]*0)
cv2.imwrite('g.png',np.vstack([np.hstack(a[i:i+c]) for i in range(0,len(a),c)]))
