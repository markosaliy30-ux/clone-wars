"""python preview.py texdir out.png [key]: software render of the head with its texture"""
import sys;from shape import *
def rend(V,tx,angs=(0,30,90),S=700,sc=25,cy=1.):
    D_=D;T_,fi=tris(D_['F']);TT,_=tris(D_['T']);mt=D_['mat'][fi];im={k:cv2.imread(f'{tx}/{n}.png').astype('f4')/255 for k,n in((0,'face'),(1,'back'))};nm={k:cv2.imread(f'{tx}/{n}_n.png').astype('f4')/127.5-1 for k,n in((0,'face'),(1,'back'))}
    k=(mt<=1);T_=T_[k];TT=TT[k];mt=mt[k];ev=np.r_[np.arange(21451,22221),np.arange(23021,23791)];Te=tris(D_['F'][(D_['mat']==4)|(D_['mat']==6)])[0];o=[]
    lin=lambda c:c**2.2
    for a in angs:
        a=np.radians(a);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);q=(V-[0,cy,0])@R.T;z=70-q[:,2];f=70/z;s=np.c_[S/2+q[:,0]*f*sc,S/2-q[:,1]*f*sc,z]
        TA=np.vstack([T_,Te]);n=normals(V,TA)@R.T;Z,K,B=raster(s,TA,S,S,0);N=(n[TA[K]]*B[...,None]).sum(2);N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
        al=np.zeros((S,S,3),'f4');h=(K>=0)&(K<len(T_));uv=(D_['vt'][TT[np.where(h,K,0)]]*B[...,None]).sum(2)
        for m in(0,1):
            g=h&(mt[np.where(h,K,0)]==m);u=(uv-[m,0])*[im[m].shape[1],-im[m].shape[0]]+[0,im[m].shape[0]];cs=cv2.remap(im[m],u[...,0].astype('f4'),u[...,1].astype('f4'),1);al[g]=cs[g]
        g=K>=len(T_);
        if g.any():
            eye=cv2.imread(f'{tx}/eye.png').astype('f4')/255;P3=(V[TA[K]]*B[...,None]).sum(2)
            for lo in(21451,23021):
                e=V[lo:lo+770];c=e.mean(0);d=P3-c;m_=g&(np.linalg.norm(d,axis=2)<2.);d/=np.linalg.norm(d,axis=2,keepdims=True)+1e-9;an=np.arccos(np.clip(d[...,2],-1,1))/np.radians(70);r=np.hypot(d[...,0],d[...,1])+1e-9
                cs=cv2.remap(eye,((.5+.5*an*d[...,0]/r)*512).astype('f4'),((.5-.5*an*d[...,1]/r)*512).astype('f4'),1);al[m_]=cs[m_]
        L1=np.array([-.42,.45,.79]);L2=np.array([.5,.15,.85]);w=np.clip(N@L1,0,1)[...,None]*1.0+np.clip(N@L2,0,1)[...,None]*.45+.28
        spec=np.clip(N@((L1+[0,0,1])/np.linalg.norm(L1+[0,0,1])),0,1)[...,None]**22*.05
        c=lin(al)*w+spec;c=np.clip(c*1.0,0,1)**(1/2.2);c[K<0]=.45;o.append(c*255)
    return np.hstack(o)
if __name__=='__main__':
    H=np.load('head.npz');cv2.imwrite(sys.argv[2],rend(H[sys.argv[3] if len(sys.argv)>3 else 'smirk'],sys.argv[1]))
