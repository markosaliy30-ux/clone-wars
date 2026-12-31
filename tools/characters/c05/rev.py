import cv2,numpy as np
g=lambda f:cv2.resize(cv2.imread(f)[:768],(703,600));sq=lambda f:cv2.resize(cv2.imread(f),(600,600))
A=np.hstack([sq('hi.png'),sq('rv/u0.png')]+[g(f'rv/u{i}.png') for i in(1,4,5)])
row=lambda x:np.hstack([np.hstack(x),np.zeros((600,max(0,A.shape[1]-sum(y.shape[1] for y in x)),3),'u1')])
cv2.imwrite('review.png',np.vstack([A,row([g('rv/l0.png'),g('rv/l1.png'),g('rv/l2.png'),sq('rv/l5.png')]),row([g('rv/u2.png'),g('rv/u3.png'),g('rv/l3.png'),g('rv/l4.png'),cv2.resize(cv2.imread('rv/l7.png')[:768,130:770],(497,600))])]))
