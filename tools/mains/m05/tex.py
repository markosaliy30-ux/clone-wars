import numpy as np,cv2
from skin import skin
H=np.load('head.npz')
skin('tex',H['V'].astype(float),ao_v=H['ao'],seed=5,tone=(208,163,135),red=.62,mottle=.8,freckles=.10,freckle_col=(150,98,68),moles=((3.6,-1.4,.045),),lips=(172,102,91),lip_amt=.6,brow_col=(56,37,25),brow_n=950,brow_thick=1.12,brow_dens=1.0,brow_arch=-.1,stubble=.5,stubble_col=(92,70,56),hair_col=(58,39,26),scalp=.85,fade=.45,hairline=-.6,iris=(76,84,76),iris_rim=(26,34,40),lash=.8,ao=.5)
# hair atlas: the strand painter of c08, brown
s=open('../../chars/c08/tex.py').read();a=s.index('# straight strand atlas');b=s.index('# teeth: u');s=s[a:b].replace('LT=np.array([118,170,220.]);DK=np.array([28,43,68.])','LT=np.array([78,118,166.]);DK=np.array([24,37,58.])')
exec(s)
from scipy.ndimage import gaussian_filter
def nrm(h,k,path):
    gx=cv2.Sobel(h,5,1,0,ksize=3)*k;gy=cv2.Sobel(h,5,0,1,ksize=3)*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite(path,(n*127.5+127.5)[...,::-1])
n=gaussian_filter(np.random.RandomState(8).randn(512,512),(26,1.6),mode='wrap').astype('f4');n/=n.std();m=np.clip(.42+.2*n,0,1)[...,None];cv2.imwrite('tex/cap.png',np.array([18,27,41])*(1-m)+np.array([46,70,100])*m);nrm(n,.8,'tex/cap_n.png')
tone=np.load('tex/tone.npy')
s=cv2.imread('packs/system/skins/young_caucasian_male/young_lightskinned_male_diffuse.png').astype('f4');s=cv2.resize(s[int(.79*2048):,int(.34*2048):int(.76*2048)],(1024,512));k=tone/np.median(s.reshape(-1,3),axis=0);cv2.imwrite('tex/hand.png',np.clip(s*k*.97,0,255))
s=cv2.resize(cv2.imread('packs/shoes02/clothes/punkduck_tennis_shoes/tennisshoes.png'),(1024,1024),interpolation=cv2.INTER_AREA);h=cv2.cvtColor(s,cv2.COLOR_BGR2HSV);m=((h[...,1]>28)&(h[...,0]>95)).astype('u1')    # plain shoes: marks and lettering painted out
m[:250,:215]=0;m[200:500,240:770]=0;m[505:640,368:402]=1;m[505:640,600:630]=1;m=cv2.dilate(m,np.ones((7,7)));s=cv2.inpaint(s,m,5,cv2.INPAINT_TELEA).astype('f4')
g=s.mean(2,keepdims=True);cv2.imwrite('tex/shoe.png',np.clip(g*np.array([.95,.985,1.])*.84,0,255))
n=cv2.resize(cv2.imread('packs/shoes02/clothes/punkduck_tennis_shoes/tennisshoes_normals.png'),(1024,1024),interpolation=cv2.INTER_AREA).astype('f4');w=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))).astype('f4'),(0,0),2)[...,None];cv2.imwrite('tex/shoe_n.png',n*(1-w)+np.array([255,128,128.])*w)
la=np.zeros((1024,512),'f4');r=np.random.RandomState(6)
for cx in range(2):
    for k in range(6):
        for i in range(26):
            x=(cx*.5+.03+.44*(i+r.rand())/26)*512;y1=1024-(k*1024/6+3);h=1024/6*r.uniform(.35,.62);b=r.uniform(-14,14);q=np.array([[x+b*t*t,y1-h*t] for t in np.linspace(0,1,9)])
            for j in range(8):cv2.line(la,tuple((q[j]*8).astype(int)),tuple((q[j+1]*8).astype(int)),1.,3 if j<3 else(2 if j<6 else 1),cv2.LINE_AA,3)
cv2.imwrite('tex/lash.png',np.dstack([la*0+20,la*0+26,la*0+36,la*255]))

# flatten the painted relief at the chart borders, otherwise the seam catches light
from ras import *
D=np.load('ict.npz');TT,fi=tris(D['T']);mt=D['mat'][fi]
for k,n in((0,'face'),(1,'back')):
    uv=D['vt'][TT[mt==k]]-[k,0];pv=np.c_[uv.reshape(-1,2)*[2048,-2048]+[0,2048],np.zeros(len(uv)*3)];_,K,_b=raster(pv,np.arange(len(uv)*3).reshape(-1,3),2048,2048,0);d=cv2.distanceTransform((K>=0).astype('u1'),cv2.DIST_L2,5);w=np.clip((d-5)/10,0,1)[...,None]
    q=cv2.imread(f'tex/{n}_n.png').astype('f4');cv2.imwrite(f'tex/{n}_n.png',q*w+np.array([255,128,128.])*(1-w))
    ok_=cv2.erode((K>=0).astype('u1'),np.ones((9,9)));_,lb=cv2.distanceTransformWithLabels(1-ok_,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);c=cv2.imread(f'tex/{n}.png');m=np.zeros((lb.max()+1,3),'u1');m[lb[ok_>0]]=c[ok_>0];cv2.imwrite(f'tex/{n}.png',np.where((ok_>0)[...,None],c,m[lb]))

# closed mouth: lining in lip shade, so thinned lips never show a dark hole
c=cv2.imread('tex/back.png');sel=(D['F'][:,0]>=11248)&(D['F'][:,0]<=13293)
for q in D['T'][sel]:
    u=D['vt'][q[q>=0]]
    if u[:,0].min()>=1:w=((u-[1,0])*[2048,-2048]+[0,2048]).astype(np.int32);cv2.fillPoly(c,[w],(74,82,140));cv2.polylines(c,[w],True,(74,82,140),9)
cv2.imwrite('tex/back.png',c)
