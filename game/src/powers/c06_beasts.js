// Melissa's four animals: their shapes, their joints and how they move. Built once in code, then shared.
import * as T from 'three';import {Soft,Out,Rig,lines,skin,noise3,reach,frame} from './c06_mesh.js';
const V=T.Vector3,Q=T.Quaternion,D=Math.PI/180,sin=Math.sin,cos=Math.cos,PI2=Math.PI*2,clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t,sm=x=>{x=clamp(x);return x*x*(3-2*x)};
const pair=(o,n,p)=>{o[n+'_l']=p;o[n+'_r']=[-p[0],p[1],p[2]]};
const ball=new T.SphereGeometry(1,14,10),low=new T.SphereGeometry(1,9,7),cone=(()=>{const g=new T.ConeGeometry(1,1,7,3),p=g.attributes.position;g.translate(0,.5,0);for(let i=0;i<p.count;i++){const y=p.getY(i);p.setZ(i,p.getZ(i)-.9*y*y)}g.computeVertexNormals();return g})(),cup=new T.SphereGeometry(1,12,8,0,PI2,0,1.75);
// ================= four legs =================
const CH={hips:[0,.76,-.42],s1:[0,.80,-.2],s2:[0,.80,.05],chest:[0,.77,.27],n1:[0,.82,.44],n2:[0,.92,.58],head:[0,1.0,.70],jaw:[0,.955,.76],t1:[0,.79,-.56],t2:[0,.66,-.76],t3:[0,.50,-.95],t4:[0,.40,-1.17]};
pair(CH,'armU',[.10,.64,.37]);pair(CH,'armL',[.105,.45,.25]);pair(CH,'armF',[.10,.17,.315]);pair(CH,'legU',[.09,.72,-.42]);pair(CH,'legL',[.115,.47,-.27]);pair(CH,'legM',[.10,.25,-.565]);
function cheetah(d){const o=new Out(CH),s=new Soft(CH),TAN='#cc8d3e',PALE='#f3e6cd',LEG='#d09750',pale=new T.Color(PALE);
 s.egg('chest',[0,.655,.25],[.118,.185,.235],TAN).egg('s2',[0,.695,.03],[.112,.145,.24],TAN).egg('s1',[0,.735,-.19],[.086,.098,.2],TAN).egg('hips',[0,.745,-.42],[.10,.112,.17],TAN,-8).egg('chest',[0,.80,.31],[.05,.055,.13],TAN)
  .egg('chest',[0,.56,.30],[.07,.11,.15],PALE).cap('s2',[0,.60,.16],[0,.655,-.12],.07,.05,PALE)
  .cap('n1',[0,.755,.38],[0,.89,.55],.105,.074,TAN).cap('n2',[0,.89,.55],[0,.975,.67],.074,.066,TAN).cap('n1',[0,.70,.44],[0,.86,.60],.055,.046,PALE)
  .egg('head',[0,1.012,.708],[.068,.064,.074],TAN).egg('head',[0,1.030,.742],[.044,.036,.048],TAN)
  .egg('head',[.041,.974,.734],[.030,.034,.038],TAN).egg('head',[-.041,.974,.734],[.030,.034,.038],TAN)
  .egg('head',[0,.998,.790],[.017,.015,.044],TAN,-20).egg('head',[.022,.957,.806],[.026,.022,.032],PALE).egg('head',[-.022,.957,.806],[.026,.022,.032],PALE).egg('head',[0,.938,.790],[.024,.015,.036],PALE)
  .egg('head',[.032,1.024,.764],[.017,.009,.017],TAN,-6).egg('head',[-.032,1.024,.764],[.017,.009,.017],TAN,-6);
 s.egg('armU_',[.095,.66,.345],[.05,.13,.085],TAN,-14).cap('armU_',[.10,.62,.36],[.108,.455,.255],.058,.044,TAN).cap('armL_',[.105,.45,.255],[.10,.18,.312],.043,.025,LEG).cap('armF_',[.10,.17,.314],[.10,.045,.345],.025,.027,LEG).egg('armF_',[.10,.034,.375],[.036,.032,.058],PALE)
  .egg('legU_',[.088,.635,-.40],[.06,.16,.125],TAN,12).cap('legU_',[.095,.70,-.41],[.115,.48,-.285],.085,.052,TAN).cap('legL_',[.115,.47,-.28],[.102,.27,-.545],.046,.024,LEG).cap('legM_',[.10,.255,-.56],[.10,.05,-.475],.022,.024,LEG).egg('legM_',[.10,.034,-.44],[.034,.031,.056],PALE);
 const g=[1.6,1.25,1,.9][d];s.mesh(o,lines(0,[.05,.017*g],[.17,.021*g],[.24,.03]),lines(-.03,[.1,.021*g],[.45,.028*g],[.85,.026*g],[1.13,.0145*g]),lines(-.66,[-.34,.022*g],[-.24,.026*g],[.2,.032*g],[.42,.021*g],[.62,.026*g],[.88,.0130*g]),.017,(c,x,y,z,nx,ny)=>{c.lerp(pale,sm((-ny-.15)*1.6)*(z<.62&&y>.45?1:.35)*.9)});
 const L=[[.775,-.53,.050,['hips',.7],['t1',.3]],[.735,-.63,.038,['t1',1]],[.68,-.73,.034,['t1',.6],['t2',.4]],[.60,-.83,.031,['t2',1]],[.53,-.92,.030,['t2',.5],['t3',.5]],[.46,-1.02,.030,['t3',1]],[.42,-1.12,.031,['t3',.5],['t4',.5]],[.40,-1.22,.033,['t4',1]],[.40,-1.32,.036,['t4',1]],[.415,-1.40,.030,['t4',1]],[.425,-1.45,.010,['t4',1]]].map(([y,z,r,...w],i)=>[0,y,z,r,r,i>7?PALE:TAN,w]);o.tube(L,{seg:d?9:7});
 o.both(cup,'head',TAN,0,{pos:[.056,1.080,.692],rot:[-6,24,-30],scale:[.032,.034,.014]}).both(cup,'head','#2c1b11',5,{pos:[.0572,1.079,.6995],rot:[-6,24,-30],scale:[.023,.025,.010]});
 // eyes look forward, amber with a round pupil, dark rims and a heavy brow; a small light keeps them alive
 const eye=sink=>s.skinAt([.016,1.000,.735],[.47,.13,.87],.017,sink);o.both(ball,'head','#0d0906',2,{pos:eye(.0060),rot:[-6,30,16],scale:[.0205,.0150,.0100]}).both(ball,'head','#d8920f',3,{pos:eye(.0040),rot:[0,30,0],scale:[.0150,.0125,.0098]}).both(low,'head','#050403',2,{pos:eye(-.0040),rot:[0,30,0],scale:[.0068,.0074,.0036]}).both(low,'head','#ffffff',3,{pos:eye(-.0070).map((v,i)=>v+[-.0025,.0042,0][i]),scale:[.0018,.0018,.0012]}).both(low,'head',TAN,0,{pos:eye(.0050).map((v,i)=>v+[-.001,.0128,-.002][i]),rot:[-10,30,12],scale:[.0215,.0052,.0115]}).both(low,'head',PALE,0,{pos:eye(.0060).map((v,i)=>v+[.001,-.0150,.001][i]),rot:[6,30,12],scale:[.0200,.0050,.0100]});
 // the tear line from the inner corner of the eye to the mouth
 for(const x of[1,-1])o.tube([[.012,.998,.760,.18,.0,.98,.0032],[.012,.985,.775,.50,.0,.86,.0046],[.014,.970,.785,.80,.0,.60,.0050],[.016,.955,.795,.92,-.15,.36,.0046],[.014,.945,.800,.86,-.45,.22,.0015]].map(([a,b,c,d,e,f,r])=>{const p=s.skinAt([a,b,c],[d,e,f],.017,.0012);return[p[0]*x,p[1],p[2],r,r,'#120b07',[['head',1]]]}),{seg:5,kind:5});
 // nose, the line below it, whisker spots, chin and teeth
 const nose=s.skinAt([0,.972,.790],[0,.22,1],.017,.004);o.solid(ball,'head','#24130e',2,{pos:nose,rot:[-24,0,0],scale:[.0155,.0095,.0085]}).solid(low,'head','#24130e',5,{pos:[0,nose[1]-.014,nose[2]-.002],scale:[.0022,.012,.004]});
 for(const x of[1,-1]){o.tube([[0,.945,.80,.06,-.30,1],[.012,.944,.80,.40,-.42,.9],[.018,.944,.795,.80,-.42,.55],[.018,.948,.785,.95,-.30,.1]].map(([a,b,c,d,e,f])=>{const p=s.skinAt([a,b,c],[d,e,f],.017,.0008);return[p[0]*x,p[1],p[2],.0022,.0022,'#1c0f0b',[['head',1]]]}),{seg:4,kind:5});for(let i=0;i<6;i++){const p=s.skinAt([.020,.957,.800],[.62+.12*(i%3),.10-.26*(i/3|0),.62-.20*(i%3)],.017,.0006);o.solid(low,'head','#2a1a12',5,{pos:[p[0]*x,p[1],p[2]],scale:.0021})}
  for(let i=0;i<4;i++){const p=s.skinAt([.020,.957,.800],[.85,.05-.16*i,.40],.017,.002);o.tube([0,1,2].map(j=>{const w=j/2;return[x*(p[0]+.062*w),p[1]+.010*(1.2-i)*w-.012*w*w,p[2]-.012*w-.010*w*w,.0009*(1.05-w),.0009*(1.05-w),'#fffaf0',[['head',1]]]}),{seg:3,kind:2,close:false})}
  o.solid(cone,'head','#f6efdc',2,{pos:[x*.017,.938,.822],rot:[180,0,0],scale:[.0042,.020,.0042]}).solid(cone,'jaw','#f6efdc',2,{pos:[x*.0145,.928,.816],scale:[.0038,.014,.0038]})}
 o.solid(ball,'jaw',PALE,0,{pos:[0,.926,.782],rot:[2,0,0],scale:[.029,.0145,.050]}).solid(ball,'head','#3a1210',5,{pos:[0,.934,.786],scale:[.025,.009,.046]});
 for(const i of[-1.5,-.5,.5,1.5])o.both(low,'armF_','#efe0c2',0,{pos:[.10+i*.016,.024,.415+.006*(1.5-Math.abs(i))],scale:[.012,.018,.022]}).both(cone,'armF_','#2a221c',2,{pos:[.10+i*.016,.024,.432],rot:[100,0,0],scale:[.0045,.022,.0045]}).both(low,'legM_','#efe0c2',0,{pos:[.10+i*.0155,.022,-.400],scale:[.011,.016,.02]});
 return o.geometry()}
const BE={hips:[0,1.0,-.70],s1:[0,1.10,-.38],s2:[0,1.12,.0],chest:[0,1.08,.40],n1:[0,1.08,.70],n2:[0,1.10,.88],head:[0,1.12,1.04],jaw:[0,1.045,1.13],t1:[0,1.05,-1.02],t2:[0,.98,-1.12],t3:[0,.95,-1.15],t4:[0,.9,-1.18]};
pair(BE,'armU',[.27,.92,.52]);pair(BE,'armL',[.295,.57,.37]);pair(BE,'armF',[.28,.17,.46]);pair(BE,'legU',[.21,.90,-.72]);pair(BE,'legL',[.27,.52,-.50]);pair(BE,'legM',[.25,.17,-.80]);
function bear(d){const o=new Out(BE),s=new Soft(BE),F='#5b3a20',DK='#2f1e12',MZ='#8a6840',HL='#7a5230';
 s.egg('chest',[0,.89,.36],[.345,.40,.46],F).egg('s2',[0,.83,-.08],[.355,.385,.48],F).egg('s1',[0,.86,-.45],[.35,.38,.42],F).egg('hips',[0,.90,-.74],[.34,.355,.37],F).egg('chest',[0,1.23,.42],[.17,.16,.27],HL)
  .cap('n1',[0,1.02,.62],[0,1.09,.90],.28,.215,F).cap('n2',[0,1.08,.88],[0,1.12,1.02],.215,.17,F).egg('head',[0,1.14,1.07],[.165,.155,.175],HL).egg('head',[.085,1.09,1.10],[.085,.09,.10],F).egg('head',[-.085,1.09,1.10],[.085,.09,.10],F).cap('head',[0,1.095,1.19],[0,1.065,1.385],.088,.062,MZ).egg('head',[0,1.135,1.24],[.045,.035,.12],MZ,-14);
 s.egg('armU_',[.25,.92,.44],[.13,.27,.19],F,-10).cap('armU_',[.27,.86,.50],[.295,.58,.38],.155,.128,F).cap('armL_',[.295,.57,.38],[.28,.18,.455],.122,.088,DK).cap('armF_',[.28,.17,.46],[.28,.085,.53],.090,.080,DK).egg('armF_',[.28,.065,.60],[.112,.062,.15],DK)
  .egg('legU_',[.20,.78,-.70],[.15,.30,.25],F,8).cap('legU_',[.21,.84,-.70],[.27,.54,-.52],.19,.135,F).cap('legL_',[.27,.52,-.51],[.25,.20,-.77],.128,.080,DK).cap('legM_',[.25,.115,-.79],[.25,.075,-.60],.078,.078,DK).egg('legM_',[.25,.062,-.56],[.105,.060,.165],DK);
 s.cap('t1',[0,1.02,-1.0],[0,.95,-1.12],.075,.055,F);s.bump=(x,y,z)=>y<.13&&Math.abs(x)>.1?0:(noise3(x*13+40,y*7+z*3+40,z*15+40)-.5)*.045*(z>1?.25:1);
 const g=[1.5,1.2,1,.85][d];s.mesh(o,lines(0,[.11,.036*g],[.42,.042*g],[.5,.05]),lines(-.05,[.16,.036*g],[.85,.050*g],[1.30,.034*g],[1.46,.045*g]),lines(-1.24,[-.9,.046*g],[-.4,.042*g],[.25,.055*g],[.75,.040*g],[1.02,.045*g],[1.48,.027*g]),.030);
 o.both(ball,'head',F,0,{pos:[.125,1.275,1.01],rot:[-12,24,-24],scale:[.062,.064,.032]}).both(ball,'head','#24150c',5,{pos:[.130,1.274,1.032],rot:[-12,24,-24],scale:[.040,.042,.022]});
 const eye=sink=>s.skinAt([.03,1.125,1.12],[.55,.28,.80],.030,sink);o.both(ball,'head','#0b0705',2,{pos:eye(.008),rot:[-8,32,12],scale:[.026,.019,.013]}).both(ball,'head','#a8620c',3,{pos:eye(.0045),rot:[0,32,0],scale:[.0165,.0140,.012]}).both(low,'head','#050403',2,{pos:eye(-.0055),rot:[0,32,0],scale:[.0095,.0100,.005]}).both(low,'head',F,0,{pos:eye(.004).map((v,i)=>v+[-.002,.0175,.001][i]),rot:[-6,32,16],scale:[.031,.0120,.018]});
 o.solid(ball,'head','#0d0908',2,{pos:s.skinAt([0,1.07,1.36],[0,.35,1],.030,.012),rot:[-18,0,0],scale:[.046,.030,.022]}).solid(ball,'jaw',MZ,0,{pos:[0,1.000,1.25],rot:[3,0,0],scale:[.068,.034,.155]}).solid(ball,'head','#4a1512',5,{pos:[0,1.018,1.27],scale:[.062,.022,.140]});
 for(const x of[-1,1])o.solid(cone,'head','#efe6cd',2,{pos:[x*.040,1.045,1.378],rot:[180,0,0],scale:[.012,.060,.012]}).solid(cone,'jaw','#efe6cd',2,{pos:[x*.036,1.018,1.36],scale:[.011,.045,.011]});
 for(const i of[-2,-1,0,1,2]){const z=.725-.012*i*i;o.both(low,'armF_',DK,0,{pos:[.28+i*.042,.052,z-.012],scale:[.030,.042,.05]}).both(cone,'armF_','#cfc3a4',2,{pos:[.28+i*.042,.060,z+.018],rot:[80,i*5,0],scale:[.0125,.105,.0125]}).both(cone,'legM_','#b9ad90',2,{pos:[.25+i*.036,.045,-.425-.01*i*i],rot:[92,0,0],scale:[.010,.055,.010]})}
 return o.geometry()}
// ---- moves: [time, pose, ease]. pitch nose up, s spine, n neck, hd head, y/z hips, R/L = paw from its shoulder, wr/wl = how much the paw obeys, pr/pl paw tilt ----
const mk=(len,hit,keys)=>{const tr={};for(const n of new Set(keys.flatMap(k=>Object.keys(k[1])))){const L=keys.filter(k=>n in k[1]).map(([t,p,e])=>[t,p[n],e]),arr=Array.isArray(L[0][1]);L.unshift([0,arr?L[0][1]:0]);const l=L[L.length-1];if(l[0]<len)L.push([len,arr?l[1]:0]);tr[n]=L}return{len,hit,T:tr}};
const EASE={in:u=>u*u*u,out:u=>1-(1-u)**3,lin:u=>u};
const val=(tr,t)=>{let i=0;while(i<tr.length-1&&tr[i+1][0]<=t)i++;const a=tr[i],b=tr[i+1];if(!b)return a[1];const u=(EASE[b[2]]||sm)(clamp((t-a[0])/Math.max(1e-4,b[0]-a[0])));return Array.isArray(a[1])?a[1].map((x,k)=>mix(x,b[1][k],u)):mix(a[1],b[1],u)};
const mir=a=>[-a[0],a[1],a[2]];
const swipe=side=>{const s=side==='r'?-1:1,W='w'+side,P=side.toUpperCase(),A='p'+side,m=a=>s<0?a:mir(a);return mk(.40,.133,[[.075,{pitch:13,s1:5,s2:6,n:-14,hd:-8,sy:7*s,jaw:20,y:-.03,z:-.06,[W]:1,[P]:m([-.13,.16,.20]),[A]:-50}],[.133,{pitch:4,s1:0,s2:-3,n:-4,hd:4,sy:-9*s,jaw:26,y:-.05,z:.10,[P]:m([.20,-.24,.46]),[A]:30},'in'],[.20,{pitch:2,sy:-11*s,z:.11,[P]:m([.25,-.36,.36]),[A]:55},'out'],[.27,{[W]:1,jaw:8}]])};
const CH_ACT={swipe_r:swipe('r'),swipe_l:swipe('l'),
 pounce:mk(1.0,.56,[[.15,{y:-.24,z:-.13,pitch:-7,s1:-3,s2:4,n:6,hd:8,jaw:0,air:0,wr:0,wl:0}],[.22,{y:.02,pitch:22,s1:-8,s2:-8,n:-16,hd:-8,jaw:30,air:1,wr:1,wl:1,R:[-.03,.10,.44],L:[.03,.10,.44],pr:-65,pl:-65},'out'],[.44,{pitch:4,s1:-3,s2:-3,n:-8,hd:-6,jaw:36,air:1,R:[-.05,.16,.42],L:[.05,.16,.42]}],[.56,{y:-.10,z:.06,pitch:-14,s1:8,s2:10,n:-4,hd:12,jaw:12,air:.3,R:[.04,-.34,.38],L:[-.04,-.34,.38],pr:20,pl:20},'in'],[.70,{y:-.13,pitch:-9,s1:9,s2:8,n:-3,hd:6,air:0,wr:1,wl:1}],[.80,{wr:0,wl:0}]]),
 roar:mk(.7,.2,[[.14,{y:-.05,pitch:-4,n:6,hd:10}],[.22,{y:0,pitch:5,n:-14,hd:-16,jaw:40},'out'],[.5,{pitch:5,n:-14,hd:-16,jaw:38}]])};
const maul=side=>{const s=side==='r'?-1:1,o=side==='r'?'l':'r',W='w'+side,P=side.toUpperCase(),A='p'+side,m=a=>s<0?a:mir(a);return mk(.62,.24,[[.15,{pitch:33,s1:6,s2:8,n:-22,hd:-12,sy:13*s,y:.02,z:-.10,jaw:22,[W]:1,[P]:m([-.52,.34,.14]),[A]:-70,['w'+o]:1,[o.toUpperCase()]:s<0?[-.02,-.55,.42]:[.02,-.55,.42],['p'+o]:10}],[.24,{pitch:20,s1:0,s2:0,n:-12,hd:2,sy:-15*s,z:.10,jaw:34,[P]:m([.36,-.10,.72]),[A]:-10},'in'],[.33,{pitch:13,sy:-19*s,z:.13,[P]:m([.52,-.42,.50]),[A]:30},'out'],[.46,{[W]:1,['w'+o]:1,jaw:10}],[.54,{[W]:0,['w'+o]:0}]])};
const BE_ACT={swipe_r:maul('r'),swipe_l:maul('l'),
 slam:mk(1.25,.62,[[.16,{y:-.14,z:-.05,pitch:-6,n:8,hd:10}],[.42,{y:.12,z:-.24,pitch:62,s1:5,s2:3,n:-46,hd:-26,jaw:42,wr:1,wl:1,R:[-.12,.40,.44],L:[.12,.40,.44],pr:-75,pl:-75},'out'],[.51,{y:.14,pitch:65,n:-48,hd:-30,jaw:44,R:[-.10,.46,.38],L:[.10,.46,.38]}],[.62,{y:-.16,z:.14,pitch:-12,s1:-2,s2:-6,n:2,hd:16,jaw:26,R:[-.05,-.84,.42],L:[.05,-.84,.42],pr:0,pl:0},'in'],[.80,{y:-.19,z:.14,pitch:-12,s1:-2,s2:-6,n:6,hd:12,jaw:10,wr:1,wl:1}],[.95,{wr:0,wl:0}]]),
 roar:mk(1.0,.3,[[.16,{y:-.08,pitch:-4,n:8,hd:12}],[.34,{y:.10,z:-.2,pitch:50,n:-34,hd:-26,jaw:46,wr:1,wl:1,R:[-.34,.12,.34],L:[.34,.12,.34],pr:-60,pl:-60},'out'],[.70,{pitch:48,n:-34,hd:-28,jaw:44,wr:1,wl:1,R:[-.38,.10,.32],L:[.38,.10,.32]}],[.92,{wr:0,wl:0,pitch:4}]]),
 guard:mk(.34,.05,[[.05,{pitch:-7,y:-.05,z:-.12,n:14,hd:8},'out'],[.16,{pitch:-5,z:-.09}]])};
// ---- gaits ----
const X=new V(1,0,0),Y=new V(0,1,0),EU=new T.Euler,q1=new Q,q2=new Q,q3=new Q,S=new V,W=new V,E=new V,v3=new V,d1=new V,d2=new V,pp=new V,BACK=new V(0,-.25,-1),FRONT=new V(0,.25,1);
class Base{
 // puts bone b where it belongs on bone a, bent by x (nose up), y, z degrees
 chain(a,b,x,y=0,z=0){const B=this.r.b,C=this.r.rest;B[b].position.copy(C[b]).sub(C[a]).applyQuaternion(B[a].quaternion).add(B[a].position);B[b].quaternion.copy(B[a].quaternion).multiply(q1.setFromEuler(EU.set(-x*D,y*D,z*D,'YXZ')))}
}
class Quad extends Base{
 constructor(kind,rig,o){super();Object.assign(this,o);this.kind=kind;this.r=rig;this.ph=Math.random();this.t=0;this.v=0;this.turn=0;this.air=0;this.act=null;this.tail=[0,0,0,0];this.tw=[0,0,0,0];this.slope=0;const R=rig.rest;this.L=['l','r'].flatMap(s=>[{s,f:1,j:['armU_','armL_','armF_'].map(n=>n+s),o:'chest',ground:[R['armF_'+s].x,0,this.fz]},{s,f:0,j:['legU_','legL_','legM_'].map(n=>n+s),o:'hips',ground:[R['legM_'+s].x,0,this.hz]}]);for(const l of this.L){const[a,b,c]=l.j.map(n=>R[n]);l.la=a.distanceTo(b);l.lb=b.distanceTo(c);l.d1=b.clone().sub(a);l.d2=c.clone().sub(b);l.pole=l.f?new V(0,0,-1):new V(0,0,1);l.up=c.clone().sub(new V(...l.ground));l.up.x=0}}
 play(n){this.act={a:this.acts[n],t:0,n};return this.acts[n]}
 // where one foot is in its cycle: forward position, height, tilt
 foot(p,duty,A,lift,fold,out){p-=Math.floor(p);if(p<duty){const u=p/duty;out.z+=out.w*A*(1-2*u);out.a+=out.w*(u>.6?(u-.6)/.4*28:-6*(1-u/.6)*(A>.12?1:0));return}const u=(p-duty)/(1-duty),e=u-sin(PI2*u)/PI2*.85;out.z+=out.w*(-A+2*A*e+A*.25*sin(Math.PI*u)**2*(u-.3));out.y+=out.w*lift*sin(Math.PI*Math.pow(u,.82));out.a+=out.w*(28*(1-sm(u*3))+fold*sin(Math.PI*Math.pow(clamp(u*1.12),.8)))}
 // s: {speed (m/s), vy, turn (rad/s), ground, hurt 0..1}
 update(dt,s){const R=this.r,B=R.b,C=R.rest,G=this.gait;this.t+=dt;this.v+=(s.speed-this.v)*(1-Math.exp(-dt*10));this.turn+=(clamp(s.turn,-5,5)-this.turn)*(1-Math.exp(-dt*7));this.air+=((s.ground?0:1)-this.air)*(1-Math.exp(-dt*14));const v=this.v/this.scale;
  // walk, trot, gallop melt into each other; all share one clock
  const wg=sm((v-G.gallop[0])/G.gallop[1]),wt=sm((v-G.trot[0])/G.trot[1])*(1-wg),ww=1-wg-wt,go=sm(v/.35),f=mix(mix(G.f[0],G.f[1],sm(v/2)),G.f[2]+G.f[3]*clamp((v-G.gallop[0])/8),wg);this.ph=(this.ph+dt*f*go)%1;const ph=this.ph,T1=1/f;
  const P={y:0,z:0,pitch:0,s1:0,s2:0,sy:0,n:0,hd:0,jaw:0,roll:0,wr:0,wl:0,pr:0,pl:0,air:0,R:null,L:null},breath=sin(this.t*1.7);P.y+=(1-go)*.006*breath;P.n+=(1-go)*(1.5*sin(this.t*.8)+this.idleN)+go*wg*this.runN;P.s2+=(1-go)*.7*breath;let hy=(1-go)*14*sin(this.t*.43)*sm(Math.abs(sin(this.t*.21))*2-.4);
  const fl=cos(PI2*(ph-.90)),b2=cos(PI2*2*(ph-.36));P.pitch+=wg*G.flex*(.62*fl+.42*sin(PI2*(ph-.18)));P.s1-=wg*G.flex*.75*fl;P.s2-=wg*G.flex*.75*fl;P.y+=wg*(G.bob*b2-G.sink)+wt*(.022*cos(PI2*2*ph)-.02)+ww*go*.01*cos(PI2*2*ph);P.z+=wg*.05*fl;
  P.roll+=ww*go*2.5*sin(PI2*ph)+clamp(-this.turn*G.lean*sm(v/3),-22,22);P.sy+=ww*go*3*sin(PI2*(ph+.1))+clamp(this.turn*5,-16,16);hy+=clamp(this.turn*8,-26,26);
  if(this.act){const c=this.act;c.t+=dt;if(c.t>=c.a.len)this.act=null;else for(const n in c.a.T){const x=val(c.a.T[n],c.t);if(Array.isArray(x))P[n]=x;else P[n]+=x}}
  const air=Math.max(this.air*(1-(P.wr+P.wl)*.2),clamp(P.air));P.pitch+=this.slope*(1-air)+(this.act?0:this.air*(s.vy>0?9:-7));if(s.hurt){P.pitch-=5*s.hurt;P.y-=.06*s.hurt;P.n+=16*s.hurt}
  const H=B.hips;H.position.set(0,C.hips.y+P.y,C.hips.z+P.z);H.quaternion.setFromEuler(EU.set(-P.pitch*D,P.sy*D*.4,P.roll*D,'YXZ'));
  this.chain('hips','s1',P.s1*.5,P.sy*.5);this.chain('s1','s2',P.s1*.5+P.s2*.4,P.sy*.6);this.chain('s2','chest',P.s2*.6,P.sy*.6);const lean=P.pitch+P.s1+P.s2,lev=-lean*.42;this.chain('chest','n1',lev+P.n*.5,hy*.3-P.sy*.4);this.chain('n1','n2',lev*.6+P.n*.5,hy*.3-P.sy*.4);this.chain('n2','head',lev*.75+P.hd,hy*.4-P.sy*.4);this.chain('head','jaw',-P.jaw);
  // tail: follows late, swings against the turn
  const tp=mix(this.tailRest,this.tailRun,sm(v/3))+wg*10*fl;for(let i=0;i<4;i++){const want=-this.turn*9-P.sy*.8+(1-go)*16*sin(this.t*1.3-i*.8)+go*6*sin(PI2*ph-i*.7);this.tw[i]+=(want-this.tw[i])*(1-Math.exp(-dt*(9-i*1.6)));this.tail[i]+=(tp*(i?.5-.12*i:1)-this.tail[i])*(1-Math.exp(-dt*(10-i*1.8)))}this.chain('hips','t1',-this.tail[0],this.tw[0]*.8);for(let i=1;i<4;i++)this.chain('t'+i,'t'+(i+1),-this.tail[i],this.tw[i]);
  for(const l of this.L){const[ju,jl,jf]=l.j,side=l.s==='l'?0:1,o={y:0,z:0,a:0,w:1},A=d=>Math.min(this.stride,v*d*T1*.5);if(go>.01){o.w=ww*go;if(o.w>.001)this.foot(ph+(l.f?.25:0)+side*.5,.62,A(.62),G.lift*.55,l.f?34:16,o);o.w=wt*go;if(o.w>.001)this.foot(ph+(l.f?.5:0)+side*.5,.46,A(.46),G.lift*.8,l.f?52:26,o);o.w=wg*go;if(o.w>.001)this.foot(ph-(l.f?G.off[2+side]:G.off[side]),G.duty,A(G.duty),G.lift,l.f?78:48,o)}
   if(go<.5&&Math.abs(this.turn)>.8)o.y+=.05*Math.max(0,sin(this.t*11+(l.f?0:Math.PI)+side*Math.PI)); // small steps when turning on the spot
   S.copy(C[ju]).sub(C[l.o]).applyQuaternion(B[l.o].quaternion).add(B[l.o].position);W.set(l.ground[0]*mix(1,.72,wg),o.y,l.ground[2]+o.z);let an=o.a,w;
   if(air>.01){const k=this.leg,tuck=P.air?0:1;v3.set(l.ground[0],S.y+k*(l.f?-.62+.2*tuck:-.60+.18*tuck),S.z+k*(l.f?.30-.02*tuck:-.42+.2*tuck));W.lerp(v3,air);an=mix(an,l.f?35:62,air)}
   if(l.f&&(w=l.s==='l'?P.wl:P.wr)>.001){v3.set(...(l.s==='l'?P.L:P.R)).applyQuaternion(q3.setFromAxisAngle(Y,P.sy*D*1.4)).add(S);if(v3.y<0)v3.y=0;W.lerp(v3,w);an=mix(an,l.s==='l'?P.pl:P.pr,w)}
   q2.setFromAxisAngle(X,an*D);W.add(v3.copy(l.up).applyQuaternion(q2));v3.copy(l.f?BACK:FRONT).applyQuaternion(q3.copy(B[l.o].quaternion).slerp(q1.identity(),.5));if(l.f&&S.y-W.y<.1)v3.set(l.s==='l'?.9:-.9,-.6,-.25);
   reach(S,W,l.la,l.lb,v3,E);d1.copy(E).sub(S);d2.copy(W).sub(E);pp.copy(E).addScaledVector(S,-.5).addScaledVector(W,-.5);if(pp.lengthSq()<1e-5)pp.copy(v3);
   B[ju].position.copy(S);frame(B[ju].quaternion,l.d1,l.pole,d1,pp);B[jl].position.copy(E);frame(B[jl].quaternion,l.d2,l.pole,d2,pp);B[jf].position.copy(W);B[jf].quaternion.copy(q2)}
 }}
const SPEC={
 cheetah:{build:cheetah,bones:CH,scale:1.22,fz:.355,hz:-.46,leg:.62,stride:.50,idleN:2,runN:-14,tailRest:-9,tailRun:30,acts:CH_ACT,gait:{gallop:[3.6,2.2],trot:[1.5,.8],f:[1.0,1.9,2.45,.95],duty:.23,off:[0,.09,.43,.55],flex:21,bob:.035,sink:.055,lift:.20,lean:7}},
 bear:{build:bear,bones:BE,scale:1.18,fz:.56,hz:-.60,leg:.85,stride:.60,idleN:-3,runN:-6,tailRest:0,tailRun:6,acts:BE_ACT,gait:{gallop:[2.9,1.6],trot:[1.3,.8],f:[.85,1.5,1.75,.7],duty:.36,off:[0,.13,.46,.60],flex:12,bob:.055,sink:.05,lift:.22,lean:4}}};
// ================= two wings =================
const BI={body:[0,0,0],chest:[0,0,.12],neck:[0,.045,.26],head:[0,.095,.37],jaw:[0,.078,.42],tail:[0,.01,-.26],ts1:[0,.02,-.52],ts2:[0,.02,-.86],ts3:[0,.02,-1.22]};
pair(BI,'hum',[.085,.05,.15]);pair(BI,'fore',[.34,.065,.07]);pair(BI,'hand',[.63,.065,.155]);pair(BI,'tip',[.88,.06,.12]);pair(BI,'leg',[.058,-.09,-.05]);pair(BI,'foot',[.06,-.20,-.13]);
function bird(d,ph){const o=new Out(BI),s=new Soft(BI),c=ph?{body:'#ffb52e',belly:'#ff7a18',head:'#ffe9a0',a:'#ffc94a',b:'#ff4d10',cov:'#ffd873',beak:'#fff3c0',leg:'#ffcf5a',tail:'#ff8a1e'}:{body:'#4a2f1b',belly:'#6b4a2c',head:'#e9dcc0',a:'#5b3d25',b:'#1d130c',cov:'#7c5635',beak:'#e8a51c',leg:'#e0a324',tail:'#efe6d2'};
 s.egg('chest',[0,-.005,.10],[.112,.118,.20],c.belly,-6).egg('body',[0,.0,-.08],[.090,.092,.21],c.body,6).egg('chest',[0,.05,.09],[.085,.075,.2],c.body).cap('neck',[0,.035,.22],[0,.09,.34],.080,.056,ph?c.head:'#c9a570').egg('head',[0,.105,.375],[.050,.049,.066],c.head).cap('body',[0,.01,-.2],[0,.012,-.33],.055,.03,c.tail).egg('leg_',[.056,-.075,-.055],[.036,.062,.05],c.body);
 const g=[1.5,1.2,1,.9][d];s.mesh(o,lines(0,[.14,.013*g],[.17,.02]),lines(-.18,[.2,.014*g]),lines(-.4,[-.1,.026*g],[.28,.020*g],[.47,.0125*g]),.014);
 // beak: a hook made of a tapering tube; eyes under a stern brow
 o.tube([[0,.107,.425,.021,.024],[0,.109,.450,.018,.0215],[0,.104,.474,.013,.0165],[0,.092,.491,.008,.011],[0,.076,.496,.003,.004]].map(q=>[...q,c.beak,[['head',1]]]),{seg:8,kind:2});o.tube([[0,.089,.42,.016,.009],[0,.087,.45,.012,.007],[0,.086,.472,.005,.004]].map(q=>[...q,c.beak,[['jaw',1]]]),{seg:7,kind:2});
 o.both(low,'head',ph?'#5a1400':'#17100a',2,{pos:[.0405,.1185,.4035],rot:[0,55,0],scale:[.0135,.0115,.008]}).both(ball,'head',ph?'#d6ff6a':'#b4f04a',3,{pos:[.0425,.118,.4045],rot:[0,55,0],scale:[.0095,.009,.008]}).both(low,'head','#050403',2,{pos:[.0487,.118,.4085],scale:.0040}).both(low,'head',ph?'#ffd45e':'#d8c8a4',0,{pos:[.0405,.1325,.403],rot:[14,40,14],scale:[.012,.005,.024]});
 for(const x of[1,-1]){const S=x>0?'l':'r',f=[['foot_'+S,1]];o.tube([[x*.058,-.10,-.06,.026,.028,c.body,[['leg_'+S,1]]],[x*.060,-.155,-.10,.016,.016,c.leg,[['leg_'+S,1]]],[x*.060,-.205,-.135,.0125,.0125,c.leg,[['leg_'+S,.5],['foot_'+S,.5]]]],{seg:7,kind:2});for(const[a,l]of[[-26,.062],[0,.072],[26,.062],[180,.050]]){const q=a*D,p=(r,y)=>[x*.06+sin(q)*r,-.208+y,-.135+cos(q)*r];o.tube([[...p(0,0),.012,.012,c.leg,f],[...p(l*.6,.006),.009,.009,c.leg,f],[...p(l,-.006),.007,.007,'#15100c',f],[...p(l*1.38,-.040),.0015,.0015,'#15100c',f]],{seg:5,kind:2})}}
 for(let i=0;i<11;i++){const a=(i/10-.5)*2;o.feather([a*.030,.012-.010*Math.abs(a),-.25],[a*.42,-.02,-1],[0,1,0],.33-.035*a*a,.072,{color:c.tail,tip:ph?'#ff3a08':'#d9ccb2',wf:[['tail',1]],bend:.05})}for(let i=0;i<7;i++){const a=(i/6-.5)*2;o.feather([a*.032,.036-.008*Math.abs(a),-.20],[a*.3,.0,-1],[0,1,0],.15,.055,{color:c.body,tip:ph?c.a:'#8a6440',wf:[['body',.5],['tail',.5]],rows:3,bend:.08})}
 for(const x of[1,-1]){const S=x>0?'l':'r',J=n=>BI[n+'_'+S],w1=n=>[[n+'_'+S,1]],up=[0,1,0],at=(a,b,t,dy=0,dz=0)=>[mix(a[0],b[0],t),mix(a[1],b[1],t)+dy,mix(a[2],b[2],t)+dz],H=J('hum'),F=J('fore'),N=J('hand'),Tp=[x*.95,.058,.145];
  o.tube([[x*.05,.045,.13,.055,.05,c.cov,[['chest',1]]],[H[0],H[1],H[2],.052,.042,c.cov,[['chest',.5],['hum_'+S,.5]]],[x*.21,.06,.115,.044,.030,c.cov,w1('hum')],[F[0],F[1],F[2]+.01,.040,.024,c.cov,[['hum_'+S,.5],['fore_'+S,.5]]],[x*.49,.067,.125,.030,.020,c.cov,w1('fore')],[N[0],N[1],N[2]+.004,.026,.018,c.cov,[['fore_'+S,.5],['hand_'+S,.5]]],[x*.78,.064,.165,.018,.013,c.cov,w1('hand')],[x*.95,.06,.150,.006,.005,c.cov,w1('tip')]],{seg:8,kind:0});
  // ten long fingers, then the forearm row, then the ones that close the gap to the body
  for(let i=0;i<10;i++){const t=i/9,a=mix(-80,-9,Math.pow(t,.85))*D,z=v=>sm(v*1.1+t*.3-.1);o.feather(at(N,Tp,t*.94,-.002*i,-.012),[cos(a)*x,-.01,sin(a)],up,mix(.36,.52,sin(t*2.2))*(i===9?.88:1),.066-.012*t,{color:c.a,tip:c.b,shape:t>.35?1:0,bend:-.10,rows:d?7:5,wf:v=>[['hand_'+S,1-z(v)],['tip_'+S,z(v)]]})}
  for(let i=0;i<10;i++){const t=i/9;o.feather(at(F,N,t*.98,-.004,-.014),[x*mix(.02,.17,t),-.03,-1],up,mix(.33,.35,sin(t*3)),.076,{color:c.a,tip:c.b,bend:.05,rows:d?6:4,wf:w1('fore')})}
  for(let i=0;i<6;i++){const t=i/5;o.feather(at([x*.10,H[1],H[2]-.03],F,t*.95,-.006,-.012),[x*-.02,-.05,-1],up,mix(.24,.33,t),.08,{color:c.body,tip:c.a,bend:.06,rows:4,wf:[['hum_'+S,.5+.5*t],['chest',.5-.5*t]]})}
  // rows of short feathers above and below
  const row=(n,len,w,dy,c1,c2,back,un)=>{for(let i=0;i<n;i++){const t=(i+.5)/n;let P,wf,dir=[x*.05,un?0:-.06,-1];if(t<.27){const q=t/.27;P=at([x*.10,H[1],H[2]],F,q);wf=[['hum_'+S,.35+.65*q],['chest',.65*(1-q)]]}else if(t<.63){P=at(F,N,(t-.27)/.36);wf=w1('fore');dir=[x*.12,dir[1],-1]}else{const q=(t-.63)/.37,a=mix(-74,-14,q)*D;P=at(N,Tp,q*.95);wf=[['hand_'+S,1-q*.6],['tip_'+S,q*.6]];dir=[cos(a)*x,dir[1],sin(a)]}o.feather([P[0],P[1]+dy,P[2]+back],dir,un?[0,-1,0]:up,len*(1-.2*t),w,{color:c1,tip:c2,bend:un?-.02:.08,rows:3,wf})}};
  row(22,.185,.070,.014,c.cov,c.a,0);row(20,.115,.066,.024,ph?c.head:'#8d6641',c.cov,.012);row(18,.07,.06,.026,ph?'#fff0b0':'#a37a4e',c.cov,.026);row(20,.19,.074,-.014,ph?c.a:'#8c6a45',c.cov,0,true)}
 if(ph){ // crest and the long burning train
  for(let i=0;i<7;i++){const a=(i/6-.5)*2,m=1-Math.abs(a);o.feather([a*.016,.136+.006*m,.348+.012*m],[a*.30,.62+.1*m,-.8],[0,.8,.6],.17+.10*m,.026,{color:'#fff0b0',tip:'#ff5a10',shape:2,bend:.25,rows:5,wf:[['head',1]]})}
  const q=[['tail',.27],['ts1',.52],['ts2',.86],['ts3',1.22]];for(const[a,l,w]of[[0,1.75,.15],[.2,1.5,.13],[-.2,1.5,.13],[.42,1.25,.12],[-.42,1.25,.12],[.66,.98,.10],[-.66,.98,.10]])o.feather([a*.05,.016,-.27],[a*.42,0,-1],[0,1,0],l,w,{color:'#ffb030',tip:'#ff4a10',shape:2,rows:16,bend:.02,sweep:-a*.18,cup:.16,wf:v=>{const z=.27+l*v;let i=0;while(i<3&&q[i+1][1]<z)i++;if(i===3)return[['ts3',1]];const e=sm((z-q[i][1])/(q[i+1][1]-q[i][1]));return[[q[i][0],1-e],[q[i+1][0],e]]}})}
 return o.geometry()}
class Bird extends Base{
 constructor(kind,rig,o){super();Object.assign(this,o);this.kind=kind;this.r=rig;this.t=0;this.ph=0;this.pitch=30;this.roll=0;this.turn=0;this.v=0;this.fold=0;this.act=null;this.glide=0;this.vy=0;this.legs=0;this.opn=0;this.lag=[0,0,0]}
 play(n){this.act={n,t:0};return this.act}
 // s: {speed, vy, turn, dive 0..1, strike 0..1, cry 0..1}
 update(dt,s){const B=this.r.b,C=this.r.rest;this.t+=dt;const e=k=>1-Math.exp(-dt*k);this.v+=(s.speed-this.v)*e(5);this.vy+=(s.vy-this.vy)*e(6);this.turn+=(clamp(s.turn,-4,4)-this.turn)*e(5);const fast=sm((this.v-2)/6),dive=s.dive||0;
  // a few beats, then a glide, when moving fast and not climbing
  const cyc=this.t%4.2,gl=fast*(this.vy>1?0:1)*(cyc>1.9?sm((cyc-1.9)*3)*sm((4.2-cyc)*3):0)*(this.train?.75:1);this.glide+=(Math.max(gl,dive,this.opn)-this.glide)*e(8);this.opn+=((s.open>0?1:0)-this.opn)*e(s.open>0?9:4);const a=this.act;let burst=0;if(a){a.t+=dt;if(a.t>.5)this.act=null;else burst=sin(Math.PI*clamp(a.t/.5))}
  this.ph+=dt*this.rate*mix(1.18,.86,fast)*(1+.3*clamp(this.vy/5))*(1+burst*.5);const p=this.ph*PI2,G=1-this.glide,beat=l=>sin(p+1.57-l);
  this.pitch+=(mix(mix(34,4,fast)+clamp(this.vy*4,-22,24)+this.opn*30,-68,dive)-this.pitch)*e(dive>.1?14:6);this.roll+=(clamp(-this.turn*17,-52,52)*fast-this.roll)*e(6);this.fold+=(dive*.92-this.fold)*e(dive>.1?16:7);
  B.body.position.set(0,this.lift-cos(p)*.045*G*this.bobk,0);B.body.quaternion.setFromEuler(EU.set(-(this.pitch+sin(p)*3*G)*D,0,(this.roll+360*(s.spin||0))*D,"YXZ"));this.chain("body","chest",2*sin(p)*G);const lev=-this.pitch*(dive>.3?.15:.44);this.chain('chest','neck',lev-4*burst,clamp(this.turn*7,-20,20));this.chain('neck','head',lev+8*burst,clamp(this.turn*8,-22,22),-this.roll*.45);this.chain('head','jaw',-(s.cry||0)*26);
  // wings: down stroke wide open, up stroke folds at the wrist; every part follows the one before
  const f1=mix(5,mix(40,30,fast)*beat(0)+9,G)*(1+burst*.45),f2=mix(1,mix(24,17,fast)*beat(.75),G),f3=mix(-3,mix(26,18,fast)*beat(1.45),G),tip=mix(-9,22*beat(2),G)-4*burst,up=clamp(cos(p+2.12))*G,tw=mix(-2,-13*cos(p+1.57),G),F=this.fold,O=this.opn;
  for(const S of['l','r']){const x=S==='l'?1:-1,w=(par,n,fl,sw,tws=0)=>this.chain(par,n+S,-tws,x*sw,x*fl);w('chest','hum_',mix(f1,5,O)*(1-F)+16*F,8*up*(1-O)+F*34-20*O,tw);w('hum_'+S,'fore_',mix(f2,3,O)*(1-F)-6*F,(-24*up+5)*(1-O)-F*78-4*O,tw*.4);w('fore_'+S,'hand_',mix(f3,2,O)*(1-F)-4*F,30*up*(1-O)+F*116-3+2*O);w('hand_'+S,'tip_',mix(tip,-6,O)*(1-F),4*up+F*6-4*O)}
  this.chain('body','tail',mix(-this.pitch*.45,2,fast)-this.vy*1.5+sin(p+.8)*5*G,clamp(this.turn*-4,-12,12),this.roll*.25);
  ['tail','ts1','ts2'].forEach((n,i)=>{if(!this.train)return this.chain(n,'ts'+(i+1),0);const q=[.6,1,1.25][i],want=-this.vy*2.2+7*sin(this.t*3.1-i*1.1)-this.pitch*mix(.5,.12,fast);this.lag[i]+=(want*q-this.lag[i])*e(6-i);this.chain(n,'ts'+(i+1),this.lag[i],clamp(-this.turn*9,-24,24)*q+6*sin(this.t*2.3-i))});
  this.legs+=((s.strike||0)-this.legs)*e(16);for(const S of['l','r']){const x=S==='l'?1:-1;this.chain('body','leg_'+S,mix(mix(-22,-58,fast),62,this.legs),0,x*this.legs*10);this.chain('leg_'+S,'foot_'+S,mix(mix(10,-34,fast),46,this.legs))}}
}
Object.assign(SPEC,{eagle:{build:d=>bird(d,false),bones:BI,scale:1.95,rate:1.9,lift:.62,bobk:1,bird:true},phoenix:{build:d=>bird(d,true),bones:BI,scale:3.1,rate:1.25,lift:.42,bobk:1.4,bird:true,train:true}});
// ---- phoenix fire: a burning body, and a loose flame skin over it ----
const FN='float h(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}float n(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}';
function fire(time,shell){return new T.ShaderMaterial({uniforms:{t:time},vertexColors:true,side:T.DoubleSide,transparent:shell,depthWrite:!shell,fog:false,toneMapped:false,blending:shell?T.AdditiveBlending:T.NormalBlending,
 vertexShader:`#include <common>
#include <skinning_pars_vertex>
attribute vec3 fx;varying vec3 vR,vF,vN,vP,vC;uniform float t;${FN}
void main(){vec3 transformed=position;vec3 objectNormal=normal;vR=position;vF=fx;vC=color;
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
vec4 w=modelMatrix*vec4(transformed,1.);vec3 W=normalize(mat3(modelMatrix)*objectNormal);float v=fx.x>.5&&fx.x<1.5?fx.z:.35;${shell?'float a=n(vec3(position.xz*9.,t*3.))-.3;w.xyz+=W*(.05+.16*v*a)+vec3(0.,.10+.34*n(vec3(position.xz*6.+3.,t*2.6)),0.)*(.25+v)*a*1.6;':'w.y+=.03*sin(t*9.+position.x*16.+position.z*11.)*v;'}
vN=normalize(mat3(viewMatrix)*W);vec4 e=viewMatrix*w;vP=e.xyz;gl_Position=projectionMatrix*e;}`,
 fragmentShader:`varying vec3 vR,vF,vN,vP,vC;uniform float t;${FN}
void main(){float k=vF.x;bool fe=k>.5&&k<1.5;float u=abs(vF.y),v=vF.z;float fr=1.-abs(dot(normalize(vN),normalize(-vP)));
float f=fe?n(vec3(vF.y*2.6+vR.x*7.,v*3.-vR.z*1.2-t*2.7,t*.9))*.62+n(vec3(vF.y*6.+vR.x*13.,v*9.-t*5.2,t*1.6))*.38:n(vec3(vR.xy*26.,vR.z*18.+t*3.))*.6+n(vec3(vR.xy*60.,vR.z*36.+t*5.))*.4;
${shell?`float a=fe?smoothstep(.36,.95,f)*(1.-u*.6)*smoothstep(0.,.3,v):fr*smoothstep(.3,.8,f)*.8;vec3 c=mix(vec3(1.,.03,.0),vec3(1.,.26,.03),f);gl_FragColor=vec4(c*a*.75,1.);`:`float edge=fe?f+.62-.42*u*u-.62*smoothstep(.45,1.,v):1.;if(edge<.42)discard;float heat=fe?clamp(1.18-.98*v-.34*u*u+.42*(f-.5),0.,1.):.62+.5*(f-.5);
vec3 c=mix(vec3(.22,.004,.0),vec3(.85,.035,.0),smoothstep(0.,.3,heat));c=mix(c,vec3(1.,.19,.012),smoothstep(.28,.60,heat));c=mix(c,vec3(1.,.56,.13),smoothstep(.62,1.0,heat));c*=.62+.6*vC.r*vC.g;
if(fe){float shaft=smoothstep(.10,.02,u)*(1.-v);c+=vec3(1.,.45,.1)*shaft*.45;c*=.85+.30*sin(v*38.-u*9.)*(1.-v*.7);float tr=step(vR.z,-.95),ey=length(vec2(u*.62,(v-.86)*9.));c=mix(c,vec3(.20,.95,.10),tr*smoothstep(.62,.40,ey)*.9);c=mix(c,vec3(.0,.10,.05),tr*smoothstep(.34,.20,ey));c+=vec3(1.,.22,.02)*smoothstep(.54,.42,edge)*.9;}
if(k>1.5&&k<2.5)c=vC*1.1;if(k>2.5&&k<3.5)c=vC*1.7;if(k<.5){float z=vR.z*22.+vR.y*8.,row=floor(z),an=atan(vR.x,vR.y+.3)*11.+mod(row,2.)*.5;float s=length(vec2((fract(an)-.5)*1.4,fract(z)-1.));c*=mix(1.18,.52,smoothstep(.7,.98,s));}
c+=vec3(1.,.22,.03)*pow(fr,2.5)*.5;gl_FragColor=vec4(c,1.);`}
#include <colorspace_fragment>
}`})}
// ================= making and keeping =================
const geos={},mats={};
export const geometry=(kind,lod)=>geos[kind+lod]??=SPEC[kind].build(lod);
export function material(kind,time){if(mats[kind]?.time!==time)mats[kind]={time,m:kind==='phoenix'?[fire(time,false),fire(time,true)]:[skin(kind,time,{rimPower:kind==='bear'?.05:kind==='eagle'?.2:.2})]};return mats[kind].m}
export function beast(kind,g,lod){const S=SPEC[kind],M=material(kind,g.fx.time),rig=new Rig(S.bones,geometry(kind,lod),M[0]);if(M[1]){const s=rig.add(rig.mesh.geometry,M[1]);s.renderOrder=16;s.castShadow=false;rig.mesh.receiveShadow=false}rig.group.scale.setScalar(S.scale);const b=new(S.bird?Bird:Quad)(kind,rig,S);b.group=rig.group;return b}
export const KINDS=Object.keys(SPEC);
