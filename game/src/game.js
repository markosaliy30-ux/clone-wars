// The match: players, enemies, damage, camera. "g" in every power file is an instance of this.
import {progress} from './progress.js';import * as T from 'three';import {Player,SLOTS} from './player.js';import {Enemy} from './enemies.js';import {Fx} from './fx.js';import {Sfx} from './sfx.js';import {SfxWorld} from './sfx_world.js';import {CAST} from './cast.js';import {Colliders} from './collide.js';import {buildArena} from './arena/index.js';
const V=T.Vector3,UP=new V(0,1,0);
// Powers that computer teammates use by themselves. Marko's ultimate stops the game for everyone, so only a person may use it.
const BOT={m01:['heavy','q','r','ult'],m02:['heavy','q','e','r','ult'],m03:['heavy','q','e','ult'],m05:['heavy','q','r'],c08:['heavy','q','e','ult'],c03:['q','ult'],m04:['heavy','r','ult'],c01:['heavy','e','r','ult'],c02:['heavy','q','e','ult'],c04:['heavy','q','e','ult'],c09:['heavy','e','r','ult'],c06:['heavy','q','e','ult'],c07:['heavy','e','r','ult']};
export class Game{
 constructor(gfx,net,input){this.gfx=gfx;this.scene=gfx.scene;this.net=net;this.input=input;this.fx=new Fx(gfx);this.col=new Colliders;this.players=[];this.enemies=[];this.shots=[];this.timers=[];this.clock=0;this.rules={charge:3};this.camYaw=0;this.camPitch=.16;this.camDist=4.4;this.sendT=0;this.kills=0;
  this.arena=buildArena(this);gfx.listeners.push(L=>{this.arena.setLevel(L);for(const p of this.players)this.loadBody(p)});this.arena.setLevel(gfx.L);
  this.arena.enemies.forEach((e,i)=>this.enemies.push(new Enemy(this,'e'+i,e.type,new V(...e.at))));this.wire()}
 get me(){return this.players.find(p=>p.id===this.net.id)}
 loadBody(p){const L=this.gfx.L,q=p.id===this.net.id?L.file:L.others;return p.quality===q?null:p.load(q)}
 // Makes the list of fighters match the room
 // The real boss is beaten (the host sends 'victory' and calls this too): everyone earns a win and Gojemi is normal again.
 victory(){progress.win();for(const p of this.players)if(p.def.pity)p.setPity(1)}
 async sync(list){for(const p of[...this.players])if(!list.some(q=>q.id===p.id&&q.char===p.char)){p.dispose();this.players.splice(this.players.indexOf(p),1)}
  const w=[];list.forEach((q,i)=>{if(!q.char||this.players.some(p=>p.id===q.id))return;const p=new Player(this,q),s=this.arena.spawns[(q.bot?i:(q.id-1))%this.arena.spawns.length];p.pos.set(...s);p.face=p.yaw=Math.PI;this.players.push(p);w.push(this.loadBody(p))});await Promise.all(w)}
 wire(){const n=this.net,P=id=>this.players.find(p=>p.id===id);
  n.on('p',(d)=>{const p=P(d[0]);if(p&&!p.mine)p.take(d,this.clock)}).on('cast',d=>P(d.id)?.cast(d.slot,d.d)).on('kev',d=>P(d.id)?.kit.on?.[d.e]?.(d.d)).on('rel',d=>P(d.id)?.kit[d.slot+'Up']?.(new V(...d.a))).on('pity',d=>P(d.id)?.setPity(d.m)).on('victory',()=>this.victory()).on('dodge',d=>P(d.id)?.doDodge(d)).on('jump',d=>P(d.id)?.anim?.play('jump',{fade:.05}))
   .on('hurt',d=>{const p=P(d.id);if(p?.mine)p.hurt(d.a,{...d.o,from:d.o.from&&new V(...d.o.from)})}).on('phurt',d=>P(d.id)?.onHurt(d)).on('heal',d=>{const p=P(d.id);if(p?.mine)p.heal(d.a)}).on('pheal',d=>{const p=P(d.id);if(p){p.hp=d.hp;p.onHeal(d.a)}}).on('rise',d=>P(d.id)?.rise(d.hp)).on('gain',d=>{const p=P(d.id);if(p?.mine)p.gain(d.a/this.rules.charge)})
   .on('buff',d=>this.addBuff(P(d.id),d.b)).on('unbuff',d=>P(d.id)?.buffs.delete(d.b)).on('warp',d=>this.doWarp(P(d.id),d))
   .on('dmg',d=>{if(n.isHost)this.applyDamage(d)}).on('ehit',d=>this.onEnemyHit(d)).on('stat',d=>{if(n.isHost)this.find(d.e)?.setStatus(d.s)}).on('es',(d)=>{if(!n.isHost)for(const s of d){const e=this.enemies.find(e=>e.id===s[0]);e?.take(s)}}).on('slam',d=>this.onSlam(new V(...d.p)))}
 // ---- helpers for powers -------------------------------------------------
 // Run f after t seconds of game time, whatever happens to the caster
 at(t,f){const o={t,f};this.timers.push(o);return o}
 sound(n,at,o={}){if(this.mute)return;const c=this.gfx.cam;let gain=o.gain??1,pan=0,dist=0;if(at){const d=dist=at.distanceTo(c.position);gain*=1/(1+d*d*.006);pan=at.clone().sub(c.position).normalize().dot(new V(1,0,0).applyQuaternion(c.quaternion))*.7}return Sfx.play(n,{...o,gain,pan,dist})}
 find(id){return id==null?null:this.enemies.find(e=>e.id===id)||this.players.find(p=>p.id===id)||null}
 allies(p,{self=false,r=1e9,at=p.pos}={}){return this.players.filter(o=>(self||o!==p)&&o.up&&o.pos.distanceTo(at)<r)}
 foes(at,r=1e9){return this.enemies.filter(e=>!e.dead&&e.status.control==null&&e.pos.distanceTo(at)-e.radius<r)}
 // Where a fighter is aiming: {point,target,dir,ally}. For you it is the crosshair (or lock-on); for computer players the nearest enemy.
 aimFor(p){if(p.id!==this.net.id||p.ai){const e=this.foes(p.pos,40).sort((a,b)=>a.pos.distanceTo(p.pos)-b.pos.distanceTo(p.pos))[0];const pt=e?e.chest:p.chest.addScaledVector(p.forward,8);return{point:pt,target:e||null,ally:null,dir:pt.clone().sub(p.chest).normalize()}}
  const cam=this.gfx.cam,o=cam.position,d=new V(0,0,-1).applyQuaternion(cam.quaternion);if(this.lockOn&&!this.lockOn.dead){const pt=this.lockOn.chest;return{point:pt,target:this.lockOn,ally:this.allyUnder(p,o,d),dir:pt.clone().sub(p.chest).normalize()}}
  const h=this.ray(o,d,120,{skip:p,from:o.distanceTo(p.chest)-.5});let target=h.target;if(!target){let best=.985;for(const e of this.foes(p.pos,45)){const q=e.chest.sub(o),l=q.length();const c=q.dot(d)/l+Math.min(.02,e.radius/l*.05);if(l>1&&c>best){best=c;target=e}}
   if(!target){const near=this.foes(p.pos,3.2).filter(e=>e.pos.clone().sub(p.pos).setY(0).normalize().dot(new V(d.x,0,d.z).normalize())>.2)[0];target=near||null}}
  return{point:h.target||!target?h.point:h.point,target,ally:this.allyUnder(p,o,d),dir:h.point.clone().sub(p.chest).normalize()}}
 allyUnder(p,o,d){let best=.96,a=null;for(const q of this.allies(p)){const v=q.chest.sub(o),c=v.normalize().dot(d);if(c>best){best=c;a=q}}return a}
 // First thing along a line: {point,target,dist,weak,wall}. d must be a unit vector.
 ray(o,d,max=100,{skip,from=0,pad=0}={}){let dist=this.col.ray(o,d,max),target=null,weak=null;const wall=this.col.last;for(const e of this.enemies){if(e.dead||e===skip)continue;const t=this.rayBody(o,d,e,pad);if(t>=from&&t<dist){dist=t;target=e}}if(target?.weak){const up=UP;for(const w of target.weak){const c=w.at.clone().applyAxisAngle(up,target.yaw).add(target.pos),oc=c.sub(o),b=oc.dot(d),q=oc.lengthSq()-b*b;if(b>0&&q<w.r*w.r){weak=w;dist=Math.min(dist,b)}}}return{point:o.clone().addScaledVector(d,dist),target,dist,weak,wall:target?null:wall}}
 rayBody(o,d,e,pad){const x=o.x-e.pos.x,z=o.z-e.pos.z,r=(e.type==='giant'?1.7:e.radius)+pad,a=d.x*d.x+d.z*d.z,b=x*d.x+z*d.z,c=x*x+z*z-r*r;if(a<1e-6)return -1;const q=b*b-a*c;if(q<0)return -1;let t=(-b-Math.sqrt(q))/a;if(t<0)t=c<0?0:-1;if(t<0)return -1;const y=o.y+d.y*t;return y>=e.pos.y-.1-pad&&y<=e.pos.y+e.height+pad?t:-1}
 // Everything in a sphere takes damage. Returns [{target,point,weak}] on every computer; only the attacker's own computer deals the damage.
 // o: {dmg, push (away), launch (up), stun, crit, meter (default 1), once:Set (skip those already hit), kind}
 sphere(p,at,r,o={}){const out=[];for(const e of this.enemies){if(e.dead||(e.status.control&&!o.all))continue;const dx=at.x-e.pos.x,dz=at.z-e.pos.z,h=Math.hypot(dx,dz),dy=Math.max(0,e.pos.y-at.y,at.y-e.pos.y-e.height);if(Math.hypot(Math.max(0,h-e.radius),dy)>r)continue;if(o.once){if(o.once.has(e))continue;o.once.add(e)}
   const k=h>.01?Math.min(1,e.radius/h):0,point=new V(e.pos.x+dx*k,Math.max(e.pos.y+.2,Math.min(e.pos.y+e.height,at.y)),e.pos.z+dz*k);out.push({target:e,point,weak:e.weakAt(at)});}
  this.arena.hitProps?.(at,r,o.dmg||0,p);for(const h of out)this.hit(p,h.target,o.dmg,{...o,at:h.point,from:p.pos,weak:h.weak});return out}
 // One enemy takes damage from player p
 hit(p,e,dmg,{push=0,launch=0,stun=0,crit=false,meter=1,at,from,weak,quiet=false}={}){if(!p.mine||!dmg||!e.enemy||e.dead)return;let a=dmg*p.def.dmg*p.stat('dmg')*(weak?1.6:1)*(e.status.mark?1.3:1);const v=from&&push?e.pos.clone().sub(from).setY(0).normalize().multiplyScalar(push).toArray():null;const d={e:e.id,a:Math.round(a*10)/10,by:p.id,c:crit||!!weak,at:(at||e.chest).toArray().map(x=>+x.toFixed(2)),o:{push:v,launch,stun},q:quiet};
  p.gain(Math.min(20,a*.1)*meter);p.kit.onHit?.(e,a);if(this.net.isHost)this.applyDamage(d);else this.net.send('dmg',d,this.net.host)}
 damageEnemy(e,a,{by=0,at}={}){this.applyDamage({e:e.id,a,by,c:false,at:(at||e.chest).toArray(),o:{}})}
 applyDamage(d){const e=this.find(d.e);if(!e?.enemy||e.dead)return;if(e.status.pause&&!d.now){(e.bank??={a:0,by:d.by}).a+=d.a;e.bank.by=d.by;this.net.send('ehit',{e:d.e,a:0,at:d.at,q:true});return}e.damage(d.a,d.o);if(d.o?.stun)e.setStatus({id:'stun',dur:d.o.stun*(e.type==='giant'?.25:1)});const m={e:d.e,a:Math.round(d.a),by:d.by,c:d.c,at:d.at,dead:e.dead,q:d.q};this.net.send('ehit',m);this.onEnemyHit(m)}
 onEnemyHit(d){const e=this.find(d.e);if(!e)return;e.flinch=1;if(!d.q||d.a>=1){const mine=d.by===this.net.id;this.fx.pop(new V(...d.at),d.a,{color:d.c?'#ffd23c':mine?'#fff':'#b9b2aa',size:(d.c?30:mine?22:15)+Math.min(26,d.a*.05)})}if(d.dead){this.fx.burst(e.chest,{n:26,color:'#7a736c',kind:'smoke',size:.35,speed:3,gravity:0,life:.9});this.fx.burst(e.chest,{n:18,color:'#ff9a4a',speed:6});if(d.by===this.net.id)this.kills++}}
 // Standard hit sparkle: small freeze frame, sparks, sound. power 1 = normal punch, 3 = huge
 impact(at,{color='#fff',power=1,dir=null,sound}={}){const f=this.fx;f.flash(at,{color,size:.9+power*.5,dur:.1+power*.03});f.burst(at,{n:10+power*10,color,color2:'#fff',speed:4+power*3,dir,life:.35+power*.1,size:.035+power*.012});if(power>=2)f.ring(at,{color,to:1.5+power,dur:.3,up:dir||new V(0,0,1).applyQuaternion(this.gfx.cam.quaternion)});this.sound(sound||(power>=2?'heavy':'punch'),at);f.shake(.12*power*power**.3,at);const m=this.me;if(m&&at.distanceTo(m.pos)<6)f.hitstop(.025+.02*power)}
 status(p,e,s){if(!p.mine)return;s={by:p.id,...s};if(this.net.isHost)e.setStatus(s);else this.net.send('stat',{e:e.id,s},this.net.host)}
 // b: {id, dur, and any multipliers: dmg speed rate (animation speed) take (damage taken) charge jump cdr; flags: root still hidden silence; color}
 buff(p,to,b){if(!p.mine)return;this.net.send('buff',{id:to.id,b});this.addBuff(to,b)}
 unbuff(p,to,id){if(!p.mine)return;this.net.send('unbuff',{id:to.id,b:id});to.buffs.delete(id)}
 addBuff(p,b){if(!p)return;p.buffs.set(b.id,{...b,left:b.dur});if(b.color)this.fx.ring(p.pos,{color:b.color,to:1.8});if(b.label&&p.id===this.net.id)this.say(b.label)}
 heal(p,to,a){if(!p.mine)return;if(to.mine)to.heal(a);else this.net.send('heal',{id:to.id,a},to.id)}
 charge(p,to,a){if(!p.mine)return;if(to.mine)to.gain(a/this.rules.charge);else this.net.send('gain',{id:to.id,a},to.id)}
 // Host only: something hurts a player
 hitPlayer(p,a,o={}){if(p.mine)p.hurt(a,o);else this.net.send('hurt',{id:p.id,a,o:{...o,from:o.from?.toArray()}},p.id)}
 // Teleport any friendly player. Everyone sees it.
 warp(p,to,pos,face=to.face){if(!p.mine)return;const d={id:to.id,x:pos.x,y:pos.y,z:pos.z,f:face};this.net.send('warp',d);this.doWarp(to,d)}
 doWarp(p,d){if(!p)return;p.pos.set(d.x,d.y,d.z);p.face=p.yaw=d.f;p.vel.set(0,0,0);p.dashV=null;p.net.length=0;p.grounded=false;if(p.id===this.net.id)this.snapCam=true}
 // Flying thing seen by everyone. o: {speed, r, life, gravity, home (target), mesh, trail(pos,dt), hit(point,enemy|null) , dmg...}
 projectile(p,from,dir,o){const s={p,pos:from.clone(),v:dir.clone().multiplyScalar(o.speed||30),t:0,life:3,r:.25,...o};if(s.mesh){s.mesh.position.copy(from);this.scene.add(s.mesh)}this.shots.push(s);return s}
 onSlam(at){this.fx.ring(at,{color:'#ffb27a',from:.5,to:6,dur:.5});this.fx.burst(at,{n:40,kind:'smoke',color:'#8a7d72',size:.7,speed:7,gravity:0,life:1.1,jitter:1.5});this.fx.burst(at,{n:24,color:'#5a524b',speed:9,size:.09,gravity:-16,life:1,bright:.8});this.sound('boom',at);this.fx.shake(.9,at)}
 say(t){this.ui?.toast(t)}
 // ---- each frame ---------------------------------------------------------
 step(dt){this.clock+=dt;const host=this.net.isHost;for(let i=0;i<this.timers.length;i++){const t=this.timers[i];if((t.t-=dt)<=0){this.timers.splice(i--,1);t.f()}}
  if(host)for(const e of this.enemies)e.think(dt);for(const e of this.enemies)e.draw(dt,host);
  const me=this.me;for(const p of[...this.players])p.update(dt,p===me?this.control(p):p.mine?this.think(p,dt):null);
  for(let i=0;i<this.shots.length;i++){const s=this.shots[i];s.t+=dt;if(s.home&&!s.home.dead){const w=s.home.chest.sub(s.pos).normalize().multiplyScalar(s.v.length());s.v.lerp(w,Math.min(1,dt*(s.turn||6)))}s.v.y-=(s.gravity||0)*dt;const l=s.v.length()*dt,d=s.v.clone().normalize(),h=this.ray(s.pos,d,l+.01,{pad:s.r});let end=s.t>s.life;if(h.dist<l){s.pos.copy(h.point);end=true;s.hit?.(h.point,h.target,h)}else{s.pos.addScaledVector(s.v,dt)}if(s.mesh){s.mesh.position.copy(s.pos);s.mesh.lookAt(s.pos.clone().add(d))}s.trail?.(s.pos,dt);if(end||s.dead){if(s.mesh)this.scene.remove(s.mesh);s.end?.();this.shots.splice(this.shots.indexOf(s),1);i--}}
  if(!this.net.solo&&(this.sendT-=dt)<=0){this.sendT=1/15;for(const p of this.players)if(p.mine)this.net.send('p',p.snapshot());if(host&&(this.esT=!this.esT))this.net.send('es',this.enemies.map(e=>e.snap()))}
  this.arena.update(dt,this.clock,this.gfx.cam)}
 control(p){const i=this.input,m=i.move(),s=Math.sin(this.camYaw),c=Math.cos(this.camYaw);const x=m.x*c-m.y*s,z=-m.x*s-m.y*c;const out={x,z,sprint:i.down('sprint'),jump:i.down('jump'),up:i.down('jump'),down:i.down('drop'),face:this.camYaw+Math.PI};
  for(const k of i.take()){if(k==='dodge')p.dodge(m.x||m.y?{x,z}:{x:-Math.sin(this.camYaw),z:-Math.cos(this.camYaw)});else if(k==='lock')this.toggleLock(p);else if(SLOTS.includes(k)){p.held[k]=true;if(!p.tryCast(k))this.queued={k,t:.22}}}
  if(this.queued){if((this.queued.t-=1/60)<0)this.queued=null;else if(p.tryCast(this.queued.k))this.queued=null}
  for(const s of SLOTS)if(p.held[s]&&!i.down(s))p.release(s);if(p.held.light&&p.abilities.light?.auto!==false&&p.state!=='dodge')p.tryCast('light');return out}
 // Computer teammates: stay near you, hit what you hit
 think(p,dt){const me=this.me||this.players.find(q=>!q.bot);if(!me||p.idle)return{x:0,z:0};p.brain=(p.brain||0)-dt;const foe=this.foes(p.pos,12).filter(e=>e.type!=='giant'||p.pos.distanceTo(e.pos)<8).sort((a,b)=>a.pos.distanceTo(p.pos)-b.pos.distanceTo(p.pos))[0];const slot=p.id%8/8*6.283,home=me.pos.clone().add(new V(Math.sin(slot)*3,0,Math.cos(slot)*3));let goal=home,stop=.8;if(foe&&me.pos.distanceTo(p.pos)<14){goal=foe.pos;stop=foe.solid+1.1}const d=goal.clone().sub(p.pos).setY(0),l=d.length();
  if(foe&&l<stop+.4&&p.brain<=0){p.aim=null;const B=BOT[p.kitOf]||[],s=Math.random()<.35&&B[Math.random()*B.length|0];if(s&&p.tryCast(s)){const hold=p.casts;if(p.kit[s+'Up'])this.at(1.1,()=>p.casts===hold&&p.release(s))}else p.tryCast('light');p.brain=.5+Math.random()*.8}if(l<stop)return{x:0,z:0};d.normalize();return{x:d.x,z:d.z,sprint:l>9}}
 toggleLock(p){if(this.lockOn){this.lockOn=null;return}const d=new V(-Math.sin(this.camYaw),0,-Math.cos(this.camYaw));let best=-1;for(const e of this.foes(p.pos,40)){const v=e.pos.clone().sub(p.pos),l=v.length(),s=v.normalize().dot(d)-l*.012;if(s>best){best=s;this.lockOn=e}}}
 camera(dt){const p=this.me;if(!p)return;const i=this.input,c=this.gfx.cam,l=i.look();this.camYaw-=l.x;this.camPitch=Math.max(-1.1,Math.min(1.25,this.camPitch+l.y));
  if(this.lockOn){if(this.lockOn.dead||this.lockOn.pos.distanceTo(p.pos)>50)this.lockOn=null;else{const v=this.lockOn.chest.sub(p.chest),h=Math.hypot(v.x,v.z),y=Math.atan2(-v.x,-v.z),k=1-Math.exp(-dt*7);this.camYaw+=Math.atan2(Math.sin(y-this.camYaw),Math.cos(y-this.camYaw))*k;this.camPitch+=(Math.max(-.5,.2-Math.atan2(v.y,h)*.6)-this.camPitch)*k}}
  const f=this.focus??=p.pos.clone();const k=1-Math.exp(-dt*(this.snapCam?1e3:14));f.x+=(p.pos.x-f.x)*k;f.z+=(p.pos.z-f.z)*k;f.y+=(p.pos.y-f.y)*(this.snapCam?1:1-Math.exp(-dt*10));this.snapCam=false;
  const zoom=p.kit.zoom||1,fov=58/zoom;if(Math.abs(c.fov-fov)>.05){c.fov+=(fov-c.fov)*(1-Math.exp(-dt*14));c.updateProjectionMatrix()}
  const q=new T.Quaternion().setFromEuler(new T.Euler(-this.camPitch,this.camYaw,0,'YXZ')),side=p.kit.zoom>1?.75:.45,want=(p.kit.camDist||this.camDist)/(p.kit.zoom>1?1.6:1),pivot=f.clone().setY(f.y+(p.kit.camHeight||1.55)).add(new V(side,0,0).applyQuaternion(q)),back=new V(0,0,1).applyQuaternion(q);
  const free=this.col.ray(pivot,back,want+.3)-.3,dist=Math.max(.5,Math.min(want,free));this.cd=this.cd==null||dist<this.cd?dist:this.cd+(dist-this.cd)*(1-Math.exp(-dt*5));c.position.copy(pivot).addScaledVector(back,this.cd);if(c.position.y<.15)c.position.y=.15;c.quaternion.copy(q);
  const s=this.fx.shakeAmt;if(s>.001){const t=performance.now()*.001,a=s*s*.12+s*.03;c.position.add(new V(Math.sin(t*71)*a,Math.sin(t*83+1)*a,0).applyQuaternion(q));c.rotateZ(Math.sin(t*63)*a*.25)}
  if(this.cine){this.cine.t+=dt;if(this.cine.t>=this.cine.dur)this.cine=null;else this.cine.f(c,this.cine.t/this.cine.dur)}}
 // Temporary camera for an ultimate, only for the player who used it. f(cam, 0..1)
 cinematic(p,dur,f){if(p.id===this.net.id){this.cine?.end?.();this.cine={t:0,dur,f}}}
 frame(dt){if(this.film){this.film.step(Math.min(dt,1));if(this.film)return}dt=Math.min(dt,.1);let g=dt;if(this.fx.stop>0){this.fx.stop-=dt;g=dt*.08}else if(this.fx.slow){const w=this.fx.slow;g=dt*w.k;if((w.left-=dt)<=0)this.fx.slow=null}const n=Math.max(1,Math.ceil(g/.034));for(let i=0;i<n;i++)this.step(g/n);this.camera(dt);(this.noise??=new SfxWorld(this)).update(dt);this.fx.update(g);this.ui?.hud(this,dt)}
 dispose(){this.cine?.end?.();this.noise?.dispose();this.noise=null;this.film?.end();for(const p of this.players)p.dispose();for(const e of this.enemies)e.dispose();this.arena.dispose?.()}
}
export {CAST};
