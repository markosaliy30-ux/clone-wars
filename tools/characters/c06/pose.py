import cv2,numpy as np,sys
a=cv2.resize(cv2.imread('hi.png'),(900,900));b=cv2.imread('s0.png');r=float(sys.argv[1])
b=cv2.warpAffine(b,cv2.getRotationMatrix2D((450,450),r,1),(900,900));cv2.imwrite('cmp.png',np.hstack([a,b]+[cv2.imread(f's{i}.png') for i in range(1,int(sys.argv[2]))]))
