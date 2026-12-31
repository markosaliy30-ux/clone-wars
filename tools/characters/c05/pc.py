import cv2,numpy as np
a=cv2.imread('s0.png')[:768];b=cv2.resize(cv2.imread('hi.png'),(768,768));cv2.imwrite('pc.png',np.hstack([b,a]))
