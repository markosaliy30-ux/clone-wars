"""Original marking set: torn flame shards. Everything is drawn from the blade() shape below."""
import numpy as np,cv2
def blade(p,th,L,w,curve=0.,barbs=3,seed=0,point=1,n=60):
    """tapering shard from p, heading th (deg), with torn hooks alternating down its sides; returns polygon, spine"""
    R=np.random.RandomState(seed);t=np.linspace(0,1,n);a=np.radians(th)+np.radians(curve)*(t-.15)+.10*np.sin(t*7+R.rand()*6)
    d=np.c_[np.cos(a),np.sin(a)];sp=np.asarray(p)+np.cumsum(d*L/n,0);nr=np.c_[-d[:,1],d[:,0]]
    base=w*(1-t)**.75*np.clip(.04+t*(7 if point else 40),0,1)**.8;l=base*(1+.0*t);r=base.copy()
    pl,pr=[],[]
    for side,o in((1,pl),(-1,pr)):
        ks=np.sort((np.arange(barbs)+R.uniform(.1,.9,barbs))/barbs*.62+.10);i=0;skip=0
        for k in range(n):
            # torn tongues: a broad root that sweeps forward to a long point, then a notch
            if i<len(ks) and t[k]>=ks[i]:
                h=w*R.uniform(1.3,2.5)*(1-t[k])**.8;g=h*R.uniform(1.6,3.0);b0=sp[k]+side*nr[k]*base[k];tip=b0+side*nr[k]*h+d[k]*g
                j=min(n-1,k+max(3,int(g/L*n*.30)));e=sp[j]+side*nr[j]*base[j]*.62
                for q in(.33,.66):o.append(b0*(1-q)+tip*q-side*nr[k]*h*.16*np.sin(q*np.pi))
                o.append(tip)
                for q in(.35,.7):o.append(tip*(1-q)+e*q-side*nr[k]*h*.14*np.sin(q*np.pi))
                o.append(e);i+=1;skip=j
            elif k>=(skip if i else 0):o.append(sp[k]+side*nr[k]*base[k])
    return np.vstack([pl,pr[::-1]]),sp
def draw(W,H,toPx,blades,wrap=0,ss=2,ember=1.):
    """returns mask, ember (0..1)"""
    m=np.zeros((H*ss,W*ss),'u1');em=np.zeros((H*ss,W*ss),'f4')
    for b in blades:
        k=dict(b);po,sp=blade(**k)
        for o in((0,) if not wrap else(-wrap,0,wrap)):
            q=toPx(po+[o,0]);s=toPx(sp+[o,0]);cv2.fillPoly(m,[(q*ss*16).round().astype(np.int32)],255,cv2.LINE_AA,4)
            # ember crack along the spine, strongest near the root
            R=np.random.RandomState(b.get('seed',0)+99);j=s+R.randn(*s.shape)*[1.2,1.2]*ss*.5
            for i in range(3,int(len(j)*.78)):
                cv2.line(em,tuple(map(int,j[i]*ss)),tuple(map(int,j[i+1]*ss)),float(1-(i/len(j))**1.5),max(1,int(ss*(4.2*(1-i/len(j))+1.2)*ember)),cv2.LINE_AA)
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255;em=cv2.resize(em,(W,H),interpolation=cv2.INTER_AREA)
    # glowing edge just inside the shape
    dt=cv2.distanceTransform((m>.5).astype('u1'),cv2.DIST_L2,5);R=np.random.RandomState(4)
    nz=cv2.GaussianBlur(R.randn(H,W).astype('f4'),(0,0),max(4,W/60));nz=np.clip(.5+nz/nz.std()*.5,0,1)
    rim=np.exp(-((dt-1.2)/1.1)**2)*(m>.3)*nz
    e=np.clip(em*(m>.5)+.65*rim,0,1);e=np.clip(e+.6*cv2.GaussianBlur(e,(0,0),3.5)*m,0,1)
    return m,e.astype('f4')
