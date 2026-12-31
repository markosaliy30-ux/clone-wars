# buzz cut: the scalp paint does most of it, short upright cards break up the silhouette
from skin_lib import hairfield,hairfade
_v=v0[:11248];h=ss(.05,.8,hv[:11248]);h[6706:7441]=0;fdv=hairfade(_v);LK=(.10+.34*fdv**1.3)*h
hN=nm(Vs[:11248],[q for q in hF if max(q)<11248]);tr=[]
for q in hF:
    if max(q)<11248 and h[q].min()>.25 and fdv[q].mean()>.62 and hv[q].min()>.35:
        for a in range(1,len(q)-1):tr.append([q[0],q[a],q[a+1]])
tr=np.array(tr);Ar=np.linalg.norm(np.cross(Vs[tr[:,1]]-Vs[tr[:,0]],Vs[tr[:,2]]-Vs[tr[:,0]]),axis=1)*(.35+fdv[tr].mean(1))
n=dict(ultra=9000,high=5200,medium=1950,low=800)[LOD];pk=rng.choice(len(tr),n,p=Ar/Ar.sum());b=rng.dirichlet([1,1,1],n);B=lambda a:(a[tr[pk]]*b.reshape(n,3,*([1]*(a.ndim-1)))).sum(1)
p=B(Vs[:11248]);N=B(hN);N/=np.linalg.norm(N,axis=1,keepdims=True);L=B(LK)*rng.uniform(.75,1.2,n)
gr=np.stack([np.sign(p[:,0])*.1*(np.abs(p[:,0])>4),-.7*(np.abs(p[:,0])>5)-.5*(p[:,2]<-3),.75*(p[:,1]>9)],1)+rng.randn(n,3)*.28;d=N*.85+gr*.75;d/=np.linalg.norm(d,axis=1,keepdims=True)
tx=np.cross(d,rng.randn(n,3));tx/=np.linalg.norm(tx,axis=1,keepdims=True);wd=dict(ultra=.30,high=.36,medium=.52,low=.8)[LOD]*rng.uniform(.8,1.2,n)*(.6+.4*fdv[tr[pk]].mean(1))
P0=p-N*.04;vv=np.stack([P0-tx*wd[:,None]/2,P0+tx*wd[:,None]/2,P0+d*L[:,None]*1.1+tx*wd[:,None]/2,P0+d*L[:,None]*1.1-tx*wd[:,None]/2],1).reshape(-1,3)
ti=rng.randint(0,4,n);u0=ti*.25+.01;fs_=[[4*i,4*i+1,4*i+2,4*i+3] for i in range(n)];uvc=[np.array([[a,.02],[a+.23,.02],[a+.23,.98],[a,.98]]) for a in u0]
add('hair',H(vv),fs_,uvc,np.tile(hd,(4*n,1)),'hair',cn=np.repeat(N,4,0),nodec=1)
if LOD!='low':
    lf=[(q,t) for q,t in zip(Fq[mat==11],Tq[mat==11])];eyc=(Vs[21451:22221,1].mean()+Vs[23021:23791,1].mean())/2;lf=[x for x in lf if Vs[x[0][x[0]>=0],1].mean()>eyc-.1]
    lF=[[a for a in q if a>=0] for q,_ in lf];lT=[D['vt'][[a for a in t if a>=0]]-[6,0] for _,t in lf];ids=np.unique(np.concatenate(lF));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids))
    add('lash',H(Vs[ids]),[list(re[q]) for q in lF],lT,np.tile(hd,(len(ids),1)),'lash',**(dict(ratio=dict(medium=.5)) if LOD=='medium' else dict(nodec=1)))
