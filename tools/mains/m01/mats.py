ct=CF['ct'];M=dict(face=mk('face','face','face_n',.6,sz=CF['tex'],ns=.7),back=mk('back','back','back_n' if LOD in('ultra','high') else None,.62,sz=min(CF['tex'],1024),ns=.6),eye=mk('eye','eye',None,.08,sz=512),
 hair=mk('hair','hair',None,.8,alpha=True,sz=256),lash=mk('lash','lash',None,.9,alpha=True,sz=1024 if LOD in('ultra','high') else 512),hand=mk('hands',f'hand_{LOD}',None,.58,sz=ct),
 coat=mk('coat','coat','coat_n',.86,sz=ct,ns=.85),hood=mk('hood','nylon','nylon_n',.88,sz=256,ns=.5),zip=mk('zip','zip','zip_n',.32,.9,sz=128),snap=mk('snap',None,None,.28,1.,(.50,.50,.52)),
 shirt=mk('shirt','shirt','shirt_n',.85,sz=256,ns=.4),jumper=mk('jumper','knit','knit_n',.95,sz=512,ns=.7),rib=mk('rib','rib','rib_n',.95,sz=128,ns=.8),tie=mk('tie','tie','tie_n',.5,sz=128,ns=.5),
 pants=mk('pants','pants','pants_n',.88,sz=ct),shoe=mk('shoes','shoe','shoe_n',.36,sz=ct))
