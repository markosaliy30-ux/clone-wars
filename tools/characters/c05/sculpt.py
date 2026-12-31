# small likeness corrections on the fitted head (cm, neutral-head coordinates drive the masks)
import numpy as np
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
JAW=.965;CHIN=.90;LIPS=.16
def apply(V,v0):
    V=V.copy();x,y,z=v0.T;h=np.arange(len(v0))<11248
    lat=ss(2.2,5.,np.abs(x))
    band=ss(-12.5,-8.5,y)*(1-ss(-1.5,1.5,y))
    V[:,0]*=1-h*(1-JAW)*band*lat
    c=ss(-10.5,-8.,y)*(1-ss(-6.2,-4.4,y))*ss(3,6,z)               # chin
    V[:,0]*=1-h*(1-CHIN)*c;V[:,2]+=h*.18*c*np.exp(-(x/1.8)**2)
    ck=np.exp(-((np.abs(x)-5.2)/1.3)**2-((y-.6)/1.3)**2)*ss(0,3,z) # cheekbone
    V[:,0]+=h*np.sign(x)*.14*ck;V[:,2]+=h*.12*ck
    hol=np.exp(-((np.abs(x)-5.2)/1.3)**2-((y+3.2)/1.5)**2)*ss(0,3,z);V[:,0]-=h*np.sign(x)*.16*hol
    return V
