import sys;from shape import *
MARKO=dict(cheekW=.2,jawW=.9,chinW=.7,templeW=-.1,faceH=1.1,chinH=.9,chinZ=.8,noseL=.5,noseW=-.9,noseZ=.3,bridgeZ=.5,mouthW=.5,lipU=.1,lipL=.4,eyeW=.1,eyeD=.3,eyeTilt=-.5,browH=-.9,browZ=.9,philt=.0)
SMILE=dict(mouthSmile_L=.88,mouthSmile_R=.78,mouthDimple_L=.18,mouthDimple_R=.15,mouthPress_L=.08,mouthPress_R=.08,cheekSquint_L=.4,cheekSquint_R=.36,eyeSquint_L=.22,eyeSquint_R=.20,eyeBlink_L=-.02,eyeBlink_R=-.02,browInnerUp_L=.10,browInnerUp_R=.10)
SC=dict(jaw=.26,cheek=.26,neck=.05,brow=.16,lips=.05,lid=.06,slim=.05,longer=.25)
def marko(s,e={}):return head(s,MARKO,e,**SC)
if __name__=='__main__':
    if len(sys.argv)>1:
        cv2.imwrite('sheet.png',np.vstack([np.hstack([(lambda im:(cv2.putText(im,str(s),(5,30),0,1,255,2),im)[1])(clay(marko(s,SMILE),(0,35),420,16).astype('u1').copy()) for s in map(int,r.split(','))]) for r in sys.argv[1].split('/')]))
    else:
        from skin import vertex_ao;SEED=17;N=marko(SEED);W=marko(SEED,SMILE);from scipy.spatial import cKDTree;ao=vertex_ao(W,D);g=cKDTree(W[:11248]).query_ball_point(W[:11248],.02);ao[:11248]=[ao[i].max() for i in g];print('merged',sum(len(i)>1 for i in g));np.savez('head.npz',V=W.astype('f4'),N=N.astype('f4'),ao=ao);cv2.imwrite('clay.png',clay(W))
