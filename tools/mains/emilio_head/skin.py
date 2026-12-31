"""Generated skin for any ICT head (no photo anywhere). Paints in the ICT UVs from landmark positions, so one call fits every identity.
  from skin import skin; skin(outdir, V, tone=(R,G,B) ...)   writes face.png face_n.png back.png back_n.png eye.png lash.png tone.npy
  or: python skin.py outdir [head.npz key] [key=value ...]
All colours are sRGB (R,G,B) 0..255. See DEFAULTS for every parameter."""
import os;os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np,cv2,sys,ast
from ras import *
from scipy.interpolate import LinearNDInterpolator
HERE=os.path.dirname(os.path.abspath(__file__))
DEFAULTS=dict(size=2048,seed=1,
 tone=(180,135,100),          # mid cheek/forehead colour
 red=.36,                      # strength of cheek/nose/ear redness
 mottle=1.,                   # uneven pigment
 freckles=0.,freckle_col=(128,78,52), moles=((-3.1,-2.2,.055),(4.6,.6,.045)),   # moles: (x,y,radius cm) in ICT mean-head cm
 lips=(160,96,83),lip_amt=.62,
 brow_col=(30,21,17),brow_n=900,brow_thick=1.,brow_dens=1.,brow_dy=0.,brow_arch=0.,brow_len=1.,  # brows: thickness factor, density, raise, arch, length
 stubble=.35,stubble_col=(52,46,44),       # jaw shadow 0..1
 hair_col=(22,17,15),scalp=.95,hairline=0.,fade=1.,   # painted scalp shadow under the hair; hairline: cm up (+)
 iris=(74,44,24),iris_rim=(24,13,8),lash=1.,ao=.55,pores=1.,lines=.5)
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
_c={}
def _base(S):
    if S in _c:return _c[S]
    D=np.load(HERE+'/ict.npz');v=D['v'].astype(float);T,fi=tris(D['F']);TT,_=tris(D['T']);mt=D['mat'][fi];o={'D':D,'v':v}
    for k,n in((0,'face'),(1,'back')):
        f=mt==k;uv=D['vt'][TT[f]]-[k,0];m=f.sum();pv=np.c_[uv.reshape(-1,2)*[S,-S]+[0,S],np.zeros(m*3)]
        _,K,B=raster(pv,np.arange(m*3).reshape(-1,3),S,S,0);t=T[f]
        o[n]=dict(ok=K>=0,at=lambda a,t=t,K=K,B=B:(a[t[K]]*B.reshape(S,S,3,*([1]*(a.ndim-1)))).sum(2))
    vu=np.zeros((len(v),2));
    f=D['mat']==0
    for q,t in zip(D['F'][f],D['T'][f]):
        for a,b in zip(q,t):
            if a>=0:vu[a]=D['vt'][b]
    o['vu']=vu;_c[S]=o;return o
_HP=np.array([0,14,27,36,43,52,60,64,67,79,82,87,97,105,112,120,134,150,180.]);_HY=np.array([10.5,10.55,10.75,10.3,8.6,6.7,5.4,3.6,.9,.5,2.2,4.05,4.0,2.6,.2,-2.4,-3.8,-4.2,-4.3])
def _phi(p):return np.degrees(np.arctan2(np.abs(p[...,0]),p[...,2]-1.))
def hairfield(p,hairline=0.):
    """signed cm, >0 inside the scalp hair; p in ICT mean-head cm. Lined-up buzz: front edge, temple, sideburn, over the ear, nape."""
    a=np.linspace(0,180,721);Y=np.interp(a,_HP,_HY+hairline*(_HP<50));k=np.exp(-(np.arange(-12,13)/4.)**2);Y=np.convolve(np.pad(Y,12,'edge'),k/k.sum(),'valid')
    from scipy.spatial import cKDTree;q=p.reshape(-1,3);ph=_phi(q);C=np.c_[a,Y];C=np.vstack([np.c_[np.interp(np.linspace(0,1,8),[0,1],C[i:i+2,0]),np.interp(np.linspace(0,1,8),[0,1],C[i:i+2,1])] for i in range(720)])
    k=np.radians(1)*7.5;d=cKDTree(C*[k,1]).query(np.c_[ph*k,q[:,1]],workers=2)[0];return (np.where(q[:,1]>np.interp(ph,a,Y),d,-d)).reshape(p.shape[:-1])
def hairfade(p):
    """0..1 clipper length: short at the sides and nape, full on top"""
    s_=ss(40,66,_phi(p));return 1-s_*(1-ss(-3.5,9.5,p[...,1]))
from numba import njit
@njit(cache=True)
def _dots(P,ok,cell,sd):
    # 3D cell dots (size in cm, so both UV tiles match): distance to the nearest hair root, per-root random value
    H,W=ok.shape;o=np.full((H,W),9.,np.float32);u=np.zeros((H,W),np.float32)
    for i in range(H):
        for j in range(W):
            if not ok[i,j]:continue
            q=(P[i,j,0]/cell,P[i,j,1]/cell*.62,P[i,j,2]/cell);c0,c1,c2=int(np.floor(q[0])),int(np.floor(q[1])),int(np.floor(q[2]))
            for a in(-1,0,1):
                for b in(-1,0,1):
                    for c in(-1,0,1):
                        x,y,z=c0+a,c1+b,c2+c;h=(x*73856093^y*19349663^z*83492791^sd*7919)&0x7fffffff;h=(h*1103515245+12345)&0x7fffffff;r0=(h>>4&1023)/1023.;h=(h*1103515245+12345)&0x7fffffff;r1=(h>>4&1023)/1023.;h=(h*1103515245+12345)&0x7fffffff;r2=(h>>4&1023)/1023.
                        d=(x+r0-q[0])**2+(y+r1-q[1])**2+(z+r2-q[2])**2
                        if d<o[i,j]:o[i,j]=d;u[i,j]=r0
    return np.sqrt(o),u
def _ext(a,ok):
    from scipy.ndimage import distance_transform_edt as E
    i=E(~ok,return_distances=False,return_indices=True);return a[i[0],i[1]]
def _pp(c,a):
    lv=[(c*a[...,None],a)]
    while lv[-1][0].shape[0]>2:
        x,w=lv[-1];lv.append((cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(w,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)))
    o=lv[-1][0]/(lv[-1][1]+1e-9)[...,None]
    for x,w in lv[-2::-1]:
        u=cv2.resize(o,(x.shape[1],x.shape[0]));ww=np.clip(w,0,1)[...,None];o=x/np.maximum(w,1e-6)[...,None]*ww+u*(1-ww)
    return o
def _nrm(h,path,k=1.):
    gx=cv2.Sobel(h,5,1,0,ksize=3)*k;gy=cv2.Sobel(h,5,0,1,ksize=3)*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite(path,(n*127.5+127.5)[...,::-1])
def vertex_ao(V,D,n=96,reach=6.):
    import bpy;from mathutils.bvhtree import BVHTree;from mathutils import Vector
    m=D['mat'];keep=(m<=1)|(m==4)|(m==6);T,_=tris(D['F'][keep]);b=BVHTree.FromPolygons(V.tolist(),T.tolist())
    Ts=T[T.max(1)<11248];N=normals(V,Ts);r=np.random.RandomState(0).randn(n,3);r/=np.linalg.norm(r,axis=1,keepdims=True);o=np.ones(len(V))
    for i in range(11248):
        d=r+N[i]*1.02;d/=np.linalg.norm(d,axis=1,keepdims=True);p=Vector(V[i]+N[i]*.03);s=0
        for x in d:
            h=b.ray_cast(p,Vector(x),reach)
            if h[0] is not None:s+=1-h[3]/reach
        o[i]=1-s/n
    return o
def eye_tex(path,iris,rim,E=512):
    yy,xx=np.mgrid[:E,:E];X=(xx-255.5)/255.5;Y=(yy-255.5)/255.5;rr=np.hypot(X,Y);th=np.arctan2(Y,X);r=np.random.RandomState(4)
    fib=sum(np.sin(th*k+r.uniform(0,6)+rr*r.uniform(-9,9))*w for k,w in((23,.4),(41,.4),(67,.35),(101,.3)));sm=lambda a,b,t:ss(a,b,t)[...,None]
    ir=np.array(iris[::-1],float)*(1+.22*fib)[...,None]*(.75+.75*np.exp(-((rr-.24)/.07)**2))[...,None]*(1+.5*np.clip(Y,-.4,.4)/.4)[...,None]
    ir=ir*(1-sm(.33,.43,rr))+np.array(rim[::-1],float)*sm(.33,.43,rr)
    sc=np.dstack([192-34*rr,203-38*rr,212-30*rr]);v=cv2.GaussianBlur(r.randn(E,E).astype('f4'),(0,0),3);sc[...,:2]*=(1-.2*np.clip(v*8-1.2,0,1)*ss(.6,1,rr))[...,None]
    t=sm(.40,.45,rr);e=ir*(1-t)+sc*t;e*=sm(.14,.17,rr)*.97+.03;e*=(1-.5*ss(.10,.9,-Y*1.2+.1))[...,None];cv2.imwrite(path,np.clip(e,0,255))
def lash_tex(path):
    la=np.zeros((1024,512),'f4');r=np.random.RandomState(6)     # 2 x 6 strips; u across (.04-.46,.54-.96), root at the bottom of each strip
    for cx in range(2):
        for k in range(6):
            for i in range(46):
                x=(cx*.5+.02+.46*r.rand())*512;y1=1024-(k*1024/6+3);h=1024/6*r.uniform(.55,.93);b=r.uniform(-14,14)
                q=np.array([[x+b*t*t,y1-h*t] for t in np.linspace(0,1,9)]);
                for j in range(8):cv2.line(la,tuple((q[j]*8).astype(int)),tuple((q[j+1]*8).astype(int)),1.,3 if j<4 else(2 if j<6 else 1),cv2.LINE_AA,3)
    cv2.imwrite(path,np.dstack([la*0+12,la*0+11,la*0+13,la*255]))
def skin(out,V=None,ao_v=None,**kw):
    P=dict(DEFAULTS);bad=set(kw)-set(P);assert not bad,bad;P.update(kw);S=P['size'];q=S/2048;os.makedirs(out,exist_ok=True)
    B=_base(S);D,v=B['D'],B['v'];rg=np.random.RandomState(P['seed']);bgr=lambda c:np.array(c[::-1],'f4')
    from shape import i68
    if ao_v is None:ao_v=vertex_ao(v if V is None else V,D)
    tone=bgr(P['tone']);LP=v[i68];res={}
    nz=lambda s,sd=None:(lambda n:n/n.std())(cv2.GaussianBlur((rg if sd is None else np.random.RandomState(sd)).randn(S,S).astype('f4'),(0,0),s*q))
    def n3(p,f,sd):                                                  # cheap smooth 3D noise, seamless between the two tiles
        r=np.random.RandomState(sd);o=0
        for i in range(14):
            k=r.randn(3)*f*r.uniform(.5,2);o=o+np.sin(p@k+r.uniform(0,6.3))
        return (o/np.sqrt(7)).astype('f4')
    for name in('face','back'):
        t=B[name];pos=t['at'](v).astype('f4');ok=t['ok'];x,y,z=pos[...,0],pos[...,1],pos[...,2];ax=np.abs(x);G=lambda cx,cy,cz,r:np.exp(-((ax-cx)**2+(y-cy)**2+(z-cz)**2)/(2*r*r))
        c=np.ones((S,S,3),'f4')*tone;H=np.zeros((S,S),'f4')
        # ---- zones: cheeks, nose, ears, chin redder; forehead yellower; eye sockets browner; neck a touch deeper
        red=.55*G(4.2,.2,9.,1.6)+.6*G(0,.2,12.6,1.0)+.45*G(1.3,-.6,11.2,.6)+.35*G(0,-6.6,10.6,1.2)+.8*((ax>7.3)&(z<3)&(y<4.2)&(y>-3))*ss(7.2,7.9,ax)
        red=red*(1+.25*n3(pos,.9,5));c*=1+P['red']*red[...,None]*np.array([-.16,-.15,.035],'f4')
        yel=.8*G(0,8.5,10,2.6);c*=1+yel[...,None]*np.array([-.045,.0,.012],'f4')
        soc=.8*G(2.9,2.45,9.1,.62)+.5*G(1.9,3.2,9.,.6)+.55*G(3.1,4.4,9.2,.8);c*=1-soc[...,None]*np.array([.10,.13,.09],'f4')
        c*=1-.05*ss(-7.5,-11,y)[...,None]*np.array([1.2,1,.8],'f4')
        m=P['mottle'];c*=1+m*(.007*n3(pos,1.1,1)+.005*n3(pos,3.2,2))[...,None]*np.array([1.2,1,.6],'f4')
        c*=1+m*.006*nz(9,3)[...,None]*np.array([1.2,1.1,.4],'f4')+m*.007*nz(3.2,9)[...,None]
        # ---- pores
        po=nz(1.1)-0;po=po-cv2.GaussianBlur(po,(0,0),2.4*q);po/=po.std();pz=.55+.6*G(0,.5,12,2.4)+.3*G(3.4,1,10,1.6)
        pit=np.clip(nz(1.9)-1.55,0,1.5)*pz;c*=1+(P['pores']*(.014*po-.05*pit))[...,None];H+=P['pores']*(.035*po*pz-.16*pit)
        # ---- stubble / beard shadow
        bm=np.maximum(ss(-1.6,-3.6,y+.42*np.maximum(5.2-ax,0)*(ax>2.9)*0),0)*ss(-12.,-9.,y)
        cheekline=np.interp(ax,[0,1.5,2.5,3.4,5,7.2],[-1.25,-1.35,-2.3,-2.7,-1.9,-.2]);bm=ss(.75,-.75,y-cheekline)*ss(-11.4,-8.6,y)*ss(-1.,1.,z)*ss(7.45,6.9,ax*(y>-3)+0*ax)
        fr=np.where(ax<2.7,1,1);bm=bm*(1-.45*np.exp(-((ax-1.7)/.6)**2-((y+5.6)/.8)**2)*(z>6))*(1-.75*ss(.5,.05,ax)*(y>-2.2)*(z>8))
        bm=cv2.GaussianBlur((bm*(.86+.14*n3(pos,1.3,8))).astype('f4'),(0,0),16*q)
        dd,du=_dots(pos,ok,.062,P['seed']);dots=(ss(.62,.25,dd)*(.55+.45*du)).astype('f4')
        s_=P['stubble'];sc_=bgr(P['stubble_col'])
        # ---- scalp under short hair (faded sides)
        em=np.zeros(len(v));em[6706:7441]=1;em=t['at'](em);sf=ss(40,66,_phi(pos));hf=hairfield(pos,P['hairline'])+.22*(du-.5)+.05*n3(pos,2.,11)
        hs=ss(-.12-.15*sf,.55+.9*sf,hf)*(1-ss(.0,.5,em));fd=1-P['fade']*(1-hairfade(pos));hs=cv2.GaussianBlur(hs.astype('f4'),(0,0),1.5*q)
        # clipped hair = soft base shadow + individual hair roots, both thinner where the clippers went shorter
        k=(P['scalp']*hs*((.22+.70*fd)*fd**.6+.55*dots*(.45+.55*fd)))[...,None];k=np.clip(k,0,.96);hc=bgr(P['hair_col']);lips=np.zeros((S,S),'f4');ins=lips
        if name=='face':
            up=lambda i:np.array([[B['vu'][j][0]*S,(1-B['vu'][j][1])*S] for j in i]);O=up([i68[j] for j in range(48,60)]);
            # smooth closed outline through the lip landmarks, slightly inside the corners
            tt=np.linspace(0,12,13);from scipy.interpolate import CubicSpline;cs=CubicSpline(tt,np.vstack([O,O[:1]]),bc_type='periodic');C=cs(np.linspace(0,12,240));a=np.zeros((S,S),'u1');cv2.fillPoly(a,[np.round(C).astype(int)],1)
            lips=cv2.GaussianBlur(a.astype('f4'),(0,0),8*q);bm=bm*(1-cv2.GaussianBlur(cv2.dilate(a,np.ones((int(9*q)|1,)*2)).astype('f4'),(0,0),5*q))
        sk=bm*s_;c=c*(1-(sk*.40)[...,None]*(1-sc_/255)*np.array([.75,.95,1.12],'f4'));c=c*(1-(sk*dots*.75)[...,None])+sc_*(sk*dots*.75)[...,None];H+=.35*dots*sk
        c=c*(1-k)+hc*k*(.8+.45*du[...,None]);H+=(.45*dots*hs*fd).astype('f4')
        if name=='face':
            # ---- lips
            sb=B['vu'];u=np.linspace(0,1,S)[None];fl=nz(1.);w1=np.random.RandomState(3).randn(1,S).astype('f4');w1=cv2.GaussianBlur(np.repeat(w1,3,0),(0,0),2.2*q)[1:2];w1/=w1.std();st=np.repeat(w1,S,0);st=.6*st+.4*nz(3)
            lc=bgr(P['lips']);yL=y-(-3.35);lc=lc*(1+.05*st)[...,None]*(1+np.where(yL<0,.03+.12*np.exp(-((yL+.55)/.28)**2-(ax/1.3)**2),-.13))[...,None]*(1+.03*n3(pos,3,31))[...,None]
            w=(lips*P['lip_amt'])[...,None];c=c*(1-w)+lc*w;H+=lips*(.55*st)
            mc=np.exp(-((y+3.38)/.10)**2)*(ax<2.75)*(z>7);c*=1-.45*cv2.GaussianBlur((mc*lips).astype('f4'),(0,0),2*q)[...,None]
            # ---- lid line and crease
            for e in(range(36,42),range(42,48)):
                L=up([i68[j] for j in e]);a=np.zeros((S,S),'f4');cs=CubicSpline(np.arange(7),np.vstack([L,L[:1]]),bc_type='periodic');C=cs(np.linspace(0,3,60));C=np.round(C*8).astype(int);cv2.polylines(a,[C],False,1.,max(1,int(7*q)),cv2.LINE_AA,3);a=cv2.GaussianBlur(a,(0,0),2.6*q);c*=1-(.62*P['lash']*np.clip(a*1.5,0,1))[...,None]
                C=np.round(cs(np.linspace(3,6,60))*8).astype(int);a=np.zeros((S,S),'f4');cv2.polylines(a,[C],False,1.,max(1,int(4*q)),cv2.LINE_AA,3);c*=1-(.28*P['lash']*cv2.GaussianBlur(a,(0,0),2*q))[...,None]
            # ---- brows: single hairs. centre line and half thickness by |x| in mean-head cm
            f_=(v[:6706,2]>6.5)&(np.abs(v[:6706,0])<7.2)&(v[:6706,1]>4.2)&(v[:6706,1]<9);fu=LinearNDInterpolator(v[:6706][f_][:,:2],B['vu'][:6706][f_])
            X0,X1=1.12,1.12+4.55*P['brow_len'];K=[X0,X0+.9,X0+2.4,X0+3.5,X1];yc=np.array([5.62,5.78,6.08,6.02,5.42])+P['brow_dy']+P['brow_arch']*np.array([0,.05,.25,.3,-.05]);hw=np.array([.25,.37,.37,.27,.07])*P['brow_thick']
            from scipy.interpolate import PchipInterpolator as PI;fy,fw=PI(K,yc),PI(K,hw);r=np.random.RandomState(P['seed']+3);SS_=2;a=np.zeros((S,S),'f4');bc=bgr(P['brow_col'])
            shade=np.where((ax>X0-.3)&(ax<X1+.2)&(z>6)&(y>4)&(y<8),1,0)*np.exp(-np.abs((y-fy(np.clip(ax,X0,X1)))/(fw(np.clip(ax,X0,X1))*1.0+.03))**3)*ss(X0-.2,X0+1.3,ax)*ss(X1+.1,X1-.5,ax)
            shade=cv2.GaussianBlur(shade.astype('f4'),(0,0),5*q);w=(np.clip(.42*P['brow_dens']*shade,0,.85))[...,None];c=c*(1-w)+bc*w
            for sg in(-1,1):
                for i in range(int(P['brow_n']*P['brow_dens'])):
                    s=r.rand()**.92
                    if s<.2 and r.rand()>.35+3.2*s:continue
                    xx=X0+(X1-X0)*s-.05+r.randn()*.09;d=r.uniform(-1,1);hwx=fw(np.clip(xx,X0,X1));yy=fy(np.clip(xx,X0,X1))+d*hwx*.95-.05
                    inner=1-ss(0,.22,s);an=np.radians((62+r.randn()*12)*inner+(1-inner)*(26-30*s)+(-d)*(1-inner)*26+r.randn()*8);ln=r.uniform(.38,.62)*(1-.35*s)*(.75+.25*P['brow_thick']);cu=-r.uniform(.2,.6)*(1-.5*inner)
                    tt=np.linspace(0,1,8);A=an+cu*tt;px=xx+np.cumsum(np.cos(A))*ln/8;py=yy+np.cumsum(np.sin(A))*ln/8;uvp=fu(np.c_[sg*px,py])
                    if np.isnan(uvp).any():continue
                    U=np.round(np.c_[uvp[:,0]*S,(1-uvp[:,1])*S]*16).astype(int);b=r.uniform(.4,.95)*(.6+.4*ss(0,.25,s))
                    for j in range(7):cv2.line(a,tuple(U[j]),tuple(U[j+1]),float(b),2 if (j<4 and q>=1) else 1,cv2.LINE_AA,4)
            a=np.clip(a,0,1);c=c*(1-a[...,None]*.9)+bc*a[...,None]*.9;H+=.7*a
            # ---- moles and freckles
            r=np.random.RandomState(P['seed']+5);fc=bgr(P['freckle_col']);a=np.zeros((S,S),'f4')
            for i in range(int(P['freckles']*420)):
                sgn=r.choice([-1,1]);fx=sgn*np.abs(r.normal(2.9,1.7));fy_=r.normal(.6,1.1);d2=(x-fx)**2+(y-fy_)**2;j=np.unravel_index(np.argmin(np.where(z>5,d2,99)[::4,::4]),(S//4,S//4));cv2.circle(a,(j[1]*4+r.randint(4),j[0]*4+r.randint(4)),r.randint(2,5),float(r.uniform(.2,.6)),-1,cv2.LINE_AA)
            for mx,my,mr in P['moles']:a=np.maximum(a,(.8*ss(mr*1.5,mr*.6,np.sqrt((x-mx)**2+(y-my)**2))*(z>4)).astype('f4'))
            a=cv2.GaussianBlur(a,(0,0),1.3*q)[...,None];c=c*(1-a)+fc*a
            # ---- faint forehead and under-eye lines
            for yy,am in((8.0,.5),(8.9,.4)):H-=P['lines']*am*np.exp(-((y-yy-.12*n3(pos,.6,int(yy*10))-.012*x*x*-1)/.05)**2)*(z>6)*ss(4.6,3,ax)
        # ---- ambient occlusion, tinted warm
        o=t['at'](ao_v).astype('f4');o=np.clip(1-P['ao']*1.25*(1-np.clip(o/.86,0,1)),.15,1)[...,None];c*=o**np.array([1.25,1.2,.85],'f4')
        c=_ext(np.clip(c,0,255).astype('f4'),ok);H=_ext(H.astype('f4'),ok);res[name]=c
        if name=='back':
            c=np.ascontiguousarray(c)
            for a_,b_,col in((11248,13293,(24,22,52)),(13294,14061,(70,78,130))):       # mouth lining, eye sockets
                for tq in D['T'][(D['F'][:,0]>=a_)&(D['F'][:,0]<=b_)]:
                    u=D['vt'][tq[tq>=0]]
                    if u[:,0].min()>=1:w=((u-[1,0])*[S,-S]+[0,S]).astype(np.int32);cv2.fillPoly(c,[w],col);cv2.polylines(c,[w],True,col,int(9*q)+1)
        cv2.imwrite(f'{out}/{name}.png',np.clip(c,0,255));_nrm(H.astype('f4'),f'{out}/{name}_n.png',.42)
    np.save(f'{out}/tone.npy',tone);eye_tex(f'{out}/eye.png',P['iris'],P['iris_rim']);lash_tex(f'{out}/lash.png');return res
if __name__=='__main__':
    out=sys.argv[1];H=np.load(HERE+'/head.npz');kw={};key='neutral'
    for a in sys.argv[2:]:
        if '=' in a:k,x=a.split('=',1);kw[k]=ast.literal_eval(x)
        else:key=a
    skin(out,H[key],ao_v=H['ao'] if 'ao' in H else None,**kw)
