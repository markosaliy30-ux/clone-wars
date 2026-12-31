import numpy as np,pickle,sys
from dbg import *
r=np.load('g_robe.npz');u=np.load('g_union.npz')['v'];uf=pickle.load(open('g_unionf.pkl','rb'))
shade([(u,uf,(130,160,200)),(r['v'],r['f'],(60,60,170))],'d1.png',h=.95,c=(0,1.2,.02))
