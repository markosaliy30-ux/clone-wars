import numpy as np
from numba import njit
@njit(cache=True)
def raster(P,F,W,H,flat):
    # P: (n,3) x,y in px, z depth (smaller=closer). returns tri id, bary
    Z=np.full((H,W),1e18);I=np.full((H,W),-1,np.int32);B=np.zeros((H,W,3),np.float32)
    for k in range(len(F)):
        a=P[F[k,0]];b=P[F[k,1]];c=P[F[k,2]]
        d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9: continue
        x0=max(0,int(min(a[0],b[0],c[0])));x1=min(W-1,int(max(a[0],b[0],c[0]))+1)
        y0=max(0,int(min(a[1],b[1],c[1])));y1=min(H-1,int(max(a[1],b[1],c[1]))+1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                w1=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/d
                w2=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/d
                w0=1-w1-w2
                if w0<-1e-4 or w1<-1e-4 or w2<-1e-4: continue
                z=w0*a[2]+w1*b[2]+w2*c[2]
                if z<Z[y,x]: Z[y,x]=z;I[y,x]=k;B[y,x,0]=w0;B[y,x,1]=w1;B[y,x,2]=w2
    return Z,I,B
def tris(F):
    q=F[F[:,3]>=0]; i=np.where(F[:,3]>=0)[0]
    return np.vstack([F[:,:3],q[:,[0,2,3]]]),np.r_[np.arange(len(F)),i]
def normals(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);N=np.zeros_like(V)
    for i in range(3): np.add.at(N,T[:,i],n)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
