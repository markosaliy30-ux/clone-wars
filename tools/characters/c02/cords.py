"""Vertices of the two draw cords (and the zip pull) of the hoodie: climb each cord ring by ring until it meets the cloth."""
import numpy as np
def cords(O,f):
    nb=[set() for _ in O];mn=np.full(len(O),9.)
    for q in f:
        for a in range(len(q)):
            x,y=q[a],q[a-1];d=np.linalg.norm(O[x]-O[y]);mn[[x,y]]=np.minimum(mn[[x,y]],d);nb[x].add(y);nb[y].add(x)
    out=set()
    for cx in(-.405,.355):
        S=set(np.where((O[:,2]>.8)&(O[:,1]>3.5)&(O[:,1]<4.6)&(abs(O[:,0]-cx)<.05)&(mn<.01))[0].tolist());n=0
        while 1:
            L=set().union(*(nb[x] for x in S))-S
            if not L or len(L)>12 or max(O[x,1] for x in L)>4.8:break
            S|=L;n+=1
        print('cord',cx,'verts',len(S),'rings',n,'top y',max(O[x,1] for x in S).round(2),'next layer',len(L));out|=S
    # the separate zip pull
    seen=set();s0=int(np.argmin(np.abs(O-[-.03,4.05,1.7]).sum(1)));st=[s0]
    while st:
        x=st.pop()
        if x in seen:continue
        seen.add(x);st+=nb[x]
        if len(seen)>400:break
    if len(seen)<=400:out|=seen;print('pull',len(seen))
    c=np.zeros(len(O),bool);c[list(out)]=True;return c
