import os,sys,numpy as np
EH='/tmp/claude-0/s/950779553037/scratchpad/mains/emilio_head'
sys.dont_write_bytecode=True
AX=np.array([0,.88,-.47]);AX=AX/np.linalg.norm(AX);HC=np.array([0,3.2,-.8]);E1=np.array([1.,0,0]);E2=np.cross(AX,E1)
def huv(p):                       # crown-centred projection for the hair shells, cm in the mean head
    d=p-HC;d=d/np.linalg.norm(d,axis=-1,keepdims=True);a=np.arccos(np.clip(d@AX,-1,1))/2.35;x,y=d@E1,d@E2;n=np.hypot(x,y)+1e-9
    return np.stack([.5+.49*a*x/n,.5+.49*a*y/n],-1)
