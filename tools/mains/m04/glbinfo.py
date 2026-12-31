import json,struct,sys
for f in sys.argv[1:]:
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);t=0
    for m in j['meshes']:
        for p in m['primitives']:t+=j['accessors'][p['indices']]['count']//3
    im={i.get('name'):j['bufferViews'][i['bufferView']]['byteLength']//1000 for i in j['images']}
    print(f,'tris',t,'MB',round(len(b)/1e6,2),'bones',[len(s['joints']) for s in j['skins']],'anims',[a['name'] for a in j['animations']],'img kB',sum(im.values()));print('  ',im,[m['name'] for m in j['materials']]) if len(sys.argv)<3 else 0
