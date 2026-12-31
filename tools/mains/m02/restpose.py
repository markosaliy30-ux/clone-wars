# node defaults of the lower arms = the relaxed pose (Idle frame 0); bind matrices are untouched
import struct
def restpose(fn,js=None):
    d=open(fn,'rb').read();n=struct.unpack('<I',d[12:16])[0];g=json.loads(d[20:20+n]);bn_=d[20+n:]
    names=[f'{b}2_{s}' for s in 'lr' for b in('upperarm','lowerarm','hand')];ix={o.get('name'):i for i,o in enumerate(g['nodes'])};an=g['animations'][0];out={}
    for ch in an['channels']:
        if ch['target']['path']=='rotation' and ch['target']['node'] in [ix[k] for k in names]:
            A=g['accessors'][an['samplers'][ch['sampler']]['output']];bv=g['bufferViews'][A['bufferView']];assert A['componentType']==5126
            q=struct.unpack_from('<4f',bn_,8+bv.get('byteOffset',0)+A.get('byteOffset',0));nd=g['nodes'][ch['target']['node']];nd['rotation']=[round(float(x),6) for x in q];out[nd['name']]=nd['rotation']
    assert len(out)==6,out.keys()
    j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);b=struct.pack('<II',len(j),0x4E4F534A)+j+bn_;open(fn,'wb').write(b'glTF'+struct.pack('<II',2,12+len(b))+b)
    if js:json.dump({'note':'local rotation quaternions [x,y,z,w], glTF/three.js convention; already the node defaults in every GLB','order':names,'rotation':{k:out[k] for k in names}},open(js,'w'),indent=1)
restpose(f'out/{LOD}.glb','lower_arm_pose.json')
