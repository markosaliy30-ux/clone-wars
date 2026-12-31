g_=lambda t,w:np.exp(-(t/w)**4)
i6_=np.array(I68)
if RELAX:                       # take part of the fitted grin back out
    pe_=np.load('p.npy')[6+len(D['I']):]
    for n_,c_ in zip(En,pe_):
        f_=next((RELAX[k] for k in RELAX if k in n_),0)
        if f_:
            m_=n_[:-1]+('R' if n_[-1]=='L' else 'L') if n_[-2:] in('_L','_R') else n_
            cs=(c_+pe_[En.index(m_)])/2;Vs=Vs-f_*cs*D['E'][En.index(n_)]
if NOSE!=1:
    w_=g_(Vs[:,1]-.2,2.2)*g_(Vs[:,0],2.3)*np.clip((Vs[:,2]-8.6)/1.2,0,1)*(np.arange(len(Vs))<9409);Vs[:,0]*=1-(1-NOSE)*w_
if LIPS!=1:
    mc=Vs[i6_[48:68]].mean(0);dy=Vs[:,1]-mc[1];w_=g_(Vs[:,0]-mc[0],2.7)*g_(dy,1.35)*np.clip((Vs[:,2]-7)/1.5,0,1)*(np.arange(len(Vs))<9409);Vs[:,1]+=dy*(LIPS-1)*w_;Vs[:,2]+=.10*w_*np.clip(np.abs(dy)/.25,0,1)
if TAPER:                       # slimmer jaw and chin
    yc=Vs[i6_[8],1];u_=np.clip((-.5-Vs[:,1])/(-.5-yc),0,1);u_=u_*u_*(3-2*u_)*np.clip((Vs[:,1]-(yc-4.5))/3.5,0,1)*(np.arange(len(Vs))<13294);Vs[:,0]*=1-TAPER*u_
es_=np.linalg.norm(Vs[i6_[36]]-Vs[i6_[45]]);mw_=np.linalg.norm(Vs[i6_[48]]-Vs[i6_[54]])/es_
if MOUTHW:
    mc=Vs[i6_[48:60]].mean(0);w_=g_(Vs[:,0]-mc[0],3.6)*g_(Vs[:,1]-mc[1],2.0)*np.clip((Vs[:,2]-6)/2,0,1)*(np.arange(len(Vs))<14062)
    for _ in range(4):Vs[:,0]*=1-(1-MOUTHW/(np.linalg.norm(Vs[i6_[48]]-Vs[i6_[54]])/es_))*w_
if CLOSE:                       # bring the inner lips together
    U_=Vs[i6_[60:65]];W_=Vs[i6_[[60,67,66,65,64]]];fl_=lambda Q,x:np.interp(x,Q[np.argsort(Q[:,0]),0],Q[np.argsort(Q[:,0]),1])
    x_=Vs[:,0];yu=fl_(U_,x_);yl=fl_(W_,x_);md=(yu+yl)/2;gp=np.maximum(yu-yl,0)/2+.035*g_(x_-U_[2,0],2.0);k_=(np.arange(len(Vs))<13294)&(Vs[:,2]>7)
    up_=Vs[:,1]>md;ds=np.where(up_,np.maximum(Vs[:,1]-yu,0),np.maximum(yl-Vs[:,1],0));fa_=np.exp(-(ds/.65)**2)*k_;Vs[:,1]+=np.where(up_,-gp,gp)*fa_*g_(x_-U_[2,0],2.4)
print('SHAPE mouth/eye',round(float(mw_),3),'->',round(float(np.linalg.norm(Vs[i6_[48]]-Vs[i6_[54]])/es_),3),'inner gap',round(float(Vs[i6_[62],1]-Vs[i6_[66],1]),3),'chin',round(float(2*np.abs(Vs[:6706][np.abs(Vs[:6706,1]-Vs[i6_[8],1]-1.2)<.25][:,0]).max()/es_),3))
