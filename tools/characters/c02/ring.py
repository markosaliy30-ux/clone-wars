"""True corkscrew ringlets: a hair ribbon wound round each guide curve. grow() comes from hairgen."""
import numpy as np
from hairgen import ss,nz,resample
def ringlets(C,rng,spt,wm,r0=.54,pitch=2.1,tile=2,budget=1e9):
    vs=[];ns=[];fs=[];us=[];o=0
    for c in C:
        if len(fs)*2>budget:break
        L=np.linalg.norm(np.diff(c,axis=0),axis=1).sum();k=wm*rng.uniform(.66,1.32);r=r0*k;p=pitch*k*rng.uniform(.88,1.15)
        if L<4:continue
        # turns build up over the first few cm so the crown stays smooth
        S=np.linspace(0,L,400);rate=2*np.pi/p*(.25+.75*ss(1.,6.,S));A=np.cumsum(rate)*(S[1]-S[0])+rng.rand()*6.28
        m=max(6,int((A[-1]-A[0])/(2*np.pi)*spt));a=np.linspace(A[0],A[-1],m+1);s=np.interp(a,A,S);t=s/L
        q=np.stack([np.interp(t,np.linspace(0,1,len(c)),c[:,i]) for i in range(3)],1)
        # slow wander so ringlets do not hang like springs
        w1,w2=rng.rand(2)*6.28;tg=nz(np.gradient(q,axis=0));ax=nz(q*[1,0,1]+[0,0,.6]);top=ss(5,12,q[:,1])[:,None];out=nz(ax*(1-top)+nz(q-[0,4,-.5])*top)
        sd=nz(np.cross(tg,out));out=nz(np.cross(sd,tg));am=1.1*ss(.05,.4,t)[:,None]
        q=q+sd*am*np.sin(s/6.3+w1)[:,None]+out*am*.6*np.sin(s/4.9+w2)[:,None]
        rr=r*(.10+.90*ss(.5,6.5,s))*(1-.35*ss(.75,1,t))*(1+.22*np.sin(s*.9+w2)+.12*np.sin(s*2.3+w1))
        rd=sd*np.cos(a)[:,None]+out*np.sin(a)[:,None];P=q+rd*rr[:,None]+out*r*.6
        ht=nz(np.gradient(P,axis=0));wd=nz(np.cross(rd,ht));w=.50*p*rng.uniform(.75,1.25)*(.65+.35*ss(0,4,s))*(1-.72*ss(.86,1,t))
        P0,P1=P-wd*w[:,None]/2,P+wd*w[:,None]/2;nn=nz(rd*.75+out*.65)
        v=np.stack([P0,P1],1).reshape(-1,3);n=np.stack([nz(nn-wd*.3),nz(nn+wd*.3)],1).reshape(-1,3)
        u0=tile*.25+.012;u1=u0+.226;f=[[2*j,2*j+1,2*j+3,2*j+2] for j in range(m)];tv=a/(2*np.pi)/8+rng.randint(8)/8
        if rng.rand()<.5:u0,u1=u1,u0
        us+=[np.array([[u0,1-tv[j]],[u1,1-tv[j]],[u1,1-tv[j+1]],[u0,1-tv[j+1]]]) for j in range(m)]
        vs.append(v);ns.append(n);fs+=[[x+o for x in g] for g in f];o+=len(v)
    return np.vstack(vs),np.vstack(ns),fs,us
