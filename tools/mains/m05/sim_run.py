import sim
sim.BEND=.10
from sim import *
nh=[bi[b] for b in BN if b.startswith(('hand','thumb','index','middle','ring','pinky'))]
arm=WM[:,[bi[b] for b in BN if b.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]].sum(1);leg=WM[:,[bi[b] for b in BN if b.startswith(('thigh','calf','foot','ball'))]].sum(1)
which=sys.argv[1] if len(sys.argv)>1 else 'both'
BELT=1.045
if which in('both','t'):
    q=np.load('g_trousers.npz');v,f=q['v'],q['f'].tolist()
    E,L,k,nb=links(v,f,lambda m,d:1+np.where(m[:,1]<.9,.075*np.abs(d[:,1])**2+.0,0))
    w,A=weights(v,f,nb,lambda i:arm[i]<.3,25)
    # left and right legs must not share weight
    for s,o in(('l','r'),('r','l')):
        m=(v[:,0]>.015) if s=='l' else (v[:,0]<-.015)
        for b in('thigh_','calf_','foot_','ball_'):w[m,bi[b+o]]=0
    w/=w.sum(1,keepdims=True);top=np.where(v[:,1]>1.055)[0]
    fx=lambda t,Mt,x:(top,lbs(v[top],w[top],Mt),.6)
    x=run(v,f,w,E,L,k,nb,fx,130,45,log='trousers');np.savez('s_trousers.npz',v=unlbs(x,w,M),f=np.array(f),w=w,vi=x);T=dict(v=unlbs(x,w,M),w=w)
if which in('both','j'):
    Tq=np.load('s_trousers.npz');Tv,Tw,Tf=Tq['v'],Tq['w'],Tq['f'].tolist()
    q=np.load('g_jacket.npz');v,f=q['v'],q['f'].tolist()
    ar=np.abs(v[:,0])
    E,L,k,nb=links(v,f,lambda m,d:np.where(np.abs(m[:,0])>.24,1+.055*(np.abs(d[:,0])>.3),np.where((m[:,1]>1.05)&(m[:,1]<1.36),1+.05*d[:,1]**2,1)))
    w,A=weights(v,f,nb,lambda i:leg[i]<.75 or V[i,1]>.70,22)
    w[:,nh]=0;w/=w.sum(1,keepdims=True)
    # skirt: hangs from the pelvis with a share of each thigh
    dT,jT=cKDTree(np.load('g_trousers.npz')['v']).query(v,k=8);uT=1/(dT+.02);uT/=uT.sum(1,keepdims=True);tgt=(Tw[jT]*uT[...,None]).sum(1)
    pe=np.zeros(len(BN));pe[bi['pelvis']]=1;sh_=np.where(v[:,2]>.03,.94,.80)[:,None];tgt=tgt*sh_+pe*(1-sh_)
    for _ in range(26):tgt=.5*tgt+.5*tgt[A].mean(1)
    tgt/=tgt.sum(1,keepdims=True);m=(np.clip((1.06-v[:,1])/.03,0,1)*(ar<.3))[:,None];w=w*(1-m)+tgt*m
    band=np.where((np.abs(v[:,1]-BELT)<.026)&(ar<.3))[0];th=np.arctan2(v[band,0],v[band,2]-.02)
    # belt line: convex outline of the posed body + trousers + ease
    def fx(t,Mt,x):
        B=lbs(V,WM,Mt)[bodyv];tv=lbs(Tv,Tw,Mt);P0=np.vstack([B[arm[bodyv]<.3],tv]);k0=P0[np.abs(P0[:,1]-BELT)<.03]
        a=np.linspace(-np.pi,np.pi,73);dr=np.c_[np.sin(a),np.cos(a)];c=np.array([0,.02]);sup=((k0[:,[0,2]]-c)@dr.T).max(0)+.009
        # radial distance of the hull from its support function
        A_=np.linspace(-np.pi,np.pi,361);D=np.c_[np.sin(A_),np.cos(A_)];R=(sup[None]/np.maximum(D@dr.T,1e-3)).min(1)
        r=np.interp(th,A_,R);tg=np.c_[c[0]+np.sin(th)*r,v[band,1],c[1]+np.cos(th)*r];np.save('beltR.npy',np.c_[A_,R]);a_=.02+.5*t;s_=np.clip((v[:,1]-1.44)/.07,0,1)*(ar<.17)*.5;ii=np.where(s_>.02)[0]
        return np.r_[band,ii],np.vstack([tg,lbs(v[ii],w[ii],Mt)]),np.r_[np.full(len(band),a_),s_[ii]]
    Bn_=lambda x:nm(x,Tf)
    ce=lambda t,Mt:(lambda tv:(tv,Bn_(tv)))(lbs(Tv,Tw,Mt))
    x=run(v,f,w,E,L,k,nb,fx,150,50,colextra=ce,margin=.009,log='jacket');np.savez('s_jacket.npz',v=unlbs(x,w,M),f=np.array(f),w=w,vi=x)
from quick import shade;import cv2
B=lbs(V,WM,M);ms=[]
for n in('jacket','trousers'):
    q=np.load(f's_{n}.npz');ms.append((q['vi'],q['f']))
ms.append((B,bfc));cv2.imwrite('q.png',np.hstack([shade(ms,y,1100) for y in(0,35,90,180)]))
