// Sounds nobody has to ask for: footsteps, landings, the giant, rubble crawlers, fires, wind, the ruined city, low health.
// It only watches the game, so it works the same for you, friends and computer teammates. game.js makes one, calls update(dt) each frame and dispose().
import * as T from 'three';import {Sfx} from './sfx.js';import {CRATERS,RIVER} from './arena/layout_plan.js';
// loops that belong to what a fighter is doing right now: an animation clip, or flying
const ACT={hold_mind:['loop_mind','c04',1]},FLY={c07:['loop_fly',1],m04:['loop_jet',.8]};
const V=T.Vector3,R=(a,b)=>a+Math.random()*(b-a);
export class SfxWorld{
 constructor(g){this.g=g;this.P=new Map;this.E=new Map;this.fires=[];this.t=0;this.beat=0;this.next=R(3,8);this.siren=R(25,60);this.right=new V;this.v=new V;this.packs=new Set}
 at(p){const c=this.g.gfx.cam,d=this.v.copy(p).sub(c.position),l=d.length()||1;return{dist:l,pan:d.dot(this.right)/l*.7}}
 // What is under these feet
 surface(p){const g=this.g,q=p.pos,y=q.y;if(q.z<RIVER+1.5&&y<1)return'water';if(y>.35){for(const t of g.arena.throwables||[])if(!t.taken&&t.mass!==3&&Math.abs(t.pos.x-q.x)<4.6&&Math.hypot(t.pos.x-q.x,t.pos.z-q.z)<t.radius)return'metal';
   if(y>2&&(Math.hypot(q.x-36.2,q.z+24)<9||Math.hypot(q.x+31,q.z-37.3)<7))return'wood';if(y>.35&&y<1.1&&g.col.near(q.x,q.z).some(b=>b.hx<.98&&b.hz<.98&&b.y1<1.2&&b.y1>.4&&Math.hypot(b.x-q.x,b.z-q.z)<.9))return'wood';if(g.col.near(q.x,q.z).some(b=>b.slope&&Math.hypot(b.x-q.x,b.z-q.z)<Math.max(b.hx,b.hz)&&y<3))return'rubble'}
  else for(const c of CRATERS)if(Math.hypot(c[0]-q.x,c[1]-q.z)<c[2]*1.15)return'rubble';return'stone'}
 inside(q){return q.x>-23.7&&q.x<-9.9&&q.z>38&&q.z<54&&q.y<3.5}
 step(p,s,k=1){const g=this.g,mine=p===g.me;g.sound('step_'+s,p.pos,{gain:(mine?.75:.5)*k,mine})}
 update(dt){const g=this.g;if(g.mute)return;if(!this.on){this.on=true;this.amb=[['amb_city',.8],['amb_rumble',.55]].map(([n,gain])=>Sfx.loop(n,{gain,fade:3}))}
  this.right.set(1,0,0).applyQuaternion(g.gfx.cam.quaternion);const me=g.me;
  for(const p of g.players){let s=this.P.get(p);if(!s)this.P.set(p,s={ph:0,gr:true,st:p.state,air:0,y:p.pos.y,hp:p.hp});const v=p.speed,mine=p===me;
   if(!this.packs.has(p.kitOf)){this.packs.add(p.kitOf);Sfx.need(p.kitOf,...(p.kit.bodies||[]))}
   // feet: the running animation says when they touch the ground
   const half=(p.anim?.ph||0)*2|0;if(p.grounded&&!p.fly&&v>.7&&p.state!=='dodge'&&p.state!=='down'&&half!==s.half&&!(p.anim?.act&&p.state==='act'&&v<2)){const k=Math.min(1,.45+v*.075);this.step(p,this.surface(p),k);if(v>6&&mine&&half)g.sound('cloth',p.pos,{gain:.3,mine})}s.half=half;
   if(!p.grounded&&!p.fly){if(s.gr&&p.vel.y>3)g.sound('jump',p.pos,{gain:mine?.7:.45,mine});s.air+=dt}else{if(!s.gr&&s.air>.22&&!p.fly){const f=this.surface(p);this.step(p,f,1);g.sound(s.air>.95?'land_hard':'land',p.pos,{gain:mine?.9:.55,mine})}s.air=0}s.gr=p.grounded||p.fly;
   const L=ACT[p.anim?.act?.n],F=p.fly&&p.up&&FLY[p.kitOf],n=L&&L[1]===p.kitOf?L[0]:F?F[0]:null;if(n!==s.ln){s.loop?.stop(.3);s.ln=n;s.loop=n?Sfx.loop(n,{gain:0}):null}
   if(s.loop){const o=this.at(p.pos),k=1/(1+o.dist*o.dist*.006)*(mine?1:.7);s.loop.set({gain:F&&!L?k*F[1]*(.35+Math.min(1,v/12)*.65):k,pan:o.pan,rate:F?.85+Math.min(1,v/14)*.4:1},.12)}
   if(p.state!==s.st){if(mine&&/^(down|stun)$/.test(p.state))Sfx.cutFilm();if(p.state==='down')g.sound('down',p.pos,{gain:1,mine});else if(s.st==='down')g.sound('revive',p.pos,{gain:.9,mine});s.st=p.state}}
  for(const[p,s]of this.P)if(!g.players.includes(p)){s.loop?.stop();this.P.delete(p)};
  if(me&&me.up&&me.hp<me.maxHp*.28){if((this.beat-=dt)<=0){this.beat=.62+me.hp/me.maxHp*1.7;Sfx.play('heartbeat',{gain:1-me.hp/me.maxHp*1.6})}}else this.beat=0;
  for(const e of g.enemies){let s=this.E.get(e);if(!s)this.E.set(e,s={st:e.st,dead:e.dead,hp:e.hp,w:0,say:R(4,10),gap:0});s.gap-=dt;
   if(e.type==='giant'){if(e.st!==s.st){if(e.st==='wind'){g.sound('giant_wind',e.chest,{gain:1.5});if(Math.random()<.7)g.sound('giant_groan',e.chest,{gain:1.3,rate:R(.9,1.08)})}else if(e.st==='slam')g.sound('giant_swing',e.chest,{gain:1.5});else if(e.st==='idle')g.sound('giant_stone',e.chest,{gain:1})}
    const m=e.pos.distanceToSquared(s.p||(s.p=e.pos.clone()));if(m>5.8){s.p.copy(e.pos);g.sound('giant_step',e.pos,{gain:1.5})}if((s.say-=dt)<0&&e.st==='idle'&&!e.dead){s.say=R(9,20);g.sound('giant_groan',e.chest,{gain:.8})}
    if(e.dead&&!s.dead)g.sound('giant_death',e.pos,{gain:1.8});if(e.hp<s.hp-1&&s.gap<=0){s.gap=.16;g.sound('hit_stone',e.pos,{gain:.55})}}
   else if(e.type==='grunt'){if(e.st!==s.st&&!e.dead){if(e.st==='wind')g.sound('crawler_wind',e.pos,{gain:.8});else if(e.st==='hit')g.sound('crawler_hit',e.pos,{gain:.8})}if(e.dead&&!s.dead)g.sound('crawler_death',e.pos,{gain:1});else if(e.hp<s.hp-1&&s.gap<=0){s.gap=.12;g.sound('hit_stone',e.pos,{gain:.5,rate:1.25})}
    if(e.moving&&!e.dead){const w=(e.anim||0)*11/Math.PI|0;if(w!==s.w){s.w=w;g.sound('crawler_step',e.pos,{gain:.35})}}}
   else if(e.hp<s.hp-1&&s.gap<=0){s.gap=.09;g.sound('hit_dummy',e.pos,{gain:.55})}
   s.st=e.st;s.dead=e.dead;s.hp=e.hp}
  if((this.t-=dt)<0){this.t=.13;this.slow()}
  if((this.next-=dt)<0){this.next=R(6,15);const a=R(0,6.28),r=R(30,60);this.v2=(this.v2||new V).set(Math.sin(a)*r,4,Math.cos(a)*r).add(g.gfx.cam.position);const q=this.at(this.v2);Sfx.play(['far_metal','far_fall','far_metal','far_boom','far_glass'][Math.random()*5|0],{gain:R(.35,.8),pan:q.pan,dist:20})}
  if((this.siren-=dt)<0){this.siren=R(70,140);Sfx.play('far_siren',{gain:.7,pan:R(-.6,.6),dist:20})}}
 // things that move slowly: the three nearest fires, the river, the tunnel echo
 slow(){const g=this.g,c=g.gfx.cam.position,near=[];for(const f of g.arena.fires||[]){const d=Math.hypot(f[0]-c.x,f[1]-c.y,f[2]-c.z);if(d<30)near.push([d,f])}near.sort((a,b)=>a[0]-b[0]);near.length=Math.min(3,near.length);
  for(const l of[...this.fires])if(!near.some(n=>n[1]===l.f)){l.h.stop(.6);this.fires.splice(this.fires.indexOf(l),1)}
  for(const[d,f]of near){let l=this.fires.find(l=>l.f===f);const o=this.at(this.v3=(this.v3||new V).set(f[0],f[1],f[2])),gain=Math.max(0,1/(1+d*d*.028)-.035)*Math.min(1.3,f[3]);if(!l)this.fires.push(l={f,h:Sfx.loop('fire_loop',{gain,pan:o.pan,rate:R(.92,1.06),fade:.8})});else l.h.set({gain,pan:o.pan},.15)}
  const w=Math.max(0,1-Math.max(0,c.z-RIVER)/28)*.7;if(w>.03){this.river??=Sfx.loop('water_loop',{gain:w,fade:1});this.river.set({gain:w},.3)}else if(this.river){this.river.stop(1);this.river=null}
  const i=this.inside(c);if(i!==this.in){this.in=i;Sfx.space(i?1:0)}}
 dispose(){for(const s of this.P.values())s.loop?.stop();this.P.clear();for(const l of this.fires)l.h.stop();for(const l of this.amb||[])l.stop();this.river?.stop();this.fires=[];this.amb=null;this.on=false;Sfx.silence()}
}
