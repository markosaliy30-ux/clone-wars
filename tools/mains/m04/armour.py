from base import *
from mach import *
sys_=1
def head_setup():
    D=np.load('ict.npz');Vs=np.load('head.npz')['V'].astype(float)
    eL,eR=joint['joint-l-eye'],joint['joint-r-eye'];ey=(Vs[21451:22221].mean(0)+Vs[23021:23791].mean(0))/2
    s=.0108;off=(eL+eR)/2-ey*s;off[0]=0;off[2]-=.002;mat=D['mat'];hm=mat<=1
    return D,Vs,s,off
D,Vs,hs,hoff=head_setup();H=lambda x:np.asarray(x)*hs+hoff
hF=[[a for a in q if a>=0] for q in D['F'][D['mat']<=1]]
EAR=np.zeros(len(Vs),bool);EAR[6706:7441]=1
# side of the face that is machine: angle of the seam (deg from the front) by ICT height
SEAM=np.array([(-30,1),(-9,1),(-5.9,1),(-5.2,13),(-3.3,20),(-1.4,17.5),(1.4,10.5),(2.6,8),(5.0,3),(14,3)],float)
seam=lambda y:np.interp(y,SEAM[:,0],SEAM[:,1])
ZC=0.8
def samplers():
    body=[F[i] for i in BF];aw=WM[:,[bi[b] for b in BN if any(b.startswith(x) for x in('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]].sum(1);S={}
    tf=[q for q in body if aw[q].mean()<.5]
    S['torso']=Samp(V,tf,lambda t:np.array([0,t,.0]),lambda t,a:np.array([np.sin(a*D2),0,np.cos(a*D2)]),.98,1.56,rmax=.32,sig=(2.2,3.))
    S['trap']=Samp(V,tf,lambda t:np.array([.04,1.50,.012])+t*np.array([.16,-.015,.008]),lambda t,a:np.array([0,np.cos(a*D2),np.sin(a*D2)]),-.1,1.1,nt=40,rmax=.2,sig=(2,3))
    c=joint_=jp(rig['upperarm_l']['head']);o_=U([1,0,0]);
    S['sh']=Samp(V,body,lambda t:c+np.array([-.012,-.012,0]),lambda t,a:np.cos(a*D2)*(np.array([0,1,0])*np.cos(t*D2)+o_*np.sin(t*D2))+np.array([0,0,1])*np.sin(a*D2),-20,140,nt=60,na=70,a0=-75,a1=75,rmax=.16,sig=(3,3))
    def lb(n,A,B,e0,e1,pre,t0,t1,**k):
        w=WM[:,[bi[b] for b in pre]].sum(1);f=[q for q in body if w[q].mean()>.45];S[n]=limb_samp(V,f,A,B,e0,e1,t0,t1,**k)
    J=lambda b,e='head':jp(rig[b][e])
    lb('ua',J('upperarm_l'),J('lowerarm_l'),(1,1,0),(0,0,1),['upperarm_l','lowerarm_l'],.1,1.05,rmax=.12)
    fd=J('hand_l')-J('lowerarm_l');lb('fa',J('lowerarm_l'),J('hand_l'),(1,.2,0),(-.5,.6,.6),['upperarm_l','lowerarm_l','hand_l'],-.12,1.05,rmax=.11)
    lb('th',J('thigh_l'),J('calf_l'),(1,0,0),(0,0,1),['thigh_l','calf_l'],.12,1.1,rmax=.17)
    lb('ca',J('calf_l'),J('foot_l'),(1,0,0),(0,0,1),['thigh_l','calf_l','foot_l'],-.18,.98,rmax=.13,sig=(1.3,2.5))
    # hand: dorsal direction from the knuckle line
    wr=J('hand_l');mid=J('middle_01_l');kl=J('index_01_l')-J('pinky_01_l');dor=np.cross(mid-wr,kl);dor=U(dor);dor=dor if dor@np.array([1,.3,0])>0 else -dor;S['dor']=dor
    fingers=['thumb','index','middle','ring','pinky']
    lb('hand',wr,mid,dor,kl,['hand_l','lowerarm_l']+[f+'_01_l' for f in fingers[1:]],-.1,1.1,rmax=.09,nt=40,na=90)
    for f in fingers:
        dd=dor if f!='thumb' else U(np.cross(J('thumb_02_l')-J('thumb_01_l'),J('index_01_l')-wr))
        if f=='thumb':dd=dd if dd@dor>0 else -dd;dd=U(dd+.0*dor)
        for k in'123':
            b=f'{f}_0{k}_l';lb(b,J(b),J(b,'tail'),dd,kl,[f'{f}_0{j}_l' for j in'123'],-.2,1.35 if k=='3' else 1.15,nt=16,na=36,rmax=.03,rmin=.001,sig=(1,1.5))
    hv=H(Vs);nf=[q for q in hF if max(q)<11248];hf=[q for q in nf if not EAR[q].any()]
    S['head']=Samp(hv,hf,lambda t:H([0,t,ZC]),lambda t,a:np.array([np.sin(a*D2),0,np.cos(a*D2)]),-9.6,12.5,nt=100,na=180,rmax=.2,sig=(1.2,1.4))
    nA,nB=J('neck_01'),J('head');nk=[q for q in nf if Vs[q,1].max()<-5.5]
    S['neck']=limb_samp(hv,nk,nA,nB,(0,0,1),(1,0,0),-.55,.75,rmax=.13,sig=(1.5,3.5))
    # blindfold surface: head hull row by row
    h=S['head'];tb=np.linspace(-1,9,60);A=np.arange(0,360,3.);R=np.array([[h.r(t,a if a<=180 else a-360) for a in A] for t in tb]);R0=R.copy()
    from scipy.spatial import ConvexHull
    from scipy.ndimage import maximum_filter1d
    for i in range(len(tb)):
        q=np.c_[np.sin(A*D2),np.cos(A*D2)]*R[i][:,None];e=ConvexHull(q).equations;R[i]=np.min([-c_/np.maximum(np.sin(A*D2)*a_+np.cos(A*D2)*b_,1e-6) for a_,b_,c_ in e],0)
    R=np.maximum(gaussian_filter(maximum_filter1d(R,7,0),(3,2),mode=('nearest','wrap')),gaussian_filter(R0,(.6,.6),mode=('nearest','wrap'))+.0008+.0042*np.exp(-(np.minimum(A,360-A)/11)**2))
    class B:pass
    b=Samp.__new__(Samp);b.org,b.dr,b.t0,b.t1,b.a0,b.a1,b.per,b.R,b.nt,b.na=h.org,h.dr,tb[0],tb[-1],0,360,True,R,len(tb),len(A);S['band']=b
    for n,s in S.items():
        if isinstance(s,Samp) and hasattr(s,'bad'):print(n,'miss',round(s.bad,2),'r',s.R.min().round(3),s.R.max().round(3))
    return S
def band_mid(a):                                            # blindfold centre and half height (ICT cm) by angle
    a=abs((a+180)%360-180);return 3.42+1.28*SS(25,85,a)-1.0*SS(100,175,a), 1.52-.42*SS(25,85,a)+.0*a
def armour(S,q):
    M=Mach(q);P=M.plate;T=S['torso'];st=lambda s,r,b,off=.004,**k:P(s,r,b,off=off,th=.006,bev=.0008,mat=k.pop('mat','strip'),name='strip',**k)
    def st(s,r,b,off=.004,spill=True,**k):
        P(s,r,b,off=off,th=.006,bev=.0008,mat='strip',name='strip',**k)
        if not spill:return
        r=[list(x) for x in r];L=np.linalg.norm(s.P(r[-1][0],(r[-1][1]+r[-1][2])/2)-s.P(r[0][0],(r[0][1]+r[0][2])/2));e=(r[-1][0]-r[0][0])/L*min(.0065,.0025+L*.05+(.004 if L<.02 else 0))
        for i in range(len(r)):t,a,c=r[i];rr=s.r(t,(a+c)/2);g=np.degrees(.0065/rr);r[i]=[t+(-e if i==0 else e if i==len(r)-1 else 0),a-g,c+g]
        P(s,r,b,off=max(off-.0032,.0012),th=.001,bev=.0002,mat='spill',name='spill',lod=1,**k)
    # --- chest and belly (heights in metres, angle from the front towards his left)
    P(T,[(1.518,20,40),(1.500,9,58),(1.44,3,70),(1.395,3,72),(1.368,9,58)],'spine_03',off=.013,crown=.004,bev=.003)
    st(T,[(1.360,8,59),(1.3545,6,63)],'spine_03',off=.0095)
    P(T,[(1.348,3,64),(1.318,3,74),(1.292,3,46),(1.284,3,34)],'spine_03',off=.012,tone=1)
    P(T,[(1.312,50,74),(1.284,41,76),(1.262,41,76)],'spine_03',off=.011)
    P(T,[(1.278,3,34),(1.262,3,37),(1.246,3,37)],'spine_03',off=.011,tone=1)
    for (a,b),bn in zip(((1.240,1.196),(1.190,1.146),(1.140,1.088)),('spine_02','spine_01','pelvis')):
        P(T,[(a,3,36),(a-.010,3,40),(b+.008,3,40),(b,3,34)],bn,off=.0125,tone=1);P(T,[(a+.010,46,92),(b+.012,46,96),(b+.002,50,90)],bn,off=.012)
        st(T,[(a-.004,42,44.2),(b+.004,42,44.2)],bn,off=.008)
        P(T,[(a+.008,100,142),(b+.004,102,142)],bn,off=.012,tone=1);P(T,[(a+.008,148,173),(b+.004,148,173)],bn,off=.012);st(T,[(a+.004,176.5,179),(b+.006,176.5,179)],bn,off=.010,spill=False)
    P(T,[(1.082,3,28),(1.060,3,40),(1.035,10,36)],'pelvis',off=.017);P(T,[(1.084,34,94),(1.05,46,98),(1.015,62,92)],'pelvis',off=.017);P(T,[(1.084,101,172),(1.050,104,172),(1.03,118,166)],'pelvis',off=.017,tone=1)
    # --- ribs, back
    for a in(1.428,1.374,1.320):P(T,[(a,79,112),(a-.040,79,116),(a-.046,83,110)],'spine_03',off=.011,tone=1 if a==1.374 else 0)
    P(T,[(1.505,146,174),(1.47,128,176),(1.405,121,176),(1.36,140,176)],'spine_03',off=.012,crown=.003,bev=.003)
    P(T,[(1.388,119,133),(1.338,121,172),(1.258,122,172)],'spine_03',off=.011,tone=1);st(T,[(1.50,178,180.4),(1.262,178,180.8)],'spine_03',off=.011,spill=False)
    # --- collar, shoulder
    P(S['trap'],[(.02,-42,40),(.40,-58,52),(.70,-52,48)],'clavicle_l',off=.010,tone=1)
    sh=S['sh'];P(sh,[(-46,-34,30),(-34,-56,48),(6,-60,56),(22,-48,48)],'clavicle_l',off=.0085,tone=1);P(sh,[(-16,-24,24),(-6,-44,44),(38,-54,54),(58,-42,42)],'upperarm_l',off=.017,crown=.004,bev=.0035);st(sh,[(60.5,-39,39),(63.5,-37,37)],'upperarm_l',off=.012)
    P(sh,[(66,-48,48),(84,-48,48),(90,-36,36)],'upperarm_l',off=.0135,tone=1);P(sh,[(93,-44,44),(108,-46,46),(114,-34,34)],'upperarm_l',off=.011)
    # --- upper arm
    ua=S['ua'];P(ua,[(.42,-38,38),(.50,-48,48),(.80,-48,48),(.88,-30,30)],'upperarm_l',off=.009,crown=.002)
    for a in(56,-56):st(ua,[(.44,a-3,a+3),(.80,a-3,a+3)],'upperarm_l',off=.006)
    P(ua,[(.42,66,150),(.72,66,170),(.80,76,150)],'upperarm_l',off=.008,tone=1);P(ua,[(.42,-150,-66),(.74,-170,-66),(.82,-150,-72)],'upperarm_l',off=.008,tone=1)
    # --- forearm. angles: 0 outer, 90 upper/front
    fa=S['fa'];P(fa,[(.17,-26,26),(.27,-46,46),(.72,-46,46),(.86,-30,30)],'lowerarm_l',off=.011,crown=.003,bev=.003)
    for a in(54,-54):st(fa,[(.24,a-4,a+4),(.84,a-4,a+4)],'lowerarm_l',off=.0075)
    P(fa,[(.26,64,116),(.80,64,120),(.86,70,112)],'lowerarm_l',off=.009,tone=1);P(fa,[(.28,125,232),(.80,129,230),(.86,136,222)],'lowerarm_l',off=.009);P(fa,[(.20,-116,-64),(.80,-120,-64),(.86,-112,-70)],'lowerarm_l',off=.009,tone=1)
    for a in range(4):P(fa,[(.89,a*90-42,a*90+42),(.965,a*90-42,a*90+42)],'lowerarm_l',off=.009,tone=3 if a%2 else 2,name='cuff')
    # elbow: cap on the point of the elbow and a hinge each side
    A,B,C_=[jp(rig[b]['head']) for b in('upperarm_l','lowerarm_l','hand_l')];ax=U(np.cross(B-A,C_-B));tip=-U(U(A-B)+U(C_-B))
    def hinge(c,ax,bone,r,s,body_r):
        for sg in(1,-1):
            n=ax*sg;p=c+n*body_r;M.lathe(p,n,[(r,-.016,None),(r,.004,'plate'),(r*.86,.007,'plate'),(r*.62,.007,'plate'),(r*.60,.0045,'plate'),(r*.50,.0045,'strip'),(r*.46,.0075,'plate'),(0,.009,'plate')],bone,tone=2)
    hinge(B,ax,'lowerarm_l',.027,1,.036)
    aa=np.degrees(np.arctan2(tip@np.cross(U(C_-B),limb(B,C_,(1,.2,0))[3])*np.sign(np.cross(U(C_-B),limb(B,C_,(1,.2,0))[3])@np.array([-.5,.6,.6])),tip@limb(B,C_,(1,.2,0))[3]));print('elbow tip angle',aa.round())
    P(fa,[(-.10,aa-26,aa+26),(-.03,aa-40,aa+40),(.08,aa-40,aa+40),(.15,aa-24,aa+24)],'lowerarm_l',off=.013,crown=.004,bev=.003)
    # --- hand
    h=S['hand'];P(h,[(.12,-50,50),(.40,-68,66),(.86,-72,72),(.93,-64,64)],'hand_l',off=.005,th=.005,bev=.0016);P(h,[(.22,118,242),(.86,108,252)],'hand_l',off=.004,th=.004,bev=.0014,tone=1,lod=1)
    st(h,[(.44,-3,3),(.80,-3,3)],'hand_l',off=.0062)
    for f in('thumb','index','middle','ring','pinky'):
        for k in'123':
            b=f'{f}_0{k}_l';s=S[b];t1=1.12 if k=='3' else .86
            if f=='thumb' and k=='1':P(s,[(.25,-70,70),(.88,-70,70)],b,off=.0032,th=.004,bev=.0012,tone=0);continue
            P(s,[(.10,-88,88),(t1,-88,88)] if k!='3' else [(.10,-88,88),(.8,-88,88),(t1,-60,60)],b,off=.0028,th=.0035,bev=.0011,tone=(0,1,0)[int(k)-1],name='fing',res=.6)
    # --- leg
    th=S['th'];
    for i in range(4):P(th,[(.268,i*90+3,i*90+87),(.325,i*90+3,i*90+87)],'thigh_l',off=.020,th=.018,tone=2 if i%2 else 3,name='cuff')
    P(th,[(.345,58,122),(.42,48,132),(.78,50,130),(.865,68,112)],'thigh_l',off=.013,crown=.004,bev=.003);P(th,[(.345,-38,38),(.80,-40,38),(.87,-28,24)],'thigh_l',off=.012,tone=1)
    for a in(43,137):st(th,[(.36,a-2.2,a+2.2),(.80,a-2.2,a+2.2)],'thigh_l',off=.008)
    P(th,[(.345,143,212),(.74,143,212),(.84,152,204)],'thigh_l',off=.010,tone=1);P(th,[(.345,219,314),(.70,219,314),(.80,228,304)],'thigh_l',off=.011)
    K=jp(rig['calf_l']['head']);hinge(K+np.array([0,0,-.006]),np.array([1.,0,0]),'calf_l',.034,1,.052)
    ca=S['ca'];P(ca,[(-.13,72,108),(-.09,52,128),(.02,50,130),(.075,66,114)],'calf_l',off=.016,crown=.006,bev=.0035);P(ca,[(.09,62,118),(.17,48,132),(.70,56,124),(.86,66,114)],'calf_l',off=.012,crown=.003,bev=.003)
    for a in(41,139):st(ca,[(.18,a-2.6,a+2.6),(.70,a+(4 if a<90 else -4)-3,a+(4 if a<90 else -4)+3)],'calf_l',off=.0075)
    P(ca,[(.15,-34,33),(.62,-34,36),(.74,-24,30)],'calf_l',off=.011,tone=1);P(ca,[(.15,147,212),(.62,144,212),(.74,150,204)],'calf_l',off=.011,tone=1);P(ca,[(.13,232,308),(.22,220,320),(.52,222,318),(.60,240,300)],'calf_l',off=.012);P(ca,[(.63,236,304),(.84,226,314)],'calf_l',off=.009,tone=1)
    # --- neck: three overlapping collars
    n=S['neck']
    for i,(a,b,w) in enumerate(((-.44,-.16,('spine_03',)),(-.13,.13,('neck_01',)),(.16,.46,('neck_01',)))):
        P(n,[(a,2,62),(b-.03,2,62),(b,5,56)],w[0],off=.0065,th=.006,bev=.0018,tone=1);P(n,[(a,68,118),(b,68,118)],w[0],off=.0065,th=.006,bev=.0018,tone=0);P(n,[(a,124,176),(b,124,176)],w[0],off=.0065,th=.006,bev=.0018,tone=1)
    # --- head. heights in ICT cm
    h=S['head'];hp=dict(th=.006,bev=.0013)
    P(h,[(1.25,11.5,70),(.2,14,76),(-1.4,18,77),(-2.5,20,66),(-3.1,21,54)],'head',off=.0042,crown=.0015,**hp)         # cheek
    st(h,[(-3.35,22,72),(-3.75,21.5,72)],'head',off=.002,spill=False)
    P(h,[(-2.9,60,79),(-3.95,30,79),(-5.1,28,72),(-6.3,28,52),(-6.9,28,38)],'head',off=.0045,tone=1,**hp)                  # jaw
    P(h,[(-3.95,21,28.5),(-5.1,14.5,26.5),(-5.9,1.5,26.5),(-7.6,1.5,26.5),(-8.7,1.5,18)],'head',off=.0042,**hp)                # chin
    P(h,[(9.0,3,26),(8.3,3,36),(5.9,3,44),(5.35,3,40)],'head',off=.0040,**hp);P(h,[(8.2,41,52),(7.3,42,74),(6.0,48,76)],'head',off=.0045,tone=1,**hp)
    st(h,[(8.25,37.5,39.4),(6.0,45,47)],'head',off=.002)
    P(h,[(3.2,79,108),(-2.6,80,112),(-3.6,86,106)],'head',off=.0045,tone=1,**hp);P(h,[(2.2,113,150),(-2.0,116,160),(-4.2,120,164)],'head',off=.0045,**hp);P(h,[(2.0,155,177),(-3.9,168,177)],'head',off=.0045,tone=1,**hp)
    st(h,[(-3.95,84,110),(-4.35,84,110)],'head',off=.003)
    # ear module
    c=h.P(.3,92);nr=U([1,0,-.05]);M.lathe(c+nr*.002,nr,[(.031,-.012,None),(.031,.009,'plate'),(.028,.013,'plate'),(.021,.013,'plate'),(.0205,.0095,'plate'),(.0175,.0095,'strip'),(.017,.014,'plate'),(.008,.016,'plate'),(0,.016,'plate')],'head',tone=0)
    # red eye and the arm that holds it, on top of the blindfold
    b=S['band'];p=b.P(3.62,21);n_=U(b.N(3.62,21)*[1,0,1]+np.array([-.1,0,.25]))
    M.lathe(p,n_,[(.0215,-.012,None),(.0215,.0075,'plate'),(.0190,.0105,'plate'),(.0150,.0105,'plate'),(.0140,.0060,'plate'),(.0118,.0066,'plate'),(.0112,.0078,'lensd'),(.0078,.0094,'lensd'),(.0066,.0098,'lens'),(.0036,.0106,'lens'),(0,.0109,'lens')],'head',tone=2,seg=(12,18,26,36)[q])
    P(b,[(4.45,36,40),(4.3,33.5,56),(3.75,33,84),(3.0,33.5,86),(2.75,36,62)],'head',off=.006,th=.006,bev=.0016,tone=0)
    # cables in the open side of the neck and behind the elbow and knee
    def mix(a,b,n):return[{a:1-x,b:x} for x in np.linspace(0,1,n)]
    for a,r in((64.5,.0042),(121,.0045)):
        k=9;ts=np.linspace(-.5,.62,k);M.tube([n.P(t,a)+n.N(t,a)*.004 for t in ts],r,[{'neck_01':1} if .0<=t<.45 else ({'spine_03':1-SS(-.35,-.05,t),'neck_01':SS(-.35,-.05,t)} if t<0 else {'neck_01':.6,'head':.4}) for t in ts],lod=1)
    return M
