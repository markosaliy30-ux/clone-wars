# split a mesh along an implicit function g (per vertex): returns verts,faces,uvs,weights and the side (+1/-1) of every face
def split(v,f,uv,w,g):
    v=[x for x in v];w=[x for x in w];g=np.where(np.abs(g)<1e-5,1e-5,g);E={};F2=[];U2=[];sd=[]
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in E:
            t=g[a]/(g[a]-g[b]);E[k]=len(v);v.append(v[a]*(1-t)+v[b]*t);w.append(w[a]*(1-t)+w[b]*t)
        return E[k]
    for q,u in zip(f,uv):
        s_=[g[i]>0 for i in q]
        if all(s_) or not any(s_):F2.append(list(q));U2.append(np.asarray(u));sd.append(1 if s_[0] else -1);continue
        for want in(True,False):
            P_=[];Q_=[]
            for a in range(len(q)):
                b=(a+1)%len(q);i,j=q[a],q[b]
                if s_[a]==want:P_.append(i);Q_.append(u[a])
                if s_[a]!=s_[b]:t=g[i]/(g[i]-g[j]);P_.append(mid(i,j));Q_.append(u[a]*(1-t)+u[b]*t)
            if len(P_)>2:F2.append(P_);U2.append(np.array(Q_));sd.append(1 if want else -1)
    return np.array(v),F2,U2,np.array(w),np.array(sd),set(E.values())
def compact(v,f,uv,w,keep,*ex):
    f=[q for q,k_ in zip(f,keep) if k_];uv=[q for q,k_ in zip(uv,keep) if k_];ids=np.unique(np.concatenate(f));re=-np.ones(len(v),int);re[ids]=np.arange(len(ids))
    return (v[ids],[[int(re[i]) for i in q] for q in f],uv,w[ids],re,*[np.asarray(e)[ids] for e in ex])
def nbrs(n,f):
    a=[set() for _ in range(n)]
    for q in f:
        for i in range(len(q)):a[q[i]].add(q[i-1]);a[q[i-1]].add(q[i])
    return [np.array(sorted(x)) for x in a]
def comps(n,f):
    p=list(range(n))
    def r(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    for q in f:
        for a in q[1:]:p[r(a)]=r(q[0])
    return np.array([r(i) for i in range(n)])
aw_=lambda w,k=('upperarm','lowerarm','hand'):w[:,[bi[b] for b in BN if any(b.startswith(x) for x in k)]].sum(1)
HI=LOD in('ultra','high')
# ---- open coat from the hooded jacket: drop the drawstrings, slit the front, push the panels apart, lengthen, pad
cc=comps(len(v),f);big=np.bincount(cc).argmax();v,f,uv,w,_=compact(v,f,uv,w,[cc[q[0]]==big for q in f])
de=set((q[k-1],q[k]) for q in f for k in range(len(q)));nx_={}
for a,b in de:
    if (b,a) not in de:nx_.setdefault(b,[]).append(a)
seen=set()
for a in list(nx_):
    if a in seen:continue
    lp=[a];seen.add(a);c_=nx_[a][0]
    while c_ in nx_ and c_ not in seen:lp.append(c_);seen.add(c_);c_=nx_[c_][0]
    cen=v[lp].mean(0);ext=np.ptp(v[lp],0).max();print('loop',len(lp),cen.round(2),ext.round(3),c_==a)
    if c_==a and 3<=len(lp)<=60 and ext<.13 and abs(cen[0])<.3:                       # slit in the shell: close it
        uvm={i:t for q,u in zip(f,uv) for i,t in zip(q,u) if i in set(lp)};v=np.vstack([v,cen]);w=np.vstack([w,w[lp].mean(0)]);uc=np.mean([uvm[i] for i in lp],0)
        for i in range(len(lp)):f.append([lp[i-1],lp[i],len(v)-1]);uv.append(np.array([uvm[lp[i-1]],uvm[lp[i]],uc]))
waist=nj[1]-.50
nk0=nj[1]+.02;cw=.010+.036*SS(nj[1]-.40,nj[1]-.24,v[:,1])*(1-SS(nj[1]+.03,nj[1]+.06,v[:,1]));g=np.abs(v[:,0])-cw;g=np.where((v[:,2]>nj[2]+.0)&(aw_(w)<.3),g,.05)
v,f,uv,w,sd,edge=split(v,f,uv,w,g);es=np.zeros(len(v));es[list(edge)]=1
v,f,uv,w,_,es=compact(v,f,uv,w,sd>0,es)
cc=comps(len(v),f);big=np.bincount(cc).argmax();v,f,uv,w,_,es=compact(v,f,uv,w,[cc[q[0]]==big for q in f],es);print('coat verts',len(v))
adj=nbrs(len(v),f);yb=v[:,1].min();A=aw_(w)
opn=-.036*SS(nj[1]-.40,nj[1]-.24,v[:,1])*(1-SS(nj[1]+.03,nj[1]+.06,v[:,1]))+np.interp(v[:,1],[yb,nj[1]-.42,nj[1]-.16,nj[1]-.02,nj[1]+.06],[.088,.070,.058,.062,.066])
fr_=SS(nj[2]-.03,nj[2]+.07,v[:,2])*(1-SS(.2,.6,A));ax=np.abs(v[:,0]);v[:,0]+=np.sign(v[:,0])*fr_*opn*np.clip(1-ax/.21,0,1)
v[:,2]+=.012*fr_+0;lo=SS(nj[1]-.30,yb,v[:,1])*(1-SS(.1,.4,A));v[:,1]-=.115*lo*(1-SS(.2,.5,A))             # longer hem
v[:,0]*=1+.03*(1-SS(.1,.5,A));v[:,2]=nj[2]+(v[:,2]-nj[2])*(1+.05*(1-SS(.1,.5,A)))
hk=np.exp(-(v[:,0]/.06)**4)*(v[:,2]<nj[2]-.03)*SS(nj[1]-.16,nj[1]-.11,v[:,1])*SS(nj[1]+.02,nj[1]-.01,v[:,1])            # flatten the crease in the hood
for _ in range(25):v=v+(.6*hk)[:,None]*(np.array([v[a].mean(0) for a in adj])-v)
# edge loops made smooth
for sg in(1,-1):
    e=np.where((es>0)&(np.sign(v[:,0])==sg))[0];e=e[np.argsort(v[e,1])]
    for _ in range(4):
        k_=np.exp(-((v[e,1][:,None]-v[e,1][None])/.035)**2);k_/=k_.sum(1,keepdims=True);v[e,0]=k_@v[e,0];v[e,2]=k_@v[e,2]
sk_=(1-es)*np.maximum(SS(nj[2]+.02,nj[2]+.06,v[:,2])*SS(.17,.12,np.abs(v[:,0]))*SS(nj[1]-.30,nj[1]-.24,v[:,1])*SS(nj[1]+.02,nj[1]-.01,v[:,1]),0)
for _ in range(6):v=v+(.6*sk_)[:,None]*(np.array([v[a].mean(0) for a in adj])-v)
for _ in range(3):v=v+.5*(1-es)[:,None]*(np.array([v[a].mean(0) for a in adj])-v)
N0=nm(v,f);A=aw_(w)
# channel coordinate: height on the body, length along the sleeve
def armc(p,s_):
    a,b,c=[joint[f'joint-{s_}-{k}'] for k in('shoulder','elbow','hand')];L1,L2=np.linalg.norm(b-a),np.linalg.norm(c-b);t1=(p-a)@(b-a)/L1;t2=(p-b)@(c-b)/L2
    return np.where(t2>0,L1+np.maximum(t2,0),np.minimum(t1,L1)),L1,L2
sl=np.where(v[:,0]>0,armc(v,'l')[0],armc(v,'r')[0]);CH=.088
hd_=SS(nj[1]-.005,nj[1]+.03,v[:,1])*(1-SS(.3,.6,A));hd_=np.maximum(hd_,SS(nj[2]-.06,nj[2]-.10,v[:,2])*SS(nj[1]-.13,nj[1]-.09,v[:,1])*(1-SS(.2,.5,A)))
isarm=A>.55
arg=np.where(isarm,sl/CH,(v[:,1]-yb)/CH);arg=arg+.24*np.sin(1.7*arg+.6)+.10*noise3(v,5.,9.,2);pf_=np.abs(np.sin(np.pi*arg))**.8
no_=noise3(v,14.,3.,2)*.0035
v=v+N0*((.004+(.0125 if HI else .009)*pf_*(1-hd_)*np.where(np.abs(A-.55)<.2,.75,1)+no_+.008*hd_)*(1-.45*es))[:,None]
# UVs from the same coordinate so the stitched seam texture lines up at every level
cuvs=[];cm=[]
eN=[joint[f'joint-{k}-hand']-joint[f'joint-{k}-elbow'] for k in 'lr']
for q,u in zip(f,uv):
    p=v[q]
    if hd_[q].mean()>.5:cm.append(1);cuvs.append(np.asarray(u)*16);continue
    cm.append(0)
    if A[q].mean()>.55:
        s_='l' if p[:,0].mean()>0 else 'r';a_=joint[f'joint-{s_}-elbow'];ax_=eN[s_=='r']/np.linalg.norm(eN[s_=='r']);r1=np.cross(ax_,[0,0,1.]);r1/=np.linalg.norm(r1);r2=np.cross(ax_,r1);an=np.arctan2((p-a_)@r1,(p-a_)@r2)*.07;per=2*np.pi*.07;vv_=sl[q]/CH
    else:an=np.arctan2(p[:,0],p[:,2]-nj[2])*.18;per=2*np.pi*.18;vv_=(v[q,1]*0+(arg*1.)[q])
    an=an-np.round((an-an[0])/per)*per;cuvs.append(np.c_[an/.35,vv_/4])
add('coat',v,f,cuvs,w,['coat','hood'],mi=cm,ratio=dict(ultra=.95,high=.5,medium=.27,low=.115))
coat_v,coat_f=v.copy(),f
# ---- metal zip tape down both edges, and snaps on the wearer's left placket
Zv=[];Zf=[];Zu=[];Zw=[];Sv=[];Sf=[];Sw=[]
for sg in(1,-1):
    e=np.where((es>0)&(np.sign(v[:,0])==sg)&(v[:,1]<nj[1]+.03))[0];e=e[np.argsort(v[e,1])];y0,y1=v[e,1].min()+.012,nj[1]-.088;n_=dict(ultra=60,high=40,medium=22,low=12)[LOD];ys=np.linspace(y0,y1,n_)
    C_=np.c_[np.interp(ys,v[e,1],v[e,0]),ys,np.interp(ys,v[e,1],v[e,2])];Wc=np.stack([np.interp(ys,v[e,1],w[e,k]) for k in range(len(BN))],1);b0=len(Zv)
    for i in range(n_):
        c_=C_[i];Zv+=[c_+[sg*.008,0,.0075],c_+[-sg*.005,0,.0065],c_+[-sg*.004,0,-.004]];Zw+=[Wc[i]]*3
    for i in range(n_-1):
        for k in(0,1):
            a_=b0+3*i+k;q=[a_,a_+1,a_+4,a_+3];Zf.append(q if sg<0 else q[::-1]);t0,t1=ys[i]/.02,ys[i+1]/.02;uu=[[k*.5,t0],[k*.5+.5,t0],[k*.5+.5,t1],[k*.5,t1]];Zu.append(np.array(uu if sg<0 else uu[::-1]))
    # pull tab at the bottom of one side
from scipy.spatial import cKDTree as KT
kt=KT(v);m_=dict(ultra=14,high=10,medium=6,low=6)[LOD]
for sg in(1,-1):
    e=np.where((es>0)&(np.sign(v[:,0])==sg))[0];e=e[np.argsort(v[e,1])]
    for y in np.arange(yb-.115+.07,nj[1]-.07,.105):
        c0=np.array([np.interp(y,v[e,1],v[e,0])+sg*.026,y,np.interp(y,v[e,1],v[e,2])]);d_,j=KT(v[:,:2]+(v[:,2:3]<nj[2])*9).query(c0[:2],k=6);wt=1/(d_+1e-3);wt/=wt.sum();c0[2]=(v[j,2]*wt).sum();n_=(N0[j]*wt[:,None]).sum(0);n_/=np.linalg.norm(n_);t1=np.cross(n_,[0,1,0]);t1/=np.linalg.norm(t1);t2=np.cross(n_,t1);ww=(w[j]*wt[:,None]).sum(0);b0=len(Sv)
        for rr,hh in((.0082,-.002),(.0078,.0045),(.0045,.0062)):
            for k in range(m_):a_=2*np.pi*k/m_;Sv.append(c0+(t1*np.cos(a_)+t2*np.sin(a_))*rr+n_*hh);Sw.append(ww)
        Sv.append(c0+n_*.0056);Sw.append(ww)
        for l in(0,1):
            for k in range(m_):a_,b_=b0+l*m_+k,b0+l*m_+(k+1)%m_;Sf.append([a_,b_,b_+m_,a_+m_][::-1])
        for k in range(m_):Sf.append([b0+2*m_+k,b0+2*m_+(k+1)%m_,b0+3*m_][::-1])
add('zip',np.array(Zv),Zf,Zu,np.array(Zw),'zip',nodec=1)
add('snap',np.array(Sv),Sf,[np.zeros((len(q),2)) for q in Sf],np.array(Sw),'snap',nodec=1)
# ---- shirt and tie -> white collar, dark green tie, black V-neck jumper pulled down over the trousers
v,f,uv,w=cloth(P+'shirts02/clothes/elvs_male_shirt_tie_tucked1','mens_shirt_tie_tuck_elv1f.obj','elvs_male_shirt_tie_tucked1.mhclo')
cc=comps(len(v),f);cnt=np.bincount(cc);body=cnt.argmax();tie=[k for k in np.where(cnt==128)[0]][0]
tv,tf,tu,tw,_=compact(v,f,uv,w,[cc[q[0]]==tie for q in f]);v,f,uv,w,_=compact(v,f,uv,w,[cc[q[0]]==body for q in f])
print('shirt y',v[:,1].min(),v[:,1].max(),'nj',nj,'tie',tv.min(0),tv.max(0))
A=aw_(w);adj=nbrs(len(v),f);bl=SS(nj[1]-.03,nj[1]-.07,v[:,1])                     # iron out the breast pockets, leave the collar alone
for _ in range(10):v=v+(bl*.6)[:,None]*(np.array([v[a].mean(0) for a in adj])-v)
v=v+nm(v,f)*(.006*bl)[:,None]
VY=nj[1]-.150;isf=v[:,2]>nj[2]+.0
g=np.where(isf&(A<.4),np.abs(v[:,0])-np.maximum(v[:,1]-VY,-.02)*.50,np.where(v[:,1]>nj[1]+.012,-.01,.05))
g=np.where(v[:,1]>nj[1]-.0,np.minimum(g,(nj[1]+.012-v[:,1])*1.),g)
v,f,uv,w,sd,edge=split(v,f,uv,w,g);es=np.zeros(len(v));es[list(edge)]=1;A=aw_(w)
sv_,sf_,su_,sw_,_=compact(v,f,uv,w,sd<0)
add('shirt',sv_,sf_,[u*6 for u in su_],sw_,'shirt',ratio=dict(ultra=1,high=1,medium=.8,low=.5))
jv,jf,ju,jw,_,je=compact(v,f,uv,w,[s_>0 and A[q].mean()<.6 for s_,q in zip(sd,f)],es)
cc=comps(len(jv),jf);big=np.bincount(cc).argmax();jv,jf,ju,jw,_,je=compact(jv,jf,ju,jw,[cc[q[0]]==big for q in jf],je)
hem=jv[:,1].min();N_=nm(jv,jf);lo=SS(hem+.17,hem+.02,jv[:,1]);jv=jv+N_*(.006+.012*lo)[:,None]
jv[:,1]-=.05*SS(hem+.15,hem,jv[:,1])
RIB=jv[:,1].min()+.062;n0=len(jv);jv,jf,ju,jw,sd2,_e=split(jv,jf,ju,jw,jv[:,1]-RIB);je=np.r_[je,np.zeros(len(jv)-n0)];Nj=nm(jv,jf)
jv=jv+Nj*(.009*np.exp(-((jv[:,1]-RIB-.022)/.02)**2)-.003*(jv[:,1]<RIB+.001))[:,None];JM=[0 if s_>0 else 1 for s_ in sd2]     # blouse over a tighter ribbed hem
JU=[]
for q in jf:
    p=jv[q];an=np.arctan2(p[:,0],p[:,2]-nj[2])*.17;an=an-np.round((an-an[0])/(2*np.pi*.17))*2*np.pi*.17;JU.append(np.c_[an/.08,p[:,1]/.08] if JM[len(JU)]==0 else np.c_[p[:,1]/.1,an/.052])
add('jumper',jv,jf,JU,jw,['jumper','rib'],mi=JM,ratio=dict(ultra=1,high=1,medium=.7,low=.35),sub1=HI)
# ribbed trim along the V
e=np.where((je>0)&(jv[:,2]>nj[2]+.01)&(jv[:,1]<nj[1]+.01))[0];Rv=[];Rf=[];Ru=[];Rw=[]
for sg in(1,-1):
    y0=jv[e,1].min();ee=e[(np.sign(jv[e,0])==sg)|(jv[e,1]<y0+.002)];ee=ee[np.argsort(jv[ee,1])];n_=16 if HI else 9;ys=np.linspace(y0,jv[ee,1].max(),n_);b0=len(Rv)
    for i,y in enumerate(ys):
        c_=np.array([np.interp(y,jv[ee,1],jv[ee,0]) if i else 0,y,np.interp(y,jv[ee,1],jv[ee,2])]);ww=jw[ee[np.argmin(np.abs(jv[ee,1]-y))]];nn_=np.array([sg*.35,0,1.]);nn_/=np.linalg.norm(nn_);o_=np.array([sg*.9,-.42,-.18]);o_/=np.linalg.norm(o_)
        if i==0:o_=np.array([0,-1.05,.1])
        Rv+=[c_-o_*.003+nn_*-.002,c_-o_*.001+nn_*.0045,c_+o_*.015+nn_*.0045,c_+o_*.017-nn_*.003];Rw+=[ww]*4
    for i in range(n_-1):
        for k in range(3):a_=b0+4*i+k;q=[a_,a_+1,a_+5,a_+4];uu=np.array([[k/3,ys[i]/.05],[(k+1)/3,ys[i]/.05],[(k+1)/3,ys[i+1]/.05],[k/3,ys[i+1]/.05]]);Rf.append(q if sg>0 else q[::-1]);Ru.append(uu if sg>0 else uu[::-1])
add('trim',np.array(Rv),Rf,Ru,np.array(Rw),'rib',nodec=1)
# tie: in front of the shirt, tucked behind the jumper below the V
tv[:,1]+=.008;ge=np.minimum((tv[:,1]-VY)*.5-np.abs(tv[:,0])+.006,9)          # clip to the V, sink the rim under the ribbed trim
tv,tf,tu,tw,sd_,_e=split(tv,tf,tu,tw,ge);keep=sd_>0;ge=(tv[:,1]-VY)*.5-np.abs(tv[:,0])
sk_=KT(sv_[:,:2]+(sv_[:,2:3]<nj[2])*9);d_,j_=sk_.query(tv[:,:2],k=3);zs=(sv_[j_,2]/(d_+1e-3)).sum(1)/(1/(d_+1e-3)).sum(1);k_=SS(-.004,.016,ge)*1.;back_=tv[:,2]<zs+.002
tv[:,2]=np.where(ge<.016,np.minimum(tv[:,2],zs+.004+k_*(tv[:,2]-zs-.004)),tv[:,2]+.002)
tv,tf,tu,tw,_=compact(tv,tf,tu,tw,keep);add('tie',tv,tf,[np.c_[tv[q][:,0]/.03,tv[q][:,1]/.03] for q in tf],tw,'tie',nodec=1,sub1=HI)
v,f,uv,w=cloth(P+'pants02/clothes/mindfront_male_trousers_2','m_trousers_02.obj','mindfront_male_trousers_2.mhclo');v=v+nm(v,f)*.003
add('pants',v,f,uv,w,'pants',ratio=dict(ultra=1,high=.58,medium=.28,low=.15))
v,f,uv,w=cloth(P+'shoes02/clothes/mindfront_shoes_oxford_male','shoes_oxford_male.obj','mindfront_shoes_oxford_male.mhclo');shoe_min=v[:,1].min();print('shoes',shoe_min)
add('shoes',v,f,uv,w,'shoe',ratio=dict(ultra=1,high=.7,medium=.42,low=.17))
