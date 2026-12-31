import numpy as np,cv2
def nrm(h,k,path):
    h=h.astype('f4');p=np.pad(h,2,'wrap');gx=cv2.Sobel(p,5,1,0,ksize=3)[2:-2,2:-2]*k;gy=cv2.Sobel(p,5,0,1,ksize=3)[2:-2,2:-2]*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite(path,np.uint8(n*127.5+127.5)[...,::-1])
def tn(N,s,seed):
    f=np.fft.fft2(np.random.RandomState(seed).randn(N,N));k=np.fft.fftfreq(N);z=np.fft.ifft2(f*np.exp(-(k[:,None]**2+k[None]**2)*2*(np.pi*s)**2)).real;return z/z.std()
sv=lambda n,a:cv2.imwrite(f'tex/{n}.png',np.clip(a,0,255).astype('u1'))
g3=lambda a,c:np.asarray(a)[...,None]*np.array(c,float)
# padded coat: v covers 4 channels, u .35 m
N=1024;y,x=np.mgrid[:N,:N];ph=((N-1-y)/N*4)%1;d=np.minimum(ph,1-ph)*.088*1000                   # mm from the seam
puff=np.sin(np.pi*ph)**.8;pk=np.sin(x/N*2*np.pi*19+3*np.sin(ph*6.28)+2*tn(N,40,1))*np.exp(-d/9.)+.7*np.sin(x/N*2*np.pi*31+tn(N,30,2)*3)*np.exp(-d/6.)
st=np.exp(-(d/1.1)**2)*(np.sin(x/N*2*np.pi*85)>-.2);cr=tn(N,9,3)*.5+tn(N,22,4)
sv('coat',g3((29+2.0*cr*.6+2*pk)*(1-.55*np.exp(-(d/2.4)**2))+st*9+tn(N,.8,5)*.9,(1.07,1.0,.98)));nrm(puff*26+pk*2.2+cr*.55-np.exp(-(d/1.6)**2)*3+tn(N,.8,6)*.12,  .19,'tex/coat_n.png')
N=256;y,x=np.mgrid[:N,:N];wv=((x//2+y//2)%2)*1.
sv('nylon',g3(29+tn(N,.8,1)*1.2+tn(N,14,2)*1.2,(1.07,1,.98)));nrm(wv*.3+tn(N,8,3)*1.5,.25,'tex/nylon_n.png')
sv('shirt',g3(205+wv*5+tn(N,1,4)*2,(1.0,.995,.985)));nrm(wv*.4,.2,'tex/shirt_n.png')
tw=(((x+y)//4)%2)*1.;sv('tie',g3(1+.16*tw+.05*tn(N,1,6),(33,52,20)));nrm(tw*.6,.4,'tex/tie_n.png')
N=128;y,x=np.mgrid[:N,:N];t=(y//16)%2;m=(x>30)&(x<118);sv('zip',np.where(m[...,None],g3(np.where(t,168,62),(1.02,1,.98)),g3(np.full((N,N),26.),(1.05,1,.98))));nrm(np.where(m,t*3.,0),.4,'tex/zip_n.png')
rb=np.abs(np.sin(y*np.pi/16));sv('rib',g3(21+21*rb+tn(N,.8,7),(1.06,1,.99)));nrm(rb*4,.4,'tex/rib_n.png')
# jumper: stocking stitch, 8 cm tile, 20 wales
N=512;y,x=np.mgrid[:N,:N];W=N/20;R=N/28;u=(x%W)/W-.5;vv=((y/R+np.abs(u)*1.3)%1)-.5;kn=np.exp(-(vv/.36)**2)*np.clip(1-((np.abs(u)-.25)/.25)**2,0,1)**.6
sv('knit',g3(19+21*kn+tn(N,1.,8)*1.4+tn(N,30,9)*.8,(1.05,1,.99)));nrm(kn*5+tn(N,1,10)*.25,.4,'tex/knit_n.png')
# buzz hair: 4 tiles of straight short hairs, root at the bottom
S=1024;al=np.zeros((S,S),'f4');co=np.zeros((S,S),'f4');r=np.random.RandomState(3)
for t_ in range(4):
    for i in range(16):
        x0=(t_*.25+.02+.21*r.rand())*S;h=r.uniform(.6,.98)*S;b=r.uniform(-16,16);c=r.uniform(.6,1.25);q=[(int((x0+b*(k/8)**2)*8),int((S-h*k/8)*8)) for k in range(9)]
        for k in range(8):cv2.line(al,q[k],q[k+1],1.,max(2,int(11-k)),cv2.LINE_AA,3);cv2.line(co,q[k],q[k+1],float(c*(.75+.06*k)),max(2,int(11-k)),cv2.LINE_AA,3)
co=np.where(al>.3,co,.9);sv('hair',cv2.resize(np.dstack([g3(co,(27,30,38)),al*255]),(256,256),interpolation=cv2.INTER_AREA))
# hand crop toned to the face; trousers and shoes recoloured black
tone=np.load('eh/tone.npy');s=cv2.imread('packs/system/skins/young_caucasian_male/young_lightskinned_male_diffuse.png').astype('f4');s=cv2.resize(s[int(.79*2048):,int(.34*2048):int(.76*2048)],(1024,512));sv('hand',s*(tone/np.median(s.reshape(-1,3),axis=0))*.97)
D=lambda p:cv2.imread('packs/'+p).astype('f4')
s=cv2.resize(D('pants02/clothes/mindfront_male_trousers_2/M_Trousers_02.png'),(1024,1024),interpolation=cv2.INTER_AREA).mean(2);sv('pants',g3(np.clip(8+22*(s/np.median(s[s>5])),6,46),(1.07,1,.97)))
sv('pants_n',cv2.resize(D('pants02/clothes/mindfront_male_trousers_2/M_Trousers_02_NRM.png'),(1024,1024),interpolation=cv2.INTER_AREA))
s=cv2.resize(D('shoes02/clothes/mindfront_shoes_oxford_male/Shoes_Oxford.png'),(1024,1024),interpolation=cv2.INTER_AREA).mean(2);cv2.imwrite('shoe_src.png',s[::2,::2]);sv('shoe',g3(np.clip(7+15*(s/np.median(s[s>5])),5,36),(1.03,1,.98)))
sv('shoe_n',cv2.resize(D('shoes02/clothes/mindfront_shoes_oxford_male/Shoes_Oxford_NRM.png'),(1024,1024),interpolation=cv2.INTER_AREA))
