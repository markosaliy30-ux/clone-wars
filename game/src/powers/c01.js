// Ceecee, the mimic. Mirrors and other people's colours: she borrows a teammate's powers, leaves mirror images behind, shares every boost, and throws everyone's powers as one.
import * as T from 'three';import {BANK} from '../sfx.js';import {Animator} from '../anim/animator.js';import {makeBody,loadModel} from '../models.js';import {CAST} from '../cast.js';import {direct,slow} from '../cine.js';import {card} from './m03_cine.js';
import {pose,Ghost,warmGhost} from './c02_ghost.js';import {clock} from './c02_clock.js';import {stream,swirl,shards,pane,orb,PINK,PALE} from './c01_fx.js';
const V=T.Vector3,UP=new V(0,1,0),out3=x=>1-(1-x)**3,out5=x=>1-(1-x)**5,io=x=>x*x*(3-2*x),clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),TAU=Math.PI*2;
const gl=(s,L,g=.16,d=.28,step=.045,type='triangle')=>L.forEach((f,i)=>s.tone({f,d,g,type,at:i*step}));
BANK.m_wand=s=>{s.noise({d:.13,f:1500,to:5200,q:1.6,g:.2});gl(s,[1760,2349],.07,.12,.03)};
BANK.m_hit=s=>{s.tone({f:240,to:70,d:.12,g:.55});s.noise({d:.05,f:3200,to:1200,g:.35});gl(s,[1568,2093,2637],.07,.16,.02)};
BANK.m_glass=s=>{s.tone({f:140,to:36,d:.3,g:.9});s.noise({d:.35,f:6500,to:2400,q:.8,g:.55});for(let i=0;i<14;i++)s.tone({f:2100+((i*677)%2600),d:.10+i*.012,g:.07,type:'triangle',at:.01+i*.021})};
BANK.m_ting=s=>gl(s,[2637,3951],.14,.5,.0,'sine');
BANK.m_reach=s=>{s.noise({d:.28,f:300,to:2600,q:2,g:.25});s.tone({f:200,to:620,d:.26,g:.2,type:'triangle'})};
BANK.m_steal=s=>{s.tone({f:110,to:36,d:.3,g:.8});s.noise({d:.45,f:3600,to:300,q:1.4,g:.4});gl(s,[1175,988,784,587],.12,.2,.05)};
BANK.m_got=s=>{s.tone({f:90,to:180,d:.4,g:.6});gl(s,[523,659,784,1047,1319],.15,.34,.045)};
BANK.m_back=s=>{gl(s,[1319,1047,784,523],.12,.26,.05);s.noise({d:.3,f:2400,to:500,g:.16})};
BANK.m_poof=s=>{s.noise({d:.3,f:900,to:4200,q:.8,g:.3});gl(s,[2093,2637,3136,3951],.08,.3,.035)};
BANK.m_share=s=>{gl(s,[523,659,784,988,1175],.15,.5,.05);s.noise({d:.4,f:1500,to:4500,q:2,g:.1})};
BANK.m_over=s=>{s.tone({f:60,to:260,d:.75,g:.6,type:'sawtooth'});s.noise({d:.75,f:200,to:5200,q:1.5,g:.45});for(let i=0;i<10;i++)s.tone({f:700+i*160,to:500,d:.03,g:.14,type:'square',at:i*.07})};
BANK.m_note=s=>{s.tone({f:392,d:.9,g:.2,type:'triangle'});s.tone({f:784,d:.7,g:.1});s.noise({d:.4,f:900,to:3000,q:2,g:.12})};
BANK.m_rise=s=>{s.tone({f:55,to:330,d:1.7,g:.5,type:'triangle'});s.tone({f:82,to:495,d:1.7,g:.3,type:'triangle'});s.noise({d:1.7,f:200,to:4200,q:1.6,g:.3})};
BANK.m_burst=s=>{s.tone({f:120,to:18,d:1.5,g:1});s.noise({d:1.2,f:4200,to:60,q:.6,g:.9});gl(s,[523,659,784,988,1175,1568],.14,.9,.02)};
const LOAN=9,DOUBLE=7,DECOY=4.5,GLASS=3,MEM=new WeakMap; // MEM survives while her own kit is put away
const mem=p=>{let m=MEM.get(p);if(!m)MEM.set(p,m={last:null,loan:null});return m};
const noSteal=q=>q.char==='m05'||q.kitOf==='m05'||!!q.kit?.noSteal; // Marko: it would tear her apart
let warm=false;const prepare=g=>{if(warm)return;warm=true;const o=new T.Group,f=g.fx;o.add(stream(f,PINK),swirl(f,PINK),shards(f,PINK),pane(f),orb(f,[PINK]));g.gfx.R.compile(o,g.gfx.cam,g.scene)};
const abilities={
  light:{name:'Magic swats',short:'Swat',cd:0,desc:'Quick magical swats. Every third one is copied by a mirror hand from the other side.'},
  heavy:{name:'Mirror blast',short:'Mirror',cd:5,desc:'Holds up a mirror and shatters it forward. If an attack hits the mirror first, the blast is twice as strong.'},
  q:{name:'Borrow',short:'Borrow',cd:14,desc:'Aim at a teammate and take their powers for nine seconds, stronger than they have them. They get weaker meanwhile, but their ultimate charges by a quarter. Never the same person twice in a row, and never Marko.'},
  e:{name:'Mirror image',short:'Decoy',cd:13,desc:'Leaves a copy of herself for enemies to hit and turns to glass, so they lose sight of her. The copy bursts when it is attacked or its time is up.'},
  r:{name:'Double act',short:'Share',cd:15,desc:'Everyone near her hits harder and takes less damage, and everyone gets a copy of every boost anyone has.'},
  ult:{name:'All together now',short:'All together',desc:'Everyone\'s colours stream into her and she throws all their powers at once. The more teammates standing, the bigger. Nobody gets weaker, and Marko\'s power stays with Marko.'}};
const Kit={abilities,create};export default Kit;
function create(k){
 const{p,g}=k,fx=g.fx,M=mem(p);prepare(g);warmGhost(p);let n=0,glass=null,decoys=[],mirror=0,mood=null,block=false;
 const isMe=()=>p.id===g.net.id,say=t=>isMe()&&g.say(t),power=x=>{if(p.aura)p.aura.power=x};
 const near=(t,r=3.8)=>t&&t.enemy&&!t.dead&&t.pos.distanceTo(p.pos)-t.radius<r?t:null;
 const close=(c,t,dur,gapTo=.85)=>{const d=t.pos.clone().sub(p.pos).setY(0),gap=d.length()-t.solid-gapTo;if(gap>.05)c.dash(gap,dur,d)};
 const bm=new T.Matrix4,tilt=(f,roll)=>{const d=f.clone().setY(0).normalize(),z=new V(0,.62,0).addScaledVector(d,-.78).applyAxisAngle(d,roll),x=d.addScaledVector(z,-d.dot(z)).normalize();return new T.Quaternion().setFromRotationMatrix(bm.makeBasis(x,new V().crossVectors(z,x),z))};
 const sparkle=(at,n=8,o={})=>fx.burst(at,{n,color:PINK,color2:PALE,speed:2.4,gravity:-1.5,life:.7,size:.035,jitter:.15,...o});
 const shatter=(at,face,o={},dur=.7)=>{const m=shards(fx,o.color||PINK,o);m.position.copy(at);m.rotation.y=face;m.scale.setScalar(o.size||1);fx.add(m,dur,l=>{m.u.life.value=l});return m};
 // Light flowing between two moving points. lit: how the lit part travels over its life
 const flow=(from,to,color,dur,o={})=>{const m=stream(fx,color,o);fx.add(m,dur,l=>{m.u.a.value.copy(from());m.u.b.value.copy(to());m.u.hi.value=out3(clamp(l*(o.quick||2.2)));m.u.lo.value=io(clamp((l-(o.stay||.5))/(1-(o.stay||.5))));m.u.op.value=(o.op||1)*(1-clamp((l-.85)/.15))});return m};
 const turnTo=q=>{const d=q.pos.clone().sub(p.pos);if(d.x*d.x+d.z*d.z>.01)p.yaw=p.face=Math.atan2(d.x,d.z)};

 // ---- borrowing -----------------------------------------------------------
 // Who she is pointing at: exactly under the crosshair, or else the one nearest to it
 const pick=a=>{if(a.ally)return a.ally;const L=g.allies(p,{r:32});if(!L.length)return null;if(!isMe())return L.filter(q=>!noSteal(q)&&q.id!==M.last).sort((x,y)=>x.pos.distanceTo(p.pos)-y.pos.distanceTo(p.pos))[0]||null;
  const o=g.gfx.cam.position,d=new V(0,0,-1).applyQuaternion(g.gfx.cam.quaternion);let b=.82,w=null;for(const q of L){const v=q.chest.sub(o).normalize().dot(d);if(v>b){b=v;w=q}}return w};
 const unlock=L=>{const q=L.to,o=L.lock;if(!o||q.kit!==o.kit)return;for(const f of['can','hud'])if(o[f])q.kit[f]=o[f];else delete q.kit[f];L.lock=null};
 // The other one keeps their basic attacks and their ultimate; Q, E and R are with Ceecee for now
 const lock=L=>{const q=L.to,K=q.kit;if(!K)return;L.lock={kit:K,can:K.can,hud:K.hud};const c=K.can,h=K.hud;K.can=s=>s==='q'||s==='e'||s==='r'?false:!c||c.call(K,s)!==false;K.hud=()=>`${p.name} has your powers: ${Math.max(0,Math.ceil(L.left))} s`+(h?'  '+(h.call(K)||''):'')};
 // Ends a loan however it ended. Runs once, on every computer.
 const settle=L=>{if(L.done)return false;L.done=true;M.loan=null;unlock(L);p.buffs.delete('borrow');L.to.buffs.delete('stolen');p.color=p.def.color;return true};
 const give=L=>{if(M.loan!==L||!settle(L))return;const inAct=p.state==='act';if(inAct){p.cancel();p.anim?.stop(.15)}p.setKit(p.char);
  // whatever the borrowed powers changed about her is put back, even if they forgot
  if(p.look)p.wear(null);if(p.hideBody)p.hide(false);p.fly=false;p.ghost=false;if(p.aura){p.aura.power=0;p.aura.color(p.def.color)}
  const gone=g.clock-L.at;for(const s in L.cd)p.cd[s]=Math.max(0,(L.cd[s]||0)-gone);
  L.sw.end=.35;const q=L.to;g.sound('m_back',p.pos);sparkle(p.chest,14);fx.ring(p.pos,{color:L.color,from:1.4,to:.3,dur:.3});if(!q.gone&&g.players.includes(q)){flow(()=>p.chest,()=>q.chest,L.color,.55);k.at(.32,()=>{if(q.gone)return;fx.ring(q.pos,{color:L.color,to:1.8});fx.flash(q.chest,{color:L.color,size:1.4});if(q.id===g.net.id)g.say('Your powers are back')})}};
 const wearKit=L=>{const K0=CAST[L.char];p.setKit(L.char);p.color=L.color;const K=p.kit,own=Object.assign({},K);
  p.abilities={...p.abilities,ult:abilities.ult};
  K.prep={...own.prep,ult:prepUlt};K.can=s=>s==='ult'||!own.can||own.can.call(K,s)!==false;delete K.ultUp;
  K.ult=c=>{give(L);p.cast('ult',c.d)};                    // her own ultimate: everything borrowed goes back first
  K.on={...own.on,c01back(){give(L)}};
  K.hud=()=>{const i=own.hud?.call(K);return`${K0?.name||'Borrowed'}'s powers: ${Math.max(0,Math.ceil(L.left))} s${p.meter<100?' (F gives them back)':''}${i?'  '+i:''}`};
  K.end=()=>{own.end?.call(K);settle(L);L.sw.end=Math.min(L.sw.end??9,.2)}; // she left, or changed character
  let was=true;K.update=dt=>{own.update?.call(K,dt);if(L.done)return;L.left-=dt;
   if(p.aura){if(p.aura!==L.aura){L.aura=p.aura;p.aura.color(L.color)}if(p.aura.power<.55)p.aura.power=.55}
   if(L.clips.length&&p.anim){const c=L.clips.shift();if(p.anim.has(c))p.anim.clip(c)}
   if(!p.mine){if(L.left<-3)give(L);return}
   const f=isMe()&&g.input.down('ult'),press=f&&!was;was=f; // F gives them back early, unless her ultimate is ready (then it does both)
   const busy=p.state==='act'&&L.left>-1.2;if(p.state==='down'||!g.players.includes(L.to)||(L.left<=0&&!busy)||(press&&p.meter<100&&LOAN-L.left>.5))k.emit('c01back',{})}};
 const begin=d=>{const to=g.find(d.who);if(!to||M.loan)return;hideGlass();const color=to.def.color,L=M.loan={to,char:d.char,color,left:LOAN,at:g.clock,cd:{...p.cd},sw:{},clips:[]};M.last=to.id;
  g.charge(p,to,25);const a=p.def,b=to.def; // one and a half times everything they are, so their numbers count, not hers
  g.buff(p,p,{id:'borrow',dur:LOAN,dmg:+(1.5*b.dmg/a.dmg).toFixed(3),speed:+(1.5*b.speed/a.speed).toFixed(3),take:+(a.hp/(1.5*b.hp)).toFixed(3),rate:1.5,cdr:1.5,jump:1.5,color,label:`You have ${to.name}'s powers`});
  g.buff(p,to,{id:'stolen',dur:LOAN,dmg:.5,speed:.5,rate:.5,cdr:.5,jump:.5,take:2,color:PINK,label:`${p.name} borrowed your powers for ${LOAN} seconds`});
  lock(L);wearKit(L);L.clips=[...(p.kit.clips||[])];for(const id of p.kit.bodies||[])loadModel(id,p.quality||'low').catch(()=>{});
  const m=swirl(fx,color),C=m.u.col.value,dim=1-.45*(C.r*.3+C.g*.59+C.b*.11);let puff=0,e=1;fx.add(m,60,(l,dt,o)=>{const t=l*60;m.position.copy(p.pos);m.position.y+=.05;if(L.sw.end!=null){L.sw.end-=dt;e=clamp(L.sw.end/.35)}m.u.op.value=dim*clamp(t/.2)*e*(1-.38*clamp((t-.8)/.6))*(L.left<2&&L.sw.end==null?.65+.35*Math.sin(L.left*14):1);m.u.hot.value=Math.max(0,1-t*2.5);m.u.r.value=.62+.7*(1-out5(clamp(t/.4)))+.5*(1-e);if((puff-=dt)<0&&L.sw.end==null){puff=.16;fx.burst(p.pos.clone().setY(p.pos.y+.2+Math.random()*1.3),{n:1,color,color2:PALE,speed:.7,gravity:.8,life:.9,size:.032,jitter:.45})}if(L.sw.end!=null&&L.sw.end<=0)L.sw.k.kill()});L.sw.k=fx.live[fx.live.length-1];
  power(2);k.at(.5,()=>{if(M.loan===L)power(.55)});g.sound('m_got',p.pos);fx.ring(p.pos,{color,to:3.4,dur:.45});fx.flash(p.chest,{color,size:2.2,dur:.18});fx.burst(p.chest,{n:26,color,color2:PALE,speed:6,gravity:-2,life:.6,size:.045});fx.shake(.25,p.pos);if(isMe())fx.hitstop(.06)};

 // ---- mirror image --------------------------------------------------------
 const hideGlass=()=>{if(!glass)return;const G=glass;glass=null;G.kill?.();p.hide(false);p.buffs.delete('hidden');sparkle(p.chest,16,{jitter:.4});fx.flash(p.chest,{color:PINK,size:1.3,dur:.14})};
 const goGlass=()=>{if(!p.body)return;const ps=pose(p);if(!ps)return;p.hide(true);const G=glass=new Ghost(fx,ps,PINK,{solid:.2,mirror:.4});G.show(GLASS+.2,(l,dt,o)=>{const t=l*(GLASS+.2);o.u.op.value=.75;o.u.hot.value=Math.max(0,.6-t*3);if(glass===G&&(t>=GLASS||!p.up))hideGlass()})};
 const pop=(D,hit)=>{if(D.dead)return;D.dead=true;decoys=decoys.filter(x=>x!==D);D.kill();const at=D.at.clone().setY(D.at.y+1);shatter(at,D.face,{push:2.2,wide:3.2,tall:2,size:.62},.85);shatter(at,D.face+2,{push:2.4,wide:2.6,tall:2,size:.55},.75);g.impact(at,{color:PINK,power:2.2,sound:'m_glass'});fx.ring(D.at,{color:PINK,to:3.6,dur:.4});sparkle(at,30,{speed:7});g.sphere(p,at,3,{dmg:52,push:7,launch:3,stun:.6})};
 // the copy's body is made while loading and used again each time
 const spare=()=>{const who=p.look||p.char,q=p.quality;if(!q)return null;const id=who+'/'+q,S=M.spare;if(S?.id===id)return S.b?S:null;const N=M.spare={id,who,b:null};makeBody(who,q).then(b=>{N.b=b;N.an=new Animator(who,b);N.an.clip('taunt_grin')}).catch(()=>{if(M.spare===N)M.spare=null});return null};
 const decoy=(at,face,id)=>{const D={at:at.clone(),face,id,t:0,dead:false,kill(){}};decoys.push(D);const Z=spare();if(!Z)return;const{b,an,who}=Z,o=new T.Group;o.add(b.obj);o.position.copy(at);o.rotation.y=face;o.traverse(m=>{if(m.isMesh){m.renderOrder=3;m.userData.keep=true}}); // its materials belong to everybody
  an.stop(.01);an.play('taunt_grin',{fade:.01});g.scene.add(o);const ps={m:null};D.tick=dt=>an.update(dt,{speed:0,air:false});D.kill=()=>g.scene.remove(o);
  // a thin sheet of mirror light runs over it, so friends can tell it apart
  const s=pose({root:o,body:b,look:null,char:who,pos:at,face});if(s){const G=new Ghost(fx,s,PINK,{mirror:.25,solid:0});G.mesh.scale.setScalar(1.012);G.show(DECOY+1,(l,dt,q)=>{if(D.dead){q.kill();return}pose({root:o,body:b,look:null,char:who,pos:at,face},s.m);q.set(s);q.u.op.value=.34+.12*Math.sin(D.t*5)+Math.max(0,1-D.t*4)})}};

 // ---- the ultimate --------------------------------------------------------
 // One small signature for each friend's normal powers, all in the same blast
 // Her own screen. One target object that is moved from friend to friend, so every portrait is measured from the right person.
 const scene=(who,{P0,PT,G2,gap,high})=>{if(!isMe())return null;const T0={pos:p.pos,chest:p.chest,height:1},at=q=>()=>{T0.pos=q.pos;T0.chest=q.chest;T0.height=(q.height||1.8)/1.8},S=[{t:P0,from:{o:[1.55,.32,1.62],look:'face',fov:26,roll:-4},to:{o:[1.35,.12,1.60],fov:22,roll:3},ease:'out'}];
  who.forEach((q,i)=>{const e=i%2?-1:1,cq=Math.cos(q.face-p.face),sq=Math.sin(q.face-p.face),o=(a,b,h)=>[a*cq-b*sq,b*cq+a*sq,h];S.push({t:PT,on:'target',start:at(q),from:{on:'target',o:o(1.75,.75*e,1.45),look:[0,0,1.52],fov:36,roll:7*e},to:{o:o(1.45,.55*e,1.52),look:[0,0,1.56],fov:32,roll:4*e},ease:'out'})});
  const W=G2-.2-P0-who.length*PT;S.push({t:W,from:{o:[2.7,-1.7,.35],look:[0,0,2.0],fov:62,roll:6},to:{o:[2.1,1.3,.55],look:[0,0,2.25],fov:54,roll:-3},ease:'io'},{t:.2,from:{o:[1.9,.25,.85],look:[0,0,.98],fov:36},to:{fov:32},ease:'line'},
   // she is small, what she let go of is not
   {t:1.05,from:{o:[-2.7,-1.5,.42],look:[Math.min(gap*.55,7),0,1.6+Math.min(4,Math.max(0,high))*.45],fov:80,roll:-5},to:{o:[-4.3,-2.1,.7],fov:72,roll:0},ease:'out',hand:.5},
   {t:.95,from:{o:[2.5,.7,1.1],look:[0,0,1.45],fov:36},to:{o:[2.2,.35,1.35],fov:32},ease:'out',hand:.2});
  const d=direct(g,p,{target:T0,title:'All together now',shots:S});d.cut=()=>{if(d.t<G2+.1)d.end()};return d};
 const sig={
  m01:(a,f,c)=>{fx.slash(a,tilt(f,.6),{color:c,radius:3,arc:3,dur:.3,width:.3});fx.bolt(a.clone().setY(a.y+7),a,{color:c,width:.06,forks:1})},
  m02:(a,f,c)=>{for(let i=0;i<3;i++)k.at(i*.045,()=>fx.slash(a.clone().setY(a.y+(i-1)*.5),tilt(f,-.9+i*.25),{color:c,radius:3.2,arc:2.8,dur:.26,width:.22}))},
  m03:(a,f,c)=>{for(let i=0;i<2;i++)fx.bolt(a.clone().add(new V(i*2-1,9,i)),a,{color:c,width:.08,forks:1})},
  m04:(a,f,c)=>{fx.beam(p.chest,a,{color:c,width:.22,dur:.35});fx.beam(a.clone().setY(a.y+14),a,{color:c,width:.3,dur:.4})},
  c02:(a,f,c)=>{const m=clock(fx,{color:c,size:2.6});fx.add(m,.6,l=>{m.position.copy(a);m.quaternion.copy(g.gfx.cam.quaternion);m.scale.setScalar(1.6+2*out3(l));m.u.big.value=l*2;m.u.blur.value=1.5;m.u.op.value=1-l*l})},
  c03:(a,f,c)=>{for(let i=0;i<5;i++)k.at(i*.03,()=>{const q=i*1.257;fx.beam(a.clone().add(new V(Math.sin(q)*7,2+i%2*2,Math.cos(q)*7)),a,{color:c,width:.035,dur:.16});g.sound('punch',a)})},
  c04:(a,f,c)=>{fx.ring(a,{color:c,from:5,to:.4,dur:.3,up:f});fx.burst(a,{n:16,color:'#6a625b',speed:9,size:.12,gravity:-14,life:1,bright:.8})},
  c06:(a,f,c)=>{for(let i=0;i<4;i++)fx.slash(a.clone().add(new V(0,(i-1.5)*.42,0)),tilt(f,1.1),{color:c,radius:2.8,arc:2.2,dur:.28,width:.10})},
  c07:(a,f,c)=>{fx.flash(a,{color:c,size:6,dur:.25});fx.beam(a.clone().setY(0),a.clone().setY(a.y+18),{color:c,width:.7,dur:.4,opacity:.6})},
  c08:(a,f,c)=>{fx.burst(a,{n:34,color:'#ffcf3a',color2:'#fff',speed:10,size:.07,gravity:-14,life:1.1});fx.pop(a.clone().setY(a.y+1.4),'777',{color:'#ffcf3a',size:34,dur:.8})},
  c09:(a,f,c)=>{for(let i=0;i<2;i++)fx.ring(a.clone().addScaledVector(f,-i*.7),{color:c,to:5.5-i,dur:.4,up:f});g.sound('heavy',a)}};
 const prepUlt=()=>({ids:g.allies(p).filter(q=>!noSteal(q)).map(q=>q.id)});
 let film=null;

 return{clips:['steal','wand_l','wand_r','cast_push','cast_up','snap','gather','burst_all','charge','taunt_grin'],zoom:1,
  prep:{
   q(a){if(M.loan)return false;const to=pick(a);if(!to){say(g.allies(p).length?'Aim at a teammate to borrow their powers':'There is nobody to borrow from');return false}if(noSteal(to))return{who:to.id,no:1};if(to.id===M.last){say(`Not ${to.name} twice in a row. Borrow from somebody else first`);return false}return{who:to.id,ch:to.char}},
   r(){const L=[p,...g.allies(p,{r:16})],B=[];for(const q of L)for(const b of q.buffs.values()){if(['borrow','stolen','steady','hidden','double'].includes(b.id)||b.id.startsWith('copy_')||b.left<1||b.root||b.still||b.silence)continue;const o={};if(b.dmg>1)o.dmg=Math.min(1.5,b.dmg);if(b.speed>1)o.speed=Math.min(1.4,b.speed);if(b.rate>1)o.rate=Math.min(1.5,b.rate);if(b.take<1)o.take=Math.max(.6,b.take);if(b.cdr>1)o.cdr=Math.min(1.5,b.cdr);if(Object.keys(o).length)B.push({from:q.id,id:b.id==='haste'?'haste':'copy_'+b.id,src:b.id,dur:+Math.min(b.left,DOUBLE).toFixed(1),...o})}return{B:B.slice(0,8),who:L.map(q=>q.id)}},
   ult:prepUlt},

  light(c){const i=n++%2,third=n%3===0,s=i?'r':'l',t=near(c.target);c.play('wand_'+s,{chain:.25,move:.2});g.sound('m_wand',p.pos,{rate:i?1.1:1});if(t)close(c,t,.1);else c.dash(.5,.1);
   c.at(.07,()=>{const f=p.forward;fx.slash(p.chest.addScaledVector(f,.15),tilt(f,i?-1:1),{color:PINK,radius:1.4,arc:2.8,dur:.22,width:.42});fx.burst(p.bone('hand_'+s),{n:5,color:PINK,color2:PALE,speed:2,dir:f,gravity:-1,life:.5,size:.03})});
   c.at(.117,()=>{const f=p.forward,at=p.bone('hand_'+s).addScaledVector(f,.4),H=g.sphere(p,at,1.15,{dmg:12,push:2.5});for(const h of H){g.impact(h.point,{color:PINK,power:.9,dir:f,sound:'m_hit'});fx.flash(h.point,{color:PALE,size:.9,dur:.2});sparkle(h.point,7)}
    if(third){const r=new V(f.z,0,-f.x).multiplyScalar(i?1:-1);k.at(.09,()=>{const b=p.chest.addScaledVector(f,1.1).addScaledVector(r,-.4);g.sound('m_ting',b);fx.slash(p.chest.addScaledVector(f,.3),tilt(f,i?1.1:-1.1),{color:PALE,radius:1.65,arc:3,dur:.26,width:.3});const m=pane(fx);fx.add(m,.3,l=>{m.position.copy(b).addScaledVector(r,-.7);m.rotation.y=p.face+(i?-1:1)*1.1;m.scale.setScalar(.45);m.u.show.value=out5(clamp(l*3));m.u.op.value=1-clamp((l-.5)/.5)});for(const h of g.sphere(p,b,1.45,{dmg:13,push:4,stun:.15})){g.impact(h.point,{color:PALE,power:1.3,dir:f,sound:'m_hit'});sparkle(h.point,10)}})}})},

  heavy(c){const f0=p.forward,m=pane(fx),t=near(c.target,5);c.play('cast_push',{chain:.46,move:.1});power(1);mirror=0;block=true;g.sound('m_ting',p.pos);if(t)close(c,t,.18,1.5);const hold=.233;
   fx.add(m,hold,l=>{const h=p.chest.addScaledVector(p.forward,.72);m.position.copy(h);m.rotation.y=p.face;m.scale.setScalar(.92);m.u.show.value=c.live?out5(clamp(l*2.2)):0;m.u.crack.value=clamp((l-.6)/.4)});
   c.at(hold,()=>{block=false;power(0);const f=p.forward,x=mirror?2:1,at=p.chest.addScaledVector(f,.75);shatter(at,p.face,{push:7.5*(x>1?1.25:1),wide:2.1,tall:1.35,size:.95,g:1.6},.75);fx.flash(at,{color:PALE,size:2.2*x**.5,dur:.16});fx.ring(at,{color:PINK,from:.3,to:2.6*x**.5,dur:.3,up:f});g.sound('m_glass',at);fx.shake(.3*x,at);fx.burst(at,{n:26*x,color:PINK,color2:PALE,speed:13,dir:f,spread:.4,gravity:-2,life:.6,size:.045});c.dash(-.6,.12);
    const once=new Set,hit=(d,r)=>{const b=p.chest.addScaledVector(f,d);for(const h of g.sphere(p,b,r,{dmg:36*x,push:8,launch:2,stun:.45,once,crit:x>1})){g.impact(h.point,{color:PINK,power:1.7*x**.5,dir:f,sound:'punch'});sparkle(h.point,14)}};hit(1.5,1.3);k.at(.05,()=>hit(3.4,1.6));k.at(.1,()=>hit(5.4,1.9))})},

  q(c){const to=g.find(c.d.who),bad=c.d.no;c.free=true;if(!to){c.end();return}turnTo(to);c.play('steal',{chain:bad?1.5:.72,lock:bad?1.6:.76});power(1.2);g.sound('m_reach',p.pos);const col=to.def.color,hand=()=>p.bone('hand_r');
   // a thread reaches out to them first
   flow(hand,()=>to.chest,PINK,.34,{quick:3.4,stay:.8,width:.07,bend:[0,.4,0]});
   c.at(.235,()=>{ // the fist closes: their light is pulled out of them
    g.sound('m_steal',to.pos);fx.flash(to.chest,{color:col,size:1.8,dur:.16});fx.ring(to.pos,{color:col,from:2,to:.4,dur:.3});fx.shake(.2,p.pos);if(isMe()||to.id===g.net.id)fx.hitstop(.05);
    for(let i=0;i<3;i++)flow(()=>to.chest.setY(to.pos.y+.6+i*.45),hand,col,.42+.05*i,{quick:3,stay:.35,width:.15,bend:[0,.5-.5*i,0],phase:i*2.1});
    const ps=pose(to);if(ps){const G=new Ghost(fx,ps,col,{solid:.05}),a=to.pos.clone(),f=to.face;G.show(.42,(l,dt,o)=>{const e=l*l*(2.2-1.2*l);o.at(a.clone().lerp(p.pos,Math.min(1,e)).setY(a.y+(p.pos.y-a.y)*e+Math.sin(e*3.14)*.5),f);o.mesh.scale.setScalar(1-.45*e);o.u.gone.value=clamp((l-.45)/.55);o.u.hot.value=.3*(1-l)})}});
   if(!bad){c.at(.6,()=>{if(p.mine&&to.up)k.emit('c01steal',{who:to.id,char:c.d.ch})});return}
   // Marko: far too much. She glows, shakes, and it throws her
   c.at(.55,()=>{p.anim?.play('charge',{loop:true,fade:.1});g.sound('m_over',p.pos);power(3);p.aura?.color('#8fd0ff');say('Too much power!');const m=swirl(fx,'#3fa2ff');fx.add(m,.8,l=>{m.position.copy(p.pos);m.u.op.value=c.live?1.4:0;m.u.r.value=1.1-.7*l;m.u.hot.value=l*2})});
   for(let i=0;i<9;i++)c.at(.6+i*.075,()=>{fx.shake(.12+i*.05,p.pos);const b=p.chest,a=c.rnd()*TAU,h=b.clone().add(new V(Math.sin(a)*.9,(c.rnd()-.4)*1.5,Math.cos(a)*.9));fx.bolt(b,h,{color:'#7cc4ff',width:.018,dur:.1,jag:.12,forks:0});fx.flash(b,{color:'#3fa2ff',size:1.2+i*.16,dur:.09});fx.burst(b,{n:4,color:'#7cc4ff',color2:'#fff',speed:5,life:.3,size:.035,gravity:0})});
   c.at(1.3,()=>{const at=p.chest,f=p.forward;power(0);p.aura?.color(p.def.color);p.anim?.stop(.05);g.impact(at,{color:'#3fa2ff',power:3,sound:'boom'});fx.ring(p.pos,{color:'#9fd6ff',to:8,dur:.55});fx.flash(at,{color:'#cfeaff',size:4,dur:.18});shatter(at,p.face,{color:'#7cc4ff',push:5,wide:4,tall:1.4,size:.8},.8);fx.shake(1,at);if(p.mine)p.cd.q=6;
    const h=Math.min(10,p.hp-1);p.iframes=0;p.dashV={v:f.clone().multiplyScalar(-15),t:.42,ease:true};if(h>0&&p.mine)k.at(0,()=>{if(!p.hurt(h,{from:p.pos.clone().add(f),push:9,stun:1.1}))p.push.copy(f).multiplyScalar(-9)})})},

  e(c){c.play('snap',{chain:.3,move:.9});c.free=true;c.at(.133,()=>{const at=p.pos.clone(),face=p.face;at.y=Math.max(at.y-3,g.col.ground(at.x,at.z,at.y+.3,.5));g.sound('m_poof',at);sparkle(p.chest,26,{speed:4,jitter:.4});fx.burst(at,{n:10,kind:'smoke',color:'#f3b6df',speed:1.4,size:.35,gravity:.4,life:.7,jitter:.4});fx.ring(at,{color:PINK,to:2.2});const m=pane(fx);fx.add(m,.4,l=>{m.position.copy(at).setY(at.y+1.05).addScaledVector(new V(Math.sin(face),0,Math.cos(face)),.3);m.rotation.y=face;m.scale.setScalar(.95);m.u.show.value=out5(clamp(l*3));m.u.op.value=1-clamp((l-.4)/.6)});
    hideGlass();for(const D of[...decoys])pop(D);decoy(at,face,c.d.s);goGlass();c.dash(2.4,.24,p.forward.negate()); // she slips out backwards
    g.buff(p,p,{id:'hidden',dur:GLASS,hidden:1,speed:1.3,label:'Enemies lost sight of you'});
    for(const e of g.foes(at,24))if(e.type==='giant')g.status(p,e,{id:'steer',dur:.1,at:at.toArray()})})},

  r(c){c.play('cast_up',{chain:.45,move:.6});c.free=true;power(1.6);g.sound('m_share',p.pos);sparkle(p.bone('hand_r'),10);c.at(.25,()=>{const h=p.bone('hand_r');power(0);fx.flash(h,{color:PALE,size:1.6,dur:.2});fx.ring(p.pos,{color:PINK,to:7,dur:.6});fx.shake(.12,p.pos);const all=c.d.who.map(i=>g.find(i)).filter(q=>q&&q.up);
    for(const q of all){if(q!==p)flow(()=>p.bone('hand_r'),()=>q.chest,PINK,.6,{quick:3,stay:.45,bend:[0,1.6,0],width:.12});
     // copies of other people's boosts travel straight from their owner
     let j=0;for(const b of c.d.B){const o=g.find(b.from);if(!o||o===q||q.has(b.src)||q.has(b.id))continue;if(j++<2)flow(()=>o.chest,()=>q.chest,o.def.color,.75,{quick:2.4,stay:.5,bend:[0,1+j*.5,0],width:.10,phase:j});const{from,src,...x}=b;g.buff(p,q,x)}
     k.at(q===p?0:.22,()=>{g.buff(p,q,{id:'double',dur:DOUBLE,dmg:1.25,take:.75,color:PINK,label:q===p?'Double act!':`${p.name} shares the magic: hit harder, get hurt less`});const m=pane(fx);fx.add(m,.5,l=>{m.position.copy(q.pos).setY(q.pos.y+1.1);m.quaternion.copy(g.gfx.cam.quaternion);m.scale.setScalar(.7+.5*out3(l));m.u.show.value=1;m.u.op.value=(q===p?.3:.5)*(1-l)});sparkle(q.chest,14,{jitter:.35,gravity:.6})});
     let puff=0;const e=fx.add(new T.Object3D,DOUBLE,(l,dt)=>{if((puff-=dt)<0&&l>.03&&q.has('double')&&!q.gone){puff=.22;fx.burst(q.pos.clone().setY(q.pos.y+.3+Math.random()*1.4),{n:1,color:PINK,color2:PALE,speed:.4,gravity:.5,life:.8,size:.034,jitter:.4})}})}})},

  // The finale. Everybody gets their own picture, in their own colour, as their light leaves for her hands. Then she throws all of it.
  ult(c){hideGlass();const mates=(c.d.ids||[]).map(i=>g.find(i)).filter(q=>q&&!q.gone),cols=[PINK,...mates.map(q=>q.def.color)],N=mates.length,PN=Math.min(5,N),P0=.5,PT=.42,G2=P0+PN*PT+1.15,HIT=G2+.117,rate=p.stat('rate')||1,c0=c,f=p.forward,L=G2+1.5;c={...c0,d:c0.d,at:(t,fn)=>(c0.at(t*rate,fn),c),get live(){return c0.live}};c0.play('gather',{hold:true});c0.lock(L*rate);if(p.anim?.act)p.anim.act.a.timeScale=1.8/G2/rate;g.buff(p,p,{id:'steady',dur:L,take:.2,steady:0});power(1.6);mood?.end(.1);mood=g.arena.mood?.({dark:.70,tint:'#3a1246',in:.4,hold:true,dur:.4});g.sound('m_rise',p.pos,{rate:1.7/Math.max(1.7,G2-.2)});
   const R=.42+.10*Math.min(7,N),top=()=>p.pos.clone().setY(p.pos.y+2.55+R*.6),O=orb(fx,cols),S={at:top()};let thrown=false,target=near(c.target,40),aimAt=c.point.clone();const cap=aimAt.clone().sub(p.pos);if(cap.length()>32)aimAt.copy(p.pos).add(cap.setLength(32));
   const goal=()=>target&&!target.dead?target.chest:aimAt;film?.end();film=scene(mates.slice(0,PN),{P0,PT,G2,R,gap:goal().distanceTo(p.pos),high:goal().y-p.pos.y});
   // the sphere of colours grows above her head
   fx.add(O,HIT+.02,l=>{const t=l*(HIT+.02);if(!c.live){O.u.op.value=0;return}const w=clamp((t-.25)/(G2-.5)),sq=t>G2-.2?1-.55*io(clamp((t-G2+.2)/.2)):1;S.at.copy(top());if(t>G2)S.at.lerp(p.chest.addScaledVector(p.forward,.7),io(clamp((t-G2)/.1)));O.position.copy(S.at);O.scale.setScalar(R*(.12+.88*out3(w))*sq*(1+.04*Math.sin(t*22)));O.u.op.value=clamp((t-.15)*5);O.u.hot.value=t>G2-.2?.5:.10*w;O.rotation.y=t*2.4});
   // one stream for each friend, one after another
   mates.forEach((q,i)=>{const at=P0+Math.min(i,PN-1)*PT+.05+(i>=PN?(i-PN+1)*.12:0);c.at(at,()=>{if(q.gone)return;const col=q.def.color;if(isMe()&&i<PN)card(g,()=>q.pos.clone().setY(q.pos.y+1.35),col,{size:6,dur:PT-.05});g.sound('m_note',q.pos,{rate:[1,1.125,1.26,1.5,1.68,1.89,2][i%7]});fx.ring(q.pos,{color:col,to:2.2,dur:.45});fx.flash(q.chest,{color:col,size:1.5});if(q.aura){q.aura.power=Math.max(q.aura.power,1.4);k.at(1.2,()=>{if(q.aura&&q.aura.power===1.4)q.aura.power=0})}
     const m=stream(fx,col,{width:.2,bend:[0,1.7+.3*(i%3),0],phase:i*1.3}),D=G2-at;fx.add(m,D,l=>{if(!c.live||q.gone){m.u.op.value=0;return}m.u.a.value.copy(q.chest);m.u.b.value.copy(S.at);m.u.hi.value=out3(clamp(l*3));m.u.lo.value=io(clamp((l-.72)/.28));m.u.op.value=1.15})})});
   const beats=Math.round(G2/.19);for(let i=0;i<beats;i++)c.at(.15+i*.18,()=>{const a=i*2.4;fx.burst(p.pos.clone().add(new V(Math.sin(a)*2.4,.3+(i%9)*.2,Math.cos(a)*2.4)),{n:5,color:cols[i%cols.length],color2:PALE,speed:.8,gravity:3.2,life:.7,size:.045,jitter:.5});fx.shake(.03+i*.012,p.pos);fx.ring(p.pos,{color:cols[i%cols.length],from:3.6,to:.4,dur:.35,opacity:.5})});
   // one breath: the light goes out, only the sphere is left
   c.at(G2-.2,()=>{power(0);g.sound('m_ting',p.pos,{rate:.7})});
   c.at(G2,()=>{p.anim?.play('burst_all',{fade:.03});if(target&&!target.dead)turnTo(target)});
   c.at(HIT,()=>{power(0);thrown=true;const a=S.at.clone(),b=goal().clone(),d=b.clone().sub(a),len=d.length();d.normalize();const big=1+N*.16;g.sound('m_burst',a);fx.shake(1+.08*N,a);if(isMe())fx.hitstop(.1);slow(g,.3,.32);fx.flash(a,{color:PINK,size:1.8+N*.12,dur:.14,opacity:.6});fx.ring(a,{color:PINK,to:2.4*big,dur:.3,up:d,opacity:.5});
    // the braid: every colour twisted round one white core
    fx.beam(a,b,{color:PALE,width:.07*big,dur:.7,opacity:.6});
    // force: a wide soft body in pink that swells and thins, hoops racing down it, light and dust torn off the street below
    const side=new V(d.z,0,-d.x).normalize(),m0=stream(fx,PINK,{width:.62*big**.5,white:0,bend:[0,0,0],phase:1});fx.add(m0,.8,l=>{m0.u.a.value.copy(a);m0.u.b.value.copy(b);m0.u.hi.value=clamp(l*10);m0.u.lo.value=io(clamp((l-.5)/.5));m0.u.op.value=.5*(1-clamp((l-.6)/.4))*(1+.18*Math.sin(l*70))});
    const HO=Math.max(3,Math.min(7,Math.round(len/2.4)));for(let i=1;i<=HO;i++)k.at(.012*i,()=>{const w=a.clone().addScaledVector(d,len*i/(HO+.6)),col=cols[i%cols.length];fx.ring(w,{color:col,from:.35,to:(1.3+.24*i)*big,dur:.34,up:d,opacity:.85});const gy=g.col.ground(w.x,w.z,w.y,.5);if(w.y-gy<4){const e=w.clone().setY(gy+.05);fx.burst(e,{n:7,kind:'smoke',color:'#c9a3bd',size:.45,speed:4,gravity:0,life:.6,dir:side.clone().multiplyScalar(i%2?1:-1)});fx.burst(e,{n:6,color:col,color2:PALE,speed:7,gravity:-6,size:.05,life:.6,dir:new V(0,1,0),spread:.7})}});
    for(let i=0;i<7;i++)k.at(.05*i,()=>{fx.burst(a.clone().addScaledVector(d,1),{n:9,color:cols[i%cols.length],color2:'#fff',speed:26,dir:d,spread:.16,gravity:0,size:.06,life:.45});fx.shake(.35,a)});cols.forEach((col,i)=>{const m=stream(fx,col,{width:.24*big**.5,white:.18,bend:[0,0,0],twist:.52*big,phase:i*TAU/cols.length});fx.add(m,.78,l=>{m.u.a.value.copy(a);m.u.b.value.copy(b);m.u.hi.value=clamp(l*9);m.u.lo.value=io(clamp((l-.45)/.55));m.u.op.value=1.15*(1-clamp((l-.7)/.3))})});
    const once=new Set;for(let s=1.5;s<len-1;s+=2)for(const h of g.sphere(p,a.clone().addScaledVector(d,s),1.1,{dmg:80,push:6,once,meter:0}))if(h.target!==target)g.impact(h.point,{color:PINK,power:1.4});
    const area=2.6+.35*N,flat=d.clone().setY(0).normalize();if(!flat.lengthSq())flat.copy(p.forward);
    // each friend's part lands on its own beat, then everything together
    mates.forEach((q,i)=>k.at(.08+i*.075,()=>{const w=goal().clone();(sig[q.char]||(()=>fx.flash(w,{color:q.def.color,size:4})))(w,flat,q.def.color);g.impact(w,{color:q.def.color,power:1.5});g.sphere(p,w,area,{dmg:92,push:2,meter:0})}));
    k.at(.12+N*.075,()=>{const w=goal().clone(),gy=Math.max(0,g.col.ground(w.x,w.z,w.y,.5)),e=w.clone().setY(gy);g.sphere(p,w,area+.8,{dmg:300,push:12,launch:6,stun:1,crit:true,meter:0});g.impact(w,{color:PINK,power:2.2,sound:'m_burst'});fx.shake(1.5,w);fx.hitstop(.12);
     if(isMe())card(g,()=>w,'#ff5ac8',{size:34,dur:.75});const B=orb(fx,cols);fx.add(B,.5,l=>{B.position.copy(w);B.scale.setScalar((area+1)*(.25+.85*out5(l)));B.u.op.value=(1-l)**1.6*.9;B.u.hot.value=.9*(1-l);B.rotation.y=l*3});
     cols.slice(0,5).forEach((col,i)=>fx.ring(e,{color:col,from:.5,to:(4+i*1.3)*big,dur:.5+.07*i}));fx.ring(w,{color:PALE,to:5*big,dur:.4,up:flat});cols.forEach(col=>fx.burst(w,{n:Math.round(60/cols.length)+10,color:col,color2:col,speed:14,size:.055,life:.95,gravity:-5,jitter:.4}));shatter(w,Math.atan2(flat.x,flat.z),{push:6,wide:6,tall:1.2,size:1.5,g:4},.95);mood?.end(1.1);mood=null;for(let i=0;i<8;i++)k.at(.15+i*.12,()=>cols.forEach((col,j)=>fx.burst(p.pos.clone().add(new V(Math.sin(i*2.4+j)*2.4,3.4,Math.cos(i*2.4+j)*2.4)),{n:2,color:col,color2:col,speed:.5,gravity:-1.6,drag:1,size:.045,life:1.5,jitter:1.1})))})})},

  on:{c01steal(d){begin(d)},c01pop(d){const D=decoys.find(x=>x.id===d.id);if(D)pop(D)},c01ting(){mirror=1;const at=p.chest.addScaledVector(p.forward,.8);g.sound('m_ting',at);fx.flash(at,{color:'#fff',size:1.8,dur:.15});sparkle(at,14);if(isMe())fx.hitstop(.05)}},
  // The mirror catches one attack from the front and throws it back
  onHurt(a,{from}={}){if(!block||mirror)return;if(from&&from.clone().sub(p.pos).setY(0).normalize().dot(p.forward)<-.1)return;k.emit('c01ting',{});return false},
  update(dt){if(!M.spare||M.sq!==p.quality){M.sq=p.quality;spare()}for(const D of[...decoys]){D.t+=dt;D.tick?.(dt);if(D.dead)continue;if(p.mine){let hit=D.t>=DECOY;if(!hit&&D.t>.4)for(const e of g.enemies){if(e.dead||e.status.control)continue;const d=Math.hypot(e.pos.x-D.at.x,e.pos.z-D.at.z);if(e.type==='giant'?(e.st==='slam'||e.st==='rest')&&e.tgt.distanceTo(D.at)<3.4&&D.t>.8:(e.st==='wind'||e.st==='hit')&&d<2.2){hit=true;break}}if(hit)k.emit('c01pop',{id:D.id})}else if(D.t>DECOY+1.5)pop(D)}},
  late(){if(glass&&glass.mesh.parent){const ps=pose(p,glass.buf||(glass.buf=new Float32Array(glass.sk.boneMatrices.length)));if(ps){glass.set(ps);glass.at(p.pos,p.face)}}},
  cancel(){block=false;power(0);film?.cut?.();if(p.aura)p.aura.color(p.color);if(mood){mood.end(.25);mood=null}},
  hud(){const q=M.last&&g.find(M.last);return q&&g.players.length>2?`Last borrowed: ${q.name}`:''},
  end(){film?.end();film=null;hideGlass();for(const D of[...decoys]){D.dead=true;D.kill()}decoys=[];block=false;if(mood){mood.end(.2);mood=null}power(0)}}}
