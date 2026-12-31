# lateral refinement so lids/lips/nose land exactly on the photo; then symmetrise
import numpy as np,cv2
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
import fit; from fit import *
p=np.load('p.npy');V=np.load('V.npy');S=cam(V,p)
i=np.array(i68)[17:];t=L[np.array(m68)[17:],:2]
eids=np.array([x[0] for x in X],int);et=np.array([x[1:3] for x in X],float).reshape(-1,2)
k=sil(p);g=k>=0
A=np.r_[i,eids,k[g]];Tt=np.vstack([t,et,CT[g]])
A,u=np.unique(A,return_index=True);Tt=Tt[u];d=(Tt-S[A,:2]);print('resid px',np.linalg.norm(d,axis=1).mean(),np.linalg.norm(d,axis=1).max())
f=RBFInterpolator(V[A],d,smoothing=2.,kernel='thin_plate_spline',degree=1)
dd=f(V);dist=cKDTree(V[A]).query(V)[0];fall=np.exp(-(np.maximum(dist-1.5,0)/2.5)**2)
dd=dd*fall[:,None]
q=R.from_rotvec(p[:3]).apply(V)+p[3:6]
q[:,0]+=dd[:,0]*-q[:,2]/Fo;q[:,1]-=dd[:,1]*-q[:,2]/Fo
Vr=R.from_rotvec(p[:3]).inv().apply(q-p[3:6])
m=cKDTree(v*[-1,1,1]).query(v)
print('mirror err',np.median(m[0]),m[0].max());m=m[1]
N=normals(Vr,tris(D['F'])[0]);qn=R.from_rotvec(p[:3]).apply(N);vis=np.clip((qn*-q/np.linalg.norm(q,axis=1,keepdims=True)).sum(1),0,1)
near=1/(1+np.exp(-v[:,0]*1.2));w=.2+.6*near          # favour the well-seen side
Vm=Vr[m]*[-1,1,1];Vs=Vr*w[:,None]+Vm*(1-w)[:,None]   # w(x)+w(-x)=1 => symmetric
Vs=.85*Vs+.15*Vr
np.savez('ref.npz',Vr=Vr,Vs=Vs,m=m,vis=vis,Sr=cam(Vr,p))
