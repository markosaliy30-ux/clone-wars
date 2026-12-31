import json,struct,numpy as np,hashlib,sys
def L(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def A(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
    im=sorted((i.get('name'),hashlib.md5(B[j['bufferViews'][i['bufferView']].get('byteOffset',0):][:j['bufferViews'][i['bufferView']]['byteLength']]).hexdigest()) for i in j['images'])
    pr={(m['name'],i,j['materials'][p['material']]['name']):p for m in j['meshes'] for i,p in enumerate(m['primitives'])};an={}
    for c in j['animations'][0]['channels']:s=j['animations'][0]['samplers'][c['sampler']];an[j['nodes'][c['target']['node']]['name'],c['target']['path']]=A(s['output'])
    return j,A,im,pr,an
for w in('c03','c07','c09'):
    d=f'../{w}' if w!='c09' else '../..';o=d+'/backup_wrist/out' if w!='c09' else '../../backup_c09/before_wrist/out'
    for l in('ultra','high','medium','low'):
        a=L(f'{o}/{l}.glb');b=L(f'{d}/out/{l}.glb');tri=lambda x:sum(x[0]['accessors'][p['indices']]['count']//3 for p in x[3].values());ok=a[3].keys()==b[3].keys();mv=[];oth=0.;same=True
        for k in a[3]:
            p,q=a[3][k],b[3][k];P,Q=a[1](p['attributes']['POSITION']),b[1](q['attributes']['POSITION'])
            if P.shape!=Q.shape:same=False;continue
            D=Q-P;mv+=[D.min(0),D.max(0)]
            for t in p['attributes']:
                if t!='POSITION':oth=max(oth,float(np.abs(a[1](p['attributes'][t]).astype(float)-b[1](q['attributes'][t]).astype(float)).max()))
            same&=np.array_equal(a[1](p['indices']),b[1](q['indices']))
        mv=np.array(mv);ad=max(np.abs(a[4][k]-b[4][k]).max() if a[4][k].shape==b[4][k].shape else 9 for k in a[4])
        ch=[k for k in a[4] if np.abs(a[4][k]-b[4][k]).max()>1e-4];cs=[np.ptp(a[4][k]-b[4][k],axis=0).max() for k in ch]
        print(w,l,'tris',tri(a),'->',tri(b),'mats',ok,'topology',same,'move xyz',round(float(mv.min(0)[1]),5),'spread',float(np.ptp(mv,axis=0).max().round(6)),'uv/nrm/weights diff',round(oth,5),'textures',a[2]==b[2],'anim changed',[k[0]+':'+k[1] for k in ch],'varies',np.round(cs,6).tolist())
