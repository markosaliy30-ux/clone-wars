import json,struct,sys,os
ref=set(json.load(open('mh/rig.json')))
for l in('ultra','high','medium','low'):
    p=f'out/{l}.glb';b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);A=g['accessors'];t=sum(A[p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives'])
    jn={g['nodes'][j]['name'] for j in g['skins'][0]['joints']}
    pts=[A[p['attributes']['POSITION']] for m in g['meshes'] for p in m['primitives']]
    print(l,t,'tris',round(len(b)/1e6,2),'MB; bones',len(jn),'match' if jn==ref else jn^ref,'; anims',[a['name'] for a in g['animations']],'; skins',len(g['skins']),'; y',round(min(a['min'][1] for a in pts),4),round(max(a['max'][1] for a in pts),3),'; prims',len(pts),sorted(m['name'] for m in g['materials']))
