def ed(fn,rs):
    s=open(fn).read()
    for a,b in rs:
        assert a in s,(fn,a[:70]);s=s.replace(a,b)
    open(fn,'w').write(s)
