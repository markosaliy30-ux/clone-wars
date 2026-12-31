import numpy as np,cv2
from cfg import *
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
good=a*(c.mean(2)>.62*np.median(c[a>.9].mean(1)))        # no brows, lips, shadow in the fill
tone=np.median(c[good>.9],axis=0);print('skin tone bgr',tone)
gb=cv2.GaussianBlur(good,(0,0),160)[...,None]+.02;field=(cv2.GaussianBlur(c*good[...,None],(0,0),160)+.02*tone)/gb
gb=cv2.GaussianBlur(good,(0,0),75)[...,None]+1e-4;lw=(cv2.GaussianBlur(c*good[...,None],(0,0),75)+1e-4*tone)/gb
near=fill(c,good)
c=c*(field/lw)**.72;near=near*(field/lw)**.72
cl=cv2.morphologyEx((a>.5).astype('u1'),cv2.MORPH_CLOSE,np.ones((111,111)))
out_=cv2.GaussianBlur(cv2.erode(cl.astype('f4'),np.ones((61,61))),(0,0),22)[...,None]
inn=cv2.GaussianBlur(cv2.erode((a>.9).astype('f4'),np.ones((5,5))),(0,0),4)[...,None]
c=(c*inn+near*(1-inn));c=c*out_+field*(1-out_)

# --- eyes, brows, lips: work by position on the neutral head
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree as KD
v0_=np.load('ict.npz')['v'].astype(float);pv_=F['pv'];okm=F['ok']>0
i68e=[3742,3751,3756,3721,3725,3732],[5708]
import re as _re
i68=eval(_re.search(r'i68=(\[.*?\])',open('fit.py').read()).group(1))
dl=np.full(c.shape[:2],9.,'f4');dlo=dl.copy();ed_=dl.copy();dyb=dl.copy()
for k0 in(36,42):
    q=v0_[i68[k0:k0+6]];up=q[[0,1,2,3]];lo=q[[3,4,5,0]];ce=q.mean(0)
    near_=okm&(np.linalg.norm(pv_-ce,axis=2)<4)
    for P4,o in((up,dl),(lo,dlo)):
        s4=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P4,axis=0),axis=1))];cv_=CubicSpline(s4,P4)(np.linspace(0,s4[-1],80));o[near_]=np.minimum(o[near_],KD(cv_).query(pv_[near_])[0])
    e_=np.hypot((pv_[...,0]-ce[0])/2.4,(pv_[...,1]-ce[1]-.25)/1.45);ed_[near_]=np.minimum(ed_[near_],e_[near_])
sm_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
em=1-sm_(.75,1.1,ed_)                                   # lid area, brows excluded
lu=c.mean(2);dark=em*(lu<.80*tone.mean());dark=cv2.dilate(dark.astype('f4'),np.ones((13,13)))
cl_=fill(c.astype('f4'),np.clip(1-dark,0,1).astype('f4'));k=(cv2.GaussianBlur(dark,(0,0),5)*em)[...,None];c=c*(1-k)+cl_*k
c=c*(1-em[...,None]*.6)+cv2.GaussianBlur(c.astype('f4'),(0,0),9)*em[...,None]*.6
# hair shadow on the outer cheek is light, not skin: lift it back to the local tone
wd=cv2.GaussianBlur(c.astype('f4'),(0,0),8);ck_=cv2.GaussianBlur((okm&(np.abs(pv_[...,0])>4.2)&(pv_[...,1]<2.4)&(pv_[...,1]>-9)).astype('f4'),(0,0),14);gl_=np.clip(field.mean(2)*np.array(SKG).mean()/wd.mean(2),1,1.6)
c=c*(1+(gl_-1)*.9*ck_)[...,None]
# colour balance: red only where the lips are
lab=cv2.cvtColor(np.clip(c/255,0,1).astype('f4'),cv2.COLOR_BGR2Lab);ta,tb=[np.median(lab[...,i][good>.9]) for i in(1,2)]
mc=v0_[i68[48:60]].mean(0);mm_=(np.hypot((pv_[...,0]-mc[0])/4.4,(pv_[...,1]-mc[1])/2.6)<1)&(pv_[...,2]>4)&okm
lip=cv2.GaussianBlur((mm_*sm_(4,10,lab[...,1]-ta)).astype('f4'),(0,0),3)
A_=lab[...,1];lim=ta+1.5;soft=np.where(A_>lim,lim+(A_-lim)*.2,A_);soft=soft-em*3.;lab[...,1]=soft*(1-lip)+(A_*1.0+LIP[0])*lip
B_=lab[...,2];lab[...,2]=(tb+(B_-tb)*.5+em*2)*(1-lip)+(B_+LIP[1])*lip;lab[...,0]+=lip*LIP[2]
c=np.clip(cv2.cvtColor(lab,cv2.COLOR_Lab2BGR)*255,0,255)
# brows a touch stronger, following their own hairs
dk=mm_*(1-np.clip(c.mean(2)/(.42*tone.mean()),0,1));c=c+(cv2.GaussianBlur(dk.astype('f4'),(0,0),2)*70)[...,None]*np.array([.75,.8,1.2])
bl=cv2.GaussianBlur(c.astype('f4'),(0,0),30);br=(okm&(pv_[...,1]>4.3)&(pv_[...,1]<7.4)&(np.abs(pv_[...,0])<6.6)&(np.abs(pv_[...,0])>.9)&(ed_>.95)).astype('f4');br=cv2.GaussianBlur(br,(0,0),6)
rt=np.clip(c.mean(2)/bl.mean(2),.3,1);c=c*(rt**(.9*br))[...,None]
# warm brown shadow on the upper lid and a fine liner
above=cv2.GaussianBlur((np.exp(-(dl/.55)**2)*em*sm_(-.25,.35,dlo-dl)).astype('f4'),(0,0),7);c=c*(1-above[...,None]*np.array([.44,.38,.29]))
ln=np.exp(-(dl/.12)**2)*.88+np.exp(-(dlo/.06)**2)*.22;c=c*(1-ln[...,None])+np.array([26,28,36])*ln[...,None]
c=c*np.array(SKG);tone=tone*np.array(SKG)
low=cv2.GaussianBlur(c,(0,0),110).mean(2);g=(tone.mean()/low)**.2;c=c*g[...,None]
S=c.shape[0]
def pores(S,sd):
    n=rng.randn(S,S).astype('f4');n=cv2.GaussianBlur(n,(0,0),1.1)-cv2.GaussianBlur(n,(0,0),2.6);return n/n.std()
P=pores(S,1)
lum=c.mean(2);hp=lum-cv2.GaussianBlur(lum,(0,0),6)
c=c*(1+.018*P[...,None])
nn0=cv2.GaussianBlur(rng.randn(S,S).astype('f4'),(0,0),4);nn0/=nn0.std()
def scalp(c,h): h=cv2.GaussianBlur(np.clip(h,0,1).astype('f4'),(0,0),14)[...,None];return c*(1-.72*h)+np.array([14,13,16])*.72*h
def sst(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def hl(p):
    x=np.abs(p[...,0]);return p[...,1]-(9.5-.55*np.maximum(0,x-3.6)**1.55)
pf=F['pv'];hf=sst(-.35,.55,hl(pf)+.15*nn0)*(pf[...,2]>.6)
hf=np.maximum(hf,sst(3.4,4.4,pf[...,1])*sst(1.4,.4,pf[...,2]))*F['ok']
c=c*(1-hf[...,None]*.93)+np.array(HAIRC)*.42*hf[...,None]*.93
B=np.load('bk_back.npz');bc=np.ones((S,S,3),'f4')*(tone*.93);bc*=(1+.02*pores(S,2)[...,None]);nn=cv2.resize(rng.randn(24,24).astype('f4'),(S,S),interpolation=2);bc*=(1+.03*nn[...,None])
hb=sst(-4.6,-3.4,B['pv'][...,1])[...,None];bc=bc*(1-hb)+np.array(HAIRC)*.42*hb
cv2.imwrite('tex/face.png',np.clip(c,0,255))
cv2.imwrite('tex/back.png',np.clip(bc,0,255));np.save('tone.npy',tone)
def nrm(h,k,path,sz=None):
    h=np.asarray(h,'f4')
    gx=cv2.Sobel(h,5,1,0,ksize=3)*k;gy=cv2.Sobel(h,5,0,1,ksize=3)*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);n=(n*127.5+127.5)[...,::-1]
    if sz:n=cv2.resize(n,(sz,sz),interpolation=cv2.INTER_AREA)
    cv2.imwrite(path,n)
nrm(P*.045+np.clip(hp,-14,14)*.02,1.,'tex/face_n.png')
# roughness: lips/nose/forehead a bit shinier
r=np.full((S,S),.56,'f4')+.04*P*.5;lips=np.clip((c[...,2]/(c[...,1]+1)-1.75)*4,0,1);r-=.0*lips
o=np.zeros((S,S,3),'f4');o[...,1]=np.clip(r,.3,.9)*255;cv2.imwrite('tex/face_r.png',cv2.resize(o,(1024,1024)))
# fabric: fleece knit, tileable
N=512;y,x=np.mgrid[:N,:N]
def tn(s,seed):
    n=np.random.RandomState(seed).randn(N,N);f=np.fft.fft2(n);k=np.fft.fftfreq(N);q=np.exp(-(k[:,None]**2+k[None]**2)*2*(np.pi*s)**2);z=np.fft.ifft2(f*q).real;return (z/z.std()).astype('f4')
kn=np.sin(x*2*np.pi/8)*.5+np.abs(np.sin((y+4*(x//8%2))*np.pi/8))*.6
nrm((kn*.6+tn(1.2,1)*.25+tn(6,2)*.08).astype('f4'),.35,'tex/knit_n.png')
al=1+tn(1.,3)*.05+tn(14,4)*.025
if TOP=='sweater':al=al*(.74+.34*np.abs(np.sin(x*np.pi/16))**.7)
cv2.imwrite('tex/knit.png',np.clip(al[...,None]*np.array(TOPC),0,255))
rb=np.abs(np.sin(x*np.pi/16));nrm((rb*2.6+tn(1.2,5)*.2).astype('f4'),.4,'tex/rib_n.png')
# eye texture (disc uv unknown -> generated by angle in build)
E=512;yy,xx=np.mgrid[:E,:E];q=(xx-255.5)/255.5+1j*(yy-255.5)/255.5;rr=np.abs(q);th=np.angle(q)
# r=1 -> 60deg from the pupil axis; iris radius .43, pupil .16
fib=sum(np.sin(th*k+p)*w for k,p,w in((37,1,.4),(61,2,.35),(93,.3,.3),(141,4,.3)))
ir=np.dstack([IRIS[0][i]+IRIS[1][i]*.32*fib for i in range(3)]);ir*=(.65+.9*np.exp(-((rr-.26)/.07)**2))[...,None]
sc=np.dstack([176-30*rr,186-34*rr,204-26*rr])
sm=lambda e0,e1,t:np.clip((t-e0)/(e1-e0),0,1)**2*(3-2*np.clip((t-e0)/(e1-e0),0,1))
t=sm(.43,.49,rr)[...,None];e=ir*(1-sm(.37,.47,rr)[...,None]*.75)*(1-t)+sc*t;e*=sm(.135,.165,rr)[...,None]
vein=np.clip(cv2.GaussianBlur(np.random.RandomState(1).randn(E,E),(0,0),3)*8-1.2,0,1)*sm(.6,1,rr);e[...,:2]*=(1-.25*vein)[...,None]
e*=(1-.62*sm(.18,.95,-(yy-255.5)/255.5*1.25+.12))[...,None]
cv2.imwrite('tex/eye.png',np.clip(e,0,255))
import sys
if 0:pass
# coil cards atlas 2x2
W_,A=512,2048;AL=np.zeros((A,W_*4),'f4');CO=np.zeros((A,W_*4),'f4')
for tile in range(4):
    R=np.random.RandomState(tile+5);al=np.zeros((A,W_),'f4');co=np.zeros((A,W_),'f4');tt=np.linspace(0,1,170 if not STYLE['curl'] else 420)
    def draw(X,Y,B,w):
        P=np.stack([X,Y],1)*8
        for i in range(len(X)-1):
            p,q=tuple(P[i].astype(int).tolist()),tuple(P[i+1].astype(int).tolist());ww=max(1,int(round(w*(1 if tt[i]<.75 else 1.6-tt[i]*.8))))
            cv2.line(al,p,q,1.,ww,cv2.LINE_AA,3);cv2.line(co,p,q,float(B[i]),ww,cv2.LINE_AA,3)
    if not STYLE['curl']:
        n=(330,190,120,60)[tile]
        cl=R.uniform(50,462,14)
        for s in range(n):
            c0=cl[R.randint(14)] if tile else float(np.clip(256+R.randn()*125,20,492));x0=np.clip(c0+R.randn()*(30 if tile else 12),14,498);h=R.uniform(.5,.99) if tile<2 else R.uniform(.5,.98)
            xe=x0+(c0-x0)*R.uniform(.2,.8)+R.randn()*16;ph=c0*.05+R.randn()*.35;X=np.clip(x0+(xe-x0)*tt+np.sin(ph+tt*7)*(6+9*tt),5,506);Y=6+tt*h*(A-14)
            b=R.uniform(.45,1.35)*(.75 if tile==0 else 1);draw(X,Y,b*(.62+.45*tt+.10*np.sin(tt*9+ph)),5 if tile==0 else 4)
    else:
        n=(26,19,13,8)[tile]
        for s in range(n):
            c0=np.linspace(45,467,n)[s]+R.randn()*16;per=R.uniform(150,230);amp=R.uniform(20,34);ph0=R.rand()*7;h=R.uniform(.7,.98);b0=R.uniform(.65,1.3)*(.7 if tile==0 else 1)
            for k in range(13 if tile<2 else 9):
                o=R.randn()*9;ph=ph0+R.randn()*.28;ar=2*np.pi*tt*h*A/per;am=amp*(.55+.45*np.minimum(1,tt*4))*R.uniform(.8,1.15)
                X=np.clip(c0+o+np.sin(ph+ar)*am+np.sin(tt*5+ph0)*14,4,507);Y=8+tt*h*(A-60)+np.cos(ph+ar)*am*.55;z=np.cos(ph+ar)
                draw(X,Y,b0*R.uniform(.7,1.25)*(.62+.5*z)*(.7+.35*tt),4)
    AL[:,tile*W_:(tile+1)*W_]=al;CO[:,tile*W_:(tile+1)*W_]=co
if not STYLE['curl']:
    # smooth locks: fine strands inside a solid ribbon that breaks up only at the edges and the tapered tip
    R=np.random.RandomState(21)
    def n1(sig,m=1):
        z=np.convolve(R.randn(4096),np.exp(-.5*(np.arange(-60,61)/sig)**2),'same');z=z[200:200+1400];return (z-z.mean())/z.std()
    X_,Y_=np.meshgrid(np.arange(W_,dtype='f4'),np.linspace(0,1,A,dtype='f4'))
    for tile in range(4):
        xx_=X_+9*np.sin(Y_*5+tile)+60;s=lambda a:np.interp(xx_.ravel(),np.arange(1400),a).reshape(A,W_)
        fine,mid,wide=s(n1(1.6)),s(n1(7)),s(n1(26));u=np.abs((X_-255.5)/255.5);rk=.5+.5*np.tanh(s(n1(2.6))*.9)
        nar=1-.55*sst(.55,1.,Y_);edge=sst(.62,.98,u/nar);tipc=sst([.80,.74,.62,.5][tile],1.02,Y_+.12*np.tanh(wide))
        cut=[-.4,-.12,.16,.42][tile]+edge*1.05+tipc*1.0
        AL[:,tile*W_:(tile+1)*W_]=np.clip((rk-cut)*5+.5,0,1)*(u<.985)
        CO[:,tile*W_:(tile+1)*W_]=(1+.10*fine+.10*mid+.07*wide)*(.60+.62*sst(0,.75,Y_))*[.82,1,1.04,1.08][tile]
bg=CO.copy()
for _ in range(3):bg=np.where(AL>.4,CO,cv2.dilate(bg,np.ones((7,7))))
CO=np.where(AL>.4,CO,bg)
hc=np.array(HAIRC)
im=np.dstack([np.clip(CO*hc[i],0,255) for i in range(3)]+[AL*255]);cv2.imwrite('tex/hair.png',cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA))
# lashes: 2x6 strips, drawn root->tip along v
la=np.zeros((1024,2048),'f4');R=np.random.RandomState(4)
for cx_ in(0,1):
    for ry in range(6):
        x0,x1=(.012+.498*cx_)*2048,(.49+.498*cx_)*2048;y0,y1=1024*(.012+ry*.1667),1024*(.152+ry*.1667)
        for i in range(34):
            u=x0+(x1-x0)*(i+R.rand()*.8)/34;L=(y1-y0)*R.uniform(.5,.8);s_=R.randn()*14;q=np.linspace(0,1,9)
            for j in range(8):cv2.line(la,(int((u+s_*q[j]**1.5)*8),int((y1-L*q[j])*8)),(int((u+s_*q[j+1]**1.5)*8),int((y1-L*q[j+1])*8)),1.,7 if j<4 else 4,cv2.LINE_AA,3)
cv2.imwrite('tex/lash.png',np.dstack([la*0+14,la*0+12,la*0+14,la*255]))
# cap texture
n=tn(3,8);m=np.clip(.35+.07*n+.05*tn(1.3,9),0,1);cv2.imwrite('tex/cap.png',np.dstack([(m*.7+.45)*HAIRC[i] for i in range(3)]));nrm(n*.3+tn(1.5,7)*.1,.5,'tex/cap_n.png')
# hands crop, matched to face tone
import glob
s=cv2.imread([x for x in glob.glob(f'packs/system/skins/{HANDSKIN}/*.png')][0]).astype('f4');s=cv2.resize(s,(2048,2048))
s=cv2.resize(s[int(.79*2048):,int(.34*2048):int(.76*2048)],(1024,512));k=tone/np.median(s.reshape(-1,3),axis=0);cv2.imwrite('tex/hand.png',np.clip(s*k,0,255))
# shoes: black/white recolour
s=cv2.imread('packs/shoes02/clothes/culturalibre_sneakers/sneaker_brown_diffuse.PNG').astype('f4');hsv=cv2.cvtColor(s.astype('u1'),cv2.COLOR_BGR2HSV);col=hsv[...,1]>70;gr=s.mean(2);s[col]=np.repeat((gr*.34+10)[col][:,None],3,1);cv2.imwrite('tex/shoe.png',s)
if PANTS=='cargo':
    s=cv2.imread('packs/pants01/clothes/cortu_cargo_pants/cargo_pants_diff.png').astype('f4');cv2.imwrite('tex/pants_n.png',cv2.resize(cv2.imread('packs/pants01/clothes/cortu_cargo_pants/cargo_pants_norm.png'),(1024,1024)))
else:s=cv2.imread('packs/pants02/clothes/elvs_jeans_bootcut/jeanstex1.png').astype('f4')
gr=s.mean(2);u=gr[(gr>8)&(gr<140)];gr=gr/np.median(u);gr=np.clip(gr,0,1.7)[...,None]
cv2.imwrite('tex/pants.png',cv2.resize(np.clip(gr*np.array(PANTC),0,255),(1024,1024)))
if PANTS=='jeans':
    tw=np.sin((x+y)*2*np.pi/8);nrm((tw*.5+tn(1.1,11)*.3+tn(20,12)*1.5).astype('f4'),.3,'tex/pants_n.png')
s=cv2.imread('packs/shoes02/clothes/culturalibre_sneakers/sneaker_brown_diffuse.PNG').astype('f4');hsv=cv2.cvtColor(s.astype('u1'),cv2.COLOR_BGR2HSV);col=hsv[...,1]>70;gr=s.mean(2)
s[col]=np.repeat(np.clip(gr*1.1+120*SHOEC,0,228)[col][:,None],3,1);cv2.imwrite('tex/shoe.png',s)
