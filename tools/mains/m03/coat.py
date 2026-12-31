"""Gojemi: coat, clasp, blindfold, boots. Works on globals passed in ns: V,joint,cloth,nm,WM,bi,BN. Metres, y up, z forward."""
import numpy as np,cv2
from scipy.spatial import cKDTree,ConvexHull
from scipy.ndimage import gaussian_filter,gaussian_filter1d,distance_transform_edt
from ras import raster
S_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
SW=lambda u:u*.67+[0,.38]
R_SK=(.005,.005,.99,.36);R_CO=(.63,.80,.365,.19);R_CU={1:(.63,.74,.365,.05),-1:(.63,.68,.365,.05)};R_BE=(.63,.605,.365,.06);R_FL=(.63,.40,.365,.19)
def grid(nr,nc,rect,uu=None,vv=None,flip=False):
    u=np.linspace(0,1,nc) if uu is None else uu;v=np.linspace(0,1,nr) if vv is None else vv
    f=[];t=[]
    for i in range(nr-1):
        for j in range(nc-1):
            q=[i*nc+j,i*nc+j+1,(i+1)*nc+j+1,(i+1)*nc+j];k=np.array([[u[j],v[i]],[u[j+1],v[i]],[u[j+1],v[i+1]],[u[j],v[i+1]]])*rect[2:]+rect[:2]
            if flip:q=q[::-1];k=k[::-1]
            f.append(q);t.append(k)
    return f,t
def tube(P,r,k=6):
    P=np.asarray(P,float);tg=np.gradient(P,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-12
    a=np.array([1.,0,0]) if abs(tg[:,0]).mean()<.7 else np.array([0,1.,0]);u=np.cross(tg,a);u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(tg,u);n=len(P);r=np.broadcast_to(r,n)
    v=np.array([P[i]+r[i]*(u[i]*np.cos(t)+w[i]*np.sin(t)) for i in range(n) for t in 2*np.pi*np.arange(k)/k])
    f=[[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(n-1) for j in range(k)];f+=[list(range(k))[::-1],[(n-1)*k+j for j in range(k)]]
    return v,f
def fold(p,seed,fx):
    from mathutils import noise,Vector
    return np.array([noise.fractal(Vector(x*fx+seed),1.1,2.,2) for x in p])
def loops(f):
    nx={};de=set((q[k-1],q[k]) for q in f for k in range(len(q)))
    for a,b in de:
        if (b,a) not in de:nx[b]=a
    L=[];sn=set()
    for a in list(nx):
        if a in sn:continue
        lp=[a];sn.add(a);c=nx[a]
        while c in nx and c not in sn:lp.append(c);sn.add(c);c=nx[c]
        L.append(np.array(lp))
    return L
def edge_x(y,nj,yb):                       # the storm flap runs from the collar down to his right hip
    t=np.clip((nj[1]-.07-y)/(nj[1]-.07-yb),0,1.6);return -.030-.050*t
def make(ns,LOD,Hd,hdF):
    """Hd: head vertices in metres (first 11248), hdF faces"""
    V,joint,cloth,nm,WM,bi,BN=[ns[k] for k in('V','joint','cloth','nm','WM','bi','BN')]
    lv=dict(ultra=0,high=1,medium=2,low=3)[LOD];nj=joint['joint-neck'];pe=joint['joint-pelvis'];out=[]
    P='packs/shirts01/clothes/toigo_fisherman_sweater'
    v,f,uv,w=cloth(P,'sweater_fisherman.obj','toigo_fisherman_sweater.mhclo')
    k=[i for i in range(len(f)) if np.max(uv[i][:,1])<.92];f=[f[i] for i in k];uv=[uv[i] for i in k]
    ids=np.unique(np.concatenate(f));re=-np.ones(len(v),int);re[ids]=np.arange(len(ids));v=v[ids];w=w[ids];f=[[int(re[a]) for a in q] for q in f]
    adj=[set() for _ in v]
    for q in f:
        for a in range(len(q)):adj[q[a]].add(q[a-1]);adj[q[a-1]].add(q[a])
    adj=[np.array(list(x)) for x in adj];lap=lambda z:np.array([z[a].mean(0) for a in adj])
    LP=loops(f);neck=max(LP,key=lambda l:v[l,1].mean());rest=[l for l in LP if l is not neck and len(l)>8];print('loops',[(len(l),v[l].mean(0).round(2).tolist()) for l in LP])
    hem=min(rest,key=lambda l:abs(v[l,0].mean()));cuffs={int(np.sign(v[l,0].mean())):l for l in rest if abs(v[l,0].mean())>.2}
    bd=np.zeros(len(v),bool)
    for l in LP:bd[l]=1
    aw=w[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand'))]].sum(1)
    n0=nm(v,f);tor=1-S_(.15,.6,aw)
    # straighten the torso, keep it broad at the shoulders
    for _ in range(22):
        g=(.55*tor*(1-S_(nj[1]-.13,nj[1]-.05,v[:,1]))+.30*(1-tor))*(~bd);v=v+g[:,None]*(lap(v)-v)
    v=v+nm(v,f)*(.0095*tor+.0105*(1-tor))[:,None]*(1-.6*S_(nj[1]-.07,nj[1]-.0,v[:,1]))[:,None]
    c0=np.array([0,0,.012])
    for _ in range(3):w=.5*w+.5*lap(w)
    w/=w.sum(1,keepdims=True)
    # straight box from chest to belt so the coat does not cling
    n=64;th=np.arctan2(v[:,0],v[:,2]-c0[2]);b=((th+np.pi)/(2*np.pi)*n).astype(int)%n;rr=np.hypot(v[:,0],v[:,2]-c0[2]);yb=pe[1]+.155
    env=np.zeros(n);bn=(tor>.9)&(v[:,1]>nj[1]-.27)&(v[:,1]<nj[1]-.13);np.maximum.at(env,b[bn],rr[bn]);kk=np.where(env>0)[0];env=gaussian_filter1d(np.interp(np.arange(n),kk,env[kk],period=n),3,mode='wrap')
    tg=env[b]*(1-.13*S_(nj[1]-.22,yb,v[:,1]));fc=np.where(rr>1e-3,np.maximum(tg/np.maximum(rr,1e-3),1),1);fc=1+(fc-1)*tor*(1-S_(nj[1]-.27,nj[1]-.12,v[:,1]))
    v[:,0]*=fc;v[:,2]=c0[2]+(v[:,2]-c0[2])*fc
    for _ in range(5):v=v+(.4*tor*(~bd)*(1-S_(nj[1]-.13,nj[1]-.06,v[:,1])))[:,None]*(lap(v)-v)
    out.append(dict(n='coat',v=v,f=f,uv=[SW(u) for u in uv],w=w,mat='coat',grow=1))
    TV,TF,TW=v,f,w;tw=cKDTree(TV)
    def wt(p,k=4):
        d,i=tw.query(p,k=k);q=1/(d+1e-3);q/=q.sum(1,keepdims=True);return (TW[i]*q[...,None]).sum(1)
    # front height map of the torso
    T3=np.array([[q[0],q[a],q[a+1]] for q in TF for a in range(1,len(q)-1)]);K=1000;x0=-.3;y0=pe[1]
    fr=T3[(TV[T3][:,:,2].mean(1)>0)&(np.abs(TV[T3][:,:,0]).max(1)<.28)];Z,_,_=raster(np.c_[(TV[:,0]-x0)*K,(TV[:,1]-y0)*K,-TV[:,2]],fr,600,900,0)
    ok=Z<1e17;ix=distance_transform_edt(~ok,return_distances=False,return_indices=True);Z=gaussian_filter((-Z)[ix[0],ix[1]],5)
    zf=lambda x,y:Z[np.clip((np.asarray(y)-y0)*K,0,899).astype(int),np.clip((np.asarray(x)-x0)*K,0,599).astype(int)]
    ytop=TV[neck][np.argmax(TV[neck][:,2]),1]+.010;print('neck loop',TV[neck].min(0).round(3),TV[neck].max(0).round(3),'belt',yb)
    # ---- flap
    nr,nc=((26,7),(20,6),(12,4),(8,3))[lv];ys=np.linspace(ytop,yb-.02,nr);W=.075;t=np.linspace(0,1,nc);vv=[]
    for y in ys:
        xe=edge_x(y,nj,yb);xs=xe+W*t;of=.0065*(1-S_(.25,1,t))-.004*S_(.55,1,t);of[0]=.0065
        vv+=[[x,y,zf(x,y)+o+(.0025 if lv>1 else 0)] for x,o in zip(xs,of)]
        vv.append([xe+.0005,y,zf(xe,y)-.004])
    vv=np.array(vv).reshape(nr,nc+1,3);vv=np.concatenate([vv[:,-1:],vv[:,:-1]],1);vv=vv.reshape(-1,3)
    ff,ft=grid(nr,nc+1,R_FL,uu=np.r_[0,.04+.96*t]);ff=[q[::-1] for q in ff];ft=[q[::-1] for q in ft];ft=[np.c_[R_FL[0]+(1-(q[:,1]-R_FL[1])/R_FL[3])*R_FL[2],R_FL[1]+(q[:,0]-R_FL[0])/R_FL[2]*R_FL[3]*.42] for q in ft]
    out.append(dict(n='flap',v=vv,f=ff,uv=ft,w=wt(vv),mat='coat'))
    cord=[np.array([[edge_x(y,nj,yb)-.0005,y,zf(edge_x(y,nj,yb),y)+.0062+(.0025 if lv>1 else 0)+(.0015 if lv==3 else 0)] for y in np.linspace(ytop-.002,yb,nr)])]
    # ---- collar
    NC=(56,44,34,28)[lv];lp=TV[neck];cz=nj[2]+.004;a=np.arctan2(lp[:,0],lp[:,2]-cz);o=np.argsort(a);a=a[o];lp=lp[o]
    th0=np.arctan2(edge_x(ytop,nj,yb),zf(edge_x(ytop,nj,yb),ytop)-cz);ths=th0+np.linspace(-.16,2*np.pi,NC);wr=lambda q:(q+np.pi)%(2*np.pi)-np.pi
    base=np.stack([np.interp(wr(ths),a,lp[:,i],period=2*np.pi) for i in range(3)],1)
    # the opening of the collar must clear the jaw: polar envelope of the head between the two heights
    chin=ns['HP'];Ftop,Btop=chin(-8.0),chin(-5.6)
    fw=.5+.5*np.cos(ths);top_y=Btop+(Ftop-Btop)*fw**1.5
    hp=Hd[:11248];hz=np.arctan2(hp[:,0],hp[:,2]-cz);hr=np.hypot(hp[:,0],hp[:,2]-cz)
    def clear(tt,ya,yb_):
        s=(hp[:,1]>ya)&(hp[:,1]<yb_);r=np.zeros(72);np.maximum.at(r,((wr(hz[s])+np.pi)/(2*np.pi)*72).astype(int)%72,hr[s]);k=np.where(r>0)[0];r=np.interp(np.arange(72),k,r[k],period=72);r=np.maximum(r,np.maximum(np.roll(r,1),np.roll(r,-1)));r=gaussian_filter1d(r,2,mode='wrap');return np.interp((wr(tt)+np.pi)/(2*np.pi)*72-.5,np.arange(-72,144),np.tile(r,3))
    rb=np.hypot(base[:,0],base[:,2]-cz)
    prof=[(-.12,.0,'o'),(.0,.0045,'o'),(.18,.006,'o'),(.42,.006,'o'),(.70,.006,'o'),(.93,.006,'o'),(1.,.0045,'o'),(1.012,.0015,'t'),(.985,-.002,'i'),(.6,-.003,'i'),(.1,-.004,'i'),(-.05,-.03,'i')]
    if lv==2:prof=[prof[i] for i in(0,1,3,5,6,7,8,10,11)]
    if lv==3:prof=[prof[i] for i in(0,1,4,6,8,11)]
    R=[]
    ov=.0045*(1-S_(0,.35,ths-ths[0]))*-1+.0045*S_(2*np.pi-.35,2*np.pi,ths-th0)     # outer end laps over the start
    for h,of,_ in prof:
        hh=np.clip(h,-.2,1.02);y=base[:,1]+(top_y-base[:,1])*hh
        need=np.maximum(clear(ths,top_y.min()-.05,top_y.max()+.004)+.011,rb+.004);s=np.clip(hh,0,1);r=rb+(need-rb)*(1-(1-s)**1.6)+of+ov
        q=np.c_[np.sin(ths)*r,y,cz+np.cos(ths)*r];
        if h>=0:                                           # corners of the collar fall open a little
            e=np.minimum(ths-ths[0],1e9);c1=1-S_(0,.5,e);c2=1-S_(0,.5,2*np.pi-(ths-th0));q[:,1]-=.022*s**2*np.maximum(c1,c2);q[:,0]+=s**2*(-.008*c1+0*c2);q[:,2]+=s**2*.006*(c1+c2)
        R.append(q)
    vv=np.concatenate(R);ff,ft=grid(len(prof),NC,R_CO,vv=np.linspace(0,1,len(prof)));
    # close both short ends
    for j,fl in((0,0),(NC-1,1)):
        c=[i*NC+j for i in range(len(prof))];m=len(c)
        for i in range(m//2):
            q=[c[i],c[i+1],c[m-2-i],c[m-1-i]];q=q[::-1] if fl else q
            if len(set(q))>=3 and i+1<m-2-i:ff.append(q);ft.append(np.tile([R_CO[0]+.01,R_CO[1]+.04],(4,1))+np.random.RandomState(i).rand(4,2)*.004)
    cw=np.zeros((len(vv),len(BN)));hh=np.repeat([np.clip(p[0],0,1) for p in prof],NC);cw[:,bi['neck_01']]=.45*hh;cw[:,bi['spine_03']]=1-.45*hh
    out.append(dict(n='collar',v=vv,f=ff,uv=ft,w=cw,mat='coat'))
    it=[i for i,p in enumerate(prof) if p[2]=='t'] or [3];rim=vv.reshape(len(prof),NC,3)[it[0]]+[0,.0006,0]
    oi=[i for i,p in enumerate(prof) if p[2]=='o'and p[0]>=0]+it;end=vv.reshape(len(prof),NC,3)[oi,-1]+[-.0006,0,.0004]
    # ---- cuffs
    strips=[]
    for sg,l in cuffs.items():
        s='l' if sg>0 else 'r';A,B=joint[f'joint-{s}-elbow'],joint[f'joint-{s}-hand'];ax=(B-A)/np.linalg.norm(B-A);c=TV[l].mean(0);e1=np.cross(ax,[0,1,0]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1)
        q=TV-c;m=(q@ax>-.11)&(q@ax<.03)&(np.hypot(q@e1,q@e2)<.09)&(TV[:,0]*sg>.2);tq=q[m];ang=np.arctan2(tq@e2,tq@e1);rad=np.hypot(tq@e1,tq@e2);d=tq@ax
        nc=(32,24,16,11)[lv];tt=np.linspace(0,2*np.pi,nc)
        def rs(dd):
            s_=np.array([np.average(rad,weights=np.exp(-((ang-t+np.pi)%(2*np.pi)-np.pi)**2/.18-(d-dd)**2/2e-4)+1e-9) for t in tt]);return s_
        end_=np.median(d[np.isin(np.where(m)[0],l)]);pr=[(-.035,-.004),(.006,-.002),(.011,.0015),(.009,.0055),(-.004,.0075),(-.03,.0085),(-.058,.0085),(-.062,.0065),(-.062,-.002)]
        if lv==2:pr=[pr[i] for i in(0,2,3,5,6,8)]
        if lv==3:pr=[pr[i] for i in(0,2,6,8)]
        rr_=[c+ax*(end_+dd)+((rs(end_+min(dd,0))+of)[:,None])*(np.cos(tt)[:,None]*e1+np.sin(tt)[:,None]*e2) for dd,of in pr];vv=np.concatenate(rr_)
        ff,ft=grid(len(pr),nc,R_CU[sg],vv=np.linspace(0,1,len(pr)));fn=nm(vv,ff);
        mid=len(pr)//2 if lv<3 else 1;c_=c+ax*end_
        if ((fn*(vv-c_)).sum(1).reshape(len(pr),nc)[-2]).mean()<0:ff=[z[::-1] for z in ff];ft=[z[::-1] for z in ft]
        out.append(dict(n='cuff',v=vv,f=ff,uv=ft,w=wt(vv-ax*.01),mat='coat'))
        # glowing zigzag on the cuff
        nz=(48,40,28,16)[lv];tz=np.linspace(0,2*np.pi,nz+1);zz=np.array([0,.55,.2,1])[np.arange(nz+1)%4];zz[-1]=zz[0]
        ro=np.interp(tz,tt,rs(end_-.03))+.0097;C=[]
        for wd in(-1,1):C.append(c+ax*(end_-.046+.026*zz+wd*.0011)[:,None]+ro[:,None]*(np.cos(tz)[:,None]*e1+np.sin(tz)[:,None]*e2))
        zv=np.concatenate(C);zf_=[[j,j+1,nz+1+j+1,nz+1+j] for j in range(nz)];zn=nm(zv,zf_)
        if (zn*(zv-c_)).sum()<0:zf_=[z[::-1] for z in zf_]
        out.append(dict(n='glow',v=zv,f=zf_,uv=[np.zeros((4,2))]*nz,w=wt(zv-ax*.01),mat='glow'))
    # ---- skirt
    nc,nr=((132,18),(96,13),(56,8),(30,5))[lv];yh=joint['joint-l-knee'][1]+.055;yt=yb+.012
    pv,pw=ns['PANTS']
    def ring(p,ya,yb_):
        s=(p[:,1]>ya)&(p[:,1]<yb_)&(np.abs(p[:,0])<.36);t_=np.arctan2(p[s,0],p[s,2]-c0[2]);r=np.zeros(72);np.maximum.at(r,((t_+np.pi)/(2*np.pi)*72).astype(int)%72,np.hypot(p[s,0],p[s,2]-c0[2]));k=np.where(r>0)[0];r=np.interp(np.arange(72),k,r[k],period=72);X=np.linspace(-np.pi,np.pi,72,endpoint=False)+np.pi/72;pts=np.c_[np.sin(X)*r,np.cos(X)*r];h=ConvexHull(pts).vertices
        a_=X[h];o_=np.argsort(a_);h=h[o_];hx,hy=pts[h,0],pts[h,1];n_=720;Xf=np.linspace(-np.pi,np.pi,n_,endpoint=False);rf=np.zeros(n_)
        for i in range(len(h)):
            p1=pts[h[i-1]];p2=pts[h[i]];d=p2-p1;D=np.c_[np.sin(Xf),np.cos(Xf)];den=D[:,0]*d[1]-D[:,1]*d[0];u=(p1[0]*d[1]-p1[1]*d[0])/np.where(np.abs(den)<1e-12,1e-12,den);m_=(D[:,0]*p1[1]-D[:,1]*p1[0])/np.where(np.abs(den)<1e-12,1e-12,den);ok=(u>0)&(m_>=-1e-6)&(m_<=1+1e-6);rf[ok]=np.maximum(rf[ok],u[ok])
        return gaussian_filter1d(np.where(rf>0,rf,r.mean()),18,mode='wrap')
    tw_=TV[aw<.15];r_w=ring(tw_,yb-.02,yb+.02);r_h=ring(pv,pe[1]-.12,pe[1]+.05)+.026;r_k=ring(pv,yh-.02,yh+.12)+.048
    ex=edge_x(yb,nj,yb);tha=np.arctan2(ex,.13);t=np.linspace(0,1,nc);jb=int(np.argmin(np.abs(tha-.20+t*(2*np.pi+.20)-np.pi)));TH=tha-.20+t*(2*np.pi+.20);TH=TH+(np.pi-TH[jb])*np.exp(-((np.arange(nc)-jb)/3.)**2);TH=np.insert(TH,jb+1,np.pi);t=np.insert(t,jb+1,t[jb]);nc=nc+1;ip=lambda r,q:np.interp((wr(q)+np.pi)/(2*np.pi)*720,np.arange(-720,1440),np.tile(r,3))
    YS=yt-(yt-yh)*np.linspace(0,1,nr)**1.0;VV=[];rs_=np.random.RandomState(4);
    ph=np.cumsum(np.r_[0,.55+.55*rs_.rand(40)]);ph=ph/ph[-1]*2*np.pi*14
    fo=np.sin(np.interp(t,np.linspace(0,1,41),ph))*(.6+.4*np.sin(t*23+1));foldw=np.minimum(1,np.minimum(t,1-t)*12)
    for y in YS:
        d=(yt-y)/(yt-yh);dh=np.clip((yt-y)/(yt-pe[1]+.02),0,1)
        r=ip(r_w,TH)*1.0+.002;rh=np.maximum(ip(r_h,TH),ip(r_w,TH));r=r+(rh-r)*S_(0,1,dh);hd=np.clip((pe[1]-.02-y)/(pe[1]-.02-yh),0,1);r=r+(np.maximum(ip(r_k,TH),rh+.03)-r)*hd
        r=r+fo*foldw*(.0015+.015*d**1.2)+.004*np.sin(TH*3+5*d)*d
        r=r+np.where(t<.06,-.008,0)*(1)+.004*S_(.94,1,t)                       # start lies under, end laps over
        x=np.sin(TH)*r;z=c0[2]+np.cos(TH)*r
        vent=S_(.32,1,d);x=x-vent*.050*(1-S_(0,.10,1-t))*-1*-1*0+vent*(-.055)*(1-S_(0,.12,t))+vent*(.045)*(1-S_(0,.12,1-t));z=z+vent*.012*(1-S_(0,.10,1-t))
        cb=np.where(np.arange(nc)<=jb,1,-1)*np.exp(-((np.arange(nc)-jb-.5)/4.)**2)*S_(.36,1,d);x=x+cb*.014;z=z-.006*(cb>0)*cb
        VV.append(np.c_[x,np.full(nc,y),z])
    vv=np.concatenate(VV);ff,ft=grid(nr,nc,R_SK,uu=t,vv=np.linspace(1,0,nr));ff=[q[::-1] for q in ff];ft=[q[::-1] for q in ft];kf=[i for i,q in enumerate(ff) if min(x%nc for x in q)!=jb];ff=[ff[i] for i in kf];ft=[ft[i] for i in kf]
    up_=int(np.ceil(.36*(nr-1)));mp=np.arange(nr*nc);mp[[i*nc+jb+1 for i in range(up_+1)]]=[i*nc+jb for i in range(up_+1)];ff=[[int(mp[x]) for x in q] for q in ff]   # split at the back
    side=np.where(np.arange(nc)<=jb,1,-1);side=np.tile(side,nr);dn=np.clip((yt-vv[:,1])/(yt-yh),0,1);lf=1/(1+np.exp(-vv[:,0]/.03));opn=S_(.33,.55,dn);lf=lf*(1-opn)+(side>0)*opn*1.;
    d_,i_=cKDTree(pv).query(vv*[1,1,1],k=14);q_=1/(d_+.01);q_/=q_.sum(1,keepdims=True);pq=(pw[i_]*q_[...,None]).sum(1);leg=pq[:,[bi[x] for x in('thigh_l','thigh_r','calf_l','calf_r')]].sum(1);leg=np.clip(leg,0,1)
    cw=np.zeros((len(vv),len(BN)));top=S_(yb-.08,yb+.02,vv[:,1]);cw[:,bi['thigh_l']]=leg*lf;cw[:,bi['thigh_r']]=leg*(1-lf);cw[:,bi['pelvis']]=(1-leg)*(1-top);cw[:,bi['spine_01']]=(1-leg)*top
    out.append(dict(n='skirt',v=vv,f=ff,uv=ft,w=cw,mat='coat'))
    G=vv.reshape(nr,nc,3);sk_end=G[1:,-1]+[-.0004,0,.0004+(.0015 if lv==2 else .003 if lv==3 else 0)];skw=cw.reshape(nr,nc,-1)[1:,-1]
    # ---- belt
    nc=(64,48,32,20)[lv];tb=np.linspace(-np.pi,np.pi,nc)+np.pi;hb=.021
    rr=ip(np.maximum(ring(tw_,yb-.03,yb+.03),r_w),tb);bo=[(-1.05,.001),(-1,.0065),(-.4,.0085),(.4,.0085),(1,.0065),(1.05,.001)]
    if lv==3:bo=[(-1,-.001),(-.9,.0115),(.9,.0115),(1,-.001)]
    vv=np.concatenate([np.c_[np.sin(tb)*(rr+o),np.full(nc,yb+h*hb),c0[2]+np.cos(tb)*(rr+o)] for h,o in bo]);ff,ft=grid(len(bo),nc,R_BE)
    cw=np.zeros((len(vv),len(BN)));cw[:,bi['spine_01']]=1
    out.append(dict(n='belt',v=vv,f=ff,uv=ft,w=wt(vv)*.6+cw*.4,mat='coat'))
    # belt buckle: plain rounded gold frame
    k=dict(ultra=6,high=5,medium=4,low=3)[LOD];bx=ex-.004;t_=np.linspace(0,2*np.pi,(33,25,17,9)[lv]);sq=lambda c:np.sign(c)*np.abs(c)**.45
    X=bx+.024*sq(np.cos(t_));br=float(np.interp(((np.arctan2(bx,.14)+np.pi)/(2*np.pi)*720),np.arange(720),r_w));zc=lambda x:c0[2]+np.sqrt(np.maximum((br+.0105)**2-np.asarray(x)**2,0))
    bv,bf=tube(np.c_[X,yb+.0265*sq(np.sin(t_)),zc(X)],.0030,k);out.append(dict(n='gold',v=bv,f=bf,uv=[np.zeros((len(q),2)) for q in bf],w=wt(bv)*.6+np.eye(len(BN))[bi['spine_01']]*.4,mat='gold'))
    # ---- gold cord on every edge
    kt=(6,5,4,3)[lv];rc=(.0014,.0014,.0016,.0019)[lv]
    def cd(P,w):
        a,b=tube(P,rc,kt);wv=w(a) if callable(w) else np.repeat(w,kt,0);out.append(dict(n='gold',v=a,f=b,uv=[np.zeros((len(q),2)) for q in b],w=wv,mat='gold'))
    cd(cord[0],wt);cd(sk_end,skw)
    colw=lambda p:np.eye(len(BN))[bi['spine_03']]*.65+np.eye(len(BN))[bi['neck_01']]*.35
    cd(np.concatenate([end[:-1],rim[ths>=th0+.03][::-1]]),lambda p:np.tile(colw(p),(len(p),1)))
    # ---- clasp
    yc=ytop-.030;xc=edge_x(yc,nj,yb)+.004;R0=.031;z0=zf(xc,yc);sl=(zf(xc,yc+.02)-zf(xc,yc-.02))/.04;sx=(zf(xc+.025,yc)-zf(xc-.025,yc))/.05
    ez=np.array([-sx,-sl,1.]);ez/=np.linalg.norm(ez);ex_=np.cross([0,1,0],ez);ex_/=np.linalg.norm(ex_);ey_=np.cross(ez,ex_);O=np.array([xc,yc,z0])+ez*(.0135,.0135,.015,.019)[lv]
    M=lambda p:O+p[:,:1]*ex_+p[:,1:2]*ey_+p[:,2:3]*ez;rig=np.eye(len(BN))[bi['spine_03']]
    def put(nme,p,ff,mt,**k_):
        p=np.asarray(p,float);out.append(dict(n=nme,v=M(p),f=ff,uv=[np.zeros((len(q),2)) for q in ff],w=np.tile(wt(O[None])[0],(len(p),1)),mat=mt,**k_))
    nn=(40,32,20,12)[lv];tt=np.arange(nn)/nn*2*np.pi;rg=[(1.0,-.010),(1.0,-.0005),(.93,.0002),(.90,-.0012)];p=np.concatenate([np.c_[np.cos(tt)*R0*r,np.sin(tt)*R0*r,np.full(nn,z)] for r,z in rg]+[[[0,0,-.0012]]])
    ff=[[i*nn+j,i*nn+(j+1)%nn,(i+1)*nn+(j+1)%nn,(i+1)*nn+j] for i in range(3) for j in range(nn)];put('gold',p[:3*nn],ff[:2*nn],'gold',flat=0);put('enamel',p[2*nn:],[[j,(j+1)%nn,nn+(j+1)%nn,nn+j] for j in range(nn)]+[[nn+j,nn+(j+1)%nn,2*nn] for j in range(nn)],'enamel')
    # three storm arms: spiral out of the gem, then break into a lightning kink past the rim
    m=(22,16,10,6)[lv]
    for q in range(3):
        a0=q*2*np.pi/3+.35;u=np.linspace(0,1,m);r=R0*(.20+.62*u);an=a0+u*2.9;c=np.c_[np.cos(an)*r,np.sin(an)*r];wd=R0*(.055+.115*np.sin(np.pi*np.minimum(u*1.05,1))**.8)
        e_=np.array([np.cos(an[-1]),np.sin(an[-1])]);g_=np.array([-e_[1],e_[0]]);l0=c[-1];zig=np.array([l0+e_*R0*.16+g_*R0*.22,l0+e_*R0*.12+g_*R0*.42,l0+e_*R0*.52+g_*R0*.80]);zw=R0*np.array([.13,.12,.004])
        c=np.vstack([c,zig]);wd=np.r_[np.maximum(wd,R0*.05),zw];wd[m-1]=R0*.10;tg=np.gradient(c,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);nr_=np.c_[-tg[:,1],tg[:,0]];hz=.0008+wd*.55
        p=np.concatenate([np.c_[c-nr_*wd[:,None],np.full(len(c),-.0012)],np.c_[c,hz+.0006],np.c_[c+nr_*wd[:,None],np.full(len(c),-.0012)]]);L=len(c)
        ff=[[j,j+1,L+j+1,L+j] for j in range(L-1)]+[[L+j,L+j+1,2*L+j+1,2*L+j] for j in range(L-1)]
        n_=nm(p,ff);ff=[z[::-1] for z in ff] if n_[:,2].mean()<0 else ff;put('gold',p,ff,'gold',flat=1)
    a_,b_=(14,6) if lv<2 else (10,4) if lv==2 else (6,3);p=[[0,0,.0052]];
    for i in range(1,b_):
        for j in range(a_):x=i/(b_-1)*1.45;p.append([np.sin(x)*R0*.185*np.cos(j/a_*6.2832),np.sin(x)*R0*.185*np.sin(j/a_*6.2832),-.0010+.0062*np.cos(x)])
    ff=[[0,1+j,1+(j+1)%a_] for j in range(a_)]+[[1+i*a_+j,1+(i+1)*a_+j,1+(i+1)*a_+(j+1)%a_,1+i*a_+(j+1)%a_] for i in range(b_-2) for j in range(a_)];put('glow',p,ff,'glow')
    return out,dict(yb=yb,yh=yh,zf=zf,ytop=ytop)
# ---------------------------------------------------------------- blindfold, in head (ICT, cm) coordinates
def headmap(Vs,F,skip,n=720,y0=-6.,y1=11.,k=40):
    P=Vs[:11248];r=np.hypot(P[:,0],P[:,2]);t=np.arctan2(P[:,0],P[:,2]);T=np.array([[q[0],q[a],q[a+1]] for q in F if max(q)<11248 and not skip[q].any() for a in range(1,len(q)-1)])
    tt=t[T];sw=(tt.max(1)-tt.min(1))>np.pi;A=[]
    for s in(-1,0,1):
        u=tt+2*np.pi*s;
        A.append(np.where(sw[:,None],np.where(tt<0,tt+2*np.pi,tt)+2*np.pi*s,u))
    tt=np.concatenate(A);T2=np.concatenate([T]*3);m=len(tt);pp=np.c_[((tt+np.pi)/(2*np.pi)*n).ravel(),((P[T2,1]-y0)*k).ravel(),(-r[T2]).ravel()]
    H=int((y1-y0)*k);Z,_,_=raster(pp,np.arange(m*3).reshape(-1,3),n,H,0);ok=Z<1e17;ix=distance_transform_edt(~ok,return_distances=False,return_indices=True);R=(-Z)[ix[0],ix[1]]
    return R,lambda th,y,R=R:R[np.clip((np.asarray(y)-y0)*k,0,H-1).astype(int),((np.asarray(th)+np.pi)/(2*np.pi)*n).astype(int)%n]
def blindfold(Vs,F,LOD):
    lv=dict(ultra=0,high=1,medium=2,low=3)[LOD];n=720;y0=-6.;k=40
    ear=np.zeros(len(Vs),bool);ear[6706:7441]=1;m=cKDTree(Vs[:11248]*[-1,1,1]).query(Vs[6706:7441])[1];ear[m]=1;ear[np.arange(len(ear))>=11248]=1
    R,_=headmap(Vs,F,ear);X=(np.arange(n)+.5)/n*2*np.pi-np.pi;H=len(R);hull=np.zeros_like(R)
    Rs=gaussian_filter(R,(3,3),mode=('nearest','wrap'))
    D=np.c_[np.sin(X),np.cos(X)]
    for i in range(0,H,4):
        pts=D*Rs[i][:,None];h=ConvexHull(pts).vertices;a=X[h];o=np.argsort(a);h=h[o];rf=np.zeros(n)
        for j in range(len(h)):
            p1,p2=pts[h[j-1]],pts[h[j]];d=p2-p1;den=D[:,0]*d[1]-D[:,1]*d[0];den=np.where(np.abs(den)<1e-12,1e-12,den);u=(p1[0]*d[1]-p1[1]*d[0])/den;mm=(D[:,0]*p1[1]-D[:,1]*p1[0])/den;ok=(u>0)&(mm>=-1e-6)&(mm<=1+1e-6);rf[ok]=np.maximum(rf[ok],u[ok])
        hull[i:i+4]=np.maximum(rf,Rs[i])
    S=np.maximum(gaussian_filter(hull,(26,10),mode=('nearest','wrap')),R)       # taut cloth
    samp=lambda A,t,y:cv2.remap(np.concatenate([A]*3,1).astype('f4'),np.asarray((t+np.pi)/(2*np.pi)*n-.5+n,'f4').reshape(-1,1),np.asarray((np.asarray(y)-y0)*k,'f4').reshape(-1,1),cv2.INTER_LINEAR).ravel()
    nc=(120,96,72,56)[lv];nr=(15,12,8,6)[lv]
    # denser columns round the nose
    q=np.linspace(-1,1,nc);t=np.pi*np.sign(q)*(.55*np.abs(q)+.45*np.abs(q)**2.2);at=np.abs(t)
    kx=[0,.12,.30,.55,.95,1.35,1.75,2.2,2.7,np.pi];lo=np.interp(at,kx,[1.75,1.35,.95,1.15,2.2,3.35,3.9,3.6,3.0,2.8]);hi=np.interp(at,kx,[6.95,6.95,6.95,7.0,7.2,7.35,7.2,6.7,6.1,5.9])
    g=lambda a:np.interp(q,q,gaussian_filter1d(a,nc*.018))
    lo,hi=g(lo),g(hi);s=np.r_[-.045,0,np.linspace(.05,.95,nr-4),1,1.045];rows=[];us=[]
    from mathutils import noise,Vector
    for i,x in enumerate(s):
        y=lo+(hi-lo)*x;h=samp(R,t,y);c=samp(S,t,y);b=np.clip(np.minimum(x,1-x)/.22,0,1);b=b*b*(3-2*b)
        pl=np.array([noise.noise(Vector((np.sin(a)*1.6+7,np.cos(a)*1.6,yy*1.9+1.2*np.sin(a*2)))) for a,yy in zip(t,y)])
        r=h+(c-h)*(.18+.77*b)+.16+(.07,.07,.10,.16)[lv]*S_(1.1,1.5,at)+.05*(lv>1)+(.10*pl+.05)*min(1,max(0,min(x,1-x))*8)*(1 if lv<3 else .5)
        if x<0 or x>1:r=h-.35
        elif x in(0,1):r=h+.17+.04*(lv>1)+(.07,.07,.10,.14)[lv]*S_(1.1,1.5,at)
        rows.append(np.c_[np.sin(t)*r,y,np.cos(t)*r]);us.append(x)
    vv=np.concatenate(rows);ff=[];ft=[];u_=(np.arange(nc)/(nc-1))
    for i in range(len(s)-1):
        for j in range(nc-1):
            jj=j+1 if j<nc-2 else 0
            ff.append([i*nc+j,i*nc+jj,(i+1)*nc+jj,(i+1)*nc+j] if jj else [i*nc+j,i*nc,(i+1)*nc,(i+1)*nc+j])
            ft.append(np.array([[u_[j]*6,s[i]],[u_[j+1]*6,s[i]],[u_[j+1]*6,s[i+1]],[u_[j]*6,s[i+1]]]))
    # knot and two short ends
    ry=lambda y:-samp(R,np.array([np.pi-1e-3]),np.array([y]))[0];a_,b_=((16,10),(12,8),(8,5),(6,4))[lv];K=[];yk=4.35;zk=ry(yk)-.75
    for i in range(b_+1):
        for j in range(a_):
            A=i/b_*np.pi;B=j/a_*2*np.pi;pi=1-.16*np.exp(-((np.cos(A))/.35)**2);p=np.array([np.cos(A)*1.05,np.sin(A)*np.cos(B)*1.25*pi,np.sin(A)*np.sin(B)*.72*pi]);p*=1+.10*noise.noise(Vector(p*1.6+Vector((3,1,2)))) if lv<3 else 1;K.append(p+[0,yk,zk])
    kf=[[i*a_+j,i*a_+(j+1)%a_,(i+1)*a_+(j+1)%a_,(i+1)*a_+j] for i in range(b_) for j in range(a_)]
    P2=[(np.array(K),kf)];m=(12,9,6,4)[lv]
    for sg,ln,sp in((1,7.6,.30),(-1,6.4,.42)):
        c=[];wd=[]
        for i in range(m):
            u=i/(m-1);y=yk-.5-u*ln;x=sg*(.35+sp*u*ln*.9+.25*np.sin(u*3));z=min(ry(max(y,-5.5))*np.cos(np.arcsin(np.clip(x/9,-.9,.9)))-.28-.35*np.sin(u*np.pi)-(1-u)**3*.5,99);c.append([x,y,z]);wd.append(.35+1.0*S_(0,.45,u))
        c=np.array(c);wd=np.array(wd);dx=np.array([1,.25*sg,.0]);th_=.07
        fr=[];cur=.18*np.sin(np.linspace(0,4,m)+sg)
        A1=c-dx*wd[:,None]+[0,0,.1];A2=c+np.c_[0*cur,0*cur,-.12-np.abs(cur)];A3=c+dx*wd[:,None]+[0,0,.05];A3[-1,1]-=.9
        for off in(-th_,th_):fr+=[A1+[0,0,off],A2+[0,0,off],A3+[0,0,off]]
        v=np.concatenate(fr);I=lambda r,i:r*m+i;f=[]
        for i in range(m-1):
            for a,b in((1,0),(2,1)):f.append([I(a,i),I(b,i),I(b,i+1),I(a,i+1)])
            for a,b in((3,4),(4,5)):f.append([I(a,i),I(b,i),I(b,i+1),I(a,i+1)])
            f.append([I(0,i),I(3,i),I(3,i+1),I(0,i+1)]);f.append([I(5,i),I(2,i),I(2,i+1),I(5,i+1)])
        for a,b in((0,1),(1,2)):f.append([I(a,m-1),I(b,m-1),I(b+3,m-1),I(a+3,m-1)])
        P2.append((v,f))
    for v,f in P2:
        o=len(vv);c=v.mean(0);
        ff+=[[x+o for x in q] for q in f];ft+=[np.c_[v[q,0]*.3,v[q,1]*.16] for q in f];vv=np.vstack([vv,v])
    return vv,ff,ft,(R,lo,hi,t)
