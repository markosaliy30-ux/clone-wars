s=open('build.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
r("shoes02/clothes/culturalibre_sneakers','sneakers.obj','culturalibre_sneakers.mhclo')[0]","shoes02/clothes/mindfront_shoes_oxford_male','shoes_oxford_male.obj','mindfront_shoes_oxford_male.mhclo')[0]")
# keep c08's hood smoothing block, replace what follows
cut("# close pinholes in the source mesh","W_ok=WM","exec(open('coat.py').read())\n")
cut("W_ok=WM","# hands only","")
r("Vs=Q['Vs'].astype(float);v0=D['v'].astype(float);hv=np.load('hv.npy')","Vs=EH['smirk'].astype(float);v0=D['v'].astype(float);hv=EH['hair']")
r("Q=np.load('ref.npz')","EH=np.load('eh/head.npz')")
cut("pf=np.load('p.npy')","S0=lambda","")
cut("x,y,z=Vs.T.copy();ax_","eL,eR=joint","")
cut("# hair field","# ================= blender","exec(open('hair.py').read())\n")
cut("ct=CF['ct'];M=dict(","ad=bpy.data.arm","exec(open('mats.py').read())\n")
cut("    if q['n']=='tee':","    if q.get('sub'):","")
cut("    if q.get('grow'):","    r=1 if","")
cut("    if q['n']=='teeth':r","    if q['n']=='head' and LOD","    r=q.get('ratio',{}).get(LOD,r)\n")
cut("    if q['n']=='hoodie' and LOD!='ultra'","    tr_=sum(","")
r("('face','back','hand','eye','cap')","('face','back','hands','eye')")
r("targ('tall',.22)","targ('tall',.22)")
open('build.py','w').write(s)
