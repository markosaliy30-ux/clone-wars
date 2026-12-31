# shared arm / hand parametrisation (needs base.py globals)
import numpy as np
LU=None
def armparam(p,w,sd,V,joint_,bi,RT):
    """p verts of a FIRST-pair arm, returns (u in 0..1 with .5 = outer side, s metres from the shoulder)"""
    s_='l' if sd>0 else 'r';A,B,C=RT('upperarm_'+s_),RT('lowerarm_'+s_),RT('hand_'+s_)
    d1=B-A;L1=np.linalg.norm(d1);d1/=L1;d2=C-B;L2=np.linalg.norm(d2);d2/=L2
    n=np.cross(d1,d2);n/=np.linalg.norm(n)
    lo=np.clip(w,0,1)[:,None];d=d1*(1-lo)+d2*lo;d/=np.linalg.norm(d,axis=1,keepdims=True)
    q1=p-A;q2=p-B;s=(1-lo[:,0])*(q1@d1)+lo[:,0]*(L1+q2@d2)
    r=(1-lo)*(q1-(q1@d1)[:,None]*d1)+lo*(q2-(q2@d2)[:,None]*d2)
    e2=np.cross(np.broadcast_to(n,d.shape),d);a=np.arctan2(r@n,(r*e2).sum(1))      # angle
    # zero = outer side of the upper arm
    out=np.array([sd,0,0.])*1.;out=out-(out@d1)*d1+np.array([0,.6,0]);a0=np.arctan2(out@n,out@np.cross(n,d1))
    u=((a-a0)*sd/(2*np.pi)+.5)%1.
    return u,s,L1+L2
S0A,S1A=-.13,.60           # metres covered by a panel, top to bottom
def handcrop(t):return np.c_[(t[:,0]-.34)/.42,t[:,1]/.21]
