import numpy as np
from scipy.spatial import cKDTree
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def nz(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
def hairline(p):
    x=np.abs(p[:,0]);return p[:,1]-(9.5-.55*np.maximum(0,x-3.6)**1.55)
def scalp_mask(v0):
    f=ss(-.35,.55,hairline(v0))*(v0[:,2]>.6);b=ss(3.4,4.4,v0[:,1])*ss(1.4,.4,v0[:,2]);n=ss(-4.6,-3.4,v0[:,1])*(v0[:,2]<-1.2)
    return np.maximum(np.maximum(f,b),n)
def grow(P,v0,V,N,tris,h,body,bodyN,n,nseg,rng,wmul):
    """V,N head verts/normals in cm; body verts in same frame. returns list of cards (centre pts, side, normal, width, tile)"""
    ht=cKDTree(V);bt=cKDTree(body)
    A=np.linalg.norm(np.cross(V[tris[:,1]]-V[tris[:,0]],V[tris[:,2]]-V[tris[:,0]]),axis=1)*(h[tris].mean(1)>.5)
    # top of the head gets more roots: it feeds the visible outer layer
    A=A*(1+1.2*ss(6,12,V[tris].mean(1)[:,1]))
    mt_=V[tris].mean(1);A=A*(1+7*np.exp(-(mt_[:,0]/2.2)**2)*ss(10,12,mt_[:,1])*(mt_[:,2]>-4))
    k=rng.choice(len(tris),n,p=A/A.sum());b=rng.dirichlet([1,1,1],n)
    p=(V[tris[k]]*b[...,None]).sum(1);nn=nz((N[tris[k]]*b[...,None]).sum(1))
    lay=np.clip(ss(2,12,p[:,1])*.75+rng.uniform(-.25,.35,n),0,1)          # high roots = outer layer
    order=np.argsort(rng.rand(n));side=np.sign(p[:,0]+rng.randn(n)*.12)
    tip=P['tip'][0]+rng.randn(n)*P['tip'][1]*.6+ (1-lay)*2
    Ry=np.array(P['R'][::-1],float)
    back=ss(1.5,-4,p[:,2])
    d=nz(np.stack([side*(1-.75*back)*1.,-.15-.4*back,-.25-.8*back],1));d=nz(d-(d*nn).sum(1)[:,None]*nn+nn*.35)
    # every strand heads for its own place round the head, so nothing piles up at the temples
    az0=np.degrees(np.arctan2(np.abs(p[:,0])+.4,p[:,2]+.6));az=np.clip(np.interp(az0,[0,40,90,130,180],[62,68,88,128,176])+rng.randn(n)*12,P['thmin']+2,180)
    rg=np.interp(3.,Ry[:,0],Ry[:,1])*.92;tg_=np.stack([side*rg*np.sin(np.radians(az)),np.full(n,3.),-.6+rg*np.cos(np.radians(az))],1)
    d2=nz(tg_-p);d2=nz(d2-(d2*nn).sum(1)[:,None]*nn+nn*.3);hi_=ss(5,9,p[:,1])[:,None];d=nz(d*(1-hi_)+d2*hi_)
    step=.8;pts=[p.copy()];q=p.copy();alive=np.ones(n,bool);T=70;s=0
    # target azimuth: front roots end in front of the shoulders
    for i in range(T):
        s+=step;g=np.array([0,-1.,0])
        d=nz(d*.72+g*(.30 if i>2 else .12));q=q+d*step
        # head collision
        dist,j=ht.query(q);hn=N[j];sd=((q-V[j])*hn).sum(1);m=(P['m'][0]+P['m'][1]*lay)*min(1,.35+s/7)
        pen=np.where(dist<4.5,np.maximum(0,m-sd),0);q=q+hn*pen[:,None]
        # volume and azimuth below the crown
        cz=-.6;r=np.hypot(q[:,0],(q[:,2]-cz));y=q[:,1]
        Rt=np.interp(y,Ry[:,0],Ry[:,1]);inner=np.where(y>-6,8.0,6.6);rt=inner+(Rt-inner)*(lay**.8);w=ss(9.5,-1,y)*.20
        th=np.degrees(np.arctan2(np.abs(q[:,0]),q[:,2]-cz));sg=np.where(np.abs(q[:,0])>.6,np.sign(q[:,0]),side)
        tm=np.where(y>-8.5,az,np.maximum(az-(-8.5-y)*2.0*(az<100),26));wa=ss(8,1,y)*.16
        th2=th+(tm-th)*wa;lim=np.where((y<11.5)&(y>-9.5),P['thmin'],0);th2=np.maximum(th2,np.minimum(lim,th2+12*ss(11.5,7,y)))
        r2=r+(rt-r)*w
        on=y<11.5
        sq=np.interp(th2,[0,60,110,180],[1.,1.,.97,.93])
        q=np.where(on[:,None],np.stack([sg*r2*np.sin(np.radians(th2)),y,cz+r2*np.cos(np.radians(th2))],1),q)
        # clothing collision
        dist,j=bt.query(q);sd=((q-body[j])*bodyN[j]).sum(1);mb=.9+1.8*lay
        pen=np.where((dist<3)&(sd>-1.5),np.maximum(0,mb-sd),0);q=q+bodyN[j]*np.minimum(pen,.7)[:,None]
        d=nz(q-pts[-1]);q=pts[-1]+d*step
        alive&=q[:,1]>tip;q=np.where(alive[:,None],q,pts[-1]+d*1e-3);pts.append(q.copy())
    C=np.stack(pts,1)                                            # n,T+1,3
    for _ in range(30):C[:,1:-1]=.25*C[:,:-2]+.5*C[:,1:-1]+.25*C[:,2:]
    # end a strand where it would dive into the clothes
    dq,j=bt.query(C.reshape(-1,3));sd=((C.reshape(-1,3)-body[j])*bodyN[j]).sum(1).reshape(n,-1);inb=(sd<.25)&(dq.reshape(n,-1)<4)&(C[...,1]<-8)
    for i in np.where(inb.any(1))[0]:
        k0=max(2,inb[i].argmax());C[i,k0:]=C[i,k0-1]
    # drop strands that wandered off on their own
    mp=C[:,14:52:4].reshape(-1,3);dn=cKDTree(mp).query(mp,k=14)[0][:,-1].reshape(n,-1);bad=(dn.max(1)>np.percentile(dn.max(1),93));C=C[~bad]
    return C,lay[~bad],nn[~bad]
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
        A,wl=P['wave'];cid=((np.degrees(np.arctan2(C[:,seg//2,0],C[:,seg//2,2]))+180)/360*22).astype(int)*3+(lay*2.99).astype(int);ph=np.random.RandomState(5).uniform(0,6.28,200)[cid]+rng.randn(n)*(.22 if not P['curl'] else 2)
        amp=A*rng.uniform(.5,1.3,n)[:,None]*np.minimum(1,t[None]*2.2);wl=wl*rng.uniform(.85,1.2,n)
        a=ph[:,None]+t[None]*(L/wl)[:,None]*2*np.pi
        if not P['curl'] and width is None:a=ph[:,None]-C[...,1]/P['wave'][1]*2*np.pi;amp=A*rng.uniform(.8,1.2,n)[:,None]*ss(9,-2,C[...,1])
        C=C+sd*(np.sin(a)*amp)[...,None]+out*(np.cos(a)*amp*.55+amp*.3)[...,None]
        tg=nz(np.gradient(C,axis=1));sd=nz(np.cross(tg,out))
    for j in range(1,sd.shape[1]):f_=np.sign((sd[:,j]*sd[:,j-1]).sum(1));sd[:,j]*=np.where(f_==0,1,f_)[:,None]
    ro=(rng.randn(n)*roll/wmul**1.5)[:,None]*(.25+.75*np.minimum(1,t*3))[None];ro=ro[...,None];s2=nz(sd*np.cos(ro)+out*np.sin(ro))
    w=(P['w'] if width is None else width)*wmul*rng.uniform(.75,1.25,n)[:,None]*(.72+.28*np.sin(np.pi*np.minimum(1,t*1.6+.12)))[None]*np.where(t>.7,1-(t-.7)/.3*(1-P['taper']),1)[None]
    if wmul>1.1:w=w*(.5+.5*np.minimum(1,t*4))[None]
    a=C-s2*w[...,None]/2;b=C+s2*w[...,None]/2;mid=C+out*(w*.14)[...,None]
    if tiles is None:tiles=np.where(lay<.42,0,np.where(rng.rand(n)<.5,1,np.where(rng.rand(n)<.7,2,3)))
    k_=np.cross(sd,tg);k_=k_*np.sign((k_*out).sum(-1,keepdims=True));nr=nz(out*.55+nz(k_)*.45+rng.randn(n,1,3)*(.10 if P['curl'] else .035));e_=.45 if P['curl'] else .22;return a,b,nz(nr-s2*e_),nz(nr+s2*e_),tiles,t
def mesh(a,b,na,nb,tiles,t,fix=False):
    n,m,_=a.shape
    # strands rooted at the temples: narrow root, no dark root colour, so no end shows as a shard
    r=(a[:,0]+b[:,0])/2;tp=fix&(r[:,2]>.5)&(r[:,1]<10.2)
    if tp.any():
        k=(.12+.88*ss(0,.28,t))[None,:,None];c=(a[tp]+b[tp])/2;a[tp]=c+(a[tp]-c)*k;b[tp]=c+(b[tp]-c)*k
    v=np.stack([a,b],2).reshape(-1,3);nn=np.stack([na,nb],2).reshape(-1,3);f=[];uv=[]
    for i in range(n):
        o=i*m*2;V_=(.42+.58*t) if tp[i] else t;u0=(1 if tp[i] and tiles[i]==0 else tiles[i])*.25+.008;u1=u0+.234
        for j in range(m-1):
            f.append([o+2*j,o+2*j+1,o+2*j+3,o+2*j+2]);uv.append(np.array([[u0,1-V_[j]],[u1,1-V_[j]],[u1,1-V_[j+1]],[u0,1-V_[j+1]]])*[1,.994]+[0,.003])
    return v,nn,f,uv
def fringe(V,N,rng,n,lod):
    """parted curtain fringe: roots at the hairline, tips swept outwards at brow height"""
    fr=np.where((V[:,2]>0)&(np.arange(len(V))<13000))[0];t=cKDTree(V[fr][:,:2]);C=[];FR_=[];T=24
    # curtain: every lock leaves the centre parting, falls over the forehead and curves outwards;
    # inner locks stop at the brow, outer ones run on into the side lengths
    for i in range(n):
        sg=1 if i%2 else -1;u=min(1,((rng.randint(9)+.5)/9)**1.15+rng.randn()*.03);u=max(.02,u)
        x0=sg*(.35+3.1*u+rng.randn()*.18);y0=11.9-1.1*u+rng.uniform(-.9,.9)
        xe=sg*(.95+6.4*u**.9+.7*ss(.35,.7,u)+rng.randn()*.10);ye=5.75-.5*u-4.8*max(0,u-.66)/.34+rng.uniform(-.45,.5)
        pw=(.22,.78,3.)
        if i%5>2:                                            # face-framing locks close the temples
            h_=rng.rand();x0=sg*(2.2+3.2*h_);y0=11.2-1.5*h_+rng.uniform(-.4,.5);xe=sg*(7.3+rng.uniform(-.35,.5));ye=rng.uniform(.3,4.6);pw=(1.25+.5*rng.rand(),-.4,2.)
        q=np.linspace(0,1,T);X=x0+(xe-x0)*np.minimum(1,pw[0]*q+pw[1]*q**pw[2]);Y=y0+(ye-y0)*(q-.10*np.sin(np.pi*q)*0)
        d,j=t.query(np.c_[X,Y],k=6);w=1/(d+.08);Z=(V[fr][j][...,2]*w).sum(1)/w.sum(1)
        m=.40+rng.uniform(.45,1.15)*np.sin(np.pi*np.clip(q*.72+.14,0,1))
        o=np.clip((np.abs(X)-4.2)/2.2,0,1)
        if i%5<=2 and .5<u<.85 and rng.rand()<.35:continue
        FR_.append(i%5>2);C.append(np.c_[X+sg*o*m*.9,Y,Z+m*(1-.35*o)])
    global FR;FR=np.array(FR_);C=np.array(C)
    for _ in range(10):C[:,1:-1]=.25*C[:,:-2]+.5*C[:,1:-1]+.25*C[:,2:]
    return C
