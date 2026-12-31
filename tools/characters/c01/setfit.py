import re,sys,json
def go(d,CT,ex,free):
    s=open(d+'/fit.py').read()
    s=re.sub(r"CT=np\.array\(\[.*?\],float\)","CT=np.array("+repr([(round(a*.75),round(b*.75)) for a,b in CT])+",float)",s,flags=re.S)
    a=s.index("    ep=np.array([");b=s.index("\n",a)
    s=s[:a]+"    ep=np.array([2.5 if ('Squint' in n or 'Blink' in n) else (%s if any(k in n for k in %r) else 12) for n in En])"%(free[0],free[1])+s[b:]
    open(d+'/fit.py','w').write(s)
    json.dump([[i,round(x*.75),round(y*.75),w] for i,x,y,w in ex],open(d+'/extra.json','w'))
go('/tmp/claude-0/s/950779553037/scratchpad/chars/c01',[(378,430),(372,520),(400,830),(425,930),(470,1020),(530,1090),(595,1140),(680,1165),(760,1155),(850,1120),(930,1060),(1000,980),(1052,890)],
 [[6720,1100,805,4],[7112,1072,780,4]],(1.5,['Smile','UpperUp','LowerDown','jawOpen','Stretch','Dimple','cheekSquint']))
