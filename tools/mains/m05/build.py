import bpy,sys,pickle,cv2,bmesh
from body import *
from scipy.spatial import cKDTree
from ras import *
from skin import hairfield
LOD=sys.argv[1]
CF={'ultra':dict(head=.72,suit=.38,red=.8,sock=.8,tex=2048,st=2048,sn=1024,ct=1024,ht=1024,locks=400,sub=8,seg=5,hand=.62),
    'high':dict(head=.38,suit=.203,red=.5,sock=.55,tex=2048,st=2048,sn=1024,ct=512,ht=1024,locks=290,sub=6,seg=4,hand=.33),
    'medium':dict(head=.24,suit=.072,red=.22,sock=.26,tex=1024,st=1024,sn=1024,ct=512,ht=512,locks=191,sub=4,seg=3,hand=.19),
    'low':dict(head=.15,suit=.0285,red=.12,sock=.13,tex=512,st=768,sn=0,ct=256,ht=512,locks=116,sub=3,seg=3,hand=.13)}[LOD]
rng=np.random.RandomState(11);M=np.load('poseM.npy');Q=pickle.load(open('atlas.pkl','rb'));SP=Q['parts'];XB=Q['XB'];BX=Q['BX'];NX=len(XB);nj=joint['joint-neck']
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def nzz(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
parts=[]
def add(n,v,f,uv,w,mat,**k):
    w=np.asarray(w);w=np.hstack([w,np.zeros((len(w),len(BX)-w.shape[1]))]);parts.append(dict(n=n,v=np.asarray(v),f=f,uv=uv,w=w,mat=mat,**k))
def group(ns):
    v=[];f=[];uv=[];w=[];o=0
    for n in ns:q=SP[n];v.append(q['v']);w.append(q['w']);f+=[[int(a)+o for a in x] for x in q['f']];uv+=q['uv'];o+=len(q['v'])
    return np.vstack(v),f,uv,np.vstack(w)
for n,ns in(('jacket',['jacket']),('trousers',['trousers']),('lapels',['lapA','lapB']),('belt',['belt1','belt2','knot','tail_l','tail_r']),('headband',['band','bknot','btail_l','btail_r'])):
    add(n,*group(ns),'suit',suit=1)
v,f,uv,w=cloth(*SHOE);add('shoes',v,f,uv,w,'shoes')
# ---------- hands
hb=[bi[b] for b in BN if any(b.startswith(x) for x in('hand','thumb','index','middle','ring','pinky'))];hw=WM[:,hb].sum(1);la=WM[:,[bi['lowerarm_l'],bi['lowerarm_r']]].sum(1)
def dwr(i):
    s='l' if V[i,0]>0 else 'r';a,b=joint[f'joint-{s}-elbow'],joint[f'joint-{s}-hand'];return (V[i]-a)@(b-a)/((b-a)@(b-a))
hf=[i for i in np.where(G=='body')[0] if all(hw[j]>.5 or (la[j]>.4 and dwr(j)>.45) for j in F[i])]
def crop(t): return np.c_[(t[:,0]-.34)/.42,(t[:,1])/.21]
ids=np.unique(np.concatenate([F[i] for i in hf]));re=-np.ones(len(V),int);re[ids]=np.arange(len(ids));add('hands',V[ids],[list(re[F[i]]) for i in hf],[crop(Tt[FT[i]]) for i in hf],WM[ids],'hand')
exec(open('fix_wrist.txt').read())
# ---------- head
D=np.load('ict.npz');v0=D['v'].astype(float);Vs=np.load('head.npz')['V'].astype(float);X=np.load('headxf.npz');s_,off=float(X['s']),X['off'];H=lambda x:x*s_+off
mat=D['mat'];Fq=D['F'];Tq=D['T'];hm=mat<=1;hF=[[a for a in q if a>=0] for q in Fq[hm]];hT=[[a for a in q if a>=0] for q in Tq[hm]];hM=mat[hm];yv=v0[:,1]
hw_=np.zeros((len(v0),len(BN)));t=ss(-12,-5.5,yv);u=ss(-17,-12.5,yv);hw_[:,bi['head']]=t;hw_[:,bi['neck_01']]=(1-t)*u;hw_[:,bi['spine_03']]=(1-t)*(1-u)
hy=H(Vs);cy=lambda p:p[:,1]-np.interp(p[:,2],[-.06,.13],[1.515,1.425])
_hs=np.r_[hairfield(v0[:11248],-.75),np.zeros(len(v0)-11248)];fa=[i for i in range(len(hF)) if _hs[hF[i]].min()<1.6 and cy(hy[hF[i]]).max()>0 and np.abs(hy[hF[i]][:,0]).min()<.105]
ids=np.unique(np.concatenate([hF[i] for i in fa]));re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids));ids_h=ids
_hv=H(Vs[ids]).copy();_dr=ss(1.565,1.50,_hv[:,1])*ss(.05,.10,np.abs(_hv[:,0]));_hv[:,1]-=.02*_dr;_bk=ss(1.57,1.53,_hv[:,1])*(_hv[:,2]<-.0);_hv[:,2]+=.012*_bk
_u,_fi,_iv=np.unique(np.round(_hv,5),axis=0,return_index=True,return_inverse=True);_iv=_iv.ravel();print('welded',len(_hv)-len(_u));_hv=_hv[_fi];ids=ids[_fi];ids_h=ids
_ok=[len(set(_iv[re[hF[i]]].tolist()))==len(hF[i]) for i in fa];fa=[i for i,o_ in zip(fa,_ok) if o_]
add('head',_hv,[_iv[re[hF[i]]].tolist() for i in fa],[D['vt'][hT[i]]-[hM[i],0] for i in fa],hw_[ids],['face','back'],mi=[int(hM[i]) for i in fa])
hd=np.zeros(len(BN));hd[bi['head']]=1
for a,b,sd in((21451,22221,1),(23021,23791,-1)):
    e=Vs[a:b];c=e.mean(0);fe=[[x-a for x in q if x>=0] for q in Fq[(mat==(4 if sd>0 else 6))]]
    if LOD in('medium','low'):
        fe2=[];n1,n2=(14,8) if LOD=='medium' else (8,5);r=1.5;vv=[[0,0,r]]
        for i in range(1,n2):
            for j in range(n1):th=i/n2*1.9;p=j/n1*6.283;vv.append([r*np.sin(th)*np.cos(p),r*np.sin(th)*np.sin(p),r*np.cos(th)])
        for j in range(n1):fe2.append([0,1+j,1+(j+1)%n1])
        for i in range(n2-2):
            for j in range(n1):a0=1+i*n1;fe2.append([a0+j,a0+n1+j,a0+n1+(j+1)%n1,a0+(j+1)%n1])
        lo_,hi_=e.min(0),e.max(0);rr_=(hi_[0]-lo_[0])/2;cc=(lo_+hi_)/2;cc[2]=lo_[2]+rr_;e=np.array(vv)/1.5*rr_+cc;fe=fe2
    gz=np.array([-.035*sd,-.02,1]);gz/=np.linalg.norm(gz);d=(e-c)/np.linalg.norm(e-c,axis=1,keepdims=True);rx=np.array([1,0,0])-gz*gz[0];rx/=np.linalg.norm(rx);ry=np.cross(gz,rx)
    an=np.arccos(np.clip(d@gz,-1,1))/np.radians(70);n=np.hypot(d@rx,d@ry)+1e-9;uvv=np.c_[.5+.5*np.minimum(an,.99)*(d@rx)/n,.5+.5*np.minimum(an,.99)*(d@ry)/n]
    add('eye',H(e),fe,[uvv[q] for q in fe],np.tile(hd,(len(e),1)),'eye')
if LOD in('ultra','high'):
    lf=np.where(mat==11)[0];lf=np.array([i for i in lf if Vs[Fq[i][Fq[i]>=0]].mean(0)[1]>Vs[21451:22221].mean(0)[1]+.12]);ids=np.unique(Fq[lf][Fq[lf]>=0]);re=-np.ones(len(v0),int);re[ids]=np.arange(len(ids));add('lash',H(Vs[ids]),[[int(re[a]) for a in q if a>=0] for q in Fq[lf]],[D['vt'][q[q>=0]]-[6,0] for q in Tq[lf]],np.tile(hd,(len(ids),1)),'lash',nodec=1)
# ---------- hair
Vh=Vs[:11248];Fh=[q for q in hF if max(q)<11248];hN=nm(Vh,Fh);hs=hairfield(v0[:11248],-.75);bandc=lambda p:6.8+1.75*np.cos(np.arctan2(p[:,0],p[:,2]+.5))+.25*np.cos(2*np.arctan2(p[:,0],p[:,2]+.5))
db=lambda p:p[:,1]-bandc(p)                                 # height above the middle of the headband
bdv=(SP['band']['v']-off)/s_;bth=np.arctan2(bdv[:,0],bdv[:,2]+.5);bR=np.array([np.hypot(bdv[k,0],bdv[k,2]+.5).max() for k in(np.abs((bth-a+np.pi)%(2*np.pi)-np.pi)<.06 for a in np.linspace(-np.pi,np.pi,49))])
cq=[q for q in Fh if hs[q].min()>(.9 if Vh[q][:,2].max()>.2 and db(Vh[q]).max()<0 else .05) and not(np.abs(db(Vh[q])).max()<1.2)];ids=np.unique(np.concatenate(cq));re=-np.ones(11248,int);re[ids]=np.arange(len(ids))
dbv=db(Vh[ids]);cl=np.where(dbv>0,.10+.55*ss(1.0,3.2,dbv),.06+.12*ss(-1.,-2.,dbv))*ss(.05,.9,hs[ids])
def suv(q):
    p=Vh[q]-[0,4,0];x=np.c_[np.arctan2(p[:,0],p[:,2])*3,p[:,1]*.32];x[:,0]-=np.round((x[:,0]-x[0,0])/(6*np.pi))*6*np.pi;return x
add('cap',H(Vh[ids]+hN[ids]*cl[:,None]),[list(re[q]) for q in cq],[suv(q) for q in cq],np.tile(hd,(len(ids),1)),'cap')
tr=np.array([[q[0],q[a],q[a+1]] for q in Fh for a in range(1,len(q)-1)]);tc=Vh[tr].mean(1);th=hs[tr].min(1);ar=np.linalg.norm(np.cross(Vh[tr[:,1]]-Vh[tr[:,0]],Vh[tr[:,2]]-Vh[tr[:,0]]),axis=1)
tree=cKDTree(Vh)
def poisson(w,n):                                             # evenly spread roots
    k=rng.choice(len(tr),n*8,p=w/w.sum());b=rng.dirichlet([1,1,1],n*8);p=(Vh[tr[k]]*b[...,None]).sum(1);keep=[0];dmin=np.full(len(p),1e9)
    for _ in range(n-1):dmin=np.minimum(dmin,np.linalg.norm(p-p[keep[-1]],axis=1));keep.append(int(dmin.argmax()))
    return p[keep]
crown=np.array([.6,13.,-4.5])
def flow(p):                                                  # which way the hair is combed
    n=hN[tree.query(p)[1]];r=p-crown;r=r-(r*n).sum(1,keepdims=True)*n;r=nzz(r);sw=np.stack([np.sin(p[:,2]*.9+p[:,1]*.5)*.35-.55*ss(2,8,p[:,2])*ss(8,11,p[:,1]),np.zeros(len(p)),.25*ss(9,12,p[:,1])],1)
    c=np.stack([np.sin(p@np.array(k)+i) for i,k in enumerate(((.9,.4,.7),(.5,.8,-.6),(-.7,.5,.9)))],1)*.42;d=r+sw+c*ss(6,10,p[:,1])[:,None];return nzz(d-(d*n).sum(1,keepdims=True)*n),n
def trace(p,L,lift,seg,grav):
    f,n=flow(p);d=nzz(f+n*lift[:,None]);x=p-d*.15;P=[x];up=db(p)>0
    S=seg*3
    for i in range(S):
        t=(i+1)/S;x=x+d*(L/S)[:,None];f2,n2=flow(x);dd,ii=tree.query(x);sd=((x-Vh[ii])*n2).sum(1);x=x+n2*np.maximum(np.where(up,.35+.3*t,.12+.12*t)-sd,0)[:,None]
        a=np.arctan2(x[:,0],x[:,2]+.5);R=np.interp(a,np.linspace(-np.pi,np.pi,49),bR)+.10;r=np.hypot(x[:,0],x[:,2]+.5);k=up&(np.abs(db(x))<1.75)&(r<R);x[k]=np.c_[np.sin(a[k])*R[k],x[k,1],-.5+np.cos(a[k])*R[k]]   # over the headband, never through
        d=nzz(d*.80+f2*.12+np.array([0,-1.,0])*(grav*(t+.25))[:,None]);P.append(x)
    return np.stack(P,1)[:,::3]
C_=[];Nn=[];Tt_=[];W_=[]
SG=CF['seg']
def locks(p,L,lift,grav,sub,wid,spread,conv):
    G_=trace(p,L,lift,SG,grav);n=len(p)
    for k in range(sub):
        f,nn=flow(p);sd=nzz(np.cross(f,nn));u=(k+.5)/sub*2-1 if sub>1 else 0;o=sd*(u*np.ravel(spread)*rng.uniform(.7,1.1,n))[:,None]+f*(rng.uniform(-.45,.45,n)*np.ravel(spread))[:,None];lv=rng.uniform(-.12,.30,n)*(1-u*u*.5)
        t=np.linspace(0,1,SG+1);P=G_+o[:,None]*(1-conv*t**1.2)[None,:,None]+nn[:,None]*(lv[:,None]*np.sin(np.pi*np.minimum(t*.8+.1,1))[None])[...,None];ln=rng.uniform(.82,1.12,n);P=P[:,:1]+(P-P[:,:1])*ln[:,None,None]
        C_.append(P);Nn.append(nn);W_.append(np.asarray(wid)*rng.uniform(.8,1.2,n));Tt_.append(rng.randint(0,3,n))
top=ar*(th>.0)*(db(tc)>1.0);edge_=ss(2.2,.6,th)*(tc[:,2]>-1.);sb_=lambda q:(q[:,2]>-.2)&(q[:,1]<5.5);low=ar*(th>np.where(sb_(tc),.5,.12))*(db(tc)<-1.25)*(1+1.8*edge_)*np.where(sb_(tc),0.,1.)
nT=int(CF['locks']*.72);p=poisson(top,nT);fr=ss(5,9,p[:,2])*ss(8.5,10.5,p[:,1]);cr=ss(9,12.5,p[:,1]);LT_=rng.uniform(3.6,5.6,nT)*(.62+.38*cr)*(1+.12*fr)
size=(430/CF['locks'])**.5*(13/CF['sub'])**.35
locks(p,LT_,(.62+.35*fr+rng.uniform(-.15,.25,nT))*(.45+.55*cr),.16+.10*(1-cr)+.10*fr+rng.uniform(-.05,.05,nT),CF['sub'],.62*size,.62*size**.6,.82)
nL=int(CF['locks']*.9);p=poisson(low,nL);nap=ss(-4.5,.5,p[:,1])*(.55+.45*ss(1.5,-1,p[:,2]));locks(p,np.where(sb_(p),rng.uniform(1.1,1.7,nL),rng.uniform(1.0,1.6,nL)*(.55+.6*nap)),np.where(sb_(p),.05,.16),np.full(nL,.18),max(2,CF['sub']//4),.68*size*np.where(sb_(p),.50,1.),np.where(sb_(p),.28,.50)[:,None],.35);_k=len(Tt_)-max(2,CF['sub']//4)
for i_ in range(_k,len(Tt_)):e_=(p[:,2]>2.2)|(p[:,1]<-2.5);Tt_[i_]=np.where(e_&(rng.rand(nL)<.7),3,Tt_[i_])
cc=np.concatenate(C_);nn=np.concatenate(Nn);wd=np.concatenate(W_);ti=np.concatenate(Tt_);n=len(cc);tg=nzz(np.gradient(cc,axis=1));rc=nzz(cc-np.array([0,4,-.5]));sd=nzz(np.cross(tg,rc))
rl=rng.uniform(-.55,.55,n)[:,None,None];s2=nzz(sd*np.cos(rl)+np.cross(tg,sd)*np.sin(rl));t=np.linspace(0,1,SG+1);tp=(wd[:,None]*np.interp(t,[0,.25,.7,1],[.75,1,.85,.30])[None])[...,None]
vv=np.stack([cc-s2*tp/2,cc+s2*tp/2],2).reshape(-1,3);K=2*(SG+1);sf=nzz(np.cross(s2,tg));sf*=np.sign((sf*rc).sum(-1,keepdims=True));nr=nzz(rc*.6+sf*.4);cn=np.stack([nzz(nr-s2*.35),nzz(nr+s2*.35)],2).reshape(-1,3)
fs_=[];uvc=[];u0=(ti%2)*.5;w0=(ti//2)*.5
for i in range(n):
    for j in range(SG):o=K*i+2*j;fs_.append([o,o+1,o+3,o+2]);a_,b_=w0[i]+.004+.488*j/SG,w0[i]+.004+.488*(j+1)/SG;uvc.append(np.array([[u0[i]+.08,a_],[u0[i]+.42,a_],[u0[i]+.42,b_],[u0[i]+.08,b_]]))
add('hair',H(vv),fs_,uvc,np.tile(hd,(len(vv),1)),'hair',cn=cn,nodec=1)
# ================= blender
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
os.makedirs(f'tx_{LOD}',exist_ok=True)
def img(n,sz,nc=False):
    a=cv2.imread(f'tex/{n}.png',-1)
    if a.shape[0]>sz:a=cv2.resize(a,(int(a.shape[1]*sz/a.shape[0]),sz),interpolation=cv2.INTER_AREA)
    p=os.path.abspath(f'tx_{LOD}/{n}.png');cv2.imwrite(p,a);i=bpy.data.images.load(p)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def mk(n,col=None,nr=None,rough=.8,ns=1.,alpha=False,sz=1024,nsz=None,ds=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=0
    t=nt.nodes.new('ShaderNodeTexImage');t.image=img(col,sz);nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if alpha:q=nt.nodes.new('ShaderNodeMath');q.operation='GREATER_THAN';q.inputs[1].default_value=.35;nt.links.new(t.outputs[1],q.inputs[0]);nt.links.new(q.outputs[0],b.inputs['Alpha'])
    if nr and LOD!='low':t=nt.nodes.new('ShaderNodeTexImage');t.image=img(nr,nsz or sz,True);k=nt.nodes.new('ShaderNodeNormalMap');k.inputs[0].default_value=ns;nt.links.new(t.outputs[0],k.inputs[1]);nt.links.new(k.outputs[0],b.inputs['Normal'])
    m.use_backface_culling=not(alpha or ds);return m
ao=make_rig([(n,h,t,p) for n,h,t,p in XB])
def hinorm(q):                                              # smooth normals of the full mesh, for transfer
    n=nm(q['v'],q['f']);return n
obs=[];tot=0;SU=[]
for q in parts:
    v=C(q['v']);me=bpy.data.meshes.new(q['n']);me.from_pydata(v.tolist(),[],[list(map(int,x)) for x in q['f']]);ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',np.concatenate(q['uv']).astype('f4').ravel())
    q['ms']=q['mat'] if isinstance(q['mat'],list) else [q['mat']]
    for m in q['ms']:me.materials.append(bpy.data.materials.get('_'+m) or bpy.data.materials.new('_'+m))
    if 'mi' in q:me.polygons.foreach_set('material_index',q['mi'])
    ob=bpy.data.objects.new(q['n'],me);sc.collection.objects.link(ob);w=q['w']
    for i,b in enumerate(BX):
        ix=np.where(w[:,i]>.01)[0]
        if len(ix):
            vg=ob.vertex_groups.new(name=b)
            for x in ix:vg.add([int(x)],float(w[x,i]),'REPLACE')
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update()
    if 'cn' in q:me.normals_split_custom_set_from_vertices(C(q['cn']).tolist())
    bpy.context.view_layer.objects.active=ob
    def ap(t,**k):
        x=ob.modifiers.new('m',t)
        for a,c in k.items():setattr(x,a,c)
        bpy.ops.object.modifier_apply(modifier=x.name)
    r=1 if q.get('nodec') or q['n']=='eye' else CF['suit'] if q.get('suit') else CF['head']
    if q['n'] in('belt','headband','lapels'):r=CF['red']
    if q['n']=='shoes':r=CF['sock']
    if q['n']=='hands':r=CF['hand']
    if q['n']=='head':
        if LOD in('medium','low'):
            vg=ob.vertex_groups.new(name='dec');V_=Vs[ids_h];G2=lambda x0,y0,rx,ry:np.exp(-((np.abs(V_[:,0])-x0)/rx)**2-((V_[:,1]-y0)/ry)**2)*(V_[:,2]>3);kp=np.clip(.45*(V_[:,2]>1.5)+.4*G2(2.4,3.2,2.,1.8)+.75*G2(0,-3.1,3.3,1.7)+.35*G2(0,.2,1.6,1.4)+.45*G2(2.9,3.6,2.1,1.1)+.4*(V_[:,1]<-7.5)+.6*(np.abs(V_[:,0])>6.6)*(V_[:,1]>-3)*(V_[:,1]<5)*(V_[:,2]>-2.5),0,.93)*(ids_h<11248)
            for i_,k_ in enumerate(kp):vg.add([i_],float(1-k_),'REPLACE')
            ap('DECIMATE',ratio=r,vertex_group='dec',vertex_group_factor=.6 if LOD=='medium' else .9,use_symmetry=True,symmetry_axis='X');ob.vertex_groups.remove(ob.vertex_groups['dec']);r=1
    if r<1 and q['n'] in('jacket','trousers') and LOD!='low':
        ec={}
        for f_ in q['f']:
            for i_ in range(len(f_)):k_=(min(f_[i_-1],f_[i_]),max(f_[i_-1],f_[i_]));ec[k_]=ec.get(k_,0)+1
        bd=np.unique([k_ for k_,c_ in ec.items() if c_==1]);dbd=cKDTree(q['v'][bd]).query(q['v'])[0];vg=ob.vertex_groups.new(name='dec')
        for i_,k_ in enumerate(np.clip(.10+dbd/.016,0,1)):vg.add([i_],float(k_),'REPLACE')
        ap('DECIMATE',ratio=r,vertex_group='dec',vertex_group_factor=1.);ob.vertex_groups.remove(ob.vertex_groups['dec']);r=1
    if r<1:ap('DECIMATE',ratio=r)
    me=ob.data;rim=0
    if q['n'] in('jacket','trousers'):                       # fold the open edges inwards after thinning, so cuffs and hems have thickness
        bm=bmesh.new();bm.from_mesh(me);bm.normal_update();ul_=bm.loops.layers.uv[0];rim=len(bm.verts);E_=[e for e in bm.edges if len(e.link_faces)==1 and not(q['n']=='jacket' and min(x.co.z for x in e.verts)>1.40 and abs(e.verts[0].co.x)<.2) and not(q['n']=='trousers' and e.verts[0].co.z>.6)]
        vn={x:x.normal.copy() for e in E_ for x in e.verts};inn={}
        for x in vn:
            s=Vector((0,0,0))
            for e in x.link_edges:
                if len(e.link_faces)==2:s+=(e.other_vert(x).co-x.co)
            s-=vn[x]*s.dot(vn[x]);inn[x]=s.normalized() if s.length>1e-6 else Vector((0,0,0))
        dl=bm.verts.layers.deform.verify();n1={};n2={}
        for x in vn:
            for dd,o_ in((n1,-vn[x]*.0045),(n2,-vn[x]*.0075+inn[x]*.010)):
                y=bm.verts.new(x.co+o_);dd[x]=y
                for k_,w_ in x[dl].items():y[dl][k_]=w_
        for e in E_:
            l=e.link_loops[0];a,b=l.vert,l.link_loop_next.vert;ua,ub=l[ul_].uv.copy(),l.link_loop_next[ul_].uv.copy()
            for vs_ in((b,a,n1[a],n1[b]),(n1[b],n1[a],n2[a],n2[b])):
                fc_=bm.faces.new(vs_);fc_.smooth=True
                for lo,u_ in zip(fc_.loops,(ub,ua,ua,ub)):lo[ul_].uv=u_
        bm.verts.index_update();bm.to_mesh(me);bm.free();me.update()
    if q.get('suit'):                                        # keep the folds in the shading of every level
        hn=C(nm(q['v'],q['f']));tv=cKDTree(v);co=np.array([x.co for x in me.vertices]);d,j=tv.query(co,k=1);nn_=hn[j];ln=np.array([x.normal for x in me.vertices])
        bad=(nn_*ln).sum(1)<.2;bad|=(np.arange(len(co))>=rim) if rim else False;nn_[bad]=ln[bad];me.normals_split_custom_set_from_vertices(nn_.tolist())
        if LOD!='low':
            me.calc_loop_triangles();lt=np.array([x.loops for x in me.loop_triangles]);lv=np.array([x.vertex_index for x in me.loops]);uvl=np.zeros(len(me.loops)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uvl);SU.append((co[lv[lt]],nn_[lv[lt]],uvl.reshape(-1,2)[lt],q,hn))
    if q['n']=='head' and LOD in('ultra','high'):                                       # one smooth surface across the face/back border
        vv_=np.unique(np.round(q['v'],5),axis=0,return_inverse=True);iv=vv_[1].ravel();hn=np.zeros((len(vv_[0]),3))
        for f_ in q['f']:
            for i_ in range(1,len(f_)-1):
                x_=np.cross(q['v'][f_[i_]]-q['v'][f_[0]],q['v'][f_[i_+1]]-q['v'][f_[0]]);hn[iv[[f_[0],f_[i_],f_[i_+1]]]]+=x_
        hn=C(nzz(hn));co=np.array([x.co for x in me.vertices]);d,j=cKDTree(C(vv_[0])).query(co);nn_=hn[j];ln=np.array([x.normal for x in me.vertices]);bad=(nn_*ln).sum(1)<.5;nn_[bad]=ln[bad];me.normals_split_custom_set_from_vertices(nn_.tolist())
    tr_=sum(len(x.vertices)-2 for x in me.polygons);tot+=tr_;print('  ',q['n'],tr_)
    ob.parent=ao;x=ob.modifiers.new('arm','ARMATURE');x.object=ao;obs.append(ob)
# ---------- tangent map: folds the lighter mesh lost + weave
if LOD!='low':
    S=CF['sn'];Hh=np.load('suit_h.npy');gx=cv2.Sobel(Hh,5,1,0,ksize=3)*.045;gy=cv2.Sobel(Hh,5,0,1,ksize=3)*.045
    gx,gy=[cv2.resize(a,(S,S),interpolation=cv2.INTER_AREA) for a in(gx,gy)];o=np.dstack([-gx,gy,np.ones((S,S),'f4')]).astype('f4')
    if 1:
        def rs(uv,att):
            pv=np.c_[uv.reshape(-1,2)*[S,-S]+[0,S],np.zeros(len(uv)*3)];_,K,B=raster(pv,np.arange(len(uv)*3).reshape(-1,3),S,S,0);return K,[(a[K]*B[...,None]).sum(2) for a in att]
        co=np.concatenate([s[0] for s in SU]);n0=np.concatenate([s[1] for s in SU]);uu=np.concatenate([s[2] for s in SU]).astype(float)
        e1,e2=co[:,1]-co[:,0],co[:,2]-co[:,0];d1,d2=uu[:,1]-uu[:,0],uu[:,2]-uu[:,0];det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];det=np.where(np.abs(det)<1e-12,1e-12,det);Tn=nzz((e1*d2[:,1:]-e2*d1[:,1:])/det[:,None])
        K,(NL,)=rs(uu,[n0]);NL=nzz(NL);TN=Tn[K];TN=nzz(TN-(TN*NL).sum(2,keepdims=True)*NL);BT=np.cross(NL,TN)*np.sign(det)[K][...,None]
        hu=[];ha=[]
        for s in SU:
            q,hn=s[3],s[4]
            for f,u in zip(q['f'],q['uv']):
                for i in range(1,len(f)-1):hu.append([u[0],u[i],u[i+1]]);ha.append([f[0],f[i],f[i+1]]);

        # per part offsets
        hu=np.array(hu,float);hnv=[];k0=0
        for s in SU:
            q,hn=s[3],s[4];m=sum(len(f)-2 for f in q['f']);hnv.append(hn[np.array(ha[k0:k0+m])]);k0+=m
        K2,(NH,)=rs(hu,[np.concatenate(hnv)]);NH=nzz(NH);tn=np.stack([(NH*TN).sum(2),(NH*BT).sum(2),(NH*NL).sum(2)],2);ok=(K>=0)&(K2>=0)&(tn[...,2]>.35);tn[~ok]=(0,0,1);tn=cv2.GaussianBlur(tn.astype('f4'),(0,0),1.2);tn/=np.maximum(tn[...,2:],.3);o[...,:2]+=tn[...,:2]
    o/=np.linalg.norm(o,axis=2,keepdims=True);cv2.imwrite('tex/suit_n_%s.png'%LOD,(o*127.5+127.5)[...,::-1])
ct=CF['ct'];MT=dict(face=mk('face','face','face_n',.6,sz=CF['tex'],nsz=min(1024,CF['tex']),ns=.8),back=mk('back','back',None,.65,sz=min(1024,CF['tex']) if LOD in('ultra','high') else 512 if LOD=='medium' else 256),eye=mk('eye','eye',None,.08,sz=512 if LOD!='low' else 256),hair=mk('hair','hair',None,.62,alpha=True,sz=CF['ht']),cap=mk('cap','cap','cap_n',.95,sz=512 if LOD!='low' else 256,ns=.8),suit=mk('suit','suit',f'suit_n_{LOD}',.93,sz=CF['st'],nsz=CF['sn'],ds=True),shoes=mk('shoes','shoe','shoe_n',.62,sz=ct),hand=mk('hands',f'hand_{LOD}',None,.58,sz=ct))
if LOD in('ultra','high'):MT['lash']=mk('lash','lash',None,.8,alpha=True,sz=512)
for ob,q in zip(obs,parts):
    for i,m in enumerate(q['ms']):ob.data.materials[i]=MT[m]
o=[x for x in obs if x.name.startswith('eye')];bpy.ops.object.select_all(action='DESELECT')
for x in o:x.select_set(True)
bpy.context.view_layer.objects.active=o[0];bpy.ops.object.join();print(LOD,'TRIS',tot)
# ---------- idle
pb=ao.pose.bones;ao.animation_data_create();act=bpy.data.actions.new('Idle');ao.animation_data.action=act;n=120
bpy.context.view_layer.objects.active=ao
for fr in range(0,n+1,12):
    a=2*np.pi*fr/n;sc.frame_set(fr);pose_idle(ao,a)
    for nme,h,t,p in XB:                                     # loose ends sway a little, tips late; zero at frame 0 and 120
        k=int(nme[-1]);sg=1 if '_l_' in nme else .8;b=pb[nme];ph=.55*k+(.4 if '_r_' in nme else 0);x=(np.sin(a-ph)+np.sin(ph))*(.022 if nme.startswith('belt') else .03)*sg;b.rotation_quaternion=Quaternion((1,0,0),x) if False else b.rotation_quaternion
        up=bpy.context.view_layer.update;up();m=b.matrix.copy();R=Matrix.Rotation(x,3,'X')@Matrix.Rotation(x*.6,3,'Y')@m.to_3x3();mm=R.to_4x4();mm.translation=m.translation;b.matrix=mm;up()
    for b in pb:
        b.keyframe_insert('rotation_quaternion',frame=fr)
        if b.name=='pelvis':b.keyframe_insert('location',frame=fr)
sc.frame_start=0;sc.frame_end=n;sc.frame_set(0)
for o in bpy.data.objects:
    if o.type=='MESH':o.data.validate()
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'out/{LOD}.glb'),export_format='GLB',export_image_format='WEBP',export_image_quality=88,export_animations=True,export_yup=True,export_tangents=False)
print(os.path.getsize(f'out/{LOD}.glb')/1e6,'MB')
