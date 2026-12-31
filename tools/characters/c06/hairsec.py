import glasses as GL
p_=np.load('p.npy');Sr=Q['Sr'];vz=Q['vis']
def pick(hx,hy_,zmin=.3,n=11248):
    k=np.where(vz[:n]>zmin)[0];return k[np.argmin(np.hypot(Sr[k,0]-hx*.75,Sr[k,1]-hy_*.75))]
px=[Vs[pick(*q)][[0,2]] for q in PART];print('parting x,z',px)
def partx(z):
    (x0,z0),(x1,z1)=px;t=np.clip((z-z0)/(z1-z0+1e-6),0,1.3);return x0*(1-t)+x1*t if abs(z1-z0)>.5 else x0
tr=[]
for q in hF:
    if max(q)<11248 and np.mean(h[q])>.42:
        for a in range(1,len(q)-1):tr.append([q[0],q[a],q[a+1]])
tr=np.array(tr)
# cap: shaped, combed from the parting
TH=.64;pxv=partx(Vs[:11248,2]);dp=np.abs(Vs[:11248,0]-pxv);lift=dict(ultra=.015,high=.06,medium=.08,low=.09)[LOD]+.12*ss(.66,.86,h)+.38*ss(.0,1.6,dp)*ss(.62,1,h)
capv=list(Vs[:11248]+hN*lift[:,None]);capd=list(dp);cpb=list(Vs[:11248]);ek={};cf=[]
def cross(i,j):
    k=(min(i,j),max(i,j))
    if k not in ek:
        t=(TH-h[i])/(h[j]-h[i]+1e-12);ek[k]=len(capv);capv.append(capv[i]*(1-t)+capv[j]*t);capd.append(dp[i]*(1-t)+dp[j]*t);cpb.append(cpb[i]*(1-t)+cpb[j]*t)
    return ek[k]
for q in hF:
    if max(q)>=11248 or max(h[q])<=TH:continue
    o=[]
    for a in range(len(q)):
        i,j=q[a-1],q[a]
        if (h[i]>TH)!=(h[j]>TH):o.append(cross(i,j))
        if h[j]>TH:o.append(j)
    if len(o)>2:cf.append(o)
capv=np.array(capv);capd=np.array(capd);cpb=np.array(cpb);ids=np.unique(np.concatenate(cf));re=-np.ones(len(capv),int);re[ids]=np.arange(len(ids))
def suv(q):
    a=np.arctan2(cpb[q,2]+1,np.maximum(cpb[q,1]-2,-6)+7)+.075*np.minimum(capd[q],9);return np.c_[a*2.2,np.clip(capd[q]/13,0,.99)]
add('cap',H(capv[ids]),[list(re[q]) for q in cf],[suv(q) for q in cf],np.tile(hd,(len(ids),1)),'cap')
# collision surface in head units
SWc=(SWV-off)/s
VC=Vs[:11248].copy();ei=[i for i in range(6706,7441) if nb[i]]          # ears replaced by a smooth patch so hair does not bump over them
el_=[list(nb[i]) for i in ei]
for _ in range(300):VC[ei]=np.array([VC[a].sum(0)/len(a) for a in el_])
cN=hN.copy();a_=VC[ei]*[1,.12,.35]-[0,0,-.3];cN[ei]=a_/np.linalg.norm(a_,axis=1,keepdims=True);VC[ei]+=cN[ei]*.3
hv_ok=Vs[:11248,1]>-13;CP=np.vstack([VC[hv_ok],SWc]);CN=np.vstack([cN[hv_ok],SWN]);isH=np.r_[np.ones(hv_ok.sum(),bool),np.zeros(len(SWc),bool)]
ct_=cKDTree(CP)
# head outline without ears: radius by height and angle, used to stop hair bulging
from scipy.ndimage import map_coordinates,gaussian_filter
io_=np.array([i for i in range(11248) if not 6706<=i<=7440]);qo=Vs[io_];RG=np.zeros((31,48))
for a_i in range(31):
    k=np.abs(qo[:,1]-(a_i*.5-3))<.7;an=np.arctan2(qo[k][:,0],qo[k][:,2]+1);r0=np.hypot(qo[k][:,0],qo[k][:,2]+1)
    for b_i in range(48):
        dn=np.abs((an-(b_i/48*2*np.pi-np.pi)+np.pi)%(2*np.pi)-np.pi);g=dn<.14;RG[a_i,b_i]=r0[g].max() if g.any() else (r0[np.argmin(dn)] if len(r0) else 0)
RG=gaussian_filter(RG,(1.2,1.),mode=('nearest','wrap'))
def tuck(E,ex):
    a=np.arctan2(E[:,0],E[:,2]+1);r=np.hypot(E[:,0],E[:,2]+1);R0=map_coordinates(RG,[np.clip((E[:,1]+3)/.5,0,30),(a+np.pi)/(2*np.pi)*48],order=1,mode='grid-wrap')
    al=R0+ex+1.0*np.clip(1.5-E[:,1],0,99);k=(E[:,1]>-7)&(E[:,1]<9)&(r>al);f=np.where(k,(al+.12*(r-al))/np.maximum(r,1e-6),1);E=E.copy();E[:,0]*=f;E[:,2]=(E[:,2]+1)*f-1;return E
def sdf(P):
    d,i=ct_.query(P,k=6,workers=1);w=1/(d+.05)**2;w/=w.sum(1,keepdims=True)
    n=(CN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    e=(((P[:,None]-CP[i])*CN[i]).sum(2)*w).sum(1);return e,n,d[:,0]
def push(P,off_):
    for _ in range(2):
        e,n,d=sdf(P);k=(e<off_)&(d<7);P=P+np.where(k[:,None],n*np.clip(off_-e,0,4)[:,None],0)
    return P
WS=np.abs(Vs[:6706][np.abs(Vs[:6706,1]-2)<.6][:,0]).max()/7.05
def grow(n0,layer0,wd,tiles,seg,r,edge=False):
    n=int(n0*1.5);layer=np.resize(layer0,n)
    A=np.linalg.norm(np.cross(Vs[tr[:,1]]-Vs[tr[:,0]],Vs[tr[:,2]]-Vs[tr[:,0]]),axis=1)
    c=Vs[tr].mean(1);A=A*np.where(c[:,1]>4,1.35,.55)*(.4+h[tr].mean(1))*np.where((h[tr].mean(1)<.8)&(c[:,2]>1),3.2,1)
    if edge:hm_=h[tr].mean(1);A=np.linalg.norm(np.cross(Vs[tr[:,1]]-Vs[tr[:,0]],Vs[tr[:,2]]-Vs[tr[:,0]]),axis=1)*((hm_>.50)&(hm_<.74)&(c[:,2]>1.5)&(c[:,1]>2.5))
    # stratified pick so coverage stays even
    cu=np.cumsum(A)/A.sum();pk=np.searchsorted(cu,(np.arange(n)+r.rand(n))/n).clip(0,len(tr)-1)
    b=r.dirichlet([1,1,1],n);p=(Vs[tr[pk]]*b[...,None]).sum(1);N=(hN[tr[pk]]*b[...,None]).sum(1);N/=np.linalg.norm(N,axis=1,keepdims=True)
    # a share of roots sits right along the parting
    m=0 if edge else n//4;zz=r.uniform(min(px[0][1],8.5)-13,px[0][1]-.2,m);tp=np.where((np.abs(Vs[:11248,0]-pxv)<.8)&(h>.42)&(Vs[:11248,1]>5))[0]
    j=tp[np.argmin(np.abs(Vs[tp,2][None]-zz[:,None])+r.rand(m,len(tp))*.5,axis=1)];p[:m]=Vs[j];N[:m]=hN[j]
    x0=partx(p[:,2]);sg=np.where(p[:,0]-x0>=0,1.,-1.);sg[:m]=np.where(r.rand(m)<.5,1,-1);p[:m,0]=x0[:m]+sg[:m]*(PARTW+r.rand(m)*.45)
    root=p.copy();front=(root[:,2]>.8+r.randn(n)*1.4)
    tgx=sg*np.where(front,r.uniform(6.8,11.2,n),r.uniform(-2.5,10.5,n));L=HLEN*r.uniform(.86,1.0,n)*np.where(root[:,1]<4,.80,1);ST=44;ds=L/ST
    lat=np.c_[sg,np.where(front,-.32,-.15),np.where(front,-.80,-.85)]
    bk=ss(-1,-7,root[:,2]) if False else np.clip((-1-root[:,2])/5,0,1);lat[:,0]*=(1-.75*bk);lat[:,1]-=1.2*bk
    d=lat-(lat*N).sum(1)[:,None]*N;d/=np.linalg.norm(d,axis=1,keepdims=True)
    rjit=np.random.RandomState(n).rand(n)
    P=[p+N*(layer*.35)[:,None]];q=P[0]
    for i in range(ST):
        y=q[:,1];g=np.zeros((n,3));on=np.clip((y+1)/6,0,1)           # 1 on the skull, 0 below the ears
        g[:,1]=-(.16+.34*(1-on))
        lo=1-on
        zt=np.where(front,np.interp(y,[-14,-8,-4,2],[6.4,4.2,-.6,-.4]),-6.8);g[:,2]+=lo*np.clip((zt-q[:,2])*.07,-.30,.30)
        tgx_=np.sign(tgx)*np.minimum(np.abs(tgx),WS*np.interp(y,[-11,-3,3],[11.5,8.7,7.7]));wantx=np.where(y>-9,np.where(front,sg*np.maximum(np.abs(tgx_),7.3*WS),tgx_),tgx);g[:,0]+=lo*np.clip((wantx-q[:,0])*.05,-.2,.2)
        d=d*.80+g;d/=np.linalg.norm(d,axis=1,keepdims=True);q=q+d*ds[:,None]
        # keep the face clear
        fz=front&(q[:,1]>-9)&(q[:,1]<9.5);lim=WS*np.interp(q[:,1],[-9,-4,0,4,7,9.5],[6.2,7.1,7.3,6.5,5.2,2.6])+np.where(q[:,0]>0,np.interp(q[:,1],[-9,-5,0,3.5],[.4,1.5,1.2,0]),0);ax_=np.abs(q[:,0]);k=fz&(ax_<lim)&(q[:,2]>2);q[k,0]=(sg*(ax_*.62+lim*.38))[k]
        k=fz&(q[:,2]>6.2)&(q[:,1]<7);q[k,2]=q[k,2]*.6+6.2*.4
        e,nn,dd=sdf(q);tgt=layer*np.clip(i/6,.35,1)
        k=(e<tgt)&(dd<7);q=q+np.where(k[:,None],nn*np.clip(tgt-e,0,3)[:,None],0)
        k=(e>tgt)&(y>3)&(dd<4);q=q-np.where(k[:,None],nn*((e-tgt)*.6)[:,None],0)
        mg=np.interp(q[:,1],[-6,-2,1,4],[6,3.2,1.9,.9]);k=(e>tgt+mg)&(q[:,1]>-6)&(dd<9);q=q-np.where(k[:,None],nn*((e-tgt-mg)*.35)[:,None],0)
        cx=WS*np.interp(q[:,1],[-9,-5,0,4,8],[11.2,9.6,8.8,8.5,8.3])-.3*rjit;ax2=np.abs(q[:,0]);k=(ax2>cx)&(q[:,1]>-9);fs_=.4*np.clip((7-q[:,1])/5,0,1);q[k,0]=(np.sign(q[:,0])*(ax2*(1-fs_)+cx*fs_))[k]
        v_=q-P[-1];d=v_/(np.linalg.norm(v_,axis=1,keepdims=True)+1e-9);P.append(q)
    P=np.array(P)                                                      # steps,n,3
    for _ in range(16):P[1:-1]=.5*P[1:-1]+.25*(P[:-2]+P[2:])
    # waves, coherent between neighbours
    t=np.linspace(0,1,ST+1)[:,None];az=np.arctan2(root[:,0],root[:,2]);sl=np.cumsum(np.r_[np.zeros((1,n)),np.linalg.norm(np.diff(P,axis=0),axis=2)],0)
    ph=az*2.3+layer*2.4+r.randn(n)*.16;am=WAVE*np.clip((t-WON)/.35,0,1)**.8*r.uniform(.6,1.25,n)
    rad_=P*np.array([1,0,1])-np.array([0,0,-1.]);rad_/=np.linalg.norm(rad_,axis=2,keepdims=True)+1e-6;tn_=np.cross(rad_,[0,1,0])
    w_=np.sin(sl*2*np.pi/WLEN+ph);P=P+tn_*(am*w_)[...,None]+rad_*(am*.45*np.cos(sl*2*np.pi/WLEN+ph))[...,None]
    P=P+tn_*((r.randn(n)*.5)[None]*t**2)[...,None]
    sel=np.round(np.linspace(0,ST,seg+1)).astype(int);P=P[sel];tt=sel/ST
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9
    V_=[];UV=[];NR=[];Fc=[];base=0
    fl=P.reshape(-1,3);e,nn,dd=sdf(fl);nn=nn.reshape(P.shape);rr=P*np.array([1,.25,1])-np.array([0,.8,-1.]);rr/=np.linalg.norm(rr,axis=2,keepdims=True)+1e-9
    k=np.clip((P[...,1:2]+2)/6,0,1)*.8;nr=nn*k+rr*(1-k);nr/=np.linalg.norm(nr,axis=2,keepdims=True)
    tw=(r.randn(n)*(.22 if PL else .08))[None,:,None]
    S=np.cross(T,nr);S/=np.linalg.norm(S,axis=2,keepdims=True)+1e-9;S=S+nr*tw;hw__=(wd*r.uniform(.8,1.15,n))[None,:,None]*(.62+.38*np.clip(tt/.25,0,1))[:,None,None]*.5
    for sd in(-1,1):
        E=(P+S*hw__*sd).reshape(-1,3);e,ne,dd=sdf(E);m_=np.repeat(np.clip(tt*7,.3,1),n)*np.tile(layer,len(tt))*.75
        kk=(e<m_)&(dd<6);E=E+np.where(kk[:,None],ne*np.clip(m_-e,0,3)[:,None],0);k3=(E[:,1]>2.5)&(e>m_+.12)&(dd<4);E=E-np.where(k3[:,None],ne*((e-m_-.12)*.85)[:,None],0)
        E=tuck(E,.55+np.tile(layer,len(tt))*.75);V_.append(E.reshape(P.shape));NR.append(nr+S*sd*.35)
    V_=np.stack(V_,2);keep=np.ones(n,bool)
    if 1:
        # sparse levels: no wide card may start on or cross bare forehead (test along the card, not only at its corners)
        hk=np.where(hv_ok)[0];kh=cKDTree(Vs[:11248][hk])
        for u in np.linspace(0,1,5):
            for w_ in np.linspace(0,1,4):
                Z=(V_[:-1]*(1-w_)+V_[1:]*w_);Z=Z[:,:,0]*(1-u)+Z[:,:,1]*u;d_,i_=kh.query(Z.reshape(-1,3));i_=hk[i_].reshape(Z.shape[:2])
                bad=(Z[...,1]>2)&(Z[...,2]>2.5)&(np.abs(Z[...,0])<5.6)&(h[i_]<dict(ultra=.18,high=.50,medium=.42,low=.30)[LOD]);keep&=~bad.any(0)
    kk_=np.where(keep)[0];print('cards kept',len(kk_),'of',n,'want',n0)
    if len(kk_)>n0:keep[np.random.RandomState(5).permutation(kk_)[n0:]]=False
    NR=np.stack(NR,2);NR/=np.linalg.norm(NR,axis=3,keepdims=True)    # seg+1,n,2,3
    V_=V_.transpose(1,0,2,3).reshape(-1,3);NR=NR.transpose(1,0,2,3).reshape(-1,3)
    til=np.array(tiles)[r.randint(0,len(tiles),n)];fl_=r.rand(n)<.5;U=[]
    m=(seg+1)*2
    for i in range(n):
        if not keep[i]:continue
        a,b_=til[i]*.25+.012,til[i]*.25+.238
        if fl_[i]:a,b_=b_,a
        for g_ in range(seg):
            z=i*m+g_*2;Fc.append([z,z+1,z+3,z+2]);v0_,v1_=1-tt[g_]*.995,1-tt[g_+1]*.995;U.append(np.array([[a,v0_],[b_,v0_],[b_,v1_],[a,v1_]]))
    return V_,NR,Fc,U
mul,nd,nw,seg=CF['ns'];seg+=SEGX.get(LOD,0);r_=np.random.RandomState(11)
hvv=[];hnn=[];hff=[];huu=[];o_=0
ne_=max(8,int(nw*.17));nw-=ne_
for n_,l0,l1,wd,ti in((nd,.35,.85,2.7,(0,1)),(nw//2,.8,1.25,2.0,(0,1,2,3)),(nw-nw//2,1.15,1.65,1.7,(2,3)),(ne_,.10,.45,1.15 if PL else .9,(2,3))):
    a,b_,c_,u_=grow(n_,r_.uniform(l0,l1,n_),wd*mul,ti,seg,r_,edge=n_==ne_ and l0<.2);hvv.append(a);hnn.append(b_);hff+=[[x+o_ for x in q] for q in c_];huu+=u_;o_+=len(a)
hvv=np.vstack(hvv);hnn=np.vstack(hnn)
yh=hvv[:,1];w3=np.zeros((len(hvv),len(BN)));t_=ss(-10,-3,yh);u_=ss(-17,-10,yh);w3[:,bi['head']]=t_;w3[:,bi['neck_01']]=(1-t_)*u_*.7;w3[:,bi['spine_03']]=(1-t_)*(1-u_*.7)
print('hair cards',nd+nw,'y',yh.min())
add('hair',H(hvv),hff,huu,w3,'hair',cn=hnn,nodec=1)
# ---- lashes
if LOD!='low':
    lf=[(q,t) for q,t in zip(Fq[mat==11],Tq[mat==11])]
    eyc=(Vs[21451:22221,1].mean()+Vs[23021:23791,1].mean())/2;lf=[x for x in lf if Vs[x[0][x[0]>=0],1].mean()>eyc-.1]
    lF=[[a for a in q if a>=0] for q,_ in lf];lT=[D['vt'][[a for a in t if a>=0]]-[6,0] for _,t in lf];ids=np.unique(np.concatenate(lF));re2=-np.ones(len(v0),int);re2[ids]=np.arange(len(ids))
    # curl the lashes up and out from the lid edge
    sg3=lambda P:np.stack([np.interp(np.linspace(0,3,60),np.arange(4),P[:,k]) for k in range(3)],1)
    lid=np.vstack([sg3(Vs[i6_[36:40]]),sg3(Vs[i6_[42:46]])]);dl_,_=cKDTree(lid).query(Vs[ids]);LV=Vs[ids].copy();dl_=np.clip(dl_-.03,0,.9);LV[:,1]+=dl_*LCURL;LV[:,2]+=.09+.45*dl_
    add('lash',H(LV),[list(re2[q]) for q in lF],lT,np.tile(hd,(len(ids),1)),'lash',**(dict(ratio=.5) if LOD=='medium' else dict(nodec=1)))
# ---- teeth
if TEETH:
    import teethrow
    a,f_,u_=teethrow.part(Vs,D,LOD,TOFF);add('teeth',H(a),f_,u_,np.tile(hd,(len(a),1)),'teeth',nodec=1)
def torus(c,e1,e2,R1,R2,t,n1,n2):
    vs=[];fs=[];nx=np.cross(e1,e2)
    for i in range(n1):
        a=i/n1*2*np.pi;rd=e1*np.cos(a)+e2*np.sin(a);o=c+e1*np.cos(a)*R1+e2*np.sin(a)*R2
        for j in range(n2):z=j/n2*2*np.pi;vs.append(o+(rd*np.cos(z)+nx*np.sin(z))*t)
    for i in range(n1):
        for j in range(n2):fs.append([i*n2+j,((i+1)%n1)*n2+j,((i+1)%n1)*n2+(j+1)%n2,i*n2+(j+1)%n2])
    return np.array(vs),fs
n1,n2={'ultra':(32,10),'high':(24,8),'medium':(16,6),'low':(10,4)}[LOD]
# ---- hoops
if HOOP:
    lb=6727
    for mm in(lb,Q['m'][lb]):
        sx=np.sign(Vs[mm,0]);e1=np.array([.80*sx,0,.60]);e2=np.array([0,1.,0]);c=Vs[mm]+np.array([.10*sx,.12-HOOP['r'],.05])
        a,f_=torus(c,e1,e2,HOOP['r']*.86,HOOP['r'],HOOP['t'],n1,n2);add('hoop',H(a),f_,[np.zeros((4,2)) for q in f_],np.tile(hd,(len(a),1)),'metal',nodec=1)
# ---- glasses
if TRACE:
    g_=GL.build(np.array(TRACE)*.75,p_,Vs,Vs[6766],n={'ultra':40,'high':28,'medium':26,'low':18}[LOD],gap=GAP,scale=.92)
    for nme,mt in(('frame','frame'),('lens','lens')):
        a,f_=g_[nme];add(nme,H(a),f_,[np.zeros((len(q),2)) for q in f_],np.tile(hd,(len(a),1)),mt,nodec=1)
# ---- necklace
if NECKLACE:
    j=pick(*NECKLACE,zmin=.05);y0=Vs[j,1];print('necklace y',y0,'neckline',(top_-off[1])/s)
    y0=max(y0,(top_-off[1])/s+.35);cz=-1.5;pts=[];cand=np.where((Vs[:11248,1]<-7)&(Vs[:11248,1]>-17))[0]
    for i in range(48):
        a=i/48*2*np.pi;dr=np.array([np.sin(a),0,np.cos(a)]);yt=y0+(1-np.cos(a))*.5*6.2
        P2=Vs[cand];rel=P2-[0,0,cz];ra=rel@dr;sdv=np.abs(rel@np.cross([0,1,0],dr));k=np.zeros(len(P2),bool);o_n=np.where((ra>0)&(sdv<1.6))[0];k[o_n[np.argsort((np.abs(P2[o_n,1]-yt)+.5*sdv[o_n]))[:4]]]=True
        pts.append(np.array([0,yt,cz])+dr*((ra[k].max() if k.any() else 7)+.06))
    pts=np.array(pts)
    for _ in range(3):pts=.5*pts+.25*(np.roll(pts,1,0)+np.roll(pts,-1,0))
    pts+= (pts-[0,0,cz])*np.array([1,0,1])/np.linalg.norm((pts-[0,0,cz])*[1,0,1],axis=1,keepdims=True)*.05
    vs=[];fs=[];nk=4 if LOD in('ultra','high') else 3
    for i in range(48):
        rd=(pts[i]-[0,0,cz])*[1,0,1];rd/=np.linalg.norm(rd)
        for jn in range(nk):z=jn/nk*6.283;vs.append(pts[i]+(rd*np.cos(z)+np.array([0,1,0])*np.sin(z))*.04)
    for i in range(48):
        for jn in range(nk):fs.append([i*nk+jn,((i+1)%48)*nk+jn,((i+1)%48)*nk+(jn+1)%nk,i*nk+(jn+1)%nk])
    a,f_=torus(pts[0]+np.array([0,-.17,.03]),np.array([1.,0,0]),np.array([0,1.,0]),.05,.07,.07,8,5);fs+=[[x+len(vs) for x in q] for q in f_];vs=np.vstack([vs,a])
    wn=np.zeros((len(vs),len(BN)));wn[:,bi['neck_01']]=.6;wn[:,bi['spine_03']]=.4
    add('chain',H(vs),fs,[np.zeros((len(q),2)) for q in fs],wn,'metal',nodec=1)
