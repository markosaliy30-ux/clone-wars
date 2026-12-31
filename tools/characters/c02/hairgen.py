import numpy as np
from scipy.spatial import cKDTree
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def nz(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
def hairline(p):
    x=np.abs(p[:,0]);return p[:,1]-(11.6-.118*x**2)
def scalp_mask(v0):
    f=ss(-.35,.55,hairline(v0))*(v0[:,2]>.6);b=ss(3.4,4.4,v0[:,1])*ss(1.4,.4,v0[:,2]);n=ss(-4.6,-3.4,v0[:,1])*(v0[:,2]<-1.2)
    return np.maximum(np.maximum(f,b),n)
def grow(P,v0,V,N,tris,h,body,bodyN,n,nseg,rng,wmul):
    """V,N head verts/normals in cm; body verts in same frame. returns list of cards (centre pts, side, normal, width, tile)"""
    ht=cKDTree(V);bt=cKDTree(body)
    A=np.linalg.norm(np.cross(V[tris[:,1]]-V[tris[:,0]],V[tris[:,2]]-V[tris[:,0]]),axis=1)*(h[tris].mean(1)>.5)
    # top of the head gets more roots: it feeds the visible outer layer
    A=A*(1+1.2*ss(6,12,V[tris].mean(1)[:,1]))
    cc=V[tris].mean(1);hh_=hairline(cc);A=A*np.where((cc[:,2]>1)&(hh_<2.4),2.6,1)*np.where((np.abs(cc[:,0])<1.6)&(cc[:,1]>10)&(cc[:,2]>0),2.6,1)
    A=A*np.where((cc[:,2]<-2)&(cc[:,1]<6),1.9,1)
    if P.get('strat'):
        o_=np.lexsort((np.round(cc[:,1]/3),np.round(np.arctan2(cc[:,0],cc[:,2]+1)*4)));cu=np.cumsum(A[o_])/A.sum();k=o_[np.searchsorted(cu,(np.arange(n)+rng.rand(n))/n).clip(0,len(tris)-1)][rng.permutation(n)]
    else:k=rng.choice(len(tris),n,p=A/A.sum())
    b=rng.dirichlet([1,1,1],n)
    p=(V[tris[k]]*b[...,None]).sum(1);nn=nz((N[tris[k]]*b[...,None]).sum(1))
    lay=np.clip(ss(2,12,p[:,1])*.75+rng.uniform(-.25,.35,n),P.get('lay0',0),1)*P.get('laym',1)          # high roots = outer layer
    order=np.argsort(rng.rand(n));side=np.sign(p[:,0]+rng.randn(n)*.12)
    tip=P['tip'][0]+rng.randn(n)*P['tip'][1]*.6+ (1-lay)*2
    tip=tip-P.get('bt',0)*ss(1.5,-4,p[:,2])
    Ry=np.array(P['R'][::-1],float)
    back=ss(1.5,-4,p[:,2])
    d=nz(np.stack([side*(1-.75*back)*1.,-.15-.4*back,-.25-.8*back],1));d=nz(d-(d*nn).sum(1)[:,None]*nn+nn*.35)
    step=.8;pts=[p.copy()];q=p.copy();alive=np.ones(n,bool);T=105;s=0
    # target azimuth: front roots end in front of the shoulders
    az0=np.degrees(np.arctan2(np.abs(p[:,0])+.4,p[:,2]+.6))
    az=np.clip(np.interp(az0,[0,40,90,130,180],[60,64,84,128,176])+rng.randn(n)*13,P['thmin'],180)
    for i in range(T):
        s+=step;g=np.array([0,-1.,0])
        d=nz(d*.72+g*(.30 if i>2 else .12));q=q+d*step
        # head collision
        dist,j=ht.query(q);hn=N[j];sd=((q-V[j])*hn).sum(1);m=(P['m'][0]+P['m'][1]*lay)*min(1,.22+s/9)
        pen=np.where(dist<4.5,np.maximum(0,m-sd),0);q=q+hn*pen[:,None]
        # volume and azimuth below the crown
        cz=-.6;r=np.hypot(q[:,0],(q[:,2]-cz));y=q[:,1]
        Rt=np.interp(y,Ry[:,0],Ry[:,1]);inner=np.where(y>-6,8.0,6.6);rt=inner+(Rt-inner)*(lay**.8);w=ss(9.8,2,y)*.26
        th=np.degrees(np.arctan2(np.abs(q[:,0]),q[:,2]-cz));sg=np.where(np.abs(q[:,0])>.6,np.sign(q[:,0]),side)
        tm=np.where(y>-8.5,az,np.maximum(az-(-8.5-y)*2.0*(az<100),26));wa=ss(8,1,y)*.16
        th2=th+(tm-th)*wa;lim=np.where((y<9.2)&(y>-9.5),P['thmin'],0);th2=np.maximum(th2,np.minimum(lim,th2+14*ss(9.2,7,y)))
        r2=r+(rt-r)*w
        on=y<9.5
        sq=np.interp(th2,[0,60,110,180],[1.,1.,.97,.93])
        q=np.where(on[:,None],np.stack([sg*r2*np.sin(np.radians(th2)),y,cz+r2*np.cos(np.radians(th2))],1),q)
        # keep the forehead clear: hair stays outside the hairline
        xh=np.sqrt(np.maximum(11.6-q[:,1],0)/.118);k=(q[:,2]>2)&(q[:,1]>3.5)&(np.abs(q[:,0])<np.minimum(xh+.1,8));q[k,0]=(np.where(np.abs(q[:,0])>.3,np.sign(q[:,0]),side)*(np.abs(q[:,0])*.35+np.minimum(xh+.1,8)*.65))[k]
        # clothing collision
        dist,j=bt.query(q);sd=((q-body[j])*bodyN[j]).sum(1);mb=.9+1.8*lay
        pen=np.where((dist<5),np.maximum(0,mb-sd),0);q=q+bodyN[j]*np.minimum(pen,.7)[:,None]
        d=nz(q-pts[-1]);q=pts[-1]+d*step
        alive&=q[:,1]>tip;q=np.where(alive[:,None],q,pts[-1]+d*1e-3);pts.append(q.copy())
    C=np.stack(pts,1)                                            # n,T+1,3
    for _ in range(30):C[:,1:-1]=.25*C[:,:-2]+.5*C[:,1:-1]+.25*C[:,2:]
    # smoothing pulls long locks into the cloth: lift them clear once more
    for _ in range(3):
        q=C.reshape(-1,3);dist,j=bt.query(q);sd=((q-body[j])*bodyN[j]).sum(1);mb=np.repeat(1.5+1.5*lay,C.shape[1]);pen=np.where((dist<5)&(q[:,1]<-6),np.maximum(0,mb-sd),0)
        C=(q+bodyN[j]*np.minimum(pen,3)[:,None]).reshape(C.shape)
        for _ in range(5):C[:,1:-1]=.25*C[:,:-2]+.5*C[:,1:-1]+.25*C[:,2:]
    return C,lay,nn
def resample(C,m):
    L=np.concatenate([np.zeros((len(C),1)),np.cumsum(np.linalg.norm(np.diff(C,axis=1),axis=2),1)],1);o=np.zeros((len(C),m,3))
    for i in range(len(C)):
        t=np.linspace(0,L[i,-1],m)
        for a in range(3):o[i,:,a]=np.interp(t,L[i],C[i,:,a])
    return o,L[:,-1]
def cards(P,C,lay,rng,seg,wmul,V,N,wave=True,tiles=None,width=None,roll=.45):
    n=len(C);C,L=resample(C,seg+1);t=np.linspace(0,1,seg+1)
    ax=np.stack([C[...,0],np.zeros_like(t)[None]+C[...,1]*0,C[...,2]+.6],-1)
    top=ss(4,11,C[...,1])[...,None];ctr=np.array([0,4,-.5]);out=nz(nz(ax)*(1-top)+nz(C-ctr)*top)
    tg=nz(np.gradient(C,axis=1));sd=nz(np.cross(tg,out))
    if wave:
        A,wl=P['wave'];ph=(np.degrees(np.arctan2(C[:,seg//2,0],C[:,seg//2,2]))/360*26)//1*2.4+rng.randn(n)*(.5 if not P['curl'] else 2)
        amp=A*rng.uniform(.5,1.3,n)[:,None]*np.minimum(1,t[None]*2.2);wl=wl*rng.uniform(.85,1.2,n)
        a=ph[:,None]+t[None]*(L/wl)[:,None]*2*np.pi
        C=C+sd*(np.sin(a)*amp)[...,None]+out*(np.cos(a)*amp*.55+amp*.3)[...,None]
        tg=nz(np.gradient(C,axis=1));sd=nz(np.cross(tg,out))
    ro=(rng.randn(n)*roll)[:,None,None];s2=nz(sd*np.cos(ro)+out*np.sin(ro))
    w=(P['w'] if width is None else width)*wmul*rng.uniform(.75,1.25,n)[:,None]*(.72+.28*np.sin(np.pi*np.minimum(1,t*1.6+.12)))[None]*np.where(t>.7,1-(t-.7)/.3*(1-P['taper']),1)[None]
    a=C-s2*w[...,None]/2;b=C+s2*w[...,None]/2;mid=C+out*(w*.14)[...,None]
    if tiles is None:tiles=np.where(lay<.42,0,np.where(rng.rand(n)<.5,1,np.where(rng.rand(n)<.7,2,3)))
    nr=nz(out+rng.randn(n,1,3)*.10);return a,b,nz(nr-s2*.45),nz(nr+s2*.45),tiles,t
def mesh(a,b,na,nb,tiles,t):
    n,m,_=a.shape;v=np.stack([a,b],2).reshape(-1,3);nn=np.stack([na,nb],2).reshape(-1,3);f=[];uv=[]
    for i in range(n):
        o=i*m*2;u0=tiles[i]*.25+.008;u1=u0+.234
        for j in range(m-1):
            f.append([o+2*j,o+2*j+1,o+2*j+3,o+2*j+2]);uv.append(np.array([[u0,1-t[j]],[u1,1-t[j]],[u1,1-t[j+1]],[u0,1-t[j+1]]])*[1,.994]+[0,.003])
    return v,nn,f,uv
def face_out(v,n,f,uv):
    """wind every face to agree with its shading normal, or double-sided shading flips it to a bright rim"""
    for i,q in enumerate(f):
        g=np.cross(v[q[2]]-v[q[0]],v[q[3]]-v[q[1]])
        if g@n[q].sum(0)<0:f[i]=list(q)[::-1];uv[i]=uv[i][::-1]
    return v,n,f,uv
def fringe(V,N,rng,n,lod):
    """parted curtain fringe: roots at the hairline, tips swept outwards at brow height"""
    fr=np.where((V[:,2]>2))[0];t=cKDTree(V[fr][:,:2]);C=[];T=24
    for i in range(n):
        x0=rng.uniform(-5.2,5.2);s=np.sign(x0+rng.randn()*.5) or 1;y0=9.9+rng.uniform(0,2.4)-.10*abs(x0)
        a=abs(x0)/5.2;xe=x0+s*rng.uniform(.5,1.6)*(.5+.8*a);ye=5.3-rng.uniform(-.6,.9)-(max(0,a-.66)*13);xe+=s*max(0,a-.6)*3.2
        if abs(xe)<1.2 and rng.rand()<.8:ye+=1.6
        q=np.linspace(0,1,T);X=x0+(xe-x0)*q**1.7;Y=y0+(ye-y0)*q
        d,j=t.query(np.c_[X,Y],k=4);w=1/(d+.05);Z=(V[fr][j][...,2]*w).sum(1)/w.sum(1)
        m=.3+rng.uniform(.25,1.05)*np.sin(np.pi*np.clip(q*.86+.08,0,1));C.append(np.c_[X,Y,Z+m])
        o=np.maximum(0,np.abs(X)-5.6);C[-1][:,2]-=0;C[-1][:,0]+=s*np.where(np.abs(X)>5,m*.9,0)
    C=np.array(C)
    for _ in range(3):C[:,1:-1]=.25*C[:,:-2]+.5*C[:,1:-1]+.25*C[:,2:]
    return C
