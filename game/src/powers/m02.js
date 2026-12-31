// Sukanemi. Four arms, no patience, and time that tears wherever he goes: claws, cuts without a blade, and wounds that arrive all at once.
import * as T from 'three';import {BANK} from '../sfx.js';import {rip,slit,swipe,Scars,Tear,ripples,smear,pose,warmGhost} from './m02_fx.js';import {screen,dust,reel,flat,floorAt} from './m05_fx.js';import {direct,slow} from '../cine.js';
const V=T.Vector3,RED='#ff2a1a',PALE='#ffb7a4',WARP=1.75,REACH=11,STORM=13;
// the ultimate, in his own time: STOP time stands still, CUTS the first and last cut, BACK he is there again with his back to it, ALL everything lands, OVER
const STOP=1.3,GONE=1.52,CUTS=[1.58,3.92],BACK=4.02,ALL=5.0,OVER=6.85;
BANK.m2claw=s=>{s.noise({d:.12,f:5200,to:1300,q:1.8,g:.3});s.noise({d:.09,f:900,to:300,g:.25,at:.02})};
BANK.m2rip=s=>{s.noise({d:.05,f:6800,g:.4,type:'highpass'});s.noise({d:.16,f:1900,to:260,q:1.3,g:.55});s.tone({f:130,to:42,d:.15,g:.65})};
BANK.m2slit=s=>{s.tone({f:3400,to:900,d:.11,g:.17,type:'sawtooth'});s.noise({d:.07,f:7600,g:.42,type:'highpass'});s.tone({f:90,to:34,d:.22,g:.6,at:.02})};
BANK.m2warp=s=>{[0,.09,.17,.31,.5].forEach((at,i)=>{s.tone({f:420*.62**i,to:120*.62**i,d:.13,g:.4,type:'sawtooth',at});s.noise({d:.07,f:2600*.6**i,to:300,g:.4,at})});s.tone({f:60,to:19,d:1.5,g:.8})};
BANK.m2back=s=>{s.noise({d:.32,f:180,to:5200,q:1.5,g:.4});s.tone({f:40,to:190,d:.3,g:.5,type:'sawtooth'})};
BANK.m2skip=s=>{s.tone({f:1900,to:80,d:.05,g:.35,type:'square'});s.tone({f:70,to:700,d:.05,g:.4,type:'square',at:.05});s.noise({d:.09,f:3800,to:500,g:.4,at:.03})};
BANK.m2growl=s=>{s.tone({f:74,to:52,d:.9,g:.4,type:'sawtooth'});s.tone({f:79,to:49,d:.9,g:.35,type:'sawtooth'});s.noise({d:.8,f:240,to:140,q:3,g:.5})};
BANK.m2all=s=>{s.noise({d:.05,f:8000,g:.9,type:'highpass'});for(let i=0;i<14;i++)s.noise({d:.09,f:6000-i*280,to:700,q:1.4,g:.42,at:.015+i*.022});s.tone({f:120,to:19,d:1.8,g:1});s.noise({d:1.5,f:800,to:45,g:.9,at:.04})};
export default {
 abilities:{
  light:{name:'Claws',short:'Claws',cd:0,desc:'Three wild swipes that leave torn air behind. In warped time every one of them hits again when time comes back.'},
  heavy:{name:'All four',short:'All four',cd:3.5,desc:'Every arm at once, crossed. Tears small enemies off the ground.'},
  q:{name:'Stutter',short:'Stutter',cd:13,desc:'Rips time open: for almost two seconds everything near him is stuck, and only he moves. The cuts he makes meanwhile hang in the air and burst when time snaps back.'},
  e:{name:'Skip',short:'Skip',cd:6,desc:'The moment where he gets there is missing. He is already behind the target, and then the cut arrives. It is made to measure: the bigger the enemy, the deeper it goes.'},
  r:{name:'Stray cuts',short:'Stray cuts',cd:7,desc:'Throws three cuts with no blade. They jump forward through time and slice everything in a line.'},
  ult:{name:'Every cut at once',short:'Every cut',desc:'Time stops dead. He is everywhere, and cut after cut stays hanging in the air. Then he closes his hand, and all of them land in the same instant.'}},
 create(k){const{p,g}=k,tear=new Tear(g);let step=0,W=null,U=null,hidden=false,trail=0,turn=null;warmGhost(p);
  const rate=()=>p.stat('rate'),me=()=>p.id===g.net.id,evt=n=>p.anim?.info(n).events?.hit,left=f=>new V(f.z,0,-f.x),gap=t=>t.pos.clone().sub(p.pos).setY(0).length()-t.solid;
  const slide=(c,t,dur,max=4.5,arm=.75)=>{dur/=rate();if(!t?.enemy||t.dead){c.dash(.8,dur);return}const d=gap(t)-arm;if(d>.05)c.dash(Math.min(d,max),dur,t.pos.clone().sub(p.pos))};
  const show=()=>{if(hidden){hidden=false;p.hide(false)}};
  // a hit in warped time leaves a cut hanging, which goes off when time comes back
  const mark=(e,dmg,at)=>{if(!W||W.over||!W.in.has(e))return false;const m=W.marks.get(e)||{n:0,dmg:0};m.n++;m.dmg+=dmg;m.at=at;W.marks.set(e,m);return true};
  const strike=(at,o,power,quat,r=.95)=>{const once=new Set,f=p.forward;for(const[q,s]of[[at,r],[at.clone().addScaledVector(f,.9),r*.8]])for(const h of g.sphere(p,q,s,{...o,once})){const pt=h.point.lerp(at,.45);g.impact(pt,{color:RED,power,dir:f,sound:'m2rip'});g.fx.burst(pt,{n:6,color:'#3a0503',speed:5,size:.09,life:.5,bright:.5,dir:f});if(mark(h.target,o.dmg,pt)&&quat)W.scars.add(pt.clone().addScaledVector(f,-.15),quat,h.target.type==='giant'?1.9:1.15)}};
  const swing=(f,along,r=1.7,o={})=>{const q=swipe(f,along);rip(g,p.chest.addScaledVector(f,1.15),q,{r,claws:3,...o});return q};
  // ---- Stutter ----
  function warpOn(at){W={t:0,at:at.clone(),in:new Set,marks:new Map,scars:new Scars(g,40),next:0,mood:null,rp:null};const w=W,near=(g.me?.pos||at).distanceTo(at)<20;if(near)w.mood=g.arena.mood?.({tint:'#7a0c04',dark:.5,grey:.35,in:.08,hold:true,dur:.3});
   g.sound('m2warp',at);tear.hit(1,at);g.fx.shake(.8,at);w.rp=ripples(g,at,{r:REACH,dur:WARP+.12});g.fx.ring(at,{color:RED,from:.5,to:REACH,dur:.4});const c=at.clone().setY(at.y+1);
   for(let i=0;i<8;i++){const a=i*.785+.3,d=new V(Math.cos(a),.12+.1*((i*7)%3),Math.sin(a));slit(g,c.clone().addScaledVector(d,1.1),c.clone().addScaledVector(d,3.2+(i%3)*1.2),{w:.1,dur:.4})}}
  function warpStep(dt){const w=W;w.t+=dt;w.scars.u.t.value+=dt;
   if(!w.over){if((w.next-=dt)<=0){w.next=.2;for(const e of g.foes(w.at,REACH)){w.in.add(e);if(WARP-w.t>.1)g.status(p,e,{id:'stun',dur:Math.min(.45,WARP-w.t)})}}
    if(w.t>.25)tear.hit(.10+.12*(Math.floor(w.t*6)%3===0?1:0),w.at);
    if(w.t>=WARP){w.over=true;w.mood?.end(.25);g.sound('m2back',w.at);tear.hit(.9,w.at);g.fx.ring(w.at,{color:PALE,from:REACH,to:.5,dur:.22});const hit=[...w.marks];if(hit.length)k.at(.06,()=>{if(me())g.fx.hitstop(.1);g.sound('m2all',w.at,{gain:.6})});
     for(const[e,m]of hit)k.at(.06,()=>{if(e.dead)return;g.impact(m.at,{color:RED,power:Math.min(3.4,1.6+m.n*.3)});reel(g,e,p.forward,.06+.01*m.n,.8);const s=e.type==='giant'?2.6:1.2,a=g.fx.time.value;for(let i=0;i<3;i++){const v=new V(Math.cos(a+i*2.1),Math.sin(a+i*2.1),Math.sin(a*3+i)).normalize().multiplyScalar(s);slit(g,m.at.clone().sub(v),m.at.clone().add(v),{w:.14})}g.hit(p,e,15+m.dmg*.7,{at:m.at,push:6,launch:4,stun:.6,crit:true,from:p.pos})})}}
   else{const x=w.t-WARP;w.scars.u.blow.value=Math.min(1,Math.max(0,(x-.05)/.07));w.scars.u.gone.value=Math.max(0,(x-.12)/.3);if(x>.5){w.scars.kill();W=null}}}
  // things that are stuck in time shiver on the spot (only on screen)
  const fr=x=>x-Math.floor(x),shiver=set=>{const s=Math.floor(g.fx.time.value*22);for(const e of set)if(!e.dead&&e.root){const r=a=>fr(Math.sin((s+a)*127.1+e.radius*9)*43758.5)-.5,j=r(3)>.12?.1+e.radius*.03:0;e.root.position.x+=r(1)*j;e.root.position.z+=r(2)*j}};
  const warpOff=()=>{if(!W)return;W.mood?.end(.2);W.scars.kill();W.rp?.kill();W=null};
  const ultOff=()=>{if(!U)return;const u=U;U=null;u.mood?.end?.(.35);u.rp?.kill();u.scars.kill();for(const s of u.ghosts)s?.kill?.();tear.hold=0;u.cam?.end();p.buffs.delete('root')};

  // ---- the ultimate ----
  // The camera is as wrong as he is: tilted, cut in the middle of a move, and it stutters whenever time does.
  function film(){const u=U,R=rate(),big=u.big,h=u.t0?.height||1.9,T2={pos:u.at,height:h,get chest(){return u.at.clone().setY(u.at.y+h*.55)}},s=(a,b,from,to,o={})=>({t:(b-a)/R,from,to,...o}),on={on:'target',ghost:true};
   const d=u.cam=direct(g,p,{target:T2,letterbox:true,back:.4,shots:[
    s(0,.42,{o:[.95,.55,1.02],look:'hand_l',fov:30,roll:-16},{o:[.85,.4,1.0],fov:26},{ease:'line',hand:.8}),
    // three jolts: his step, his claws, then nothing but the grin
    s(.42,.72,{o:[-1.5,.75,.22],look:[.5,0,.35],fov:44,roll:9},{fov:41},{ease:'line',hand:1}),
    s(.72,.95,{o:[.75,-.62,.95],look:'hand_r',fov:30,roll:-13},{fov:26},{ease:'line',hand:1}),
    s(.95,STOP,{o:[1.15,-.12,1.42],look:'face',fov:17,roll:15},{o:[1.0,-.08,1.42],fov:11,roll:19},{ease:'in',hand:1,ghost:true}),
    // time stops: one step back, from above, and the ground gives way in rings
    s(STOP,GONE+.12,{o:[-7,4.6,7.2],look:[2,0,.4],fov:44,roll:-21},{o:[-9,6,9.4],fov:64,roll:-9},{ease:'snap'}),
    ...(big?[
     s(GONE+.12,2.35,{o:[-1.0,1.05,.10],look:[0,0,.52],fov:62,roll:13},{o:[-1.1,.85,.08],fov:66,roll:17},{...on,ease:'line'}),
     s(2.35,3.05,{o:[-.42,-.52,.60],look:[0,0,.66],fov:58,roll:-19},{o:[-.46,-.60,.58],fov:52},{...on,ease:'line'}),
     s(3.05,BACK,{o:[.35,-1.35,1.45],look:[0,0,.45],fov:46,roll:11},{o:[.1,-1.6,1.6],fov:54,roll:4},{...on,ease:'line'})]:[
     s(GONE+.12,2.35,{o:[-1.6,1.9,.22],look:[0,0,.62],fov:62,roll:15},{o:[-1.9,1.7,.2],fov:66,roll:19},{...on,ease:'line'}),
     s(2.35,3.05,{o:[-.75,-.95,.98],look:[0,0,.74],fov:52,roll:-20},{o:[-.85,-1.1,.95],fov:46},{...on,ease:'line'}),
     s(3.05,BACK,{o:[.6,-2.6,3.6],look:[0,0,.3],fov:52,roll:12},{o:[.1,-3.2,4.4],fov:60,roll:3},{...on,ease:'line'})]),
    // he has already turned away: only a shape against all that hangs behind him. Nothing moves.
    s(BACK,ALL-.02,{o:[-2.9,-1.0,.5],look:[0,-.35,big?2.2:1.35],fov:58,roll:-5},{o:[-2.3,-.8,.6],look:[0,-.3,big?2:1.35],fov:52,roll:-9},{ease:'line',hand:.2}),
    s(ALL-.02,5.75,{o:[-4.6,1.9,.35],look:[2,-.3,big?3:1.5],fov:big?88:78,roll:10},{o:[-6.6,2.7,.6],fov:big?82:70,roll:4},{ease:'out',hand:1}),
    // and the grin once more, straight at us
    s(5.75,OVER,{o:[-1.2,-.36,1.42],look:'face',fov:24,roll:-8},{o:[-1.1,-.3,1.42],fov:18,roll:-12},{ease:'line',hand:.6,ghost:true})]});
   if(!d.mine)return;const c=d.scene,f=c.f,t0=g.clock,hitch=[0,.02,-.05,.06,-.02,.09];
   // between STOP and BACK the picture only moves in jerks, and now and then it slips back
   c.f=(cam,...a)=>{const now=g.clock,t=(now-t0)*R;if(t>GONE+.15&&t<BACK-.1){const q=Math.floor(t*8.5);g.clock=Math.min(now+.04,Math.max(t0+(GONE+.13)/R,t0+(q/8.5+hitch[q%6])/R))}f(cam,...a);g.clock=now}}
  function burst(){const u=U;if(!u)return;u.done=true;const at=u.at;g.sound('m2all',at,{gain:1.5});g.fx.shakeAmt=0;const near=Math.max(.3,1-(g.me?.pos||at).distanceTo(at)/70);tear.hold=0;tear.hit(.6,at);if(near>.5)tear.neg=.029;g.fx.hitstop(.2);
   k.at(.012,()=>{screen(g,'white',{dur:.2,opacity:.4*near,color:'#ff5a40'});g.fx.shake(1.9*near);slow(g,.3,.45)});u.mood?.end?.(.8);
   for(const h of g.sphere(p,at.clone().setY(at.y+1),STORM,{dmg:640,push:16,launch:11,stun:4,crit:true,meter:0})){const e=h.target,c=e.chest,s=e.type==='giant'?5:1.7;reel(g,e,flat(e.pos.clone().sub(p.pos)),.22,1.6);g.impact(c,{color:RED,power:3.4});for(let i=0;i<(s>2?5:2);i++){const a=i*1.3+.4,v=new V(Math.cos(a)*p.forward.z,Math.sin(a),-Math.cos(a)*p.forward.x).multiplyScalar(s);slit(g,c.clone().sub(v),c.clone().add(v),{w:s>2?.42:.2,dur:.5})}g.fx.burst(c,{n:40,color:RED,color2:PALE,speed:17,size:.07,life:.8,jitter:e.radius});g.fx.burst(c,{n:22,color:'#2a0402',speed:11,size:.16,life:.9,bright:.5,gravity:-9,jitter:e.radius})}
   for(let i=0;i<3;i++)k.at(.01+i*.05,()=>g.fx.ring(at,{color:i%2?PALE:RED,from:1,to:STORM+i*4,dur:.6}));
   const E=[];for(let i=0;i<40;i++){const a=i/40*6.283,q=new V(Math.cos(a),0,Math.sin(a)),w=at.clone().addScaledVector(q,2+(i%5)*2);E.push({at:w.setY(floorAt(g,w.x,w.z,at.y)+.3),v:q.multiplyScalar(9+(i%4)*4).setY(2+(i%3)),s:1.3+(i%4)*.35,d:.02,l:1.3+(i%5)*.25})}dust(g,E,{color:'#6d5750',dark:'#2a1c1a',opacity:.7})}
  function ultStep(dt){const u=U,t=u.t+=dt*rate();u.scars.u.t.value+=dt*rate();if(u.stopped&&!u.done)shiver(u.held);if(t>STOP&&!u.done)tear.hold=t<BACK?.07+.08*(Math.floor(t*9)%2):t<BACK+.3?.05:0;
   if(u.done){const x=(u.x=(u.x||0)+dt);u.scars.u.blow.value=Math.min(1,x/.05);u.scars.u.gone.value=Math.max(0,(x-.1)/.45);if(x>.6)u.scars.kill();if(t>OVER)U=null}}

  return{clips:['claw_r','claw_l','claw_x','lunge_slash','storm','taunt_grin'],
   prep:{e(aim){const t=aim.target?.enemy&&!aim.target.dead&&gap(aim.target)<16?aim.target:null,d=flat((t?t.pos.clone():aim.point.clone()).sub(p.pos)),R=v=>v.map(x=>+x.toFixed(2));if(!t){const w=g.col.ray(p.chest,d,8.5)-.6,q=p.pos.clone().addScaledVector(d,Math.max(0,w));return{to:R([q.x,g.col.ground(q.x,q.z,p.pos.y+.6,.5),q.z]),f:Math.atan2(d.x,d.z)}}
     for(const a of[0,.6,-.6,1.2,-1.2,1.9,-1.9,2.6]){const v=d.clone().applyAxisAngle(new V(0,1,0),a),q=t.pos.clone().addScaledVector(v,t.solid+1.15),w=q.clone();w.y=t.pos.y;g.col.push(w,.4,1.7);if(w.distanceTo(q)>.35)continue;const y=g.col.ground(q.x,q.z,t.pos.y+1,.5);if(Math.abs(y-t.pos.y)>1.3)continue;return{to:R([q.x,y,q.z]),f:Math.atan2(t.pos.x-q.x,t.pos.z-q.z)}}return{to:R(p.pos.toArray()),f:Math.atan2(d.x,d.z)}}},
   light(c){const i=step++%3,n=['claw_r','claw_l','lunge_slash'][i],hit=evt(n)||.14;c.play(n,{chain:hit+(i===2?.2:.12)});slide(c,c.target,hit*.95,i===2?6:4.5);c.at(hit*.4,()=>g.sound('m2claw',p.pos,{rate:1-i*.12}));
    c.at(hit-.03,()=>{const f=p.forward,L=left(f),along=i===0?L.clone().setY(-.75):i===1?L.clone().multiplyScalar(-1).setY(.8):new V(0,1,0).addScaledVector(L,.35);c.q=swing(f,along,i===2?2.5:2,{claws:i===2?4:3,dur:i===2?.42:.34})});
    c.at(hit,()=>{const f=p.forward,at=p.bone(i===1?'hand_l':'hand_r').addScaledVector(f,.25);at.y=Math.max(at.y,p.pos.y+.9);strike(at,{dmg:i===2?18:12,push:i===2?5:1.5,launch:i===2?3:0,stun:.2},i===2?1.7:.9,c.q,i===2?1.15:.95)})},
   heavy(c){const hit=evt('claw_x')||.25;c.play('claw_x',{chain:hit+.2});c.at(.05,()=>slide(c,c.target,hit-.05,5));c.at(.12,()=>g.sound('m2claw',p.pos,{rate:.7}));c.at(hit-.03,()=>{const f=p.forward,L=left(f);c.q=swing(f,L.clone().setY(-.9),2.35,{dur:.44});swing(f,L.clone().multiplyScalar(-1).setY(-.9),2.35,{dur:.44})});
    c.at(hit,()=>{const f=p.forward,at=p.chest.addScaledVector(f,.95);if(me())g.fx.hitstop(.05);tear.hit(.2,at);strike(at,{dmg:38,push:11,launch:5,stun:.7},2.3,c.q,1.35);g.fx.shake(.4,at);g.fx.burst(p.pos.clone().addScaledVector(f,1.2),{n:8,kind:'smoke',color:'#4a3a36',size:.35,speed:2.5,gravity:0,life:.7})})},
   q(c){c.play('taunt_grin',{speed:2.4,chain:.24,lock:.34,fade:.04});g.sound('m2growl',p.pos,{rate:1.4});p.aura&&(p.aura.power=1.6);c.at(.16,()=>{warpOff();warpOn(p.pos);g.buff(p,p,{id:'warp',dur:WARP,rate:1.25,speed:1.2,take:.5,steady:0});if(me())g.fx.hitstop(.08)})},
   e(c){c.free=true;const old=p.pos.clone(),t=c.target?.enemy&&!c.target.dead?c.target:null,to=new V(...c.d.to),ps=pose(p),d=flat(to.clone().sub(old));smear(g,p,{ps,at:old,dur:.7,dir:d,hold:.3,hot:.1});if(old.distanceTo(to)>4)smear(g,p,{ps,at:old.clone().lerp(to,.5),dur:.3,dir:d});g.sound('m2skip',old);tear.hit(.5,to);g.fx.burst(old.clone().setY(old.y+1),{n:14,color:RED,color2:'#3a0503',speed:3,jitter:.4,life:.4});
    if(p.mine){p.iframes=Math.max(p.iframes,.45);g.warp(p,p,to,c.d.f)}p.face=p.yaw=c.d.f;if(me()&&t&&!g.lockOn)turn={t:.2,to:c.d.f+Math.PI};
    // the strike itself is missing: he is already in the last pose of it
    c.play('lunge_slash',{fade:.001,lock:.5,chain:.34});const A=p.anim?.act;if(A?.n==='lunge_slash'){A.a.time=.31;A.left-=.31}
    k.at(.26,()=>{if(!t||t.dead)return;const big=t.type==='giant',f=flat(t.pos.clone().sub(to)),L=left(f),c0=big?t.pos.clone().setY(t.pos.y+4.6):t.chest,s=big?5.6:Math.max(1.1,t.height*.85),v=L.clone().multiplyScalar(.8).setY(.62).normalize().multiplyScalar(s);slit(g,c0.clone().sub(v),c0.clone().add(v),{w:big?.5:.2,dur:.55});for(let i=0;i<3;i++){const o=new V(0,(i-1)*s*.28,0),q=L.clone().multiplyScalar(i%2?-1:1).setY(.25+i*.2).normalize().multiplyScalar(s*.62);slit(g,c0.clone().add(o).sub(q),c0.clone().add(o).add(q),{w:big?.2:.09,dur:.36})}
     const at=big?c0.clone().addScaledVector(f,-t.radius*.6):c0,dmg=42+Math.min(48,t.maxHp*.0055);g.impact(at,{color:RED,power:big?3:2.2,sound:'m2slit'});g.fx.burst(at,{n:24,color:RED,color2:PALE,speed:11,size:.05,life:.5,jitter:big?1.4:.3});reel(g,t,f,.1,.8);tear.hit(.25,at);if(me())g.fx.hitstop(.07);mark(t,dmg,at);g.hit(p,t,dmg,{at,push:5,launch:4,stun:.8,crit:true,from:to})})},
   r(c){const hit=evt('claw_l')||.13;c.play('claw_l',{chain:.5,lock:.62});c.at(.35,()=>p.anim?.play('claw_r',{speed:1}));const once=[new Set,new Set,new Set];
    for(let i=0;i<3;i++)c.at(hit+i*.17,()=>{const t=c.target,ok=t&&!t.dead&&t.pos,dir=(ok?t.pos.clone().setY(t.type==='giant'?p.pos.y+1.2:t.pos.y+t.height*.55):c.point.clone()).sub(p.chest).normalize();dir.y=Math.max(-.25,Math.min(.5,dir.y));dir.normalize();const from=p.chest.addScaledVector(dir,.6),max=Math.min(24,g.col.ray(from,dir,24)),along=left(flat(dir)).applyAxisAngle(dir,[.5,-.6,0][i]).multiplyScalar(i%2?-1:1),q=swipe(dir,along);g.sound('m2claw',from,{rate:.8+i*.1});swing(flat(dir),along,1.5,{claws:3,dur:.2});
      // it does not fly: it is here, then further on, then further on again
      for(let j=0;j<7;j++){const d=1.2+j*3.3;if(d>max+1)break;k.at(j*.045+(j>2?.03:0),()=>{const at=from.clone().addScaledVector(dir,d),r=1.7+j*.12,o={dmg:22,push:3,stun:.3,once:once[i]};rip(g,at,q,{r,claws:1,dur:.24,seed:4+i});if(j%2)g.fx.burst(at,{n:4,color:RED,color2:'#3a0503',speed:3,jitter:.8,life:.3,gravity:0});for(const h of[...g.sphere(p,at,1.5,o),...g.sphere(p,at.clone().addScaledVector(dir,-1.6),1.4,o)]){const w=along.clone().multiplyScalar(h.target.type==='giant'?2.6:1.2);slit(g,h.point.clone().sub(w),h.point.clone().add(w),{w:.13});g.impact(h.point,{color:RED,power:1.5,dir,sound:'m2slit'});if(mark(h.target,22,h.point))W.scars.add(h.point,q,1.6)}})}})},
   ult(c){warpOff();const t=c.target?.enemy&&!c.target.dead?c.target:null,far=t?t.pos.clone():p.pos.clone().addScaledVector(p.forward,5),R=rate();if(far.distanceTo(p.pos)>22)far.copy(p.pos).addScaledVector(flat(far.clone().sub(p.pos)),14);U={t:0,at:far,big:t?.type==='giant',scars:new Scars(g,64),ghosts:[],held:new Set,mood:null,f:p.forward,t0:t};const u=U;
    c.play('taunt_grin',{speed:.72,lock:OVER});g.buff(p,p,{id:'root',dur:OVER/R,take:.2,steady:0});g.sound('m2growl',null,{gain:1.2});p.aura&&(p.aura.power=2.5);film();
    c.at(.3,()=>u.mood=g.arena.mood?.({tint:'#5a0702',dark:.72,grey:.5,in:.6,hold:true}));for(const s of[.42,.72,1.0])c.at(s,()=>{tear.hit(.34,p.pos);g.fx.shake(.3,p.pos);g.sound('m2skip',p.pos,{gain:.5+s*.4,rate:1.3-s*.5});g.fx.ring(p.pos,{color:RED,from:.3,to:3+s*2,dur:.3})});
    c.at(STOP,()=>{u.stopped=true;for(const e of g.foes(u.at,STORM)){u.held.add(e);g.status(p,e,{id:'stun',dur:(ALL-STOP)/R+.6})}g.sound('m2warp',null,{gain:1.2});tear.hit(1,u.at);g.fx.shake(1,u.at);u.rp=ripples(g,u.at,{r:STORM,dur:(ALL-STOP)/R});g.fx.ring(u.at,{color:RED,from:.5,to:STORM,dur:.45});if(me())g.fx.hitstop(.1)});
    c.at(GONE,()=>{smear(g,p,{dur:.5,hold:.2,dir:p.forward});hidden=true;p.hide(true);p.anim?.play('storm',{loop:true,speed:1.4})});
    const H=t?t.height:2;for(let i=0;i<48;i++)c.at(CUTS[0]+(CUTS[1]-CUTS[0])*(i/47)**.8,()=>{const e=i/47,a=c.rnd()*6.283,grow=u.big?2.4+e*3.6:1+e*6,rr=grow*Math.sqrt(.25+.75*c.rnd()),y=.4+c.rnd()*(u.big?H*.82:2.6),D=u.big&&i%3!==2?2.3+c.rnd()*.7:rr,at=new V(u.at.x+Math.sin(a)*D,u.at.y+y,u.at.z+Math.cos(a)*D),fr=at.clone().sub(p.pos).dot(u.f);
      // nothing may hang between him and the camera
      if(fr<2.4)at.addScaledVector(u.f,(2.4-fr)*1.6);
      const out=new V(Math.sin(a),(c.rnd()-.5)*.5,Math.cos(a)).normalize(),along=new V(out.z,0,-out.x).applyAxisAngle(out,c.rnd()*6.283);u.scars.add(at,swipe(out,along),(u.big?2.6:1.5)+c.rnd()*(u.big?2.2:1)+e*.6);if(i%3===0)g.sound('m2slit',at,{rate:.8+(i%5)*.15,gain:.5});g.fx.burst(at,{n:3,color:RED,speed:3,life:.35,gravity:0});
      if(i%4===0){const d=u.big?3.4+(i%3):1.5+e*4,w=new V(u.at.x+Math.sin(a)*d,0,u.at.z+Math.cos(a)*d);w.y=Math.max(floorAt(g,w.x,w.z,u.at.y),u.at.y)+(u.big?(i%5)*1.2:0);u.ghosts.push(smear(g,p,{at:w,face:a+Math.PI,dur:.42/R,hold:.35,hot:.12,dir:new V(Math.cos(a),0,-Math.sin(a))}))}});
    // he turns his back on it, everything hangs, he closes his hand
    c.at(BACK,()=>{c.free=true;show();p.face=p.yaw=p.face+Math.PI;p.anim?.play('taunt_grin',{speed:.55,fade:.01});const A=p.anim?.act;if(A?.n==='taunt_grin'){A.a.time=.28;A.left-=.35}g.sound('m2skip',p.pos,{gain:.8});tear.hit(.7,p.pos);p.aura&&(p.aura.power=.6)});
    c.at(BACK+.35,()=>g.sound('m2growl',p.pos,{gain:.5,rate:.7}));c.at(ALL,()=>{p.anim?.play('taunt_grin',{speed:.5,fade:.1});p.aura&&(p.aura.power=0);burst()})},
   update(dt){tear.update(dt);if(W)warpStep(dt);if(W&&!W.over)shiver(W.in);if(U)ultStep(dt);if(p.aura&&!U)p.aura.power=W&&!W.over?1.4:0;if(turn&&me()){const q=Math.min(1,dt/turn.t);g.camYaw+=Math.atan2(Math.sin(turn.to-g.camYaw),Math.cos(turn.to-g.camYaw))*q;if((turn.t-=dt)<=0)turn=null}
    if(W&&!W.over&&p.speed>1.5&&(trail-=dt)<0){trail=.085;smear(g,p,{dur:.3,dir:flat(p.vel.lengthSq()>.1?p.vel:p.forward).multiplyScalar(-1)})}},
   cancel(){show();ultOff()},hud(){return W&&!W.over?'Time is torn':''},end(){show();ultOff();warpOff();if(p.aura)p.aura.power=0;p.buffs.delete('warp');tear.dispose()}}}
};
