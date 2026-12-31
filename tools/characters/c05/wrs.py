import cv2,numpy as np,sys
tag,lv,vs=sys.argv[1],sys.argv[2].split(','),sys.argv[3].split(',');R=[]
for w in sys.argv[4].split(','):
    for l in lv:
        r=np.hstack([cv2.resize(cv2.imread(f'wr/{w}_{tag}_{l}_{v}.png'),(300,300)) for v in vs]);cv2.putText(r,f'{w} L{l}',(6,20),0,.6,(0,255,255),2);R.append(r)
h=(len(R)+1)//2;cv2.imwrite('wr/sheet.png',np.vstack(R) if len(R)<7 else np.hstack([np.vstack(R[:h]),np.vstack(R[h:]+[np.zeros_like(R[0])]*(2*h-len(R)))]))
