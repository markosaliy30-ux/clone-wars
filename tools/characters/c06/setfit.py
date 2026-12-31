import re,sys,json
def go(d,CT,ex,free):
    s=open(d+'/fit.py').read()
    s=re.sub(r"CT=np\.array\(\[.*?\],float\)","CT=np.array("+repr([(round(a*.75),round(b*.75)) for a,b in CT])+",float)",s,flags=re.S)
    a=s.index("    ep=np.array([");b=s.index("\n",a)
    s=s[:a]+"    ep=np.array([2.5 if ('Squint' in n or 'Blink' in n) else (%s if any(k in n for k in %r) else 12) for n in En])"%(free[0],free[1])+s[b:]
    open(d+'/fit.py','w').write(s)
    json.dump([[i,round(x*.75),round(y*.75),w] for i,x,y,w in ex],open(d+'/extra.json','w'))
go('/tmp/claude-0/s/950779553037/scratchpad/chars/c06',[(418,440),(395,520),(334,700),(345,830),(375,930),(410,1010),(450,1070),(505,1102),(600,1118),(700,1100),(790,1072),(880,1015),(950,950)],
 [[6720,1015,925,4],[7112,990,895,4]],(4,['Smile','Dimple','Stretch','cheekSquint','Pucker']))
