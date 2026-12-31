"""signed distance (cm) from the traced hairline for head vertices: + hair, - skin"""
import numpy as np
from scipy.spatial import cKDTree
def curve(HL,px,ptop):
    t=np.linspace(0,1,160);P=np.array(HL,float);u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];u/=u[-1]
    from scipy.interpolate import PchipInterpolator as I
    C=np.c_[I(u,P[:,0])(t),I(u,P[:,1])(t)]
    f=np.clip(1-C[:,0]/4.5,0,1)
    R=C.copy();R[:,0]+=px*f;L=C.copy();L[:,0]=-L[:,0]+px*f
    return np.vstack([L[::-1],R[1:]])
def field(Vs,v0,HL,px):
    n=11248;V=Vs[:n];C=curve(HL,px,0);x,y,z=V.T;yb=C[:,1].min()
    from matplotlib.path import Path
    pg=np.vstack([C,[[30,yb],[30,-60],[-30,-60],[-30,yb]]]);ins=Path(pg).contains_points(V[:,:2])
    fr=np.where(v0[:n,2]>.5)[0];fr=fr[(fr<6706)|(fr>7440)];fr=fr[V[fr,1]>0]
    # curve points on the surface
    k=cKDTree(V[fr][:,:2]);d,i=k.query(C,k=4);w=1/(d+.05);w/=w.sum(1,keepdims=True);Z=(V[fr][i][...,2]*w).sum(1);C3=np.c_[C,Z]
    dist=cKDTree(C3).query(V)[0]
    skin=(ins&(v0[:n,2]>.8))|((v0[:n,1]<yb)&(v0[:n,2]>-1.))
    hair=~skin&(v0[:n,1]>-4.2)
    hair&=~((v0[:n,2]>-1.)&(v0[:n,1]<yb))
    s=np.where(hair,dist,-dist);far=(v0[:n,2]<.8);s=np.where(far,np.where(hair,1.6,-1.6),s)
    ear=(np.arange(n)>=6706)&(np.arange(n)<=7440);s[ear]=-1.6
    return np.clip(s,-3,3),C3
