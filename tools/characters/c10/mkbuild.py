# derives build.py for this character from the c09 build
import sys
C=sys.argv[1];s=open('../../build.py').read()
def r(a,b):
    global s
    assert a in s,a[:60]; s=s.replace(a,b,1)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
c4=C=='c04'
r("rng=np.random.RandomState(7)","C4=%r\nNS=dict(ultra=225,high=136,medium=180,low=118)[LOD] if C4 else dict(ultra=900,high=620,medium=420,low=240)[LOD]\nrng=np.random.RandomState(7)"%c4)
r("        elif a[0]=='verts':on=True","        elif a[0].startswith('l_shear_'):\n            ax='xyz'.index(a[0][-1]);sc[ax]=abs(V[int(a[1]),ax]-V[int(a[2]),ax])/abs(float(a[3])-float(a[4]))\n        elif a[0]=='verts':on=True")
r("'ultra':dict(head=1.","'ultra':dict(head=.88")
cut("targ('african',1)","\nG=np.array(G)",("targ('f_african',1);targ('f_avg',1);targ('f_tall',.18)" if c4 else "targ('f_asian',.6);targ('f_caucasian',.4);targ('f_avg',1);targ('f_tall',.2)"))
top=("P+'shirts01/clothes/toigo_fisherman_sweater','sweater_fisherman.obj','toigo_fisherman_sweater.mhclo'" if c4 else "P+'shirts02/clothes/elvs_male_shirt_untucked_bd1','mens_shirt_untuck_elvbhp1f.obj','elvs_male_shirt_untucked_bd1.mhclo'")
pants=("P+'pants01/clothes/cortu_cargo_pants','cargo_pants.obj','cortu_cargo_pants.mhclo'" if c4 else "P+'pants02/clothes/punkduck_male_classic_jeans','male-classic-jeans.obj','punkduck_male_classic_jeans.mhclo'")
cut("v,f,uv,w=cloth(P+'shirts02","v,f,uv,w=cloth(P+'pants01","v,f,uv,w=cloth("+top+""")

# drop loose bits (buttons) and remember where they were
par=list(range(len(v)))
def fd(i):
    while par[i]!=i:par[i]=par[par[i]];i=par[i]
    return i
for q in f:
    for a in q[1:]:par[fd(a)]=fd(q[0])
rt=np.array([fd(i) for i in range(len(v))]);u_,cnt=np.unique(rt,return_counts=True);BT=[v[rt==x].mean(0) for x,c_ in zip(u_,cnt) if c_<150];kp=np.isin(rt,u_[cnt>=150]);print('loose bits',len(BT))
if BT:
    re_=np.cumsum(kp)-1;kf=[i for i,q in enumerate(f) if kp[q[0]]];f=[[int(re_[a]) for a in f[i]] for i in kf];uv=[uv[i] for i in kf];vo=v[kp];v=v[kp];w=w[kp];BI=cKDTree(v).query(np.array(BT))[1]
nj=joint['joint-neck'];SS=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
adj=[set() for _ in v];ec={}
for q in f:
    for a in range(len(q)):
        adj[q[a]].add(q[a-1]);adj[q[a-1]].add(q[a]);k=tuple(sorted((q[a],q[a-1])));ec[k]=ec.get(k,0)+1
bd=np.zeros(len(v),bool)
for k,n in ec.items():
    if n==1:bd[list(k)]=1
adj=[np.array(list(x)) for x in adj]
aw=w[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand','clav'))]].sum(1);yy=v[:,1]/nj[1]
k_=(1-SS(.90,.98,yy))*(1-SS(.1,.5,aw))*(~bd)+.25*SS(.5,.9,aw)*(~bd)
for _ in range(SMO):v=v+(k_*.6)[:,None]*(np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)])-v)
tor=aw<.12;ys_=np.linspace(v[:,1].min(),nj[1]*.86,40);sg_=(ys_[1]-ys_[0])*1.2
for ax_,c0 in((0,0.),(2,float(v[tor,2].mean()))):
    Wd=[]
    for y0_ in ys_:
        kk=tor&(np.abs(v[:,1]-y0_)<sg_);
        Wd.append((np.percentile(np.abs(v[kk,ax_]-c0),97) if kk.sum()>5 else np.nan))
    Wd=np.array(Wd);Wd=np.interp(ys_,ys_[~np.isnan(Wd)],Wd[~np.isnan(Wd)]);line=np.interp(ys_,[ys_[0],ys_[8],ys_[-1]],[max(Wd[0],Wd[-1]*.97)]*1+[max(Wd[8],Wd[-1]*.98)]+[Wd[-1]]);env=np.maximum(Wd,line);env=np.convolve(np.pad(env,4,mode='edge'),np.ones(9)/9,'valid');fc=np.interp(v[:,1],ys_,env/Wd);v[:,ax_]=c0+(v[:,ax_]-c0)*(1+(fc-1)*(1-SS(.05,.4,aw))*(1-SS(.86,.92,yy))*(XF_ if ax_==0 else ZF))
lo=(1-SS(.72,.95,yy))*(1-SS(.1,.5,aw));cz=np.array([0,0,.01]);v=v+(v-cz)*np.array([LX,0,LZ])*lo[:,None]
n_=nm(v,f);v=v+n_*(LN_*lo+.005*SS(.5,.9,aw))[:,None]

if C4:
    rr_=np.hypot(v[:,0],v[:,2]-nj[2]);t_=(1-SS(.085,.15,rr_))*SS(nj[1]-.10,nj[1]-.02,v[:,1]);fr_=SS(-.02,.05,v[:,2]-nj[2]);v[:,1]-=t_*(.012+.030*fr_);v[:,0]*=1+.10*t_;v[:,2]+=.012*t_*fr_
hem=v[:,1].min();lw=(1-SS(hem+.0,hem+.16,v[:,1]))*(1-SS(.1,.5,aw));pass

pv,pf,_,_=cloth(PANTS);pn=nm(pv,pf);SP_=[];SN_=[]
gg=[(a,b) for a in np.linspace(0,1,7) for b in np.linspace(0,1,7)]
for q in pf:
    if len(q)==4 and pv[q,1].max()>hem-.05:
        for a,b in gg:
            w4=np.array([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b]);SP_.append(w4@pv[q]);SN_.append(w4@pn[q])
SP_=np.array(SP_);SN_=np.array(SN_);SN_/=np.linalg.norm(SN_,axis=1,keepdims=True);pt_=cKDTree(SP_)
for _ in range(4):
    d_,i_=pt_.query(v);sd_=((v-SP_[i_])*SN_[i_]).sum(1);g_=(aw<.1)&(d_<.08)&(v[:,1]<hem+.2);push_=np.maximum(.016-sd_,0)*g_
    mv=SN_[i_]*push_[:,None];mv[:,1]=0;v=v+mv
    for _ in range(2):v[g_]=(.6*v+.4*np.array([v[a].mean(0) if len(a) else v[i] for i,a in enumerate(adj)]))[g_]*[1,0,1]+v[g_]*[0,1,0]
print('top',v.min(0),v.max(0),len(v),'neck',nj);TV,TF,WTOP=v,f,w
add('top',v,f,uv,w,'top',grow=.002,wr=1)
""".replace('PANTS',pants).replace('SMO',"24").replace('LX','.07' if c4 else '.02').replace('LZ','.09' if c4 else '.02').replace('LN_','.007' if c4 else '.004').replace('XF_','1.' if c4 else '.9').replace('ZF','.45' if c4 else '.0'))
cut("v,f,uv,w=cloth(P+'pants01","v,f,uv,w=cloth(P+'shoes02","v,f,uv,w=cloth("+pants+");td_,ti0=cKDTree(TV).query(v);n0=nm(TV,TF);sd0=((v-TV[ti0])*n0[ti0]).sum(1);k0=v[:,1]>TV[:,1].min()-.01;pin=np.clip(sd0+.016,0,None)*SS(TV[:,1].min()-.015,TV[:,1].min()+.02,v[:,1])*k0*(np.abs(n0[ti0,1])<.8);v=v-n0[ti0]*pin[:,None];print('pants',len(v),v.min(0),v.max(0));add('pants',v,f,uv,w,'pants',grow=.004)\n")
cut("W_ok=WM","# hands only","")
r(".2),('eyeBlink_R',.2)","%s),('eyeBlink_R',%s)"%(('dict(ultra=.2,high=.21,medium=.31,low=.33)[LOD]',)*2 if c4 else ('dict(ultra=.24,high=.25,medium=.35,low=.37)[LOD]',)*2))
r("s=.01*1.04;","s=.0603/(Vs[21451:22221].mean(0)[0]-Vs[23021:23791].mean(0)[0]);print('scale',s);")
r("np.radians(70)","np.radians(76)")
cut("hy=H(Vs);cut=","ids=np.unique(np.concatenate([hF[i] for i in fa]))","""hy=H(Vs);from scipy.spatial import cKDTree as KT
tn=nm(TV,TF);rd_=TV-np.array([0,0,nj[2]]);rd_[:,1]=.0;up_=TV[:,1]>nj[1]-.09;inn=up_&((tn*rd_).sum(1)<0);tk0=np.where(~inn)[0];tk=KT(TV[tk0]);td,ti_=tk.query(hy);ti_=tk0[ti_];sd=((hy-TV[ti_])*tn[ti_]).sum(1)
near_=(td<.035)&(hy[:,1]<nj[1]-.005);push=near_&(sd>-.005);hy=hy-tn[ti_]*((sd+.005)*push)[:,None]*(1-SS(nj[1]-.03,nj[1]-.005,hy[:,1]))[:,None]
und=near_&(~bd[ti_]);Hh=hy
fa=[i for i in range(len(hF)) if not(und[hF[i]].all())]
if %r or 1:fa=[i for i in range(len(hF)) if not(und[hF[i]].all() and hy[hF[i],1].max()<nj[1]-.05 and (np.abs(hy[hF[i],0]).min()>.07 or hy[hF[i],2].max()<nj[2]))]
"""%(not c4))
r("add('head',H(Vs[ids])","add('head',hy[ids]")
# hair ---------------------------------------------------------------
cut("h=np.where((yv>10.8),1,h)","for _ in range(5):h=","h=np.where((yv>11.5),1,h);h[ear]=0;h[yv<nape-1]=0\nh=h[:11248]\n")
cut("top=ss(1,11,Vs[:11248,1])","tr=[]","ln=np.full(11248,1.);np.save('h.npy',h)\n")
cut("cq=[q for q in hF","# cards","""cq=[q for q in hF if max(q)<11248 and np.mean(h[q])>.3];ids=np.unique(np.concatenate(cq));re=-np.ones(11248,int);re[ids]=np.arange(len(ids))
cv=Vs[ids]+hN[ids]*(-.13+(.13+(.32 if C4 else .42))*ss(.42,.97,h[ids])*ss(-.05,.7,np.abs(Vs[ids,0])+3*(Vs[ids,2]<0)))[:,None]
def sph(p):
    p=p-[0,4,0];return np.c_[np.arctan2(p[:,0],p[:,2])*3,p[:,1]*.32]
def suv(q):
    x=sph(Vs[q]);x[:,0]-=np.round((x[:,0]-x[0,0])/(6*np.pi))*6*np.pi;return x
add('cap',H(cv),[list(re[q]) for q in cq],[suv(q) for q in cq],np.tile(hd,(len(ids),1)),'cap',sub=0)
""")
cut("# cards","# studs","""exec(open('strands.py').read())
""")
cut("# studs","# ================= blender","exec(open('extras.py').read())\n")
r("knit=mk('hoodie','knit','knit_n',.96,sz=512,ns=.35),pants=","braid=mk('braid','braid','braid_n',.5,sz=512),lash=mk('lash','lash',None,.8,alpha=True,sz=512),gold=mk('gold',None,None,.28,1.,(.86,.66,.36)),button=mk('button',None,None,.35,0,(.62,.60,.57)),placket=mk('placket',None,None,.93,0,(.42,.42,.415)),top=mk('top','top','top_n' if C4 else None,.93,sz=1024 if LOD in('ultra','high') else ct,ns=.8),pants=") if "ns=.35),pants=" in s else r("knit=mk('hoodie','knit','knit_n',.96,sz=512,ns=.35),\n","")
r("hair=mk('hair','hair',None,.9","hair=mk('hair','hair',None,.9")
i=s.index("    if q['n']=='tee':");j=s.index("    if q.get('sub'):",i);s=s[:i]+s[j:]
r("if q['n']=='hoodie' and CF['wr']:r=.3 if LOD=='ultra' else .15","if q['n']=='top' and CF['wr']:r=TR[LOD]")
r("rng=np.random.RandomState(7)","TR=%r\nrng=np.random.RandomState(7)"%(dict(ultra=.8,high=.45) if c4 else dict(ultra=.5,high=.25)))
r("('eye','stud')","('eye','lash','gold')")
r("r=1 if q.get('nodec') or q['n']=='eye'","r=1 if q.get('nodec') or q['n']=='eye'")
r("def crop(t): return np.c_[(t[:,0]-.34)/.42,(t[:,1])/.21]","def crop(t):\n    u=np.c_[(t[:,0]-.34)/.42,(t[:,1])/.21]\n    return u if ((u>0)&(u<1)).all() else np.full_like(u,0)+[.5,.06]")
r("PL=dict(ultra=2,high=2,medium=1,low=1)[LOD]","PL=%s"%("dict(ultra=2,high=2,medium=1,low=1)[LOD]" if c4 else "0"))
r("ap('SUBSURF',levels=PL,render_levels=PL)","PL and ap('SUBSURF',levels=PL,render_levels=PL)")
if not c4:r("if q['n']=='pants':r=1 if LOD!='low' else .6","if q['n']=='pants':r=1 if LOD in('ultra','high') else .55 if LOD=='medium' else .25")
r("    bpy.context.view_layer.objects.active=o[0];bpy.ops.object.join()","    if not o:continue\n    bpy.context.view_layer.objects.active=o[0];bpy.ops.object.join()")

# flatten the hidden ears a little so the hair lies smooth over them; slope the neck skin under the collar
r("eL,eR=joint['joint-l-eye']","""EX=(6.9 if C4 else 7.3);ek=(np.arange(len(Vs))<11248)&(Vs[:,2]<1.)&(np.abs(Vs[:,0])>EX);Vs[ek,0]=np.sign(Vs[ek,0])*(EX+(np.abs(Vs[ek,0])-EX)*.4)
eL,eR=joint['joint-l-eye']""")
r("hy=H(Vs);","hy=H(Vs);rn_=np.hypot(hy[:,0],hy[:,2]-nj[2]+.0);sk_=(np.arange(len(hy))<11248)&(hy[:,1]<nj[1]+.05);hy[:,1]-=sk_*np.clip(rn_-.062,0,None)*1.3*(1-SS(-.005,.05,hy[:,2]-nj[2]));")
r("'top_n' if C4 else None","'top_n'")
r("ct,ns=.8),braid","ct,ns=.8),braid") if 0 else None
r("+.016-sd_" if 0 else ".016-sd_",".022-sd_")
r(";add('shoes',v,f,uv,w,'shoe')",";hm_=pv[:,1].min();kf=[i for i,q in enumerate(f) if v[q,1].max()<hm_+.022];f=[f[i] for i in kf];uv=[uv[i] for i in kf];add('shoes',v,f,uv,w,'shoe')")
open('build.py','w').write(s)
