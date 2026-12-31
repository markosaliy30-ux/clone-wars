import cv2,numpy as np,sys
r=float(sys.argv[1]);I=[cv2.imread(f's{i}.png') for i in range(9)]
p=cv2.resize(cv2.imread('hi.png'),(900,900),interpolation=cv2.INTER_AREA)
I[0]=cv2.warpAffine(I[0],cv2.getRotationMatrix2D((450,450),r,1),(900,900))
full=I[3][130:830,190:890];full=cv2.resize(full,(900,900))
cv2.imwrite('review.png',np.vstack([np.hstack([p,I[0],I[1],I[2],full]),np.hstack([I[4],I[5],I[6],I[7],I[8]])]))
