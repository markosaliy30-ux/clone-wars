"""Real spectacle geometry from a photo trace.
build(trace, p, cam, Vs, ear_top) -> dict of parts {'frame':(v,f),'lens':(v,f)} in ICT model units (cm).
trace: lens opening of the NEAR (subject's left) lens, clockwise or not, in face.png pixels (hi.png px * .75).
p: fit parameters (p.npy)."""
import numpy as np
from scipy.spatial.transform import Rotation as R
Fo=2600.;C0=562.5
def unproject(xy,p,z0):
    """photo pixel -> model point on plane z=z0"""
    Q=R.from_rotvec(p[:3]).inv();o=Q.apply(-p[3:6]);xy=np.atleast_2d(xy).astype(float)
    d=Q.apply(np.c_[(xy[:,0]-C0)/Fo,-(xy[:,1]-C0)/Fo,-np.ones(len(xy))]);t=(z0-o[2])/d[:,2];return o+d*t[:,None]
def smooth_loop(P,n):
    P=np.asarray(P,float);m=len(P);out=[]
    for i in range(n):
        u=i*m/n;k=int(u);t=u-k;a,b,c,d=[P[(k+j)%m] for j in(-1,0,1,2)]
        out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(out)
def build(trace,p,Vs,ear_top,rim=.32,top=.24,depth=.34,n=40,gap=1.0,wrap=.012,z0=None):
    eyes=np.vstack([Vs[21451:22221],Vs[23021:23791]])
    if z0 is None:z0=eyes[:,2].max()+gap
    L=unproject(trace,p,z0)[:,:2]
    if ((L[:,0]*np.roll(L[:,1],-1)-L[:,1]*np.roll(L[:,0],-1)).sum())<0:L=L[::-1]
    # soft rectangle with a flat top, sized from the trace
    x0,x1=L[:,0].min(),L[:,0].max();y0,y1=L[:,1].min()+.05,L[:,1].max()-.10;a=np.linspace(0,2*np.pi,160,endpoint=False);ca,sa=np.cos(a),np.sin(a)
    e=np.where(sa>0,4.4,2.6);X=np.sign(ca)*np.abs(ca)**(2/e);Y=np.sign(sa)*np.abs(sa)**(2/e)
    Y=Y-.07*np.where(Y>0,X**2,0)*(X<0);X=np.where(X<0,X*(1-.20*(.5-.5*Y)),X*(1-.05*(.5-.5*Y)))
    L=np.c_[(x0+x1)/2+X*(x1-x0)/2,(y0+y1)/2+Y*(y1-y0)/2];cl=np.r_[0,np.cumsum(np.linalg.norm(np.roll(L,-1,0)-L,axis=1))];L=np.r_[L,L[:1]];L=np.c_[[np.interp(np.arange(n)/n*cl[-1],cl,L[:,i]) for i in(0,1)]].T
    I=smooth_loop(L,n);T=np.roll(I,-1,0)-np.roll(I,1,0);N=np.c_[T[:,1],-T[:,0]];N/=np.linalg.norm(N,axis=1,keepdims=True)
    cy=I[:,1].mean();hh=np.ptp(I[:,1]);w=rim+top*np.clip((I[:,1]-cy)/hh*2,0,1)
    O=I+N*w[:,None]
    face=Vs[:9409]
    z=lambda q:z0-wrap*q[:,0]**2
    # keep the rim off brows, nose and cheeks
    sh=0
    for q in(I,O):
        for a in q:
            k=np.hypot(face[:,0]-a[0],face[:,1]-a[1])<.3
            if k.any():sh=max(sh,face[k,2].max()+.08-(z(a[None])[0]-depth))
    z1=z0+min(sh,1.2)
    zf=lambda q:z1-wrap*q[:,0]**2
    fv=[];ff=[];lv=[];lf=[]
    def tube(P,F):          # rows of 4-corner sections
        b=len(fv);m=len(P[0]);
        for s in P:fv.extend(s)
        for i in range(len(P)-1):
            for j in range(m):F.append([b+i*m+j,b+i*m+(j+1)%m,b+(i+1)*m+(j+1)%m,b+(i+1)*m+j])
        F.append([b+j for j in range(m)][::-1]);F.append([b+(len(P)-1)*m+j for j in range(m)])
    for sd in(1,-1):
        b=len(fv);m=np.array([sd,1,1]);bev=.06
        rings=[np.c_[I,zf(I)-depth],np.c_[I,zf(I)-bev],np.c_[I+N*bev,zf(I)],np.c_[O-N*bev,zf(O)],np.c_[O,zf(O)-bev],np.c_[O,zf(O)-depth]]
        for r in rings:fv.extend(r*m)
        k=len(rings)
        for r in range(k):
            for i in range(n):
                q=[b+r*n+i,b+r*n+(i+1)%n,b+((r+1)%k)*n+(i+1)%n,b+((r+1)%k)*n+i];ff.append(q if sd<0 else q[::-1])
        b=len(lv);c=I.mean(0);lv.append(np.array([c[0],c[1],z1-wrap*c[0]**2-depth*.45])*m)
        for a in np.c_[I,zf(I)-depth*.5]:lv.append(a*m)
        lf+=[[b,b+1+i,b+1+(i+1)%n][::(1 if sd>0 else -1)] for i in range(n)]
        # temple arm
        h=O[np.argmax(O[:,0]+.45*O[:,1])];hz=z1-wrap*h[0]**2-depth*.5;e=np.array([abs(ear_top[0])+.12,ear_top[1]+.05,ear_top[2]])
        path=[np.array([h[0]-.30,h[1]-.28,hz+.10]),np.array([h[0]+.12,h[1]-.28,hz+.02]),np.array([h[0]+.22,h[1]-.28,hz-.35])]
        a=path[-1]
        for t in(.33,.66,1.):path.append(a*(1-t)+e*t+np.array([.12*np.sin(np.pi*t),0,0]))
        path+= [e+np.array([-.05,-.35,-1.1]),e+np.array([-.2,-1.3,-2.0]),e+np.array([-.35,-2.3,-2.5])]
        S=[]
        for i,q in enumerate(path):
            t=path[min(i+1,len(path)-1)]-path[max(i-1,0)];t/=np.linalg.norm(t);x=np.cross([0,1,0],t);x/=np.linalg.norm(x);u=np.cross(t,x);g=.30 if i<3 else .23
            s=[q+x*.09+u*g,q-x*.09+u*g,q-x*.09-u*g,q+x*.09-u*g];S.append([a_*m for a_ in s])
        if sd<0:S=[s[::-1] for s in S]
        tube(S,ff)
    # bridge
    j=np.argmin(O[:,0]);ys=O[j,1];br=O[(O[:,0]<O[:,0].min()+.35)&(O[:,1]>cy)];yt=br[:,1].max() if len(br) else ys+.4
    X=np.linspace(-(O[j,0]+.28),O[j,0]+.28,9);w_=.24;S=[]
    for x in X:
        y=yt-.32+.14*(1-(x/X[-1])**2);zz=z1-wrap*x*x;S.append([np.array([x,y+w_,zz-.03]),np.array([x,y+w_,zz-depth]),np.array([x,y-w_,zz-depth]),np.array([x,y-w_,zz-.03])])
    tube(S,ff)
    return dict(frame=(np.array(fv),ff),lens=(np.array(lv),lf),z=z1)
