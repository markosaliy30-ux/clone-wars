import numpy as np,cv2,sys,json
from cfgm import *
from ras import *
sys.path.insert(0,EH)
def nrm(h,k,path):
    gx=cv2.Sobel(h,5,1,0,ksize=3)*k;gy=cv2.Sobel(h,5,0,1,ksize=3)*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite(path,(n*127.5+127.5)[...,::-1])
def tn(N,s,seed):
    n=np.random.RandomState(seed).randn(N,N);f=np.fft.fft2(n);k=np.fft.fftfreq(N);q=np.exp(-(k[:,None]**2+k[None]**2)*2*(np.pi*s)**2);z=np.fft.ifft2(f*q).real;return (z/z.std()).astype('f4')
which=sys.argv[1] if len(sys.argv)>1 else 'all'
if which in('all','skin'):
    import skin;H=np.load(EH+'/head.npz');kw=json.load(open(EH+'/skin_args.json')) if os.path.exists(EH+'/skin_args.json') else {}
    kw.update(hair_col=(206,207,212),scalp=.85);skin.skin('tex',H['neutral'],H['ao'] if 'ao' in H.files else None,**kw)
if which in('all','hair'):
    D=np.load('ict.npz');v=D['v'].astype(float);import skin;hf=np.where(np.arange(len(v))<11248,skin.hairfield(v),-9.)
    A=1024;T,_=tris(D['F']);T=T[T.max(1)<11248];uv=huv(v);t=T[(uv[T].min((1,2))>0)&(uv[T].max((1,2))<1)&(hf[T].max(1)>-2)]
    P=np.c_[uv*A,np.zeros(len(uv))];P[:,1]=A-P[:,1];Z,K,B=raster(P,t,A,A,0);h=(hf[t[K]]*B).sum(2)*(K>=0)-9*(K<0);y=(v[t[K],1]*B).sum(2);z=(v[t[K],2]*B).sum(2)
    h=h.astype('f4');h=h+.30*tn(A,9,1)+.18*tn(A,3,2);d=np.clip((h+.05)/1.0,0,1);d=d*d*(3-2*d);low=np.clip((y+4)/8,0,1)       # faded nape and sides
    out=np.zeros((2*A,2*A,4),'f4');g=tn(A,1.15,3);g2=tn(A,1.5,4)
    for i,(den,sh) in enumerate(((.99,.90),(.82,.95),(.62,.98),(.42,1.04))):
        th=np.quantile(g,1-den)+0;keep=d*(1 if i==0 else (.35+.65*low));loc=g-th-(1-keep)*3.2+(.25 if i==0 else 0);al=np.clip(.5+loc*1.6,0,1)
        lum=np.clip(sh*(1+.045*g2+.03*g+.025*tn(A,14,6)),0,1.12);c=np.array([240,234,230])*lum[...,None]*.93
        oy,ox=(i//2)*A,(i%2)*A;out[oy:oy+A,ox:ox+A]=np.dstack([c,al*255])
    cv2.imwrite('tex/hair.png',np.clip(out,0,255))
if which in('all','coat'):
    from coat import *;N=2048;ns={}
    exec(open('base_part.py').read().split('def cloth')[0].split("def nm")[0]) if 0 else None
    f=[];ft=[];t=[]
    for l in open('packs/shirts01/clothes/toigo_fisherman_sweater/sweater_fisherman.obj'):
        if l.startswith('vt '):t.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '):ft.append([int(x.split('/')[1])-1 for x in l.split()[1:]])
    t=SW(np.array(t));m=np.zeros((N,N),'u1')
    for q in ft:
        if t[q,1].max()<.38+.67*.92:cv2.fillPoly(m,[np.round(np.c_[t[q,0],1-t[q,1]]*N).astype(int)],1)
    dist=cv2.distanceTransform(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5))),cv2.DIST_L2,5)
    yy,xx=np.mgrid[:N,:N].astype('f4');U,Vv=(xx+.5)/N,1-(yy+.5)/N
    tw=np.sin((xx+yy)*2*np.pi/6.)*.6+.35*np.sin((xx-yy)*2*np.pi/6.);fz=tn(N,1.2,1);bl=tn(N,22,2);md=tn(N,5,3)
    base=np.array([35,21,16.]);L=1+.035*tw+.05*fz+.045*md+.045*bl;H=.30*tw+.30*fz+.12*md
    dash=(np.sin((xx+yy)*2*np.pi/15)>-.35)
    def stitch(d,w0=8.,on=1):                 # groove at the seam, row of stitches beside it
        global L,H
        gr=np.exp(-(d/2.2)**2)*on;L=L*(1-.45*gr);H=H-3.2*gr;st=np.exp(-((d-w0)/1.3)**2)*on*dash;L=L*(1+.55*st)*(1-.18*np.exp(-((d-w0)/3.)**2)*on);H=H+1.4*st+.9*np.exp(-((d-w0/2)/3.5)**2)*on
    stitch(np.where(m>0,dist,99))
    def rc(R):return (U>=R[0])&(U<=R[0]+R[2])&(Vv>=R[1])&(Vv<=R[1]+R[3]),(U-R[0])/R[2],(Vv-R[1])/R[3]
    on,u,w=rc(R_SK)
    for us in(.27,.52,.77):stitch(np.abs(u-us)*R_SK[2]*N,7.,on)
    stitch(w*R_SK[3]*N,22.,on);stitch((1-u)*R_SK[2]*N,16.,on);L=L*np.where(on,1-.28*np.clip((w-.86)/.14,0,1)+.0,1)
    on,u,w=rc(R_CO);stitch((1-u)*R_CO[2]*N,14.,on);stitch(np.abs(w-.60)*R_CO[3]*N,12.,on);L=L*np.where(on&(w>.70),.62,1)*np.where(on,1-.35*np.clip((.22-w)/.12,0,1),1)
    on,u,w=rc(R_BE);stitch(np.abs(w-.27)*R_BE[3]*N,5.,on);stitch(np.abs(w-.73)*R_BE[3]*N,5.,on);L=L*np.where(on,.80,1)
    on,u,w=rc(R_FL);stitch(np.abs(w-.05*.42)*R_FL[3]*N,13.,on)
    for s in(1,-1):
        on,u,w=rc(R_CU[s]);L=L*np.where(on,.92,1)
    cv2.imwrite('tex/coat.png',np.clip(base*L[...,None],0,255));nrm(H.astype('f4'),.16,'tex/coat_n.png')
if which in('all','small'):
    N=512;y,x=np.mgrid[:N,:N].astype('f4');wv=np.where(((x//4)+(y//4))%2>0,np.abs(np.sin(x*np.pi/4)),np.abs(np.sin(y*np.pi/4))).astype('f4');n1=tn(N,1.,1);n2=tn(N,9,2)
    cv2.imwrite('tex/blind.png',np.clip(np.array([21,18,18.])*(.80+.35*wv+.10*n1+.10*n2)[...,None],0,255));nrm(wv*.8+n1*.25,.45,'tex/blind_n.png')
    tone=np.load('tex/tone.npy')
    s=cv2.imread('packs/system/skins/young_caucasian_male/young_lightskinned_male_diffuse.png').astype('f4');s=cv2.resize(s[int(.79*2048):,int(.34*2048):int(.76*2048)],(1024,512));cv2.imwrite('tex/hand.png',np.clip(s*(tone/np.median(s.reshape(-1,3),axis=0))*.96,0,255))
    s=cv2.imread('packs/pants01/clothes/toigo_wool_pants/Pants_wool.png').astype('f4');print('pants tex',s.shape);g=s.mean(2);g=g/np.median(g);S=1024;g=cv2.GaussianBlur(cv2.resize(g,(S,S),interpolation=3),(0,0),9);yy,xx=np.mgrid[:S,:S];tw=np.sin((xx+yy)*2*np.pi/4.).astype('f4');g=(1+.12*np.clip(g-1,-.8,.8))*(1+.03*tw+.03*tn(S,.9,5)+.03*tn(S,16,6));cv2.imwrite('tex/pants.png',np.clip(np.array([36,31,30.])*g[...,None],0,255));nrm((tn(S,.9,5)*.4+tw*.3).astype('f4'),.25,'tex/pants_n.png')
    s=cv2.imread('packs/shoes01/clothes/culturalibre_male_boots/boot.png').astype('f4');print('boot tex',s.shape);g=cv2.resize(s.mean(2),(S,S),interpolation=3);g=g/np.median(g[g>8]);cv2.imwrite('tex/shoe.png',np.clip(np.array([33,28,28.])*np.clip(g,.25,2.2)[...,None]**.9,0,255));l=cv2.GaussianBlur(g,(0,0),1.);nrm(np.clip(l,.2,2).astype('f4')*2,.5,'tex/shoe_n.png')
