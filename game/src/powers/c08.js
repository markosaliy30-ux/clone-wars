// Mark, the gambler. Punches cannot miss, and every hit rolls a small slot machine that decides the damage.
import * as T from 'three';import {BANK} from '../sfx.js';import {direct,slow} from '../cine.js';import {frameOf,vantage,glint,wave} from './m04_film.js';import {Reels,goldRain,bigCoin} from './c08_reels.js';
const V=T.Vector3,GOLD='#ffcf3a',UP=new V(0,1,0);
//            dud  normal big  jackpot
const ODDS=[ .45, .40, .13, .02],PAY=[.2,1,3,25],REACH=7,SPIN=.27;
BANK.reel=s=>[0,.05,.1,.15].forEach((at,i)=>s.tone({f:900+i*90,d:.025,g:.07,type:'square',at}));
BANK.dud=s=>s.tone({f:190,to:120,d:.14,g:.2,type:'triangle'});
BANK.win=s=>[660,880,1100].forEach((f,i)=>s.tone({f,d:.14,g:.18,type:'triangle',at:i*.05}));
BANK.jackpot=s=>{s.tone({f:70,to:24,d:1.1,g:1});s.noise({d:.6,f:900,to:90,g:.7});for(let i=0;i<16;i++)s.tone({f:[784,988,1175,1568][i%4]*(i>7?2:1),d:.16,g:.15,type:'square',at:.04+i*.06})};
BANK.coin=s=>{s.tone({f:1900,d:.3,g:.16,type:'triangle'});s.tone({f:2850,d:.4,g:.1,type:'sine',at:.01})};
// -- one strip with all the symbols, shared by every machine --
const SY=['7','BAR','bell','cherry','star','X'],N=SY.length;let strip=null;
export function symbols(){if(strip)return strip;const c=document.createElement('canvas');c.width=128;c.height=128*N;const x=c.getContext('2d');x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';
 SY.forEach((s,i)=>{x.save();x.translate(64,64+i*128);const T=(t,f,col)=>{x.font=f;x.lineWidth=10;x.strokeStyle='#1a0d08';x.strokeText(t,0,4);x.fillStyle=col;x.fillText(t,0,4)};
  if(s==='7')T('7','900 118px Georgia,serif','#e8261c');if(s==='BAR'){x.fillStyle='#17130f';x.fillRect(-54,-26,108,52);x.strokeStyle='#ffcf3a';x.lineWidth=5;x.strokeRect(-50,-22,100,44);x.font='900 36px Arial';x.fillStyle='#fff';x.fillText('BAR',0,2)}if(s==='X')T('\u00d7','900 110px Arial','#77706a');
  if(s==='star'){x.beginPath();for(let k=0;k<10;k++){const r=k%2?20:48,a=k*Math.PI/5-Math.PI/2;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}x.closePath();x.fillStyle='#4aa8ff';x.strokeStyle='#0d2033';x.lineWidth=7;x.stroke();x.fill()}
  if(s==='bell'){x.fillStyle='#ffb52a';x.strokeStyle='#4a2a04';x.lineWidth=6;x.beginPath();x.moveTo(-44,30);x.quadraticCurveTo(-28,16,-28,-8);x.quadraticCurveTo(-26,-44,0,-46);x.quadraticCurveTo(26,-44,28,-8);x.quadraticCurveTo(28,16,44,30);x.closePath();x.stroke();x.fill();x.beginPath();x.arc(0,38,10,0,7);x.stroke();x.fill()}
  if(s==='cherry'){x.strokeStyle='#3d8a2c';x.lineWidth=7;x.beginPath();x.moveTo(-22,18);x.quadraticCurveTo(-8,-22,22,-46);x.quadraticCurveTo(26,-10,24,22);x.stroke();for(const q of[-22,24]){x.beginPath();x.arc(q,26,21,0,7);x.fillStyle='#d3182e';x.fill();x.beginPath();x.arc(q-6,19,5,0,7);x.fillStyle='#ffc4cc';x.fill()}}
  x.restore()});strip=new T.CanvasTexture(c);strip.colorSpace=T.SRGBColorSpace;strip.wrapT=T.RepeatWrapping;strip.flipY=false;return strip}
const quad=new T.PlaneGeometry(1,.56),coinG=new T.CylinderGeometry(.06,.06,.014,12),coinM=new T.MeshStandardMaterial({color:'#ffc22e',metalness:.75,roughness:.3,emissive:'#7a4a00'});
class Machine{
 constructor(g){this.g=g;this.at=new V;this.t=9;this.stop=[0,0,0];this.m=new T.Mesh(quad,new T.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,fog:false,toneMapped:false,uniforms:{map:{value:symbols()},r:{value:new V},blur:{value:new V},op:{value:0},gold:{value:0},t:g.fx.time},
  vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec2 q;uniform sampler2D map;uniform vec3 r,blur;uniform float op,gold,t;float box(vec2 p,vec2 b,float c){vec2 d=abs(p)-b+c;return length(max(d,0.))+min(max(d.x,d.y),0.)-c;}
void main(){vec2 p=(q-.5)*vec2(1.,.56);float f=box(p,vec2(.485,.265),.07);if(f>0.)discard;vec3 rim=mix(vec3(.62,.12,.09),vec3(1.,.72,.16),gold);float bulbs=smoothstep(.35,.15,length(fract(vec2(q.x*14.,.5))-.5))*step(.225,abs(p.y))*(.6+.4*sin(t*14.+floor(q.x*14.)*3.14));vec3 c=rim*(.75+.5*q.y)+bulbs*vec3(1.,.9,.6);float a=1.;
float x=(q.x-.06)/.88*3.;float i=floor(x);vec2 cell=vec2(fract(x),(.5-p.y/.40));if(i>=0.&&i<3.&&abs(p.y)<.2&&abs(cell.x-.5)<.46){float k=i<1.?r.x:i<2.?r.y:r.z,b=i<1.?blur.x:i<2.?blur.y:blur.z;float y=cell.y*1.35-.175+k;vec4 s=vec4(0.);for(int j=0;j<5;j++)s+=texture2D(map,vec2(cell.x,(y+float(j-2)*.12*b)/${N}.))*.2;
vec3 paper=vec3(.97,.93,.84)*(1.-.75*pow(abs(cell.y-.5)*2.,3.));c=mix(paper,s.rgb/max(s.a,.001),s.a);c+=vec3(1.,.7,.1)*gold*.35;}
gl_FragColor=vec4(c,op*a*(f>-.012?.8:1.));
#include <colorspace_fragment>
}`}));this.m.visible=false;this.m.renderOrder=30;this.m.frustumCulled=false;g.scene.add(this.m)}
 // kind 0..3; stops after dur seconds
 spin(kind,seed,dur=SPIN,at,size=.62){const s=seed%997;const S=kind===3?[0,0,0]:kind===2?[[1,1,1],[2,2,2],[4,4,4]][s%3]:kind===1?[3,3,[1,2,4][s%3]]:[[5,3,1],[2,5,4],[4,1,5]][s%3];this.stop=S;this.kind=kind;this.dur=dur;this.t=0;this.size=size;this.at.copy(at);this.m.visible=true;this.m.material.uniforms.gold.value=0}
 update(dt){if(!this.m.visible)return;this.t+=dt;const u=this.m.material.uniforms,t=this.t,D=this.dur;['x','y','z'].forEach((a,i)=>{const e=D*(.55+.225*i),k=Math.max(0,e-t);u.r.value[a]=this.stop[i]+(k>0?k*(26+i*4):Math.sin(Math.min(1,(t-e)/.09)*Math.PI)*.1);u.blur.value[a]=k>0?1:0});
  const done=t>D,big=done&&this.kind===3,hold=big?1.1:this.kind===2?.4:.16;u.gold.value+=((done&&this.kind>1?1:0)-u.gold.value)*Math.min(1,dt*18);const base=done&&this.kind>1?.95:.46;u.op.value=t>D+hold?Math.max(0,base*(1-(t-D-hold)/.2)):base*Math.min(1,t/.05);if(t>D+hold+.2)this.m.visible=false;
  const c=this.g.gfx.cam;this.m.position.copy(this.at);this.m.position.y+=.12*Math.min(1,t/D);this.m.quaternion.copy(c.quaternion);const pop=done?1+.35*Math.exp(-(t-D)*16)*(this.kind+1)*.5:1;this.m.scale.setScalar(this.size*pop*(big?1.6:1)*Math.max(1,this.at.distanceTo(c.position)/5))}
 dispose(){this.g.scene.remove(this.m);this.m.material.dispose()}
}
function coins(g,at,n){n=Math.round(n*g.fx.q);const m=new T.InstancedMesh(coinG,coinM,n),o=new T.Object3D,P=[];m.userData.keep=true;m.frustumCulled=false;for(let i=0;i<n;i++)P.push({p:at.clone(),v:new V((Math.random()-.5)*7,4+Math.random()*7,(Math.random()-.5)*7),r:Math.random()*9});
 g.fx.add(m,2.2,(l,dt)=>{P.forEach((c,i)=>{c.v.y-=16*dt;c.p.addScaledVector(c.v,dt);if(c.v.y<0&&c.p.y<.06){c.p.y=.06;c.v.y*=-.45;c.v.x*=.7;c.v.z*=.7}c.r+=dt*14;o.position.copy(c.p);o.rotation.set(c.r,c.r*.7,0);o.scale.setScalar(l>.8?(1-l)*5:1);o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.instanceMatrix.needsUpdate=true})}
const roll=(p,r=Math.random())=>{const o=p.has('luck')?[...ODDS].reverse():ODDS;let k=0;while(k<3&&(r-=o[k])>=0)k++;return k};
export default {
 abilities:{
  light:{name:'Lucky punches',short:'Punch',cd:0,desc:'Punches that never miss a nearby enemy. Every hit rolls the slot machine: a dud, a normal hit, a big win or the jackpot.'},
  heavy:{name:'High roller',short:'High roller',cd:4,desc:'A huge haymaker. One roll, much bigger stakes.'},
  q:{name:'Hot streak',short:'Hot streak',cd:9,desc:'A flurry of seven punches, each with its own roll.'},
  e:{name:'Coin flip',short:'Coin flip',cd:14,desc:'Heads: hit half again as hard for six seconds. Tails: get some health back.'},
  ult:{name:'All In',short:'All In',desc:'One punch, one roll. Either a dud or the biggest hit in the game.'}},
 create(k){const{p,g}=k,M=new Machine(g);let step=0,wins=0,film=null,show=null;
  const near=t=>t&&t.enemy&&!t.dead&&t.pos.distanceTo(p.pos)-t.radius<REACH?t:null;
  // Slides him to arm's length of the target, wherever it went: this is what "never misses" looks like
  const close=(c,t,dur)=>{const d=t.pos.clone().sub(p.pos).setY(0),gap=d.length()-t.solid-.75;if(gap>.05){c.dash(gap,dur,d);if(gap>1.5)g.fx.burst(p.pos,{n:10,kind:'smoke',color:'#8a7d72',size:.25,speed:1.5,gravity:0})}};
  const spot=(t,side)=>{const a=p.bone('hand_'+side);if(t.type==='giant')a.addScaledVector(p.forward,.45);else a.lerp(t.chest,.35);return a};
  // Contact, then the reels stop and the payout lands
  const land=(c,t,side,kind,{base=12,power=1,dur=SPIN,size}={})=>{const at=spot(t,side);g.impact(at,{color:'#fff',power:power*.8,dir:p.forward});g.sound('reel',at);const up=at.clone().setY(Math.min(at.y+.55,p.pos.y+2.6)).addScaledVector(p.forward,-.1);M.spin(kind,c.d.s+step,dur,up,size);
   k.at(dur,()=>{if(t.dead)return;pay(t,kind,at,base,power)})};
  const pay=(t,kind,at,base,power)=>{const dir=p.forward;g.hit(p,t,base*PAY[kind],{at,crit:kind>1,push:[.5,2,6,16][kind],launch:kind===3?6:0,stun:[0,.2,.5,1.5][kind],from:p.pos,meter:kind===3?.25:1});
   if(kind===0){g.fx.burst(at,{n:5,kind:'smoke',color:'#8d8680',size:.12,speed:1,gravity:1,life:.5});g.sound('dud',at)}
   else if(kind===1)g.fx.burst(at,{n:12,color:p.color,speed:6,dir,life:.3});
   else if(kind===2){g.impact(at,{color:GOLD,power:1.8*Math.max(1,power*.8),dir});coins(g,at,8);g.sound('win',at)}
   else{wins++;g.impact(at,{color:GOLD,power:2.6,dir,sound:'jackpot'});g.fx.pop(at.clone().setY(at.y+.9),'JACKPOT',{color:GOLD,size:58,dur:1.6});coins(g,at,46);g.fx.ring(p.pos,{color:GOLD,to:9,dur:.6});g.fx.ring(at,{color:'#fff',to:5,dur:.35,up:dir});g.fx.burst(at,{n:60,color:GOLD,color2:'#ff8a1a',speed:15,size:.05,life:.9,gravity:-9});g.fx.beam(at.clone().setY(0),at.clone().setY(24),{color:GOLD,width:.5,dur:.4,opacity:.45});g.arena.mood?.({tint:'#ffb52a',dark:.35,dur:.5});p.aura&&(p.aura.power=2.4,k.at(1.6,()=>p.aura.power=0));if(p.id===g.net.id)g.fx.hitstop(.16)}};
  const COMBO=[['punch_l','l',.16],['punch_r','r',.18],['hook_l','l',.2],['uppercut_r','r',.22]];
  const evt=n=>p.anim?.info(n).events?.hit;
  return{clips:['punch_l','punch_r','hook_l','uppercut_r','haymaker_r','flurry','coin_flip','allin'],prep:{light:()=>({r:roll(p)}),heavy:()=>({r:roll(p)}),q:()=>({rs:Array.from({length:7},()=>roll(p))}),e:()=>({h:Math.random()<.5}),ult:()=>({r:Math.random()<(p.has('luck')?.9:.5)?3:0})},
   light(c){const[n,side,h]=COMBO[step++%COMBO.length],t=near(c.target),hit=evt(n)||h;c.play(n,{chain:hit+.15});g.sound('swing',p.pos);if(!t){c.dash(.5,.1);return}close(c,t,hit*.9);c.at(hit,()=>{const w=near(t);if(w)land(c,w,side,c.d.r)})},
   heavy(c){const t=near(c.target),hit=evt('haymaker_r')||.5;c.play('haymaker_r',{chain:hit+.3});p.aura&&(p.aura.power=1);c.at(hit-.14,()=>{g.sound('swing',p.pos,{rate:.6});if(t)close(c,t,.13)});c.at(hit,()=>{p.aura&&(p.aura.power=0);const w=near(t);if(w)land(c,w,'r',c.d.r,{base:32,power:2.2,dur:.4,size:.85})})},
   q(c){const t=near(c.target);c.play('flurry',{loop:true,lock:1.35,chain:1.2});p.aura&&(p.aura.power=.8);if(t)close(c,t,.15);for(let i=0;i<7;i++)c.at(.14+i*.15,()=>{g.sound('swing',p.pos,{rate:1.3});const w=near(t);if(!w)return;close(c,w,.08);step++;const kind=c.d.rs[i],at=spot(w,i%2?'l':'r');g.impact(at,{color:'#fff',power:.6,dir:p.forward});M.spin(kind,c.d.s+i,.11,at.clone().setY(at.y+.6));k.at(.11,()=>{if(!w.dead)pay(w,kind,at,9,.7)})});c.at(1.3,()=>{p.aura&&(p.aura.power=0);p.anim?.stop(.18)})},
   e(c){c.play('coin_flip',{move:.7,chain:.4});c.at(.15,()=>{g.sound('coin',p.pos);const m=new T.Mesh(coinG,coinM);m.userData.keep=true;m.scale.setScalar(1.7);const from=p.bone('hand_r');g.fx.add(m,.62,l=>{m.position.copy(from).lerp(p.chest.setY(p.pos.y+1.5),l);m.position.y+=Math.sin(l*Math.PI)*1.1;m.rotation.set(l*42,.3,0)})});
    k.at(.78,()=>{if(!p.up)return;const at=p.chest.setY(p.pos.y+2.15);g.fx.pop(at,c.d.h?'HEADS':'TAILS',{color:c.d.h?GOLD:'#7dff9a',size:30,dur:1});g.sound(c.d.h?'win':'coin',at);g.fx.flash(at,{color:GOLD,size:1.2});if(c.d.h)g.buff(p,p,{id:'heads',dur:6,dmg:1.5,color:GOLD,label:'Heads! Hitting harder'});else g.heal(p,p,28)})},
   ult(c){const t=c.target&&c.target.enemy&&!c.target.dead?c.target:null,CATCH=1.15,HIT=3.6,swing=evt('allin')||1.8,sp=swing/(HIT-CATCH-.05),win=c.d.r===3,bet=!!near(t);
    // once the bet is on, the enemy may walk a few steps: his punches do not miss
    const reach=()=>t&&!t.dead&&bet&&t.pos.distanceTo(p.pos)-t.radius<REACH+6?t:null;
    c.play('coin_flip',{speed:.62/p.stat('rate'),lock:HIT+.75,chain:HIT+.7});g.buff(p,p,{id:'steady',dur:HIT+.9,take:.2,steady:0});g.buff(p,p,{id:'root',dur:HIT-.15});const mood=g.arena.mood?.({dark:.78,tint:'#2a1604',in:.35,hold:true,dur:.5});
    const F=frameOf(p),f=F.f,r=F.r,spot3=p.pos.clone().addScaledVector(f,(t?t.pos.distanceTo(p.pos):4)+17);spot3.y=p.pos.y+(t?.type==='giant'?14.2:12.5);show=new Reels(g,spot3,{win,hit:HIT,bet,mood,over:t?.type==='giant'});const S0=show;
    // the coin: up past his face, very slowly, and back into the hand
    const coin=bigCoin(),from=new V,cp=new V;coin.renderOrder=3;S0.coin=g.fx.add(coin,CATCH,l=>{const h=p.bone('hand_r',from);cp.copy(p.pos).addScaledVector(f,.42).addScaledVector(r,-.1).setY(p.pos.y+1.3);if(l<.12||l>.93)cp.copy(h).setY(h.y+.05);else{const u=(l-.12)/.81;cp.lerp(h,Math.max(0,1-u*8,u*8-7));cp.y+=Math.sin(u*Math.PI)*.42}coin.position.copy(cp);coin.rotation.set(l*31,0,.25);coin.quaternion.premultiply(new T.Quaternion().setFromAxisAngle(UP,p.face))});
    c.at(.13,()=>{g.sound('coin',p.pos);glint(g,cp,{color:GOLD,size:.5,dur:.12})});c.at(.42,()=>slow(g,.22,.7));c.at(CATCH-.03,()=>{g.sound('c08_catch',p.pos);if(p.aura)p.aura.power=1.6;g.fx.ring(p.pos,{color:GOLD,to:6,dur:.5});c.play('allin',{speed:sp/p.stat('rate'),lock:HIT-CATCH+.8,chain:HIT-CATCH+.75})});
    for(let i=0;i<13;i++)c.at(1.5+i*.15,()=>{const h=p.bone('hand_r');g.fx.burst(h,{n:7,color:GOLD,color2:'#fff',speed:2.5,gravity:2,life:.4});g.fx.ring(p.pos,{color:GOLD,from:3.4-i*.12,to:.4,dur:.35,opacity:.5});g.fx.shake(.08+i*.02,p.pos)});
    c.at(2.85,()=>slow(g,.55,.5));c.at(HIT-.13,()=>{g.sound('swing',p.pos,{rate:.45});const w=reach();if(w)close(c,w,.12);else c.dash(3,.12)});
    if(p.id===g.net.id){const third=()=>F.at(S0.cell(2));film=direct(g,p,{back:.001,shots:[
      {t:CATCH,get from(){const o=F.at(cp);return{o:[o[0]+.5,o[1]+.2,o[2]+.02],look:o,fov:33,roll:-6}},ease:'line',hand:.2},
      {t:.55,from:{o:[1.35,-.42,1.28],look:'face',fov:34,roll:9},to:{o:[1.05,-.34,1.34],fov:29},ease:'out',hand:.3},
      {t:.85,from:{o:[-4.3,1.1,.5],look:[9,.2,5.6],fov:70},to:{o:[-3.2,.9,.42]},ease:'line',hand:.3},
      {t:.27,from:{o:[.66,-.24,1.36],look:'face',fov:23},ease:'line',hand:.2},
      {t:.46,ghost:true,get from(){return{o:[-1,.2,2.6],look:third(),fov:25,roll:-5}},to:{fov:17},ease:'line',hand:.5},
      {t:HIT-3.28,from:{o:[.9,-1.9,.75],look:'hand_r',fov:62,roll:-11},to:{o:[1.5,-1.7,.7],fov:74},ease:'in',hand:.8}]})}
    c.at(HIT,()=>{if(p.aura)p.aura.power=0;const w=reach();S0.settle(!!w);const own=p.id===g.net.id;p.lock=.8;p.chain=.75;
     if(!w){mood?.end(.6);if(own)film=direct(g,p,{back:.45,shots:[{t:.9,from:{o:[-3.6,1.2,1.2],look:[8,0,3.6],fov:58},ease:'line'}]});return}
     const at=spot(w,'r');
     if(win){pay(w,3,at,44,4);p.lock=1.75;p.chain=1.6;const e=at.clone(),big=S0.pos.clone();for(let i=0;i<4;i++)k.at(i*.07,()=>g.fx.ring(e.clone().addScaledVector(f,i*1.6),{color:i%2?'#fff':GOLD,from:.5,to:5-i*.6,dur:.4,up:f}));g.fx.shake(1.6);glint(g,at,{color:GOLD,size:9,dur:.3});for(let i=0;i<3;i++)k.at(i*.12,()=>g.fx.ring(p.pos,{color:i%2?'#fff':GOLD,from:1,to:16+i*12,dur:.9,opacity:.8}));wave(g,p.pos,{r:1.5,speed:22,n:38,s:1.7,l:1.6,color:'#c9a266',dark:'#4e3517'});
      goldRain(g,big,p.pos);k.at(1.75,()=>mood?.end(1));for(let i=0;i<7;i++)k.at(.25+i*.2,()=>g.sound('win',p.pos,{rate:.9+i*.07,gain:.6}));
      if(own){const m=p.pos.clone().lerp(big,.42).setY(p.pos.y),v=vantage(g,p,m,31,9);film=direct(g,p,{title:'All in',back:.45,shots:[{t:.62,from:{o:[-1.5,1.75,.2],look:[1.5,-.1,1.95],fov:86,roll:9},to:{o:[-1.9,2.05,.2]},ease:'out',hand:.7},{t:1.05,start(){v.y+=0},get from(){const G=F.at(v);return{o:G,look:F.at(m.clone().setY(m.y+7.5)),fov:63}},to:{fov:56},ease:'line',ghost:true,hand:.2},{t:.95,from:{o:[.6,-1.15,1.36],look:'face',fov:36,roll:-6},to:{o:[.55,-1.0,1.42],fov:32},ease:'line',hand:.3}]})}}
     else{// the reel tips over. Nobody says a word.
      g.impact(at,{color:'#fff',power:.7});g.hit(p,w,30,{at,from:p.pos});p.lock=1.3;p.chain=1.1;k.at(.42,()=>{g.sound('c08_clunk',p.pos)});k.at(.62,()=>{g.fx.pop(at.clone().setY(at.y+.7),'DUD',{color:'#a49c94',size:40,dur:1.4});g.sound('dud',at);mood?.end(1)});k.at(.95,()=>g.sound('c08_wah',p.pos));
      const c2=bigCoin(),fl=g.col.ground(p.pos.x,p.pos.z,p.pos.y+.5),x0=p.pos.clone().addScaledVector(f,.35).addScaledVector(r,-.45);c2.scale.setScalar(1.3);c2.renderOrder=3;k.at(.7,()=>g.fx.add(c2,1.7,l=>{const T=l*1.7,y=T<.5?1.9*(1-(T/.5)**2):Math.abs(Math.sin((T-.5)*9))*.22*Math.exp(-(T-.5)*4);if(T>.5&&!c2.hit){c2.hit=true;g.sound('coin',x0,{gain:.8})}c2.position.copy(x0).addScaledVector(r,-Math.max(0,T-.5)*.35).setY(fl+.07+y);c2.rotation.set(T*9,p.face,T>.5?1.57*Math.min(1,(T-.5)*1.1):.3)}));
      if(own)film=direct(g,p,{back:.4,shots:[{t:.92,ghost:true,from:{o:[-4.4,1.5,1.0],look:[8,-.3,4.9],fov:62},ease:'line'},{t:1.0,from:{o:[.62,-1.2,1.5],look:'face',fov:33},to:{fov:29},ease:'line'}]})}})},
   update(dt){M.update(dt);if(show&&!show.update(dt))show=null},cancel(){if(p.aura)p.aura.power=0;film?.end();film=null;if(show&&p.mine)g.unbuff(p,p,'root');show?.drop()},hud(){return p.has('luck')?'Casino luck':wins?`Jackpots: ${wins}`:''},end(){film?.end();show?.free();show=null;M.dispose()}}}
};
