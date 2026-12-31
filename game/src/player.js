// One fighter: you, a friend, or a computer teammate. Whoever owns it simulates it; everyone else plays back what they are told.
import * as T from 'three';import {CAST} from './cast.js';import {progress} from './progress.js';import {makeBody,loadModel} from './models.js';import {Animator} from './anim/animator.js';import {KITS} from './powers/index.js';import {makeAura} from './aura.js';
const V=T.Vector3;export const SLOTS=['light','heavy','q','e','r','ult'],METER=100;
const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
export class Player{
 constructor(g,{id,name,char,bot}){Object.assign(this,{g,id,name,char,bot:!!bot});this.def=CAST[char];this.color=this.def.color;
  this.pos=new V;this.vel=new V;this.push=new V;this.yaw=0;this.face=0;this.hp=this.maxHp=this.def.hp;this.meter=0;this.cd={};this.buffs=new Map;this.tasks=[];this.casts=0;
  this.state='free';this.lock=0;this.chain=0;this.moveMul=1;this.iframes=0;this.grounded=true;this.fly=false;this.speed=0;this.radius=.35;this.height=1.8;this.held={};this.net=[];this.stamina=100;
  this.root=new T.Group;g.scene.add(this.root);if(this.def.pity&&id===g.net.id)this.pity=progress.pityMul;this.setKit(char)}
 get mine(){return this.id===this.g.net.id||(this.bot&&this.g.net.isHost)}
 get up(){return this.state!=='down'}
 get chest(){return this.pos.clone().setY(this.pos.y+1.25)}
 get forward(){return new V(Math.sin(this.face),0,Math.cos(this.face))}
 bone(n,out=new V){const b=this.body?.bones[n];return b?b.getWorldPosition(out):out.copy(this.chest)}
 async load(q){const who=this.look||this.char,b=await makeBody(who,q);if(this.gone||who!==(this.look||this.char))return;const old=this.body;this.body=b;this.anim=new Animator(who,b);b.obj.visible=!this.hideBody;if(old)this.root.remove(old.obj);this.root.add(b.obj);if(this.auraOf!==who){this.aura?.dispose();this.aura=makeAura(this);this.auraOf=who}else this.body.obj.traverse(m=>{if(m.isMesh)m.renderOrder=3});for(const id of this.kit.bodies||[])loadModel(id,q);this.quality=q;for(const n of['hit','stagger','dodge','jump','land','down','rise',...(this.kit.clips||[])])this.anim.clip(n)}
 // Look like another character (Emilio), or null to look like yourself again. Same powers, same fighter.
 wear(id){if((this.look||null)===(id||null))return;this.look=id;return this.load(this.quality||'low')}
 // Hide or show the body (Melissa's animals)
 hide(on){this.hideBody=on;if(this.body)this.body.obj.visible=!on}
 // Which character's powers this player has right now (Ceecee changes this)
 setKit(char){if(this.kit)this.cancel();this.kit?.end?.();this.kitOf=char;const K=KITS[char]||KITS.basic,k={p:this,g:this.g,emit:(e,d)=>{this.g.net.send('kev',{id:this.id,e,d});this.kit.on?.[e]?.(d)},at:(t,f)=>this.g.at(t,f)};this.abilities=K.abilities;this.k=k;this.kit=K.create(k);this.cd={}}
 // Strength, defence and speed of whoever's powers this player has, times Gojemi's pity
 get mul(){const m=CAST[this.kitOf]?.mul,x=this.pity||1;return m?{str:m.str*x,def:m.def*x,spd:m.spd*x}:{str:1,def:1,spd:1}}
 // Full speed shows in dashes and dodges. Running tops out at 3x and attacks at 1.5x, or nobody could steer or see them.
 stat(n){const m=this.mul;let v=n==='dmg'?m.str:n==='take'?1/m.def:n==='speed'?Math.min(3,1+Math.log2(m.spd)*.5+(m.spd===2?.5:0)):n==='rate'?Math.min(1.5,1+Math.log2(m.spd)*.115):1;for(const b of this.buffs.values())if(b[n]!=null)v*=b[n];return v}
 has(id){return this.buffs.get(id)}
 // -- casting --
 can(slot){const a=this.abilities[slot];if(!a||this.state==='down'||this.state==='stun')return false;if(this.has('silence'))return false;if(this.lock>0&&this.chain>0)return false;if((this.cd[slot]||0)>0)return false;if(slot==='ult'&&this.meter<METER)return false;return !this.kit.can||this.kit.can(slot)!==false}
 tryCast(slot){if(!this.mine||!this.can(slot))return false;const a=this.abilities[slot],g=this.g,aim=this.aim||g.aimFor(this),d={a:aim.point.toArray().map(x=>+x.toFixed(2)),t:aim.target?.id??null,s:Math.random()*1e6|0};
  const extra=this.kit.prep?.[slot]?.(aim);if(extra===false)return false;Object.assign(d,extra);if(a.cd)this.cd[slot]=a.cd;if(slot==='ult')this.meter=0;
  g.net.send('cast',{id:this.id,slot,d});this.cast(slot,d);return true}
 // Runs on every computer in the room
 cast(slot,d){this.cancel();const g=this.g,p=this,id=++this.casts,point=new V(...d.a),target=g.find(d.t);const f=target?target.pos:point,dx=f.x-this.pos.x,dz=f.z-this.pos.z;if(dx*dx+dz*dz>.04)this.yaw=this.face=Math.atan2(dx,dz);this.state='act';this.lock=this.chain=.5;this.moveMul=0;
  const c={d,point,target,get live(){return p.casts===id},get dir(){return point.clone().sub(p.chest).normalize()},
   rnd:(s=>()=>(s=(s*16807+11)%2147483647)/2147483647)(d.s+1), // same random numbers on every computer
   at(t,f){p.tasks.push({t,f,id});return c},
   // Plays a clip; chain = when the next cast may start (default: just after the hit), move = how much you can walk meanwhile
   play(n,{chain,move=0,lock,...o}={}){const len=p.anim?p.anim.play(n,o):.5; /* attack speed is applied once, by anim.rate */ p.lock=lock??len;p.chain=chain??p.lock;p.moveMul=move;return len},
   lock(t,chain=t,move=0){p.lock=t;p.chain=chain;p.moveMul=move},
   // Moves the fighter dist metres over dur seconds along dir (default forward)
   dash(dist,dur=.15,dir){const v=(dir||p.forward).clone().setY(0).normalize().multiplyScalar(dist/dur);p.dashV={v,t:dur}},
   end(){if(p.casts===id)p.cancel()}};
  this.now=c;this.kit[slot]?.(c)}
 cancel(){const id=this.casts;this.tasks=this.tasks.filter(t=>t.id!==id);this.kit?.cancel?.();this.casts++;if(this.state==='act')this.state='free';this.lock=this.chain=0;this.moveMul=1}
 release(slot){this.held[slot]=false;if(this.mine&&this.kit[slot+'Up']){const a=(this.aim||this.g.aimFor(this)).point.toArray().map(x=>+x.toFixed(2));this.g.net.send('rel',{id:this.id,slot,a});this.kit[slot+'Up'](new V(...a))}}
 dodge(dir){if(!this.mine||this.state==='down'||this.state==='stun'||this.has('root')||this.stamina<22||this.dodgeT>0)return;this.stamina-=22;const d={x:dir.x,z:dir.z};this.g.net.send('dodge',{id:this.id,...d});this.doDodge(d)}
 doDodge(d){const S=Math.max(this.stat('speed'),this.mul.spd);this.cancel();this.state='dodge';this.dodgeT=.5;this.iframes=.34;this.yaw=this.face=Math.atan2(d.x,d.z);this.dashV={v:new V(d.x,0,d.z).normalize().multiplyScalar(9.5*S),t:Math.min(.4,8/(9.5*S)),ease:true};this.anim?.play('dodge',{speed:1.1,out:.12});this.g.sound('dodge',this.pos);this.g.fx.burst(this.pos,{n:8,kind:'smoke',color:'#8a7d72',speed:1.6,size:.22,life:.5,gravity:0})}
 // -- damage taken; runs on the owner --
 hurt(amt,{from=null,push=0,stun=.35,kind}={}){if(!this.mine||this.state==='down')return false;if(this.iframes>0){this.perfect=.4;this.gain(6);return false}amt*=this.stat('take');if(this.kit.onHurt?.(amt,{from,kind})===false)return false;this.hp-=amt;this.gain(amt*.15);const d={id:this.id,a:Math.round(amt),hp:this.hp,stun:stun*(this.stat('steady')),px:0,pz:0};if(from&&push){const v=this.pos.clone().sub(from).setY(0).normalize().multiplyScalar(push);d.px=v.x;d.pz=v.z}this.g.net.send('phurt',d);this.onHurt(d);return true}
 onHurt(d){const g=this.g;this.hp=d.hp;g.fx.pop(this.chest,'-'+d.a,{color:'#ff6a5a',size:18});g.sound('hurt',this.pos);if(this.id===g.net.id)g.fx.shake(.35);this.push.set(d.px,d.px||d.pz?2:0,d.pz);if(this.hp<=0){this.cancel();this.state='down';this.downT=0;if(this.def.pity&&this.id===g.net.id){const up=progress.fall();this.setPity(progress.pityMul);g.net.send('pity',{id:this.id,m:this.pity});g.ui?.toast(up?`Pity! Stats doubled to ${this.mul.str}x`:`Pity in ${progress.pityLeft} more`)}this.revive=0;this.anim?.play('down',{hold:true});this.fly=false}else if(d.stun>0){this.cancel();this.state='stun';this.stunT=d.stun;d.stun>.6?this.anim?.play('stagger',{speed:.9/d.stun}):this.anim?.play('hit',{speed:.35/Math.max(.2,d.stun)})}}
 setPity(m){this.pity=m;if(this.aura&&m>1)this.aura.power=1}
 heal(a){if(!this.mine||this.state==='down')return;this.hp=Math.min(this.maxHp,this.hp+a);this.g.net.send('pheal',{id:this.id,hp:this.hp,a});this.onHeal(a)}
 onHeal(a){if(a>=1)this.g.fx.pop(this.chest,'+'+Math.round(a),{color:'#7dff9a',size:18});this.g.fx.burst(this.chest,{n:8,color:'#7dff9a',speed:1.2,gravity:1.5,size:.05,life:.8,jitter:.35})}
 rise(hp){this.state='free';this.hp=hp;this.iframes=1.5;this.anim?.play('rise',{out:.25});this.g.fx.ring(this.pos,{color:'#7dff9a',to:2.5})}
 gain(a){if(!this.mine)return;const was=this.meter;this.meter=Math.min(METER,this.meter+a*this.stat('charge')*this.g.rules.charge);if(was<METER&&this.meter>=METER&&this.id===this.g.net.id)this.g.sound('ready',this.pos)}
 // -- every frame --
 update(dt,inp){const g=this.g,rate=this.stat('rate');for(const[id,b]of this.buffs){b.left-=dt;b.tick?.(dt,this);if(b.left<=0){this.buffs.delete(id);b.end?.(this)}}
  if(this.mine){for(const s in this.cd)if(this.cd[s]>0)this.cd[s]-=dt*this.stat('cdr');this.stamina=Math.min(100,this.stamina+dt*(this.sprinting?-9:28))}
  this.iframes-=dt;this.perfect=(this.perfect||0)-dt;if(this.dodgeT>0&&(this.dodgeT-=dt)<=0&&this.state==='dodge')this.state='free';
  if(this.state==='stun'&&(this.stunT-=dt)<=0)this.state='free';
  if(this.state==='act'){this.lock-=dt*rate;this.chain-=dt*rate;if(this.lock<=0){this.state='free';this.moveMul=1}}
  for(let i=0;i<this.tasks.length;i++){const t=this.tasks[i];t.t-=dt*rate;if(t.t<=0){this.tasks.splice(i--,1);t.f();if(!this.tasks.length)break}}
  if(this.state==='down'){this.downT+=dt;if(this.mine){const helper=g.players.some(o=>o!==this&&o.up&&o.pos.distanceTo(this.pos)<2.2);this.revive=helper?(this.revive||0)+dt:0;if(this.revive>2.5||this.downT>10){const hp=this.maxHp*(this.revive>2.5?.5:.35);g.net.send('rise',{id:this.id,hp});this.rise(hp)}}}
  this.kit.update?.(dt);
  if(this.mine)this.simulate(dt,inp||{x:0,z:0});else this.playback(dt);
  this.root.position.copy(this.pos);this.root.rotation.y=this.face;this.aura?.update(dt);
  if(this.anim){this.anim.rate=this.frozen?0:rate;this.anim.update(dt,{speed:this.speed,air:!this.grounded})}this.kit.late?.(dt)}
 simulate(dt,inp){const g=this.g,can=this.state==='free'||this.state==='act',mul=this.state==='act'?this.moveMul:1;let mx=can?inp.x:0,mz=can?inp.z:0;if(this.has('root')||this.has('still'))mx=mz=0;const l=Math.hypot(mx,mz);if(l>1){mx/=l;mz/=l}
  this.sprinting=!!inp.sprint&&l>.1&&this.stamina>1&&this.state==='free';const top=(this.sprinting?8.2:5.2)*this.def.speed*this.stat('speed')*mul;const ax=this.grounded||this.fly?14:4,k=1-Math.exp(-ax*dt);this.vel.x+=(mx*top-this.vel.x)*k;this.vel.z+=(mz*top-this.vel.z)*k;
  if(this.fly){const up=(inp.up?1:0)-(inp.down?1:0);this.vel.y+=(up*5-this.vel.y)*(1-Math.exp(-6*dt))}else{this.vel.y-=22*dt;if(inp.jump&&this.grounded&&this.state==='free'){this.vel.y=8*Math.sqrt(this.stat('jump'));this.grounded=false;this.anim?.play('jump',{fade:.05});g.net.send('jump',{id:this.id})}}
  if(l>.1&&this.state==='free')this.yaw=Math.atan2(mx,mz);if(this.state==='act'){const t=this.now?.target;if(t&&!t.dead&&t!==this){if(!this.now.free)this.yaw=Math.atan2(t.pos.x-this.pos.x,t.pos.z-this.pos.z)}else if(inp.face!=null&&this.moveMul>0)this.yaw=inp.face}this.face+=wrap(this.yaw-this.face)*(1-Math.exp(-16*dt));
  const d=this.vel.clone().multiplyScalar(dt);if(this.dashV){const s=this.dashV;const q=Math.min(dt,s.t);d.addScaledVector(s.v,q*(s.ease?.6+s.t/.5:1));s.t-=dt;if(s.t<=0)this.dashV=null}d.addScaledVector(this.push,dt);this.push.multiplyScalar(Math.exp(-5*dt));
  // small steps so fast dashes cannot pass through walls
  const n=Math.max(1,Math.ceil(Math.hypot(d.x,d.z)/.25));for(let i=0;i<n;i++){this.pos.x+=d.x/n;this.pos.z+=d.z/n;g.col.push(this.pos,this.radius,this.height);if(!this.ghost)for(const e of g.enemies)if(!e.dead&&this.pos.y<e.pos.y+e.height){const ex=this.pos.x-e.pos.x,ez=this.pos.z-e.pos.z,r=e.solid+this.radius,q=Math.hypot(ex,ez);if(q<r&&q>.001){this.pos.x=e.pos.x+ex/q*r;this.pos.z=e.pos.z+ez/q*r}}}
  const B=g.arena.bounds;const far=Math.hypot(this.pos.x,this.pos.z);if(far>B){this.pos.x*=B/far;this.pos.z*=B/far}
  this.pos.y+=d.y;const gr=g.col.ground(this.pos.x,this.pos.z,this.pos.y,this.vel.y>0?0:.5);if(this.pos.y<=gr+(this.grounded&&this.vel.y<=0?.35:0)){if(!this.grounded&&this.vel.y<-9){if(this.state==='free'&&this.speed<3)this.anim?.play('land',{fade:.04});g.fx.burst(this.pos,{n:8,kind:'smoke',color:'#8a7d72',speed:2,size:.25,gravity:0})}this.pos.y=gr;this.vel.y=0;this.grounded=true}else this.grounded=this.fly?true:false;
  if(this.fly&&this.pos.y>30)this.pos.y=30;this.speed=Math.hypot(this.vel.x,this.vel.z)}
 snapshot(){return[this.id,+this.pos.x.toFixed(2),+this.pos.y.toFixed(2),+this.pos.z.toFixed(2),+this.face.toFixed(2),+this.speed.toFixed(1),(this.grounded?1:0)|(this.fly?2:0),Math.round(this.hp),Math.round(this.meter)]}
 take(s,t){this.net.push({t,s});if(this.net.length>12)this.net.shift();this.hp=s[7];this.meter=s[8]}
 // Other players are drawn a tenth of a second in the past, between two known positions
 playback(){const n=this.net,t=this.g.clock-.12;if(!n.length)return;while(n.length>2&&n[1].t<=t)n.shift();const a=n[0],b=n[1]||a,u=b.t>a.t?Math.min(1.3,Math.max(0,(t-a.t)/(b.t-a.t))):1,s=a.s,e=b.s;const far=Math.hypot(e[1]-s[1],e[3]-s[3])>6;const f=i=>far?e[i]:s[i]+(e[i]-s[i])*u;this.pos.set(f(1),f(2),f(3));this.face=s[4]+wrap(e[4]-s[4])*Math.min(1,u);this.yaw=this.face;this.speed=f(5);this.grounded=!!(e[6]&1);this.fly=!!(e[6]&2)}
 dispose(){this.gone=true;this.kit?.end?.();this.aura?.dispose?.();this.g.scene.remove(this.root)}
}
