// The film director: every ultimate is told in shots, like a scene in an anime.
//   const d=direct(g,p,{target,title:'London falls',shots:[...]})
// A shot: {t:seconds, from:{o:[forward,side,up],look:'chest'|'face'|'hand_r'|'target'|[f,s,u],fov,roll}, to:{same}, ease:'io'|'in'|'out'|'line'|'snap', on:'me'|'target', hand:0..1, blend:seconds}
//   o is measured from the fighter (or from the target with on:'target', in target heights), in the direction they faced when the scene began.
//   Without blend a shot is a hard cut. With it the camera glides over from the shot before. 'to' only needs what changes.
// Time is game time, so shots stay in step with c.at(...) through slow motion and freeze frames.
// Only the caster gets the camera, the black bars and the title. Everyone keeps control of their own view.
import * as T from 'three';
const V=T.Vector3,EASE={line:u=>u,io:u=>u*u*(3-2*u),in:u=>u*u*u,out:u=>1-(1-u)**3,snap:u=>1-Math.pow(2,-9*u)};
const mix=(a,b,u)=>a+(b-a)*u,A=new V,B=new V,U=new V(0,1,0);
let bars=null;const hud=on=>document.getElementById('hud')?.classList.toggle('cine',on); // buttons and bars make room for the scene

function frame(){if(bars)return bars;const e=document.createElement('div');e.id='cine';e.setAttribute('aria-hidden','true');e.innerHTML='<i></i><i></i><b></b>';const s=document.createElement('style');s.textContent=`#cine{position:fixed;inset:0;pointer-events:none;overflow:hidden;z-index:3}#cine i{position:absolute;left:0;right:0;height:11%;background:#000;transition:transform .22s cubic-bezier(.2,.8,.2,1)}#cine i:first-child{top:0;transform:translateY(-101%)}#cine i:nth-child(2){bottom:0;transform:translateY(101%)}#cine.on i{transform:none!important}
#cine b{position:absolute;left:6%;bottom:15%;font:700 clamp(34px,7.5vw,104px)/.9 "Barlow Condensed",Impact,sans-serif;color:#fff;text-shadow:0 0 .35em var(--c),0 .04em 0 #000;opacity:0;max-width:80%}#cine.name b{animation:cn 1.5s both}@keyframes cn{0%{opacity:0;transform:translateX(-.6em) skewX(-14deg)}14%{opacity:1;transform:none}78%{opacity:1;transform:translateX(.12em)}100%{opacity:0;transform:translateX(.5em)}}@media (prefers-reduced-motion:reduce){#cine.name b{animation-name:cf}@keyframes cf{0%,100%{opacity:0}15%,80%{opacity:1}}}`;document.head.append(s);document.body.append(e);return bars=e}
export function direct(g,p,{target=null,shots,title='',color=p.color,letterbox=true,back=.45}){
 const none={end(){},mine:false,t:0};if(p.id!==g.net.id)return none;
 const f=p.forward,r=new V(f.z,0,-f.x),base=p.pos.clone(),total=shots.reduce((a,s)=>a+s.t,0),start=g.clock,hp=new V,hq=new T.Quaternion,lp=new V,lq=new T.Quaternion;let lf=58,cur=-1,done=false;const cp=new V,cq=new T.Quaternion;let cf=58;
 const e=letterbox||title?frame():null;g.cine?.end?.();if(letterbox)hud(true);if(e){e.style.setProperty('--c',color);e.classList.toggle('on',letterbox);e.classList.remove('name');if(title){e.lastChild.textContent=title;void e.offsetWidth;e.classList.add('name')}}
 const end=()=>{if(done)return;done=true;hud(false);if(e){e.classList.remove('on');e.classList.remove('name')}if(g.cine===C)g.cine=null};
 const place=(s,o,out)=>{const t=s.on==='target'&&target,h=t?target.height||1.8:1,c=t?target.pos:p.pos;return out.copy(c).addScaledVector(f,o[0]*h).addScaledVector(r,o[1]*h).setY(c.y+o[2]*h)};
 const see=(s,l,out)=>Array.isArray(l)?place(s,l,out):l==='target'&&target?out.copy(target.chest||target.pos):l==='face'?p.bone('head',out):l==='chest'||l==='target'||!l?out.copy(p.pos).setY(p.pos.y+1.3):p.bone(l,out);
 const C={t:0,dur:1e9,end,f(cam){const t=g.clock-start;d.t=t;if(done)return;if(t>=total||p.state==='down'){end();return}hp.copy(cam.position);hq.copy(cam.quaternion);const hf=cam.fov;
   let i=0,a=0;while(t>=a+shots[i].t&&i<shots.length-1)a+=shots[i++].t;const s=shots[i],w=t-a;if(i!==cur){cur=i;lp.copy(cp);lq.copy(cq);lf=cf;s.start?.()}
   const u=(EASE[s.ease]||EASE.io)(Math.min(1,w/s.t)),F=s.from,Z={...F,...s.to},o=F.o.map((x,j)=>mix(x,Z.o[j],u));place(s,o,cam.position);see(s,F.look,A);see(s,Z.look,B);A.lerp(B,u);
   // walls: come closer instead of filming through them
   const to=cam.position.clone().sub(A),l=to.length();if(!s.ghost&&l>.4){to.divideScalar(l);const hit=g.col.ray(A,to,l+.3)-.3;if(hit<l)cam.position.copy(A).addScaledVector(to,Math.max(.45,hit))}cam.position.y=Math.max(cam.position.y,.12);
   cam.up.copy(U);cam.lookAt(A);const roll=mix(F.roll||0,Z.roll||0,u);if(roll)cam.rotateZ(roll*Math.PI/180);cam.fov=mix(F.fov||50,Z.fov||50,u);
   if(s.blend&&w<s.blend&&i){const k=EASE.io(w/s.blend);cam.position.lerpVectors(lp,cam.position,k);cam.quaternion.slerpQuaternions(lq,cam.quaternion.clone(),k);cam.fov=mix(lf,cam.fov,k)}
   cp.copy(cam.position);cq.copy(cam.quaternion);cf=cam.fov;
   const n=(s.hand||0)*.018,q=g.fx.shakeAmt,m=q*q*.1+q*.03,x=g.clock;if(n||m>.0005){cam.translateX(Math.sin(x*2.1)*n+Math.sin(x*71)*m);cam.translateY(Math.sin(x*2.9+1)*n+Math.sin(x*83+1)*m);cam.rotateZ(Math.sin(x*1.7)*n*.3+Math.sin(x*63)*m*.2)}
   const b=(t-total+back)/back;if(b>0){const k=EASE.io(Math.min(1,b));cam.position.lerp(hp,k);cam.quaternion.slerp(hq,k);cam.fov=mix(cam.fov,hf,k);if(b>.2){e?.classList.remove('on');hud(false)}}cam.updateProjectionMatrix()}};
 const d={end,mine:true,t:0,total};g.cine=C;d.scene=C;return d}
// Slow motion for the whole room: call it inside the cast (which runs on every computer), never only for the caster. speed .15 to .6, seconds of real time, at most .8.
export const slow=(g,speed,sec)=>{g.fx.slow={k:Math.max(.12,speed),left:Math.min(.8,sec)}};
