// Marko, calmed. Plain, perfect karate, with the power of a universe held back behind it.
import * as T from 'three';import {BANK} from '../sfx.js';import {prepare,show} from './m05_universe.js';import {skyHole,hang,blackout,glass,paper} from './m05_build.js';import {direct} from '../cine.js';import {shell,furrow,cracks,stones,coat,screen,dust,reel,Counter,sweep,duck,plane,flat,floorAt} from './m05_fx.js';
const V=T.Vector3,UP=new V(0,1,0),BLUE='#3fa2ff',ICE='#bfe0ff',LEFT=.03; // LEFT = share of his health that the ultimate leaves
BANK.m5snap=s=>{s.noise({d:.09,f:2600,to:700,g:.5});s.tone({f:170,to:52,d:.13,g:.75});s.noise({d:.22,f:5200,to:1500,g:.13,type:'highpass'})};
BANK.m5whip=s=>s.noise({d:.13,f:1400,to:4200,q:1.6,g:.2});
BANK.m5in=s=>{s.noise({d:.55,f:260,to:1500,q:2,g:.22});s.tone({f:70,to:120,d:.5,g:.18})};
BANK.m5ten=s=>{s.noise({d:.05,f:6500,g:.6,type:'highpass'});s.tone({f:74,to:20,d:1.1,g:1});s.tone({f:150,to:36,d:.3,g:.7});s.noise({d:1.1,f:900,to:55,g:.85,at:.03})};
BANK.m5step=s=>{s.noise({d:.1,f:4800,to:900,q:2,g:.28});s.tone({f:900,to:180,d:.09,g:.12,type:'triangle'})};
BANK.m5catch=s=>{s.tone({f:1318,d:.5,g:.16,type:'triangle'});s.tone({f:240,to:80,d:.16,g:.7});s.noise({d:.08,f:3000,to:900,g:.4})};
BANK.m5calm=s=>{s.noise({d:1,f:420,to:760,q:3,g:.12});s.tone({f:196,d:1.2,g:.1});s.tone({f:294,d:1.1,g:.06,at:.1})};
BANK.m5drain=s=>{s.noise({d:2.2,f:1500,to:50,g:.32});s.tone({f:120,to:26,d:2.4,g:.45})};
BANK.m5heart=s=>{s.tone({f:62,to:34,d:.2,g:1});s.tone({f:54,to:30,d:.22,g:.75,at:.19})};
BANK.m5lock=s=>{s.tone({f:2093,d:.7,g:.3});s.tone({f:3136,d:.5,g:.12})};
BANK.m5slit=s=>s.noise({d:.05,f:8000,g:.9,type:'highpass'});
BANK.m5glass=s=>{for(let i=0;i<7;i++)s.tone({f:2400+((i*733)%2600),d:.12+.05*(i%3),g:.09,at:i*.035,type:'triangle'});s.noise({d:.35,f:6200,g:.22,type:'highpass'})};
BANK.m5sky=s=>{s.noise({d:2,f:70,to:260,q:.8,g:.9,type:'lowpass'});s.tone({f:36,to:52,d:2,g:.6});s.noise({d:.5,f:500,to:90,g:.6,at:.1})};
BANK.m5foot=s=>{s.tone({f:80,to:26,d:.4,g:1});s.noise({d:.25,f:1500,to:180,g:.55});for(let i=0;i<4;i++)s.noise({d:.04,f:3000-i*400,g:.3,at:.06+i*.05})};
BANK.m5boom=s=>{s.tone({f:58,to:16,d:3,g:1});s.tone({f:110,to:22,d:1,g:1});s.noise({d:3,f:420,to:32,g:1,type:'lowpass'});s.noise({d:.5,f:2400,to:200,g:.7});s.noise({d:2.4,f:160,to:50,g:.8,at:.5,type:'lowpass'})};
// what the counter shows, t seconds into the ultimate
const RACE=[[1.1,0],[1.3,10],[1.55,10],[1.85,50],[2,50],[2.25,90],[2.35,90],[2.5,99]],TAIL=[[2.5,'99%'],[2.62,'99.9%'],[2.74,'99.99%'],[2.86,'99.999%'],[2.98,'99.9999%']];
const reading=t=>{if(t>=2.5){let s='';for(const[a,b]of TAIL)if(t>=a)s=b;return s}let i=0;while(i<RACE.length-2&&t>=RACE[i+1][0])i++;const[a,x]=RACE[i],[b,y]=RACE[i+1],u=Math.max(0,Math.min(1,(t-a)/(b-a)));return Math.round(x+(y-x)*u)+'%'};
// DARK: everything goes black. STRIKE: the punch. BOOM: seconds after the film until the sound arrives. WHOLE: back in control.
const DARK=3.2,STRIKE=3.72,BOOM=.82,WHOLE=5.5;
export default {noSteal:true,noCharge:true,
 abilities:{
  light:{name:'Karate',short:'Karate',cd:0,desc:'Four clean strikes: reverse punch, stepping punch, front kick, roundhouse. The air snaps in front of each one.'},
  heavy:{name:'Spinning back kick',short:'Back kick',cd:3.5,desc:'Turns once and drives the heel straight through. Sends small enemies flying.'},
  q:{name:'10%',short:'10%',cd:9,desc:'A still breath, then one punch with a tenth of his power. The air itself cuts through everything in a long cone. It costs him nothing.'},
  e:{name:'Still water',short:'Still water',cd:10,desc:'Stands completely calm for a second. A hit in that time does nothing and is answered with a punch. If nobody dares, the breath makes him tougher for six seconds.'},
  r:{name:'Unseen step',short:'Step',cd:6,desc:'Is gone, and stands behind them. Everyone he passed feels it a moment later.'},
  ult:{name:'99.9999%',short:'99.9999%',desc:'The world goes quiet while he lets go of almost everything, and the punch goes through the planets, the galaxies and the universe. Nothing in this game hits harder, and it leaves him with barely any health. Only he can charge it.'}},
 create(k){const{p,g}=k;let step=0,own=[],U=null,calm=null,ghost=false,ten=null;
  // Nobody can fill his ultimate for him
  if(!g.charge.own5){const was=g.charge;g.charge=function(a,to,n){if(to.kit?.noCharge)return;return was.call(this,a,to,n)};g.charge.own5=true}
  const C=new Counter(g,BLUE),keep=o=>(own.push(o),o),me=()=>p.id===g.net.id,evt=n=>p.anim?.info(n).events?.hit;
  const gap=t=>t.pos.clone().sub(p.pos).setY(0).length()-t.solid;
  const slide=(c,t,dur,max=3.2,arm=.8)=>{if(!t?.enemy||t.dead){c.dash(.7,dur);return}const d=gap(t)-arm;if(d>.05&&d<max)c.dash(d,dur,t.pos.clone().sub(p.pos));else if(d>=max)c.dash(max*.6,dur)};
  const aim=c=>{const t=c.target;if(t&&!t.dead&&t.pos){const d=t.pos.clone().sub(p.pos),l=Math.hypot(d.x,d.z);d.y=Math.abs(d.y)>1.6?d.y:0;return l<.05?p.forward:d.normalize()}const d=c.point.clone().sub(p.chest);if(d.lengthSq()<.01)return p.forward;d.normalize();d.y=Math.max(-.03,Math.min(.45,d.y));return d.normalize()};
  // the shock line: a thin blue thread of air that keeps going where the strike stopped
  const thread=(at,dir,len=1.7,w=.05)=>{g.fx.beam(at,at.clone().addScaledVector(dir,len),{color:'#8cc8ff',width:w,dur:.17});g.fx.ring(at.clone().addScaledVector(dir,.25),{color:ICE,from:.08,to:.62,dur:.2,up:dir})};
  const land=(at,o,power)=>{const once=new Set,f=p.forward;for(const r of[[at,.95],[at.clone().addScaledVector(f,.9),.75]])for(const h of g.sphere(p,r[0],r[1],{...o,once}))g.impact(h.point.lerp(at,.5),{color:ICE,power,dir:f,sound:'m5snap'})};
  const COMBO=[['gyaku','hand_r',12,.8],['oi','hand_r',12,.9],['kick_front','foot_r',14,1.15],['kick_round','foot_r',18,1.5]];
  const quiet=()=>{for(const o of own)o.kill?.();own=[];ten=null;C.op=0;if(ghost){ghost=false;p.ghost=false;p.hide(false)}if(calm){calm=null}if(p.aura)p.aura.power=0;
   if(U){const u=U;U=null;u.mood?.end?.(.4);duck(1,.4);p.buffs.delete('root');u.bl?.kill();u.sky?.away();u.rain&&(u.rain.away=true);u.st2?.drop();u.cam?.end();if(!u.done){u.st?.drop();u.cr&&k.at(.1,()=>u.cr.kill())}}};
  const dustAt=(x,z,o)=>g.fx.burst(new V(x,floorAt(g,x,z,p.pos.y)+.15,z),{kind:'smoke',color:'#cbbfb2',gravity:.3,drag:1.6,...o});

  // ---- 99.9999% ----
  function strike(c){const u=U;if(!u)return;const so=g.gfx.soft?.22:1;const dir=u.dir=aim(c),f=flat(dir),side=new V(f.z,0,-f.x),from=p.chest.addScaledVector(f,.9),y=p.pos.y;u.done=true;u.end=u.t+.03;u.bl?.kill();u.bl=null;p.aura&&(p.aura.power=0);
   g.fx.shakeAmt=0;g.sound('m5slit',null,{gain:1.6});duck(1,.05);const near=g.gfx.cam.position.distanceTo(p.pos),far=Math.max(.35,1-near/120);
   u.sky?.set(0,1.25);const F=[paper(g),screen(g,'lines',{dur:.26,opacity:.9*far,at:from.clone().addScaledVector(f,3)})];g.fx.hitstop(.2);
   
   shell(g,from,dir,{len:85,r0:.7,r1:11,dur:2,rush:7,bands:15,power:1.3*so,color:BLUE,flare:.42});shell(g,from,dir,{len:85,r0:.35,r1:2.6,dur:1.1,rush:8,bands:22,power:1.9*so,color:ICE});g.fx.beam(from,from.clone().addScaledVector(dir,90),{color:'#dff0ff',width:1.1*so,dur:.4});
   furrow(g,p.pos.clone().addScaledVector(f,1.1).setY(from.y),dir,{len:70,width:8,dur:9,speed:260});u.cr?.set(1,1.4);u.st?.blow(dir,30);u.st2?.blow(dir,20);if(u.rain)u.rain.fall=0;
   for(let i=0;i<6;i++)k.at(.012+i*.045,()=>g.fx.ring(from.clone().addScaledVector(dir,2+i*12),{color:i%2?'#fff':'#8cc8ff',from:1,to:6.5+i*2.2,dur:.7,up:dir}));
   const D=[],R=(a,b)=>a+Math.random()*(b-a),put=(d,w,v,o)=>{const x=from.x+f.x*d+side.x*w,z=from.z+f.z*d+side.z*w;D.push({at:new V(x,floorAt(g,x,z,y)+.3,z),v,...o})};
   for(let i=0;i<22;i++)for(const q of[-1,1])for(let j=0;j<2;j++){const d=2+i*3.2+R(-1,1),w=q*(1.6+Math.min(4.5,i*.55));put(d,w,side.clone().multiplyScalar(q*R(7,17)).addScaledVector(f,R(2,9)).setY(R(1,7)),{s:R(1.6,3)+i*.12,d:.03+i*.014,l:R(1.8,3.4)})}
   dust(g,D);
   for(let i=0;i<8;i++)k.at(.03+i*.03,()=>{for(const q of[-1,1])g.fx.burst(from.clone().addScaledVector(f,2.5+i*4).addScaledVector(side,q*2.5).setY(y+.3),{n:9,color:'#6f665d',speed:13,size:.11,gravity:-18,life:1.3,bright:.75,dir:side.clone().multiplyScalar(q*.5).setY(1)})});
   if(p.mine){const cost=p.hp;p.iframes=Math.max(p.iframes,1.7);p.hp=Math.max(1,Math.min(p.hp,p.maxHp*LEFT));if(cost-p.hp>1)g.fx.pop(p.chest.setY(p.pos.y+1.9),'-'+Math.round(cost-p.hp),{color:'#ff6a5a',size:26,dur:1.3})}
   // and this is how far it went
   k.at(.035,()=>{for(const x of F)x?.kill?.();u.sky?.set(1,1.25);u.air?.kill();const film=show(g,{mine:me(),at:p.bone('hand_r'),dir:f,pos:p.pos.clone().setY(y+1),done:()=>{screen(g,'white',{dur:.45,opacity:.95});g.fx.shakeAmt=0;after(u)}});film.onskip=()=>k.emit('skip')});
   // the world needs a moment to understand what happened
   k.at(BOOM,()=>{g.sound('m5boom',null,{gain:1.2*far});g.fx.shake(2.1*far);g.fx.hitstop(.07);screen(g,'white',{dur:.22,opacity:.35*far});for(let i=0;i<3;i++)k.at(i*.09,()=>g.fx.ring(p.pos.clone().setY(y+.1+i*.5),{color:i?'#8cc8ff':'#e6f3ff',from:2,to:30+i*12,dur:1+i*.2}));u.sky?.away();if(u.rain)u.rain.away=true;u.mood?.end?.(1.1);duck(1,.05);glass(g,p.pos);
    sweep(g,p,from,dir,{len:85,r0:2.2,r1:7,speed:0,dmg:26000*Math.max(1,...g.players.map(q=>q.pity||1)),push:34,launch:15,stun:6,crit:true,meter:0,hit:h=>{reel(g,h.target,dir,.3,2);g.impact(h.point,{color:ICE,power:4,dir});g.fx.burst(h.target.chest,{n:46,color:BLUE,color2:'#fff',speed:24,dir,size:.08,life:.9,gravity:-5});g.fx.burst(h.target.chest,{n:16,kind:'smoke',color:'#a59b90',size:1.5,speed:9,dir,life:1.8,gravity:0,jitter:1.6})}});
    const E=[];for(let i=0;i<34;i++){const a=i/34*6.283,q=new V(Math.cos(a),0,Math.sin(a)),w=p.pos.clone().addScaledVector(q,2.5);E.push({at:w.setY(y+.3),v:q.multiplyScalar(R(14,24)).setY(R(.5,3)),s:R(1.3,2.4),d:0,l:R(1.2,2.2)})}dust(g,E,{opacity:.6})});
   for(const t of[BOOM+.3,BOOM+.6,BOOM+1])k.at(t,()=>g.fx.shake((BOOM+1.3-t)*.55,p.pos))}
  // The shots. Long lens and stillness first; every cut gets closer until there is only his eye, and then nothing.
  function film(u){const sh=(t,from,to,o={})=>({t,from,to,...o});u.cam=direct(g,p,{letterbox:true,back:.45,shots:[
    sh(.62,{o:[1.15,.5,.1],look:[0,.02,.12],fov:27},{o:[.98,.42,.09]},{hand:.3}),
    sh(.62,{o:[-.72,.42,1.86],look:[.12,.02,1.6],fov:29},{o:[-.62,.36,1.8]},{hand:.3}),
    sh(.88,{o:[-9,5.5,1.1],look:[2,-.5,3.2],fov:62,roll:-4},{o:[-13,7.5,3.4],look:[2,-.5,7.5],fov:70,roll:2},{ease:'out',hand:.6}),
    sh(.56,{o:[1.55,.5,.16],look:[-.05,0,2.0],fov:74,roll:7},{o:[1.3,.38,.12],look:[-.1,0,2.35],fov:80,roll:3},{ease:'line',hand:.4}),
    sh(.52,{o:[.92,-.10,1.36],look:[.1,-.16,1.365],fov:17},{o:[.84,-.13,1.36],look:[.1,-.2,1.362],fov:6},{ease:'in',ghost:true}),
    sh(STRIKE-DARK-.03,{o:[2.6,1.5,1.0],look:[.7,0,1.2],fov:46},{}),
    // the frozen instant, then (after the film) his fist, the wide answer of the street, and him
    sh(.07,{o:[2.6,1.5,1.0],look:[.7,0,1.2],fov:46},{}),
    sh(BOOM-.06,{o:[1.7,-.5,.55],look:'hand_r',fov:19},{o:[1.55,-.42,.52],fov:16},{hand:.5,ease:'line'}),
    sh(WHOLE-STRIKE-BOOM+.02,{o:[-5.2,-3.6,.75],look:[6,.6,2.4],fov:82,roll:-5},{o:[-9.5,-6.4,4.6],look:[7,.4,1.4],fov:66,roll:0},{ease:'out',hand:.8})]})}
  // After the fall back in: quiet. He is down on one knee, the fist still smokes, and nothing has made a sound yet.
  function after(u){if(U!==u)return;p.anim?.play('rise',{speed:.16,fade:.01});duck(.12,.02);const n=6;for(let i=0;i<n;i++)k.at(.05+i*.13,()=>g.fx.burst(p.bone('hand_r'),{n:4,kind:'smoke',color:'#eef4fb',size:.11,speed:.25,gravity:1.1,drag:.6,life:1.1,jitter:.05}));k.at(.45,()=>g.sound('m5heart',null,{gain:2.4}));k.at(BOOM+.75,()=>{if(U===u||p.state==='act')p.anim?.play('rise',{speed:1.15,fade:.12})})}
  function ultStep(dt){const u=U,t=u.t+=dt;if(u.done){C.op=Math.max(0,C.op-dt*30);u.cr?.set(1,1.4*Math.exp(-(t-STRIKE)*1.4));if(t>WHOLE){u.cr?.set(1,0);U=null}return}
   const dark=t>=DARK;if(t>1.02&&!dark){C.set(reading(t));C.op=Math.min(1,(t-1.02)/.15);C.size=.8+.3*Math.min(1,(t-1)/2);if(C.txt!==u.last){const jump=/^(10|50|90|99)%$|\./.test(C.txt);u.last=C.txt;if(jump){C.pop=.22;g.sound(t>=2.98?'m5lock':'tick',null,{gain:t>=2.98?3.5:1.4,rate:.6+t*.2})}}C.pop*=Math.exp(-dt*14)}else if(dark)C.op=0;
   const lift=Math.max(0,Math.min(1,(t-1.0)/1.9)),ease=lift*lift*(3-2*lift);if(u.st){u.st.lift=lift;u.st.still=t>=2.75}if(u.st2){u.st2.lift=ease;u.st2.still=t>=2.75}u.cr?.set(t<.3?0:.10+.10*Math.min(1,(t-.3)/.12)+.8*lift**1.4,.2+.8*lift+(t<2.7?.2*Math.sin(t*31)*lift:.25));
   // the sky turns, tears and stands open; the dust falls slower and slower and stops
   u.sky?.set(Math.min(1,Math.max(0,(t-.5)/.8)),Math.min(1,Math.max(0,(t-1.35)/1.25))**1.6*1.25);if(u.rain)u.rain.fall=3.2*Math.max(0,1-Math.max(0,t-1.1)/1.35)**1.5;
   if(u.air){u.air.k=lift*.8;u.air.size=.14+.13*lift}if(p.aura)p.aura.power=t<1?0:t<2.75?.4+2*lift:.1;
   if(dark&&!u.bl){u.bl=blackout(g);duck(0,.03);if(u.air)u.air.k=0}if(u.bl){const x=t-DARK,q=u.bl.u;q.beat.value=Math.max(0,x<.1?0:Math.exp(-(x-.1)*7));q.line.value=x<.27?0:Math.min(1,(x-.27)/.17)**.6}}

  g.at(.5,()=>prepare(g.gfx));
  return{noCharge:true,clips:['gyaku','oi','kick_front','kick_round','kick_spin','ten','ultra'],
   light(c){const[n,bone,dmg,power]=COMBO[step++%4],hit=evt(n)||.15,kick=bone[0]==='f';c.play(n,{chain:hit+(n==='kick_round'?.27:.17)});slide(c,c.target,hit*.9,3,kick?1.05:.75);c.at(hit*.45,()=>g.sound('m5whip',p.pos,{rate:kick?.75:1}));
    c.at(hit,()=>{const f=p.forward,at=p.bone(bone);if(n==='kick_round'){const s=new V(f.z,0,-f.x);g.fx.slash(p.pos.clone().setY(at.y),plane(f.clone().addScaledVector(s,.35).normalize(),new V(.0,-1,0).addScaledVector(f,.12)),{color:'#8cc8ff',radius:1.75,arc:2.7,dur:.24,width:.3});thread(at,f,1.2)}else thread(at,f);land(at.addScaledVector(f,.25),{dmg,push:n==='kick_round'?5:1.5,stun:kick?.3:.15},power)})},
   heavy(c){const hit=evt('kick_spin')||.4;c.play('kick_spin',{chain:hit+.22});c.at(.1,()=>g.sound('m5whip',p.pos,{rate:.6}));c.at(hit-.17,()=>slide(c,c.target,.15,3.6,1.1));
    c.at(hit,()=>{const f=p.forward,at=p.bone('foot_r');at.addScaledVector(f,.15);shell(g,at,f,{len:4.2,r0:.12,r1:1.15,dur:.36,rush:5,bands:4});thread(at,f,3.2,.09);g.fx.ring(at.clone().addScaledVector(f,.8),{color:'#8cc8ff',from:.2,to:1.7,dur:.3,up:f});dustAt(p.pos.x,p.pos.z,{n:10,size:.3,speed:2.4,life:.7});
     const once=new Set;for(const[d,r]of[[.1,1],[1.3,1],[2.4,1.1]])for(const h of g.sphere(p,at.clone().addScaledVector(f,d),r,{dmg:36,push:12,launch:4.5,stun:.7,once})){reel(g,h.target,f,.07,.7);g.impact(h.point.lerp(at,.4),{color:ICE,power:2.2,dir:f,sound:'m5snap'})};g.fx.shake(.25,at)})},
   q(c){const hit=evt('ten')||.9;g.buff(p,p,{id:'poise',dur:hit+.05,steady:0,take:.8});c.play('ten',{chain:hit+.32});const air=ten=keep(coat(g,()=>p.bone('hand_r'),{dur:2}));air.st=keep(stones(g,p.pos.clone(),{n:14,r0:.7,r1:2.4,high:.55,size:.07,dur:3,rnd:c.rnd}));air.t=0;g.sound('m5in',p.pos);
    if(me())c.at(.5,()=>keep({kill:(m=>()=>m?.end?.(.2))(g.arena.mood?.({grey:.75,dark:.3,in:.16,hold:.24,dur:.35}))}));
    for(let i=0;i<4;i++)c.at(.12+i*.13,()=>g.fx.ring(p.bone('hand_r'),{color:ICE,from:1.5-i*.18,to:.12,dur:.26,opacity:.55}));
    c.at(hit,()=>{const dir=aim(c),f=flat(dir),at=p.bone('hand_r').addScaledVector(dir,.2);air.kill();ten=null;air.st.blow(dir,13,1.6);C.cut=.01;p.aura&&(p.aura.power=0);
     g.impact(at,{color:'#fff',power:2.4,dir,sound:'m5ten'});if(me()){g.fx.hitstop(.1);screen(g,'lines',{dur:.28,opacity:.7,at:at.clone().addScaledVector(dir,2)});screen(g,'white',{dur:.12,opacity:.4})}
     shell(g,at,dir,{len:16,r0:.25,r1:2.9,dur:.8,rush:6,bands:8,power:1.1});shell(g,at,dir,{len:16,r0:.08,r1:.6,dur:.5,rush:8,bands:12,color:ICE});furrow(g,p.pos.clone().addScaledVector(f,.8).setY(at.y),dir,{len:15,width:2.3,dur:4});g.fx.shake(.95,at);
     for(let i=0;i<4;i++)k.at(.01+i*.04,()=>g.fx.ring(at.clone().addScaledVector(dir,1+i*3.6),{color:i%2?'#fff':'#8cc8ff',from:.3,to:1.7+i*.75,dur:.42,up:dir}));
     const s=new V(f.z,0,-f.x);for(let i=0;i<7;i++)k.at(.02+i*.03,()=>{for(const q of[-1,1])dustAt(at.x+f.x*(1+i*2)+s.x*q*(.5+i*.14),at.z+f.z*(1+i*2)+s.z*q*(.5+i*.14),{n:5,size:.5,speed:3.6,life:1.2,dir:s.clone().multiplyScalar(q).setY(.35),spread:.5})});
     sweep(g,p,at,dir,{len:16,r0:.9,r1:2.7,speed:95,dmg:90,push:18,launch:6,stun:1.1,hit:h=>{reel(g,h.target,dir,.13,1);g.impact(h.point,{color:ICE,power:1.8,dir,sound:'heavy'})}})})},
   e(c){c.play('ten',{speed:.52,lock:1.15,chain:1.05});g.sound('m5calm',p.pos);const sh=keep(coat(g,()=>p.pos.clone().setY(p.pos.y+.95),{size:.4,dur:3,color:'#8cc8ff'}));calm={t:0,sh};
    c.at(.08,()=>g.fx.ring(p.pos,{color:ICE,from:.3,to:2.6,dur:.9,opacity:.6}));c.at(.55,()=>g.fx.ring(p.pos,{color:ICE,from:.3,to:2.6,dur:.9,opacity:.6}));
    c.at(1.1,()=>{sh.kill();calm=null;p.anim?.stop(.3);g.buff(p,p,{id:'calm',dur:6,take:.6,steady:.4,color:BLUE,label:'Calm: damage taken is lower'});g.fx.burst(p.chest,{n:16,color:ICE,speed:1.3,gravity:1,size:.03,life:.9,jitter:.4})})},
   r(c){c.free=true;const t=c.target?.enemy&&!c.target.dead&&gap(c.target)<11?c.target:null,d=flat((t?t.pos.clone():c.point.clone()).sub(p.pos)),from=p.pos.clone(),L=t?Math.min(13,gap(t)+t.solid*2+1.5):7,to=from.clone().addScaledVector(d,L);p.face=p.yaw=Math.atan2(d.x,d.z);
    c.lock(.62,.45);ghost=true;p.ghost=true;p.hide(true);if(p.mine)p.iframes=Math.max(p.iframes,.4);c.dash(L,.13,d);g.sound('m5step',from);
    const up=y=>from.clone().setY(from.y+y),streak=(y,w,o)=>g.fx.beam(up(y),up(y).addScaledVector(d,L),{color:o?ICE:BLUE,width:w,dur:.32});streak(1.35,.035,1);streak(.95,.09);streak(.4,.03,1);g.fx.burst(up(1),{n:16,color:BLUE,color2:'#fff',speed:3,dir:d,jitter:.35,life:.35,gravity:0});g.fx.burst(up(.1),{n:12,kind:'smoke',color:'#a59b90',size:.35,speed:2.6,gravity:0,life:.7});g.fx.ring(up(1),{color:ICE,from:.9,to:.15,dur:.18,up:d});
    c.at(.14,()=>{ghost=false;p.ghost=false;p.hide(false);p.anim?.play('ten',{speed:.75,fade:.01});g.fx.ring(p.pos,{color:BLUE,from:.2,to:1.7,dur:.3});g.fx.burst(p.pos,{n:10,kind:'smoke',color:'#a59b90',size:.3,speed:2.4,gravity:0,life:.6})});
    c.at(.6,()=>p.anim?.stop(.22));
    // the blows land after he has already arrived
    k.at(.34,()=>{const hits=g.enemies.filter(e=>{if(e.dead||e.status.control)return false;const q=e.pos.clone().sub(from),along=Math.max(0,Math.min(L,q.x*d.x+q.z*d.z));return Math.hypot(q.x-d.x*along,q.z-d.z*along)<e.radius+.9&&Math.abs(q.y)<3+e.height*.5});if(!hits.length)return;g.sound('m5snap',to);
     hits.forEach((e,i)=>{const at=e.type==='giant'?e.pos.clone().setY(from.y+2.2).addScaledVector(d,-e.radius*.8):e.chest;for(let j=0;j<3;j++){const a=j*1.05+i,v=new V(d.z*Math.cos(a),Math.sin(a),-d.x*Math.cos(a)).multiplyScalar(e.type==='giant'?2.6:1.2);g.fx.beam(at.clone().sub(v),at.clone().add(v),{color:j?BLUE:'#fff',width:.05,dur:.26})}reel(g,e,d,.05,.7);if(i<3)shell(g,at.clone().addScaledVector(d,-.3),d,{len:4.5,r0:.15,r1:1.1,dur:.42,rush:6,bands:4});g.impact(at,{color:ICE,power:1.7,dir:d});g.hit(p,e,48,{at,push:3,launch:3,stun:.8,from})})})},
   ult(c){U={t:0,end:99};C.cut=0;C.pop=0;C.op=0;c.play('ultra',{hold:true,lock:WHOLE,chain:WHOLE,speed:3.35/STRIKE});g.buff(p,p,{id:'root',dur:WHOLE,take:.2,steady:0});const u=U,here=p.pos.clone();
    u.st=stones(g,here.clone(),{n:46,r0:1,r1:7.5,high:3.4,size:.17,dur:9,rnd:c.rnd});u.st2=stones(g,here.clone(),{n:52,r0:17,r1:34,high:10,size:.5,dur:9,rnd:c.rnd});u.cr=cracks(g,here,{r:6.5,dur:14});own.push({kill(){if(!u.done){u.st.drop();u.st2.drop()}}});u.air=keep(coat(g,()=>p.bone('hand_r'),{dur:6}));u.sky=skyHole(g,here);u.rain=hang(g,here);
    u.mood=g.arena.mood?.({grey:1,dark:.46,in:.9,hold:true});g.sound('m5drain',null,{gain:.9});c.at(1.0,()=>duck(.3,1.2));for(const[t,v]of[[.7,1.1],[1.75,1.8],[2.7,2.4]])c.at(t,()=>g.sound('m5heart',null,{gain:v*.7}));
    // his heel settles, and the street gives way under a bare foot
    c.at(.3,()=>{g.sound('m5foot',p.pos,{gain:1.3});g.fx.shake(.5,p.pos);g.fx.burst(p.pos,{n:16,color:'#8d8378',speed:3.4,size:.045,gravity:-12,life:.7,bright:.8,jitter:.35,dir:UP,spread:.9});dustAt(p.pos.x,p.pos.z,{n:4,size:.16,speed:2.4,life:.6})});c.at(1.3,()=>g.sound('m5sky',null,{gain:1.1}));
    for(let i=0;i<10;i++)c.at(1.2+i*.15,()=>{g.fx.shake(.12+i*.03,p.pos);if(i%3===0)g.fx.ring(p.pos,{color:'#8cc8ff',from:7,to:.5,dur:.45,opacity:.5})});
    c.at(2.72,()=>{duck(.05,.12);g.fx.shakeAmt=0});c.at(DARK+.1,()=>{duck(1,.01);g.sound('m5heart',null,{gain:2.6})});c.at(DARK+.27,()=>g.sound('m5lock',null,{gain:1.1,rate:1.5}));c.at(STRIKE,()=>strike(c));film(u);c.at(WHOLE-.3,()=>p.anim?.stop(.4))},
   on:{skip(){g.film?.skip()},caught(d){if(!calm)return;const from=new V(d.x,p.pos.y,d.z);p.cancel();const f=flat(from.clone().sub(p.pos));p.face=p.yaw=Math.atan2(f.x,f.z);p.state='act';p.lock=.75;p.chain=.55;p.moveMul=0;const id=p.casts;if(p.mine)p.iframes=.75;
     const palm=p.chest.addScaledVector(f,.55);p.anim?.play('gyaku',{speed:.55/p.stat('rate'),fade:.03});g.sound('m5catch',palm);g.fx.flash(palm,{color:ICE,size:1.5,dur:.18});g.fx.ring(palm,{color:ICE,from:.15,to:2.2,dur:.35,up:f});g.fx.ring(p.pos,{color:BLUE,from:.4,to:3.4,dur:.45});if(me()){g.fx.hitstop(.13);screen(g,'lines',{dur:.16,opacity:.5,at:palm})}
     k.at(.133/.55,()=>{if(p.casts!==id)return;const at=p.bone('hand_r');shell(g,at,f,{len:6.5,r0:.15,r1:1.5,dur:.45,rush:6,bands:5});thread(at,f,4,.09);g.impact(at,{color:'#fff',power:1.8,dir:f,sound:'m5snap'});g.fx.shake(.45,at);sweep(g,p,at,f,{len:6.5,r0:.9,r1:1.6,speed:90,dmg:80,push:14,launch:5,stun:1.4,hit:h=>{reel(g,h.target,f,.09,.8);g.impact(h.point,{color:ICE,power:2,dir:f})}})})}},
   onHurt(a,i){if(!calm)return;const at=i.from||p.pos.clone().add(p.forward);k.emit('caught',{x:+at.x.toFixed(2),z:+at.z.toFixed(2)});return false},
   update(dt){dt*=p.stat('rate');for(const b of p.buffs.values())if(b.charge>1)b.charge=1;if(U)ultStep(dt);
    else if(ten){const t=ten.t+=dt,q=Math.min(1,t/.75);ten.k=q*1.5;ten.size=.14+.2*q;ten.st.lift=q;ten.st.still=t>.74;C.cut=0;C.pop=0;C.size=.5;C.set('10%');C.op=Math.max(0,Math.min(1,(t-.45)/.12));if(p.aura)p.aura.power=t<.74?q*1.1:.1}
    else if(C.op>0){C.op=Math.max(0,C.op-dt*8);C.cut=Math.min(1,C.cut+dt*8)}
    if(calm){calm.t+=dt;calm.sh.k=Math.min(.5,calm.t*2);calm.sh.size=1.12+.04*Math.sin(calm.t*5)}},
   late(){C.draw(p,{up:2.15,back:.1,frame:me()&&U&&g.cine?.6:0,k:.20+.05*Math.min(1,Math.max(0,((U?.t||0)-1)/2))});C.m.renderOrder=44;C.m.material.transparent=true},cancel:quiet,hud(){return p.has('calm')?'Calm':''},end(){const busy=p.state==='act';p.cancel();if(busy)p.anim?.stop(.2);C.dispose()}}}
};
