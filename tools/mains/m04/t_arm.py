import pickle,time;from armour import *;t=time.time();S=samplers();M=armour(S,3);print(len(M.parts),sum(sum(len(q)-2 for q in p['f']) for p in M.parts),time.time()-t)
M.pack();M.paint('tex')
