import cv2,numpy as np,sys
n=int(sys.argv[1]);a=[cv2.imread(f's{i}.png') for i in range(n)];h=min(x.shape[0] for x in a);a=[cv2.resize(x,(x.shape[1]*h//x.shape[0],h)) for x in a]
r=[np.hstack(a[i:i+2]) for i in range(0,n,2)] if n>2 else [np.hstack(a)]
cv2.imwrite('cmp.png',np.vstack(r))
