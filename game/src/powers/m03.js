// Gojemi: violet lightning, and space that does what he tells it to. He barely moves.
import * as T from 'three';import {BANK} from '../sfx.js';import {direct,slow} from '../cine.js';import {plate,warm,fit} from './m03_cine.js';import {prepare,strand as strand0,line,bolt,sheet,mat,ring,G} from './m03_fx.js';
const V=T.Vector3,COL='#8a3dff',HI='#c3a0ff',PALE='#e9dcff',R=Math.random;
BANK.gj_flick=s=>{s.noise({d:.09,f:5200,to:1500,q:.6,g:.42});s.tone({f:1700,to:190,d:.08,g:.16,type:'sawtooth'});for(let i=0;i<3;i++)s.noise({d:.02,f:6800,q:3,g:.22,at:.03+i*.028})};
BANK.gj_push=s=>{s.tone({f:96,to:26,d:.6,g:1});s.noise({d:.5,f:1500,to:90,q:.5,g:.75});s.noise({d:.9,f:300,to:60,q:.4,g:.35,at:.08})};
BANK.gj_draw=s=>{s.tone({f:48,to:210,d:.62,g:.5,type:'triangle'});s.noise({d:.62,f:200,to:3600,q:1.4,g:.4});for(let i=0;i<9;i++)s.noise({d:.018,f:5200+i*250,q:4,g:.2,at:.04+i*.062})};
BANK.gj_snap=s=>{s.noise({d:.035,f:2600,q:1.2,g:.75});s.tone({f:2100,to:900,d:.03,g:.25,type:'square'})};
BANK.gj_zap=s=>{s.noise({d:.17,f:4300,to:420,q:.5,g:.62});s.tone({f:150,to:42,d:.2,g:.6});for(let i=0;i<4;i++)s.noise({d:.02,f:7000,q:3,g:.24,at:.05+i*.03})};
BANK.gj_still=s=>{s.tone({f:720,to:180,d:.55,g:.22,type:'sine'});s.tone({f:1085,to:271,d:.55,g:.12});s.noise({d:.5,f:2600,to:240,q:2.5,g:.22})};
BANK.gj_block=s=>{s.tone({f:420,to:140,d:.35,g:.3});s.tone({f:633,to:211,d:.35,g:.16});s.noise({d:.2,f:900,to:200,q:2,g:.25})};
BANK.gj_rise=s=>{s.tone({f:34,to:92,d:1.3,g:.55,type:'triangle'});s.noise({d:1.35,f:160,to:900,q:.7,g:.3});for(let i=0;i<14;i++)s.noise({d:.02,f:4600+i*200,q:4,g:.07+i*.012,at:.2+i*i*.0055})};
BANK.gj_sky=s=>{s.noise({d:.14,f:7500,to:1400,q:.35,g:1});s.tone({f:74,to:18,d:1.9,g:1});s.noise({d:1.7,f:850,to:45,q:.4,g:1,at:.03});s.noise({d:2.6,f:190,to:36,q:.5,g:.7,at:.35})};
export const gojemiAbilities={
 light:{name:'Idle spark',short:'Spark',cd:0,desc:'Flicks lightning from two fingers, up to 16 metres. Every third flick hits harder. He can walk while he does it.'},
 heavy:{name:'Make room',short:'Make room',cd:5,desc:'He is suddenly in front of his target, and one palm throws everything near him away. Used while "Come here" is still pulling, push meets pull and both go off in one violet blast.'},
 q:{name:'Come here',short:'Come here',cd:9,desc:'Closes his hand on a point in the air. It drags small enemies together, then bursts.'},
 e:{name:'Pass it on',short:'Pass it on',cd:8,desc:'Snaps his fingers. Lightning strikes one enemy and jumps to up to five more. A lone enemy is struck twice.'},
 r:{name:'Not today',short:'Not today',cd:14,desc:'For three seconds everything slows to a stop before it reaches him. Then it is all thrown back.'},
 ult:{name:'Out of the blue',short:'Out of the blue',desc:'Freezes his target and everyone around it. Then he brings down one enormous lightning strike.'}};
export function gojemi(k){const{p,g}=k,fx=g.fx,S=new Set;let n=0,gone=false,shield=null,mood=null,core=null,run=null,idle=0,film=null,far=null,stroll=0;prepare(g);if(p.id===g.net.id)warm(g,'london');
 // pity makes his lightning thicker and wilder
 const fury=()=>p.pity>1?Math.min(2,1.25+Math.log2(p.pity)*.12):1,strand=(a,b,o={})=>{const f=fury();return strand0(a,b,f>1?{...o,w:(o.w||.1)*f,forks:Math.round((o.forks||0)*f)+1}:o)};
 // He is here, then he is there: all that stays is a thin line
 const trace=(a,b)=>{if(a.distanceTo(b)<1)return;const up=y=>v=>v.clone().setY(v.y+y),A=up(1.05)(a),B=up(1.05)(b);bolt(g,[line([A,A.clone().lerp(B,.33),A.clone().lerp(B,.66),B],{w:.022,shake:0})],{dur:.5,color:'#a45cff'});const e=fx.beam(A,B,{color:HI,width:.022,dur:.28,opacity:.9});e.obj.renderOrder=19;fx.flash(A,{color:COL,size:1.5,dur:.14});ring(g,a,{color:HI,from:.2,to:1.5,dur:.3,op:.7})};
 const step=(c,at,keep)=>{const t=c.target?.enemy&&!c.target.dead?c.target:null;if(!t)return;const d=t.pos.clone().sub(p.pos).setY(0),gap=d.length()-t.solid-keep;if(gap<1.5||gap>18)return;const from=p.pos.clone(),dur=Math.max(.034,gap/(6*p.mul.spd));c.at(at,()=>{c.dash(gap,dur,d);g.sound('gj_flick',from,{rate:1.6,gain:.8});k.at(dur+.034,()=>trace(from,p.pos.clone()))})};
 const keep=e=>(S.add(e),e),glow=v=>{if(p.aura)p.aura.power=v},fwd=()=>p.forward,right=()=>{const f=p.forward;return new V(-f.z,0,f.x)};
 // tip of the two raised fingers
 const tip=(s,d=.17)=>{const b=p.body?.bones['hand_'+s],o=p.bone('hand_'+s);return b?o.add(new V(s==='r'?-.19:.19,.98,-.05).multiplyScalar(d).applyQuaternion(b.getWorldQuaternion(new T.Quaternion))):o};
 // What a straight shot reaches: {t,pt,weak}
 const reach=(c,range)=>{const from=p.chest,t=c.target?.enemy&&!c.target.dead?c.target:null,to=t&&t.type!=='giant'?t.chest:c.point.clone(),d=to.clone().sub(from),l=d.length()||1;d.divideScalar(l);const h=g.ray(from,d,range);if(h.target)return{t:h.target,pt:h.point,weak:h.weak};if(t&&l<range&&h.dist>l-t.radius-.3)return{t,pt:to.addScaledVector(d,-t.radius*.7),weak:null};return{t:null,pt:h.point,wall:h.wall}};
 const floor=v=>{const y=g.col.ground(v.x,v.z,v.y+.6);return v.clone().setY(Number.isFinite(y)?y:0)};
 const top=e=>{e.obj.renderOrder=22;return e};
 // little arcs that run away over the ground
 const crawl=(at,r,cnt,{w=.05,dur=.35,color=COL}={})=>{const L=[];for(let i=0;i<cnt;i++){const a=(i+R()*.8)/cnt*6.283,q=r*(.6+R()*.5);L.push(strand(at.clone().setY(at.y+.14),new V(at.x+Math.sin(a)*q,at.y+.10,at.z+Math.cos(a)*q),{w,jag:.09,forks:1,taper:.15,shake:.12}))}return bolt(g,L,{color,dur,grow:.35})};
 const chips=(at,cnt,sp,up)=>{fx.burst(at,{n:cnt,color:'#4b4650',color2:'#6d6673',speed:sp,size:.07,gravity:-17,life:.95,bright:.7,drag:1,jitter:.7,dir:up?new V(0,1,0):null,spread:.8})};
 const dust=(at,cnt,sp,size=.5)=>fx.burst(at,{n:cnt,kind:'smoke',color:'#8d8592',size,speed:sp,gravity:0,life:.85,jitter:.5,drag:3});
 function light(c){const i=n++,s=i%2?'l':'r',big=i%3===2;c.play('flick_'+s,{chain:.31,move:.7});c.at(.03,()=>fx.flash(tip(s),{color:HI,size:.35,dur:.08}));
  c.at(.1,()=>{const a=tip(s),h=reach(c,16),d=h.pt.clone().sub(a).normalize();g.sound('gj_flick',a,{rate:big?.72:.95+R()*.2});bolt(g,strand(a,h.pt,{w:big?.13:.085,jag:big?.09:.07,forks:big?5:3,taper:.7}),{dur:big?.32:.26,color:big?'#a45cff':COL});fx.flash(a,{color:HI,size:big?.95:.65,dur:.09});fx.burst(a,{n:5,color:HI,color2:'#fff',speed:5,dir:d,spread:.4,size:.022,life:.2});
   if(h.t){g.impact(h.pt,{color:big?'#b57bff':HI,power:big?1.15:.62,dir:d,sound:big?'heavy':'punch'});g.hit(p,h.t,big?19:10,{at:h.pt,weak:h.weak,from:p.pos,push:big?10:3});if(big)crawl(floor(h.t.pos),1.7,5)}
   else if(h.wall){fx.flash(h.pt,{color:HI,size:.8});fx.burst(h.pt,{n:9,color:HI,speed:4,life:.3,dir:d.negate()});g.arena.hitProps?.(h.pt,.6,10,p)}})}
 function heavy(c){if(c.d?.m)return both(c,new V(...c.d.m));step(c,.14,1.7);c.play('palm_push',{chain:.46});glow(1.3);g.sound('swing',p.pos,{rate:.5});ring(g,p.pos,{color:HI,from:3.2,to:.5,dur:.26,opacity:.7});
  for(let i=0;i<3;i++)c.at(.08+i*.07,()=>{const a=p.bone('hand_r');bolt(g,[0,1].map(()=>strand(a,a.clone().add(new V(R()-.5,R()-.5,R()-.5).multiplyScalar(.9)),{w:.035,jag:.2,taper:.1})),{dur:.12})});
  c.at(.3,()=>{glow(0);const a=p.bone('hand_r').addScaledVector(fwd(),.25),o=p.pos.clone(),f=fwd(),face=p.face;g.sound('gj_push',o);
   sheet(g,G.dome,'push',.46,{color:'#9a5cff'},(m,l)=>{const e=1-(1-l)**3.2;m.position.copy(o).addScaledVector(f,.4+e*1.1);m.rotation.y=face;m.scale.set(.7+e*6,.6+e*4.2,.7+e*6.2)});
   fx.flash(a,{color:HI,size:3.2,dur:.16});ring(g,o,{color:HI,from:.6,to:7.4,dur:.42});ring(g,a,{color:'#fff',from:.2,to:2.6,dur:.24,up:f});crawl(o,5.6,9,{w:.065,dur:.45});
   for(let i=0;i<10;i++){const q=(i/10)*6.283;dust(new V(o.x+Math.sin(q)*1.4,o.y+.15,o.z+Math.cos(q)*1.4),5,6,.7)}fx.burst(a,{n:34,color:HI,color2:'#fff',speed:17,dir:f,spread:.75,size:.04,life:.36,gravity:0});chips(o,18,8);fx.shake(.6,o);
   const hits=g.sphere(p,o.clone().addScaledVector(f,1.2).setY(o.y+1),5.6,{dmg:36,push:32,launch:8});for(const h of hits){fx.flash(h.point,{color:HI,size:1.5});fx.burst(h.point,{n:12,color:HI,color2:'#fff',speed:9,dir:h.target.pos.clone().sub(o).setY(.6).normalize(),life:.35})}if(hits.length){g.impact(hits[0].point,{color:HI,power:2.1,dir:f})}})}
 function q(c){const h=c.target?.enemy&&!c.target.dead?c.target.pos.clone():c.point.clone(),d=h.clone().sub(p.pos).setY(0);if(d.length()>14)d.setLength(14);if(d.length()<2.2)d.copy(fwd()).multiplyScalar(2.2);const wall=g.col.ray(p.chest,d.clone().normalize(),d.length());if(wall<d.length())d.setLength(Math.max(1,wall-.5));
  const giant=c.target?.type==='giant',gr=floor(p.pos.clone().add(d).setY(Math.max(p.pos.y,h.y)));if(giant)gr.addScaledVector(d.clone().normalize(),-2.6);const at=gr.clone().setY(gr.y+1.6);c.play('steal',{chain:.38,move:.15});glow(1);
  c.at(.05,()=>{fx.telegraph(gr,3.2,.8,null,COL);fx.flash(at,{color:HI,size:.8,dur:.2})});
  c.at(.25,()=>{const T0=.62,me=core={at,done:false};g.sound('gj_draw',at);fx.shake(.25,at);bolt(g,strand(tip('r',.05),at,{w:.05,forks:2,jag:.08}),{dur:.2});knot(at,gr,T0);
   const near=g.foes(at,9).filter(e=>e.type==='grunt');bolt(g,near.map(e=>strand(e.chest,at,{w:.07,jag:.1,forks:2})),{dur:.42,color:HI});
   for(const e of near){const w=e.pos.clone().sub(gr).setY(0).length();fx.flash(e.chest,{color:HI,size:1});if(w>.7)g.hit(p,e,4,{push:-4.45*(w-.45),launch:3.2,from:gr,quiet:true})}
   k.at(T0,()=>{if(me.done||gone)return;me.done=true;if(core===me)core=null;glow(0);g.impact(at,{color:'#a45cff',power:2.2,sound:'gj_zap'});g.sound('heavy',at,{rate:.8});fx.flash(at,{color:HI,size:5,dur:.2});ring(g,gr,{color:HI,to:4.6,dur:.4});const L=[];for(let i=0;i<9;i++){const z=1-2*(i+.5)/9,a=i*2.4,s=Math.sqrt(1-z*z);L.push(strand(at,at.clone().add(new V(Math.cos(a)*s,Math.max(-.42,z),Math.sin(a)*s).multiplyScalar(2+R()*1.4)),{w:.1,forks:2,jag:.14,taper:.1}))}bolt(g,L,{dur:.34,grow:.2});crawl(gr,3.6,7,{dur:.55});dust(gr,14,4);chips(gr,14,7,true);
    g.sphere(p,at,3.3,{dmg:50,stun:.9})})})}
 // a tangle of lightning that draws in dust and stones
 function knot(at,gr,dur){const P=[],m=new T.InstancedMesh(G.chip,chipM,Math.round(10+16*fx.q)),o=new T.Object3D;m.userData.keep=true;m.frustumCulled=false;for(let i=0;i<m.count;i++)P.push({a:R()*6.283,r:3+R()*4.5,y:R()*.4,s:.035+R()*.075,d:R()*.35,w:2+R()*4});
  const e=keep(fx.add(m,dur,l=>{P.forEach((c,i)=>{const u=Math.max(0,(l-c.d*.6)/(1-c.d*.6)),z=u*u,r=c.r*(1-z)+.18,a=c.a+z*c.w;o.position.set(gr.x+Math.sin(a)*r,gr.y+c.y+(at.y-gr.y-c.y)*Math.min(1,u*1.4),gr.z+Math.cos(a)*r);o.rotation.set(a*3,a*5,u*8);o.scale.setScalar(c.s*Math.min(1,u*8+.2));o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.instanceMatrix.needsUpdate=true}));k.at(dur+.1,()=>{S.delete(e);m.dispose()});
  const tangle=(r,w)=>{const L=[];for(let j=0;j<5;j++){const Q=[],a=R()*6,b=R()*6,tl=new T.Euler(R()*3,R()*6,R()*3);for(let i=0;i<=16;i++){const f=i/16*6.283;Q.push(new V(Math.cos(f+a)*(1+.3*Math.sin(f*3+b)),.45*Math.sin(f*2+b),Math.sin(f+a)*(1+.25*Math.cos(f*2))).applyEuler(tl).multiplyScalar(r).add(at))}L.push(line(Q,{w,shake:r*.28}))}return L};
  for(let i=0;i<3;i++)k.at(i*.2,()=>{bolt(g,tangle(.75-i*.17,.055+i*.02),{dur:.3,color:i>1?'#b57bff':COL});fx.flash(at,{color:'#a45cff',size:1.6+i*.8,dur:.24});ring(g,gr,{color:HI,from:5.5-i*1.2,to:.4,dur:.3,opacity:.55})})}
 // Pull and push at the same time, in the same place: neither can win
 function both(c,at){if(core)core.done=true;core=null;const gr=floor(at.clone().setY(at.y-.8));c.play('palm_push',{chain:.6});glow(2);g.sound('gj_still',at,{rate:1.5});if(p.mine)p.yaw=Math.atan2(at.x-p.pos.x,at.z-p.pos.z);knot(at,gr,.3);
  const orb=keep(sheet(g,G.ball,'shell',.62,{color:'#b46bff',order:19},(m,l)=>{const t=l*.62,a=Math.min(1,t/.3);m.position.copy(at);m.scale.setScalar(t<.3?1.5*(1-a*.8):.3+(1-Math.exp(-(t-.3)*16))*5.4);m.material.uniforms.op.value=t<.3?1.6:2*(1-(t-.3)/.32)}));k.at(.7,()=>S.delete(orb));
  for(let i=0;i<4;i++)c.at(.04+i*.06,()=>{bolt(g,[strand(p.bone('hand_r'),at,{w:.06,forks:2}),strand(p.bone('hand_l'),at,{w:.06,forks:2})],{dur:.12,color:i%2?HI:COL});fx.flash(at,{color:i%2?HI:COL,size:1+i*.6,dur:.12})});
  c.at(.3,()=>{glow(0);if(gone)return;const d=at.clone().sub(p.pos).setY(0).normalize();g.sound('gj_zap',at,{rate:.6});g.sound('gj_push',at,{rate:.8});g.sound('gj_sky',at,{gain:.45,rate:1.5});if(p.id===g.net.id)fx.hitstop(.13);fx.shake(1.5,at);
   top(fx.flash(at,{color:PALE,size:8,dur:.2}));top(fx.flash(at,{color:COL,size:13,dur:.42}));for(let i=0;i<3;i++)k.at(i*.06,()=>ring(g,gr,{color:[PALE,HI,COL][i],from:.6,to:9.5-i*1.8,dur:.55}));ring(g,at,{color:HI,from:.4,to:6,dur:.4,up:d});
   const L=[];for(let i=0;i<14;i++){const z=1-2*(i+.5)/14,a=i*2.4,w=Math.sqrt(1-z*z);L.push(strand(at,at.clone().add(new V(Math.cos(a)*w,Math.max(-.28,z),Math.sin(a)*w).multiplyScalar(3.6+R()*2.4)),{w:.15,forks:3,jag:.13,taper:.1}))}bolt(g,L,{dur:.5,grow:.15,color:'#a45cff'});crawl(gr,6,10,{w:.09,dur:.6});
   sheet(g,G.quad,'scorch',3,{color:'#8f4dff',order:3},m=>{m.position.copy(gr).setY(gr.y+.07);m.rotation.set(-Math.PI/2,0,at.z);m.scale.setScalar(9)});fx.burst(at,{n:50,color:HI,color2:'#fff',speed:17,size:.05,life:.6});dust(gr,18,7,.6);chips(gr,26,12,true);
   const hs=g.sphere(p,at,5.2,{dmg:112,push:26,launch:9});for(const h of hs)arcs(h.target,.7);if(hs[0])g.impact(hs[0].point,{color:'#b57bff',power:2.6,dir:d})})}
 const prep={heavy(){return core&&!core.done?{m:core.at.toArray().map(x=>+x.toFixed(2))}:{}},e(aim){let e=aim.target?.enemy&&!aim.target.dead&&aim.target.pos.distanceTo(p.pos)-aim.target.radius<22?aim.target:g.foes(p.pos,14).filter(x=>x.pos.clone().sub(p.pos).setY(0).normalize().dot(p.forward)>.1).sort((a,b)=>a.pos.distanceTo(p.pos)-b.pos.distanceTo(p.pos))[0];const ids=[];while(e&&ids.length<6){ids.push(e.id);const o=e;e=g.foes(o.pos,8.5).filter(x=>!ids.includes(x.id)).sort((a,b)=>a.pos.distanceTo(o.pos)-b.pos.distanceTo(o.pos))[0]}return{ids}}};
 function e(c){const ids=c.d.ids||[],f=g.find(ids[0]);c.play('snap',{chain:.4,move:.6});glow(1);if(f){p.yaw=Math.atan2(f.pos.x-p.pos.x,f.pos.z-p.pos.z)}
  c.at(.133,()=>{glow(0);let from=tip('r',.1);g.sound('gj_snap',from);fx.flash(from,{color:PALE,size:1.1,dur:.12});fx.burst(from,{n:10,color:HI,speed:4,size:.025,life:.25});
   if(!f){const h=reach(c,16);k.at(.06,()=>{const s=floor(h.pt);bolt(g,strand(from,s,{w:.1,forks:5}),{dur:.25});g.sound('gj_zap',s);crawl(s,2.4,6);fx.flash(s.setY(s.y+.2),{color:HI,size:2});dust(s,6,2)});return}
   const seq=ids.length>1?ids:[ids[0],ids[0]];seq.forEach((id,i)=>k.at(.05+i*.095,()=>{const t=g.find(id);if(!t)return;const again=i&&id===seq[i-1];let to=t.chest,weak=null;if(t.type==='giant'){const w=t.weak[i%2].at.clone().applyAxisAngle(new V(0,1,0),t.yaw).add(t.pos),d=w.clone().sub(p.chest).setY(0).normalize();to=w.addScaledVector(d,-.6)}
     if(again)from=to.clone().add(new V((R()-.5)*5,6.5,(R()-.5)*5));const d=to.clone().sub(from).normalize();bolt(g,[strand(from,to,{w:.15,forks:6,jag:.11,taper:.8}),strand(from,to,{w:.05,jag:.16,forks:1})],{dur:.42,grow:.1,color:i%2?'#a45cff':COL});if(again)fx.flash(from,{color:HI,size:2,dur:.12});
     g.impact(to,{color:HI,power:1.5-i*.08,dir:d,sound:'gj_zap'});crawl(floor(t.pos),1.6+t.radius*.6,5,{dur:.45});arcs(t,.6);if(!t.dead)g.hit(p,t,[55,48,42,36,30,26][i]*(again?.75:1),{at:to,weak,stun:.45,from:p.pos});from=to.clone()}))})}
 // loose arcs that stay on a body for a moment
 function arcs(t,dur,dense=1){const N=Math.round(3*dense),L=[];for(let j=0;j<N;j++){const Q=[],a=R()*6.283,y=R()*.5+.1,s=(R()<.5?-1:1)*(1.2+R());for(let i=0;i<=9;i++){const f=i/9,r=(t.type==='giant'?2.5:t.radius)*(1.02+.1*Math.sin(f*9+j));Q.push(new V(t.pos.x+Math.sin(a+f*s)*r,t.pos.y+t.height*Math.min(1,y+f*.42),t.pos.z+Math.cos(a+f*s)*r))}L.push(line(Q,{w:t.type==='giant'?.1:.035,taper:.4,shake:t.type==='giant'?.55:.14}))}return bolt(g,L,{dur,color:HI})}
 // ---- barrier ----
 const RAD=2.7;
 class Still{constructor(dur){this.t=0;this.dur=dur;this.tick=0;const U=n=>mat(g,n,'#9a5cff',{op:0});this.disc=new T.Mesh(G.disc,U('ripple'));this.disc.rotation.x=-Math.PI/2;this.disc.scale.setScalar(RAD*2.3);this.ball=new T.Mesh(G.ball,U('shell'));this.ball.scale.setScalar(RAD*.9);this.disc.renderOrder=6;this.ball.renderOrder=14;
   const N=Math.round(12+22*fx.q);this.m=new T.InstancedMesh(G.chip,chipM,N);this.m.frustumCulled=false;this.o=new T.Object3D;this.P=[];for(let i=0;i<N;i++){const a=R()*6.283,y=R();this.P.push({d:new V(Math.sin(a),0,Math.cos(a)),y:.15+y*y*2.4,far:4+R()*5,s:.04+R()*.075,at:R()*this.dur*.6,sp:R()*9,r:.96+R()*.35})}this.all=[this.disc,this.ball,this.m];this.all.forEach(x=>{x.frustumCulled=false;g.scene.add(x)});this.hit=0}
  update(dt){this.t+=dt;const u=Math.min(1,this.t/.22),end=Math.min(1,Math.max(0,(this.dur-this.t)/.12)),k1=u*end;this.hit=Math.max(0,this.hit-dt*2.2);this.disc.position.copy(p.pos).setY(p.pos.y+.06);this.ball.position.copy(p.pos).setY(p.pos.y+.95);this.ball.scale.setScalar(RAD*(.9+.35*(1-u)));for(const m of[this.disc,this.ball]){m.material.uniforms.op.value=k1;m.material.uniforms.hit.value=this.hit}
   this.P.forEach((c,i)=>{const w=Math.max(0,this.t-c.at),r=RAD*c.r+c.far*Math.exp(-w*4.5),o=this.o;o.position.copy(p.pos).addScaledVector(c.d,r);o.position.y+=c.y+Math.sin(c.sp+this.t*.7)*.015;const z=c.sp+7*(1-Math.exp(-w*4.5));o.rotation.set(z,z*.7,z*.3);o.scale.setScalar(w>0?c.s*Math.min(1,w*10):1e-4);o.updateMatrix();this.m.setMatrixAt(i,o.matrix)});this.m.instanceMatrix.needsUpdate=true;
   // the nearer they get, the slower they are
   if((this.tick-=dt)<=0){this.tick=.14;if(p.mine)for(const e of g.foes(p.pos,RAD*2)){if(e.type==='dummy')continue;const d=Math.max(0,e.pos.distanceTo(p.pos)-(e.type==='giant'?e.solid:e.solid)-RAD*.55)/(RAD*1.3);g.status(p,e,{id:'slow',dur:.3,mul:e.type==='giant'?.55:Math.max(.02,Math.min(1,d*d))})}}}
  block(d){this.hit=1;this.ball.material.uniforms.at.value.copy(d)}
  dispose(){this.all.forEach(x=>g.scene.remove(x));this.disc.material.dispose();this.ball.material.dispose();this.m.dispose()}}
 function drop(burst){const s=shield;if(!s)return;shield=null;const o=p.pos.clone();if(burst){const c=o.clone().setY(o.y+1);for(const q of s.P)if(s.t>q.at&&R()<.8)fx.burst(o.clone().addScaledVector(q.d,RAD*q.r).setY(o.y+q.y),{n:1,color:'#9d8fb8',speed:15,dir:q.d,spread:.12,size:.05,gravity:-4,life:.6,bright:1});g.sound('gj_push',o,{rate:1.35,gain:.8});ring(g,o,{color:HI,from:RAD,to:7,dur:.35});sheet(g,G.ball,'shell',.28,{color:HI},(m,l)=>{m.position.copy(c);m.scale.setScalar(RAD*(.9+l*1.4));m.material.uniforms.op.value=(1-l)**2*1.6});crawl(o,4.5,7);fx.shake(.4,o);for(const e of g.foes(c,4.4))g.status(p,e,{id:'slow',dur:.01,mul:1});for(const h of g.sphere(p,c,4.4,{dmg:40,push:30,launch:7}))fx.flash(h.point,{color:HI,size:1.4})}s.dispose()}
 function r(c){c.play('cast_up',{chain:.4,move:.5});glow(1);c.at(.18,()=>{glow(0);if(gone)return;drop(false);shield=new Still(3.2);g.sound('gj_still',p.pos);ring(g,p.pos,{color:HI,from:7,to:RAD*.9,dur:.3});fx.flash(p.chest,{color:HI,size:3,dur:.2,opacity:.7});g.buff(p,p,{id:'gj_still',dur:3.2,label:'Nothing can reach you'})})}
 // ---- ultimate ----
 // All times here are real seconds: his casts run faster than the clock, a film does not.
 function ult(c){const HIT=3.1,rate=p.stat('rate')||1,on=(s,f)=>c.at(s*rate,f),t=c.target?.enemy&&!c.target.dead?c.target:null,d=(t?t.pos:c.point).clone().sub(p.pos).setY(0);if(!t&&d.length()>25)d.setLength(25);if(d.length()<2)d.copy(fwd()).multiplyScalar(5);const spot=()=>t?floor(t.pos):floor(p.pos.clone().add(d)),at=spot(),tall=t?t.height:0,big=t?.type==='giant';
  c.play('sky_pull');c.lock((HIT+1.35)*rate,(HIT+1.3)*rate);fit(p,'sky_pull',1.767,HIT);g.buff(p,p,{id:'gj_sky',dur:HIT+1.5,take:.2,steady:0});mood?.end(.1);mood=g.arena.mood?.({dark:.80,tint:'#5a35c8',in:.9,hold:HIT-.1,dur:1.2});glow(1);g.sound('gj_rise',p.pos,{rate:.62});
  film?.end();film=direct(g,p,{target:{pos:at,chest:at.clone().setY(at.y+Math.max(1.2,tall*.55)),height:1},title:'Out of the blue',shots:shots(at,tall,HIT)});
  k.at(.7,()=>{if(!c.live)return;const all=g.foes(at,11);if(t&&!t.dead&&!all.includes(t))all.push(t);for(const x of all){g.status(p,x,{id:'freeze',dur:HIT+.55});arcs(x,HIT-.9,x===t?2.2:.8)}ring(g,at,{color:HI,from:11,to:1.5,dur:.45});g.sound('gj_still',at,{rate:.8})});
  // the sky opens above the target
  const sky=keep(sheet(g,G.disc,'sky',HIT+1.1,{color:'#7a45ff',order:4,op:0},(m,l)=>{const s=l*(HIT+1.1);m.position.copy(at).setY(at.y+27);m.rotation.x=Math.PI/2;m.scale.setScalar(16+s*3.4);m.material.uniforms.op.value=c.live||s>HIT?Math.min(1,s/.8)*Math.min(1,(1-l)/.22):0}));k.at(HIT+1.2,()=>S.delete(sky));
  on(.72,()=>{const h=tip('r');fx.flash(h,{color:PALE,size:.7,dur:.35}).obj.renderOrder=22;g.sound('gj_snap',h,{gain:.5});glow(1.8)});
  // it answers, first far away, then closer. Under it nothing moves.
  for(let i=0;i<10;i++)on(1.0+i*.14,()=>{const w=i/10,h=tip('r');bolt(g,strand(h,h.clone().add(new V((R()-.5)*1.6,3+R()*2,(R()-.5)*1.6)),{w:.03+w*.05,forks:2,taper:.1}),{dur:.16});if(i%2===0){const a=R()*6.283,q=14*(1-w)+4,y=at.y+26,s=at.clone().add(new V(Math.sin(a)*q,0,Math.cos(a)*q));bolt(g,strand(new V(at.x+Math.sin(a)*(q+4),y,at.z+Math.cos(a)*(q+4)),floor(s),{w:.10+w*.10,forks:5,taper:.3,jag:.08}),{dur:.26,grow:.3});crawl(floor(s),1.8,4);g.sound('gj_flick',s,{rate:.5,gain:.5+w*.4})}fx.burst(at,{n:5,color:HI,speed:2.4,gravity:7,size:.035,life:.7,jitter:3.4});fx.shake(.05+w*.12,p.pos)});
  on(.95,()=>{top(fx.telegraph(at,big?6.5:5,HIT-.95,null,'#a45cff'))});
  // from the other end of London: light first, no sound yet
  on(HIT-.62,()=>{glow(0);if(c.live)far=plate(g,p,'london',.62)});
  // everyone else sees his hand go dark for a moment
  on(HIT-.07,()=>{const h=tip('r');fx.flash(h,{color:'#fff',size:1.6,dur:.1})});
  on(HIT,()=>{far?.kill();far=null;if(!gone)strike(t&&!t.dead?spot():at,t&&!t.dead?t:null,big)});
  // it is over for him: he turns round and walks
  on(HIT+.62,()=>{p.now.target=null;const a=Math.atan2(-d.x,-d.z)+.12;p.yaw=a;p.anim?.stop(.22);stroll=.95})}
 const shots=(at,tall,HIT)=>{const D=Math.max(4,at.distanceTo(p.pos)),big=tall>4;return[
  // a finger lifts
  {t:.72,from:{o:[1.05,-.62,1.22],look:'hand_r',fov:21},to:{o:[1.0,-.5,1.38],fov:19},ease:'out'},
  // long lens: he is perfectly still, the world behind him is not
  {t:.62,from:{o:[4.4,.9,1.52],look:'face',fov:13,roll:-3},to:{o:[4.2,.35,1.50],fov:10.5,roll:2},ease:'line',hand:.15},
  // straight down through the hole in the sky
  {t:1.14,from:{on:'target',o:[-1.5,.2,58],look:[0,0,0],fov:46,roll:-26},to:{o:[-.6,.1,37],fov:52,roll:16},on:'target',ease:'in',ghost:true},
  // the plate covers this one
  {t:.58,from:{o:[-3,.8,.7],look:'target',fov:60}},
  // he is small, it is not
  {t:.72,from:{o:[-4.6,-2.1,.55],look:[D*.6,0,big?4.6:3.2],fov:86,roll:4},to:{o:[-5.6,-2.4,.75],look:[D*.6,0,big?4.4:3],fov:78,roll:0},ease:'out',hand:.6},
  // walking away from it
  {t:1.0,from:{o:[-7.4,-.55,.95],look:[0,-.1,1.25],fov:23},to:{o:[-7.2,-.35,1.0],look:[-.9,-.05,1.3],fov:25},ease:'line',hand:.25}]};
 function strike(at,t,big){const sky=at.clone().setY(at.y+34),h=t?at.clone().setY(at.y+t.height*.8):at.clone();g.sound('gj_sky',at);const f=p.forward;
  const L=[strand(sky,at,{w:1.9,jag:.04,forks:12,taper:1,shake:.5,thin:.22}),strand(sky.clone().add(new V(5,0,3)),at,{w:.3,jag:.1,forks:6,taper:1,shake:.5}),strand(sky.clone().add(new V(-6,0,-2)),at,{w:.26,jag:.12,forks:6,taper:1,shake:.5})];bolt(g,L,{dur:.85,color:'#9a55ff',op:1.25});
  const pil=(w,dur,col,o)=>{const e=fx.beam(at.clone().setY(at.y-.2),sky,{color:col,width:w,dur,opacity:o});e.obj.renderOrder=20};pil(1.9,.4,COL,.7);pil(.6,.5,'#e6d6ff',1);
  for(const[q,s,d]of[[at.clone().setY(at.y+1),big?19:14,.2],[h,big?12:7,.34]])top(fx.flash(q,{color:PALE,size:s,dur:d}));for(let i=0;i<3;i++)k.at(i*.07,()=>ring(g,at,{color:i?HI:'#fff',from:1,to:13-i*2.6,dur:.7,order:22}));ring(g,h,{color:HI,from:1,to:big?9:5,dur:.45,up:f,order:22});
  sheet(g,G.quad,'scorch',3.4,{color:'#8f4dff',order:3},m=>{m.position.copy(at).setY(at.y+.07);m.rotation.set(-Math.PI/2,0,at.x);m.scale.setScalar(big?15:11)});crawl(at,8.5,12,{w:.14,dur:.7});
  for(let i=0;i<14;i++){const a=i/14*6.283;dust(new V(at.x+Math.sin(a)*2.6,at.y+.3,at.z+Math.cos(a)*2.6),3,9,.85)}chips(at,46,15,true);fx.burst(at.clone().setY(at.y+1),{n:90,color:HI,color2:'#fff',speed:21,size:.06,life:.9,gravity:-9});fx.shake(2,at);fx.shake(1,p.pos);slow(g,.3,.35);if(p.id===g.net.id)fx.hitstop(.19);else if(g.me?.pos.distanceTo(at)<14)fx.hitstop(.07);
  const once=new Set;if(t){once.add(t);g.hit(p,t,570,{at:h,crit:true,stun:1.2,from:p.pos,meter:.15});t.flinch=2}for(const e of g.foes(at,12))if(e.type==='grunt')g.status(p,e,{id:'freeze',dur:.01});g.sphere(p,at,big?7:5.5,{dmg:260,once,push:14,launch:8,meter:.15});
  // the storm lets go
  for(let i=0;i<6;i++)k.at(.16+i*.13,()=>{const y=t&&!t.dead?t.height:1.5,s=at.clone().add(new V((R()-.5)*3,y*(.3+R()*.7),(R()-.5)*3)),a=R()*6.283,b=floor(at.clone().add(new V(Math.sin(a)*(5+R()*3),0,Math.cos(a)*(5+R()*3))));bolt(g,strand(s,b,{w:.12,forks:4,jag:.12,taper:.3}),{dur:.24});fx.flash(b,{color:HI,size:1.4});fx.burst(b,{n:6,color:HI,speed:5,life:.4});if(i%2===0){g.sound('gj_flick',b,{rate:.7});if(t&&!t.dead){arcs(t,.35,1.4);g.hit(p,t,30,{at:s,meter:.15})}}});
  for(let i=0;i<5;i++)k.at(.3+i*.25,()=>{dust(at,5,1.3,.9);fx.burst(at,{n:5,color:HI,speed:1.6,gravity:3,size:.03,life:1,jitter:2.5})})}
 return{prep,light,heavy,q,e,r,ult,clips:['flick_r','flick_l','palm_push','steal','snap','cast_up','sky_pull'],
  on:{gj_block(d){shield?.block(new V(...d));const at=p.chest.addScaledVector(new V(...d),RAD*.88);fx.flash(at,{color:HI,size:1.8,dur:.18});ring(g,at,{color:HI,from:.2,to:1.5,dur:.4,up:new V(...d)});g.sound('gj_block',at)}},
  onHurt(a,i={}){if(!shield)return;const d=i.from?i.from.clone().sub(p.pos).setY(0):p.forward;if(d.lengthSq()<.01)d.copy(p.forward);d.normalize();d.y=.15;d.normalize();k.emit('gj_block',d.toArray().map(x=>+x.toFixed(2)));return false},
  update(dt){if(stroll>0){stroll-=dt;if(p.mine&&p.state==='act')p.vel.set(Math.sin(p.yaw)*2,p.vel.y,Math.cos(p.yaw)*2)}
   if(p.state==='dodge'){run??=p.pos.clone()}else if(run){trace(run,p.pos.clone());run=null}
   if(p.pity>1&&p.up&&(idle-=dt)<0){idle=.28+R()*.3;arcs(p,.3,.7)}
   if(!shield)return;if(!p.up)return drop(false);shield.update(dt);if(shield.t>=shield.dur)drop(true)},
  cancel(){glow(0);stroll=0;far?.kill();far=null;if(film&&film.t<3.05){film.end();film=null}},hud(){const m=`${p.pity>1?'Pity ':''}${p.mul.str}x`;return shield?`Barrier ${Math.max(0,shield.dur-shield.t).toFixed(1)}  ${m}`:m},end(){gone=true;drop(false);film?.end();far?.kill();mood?.end(.2);for(const e of S)e.kill();S.clear();glow(0);if(p.has('gj_still'))p.buffs.delete('gj_still')}}}
const chipM=new T.MeshStandardMaterial({color:'#6f6877',roughness:.9,flatShading:true,emissive:'#3a1c74',emissiveIntensity:.7});
export default {abilities:gojemiAbilities,create:gojemi};
