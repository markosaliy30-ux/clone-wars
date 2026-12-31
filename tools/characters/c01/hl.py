import numpy as np,sys
for c in('c01','c06'):
    Q=np.load(f'../{c}/ref.npz');O=np.load(f'../{c}/pass1/ref.npz');Sr=Q['Sr']*[4/3,4/3,1];vis=Q['vis'];V=Q['Vs'];ns={};exec(open(f'../{c}/cfg.py').read(),ns)
    print(c,'halfwidth y=2,-2 new/old',[(round(np.abs(X['Vs'][:6706][np.abs(X['Vs'][:6706,1]-y)<.6][:,0]).max(),2)) for y in(5,2,-2,-6) for X in(Q,O)],'ear',V[6727].round(2),V[6766].round(2),'top',V[:11248,1].max().round(2),'eyes',V[21451:22221].mean(0).round(2),'nose',V[:9409][np.argmax(V[:9409,2])].round(2))
    k=np.where(vis[:11248]>.08)[0]
    for x,y in ns['FACE']+ns['PART']:
        j=k[np.argmin(np.hypot(Sr[k,0]-x,Sr[k,1]-y))];
        if y<700:print((x,y),V[j].round(1),round(float(np.hypot(Sr[j,0]-x,Sr[j,1]-y)),0))
