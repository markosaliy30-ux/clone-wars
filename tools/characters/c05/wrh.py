import re,numpy as np
src=open('wrd.py').read();exec(src[:src.index("for w in(")])
for w in('c03','c07','c09'):
    d,o=(f'../{w}/out',f'../{w}/backup_wrist/out') if w!='c09' else ('../../out','../../backup_c09/before_wrist/out')
    for l in('ultra','high','medium','low'):
        a,b=L(f'{o}/{l}.glb'),L(f'{d}/{l}.glb');ch=[]
        for k in a[3]:
            p,q=a[3][k],b[3][k];same=all(np.array_equal(a[1](p['attributes'][t]),b[1](q['attributes'][t])) for t in p['attributes']) and np.array_equal(a[1](p['indices']),b[1](q['indices']))
            if not same:ch.append(k[2])
        print(w,l,'meshes changed:',ch,'| images changed:',sorted({x[0] for x in set(a[2])^set(b[2])}))
