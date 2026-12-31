import cv2,numpy as np
r=lambda p:cv2.resize(cv2.imread(p),(640,640))
h=cv2.imread('tex/hair.png',-1).astype('f4');h=cv2.resize(h[...,:3]*h[...,3:]/255+200*(1-h[...,3:]/255),(640,640)).astype('u1')
cv2.imwrite('cmp.png',np.vstack([np.hstack([r('tex/face.png'),r('../c06/tex/face.png'),h]),np.hstack([r('tex/hand.png'),r('tex/swe.png'),np.vstack([cv2.resize(cv2.imread(p),(640,320)) for p in('tex/eye.png','tex/pants.png')])])]))
