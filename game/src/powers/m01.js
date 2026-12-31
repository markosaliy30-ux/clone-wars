// Emilio. No tricks and no other self to call on: he is simply twice as good. Whatever he does with all his heart happens a second time, one beat later, in gold.
import * as T from 'three';import {BANK} from '../sfx.js';import {echo,still,streak,flare,silhouette,warmGhost} from './m01_fx.js';import {direct,slow} from '../cine.js';import {shell,cracks,dust,reel,flat,floorAt} from './m05_fx.js';
const V=T.Vector3,GOLD='#ffb63c',PALE='#ffe6b0',DOUBLE=5;
BANK.m1hit=s=>{s.noise({d:.05,f:2600,to:700,g:.5});s.tone({f:170,to:58,d:.13,g:.75});s.noise({d:.1,f:420,g:.3,at:.01})};
BANK.m1echo=s=>{s.tone({f:660,d:.55,g:.16});s.tone({f:990,d:.45,g:.1,at:.01});s.tone({f:1485,d:.3,g:.05,at:.015});s.tone({f:120,to:38,d:.3,g:.8});s.noise({d:.08,f:3400,to:900,g:.4})};
BANK.m1whip=s=>{s.noise({d:.13,f:900,to:3600,q:1.4,g:.28})};
BANK.m1ready=s=>{s.tone({f:330,to:440,d:.35,g:.14});s.tone({f:495,to:660,d:.4,g:.1,at:.05});s.noise({d:.3,f:500,to:2600,q:2,g:.14})};
BANK.m1block=s=>{s.tone({f:880,d:.5,g:.2});s.tone({f:1318,d:.4,g:.13});s.noise({d:.04,f:5200,g:.45,type:'highpass'});s.tone({f:200,to:90,d:.12,g:.5})};
BANK.m1end=s=>{s.noise({d:.06,f:5000,g:.8,type:'highpass'});s.tone({f:110,to:22,d:1.5,g:1});s.noise({d:1.1,f:1300,to:60,g:.8,at:.02});[330,495,660,990].forEach((f,i)=>s.tone({f,d:1.8-i*.25,g:.15-i*.025,at:.03+i*.015}))};
export default {
 abilities:{
  light:{name:'One, two, three',short:'Combo',cd:0,desc:'Elbow, straight, back elbow. Clean and quick, and each one steps in.'},
  heavy:{name:'Second beat',short:'2nd beat',cd:3.5,desc:'One honest punch. A moment later his golden echo lands it again, harder.'},
  q:{name:'Straight through',short:'Dash',cd:6,desc:'Dashes fist first through everything in front of him. The echo runs the same line right behind him.'},
  e:{name:'Not today',short:'Counter',cd:8,desc:'Raises his guard for a moment. Whoever hits it gets both answers, his and the echo\'s, and takes more damage for a while.'},
  r:{name:'Double time',short:'x2 time',cd:15,desc:'Five seconds of moving and hitting faster. His echo joins in on every normal hit.'},
  ult:{name:'Twice Emilio',short:'Twice',desc:'His echo steps out and stands across from him. They hit from both sides at once, faster and faster, and meet in the middle with one last punch.'}},
 create(k){const{p,g}=k;let step=0,guard=0,U=null,dbl=0,img=0;const live=new Set;warmGhost(p);
  const rate=()=>p.stat('rate'),me=()=>p.id===g.net.id,evt=n=>p.anim?.info(n).events?.hit,left=f=>new V(f.z,0,-f.x),gap=t=>t.pos.clone().sub(p.pos).setY(0).length()-t.solid;
  const twin=o=>{for(const e of live)if(e.over)live.delete(e);const e=echo(g,p,o);if(e)live.add(e);return e};
  const slide=(c,t,dur,max=4)=>{dur/=rate();if(!t?.enemy||t.dead){c.dash(.7,dur);return}const d=gap(t)-.75;if(d>.05)c.dash(Math.min(d,max),dur,t.pos.clone().sub(p.pos))};
  const strike=(at,f,o,power,{gold=false,r=.9}={})=>{const once=new Set,out=[];for(const[q,s]of[[at,r],[at.clone().addScaledVector(f,.9),r*.8]])for(const h of g.sphere(p,q,s,{...o,once})){const pt=h.point.lerp(at,.4);out.push(h);g.impact(pt,{color:gold?GOLD:'#fff',power,dir:f,sound:gold?'m1echo':'m1hit'});flare(g,pt,{r:.75+power*.42,twin:gold?1:0});g.fx.burst(pt,{n:4+power*4,color:GOLD,color2:PALE,speed:4+power*2,size:.028,life:.4,dir:f});if(gold&&power>1.8)reel(g,h.target,f,.06,.6)}return out};
  const fist=(b,o)=>streak(g,()=>p.hideBody?null:p.bone(b),o);
  const ultOff=()=>{if(!U)return;U.mood?.end?.(.3);U.light?.();U.twin?.kill();U.cam?.end();U=null;p.ghost=false;p.buffs.delete('twice')};

  // ---- the ultimate ----
  const T0=1.35,N=14,LAST=4.35,OVER=6.05;const when=i=>{const x=i/(N-1);return T0+.06+1.98*(1.35*x-.35*x*x)};
  const spot=(u,a,y=0)=>{const q=u.at.clone().add(new V(Math.sin(a)*u.R,0,Math.cos(a)*u.R));q.y=floorAt(g,q.x,q.z,u.at.y);return q};
  function goTo(u,a,dur){u.a=a;const q=spot(u,a),d=q.clone().sub(p.pos).setY(0),l=d.length();if(l>.05){p.dashV={v:d.multiplyScalar(1/dur),t:dur}}p.face=p.yaw=a+Math.PI}
  const blow=(u,at,f,gold,i)=>{const b=u.big?2.1:1.1;g.sound(gold&&i%3===0?'m1echo':'m1hit',at,{rate:.95+i*.03});g.fx.flash(at,{color:gold?GOLD:PALE,size:.8+i*.03,dur:.09});flare(g,at,{r:b*(.62+i*.025),dur:.2,twin:0});g.fx.shake(.1+i*.012,at);g.fx.burst(at,{n:6,color:GOLD,color2:PALE,speed:8,size:.03,life:.35,dir:f});if(u.t&&!u.t.dead){g.hit(p,u.t,gold?9:12,{at,meter:0,stun:.4,from:p.pos});if(i%2)reel(g,u.t,f,.045,.3)}else g.sphere(p,at,1.1,{dmg:gold?9:12,meter:0,stun:.4})};
  // Everything in balance: he and his echo always stand the same distance from the middle of the picture, and every cut falls on a punch.
  function film(){const u=U,R=rate(),big=u.big,H=big?1:1.8,T2={pos:u.at,height:H,get chest(){return u.at.clone().setY(u.at.y+1.2)}},s=(a,b,from,to,o={})=>({t:(b-a)/R,from,to,...o}),on={on:'target'},D=big?1.9:1,q=x=>x*D/H,room=u.t?Math.max(1.5,gap(u.t)-.5):3;
   // side view: o = [along the punch, distance to the side, height]
   const side=(d,z,l,fov,x={})=>({o:[0,q(d),z/H],look:[0,0,l/H],fov,...x});
   u.cam=direct(g,p,{target:T2,letterbox:true,back:.45,shots:[
    s(0,.55,{o:[.95,.42,1.42],look:'hand_r',fov:22},{o:[.88,.36,1.42],fov:19},{ease:'line',hand:.2}),
    s(.55,T0,{o:[Math.min(room,3.3),-.475,1.15],look:[0,-.475,1.22],fov:room<2.4?58:40},{o:[Math.min(room,3.3)-.3,-.475,1.2],fov:room<2.4?54:35},{ease:'line'}),
    s(T0,when(4)-.02,side(4.4,1.2,1.15,46),side(4.1,1.2,1.15,44),{...on,ease:'line'}),
    s(when(4)-.02,when(8)-.02,side(3.3,.55,1.35,46),side(3.05,.5,1.35,43),{...on,ease:'line'}),
    s(when(8)-.02,3.42,side(4.6,2.5,1.0,40),side(3.5,1.9,1.1,38),{...on,ease:'in'}),
    // both step back. One breath, dead centre.
    s(3.42,LAST-.12,side(6.8,.75,1.35,50),side(6.2,.8,1.3,46),{...on,ease:'line'}),
    s(LAST-.12,LAST+.09,side(4.3,1.1,1.2,48),{}, on),
    s(LAST+.09,5.15,{o:[-q(2.6),q(3.9),.35/H],look:[0,0,(big?2.4:1.5)/H],fov:86},{o:[-q(4.4),q(6.2),3/H],look:[0,0,1.2/H],fov:70},{...on,ease:'out',hand:.6}),
    s(5.15,OVER,{o:[-.85,-1.5,1.36],look:[0,.05,1.34],fov:38},{o:[-.8,-1.3,1.36],fov:34},{ease:'line',hand:.3})]})}
  // the two punches meet: one frame of pure shape, and only then the light
  function meet(){const u=U;if(!u)return;g.fx.shakeAmt=0;g.sound('m1block',null,{gain:.9,rate:.5});u.light=silhouette(g,[p.root,u.t?.root,u.twin?.mesh].filter(Boolean));g.fx.hitstop(.24);k.at(.02,()=>{u.light();if(U===u)finish()})}
  function finish(){const u=U;if(!u)return;u.done=true;u.twin?.kill();const at=u.at.clone().setY(u.at.y+(u.big?1.7:1.2)),near=Math.max(.25,1-(g.me?.pos||at).distanceTo(at)/60);g.sound('m1end',at,{gain:1.4});g.fx.hitstop(.06);slow(g,.3,.4);u.mood?.end?.(1.1);
   flare(g,at,{r:u.big?7.5:5,dur:.6,needles:17});flare(g,at,{r:u.big?3.6:2.4,dur:.4,needles:9});k.at(.012,()=>{g.fx.flash(at,{color:PALE,size:u.big?6:4,dur:.2});g.fx.shake(1.5*near);for(const s of[1,-1]){const d=p.forward.multiplyScalar(s);shell(g,at,d,{len:5,r0:.2,r1:1.3,dur:.4,color:GOLD,rush:6,bands:3,power:.8})}});
   for(let i=0;i<2;i++)k.at(.02+i*.11,()=>g.fx.ring(u.at,{color:i?GOLD:PALE,from:.8,to:9,dur:.55}));cracks(g,u.at.clone().setY(floorAt(g,u.at.x,u.at.z,u.at.y)),{r:u.big?6:4,dur:2.6,color:GOLD,grow:.12});g.fx.burst(at,{n:70,color:GOLD,color2:PALE,speed:15,size:.05,life:.9});
   for(const h of g.sphere(p,at,u.big?4.5:5,{dmg:330,push:15,launch:9,stun:2.2,crit:true,meter:0}))reel(g,h.target,p.forward,.16,1.2);
   const E=[];for(let i=0;i<22;i++){const a=i/22*6.283,q=new V(Math.cos(a),0,Math.sin(a)),w=u.at.clone().addScaledVector(q,1.2);E.push({at:w.setY(floorAt(g,w.x,w.z,u.at.y)+.25),v:q.multiplyScalar(7+(i%3)*3).setY(1+(i%2)),s:.9+(i%4)*.25,d:.02,l:1+(i%4)*.2})}dust(g,E,{color:'#a08a68',dark:'#4a3c2c',opacity:.55});
   // embers that settle after the light is gone
   k.at(.35,()=>g.fx.burst(at,{n:26,color:GOLD,color2:PALE,speed:1.2,gravity:-.6,drag:.8,size:.03,life:1.6,jitter:2.2}))}

  return{clips:['eb_1','eb_2','eb_3','haymaker_r','oi','guard','sent_l','sent_r','punch_l','punch_r','hook_l','uppercut_r'],
   light(c){const i=step++%3,n=['eb_1','eb_2','eb_3'][i],hit=evt(n)||.13,b=i===0?'hand_l':'hand_r';c.play(n,{chain:hit+(i===2?.2:.1)});slide(c,c.target,hit*.95);fist(b,{w:.055,dur:.26,color:dbl>0?GOLD:'#e8c98a'});c.at(.03,()=>g.sound('m1whip',p.pos));let e=null;if(dbl>0){const S=left(p.forward).multiplyScalar(i%2?-.7:.7);e=twin({delay:.13,len:hit/rate()+.1,off:(at,face)=>({at:at.add(S),face:face+(i%2?.5:-.5)}),fade:.14})}
    c.at(hit,()=>{const f=p.forward,at=p.bone(b).addScaledVector(f,.2);at.y=Math.max(at.y,p.pos.y+1);strike(at,f,{dmg:i===2?18:12,push:i===2?6:1.5,launch:i===2?2.5:0,stun:.2},i===2?1.6:.8);if(e)k.at(.13,()=>strike(at.clone().add(new V(0,.15,0)),f,{dmg:i===2?9:6,stun:.15,push:1},.9,{gold:true}))})},
   heavy(c){const S=1.45,hit=(evt('haymaker_r')||.467)/S,D=.27;c.play('haymaker_r',{speed:S,chain:hit+.2});g.sound('m1ready',p.pos,{rate:1.5,gain:.6});c.at(.06,()=>slide(c,c.target,hit-.08,4.5));c.at(hit*.45,()=>{fist('hand_r',{w:.09,dur:.36});g.sound('m1whip',p.pos,{rate:.8})});const f0=p.forward,L=left(f0).multiplyScalar(-.75);twin({delay:D,len:hit/rate()+.16,off:(at,face)=>({at:at.add(L),face:face+.35})});
    c.at(hit,()=>{const f=p.forward,at=p.bone('hand_r').addScaledVector(f,.2);at.y=Math.max(at.y,p.pos.y+1.05);const got=strike(at,f,{dmg:17,push:0,stun:.5},1.4,{r:1.05});if(me()&&got.length)g.fx.hitstop(.04);
     // the punch that arrives late
     k.at(D,()=>{const q=at.clone().addScaledVector(f,.15);if(me()&&got.length)g.fx.hitstop(.08);strike(q,f,{dmg:23,push:12,launch:5,stun:.8,crit:true},2.5,{gold:true,r:1.3});shell(g,q,f,{len:2.8,r0:.1,r1:.8,dur:.28,color:GOLD,rush:6,bands:3,power:.7});g.fx.shake(.35,q)})})},
   q(c){const hit=evt('oi')||.2,D=.2;c.play('oi',{chain:.36,lock:.5});const t=c.target,f=t?.enemy&&!t.dead&&gap(t)<12?flat(t.pos.clone().sub(p.pos)):p.forward;p.face=p.yaw=Math.atan2(f.x,f.z);c.free=true;const from=p.chest,len=Math.max(.6,Math.min(t?.type==='giant'?Math.max(1,Math.min(7,gap(t)-.5)):7,g.col.ray(from,f,7.6)-.6)),dur=.17/rate();g.sound('m1ready',p.pos,{rate:2,gain:.5});still(g,p,{dur:.22,op:.5});if(t?.type!=='giant')p.ghost=true;
    twin({delay:D,len:.32,hot:.12});c.at(.04,()=>{c.dash(len,dur,f);if(p.mine)p.iframes=Math.max(p.iframes,.22);fist('hand_r',{w:.12,dur:.4,keep:.24});g.sound('m1whip',p.pos,{rate:.7,gain:1.4});dust(g,[0,1,2,3].map(i=>({at:p.pos.clone().setY(p.pos.y+.2),v:f.clone().multiplyScalar(-2-i).setY(.6),s:.5,d:.02*i,l:.6})),{color:'#a08a68',opacity:.4})});
    const line=(o,gold)=>{const once=new Set;let n=0;for(let j=0;j<=5;j++){const q=from.clone().addScaledVector(f,len*j/5+.45);for(const h of g.sphere(p,q,1.05,{...o,once})){n++;const pt=h.point;g.impact(pt,{color:gold?GOLD:'#fff',power:gold?2:1.5,dir:f,sound:gold?'m1echo':'m1hit'});flare(g,pt,{r:gold?1.7:1.2,twin:gold?1:0});if(gold)reel(g,h.target,f,.05,.5)}}return n};
    c.at(.04+.17*.75,()=>{if(line({dmg:28,push:2,stun:.45})&&me())g.fx.hitstop(.05)});k.at(.04/rate()+dur*.75+D,()=>{if(line({dmg:27,push:8,launch:4,stun:.6,crit:true},true)&&me())g.fx.hitstop(.06)});c.at(.3,()=>p.ghost=false)},
   e(c){c.play('guard',{lock:1,chain:.99,fade:.06});guard=1/rate();g.sound('m1ready',p.pos);p.aura&&(p.aura.power=1.2);const at=p.chest.addScaledVector(p.forward,.45);g.fx.ring(at,{color:GOLD,from:.9,to:.35,dur:.22,up:p.forward});g.fx.ring(p.pos,{color:GOLD,from:.3,to:1.4,dur:.3})},
   r(c){c.play('guard',{lock:.3,chain:.24,fade:.05});g.sound('m1ready',p.pos,{rate:1.2,gain:1.3});c.at(.12,()=>{dbl=DOUBLE;g.buff(p,p,{id:'double',dur:DOUBLE,rate:1.3,speed:1.35});for(let i=0;i<2;i++)k.at(i*.12,()=>g.fx.ring(p.pos,{color:i?PALE:GOLD,from:.3,to:2.6,dur:.35}));flare(g,p.chest,{r:1.1,dur:.35});g.fx.burst(p.pos,{n:16,color:GOLD,color2:PALE,speed:2,gravity:2,size:.03,life:.7,jitter:.5})})},
   ult(c){const t=c.target?.enemy&&!c.target.dead&&gap(c.target)<18?c.target:null,at=t?t.pos.clone():p.pos.clone().addScaledVector(p.forward,2.2),D=OVER/rate();if(dbl>0){dbl=Math.max(dbl,D+.1);const b=p.buffs.get('double');if(b)b.left=Math.max(b.left,D+.1)}const f=p.forward,a0=Math.atan2(-f.x,-f.z);U={clock:0,at,t,big:t?.type==='giant',R:t?t.solid+.95:1.1,a:a0,mood:null,done:false};const u=U;c.free=true;p.ghost=true;
    c.play('guard',{lock:OVER,fade:.08});g.buff(p,p,{id:'twice',dur:D,take:.2,steady:0});g.sound('m1ready',p.pos,{gain:1.4,rate:.8});if(p.aura)p.aura.power=1.8;film();c.at(.35,()=>u.mood=g.arena.mood?.({tint:'#8a5a18',dark:.5,grey:.25,in:.5,hold:true}));if(t)g.status(p,t,{id:'stun',dur:(LAST+.4)/rate()});
    // the echo steps out of him, then takes the place across from him
    const S=left(f),dly=.07;c.at(.55,()=>{g.sound('m1echo',p.pos,{gain:.6});flare(g,p.chest,{r:.8,dur:.3,twin:0})});
    c.at(.56,()=>{u.twin=twin({delay:dly,len:(LAST-.42)/rate(),hot:.12,fade:.12,off:(q,face)=>{const o=Math.min(1,Math.max(0,(u.clock-.62)/.42)),w=o*o*(3-2*o);if(u.clock<T0-.08)return{at:q.addScaledVector(S,-.95*w),face};const m=Math.min(1,(u.clock-T0+.08)/.08),r=u.at.clone().multiplyScalar(2).sub(q).setY(q.y);r.y=floorAt(g,r.x,r.z,u.at.y);return{at:q.addScaledVector(S,-.95).lerp(r,m),face:m<.5?face:face+Math.PI}}});});
    const C=[['punch_l','hand_l'],['punch_r','hand_r'],['hook_l','hand_l'],['uppercut_r','hand_r'],['sent_l','hand_l'],['sent_r','hand_r'],['eb_2','hand_r']];
    c.at(T0-.1,()=>goTo(u,a0,.09/rate()));
    for(let i=0;i<N;i++){const[n,b]=C[i%C.length],w=when(i),h=evt(n)||.15,sp=1.5+i*.05,pre=Math.min(.1,h/sp);c.at(Math.max(T0-.02,w-pre),()=>{p.anim?.play(n,{speed:sp,fade:.03});const A=p.anim?.act;if(A?.n===n){const sk=Math.max(0,h-pre*sp);A.a.time=sk}if(i&&i%4===0){still(g,p,{dur:.22,op:.6});goTo(u,u.a+Math.PI,.055/rate())}else if(i%2)goTo(u,a0+(Math.abs(Math.sin(u.a-a0))>.5||Math.cos(u.a-a0)<0?Math.PI:0),.05/rate());fist(b,{w:.075,dur:.2,keep:.1});g.sound('m1whip',p.pos,{rate:1+i*.04})});
     c.at(w,()=>{const F=flat(u.at.clone().sub(p.pos)),y=1.05+.5*((i*3)%4)/3,off=u.t?u.t.radius*(u.big?.75:.8):.1,q=u.at.clone().addScaledVector(F,-off).setY(p.pos.y+y);blow(u,q,F,false,i);k.at(dly,()=>{if(U!==u)return;blow(u,u.at.clone().addScaledVector(F,off).setY(u.at.y+2.35-y),F.clone().multiplyScalar(-1),true,i)})})}
    // both step back, then both go in
    c.at(3.46,()=>{u.R+=u.big?2.4:1.9;goTo(u,u.a,.16/rate());slow(g,.45,.35);p.anim?.play('haymaker_r',{speed:.507,fade:.08});g.sound('m1ready',p.pos,{rate:1.7})});c.at(LAST-.5,()=>g.sound('m1ready',p.pos,{rate:.7,gain:1.3}));c.at(LAST-.19,()=>{u.R=t?t.solid+.85:.8;goTo(u,u.a,.08/rate());fist('hand_r',{w:.16,dur:.4,keep:.2});g.sound('m1whip',p.pos,{rate:.6,gain:1.6})});c.at(LAST,()=>meet());
    c.at(LAST+.7,()=>{if(p.aura)p.aura.power=0;p.anim?.stop(.35)});c.at(OVER-.05,()=>{p.ghost=false;U=null})},
   on:{caught(d){if(guard<=0)return;const t=g.find(d.t),f=flat(new V(d.x,p.pos.y,d.z).sub(p.pos));p.cancel();p.face=p.yaw=Math.atan2(f.x,f.z);p.state='act';p.lock=.7;p.chain=.5;p.moveMul=0;const id=p.casts,at=p.chest.addScaledVector(f,.5),L=left(f);if(p.mine)p.iframes=.7;
     g.sound('m1block',at);flare(g,at,{r:1.7,dur:.4});g.fx.ring(p.pos,{color:GOLD,from:.4,to:3,dur:.4});if(me()){g.fx.hitstop(.12);g.fx.shake(.4)}
     // walks into the opening if there is one close by
     if(t&&!t.dead){const l=t.pos.clone().sub(p.pos).setY(0).length()-t.solid-.75;if(l>.1&&l<5)p.dashV={v:f.clone().multiplyScalar(l/.1),t:.1}}
     p.anim?.play('sent_r',{speed:1.1,fade:.03});fist('hand_r',{w:.1,dur:.34});twin({delay:.22,len:.32,off:(q,face)=>({at:q.addScaledVector(L,.75),face:face-.35})});
     k.at(.183/1.1/rate(),()=>{if(p.casts!==id)return;const q=p.bone('hand_r').addScaledVector(f,.2);const go=(o,gold)=>{for(const h of strike(q,f,o,gold?2.6:1.8,{gold,r:1.25}))if(gold)g.status(p,h.target,{id:'mark',dur:4})};go({dmg:38,push:0,stun:.8},false);k.at(.22,()=>{if(me())g.fx.hitstop(.07);go({dmg:44,push:12,launch:5,stun:1.3,crit:true},true);shell(g,q,f,{len:3.8,r0:.15,r1:1.2,dur:.36,color:GOLD,rush:6,bands:3,power:.7})})})}},
   onHurt(a,i){if(guard<=0)return;const at=i.from||p.pos.clone().add(p.forward);let t=null,b=2.5;for(const e of g.enemies){const d=e.dead?99:e.pos.distanceTo(at)-e.radius;if(d<b){b=d;t=e}}k.emit('caught',{x:+at.x.toFixed(2),z:+at.z.toFixed(2),t:t?.id??null});return false},
   update(dt){if(guard>0&&(guard-=dt)<=0&&p.aura)p.aura.power=0;if(U)U.clock+=dt*rate();if(dbl>0){dbl-=dt;if(p.speed>2&&(img-=dt)<0){img=.12;still(g,p,{dur:.26,op:.55})}}},
   cancel(){guard=0;ultOff();p.ghost=false;if(p.aura)p.aura.power=0},hud(){return dbl>0?`Double time ${dbl.toFixed(1)}`:''},end(){ultOff();for(const e of live)e.kill();live.clear();guard=dbl=0;p.ghost=false;if(p.aura)p.aura.power=0;p.buffs.delete('double')}}}
};
