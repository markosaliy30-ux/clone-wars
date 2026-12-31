import struct,json,sys
def rd(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];return json.loads(d[20:20+n]),d[28+n:]
g,b=rd('out/ultra.glb');h,c=rd('../../chars/c08/out/ultra.glb');ix={n.get('name'):i for i,n in enumerate(g['nodes'])};b=b+b'\0'*(-len(b)%4);off=len(b);a=json.loads(json.dumps(h['animations'][0]));am={}
def acc(i):
    if i not in am:
        A=dict(h['accessors'][i]);v=dict(h['bufferViews'][A['bufferView']]);v['byteOffset']=v.get('byteOffset',0)+off;g['bufferViews'].append(v);A['bufferView']=len(g['bufferViews'])-1;g['accessors'].append(A);am[i]=len(g['accessors'])-1
    return am[i]
for s in a['samplers']:s['input']=acc(s['input']);s['output']=acc(s['output'])
for ch in a['channels']:ch['target']['node']=ix[h['nodes'][ch['target']['node']]['name']]
a['channels']=[x for x in a['channels'] if x['target']['path']=='rotation'];print('missing tracks on lower arms:',not any('2_' in g['nodes'][x['target']['node']]['name'] and g['nodes'][x['target']['node']]['name'].startswith(('upperarm2','lowerarm2','hand2')) for x in a['channels']))
g['animations']=[a];b+=c;g['buffers'][0]['byteLength']=len(b);j=json.dumps(g).encode();j+=b' '*(-len(j)%4);b+=b'\0'*(-len(b)%4);o=struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(b),0x4E4942)+b;open('site/models/pose/ultra.glb','wb').write(b'glTF'+struct.pack('<II',2,12+len(o))+o)
