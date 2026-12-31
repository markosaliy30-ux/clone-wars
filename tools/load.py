# pack ICT meshes into npz
import numpy as np,glob,os
from concurrent.futures import ProcessPoolExecutor as X
def V(p): return np.array([l.split()[1:4] for l in open(p) if l.startswith('v ')],dtype=np.float32)
if __name__=='__main__':
    p='ict/generic_neutral_mesh.obj';v=V(p);vt=[];F=[];T=[];mat=[];ms=[];m=-1
    for l in open(p):
        if l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('usemtl'): ms.append(l.split()[1]);m=len(ms)-1
        elif l.startswith('f '):
            q=[x.split('/') for x in l.split()[1:]];f=[int(a[0])-1 for a in q];t=[int(a[1])-1 for a in q]
            if len(f)==3:f.append(-1);t.append(-1)
            F.append(f);T.append(t);mat.append(m)
    with X(4) as e: I=np.stack(list(e.map(V,[f'ict/identity{i:03d}.obj' for i in range(100)])))-v
    E=[f for f in sorted(glob.glob('ict/*.obj')) if not('identity' in f or 'generic' in f)]
    with X(4) as e: Q=np.stack(list(e.map(V,E)))-v
    np.savez('ict.npz',v=v,vt=np.array(vt),F=np.array(F),T=np.array(T),mat=np.array(mat),ms=ms,I=I,E=Q,En=[os.path.basename(f)[:-4] for f in E])
    print(v.min(0),v.max(0),I.shape,Q.shape,ms,np.linalg.norm(I,axis=2).mean(1)[[0,1,10,50,99]])
