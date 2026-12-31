import os;os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np,cv2,json
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from scipy.optimize import least_squares
from ras import *
D=np.load('ict.npz');v=D['v'].astype(float);I=D['I'].astype(float);E=D['E'].astype(float);En=list(D['En'])
L=np.load('lm.npy');C=np.array([l.split()[1:4] for l in open('mh/canon.obj') if l.startswith('v ')],float)
i68=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
m68=[162,234,93,58,172,136,149,148,152,377,378,365,397,288,323,454,389,70,63,105,66,107,336,296,334,293,300,168,197,5,4,75,97,2,326,305,33,160,158,133,153,144,362,385,387,263,373,380,61,39,37,0,267,269,291,405,314,17,84,181,78,82,13,312,308,317,14,87]
W=RBFInterpolator(C[m68],v[i68],smoothing=.01)(C)
d,near=cKDTree(v[:9409]).query(W);ok=d<.6
print('corr',ok.sum(),np.median(d))
ids=near[ok];tg=L[:468][ok][:,:2]
w=np.ones(len(ids));w[C[:,0][ok]<-6]=.35   # subject's far side near the contour
lip=[61,39,37,0,267,269,291,405,314,17,84,181,78,82,13,312,308,317,14,87];eye=[33,160,158,133,153,144,362,385,387,263,373,380]
ids=np.r_[ids,np.array(i68)[17:]];tg=np.vstack([tg,L[np.array(m68)[17:],:2]]);w=np.r_[w,np.full(51,3.)]
# hand-placed profile/ear points
X=json.load(open('extra.json')) if os.path.exists('extra.json') else []
for a,x,y,ww in X: ids=np.r_[ids,a];tg=np.vstack([tg,[x,y]]);w=np.r_[w,ww]
s=np.sqrt((I**2).sum(2).mean(1));Fo=5200.;cx=cy=562.5
ni,ne=len(I),len(E)
def shape(p,ix=slice(None)): return v[ix]+np.tensordot(p[6:6+ni],I[:,ix],1)+np.tensordot(p[6+ni:],E[:,ix],1)
def cam(V,p):
    q=R.from_rotvec(p[:3]).apply(V)+p[3:6];return np.c_[cx+Fo*q[:,0]/-q[:,2],cy+Fo*q[:,1]/q[:,2],-q[:,2]]
CT=np.array([(298.5,322.5),(294.0,390.0),(291.0,450.0),(288.0,525.0),(294.0,600.0),(307.5,667.5),(330.0,735.0),(356.25,787.5),(390.0,840.0),(427.5,873.75),(480.0,892.5),(540.0,894.0),(600.0,873.75),(660.0,841.5),(720.0,796.5)],float)
Tc=tris(D['F'])[0];Tc=Tc[Tc.max(1)<11248]
def sil(p):
    V=shape(p);S=cam(V,p);q=R.from_rotvec(p[:3]).apply(V)+p[3:6];n=R.from_rotvec(p[:3]).apply(normals(V,Tc));d=(n*-q/np.linalg.norm(q,axis=1,keepdims=True)).sum(1)
    c=np.where((np.abs(d)<.16)&(np.arange(len(V))<6706)&(q[:,2]>-1e9))[0];o=[]
    for x,y in CT:
        # outermost point near the ray from the face centre
        a=np.array([x-500,y-560]);a/=np.linalg.norm(a);r=S[c,:2]-[500,560];k=np.abs(r[:,0]*a[1]-r[:,1]*a[0])<14;k&=(r@a)>150
        o.append(c[k][np.argmax((r@a)[k])] if k.any() else -1)
    return np.array(o)
_f=v[:6706];_H=v[978,1]-v[966,1];_pr=[]
for _a in(.3,.45,.6,.75,.88):
    _k=np.where(np.abs(_f[:,1]-(v[978,1]-_a*_H))<.35)[0];_pr.append((_k[np.argmax(_f[_k,0])],_k[np.argmin(_f[_k,0])]))
_pr=np.array(_pr)
def _w(a,b,c,d):return (a[:,0]-b[:,0])/(c[1]-d[1])
_rg=np.random.RandomState(0);_S=[]
for _ in range(300):
    _q=_rg.randn(ni);_g=lambda ix:v[ix]+np.tensordot(_q,I[:,ix],1);_S.append(_w(_g(_pr[:,0]),_g(_pr[:,1]),_g(np.array([978]))[0],_g(np.array([966]))[0]))
_m,_s=np.mean(_S,0),np.std(_S,0);WP=float(os.environ.get('WP',14));WT=float(os.environ.get('WT',0));YP=float(os.environ.get('YP',60))
_e=L[263]-L[33];YAW=np.arctan2(_e[2],_e[0])
def prior(p):
    g=lambda ix:shape(p,ix);z=(_w(g(_pr[:,0]),g(_pr[:,1]),g(np.array([978]))[0],g(np.array([966]))[0])-_m)/_s
    return np.r_[(z-WT)*WP,(p[1]-YAW)*YP]
if __name__=='__main__':
    reg=float(os.environ.get('REG',4))
    def res(p): return np.r_[((cam(shape(p,ids),p)[:,:2]-tg)*w[:,None]).ravel()/3,p[6:6+ni]*reg,p[6+ni:]*3]
    p=np.zeros(6+ni+ne);p[6+ni:]=.01;p[:6]=[0,-.38,0,0,0,-150]
    lb=np.full(len(p),-np.inf);ub=np.full(len(p),np.inf);lb[6+ni:]=-1e-3;ub[6+ni:]=[.02 if any(k in n for k in('Roll','Press','mouthLeft','mouthRight','Frown','Shrug','Pucker','Close','browDown')) else 1 for n in En]
    r=least_squares(lambda q:res(np.r_[q,p[6:]]),p[:6]);p[:6]=r.x
    base=(ids,tg,w);xs=np.r_[np.full(3,.05),np.full(3,1.),np.ones(ni),np.full(ne,.3)]
    ep=np.array([2. if any(k in n for k in('Squint','Blink','Smile','UpperUp','LowerDown','Dimple','Stretch','jawOpen')) else 12 for n in En])
    def res(p): return np.r_[((cam(shape(p,ids),p)[:,:2]-tg)*w[:,None]).ravel()/3,p[6:6+ni]*reg,p[6+ni:]*ep,prior(p)]
    for it in range(5):
        r=least_squares(res,p,bounds=(lb,ub),max_nfev=25 if it in(0,4) else 8,x_scale=xs);p=r.x
        k=sil(p);g=k>=0;ids=np.r_[base[0],k[g]];tg=np.vstack([base[1],CT[g]]);w=np.r_[base[2],np.full(g.sum(),4.)]
    e=np.linalg.norm(cam(shape(p,ids),p)[:,:2]-tg,axis=1);print('px err med/95',np.median(e),np.percentile(e,95));print('rot',R.from_rotvec(p[:3]).as_euler('yxz',degrees=True),p[3:6],'idmax',np.abs(p[6:6+ni]).max());print({n:round(x,2) for n,x in zip(En,p[6+ni:]) if x>.03})
    print('width z',((prior(p)[:5])/WP+WT).round(2))
    np.save('p.npy',p);V=shape(p);np.save('V.npy',V)
    T,_=tris(D['F']);sel=T.max(1)<11248;T=T[sel];S=cam(V,p);im=cv2.imread('face.png')
    Z,K,B=raster(S,T,1125,1125,0)
    n=R.from_rotvec(p[:3]).apply(normals(V,T));N=(n[T[K]]*B[...,None]).sum(2)
    sh=np.clip(N@np.array([-.3,.4,.85]),.1,1)*230;o=im.copy();o[K>=0]=sh[K>=0][:,None]
    ed=cv2.morphologyEx((K>=0).astype('u1'),cv2.MORPH_GRADIENT,np.ones((3,3)));a=im.copy();a[ed>0]=(0,255,255)
    for t in S[ids]: cv2.circle(a,(int(t[0]),int(t[1])),2,(0,255,0),-1)
    for t in CT: cv2.circle(a,(int(t[0]),int(t[1])),4,(255,0,255),-1)
    cv2.imwrite('fit.png',np.hstack([im,a,o])[:,:,:])

