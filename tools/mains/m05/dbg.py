import re
s=open('sim_run.py').read().replace(",200,60,colextra",",int(sys.argv[2]),60,colextra").replace("s_jacket.npz',v","dbg.npz',v").replace("np.load(f's_{n}.npz')","np.load({'jacket':'dbg.npz'}.get(n,f's_{n}.npz'))").replace("q.png","dbg.png")
exec(s)
