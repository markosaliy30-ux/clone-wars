import cv2,numpy as np
a=cv2.resize(cv2.imread('hi.png'),(900,900));b=cv2.imread('s0.png');L=np.load('lm.npy')[:,:2]*.8
g=lambda x:cv2.dilate(cv2.Canny(cv2.GaussianBlur(x,(0,0),2),25,60),np.ones((2,2)))
m=(a*.5+b*.5).astype('u1');o=b.copy();e=g(a);o[e>0]=(0,255,255)
cv2.imwrite('pc.png',np.hstack([a,b,o]))
for n,(x,y) in dict(cheekL=(330,520),cheekR=(590,560),chin=(430,660),nose=(395,455),lip=(395,600),forehead=(400,300)).items():
    f=lambda q:np.median(q[y-9:y+10,x-9:x+10].reshape(-1,3),0)[::-1].astype(int)
    print(n,'portrait',f(a),'render',f(b))
