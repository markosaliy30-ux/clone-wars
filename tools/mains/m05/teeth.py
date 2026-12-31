"""Real teeth for open smiles, from the ICT mesh.
In build.py after H()/hd exist:   from teeth import teeth_part; add(*teeth_part(D,Vs,H,hd,LOD),nodec=1?)
Returns name, verts(m), faces, per-face uvs, weights, material name 'teeth'.
Texture: call teeth_texture('tex/teeth.png') in tex.py. Material: mk('teeth','teeth',None,.22,sz=128).
Decimate ratio per level: TEETH_R[LOD]. Colour the mouth lining dark red in the back tile (see tex.py isl())."""
import numpy as np
TEETH_R=dict(ultra=.7,high=.42,medium=.42,low=.3)
def teeth_texture(path,ivory=(206,220,228),gum=(92,84,170)):
    import cv2
    im=np.zeros((128,128,3),'f4');g=np.linspace(0,1,128)[None,:,None];k=1-.86*g**.9
    im[64:]=np.array(ivory)*k;im[:64]=np.array(gum)*k*.8;cv2.imwrite(path,im)
def teeth_part(D,Vs,H,hd,LOD,front=3.6,shift=(0,-.17,.12)):
    # shift (cm): moves the upper row down/forward so it fills the smile
    F=D['F'];v0=D['v'];a=F[:,0]
    inr=lambda lo,hi:(a>=lo)&(a<=hi)
    upper=inr(17607,18678) if LOD in('ultra','high') else inr(17730,18555)
    # lower teeth (20079-20618) stay hidden in a normal smile
    gum=inr(14062,17038)&(v0[a][:,2]>v0[17039:21451,2].max()-3.2)
    z1=Vs[17039:21451,2].max();fs=[];uv=[]
    for sel,isg in((upper,0),(gum,1)):
        for q in F[sel]:
            q=q[q>=0];u=np.clip((z1-Vs[q,2])/front,.01,.99);fs.append(q);uv.append(np.c_[u,np.full(len(q),.75 if isg else .25)])
    ids=np.unique(np.concatenate(fs));re=np.full(len(Vs),-1);re[ids]=np.arange(len(ids))
    return 'teeth',H(Vs[ids]+np.array(shift)),[list(re[q]) for q in fs],uv,np.tile(hd,(len(ids),1)),'teeth'
