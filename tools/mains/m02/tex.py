exec(open('base.py').read())
import cv2
from ras import raster,tris
from armuv import *
from marks import *
HD=os.environ.get('HD','../emilio_head/');rng=np.random.RandomState(3)
def nrm(h,k,path=None):
    gx=cv2.Sobel(h,5,1,0,ksize=3)*k;gy=cv2.Sobel(h,5,0,1,ksize=3)*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);n=(n*127.5+127.5)[...,::-1]
    if path:cv2.imwrite(path,n)
    return n
def blur(a,s):return cv2.GaussianBlur(a,(0,0),s)
def fn(sh,s,R=rng):n=blur(R.randn(*sh).astype('f4'),s);return n/n.std()
INK=np.array([20,17,19.])
def ink(c,m):
    # slightly worn ink: skin grain shows through at the thin spots
    w=np.clip(.965-.05*np.clip(fn(m.shape,1.2),0,3)-.05*np.clip(fn(m.shape,9),0,3),0,1);a=(m*w)[...,None];return c*(1-a)+INK*a
EM=np.array([22,46,255.])      # bgr ember
# ---------------- head
D=np.load('ict.npz');T,fi=tris(D['F']);TT,_=tris(D['T']);mt=D['mat'][fi]
fc=cv2.imread(HD+'face.png').astype('f4');bc=cv2.imread(HD+'back.png').astype('f4')
hz=np.load(HD+'head.npz');NV=hz[[k for k in('neutral','v','V','verts') if k in hz.files][0]] if any(k in hz.files for k in('neutral','v','V','verts')) else D['v'];NV=NV.astype(float)
tone=np.load(HD+'tone.npy').ravel()[:3] if os.path.exists(HD+'tone.npy') else np.median(fc[int(.45*len(fc)):int(.6*len(fc)),int(.3*len(fc)):int(.7*len(fc))].reshape(-1,3),0);print('tone bgr',tone)
B=lambda x,y,th,L,w,c=0,b=3,s=0:dict(p=(x,y),th=th,L=L,w=w,curve=c,barbs=b,seed=s)
#  x = cm round the head (his left +), y = cm up; ICT units
HB=[B(7.4,-13.,98,14.0,1.5,52,4,1),B(9.4,-6.0,122,9.6,1.05,44,3,2),B(4.6,-11.6,104,7.0,.85,20,3,3),B(11.6,-1.2,92,9.6,.95,52,3,4),
    B(9.4,6.4,166,7.2,.72,26,3,21),B(4.4,11.6,-112,4.6,.70,-24,2,22),
    B(-7.6,-12.6,80,13.0,1.35,-40,4,14),B(-10.2,-3.8,48,8.6,1.0,-34,3,7),B(-11.6,3.2,-4,7.4,.9,-24,3,6),B(-6.2,12.2,-84,8.6,1.0,24,3,5),B(-9.6,8.6,-20,5.6,.7,16,2,23),
    B(-2.3,-10.9,74,5.4,.85,-16,3,24),B(1.5,-10.7,104,4.4,.7,14,2,25),
    B(-5.2,-19.0,96,8.0,1.1,-18,3,8),B(-8.6,-18.5,92,8.5,.9,-12,3,9),B(3.0,-19,84,6.0,.9,18,2,10),B(12.5,-18.5,95,9.5,1.1,10,3,11),B(17,-18,95,9,1.1,-10,3,12),B(-14,-18,88,9,1.1,10,3,13)]
cx,cy,pc=26.,22.,40.
cw,ch=int(52*pc),int(44*pc);topx=lambda q:np.c_[(q[:,0]+cx)*pc,(16-q[:,1])*pc]
hm,he=draw(cw,ch,topx,HB,0,2)
for k,im,off,name in((0,fc,0,'face'),(1,bc,1,'back')):
    S=len(im);f=mt==k;uv=D['vt'][TT[f]]-[off,0];n=f.sum();_,K,Bc=raster(np.c_[uv.reshape(-1,2)*[S,-S]+[0,S],np.zeros(n*3)],np.arange(n*3).reshape(-1,3),S,S,0)
    pos=(NV[T[f][K]]*Bc[...,None]).sum(2);tf_=T[f];skin_=(K>=0)&(tf_.max(1)[K]<11248)&~((tf_.min(1)[K]>=6706)&(tf_.max(1)[K]<=7440));X=np.arctan2(pos[...,0],pos[...,2]+1.5)*9.;P=topx(np.c_[X.ravel(),pos[...,1].ravel()]).astype('f4')
    m=cv2.remap(hm,P[:,0].reshape(S,S),P[:,1].reshape(S,S),1)*skin_;e=cv2.remap(he,P[:,0].reshape(S,S),P[:,1].reshape(S,S),1)*skin_
    if k==0:                                                                    # keep lips, eyes and nostrils clean
        x,y=np.abs(pos[...,0]),pos[...,1];kp=1-np.clip(1.6-np.hypot(x/3.2,(y+2.6)/1.5),0,1);kp*=1-np.clip(3*(1.15-np.hypot((x-3.1)/2.0,(y-3.6)/1.15)),0,1);m*=kp;e*=kp
    if k==0:
        x,y,z=np.abs(pos[...,0]),pos[...,1],pos[...,2];ln=np.exp(-((x-.55-.10*(y-5.2))/.10)**2)*np.exp(-((y-5.5)/.85)**2)*(z>6);so=np.exp(-((x-3.1)/2.0)**2-((y-3.9)/1.25)**2)*(z>5);im=im*(1-.38*ln[...,None]*np.array([1,.9,.7]))*(1-.30*so[...,None]*np.array([1,.95,.85]))
    im=ink(im,m);from scipy.ndimage import distance_transform_edt as edt;ix=edt(cv2.erode((K>=0).astype('u1'),np.ones((3,3)))==0,return_distances=False,return_indices=True);im=im[ix[0],ix[1]];e=e[ix[0],ix[1]];nmp=cv2.imread(HD+name+'_n.png');nmp=nmp[ix[0],ix[1]] if nmp is not None and len(nmp)==S else nmp;NMP=globals().setdefault('NMP',{});NMP[name]=nmp
    cv2.imwrite(f'tex/{name}.png',np.clip(im,0,255));cv2.imwrite(f'tex/{name}_e.png',cv2.resize(e[...,None]*EM,(1024,1024),interpolation=cv2.INTER_AREA))
    print(name,'ink cover',m.mean().round(3))
for a in('face_n','back_n','eye','lash'):
    if a[:4] in NMP and NMP[a[:4]] is not None:cv2.imwrite(f'tex/{a}.png',NMP[a[:4]])
    elif os.path.exists(HD+a+'.png'):cv2.imwrite(f'tex/{a}.png',cv2.imread(HD+a+'.png',-1))
l=cv2.imread('tex/lash.png',-1);l[...,3]=cv2.erode(l[...,3],np.ones((1,3)));l[...,:3]=(16,18,22);cv2.imwrite('tex/lash.png',l)
# red-brown iris with a faint glow
e=cv2.imread('tex/eye.png').astype('f4');E=len(e);yy,xx=np.mgrid[:E,:E];rr=np.hypot(xx-E/2+.5,yy-E/2+.5)/(E/2);w=np.clip((.42-rr)/.06,0,1)*np.clip((rr-.15)/.03,0,1);g=e.mean(2)/max(1,e[w>.5].mean());red=np.dstack([18*g,20*g,120*g]);e=e*(1-.85*w[...,None])+red*.85*w[...,None];cv2.imwrite('tex/eye.png',np.clip(e,0,255));cv2.imwrite('tex/eye_e.png',cv2.resize((w*g*.30)[...,None]*EM,(256,256)))
# ---------------- arms + hands atlas (2048): four arm panels on top, the hand crop below
S=2048;A=np.zeros((S,S,3),'f4');hgt=np.zeros((S,S),'f4');AE=np.zeros((S,S,3),'f4')
PW,PH=512,1024;PI,PAD=440,36;Ln=S1A-S0A;C_=.32                       # C_: nominal girth in metres
# blades live in metres: x = girth, y = -distance from the shoulder
def shoulder(R,k):
    o=[]
    for i,(u,L,w) in enumerate(((.18,.13,.011),(.31,.21,.015),(.44,.33,.019),(.57,.24,.016),(.70,.30,.017),(.84,.15,.012))):
        o.append(B(u*C_+R.uniform(-.008,.008),.045,-90+R.uniform(-9,9),L*R.uniform(.85,1.15)+.045,w*1.35,R.uniform(-26,26),3 if L>.2 else 2,k*20+i));o[-1]['point']=0
    return o
def fore(R,k,Lw):
    o=[]
    for i,(u,L,w) in enumerate(((.05,.13,.010),(.24,.20,.013),(.42,.15,.012),(.58,.24,.015),(.77,.17,.012))):
        o.append(B(u*C_*.8+.1*C_+R.uniform(-.008,.008),-(Lw+.004),90+R.uniform(-10,10),L*R.uniform(.95,1.3),w*1.35,R.uniform(-30,30),3,k*20+10+i))
    return o
Lw=np.linalg.norm(RT('lowerarm_l')-RT('upperarm_l'))+np.linalg.norm(RT('hand_l')-RT('lowerarm_l'));print('arm length',Lw)
hv_,hu_=np.mgrid[:PH,:PW];s_=S0A+(hv_+.5)/PH*Ln;u_=(hu_+.5-PAD)/PI
def base_skin(sh,R):
    c=np.ones((*sh,3),'f4')*tone;lum=1+.016*fn(sh,40,R)+.012*fn(sh,14,R)+.02*(blur(R.randn(*sh).astype('f4'),1)*3);red=.008*fn(sh,28,R)+.007*fn(sh,7,R)
    c*=lum[...,None];c[...,2]*=1+red*.7;c[...,1]*=1-red*.5;c[...,0]*=1-red*.6
    f=np.clip(fn(sh,1.5,R)-2.55,0,1)*np.clip(.5+fn(sh,60,R)*.6,0,1);c*=1-(f[...,None]*np.array([.42,.32,.18]));return c
def veins(sh,R,n=6):
    v=np.zeros(sh,'f4')
    for i in range(n):
        x=R.uniform(.15,.85)*sh[1];y=sh[0]*.93;p=[]
        for k in range(60):p.append((x,y));y-=sh[0]*.0085;x+=R.randn()*2.2+np.sin(k/9+i)*1.4
        cv2.polylines(v,[np.array(p).astype(np.int32)],False,float(R.uniform(.5,1)),int(R.randint(4,8)),cv2.LINE_AA)
    return blur(v,2.6)
for k in range(4):
    R=np.random.RandomState(50+k);c=base_skin((PH,PW),R);v=veins((PH,PW),R)
    c*=1-(v*.055)[...,None]*np.array([.2,.7,1.])
    el=np.exp(-((s_-np.linalg.norm(RT('lowerarm_l')-RT('upperarm_l')))/.03)**2)*np.exp(-((((u_-.62)+.5)%1-.5)/.12)**2);c*=1-el[...,None]*np.array([.20,.15,.06])
    c*=(1+.05*np.cos((u_-.5)*2*np.pi)*-1)[...,None]                             # outer side a touch browner
    tp=lambda q:np.c_[q[:,0]/C_*PI+PAD,(-q[:,1]-S0A)/Ln*PH]
    m,e=draw(PW,PH,tp,shoulder(R,k)+fore(R,k,Lw),C_,3)
    # torn chips floating past the longest shards
    c=c*(1-np.clip((s_-(Lw-.045))/.04,0,1)[...,None])+tone*(1+.02*fn((PH,PW),1.,R)[...,None])*np.clip((s_-(Lw-.045))/.04,0,1)[...,None]
    pw=lambda a:np.concatenate([a[:,PI:PI+PAD],a[:,PAD:PAD+PI],a[:,PAD:PAD+PW-PI-PAD]],1);sm_=np.clip((np.arange(PW)-(PI+PAD-60))/60,0,1)[None,:,None];c2=np.roll(c,PI,1);c=c*(1-sm_)+c2*sm_;c=pw(c);m=pw(m);e=pw(e)
    c=ink(c,m);A[:PH,k*PW:(k+1)*PW]=c;AE[:PH,k*PW:(k+1)*PW]=e[...,None]*EM;hgt[:PH,k*PW:(k+1)*PW]=v*2.2+fn((PH,PW),1.1,R)*.16+fn((PH,PW),5,R)*.12
src=cv2.imread('packs/system/skins/young_caucasian_male/young_lightskinned_male_diffuse.png').astype('f4');h=src[int(.79*2048):,int(.34*2048):int(.76*2048)];h=cv2.resize(h,(2048,1024),interpolation=cv2.INTER_CUBIC)
med=np.median(h.reshape(-1,3),0);h=h/med*tone;lum=h.mean(2);hgt[1024:]=np.clip(lum-blur(lum,9),-14,14)*.10+fn((1024,2048),1.1)*.14
# marks on the back of the hand, in hand-local coordinates
hw=WM[:,[bi[b] for b in BN if b.startswith(('hand','thumb','index','middle','ring','pinky'))]].sum(1);pl=np.zeros((1024,2048),'f4');NB=nm(V,[F[i] for i in bf])
hmsk=np.zeros((1024,2048),'f4');hem=hmsk.copy();fade=hmsk.copy()
HB2=[B(-.022,-.055,84,.115,.0085,14,3,201),B(.002,-.06,92,.145,.0105,-10,3,202),B(.026,-.055,97,.110,.0085,-18,3,203)]
hc,hce=draw(1200,1600,lambda q:np.c_[q[:,0]*6000+600,1200-q[:,1]*6000],HB2,0,1,1.6)
def dwr(i,s):
    a,b=RT('lowerarm_'+s),RT('hand_'+s);return ((V[i]-a)@(b-a))/((b-a)@(b-a))
for sd,s in((1,'l'),(-1,'r')):
    fs=[i for i in bf if all(hw[j]>.3 and V[j,0]*sd>0 for j in F[i])];tr=[];tu=[]
    for i in fs:
        q,t=F[i],handcrop(Tt[FT[i]])
        for a in range(1,len(q)-1):tr.append([q[0],q[a],q[a+1]]);tu.append(t[[0,a,a+1]])
    tr=np.array(tr);tu=np.array(tu);n=len(tr);_,K,Bc=raster(np.c_[tu.reshape(-1,2)*[2048,-1024]+[0,1024],np.zeros(n*3)],np.arange(n*3).reshape(-1,3),2048,1024,0);ok=K>=0
    pos=(V[tr[K]]*Bc[...,None]).sum(2);nn=(NB[tr[K]]*Bc[...,None]).sum(2)
    wr=RT('hand_'+s);mid=RT('middle_01_'+s);ax=mid-wr;ax/=np.linalg.norm(ax);kn=RT('index_01_'+s)-RT('pinky_01_'+s);kn-=(kn@ax)*ax;kn/=np.linalg.norm(kn);bk=np.cross(ax,kn);bk*=np.sign(bk[1])
    X=((pos-wr)@kn);Y=((pos-wr)@ax);w=np.clip((nn@bk-.05)/.3,0,1)*ok
    P=((X*6000+600).astype('f4'),(1200-Y*6000).astype('f4'));hmsk=np.maximum(hmsk,cv2.remap(hc,*P,1)*w);hem=np.maximum(hem,cv2.remap(hce,*P,1)*w)
    fade=np.maximum(fade,np.clip((.030-Y)/.035,0,1)*ok);pl=np.maximum(pl,ok*1.)
fade=np.maximum(blur(fade,6),1-cv2.erode(pl,np.ones((3,3))))[...,None];h=h*(1-fade)+tone*(1+.02*fn((1024,2048),1.)[...,None])*fade
A[1024:]=ink(h,hmsk);AE[1024:]=hem[...,None]*EM
cv2.imwrite('tex/skin.png',np.clip(A,0,255));cv2.imwrite('tex/skin_e.png',cv2.resize(AE,(1024,1024),interpolation=cv2.INTER_AREA));nrm(hgt,.16,'tex/skin_n.png')
# ---------------- woven cloth (tile = 512 px)
N=512;y,x=np.mgrid[:N,:N]
def tn(s,seed):
    n=np.random.RandomState(seed).randn(N,N);f=np.fft.fft2(n);k=np.fft.fftfreq(N);sx,sy=s if isinstance(s,tuple) else(s,s);z=np.fft.ifft2(f*np.exp(-(k[:,None]**2*sy*sy+k[None]**2*sx*sx)*2*np.pi**2)).real;return (z/z.std()).astype('f4')
wv=np.where((x//8+y//8)%2==0,np.abs(np.sin((x+.5)*np.pi/8)),np.abs(np.sin((y+.5)*np.pi/8))).astype('f4');slub=tn((40,1.6),1)*.5+tn((1.6,40),2)*.5
nrm(wv*.8+slub*.22,.42,'tex/weave_n.png');t=1+.05*(wv-.6)*1.6+.085*slub+.03*tn(20,3)
cv2.imwrite('tex/weave.png',np.clip(t[...,None]*200,0,255))
cv2.imwrite('tex/robe.png',np.clip(t[...,None]*np.array([46,40,104.]),0,255));cv2.imwrite('tex/black.png',np.clip((t+.05*tn(3,6))[...,None]*np.array([72,68,70.]),0,255));cv2.imwrite('tex/ivory.png',np.clip(t[...,None]*np.array([120,136,148.]),0,255))
# ---------------- trousers: left half = his left leg, right half = his right leg. u .0 = front, v top->down
W,Hh=2048,1024;R=np.random.RandomState(9);yy,xx=np.mgrid[:Hh,:W];v=yy/Hh
c=np.ones((Hh,W,3),'f4')*np.array([134,154,168.]);sl=fn((Hh,W),1.)*.0+blur(R.randn(Hh,W).astype('f4'),1)*0
hx=cv2.GaussianBlur(R.randn(Hh,W).astype('f4'),(0,0),sigmaX=24,sigmaY=.8);hy_=cv2.GaussianBlur(R.randn(Hh,W).astype('f4'),(0,0),sigmaX=.8,sigmaY=24);hx/=hx.std();hy_/=hy_.std();we=((xx//3+yy//3)%2-.5)
lum=1+.030*hx+.030*hy_+.035*we+.05*fn((Hh,W),70,R)+.03*fn((Hh,W),18,R);c*=lum[...,None];H_=.5*hx+.5*hy_+we*.9
dirt=np.clip((v-.80)/.2+.22*fn((Hh,W),22,R),0,1)**1.2*.78+np.clip(fn((Hh,W),46,R)-.75,0,1)*.42+np.clip(fn((Hh,W),12,R)-1.5,0,1)*.3;dirt=np.clip(dirt,0,.85);c=c*(1-dirt[...,None])+np.array([44,60,74.])*dirt[...,None]
seam=lambda cxs:[(cxs+o)%W for o in(0,)]
def stitch(p,q,col,w=2,on=9,off=7):
    p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);d=(q-p)/L;t=0
    while t<L:cv2.line(c,tuple(map(int,p+d*t)),tuple(map(int,p+d*min(L,t+on))),col,w,cv2.LINE_AA);t+=on+off
for leg in(0,1):
    for f_ in(.36,):                                                            # outer side seam
        X=int((leg+f_)*W/2);c[:,X-1:X+2]*=.72;H_[:,X-2:X+2]-=3;H_[:,X+3:X+12]+=1.2;stitch((X+12,0),(X+12,Hh),(120,138,150),1)
c[-26:-22]*=.75;H_[-26:-22]-=3
def patch(cx_,cy_,w,h,ang,sd):
    global H_
    R=np.random.RandomState(sd);a=np.radians(ang);k=9
    e=[(-1,-1),(1,-1),(1,1),(-1,1)];p=[]
    for i in range(4):
        s,t=np.array(e[i],float),np.array(e[(i+1)%4],float)
        for j in range(k):p.append((s+(t-s)*j/k+R.randn(2)*.035)*[w/2,h/2])
    p=np.array(p)@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+[cx_,cy_];m=np.zeros((Hh,W),'f4');cv2.fillPoly(m,[(p*16).astype(np.int32)],1.,cv2.LINE_AA,4)
    sh=blur(m,5)*(1-m);c[:]=c*(1-.35*sh[...,None]);bl=np.array([31,29,30.])*(1+.10*hx+.10*hy_+.16*we+.10*fn((Hh,W),30,R))[...,None];c[:]=c*(1-m[...,None])+bl*m[...,None]
    H_=H_+blur(m,1.5)*7;q=cv2.erode(m,np.ones((3,3)));ctr=np.array([cx_,cy_])
    P=p;n=len(P)
    for i in range(n):                                                          # rough whip stitches over the edge
        d=(P[i]-ctr);d/=np.linalg.norm(d);o=P[i]+R.randn(2)*2;a_=o-d*9;b_=o+d*8+R.randn(2)*2;cv2.line(c,tuple(map(int,a_)),tuple(map(int,b_)),(150,170,182),2,cv2.LINE_AA)
u2x=lambda leg,u:(leg+u)*W/2
patch(u2x(0,.10),560,150,170,8,1);patch(u2x(1,.16),440,170,130,-12,2);patch(u2x(1,.07),790,130,150,6,3);patch(u2x(0,.27),850,150,120,-9,4);patch(u2x(0,.55),500,150,170,10,5);patch(u2x(1,.52),700,170,150,-6,6)
for X,Y,L in((u2x(1,.12),560,60),(u2x(0,.2),240,46),(u2x(1,.45),300,50)):         # small mended tears
    cv2.line(c,(int(X),int(Y)),(int(X+L),int(Y+8)),(80,96,108),3,cv2.LINE_AA)
    for j in range(5):cv2.line(c,(int(X+j*L/5+3),int(Y-7)),(int(X+j*L/5+5),int(Y+13)),(44,42,44),2,cv2.LINE_AA)
cv2.imwrite('tex/pants.png',np.clip(c,0,255));nrm(H_.astype('f4'),.10,'tex/pants_n.png')
cv2.imwrite('t.png',np.hstack([cv2.resize(cv2.imread('tex/'+a),(700,700)) for a in('face.png','skin.png','pants.png')]))

# ---------------- hair strands (2x2 atlas, roots at the bottom) and the scalp layer, near black
A_=1024;Hh2=np.zeros((A_*2,A_*2),'f4');Cc=np.zeros((A_*2,A_*2,3),'f4');LT=np.array([50,60,70.]);DK=np.array([13,15,18.])
for tile in range(4):
    R=np.random.RandomState(tile+20);al=np.zeros((A_,A_),'f4');co=np.zeros((A_,A_,3),'f4');nl=9;lc=R.uniform(230,794,nl);lt=R.uniform(-60,60,nl);lq=R.choice([0,.15,.6],nl,p=[.55,.25,.20]);lh=R.uniform(.70,1,nl)
    for s in range(230 if tile<3 else 80):
        k=R.randint(nl);x0=512+R.uniform(-1,1)*350;tipx=lc[k]+R.randn()*40+lt[k];h=R.uniform(.75,1)*985*lh[k];bend=R.randn()*34;tt=np.linspace(0,1,40);X=x0+(tipx-x0)*tt**1.25+bend*np.sin(tt*3.1);Y=1019-tt*h;q=np.clip(R.normal(.08,.10)+lq[k],0,1.1);wd=R.uniform(1.8,4.2) if tile<3 else R.uniform(3,6)
        for i in range(39):
            if not(6<X[i]<1017 and 6<X[i+1]<1017):continue
            g=tt[i];col=(DK*(1-q)+LT*q)*(.45+.6*g**.8);w=max(1,int(round(wd*(1-g**3*.8))));p,q_=(int(X[i]*8),int(Y[i]*8)),(int(X[i+1]*8),int(Y[i+1]*8));cv2.line(al,p,q_,1.,w,cv2.LINE_AA,3);cv2.line(co,p,q_,tuple(map(float,col)),w,cv2.LINE_AA,3)
    ox,oy=(tile%2)*A_,(tile//2)*A_;Hh2[oy:oy+A_,ox:ox+A_]=al;Cc[oy:oy+A_,ox:ox+A_]=co
cc=cv2.dilate(Cc,np.ones((9,9)));Cc=np.where(Hh2[...,None]>.5,Cc,np.where(cc.sum(2,keepdims=True)>0,cc,DK*.7));cv2.imwrite('tex/hair.png',cv2.resize(np.dstack([Cc,Hh2*255]),(1024,1024),interpolation=cv2.INTER_AREA))
from scipy.ndimage import gaussian_filter;n=gaussian_filter(np.random.RandomState(8).randn(512,512),(26,1.6),mode='wrap').astype('f4');n/=n.std();m=np.clip(.42+.2*n,0,1)[...,None];cv2.imwrite('tex/cap.png',np.array([12,14,17])*(1-m)+np.array([30,34,40])*m);nrm(n,.5,'tex/cap_n.png')
from teeth import teeth_texture;teeth_texture('tex/teeth.png')
