"""Designed adult head: ICT coefficients solved from proportion targets (in SD of the ICT population) around a seeded base.
usage: python shape.py            -> coef.json, head.npz (neutral, smirk), clay.png
Others: from shape import design; c=design(seed,targets); V=v+tensordot(c,I)+sum(e*E)"""
import os;os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np,json,cv2,sys
from ras import *
HERE=os.path.dirname(os.path.abspath(__file__))
D=np.load(HERE+'/ict.npz');v=D['v'].astype(float);I=D['I'].astype(float);E=D['E'].astype(float);En=list(D['En'])
i68=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
T,_f=tris(D['F']);T=T[T.max(1)<11248]
_b=v[:6706]
def _pair(y,z0=-99):
    k=np.where((np.abs(_b[:,1]-y)<.4)&(_b[:,2]>z0))[0];return k[np.argmax(_b[k,0])],k[np.argmin(_b[k,0])]
yb,ym,yc=v[978,1],v[6213,1],v[966,1]
PR=dict(cheek=_pair(yb-3.),jaw=_pair(ym-.3),chin=_pair(yc+1.3),temple=_pair(yb+3.5))
P=lambda V,i:V[i68[i]]
def meas(V):
    m={}
    for k,(a,b) in PR.items():m[k+'W']=V[a,0]-V[b,0]
    m['faceH']=P(V,27)[1]-P(V,8)[1];m['chinH']=P(V,57)[1]-P(V,8)[1];m['chinZ']=P(V,8)[2]-P(V,33)[2]
    m['noseL']=P(V,27)[1]-P(V,33)[1];m['noseW']=P(V,35)[0]-P(V,31)[0];m['noseZ']=P(V,30)[2]-.5*(P(V,31)+P(V,35))[2];m['bridgeZ']=P(V,28)[2]-.5*(P(V,39)+P(V,42))[2]
    m['mouthW']=P(V,54)[0]-P(V,48)[0];m['lipU']=P(V,51)[1]-P(V,62)[1];m['lipL']=P(V,66)[1]-P(V,57)[1]
    m['eyeW']=P(V,45)[0]-P(V,42)[0]+P(V,39)[0]-P(V,36)[0];m['eyeD']=P(V,42)[0]-P(V,39)[0];m['eyeTilt']=P(V,36)[1]+P(V,45)[1]-P(V,39)[1]-P(V,42)[1]
    m['browH']=P(V,19)[1]+P(V,24)[1]-P(V,37)[1]-P(V,44)[1];m['browZ']=.5*(P(V,20)+P(V,23))[2]-.5*(P(V,37)+P(V,44))[2]
    m['philt']=P(V,33)[1]-P(V,51)[1]
    return m
_k=list(meas(v));_m0=np.array(list(meas(v).values()))
_J=np.array([[meas(v+I[j])[k] for k in _k] for j in range(len(I))]).T-_m0[:,None];_sd=np.sqrt((_J**2).sum(1))
def design(seed,targets,amp=.55,w=3.):
    c0=np.random.RandomState(seed).randn(len(I))*amp*np.exp(-np.arange(len(I))/60)
    r=[_k.index(k) for k in targets];A=_J[r]/_sd[r][:,None];t=np.array(list(targets.values()))
    return c0+np.linalg.solve(w*A.T@A+np.eye(len(I)),w*A.T@(t-A@c0))
MR=None
def sym(V,k=.85):
    global MR
    if MR is None:
        from scipy.spatial import cKDTree;MR=cKDTree(v*[-1,1,1]).query(v)[1]
    return V*(1-k/2)+V[MR]*[-1,1,1]*k/2
def expr(V,e):
    for n,x in e.items():V=V+x*E[En.index(n)]
    return V
def clay(V,angs=(0,30,90),S=520,sc=19):
    o=[]
    for a in angs:
        a=np.radians(a);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);q=(V-[0,-1,0])@R.T;n=normals(V,T)@R.T
        z=60-q[:,2];f=60/z*1.05;s=np.c_[S/2+q[:,0]*f*sc,S/2-q[:,1]*f*sc,z]
        T2=np.vstack([T,tris(D['F'][(D['mat']==4)|(D['mat']==6)|(D['mat']==3)*0>0])[0]])
        n=normals(V,T2)@R.T;Z,K,B=raster(s,T2,S,S,0);N=(n[T2[K]]*B[...,None]).sum(2);N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
        sh=np.clip(N@np.array([-.45,.45,.77]),0,1)*170+np.clip(N@np.array([.6,.1,.75]),0,1)*60+20;sh[K<0]=60;o.append(sh)
    return np.hstack(o)
SMIRK=dict(mouthSmile_L=.78,mouthSmile_R=.40,mouthDimple_L=.45,mouthDimple_R=.2,mouthPress_L=.15,mouthPress_R=.1,mouthLeft=.06,cheekSquint_L=.2,eyeSquint_L=.22,eyeSquint_R=.18,browDown_L=.12,browDown_R=.2,browOuterUp_L=.12,eyeBlink_L=.05,eyeBlink_R=.05)
EMILIO=dict(cheekW=-.6,jawW=-.4,chinW=.2,templeW=-.6,faceH=.6,chinH=.5,chinZ=1.2,noseL=-.3,noseW=-2.1,noseZ=-.3,bridgeZ=.9,mouthW=-.5,lipU=1.2,lipL=1.3,eyeW=.8,eyeD=-.1,eyeTilt=.6,browH=-1.6,browZ=1.4,philt=-1.)
S0=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def sculpt(V,jaw=.2,cheek=.25,neck=.07,brow=.18,lips=.16,lid=.15,slim=0.,longer=0.):
    """small hand brushes on top of the coefficients (cm): jaw corner, hollow under the cheekbone, neck width, brow ridge, lip fullness"""
    x,y,z=v.T;a=np.abs(x);sg=np.sign(x);G=lambda cx,cy,cz,r:np.exp(-((a-cx)**2+(y-cy)**2+(z-cz)**2)/(2*r*r));o=V.copy();j=v[i68[4]];j2=v[i68[5]]
    g=G(abs(j[0]),j[1]-.3,j[2],1.5);o[:,0]+=sg*jaw*g;o[:,1]-=.4*jaw*g
    g=G(4.9,v[i68[33],1]-1.0,6.2,1.25);o[:,0]-=sg*cheek*g;o[:,2]-=.7*cheek*g
    g=G(5.6,v[i68[33],1]+1.7,6.6,1.1);o[:,0]+=sg*.5*cheek*g;o[:,2]+=.3*cheek*g
    n=(1-S0(-10.5,-7.,y))*S0(-17,-13,y)*(z<6.5);o[:,0]*=1+neck*n
    b=v[i68[20]];g=np.exp(-((y-b[1]+.25)/.55)**2-((a-2.3)/2.2)**2)*(z>5);o[:,2]+=brow*g;o[:,1]-=.5*brow*g
    n=v[i68[31]];g=G(1.35,n[1]+.3,n[2],.6);o[:,0]-=sg*.10*g
    for n_ in('eyeBlink_L','eyeBlink_R'):o=o+lid*E[En.index(n_)]                # calmer upper lids in every expression
    l=v[i68[57]];g=np.exp(-((y-(l[1]+.35))/.38)**2-(a/1.5)**2)*(z>6);o[:,2]+=lips*g
    ax,y=np.abs(o[:,0]),o[:,1];w=(.35+.65*S0(5,-3,y))*(1-.45*S0(-7.5,-11,y));o[:,0]=np.sign(o[:,0])*(ax-slim*np.maximum(ax-3.,0)*w);o[:,1]-=longer*S0(1.5,-7,y)   # slimmer, slightly longer lower face
    return o
EMILIO_SCULPT=dict(jaw=.17,cheek=.38,neck=.01,slim=.115,longer=.4)
def head(seed,targets,e={},**k):
    if targets is EMILIO:k={**EMILIO_SCULPT,**k}
    return expr(sculpt(sym(v+np.tensordot(design(seed,targets),I,1)),**k),e)
if __name__=='__main__':
    if len(sys.argv)>1:
        rows=[]
        for s in map(int,sys.argv[1].split(',')):
            V=head(s,EMILIO,SMIRK);im=clay(V,(0,30,90),500,19).astype('u1').copy();cv2.putText(im,str(s),(5,30),0,1,255,2);rows.append(im)
        cv2.imwrite('sheet.png',np.vstack([np.hstack(rows[i:i+1]) for i in range(0,len(rows))]))
    else:
        SEED=8;c=design(SEED,EMILIO);N=head(SEED,EMILIO);from skin import vertex_ao,hairfield;W=head(SEED,EMILIO,SMIRK)
        np.savez_compressed('head.npz',neutral=N.astype('f4'),smirk=W.astype('f4'),coef=c,ao=vertex_ao(N,D).astype('f4'),hair=hairfield(v).astype('f4'),smirk_names=np.array(list(SMIRK)),smirk_vals=np.array(list(SMIRK.values())))
        json.dump(dict(seed=SEED,targets=EMILIO,smirk=SMIRK,coef=c.round(5).tolist()),open('coef.json','w'),indent=1);cv2.imwrite('clay.png',np.vstack([clay(N),clay(W)]))
