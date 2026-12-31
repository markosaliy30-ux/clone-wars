# fast shaded preview: python quick.py out.png yaw file.npz[:key] ...
import sys,numpy as np,cv2
from ras import *
def shade(ms,yaw,H=900,cy=.95,sc=None,pit=0,cols=None):
    sc=sc or H*.5;a=np.radians(yaw);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);b=np.radians(pit);R=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])@R
    Wd=int(H*.62);im=np.full((H,Wd,3),60,'u1');Z=np.full((H,Wd),1e9)
    for i,(v,f) in enumerate(ms):
        T=[]
        for q in f:
            q=[x for x in q if x>=0]
            for k in range(1,len(q)-1):T.append([q[0],q[k],q[k+1]])
        T=np.array(T);p=(v-[0,cy,0])@R.T;S=np.c_[Wd/2+p[:,0]*sc,H/2-p[:,1]*sc,-p[:,2]]
        z,K,B=raster(S,T,Wd,H,0);n=normals(p,T);N=(n[T[K]]*B[...,None]).sum(2);N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
        l=np.clip(np.abs(N[...,2])*.45+np.clip(N@np.array([-.6,.6,.5]),0,1)*.6,0,1)*235;m=(K>=0)&(z<Z);c=np.array((cols or [(255,255,255),(190,220,255),(120,120,255),(140,190,230),(200,255,200)]*4)[i])/255
        im[m]=(l[...,None]*c)[m];Z=np.where(m,z,Z)
    return im
if __name__=='__main__':
    ms=[]
    for a in sys.argv[2:]:
        q=np.load(a);ms.append((q['v'],q['f']))
    cv2.imwrite(sys.argv[1],np.hstack([shade(ms,y) for y in(0,35,90,180)]))
