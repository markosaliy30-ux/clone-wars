# rigid armour plates cut from smoothed scans of the body surface; every plate belongs to one bone
import bpy
import numpy as np,cv2
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.ndimage import gaussian_filter,distance_transform_edt
D2=np.pi/180;U=lambda a:np.asarray(a,float)/np.linalg.norm(a)
class Samp:
    """P(t,th): smoothed surface of mesh (v,f). org(t) origin, dr(t,th) unit ray"""
    def __init__(s,v,f,org,dr,t0,t1,nt=70,na=120,a0=-180,a1=180,rmax=.3,rmin=.004,sig=(1.5,2.),hull=False):
        b=BVHTree.FromPolygons(v.tolist(),[list(map(int,q)) for q in f]);s.org,s.dr,s.t0,s.t1,s.a0,s.a1=org,dr,t0,t1,a0,a1;s.per=a1-a0==360
        T=np.linspace(t0,t1,nt);A=np.linspace(a0,a1,na,endpoint=not s.per);R=np.full((nt,na),np.nan)
        for i,t in enumerate(T):
            o=org(t)
            for j,a in enumerate(A):
                d=dr(t,a);h=b.ray_cast(Vector(o+d*rmax),Vector(-d),rmax-rmin)
                if h[0] is not None:R[i,j]=rmax-h[3]
        bad=np.isnan(R)
        if bad.any() and not bad.all():
            R3=np.hstack([R]*3) if s.per else R;b3=np.isnan(R3);ix=distance_transform_edt(b3,return_distances=False,return_indices=True);R3=R3[tuple(ix)];R=R3[:,na:2*na] if s.per else R3
        s.bad=bad.mean();s.R=gaussian_filter(R,sig,mode=('nearest','wrap' if s.per else 'nearest'));s.nt,s.na=nt,na
    def r(s,t,a):
        x=np.clip((t-s.t0)/(s.t1-s.t0)*(s.nt-1),0,s.nt-1.001);y=(a-s.a0)/(s.a1-s.a0)*(s.na if s.per else s.na-1)
        y=y%s.na if s.per else np.clip(y,0,s.na-1.001);i,j=int(x),int(y);u,v=x-i,y-j;j1=(j+1)%s.na if s.per else j+1
        return (1-u)*((1-v)*s.R[i,j]+v*s.R[i,j1])+u*((1-v)*s.R[i+1,j]+v*s.R[i+1,j1])
    def P(s,t,a): return s.org(t)+s.dr(t,a)*s.r(t,a)
    def N(s,t,a):
        dt=(s.t1-s.t0)*.012;n=np.cross(s.P(t+dt,a)-s.P(t-dt,a),s.P(t,a+2.5)-s.P(t,a-2.5));n/=np.linalg.norm(n)+1e-12
        return n if n@s.dr(t,a)>0 else -n
def limb(A,B,e0):
    A,B=np.array(A),np.array(B);d=U(B-A);e0=np.array(e0,float);e0=U(e0-d*(e0@d));return A,B,d,e0
def limb_samp(v,f,A,B,e0,e1h,t0,t1,**k):
    A,B,d,e0=limb(A,B,e0);e1=np.cross(d,e0);e1=e1 if e1@np.array(e1h)>0 else -e1
    s=Samp(v,f,lambda t:A+(B-A)*t,lambda t,a:e0*np.cos(a*D2)+e1*np.sin(a*D2),t0,t1,**k);s.L=np.linalg.norm(B-A);return s
class Mach:
    def __init__(s,q,seed=3):
        s.q=q;s.parts=[];s.cells=[];s.rg=np.random.RandomState(seed)   # q: 0..3 detail level
        s.res=(.050,.050,.017,.0105)[q];s.min=(.0,.0,.0,.0)[q]
    def emit(s,name,v,f,uv,n,bone,mat):
        s.parts.append(dict(name=name,v=np.array(v),f=f,uv=uv,n=np.array(n),bone=bone,mat=mat))
    def plate(s,S,rows,bone,off=.006,th=.008,bev=.0022,crown=0.,mat='plate',tone=0,kind='auto',name='p',res=1.,lod=0,dy=0):
        """rows: (t,angleL,angleR) polyline; dy keeps t in custom units"""
        rows=np.array(rows,float);t=rows[:,0];Ps=[S.P(x,(a+b)/2) for x,a,b in rows];sl=np.r_[0,np.cumsum([np.linalg.norm(Ps[i+1]-Ps[i]) for i in range(len(Ps)-1)])];Lu=sl[-1]
        def width(x):
            a,b=np.interp(x,sl,rows[:,1]),np.interp(x,sl,rows[:,2]);tt=np.interp(x,sl,t);p=[S.P(tt,c) for c in np.linspace(a,b,7)];return sum(np.linalg.norm(p[i+1]-p[i]) for i in range(6))
        Ws=[width(x) for x in sl];Lv=max(Ws);cell=dict(Lu=Lu,Lv=Lv,tone=tone,kind=kind,i=len(s.cells),mat=mat)
        if mat=='plate':s.cells.append(cell)
        if lod>s.q:return
        rs=s.res*res;u=[0,min(bev,Lu*.3)]
        for i in range(len(sl)-1):
            k=max(1,int(np.ceil((sl[i+1]-sl[i])/rs*.8)))
            if s.q==0 and len(sl)<=3:k=1
            u+=[sl[i]+(sl[i+1]-sl[i])*j/k for j in range(1,k+1)]
        u=[x for x in u if x<Lu-min(bev,Lu*.3)*1.4];u+=[Lu-min(bev,Lu*.3),Lu]
        if len(u)>4 and u[2]-u[1]<bev:del u[2]
        if s.q==0:
            u=[x for x in u if x not in(u[1],u[-2])] if len(u)>3 else u
            if len(rows)==2:u=[0,Lu]
        nc=max(1 if s.q<2 else 2,int(np.ceil(Lv/rs)));wmax=np.ptp(rows[:,1:],1).max();nc=max(nc,int(np.ceil(wmax/(40 if s.q>1 else 62 if s.q else 60))))
        V=[];N=[];T=[];nu=len(u);nv=nc+3 if s.q else nc+1;G=np.zeros((nu,nv),int)
        for i,x in enumerate(u):
            a,b=np.interp(x,sl,rows[:,1]),np.interp(x,sl,rows[:,2]);tt=np.interp(x,sl,t);w=max(np.interp(x,sl,Ws),1e-4);bv=min(bev/w,.3);vs=np.r_[0,np.linspace(bv,1-bv,nc+1),1] if s.q else np.linspace(0,1,nc+1)
            for j,y in enumerate(vs):
                an=a+(b-a)*y;p=S.P(tt,an);n=S.N(tt,an);e=i in(0,nu-1) or j in(0,nv-1);o=off-(bev*.75 if e and s.q else 0)+crown*(1-(2*y-1)**2)*(1-(2*x/Lu-1)**4);G[i,j]=len(V);V.append(p+n*o);N.append(n);T.append((y,x/Lu))
        V=np.array(V);N=np.array(N);Nt=N.copy();out={}
        for i in range(nu):
            for j in range(nv):
                if i in(0,nu-1) or j in(0,nv-1):
                    ii,jj=min(max(i,1),nu-2),min(max(j,1),nv-2);d=V[G[i,j]]-(V[G[ii,jj]] if s.q else V.mean(0));d=d-N[G[i,j]]*(d@N[G[i,j]]);d=U(d+1e-9);out[G[i,j]]=d;Nt[G[i,j]]=U(N[G[i,j]]*.62+d*(.78 if s.q else .25))
        F=[[G[i,j],G[i,j+1],G[i+1,j+1],G[i+1,j]] for i in range(nu-1) for j in range(nv-1)]
        q=F[(nu//2-0)*(nv-1)+nv//2 if (nu//2)*(nv-1)+nv//2<len(F) else 0];
        if np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]])@N[q[0]]<0:F=[x[::-1] for x in F]
        # skirt
        ring=[G[0,j] for j in range(nv)]+[G[i,nv-1] for i in range(1,nu)]+[G[nu-1,j] for j in range(nv-2,-1,-1)]+[G[i,0] for i in range(nu-2,0,-1)]
        b0=len(V);V=list(V);Nt=list(Nt);sk=[]
        if mat in('strip','spill') and (s.q<3 or mat=='spill'):
            s.emit(name,V,F,(-1,[np.array([T[k] for k in q]) for q in F]),Nt,bone,mat);return
        for r in ring:V+=[V[r],V[r]-N[r]*th];Nt+=[out[r],out[r]];T+=[T[r],(min(max(T[r][0],min(.3,.011/Lv)),1-min(.3,.011/Lv)),min(max(T[r][1],min(.3,.011/Lu)),1-min(.3,.011/Lu)))]
        m=len(ring)
        for i in range(m):
            a,b=b0+2*i,b0+2*((i+1)%m);q=[a,b,b+1,a+1];sk.append(q)
        q=sk[0];
        if np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]])@out[ring[0]]<0:sk=[x[::-1] for x in sk]
        F=F+sk;s.emit(name,V,F,(cell['i'] if mat=='plate' else -1,[np.array([T[k] for k in q]) for q in F]),Nt,bone,mat)
    def lathe(s,c,n,prof,bone,up=(0,1,0),mat='plate',tone=0,name='d',kind='disc',seg=None,lod=0):
        """prof: list of (r,z,mat|None) outside to centre"""
        n=U(n);a=U(np.cross(up,n));b=np.cross(n,a);R=max(p[0] for p in prof);cell=dict(Lu=2*R,Lv=2*R,tone=tone,kind=kind,i=len(s.cells),mat='plate')
        s.cells.append(cell)
        if lod>s.q:return
        sg=seg or (8,12,20,28)[s.q]
        for mt in dict.fromkeys(p[2] for p in prof[1:]):
            V=[];N=[];F=[];T=[]
            for i in range(1,len(prof)):
                if prof[i][2]!=mt:continue
                (r0,z0),(r1,z1)=prof[i-1][:2],prof[i][:2];nn=U([z1-z0,r0-r1]) if (abs(z1-z0)+abs(r0-r1))>0 else [0,1];o=len(V)
                for k in range(sg):
                    h=2*np.pi*k/sg;d=a*np.cos(h)+b*np.sin(h)
                    for r,z in((r0,z0),(r1,z1)):V.append(c+d*r+n*z);N.append(U(d*nn[0]+n*nn[1]));T.append((.5+.5*r/R*np.cos(h),.5+.5*r/R*np.sin(h)))
                for k in range(sg):
                    q=[o+2*k,o+2*((k+1)%sg),o+2*((k+1)%sg)+1,o+2*k+1]
                    if r1<1e-5:q=[q[0],q[1],q[3]]
                    F.append(q)
            q=F[0];cr=np.cross(np.array(V[q[1]])-V[q[0]],np.array(V[q[2]])-V[q[0]])
            if cr@N[q[0]]<0:F=[x[::-1] for x in F]
            s.emit(name,V,F,(cell['i'] if mt=='plate' else -1,[np.array([T[k] for k in q]) for q in F]),N,bone,mt)
    def tube(s,pts,r,bones,mat='cable',sg=None,name='c',lod=0):
        """round cable; bones = per point (bone,weight) mixes"""
        if lod>s.q:return
        sg=sg or(4,5,6,8)[s.q];pts=np.array(pts);n=len(pts);tg=np.gradient(pts,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);V=[];N=[];F=[];T=[];a=U(np.cross(tg[0],[.3,.2,1]))
        for i in range(n):
            a=U(a-tg[i]*(a@tg[i]));b=np.cross(tg[i],a)
            for k in range(sg):h=2*np.pi*k/sg;d=a*np.cos(h)+b*np.sin(h);V.append(pts[i]+d*r);N.append(d);T.append((k/sg*2,i*.7))
        for i in range(n-1):
            for k in range(sg):F.append([i*sg+k,(i+1)*sg+k,(i+1)*sg+(k+1)%sg,i*sg+(k+1)%sg])
        q=F[0]
        if np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]])@N[q[0]]<0:F=[x[::-1] for x in F]
        s.emit(name,V,F,(-1,[np.array([T[k] for k in q]) for q in F]),N,[b for b in bones for _ in range(sg)],mat)
    # ---------------------------------------------------------------- atlas
    def pack(s,S=2048,pad=5):
        k=2600.
        while 1:
            pos={};x=y=pad;h=0;ok=True;o=sorted(s.cells,key=lambda c:-c['Lu'])
            for c in o:
                w,hh=max(20,int(c['Lv']*k)),max(20,int(c['Lu']*k))
                if x+w+pad>S:x=pad;y+=h+2*pad;h=0
                if w+2*pad>S or y+hh+pad>S:ok=False;break
                pos[c['i']]=(x,y,w,hh);x+=w+2*pad;h=max(h,hh)
            if ok:break
            k*=.97
        s.pos=pos;s.S=S;s.k=k;print('atlas px/m',round(k),'cells',len(pos))
    def uv(s,ci,T):
        if ci<0:return T
        x,y,w,h=s.pos[ci];return np.c_[(x+T[:,0]*w)/s.S,1-(y+T[:,1]*h)/s.S]
    def paint(s,out):
        S=s.S;k=s.k;rg=np.random.RandomState(9)
        def nz(sg,sd):n=gaussian_filter(np.random.RandomState(sd).randn(S,S),sg,mode='wrap');return n/n.std()
        fine,mid,big,br=nz(.8,1),nz(5,2),nz(40,3),nz((.7,14),4)
        H=np.zeros((S,S));C=np.zeros((S,S,3));Ro=np.full((S,S),.45);Me=np.full((S,S),.8)
        TON=[(84,91,100),(54,59,67),(126,131,137),(40,44,50)]
        for c in s.cells:
            x,y,w,h=s.pos[c['i']];p=5;sl=np.s_[y-p:y+h+p,x-p:x+w+p];yy,xx=np.mgrid[-p:h+p,-p:w+p];xx=np.clip(xx,0,w-1)+.5;yy=np.clip(yy,0,h-1)+.5
            mm=1000/k;f,m,b,bs=fine[sl],mid[sl],big[sl],br[sl];col=np.ones(f.shape+(3,))*np.array(TON[c['tone']])[::-1];hh=np.zeros(f.shape)
            if c['kind']=='disc':
                R=w/2;rr=np.hypot(xx-R,yy-R);e=(R-rr)*mm;an=np.arctan2(yy-R,xx-R)
            else:e=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))*mm
            ln=np.zeros(f.shape);bolt=np.zeros(f.shape)
            def line(d,wd=.55):
                nonlocal ln;ln=np.maximum(ln,np.clip(1.3-np.abs(d)/wd,0,1))
            LW,LH=w*mm,h*mm;X,Y=xx*mm,yy*mm;r=np.random.RandomState(c['i']+50)
            if c['kind']!='disc' and min(LW,LH)>26:
                in_=5.;line(e-in_)                                                       # inset seam
                if LH>70 and LW>40:                                                     # a stepped cross seam
                    y0=LH*r.uniform(.3,.7);x0=LW*r.uniform(.35,.65);st=min(9,LW*.15);yl=y0+np.clip(X-x0,-st/2,st/2)*r.choice([-1,1]);line((Y-yl)*(e>in_)+9*(e<=in_))
                if r.rand()<.6 and min(LW,LH)>38:                                          # vent slots
                    vx,vy=LW*r.uniform(.3,.7),LH*r.choice([.24,.78]);
                    for q in range(4):
                        d=np.maximum(np.abs(X-vx-(Y-vy)*.5)-7,np.abs(Y-vy-(q-1.5)*3.1)-.55);bolt=np.minimum(bolt,-np.clip(.6-d,0,1))
                for bx in(9.5,LW-9.5):
                    for by in(9.5,LH-9.5):
                        d=np.hypot(X-bx,Y-by);bolt=np.maximum(bolt,np.clip(1.9-d,0,.8)*(d>.0)-1.*np.clip(1-np.maximum(np.abs(X-bx),np.abs(Y-by)*3),0,1)*(d<1.3));line(d-2.3,.35)
            elif c['kind']=='disc' and LW>18:
                for q in(.55,.82):line((rr/R-q)*R*mm,.5)
                for q in range(6):
                    a0=q*np.pi/3;d=np.hypot(xx-R-np.cos(a0)*R*.69,yy-R-np.sin(a0)*R*.69)*mm;bolt=np.maximum(bolt,np.clip(1.7-d,0,.8))
            wear=np.clip(1.25-e/(1.0+.55*np.clip(m+.6*b,-1,2.5)),0,1)*np.clip(.75+.35*f+.3*m,0,1)
            scr=np.clip(bs-2.1,0,1)*.55;ding=np.clip(m-2.5,0,1)
            dirt=np.clip((np.exp(-np.maximum(e-1.5,0)/7)*.55+.18*b+.12*m),0,.7)
            col=col*(1+.045*bs+.05*b+.03*f)[...,None];col=col*(1-.42*dirt)[...,None]+np.array([20,25,30])*(.22*dirt)[...,None]
            wm=np.clip(wear*.85+scr*.7+ding*.5,0,.92)[...,None];col=col*(1-wm)+np.array([150,152,150])*wm;col*=(1-.8*np.clip(ln+np.clip(-bolt,0,1),0,1))[...,None]
            hh=-1.5*ln+1.7*bolt-.35*scr-.5*ding+.05*bs+.04*f+.12*b;C[sl]=col;H[sl]=hh;Ro[sl]=np.clip(.46+.10*b+.05*m+.18*dirt-.14*wm[...,0]+.2*ln,.25,.9);Me[sl]=np.clip(.72+.25*wm[...,0]-.5*dirt-.5*ln,.1,1)
        cv2.imwrite(out+'/plate.png',np.clip(C,0,255));H=H.astype('f4');gx=cv2.Sobel(H,5,1,0,ksize=3)*.30;gy=cv2.Sobel(H,5,0,1,ksize=3)*.30;n=np.dstack([-gx,gy,np.ones_like(H)]);n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite(out+'/plate_n.png',(n*127.5+127.5)[...,::-1])
        o=np.zeros((S,S,3));o[...,1]=Ro*255;o[...,0]=Me*255;cv2.imwrite(out+'/plate_r.png',o)
