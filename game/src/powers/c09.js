// Miguel. Heavy fists, and a clap that swaps him with a teammate faster than anyone can blink.
import * as T from 'three';import {BANK} from '../sfx.js';import './c09_clips.js';import {fistTrail,ghost,rim,crack,rubble,dust,safe,blink,skin} from './c09_util.js';import {spots,pace,gentle,timed,still} from './c09_show.js';import {direct,slow} from '../cine.js';
const V=T.Vector3,OR='#ff8a3c',HOT='#ffd9a8',DEEP='#ff5a1a',UP=new V(0,1,0);
BANK.mig_clap=s=>{s.noise({d:.05,f:2600,to:1400,q:.6,g:1});s.tone({f:520,to:120,d:.09,g:.7,type:'triangle'});s.noise({d:.35,f:1600,to:260,g:.3,at:.02});s.tone({f:1318,d:.5,g:.12,type:'sine',at:.03});s.tone({f:1976,d:.6,g:.08,type:'sine',at:.05})};
BANK.mig_swap=s=>{s.noise({d:.16,f:300,to:5200,q:2.5,g:.35});s.tone({f:180,to:1400,d:.12,g:.2,type:'sine'})};
BANK.mig_punch=s=>{s.tone({f:125,to:32,d:.3,g:.95});s.noise({d:.09,f:1500,to:300,g:.75});s.noise({d:.3,f:240,to:70,g:.5,at:.02})};
BANK.mig_ground=s=>{s.tone({f:85,to:24,d:.8,g:1});s.noise({d:.7,f:700,to:70,g:.8});for(let i=0;i<5;i++)s.noise({d:.05,f:1400-i*160,g:.22,at:.12+i*.07})};
BANK.mig_thump=s=>{s.tone({f:95,to:48,d:.16,g:.8});s.noise({d:.05,f:500,g:.3})};
BANK.mig_shout=s=>{s.tone({f:150,to:95,d:.5,g:.35,type:'sawtooth'});s.tone({f:226,to:140,d:.45,g:.2,type:'sawtooth'});s.noise({d:.5,f:900,to:300,g:.3})};
BANK.mig_block=s=>{s.tone({f:310,to:180,d:.16,g:.4,type:'triangle'});s.noise({d:.08,f:2200,g:.25})};
BANK.mig_big=s=>{s.tone({f:70,to:18,d:1.5,g:1});s.noise({d:1.1,f:1200,to:50,g:1});s.noise({d:.08,f:3000,g:.9});s.tone({f:140,to:30,d:.5,g:.8,type:'triangle',at:.03})};
const CD={heavy:5,q:5,e:13,r:9};
export default {
 abilities:{
  light:{name:'Heavy hands',short:'Punch',cd:0,desc:'Slow left and right punches that hit very hard.'},
  heavy:{name:'Hammer fist',short:'Hammer',cd:CD.heavy,desc:'Both fists crack the ground open and throw small enemies into the air.'},
  q:{name:'Boogie Woogie',short:'Clap swap',cd:CD.q,desc:'Clap to swap places with the teammate you look at. You both hit harder for a moment.'},
  e:{name:'Bring it on',short:'Taunt',cd:CD.e,desc:'Pull enemies towards you and take far less damage. Every hit you take powers up your next big punch.'},
  r:{name:'Shoulder rush',short:'Rush',cd:CD.r,desc:'Charge through everything. Clap in the middle and the charge carries on from your teammate\'s place.'},
  ult:{name:'Curtain call',short:'Curtain call',desc:'One giant clap pulls the whole team to safety behind you, then one enormous punch.'}},
 create(k){const{p,g}=k;let n=0,rush=null,kept=null,pain=0,edge=null,edgeT=0,told=-9,show=0,scene=null,stage=null;const dropStage=()=>{stage?.end();stage=null};
  const mineCam=()=>p.id===g.net.id;
  const bonus=()=>1+Math.min(1,pain/60),spend=()=>{const b=bonus();pain=0;return b};
  const reach=(c,most)=>{const t=c.target;if(!t?.enemy||t.dead)return .5;return Math.max(0,Math.min(most,Math.hypot(t.pos.x-p.pos.x,t.pos.z-p.pos.z)-t.solid-.85))};
  // Where the fist lands: just in front of it, on the body of whatever is there
  const contact=side=>p.bone('hand_'+side).addScaledVector(p.forward,.3);
  // A coat of air thrown off the knuckles
  const cone=(at,f,s=1,color=OR)=>{g.fx.ring(at,{color:HOT,from:.12,to:1.1*s,dur:.16,up:f});k.at(.03,()=>g.fx.ring(at.clone().addScaledVector(f,.45*s),{color,from:.2,to:1.7*s,dur:.24,up:f,opacity:.7}));g.fx.burst(at,{n:12*s,color,color2:HOT,speed:9*s,dir:f,spread:.55,life:.28,size:.035})};
  const setEdge=(dur,op=.8)=>{edge?.end();edge=p.body?rim(p,{color:OR,op}):null;edgeT=dur;if(edge)edge.max=op};
  const dropEdge=()=>{edge?.end();edge=null;edgeT=0};
  const inRhythm=()=>p.has('rhythm');
  // the teammate under the crosshair, else the one closest to it
  const mate=aim=>{if(aim.ally)return aim.ally;const L=g.allies(p);if(!L.length)return null;const cam=g.gfx.cam,o=mineCam()?cam.position:p.chest,d=mineCam()?new V(0,0,-1).applyQuaternion(cam.quaternion):aim.dir;let b=null,s=-9;for(const q of L){const c=q.chest.sub(o).normalize().dot(d);if(c>s){s=c;b=q}}return b};
  const look=(at,fallback)=>{const e=g.foes(at,16).sort((a,b)=>a.pos.distanceTo(at)-a.radius-b.pos.distanceTo(at)+b.radius)[0];return e?Math.atan2(e.pos.x-at.x,e.pos.z-at.z):fallback};
  // Light folds in on the old place and bursts out of the new one
  const mark=(at,dir)=>{const c=at.clone().setY(at.y+1.1);g.fx.flash(c,{color:OR,size:3.4,dur:.2});g.fx.ring(at,{color:HOT,from:.3,to:2.6,dur:.32});g.fx.ring(c,{color:OR,from:1.7,to:.1,dur:.2,up:dir});g.fx.beam(at,at.clone().setY(at.y+4.5),{color:OR,width:.34,dur:.22,opacity:.5});g.fx.burst(c,{n:22,color:OR,color2:HOT,speed:5,size:.045,life:.45,gravity:1,jitter:.5});dust(g,at,{n:7,speed:2.4,size:.3,life:.5})};
  const doSwap=d=>{const a=g.players.find(q=>q.id===d.who);if(!a)return;const A=p.pos.clone(),B=a.pos.clone(),dir=B.clone().sub(A).normalize();if(!(dir.lengthSq()>.1))dir.set(0,0,1);
   ghost(g,p,{color:OR,dur:.42,drift:dir.clone().multiplyScalar(.9)});ghost(g,a,{color:a.color,dur:.42,drift:dir.clone().multiplyScalar(-.9)});
   blink(g,p,new V(...d.b),d.fp);blink(g,a,new V(...d.a),d.fa);
   if(rush){rush.dir.set(Math.sin(d.fp),0,Math.cos(d.fp));rush.t=Math.max(rush.t,.4);p.dashV={v:rush.dir.clone().multiplyScalar(17),t:rush.t}}mark(A,dir);mark(B,dir);const h=UP.clone().multiplyScalar(1.15);g.fx.beam(A.clone().add(h),B.clone().add(h),{color:OR,width:.09,dur:.16,opacity:.9});g.fx.beam(A.clone().add(h),B.clone().add(h),{color:HOT,width:.03,dur:.24});
   k.at(.05,()=>{ghost(g,p,{color:HOT,dur:.22,op:1,parts:3});ghost(g,a,{color:HOT,dur:.22,op:1,parts:3})});
   g.sound('mig_swap',A);g.sound('mig_swap',B);const me=g.me;if(me===p||me===a){g.fx.hitstop(.06);g.fx.shake(.4)}
   if(me===p){g.camYaw=p.face+Math.PI;g.snapCam=true}};
  const clapFx=(at,s=1)=>{const f=p.forward;g.sound('mig_clap',at);g.fx.flash(at,{color:HOT,size:1.6*s,dur:.14});g.fx.ring(at,{color:HOT,from:.1,to:2.2*s,dur:.22,up:f});g.fx.ring(at,{color:OR,from:.1,to:3.4*s,dur:.36,up:f,opacity:.6});g.fx.burst(at,{n:16*s,color:OR,color2:'#fff',speed:7*s,life:.3})};
  // places for the team: half a ring behind him, nearest free ground first
  const places=()=>{const L=g.players.filter(q=>q!==p),out=[],used=[],f=p.face+Math.PI;L.forEach((q,i)=>{const mid=(i-(L.length-1)/2)*(L.length>5?.42:.55);let spot=null;for(const[r,a]of[[2.6,0],[2.1,0],[3.2,0],[2.6,.5],[2.6,-.5],[1.6,.2],[1.6,-.9],[1.6,.9],[1.2,0],[1.2,1.5],[1.2,-1.5]]){const w=p.pos.clone().add(new V(Math.sin(f+mid+a)*r,0,Math.cos(f+mid+a)*r)),s=safe(g,w,p.pos);if(s&&!used.some(u=>u.distanceTo(s)<.7)){spot=s;break}}
    if(!spot)spot=p.pos.clone();used.push(spot);out.push([q.id,...spot.toArray().map(x=>+x.toFixed(2))])});return out};
  const endRush=(fade=.12)=>{if(!rush)return;rush=null;p.dashV=null;if(p.aura&&!edge)p.aura.power=0;if(p.anim?.act?.n==='mig_rush')p.anim.stop(fade)};
  const ram=(at,big)=>{endRush(.05);p.dashV=null;p.lock=.55;p.chain=.3;p.state='act';p.moveMul=0;p.anim?.play('mig_ram',{fade:.03});cone(at,p.forward,big?1.7:1.2);g.impact(at,{color:OR,power:big?2.4:1.6,dir:p.forward,sound:'mig_punch'});crack(g,p.pos,{r:1.9,color:OR,dur:2});dust(g,p.pos,{n:12})};
  return{clips:['heavy_l','heavy_r','heavy_down','clap','team_clap','mig_taunt','mig_rush','mig_ram'],
   prep:{q(aim){const m=mate(aim);if(!m){if(mineCam()&&g.clock-told>1.5){told=g.clock;g.say('No teammate to swap with')}return false}return{who:m.id}},
    heavy:()=>({b:spend()}),ult:()=>({b:spend()}),r:()=>({b:spend()})},
   light(c){const l=n++%2===0,s=l?'l':'r',hit=l?.3:.333,sp=1.15,h=hit/sp,r=inRhythm()?1.5:1;c.play(l?'heavy_l':'heavy_r',{speed:sp,chain:h+.17});const d=reach(c,2.6);
    c.at(h-.15,()=>{c.dash(Math.max(.35,d),.15);g.sound('swing',p.pos,{rate:.65});fistTrail(g,p,s,{color:r>1?DEEP:OR,width:.2,dur:.22,keep:.13});dust(g,p.pos,{n:4,speed:1.4,size:.24,life:.4,r:.2})});
    c.at(h,()=>{const at=contact(s),L=g.sphere(p,at,1.15,{dmg:l?21:24,push:6,stun:.25});cone(at,p.forward,r>1?1.25:.8);for(const x of L.slice(0,3))g.impact(skin(p,x.target,at.y),{color:r>1?DEEP:HOT,power:r>1?2.2:1.6,dir:p.forward,sound:'mig_punch'});if(L.length&&r>1)g.fx.pop(at.clone().setY(at.y+.8),'In rhythm',{color:OR,size:18})})},
   heavy(c){const hit=.433,d=reach(c,3);p.aura&&(p.aura.power=1.2);c.play('heavy_down',{chain:hit+.22});c.at(.12,()=>g.fx.ring(p.pos,{color:OR,from:2.2,to:.3,dur:.26,opacity:.6}));
    c.at(hit-.17,()=>{c.dash(Math.max(.4,d),.17);g.sound('swing',p.pos,{rate:.5});fistTrail(g,p,'r',{color:OR,width:.34,dur:.2,keep:.16})});
    c.at(hit,()=>{p.aura&&(p.aura.power=0);const at=p.pos.clone().addScaledVector(p.forward,1),b=c.d.b||1;at.y=g.col.ground(at.x,at.z,p.pos.y+.4);const L=g.sphere(p,at.clone().setY(at.y+.4),3,{dmg:56*b,push:5,launch:7,stun:.9});crack(g,at,{r:3.5,color:OR,seed:c.rnd()*50});rubble(g,at,{n:16,r:1.5});dust(g,at,{n:18,speed:5});g.fx.ring(at,{color:HOT,from:.4,to:4,dur:.28});g.fx.ring(at,{color:OR,from:.3,to:5.2,dur:.5,opacity:.6});g.fx.flash(at.clone().setY(at.y+.4),{color:OR,size:2.8,dur:.16});g.fx.burst(at,{n:26,color:OR,color2:HOT,speed:8,dir:UP,spread:.9,life:.5});g.sound('mig_ground',at);g.fx.shake(.75,at);if(mineCam())g.fx.hitstop(L.length?.09:.03);for(const x of L.slice(0,4))g.fx.burst(x.point,{n:10,color:HOT,speed:6})})},
   q(c){if(kept){rush=kept;kept=null;c.dash(17*Math.max(.02,rush.t),Math.max(.02,rush.t),rush.dir);p.anim?.play('mig_rush',{loop:true,fade:.03});g.buff(p,p,{id:'rushing',dur:.7,take:.3,steady:0})}c.play('clap',{speed:1.7,move:1,chain:.2,lock:.26});p.aura&&(p.aura.power=1.5);
    c.at(.115,()=>{const at=p.bone('hand_l').lerp(p.bone('hand_r'),.5).addScaledVector(p.forward,.08);clapFx(at);p.aura&&(p.aura.power=0);
     // positions are settled here, on the caster's computer, so nobody ever ends up in between
     if(p.mine){const a=g.players.find(q=>q.id===c.d.who);if(!a?.up)return;const A=p.pos.clone(),B=a.pos.clone();k.emit('swap',{who:a.id,a:A.toArray(),b:B.toArray(),fp:+look(B,p.face).toFixed(3),fa:+look(A,a.face).toFixed(3)});for(const q of[p,a])g.buff(p,q,{id:'rhythm',dur:2.6,dmg:1.35,color:OR,label:q===a?`${p.name||'Miguel'} swapped you in. Hit now!`:undefined})}})},
   e(c){c.play('mig_taunt',{chain:.6});c.at(.25,()=>{g.sound('mig_thump',p.pos);g.fx.ring(p.chest,{color:HOT,from:.1,to:1.1,dur:.22,up:p.forward});g.fx.shake(.15,p.pos)});
    c.at(.4,()=>{g.sound('mig_shout',p.pos);p.aura&&(p.aura.power=1.6);setEdge(5);g.buff(p,p,{id:'braced',dur:5,take:.35,steady:0,color:OR,label:'Braced: hits power up your next big punch'});for(let i=0;i<3;i++)k.at(i*.09,()=>g.fx.ring(p.pos,{color:i?OR:HOT,from:9-i*1.5,to:.6,dur:.42,opacity:.75}));crack(g,p.pos,{r:1.7,color:OR,dur:2.4});dust(g,p.pos,{n:12,speed:4});g.fx.shake(.35,p.pos);
     for(const e of g.foes(p.pos,15)){const d=e.pos.clone().sub(p.pos).setY(0),l=d.length()||1;d.divideScalar(l);g.fx.beam(e.chest,p.chest,{color:OR,width:.05,dur:.28,opacity:.7});if(e.type==='giant')g.status(p,e,{id:'steer',at:p.pos.toArray()});else g.hit(p,e,5,{push:Math.max(0,l-1.9)*4.1,from:e.pos.clone().add(d),stun:.35,quiet:true})}})},
   r(c){const t=c.target?.enemy?c.target:null,dir=(t?t.pos.clone().sub(p.pos):c.point.clone().sub(p.pos)).setY(0);if(dir.lengthSq()<.01)dir.copy(p.forward);dir.normalize();p.lock=.95;p.chain=.95;p.moveMul=0;p.anim?.play('charge',{fade:.08,loop:true});p.aura&&(p.aura.power=1.4);g.fx.ring(p.pos,{color:OR,from:1.8,to:.3,dur:.2});
    c.at(.17,()=>{const v=17;c.dash(v*.62,.62,dir);rush={t:.62,dir,once:new Set,b:c.d.b||1,puff:0};p.lock=.75;p.chain=.12;p.anim?.play('mig_rush',{loop:true,fade:.07});g.buff(p,p,{id:'rushing',dur:.7,take:.3,steady:0});g.sound('swing',p.pos,{rate:.4});dust(g,p.pos,{n:14,speed:4});crack(g,p.pos,{r:1.2,color:OR,dur:1.4});ghost(g,p,{color:OR,dur:.35})})},
   ult(c){c=timed(k,c);
    // curtain up, one breath of silence, the clap that puts the whole team behind him, and a punch that empties the street
    const clap=1.95,wind=2.95,hit=3.72,LEN=5.35,b=Math.min(1.5,c.d.b||1),f=p.forward,d=reach(c,9),team=[p,...g.players.filter(q=>q!==p)],soft=gentle(g),N='team_clap';show=g.clock+LEN;c.play(N,{lock:LEN,chain:LEN});pace(p,N,.58);
    g.buff(p,p,{id:'steady',dur:LEN,take:.2,steady:0,rate:still(p)});if(p.aura)p.aura.power=1.4;setEdge(LEN-.3,1);this.mood=g.arena.mood?.({dark:.8,tint:'#2a1206',in:1.1,hold:2.3,dur:.6});dropStage();stage=spots(g,team,'#ffcf9a');
    const film=n=>g.sound(n,mineCam()?null:p.pos,{mine:mineCam()});c.at(.05,()=>{film('c09_curtain');stage?.hit(0);g.sound('mig_thump',p.pos,{rate:.7})});
    for(let i=0;i<6;i++)c.at(.2+i*.17,()=>{for(const s of['l','r'])g.fx.burst(p.bone('hand_'+s),{n:5,color:OR,color2:HOT,speed:1.1,gravity:2,life:.6,size:.03});g.fx.ring(p.pos,{color:OR,from:4.6-i*.5,to:.5,dur:.36,opacity:.4});g.fx.shake(.05+i*.02,p.pos)});
    c.at(1.3,()=>{film('c09_held');pace(p,N,.12);if(p.aura)p.aura.power=0});c.at(1.8,()=>pace(p,N,1.27));
    c.at(clap,()=>{film('c09_answer');pace(p,N,.12);if(p.aura)p.aura.power=2.4;const at=p.bone('hand_l').lerp(p.bone('hand_r'),.5);clapFx(at,1.6*soft+.4);g.fx.ring(p.pos,{color:HOT,from:.4,to:16,dur:.6});g.fx.ring(p.pos,{color:OR,from:.4,to:26,dur:1,opacity:.5});g.fx.shake(.8,p.pos);slow(g,.3,.3);if(p.mine)k.emit('gather',{l:places(),f:+p.face.toFixed(3)});team.forEach((q,i)=>i&&k.at(.02+i*.035,()=>{stage?.hit(i);g.sound('mig_thump',q.pos,{rate:1+i*.05,gain:.6})}))});
    c.at(wind,()=>{film('c09_wind');pace(p,N,.62);g.sound('swing',p.pos,{rate:.35});stage?.off();dust(g,p.pos,{n:6,speed:2})});
    c.at(wind+.2,()=>{for(let i=0;i<4;i++)k.at(i*.07,()=>g.fx.ring(p.bone('hand_r'),{color:i%2?HOT:OR,from:1.5-i*.25,to:.12,dur:.16,up:p.forward}));if(p.aura)p.aura.power=3.2});
    c.at(hit-.2,()=>{pace(p,N,1.2);c.dash(Math.max(.5,d),.2);g.sound('swing',p.pos,{rate:.38});fistTrail(g,p,'r',{color:OR,width:.46,dur:.32,keep:.26});ghost(g,p,{color:OR,dur:.4});c.at(.1,()=>ghost(g,p,{color:DEEP,dur:.36}))});
    c.at(hit+1.18,()=>film('c09_after'));c.at(hit,()=>{film('c09_street');if(p.aura)p.aura.power=0;const at=contact('r'),fw=p.forward,once=new Set,L=g.sphere(p,at,1.8,{dmg:470*b,push:16,launch:6,stun:2,crit:true,once,meter:0});pace(p,N,.5);
     // the air itself carries the punch down the street
     for(let i=1;i<7;i++)k.at(i*.035,()=>{const q=at.clone().addScaledVector(fw,i*2);g.sphere(p,q,1.7+i*.25,{dmg:210*b,push:14,launch:6,stun:1.2,once,meter:0});g.fx.ring(q,{color:i%2?HOT:OR,from:.4,to:2.6+i*.55,dur:.42,up:fw,opacity:1-i*.1});const gd=q.clone().setY(g.col.ground(q.x,q.z,p.pos.y+.5));dust(g,gd,{n:7,speed:4,size:.55});if(i%2)rubble(g,gd,{n:6,r:1.2,up:5,dur:1.2})});
     // and further than the punch hurts, so you see how big it was: a torn line and a wall of dust, only to look at
     const side=new V(fw.z,0,-fw.x);for(let i=0;i<9;i++)k.at(.05+i*.075,()=>{const q=p.pos.clone().addScaledVector(fw,2+i*3.2);if(g.col.ray(p.chest,fw,2+i*3.2)<2+i*3.2)return;q.y=g.col.ground(q.x,q.z,p.pos.y+1);if(i<6)crack(g,q,{r:2.2+i*.35,color:i%2?OR:DEEP,dur:2.6,seed:i*7+3});g.fx.ring(q.clone().setY(q.y+1.3),{color:i%2?HOT:OR,from:.6,to:3+i*.8,dur:.5,up:fw,opacity:.8-i*.06});for(const s of[-1,1])g.fx.burst(q.clone().addScaledVector(side,s*(1.2+i*.32)),{n:5,kind:'smoke',color:'#9a8a7a',size:.8+i*.07,speed:5+i*.4,dir:side.clone().multiplyScalar(s).setY(.9).normalize(),spread:.4,life:1.5,gravity:-.4});g.fx.shake(.4,p.pos)});
     g.impact(L[0]?skin(p,L[0].target,at.y):at,{color:HOT,power:4,dir:fw,sound:'mig_big'});g.fx.flash(at,{color:OR,size:6,dur:.24,opacity:soft});g.fx.beam(at,at.clone().addScaledVector(fw,26),{color:OR,width:1.1,dur:.34,opacity:.5*soft});g.fx.beam(at,at.clone().addScaledVector(fw,26),{color:HOT,width:.28,dur:.26});g.fx.burst(at,{n:60,color:OR,color2:HOT,speed:17,dir:fw,spread:.5,life:.7,size:.05});crack(g,p.pos.clone().addScaledVector(fw,.6),{r:4.6,color:OR,dur:3.4,seed:c.rnd()*50});g.fx.shake(1.5,at);if(mineCam())g.fx.hitstop(L.length?.2:.1)});
    const T1=c.target?.enemy?c.target:null,big=T1?.type==='giant';
    scene=direct(g,p,{title:'Curtain call',color:OR,back:.02,shots:[
     {t:1.3,from:{o:[2.5,.15,.22],look:[0,0,1.35],fov:34},to:{o:[2.15,0,.16],look:[0,0,1.62],fov:44},ease:'io',hand:.4},
     {t:clap-1.3,from:{o:[2.1,-.28,1.6],look:'face',fov:17},to:{o:[2,-.24,1.6],fov:15.5,roll:3},ease:'line',hand:.2},
     {t:wind-clap,from:{o:[4.2,-.75,.28],look:[-.6,0,1.4],fov:50},to:{o:[3.8,-.4,.34],fov:43},ease:'out',hand:.3},
     {t:hit-wind-.13,from:{o:[-1.15,-1.05,1.15],look:'hand_r',fov:36},to:{o:[-1.0,-1.2,1.3],fov:27,roll:-7},ease:'in',hand:.8},
     {t:.13,from:{o:[2.6,-1.3,.5],look:'chest',fov:70},to:{o:[2.2,-1.5,.5],fov:82,roll:6},ease:'line',hand:1},
     {t:.38,from:{o:big?[-1.6,-3.4,.45]:[.7,-2.9,.4],look:big?[1.2,0,2]:[1,0,1.15],fov:88},to:{o:big?[-1.9,-3.7,.4]:[.4,-3.3,.35],fov:78},ease:'out',hand:1},
     {t:.86,ghost:true,from:{o:[2.5,-8,4],look:[5,0,.8],fov:60},to:{o:[6,-15,10],look:[9,0,0],fov:64},ease:'out'},
     {t:.72,from:{o:[.55,1.95,1.05],look:[.1,0,1.25],fov:42},to:{o:[.75,1.6,1.4],look:'face',fov:30},ease:'out',hand:.4}]})},
   on:{swap:doSwap,
    gather(d){for(const[id,x,y,z]of d.l){const q=g.players.find(q=>q.id===id);if(!q)continue;const old=q.pos.clone(),to=new V(x,y,z);const dir=to.clone().sub(old).setY(0).normalize();ghost(g,q,{color:OR,dur:.45,parts:3,drift:dir.multiplyScalar(1.2)});blink(g,q,to,d.f);q.vel.set(0,0,0);q.dashV=null;g.fx.flash(to.clone().setY(y+1.1),{color:OR,size:2.6,dur:.2});g.fx.ring(to,{color:HOT,from:.2,to:1.7,dur:.35});g.sound('mig_swap',to);if(q===g.me)g.fx.shake(.4);if(q.up){g.heal(p,q,35);g.buff(p,q,{id:'covered',dur:3,take:.4,label:'Miguel has you covered'})}}},
    ram(d){ram(new V(...d.at),d.big)},rushend(){endRush()},bump(a){const at=new V(...a);g.impact(at,{color:OR,power:1.4,dir:p.forward,sound:'mig_punch'})},
    pain(){p.aura&&(p.aura.power=2.6);k.at(.2,()=>{if(p.aura&&edge)p.aura.power=1.2+Math.min(1.2,pain/50)});g.sound('mig_block',p.pos);const at=p.chest.addScaledVector(p.forward,.35);g.fx.ring(at,{color:HOT,from:.2,to:1.3,dur:.2,up:p.forward});g.fx.burst(at,{n:10,color:OR,color2:HOT,speed:5,life:.3});if(edge)edge.hit=1}},
   onHurt(a){if(p.has('braced')){pain=Math.min(60,pain+a/.35*1.1);k.emit('pain',1)}},
   update(dt){if(stage){stage.update(dt);if(stage.gone)dropStage()}if(edge){edgeT-=dt;edge.hit=Math.max(0,(edge.hit||0)-dt*5);if(edgeT<=0||edge.of!==p.body||!p.up){dropEdge();if(p.aura)p.aura.power=0}else edge.op(edge.max*Math.min(1,edgeT*3)*(.75+.25*Math.sin(g.clock*7))+edge.hit)}
    if(!rush)return;rush.t-=dt;const f=rush.dir;p.lock=Math.max(p.lock,.1);if(p.state==='free'){p.state='act';p.moveMul=0}p.face=p.yaw=Math.atan2(f.x,f.z);if(p.now)p.now.free=true;
    if((rush.shade=(rush.shade??.05)-dt)<0){rush.shade=.1;ghost(g,p,{color:OR,dur:.24,op:.55,parts:3})}if((rush.puff-=dt)<0){rush.puff=.07;g.fx.burst(p.pos,{n:4,kind:'smoke',color:'#8a7d72',size:.35,speed:1.5,gravity:.3,life:.6});g.fx.burst(p.chest,{n:5,color:OR,speed:3,dir:f.clone().negate(),spread:.4,life:.3});g.fx.shake(.12,p.pos)}
    const at=p.chest.addScaledVector(f,.6).setY(p.pos.y+.9);if(p.mine)for(const h of g.sphere(p,at,1.05,{dmg:0})){const e=h.target,big=e.type!=='grunt';if(rush.once.has(e)||big&&Math.hypot(e.pos.x-p.pos.x,e.pos.z-p.pos.z)>e.solid+.75)continue;rush.once.add(e);g.hit(p,e,(big?62:34)*rush.b,{at:h.point,from:p.pos.clone().addScaledVector(f,-1),push:big?8:13,launch:big?0:5,stun:big?1:.6,crit:rush.b>1.3});
      if(big){k.emit('ram',{at:h.point.toArray(),big:e.type==='giant'});return}k.emit('bump',h.point.toArray())}
    if(rush&&rush.t<=0){if(p.mine)k.emit('rushend',1);if(rush&&rush.t<-.3)endRush()}},
   cancel(){if(p.aura&&!edge)p.aura.power=0;if(show>g.clock){show=0;scene?.end();dropStage();if(p.anim?.act?.n==='team_clap')p.anim.stop(.15);this.mood?.end(.3);dropEdge();if(p.aura)p.aura.power=0}if(rush){const r=rush;endRush();kept=r}else kept=null},
   hud(){const b=Math.round((bonus()-1)*100);return p.has('rhythm')?'In rhythm: hit now':b?`Next big punch +${b}%`:''},
   end(){this.cancel();dropStage();scene?.end();p.tasks=[];if(/charge|mig_rush/.test(p.anim?.act?.n))p.anim.stop();this.mood?.end(.2);dropEdge();kept=null;p.dashV=null;if(p.aura)p.aura.power=0}}}
};
