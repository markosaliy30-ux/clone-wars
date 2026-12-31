// Standing, moving, dodging and being hurt.
import {clip,fist,relax,open,soft,flat,REST} from './kit.js';
// loose fighting stance: left side leads, weight low, fists relaxed in front of the belly
export const STANCE={...REST,hips:[0,-.055,-.02],pel:[2,-20,0],sp:[7,-6,0],hd:[2,0,0],
 al:[.02,-.33,.27],ar:[.05,-.36,.2],el:[.5,-.5,-1],er:[.5,-.5,-1],tl:[25,8,0],tr:[25,8,0],gl:[.8,.85,.9,.9,.6,0],gr:[.8,.85,.9,.9,.6,0],
 fl:[.03,0,.17,8,0],fr:[.06,0,-.2,32,10],kl:6,kr:4};
// what everybody does between moves: easier than STANCE, feet under the shoulders, knees soft and over the toes
export const READY={...STANCE,hips:[0,-.022,0],pel:[1,-13,0],sp:[4,-5,0],hd:[1,0,0],al:[.03,-.39,.22],ar:[.05,-.42,.15],fl:[-.02,0,.095,8,0],fr:[-.01,0,-.115,20,5],kl:0,kr:-6};
// Walk, run and sprint: the ball of the foot travels back at exactly `speed` while it is down, then swings through.
function gait({speed,dur,down,front,lift,heel,kick,strike=-14,wide=0,bob,sink,lean,yaw,tilt,arm,over={}}){const L=speed*dur*down,N=24,foot=ph=>{ // ph 0 = touch down
  ph=((ph%1)+1)%1;if(ph<down){const u=ph/down,off=Math.max(0,(u-.55)/.45);return[0,front-L*u,(u<.25?strike*(1-u/.25):0)+heel*off*off*(3-2*off)]}
  const u=(ph-down)/(1-down),a=front-L,b=front,m=L/down*(1-down),h=u*u*(3-2*u)+0*m; // leaves and lands at ground speed
  const z=((2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*-m*.55+(3*u*u-2*u**3)*b+(u**3-u*u)*-m*.35);
  const y=lift*Math.sin(Math.PI*Math.min(1,u**.72))**1.1;return[y,z,u<.35?heel+(kick-heel)*Math.sin(u/.35*Math.PI/2):kick+(strike-kick)*(1-(1-(u-.35)/.65)**2)]};
 const keys=[];for(let i=0;i<=N;i++){const ph=i/N,A=2*Math.PI*ph,p={...REST,...over};
  const l=foot(ph+down/2),r=foot(ph+.5+down/2); // ph 0: left foot under the body, half way through its step
  p.fl=[-wide,l[0],l[1],0,l[2]];p.fr=[-wide,r[0],r[1],0,r[2]];const s=Math.sin(A+.25),S=(q)=>Math.sin(A+q); // s>0: right leg swings through to the front
  p.hips=[Math.cos(A)*wide*.55,-sink-bob*Math.cos(2*A+(bob<0?0:.35)),0];p.pel=[lean*.35,yaw*Math.sin(A)*.55,Math.cos(A)*-tilt];p.sp=[lean*.65,-yaw*1.35*S(-.15),Math.cos(A)*tilt*.8];p.hd=[lean*.15,0,0];
  // arms swing against the legs, the elbow closes in front and opens behind
  const a=(q)=>{const w=q>0?q:0,b=q<0?-q:0;return arm(q,w,b)};p.al=a(S(-.1));p.ar=a(-S(-.1));
  keys.push([ph*dur,p])}
 const c=clip({dur,loop:true,keys});c.speed=speed;return c}
const curl=[.62,.68,.72,.75,.5,0];
export const MOVE={
 // breathing, a slow shift of weight from foot to foot, the fists drift a beat behind the chest
 stand:clip({dur:3.2,loop:true,base:READY,fx:(c,t)=>{const a=t/3.2*2*Math.PI,b=Math.sin(2*a),b2=Math.sin(2*a-.7),w=Math.sin(a);c.hips[0]+=.022*w;c.hips[1]+=-.008+.009*b-.006*w*w;c.hips[2]+=.012*Math.cos(a);c.pel[1]+=2.2*w;c.pel[2]+=-1.2*w;c.sp[0]+=-1.8*b;c.sp[2]+=1.6*w;c.cl[0]+=2.4*b;c.cr[0]+=2.4*b;c.hd[0]+=1.2*b2;c.hd[1]+=2*Math.sin(a-.8);
   for(const k of'lr'){const q=Math.sin(2*a-.7-(k==='l'?0:.5));c['a'+k][1]+=.03*q;c['a'+k][2]+=.025*Math.cos(a+(k==='l'?0:1.2))}},keys:[[0,{}],[3.2,{}]]}),
 walk:gait({speed:1.7,dur:1,down:.6,front:.44,lift:.075,heel:48,kick:40,strike:-20,wide:.05,bob:-.018,sink:.04,lean:5,yaw:9,tilt:3,over:{gl:curl,gr:curl,tl:[15,5,0],tr:[15,5,0],el:[.3,-.3,-1],er:[.3,-.3,-1]},arm:(q,w,b)=>[.05-.03*w,-.5+.05*w,.06+.24*w-.2*b]}),
 run:gait({speed:5.2,dur:.6,down:.27,front:.36,lift:.34,heel:55,kick:78,strike:-6,wide:.08,bob:.03,sink:.075,lean:15,yaw:16,tilt:4,over:{gl:curl,gr:curl,tl:[20,5,0],tr:[20,5,0],el:[.35,-.6,-1],er:[.35,-.6,-1]},arm:(q,w,b)=>[.07-.12*w,-.29+.12*w-.05*b,.13+.2*w-.33*b]}),
 sprint:gait({speed:8,dur:.5,down:.215,front:.36,lift:.46,heel:60,kick:95,strike:8,wide:.09,bob:.035,sink:.09,lean:27,yaw:22,tilt:5,over:{gl:flat,gr:flat,tl:[0,0,0],tr:[0,0,0],el:[.25,-.5,-1],er:[.25,-.5,-1]},arm:(q,w,b)=>[.08-.13*w,-.27+.24*w-.06*b,.08+.26*w-.4*b]}),
 // push off the left leg, right knee drives up, arms throw the body upwards
 jump:clip({dur:.5,base:STANCE,end:'stay',ground:false,keys:[
  [0,{hips:[0,-.2,0],pel:[14,-8,0],sp:[16,0,0],al:[.16,-.4,-.28],ar:[.16,-.4,-.28],xl:.5,xr:.5,jl:[55,4,85,10],jr:[55,4,85,10]}],
  [.1,{hips:[0,.03,0],pel:[-4,0,0],sp:[-8,0,0],al:[.24,.1,.38],ar:[.26,.16,.36],el:[1,-.3,-.3],er:[1,-.3,-.3],xl:1,xr:1,jl:[-14,3,8,55],jr:[88,3,95,30],hd:[-10,0,0]},'out'],
  [.26,{hips:[0,.03,0],pel:[4,0,0],sp:[4,0,0],al:[.4,.12,.16],ar:[.4,.16,.12],jl:[-4,5,45,45],jr:[80,5,100,30]}],
  [.5,{pel:[6,-6,0],sp:[8,0,0],al:[.36,.2,.2],ar:[.42,-.2,-.08],gl:open,gr:open,jl:[12,8,62,30],jr:[55,8,72,20],hd:[8,0,0]}]]}),
 fall:clip({dur:.8,loop:true,ground:false,base:{...STANCE,xl:1,xr:1,pel:[6,-6,0],sp:[8,0,0],al:[.36,.2,.2],ar:[.42,-.2,-.08],el:[1,-.5,-.5],er:[1,-.5,-.5],gl:open,gr:open,jl:[12,8,62,30],jr:[55,8,72,20],hd:[12,0,0]},
  fx:(c,t)=>{const a=t/.8*2*Math.PI;c.al[1]+=.09*Math.sin(a);c.ar[1]+=.09*Math.sin(a+1);c.jl[0]+=6*Math.sin(a);c.jr[0]-=6*Math.sin(a+.5);c.jl[2]+=7*Math.cos(a);c.sp[2]+=2*Math.sin(a)},keys:[[0,{}],[.8,{}]]}),
 // three-point landing squash, then up
 land:clip({dur:.4,base:STANCE,keys:[[0,{hips:[0,-.08,0],sp:[8,0,0],al:[.36,.2,.2],ar:[.42,-.2,-.08],fl:[.08,0,.12,12,14],fr:[.1,0,-.1,20,16]}],[.09,{hips:[0,-.4,-.03],pel:[20,-6,0],sp:[26,0,0],hd:[8,0,0],al:[.22,-.42,.2],ar:[.26,-.4,.02],fl:[.08,0,.12,14,0],fr:[.1,0,-.1,24,14]},'out'],[.17,{hips:[0,-.36,-.03],pel:[18,-8,0],sp:[24,0,0]}],[.4,{}]]}),
 // shoulder roll: dive over the right shoulder, ball up, come out running
 dodge:clip({dur:.5,fps:60,roll:[0,.4],base:STANCE,ground:false,keys:[
  [0,{hips:[0,-.16,.04],pel:[18,-4,0],sp:[22,0,0],gl:soft,gr:soft}],
  [.1,{hips:[-.02,-.42,.06],pel:[78,-14,-12],sp:[52,-12,0],hd:[38,0,0],hf:1,al:[-.02,-.42,.3],ar:[-.06,-.34,.3],el:[1,.2,-.4],er:[1,.2,-.4],gl:fist,gr:fist,xl:.7,xr:1,jl:[62,4,40,40],jr:[58,6,70,40]}],
  [.18,{hips:[-.03,-.52,.03],pel:[150,-16,-20],sp:[74,-10,0],hd:[48,0,0],al:[-.04,-.33,.17],ar:[-.12,-.18,.26],xl:1,jl:[104,6,112,35],jr:[118,8,132,35]}],
  [.27,{hips:[0,-.76,0],pel:[232,-10,-12],sp:[76,0,0],hd:[46,0,0],al:[.02,-.1,.3],ar:[.02,-.06,.29],jl:[122,8,140,20],jr:[112,10,138,20]}],
  [.36,{hips:[0,-.62,-.02],pel:[318,-6,-3],sp:[62,0,0],hd:[20,0,0],hf:.5,al:[.06,-.1,.42],ar:[.1,-.2,.34],xl:.6,xr:.7,jl:[100,8,118,0],jr:[78,10,130,20],fl:[.03,.02,.2,8,0]}],
  [.42,{hips:[0,-.4,0],pel:[352,-14,0],sp:[40,0,0],hf:0,hd:[4,0,0],xl:0,xr:0,fl:[.03,0,.2,8,0]}],
  [.5,{hips:[0,-.13,0],pel:[362,-20,0],sp:[16,-6,0]}]]}),
 // -- being hurt --
 hit:clip({dur:.35,base:STANCE,fps:60,keys:[[.067,{hips:[.02,-.1,-.1],pel:[-8,-4,4],sp:[-20,22,-8],hd:[-20,26,-10],al:[.18,-.26,.3],ar:[.24,-.2,.24],fr:[.06,0,-.28,32,4]},'snap'],[.14,{hips:[.01,-.12,-.1],sp:[8,14,-4],hd:[8,14,-6],al:[.12,-.3,.26],ar:[.16,-.3,.22]}],[.35,{}]]}),
 // big knock: thrown back, arms fly, three stumbling steps to catch the balance
 stagger:clip({dur:.9,base:STANCE,keys:[[.07,{hips:[0,-.06,-.18],pel:[-14,-6,4],sp:[-30,24,-8],hd:[-30,20,-8],al:[.36,.1,.3],ar:[.42,.14,.2],gl:open,gr:open},'snap'],
  [.2,{hips:[.05,-.1,-.24],pel:[-6,10,3],sp:[-14,10,-6],hd:[-6,4,0],al:[.46,-.08,.12],ar:[.44,.02,-.04],fl:[.05,.1,-.12,10,20],fr:[.1,0,-.3,36,0]}],[.32,{hips:[.03,-.16,-.2],pel:[10,18,-3],sp:[24,2,6],hd:[14,0,0],fl:[.08,0,-.34,14,0],al:[.34,-.3,.2],ar:[.4,-.24,.1]}],
  [.46,{hips:[-.03,-.2,-.12],pel:[16,-4,-3],sp:[34,-6,-4],hd:[20,-4,0],fl:[.06,.05,0,10,10],fr:[.1,0,-.26,36,4],al:[.18,-.44,.24],ar:[.22,-.42,.18]}],[.58,{hips:[0,-.17,-.04],fl:[.03,0,.17,8,0],gl:soft,gr:soft}],[.9,{}]]}),
 // legs give way, right knee hits the ground, one fist props the body up; stays there
 down:clip({dur:.9,base:STANCE,end:'stay',keys:[[.1,{hips:[0,-.1,-.05],pel:[-4,-10,0],sp:[-12,10,-6],hd:[-22,8,-8],al:[.2,-.36,.26],ar:[.26,-.34,.16]},'out'],
  [.4,{hips:[0,-.5,.02],pel:[8,-14,0],sp:[26,0,4],hd:[24,0,4],fl:[.05,0,.34,10,0],fr:[.03,0,-.42,6,72],kr:-4,al:[.02,-.4,.3],ar:[.2,-.48,.1]},'in'],[.48,{hips:[0,-.535,.03],pel:[14,-14,0],sp:[46,0,4],hd:[46,0,6],hl:[.17,.62,.34],hr:[.3,.1,.3],el:[1,.3,-.4],er:[1,.1,-.5],gl:soft,gr:fist}],
  [.62,{hips:[0,-.515,.02],pel:[12,-14,0],sp:[38,0,5],hd:[34,0,6],hl:[.17,.62,.34],hr:[.3,.1,.3]}],[.9,{hips:[0,-.525,.03],pel:[13,-14,0],sp:[42,0,5],hd:[42,0,8],hl:[.17,.62,.34],hr:[.3,.1,.3]}]]}),
 rise:clip({dur:.8,base:STANCE,keys:[[0,{hips:[0,-.525,.03],pel:[13,-14,0],sp:[42,0,5],hd:[42,0,8],fl:[.05,0,.34,10,0],fr:[.03,0,-.42,6,72],kr:-4,hl:[.17,.62,.34],hr:[.3,.1,.3],el:[1,.3,-.4],er:[1,.1,-.5],gl:soft,gr:fist}],
  [.16,{hips:[0,-.53,.07],sp:[46,0,4],hd:[14,0,4],hl:[.17,.62,.34],hr:[.3,.1,.32]}],[.42,{hips:[0,-.26,.12],pel:[16,-10,0],sp:[30,0,0],hd:[2,0,0],fl:[.05,0,.34,10,0],fr:[.05,0,-.4,14,50],kr:0,hl:[.2,.74,.34],ar:[.12,-.46,.1]},'io'],[.58,{hips:[0,-.09,.05],fr:[.06,.06,-.3,28,30],sp:[4,-6,0],hd:[-4,0,0],al:[.12,-.42,.16],ar:[.12,-.44,.1],el:[.5,-.5,-1],er:[.5,-.5,-1]}],[.66,{fl:[.04,.03,.24,8,-4],fr:[.06,0,-.2,32,10]}],[.8,{}]]}),
};
