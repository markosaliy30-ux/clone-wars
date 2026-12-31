from shape import *
EVAN=dict(cheekW=.1,jawW=.9,chinW=.7,templeW=-.1,faceH=.8,chinH=.8,chinZ=.9,noseL=.5,noseW=-.5,noseZ=.5,bridgeZ=1.1,mouthW=.4,lipU=.4,lipL=.6,eyeD=0,browH=-1.2,browZ=1.3,philt=-.2)
def evan(s=21): return head(s,EVAN,dict(mouthPress_L=.15,mouthPress_R=.15,browDown_L=.15,browDown_R=.15,mouthSmile_R=.06),jaw=.3,cheek=.4,neck=.09,brow=.2,lips=.0)
if __name__=='__main__':
    if len(sys.argv)>1:cv2.imwrite('sheet.png',np.vstack([np.hstack([clay(evan(s),(0,35),420,16) for s in g]) for g in np.array(eval(sys.argv[1])).reshape(-1,2)]))
    else:
        V=evan();np.savez_compressed('head.npz',V=V.astype('f4'));cv2.imwrite('sheet.png',clay(V))
