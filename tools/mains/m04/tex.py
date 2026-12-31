import numpy as np,cv2
from scipy.ndimage import gaussian_filter
N=512;y,x=np.mgrid[:N,:N]
def tn(s,seed,n=N):
    z=gaussian_filter(np.random.RandomState(seed).randn(n,n),s,mode='wrap').astype('f4');return z/z.std()
def nrm(h,k,path,sz=None):
    h=h.astype('f4');gx=cv2.Sobel(h,5,1,0,ksize=3,borderType=cv2.BORDER_REPLICATE)*k;gy=cv2.Sobel(h,5,0,1,ksize=3)*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);n=(n*127.5+127.5)[...,::-1]
    cv2.imwrite(path,cv2.resize(n,(sz,sz),interpolation=cv2.INTER_AREA) if sz else n)
W=lambda p,a:cv2.imwrite('tex/'+p+'.png',np.clip(a,0,255).astype('u1'))
# jersey knit for the T-shirt (charcoal) and the long sleeve (pale grey heather)
kn=np.sin(x*2*np.pi/8)*.5+np.abs(np.sin((y+4*(x//8%2))*np.pi/8))*.6
nrm(kn*.6+tn(1.2,1)*.25,.30,'tex/tee_n.png');a=52+tn(1.,3)*2.4+tn(14,4)*1.6+tn((5,.7),5)*1.2;W('tee',np.dstack([a*1.05,a*1.0,a*.98]))
a=150+tn((4,.8),13)*6+tn(1.,14)*4+tn(18,15)*3;W('sleeve',np.dstack([a*1.0,a*.995,a*.985]))
# blindfold: woven navy cloth
wv=np.sin(x*2*np.pi/6)*(((y//3)%2)*2-1);nrm(wv*.35+tn((1,22),21)*.9+tn((2,40),22)*1.1,.35,'tex/band_n.png');a=1+.05*tn((.8,9),23)+.05*tn(20,24)+.03*wv;W('band',np.dstack([66*a,37*a,25*a]))
# machine undersuit: black rubber with raised ribs
rb=np.abs(((y/16)%1)-.5)*2;h=np.clip(rb*1.8-.3,0,1);hx=np.abs(((x/64+.5*((y//16)%2))%1)-.5)*2;h=h*np.clip((hx-.03)/.06,0,1)
nrm(h*3+tn(1.,31)*.05,.5,'tex/under_n.png');W('under',np.dstack([22+h*8+tn(6,33)*1.2,20+h*7+tn(6,33)*1.1,18+h*6+tn(6,33)]))
# trousers: near black, keep the pack's folds
P='packs/pants01/clothes/cortu_cargo_pants/cargo_pants_'
s=cv2.imread(P+'diff.png').astype('f4');g=s.mean(2,keepdims=True);g0=cv2.GaussianBlur(g[...,0],(0,0),50)[...,None];g=g0+(g-g0)*1.7;W('pants',cv2.resize(np.clip(g*1.55+16,0,150)*np.array([.60,.575,.55]),(1024,1024),interpolation=cv2.INTER_AREA));cv2.imwrite('tex/pants_n.png',cv2.resize(cv2.imread(P+'norm.png'),(1024,1024),interpolation=cv2.INTER_AREA))
# trainers: white
s=cv2.imread('packs/shoes02/clothes/culturalibre_sneakers/sneaker_brown_diffuse.PNG').astype('f4');g=s.mean(2);hsv=cv2.cvtColor(s.astype('u1'),cv2.COLOR_BGR2HSV);col=(hsv[...,1]>70)
lo=cv2.GaussianBlur(g,(0,0),25);d=g-lo;o=np.where(col,206+d*.9,np.clip(g*.35+150,150,232));W('shoe',np.dstack([o*1.0,o*.995,o*.985]))
# hair strands (atlas 2x2, roots at the bottom of the picture) - near black brown
A=1024;Hh=np.zeros((A*2,A*2),'f4');C=np.zeros((A*2,A*2,3),'f4');LT=np.array([50,62,80.]);DK=np.array([17,21,28.])
for tile in range(4):
    R=np.random.RandomState(tile+20);al=np.zeros((A,A),'f4');co=np.zeros((A,A,3),'f4');nl=13;lc=R.uniform(240,784,nl);lt=R.uniform(-90,90,nl);lh=R.uniform(.62,1,nl);lq=R.choice([0,.2,.7],nl,p=[.6,.25,.15])
    for s in range(200 if tile<3 else 60):
        k=R.randint(nl);x0=512+R.uniform(-1,1)*330;tipx=lc[k]+R.randn()*48+lt[k];h=R.uniform(.7,1)*985*lh[k];bend=R.randn()*38;tt=np.linspace(0,1,40);X=x0+(tipx-x0)*tt**1.1+bend*np.sin(tt*3.1);Y=1019-tt*h;q=np.clip(R.normal(.12,.12)+lq[k],0,1.1);wd=R.uniform(2.4,5.)
        for i in range(39):
            if not(6<X[i]<1017 and 6<X[i+1]<1017):continue
            g=tt[i];col=(DK*(1-q)+LT*q)*(.35+.65*g**.8);w=max(1,int(round(wd*(1-g**3*.8))));p,q_=(int(X[i]*8),int(Y[i]*8)),(int(X[i+1]*8),int(Y[i+1]*8));cv2.line(al,p,q_,1.,w,cv2.LINE_AA,3);cv2.line(co,p,q_,tuple(map(float,col)),w,cv2.LINE_AA,3)
    ox,oy=(tile%2)*A,(tile//2)*A;Hh[oy:oy+A,ox:ox+A]=al;C[oy:oy+A,ox:ox+A]=co
cc=cv2.dilate(C,np.ones((9,9)));C=np.where(Hh[...,None]>.5,C,np.where(cc.sum(2,keepdims=True)>0,cc,DK*.7));W('hair',cv2.resize(np.dstack([C,Hh*255]),(1024,1024),interpolation=cv2.INTER_AREA))
n=tn((26,1.6),8);m=np.clip(.35+.2*n,0,1)[...,None];W('cap',np.array([15,19,26])*(1-m)+np.array([34,43,56])*m);nrm(n,.8,'tex/cap_n.png')

q=(np.arange(64)+.5)/64;e=np.minimum(q,1-q)*2;g=np.minimum(*np.meshgrid(np.clip(e*1.15,0,1),np.clip(e*3,0,1)))**1.6;W('spill',np.dstack([g*235,g*140,g*0]))
