b=open('build_c09.py').read()
def r(a,c):
    global b
    assert a in b,a[:60]; b=b.replace(a,c)
def seg(a,z,c):
    global b
    i=b.index(a);j=b.index(z,i);b=b[:i]+c+b[j:]
seg("CF={","rng=np.random","""CF={'ultra':dict(head=1.,cloth=1.,ns=(1,430,620,15),tex=2048,ct=1024,wr=1,hr=1024,teeth=.45,sw=.42),
    'high':dict(head=.5,cloth=.6,ns=(1.15,230,330,11),tex=2048,ct=1024,wr=1,hr=1024,teeth=.22,sw=.24),
    'medium':dict(head=.2,cloth=.32,ns=(1.45,120,150,8),tex=1024,ct=512,wr=0,hr=512,teeth=.09,sw=.36),
    'low':dict(head=.085,cloth=.14,ns=(2.1,58,60,6),tex=512,ct=256,wr=0,hr=512,teeth=.04,sw=.15)}[LOD]
from cfg import *
PL=dict(ultra=1,high=1,medium=0,low=0)[LOD]
""")
seg("targ('african',1)","G=np.array(G)","targ('f_caucasian',1);targ('f_avg',.85);targ('f_thin',.15);targ('f_tall',.12)\n")
seg("v,f,uv,w=cloth(P+'shirts02","v,f,uv,w=cloth(P+'pants01",open('sweater.py').read())
r("cloth(P+'pants01/clothes/cortu_cargo_pants','cargo_pants.obj','cortu_cargo_pants.mhclo')","cloth(P+'pants02/clothes/punkduck_male_classic_jeans','male-classic-jeans.obj','punkduck_male_classic_jeans.mhclo')")
r("add('pants',v,f,uv,w,'pants',grow=.002)","kp=[i for i in range(len(f)) if v[f[i],1].min()<HEM+.022];add('pants',v,[f[i] for i in kp],[uv[i] for i in kp],w,'pants',grow=.004)")
r('dwr(j)>.72','dwr(j)>.84')
seg("W_ok=","# hands only","")
r("h=np.where((yv>10.8),1,h);h[ear]=0;h[yv<nape-1]=0","h[ear]=0;h[yv<nape-1]=0")
r("h=np.maximum(h,back)","h=hv.copy();h_0=hv[:11248].copy();fz_=np.clip((v0[:11248,2]-0.)/2,0,1)")
r("hN=nm(Vs[:11248],","h=h*(1-fz_)+h_0*fz_\nhN=nm(Vs[:11248],")
r("add('shoes',v,f,uv,w,'shoe')","""
hemL=pv_[:,1].min()
for sd_ in(1,-1):
    k=(pv_[:,1]<hemL+.05)&(pv_[:,0]*sd_>0);c_=pv_[k][:,[0,2]].mean(0);q=pv_[k][:,[0,2]]-c_;a_=np.arctan2(q[:,1],q[:,0]);r_=np.hypot(*q.T);bn=((a_+np.pi)/6.2832*20).astype(int)%20;mr=np.array([r_[bn==i].min() if (bn==i).any() else r_.min() for i in range(20)])
    k=np.where((v[:,0]*sd_>0)&(v[:,1]>hemL-.012))[0];q=v[k][:,[0,2]]-c_;a_=np.arctan2(q[:,1],q[:,0]);r_=np.hypot(*q.T);R_=mr[((a_+np.pi)/6.2832*20).astype(int)%20]-.007;f_=np.minimum(1,R_/np.maximum(r_,1e-6));v[k[:,None],[0,2]]=c_+q*f_[:,None]
kp=[i for i in range(len(f)) if v[f[i],1].min()<hemL+.035];add('shoes',v,[f[i] for i in kp],[uv[i] for i in kp],w,'shoe')""")
r("s=.01*1.04;","s=.01*.985;")
seg("for n_,x_ in(('eyeBlink_L'","\n","for n_,x_ in BLINK:Vs=Vs+x_*D['E'][En.index(n_)]\n"+open('shape.py').read())
seg("hy=H(Vs);cut=","ids=np.unique","""hy=H(Vs)
top_=SWV[(np.abs(SWV[:,0])<.05)&(SWV[:,2]>nj[2]),1].max();print('neckline front y',top_)
# keep the neck strictly inside the collar ring
cl=[l for l in loops if len(l)>8 and abs(v_sw[l].mean(0)[0])<.02 and v_sw[l].mean(0)[1]>1.3][0];cr=v_sw[cl];zc=cr[:,2].mean()
an_=np.arctan2(cr[:,0],cr[:,2]-zc);o_=np.argsort(an_);an_=an_[o_];rc_=np.hypot(cr[:,0],cr[:,2]-zc)[o_];yc_=cr[o_,1]
PA=np.r_[an_-6.28319,an_,an_+6.28319];pr=np.tile(rc_,3);py_=np.tile(yc_,3)
A_=np.arctan2(hy[:,0],hy[:,2]-zc);R_=np.hypot(hy[:,0],hy[:,2]-zc);RC=np.interp(A_,PA,pr);YC=np.interp(A_,PA,py_)
lowm=np.zeros(len(hy),bool);lowm[:11248]=yv[:11248]<-8
t_=np.clip((YC+.030-hy[:,1])/.025,0,1);t_=t_*t_*(3-2*t_)*lowm;tr_=np.minimum(R_,RC-.004-.10*np.clip(YC-hy[:,1],0,.06));f_=1+(tr_/np.maximum(R_,1e-6)-1)*t_
hy[:,0]*=f_;hy[:,2]=(hy[:,2]-zc)*f_+zc;Vs=(hy-off)/s
fa=[i for i in range(len(hF)) if (hy[hF[i],1]-YC[hF[i]]).max()>-.05 or max(yv[hF[i]])>-9]
""")
seg("top=ss(1,11,Vs[:11248,1])","# ================= blender",open('hairsec.py').read())
r("# ---------- head\n",open('wrist.py').read()+"# ---------- head\n")
# materials
r("back=mk('back','back',None,.6","back=mk('back','back',None,.52")
r("if q['n']=='shoes' and LOD=='ultra':r=.7","if q['n']=='shoes' and LOD=='ultra':r=.52")
r("hair=mk('hair','hair',None,.9,alpha=True,sz=ct)","hair=mk('hair','hair',None,.62,alpha=True,sz=CF['hr'])")
r("cap=mk('cap','cap','cap_n',.98","cap=mk('cap','cap','cap_n',.7")
seg(" knit=mk(","ad=bpy.data",""" swe=mk('sweater','swe','swe_n',.95,sz=512,ns=.8),pants=mk('pants','pants','pants_n',.9,sz=ct),shoe=mk('shoes','shoe',None,.6,sz=ct),hand=mk('hands',f'hand_{LOD}',None,.55,sz=ct),
 metal=mk('metal',None,None,.2,1.,tuple(c**2.2 for c in HOOP['col'])),frame=mk('frame',None,None,.22,0,(.006,.006,.007)),teeth=mk('teeth','teeth',None,.3,sz=512),gums=mk('gums',None,None,.35,0,(.42,.10,.10)),lash=mk('lash','lash',None,.9,alpha=True,sz=1024 if PL else 512),lens=mk('lens',None,None,.03,0,(.9,.95,1.)))
bl=M['lens'];bl.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.07;bl.surface_render_method='BLENDED'
""")
r("    if q['n']=='hoodie' and CF['wr']:r=.3 if LOD=='ultra' else .15\n","    if q['n']=='sweater':r=min(1,SWT[LOD]/tris0(ob))\n    if q['n']=='cap' and LOD=='high':r=1\n    if q['n']=='cap' and LOD=='medium':r=.3\n    if q.get('ratio'):r=q['ratio']\n")
r("if q['n']=='pants':r=1 if LOD!='low' else .6","if q['n']=='pants':r=min(1,dict(ultra=6200,high=4000,medium=2400,low=1100)[LOD]/tris0(ob))")
r("obs=[];tot=0","SWT=dict(ultra=20000,high=9200,medium=4900,low=2000)\ntris0=lambda o:sum(len(x.vertices)-2 for x in o.data.polygons)\nobs=[];tot=0")
r("('eye','stud')","('eye','hoop')")
r("if q.get('wr') and CF['wr']:ap('SUBSURF'","if q.get('wr') and CF['wr'] and len(ob.data.polygons)<9000:ap('SUBSURF'")
r("if q['n']=='pants':ap('SUBSURF'","if q['n']=='pants' and PL:ap('SUBSURF'")
open('build.py','w').write(b)
