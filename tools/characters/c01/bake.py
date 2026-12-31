import numpy as np,cv2
from ras import *
D=np.load('ict.npz');Q=np.load('ref.npz');L=np.load('lm.npy');v0=D['v']
Vr,Vs,m,vis,Sr=[Q[k].astype(float) for k in('Vr','Vs','m','vis','Sr')];m=m.astype(int)
im=cv2.imread('hi.png').astype('f4');s=1500/1125

from cfg import *
L15=L[:,:2]*s
def poly(ix):
    a=np.zeros((1500,1500),'u1');cv2.fillPoly(a,[np.asarray(ix,float).astype(int)],1);return a
EI=([33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7],[362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382])
MI=[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]
eyes=poly(L15[EI[0]])|poly(L15[EI[1]]);inner=poly(L15[MI])
im8=im.astype('u1').copy()
if GLASSES:
    lum=cv2.GaussianBlur(im8,(0,0),1.5).max(2)
    reg=np.zeros((1500,1500),'u1');reg[525:805,285:1020]=1
    g=((lum<112)&(reg>0)).astype('u1');g[cv2.dilate(eyes,np.ones((45,45)))>0]=0
    br=np.zeros_like(g)
    for q in([70,63,105,66,107],[336,296,334,293,300]):cv2.polylines(br,[L15[q].astype(int)],False,1,38)
    n_,lb,st_,_=cv2.connectedComponentsWithStats(g);g=np.isin(lb,[i for i in range(1,n_) if st_[i,4]>1500]).astype('u1')
    np.save('glass_mask.npy',g)
    g=cv2.dilate(g,np.ones((17,17)));g[(br>0)&(np.mgrid[:1500,:1500][0]<556)]=0
    # fill from bright skin only so lashes and hair do not smear in
    def pp(c,w):
        if c.shape[0]<3:return c/(w[...,None]+1e-6)
        z=lambda q:cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        lo=cv2.resize(pp(z(c),z(w)),(c.shape[1],c.shape[0]),interpolation=1);k=np.clip(w*1.0,0,1)[...,None];return c/np.maximum(w,1e-6)[...,None]*k+lo*(1-k)
    sk=((cv2.dilate(g,np.ones((7,7)))==0)&(poly(FACE)>0)&(im8[...,2]>150)&(cv2.dilate(eyes,np.ones((21,21)))==0)&(br==0)).astype('f4')
    h=pp(cv2.resize(im8.astype('f4')*sk[...,None],(1024,1024),interpolation=cv2.INTER_AREA),cv2.resize(sk,(1024,1024),interpolation=cv2.INTER_AREA));h=cv2.GaussianBlur(cv2.resize(h,(1500,1500)),(0,0),6)
    ne=cv2.GaussianBlur(cv2.dilate(eyes|(br>0).astype('u1'),np.ones((31,31))).astype('f4'),(0,0),8);gd=g.astype('f4');a_=(cv2.GaussianBlur(cv2.dilate(gd,np.ones((5,5))),(0,0),3)*ne+np.maximum(gd,cv2.GaussianBlur(cv2.dilate(gd,np.ones((25,25))),(0,0),11))*(1-ne))[...,None];im8=(im8*(1-a_)+h*a_).astype('u1')
if LASH:
    la=np.zeros((1500,1500),'f4')
    for q in([33,246,161,160,159,158,157,173],[398,384,385,386,387,388,466,263]):cv2.polylines(la,[(L15[q]-[0,6]).astype(int)],False,1.,11,cv2.LINE_AA)
    la=cv2.GaussianBlur(la,(0,0),2.2)[...,None]*.8;im8=(im8*(1-la)+np.array([34,40,54])*la).astype('u1')
lp=poly(L15[[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]]);lp[inner>0]=0
lp=cv2.GaussianBlur(cv2.erode(lp,np.ones((5,5))).astype('f4'),(0,0),4)[...,None];im8=np.clip(im8*(1-lp+lp*np.array(LIP)),0,255).astype('u1')
im=im8.astype('f4');cv2.imwrite('clean.png',im8)
yy,xx=np.mgrid[:1500,:1500]
mask=(poly(FACE)|poly(NECK));mask[(cv2.dilate(eyes,np.ones((7,7)))|cv2.dilate(inner,np.ones((13,13))))>0]=0
mask=cv2.erode(mask,np.ones((7,7)));mask=cv2.GaussianBlur(mask.astype('f4'),(0,0),4)*mask
hair=1-cv2.dilate(poly(FACE),np.ones((5,5)));cy=960;hair[cy:]=0
cv2.imwrite('mask.png',np.hstack([mask*255,hair*255])[::2,::2])
T,fi=tris(D['F']);TT,_=tris(D['T']);mt=D['mat'][fi]
P=Sr.copy();P[:,:2]*=s;hs=T.max(1)<11248
Zb,_,_=raster(P,T[hs],1500,1500,0);Zb=cv2.erode(Zb,np.ones((3,3)))
SZ=2048
def samp(a,x,y): return cv2.remap(a,x.astype('f4'),y.astype('f4'),cv2.INTER_CUBIC,borderValue=0)
hv=np.array([hair[int(np.clip(y,0,1499)),int(np.clip(x,0,1499))] for x,y in P[:,:2]]);hv=np.where((vis>.12)|(v0[:,1]>4),hv,0).astype(float);nr=v0[:,0]>=-.3;hv=np.where(nr,hv,hv[m])
from hairfield import field;hs,_=field(Vs,v0,HL,PX);hs=np.r_[hs,np.full(len(v0)-11248,-3.)];hv=np.clip(.5+hs/2.4,0,1);np.save('hv.npy',hv)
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
    np.savez(f'bk_{name}.npz',c=c,a=a,ok=ok,pos=pos.astype('f4'),hv=at(hv).astype('f4'),hs=at(hs).astype('f4'),sock=at(((np.arange(len(v0))>=11248)&(np.arange(len(v0))<13294)).astype(float)).astype('f4'))
    cv2.imwrite(f'bk_{name}.png',(c*a[...,None])[::2,::2])
