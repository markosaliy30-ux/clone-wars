_sv=cloth(P+'shoes02/clothes/culturalibre_sneakers','sneakers.obj','culturalibre_sneakers.mhclo')[0];_dy=_sv[:,1].min()-dict(ultra=.0003,high=.0003,medium=-.0002,low=-.0028)[LOD];V[:,1]-=_dy
for _j in joint:joint[_j]=joint[_j]-np.array([0,_dy,0])
import glob,os
SD=P+'shirts01/clothes/toigo_fisherman_sweater';ob_=[os.path.basename(x) for x in glob.glob(SD+'/*.obj')][0];mh_=[os.path.basename(x) for x in glob.glob(SD+'/*.mhclo')][0]
v,f,uv,w=cloth(SD,ob_,mh_)
nj=joint['joint-neck'];adj=[set() for _ in v]
for q in f:
    for a in range(len(q)):adj[q[a]].add(q[a-1]);adj[q[a-1]].add(q[a])
adj=[np.array(list(x)) for x in adj]
SS=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
aw=w[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand','clav'))]].sum(1)
yy=v[:,1]/nj[1];k_=(1-SS(.90,.97,yy))*(1-SS(.1,.5,aw))+.3*SS(.5,.9,aw)
fe_={}
for q in f:
    for a in range(len(q)):
        e_=tuple(sorted((q[a],q[a-1])));fe_[e_]=fe_.get(e_,0)+1
bd=np.zeros(len(v),bool)
for e_,c_ in fe_.items():
    if c_==1:bd[list(e_)]=True
k_[bd]*=.15
def lap(v,k,n):
    for _ in range(n):v=v+(k*.6)[:,None]*(np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)])-v)
    return v
# close stray small holes
import collections
ed_=collections.defaultdict(list)
for q in f:
    for a in range(len(q)):
        e_=(q[a-1],q[a])
        if fe_[tuple(sorted(e_))]==1:ed_[e_[1]].append(e_[0])
seen=set();loops=[]
for st in list(ed_):
    if st in seen:continue
    lp=[st];seen.add(st);c_=st
    while ed_.get(c_):
        nx_=[x for x in ed_[c_] if x not in seen]
        if not nx_:break
        c_=nx_[0];seen.add(c_);lp.append(c_)
    loops.append(lp)
print('loops',[(len(l),v[l].mean(0).round(2).tolist(),np.ptp(v[l],axis=0).round(2).tolist()) for l in loops])
for l in loops:
    if len(l)<9:f.append(l[::-1] if False else l);uv.append(np.zeros((len(l),2)))
pv_,pf_,_,_=cloth(P+'pants02/clothes/punkduck_male_classic_jeans','male-classic-jeans.obj','punkduck_male_classic_jeans.mhclo')
v=lap(v,k_,60 if len(v)>3000 else 30)
# loose straight cut: fill the torso out to a relaxed oval
ty=(1-SS(.88,.96,yy))*(1-SS(.05,.4,aw));cz=np.array([0,0,.005])
lw=1-SS(.62,.90,yy);rad=np.hypot(v[:,0]/(.150+.028*lw),(v[:,2]-cz[2])/(.110+.030*lw));gr=np.where(rad<1,1/np.maximum(rad,.3),1);gr=1+(np.clip(gr,1,1.7)-1)*ty;v[:,0]*=gr;v[:,2]=(v[:,2]-cz[2])*gr+cz[2]
v=lap(v,k_*(~bd),8)
# longer hem that clears the jeans, lower crew neck, roomier sleeves
hem=v[(aw<.1),1].min();t_=1-SS(hem,hem+.28,v[:,1]);t_*=(1-SS(.05,.4,aw));v[:,1]-=.05*t_
pn_=nm(pv_,pf_);kt_=cKDTree(pv_)
for _ in range(2):
    d_,i_=kt_.query(v);e_=((v-pv_[i_])*pn_[i_]).sum(1);k=(aw<.3)&(e_<.009)&(v[:,1]<pv_[:,1].max()+.02);v[k]+=(pn_[i_]*[1,0,1]*(.009-e_)[:,None])[k];v=lap(v,.5*(aw<.3)*(~bd)*(v[:,1]<pv_[:,1].max()+.06),2)
ct0=nj[1]-.055;u_=np.clip((v[:,1]-ct0)/(v[:,1].max()-ct0),0,1)*(1-SS(.5,.8,aw));fr=SS(-.05,.05,v[:,2]-nj[2]);v[:,1]-=u_*(.022+.030*fr);v[:,0]*=1+.10*u_;v[:,2]+=u_*np.where(v[:,2]>nj[2],.008,-.008)
v+=nm(v,f)*(.003*SS(.75,1,w[:,[bi['lowerarm_l'],bi['lowerarm_r']]].sum(1)))[:,None]
HEM=v[(aw<.1),1].min();GROW=.006;swn=nm(v,f);SWV=v+swn*(GROW+.004);SWN=swn
v_sw=v.copy()
print('sweater',v.min(0),v.max(0),len(v),'neck',nj)
def suvw(q):
    p=v[q];arm=aw[q].mean()>.5
    if arm:
        s_='l' if p[:,0].mean()>0 else 'r';a,b_=joint[f'joint-{s_}-shoulder'],joint[f'joint-{s_}-hand'];ax=(b_-a)/np.linalg.norm(b_-a);e1=np.cross(ax,[0,0,1]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1);d=p-a;an=np.arctan2(d@e2,d@e1);an=an-np.round((an-an[0])/6.2832)*6.2832;return np.c_[an*.055/.10,(d@ax)/.10]
    an=np.arctan2(p[:,0],p[:,2]);an=an-np.round((an-an[0])/6.2832)*6.2832;return np.c_[an*.16/.10,p[:,1]/.10]
add('sweater',v,f,[suvw(q) for q in f],w,'swe',grow=GROW,wr=1)
