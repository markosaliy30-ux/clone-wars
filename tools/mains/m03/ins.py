exec(open('thumb.py').read().split("if __name__")[0])
for b in('neck','l-shoulder','l-elbow','l-hand','pelvis','l-upper-leg','l-knee','l-ankle','l-eye','head','l-clavicle','spine-1','spine-2','spine-3'):
    if 'joint-'+b in joint:print(b,joint['joint-'+b].round(3))
print([b for b in BN]);print('body',V[bodyv].min(0),V[bodyv].max(0))
v,f,uv,w=cloth('packs/shirts01/clothes/toigo_fisherman_sweater','sweater_fisherman.obj','toigo_fisherman_sweater.mhclo')
im=np.full((800,800,3),20,'u1')
for q,u in zip(f,uv):
    c=v[q].mean(0);n=np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]]);col=(80,200,255) if abs(c[0])>.2 else (90,255,90) if n[2]>0 else (255,120,120)
    cv2.polylines(im,[(u*[800,-800]+[0,800]).astype(np.int32)],True,col,1)
cv2.imwrite('uv.png',im)
D=np.load('ict.npz');v0=D['v'];print({k:D[k].shape for k in D.files});e=v0[6706:7441];print('ear',e.min(0),e.max(0));print('eye',v0[21451:22221].mean(0));print('head',v0[:11248].min(0),v0[:11248].max(0))
m=np.abs(v0[:9409,0])<.15
for y in np.arange(-10,13,1.):
    k=m&(np.abs(v0[:9409,1]-y)<.4);print(y,v0[:9409][k,2].max().round(2) if k.any() else None,end='; ')
