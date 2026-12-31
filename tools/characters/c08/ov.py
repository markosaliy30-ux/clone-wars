import cv2,numpy as np;from fit import *
p=np.load('p.npy');Q=np.load('ref.npz');im=cv2.imread('face.png');o=[im]
for V in(np.load('V.npy'),Q['Vr'],Q['Vs']):
    T=Tc;S=cam(V,p);Z,K,B=raster(S,T,1125,1125,0);n=R.from_rotvec(p[:3]).apply(normals(V,T));N=(n[T[K]]*B[...,None]).sum(2);a=im.copy();a[K>=0]=(np.clip(N@np.array([-.3,.4,.85]),.1,1)*230)[K>=0][:,None];o.append(a)
S=cam(V,p);q=v*0
P=np.c_[-V[:,2]*40+562,-V[:,1]*40+650,V[:,0]*-1*1.];P[:,0]=V[:,2]*-40+800;Z,K,B=raster(P,T,1125,1125,0);n=normals(V,T);N=(n[T[K]]*B[...,None]).sum(2);a=im*0;a[K>=0]=(np.clip(N@np.array([.8,.3,.5]),.1,1)*230)[K>=0][:,None];o.append(a)
cv2.imwrite('ov.png',cv2.resize(np.hstack(o),None,fx=.4,fy=.4,interpolation=3))
