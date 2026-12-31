import numpy as np,cv2
rng=np.random.RandomState(3)
def fill(c,a):
    # pull-push
    lv=[(c*a[...,None],a)]
    while lv[-1][0].shape[0]>2:
        x,w=lv[-1];lv.append((cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(w,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)))
    o=lv[-1][0]/(lv[-1][1]+1e-9)[...,None]
    for x,w in lv[-2::-1]:
        u=cv2.GaussianBlur(cv2.resize(o,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR),(0,0),1.5);ww=np.clip(w,0,1)[...,None];o=x/np.maximum(w,1e-6)[...,None]*ww+u*(1-ww)
    return o
F=np.load('bk_face.npz');c=F['c'];a=F['a'].astype('f4')
c=fill(c,a)
low=cv2.GaussianBlur(c,(0,0),110).mean(2);tone=np.median(c[a>.9],axis=0);print('skin tone bgr',tone)
g=(tone.mean()/low)**.75;c=c*g[...,None]
S=c.shape[0]
def pores(S,sd):
    n=rng.randn(S,S).astype('f4');n=cv2.GaussianBlur(n,(0,0),1.1)-cv2.GaussianBlur(n,(0,0),2.6);return n/n.std()
P=pores(S,1)
lum=c.mean(2);hp=(lum-cv2.GaussianBlur(lum,(0,0),6))*(1-np.clip((np.linspace(0,1,S)[:,None]-.79)/.05,0,1)).astype('f4')
c=c*(1+.018*P[...,None])
# scalp under hair
def scalp(c,h): h=cv2.GaussianBlur(np.clip(h,0,1).astype('f4'),(0,0),14)[...,None];return c*(1-.62*h)+np.array([34,46,66])*.62*h
c=scalp(c,F['hv'])
B=np.load('bk_back.npz');bc=np.ones((S,S,3),'f4')*(tone*.86);bc*=(1+.02*pores(S,2)[...,None]);nn=cv2.resize(rng.randn(24,24).astype('f4'),(S,S),interpolation=3);bc*=(1+.03*nn[...,None])
ex=.0

nk=np.median(c[int(.90*S):int(.94*S),int(.2*S):int(.8*S)].reshape(-1,3),axis=0);print('neck',nk);bc=bc/(tone*.86)*nk
yy_=np.linspace(0,1,S)[:,None,None];wn=np.clip((yy_-.715)/.06,0,1);wn=(wn*wn*(3-2*wn)).astype('f4');lc_=cv2.GaussianBlur(c,(0,0),26);c=c*(1-wn)+wn*(nk*(c/lc_)**(.7*(1-np.clip((yy_-.79)/.05,0,1)))).astype('f4')
# calm the dark red baked into the inner eye sockets and under the nose
_p=F['pos'];_x,_y,_z=np.abs(_p[...,0]),_p[...,1],_p[...,2];_g=np.exp(-((_x-1.9)/1.5)**2-((_y-4.)/1.3)**2)*(_z>3);_g=cv2.GaussianBlur(_g.astype('f4'),(0,0),10)[...,None]
_l=cv2.GaussianBlur(c,(0,0),20);_t=np.median(c[a>.9],axis=0);c=c*(1+_g*.5*(np.clip(_t/np.maximum(_l,1),1,2.2)-1))
# brows: deepen the hairs only
ps=F['pos'];x_,y_,z_=np.abs(ps[...,0]),ps[...,1],ps[...,2]
wb=cv2.GaussianBlur((np.exp(-((y_-5.3)/.95)**2)*(x_<5.8)*(x_>.7)*(z_>3)).astype('f4'),(0,0),6)
ll=cv2.GaussianBlur(c.mean(2),(0,0),2);dk=np.clip(1.02-ll/np.maximum(cv2.GaussianBlur(ll,(0,0),70),1),0,.6);c=c*(1-(wb*np.clip(dk*.55,0,.3))[...,None])
# even out blotchy red: pull the broad red/green ratio to the lit-cheek value
_l=cv2.GaussianBlur(c,(0,0),28);_rg=_l[...,2]/np.maximum(_l[...,1],1);RG=(1.50-.15*np.clip((yy_[...,0]-.72)/.06,0,1)).astype('f4');_k=np.clip(RG/np.maximum(_rg,RG),.6,1);_lip=np.exp(-(_x/3.)**2-((_y+2.4)/1.1)**2)*(_z>5);_k=1-(1-_k)*(1-.85*_lip);c[...,2]*=_k**.8;c[...,1]*=_k**-.2
bc[...,2]*=np.clip(1.35*np.median(bc[...,1])/np.median(bc[...,2]),.6,1)
SK=np.array([.90,.90,.92]);c=c*SK;bc=bc*SK;tone=tone*SK
# stubble fade below the nape line
pb=B['pos'];rgn=np.random.RandomState(5);st=cv2.GaussianBlur(rgn.randn(S,S).astype('f4'),(0,0),1.5);st/=st.std();wob=cv2.GaussianBlur(rgn.randn(S//8,S//8).astype('f4'),(0,0),6);wob=cv2.resize(wob/wob.std(),(S,S))
fd=B['ok']*np.clip((pb[...,1]+6.6+.35*wob)/2.4,0,1)*(pb[...,2]<1.5);fd=(fd*fd*np.clip(.62+.3*st,0,1)).astype('f4')[...,None];bc=bc*(1-fd)+np.array([30,42,60])*fd
# mouth lining / eye sockets sit in the back tile
D=np.load('ict.npz')
def isl(im,a,b,col):
    f=np.where((D['F'][:,0]>=a)&(D['F'][:,0]<=b))[0]
    for q in D['T'][f]:
        u=D['vt'][q[q>=0]];
        if u[:,0].min()>=1:cv2.fillPoly(im,[((u-[1,0])*[S,-S]+[0,S]).astype(np.int32)],col);cv2.polylines(im,[((u-[1,0])*[S,-S]+[0,S]).astype(np.int32)],True,col,9)
bc=np.ascontiguousarray(bc.astype('f4'));isl(bc,11248,13293,(22,20,48));isl(bc,13294,14061,(70,78,130))
cv2.imwrite('tex/face.png',np.clip(c,0,255))
cv2.imwrite('tex/back.png',np.clip(bc,0,255));np.save('tone.npy',tone)
def nrm(h,k,path,sz=None):
    gx=cv2.Sobel(h,5,1,0,ksize=3)*k;gy=cv2.Sobel(h,5,0,1,ksize=3)*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);n=(n*127.5+127.5)[...,::-1]
    if sz:n=cv2.resize(n,(sz,sz),interpolation=cv2.INTER_AREA)
    cv2.imwrite(path,n)
nrm(P*.03+np.clip(hp,-14,14)*.012,1.,'tex/face_n.png')
# roughness: lips/nose/forehead a bit shinier
r=np.full((S,S),.56,'f4')+.04*P*.5;lips=np.clip((c[...,2]/(c[...,1]+1)-1.75)*4,0,1);r-=.0*lips
o=np.zeros((S,S,3),'f4');o[...,1]=np.clip(r,.3,.9)*255;cv2.imwrite('tex/face_r.png',cv2.resize(o,(1024,1024)))
# fabric: fleece knit, tileable
N=512;y,x=np.mgrid[:N,:N]
def tn(s,seed):
    n=np.random.RandomState(seed).randn(N,N);f=np.fft.fft2(n);k=np.fft.fftfreq(N);q=np.exp(-(k[:,None]**2+k[None]**2)*2*(np.pi*s)**2);z=np.fft.ifft2(f*q).real;return (z/z.std()).astype('f4')
kn=np.sin(x*2*np.pi/8)*.5+np.abs(np.sin((y+4*(x//8%2))*np.pi/8))*.6
nrm((kn*.6+tn(1.2,1)*.25+tn(6,2)*.08).astype('f4'),.35,'tex/knit_n.png')
al=27+tn(1.,3)*1.6+tn(14,4)*.8;cv2.imwrite('tex/knit.png',np.clip(np.dstack([al*1.08,al,al*.99]),0,255))
rb=np.abs(np.sin(x*np.pi/16));nrm((rb*2.6+tn(1.2,5)*.2).astype('f4'),.4,'tex/rib_n.png')
# eye texture (disc uv unknown -> generated by angle in build)
E=512;yy,xx=np.mgrid[:E,:E];q=(xx-255.5)/255.5+1j*(yy-255.5)/255.5;rr=np.abs(q);th=np.angle(q)
# r=1 -> 60deg from the pupil axis; iris radius .43, pupil .16
fib=sum(np.sin(th*k+p)*w for k,p,w in((37,1,.4),(61,2,.35),(93,.3,.3),(141,4,.3)))
ir=np.dstack([62+10*fib,59+10*fib,51+10*fib]);ir*=(.72+.55*np.exp(-((rr-.26)/.07)**2))[...,None]
sc=np.dstack([196-30*rr,202-34*rr,214-26*rr])
sm=lambda e0,e1,t:np.clip((t-e0)/(e1-e0),0,1)**2*(3-2*np.clip((t-e0)/(e1-e0),0,1))
t=sm(.39,.45,rr)[...,None];e=ir*(1-sm(.33,.43,rr)[...,None]*.75)*(1-t)+sc*t;e*=sm(.14,.175,rr)[...,None]
vein=np.clip(cv2.GaussianBlur(np.random.RandomState(1).randn(E,E),(0,0),3)*8-1.2,0,1)*sm(.6,1,rr);e[...,:2]*=(1-.25*vein)[...,None]
e*=(1-.5*sm(.18,.95,-(yy-255.5)/255.5*1.25+.12))[...,None]
cv2.imwrite('tex/eye.png',np.clip(e,0,255))
# straight strand atlas 2x2, roots at bottom
A=1024;H=np.zeros((A*2,A*2),'f4');C=np.zeros((A*2,A*2,3),'f4')
LT=np.array([118,170,220.]);DK=np.array([28,43,68.])
for tile in range(4):
    R=np.random.RandomState(tile+20);al=np.zeros((A,A),'f4');co=np.zeros((A,A,3),'f4')
    nl=17;lc=R.uniform(180,844,nl);lt=R.uniform(-70,70,nl);lq=R.choice([0,.12,.75],nl,p=[.55,.15,.30]);lh=R.uniform(.62,1,nl)
    for s in range(230 if tile<3 else 48):
        k=R.randint(nl);x0=512+R.uniform(-1,1)*350;tipx=lc[k]+R.randn()*85+lt[k];h=R.uniform(.7,1)*985*lh[k]
        bend=R.randn()*38;tt=np.linspace(0,1,40);X=x0+(tipx-x0)*tt**1.25+bend*np.sin(tt*3.1);Y=1019-tt*h
        q=np.clip(R.normal(.08,.10)+lq[k],0,1.15);wd=R.uniform(1.8,4.2) if tile<3 else R.uniform(2.6,5.5)
        for i in range(39):
            if not(6<X[i]<1017 and 6<X[i+1]<1017):continue
            g=tt[i];col=(DK*(1-q)+LT*q)*(.24+.60*g**.8);w=max(1,int(round(wd*(1-g**3*.8))))
            p,q_=(int(X[i]*8),int(Y[i]*8)),(int(X[i+1]*8),int(Y[i+1]*8))
            cv2.line(al,p,q_,1.,w,cv2.LINE_AA,3);cv2.line(co,p,q_,tuple(map(float,col)),w,cv2.LINE_AA,3)
    ox,oy=(tile%2)*A,(tile//2)*A;H[oy:oy+A,ox:ox+A]=al;C[oy:oy+A,ox:ox+A]=co
cc=cv2.dilate(C,np.ones((9,9)));C=np.where(H[...,None]>.5,C,np.where(cc.sum(2,keepdims=True)>0,cc,DK*.7))
cv2.imwrite('tex/hair.png',cv2.resize(np.dstack([C,H*255]),(1024,1024),interpolation=cv2.INTER_AREA))
# teeth: u = depth into the mouth, v = height along tooth
from teeth import teeth_texture;teeth_texture('tex/teeth.png')
# cap texture
from scipy.ndimage import gaussian_filter;n=gaussian_filter(np.random.RandomState(8).randn(512,512),(26,1.6),mode='wrap').astype('f4');n/=n.std();m=np.clip(.42+.2*n,0,1)[...,None];cv2.imwrite('tex/cap.png',np.array([22,32,48])*(1-m)+np.array([60,88,118])*m);nrm(n,.8,'tex/cap_n.png')
# hands crop, matched to face tone
s=cv2.imread('packs/system/skins/young_caucasian_male/young_lightskinned_male_diffuse.png').astype('f4');np.save('hs.npy',s.shape)
s=cv2.resize(s[int(.79*2048):,int(.34*2048):int(.76*2048)],(1024,512));k=tone/np.median(s.reshape(-1,3),axis=0);cv2.imwrite('tex/hand.png',np.clip(s*k*1.02,0,255))
# shoes: black/white recolour
s=cv2.imread('packs/shoes02/clothes/culturalibre_sneakers/sneaker_brown_diffuse.PNG').astype('f4');hsv=cv2.cvtColor(s.astype('u1'),cv2.COLOR_BGR2HSV);col=hsv[...,1]>70;gr=s.mean(2);s[col]=((gr*.62+14)[...,None]*np.array([1.35,.86,.55]))[col];cv2.imwrite('tex/shoe.png',s)
s=cv2.imread('packs/pants01/clothes/cortu_cargo_pants/cargo_pants_diff.png').astype('f4');gr=s.mean(2,keepdims=True);s=np.clip(gr*2.6+18,0,190)*np.array([.60,.76,.90]);cv2.imwrite('tex/pants.png',cv2.resize(np.clip(s*1.15,0,255),(1024,1024)))
cv2.imwrite('tex/pants_n.png',cv2.resize(cv2.imread('packs/pants01/clothes/cortu_cargo_pants/cargo_pants_norm.png'),(1024,1024)))
