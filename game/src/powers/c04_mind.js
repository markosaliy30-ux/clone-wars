// Jemimah's toolbox: loose rock, flying rubble, violet bands, cracks in the ground.
import * as T from 'three';import {BANK} from '../sfx.js';
const V=T.Vector3,O=new T.Object3D;export const VI='#b07bff',DEEP='#7a35ff',PALE='#e9dcff',DUST='#83776b';
BANK.c04_flick=s=>{s.tone({f:240,to:760,d:.12,g:.2});s.noise({d:.12,f:700,to:2400,g:.2})};
BANK.c04_rock=s=>{s.tone({f:130,to:50,d:.12,g:.55});s.noise({d:.14,f:1100,to:260,g:.5});s.noise({d:.1,f:3200,to:1800,g:.14,at:.05})};
BANK.c04_lift=s=>{s.tone({f:52,to:120,d:.8,g:.55});s.tone({f:210,to:640,d:.7,g:.13,type:'triangle'});s.noise({d:.6,f:200,to:700,g:.4});for(let i=0;i<4;i++)s.noise({d:.06,f:2600+i*300,g:.14,at:.1+i*.11})};
BANK.c04_hurl=s=>{s.noise({d:.45,f:260,to:1700,g:.6,q:.6});s.tone({f:420,to:90,d:.35,g:.3,type:'triangle'})};
BANK.c04_crash=s=>{s.tone({f:95,to:24,d:.8,g:1});s.noise({d:.5,f:1400,to:120,g:.85});for(let i=0;i<7;i++)s.tone({f:700+i*370%1900,to:300,d:.09,g:.13,type:'square',at:.03+i*.055})};
BANK.c04_hold=s=>{s.tone({f:98,to:104,d:.45,g:.2,type:'sawtooth'});s.tone({f:392,to:415,d:.45,g:.1,type:'triangle'});s.tone({f:589,to:560,d:.45,g:.06})};
BANK.c04_grip=s=>{s.tone({f:700,to:90,d:.3,g:.4,type:'triangle'});s.tone({f:64,to:58,d:.5,g:.7});s.noise({d:.2,f:3000,to:400,g:.3})};
BANK.c04_mind=s=>[330,415,523,415].forEach((f,i)=>s.tone({f,to:f*1.05,d:.3,g:.13,type:'triangle',at:i*.08}));
BANK.c04_pull=s=>{s.noise({d:.4,f:2200,to:300,g:.4,q:.7});s.tone({f:800,to:260,d:.4,g:.2,type:'triangle'})};
BANK.c04_push=s=>{s.tone({f:140,to:32,d:.55,g:1});s.noise({d:.45,f:500,to:2600,g:.6,q:.5})};
BANK.c04_quake=s=>{s.tone({f:42,to:34,d:.4,g:.7});s.noise({d:.4,f:160,to:110,g:.6})};
BANK.c04_tear=s=>{s.tone({f:60,to:26,d:1.4,g:1});s.noise({d:1.2,f:300,to:1500,g:.8});for(let i=0;i<10;i++)s.noise({d:.09,f:900+i*210,g:.35,at:i*.09})};
BANK.c04_fall=s=>{s.noise({d:.35,f:1500,to:180,g:.7,q:.5});s.tone({f:300,to:50,d:.35,g:.5})};
BANK.c04_doom=s=>{s.tone({f:62,to:18,d:2.2,g:1});s.tone({f:120,to:30,d:.8,g:.8});s.noise({d:1.8,f:900,to:60,g:1});s.noise({d:.6,f:3400,to:500,g:.5});for(let i=0;i<14;i++)s.noise({d:.1,f:500+(i*577)%2200,g:.3,at:.25+i*.1})};
BANK.c04_bell=s=>{for(const[f,g]of[[164,.5],[329,.3],[392,.2],[655,.14]])s.tone({f,to:f*.995,d:2.6,g})};
let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
const jag=(g,k)=>{const p=g.attributes.position,m={};for(let i=0;i<p.count;i++){const q=[p.getX(i),p.getY(i),p.getZ(i)],j=m[q.map(v=>v.toFixed(2)).join()]??=1+(rnd()-.5)*k;p.setXYZ(i,q[0]*j,q[1]*j,q[2]*j)}g.computeVertexNormals();return g};
let R=null;export const rock=()=>R??={geo:[jag(new T.DodecahedronGeometry(1,0).scale(1,.8,.9),.5),jag(new T.DodecahedronGeometry(1,0).scale(.8,.6,1.15),.6),jag(new T.IcosahedronGeometry(1,1).scale(1.1,.8,1),.35)],m:new T.MeshStandardMaterial({color:'#6b635a',roughness:1,flatShading:true,emissive:'#2a1450',emissiveIntensity:.22}),dirt:new T.MeshStandardMaterial({color:'#4b4038',roughness:1,flatShading:true})};
// Pieces that fly, bounce and settle, in one draw call
export function rubble(g,at,{n=16,size=.16,speed=7,up=6,spread=.5,dur=2,dirt=false}={}){n=Math.max(3,Math.round(n*(.4+.6*g.fx.q)));const k=rock(),m=new T.InstancedMesh(k.geo[1],dirt?k.dirt:k.m,n),P=[];m.userData.keep=true;m.frustumCulled=false;m.renderOrder=3;const fl=g.col.ground(at.x,at.z,at.y+.6);
 for(let i=0;i<n;i++){const a=Math.random()*6.28,s=speed*(.25+Math.random()*.9);P.push({p:at.clone().add(new V((Math.random()-.5)*2*spread,Math.random()*spread,(Math.random()-.5)*2*spread)),v:new V(Math.cos(a)*s,up*(.3+Math.random()),Math.sin(a)*s),r:Math.random()*9,s:size*(.35+Math.random()**2*1.3)})}
 g.fx.add(m,dur,(l,dt)=>{for(let i=0;i<n;i++){const c=P[i];c.v.y-=17*dt;c.p.addScaledVector(c.v,dt);if(c.v.y<0&&c.p.y<fl+c.s*.5){c.p.y=fl+c.s*.5;c.v.y*=-.32;c.v.x*=.6;c.v.z*=.6}c.r+=dt*(2+Math.min(12,c.v.length()));O.position.copy(c.p);O.rotation.set(c.r,c.r*.7,i);O.scale.setScalar(c.s*(l>.8?(1-l)*5:1));O.updateMatrix();m.setMatrixAt(i,O.matrix)}m.instanceMatrix.needsUpdate=true})}
export const dust=(g,at,n,size,speed=3,jitter=.5)=>g.fx.burst(at,{n,kind:'smoke',color:DUST,size,speed,gravity:.2,life:1.1,jitter});
// Turning belts of force round something that is held
let BT=null;export class Bands{constructor(g){this.m=[0,1].map(i=>{const m=new T.Mesh(BT??=new T.CylinderGeometry(1,1,1,44,1,true).translate(0,.5,0),g.fx.mat(i?'#c9a6ff':VI,{frag:'float s=vUv.x*'+(i?'5.':'3.')+'+t*'+(i?'-1.3':'.9')+';float w=.5+.26*sin(vUv.x*18.85+t*3.);float d=abs(vUv.y-w);a=max(0.,.012/(d*d+.012)-.05)*(.2+.8*smoothstep(.05,.6,fract(s))*smoothstep(1.,.7,fract(s)))*.75*smoothstep(0.,.12,vUv.y)*smoothstep(1.,.88,vUv.y);c=mix(c,vec3(1.),exp(-d*d*700.)*.6);'}));m.renderOrder=18;g.scene.add(m);return m})}
 set(at,r,h,k=1){this.m.forEach((m,i)=>{const q=r*(i?1.12:1)*(1.6-.6*k);m.position.copy(at);m.position.y-=h*.28;m.scale.set(q,h*.62,q);m.rotation.set(i?.35:-.25,0,i?-.3:.28);m.material.uniforms.op.value=k});return this}
 end(){for(const m of this.m){m.removeFromParent();m.material.dispose()}}}
// Cracks of violet light in the ground, opening from the middle
export function cracks(g,at,r,dur){const m=new T.Mesh(g.fx.box.disc,g.fx.mat(VI,{frag:`vec2 q=vUv*2.-1.;float r=length(q),an=atan(q.y,q.x);float w=n(q*5.)*1.3+n(q*13.)*.5;float l=99.;for(int i=0;i<9;i++){float b=float(i)*.698+h(vec2(float(i),3.))*.5;float dl=an-b+(w-.9)*.5*(.3+r);float d=abs(sin(dl*.5))*2.*r;l=min(l,d/(.004+.028*(1.-r)));}float open=smoothstep(0.,.16,life)*1.25;a=exp(-l*l*.35)*step(r,open)*smoothstep(1.,.55,r)*smoothstep(1.,.6,life);a+=.1*exp(-r*3.)*smoothstep(1.,.5,life);c=mix(c,vec3(1.),exp(-l*l*2.)*.8);a=min(a,1.);`}));m.rotation.x=-Math.PI/2;m.rotation.z=at.x;m.position.copy(at).y+=.07;m.scale.setScalar(r);m.renderOrder=3;return g.fx.add(m,dur,(l,_,o)=>{o.material.uniforms.life.value=l})}
// The clump of earth that comes out of the ground under a building
export function roots(w,d){const geo=jag(new T.ConeGeometry(.72,.62,11,4).rotateX(Math.PI),.42);geo.translate(0,-.31,0);geo.scale(w*1.02,Math.min(w,d)*1.05,d*1.02);const m=new T.Mesh(geo,rock().dirt);m.userData.keep=true;m.castShadow=true;m.renderOrder=3;return m}
