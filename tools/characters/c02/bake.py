import numpy as np,cv2
from ras import *
D=np.load('ict.npz');Q=np.load('ref.npz');L=np.load('lm.npy');v0=D['v']
Vr,Vs,m,vis,Sr=[Q[k].astype(float) for k in('Vr','Vs','m','vis','Sr')];m=m.astype(int)
im=cv2.imread('hi.png').astype('f4');s=1500/1125
from cfg import *
im8=im.astype('u1').copy();gm=np.zeros(im8.shape[:2],'u1')
for g in GLASSES:cv2.polylines(gm,[np.array(g,np.int32)],False,255,58)
mask=np.zeros(im8.shape[:2],'u1');L4=(L[:,:2]*s)
# take the frames out of the photo: dark pixels in the traced band, filled from the skin round them
ey=np.zeros_like(gm)
for e in([33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7],[362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]):cv2.fillPoly(ey,[L4[e].astype(int)],1)
br=np.zeros_like(gm)
for q in([70,63,105,66,107],[336,296,334,293,300]):cv2.polylines(br,[L4[q].astype(int)],False,1,34)
lu=cv2.GaussianBlur(im8,(0,0),1.5).max(2);g_=((lu<118)&(gm>0)).astype('u1')
nc,lb,stt,_=cv2.connectedComponentsWithStats(g_);g_=np.isin(lb,[i for i in range(1,nc) if stt[i,4]>900]).astype('u1')
g_=cv2.dilate(g_,np.ones((19,19)));bl=cv2.GaussianBlur(im8.astype('f4'),(0,0),2);bl=((bl[...,0]>.80*bl[...,2])&(cv2.dilate(ey,np.ones((61,61)))>0)&(ey==0)&(gm>0)).astype('u1');g2=cv2.dilate(bl,np.ones((9,9)))&(1-cv2.dilate(ey,np.ones((5,5))));g_[cv2.dilate(ey,np.ones((25,25)))>0]=0;g_|=g2
face=np.zeros_like(gm)
for q in POLY:cv2.fillPoly(face,[np.array(q,np.int32)],1)
sk=((cv2.dilate(g_,np.ones((7,7)))==0)&(face>0)&(cv2.dilate(ey,np.ones((41,41)))==0)&(br==0)).astype('f4')
def pp(c,w):
    if c.shape[0]<3:return c/(w[...,None]+1e-6)
    z=lambda q:cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    lo=cv2.resize(pp(z(c),z(w)),(c.shape[1],c.shape[0]),interpolation=1);k=np.clip(w,0,1)[...,None];return c/np.maximum(w,1e-6)[...,None]*k+lo*(1-k)
h_=pp(cv2.resize(im8.astype('f4')*sk[...,None],(1024,1024),interpolation=cv2.INTER_AREA),cv2.resize(sk,(1024,1024),interpolation=cv2.INTER_AREA));h_=cv2.GaussianBlur(cv2.resize(h_,(1500,1500)),(0,0),5)
a_=cv2.GaussianBlur(cv2.dilate(g_,np.ones((5,5))).astype('f4'),(0,0),4)[...,None];lp=np.zeros_like(gm);cv2.fillPoly(lp,[L4[[61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]].astype(int)],1)
lp=cv2.GaussianBlur(lp.astype('f4'),(0,0),4)[...,None];im=(im8*(1-a_)+h_*a_).astype('f4');im=im*(1-lp+lp*np.array([1.17,.96,1.10],'f4'));cv2.imwrite('clean.png',im)
for q in POLY:cv2.fillPoly(mask,[np.array(q,np.int32)],1)
hair=np.zeros_like(mask)
for e in([33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7],[362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]):
    a=np.zeros_like(mask);cv2.fillPoly(a,[L4[e].astype(int)],1);mask[cv2.dilate(a,np.ones((3,3)))>0]=0
mask=cv2.GaussianBlur(mask.astype('f4'),(0,0),4)*mask
cv2.imwrite('mask.png',np.hstack([mask*255,hair*255])[::2,::2])
T,fi=tris(D['F']);TT,_=tris(D['T']);mt=D['mat'][fi]
P=Sr.copy();P[:,:2]*=s;hs=T.max(1)<11248
Zb,_,_=raster(P,T[hs],1500,1500,0);Zb=cv2.erode(Zb,np.ones((3,3)))
SZ=2048
def samp(a,x,y): return cv2.remap(a,x.astype('f4'),y.astype('f4'),cv2.INTER_CUBIC,borderValue=0)
hv=np.array([hair[int(np.clip(y,0,1499)),int(np.clip(x,0,1499))] for x,y in P[:,:2]])*(vis>.12);hv=np.maximum(hv,hv[m]).astype(float)
np.save('hv.npy',hv)
for k,name,off in((0,'face',0),(1,'back',1)):
    f=mt==k;uv=D['vt'][TT[f]]-[off,0];n=f.sum();pv=np.c_[uv.reshape(-1,2)*[SZ,-SZ]+[0,SZ],np.zeros(n*3)]
    _,K,B=raster(pv,np.arange(n*3).reshape(-1,3),SZ,SZ,0);ok=K>=0;t=T[f]
    def at(a): return (a[t[K]]*B.reshape(SZ,SZ,3,*([1]*(a.ndim-1)))).sum(2)
    acc=np.zeros((SZ,SZ,3),'f4');wt=np.zeros((SZ,SZ),'f4')
    pos=at(Vs);
    for j,mm in enumerate((np.arange(len(m)),m)):
        q=at(P[mm]);vv=at(vis[mm]);sx=at(v0[mm][:,0])
        c=samp(im,q[...,0],q[...,1]);w=samp(mask,q[...,0],q[...,1]).clip(0,1);z=samp(Zb.clip(0,1e4).astype('f4'),q[...,0],q[...,1])
        w=w*(q[...,2]<z+.35)*np.clip(vv-.12,0,1)**1.5*(.12+.88/(1+np.exp(-sx*1.6)))*ok
        w=cv2.erode(w,np.ones((3,3)));w=w**2.5;acc+=c*w[...,None];wt+=w
    c=acc/(wt[...,None]+1e-9);a=np.clip(wt/2e-3,0,1);a=cv2.erode(a,np.ones((5,5)))
    np.savez(f'bk_{name}.npz',pv=at(v0).astype('f4'),c=c,a=a,ok=ok,pos=pos.astype('f4'),hv=at(hv).astype('f4'))
    cv2.imwrite(f'bk_{name}.png',(c*a[...,None])[::2,::2])
