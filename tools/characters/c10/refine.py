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
# close the lips
import scipy.sparse as sp;from scipy.sparse.csgraph import dijkstra
f_=tris(D['F'])[0];f_=f_[f_.max(1)<13294];e_=np.vstack([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,0]]]);w_=np.linalg.norm(v[e_[:,0]]-v[e_[:,1]],axis=1)+1e-6
g_=sp.csr_matrix((w_,(e_[:,0],e_[:,1])),shape=(13294,13294));du=dijkstra(g_,False,LA,min_only=True);dl=dijkstra(g_,False,LB,min_only=True)
gp=(Vr[LA]-Vr[LB]-LN)[:,1];gp=np.maximum(gp,0);xs_=v[LA,0];o_=np.argsort(xs_);xc=np.abs(v[[5702,6470+0],0]).max() if 0 else 2.2
gx=np.interp(v[:13294,0],np.r_[-xc,xs_[o_],xc],np.r_[0,gp[o_],0])
fu=np.exp(-(du/.75)**2)*(du<dl);fl=np.exp(-(dl/.75)**2)*(dl<=du)
Vr[:13294,1]+=gx*(-.5*np.nan_to_num(fu)+.5*np.nan_to_num(fl))
q=R.from_rotvec(p[:3]).apply(Vr)+p[3:6]
m=cKDTree(v*[-1,1,1]).query(v)
print('mirror err',np.median(m[0]),m[0].max());m=m[1]
N=normals(Vr,tris(D['F'])[0]);qn=R.from_rotvec(p[:3]).apply(N);vis=np.clip((qn*-q/np.linalg.norm(q,axis=1,keepdims=True)).sum(1),0,1)
near=1/(1+np.exp(-v[:,0]*1.2));w=.2+.6*near          # favour the well-seen side
Vm=Vr[m]*[-1,1,1];Vs=Vr*w[:,None]+Vm*(1-w)[:,None]   # w(x)+w(-x)=1 => symmetric
Vs=.85*Vs+.15*Vr
np.savez('ref.npz',Vr=Vr,Vs=Vs,m=m,vis=vis,Sr=cam(Vr,p))

from ras import raster
print('gap after',(Vs[LA]-Vs[LB]).round(2).tolist())
T_=tris(D['F'])[0];T_=T_[T_.max(1)<11248];o=[]
for VV in(Vr,Vs):
    P_=cam(VV,p);Z,K,B=raster(P_,T_,1125,1125,0);n=R.from_rotvec(p[:3]).apply(normals(VV,T_));N=(n[T_[K]]*B[...,None]).sum(2);im=cv2.imread('face.png');im[K>=0]=(np.clip(N@np.array([-.3,.4,.85]),.1,1)*230)[K>=0][:,None];o.append(im)
cv2.imwrite('ref.png',np.hstack(o))
