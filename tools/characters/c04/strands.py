# strands draped over head and clothes (head-space cm); used for braids and for hair cards
OF0=np.array(off);inv=lambda p:(p-OF0)/s
CL0=2.2 if C4 else .5
def simulate(N,seed):
    R=np.random.RandomState(seed)
    clv=inv(TV);cln=tn
    CV=np.vstack([Vs[:11248],clv]);CN=np.vstack([hN,cln]);isc=np.r_[np.zeros(11248,bool),np.ones(len(clv),bool)]
    ok=~((np.arange(len(CV))<11248)&(CV[:,1]<-15));CV,CN,isc=CV[ok],CN[ok],isc[ok];kt=cKDTree(CV)
    # evenly spread roots
    A=np.linalg.norm(np.cross(Vs[tr[:,1]]-Vs[tr[:,0]],Vs[tr[:,2]]-Vs[tr[:,0]]),axis=1)*(h[tr].mean(1)>.6)
    M=N*14;pk=R.choice(len(tr),M,p=A/A.sum());b=R.dirichlet([1,1,1],M);cand=(Vs[tr[pk]]*b[...,None]).sum(1);cand=cand[(np.abs(cand[:,0])>.35)|(cand[:,2]<1.)]
    # denser around the part and hairline
    sel=[R.randint(len(cand))];d=np.full(len(cand),1e9);wt=1+.9*np.exp(-(np.abs(cand[:,0])/1.6)**2)*(cand[:,2]>-7)+.5*(cand[:,2]>4)+(.8*((cand[:,1]<3)&(cand[:,2]<0)) if C4 else 0)
    for _ in range(N-1):
        d=np.minimum(d,np.linalg.norm(cand-cand[sel[-1]],axis=1)*wt);sel.append(int(np.argmax(d)))
    r0=cand[sel];sx=np.sign(r0[:,0]);K=34 if C4 else 30;seg=1.32
    pz=np.clip(r0[:,2],-3,9);rad=np.c_[r0[:,0],np.zeros(N),r0[:,2]-pz];rad/=np.linalg.norm(rad,axis=1,keepdims=True)+1e-9
    tp=ss(2,12,r0[:,1]);offL=(.35+R.uniform(.55,1.)*tp*4.0) if C4 else (.42+R.uniform(.3,1.)*tp*.9)
    front=(r0[:,2]>(-1.5 if C4 else 2.5))
    P=np.zeros((N,K,3));P[:,0]=r0;dr=rad.copy()
    fy=[-30,-8.5,-6.5,-3,0,3.5,6,7.6,9.2,10.4,12];fw=([6.2,6.2,6.5,6.9,7.0,6.75,6.1,5.3,4.1,1.0,.0] if C4 else [5.7,5.7,6.0,6.6,7.1,7.05,6.5,5.9,4.6,1.2,.0])
    def fix(p,off,fr):
        p=p.copy()
        for _ in range(3):
            d_,i_=kt.query(p,k=5);w_=1/(d_+.05);w_/=w_.sum(1,keepdims=True);q=(CV[i_]*w_[...,None]).sum(1);n=(CN[i_]*w_[...,None]).sum(1);off=np.where(isc[i_[:,0]],np.maximum(off,.75 if C4 else 1.15),off);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            sd=((p-q)*n).sum(1);pen=np.where(d_[:,0]<6,np.maximum(off-sd,0),0);cl=ss(CL0,CL0+3,p[:,1])*(~isc[i_[:,0]]);pen=np.where(sd>off,-(sd-off)*cl,pen);p+=n*pen[:,None]
            w0=np.interp(p[:,1],fy,fw);m=(p[:,2]>(1.2 if C4 else -.2))&(np.abs(p[:,0])<w0)&(p[:,1]>-24)
            p[m,0]=(sx*w0)[m] if len(p)==N else p[m,0]
        return p,n,sd,isc[i_[:,0]]
    n=rad;R0x=np.random.RandomState(8).rand(N);RM=np.random.RandomState(9);MID=(RM.rand(N)<(.52 if C4 else .45))&(np.abs(r0[:,0])>2.5);ZM=RM.uniform(-7.5,4.5,N);FZ=np.where(R0x<.4,3.5+R0x*8,7.+R0x*2);XF0=9.2 if C4 else 9.4;XS=2.6 if C4 else 4.6
    for k in range(1,K):
        p=P[:,k-1];off=np.minimum(.18+k*.34,offL)
        y=p[:,1]
        if C4:
            a=rad*1.0*ss(4.5,10.5,y)[:,None]+np.array([0,-.35,0])-np.array([0,1.6,0])*(1-ss(4,10,y))[:,None];a[:,2]-=.35*ss(3,9,y)*(r0[:,2]>4)
        else:
            back=ss(-3.,2.5,y);a=rad*1.1*ss(1,9,y)[:,None]+np.array([0,-.75,0])-np.array([0,.35,0])*(1-back)[:,None];a[:,2]-=np.where(front,1.35*back*ss(-1.5,1.,p[:,2]),0)
        low=y<-10
        fr=front if C4 else FRN[:N]&(np.abs(r0[:,0])>1.)&(r0[:,2]>-5)
        a[:,2]+=np.where(low,np.where(fr,.55,-.55),0)
        a[:,0]-=np.where((y<3)&(np.abs(p[:,0])>np.where(fr|MID,12.,9.6 if C4 else 8.6)),sx*.45,0);a[:,2]+=np.where((y<4)&(p[:,2]<-9.5),.4,0)
        # carry the front locks over the collarbones and the rest down the back, never onto the shoulder shelf
        g_=1-ss(-7.,3.,y);zt=np.where(fr,FZ,-10.);zt=np.where(MID&(y>-11.5),ZM,zt);a[:,2]+=g_*np.clip((zt-p[:,2])*.35,-1.3,1.3)
        xo=np.where(fr|MID,XF0+(R0x-.5)*XS,8.+(R0x-.5)*2.);a[:,0]+=g_*np.clip((sx*np.minimum(np.abs(p[:,0]),xo)-p[:,0])*.35,-.8,.8)
        a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-6
        touch=(sd<off+.12)[:,None] if k>1 else np.ones((N,1),bool)
        a=np.where(touch,a-n*np.minimum((a*n).sum(1),0)[:,None],a)
        dr=dr*.3+a*.7;dr/=np.linalg.norm(dr,axis=1,keepdims=True)
        q,n,sd,_=fix(p+dr*seg,off,fr);dv=q-p;l=np.linalg.norm(dv,axis=1,keepdims=True);P[:,k]=p+dv/np.maximum(l,1e-6)*np.minimum(l,seg*1.25)
    # spread apart, keep length, stay outside
    mind=.62 if C4 else .25
    for it in range(40 if C4 else 12):
        Q=P.reshape(-1,3);kt2=cKDTree(Q);pr=kt2.query_pairs(mind,output_type='ndarray')
        pr=pr[(pr[:,0]//K)!=(pr[:,1]//K)]
        if len(pr):
            dv=Q[pr[:,0]]-Q[pr[:,1]];l=np.linalg.norm(dv,axis=1,keepdims=True)+1e-6;c=dv/l*(mind-l)*.35;mv=np.zeros_like(Q);np.add.at(mv,pr[:,0],c);np.add.at(mv,pr[:,1],-c);mv=mv.reshape(P.shape);mv[:,0]=0;P=P+np.clip(mv,-.3,.3)
        P[:,1:-1]=.7*P[:,1:-1]+.15*(P[:,:-2]+P[:,2:])
        for k in range(1,K):
            dv=P[:,k]-P[:,k-1];l=np.linalg.norm(dv,axis=1,keepdims=True);P[:,k]=P[:,k-1]+dv/np.maximum(l,1e-6)*np.clip(l,seg*.7,seg*1.1)
            if it%4==3 or it>30:P[:,k]=fix(P[:,k],np.minimum(.18+k*.34,offL),None)[0]
    NN=np.zeros_like(P)
    for k in range(K):NN[:,k]=fix(P[:,k],np.zeros(N),None)[1]
    Lc=np.array([K if C4 else K-R.randint(0,4) for _ in range(N)])
    yend=(-23+R.randn(N)*.9) if C4 else (-21+R.randn(N)*2.0)
    dq=np.diff(P,axis=1);dq/=np.linalg.norm(dq,axis=2,keepdims=True)+1e-9;st_=(dq[...,1]>.12)&(P[:,1:,1]<1.)
    for i in range(N):
        s_=np.where(st_[i])[0]
        if len(s_):Lc[i]=min(Lc[i],s_[0]+1)
        b_=np.where(P[i,:,1]<yend[i])[0]
        if len(b_):Lc[i]=min(Lc[i],max(b_[0]+1,6))
    print('stalled',int((st_.any(1)).sum()));bd_=(dq[:,:-2]*dq[:,2:]).sum(2)<.3;bd_&=(P[:,1:-2,1]<-2)&(np.arange(1,K-2)[None]<Lc[:,None]-1);print('kinked',int(bd_.any(1).sum()));gd=(Lc>=12)&~st_.any(1)&~bd_.any(1);return P[gd],NN[gd],Lc[gd]
FRN=np.random.RandomState(3).rand(5000)<.62
import hashlib
ck=f'sim_{NS}.npz'
if os.path.exists(ck) and not os.environ.get('RESIM'):
    z=np.load(ck);SP,SN,SL=z['P'],z['N'],z['L']
else:
    SP,SN,SL=simulate(NS,11);np.savez(ck,P=SP,N=SN,L=SL)
print('strands',len(SP),'len',SL.mean(),'ymin',SP[...,1].min())
def resample(P,N,L,m):
    P=P[:L];N=N[:L];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,l[-1],m);f_=lambda a:np.c_[tuple(np.interp(t,l,a[:,i]) for i in range(3))]
    return f_(P),f_(N),t
def wts(y):
    t=ss(-12,-5.5,y);u=ss(-17,-12.5,y);w=np.zeros((len(y),len(BN)));w[:,bi['head']]=t;w[:,bi['neck_01']]=(1-t)*u;w[:,bi['spine_03']]=(1-t)*(1-u);return w
# dark inner layer behind the ears and round the nape, so gaps between strands show hair and not neck
na,ny_=dict(ultra=(28,10),high=(22,8),medium=(16,6),low=(12,5))[LOD];hs_=Vs[:11248];an_=np.linspace(-np.pi*.54,np.pi*.54,na);yy_=np.linspace(2.,-12.5,ny_);G_=np.zeros((na,ny_,3))
for j,y_ in enumerate(yy_):
    zc=np.interp(y_,[-12.5,-5,2],[-3.5,-3.,-2.]);k_=np.abs(hs_[:,1]-y_)<1.1;q_=hs_[k_]-[0,0,zc];th_=np.arctan2(q_[:,0],-q_[:,2]);r_=np.hypot(q_[:,0],q_[:,2])
    R_=[]
    for a_ in an_:
        s_=np.abs(th_-a_)<.22;R_.append(np.percentile(r_[s_],90) if s_.any() else np.nan)
    R_=np.array(R_);R_=np.interp(an_,an_[~np.isnan(R_)],R_[~np.isnan(R_)]);R_=np.minimum(R_,8.0)+np.interp(y_,[-12.5,-4,2],[.7,.55,.12]);R_=np.convolve(np.pad(R_,1,mode='edge'),[.25,.5,.25],'valid')
    G_[:,j]=np.c_[np.sin(an_)*R_,np.full(na,y_),zc-np.cos(an_)*R_]
gv=G_.reshape(-1,3);gf=[[i*ny_+j,(i+1)*ny_+j,(i+1)*ny_+j+1,i*ny_+j+1] for i in range(na-1) for j in range(ny_-1)]
q=gf[len(gf)//2];nn_=np.cross(gv[q[1]]-gv[q[0]],gv[q[2]]-gv[q[0]]);mid_=gv[q[0]]*[1,0,1]-[0,0,-3.]
if nn_@mid_<0:gf=[x[::-1] for x in gf]
add('cap',H(gv),gf,[np.array([[gv[a][0]*.05+.5,gv[a][1]*.05+.5] for a in x]) for x in gf],wts(gv[:,1]),'cap',nodec=1)
vv=[];ff=[];uvs=[];cn=[]
if C4:
    m,sd_,rad_=dict(ultra=(21,5,.37),high=(13,5,.44),medium=(11,3,.54),low=(8,3,.74))[LOD]
    for i in range(len(SP)):
        p,n,t=resample(SP[i],SN[i],SL[i],m);tg=np.gradient(p,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
        e2=np.cross(tg,n);e2/=np.linalg.norm(e2,axis=1,keepdims=True)+1e-9;e1=np.cross(e2,tg);rr=rad_*rng.uniform(.9,1.1)*np.r_[.75,np.ones(m-2),.45];b0=len(vv)
        for k in range(m):
            for j in range(sd_):
                a=2*np.pi*(j+.25)/sd_;o=e1[k]*np.cos(a)*.82+e2[k]*np.sin(a);vv.append(p[k]+o*rr[k]);cn.append(o)
        ph=rng.rand();rep=.42/(rad_*2.2)
        for k in range(m-1):
            for j in range(sd_):
                j2=(j+1)%sd_;ff.append([b0+k*sd_+j,b0+k*sd_+j2,b0+(k+1)*sd_+j2,b0+(k+1)*sd_+j])
                u0,u1=(j)/sd_,(j+1)/sd_;v0_,v1_=-t[k]*rep+ph,-t[k+1]*rep+ph;uvs.append(np.array([[u0,v0_],[u1,v0_],[u1,v1_],[u0,v1_]]))
        ff.append([b0+(m-1)*sd_+j for j in range(sd_)][::-1]);uvs.append(np.zeros((sd_,2)))
    a=np.array(vv);q=ff[0]
    if np.cross(a[q[1]]-a[q[0]],a[q[2]]-a[q[0]])@cn[q[0]]<0: ff=[x[::-1] for x in ff];uvs=[x[::-1] for x in uvs]
    add('braids',H(a),ff,uvs,wts(a[:,1]),'braid',nodec=1)
else:
    m,wid=dict(ultra=(16,2.1),high=(12,2.5),medium=(9,3.0),low=(7,3.9))[LOD]
    for i in range(len(SP)):
        p,n,t=resample(SP[i],SN[i],SL[i],m);tg=np.gradient(p,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
        e2=np.cross(tg,n);e2/=np.linalg.norm(e2,axis=1,keepdims=True)+1e-9;tw=rng.uniform(-.35,.35);e2=e2*np.cos(tw)+n*np.sin(tw);W_=wid*rng.uniform(.75,1.2)*np.interp(np.linspace(0,1,m),[0,.12,.7,1],[.4,1,1,.8]);c_=rng.choice(4,p=[.4,.35,.2,.05]);b0=len(vv)
        for k in range(m):
            for sg in(-1,1):
                # hug the round surface at the edges
                vv.append(p[k]+e2[k]*sg*W_[k]*.5-n[k]*W_[k]**2*.035);cn.append(n[k]*.9+e2[k]*sg*.35)
        for k in range(m-1):
            ff.append([b0+2*k,b0+2*k+1,b0+2*k+3,b0+2*k+2]);v_=lambda z:.995-z/(m-1)*.99;uvs.append(np.array([[c_/4+.01,v_(k)],[c_/4+.24,v_(k)],[c_/4+.24,v_(k+1)],[c_/4+.01,v_(k+1)]]))
    a=np.array(vv);cn=np.array(cn);cn/=np.linalg.norm(cn,axis=1,keepdims=True)
    # loose wisps at the temples, hanging just clear of the cheek
    RW=np.random.RandomState(21);nw=dict(ultra=9,high=7,medium=5,low=3)[LOD];mw=dict(ultra=16,high=12,medium=9,low=7)[LOD];hv_=Vs[:9409]
    vv=[list(q) for q in vv];cn=[list(q) for q in cn]
    for sx_ in(-1,1):
        for i in range(nw):
            y0=RW.uniform(7.2,9.0);y1=RW.uniform(-13,-6.5);t=np.linspace(0,1,mw);ys_=y0+(y1-y0)*t;z0=RW.uniform(2.6,3.8);zs_=z0+(RW.uniform(3.2,5.6)-z0)*np.minimum(t*1.6,1)+RW.uniform(.2,.6)*np.sin(t*np.pi*RW.uniform(1,2))
            xs_=[]
            for y_,z_ in zip(ys_,zs_):
                k_=(np.abs(hv_[:,1]-max(y_,-4.5))<.7)&(np.abs(hv_[:,2]-z_)<1.1);xs_.append(np.abs(hv_[k_,0]).max() if k_.any() else 6.)
            xs_=np.maximum.accumulate(np.array(xs_)*.5+np.array(xs_)*.5);xs_=np.convolve(np.pad(xs_,2,mode='edge'),np.ones(5)/5,'valid');xs_=xs_+.12+RW.uniform(.25,1.1)*np.sin(t*np.pi*.8)+.35*np.sin(t*6+RW.rand()*6)*t
            wd=RW.uniform(.35,.8)*np.interp(t,[0,.2,1],[.7,1,.6]);b0=len(vv);c_=RW.choice([2,3])
            for k in range(mw):
                for sg in(-1,1):vv.append([sx_*xs_[k],ys_[k]+0.,zs_[k]+sg*wd[k]*.5]);vv[-1][0]+=sx_*sg*-.12;cn.append([sx_*.8,.1,.6])
            for k in range(mw-1):
                ff.append([b0+2*k,b0+2*k+1,b0+2*k+3,b0+2*k+2]);v_=lambda z:.995-z/(mw-1)*.99;uvs.append(np.array([[c_/4+.05,v_(k)],[c_/4+.2,v_(k)],[c_/4+.2,v_(k+1)],[c_/4+.05,v_(k+1)]]))
    a=np.array(vv);cn=np.array(cn);cn/=np.linalg.norm(cn,axis=1,keepdims=True)
    add('hair',H(a),ff,uvs,wts(a[:,1]),'hair',cn=cn,nodec=1)
