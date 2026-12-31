import sys;sys.argv=['x','high'];import numpy as np,json,os,cv2
exec(open('base_part.py').read())
from ras import raster
import glob
def view(v,f,ang=.5,H_=420,y0=None,y1=None):
    T=np.array([[q[0],q[a],q[a+1]] for q in f for a in range(1,len(q)-1)]);c,s_=np.cos(ang),np.sin(ang);x=v[:,0]*c-v[:,2]*s_;z=v[:,0]*s_+v[:,2]*c;y=v[:,1]
    y0=y.min() if y0 is None else y0;y1=y.max() if y1 is None else y1;k=(H_-20)/max(y1-y0,(x.max()-x.min()));W_=H_
    P_=np.c_[W_/2+(x-(x.max()+x.min())/2)*k,H_-10-(y-y0)*k,-z*k]
    _,I,_=raster(P_.astype(float),T,W_,H_,0);n=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;L_=np.array([.4*c+.5*s_,.5,.7*c-.0]);L_/=np.linalg.norm(L_);d=60+180*np.abs(n@L_);im=np.where(I>=0,d[np.maximum(I,0)],20).astype('u1');return im
if __name__=='__main__':
    L=sys.argv[2:] if 0 else open('thumbs.txt').read().split();A=[]
    for p in L:
        mh=glob.glob(f'packs/{p}/*.mhclo')[0];o=[l.split()[1] for l in open(mh) if l.startswith('obj_file')][0]
        lic=[l.strip()[:60] for l in open(mh,errors='ignore') if 'licen' in l.lower() or 'author' in l.lower() or 'released' in l.lower()]
        try:v,f,_,_=cloth(f'packs/{p}',o,os.path.basename(mh))
        except Exception as e:print(p,'ERR',e);continue
        print(p,len(v),v.min(0).round(2),v.max(0).round(2),lic);im=np.hstack([view(v,f),view(v,f,3.6)]);cv2.putText(im,p.split('/')[-1],(5,20),0,.6,255,1);A.append(im)
    while len(A)%3:A.append(A[0]*0)
    cv2.imwrite('thumbs.png',np.vstack([np.hstack(A[i:i+3]) for i in range(0,len(A),3)]))
