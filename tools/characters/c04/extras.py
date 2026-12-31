LASHL=1.12
# eyelashes from the face kit strips, necklace
lf=np.where(mat==11)[0]
for e_,(sel,ec_) in enumerate(((lf[:540],Vs[21451:22221].mean(0)),(lf[540:],Vs[23021:23791].mean(0)))):
    T_=D['vt'][Tq[sel]]-[6,0];fc=T_.mean(1)[:,1];lab=np.searchsorted(np.array([.18,.34,.50,.66,.83]),fc);st_=[]
    for g_ in range(6):
        k_=sel[lab==g_];
        if len(k_)<50:continue
        vi=Fq[k_].ravel();ti=Tq[k_].ravel();uu,ix=np.unique(vi,return_index=True);uv_=D['vt'][ti[ix]]-[6,0];ur=uv_[:,0];vr=uv_[:,1]
        cu=np.round((ur-ur.min())/(ur.max()-ur.min())*18).astype(int);cw=np.round((vr-vr.min())/(vr.max()-vr.min())*5).astype(int);G_=-np.ones((19,6),int);G_[cu,cw]=uu
        if (G_<0).any():print('lash grid gap',g_);continue
        q=Vs[G_]
        if np.linalg.norm(q[:,0]-ec_,axis=1).mean()>np.linalg.norm(q[:,5]-ec_,axis=1).mean():q=q[:,::-1]
        st_.append((q.mean((0,1))[1],q))
    st_.sort(key=lambda x:-x[0]);upp=[x[1] for x in st_ if x[0]>ec_[1]-.1];low_=[x[1] for x in st_ if x[0]<=ec_[1]-.1]
    use=dict(ultra=upp[:2],high=upp[:2],medium=upp[:1],low=upp[:1])[LOD];cs,rs=dict(ultra=(1,1),high=(2,1),medium=(2,5),low=(3,5))[LOD]
    if e_==0:print('lash strips',len(upp),len(low_))
    for qi,q in enumerate(use):
        q=q if abs(q[0,0,0])<abs(q[-1,0,0]) else q[::-1];q=q[:-2];q=q[::cs,::rs] if (len(q)-1)%cs==0 else np.concatenate([q[::cs],q[-1:]])[:,::rs];a_,b_=q.shape[:2];root=q[:,:1];q=root+(q-root)*(LASHL if q[...,1].mean()>ec_[1]-.1 else .7)
        fs=[[i*b_+j,(i+1)*b_+j,(i+1)*b_+j+1,i*b_+j+1] for i in range(a_-1) for j in range(b_-1)];uvg=np.array([[i/(a_-1),.01+j/(b_-1)*.98] for i in range(a_) for j in range(b_)])
        add('lash',H(q.reshape(-1,3)),fs,[uvg[x] for x in fs],np.tile(hd,(a_*b_,1)),'lash',nodec=1)
# fine necklace lying on the neck skin
if 1:
    ns_=dict(ultra=44,high=36,medium=34,low=26)[LOD];th=np.linspace(0,2*np.pi,ns_,endpoint=False);pt=[]
    sk=Hh[:11248];skn=hN;ax=np.array([0,0,nj[2]+.0]);sk_=cKDTree(sk)
    for t in th:
        fr_=(1+np.cos(t))/2;y=nj[1]-.008-.030*fr_**1.6+.03*(1-fr_);d_=np.array([np.sin(t),0,np.cos(t)])
        # cast outward from the neck axis
        rel=sk-np.array([0,y,ax[2]]);al_=rel@d_;pe=np.linalg.norm(rel-al_[:,None]*d_,axis=1);k_=(pe<.012)&(al_>0);pt.append(np.array([0,y,ax[2]])+d_*((np.average(al_[k_],weights=1/(pe[k_]+.002)) if k_.any() else .055)+.002))
    pt=np.array(pt);
    for _ in range(2):pt=.5*pt+.25*(np.roll(pt,1,0)+np.roll(pt,-1,0))
    vv_=[];ff_=[];rr=.0009 if LOD in('ultra','high') else .0012
    tg=np.roll(pt,-1,0)-np.roll(pt,1,0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    for i in range(ns_):
        o=pt[i]-[0,pt[i][1],ax[2]];o/=np.linalg.norm(o);b_=np.cross(tg[i],o)
        for j in range(3):a=2*np.pi*j/3;vv_.append(pt[i]+rr*(o*np.cos(a)+b_*np.sin(a))+o*dict(ultra=.0008,high=.0012,medium=.0022,low=.0042)[LOD])
    for i in range(ns_):
        for j in range(3):i2=(i+1)%ns_;ff_.append([i*3+j,i2*3+j,i2*3+(j+1)%3,i*3+(j+1)%3])
    base=pt[0]
    for dx,dy,sz in((0,-.004,.0028),(-.0045,-.0105,.0018),(.002,-.0125,.0018)):
        c_=base+[dx,dy,dict(ultra=.0022,high=.0026,medium=.0036,low=.0056)[LOD]];b0=len(vv_)
        for d_ in([1,0,0],[0,0,1],[-1,0,0],[0,0,-1],[0,1.5,0],[0,-1.5,0]):vv_.append(c_+np.array(d_)*sz)
        for i in range(4):ff_+= [[b0+i,b0+4,b0+(i+1)%4],[b0+i,b0+(i+1)%4,b0+5]]
    vv_=np.array(vv_);add('gold',vv_,ff_,[np.zeros((len(q),2)) for q in ff_],wts(inv(vv_)[:,1]),'gold',nodec=1)
