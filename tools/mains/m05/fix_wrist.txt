# wrist: fade the skin-pack texture into plain hand tone under the cuff
import cv2
_t=cv2.imread('tex/hand.png').astype('f4');_wm=np.zeros(_t.shape[:2],'f4');_hm=np.zeros(_t.shape[:2],'u1');_sz=np.array([_t.shape[1],_t.shape[0]])
for i in hf:
    p_=crop(Tt[FT[i]]);p_=(np.c_[p_[:,0],1-p_[:,1]]*_sz).round().astype(np.int32);w_=1-np.clip((np.mean([dwr(j) for j in F[i]])-.97)/.16,0,1)
    cv2.fillConvexPoly(_hm,p_,1)
    if w_>0:cv2.fillConvexPoly(_wm,p_,float(w_));cv2.polylines(_wm,[p_],True,float(w_),9)
_ref=np.median(_t[(_hm>0)&(_wm==0)],0);_wm=np.clip(cv2.GaussianBlur(_wm,(0,0),5)*1.15,0,1)[...,None];cv2.imwrite(f'tex/hand_{LOD}.png',_t*(1-_wm)+_ref*_wm)
_iy,_ix=np.unravel_index(np.argmax(cv2.GaussianBlur(_wm[...,0],(0,0),12)),_wm.shape[:2]);_pt=np.array([(_ix+.5)/_sz[0],1-(_iy+.5)/_sz[1]]);_h=[q for q in parts if q['n']=='hands'][0];_n=0
for i_,q_ in enumerate(_h['uv']):
    if q_.min()<0 or q_.max()>1:_h['uv'][i_]=np.tile(_pt,(len(q_),1))+(q_-q_.mean(0))*.02;_n+=1
print('wrist faces remapped',_n,'of',len(_h['uv']),_pt)
