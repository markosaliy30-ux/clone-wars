# own cloth solver (XPBD): body moves from the rest pose to the idle pose, the suit drapes, then is un-posed back to the rest pose
import sys,numpy as np
from body import *
from numba import njit
M=np.load('poseM.npy');bfc=[F[i] for i in np.where(G=='body')[0]]
def pose_at(t):                                            # blend of the idle matrices (small rotations)
    from scipy.spatial.transform import Rotation as R,Slerp
    o=np.zeros_like(M)
    for i in range(len(M)):
        q=R.from_matrix(M[i,:3,:3]).as_rotvec()*t;r=R.from_rotvec(q).as_matrix();b=BN[i];h=jp(rig[b]['head']);o[i,:3,:3]=r;o[i,:3,3]=(h+((M[i,:3,:3]@h+M[i,:3,3])-h)*t)-r@h;o[i,3,3]=1
    return o
@njit(cache=True)
def solve(x,E,L,k,im):
    for i in range(len(E)):
        a=E[i,0];b=E[i,1];w=im[a]+im[b]
        if w==0:continue
        d0=x[a,0]-x[b,0];d1=x[a,1]-x[b,1];d2=x[a,2]-x[b,2];l=np.sqrt(d0*d0+d1*d1+d2*d2)+1e-12;kk=k[i]
        if kk<0:                                           # bend link: only resists folding
            if l>=L[i]:continue
            kk=-kk
        s=kk*(l-L[i])/l/w
        x[a,0]-=im[a]*s*d0;x[a,1]-=im[a]*s*d1;x[a,2]-=im[a]*s*d2;x[b,0]+=im[b]*s*d0;x[b,1]+=im[b]*s*d1;x[b,2]+=im[b]*s*d2
def links(v,f,scale):
    ed={};op={}
    for q in f:
        n=len(q)
        for i in range(n):ed[(min(q[i-1],q[i]),max(q[i-1],q[i]))]=.95
        if n==4:ed[(min(q[0],q[2]),max(q[0],q[2]))]=.35;ed[(min(q[1],q[3]),max(q[1],q[3]))]=.35
    nb=[[] for _ in v]
    for (a,b),k in ed.items():
        if k>.9:nb[a].append(b);nb[b].append(a)
    be={}
    for i,n in enumerate(nb):
        for a in range(len(n)):
            for b in range(a):
                d1=v[n[a]]-v[i];d2=v[n[b]]-v[i]
                if d1@d2<-.8*np.linalg.norm(d1)*np.linalg.norm(d2):
                    be[(min(n[a],n[b]),max(n[a],n[b]))]=-BEND
    E=np.array(list(ed)+list(be));k=np.array(list(ed.values())+list(be.values()));m=(v[E[:,0]]+v[E[:,1]])/2;d=v[E[:,0]]-v[E[:,1]];L=np.linalg.norm(d,axis=1);L=L*scale(m,d/L[:,None]);p=np.random.RandomState(0).permutation(len(E));return E[p].astype(np.int64),L[p],k[p],nb
def weights(v,f,nb,sel,it):
    b=[i for i in bodyv if sel(i)];b=np.array(b);d,j=cKDTree(V[b]).query(v,k=6);u=1/(d+.01)**2;u/=u.sum(1,keepdims=True);w=(WM[b][j]*u[...,None]).sum(1);A=np.zeros((len(v),4),int)
    for i,n in enumerate(nb):A[i]=(n+[i]*4)[:4]
    for _ in range(it):w=.5*w+.5*w[A].mean(1)
    return w/w.sum(1,keepdims=True),A
from scipy.spatial import cKDTree
def run(v,f,w,E,L,k,nb,fix,frames,ramp,colextra=None,margin=.006,damp=.985,sub=6,g=3.2,fric=.35,log=''):
    x=v.copy();p=x.copy();dt=1/60/sub;im=np.ones(len(v));sel=[i for i in bodyv]
    F3=bfc
    for fr in range(frames):
        t=min(1,fr/ramp);t=t*t*(3-2*t);Mt=pose_at(t);B=lbs(V,WM,Mt);Bn=nm(B,F3) if fr<=ramp else Bn;cp=B[bodyv];cn=Bn[bodyv]
        if colextra:cp2,cn2=colextra(t,Mt)
        else:cp2=cn2=None
        if fr<=ramp:
            tree=cKDTree(cp);tr2=cKDTree(cp2) if cp2 is not None else None
        if fr<ramp:                                        # carry the cloth with the body so nothing tunnels
            t0=min(1,max(0,(fr-1))/ramp);t0=t0*t0*(3-2*t0);M0=pose_at(t0);d=lbs(unlbs(x,w,M0),w,Mt)-x;x=x+d;p=p+d
        d,j=tree.query(x,k=3);u=1/(d+1e-4);u/=u.sum(1,keepdims=True);qp=(cp[j]*u[...,None]).sum(1);qn=(cn[j]*u[...,None]).sum(1);qn/=np.linalg.norm(qn,axis=1,keepdims=True)+1e-9
        if tr2 is not None:
            d2,j2=tr2.query(x,k=3);u=1/(d2+1e-4);u/=u.sum(1,keepdims=True);qp2=(cp2[j2]*u[...,None]).sum(1);qn2=(cn2[j2]*u[...,None]).sum(1);qn2/=np.linalg.norm(qn2,axis=1,keepdims=True)+1e-9
        fx=fix(t,Mt,x) if fix else None
        for s in range(sub):
            vel=(x-p)*damp;p=x.copy();x=x+vel;x[:,1]-=g*dt*dt
            for it in range(7):
                solve(x,E,L,k,im)
                if fx is not None:i,q,a=fx;x[i]+=(q-x[i])*(a[:,None] if np.ndim(a) else a)
            for P_,N_,D_,mg in((qp,qn,d,margin),)+(((qp2,qn2,d2,.004),) if tr2 is not None else ()):
                h=((x-P_)*N_).sum(1);c=(h<mg)&(h>-.06)&(D_[:,0]<.07);x[c]+=N_[c]*(mg-h[c])[:,None];p[c]+=(x[c]-p[c])*fric
        if fr%40==0:print(log,fr,np.abs(x-p).max().round(5),flush=True)
    return x
