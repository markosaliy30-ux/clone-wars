"""One smooth upper tooth row: curved strip that follows the ICT dental arch, teeth painted on."""
import numpy as np
W=[.84,.66,.74,.68,.66,.95]      # tooth widths from the midline out, cm
def texture(path):
    import cv2
    H,X=192,1024;half=sum(W);im=np.zeros((H,X,3),'f4');y=np.linspace(0,1,H)[:,None];xs=(np.arange(X)+.5)/X*2*half-half;ax=np.abs(xs);e=np.cumsum([0]+W)
    k=np.clip(np.searchsorted(e,ax)-1,0,len(W)-1);u=(ax-e[k])/np.array(W)[k]            # 0..1 across a tooth
    base=np.array([196,212,222.]);sh=1-.42*(ax/half)**2.2                                # darker toward the corners
    edge=np.minimum(u,1-u)*np.array(W)[k];sep=np.exp(-(edge/.022)**2)*.30+np.exp(-(edge/.09)**2)*.09
    im[:]=base*(sh*(1-sep))[None,:,None]*(.90+.12*np.sin(np.clip(y,0,1)*np.pi)**.5)[...,None]
    gy=.13+.055*(np.abs(u-.5)*2)**2.5;g=np.clip((gy[None]-y)/.03+.5,0,1)[...,None]        # scalloped gum line at the top
    im=im*(1-g)+np.array([104,96,176.])*(.95*sh)[None,:,None]*g
    # tiny notches at the biting edge
    nb=.985-.05*np.exp(-(edge/.07)**2);d=np.clip((y-nb[None])/.012,0,1)[...,None];im=im*(1-d)+np.array([26,22,56.])*d
    cv2.imwrite(path,np.clip(cv2.GaussianBlur(im,(0,0),.7),0,255))
def part(Vs,D,LOD,shift=(0,0,0),scale=1.):
    F=D['F'];a=F[:,0];q=F[(a>=17607)&(a<=18678)];ids=np.unique(q[q>=0]);T=Vs[ids];half=sum(W)
    X=np.linspace(-2.6,2.6,27);Z=np.array([T[np.abs(T[:,0]-x)<.3][:,2].max() for x in X]);c=np.polyfit(X,Z,4);c[[1,3]]=0;f=lambda x:np.polyval(c,x)
    t=np.linspace(0,3.3,400);s=np.r_[0,np.cumsum(np.hypot(np.diff(t),np.diff(f(t))))]
    n={'ultra':8,'high':6,'medium':4,'low':2}[LOD]*len(W);m={'ultra':6,'high':5,'medium':4,'low':3}[LOD]
    S=np.linspace(-half,half,2*n+1);x=np.sign(S)*np.interp(np.abs(S),s,t);z=f(x);yb=T[:,1].min()+.16*(x/2.6)**2;yt=yb+1.55
    e=np.cumsum([0]+W);k=np.clip(np.searchsorted(e,np.abs(S))-1,0,len(W)-1);u=(np.abs(S)-e[k])/np.array(W)[k];bul=.045*np.sin(np.clip(u,0,1)*np.pi)**.7
    v=[];uv=[]
    for j in range(m+1):
        r=j/m                                                                             # 0 top .. 1 biting edge
        for i in range(len(S)):v.append([x[i]*scale,yt[i]*(1-r)+yb[i]*r,z[i]+bul[i]-.16*(1-r)**2-.10*max(0,r-.7)/.3]);uv.append([(S[i]+half)/(2*half)*.998+.001,1-r*.995-.002])
    k=len(S);fs=[[j*k+i,(j+1)*k+i,(j+1)*k+i+1,j*k+i+1] for j in range(m) for i in range(k-1)];uv=np.array(uv);v=np.array(v)+np.array(shift)
    return v,fs,[uv[q] for q in fs]
