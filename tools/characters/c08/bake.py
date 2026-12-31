import numpy as np,cv2
from ras import *
D=np.load('ict.npz');Q=np.load('ref.npz');L=np.load('lm.npy');v0=D['v']
Vr,Vs,m,vis,Sr=[Q[k].astype(float) for k in('Vr','Vs','m','vis','Sr')];m=m.astype(int)
im=cv2.imread('hi.png').astype('f4');s=1500/1125
b,g,r=[cv2.GaussianBlur(im,(0,0),4)[...,i] for i in range(3)]
skin=((r-b>28)&(r>70)&(r>1.25*b)).astype('u1')
yy,xx=np.mgrid[:1500,:1500];skin[(yy>1060*s)]=0
skin[(yy>(740+ (0))*s)&(yy-740*s> -1.05*(xx-1010*s)+0)&(xx>560*s)&0>0]=0
skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((9,9)));skin=cv2.erode(skin,np.ones((13,13)))
ov=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
of=np.zeros((1500,1500),'u1');cv2.fillPoly(of,[(L[ov,:2]*s).astype(int)],1);of=cv2.erode(of,np.ones((25,25)))
# hair: dark, unsaturated, above jaw
FR=[(340,620),(392,520),(400,440),(440,400),(500,392),(600,385),(700,402),(760,402),(850,388),(900,385),(960,400),(1005,440),(1035,500),(1050,590),(1082,662),(1100,628),(1130,575),(1200,556),(1290,560),(1290,0),(300,0),(300,620)]
occ=np.zeros((1500,1500),'u1');cv2.fillPoly(occ,[np.array(FR)],1);occ=cv2.dilate(occ,np.ones((9,9)))
# where roots grow (fringe hangs below its roots)
RT=[(360,560),(396,500),(410,400),(450,320),(520,285),(650,275),(780,280),(900,300),(980,350),(1025,450),(1045,560),(1080,655),(1100,628),(1130,575),(1200,556),(1290,560),(1290,0),(300,0),(300,560)]
hair=np.zeros((1500,1500),'u1');cv2.fillPoly(hair,[np.array(RT)],1)
mask=np.maximum(skin,of)*(1-occ)
for e in([78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95],[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7],[362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]):
    a=np.zeros_like(mask);cv2.fillPoly(a,[(L[e,:2]*s).astype(int)],1);mask[cv2.dilate(a,np.ones((5,5)))>0]=0
mask=cv2.GaussianBlur(mask.astype('f4'),(0,0),3)*mask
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
    np.savez(f'bk_{name}.npz',c=c,a=a,ok=ok,pos=pos.astype('f4'),hv=at(hv).astype('f4'))
    cv2.imwrite(f'bk_{name}.png',(c*a[...,None])[::2,::2])
