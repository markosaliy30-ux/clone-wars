// Everything Cyberevan has built. Lives next to the kit, so machines finish their time even if his powers are borrowed for a moment.
import * as T from 'three';import {BANK} from '../sfx.js';import {Streaks,BEAM,FLAME,THREAD,PULSE,SOFT,clamp,ease,back,span,smooth} from './m04_lib.js';import {KINDS,assemble,tickMetal} from './m04_models.js';
const V=T.Vector3,CY='#19c8ff',MED='#39ffb0',GOLD='#ffc23c',UP=new V(0,1,0),wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),LIFE=30,TAU=Math.PI*2;
BANK.m04_mini=s=>{s.noise({d:.05,f:2600,to:700,g:.28});s.tone({f:210,to:80,d:.05,g:.25,type:'square'})};
BANK.m04_hum=s=>{s.tone({f:880,to:840,d:.34,g:.05,type:'sawtooth'});s.tone({f:1320,d:.34,g:.04})};
BANK.m04_servo=s=>{s.tone({f:140,to:420,d:.3,g:.14,type:'sawtooth'});s.noise({d:.12,f:3000,to:1400,g:.16,at:.28});s.tone({f:320,to:150,d:.08,g:.3,type:'square',at:.3})};
BANK.m04_clank=s=>{s.tone({f:330,to:120,d:.12,g:.4,type:'triangle'});s.tone({f:1370,to:1200,d:.2,g:.08});s.noise({d:.07,f:2400,g:.3})};
BANK.m04_online=s=>[440,660,990].forEach((f,i)=>s.tone({f,d:.12,g:.12,type:'triangle',at:i*.06}));
BANK.m04_heal=s=>[784,1175].forEach((f,i)=>s.tone({f,d:.3,g:.07,at:i*.09}));
BANK.m04_radio=s=>[0,.07,.14].forEach((at,i)=>s.tone({f:[1200,1500,1200][i],d:.05,g:.07,type:'square',at}));
BANK.m04_down=s=>{s.tone({f:400,to:60,d:.6,g:.25,type:'sawtooth'});s.noise({d:.5,f:900,to:120,g:.3})};
BANK.m04_casino=s=>{s.tone({f:60,to:30,d:.9,g:.6});for(let i=0;i<14;i++)s.tone({f:[523,659,784,1047,1319][i%5],d:.14,g:.12,type:'triangle',at:.75+i*.055})};
BANK.m04_luck=s=>{for(let i=0;i<12;i++)s.tone({f:[1047,1319,1568,2093][i%4],d:.12,g:.12,type:'square',at:i*.05});s.tone({f:90,to:45,d:.5,g:.5})};
const A=new V,B=new V,D=new V,N=new V,W=new V;const store=new WeakMap;
export function works(g,p){let w=store.get(p);if(!w)store.set(p,w=new Works(g,p));w.wake();return w}
class Works{
 constructor(g,p){this.g=g;this.p=p;this.list=[];this.scrap=60;this.casinos=0;this.kit=null;this.no=0}
 wake(){if(this.S)return;this.S=new Streaks(this.g,96);const e=this.tick=this.g.fx.add(new T.Group,1e8,(l,dt)=>this.tick&&this.frame(dt));e.obj.removeFromParent()}
 sleep(){if(!this.S)return;this.S.dispose();this.S=null;this.tick.kill();this.tick=null}
 cost(k){return KINDS[k].cost+(k===4?45*this.casinos:0)}
 kitEnd(){this.kit=null;if(this.p.gone)this.clear()}
 clear(){for(const b of[...this.list])this.remove(b);this.sleep()}
 frame(dt){const g=this.g;if(this.p.gone){this.clear();return}if(!this.kit&&!this.list.length){this.sleep();return}tickMetal(g.fx.time.value);const S=this.S;S.begin();for(let i=0;i<this.list.length;i++){const b=this.list[i];if(!this.step(b,dt,S))i--}this.kit?.draw(S,dt);S.end()}
 // -- putting one up and taking it away --
 raise({b:kind,at,y}){const g=this.g,K=KINDS[kind];const same=this.list.filter(b=>!b.dying&&(b.kind===4)===(kind===4));while(same.length>=(kind===4?1:3))this.fall(same.shift());if(kind===4)this.casinos++;
  const M=assemble(g,kind),b={...M,kind,n:++this.no,pos:new V(...at),yaw:y,t:0,left:LIFE+(kind===4?4:0),dying:0,rise:kind===4?1.7:1,ay:0,ap:0,look:0,cool:0,heat:0,spin:0,shot:0,luck:{},far:{},line:[0,0,0]};M.root.position.copy(b.pos);M.root.rotation.y=y;g.arena.root.add(M.root);
  const c=Math.cos(y),s=Math.sin(y),[hx,hz,h]=K.box;b.col=g.col.add({x:b.pos.x,z:b.pos.z,hx,hz,y0:b.pos.y,y1:b.pos.y+h,yaw:y});
  if([2,3,4].includes(kind)){const m=new T.Mesh(g.fx.box.disc,g.fx.mat(K.color,{frag:'float r=length(vUv*2.-1.),q=atan(vUv.y-.5,vUv.x-.5);float w=fract(r*1.6-t*.45);a=smoothstep(.975,.99,r)*smoothstep(1.,.995,r)*(.35+.65*step(.35,fract(q*7.64+t*.3)))+smoothstep(.9,1.,w)*smoothstep(1.,.3,r)*.2+pow(r,6.)*.09;a*=life*step(r,1.);'}));m.rotation.x=-Math.PI/2;m.position.copy(b.pos).y+=.06;m.renderOrder=3;b.disc=m;g.arena.root.add(m)}
  this.list.push(b);this.pose(b,0);g.sound(kind===4?'m04_casino':'m04_servo',b.pos);const R=K.r;g.fx.ring(b.pos,{color:K.color,to:R*2,dur:.5});g.fx.burst(b.pos,{n:kind===4?26:14,kind:'smoke',color:'#857a70',size:kind===4?.7:.35,speed:kind===4?5:3,gravity:0,life:.9,jitter:R*.6});g.fx.burst(b.pos,{n:kind===4?50:26,color:K.color,color2:'#ffb04a',speed:8,dir:UP,spread:.7,life:.8,gravity:-14,size:.05,jitter:R*.5});g.fx.shake(kind===4?.8:.3,b.pos);b.beat=0;return b}
 fall(b){if(b.dying)return;b.dying=.001;this.g.col.remove(b.col);this.g.sound('m04_down',b.pos)}
 remove(b){const g=this.g;if(!b.dying)g.col.remove(b.col);b.root.removeFromParent();b.sign?.dispose();if(b.disc){b.disc.removeFromParent();b.disc.material.dispose()}const i=this.list.indexOf(b);if(i>=0)this.list.splice(i,1)}
 // Unfolding, u = seconds since it started. Going away runs the same thing backwards.
 pose(b,t){const J=b.J,at=n=>J[n].userData.at,k=b.kind;
  if(k===4){J.base.position.y=-3.05*(1-ease(span(t,.05,.85)))+(t<.85&&t>.05?Math.sin(t*90)*.012:0);const c=back(span(t,.8,1.15));J.crown.scale.setScalar(Math.max(.001,c));J.crown.position.y=at('crown').y-1.2*(1-c);const d=back(span(t,1.05,1.35));J.die.scale.setScalar(Math.max(.001,d));J.lever.scale.setScalar(Math.max(.001,back(span(t,.7,.95))));return}
  J.base.position.y=-1.75*(1-back(span(t,0,.32)));
  if(k<2){const h=back(span(t,.26,.5));J.head.position.y=at('head').y*(.25+.75*h);J.head.scale.setScalar(.35+.65*h);b.fold=1-back(span(t,.42,.72));if(k===0)J.bar.position.z=.3-.42*(1-back(span(t,.6,.8)))}
  if(k===2){const h=back(span(t,.32,.62));J.wl.position.x=.02+.26*h;J.wl.rotation.set(0,0,-1.25*(1-h));J.wr.position.x=-.02-.26*h;J.wr.rotation.set(0,Math.PI,-1.25*(1-h));J.top.scale.setScalar(Math.max(.001,back(span(t,.6,.85))))}
  if(k===3){J.mid.position.y=.35+(at('mid').y-.35)*back(span(t,.24,.5));J.tip.position.y=.1+(at('tip').y-.1)*back(span(t,.44,.72));J.dish.scale.setScalar(Math.max(.001,back(span(t,.62,.88))))}}
 // Noises and sparks at the moments when parts lock in place
 beats(b){const g=this.g,L=b.kind===4?[.85,1.15,1.35]:[.3,.5,.75],i=b.beat;if(i<3&&b.t>=L[i]){b.beat++;const y=b.kind===4?[.3,3,4.7][i]:[.2,.95,1.3][i],p=A.copy(b.pos).setY(b.pos.y+y);g.sound('m04_clank',p,{rate:.8+i*.25});g.fx.burst(p,{n:b.kind===4?26:12,color:'#ffd9a0',color2:b.K.color,speed:6,life:.5,gravity:-12,size:.045,jitter:b.K.r*.4});g.fx.shake(b.kind===4?.45:.14,p);if(i===2){g.fx.flash(p,{color:b.K.color,size:b.kind===4?6:2.4,dur:.22});if(b.kind!==4)g.sound('m04_online',p);else{g.fx.burst(p,{n:70,color:GOLD,color2:'#ff4a7a',speed:9,dir:UP,spread:.8,life:1.2,gravity:-9,size:.07});g.fx.ring(b.pos,{color:GOLD,to:9,dur:.7})}}}}
 step(b,dt,S){const g=this.g,J=b.J,p=this.p;b.t+=dt;b.left-=dt;if(b.left<=0)this.fall(b);
  if(b.dying){b.dying+=dt;const D=b.kind===4?.9:.6,u=b.dying/D;if(u>=1){g.fx.burst(b.pos,{n:16,kind:'smoke',color:'#857a70',size:.4,speed:2.5,gravity:0,life:.8,jitter:b.K.r*.5});this.remove(b);return false}this.pose(b,b.rise*(1-u));if(b.sign)b.sign.uniforms.on.value=(1-u)*(Math.sin(b.t*60)>0?1:.2);if(b.disc)b.disc.material.uniforms.life.value=1-u;if(Math.random()<dt*22)g.fx.burst(A.copy(b.pos).setY(b.pos.y+.3+Math.random()),{n:5,color:'#ffb04a',speed:5,life:.45,size:.05,gravity:-12,jitter:b.K.r*.4});return true}
  if(b.t<b.rise){this.pose(b,b.t);this.beats(b);if(b.disc)b.disc.material.uniforms.life.value=smooth(b.t/b.rise);
   // threads of light from his hand pull it up
   if(b.t<.65&&p.up){p.bone('hand_l',A);for(let i=0;i<3;i++){const a=i*TAU/3+b.t*5;S.line(A,B.set(b.pos.x+Math.cos(a)*b.K.r*.7,b.pos.y+.1+b.t*1.4,b.pos.z+Math.sin(a)*b.K.r*.7),.16,b.K.color,1-b.t/.65,THREAD)}}
   if(b.sign){const on=span(b.t,1.15,1.6);b.sign.uniforms.on.value=on>=1?1:on>0&&Math.sin(b.t*70)>.1-on?1:.05}if(b.kind<2)this.point(b,dt,true);return true}
  if(b.beat<3){b.beat=2;this.beats(b)}if(!b.set){b.set=true;this.pose(b,99);if(b.sign)b.sign.uniforms.on.value=1;if(b.disc)b.disc.material.uniforms.life.value=1}
  // the last three seconds: warning flicker
  if(b.left<3){const f=Math.sin(b.t*(20+(3-b.left)*12))>-.3?1:.35;if(b.sign)b.sign.uniforms.on.value=f;if(b.disc)b.disc.material.uniforms.life.value=f;if(Math.random()<dt*5)g.fx.burst(A.copy(b.pos).setY(b.pos.y+.9),{n:4,color:'#ffb04a',speed:3,life:.35,gravity:-12,jitter:.3})}
  [this.mini,this.laser,this.med,this.radio,this.casino][b.kind].call(this,b,dt,S);return true}
 // -- turrets --
 muzzle(b,z,out){return b.J.gun.localToWorld(out.set(0,0,z))}
 point(b,dt,idle){const g=this.g,J=b.J,U=this.ultAt;b.look-=dt;const head=A.set(0,b.kind?1.62:1.27,0).add(b.pos);if(!idle&&b.look<=0){b.look=.25;let best=null,bd=b.K.range;for(const e of g.enemies){if(e.dead||e.status.control||e.pos.y<-9)continue;const d=e.pos.distanceTo(b.pos)-e.radius;if(d<bd){const c=e.chest,v=B.copy(c).sub(head),l=v.length();if(g.col.ray(head,v.divideScalar(l),l)>=l-e.radius-.6){bd=d;best=e}}}b.tgt=best}
  if(b.tgt?.dead)b.tgt=null;let y=Math.sin(b.t*.8+b.n)*.7,x=-.05,ok=false;const to=U||b.tgt?.chest;if(to&&!idle){D.copy(to).sub(head);y=wrap(Math.atan2(D.x,D.z)-b.yaw);x=-Math.atan2(D.y,Math.hypot(D.x,D.z));ok=true}const dy=wrap(y-b.ay),m=(ok?7:1.6)*dt;b.ay+=clamp(dy,-m,m);b.ap+=clamp(x-b.ap,-m*.7,m*.7);J.head.rotation.y=b.ay;b.kick=(b.kick||0)*Math.exp(-dt*18);J.gun.rotation.x=b.ap+(b.fold||0)*1.3;J.gun.position.z=J.gun.userData.at.z-b.kick*.09;return ok&&Math.abs(dy)<.14}
 mini(b,dt,S){const g=this.g,on=this.point(b,dt)&&!this.ultAt;b.spin+=((on?1:0)-b.spin)*(1-Math.exp(-dt*(on?6:1.8)));b.J.bar.rotation.z+=b.spin*dt*34;b.cool-=dt;
  if(on&&b.spin>.8&&b.cool<=0){b.cool=.12;b.shot++;const from=this.muzzle(b,1.2,new V),e=b.tgt,to=e.chest;to.x+=(Math.random()-.5)*e.radius;to.y+=(Math.random()-.5)*e.height*.35;to.z+=(Math.random()-.5)*e.radius;const dir=to.sub(from).normalize(),h=g.ray(from,dir,b.K.range+4,{pad:.25});b.tr={a:from,b:h.point,t:.06};b.kick=1;g.sound('m04_mini',from,{gain:.5,rate:.95+Math.random()*.1});g.fx.burst(h.point,{n:4,color:'#ffd9a0',color2:CY,speed:4,life:.24,size:.045});if(b.shot%2)g.fx.burst(b.J.gun.localToWorld(N.set(.2,0,0)),{n:2,color:'#e0a848',speed:2,dir:UP,life:.7,gravity:-14,size:.03,bright:.9});if(h.target&&b.shot%2===0)g.hit(this.p,h.target,5,{at:h.point,weak:h.weak,meter:.25,quiet:true})}
  if(b.tr){const r=b.tr;r.t-=dt;if(r.t<=0)b.tr=null;else{S.line(r.a,r.b,.055,'#9fe6ff',1,BEAM);D.copy(r.b).sub(r.a).normalize();S.line(r.a,B.copy(r.a).addScaledVector(D,.7),.2,'#7fdcff',1.2,FLAME)}}}
 laser(b,dt,S){const g=this.g,on=this.point(b,dt)&&!this.ultAt;const was=b.on;b.on=on;b.heat=on&&b.last===b.tgt?Math.min(1,b.heat+dt*.35):0;b.last=b.tgt;if(!on)return;const from=this.muzzle(b,.72,A),dir=D.copy(b.tgt.chest).sub(from).normalize(),h=g.ray(from,dir,b.K.range+4,{pad:.1}),w=.09+.09*b.heat;S.line(from,h.point,w,CY,1+b.heat*.4,BEAM);S.line(from,h.point,w*2.2,'#5ad8ff',.35+.4*b.heat,THREAD);b.cool-=dt;if(b.cool<=0){b.cool=.3;g.sound('m04_hum',from,{gain:.6,rate:.9+b.heat*.4});g.fx.burst(h.point,{n:7,color:'#fff',color2:CY,speed:6,life:.32,size:.045});if(h.target)g.hit(this.p,h.target,4.5+4.5*b.heat,{at:h.point,weak:h.weak,meter:.25,quiet:true})}
  if(!was)g.fx.flash(from,{color:CY,size:1.4,dur:.15})}
 // -- helpers for the team --
 med(b,dt,S){const g=this.g,J=b.J;J.top.rotation.y+=dt*1.6;J.top.position.y=J.top.userData.at.y+Math.sin(b.t*2.2)*.05;b.cool-=dt;const beat=b.cool<=0;if(beat)b.cool=1;A.copy(b.pos).y+=2.15;for(const q of g.players){if(!q.up||q.hp>=q.maxHp-.5||q.pos.distanceTo(b.pos)>b.K.range)continue;S.line(A,q.bone('spine_02',B),.13,MED,.85,PULSE);if(beat){g.heal(this.p,q,5);g.sound('m04_heal',q.pos);g.fx.ring(q.pos,{color:MED,to:1.3,dur:.5,opacity:.7})}}}
 radio(b,dt,S){const g=this.g,J=b.J;J.dish.rotation.y=Math.sin(b.t*.9)*1.5;J.tip.rotation.y+=dt*.6;b.cool-=dt;const beat=b.cool<=0;if(beat){b.cool=.5;b.k=(b.k||0)+1;A.copy(b.pos).y+=4.4;if(b.k%3===0){g.fx.ring(A,{color:CY,from:.2,to:3.4,dur:1,opacity:.55});g.sound('m04_radio',A,{gain:.7})}}A.copy(b.pos).y+=4.42;for(const q of g.players){if(!q.up||q.pos.distanceTo(b.pos)>b.K.range)continue;S.line(A,q.bone('head',B).setY(B.y+.25),.1,CY,.45,PULSE);if(beat){const had=q.has('radio');g.buff(this.p,q,{id:'radio',dur:1.2,speed:1.3,dmg:1.2,charge:1.25,cdr:1.2,...(had?{}:{color:CY,label:'Radio tower: faster and stronger'})})}}}
 // Ten lucky seconds for each gambler at each casino, and they only run while he stands inside its light
 casino(b,dt,S){const g=this.g,J=b.J,p=this.p;J.die.rotation.x+=dt*.9;J.die.rotation.y+=dt*1.4;J.die.position.y=J.die.userData.at.y+Math.sin(b.t*1.8)*.07;let won=0;
  for(const q of g.players){if(q.kitOf!=='c08'||!q.up)continue;const inside=q.pos.distanceTo(b.pos)<b.K.range,left=b.luck[q.id]??10;if(p.mine){if(inside&&left>.2){if(!q.has('luck')&&!((b.far[q.id]||0)>0)){g.buff(p,q,{id:'luck',dur:left,color:GOLD,label:'Casino luck: the odds are reversed'});b.far[q.id]=.4}b.far[q.id]-=dt;b.luck[q.id]=left-dt;b.mine=q.id}else if(!inside&&b.mine===q.id&&q.has('luck')){g.unbuff(p,q,'luck');b.mine=null;b.far[q.id]=0}}
   if(inside&&q.has('luck')){won=1;S.line(J.die.getWorldPosition(A),q.bone('spine_03',B),.2,GOLD,.9,PULSE);if(Math.random()<dt*14)g.fx.burst(q.pos,{n:2,color:GOLD,speed:1.4,gravity:2.5,life:.8,jitter:.5})}}
  const u=b.sign.uniforms;if(won&&!b.won){b.wonT=0;g.sound('m04_luck',b.pos);A.set(0,1,1.1);J.base.localToWorld(A);g.fx.burst(A,{n:60,color:GOLD,color2:'#fff0b0',speed:8,dir:UP,spread:.7,life:1.3,gravity:-13,size:.075});g.fx.ring(b.pos,{color:GOLD,to:b.K.range,dur:.7});g.fx.flash(A.setY(b.pos.y+3),{color:GOLD,size:8,dur:.3});g.fx.shake(.5,b.pos)}b.won=won;b.wonT=(b.wonT??9)+dt;
  const pull=b.wonT<.7?Math.sin(clamp(b.wonT/.7)*Math.PI):0;J.lever.rotation.x=pull*1.5;u.stop.value+=((won&&b.wonT>.35?1:0)-u.stop.value)*Math.min(1,dt*9);u.glow.value+=((won?.9+.5*Math.sin(b.t*16):0)-u.glow.value)*Math.min(1,dt*10);if(won&&Math.random()<dt*7)g.fx.burst(J.base.localToWorld(A.set(0,.95,.95)),{n:5,color:GOLD,color2:'#ffe9a8',speed:4.5,dir:UP,spread:.6,life:.9,gravity:-13,size:.07});
  // two searchlights sweep the sky
  for(let i=0;i<2;i++){const s=i?-1:1,a=b.t*.55*s+i;J.base.localToWorld(A.set(s*1.3,3.05,-.68));S.line(A,B.set(A.x+Math.sin(a)*5,A.y+11,A.z+Math.cos(a)*5),1.5,i?'#ff7ab0':GOLD,.26*u.on.value,SOFT)}}
}
