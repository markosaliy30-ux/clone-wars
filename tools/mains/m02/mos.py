import cv2,numpy as np,sys
n=int(sys.argv[1]);S=int(sys.argv[2]) if len(sys.argv)>2 else 800
a=[cv2.imread(f's{i}.png') for i in range(n)];h=S;a=[cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h),interpolation=cv2.INTER_AREA) for x in a];cv2.imwrite('t.png',np.hstack(a))
