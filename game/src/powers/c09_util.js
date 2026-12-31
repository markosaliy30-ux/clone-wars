// Effects shared by Miguel, River and Pamir: ribbons behind fists and blades, afterimages, a glowing edge on the body, ground cracks, flying rubble, safe spots.
import * as T from 'three';
const V=T.Vector3,UP=new V(0,1,0);
// A swept ribbon between two moving points. a(out), b(out) fill vectors every frame. Fades over `keep` seconds; feeds for `dur`.
export function ribbon(g,a,b,{color='#fff',dur=.25,keep=.12,n=18,opacity=1,core=.7,soft=1}={}){
 const geo=new T.BufferGeometry,P=new Float32Array(n*6),U=new Float32Array(n*4),I=[];for(let i=0;i<n-1;i++){const k=i*2;I.push(k,k+1,k+2,k+1,k+3,k+2)}
 geo.setAttribute('position',new T.BufferAttribute(P,3).setUsage(T.DynamicDrawUsage));geo.setAttribute('uv',new T.BufferAttribute(U,2).setUsage(T.DynamicDrawUsage));geo.setAttribute('normal',new T.BufferAttribute(new Float32Array(n*6),3));geo.setIndex(I);
 const m=new T.Mesh(geo,g.fx.mat(color,{opacity,frag:`float k=vUv.x;a=k*k*mix(smoothstep(0.,.35,vUv.y),pow(vUv.y,2.2),${soft>1?'1.':'0.'});c=mix(c,vec3(1.),smoothstep(.55,1.,vUv.y)*k*${core.toFixed(2)});`}));m.frustumCulled=false;m.renderOrder=12;
 const S=[],A=new V,B=new V;let t=0,on=true;
 const e=g.fx.add(m,dur+keep,(l,dt)=>{t+=dt;if(on&&t<=dur&&dt>0){a(A);b(B);const last=S[0];
   // fill long gaps with an in-between sample so fast sweeps stay round
   S.unshift({t,a:A.clone(),b:B.clone()});if(last&&last.b.distanceTo(B)>.35&&S.length>2){const q=S[2],mid=(p,c,k)=>p.clone().add(c).multiplyScalar(.5).addScaledVector(p.clone().add(c).multiplyScalar(.5).sub(k),.12);S.splice(1,0,{t:(t+last.t)/2,a:mid(A,last.a,q.a),b:mid(B,last.b,q.b)})}}
  while(S.length>n||S.length&&t-S[S.length-1].t>keep)S.pop();m.visible=S.length>1;if(!m.visible)return;
  for(let i=0;i<n;i++){const s=S[Math.min(i,S.length-1)],k=1-Math.min(1,(t-s.t)/keep);s.a.toArray(P,i*6);s.b.toArray(P,i*6+3);U[i*4]=k;U[i*4+1]=0;U[i*4+2]=k;U[i*4+3]=1}
  geo.attributes.position.needsUpdate=geo.attributes.uv.needsUpdate=true});
 e.geo=geo;e.stop=()=>{on=false};return e}
// A ribbon that follows a fist
export function fistTrail(g,p,hand,{color,width=.16,dur=.2,keep=.11,...o}={}){const c=new V,w=new V;return ribbon(g,q=>p.bone('hand_'+hand,q).addScaledVector(UP,-width*.5),q=>{p.bone('hand_'+hand,q);return q.addScaledVector(UP,width*.5)},{color,dur,keep,...o})}
const RIMV='#include <common>\n#include <skinning_pars_vertex>\nvarying vec3 vN,vP;uniform float fat;void main(){\n#include <beginnormal_vertex>\n#include <skinbase_vertex>\n#include <skinnormal_vertex>\nvec3 transformed=position+normal*fat;\n#include <skinning_vertex>\nvec4 e=modelViewMatrix*vec4(transformed,1.);vP=e.xyz;vN=normalize(normalMatrix*objectNormal);gl_Position=projectionMatrix*e;}';
const rimMat=(color,{fill=.12,pow=2,op=1,fat=0,white=.4}={})=>new T.ShaderMaterial({transparent:true,depthWrite:false,fog:false,toneMapped:false,blending:T.AdditiveBlending,uniforms:{col:{value:new T.Color(color)},op:{value:op},fat:{value:fat}},vertexShader:RIMV,
 fragmentShader:`varying vec3 vN,vP;uniform vec3 col;uniform float op;void main(){float e=pow(1.-abs(dot(normalize(vN),normalize(-vP))),${pow.toFixed(1)});gl_FragColor=vec4(mix(col,vec3(1.),e*${white.toFixed(2)}),(e+${fill.toFixed(2)})*op);
#include <colorspace_fragment>
}`});
// The few biggest pieces of a body: enough to read as the person
const pieces=(p,n)=>{const L=[];p.body?.obj.traverse(o=>{if(o.isSkinnedMesh&&!/lash|lens|stud|eye/.test(o.material.name||'')&&!o.userData.extra)L.push(o)});return L.sort((a,b)=>b.geometry.attributes.position.count-a.geometry.attributes.position.count).slice(0,n)};
// Frozen glowing copy of a fighter in the pose of this moment. drift: V3 it slides along while fading
export function ghost(g,p,{color='#fff',dur=.4,op=.9,drift=null,parts=5,fill=.12,grow=0}={}){const L=pieces(p,parts);if(!L.length||p.hideBody)return;p.root.position.copy(p.pos);p.root.rotation.y=p.face;p.root.updateWorldMatrix(true,true);const G=new T.Group,mat=rimMat(color,{op,fill}),skel=new Map,tex=[];
 for(const o of L){let s=skel.get(o.skeleton);if(!s){o.skeleton.update();s=new T.Skeleton(o.skeleton.bones,o.skeleton.boneInverses);s.boneMatrices.set(o.skeleton.boneMatrices.subarray(0,s.boneMatrices.length));s.computeBoneTexture();s.boneTexture.needsUpdate=true;s.update=()=>{};skel.set(o.skeleton,s);tex.push(s)}
  const m=new T.SkinnedMesh(o.geometry,mat);m.updateMatrixWorld=T.Object3D.prototype.updateMatrixWorld;m.skeleton=s;m.bindMatrix.copy(o.bindMatrix);m.bindMatrixInverse.copy(o.matrixWorld).invert();m.matrixAutoUpdate=false;m.matrix.copy(o.matrixWorld);m.frustumCulled=false;m.renderOrder=6;G.add(m)}
 const d=drift||new V;return g.fx.add(G,dur,(l,dt,o)=>{const k=1-(1-l)**3;o.position.copy(d).multiplyScalar(k);mat.uniforms.op.value=op*(1-l)**1.6;mat.uniforms.fat.value=grow*l;if(l+dt/dur>=1&&dt>0)for(const s of tex)s.dispose()})}
// Glowing edge that moves with the living body. Returns {op(v),end()}
export function rim(p,{color='#fff',op=1,parts=5,fill=.04,pow=2.2,fat=.004}={}){const mat=rimMat(color,{op,fill,pow,fat}),L=[],of=p.body;for(const o of pieces(p,parts)){const m=new T.SkinnedMesh(o.geometry,mat);m.userData.extra=true;m.bindMatrix.copy(o.bindMatrix);m.bindMatrixInverse.copy(o.bindMatrixInverse);m.skeleton=o.skeleton;m.position.copy(o.position);m.quaternion.copy(o.quaternion);m.scale.copy(o.scale);m.frustumCulled=false;m.renderOrder=5;o.parent.add(m);L.push(m)}
 return{of,op(v){mat.uniforms.op.value=v;for(const m of L)m.visible=v>.01},end(){for(const m of L)m.removeFromParent();mat.dispose()}}}
// Cracked ground with a hot glow in the seams that cools. One flat mesh.
const disc=new T.PlaneGeometry(2,2).rotateX(-Math.PI/2);
export function crack(g,at,{r=3,color='#ff8a3c',dur=2.6,seed=Math.random()*50,opacity=1}={}){const m=new T.Mesh(disc,new T.ShaderMaterial({transparent:true,depthWrite:false,fog:false,toneMapped:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,uniforms:{col:{value:new T.Color(color)},life:{value:0},s:{value:seed},op:{value:opacity}},
  vertexShader:'varying vec2 q;void main(){q=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec2 q;uniform vec3 col;uniform float life,s,op;float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1))+s)*43758.5);}vec2 h2(vec2 p){return vec2(h(p),h(p+7.3));}
float seams(vec2 p){vec2 i=floor(p),f=fract(p);vec2 mg,mr;float d=8.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 b=vec2(x,y),r=b+h2(i+b)-f;float k=dot(r,r);if(k<d){d=k;mr=r;mg=b;}}d=8.;for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){vec2 b=mg+vec2(x,y),r=b+h2(i+b)-f;if(dot(mr-r,mr-r)>.0001)d=min(d,dot(.5*(mr+r),normalize(r-mr)));}return d;}
void main(){float r=length(q);if(r>1.)discard;float an=atan(q.y,q.x);float grow=smoothstep(0.,.05,life);float reach=(.62+.38*h(vec2(floor(an*3.2),2.)))*grow;float fall=smoothstep(reach,reach*.35,r);vec2 z=q*4.6;z+=vec2(h(floor(z*2.5))-.5,h(floor(z*2.5)+3.1)-.5)*.0+.16*vec2(sin(z.y*5.1+s)+.5*sin(z.y*11.7),sin(z.x*4.7+s*2.)+.5*sin(z.x*12.9));float d=seams(z+s);d=min(d,mix(9.,abs(fract(an*1.273+.12*sin(r*13.+s))-.5)*r*2.2,step(.5,h(vec2(floor(an*1.273+.12*sin(r*13.+s)),5.)))));float w=.075*fall+.004;float line=smoothstep(w,w*.35,d)*step(.02,fall);float pit=smoothstep(.34,.0,r)*.55*grow;float heat=exp(-life*5.)*fall;float a=max(line*.92,pit*.75+fall*.2)*smoothstep(1.,.72,life);
vec3 c=col*(line*heat*2.6+smoothstep(w*4.,0.,d)*heat*.55*fall)+vec3(1.,.85,.6)*line*heat*heat*1.6;gl_FragColor=vec4(c*op*smoothstep(1.,.72,life),a*op);
#include <colorspace_fragment>
}`}));m.position.copy(at);m.position.y+=.035;m.scale.set(r,1,r);m.renderOrder=1;return g.fx.add(m,dur,(l,_,o)=>{o.material.uniforms.life.value=l})}
// Slabs of rubble thrown up and falling back. One draw call.
const slab=new T.DodecahedronGeometry(.5,0).scale(1,.62,.85),slabM=new T.MeshStandardMaterial({color:'#766e66',roughness:1,flatShading:true}),O=new T.Object3D;
export function rubble(g,at,{n=14,r=1.2,up=6,out=3,size=.42,dur=1.6}={}){n=Math.max(4,Math.round(n*Math.min(1,g.fx.q+.2)));const m=new T.InstancedMesh(slab,slabM,n);m.userData.keep=true;m.frustumCulled=false;m.castShadow=true;const P=[];for(let i=0;i<n;i++){const a=i/n*6.283+Math.random()*.5,d=r*(.4+Math.random()*.6);P.push({p:new V(at.x+Math.cos(a)*d,at.y,at.z+Math.sin(a)*d),v:new V(Math.cos(a)*out*(.4+Math.random()),up*(.45+Math.random()*.75),Math.sin(a)*out*(.4+Math.random())),r:Math.random()*6,w:(Math.random()-.5)*12,s:size*(.35+Math.random()*.9)})}
 return g.fx.add(m,dur,(l,dt)=>{for(let i=0;i<n;i++){const c=P[i];c.v.y-=19*dt;c.p.addScaledVector(c.v,dt);if(c.p.y<at.y+c.s*.25&&c.v.y<0){c.p.y=at.y+c.s*.25;c.v.y*=-.3;c.v.x*=.5;c.v.z*=.5;c.w*=.4}c.r+=c.w*dt;O.position.copy(c.p);O.rotation.set(c.r,c.r*.6,c.r*.3);O.scale.setScalar(c.s*(l>.75?(1-l)*4:1));O.updateMatrix();m.setMatrixAt(i,O.matrix)}m.instanceMatrix.needsUpdate=true})}
export const dust=(g,at,{n=14,r=.6,speed=3.4,size=.45,color='#8a7d72',life=.9}={})=>g.fx.burst(at,{n,kind:'smoke',color,size,speed,gravity:.4,life,jitter:r});
// Free standing ground near `want`, reachable from `from`; null when there is none
export function safe(g,want,from){const q=want.clone();q.y=from.y;g.col.push(q,.42,1.8);const y=g.col.ground(q.x,q.z,from.y+.6,.5);if(Math.abs(y-from.y)>1.4)return null;q.y=y;const a=from.clone().setY(from.y+1),d=q.clone().setY(y+1).sub(a),l=d.length();if(l>.1&&g.col.ray(a,d.divideScalar(l),l)<l-.1)return null;for(const e of g.enemies)if(!e.dead&&Math.hypot(e.pos.x-q.x,e.pos.z-q.z)<e.solid+.45)return null;return q}
// Puts a fighter somewhere else on this computer without losing speed, and ignores late news about the old place
export function blink(g,q,to,face){const was=q.pos.clone(),v=q.vel.clone(),d=q.dashV,pu=q.push.clone(),gr=q.grounded;g.doWarp(q,{x:to.x,y:to.y,z:to.z,f:face??q.face});q.vel.copy(v);q.dashV=d;q.push.copy(pu);q.grounded=gr;q.root.position.copy(q.pos);q.root.rotation.y=q.face;if(q.mine)return;const far=was.distanceTo(q.pos)*.5,base=q.take;if(Object.hasOwn(q,'take'))delete q.take;const P=Object.getPrototypeOf(q).take;q.take=function(s,t){if(Math.hypot(s[1]-was.x,s[3]-was.z)<Math.min(far,6))return;P.call(q,s,t)};g.at(.5,()=>{delete q.take})}
// The point on an enemy's skin that faces the attacker, at height y
export const skin=(p,e,y)=>{const d=p.pos.clone().sub(e.pos).setY(0).normalize();return e.pos.clone().addScaledVector(d,(e.type==='giant'?e.solid*.8:e.radius*.75)+.06).setY(Math.max(e.pos.y+.3,Math.min(e.pos.y+e.height,y)))};
