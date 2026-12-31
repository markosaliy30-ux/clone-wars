import numpy as np,cv2
rng=np.random.RandomState(3)
from cfg import *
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
g=(tone.mean()/low)**.55;c=c*g[...,None]
lc=cv2.GaussianBlur(c,(0,0),90);ch=(tone/tone.mean())/(lc/lc.mean(2,keepdims=True));c=c*ch**CHROMA
S=c.shape[0]
def pores(S,sd):
    n=rng.randn(S,S).astype('f4');n=cv2.GaussianBlur(n,(0,0),1.1)-cv2.GaussianBlur(n,(0,0),2.6);return n/n.std()
P=pores(S,1)
lum=c.mean(2);hp=lum-cv2.GaussianBlur(lum,(0,0),6)
c=c*(1+.018*P[...,None])
# scalp under hair
PO=F['pos'];hs=F['hs']
R7=np.random.RandomState(9);ns1=lambda m,q:(lambda n:(n/n.std()).astype('f4'))(cv2.GaussianBlur(R7.randn(1,m).astype('f4'),(0,0),q)[0])
ph_=np.arctan2(PO[...,0]-PX,PO[...,1]-4.5);ph_=ph_+.10*hs*np.sign(PO[...,0]-PX)
at1=lambda n:np.interp(ph_.ravel(),np.linspace(-3.3,3.3,len(n)),n).reshape(ph_.shape).astype('f4')
stk=at1(ns1(1800,.8));cl_=at1(ns1(900,9));sm_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
ha=sm_(-.95,.42,hs+.20*stk+.06*cl_)**1.25*(F['pos'][...,1]>-2.6);ha=cv2.GaussianBlur(ha.astype('f4'),(0,0),1.0)[...,None]
hc=np.array(HROOT2)*(1.0+.09*stk[...,None])
V_=np.load('ref.npz')['Vs'];mc=V_[np.array(I68)[48:68]].mean(0)
im_=((F['a']<.3)&(np.abs(PO[...,0]-mc[0])<3.0)&(np.abs(PO[...,1]-mc[1])<1.7)&(PO[...,2]>7)).astype('f4');im_=cv2.GaussianBlur(cv2.dilate(im_,np.ones((5,5))),(0,0),4)[...,None];c=c*(1-im_)+np.array(LIPC)*im_
# clean lids: smooth photo lash remnants, then draw one clean lash line
def seg_(P):
    P=np.array(P);u=np.linspace(0,len(P)-1,40);return np.stack([np.interp(u,np.arange(len(P)),P[:,k]) for k in range(3)],1)
from scipy.spatial import cKDTree as KD
i6=np.array(I68);dU=np.full(PO.shape[:2],9.,'f4');dA=dU.copy();up=np.zeros(PO.shape[:2],bool);zone=(np.abs(PO[...,0])<5.5)&(np.abs(PO[...,1]-3.4)<2.2)&(PO[...,2]>4)&F['ok'];Z_=PO[zone]
u1=np.vstack([seg_(V_[i6[36:40]]),seg_(V_[i6[42:46]])]);l1=np.vstack([seg_(V_[i6[[39,40,41,36]]]),seg_(V_[i6[[45,46,47,42]]])])
du,iu=KD(u1).query(Z_);dl,il=KD(l1).query(Z_);dU[zone]=du;dA[zone]=np.minimum(du,dl)
rg=np.zeros(PO.shape[:2],'f4');rg[zone]=np.where(du<dl,du<.62,dl<.45);rg=cv2.GaussianBlur(rg,(0,0),7)[...,None]*LIDS
w_=zone.astype('f4');bl=cv2.GaussianBlur((c*w_[...,None]).astype('f4'),(0,0),15)/(cv2.GaussianBlur(w_,(0,0),15)[...,None]+1e-3);c=c*(1-rg)+bl*rg
ln=.92*np.exp(-(dU/.125)**4)+.30*np.exp(-(dU/.26)**2);dL=np.full(PO.shape[:2],9.,'f4');dL[zone]=dl;ln=np.clip(ln+.28*np.exp(-(dL/.07)**2),0,.92)[...,None]
c=c*(1-ln)+np.array([30,34,46])*ln
if MOUTHFIX:
    U_=V_[i6[60:65]];W_=V_[i6[[60,67,66,65,64]]];f_=lambda Q,x:np.interp(x,Q[np.argsort(Q[:,0]),0],Q[np.argsort(Q[:,0]),1])
    xq=PO[...,0];mz=((xq>U_[:,0].min()+.05)&(xq<U_[:,0].max()-.05)&(PO[...,1]<f_(U_,xq)+.03)&(PO[...,1]>f_(W_,xq)-.03)&(PO[...,2]>6.5)).astype('f4');print('mouth px',mz.sum(),U_[:,1],W_[:,1]);mz=cv2.GaussianBlur(mz,(0,0),2)[...,None];c=c*(1-mz)+np.array([62,56,120])*mz
# calm the baked orange around the eyes and on the shaded side of the cheek
if CALM:
    ca=np.exp(-(((np.abs(PO[...,0])-3.0)/2.6)**4+((PO[...,1]-3.7)/1.7)**4))+np.exp(-(((np.abs(PO[...,0])-6.0)/1.6)**2+((PO[...,1]+1.0)/3.2)**2));ca=np.clip(cv2.GaussianBlur((ca*(PO[...,2]>1)).astype('f4'),(0,0),10),0,1)[...,None]*CALM
    lu=c.mean(2,keepdims=True);lb_=cv2.GaussianBlur(c.astype('f4'),(0,0),30);tn_=tone/tone.mean();cc_=c*(tn_/(lb_/lb_.mean(2,keepdims=True)));cc_=cc_*lu/cc_.mean(2,keepdims=True)*np.array([1.03,1.02,.98]);c=c*(1-ca)+cc_*ca
# rosy cheeks, as in the portrait
bl_=np.exp(-((np.abs(PO[...,0])-4.4)/1.9)**2-((PO[...,1]+.4)/1.9)**2)*(PO[...,2]>3);bl_=cv2.GaussianBlur(bl_.astype('f4'),(0,0),8)[...,None]*BLUSH
c=c*(1+bl_*np.array([-.11,-.13,.02]))
c=c*(1-.93*ha)+hc*.93*ha;so=cv2.GaussianBlur(np.clip(F['sock'],0,1),(0,0),5)[...,None];c=c*(1-so)+np.array([26,22,62])*so
B=np.load('bk_back.npz');bc=np.ones((S,S,3),'f4')*(tone*.86);bc*=(1+.02*pores(S,2)[...,None]);nn=cv2.resize(rng.randn(24,24).astype('f4'),(S,S),interpolation=3);bc*=(1+.03*nn[...,None])
ex=.0
# match skin across the face / back-of-neck material border, then one tone for all skin
Dq=np.load('ict.npz');Fm=Dq['F'];Tm=Dq['T'];mt=Dq['mat'];ys=Dq['v'][:,1];bv=np.unique(Fm[mt==1]);bs=np.zeros(len(Dq['v'])+1,bool);bs[bv[bv>=0]]=True
sel=(mt==0)[:,None]&(Fm>=0)&bs[Fm]&(ys[Fm]<1);uvq=Dq['vt'][Tm[sel]];px_=np.c_[uvq[:,0]*S,(1-uvq[:,1])*S].astype(int);px_=np.clip(px_,0,S-1)
smp=cv2.GaussianBlur(c.astype('f4'),(0,0),9)[px_[:,1],px_[:,0]];btone=np.median(smp,axis=0);print('seam tone',btone,'spread',smp.std(0),'n',len(smp),'tone',tone)
bc=bc/bc.reshape(-1,3).mean(0)*btone
bm=np.zeros((S,S),'f4')
for x_,y_ in px_:cv2.circle(bm,(int(x_),int(y_)),int(S*.022),1.,-1)
bm=cv2.GaussianBlur(cv2.dilate(bm,np.ones((9,9))),(0,0),S*.014)[...,None];bm=np.clip(bm*1.25,0,1)
c=c*(1-bm)+btone*(1+.018*P[...,None])*bm
KS=np.array(SKT);c=c*KS;bc=bc*KS;tone=btone*KS
cv2.imwrite('tex/face.png',np.clip(c,0,255));cv2.imwrite('tex/back.png',np.clip(bc,0,255));np.save('tone.npy',tone)
def nrm(h,k,path,sz=None):
    gx=cv2.Sobel(h,5,1,0,ksize=3)*k;gy=cv2.Sobel(h,5,0,1,ksize=3)*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);n=(n*127.5+127.5)[...,::-1]
    if sz:n=cv2.resize(n,(sz,sz),interpolation=cv2.INTER_AREA)
    cv2.imwrite(path,n)
ey_=np.exp(-(((np.abs(PO[...,0])-2.95)/2.2)**4+((PO[...,1]-3.6)/1.5)**4))*(PO[...,2]>4);nrm(P*.045*(1-.6*ey_)+np.clip(hp,-14,14)*.02*(1-ey_),1.,'tex/face_n.png')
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
ir=np.dstack([IRIS[k]*(1+.16*fib) for k in range(3)]);ir*=(.8+.45*np.exp(-((rr-.24)/.08)**2))[...,None]
sc=np.dstack([188-30*rr,196-34*rr,208-28*rr])
sm=lambda e0,e1,t:np.clip((t-e0)/(e1-e0),0,1)**2*(3-2*np.clip((t-e0)/(e1-e0),0,1))
t=sm(.39,.45,rr)[...,None];e=ir*(1-sm(.33,.43,rr)[...,None]*.6)*(1-t)+sc*t;e*=sm(.125,.16,rr)[...,None]
vein=np.clip(cv2.GaussianBlur(np.random.RandomState(1).randn(E,E),(0,0),3)*8-1.2,0,1)*sm(.6,1,rr);e[...,:2]*=(1-.25*vein)[...,None]
e*=(1-.5*sm(.18,.95,-(yy-255.5)/255.5*1.25+.12))[...,None]
cv2.imwrite('tex/eye.png',np.clip(e,0,255))
# long strand atlas: 4 columns, two dense and two wispy, root at the top
HW,HH=2048,2048;col=np.zeros((HH,HW,3),'f4');al=np.zeros((HH,HW),'f4');cw=HW//4
vv=np.linspace(0,1,HH)[:,None];g3=lambda a,b,t:np.array(a,'f4')*(1-t)+np.array(b,'f4')*t
base=g3(HROOT2,HTIP,np.clip((vv-GS)/GL,0,1)**.9)
for k in range(4):
    R=np.random.RandomState(20+k);dense=k<2;x0=k*cw
    if dense:
        n1=R.randn(cw);n1=(cv2.GaussianBlur(n1[None],(0,0),2)[0]*3+cv2.GaussianBlur(R.randn(cw)[None],(0,0),12)[0]*5)
        col[:,x0:x0+cw]=base[:,None]*(.70+.06*np.clip(n1,-2,2))[None,:,None]
        e=np.minimum(np.arange(cw),np.arange(cw)[::-1]);tipy=(.80+.10*cv2.GaussianBlur(R.randn(cw)[None],(0,0),9)[0]*5)
        al[:,x0:x0+cw]=((vv<np.clip(tipy,.66,.97))&(e>18+0*vv)).astype('f4')
    for s in range(420 if dense else 150):
        q=R.uniform(.03,.97);xs=q*cw;end=R.uniform(.78,.995) if dense else R.uniform(.70,.995);dr=R.randn()*22;ph=R.rand()*6.3;am=R.uniform(0,9);w=int(R.choice([1,2,2,3,4]));br=R.uniform(.74,1.2);lt_=LIGHT[1] if R.rand()<LIGHT[0] else 1.;tm=R.uniform(-.25,.25)
        t_=np.linspace(0,end,46);X=xs+dr*t_**2+am*np.sin(ph+t_*5);X=np.clip(X,6,cw-7)+x0;Y=t_*HH
        for i in range(45):
            c_=g3(HROOT2,HTIP,np.clip((t_[i]-GS)/GL+tm*t_[i],0,1.15)**.9)*br*(1+(lt_-1)*np.clip((t_[i]-.15)/.35,0,1));p,q_=(int(X[i]*8),int(Y[i]*8)),(int(X[i+1]*8),int(Y[i+1]*8));ww=w if t_[i]<end*.85 else max(1,w-1)
            cv2.line(al,p,q_,1.,ww,cv2.LINE_AA,3);cv2.line(col,p,q_,tuple(float(z) for z in c_),ww,cv2.LINE_AA,3)
m_=(al>.4).astype('f4');cc=cv2.GaussianBlur(col*m_[...,None],(0,0),9)/(cv2.GaussianBlur(m_,(0,0),9)[...,None]+1e-3);cc=np.where(cv2.GaussianBlur(m_,(0,0),9)[...,None]>.01,cc,base[:,None]);col=np.where(m_[...,None]>0,col,cc)
im=np.dstack([np.clip(col,0,255),al*255]);cv2.imwrite('tex/hair.png',cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA))
R=np.random.RandomState(5);n1=cv2.GaussianBlur(R.randn(1024)[None],(0,0),1.6)[0]*2.6+cv2.GaussianBlur(R.randn(1024)[None],(0,0),9)[0]*4
cp=np.array(HROOT2,'f4')*(.90+.055*np.clip(n1,-2.5,2.5))[None,:,None]*np.ones((1024,1,1));cp=cp*(1+CAPL*np.clip(cv2.GaussianBlur(R.randn(1024)[None],(0,0),3.5)[0]*4.5,0,1.6)[None,:,None]*np.clip((1000-np.arange(1024))/260,0,1)[:,None,None]);tt_=np.arange(1024)[::-1]   # row 1023 = parting
jag=PARTPX+2.5*np.clip(n1,-1.5,1.5);k_=np.clip((jag[None]-tt_[:,None])/5,0,1)[...,None]*.75;cp=cp*(1-k_)+(tone*1.0)*k_
cv2.imwrite('tex/cap.png',np.clip(cp,0,255));nrm((np.tile(n1[None],(1024,1))*.6).astype('f4'),.5,'tex/cap_n.png')
la=np.zeros((1024,2048),'f4');R=np.random.RandomState(4)
for cx_ in(0,1):
    for ry in range(6):
        x0,x1=(.012+.498*cx_)*2048,(.49+.498*cx_)*2048;y0,y1=1024*(.012+ry*.1667),1024*(.152+ry*.1667)
        for i in range(34):
            u=x0+(x1-x0)*(i+R.rand()*.8)/34;L=(y1-y0)*R.uniform(.5,.8);s_=R.randn()*14;q=np.linspace(0,1,9)
            for j in range(8):cv2.line(la,(int((u+s_*q[j]**1.5)*8),int((y1-L*q[j])*8)),(int((u+s_*q[j+1]**1.5)*8),int((y1-L*q[j+1])*8)),1.,7 if j<4 else 4,cv2.LINE_AA,3)
cv2.imwrite('tex/lash.png',np.dstack([la*0+14,la*0+12,la*0+14,la*255]))
if 1:
    import teethrow;teethrow.texture('tex/teeth.png')
# hands crop only
import glob
f=[x for x in glob.glob('packs/system/skins/young_caucasian_female/*.png')][0];s=cv2.imread(f).astype('f4');q=s.shape[0];s=cv2.resize(s[int(.79*q):,int(.34*q):int(.76*q)],(1024,512));px=s.reshape(-1,3);k=tone/np.median(px[px.mean(1)>90],axis=0);s=s*k;w0=np.zeros((512,1024),'f4');w0[:125,820:]=1;w0[:125,:200]=1;w0[:,1000:]=1;w0=cv2.GaussianBlur(w0,(0,0),8)[...,None];s=s*(1-w0)+tone*w0;cv2.imwrite('tex/hand.png',np.clip(s,0,255))
# sweater: knitted rib
kb=np.abs(np.sin(x*np.pi/32))**.6;st=np.abs(np.sin((y+10*np.abs(np.sin(x*np.pi/32)))*np.pi/8));nrm((kb*2.2+st*.55+tn(1.2,1)*.2).astype('f4'),.55,'tex/swe_n.png')
sh=(.74+.20*kb+.06*st+tn(1,3)*.02);cv2.imwrite('tex/swe.png',np.clip(np.dstack([sh*c_ for c_ in SWEATER]),0,255))
import glob as gl
s=cv2.imread('packs/pants02/clothes/punkduck_male_classic_jeans/male-classic-jeans.png').astype('f4');gr=s.mean(2,keepdims=True);s=gr/np.median(gr[gr>8])*np.array(JEANS);cv2.imwrite('tex/pants.png',cv2.resize(np.clip(s,0,255),(1024,1024)));cv2.imwrite('tex/pants_n.png',cv2.resize(cv2.imread('packs/pants02/clothes/punkduck_male_classic_jeans/male-classic-jeans-norm.png'),(1024,1024)))
s=cv2.imread('packs/shoes02/clothes/culturalibre_sneakers/sneaker_brown_diffuse.PNG').astype('f4');hsv=cv2.cvtColor(s.astype('u1'),cv2.COLOR_BGR2HSV);cl=hsv[...,1]>70;gr=s.mean(2);s[cl]=np.clip((gr*SHOE[0]+SHOE[1])[cl][:,None]*np.array([.98,.99,1.]),0,245);cv2.imwrite('tex/shoe.png',s)
