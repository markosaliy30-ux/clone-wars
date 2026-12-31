s=open('build_v1.py').read()
def r(a,b):
    global s
    assert a in s,a[:60]; s=s.replace(a,b)
a=s.index("for n_,x_ in(('eyeBlink_L'");b=s.index("eL,eR=joint['joint-l-eye']")
s=s[:a]+"""En_=lambda n:D['E'][En.index(n)]
pf=np.load('p.npy');ec=dict(zip(En,pf[-len(En):]))
for n_,x_ in(('eyeBlink_L',.36),('eyeBlink_R',.36),('mouthLowerDown_L',-.95),('mouthLowerDown_R',-.95),('mouthUpperUp_L',-.2),('mouthUpperUp_R',-.2),('mouthStretch_L',.05),('mouthStretch_R',.05)):Vs=Vs+x_*En_(n_)
S0=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
x,y,z=Vs.T.copy();ax_=np.abs(x);G_=lambda cx,cy,cz,r:np.exp(-((ax_-cx)**2+(y-cy)**2+(z-cz)**2)/(2*r*r))
fc=(z>-6)*1.                                             # proportions measured with olay.py
o_=np.maximum(ax_-4.2,0);nx=ax_-o_*KX_*S0(-13,-9,y)
nx*=1-KJ_*S0(1.5,-4.5,y)*S0(-14,-9.5,y)
mw=np.exp(-(np.maximum(ax_-1.2,0)/2.6)**2-((y+2.4)/1.9)**2)*(z>5);nx*=1-KM_*mw
ny=np.where(y<3.8,np.where(y>-9,3.8+(y-3.8)*KY_,y+(3.8+(-9-3.8)*KY_+9)),y);ny=y+(ny-y)*S0(-15,-9.5,y);ny=ny-.9*np.maximum(ax_-5.2,0)*S0(-8.5,-11.5,y);ny=np.where(ny>8,8+(ny-8)*.93,ny)
# jaw corner out and down, cheeks flatter, brow ridge softer
jc=G_(6.0,-4.6,.8,1.5);nx+=.34*jc;ny-=.15*jc
ck=G_(4.4,-1.2,8.2,1.9);nz=z-.42*ck;nx-=.22*ck
nz-=.42*G_(2.6,5.3,10.2,1.4)
ch=G_(1.3,-7.6,9.5,1.3);nx+=.12*ch
Vs=np.c_[np.sign(x)*nx,ny,nz]
""".replace('KX_','.11').replace('KJ_','.02').replace('KM_','-.05').replace('KY_','.972')+s[b:]
# fringe softer, less clumped; nape tapers
r("nape=-4.2\n","nape=-4.6\n")
r("fl+=clump*(.35+.75*tp)[:,None]+rng.randn(n,3)*(.10+.16*tp)[:,None]","fl+=clump*(.3+.7*tp-.62*fr)[:,None]+rng.randn(n,3)*(.10+.12*tp)[:,None]")
r("L*=.55+.45*ss(-4.5,1,p[:,1])","L*=.3+.7*ss(-4.8,2.,p[:,1])")
r("lift=.20+.42*tp+.25*tp*clump[:,1]","lift=.20+.42*tp+.25*tp*clump[:,1]*(1-fr)-.1*fr;lift*=.45+.55*ss(-4.5,1,p[:,1])")
r("np.maximum(want-sd,0)","np.maximum(want*(.35+.65*ss(-4.5,1,p[:,1]))-sd,0)")
r("top=ss(3.,10.5,Vs[:11248,1]);ln=","top=ss(3.,10.5,Vs[:11248,1]);ln=(.25+.75*ss(-4.5,2,Vs[:11248,1]))*")
r("    rows.append(x);d=d*.75","    dd_,ii=kt.query(x);nn_=hN[ii];sd=((x-Vs[ii])*nn_).sum(1);x=x-nn_*np.maximum(sd-(.5+1.1*tp+.15*i),0)[:,None]\n    rows.append(x);d=d*.75")
r("+.35*SS(.5,.9,aw)\n","+.35*SS(.5,.9,aw)+.75*SS(.02,.2,aw)*(1-SS(.6,.9,aw))*(1-SS(.80,.87,yy))\nk_=np.minimum(k_,1)\n")
r("'face','face','face_n',.52","'face','face','face_n',.6")
r("+.9*fr)*rng.uniform(.75,1.15,n)","+.4*fr)*(rng.uniform(.75,1.15,n)+fr*(rng.uniform(-.35,.4,n)+.45*noise3(p,1.3,77,2))+(0 if LOD in('ultra','high') else .15)*fr)")
r("tp*(.35+.1*p[:,0]*0)","tp*(.35+.18*fr)")
r("add('hoodie',v,f","wa=np.array([w[a].mean(0) if len(a) else w[i] for i,a in enumerate(adj)]);od=np.abs(wa-w).sum(1);io=np.where((np.abs(v[:,0])>.2)&(od>.25))[0];print('weight outliers',[(v[i].round(2).tolist(),od[i].round(2)) for i in io][:6])\nfor _ in range(4):w=.5*w+.5*np.array([w[a].mean(0) if len(a) else w[i] for i,a in enumerate(adj)])\nw/=w.sum(1,keepdims=True)\n# close pinholes in the source mesh (open loops of up to 8 edges)\nnx_={}\nde=set((q[k-1],q[k]) for q in f for k in range(len(q)))\nfor a,b in de:\n    if (b,a) not in de:nx_[b]=a\nsn=set()\nfor a in list(nx_):\n    if a in sn:continue\n    lp=[a];c_=nx_[a]\n    while c_ in nx_ and c_!=a and len(lp)<9:lp.append(c_);c_=nx_[c_]\n    sn|=set(lp)\n    if c_==a and 3<=len(lp)<=8:f.append(lp);uvm={i:t for q,u in zip(f[:-1],uv) for i,t in zip(q,u) if i in lp};uv.append(np.array([uvm[i] for i in lp]));print('closed hole',len(lp),v[lp].mean(0).round(2))\nadd('hoodie',v,f")
r("    tr_=sum(len(x.vertices)-2","""    if q['n']=='hoodie':                                   # iron out faces the decimator folded over
        import bmesh
        for it_ in range(6):
            bm=bmesh.new();bm.from_mesh(ob.data);bm.normal_update();bad=set()
            for x in bm.faces:
                nb_=[y for g_ in x.verts for y in g_.link_faces if y is not x]
                if nb_ and x.normal.dot(sum((y.normal for y in nb_),Vector()).normalized())<-.05:bad|=set(x.verts)
            print('folded verts',len(bad))
            if not bad:bm.free();break
            for _ in range(8):bmesh.ops.smooth_vert(bm,verts=list(bad),factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
            bm.to_mesh(ob.data);bm.free();ob.data.update()
    tr_=sum(len(x.vertices)-2""")
r("ti=rng.randint(0,4,n)","tf_=fr>.35;ti=np.where(tf_&(rng.rand(n)<(.75 if LOD in('ultra','high') else .4)),3,rng.randint(0,3,n))")   # sparse wisps in front
r("tp*(.35+.18*fr)","tp*(.35-(.95 if LOD in('ultra','high') else .6)*fr)")                                      # fringe swept to his right
r("                if d_[0]<.02:x.co.y=x.co.y*(1-t)-zt*t\n","                if d_[0]<.02:x.co.y=x.co.y*(1-t)-zt*t\n            if LOD in('medium','low'):                          # tuck the shirt under the neck at the sides\n                sd_=float(np.clip((abs(x.co.x)-.035)/.025,0,1))*float(np.clip(1+hgt/.09,0,1));x.co.z-=.02*sd_;x.co.x*=1-.06*sd_\n")
r("    if r<1:ap('DECIMATE',ratio=","""    if q['n']=='head' and LOD in('medium','low'):              # keep detail round the eyes, nose bridge and neck edge
        vg=ob.vertex_groups.new(name='dec');V_=Vs[ids_h];G2=lambda x0,y0,rx,ry:np.exp(-((np.abs(V_[:,0])-x0)/rx)**2-((V_[:,1]-y0)/ry)**2)*(V_[:,2]>3);kp=np.clip(.45*(V_[:,2]>1.5)+.4*G2(2.4,3.2,2.,1.8)+.7*G2(0,-2.5,3.6,1.6)+.35*(V_[:,1]<-9.5)*(np.abs(V_[:,0])>3.)+.6*(np.abs(V_[:,0])>6.6)*(V_[:,1]>-3)*(V_[:,1]<5)*(V_[:,2]>-2.5),0,.85)
        for i_,k_ in enumerate(kp):vg.add([i_],float(1-k_),'REPLACE')
        ap('DECIMATE',ratio=r,vertex_group='dec',vertex_group_factor=.6);ob.vertex_groups.remove(ob.vertex_groups['dec']);r=1
    if r<1:ap('DECIMATE',ratio=""")
r("add('head',H(Vs[ids])","ids_h=ids;add('head',H(Vs[ids])")
r("    if q['n']=='hoodie':                                   # iron","""    if q['n']=='hoodie' and LOD!='ultra':                 # keep the hood lining clear of the neck
        hb=H(Vs[:11248]);nk_=np.where((Vs[:11248,1]<-6)&(hb[:,1]>nj[1]-.05))[0];hc=C(hb);hnb=C(hN);kn=cKDTree(hc[nk_]);cnt=0
        for x in ob.data.vertices:
            d_,j_=kn.query(x.co);j_=nk_[j_]
            if d_<.05:
                sd=float((np.array(x.co)-hc[j_])@hnb[j_])
                if -.03<sd<.012 and x.co.z>nj[1]-.02:x.co=x.co+Vector(hnb[j_]*(.012-sd));cnt+=1
        ob.data.update();print('lining moved',cnt)
    if q['n']=='hoodie':                                   # iron""")
r("def noise3(",open('fix_ground.txt').read()+"def noise3(")   # from c05: soles on y=0
r("# ---------- head\n",open('fix_wrist.txt').read()+"# ---------- head\n")   # from c05: plain skin under the cuff
r("mk('hands','hand',","mk('hands',f'hand_{LOD}',")
open('build.py','w').write(s)
t=open('tex_v1.py').read()
def r(a,b):
    global t
    assert a in t,a[:60]; t=t.replace(a,b)
r("nl=9;","nl=17;");r("R.randn()*40+lt[k]","R.randn()*85+lt[k]")
r("SK=np.array([.84,.81,.73]);","""# brows: deepen the hairs only
ps=F['pos'];x_,y_,z_=np.abs(ps[...,0]),ps[...,1],ps[...,2]
wb=cv2.GaussianBlur((np.exp(-((y_-5.3)/.95)**2)*(x_<5.8)*(x_>.7)*(z_>3)).astype('f4'),(0,0),6)
ll=cv2.GaussianBlur(c.mean(2),(0,0),2);dk=np.clip(1.02-ll/np.maximum(cv2.GaussianBlur(ll,(0,0),70),1),0,.6);c=c*(1-(wb*np.clip(dk*.55,0,.3))[...,None])
SK=np.array([.90,.90,.92]);""")
r("# mouth lining /","""# stubble fade below the nape line
pb=B['pos'];rgn=np.random.RandomState(5);st=cv2.GaussianBlur(rgn.randn(S,S).astype('f4'),(0,0),1.5);st/=st.std();wob=cv2.GaussianBlur(rgn.randn(S//8,S//8).astype('f4'),(0,0),6);wob=cv2.resize(wob/wob.std(),(S,S))
fd=B['ok']*np.clip((pb[...,1]+6.6+.35*wob)/2.4,0,1)*(pb[...,2]<1.5);fd=(fd*fd*np.clip(.62+.3*st,0,1)).astype('f4')[...,None];bc=bc*(1-fd)+np.array([30,42,60])*fd
# mouth lining /""")
r("LT=np.array([72,104,140.]);DK=np.array([20,29,44.])","LT=np.array([118,170,220.]);DK=np.array([28,43,68.])")
r("for s in range(230):","for s in range(230 if tile<3 else 48):")
r("wd=R.uniform(2.6,5.5)","wd=R.uniform(1.8,4.2) if tile<3 else R.uniform(2.6,5.5)")
r("np.array([16,23,35])*(1-m)+np.array([44,64,88])*m","np.array([22,32,48])*(1-m)+np.array([60,88,118])*m")
r("nk*(c/lc_)**.7","nk*(c/lc_)**(.7*(1-np.clip((yy_-.79)/.05,0,1)))")
r("hp=lum-cv2.GaussianBlur(lum,(0,0),6)","hp=(lum-cv2.GaussianBlur(lum,(0,0),6))*(1-np.clip((np.linspace(0,1,S)[:,None]-.79)/.05,0,1)).astype('f4')")
r("# brows: deepen","""# calm the dark red baked into the inner eye sockets and under the nose
_p=F['pos'];_x,_y,_z=np.abs(_p[...,0]),_p[...,1],_p[...,2];_g=np.exp(-((_x-1.9)/1.5)**2-((_y-4.)/1.3)**2)*(_z>3);_g=cv2.GaussianBlur(_g.astype('f4'),(0,0),10)[...,None]
_l=cv2.GaussianBlur(c,(0,0),20);_t=np.median(c[a>.9],axis=0);c=c*(1+_g*.5*(np.clip(_t/np.maximum(_l,1),1,2.2)-1))
# brows: deepen""")
r("SK=np.array([.90,.90,.92]);","""# even out blotchy red: pull the broad red/green ratio to the lit-cheek value
_l=cv2.GaussianBlur(c,(0,0),28);_rg=_l[...,2]/np.maximum(_l[...,1],1);RG=(1.50-.15*np.clip((yy_[...,0]-.72)/.06,0,1)).astype('f4');_k=np.clip(RG/np.maximum(_rg,RG),.6,1);_lip=np.exp(-(_x/3.)**2-((_y+2.4)/1.1)**2)*(_z>5);_k=1-(1-_k)*(1-.85*_lip);c[...,2]*=_k**.8;c[...,1]*=_k**-.2
bc[...,2]*=np.clip(1.35*np.median(bc[...,1])/np.median(bc[...,2]),.6,1)
SK=np.array([.90,.90,.92]);""")
r("lt=R.uniform(-70,70,nl)","lt=R.uniform(-70,70,nl);lq=R.choice([0,.12,.75],nl,p=[.55,.15,.30]);lh=R.uniform(.62,1,nl)")
r("h=R.uniform(.55,1)*985 if tile<3 else R.uniform(.45,1)*985","h=R.uniform(.7,1)*985*lh[k]")
r("q=np.clip(R.normal(.36,.24),0,1)","q=np.clip(R.normal(.08,.10)+lq[k],0,1.15)")
r("(.34+.42*g**.7)","(.24+.60*g**.8)")
open('tex.py','w').write(t)
