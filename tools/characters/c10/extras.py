LASHL=.8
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

# button placket: a raised strip down the front with evenly spaced buttons
tn_=nm(TV,TF);fr=(TV[:,2]>.02)&(tn_[:,2]>.2)&(np.abs(TV[:,0])<.07);fk=cKDTree(TV[fr][:,:2]);fv=TV[fr]
def zf(x,y):
    d_,i_=fk.query([x,y],k=6);w_=1/(d_+.003);return (fv[i_,2]*w_).sum()/w_.sum()
y1=nj[1]-.052;y0=TV[np.abs(TV[:,0])<.03][:,1];y0=y0[y0<nj[1]-.3].min()+.012;ny=dict(ultra=30,high=20,medium=14,low=12)[LOD];lf_=dict(ultra=.002,high=.002,medium=.0035,low=.005)[LOD];ys=np.linspace(y1,y0,ny);vv_=[];ff_=[]
zz=np.array([zf(0,y) for y in ys]);zz=np.convolve(np.pad(zz,1,mode='edge'),[.25,.5,.25],'valid')
for y,z in zip(ys,zz):
    for x_,d_ in((-.0165,.0005),(-.0155,.0055),(.0155,.0055),(.0165,.0005)):vv_.append([x_,y,z+d_+(lf_ if d_>.001 else -.004)])
for k in range(ny-1):
    for j in range(3):ff_.append([k*4+j,(k+1)*4+j,(k+1)*4+j+1,k*4+j+1])
vv_=np.array(vv_);nw=cKDTree(TV).query(vv_)[1];wp=WTOP[cKDTree(TV).query(np.repeat(np.c_[np.zeros(ny),ys,zz],4,0))[1]]
add('placket',vv_,ff_,[np.full((4,2),.5) for _ in ff_],wp,'placket',nodec=1)
if LOD!='low':
    bv=[];bf=[];bw=[];ns_=8 if LOD in('ultra','high') else 5
    for y in np.arange(y1-.02,y0+.02,-.082):
        c_=np.array([0,y,np.interp(-y,-ys,zz)+.0052+lf_]);b0=len(bv);ww=WTOP[cKDTree(TV).query(c_)[1]]
        for r_,z_ in((.0056,.0),(.0050,.0026)):
            for j in range(ns_):t=2*np.pi*j/ns_;bv.append(c_+[r_*np.cos(t),r_*np.sin(t),z_]);bw.append(ww)
        bf+=[[b0+j,b0+(j+1)%ns_,b0+ns_+(j+1)%ns_,b0+ns_+j] for j in range(ns_)]+[[b0+ns_+j for j in range(ns_)]]
    add('button',np.array(bv),bf,[np.zeros((len(q),2)) for q in bf],np.array(bw),'button',nodec=1)

# back yoke seam and centre pleat
bk=(TV[:,2]<nj[2])&(tn_[:,2]<-.15);bt=cKDTree(TV[bk][:,:2]);bvv=TV[bk]
def zb(x,y):
    d_,i_=bt.query([x,y],k=8);w_=1/(d_+.004);return (bvv[i_,2]*w_).sum()/w_.sum()
def strip(cs,wd,lift):
    cs=np.array(cs);V_=[];F_=[]
    z_=np.array([zb(*c) for c in cs]);z_=np.convolve(np.pad(z_,1,mode='edge'),[.25,.5,.25],'valid')
    t_=np.gradient(cs,axis=0);t_/=np.linalg.norm(t_,axis=1,keepdims=True);n2=np.c_[-t_[:,1],t_[:,0]]
    for c,z,n_ in zip(cs,z_,n2):
        for o,l in((-1.08,-.004),(-1,lift),(1,lift),(1.08,-.004)):q=c+n_*wd*o;V_.append([q[0],q[1],z-l])
    for k in range(len(cs)-1):
        for j in range(3):F_.append([k*4+j,(k+1)*4+j,(k+1)*4+j+1,k*4+j+1])
    V_=np.array(V_);a_=F_[1];nn=np.cross(V_[a_[1]]-V_[a_[0]],V_[a_[2]]-V_[a_[0]])
    if nn[2]>0:F_=[q[::-1] for q in F_]
    ww=WTOP[cKDTree(TV).query(np.repeat(np.c_[cs,z_],4,0))[1]]
    add('placket',V_,F_,[np.full((4,2),.5) for _ in F_],ww,'placket',nodec=1)
nb=dict(ultra=26,high=20,medium=14,low=10)[LOD];lb=dict(ultra=.0065,high=.0065,medium=.007,low=.007)[LOD]
yk=nj[1]-.115;xs_=np.linspace(-.145,.145,nb);strip([(x_,yk+.10*x_*x_/.145) for x_ in xs_],.0055,lb)
yb=TV[bk][:,1];yb=yb[np.abs(TV[bk][:,0])<.03].min()+.012;strip([(0,y_) for y_ in np.linspace(yk,yb,nb)],.013,lb)
