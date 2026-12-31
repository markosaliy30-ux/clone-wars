# fine sideburn / temple strands painted into the skin, run after tex.py
import numpy as np,cv2
from ras import *
from skin import hairfield
from scipy.spatial import cKDTree
D=np.load('ict.npz');V=np.load('head.npz')['V'].astype(float);v0=D['v'].astype(float);TT,fi=tris(D['T']);mt=D['mat'][fi]
VT,fv=tris(D['F']);assert (fv==fi).all()
rng=np.random.RandomState(4);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));S=2048;Q=4
for k,n in((0,'face'),(1,'back')):
    s=np.where((mt==k)&(VT.max(1)<11248))[0];uv=D['vt'][TT[s]]-[k,0];pv=np.c_[uv.reshape(-1,2)*[S,-S]+[0,S],np.zeros(len(uv)*3)];_,K,b=raster(pv,np.arange(len(uv)*3).reshape(-1,3),S,S,0)
    y,x=np.where(K>=0);t=VT[s[K[y,x]]];bb=np.asarray(b)[y,x];bb=bb if bb.shape[1]==3 else np.c_[1-bb.sum(1),bb]
    P=(V[t]*bb[...,None]).sum(1);P0=(v0[t]*bb[...,None]).sum(1);r=(np.abs(P[:,0])>4)&(P[:,2]>-2.)&(P[:,1]<9)&(P[:,1]>-5)
    x,y,P,P0=x[r],y[r],P[r],P0[r];print(n,len(P))
    if len(P)<100:continue
    hs=hairfield(P0,-.75);tr=cKDTree(P);c=cv2.imread(f'tex/{n}.png').astype('f4');la=np.zeros((S,S),'f4');sh=np.zeros((S,S),'f4')
    # area per pixel is roughly even inside the region, so pixels can be drawn directly
    w=ss(-.15,1.1,hs);N=int(26*w.sum()*(tr.query(P[::50],k=2)[0][:,1].mean()**2)*7);j=rng.choice(len(P),N,p=w/w.sum())
    p=P[j].copy();d=np.c_[np.zeros(N),-np.ones(N),-.35+rng.normal(0,.22,N)];d/=np.linalg.norm(d,axis=1,keepdims=True);L=rng.uniform(.35,.8,N);pt=[j]
    cur=p
    for i in range(6):
        cur=cur+d*(L/6)[:,None];d[:,2]-=.04;i_=tr.query(cur)[1];cur=P[i_];pt.append(i_)
    pt=np.stack(pt,1);X=np.stack([x[pt],y[pt]],2).astype('f4');ok=np.abs(np.diff(X,axis=1)).max((1,2))<25;X[:,1:-1]=(X[:,:-2]+2*X[:,1:-1]+X[:,2:])/4
    sc=S/2048
    for q,o,a in zip(X,ok,rng.uniform(.35,.95,N)):
        if not o:continue
        for i in range(6):
            m=np.zeros(1)
            cv2.line(la,tuple(int(v) for v in q[i]*16),tuple(int(v) for v in q[i+1]*16),float(a*(1-.12*i)),1,cv2.LINE_AA,4)
    base=np.zeros((S,S),'f4');base[y,x]=.62*ss(-.2,1.5,hs);base=cv2.GaussianBlur(base,(0,0),2)
    a=1-(1-base)*(1-.85*la);col=np.array([24,36,54.])+np.array([18,24,34.])*cv2.GaussianBlur(rng.rand(S,S).astype('f4'),(0,0),1.2)[...,None]
    cv2.imwrite(f'tex/{n}.png',np.clip(c*(1-a[...,None])+col*a[...,None],0,255))
