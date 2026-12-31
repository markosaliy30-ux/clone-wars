import numpy as np,cv2
from ras import raster
def tri(f):
    o=[]
    for q in f:
        q=[int(x) for x in q if x>=0]
        for a in range(1,len(q)-1):o.append([q[0],q[a],q[a+1]])
    return np.array(o)
def shade(items,out,views=((0,),(40,),(90,),(180,)),c=(0,1.2,.02),h=1.0,S=700):
    """items: (v,f,colour bgr)"""
    ims=[]
    T=[];V=[];C=[];n=0
    for v,f,col in items:
        t=tri(f);T.append(t+n);V.append(v);C.append(np.tile(col,(len(t),1)));n+=len(v)
    T=np.vstack(T);V=np.vstack(V).astype(float);C=np.vstack(C)
    N=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);vn=np.zeros_like(V)
    for i in range(3):np.add.at(vn,T[:,i],N)
    vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
    for vw in views:
        a=np.radians(vw[0]);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])
        p=(V-c)@R.T;nn=vn@R.T;P=np.c_[S/2+p[:,0]*S/h,S/2-p[:,1]*S/h,-p[:,2]]
        Z,I,B=raster(P,T,S,S,0);ok=I>=0;m=(nn[T[I]]*B[...,None]).sum(2);m/=np.linalg.norm(m,axis=2,keepdims=True)+1e-9
        l=np.clip(m@np.array([-.45,.6,.66]),0,1)*.85+.18*(m[...,1]*.5+.5);bk=m[...,2]<-.05
        im=np.clip(l[...,None]*C[I],0,255);im[bk]=im[bk]*.3+[90,0,90];im[~ok]=40;ims.append(im.astype('u1'))
    cv2.imwrite(out,np.hstack(ims))
