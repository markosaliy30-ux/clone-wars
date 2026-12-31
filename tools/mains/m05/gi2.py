# suit details in the idle pose: smoothing, lapels, belt, knot, tails, headband; UVs; ambient occlusion. Output suit.npz (all rest pose + weights)
from body import *
from scipy.spatial import cKDTree
from scipy.interpolate import splprep,splev
from mathutils.bvhtree import BVHTree
import pickle
M=np.load('poseM.npy');BELT=1.045
def nzz(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def bnd(f):
    e={}
    for q in f:
        for i in range(len(q)):k=(min(q[i-1],q[i]),max(q[i-1],q[i]));e[k]=e.get(k,0)+1
    return np.array([k for k,c in e.items() if c==1])
def nbr(n,f):
    nb=[set() for _ in range(n)]
    for q in f:
        for i in range(len(q)):nb[q[i-1]].add(q[i]);nb[q[i]].add(q[i-1])
    return [np.array(list(x)) for x in nb]
def smooth(v,nb,k,it,mask=None):
    A=np.zeros((len(v),6),int);W_=np.zeros((len(v),6))
    for i,n in enumerate(nb):
        n=n[:6];A[i,:len(n)]=n;W_[i,:len(n)]=1/max(len(n),1)
    m=k if mask is None else k*mask[:,None]
    for i in range(it):
        v=v+m*((v[A]*W_[...,None]).sum(1)-v)
        v=v-m*1.03*((v[A]*W_[...,None]).sum(1)-v) if i%2 else v
    return v
def bsm(v,E,it):                                            # smooth the open edges along themselves
    d={}
    for a,b in E:d.setdefault(a,[]).append(b);d.setdefault(b,[]).append(a)
    k=np.array([i for i in d if len(d[i])==2]);n=np.array([d[i] for i in k]);v=v.copy()
    for _ in range(it):v[k]=.5*v[k]+.25*(v[n[:,0]]+v[n[:,1]])
    return v
def isoclip(q,fn):                                          # keep fn(g)>0; q: v,f,w,g
    g=q['g'];s=fn(g);near_=np.zeros(len(s),bool);L=.0026
    near_=np.abs(s)<L                                            # snap close vertices on to the line
    for _ in range(3):
        if near_.any():
            gr=np.stack([(fn(g[near_]+np.eye(3)[k]*1e-4)-s[near_])/1e-4 for k in range(3)],1)
            break
    s=np.where(near_,0,s);V_=[*q['v']];G_=[*g];W_=[*q['w']];mid={};out=[]
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in mid:
            a,b=k;t=s[a]/(s[a]-s[b]);mid[k]=len(V_);V_.append(q['v'][a]*(1-t)+q['v'][b]*t);G_.append(g[a]*(1-t)+g[b]*t);W_.append(q['w'][a]*(1-t)+q['w'][b]*t)
        return mid[k]
    for f in q['f']:
        p=[]
        for i in range(len(f)):
            a,b=f[i-1],f[i]
            if s[a]*s[b]<0:p.append(cut(a,b))
            if s[b]>=0:p.append(b)
        if len(p)>=3 and max(s[a] if a<len(s) else 0 for a in p)>0:out.append(p)
    ids=np.unique(np.concatenate(out));re=-np.ones(len(V_),int);re[ids]=np.arange(len(ids));r=dict(v=np.array(V_)[ids],g=np.array(G_)[ids],w=np.array(W_)[ids],f=[[int(re[a]) for a in p] for p in out]);r['nb']=nbr(len(r['v']),r['f']);return r
parts={}
S={}
bR=np.load('beltR.npy');cz=.02;Rb=lambda th:np.interp((th+np.pi)%(2*np.pi)-np.pi,bR[:,0],bR[:,1])
beltY=lambda th:BELT-.006*np.cos(th)
for n in('trousers','jacket'):
    q=np.load(f's_{n}.npz');v,f,w=q['vi'],q['f'].tolist(),q['w'];nb=nbr(len(v),f);v=smooth(v,nb,.5,26);v=bsm(v,bnd(f),8);v=smooth(v,nb,.5,2)
    if n=='jacket':
        th=np.arctan2(v[:,0],v[:,2]-cz);r=np.hypot(v[:,0],v[:,2]-cz);rest=np.load('g_jacket.npz')['v'];z=(np.abs(rest[:,1]-BELT)<.045)&(np.abs(rest[:,0])<.3);dy=np.abs(v[:,1]-beltY(th));lim=Rb(th)+.001+np.maximum(0,dy-.017)*1.6;c=z&(r>lim)&(dy<.03);k=np.where(c,lim/r,1);v[:,0]*=k;v[:,2]=cz+(v[:,2]-cz)*k
    S[n]=dict(v=v,f=f,w=w,nb=nb,g=np.load(f'g_{n}.npz')['v'])
    if n=='trousers':S[n]=isoclip(S[n],lambda p:np.where(p[:,1]<.6,p[:,1]-.198,1))
    else:
        def cuff(p):
            o=np.full(len(p),1.)
            for s in'lr':
                a,b=joint[f'joint-{s}-elbow'],joint[f'joint-{s}-hand'];k=(p[:,0]>.25) if s=='l' else (p[:,0]<-.25);o[k]=((.775-(p[k]-a)@(b-a)/((b-a)@(b-a)))*np.linalg.norm(b-a));
            return o
        S[n]=isoclip(isoclip(S[n],cuff),lambda p:np.where(np.abs(p[:,0])<.3,p[:,1]-.793,1))
    q_=S[n];E_=bnd(q_['f']);E_=np.array([e for e in E_ if (n=='trousers' and q_['g'][e[0],1]<.6) or (n=='jacket' and not(q_['g'][e[0],1]>1.4 and abs(q_['g'][e[0],0])<.2))])
    q_['v']=bsm(q_['v'],E_,14)
# skirt and trousers bend with the same weights, so the thigh never comes through; the front middle blends from one leg to the other
T_=S['trousers'];Tg,Tw_=T_['g'],T_['w'];jg,jw=S['jacket']['g'],S['jacket']['w'];sk=(np.clip((1.055-jg[:,1])/.03,0,1)*(np.abs(jg[:,0])<.3))[:,None];wt=[]
for sd in(1,-1):
    k=np.where(Tg[:,0]*sd>.012)[0];u=T_['v'][k];d,j=cKDTree(u).query(S['jacket']['v'],k=10);q=1/(d+.006)**2;q/=q.sum(1,keepdims=True);wt.append((Tw_[k][j]*q[...,None]).sum(1))
sg=ss(-.065,.065,S['jacket']['v'][:,0])[:,None];wn=wt[0]*sg+wt[1]*(1-sg);bk_=(.05*ss(.036,.022,jg[:,2])*ss(1.0,.90,jg[:,1]))[:,None];pe_=np.zeros(len(BN));pe_[bi['pelvis']]=1;wn=wn*(1-bk_)+pe_*bk_;jw=jw*(1-sk)+wn*sk      # back panel trails the front one, so the slit opens
for _ in range(5):jw=np.where(sk>0,.5*jw+.5*np.array([jw[a].mean(0) for a in S['jacket']['nb']]),jw)
S['jacket']['w']=jw/jw.sum(1,keepdims=True)
T_['v']=T_['v']-nm(T_['v'],T_['f'])*((.013+.012*ss(.05,.0,Tg[:,2]))*ss(.77,.84,Tg[:,1]))[:,None]
J_=S['jacket'];Jv,Jf,Jw=J_['v'],J_['f'],J_['w'];Jn=nm(Jv,Jf);bv=BVHTree.FromPolygons(Jv.tolist(),Jf);jt=cKDTree(Jv)
Js=smooth(Jv,J_['nb'],.5,1)
for _ in range(14):Js=.5*Js+.5*np.array([Js[a].mean(0) for a in J_['nb']])
Jsn=nm(Js,Jf)
def near(p,out=1.):
    d,j=jt.query(p,k=8);u=1/(d+.004)**2;u/=u.sum(1,keepdims=True);n=nzz((Jsn[j]*u[...,None]).sum(1));q=np.array([list(bv.find_nearest(Vector(x))[0]) for x in p]);return q,n
# ---- neck edge, ordered from the back centre round one side to the V
E=bnd(Jf);nk=[i for i in np.unique(E) if J_['g'][i,1]>1.42 and abs(J_['g'][i,0])<.16];nk=np.array(nk);P=Jv[nk]
vb=nk[np.argmin(Jv[nk][:,1])];Vb=Jv[vb];print('V point',Vb)
def edge(s):
    a=P[P[:,0]*s>-.004];c=np.array([0,.03]);t=np.arctan2(a[:,0]*s,-(a[:,2]-c[1]));o=np.argsort(t);a=a[o];t=t[o]
    y=[]                                                    # binned mean, then spline
    for u in np.linspace(0,np.pi,26):
        k=np.exp(-((t-u)/.10)**2);y.append((a*k[:,None]).sum(0)/k.sum())
    y=np.array(y);y[0,0]=0;return y
def curve(p,n,sm=1e-4):
    t,_=splprep(np.array(p).T,s=sm,k=3);u=np.linspace(0,1,800);q=np.array(splev(u,t)).T;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];return np.c_[tuple(np.interp(np.linspace(0,L[-1],n),L,q[:,k]) for k in range(3))]
def onfront(x,y):
    h=bv.ray_cast(Vector((x,y,1)),Vector((0,0,-1)));return np.array(h[0])
def strip(c,sgn,w,h,prof,flip=False,lift=0):
    t=nzz(np.gradient(c,axis=0));_,n=near(c);
    for _ in range(4):n[1:-1]=nzz(n[:-2]+2*n[1:-1]+n[2:])
    s=nzz(np.cross(n,t))*sgn;rows=[]
    for a,b in prof:
        p=c+s*(a*w);q,m=near(p);l=(lift(np.linspace(0,1,len(c))) if callable(lift) else np.full(len(c),lift));rows.append(q+m*(b*h+l)[:,None])
    rows=np.array(rows)
    for _ in range(3):rows[:,1:-1]=.25*rows[:,:-2]+.5*rows[:,1:-1]+.25*rows[:,2:]
    k,n_=rows.shape[:2];v=rows.reshape(-1,3);f=[]
    for i in range(k-1):
        for j in range(n_-1):q=[i*n_+j,i*n_+j+1,(i+1)*n_+j+1,(i+1)*n_+j];f.append(q)
    if (nm(v,f)[4*n_:5*n_]*n).sum()<0:f=[q[::-1] for q in f]
    return v,f
PR=[(-.03,-.6),(-.03,.75),(.02,1.),(.27,1.12),(.5,1.15),(.75,1.12),(.98,1.),(1.03,.7),(1.03,-.5)]
hem=.795
front=lambda x0,y0,x1,y1,n:[onfront(x0+(x1-x0)*t+.012*np.sin(np.pi*t),y0+(y1-y0)*t) for t in np.linspace(0,1,n)]
hemy=Jv[np.unique(E)];hy=hemy[(np.abs(hemy[:,0]+.115)<.02)&(hemy[:,1]<.95)&(hemy[:,2]>.05)][:,1].min()+.002;print('front hem',hy)
le=edge(1);re_=edge(-1);x1=-.080;ybl=BELT+.02
A=np.vstack([le[:-2],front(Vb[0]+.004,Vb[1]-.004,x1,ybl,12)[0:],front(x1-.004,BELT-.03,x1-.012,hy,9)])
A=curve(A,150,2e-4);A_v,A_f=strip(A,1,.046,.0055,PR,lift=lambda t:.0035*np.exp(-((t-.48)/.16)**2))
B=np.vstack([re_[:-2],front(Vb[0]-.004,Vb[1]-.004,.080,Vb[1]-.125,9)]);B=curve(B,80,2e-4);B_v,B_f=strip(B,-1,.046,.0045,PR)
o_=np.argsort(A[:,1]);sel=A[o_][:,2]>.05;Ax=lambda y:np.interp(y,A[o_][sel][:,1],A[o_][sel][:,0])
_b=[q for q in B_f if not(all(B_v[a,2]>.06 and B_v[a,1]<Vb[1]+.004 and B_v[a,0]>Ax(B_v[a,1])+.012 for a in q))];_i=np.unique(np.concatenate(_b));_r=-np.ones(len(B_v),int);_r[_i]=np.arange(len(_i))
# the side test: band must lie on the cloth side of the edge
B_v=B_v[_i];B_f=[[int(_r[a]) for a in q] for q in _b]
S['lapA']=dict(v=A_v,f=A_f);S['lapB']=dict(v=B_v,f=B_f)
# ---- belt: two wraps
def ring(rows,n=112):
    a=np.linspace(-np.pi,np.pi,n,endpoint=False);v=[]
    for off,y in rows:
        r=Rb(a)+off(a);v.append(np.c_[np.sin(a)*r,beltY(a)+y(a),cz+np.cos(a)*r])
    k=len(rows);f=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(k-1) for j in range(n)];return np.vstack(v),f
rnd=[(0,-1.03),(.7,-1.),(1.,-.8),(1.1,0),(1.,.8),(.7,1.),(0,1.03)]
w1=ring([(lambda a,o=o:.001+.0055*o+.0006*np.sin(5*a+1),lambda a,h=h:.0200*h-.002) for o,h in rnd]);w2=ring([(lambda a,o=o:.0045+.0055*o+.0005*np.sin(7*a),lambda a,h=h:.0195*h+.0035*np.cos(a+.6)+.001) for o,h in rnd])
S['belt1']=dict(v=w1[0],f=w1[1]);S['belt2']=dict(v=w2[0],f=w2[1])
def ribbon(c,side,w,th=.0035,fold=0,ends=True):
    """flat strap along c; side = width direction per point"""
    n=len(c);t=nzz(np.gradient(c,axis=0));side=nzz(side-(side*t).sum(1,keepdims=True)*t);nr=nzz(np.cross(side,t));w=np.broadcast_to(w,n);pr=[(-1,0),(-.97,.8),(-.6,1.),(-.2,1+fold),(.2,1+fold),(.6,1.),(.97,.8),(1,0),(.97,-.8),(.6,-1.),(.2,-1-fold*0),(-.2,-1),(-.6,-1.),(-.97,-.8)];k=len(pr)
    v=np.stack([c+side*(w*a/2)[:,None]+nr*(th*b/2) for a,b in pr],1).reshape(-1,3);f=[[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(n-1) for j in range(k)]
    if ends:
        f+=[[j,j+1,k-2-j,k-1-j] if False else [j,(j+1)%k,(k-2-j)%k,(k-1-j)%k] for j in range(k//2-1)][:0]
        f.append(list(range(k))[::-1]);f.append([(n-1)*k+j for j in range(k)])
    return v,f,np.repeat(np.linspace(0,1,n),k)
fc=np.array([0,BELT-.006,cz+Rb(0)+.012])                     # knot centre
def arc(p,n):return curve(p,n,0)
# knot: a slanted fold behind, a wrapped band over it, two short shoulders
kn=[]
X=np.array([1.,0,0]);Y=np.array([0,1.,0]);Zz=np.array([0,0,1.])
def bandloop(ax,wd,rx,rz,cen,tw,n=26,th=.006):              # closed flat loop round axis ax
    ax=nzz(ax);u=nzz(np.cross(ax,Zz));t=np.linspace(0,2*np.pi,n,endpoint=False);prf=[(-1,-.4),(-.95,.6),(-.5,1.),(0,1.12),(.5,1.),(.95,.6),(1,-.4)];v=[]
    for a,b in prf:
        k=1-.10*(1-abs(a)**2)*0;v.append(cen+np.cos(t)[:,None]*u*(rx+b*th*.5)*k+np.sin(t)[:,None]*Zz*(rz+b*th*.5)+ax*(a*wd/2)+ax*tw*np.cos(t)[:,None])
    v=np.vstack(v);m=len(prf);f=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(m-1) for j in range(n)];return v,f
def pillow(cen,w,h,d,rz,groove=0,nu=20,nv=12):
    a=np.linspace(-np.pi,np.pi,nu,endpoint=False);b=np.linspace(-1.5,1.5,nv);P=lambda x,e:np.sign(x)*np.abs(x)**e;v=[]
    for q in b:
        x=P(np.cos(q),.55)*P(np.cos(a),.6);y=P(np.cos(q),.55)*P(np.sin(a),.6);z=np.sin(q)*(1-groove*np.exp(-(y/.16)**2)*np.cos(q));v.append(np.c_[x*w/2,y*h/2,z*d/2])
    v=np.vstack(v);c_,s_=np.cos(rz),np.sin(rz);v=np.c_[v[:,0]*c_-v[:,1]*s_,v[:,0]*s_+v[:,1]*c_,v[:,2]]+cen
    f=[[i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j] for i in range(nv-1) for j in range(nu)];f+=[list(range(nu))[::-1],[(nv-1)*nu+j for j in range(nu)]];lab=[0 if i<nv//2 else 1 for i in range(nv-1) for j in range(nu)]+[0,1];return v,f,lab
def two(a,b):return dict(v=np.vstack([a[0],b[0]]),f=a[1]+[[x+len(a[0]) for x in q] for q in b[1]],lab=a[2]+[x+2 for x in b[2]])
S['knot']=two(pillow(fc+[0,0,.003],.074,.034,.026,.30,.35),pillow(fc+[0,-.001,.010],.036,.050,.030,-.28,.25))
def clear(c,m):                                            # keep a strap in front of the suit
    for _ in range(3):
        for i in range(len(c)):
            h=bv.ray_cast(Vector((c[i,0],c[i,1],1)),Vector((0,0,-1)))
            if h[0] is not None:c[i,2]=max(c[i,2],h[0][2]+m)
        z=c[:,2].copy()
        for _ in range(8):z[1:-1]=np.maximum(z[1:-1],0)*.0+.25*z[:-2]+.5*z[1:-1]+.25*z[2:]
        c[:,2]=np.maximum(c[:,2],z)
    c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:];return c
tail={}
for s,L,sp in((1,.285,.060),(-1,.250,.050)):
    k='l' if s>0 else 'r';t=np.linspace(0,1,22)
    c=np.c_[fc[0]+s*(.012+sp*(1-np.exp(-t*2.6))),fc[1]-.004-L*(t**.92),fc[2]+.004+.012*np.sin(t*2.5)-.004*t];c=clear(c,.007);c[:2,2]=np.minimum(c[:2,2],fc[2]+.014)
    sd=np.c_[np.cos(.35*s*(1-t)),np.sin(.35*s*(1-t))*1.,.22*s*np.sin(t*4.5)];v,f,u=ribbon(c,sd,np.interp(t,[0,.12,.3,1],[.024,.036,.040,.040]));S[f'tail_{k}']=dict(v=v,f=f,u=u);tail[f'belt_{k}']=c
# ---- headband
D=np.load('ict.npz');Vh=np.load('head.npz')['V'].astype(float);v0=D['v']
eL,eR=joint['joint-l-eye'],joint['joint-r-eye'];ey=(Vh[21451:22221].mean(0)+Vh[23021:23791].mean(0))/2;s_=.01*1.05;off=(eL+eR)/2-ey*s_;off[0]=0;H=lambda x:x*s_+off
np.savez('headxf.npz',s=s_,off=off)
hq=[[a for a in q if a>=0] for q,m in zip(D['F'],D['mat']) if m<=1];hb=BVHTree.FromPolygons(Vh.tolist(),[q for q in hq if max(q)<11248])
bc=lambda a:6.8+1.75*np.cos(a)+.25*np.cos(2*a)               # band centre height by angle (0 = front)
def hr(a,y):
    o=np.array([0,y,-.5]);d=np.array([np.sin(a),0,np.cos(a)]);h=hb.ray_cast(Vector(o+d*20),Vector(-d));return 20-h[3]
n=96;an=np.linspace(-np.pi,np.pi,n,endpoint=False);rows=[];hf=lambda a:1.62-.22*np.cos(a)*0
PRH=[(0,-1.02),(.8,-1.),(1.1,-.85),(1.25,-.45),(.95,-.1),(1.3,.25),(1.15,.8),(.8,1.),(0,1.02)]
base=np.array([[hr(a,bc(a)+h*1.6) for a in an] for h in np.linspace(-1,1,5)])
for i in range(5):                                            # taut cloth: smooth the outline
    for _ in range(3):base[i]=np.maximum(base[i],(np.roll(base[i],1)+np.roll(base[i],-1))/2)
puff=.10+.42*ss(.55,1.4,np.abs(an))
hv=[]
for o,h in PRH:
    r=np.array([np.interp(h,np.linspace(-1,1,5),base[:,j]) for j in range(n)])+puff+.17*o*(1+.25*np.sin(an*3+h*4))-(0 if o else .35);y=np.array([bc(a) for a in an])+h*1.6*(1-.12*ss(2.2,3.1,np.abs(an)));hv.append(np.c_[np.sin(an)*r,y,-.5+np.cos(an)*r])
hv=np.vstack(hv);hf_=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(PRH)-1) for j in range(n)]
hdv=lambda p:p                                                # head bone is identity-like at idle frame 0; kept in rest pose
HB={};HB['band']=(H(hv),hf_)
yb=bc(np.pi);kb=np.array([0,yb,-.5-(base[2,0]+puff[0]+.25)])
_k=two(pillow(kb+[0,0,-.1],5.6,2.6,1.6,.25,.3),pillow(kb+[0,0,-.5],2.3,3.5,2.0,-.25,.25));HB['bknot']=(H(_k['v']),_k['f']);bklab=_k['lab']
# back of the jacket, unposed, for the tails to lie on
Jr=unlbs(Jv,Jw,M);jb=BVHTree.FromPolygons(Jr.tolist(),Jf);hdw=np.zeros(len(BN));hdw[bi['head']]=1
for s,L,sp in((1,.33,.050),(-1,.27,.058)):
    k='l' if s>0 else 'r';t=np.linspace(0,1,24);p0=H(kb+np.array([.5*s,-.4,-.5]))
    c=np.c_[p0[0]+s*sp*(1-np.exp(-t*2.2))+.006*np.sin(t*6),p0[1]-L*t**.95,p0[2]-.014*np.sin(np.minimum(t*3,1.57))-.004*t]
    for _ in range(3):
        for i in range(len(c)):
            for b_ in(jb,):
                h=b_.ray_cast(Vector((c[i,0],c[i,1],-1)),Vector((0,0,1)))
                if h[0] is not None:c[i,2]=min(c[i,2],h[0][2]-.010)
            h=hb.ray_cast(Vector((np.array([c[i,0],c[i,1],-1])-off)/s_),Vector((0,0,1)))
            if h[0] is not None:c[i,2]=min(c[i,2],h[0][2]*s_+off[2]-.012)
        c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:]
    sd=np.c_[np.ones(24),.25*s*(1-t),.35*np.sin(t*5+s)];v,f,u=ribbon(c,sd,np.interp(t,[0,.15,.4,1],[.016,.028,.034,.035]),.003);HB[f'btail_{k}']=(v,f,u);tail[f'band_{k}']=c
# ---- extra bones (rest pose) for the loose ends
XB=[];bw={}
sp3=np.zeros(len(BN));sp3[bi['pelvis']]=1
for nme,c in tail.items():
    par='pelvis' if nme.startswith('belt') else 'head'
    cr=unlbs(c,np.tile(sp3,(len(c),1)),M) if par=='pelvis' else c
    k=np.linspace(0,len(c)-1,4).round().astype(int);pr=par
    for i in range(3):b=f'{nme[:4]}tail_{nme[-1]}_0{i+1}';XB.append((b,cr[k[i]].tolist(),cr[k[i+1]].tolist(),pr));pr=b
BX=BN+[x[0] for x in XB];bx={b:i for i,b in enumerate(BX)}
def pad(w):return np.hstack([w,np.zeros((len(w),len(XB)))])
def tw(u,nme):
    w=np.zeros((len(u),len(BX)));b0=bx['pelvis' if nme.startswith('belt') else 'head'];b=[bx[f'{nme[:4]}tail_{nme[-1]}_0{i+1}'] for i in range(3)];x=u*3
    cen=[(b0,-.5)]+[(b[i],i+.5) for i in range(3)]
    for (p,a),(q,c) in zip(cen,cen[1:]):
        m=(x>=a)&(x<c);r=ss(a,c,x[m]);w[m,p]+=1-r;w[m,q]+=r
    w[x>=2.5,b[2]]=1;return w
out={}
def nearw(v):
    d,j=jt.query(v,k=6);u=1/(d+.003);u/=u.sum(1,keepdims=True);return (Jw[j]*u[...,None]).sum(1)
for n in('trousers','jacket'):out[n]=dict(v=unlbs(S[n]['v'],S[n]['w'],M),vi=S[n]['v'],f=S[n]['f'],w=pad(S[n]['w']))
for n in('lapA','lapB'):w=nearw(S[n]['v']);out[n]=dict(v=unlbs(S[n]['v'],w,M),vi=S[n]['v'],f=S[n]['f'],w=pad(w))
for n in('belt1','belt2','knot'):v=S[n]['v'];w=np.tile(sp3,(len(v),1));out[n]=dict(v=unlbs(v,w,M),vi=v,f=S[n]['f'],w=pad(w))
for k in'lr':n=f'tail_{k}';v=S[n]['v'];out[n]=dict(v=unlbs(v,np.tile(sp3,(len(v),1)),M),vi=v,f=S[n]['f'],w=tw(S[n]['u'],f'belt_{k}'))
Mh=M[bi['head']]
for n,q in HB.items():
    v=q[0];w=np.tile(hdw,(len(v),1));out[n]=dict(v=v,vi=lbs(v,w,M),f=q[1],w=tw(q[2],f'band_{n[-1]}') if n.startswith('btail') else pad(w))
for n,q in out.items():
    nf=len(q['f'])
    if n in('belt1','belt2'):q['lab']=[(i%112)//28 for i in range(nf)]
    elif n=='band':q['lab']=[(i%96)//24 for i in range(nf)]
    elif 'tail_' in n:q['lab']=[int(i%14>=7) if len(f)==4 else 1 for i,f in enumerate(q['f'])]
    elif n=='knot':q['lab']=S['knot']['lab']
    elif n=='bknot':q['lab']=bklab
    elif n.startswith('lap'):q['lab']=[0]*nf
for n in('jacket','trousers'):
    g=S[n]['g'];q=out[n];c=np.array([g[f].mean(0) for f in q['f']])
    if n=='jacket':
        sl=np.array([q['w'][f][:,[bx[b+s] for b in('upperarm_','lowerarm_') for s in'lr']].sum(1).mean() for f in q['f']])>.5;sl&=np.abs(c[:,0])>.2
        mid=np.where(c[:,1]>1.40,.018,.032);arm_c=np.array([0,0,.022]);q['lab']=[int(a)*(2+2*(x>0))+int(z) for a,x,z in zip(sl,c[:,0],c[:,2]>np.where(sl,.022+np.maximum(0,1.26-c[:,1])*1.5,mid))]
    else:q['lab']=[2*int(x>0)*int(y<.88)+int(z)+4*int(y>=.88) for x,y,z in zip(c[:,0],c[:,1],c[:,2]>.03)]
    q['g']=g
pickle.dump(dict(parts=out,XB=XB,BX=BX),open('suit.pkl','wb'))
from quick import shade;import cv2
hw=np.tile(hdw,(len(Vh),1));hi=lbs(H(Vh),hw,M);sv,sf,_,sw=cloth(*SHOE)
ms=[(out[n]['vi'],out[n]['f']) for n in('trousers','jacket','lapA','lapB','belt1','belt2','knot','tail_l','tail_r','band','bknot','btail_l','btail_r')]+[(hi,hq),(lbs(sv,sw,M),sf)]
R=(70,60,210);wt=(245,245,245);col=[wt,wt,(225,238,245),(225,238,245)]+[R]*9+[(150,175,220),wt]
cv2.imwrite('q.png',np.hstack([shade(ms,y,1100,cols=col) for y in(0,35,90,180)]))
cv2.imwrite('q2.png',np.hstack([shade(ms,y,1000,1.35,1500,cols=col) for y in(0,-30,90,180)]))
