# hem rims, one UV layout for suit + belt + headband, ray-cast occlusion, painted cloth texture -> atlas.pkl, tex/suit.png
from body import *
import pickle,cv2,bmesh
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from ras import *
Q=pickle.load(open('suit.pkl','rb'));P_=Q['parts'];M=np.load('poseM.npy');order=list(P_)
def bnd(f):
    e={}
    for q in f:
        for i in range(len(q)):k=(min(q[i-1],q[i]),max(q[i-1],q[i]));e.setdefault(k,[]).append((q[i-1],q[i]))
    return [c[0] for k,c in e.items() if len(c)==1]
# ---- occlusion in the idle pose
occ=[];o=0;fs=[]
def addo(v,f):
    global o
    occ.append(v);fs.extend([[int(a)+o for a in q] for q in f]);o+=len(v)
for n in [x for x in order if "tail_" not in x]:addo(P_[n]['vi'],P_[n]['f'])
Z=np.load('head.npz');X=np.load('headxf.npz');D=np.load('ict.npz');hq=[[a for a in q if a>=0] for q,m in zip(D['F'],D['mat']) if m<=1 and max(q)<11248];hd=np.zeros((26719,len(BN)));hd[:,bi['head']]=1
addo(lbs(Z['V']*X['s']+X['off'],hd,M),hq)
hw=WM[:,[bi[b] for b in BN if b.startswith(('hand','lowerarm','thumb','index','middle','ring','pinky'))]].sum(1);B=lbs(V,WM,M);addo(B,[F[i] for i in np.where(G=='body')[0] if all(hw[j]>.6 for j in F[i])]);addo(np.array([[-3,0,-3],[3,0,-3],[3,0,3],[-3,0,3.]]),[[0,3,2,1]])
bv=BVHTree.FromPolygons(np.vstack(occ).tolist(),fs);nl=sum(len(P_[n]['vi']) for n in('trousers','jacket'));a_=[x for x in order if 'tail_' not in x];st_=np.cumsum([0]+[len(P_[n]['vi']) for n in a_]);li=[(st_[a_.index(n)],st_[a_.index(n)+1]) for n in('lapA','lapB')];bv0=bv;bv1=BVHTree.FromPolygons(np.vstack(occ).tolist(),[f for f in fs if not any(a<=f[0]<b for a,b in li)]);R=np.random.RandomState(0).randn(56,3);R/=np.linalg.norm(R,axis=1,keepdims=True)
for n in order:
    q=P_[n];v=q['vi'];N=nm(v,q['f']);q['N']=N;ao=np.zeros(len(v))
    bv=bv1 if n in('jacket','trousers') else bv0
    for i in range(len(v)):
        d=R+N[i]*1.03;d/=np.linalg.norm(d,axis=1,keepdims=True);p=Vector(v[i]+N[i]*.0035);s=0.
        for x in d:
            h=bv.ray_cast(p,Vector(x),.30)
            if h[0] is not None:s+=1-(h[3]/.30)**.7
        ao[i]=1-s/len(d)
    q['ao']=ao;print(n,len(v),ao.min().round(2),ao.mean().round(2),flush=True)
# ---- unwrap
bpy.ops.wm.read_factory_settings(use_empty=True);vs=[];ff=[];lab=[];o=0
for k,n in enumerate(order):q=P_[n];vs.append(q.get('g',q['v']) if n in('jacket','trousers') else q['vi']);ff+=[[int(a)+o for a in f] for f in q['f']];lab+=[k*10+l for l in q['lab']];o+=len(q['v'])
me=bpy.data.meshes.new('u');me.from_pydata(C(np.vstack(vs)).tolist(),[],ff);ob=bpy.data.objects.new('u',me);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();lab=np.array(lab);print('faces kept',len(bm.faces),len(ff))
for e in bm.edges:
    l=[lab[f.index] for f in e.link_faces]
    if len(l)==2 and l[0]!=l[1]:e.seam=True
bm.to_mesh(me);bm.free();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.004);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin=.004);bpy.ops.object.mode_set(mode='OBJECT')
uv=np.zeros(len(me.loops)*2,'f4');me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2);k=0
for n in order:
    q=P_[n];u=[]
    for f in q['f']:u.append(uv[k:k+len(f)].copy());k+=len(f)
    q['uv']=u
print('uv',uv.min(0),uv.max(0))
# ---- paint
S=2048;RED={n for n in order if n not in('trousers','jacket','lapA','lapB')};T=[];TU=[];off=0;pos=[];ao=[];dst=[];red=[];fold=[]
for n in order:
    q=P_[n];g=q.get('g',q['vi']);E=bnd(q['f']) if n in('jacket','trousers') else []
    if len(E):
        b=np.unique(E);
        if n=='jacket':b=b[(g[b,1]<1.40)|(np.abs(g[b,0])>.2)]
        else:b=b[g[b,1]<.5]
        dst.append(cKDTree(g[b]).query(g)[0])
    elif n.startswith('lap'):w=np.array([-.03,-.03,.02,.27,.5,.75,.98,1.03,1.03])*.046;
    if n.startswith('lap'):
        # width across from nearest long edge
        E2=np.unique(np.array(bnd(q['f'])));dst.append(cKDTree(g[E2]).query(g)[0]*-1-10)
    elif not len(E):dst.append(np.full(len(g),9.))
    for f,u in zip(q['f'],q['uv']):
        for i in range(1,len(f)-1):T.append([f[0]+off,f[i]+off,f[i+1]+off]);TU+=[u[0],u[i],u[i+1]]
    pos.append(g);ao.append(q['ao']);red.append(np.full(len(g),float(n in RED)));off+=len(g)
T=np.array(T);TU=np.array(TU);pv=np.c_[TU*[S,-S]+[0,S],np.zeros(len(TU))];_,K,B_=raster(pv,np.arange(len(T)*3).reshape(-1,3),S,S,0);ok=(K>=0).astype('f4');at=lambda a:(a[T[K]]*B_).sum(2).astype('f4')
AO,DS,RD=at(np.concatenate(ao)),at(np.concatenate(dst)),at(np.concatenate(red));PY=at(np.vstack(pos)[:,1]);print('coverage',ok.mean())
def tn(s,sd):
    n=np.random.RandomState(sd).randn(S,S).astype('f4');n=cv2.GaussianBlur(n,(0,0),s);return n/n.std()
y,x=np.mgrid[:S,:S].astype('f4');wv=np.sin(x*2*np.pi/6)*np.sin(y*2*np.pi/6+np.pi*(np.floor(x/6)%2))      # rice-grain weave
H=wv*.5+tn(1.1,1)*.25+tn(9,2)*.35;c=np.ones((S,S,3),'f4')*np.array([183,191,195],'f4');c*=(1+.006*tn(1.2,3)+.010*tn(30,4)+.012*wv)[...,None]
def seam(d,w=.0008):return np.exp(-(d/w)**2)
la=(DS<-5);LD=-(DS+10);st=np.zeros((S,S),'f4')
for r in(.022,.0245):st=np.maximum(st,seam(DS-r)*(~la)*(DS<1))
for r in(.006,.0135,.021):st=np.maximum(st,seam(LD-r)*la)
st*=(1-RD);hemz=((DS<.022)&(DS>-1)).astype('f4')
c*=(1-.13*st)[...,None];H-=1.6*st;c*=(1+.012*hemz)[...,None]
rc=np.array([32,24,160],'f4')*(1+.02*tn(1.3,5)+.03*tn(24,6)+.05*np.sin((x+y)*2*np.pi/5))[...,None];c=c*(1-RD[...,None])+rc*RD[...,None]
_w=cv2.GaussianBlur(ok,(0,0),5);AO=cv2.GaussianBlur(AO*ok,(0,0),5)/np.maximum(_w,1e-3);k=np.clip(AO/.93,0,1)[...,None];k=.34+.66*k**1.25;c*=k**np.array([.92,.98,1.05],'f4')                   # shade slightly cool
soil=np.clip((.30-PY)/.25,0,1)*(1-RD)*.05;c*=(1-soil)[...,None]
a=cv2.erode(ok,np.ones((3,3)))
def fill(c,a):
    lv=[(c*a[...,None],a)]
    while lv[-1][0].shape[0]>2:q,w=lv[-1];lv.append((cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(w,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)))
    o=lv[-1][0]/(lv[-1][1]+1e-9)[...,None]
    for q,w in lv[-2::-1]:u=cv2.resize(o,(q.shape[1],q.shape[0]));ww=np.clip(w,0,1)[...,None];o=q/np.maximum(w,1e-6)[...,None]*ww+u*(1-ww)
    return o
cv2.imwrite('tex/suit.png',np.clip(fill(c,a),0,255));np.save('suit_h.npy',H.astype('f4'))
pickle.dump(Q,open('atlas.pkl','wb'));cv2.imwrite('q3.png',cv2.resize(cv2.imread('tex/suit.png'),(900,900)))
