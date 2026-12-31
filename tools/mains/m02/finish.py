bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
os.makedirs(f'tx_{LOD}',exist_ok=True)
def img(n,sz,nc=False):
    a=cv2.imread(f'tex/{n}.png',-1);hh=a.shape[0]
    if hh>sz:a=cv2.resize(a,(int(a.shape[1]*sz/hh),sz),interpolation=cv2.INTER_AREA)
    p=os.path.abspath(f'tx_{LOD}/{n}.png');cv2.imwrite(p,a);i=bpy.data.images.load(p,check_existing=True)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def mk(n,col=None,nr=None,rough=.8,rgb=(1,1,1),ns=1.,alpha=False,em=None,sz=1024,nsz=None,es=1.):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=0;b.inputs['Base Color'].default_value=(*rgb,1)
    if col:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=img(col,sz);nt.links.new(t.outputs[0],b.inputs['Base Color'])
        if alpha:q=nt.nodes.new('ShaderNodeMath');q.operation='GREATER_THAN';q.inputs[1].default_value=.35;nt.links.new(t.outputs[1],q.inputs[0]);nt.links.new(q.outputs[0],b.inputs['Alpha'])
    if nr and LOD!='low':
        t=nt.nodes.new('ShaderNodeTexImage');t.image=img(nr,nsz or sz,True);k=nt.nodes.new('ShaderNodeNormalMap');k.inputs[0].default_value=ns;nt.links.new(t.outputs[0],k.inputs[1]);nt.links.new(k.outputs[0],b.inputs['Normal'])
    if em:t=nt.nodes.new('ShaderNodeTexImage');t.image=img(em,max(256,sz//2));nt.links.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=es
    m.use_backface_culling=n in('face','back','hands','eye','cap','robe','pants');return m
ct,sm,TX=CF['ct'],CF['small'],CF['tex']
M=dict(teeth=mk('teeth','teeth',None,.25,sz=128),face=mk('face','face','face_n',.6,sz=TX,ns=.9,em='face_e',es=2.4),back=mk('back','back','back_n' if LOD in('ultra','high') else None,.6,sz=TX//2,em='back_e',es=2.4,nsz=TX//4),eye=mk('eye','eye',None,.08,sz=512 if TX>512 else 256,em='eye_e'),
 hair=mk('hair','hair',None,.86,alpha=True,sz=1024 if LOD!='low' else 512),cap=mk('cap','cap','cap_n',.95,sz=sm,ns=.6), 
 hand=mk('hands','skin','skin_n',.6,sz=ct,ns=.8,em='skin_e',es=2.4,nsz=ct//2),robe=mk('robe','robe','weave_n',.92,sz=sm,ns=.55),black=mk('black','black','weave_n',.9,sz=sm,ns=.6),ivory=mk('ivory','ivory','weave_n',.92,sz=sm,ns=.5),
 pants=mk('pants','pants','pants_n',.93,sz=min(1024,ct),ns=.8),sole=mk('sole',None,None,.85,rgb=(.16,.10,.055)))
ad=bpy.data.armatures.new('Rig');ao=bpy.data.objects.new('Rig',ad);sc.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
for b in BN:
    e=ad.edit_bones.new(b);hh_,tt_=jp(rig[b]['head']),jp(rig[b]['tail'])
    if b=='Root':hh_,tt_=np.zeros(3),np.array([0,0,.15])
    e.head=C(hh_[None])[0];e.tail=C(tt_[None])[0];e.roll=rig[b]['roll']
    if (e.tail-e.head).length<.005:e.tail=e.head+Vector((0,0,.03))
for b in BN:
    if rig[b]['parent'] and rig[b]['parent'] in bi:ad.edit_bones[b].parent=ad.edit_bones[rig[b]['parent']]
for s_,sd in(('l',1),('r',-1)):
    pr='spine_03'
    for b in('upperarm','lowerarm','hand'):
        e=ad.edit_bones.new(f'{b}2_{s_}');o=rig[f'{b}_{s_}'];e.head=C(to2(jp(o['head']),sd)[None])[0];e.tail=C(to2(jp(o['tail']),sd)[None])[0];e.roll=o['roll'];e.parent=ad.edit_bones[pr];pr=f'{b}2_{s_}'
bpy.ops.object.mode_set(mode='OBJECT')
obs=[];tot=0;INF={}
for pi_,q in enumerate(parts):
    v=C(q['v']);me=bpy.data.meshes.new(q['n']);me.from_pydata(v.tolist(),[],[list(map(int,x)) for x in q['f']]);ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',np.concatenate(q['uv']).astype('f4').ravel())
    for m in(q['mat'] if isinstance(q['mat'],list) else [q['mat']]):me.materials.append(M[m])
    if 'mi' in q:me.polygons.foreach_set('material_index',q['mi'])
    ob=bpy.data.objects.new(q['n'],me);sc.collection.objects.link(ob);w=q['w']
    for i,b in enumerate(BN2):
        ix=np.where(w[:,i]>.01)[0]
        if len(ix):
            vg=ob.vertex_groups.new(name=b)
            for x in ix:vg.add([int(x)],float(w[x,i]),'REPLACE')
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update()
    if 'cn' in q:me.normals_split_custom_set_from_vertices(C(q['cn']).tolist())
    def ap(t,**k):
        bpy.context.view_layer.objects.active=ob;x=ob.modifiers.new('m',t)
        for a,c in k.items():setattr(x,a,c)
        bpy.ops.object.modifier_apply(modifier=x.name)
    if q.get('sub'):ap('SUBSURF',levels=1,render_levels=1)
    r=q.get('ratio',1)
    if q['n']=='head':
        r=CF['head']
        if LOD in('medium','low'):
            vg=ob.vertex_groups.new(name='dec');V_=Vs[ids_h];G2=lambda x0,y0,rx,ry:np.exp(-((np.abs(V_[:,0])-x0)/rx)**2-((V_[:,1]-y0)/ry)**2)*(V_[:,2]>3);kp=np.clip(.45*(V_[:,2]>1.5)+.4*G2(2.4,3.2,2.,1.8)+(.95 if LOD=='low' else .8)*G2(0,-2.5,4.6,2.2)+.35*(V_[:,1]<-9.5)*(np.abs(V_[:,0])>3.)+.6*(np.abs(V_[:,0])>6.6)*(V_[:,1]>-3)*(V_[:,1]<5)*(V_[:,2]>-2.5),0,.95)
            for i_,k_ in enumerate(kp):vg.add([i_],float(1-k_),'REPLACE')
            ap('DECIMATE',ratio=r,vertex_group='dec',vertex_group_factor=.6);ob.vertex_groups.remove(ob.vertex_groups['dec']);r=1
    if r<1:
        n0=np.empty(len(ob.data.vertices)*3,'f4');c0_=n0.copy();ob.data.vertices.foreach_get('co',c0_);ob.data.vertices.foreach_get('normal',n0);c0_=c0_.reshape(-1,3);n0=n0.reshape(-1,3);ap('DECIMATE',ratio=r)
        if q['n'] in('robe','pants','skirt','arms'):                         # keep the fine folds in the shading
            ob.data.update();c1_=np.array([x.co for x in ob.data.vertices]);own=np.array([x.normal for x in ob.data.vertices]);d_,j_=cKDTree(c0_).query(c1_,k=4);nn_=nzv((n0[j_]*(1/(d_+1e-4))[...,None]).sum(1));bad=(nn_*own).sum(1)<.3;nn_[bad]=own[bad];ob.data.normals_split_custom_set_from_vertices(nn_.tolist())
    ob.data.validate();tr_=sum(len(x.vertices)-2 for x in ob.data.polygons);tot+=tr_;INF[q['n']]=INF.get(q['n'],0)+tr_;obs.append((ob,q))
print(LOD,INF);print(LOD,'TRIS',tot)
# ---------- soft contact shading, stored per vertex
av_,af_=[],[];k0=0
for ob,q in obs:
    if q['n'] in('hair','lash','eye','teeth'):continue
    c=np.array([x.co for x in ob.data.vertices]);av_.append(c);af_+=[[a+k0 for a in x.vertices] for x in ob.data.polygons];k0+=len(c)
bvA=BVHTree.FromPolygons(np.vstack(av_).tolist(),af_);R=np.random.RandomState(2);NR=26;dirs=nzv(R.randn(NR,3))
for ob,q in obs:
    me=ob.data;n=len(me.vertices);a=np.ones(n)
    if not q.get('ao'):continue
    for i,x in enumerate(me.vertices):
        nn=np.array(x.normal);d=nzv(dirs+nn*1.02);p=x.co+Vector(nn*.003);h=0
        for e in d:
            t=bvA.ray_cast(p,Vector(e),.16)
            if t[0] is not None:h+=1-.7*t[3]/.16
        a[i]=1-h/NR
    a=np.clip(.30+.95*a,0,1)
    if q['mat']=='hand':a=1-(1-a)*.75
    col=np.repeat(a[:,None],3,1)
    if q['mat']=='black' or q['n'] in('robe','skirt'):                       # faded cloth texture, dyed dark except where it is worn
        co_=np.array([x.co for x in me.vertices]);y_=np.c_[co_[:,0],co_[:,2],-co_[:,1]];we=np.zeros(n)
        if q.get('edge') is not None and len(q['edge']):we=np.exp(-cKDTree(q['edge']).query(y_)[0]/q.get('er',.012))
        nz_=noise3(y_,42.,3.,3);nb_=noise3(y_,9.,7.,3);we=np.clip(we*(.75+1.5*nz_)+np.clip(nb_-.30,0,1)*.5+.10*nz_,0,1)[:,None];dk=np.array([.135,.13,.13]) if q['mat']=='black' else np.array([.115,.075,.08]);col=col*(dk*(1-we)+we)
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.c_[col,np.ones(n)].astype('f4').ravel());me.color_attributes.active_color=ca
# join by kind to keep the draw calls down
def join(names,new):
    o=[x for x,q in obs if q['n'] in names]
    if not o:return
    bpy.ops.object.select_all(action='DESELECT')
    for x in o:x.select_set(True)
    bpy.context.view_layer.objects.active=o[0]
    if len(o)>1:bpy.ops.object.join()
    o[0].name=new;o[0].data.name=new
for a,b in((('eye',),'eye'),(('teeth',),'teeth'),(('arms',),'arms'),(('robe','inner','skirt'),'robe'),(('lapel','trim','sash','lining'),'sash'),(('tabi','strap','sole'),'shoes')):join(a,b)
for ob in [x for x in bpy.data.objects if x.type=='MESH']:ob.parent=ao;x=ob.modifiers.new('arm','ARMATURE');x.object=ao
exec(open('idle.py').read())
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'out/{LOD}.glb'),export_format='GLB',export_image_format='WEBP',export_image_quality=dict(ultra=82,high=82,medium=74,low=78)[LOD],export_animations=True,export_yup=True,export_tangents=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
exec(open('restpose.py').read())
print(os.path.getsize(f'out/{LOD}.glb')/1e6,'MB')
