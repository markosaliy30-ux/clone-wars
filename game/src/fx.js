// Shared effects. Everything is pooled and additive, so a full room of powers stays cheap. Colours are any CSS colour.
import * as T from 'three';
const V=T.Vector3,C=new T.Color,MAX=1600;
const noise='float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}';
export class Fx{
 constructor(gfx){this.gfx=gfx;this.scene=gfx.scene;this.live=[];this.shakeAmt=0;this.stop=0;this.time={value:0};this.view=new V;
  // particles: streaked sprites drawn in one call
  const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
  const at=(n,s)=>{const a=new T.InstancedBufferAttribute(new Float32Array(MAX*s),s);a.setUsage(T.DynamicDrawUsage);g.setAttribute(n,a);return a};this.pp=at('p',4);this.pv=at('v',4);this.pc=at('c',4);
  const m=new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:false,fog:false,toneMapped:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,
   vertexShader:`attribute vec4 p,v,c;varying vec2 q;varying vec4 k;varying float soft;void main(){q=position.xy;k=c;soft=v.w;vec4 e=viewMatrix*vec4(p.xyz,1.);vec3 d=(viewMatrix*vec4(v.xyz,0.)).xyz;float l=length(d.xy);vec2 a=l>.001?d.xy/l:vec2(0.,1.);vec2 b=vec2(-a.y,a.x);e.xy+=(a*q.y*(1.+l*step(soft,.5)/max(p.w,.001)*.5)+b*q.x)*p.w;gl_Position=projectionMatrix*e;}`,
   // v.w: 0 spark (streaks along its speed, additive), 1 smoke (blended)
   fragmentShader:`varying vec2 q;varying vec4 k;varying float soft;void main(){float r=dot(q,q);if(r>1.)discard;float a=soft>.5?pow(1.-r,1.5)*k.a:pow(1.-r,2.)*k.a;gl_FragColor=vec4(k.rgb,1.);
#include <colorspace_fragment>
gl_FragColor=vec4(gl_FragColor.rgb*a,soft>.5?a:0.);}`});
  this.pm=new T.Mesh(g,m);this.pm.frustumCulled=false;this.pm.renderOrder=20;this.scene.add(this.pm);this.parts=[];this.spare=[];
  this.box={ring:new T.RingGeometry(.9,1,48),quad:new T.PlaneGeometry(1,1),ball:new T.SphereGeometry(1,24,16),tube:new T.CylinderGeometry(1,1,1,12,1,true).translate(0,.5,0),disc:new T.CircleGeometry(1,40)};
  this.pops=[];this.layer=document.getElementById('pops')}
 get q(){return this.gfx.L.fx}
 // glow material; frag gets uv (vUv), t (seconds), life (0..1), col. Must set float a and may change col.
 mat(color,{frag='a=1.;',opacity=1,depth=true,side=T.DoubleSide,blend='add'}={}){return new T.ShaderMaterial({transparent:true,depthWrite:false,depthTest:depth,fog:false,toneMapped:false,side,blending:blend==='add'?T.AdditiveBlending:T.NormalBlending,uniforms:{col:{value:new T.Color(color)},t:this.time,life:{value:0},op:{value:opacity}},
  vertexShader:'varying vec2 vUv;varying vec3 vN,vP;void main(){vUv=uv;vN=normalize(normalMatrix*normal);vec4 e=modelViewMatrix*vec4(position,1.);vP=e.xyz;gl_Position=projectionMatrix*e;}',
  fragmentShader:noise+`varying vec2 vUv;varying vec3 vN,vP;uniform vec3 col;uniform float t,life,op;void main(){vec3 c=col;float a=0.;${frag}\ngl_FragColor=vec4(c,a*op);
#include <colorspace_fragment>
}`})}
 // Adds an object for dur seconds. tick(life 0..1, dt, obj) may animate it. Returns {obj,kill()}.
 add(obj,dur,tick){const e={obj,dur,t:0,tick,kill(){e.t=e.dur=0}};this.scene.add(obj);this.live.push(e);tick?.(0,0,obj);return e}
 // dir: V3 or null (all around). spread 0..1. kind 'spark' | 'smoke'
 burst(at,{n=20,color='#fff',color2,speed=5,size=.05,life=.5,dir=null,spread=.5,gravity=-6,drag=2,kind='spark',jitter=.05,bright=1.6}={}){n=Math.max(1,Math.round(n*this.q));for(let i=0;i<n;i++){if(this.parts.length>=MAX)return;const p=this.spare.pop()||{p:new V,v:new V};p.p.copy(at).add(new V(Math.random()-.5,Math.random()-.5,Math.random()-.5).multiplyScalar(jitter*2));
   p.v.set(Math.random()*2-1,Math.random()*2-1,Math.random()*2-1).normalize();if(dir)p.v.multiplyScalar(spread).add(dir).normalize();p.v.multiplyScalar(speed*(.35+Math.random()*.9));p.life=p.max=life*(.5+Math.random()*.8);p.size=size*(.6+Math.random()*.8);p.g=gravity;p.d=drag;p.soft=kind==='smoke'?1:0;C.set(color2&&Math.random()<.5?color2:color);const b=kind==='smoke'?1:bright;p.r=C.r*b;p.gr=C.g*b;p.b=C.b*b;this.parts.push(p)}}
 ring(at,{color='#fff',from=.2,to=3,dur=.4,up=null,opacity=1}={}){const m=new T.Mesh(this.box.ring,this.mat(color,{frag:'a=(1.-life)*(1.-life);',opacity}));m.position.copy(at);if(up)m.lookAt(at.clone().add(up));else{m.rotation.x=-Math.PI/2;m.position.y+=.05}return this.add(m,dur,(l,_,o)=>{const e=1-(1-l)**3;o.scale.setScalar(from+(to-from)*e);o.material.uniforms.life.value=l})}
 flash(at,{color='#fff',size=1,dur=.12,opacity=1}={}){const m=new T.Mesh(this.box.quad,this.mat(color,{frag:'vec2 q=vUv*2.-1.;float r=length(q);a=(exp(-r*r*7.)+.35*max(0.,1.-abs(q.x*q.y)*60.)*(1.-r))*smoothstep(1.,.6,r)*(1.-life);c=mix(c,vec3(1.),exp(-r*r*16.));',opacity}));m.position.copy(at);m.rotation.z=Math.random()*3;const z=m.rotation.z;return this.add(m,dur,(l,_,o)=>{o.quaternion.copy(this.gfx.cam.quaternion);o.rotateZ(z);o.scale.setScalar(size*(.6+l*.8));o.material.uniforms.life.value=l})}
 beam(a,b,{color='#fff',width=.08,dur=.15,opacity=1}={}){const m=new T.Mesh(this.box.tube,this.mat(color,{frag:'float e=abs(dot(normalize(vN),normalize(-vP)));a=(1.-life)*pow(e,1.5);c=mix(c,vec3(1.),pow(e,6.)*.8);',opacity,side:T.FrontSide}));const set=(p,q)=>{m.position.copy(p);const d=q.clone().sub(p);m.quaternion.setFromUnitVectors(new V(0,1,0),d.clone().normalize());m.scale.set(width,d.length(),width)};set(a,b);const e=this.add(m,dur,(l,_,o)=>{o.material.uniforms.life.value=l;o.scale.x=o.scale.z=width*(1-l*.6)});e.set=set;return e}
 bolt(a,b,{color='#a7f',width=.05,dur=.18,jag=.35,forks=2}={}){const one=(p,q,w,j)=>{const n=Math.max(3,Math.ceil(p.distanceTo(q)*2));let last=p;for(let i=1;i<=n;i++){const x=p.clone().lerp(q,i/n);if(i<n)x.add(new V(Math.random()-.5,Math.random()-.5,Math.random()-.5).multiplyScalar(j*2));this.beam(last,x,{color,width:w,dur:dur*(.7+Math.random()*.6)});last=x}};one(a,b,width,jag);for(let i=0;i<forks;i++){const s=a.clone().lerp(b,.2+Math.random()*.6);one(s,s.clone().add(new V(Math.random()-.5,Math.random()-.5,Math.random()-.5).multiplyScalar(a.distanceTo(b)*.4)),width*.5,jag*.6)}}
 slash(at,quat,{color='#fff',radius=1.6,arc=2.4,dur=.2,width=.35}={}){const g=new T.RingGeometry(radius*(1-width),radius,40,1,-arc/2,arc);const p=g.attributes.position,uv=g.attributes.uv;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i);uv.setXY(i,(Math.atan2(y,x)+arc/2)/arc,(Math.hypot(x,y)/radius-1+width)/width)}
  const m=new T.Mesh(g,this.mat(color,{frag:'float h0=life*1.5;float s=smoothstep(h0-.75,h0-.05,vUv.x)*step(vUv.x,h0);a=s*pow(vUv.y,1.6)*(1.-life*life);c=mix(c,vec3(1.),smoothstep(.75,1.,vUv.y)*.8);'}));m.position.copy(at);m.quaternion.copy(quat);const e=this.add(m,dur,(l,_,o)=>{o.material.uniforms.life.value=l});e.geo=g;return e}
 // Red danger circle on the ground that fills up over dur seconds
 telegraph(at,r,dur,owner,color='#ff4a2a'){const m=new T.Mesh(this.box.disc,this.mat(color,{frag:'float r=length(vUv*2.-1.);a=smoothstep(.9,1.,r)*.9+step(r,life)*.22+smoothstep(life-.12,life,r)*step(r,life)*.5;a*=step(r,1.);'}));m.rotation.x=-Math.PI/2;m.position.copy(at).setY(at.y+.06);m.scale.setScalar(r);const e=this.add(m,60,(l,d,o)=>{const k=owner?Math.max(0,1-owner.t/owner.len):l*60/dur;o.material.uniforms.life.value=Math.min(1,k);if(owner&&owner.st!=='wind')e?.kill();else if(!owner&&k>=1)e?.kill()});return e}
 shake(amt,at){const d=at?at.distanceTo(this.gfx.cam.position):0;this.shakeAmt=Math.max(this.shakeAmt,amt*Math.max(0,1-d/45))}
 // Freeze frame felt only by this player
 hitstop(s){this.stop=Math.max(this.stop,s)}
 // Floating text, e.g. damage numbers
 pop(at,text,{color='#fff',size=20,dur=.8}={}){if(!this.layer||this.pops.length>40)return;const e=document.createElement('b');e.textContent=text;e.style.cssText=`color:${color};font-size:${size}px`;this.layer.append(e);this.pops.push({e,at:at.clone().add(new V((Math.random()-.5)*.5,.1,(Math.random()-.5)*.5)),t:0,dur})}
 update(dt){this.time.value+=dt;this.shakeAmt=Math.max(0,this.shakeAmt-dt*(1.2+this.shakeAmt*5));
  for(let i=this.live.length-1;i>=0;i--){const e=this.live[i];e.t+=dt;if(e.t>=e.dur){this.scene.remove(e.obj);e.obj.traverse(o=>{if(o.isMesh&&!o.userData.keep)o.material.dispose?.()});e.geo?.dispose();this.live.splice(i,1)}else e.tick?.(e.t/e.dur,dt,e.obj)}
  const P=this.parts,a=this.pp.array,v=this.pv.array,c=this.pc.array;let k=0;for(let i=P.length-1;i>=0;i--){const p=P[i];p.life-=dt;if(p.life<=0){this.spare.push(p);P[i]=P[P.length-1];P.pop()}}
  for(const p of P){const f=Math.exp(-p.d*dt);p.v.multiplyScalar(f);p.v.y+=p.g*dt;p.p.addScaledVector(p.v,dt);if(p.p.y<.02){p.p.y=.02;p.v.y*=-.35}const l=p.life/p.max,i=k*4;a[i]=p.p.x;a[i+1]=p.p.y;a[i+2]=p.p.z;a[i+3]=p.size*(p.soft?1+(1-l)*2:1);const st=.04;v[i]=p.v.x*st;v[i+1]=p.v.y*st;v[i+2]=p.v.z*st;v[i+3]=p.soft;c[i]=p.r;c[i+1]=p.gr;c[i+2]=p.b;c[i+3]=p.soft?l*(1-l)*2.4*.5:Math.min(1,l*2);k++}
  this.pm.geometry.instanceCount=k;for(const x of[this.pp,this.pv,this.pc]){x.clearUpdateRanges();x.addUpdateRange(0,k*4);x.needsUpdate=true}
  for(let i=this.pops.length-1;i>=0;i--){const p=this.pops[i];p.t+=dt;if(p.t>p.dur){p.e.remove();this.pops.splice(i,1);continue}const l=p.t/p.dur,s=this.view.copy(p.at).setY(p.at.y+(1-(1-l)**2)*.7).project(this.gfx.cam);p.e.style.display=s.z>1?'none':'';p.e.style.transform=`translate(${(s.x+1)/2*innerWidth}px,${(1-s.y)/2*innerHeight}px) translate(-50%,-50%) scale(${1+.7*Math.max(0,1-l*7)})`;p.e.style.opacity=Math.min(1,(1-l)*2.5)}}
}
