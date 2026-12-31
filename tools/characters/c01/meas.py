# mouth width relative to outer-eye span: portrait in 3D landmarks vs model
import numpy as np,sys
ns={};exec(open('cfg.py').read(),ns);i6=np.array(ns['I68']);L=np.load('lm.npy')
d=lambda a,b:np.linalg.norm(L[a]-L[b])
def M(V):
    e=np.linalg.norm(V[i6[36]]-V[i6[45]]);y=lambda k:V[i6[k],1]
    fx=V[:6706];w=lambda yy:np.abs(fx[np.abs(fx[:,1]-yy)<.25][:,0]).max()*2
    ch=V[i6[8],1];mo=V[i6[48:60],1].mean();return dict(mouth=np.linalg.norm(V[i6[48]]-V[i6[54]])/e,open_=(y(62)-y(66))/e,lips=(y(51)-y(57))/e,cheek=w(0)/e,mouthw=w(mo)/e,chinw=w(ch+1.2)/e)
print('photo 3d',dict(mouth=round(d(61,291)/d(33,263),3),open_=round(d(13,14)/d(33,263),3),lips=round(d(0,17)/d(33,263),3)))
print('photo 2d far/near corner ok')
if __name__=='__main__':
    Q=np.load('ref.npz');print('ref',{k:round(float(v),3) for k,v in M(Q['Vs']).items()})
