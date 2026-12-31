// Air pressure, broken ground, floating stones, screen flashes and the big counter. Made for Marko, usable by any kit: every function takes g first.
import * as T from 'three';import {Sfx} from '../sfx.js';
const V=T.Vector3,Q=T.Quaternion,UP=new V(0,1,0);
const noise='float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}\n';
const END='\n#include <colorspace_fragment>\n}';
const PRE={blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,depthWrite:false,fog:false,toneMapped:false,transparent:true};
export const flat=v=>{const o=v.clone().setY(0);return o.lengthSq()>1e-6?o.normalize():new V(0,0,1)};
export const plane=(x,normal)=>{const z=normal.clone().normalize(),y=z.clone().cross(x).normalize(),X=y.clone().cross(z);return new Q().setFromRotationMatrix(new T.Matrix4().makeBasis(X,y,z))};
export const floorAt=(g,x,z,y)=>g.col.ground(x,z,y+.5,.5);
// Quietens everything (v = share of the normal volume). Always give the volume back with duck(1,..)
export const duck=(v,sec=.3)=>{const P=Sfx.g?.gain;if(!P)return;const t=Sfx.g.context.currentTime;P.cancelScheduledValues(t);P.setTargetAtTime(Sfx.vol*v,t,Math.max(.01,sec/3))};

// ---- a shell of racing air: narrow at the fist, wide at the far end ----
const tubeG=new T.CylinderGeometry(1,1,1,48,20,true).translate(0,.5,0).rotateX(Math.PI/2);
export function shell(g,from,dir,{len=14,r0=.3,r1=2.5,dur=.7,color='#6db8ff',rush=6,bands=9,power=1,flare=.62}={}){
 const m=new T.Mesh(tubeG,new T.ShaderMaterial({...PRE,side:T.DoubleSide,uniforms:{t:g.fx.time,u:{value:0},c:{value:new T.Color(color)},s:{value:new V(r0,r1,len)},k:{value:new V(rush,bands,power)},fl:{value:flare}},
  vertexShader:noise+`varying vec2 q;varying vec3 N,P;uniform vec3 s;uniform float u,t,fl;void main(){q=uv;float z=position.z,r=mix(s.x,s.y,pow(z,fl))*(1.+.35*u);r*=1.+.16*(n(vec2(uv.x*0.+position.x*3.+position.y*2.,z*7.-t*6.))-.5);vec4 e=modelViewMatrix*vec4(position.xy*r,z*s.z,1.);P=e.xyz;N=normalize(normalMatrix*vec3(position.xy,-.12));gl_Position=projectionMatrix*e;}`,
  fragmentShader:noise+`varying vec2 q;varying vec3 N,P;uniform vec3 c,k;uniform float u,t;void main(){float z=q.y,f=min(1.02,u*k.x);if(z>f)discard;float w=abs(fract(q.x+.07*z)*2.-1.);
float s=pow(n(vec2(w*26.,z*3.-t*9.)),3.)*1.7,s2=pow(n(vec2(w*70.,z*5.-t*17.)),3.)*1.2;float b=pow(.5+.5*sin((z-f*.8)*k.y*6.283),10.);
float e=pow(1.-abs(dot(normalize(N),normalize(-P))),1.4);float head=exp(-(f-z)*11.)*step(u*k.x,1.25);
float a=(s+s2*.7+b*.55)*(.1+e*1.05)+head*(.1+e*.55);a*=smoothstep(f+.001,f-.05,z);float x=u*1.5-.42;a*=smoothstep(0.,.02,z)*smoothstep(x,x+.42,z+.02)*pow(1.-u,.75);a=min(a*k.z,1.6);
gl_FragColor=vec4(mix(c,vec3(1.),clamp(s*.55+head*.7+b*e*.6,0.,1.))*a*1.25,min(.75,a*.5));`+END}));
 m.position.copy(from);m.quaternion.setFromUnitVectors(new V(0,0,1),dir);m.frustumCulled=false;m.renderOrder=6;return g.fx.add(m,dur,(l,_,o)=>{o.material.uniforms.u.value=l})}

// ---- a furrow torn into the ground, its cracks still glowing ----
const stripG=new T.PlaneGeometry(1,1).translate(0,.5,0).rotateX(-Math.PI/2).rotateY(Math.PI);
export function furrow(g,from,dir,{len=14,width=1.8,dur=4,color='#4aa8ff',speed=70}={}){const d=flat(dir),y=floorAt(g,from.x,from.z,from.y-1.2);
 const m=new T.Mesh(stripG,new T.ShaderMaterial({...PRE,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-8,uniforms:{s:{value:new V(width,len,0)},u:{value:0},f:{value:0},c:{value:new T.Color(color)}},vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:noise+`varying vec2 q;uniform vec3 s,c;uniform float u,f;void main(){if(q.y>f)discard;vec2 p=vec2((q.x-.5)*s.x,q.y*s.y);float w=abs(q.x-.5)*2.*mix(1.7,1.,smoothstep(0.,.25,q.y));w+=(n(p*1.3)-.5)*.5+(n(p*4.)-.5)*.22;float d=smoothstep(1.,.55,w)*smoothstep(0.,.03,q.y)*smoothstep(1.,.86,q.y);
float r=1.-abs(n(p*vec2(1.6,.8)+7.)*2.-1.),r2=1.-abs(n(p*vec2(3.7,2.1))*2.-1.);float k=pow(r,16.)+pow(r2,22.)*.7;float cool=exp(-u*7.),hot=k*cool*smoothstep(1.15,.4,w)+exp(-pow((w-.12)*5.,2.))*cool*cool*.5;hot*=smoothstep(.0,.1,q.y)*smoothstep(1.,.85,q.y);float fade=smoothstep(1.,.7,u);
float a=d*(.62+.25*n(p*6.))*fade;a=max(a,smoothstep(1.25,.8,w)*k*.6*fade*smoothstep(1.,.9,q.y));gl_FragColor=vec4(vec3(.05,.045,.05)*a+(c*1.5+.25*hot)*hot*fade*2.,a);`+END}));
 m.position.set(from.x,y+.045,from.z);m.rotation.y=Math.atan2(d.x,d.z);m.scale.set(width,1,len);m.renderOrder=1;return g.fx.add(m,dur,(l,_,o)=>{const U=o.material.uniforms;U.u.value=l;U.f.value=Math.min(1,l*dur*speed/len)})}
// ---- cracks spreading out below somebody; grow 0..1 is yours to set through .grow ----
const discG=new T.CircleGeometry(1,48).rotateX(-Math.PI/2);
export function cracks(g,at,{r=5,dur=8,color='#4aa8ff',grow=0}={}){const m=new T.Mesh(discG,new T.ShaderMaterial({...PRE,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-8,uniforms:{g:{value:grow},hot:{value:1},o:{value:1},c:{value:new T.Color(color)}},vertexShader:'varying vec2 q;void main(){q=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:noise+`varying vec2 q;uniform vec3 c;uniform float g,hot,o;float ray(float N,float r,float a,float sd){float x=a*N+(n(vec2(r*6.+sd,sd))-.5)*1.1+(n(vec2(r*19.,sd*3.))-.5)*.35;float id=floor(x);float d=abs(fract(x)-.5)/N*6.283*r;float L=.45+.55*h(vec2(id,sd));float w=.011*(1.-r*.8)+.0015;return (smoothstep(w,w*.3,d)+.35*exp(-d*60.))*step(r,L*g);}
void main(){float r=length(q),a=atan(q.y,q.x)/6.2832+.5;float k=max(ray(7.,r,a,1.),ray(13.,r,a,5.)*step(.22,r));float w=max(ray(7.,r*1.0,a,1.),0.);float gl=exp(-r*3.2)*.22*g;gl_FragColor=vec4((c*1.5+.35*k)*k*hot*(1.15-r)+c*gl*hot*.6,smoothstep(.4,.9,k)*.85)*o;`+END}));
 m.position.copy(at).setY(floorAt(g,at.x,at.z,at.y)+.05);m.scale.setScalar(r);m.renderOrder=1;const e=g.fx.add(m,dur,(l,_,o)=>{o.material.uniforms.o.value=Math.min(1,(1-l)*6)});e.set=(gr,hot)=>{m.material.uniforms.g.value=gr;if(hot!=null)m.material.uniforms.hot.value=hot};return e}

// ---- stones that leave the ground. lift 0..1, still = frozen in the air, blow(dir) = thrown away ----
const rockG=new T.DodecahedronGeometry(1,0),rockM=new T.MeshStandardMaterial({color:'#8d857c',roughness:1,flatShading:true});
export function stones(g,at,{n=26,r0=1.2,r1=5,high=2.6,size=.13,dur=9,rnd=Math.random}={}){n=Math.max(6,Math.round(n*Math.min(1.2,.45+g.fx.q*.6)));const m=new T.InstancedMesh(rockG,rockM,n),o=new T.Object3D,P=[];m.userData.keep=true;m.frustumCulled=false;m.renderOrder=3;m.instanceMatrix.setUsage(T.DynamicDrawUsage);
 for(let i=0;i<n;i++){const a=rnd()*6.283,r=r0+(r1-r0)*Math.sqrt(rnd()),x=at.x+Math.cos(a)*r,z=at.z+Math.sin(a)*r,y=floorAt(g,x,z,at.y);P.push({x,y,z,h:high*(.25+.75*rnd()),d:rnd()*.45,s:size*(.35+rnd()**2*1.5),p:rnd()*6,q:rnd()*6,w:.3+rnd()*1.4,v:null,o:new V(x,y,z)})}
 const S={lift:0,still:false,t:0};const e=g.fx.add(m,dur,(l,dt)=>{if(!S.still)S.t+=dt;P.forEach((c,i)=>{if(c.v){c.v.y-=15*dt;c.o.addScaledVector(c.v,dt);if(c.o.y<c.y+c.s*.5){c.o.y=c.y+c.s*.5;c.v.y*=-.35;c.v.x*=.6;c.v.z*=.6;c.w*=.6}}else{const k=Math.max(0,Math.min(1,(S.lift-c.d)/.55)),u=k*k*(3-2*k);c.o.set(c.x,c.y-c.s*.8*(1-Math.min(1,S.lift*4))+c.h*u+(u>0?Math.sin(S.t*2.2+c.p)*.05*u:0)+(S.lift>0&&u===0?Math.abs(Math.sin(S.t*47+c.p))*.03:0),c.z)}
   if(!S.still)c.q+=dt*c.w*(c.v?9:1);o.position.copy(c.o);o.rotation.set(c.q,c.p+c.q*.6,c.q*.3);o.scale.set(c.s,c.s*.8,c.s*1.1);if(c.v)o.scale.multiplyScalar(Math.min(1,(1-l)*8));o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.instanceMatrix.needsUpdate=true;if(l>.985)m.dispose()});
 S.blow=(dir,speed=22,left=2.2)=>{S.still=false;for(const c of P){const out=new V(c.o.x-at.x,0,c.o.z-at.z).normalize();c.v=out.multiplyScalar(speed*.35).addScaledVector(dir,speed*(.35+Math.random()*.9));c.v.y+=2+Math.random()*5}e.t=0;e.dur=left};
 S.drop=()=>{if(P[0].v)return;S.still=false;for(const c of P)c.v=new V(0,0,0);e.t=0;e.dur=1.4};S.kill=()=>e.kill();return S}

// ---- air wrapped round a hand (or anything that at() returns) ----
const orbG=new T.SphereGeometry(1,28,18);
export function coat(g,at,{color='#8cc8ff',size=.3,dur=3}={}){const m=new T.Mesh(orbG,new T.ShaderMaterial({...PRE,uniforms:{t:g.fx.time,k:{value:0},c:{value:new T.Color(color)}},vertexShader:'varying vec3 N,P,L;void main(){L=position;vec4 e=modelViewMatrix*vec4(position,1.);P=e.xyz;N=normalize(normalMatrix*normal);gl_Position=projectionMatrix*e;}',
  fragmentShader:noise+`varying vec3 N,P,L;uniform vec3 c;uniform float t,k;void main(){float e=1.-abs(dot(normalize(N),normalize(-P)));float a=atan(L.z,L.x)/6.2832,w=abs(fract(a+L.y*.5-t*1.3)*2.-1.);float s=pow(n(vec2(w*9.,L.y*3.+t*3.)),3.)*2.2;float o=(pow(e,3.)*.55+s*.42*(.3+e))*smoothstep(1.,.82,e)*k;gl_FragColor=vec4(mix(c,vec3(1.),s*.35)*o,o*.12);`+END}));m.renderOrder=7;const S={k:0,size};const e=g.fx.add(m,dur,()=>{m.position.copy(at());m.scale.setScalar(Math.max(.001,S.size));m.material.uniforms.k.value=S.k});S.kill=()=>e.kill();return S}

// ---- whole screen: 'white' flash, 'invert' (one frozen manga frame), 'lines' (speed lines towards a point) ----
const quadG=new T.PlaneGeometry(2,2),VS='varying vec2 q;void main(){q=position.xy;gl_Position=vec4(position.xy,0.,1.);}';
export function screen(g,kind,{dur=.3,opacity=1,color='#fff',at=null}={}){if(g.gfx.soft){if(kind==='invert')return{kill(){}};opacity*=.25;dur=Math.max(dur,.4)}const u={k:{value:opacity},l:{value:0},c:{value:new T.Color(color)},a:{value:new T.Vector2},r:{value:1},t:g.fx.time};const base={depthTest:false,depthWrite:false,fog:false,toneMapped:false,transparent:true,uniforms:u,vertexShader:VS};
 const M=kind==='invert'?new T.ShaderMaterial({...base,blending:T.CustomBlending,blendSrc:T.OneMinusDstColorFactor,blendDst:T.ZeroFactor,blendSrcAlpha:T.OneFactor,blendDstAlpha:T.OneFactor,fragmentShader:'void main(){gl_FragColor=vec4(1.);}'}):
  kind==='white'?new T.ShaderMaterial({...base,fragmentShader:'uniform float k,l;uniform vec3 c;void main(){gl_FragColor=vec4(c,k*(1.-l)*(1.-l));}'}):
  new T.ShaderMaterial({...base,...PRE,depthTest:false,fragmentShader:noise+'varying vec2 q;uniform float k,l,r,t;uniform vec2 a;uniform vec3 c;void main(){vec2 p=(q-a)*vec2(r,1.);float d=length(p),g=atan(p.y,p.x)/6.2832+.5,s=floor(t*30.);float w=n(vec2(g*150.,s*7.))*.65+n(vec2(g*47.,s*3.+9.))*.5;float m=smoothstep(.79,.9,w)*smoothstep(.42+.35*h(vec2(floor(g*60.),s)),1.25,d)*k*(1.-l);gl_FragColor=vec4(c*m,m);'+END});
 const m=new T.Mesh(quadG,M);m.frustumCulled=false;m.renderOrder=kind==='invert'?62:kind==='white'?61:60;const p=new V;return g.fx.add(m,dur,l=>{u.l.value=l;u.r.value=g.gfx.cam.aspect;if(at){p.copy(at).project(g.gfx.cam);if(p.z<1)u.a.value.set(p.x,p.y)}})}

// ---- huge numbers standing behind a fighter; fighters are drawn in front of them ----
const GL='0123456789.%',CW=128,CH=200;let atlas=null,adv=null;
function glyphs(){if(atlas)return atlas;const c=document.createElement('canvas');c.width=CW*6;c.height=CH*2;const x=c.getContext('2d');adv={};x.fillStyle='#000';x.fillRect(0,0,c.width,c.height);x.globalCompositeOperation='lighter';x.font='700 158px "Barlow Condensed",Impact,"Arial Narrow",sans-serif';x.textAlign='center';x.textBaseline='alphabetic';let dw=0;for(let i=0;i<10;i++)dw=Math.max(dw,x.measureText(i).width);
 [...GL].forEach((s,i)=>{const w=i<10?dw:x.measureText(s).width,f=Math.min(1,112/w);adv[s]=w*f/CW;x.save();x.translate((i%6+.5)*CW,(i/6|0)*CH+152);x.scale(f,1);x.beginPath();x.rect(-CW/2/f,-152,CW/f,CH);x.clip();x.fillStyle='#f00';x.fillText(s,0,0);x.shadowColor='#0f0';x.fillStyle='#0f0';for(const b of[6,16,30]){x.shadowBlur=b;x.globalAlpha=.5;x.fillText(s,0,0)}x.restore()});
 atlas=new T.CanvasTexture(c);atlas.generateMipmaps=true;return atlas}
export class Counter{
 constructor(g,color='#3fa2ff',max=9){this.g=g;this.txt='';this.op=0;this.size=1;this.pop=0;this.cut=0;this.at=new V;const G=this.geo=new T.BufferGeometry,I=[];for(let i=0;i<max;i++)I.push(i*4,i*4+1,i*4+2,i*4,i*4+2,i*4+3);G.setIndex(I);this.P=new T.BufferAttribute(new Float32Array(max*12),3);this.U=new T.BufferAttribute(new Float32Array(max*8),2);G.setAttribute('position',this.P);G.setAttribute('uv',this.U);
  this.u={map:{value:glyphs()},c:{value:new T.Color(color)},o:{value:0},cut:{value:0},t:g.fx.time};this.m=new T.Mesh(G,new T.ShaderMaterial({...PRE,transparent:false,depthTest:false,side:T.DoubleSide,uniforms:this.u,vertexShader:'varying vec2 q;varying vec2 p;void main(){q=uv;p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:'varying vec2 q,p;uniform sampler2D map;uniform vec3 c;uniform float o,cut,t;void main(){if(abs(p.y)<cut*.6)discard;vec4 s=texture2D(map,q);float f=smoothstep(.35,.6,s.r),b=s.g*s.g;gl_FragColor=vec4(vec3(1.)*f+c*b*(1.-f)*1.1,max(f,b*.45))*o;'+END}));this.m.frustumCulled=false;this.m.renderOrder=2.5;this.m.visible=false;g.scene.add(this.m)}
 set(s){if(s===this.txt)return;this.txt=s;const L=[...s],W=L.reduce((a,c)=>a+adv[c],0),A=CW/CH;let x=-W/2;L.forEach((c,i)=>{const k=GL.indexOf(c),m=x+adv[c]/2;x+=adv[c];[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]].forEach(([a,b],j)=>{this.P.setXYZ(i*4+j,(m+a)*A,b,i*.0001);this.U.setXY(i*4+j,(k%6+.5+a)/6,1-((k/6|0)+.5-b)/2)})});this.geo.setDrawRange(0,L.length*6);this.P.needsUpdate=this.U.needsUpdate=true}
 // stands behind p as seen from whoever is looking
 // frame = the caster's own film camera: the number is part of the picture, always in the same place on the screen
 draw(p,{up=2.1,back=1,frame=0,k=.3}={}){this.m.visible=this.op>.01;if(!this.m.visible)return;const c=this.g.gfx.cam;this.u.o.value=this.op;this.u.cut.value=this.cut;
  this.m.renderOrder=frame?2.5:30;
  if(frame){c.updateMatrixWorld();const D=5,h=Math.tan(c.fov*Math.PI/360)*D,s=h*2*Math.min(k,c.aspect*.24)*(1+this.pop);this.m.position.set(0,h*frame,-D).applyMatrix4(c.matrixWorld);this.m.quaternion.copy(c.quaternion);this.m.scale.set(s*(1+this.cut*3),s*(1-this.cut*.4),1);return}
  const d=this.at.copy(p.pos).sub(c.position).setY(0),l=d.length()||1,s=this.size*(1+this.pop)*Math.max(.8,(l+back)/7);d.multiplyScalar(back/l);this.m.position.copy(p.pos).add(d);this.m.position.y+=up+s*.5;this.m.quaternion.copy(c.quaternion);this.m.scale.set(s*(1+this.cut*3),s*(1-this.cut*.4),1)}
 dispose(){this.g.scene.remove(this.m);this.geo.dispose();this.m.material.dispose()}}

// ---- damage that travels: hits everything in a widening line, each enemy once ----
export function sweep(g,p,from,dir,{len=14,r0=.8,r1=2.5,speed=70,delay=0,hit,...o}={}){const once=new Set,step=Math.max(1,(r0+r1)*.4);for(let d=r0*.5;d<=len;d+=step)g.at(delay+(speed?d/speed:0),()=>{const r=r0+(r1-r0)*(d/len)**.62;for(const h of g.sphere(p,from.clone().addScaledVector(dir,d),r,{...o,once}))hit?.(h)})}

// ---- big rolling dust, one draw call however many clouds. list: [{at,v (speed),s (size),d (delay),l (life)}] ----
const puffG=new T.PlaneGeometry(1,1);
export function dust(g,list,{color='#9a8b7d',dark='#463d37',opacity=.85}={}){const keepN=Math.min(1,.4+g.fx.q*.6);list=list.filter((_,i)=>(i*.618)%1<keepN);if(!list.length)return;const n=list.length,G=new T.InstancedBufferGeometry;G.index=puffG.index;G.attributes.position=puffG.attributes.position;G.instanceCount=n;const a=new Float32Array(n*4),b=new Float32Array(n*4),c=new Float32Array(n);let end=0;list.forEach((p,i)=>{const l=p.l??2;a.set([p.at.x,p.at.y,p.at.z,p.s??1.5],i*4);b.set([p.v?.x||0,p.v?.y||0,p.v?.z||0,p.d||0],i*4);c[i]=l;end=Math.max(end,(p.d||0)+l)});G.setAttribute('a',new T.InstancedBufferAttribute(a,4));G.setAttribute('b',new T.InstancedBufferAttribute(b,4));G.setAttribute('l',new T.InstancedBufferAttribute(c,1));
 const m=new T.Mesh(G,new T.ShaderMaterial({...PRE,uniforms:{t:{value:0},c:{value:new T.Color(color)},k:{value:new T.Color(dark)},o:{value:opacity}},vertexShader:`attribute vec4 a,b;attribute float l;uniform float t;varying vec2 q;varying float u,s,y;void main(){q=position.xy*2.;s=fract(sin(dot(a.xz,vec2(12.9,78.2)))*437.5);float T=t-b.w;u=T/l;if(u<0.||u>1.){gl_Position=vec4(2.,2.,2.,1.);return;}
float drag=(1.-exp(-T*2.6))/2.6;vec3 w=a.xyz+b.xyz*drag+vec3(0.,.35*T,0.);float z=a.w*(.35+1.5*(1.-exp(-T*2.2)));w.y=max(w.y,z*.32);float r=s*6.28+T*(s-.5)*1.2;vec2 p=mat2(cos(r),sin(r),-sin(r),cos(r))*position.xy*z;vec4 e=viewMatrix*vec4(w,1.);e.xy+=p;y=(position.x*sin(r)+position.y*cos(r));gl_Position=projectionMatrix*e;}`,
  fragmentShader:noise+`varying vec2 q;varying float u,s,y;uniform vec3 c,k;uniform float o;void main(){float r=length(q);float f=n(q*1.7+s*40.)*.6+n(q*4.3+s*90.+u)*.3+n(q*9.+s*20.)*.12;float a=smoothstep(1.,.25,r+(f-.5)*.9)*smoothstep(0.,.05,u)*pow(1.-u,1.4)*o;if(a<.01)discard;vec3 h=mix(k,c,clamp(.35+y*.75+(f-.45)*1.3,0.,1.));gl_FragColor=vec4(h,1.);
#include <colorspace_fragment>
gl_FragColor=vec4(gl_FragColor.rgb*a,a);}`}));m.frustumCulled=false;m.renderOrder=5;const e=g.fx.add(m,end,l=>{m.material.uniforms.t.value=l*end});e.geo=G;return e}

// Rocks a big enemy (or a dummy) back from a blow, on screen only. a = lean in radians
const reeling=new WeakMap;
export function reel(g,e,dir,a=.12,dur=.9){if(!e?.root||e.type==='grunt')return;reeling.get(e)?.kill();const R=e.root.rotation,x=dir.x,z=dir.z;R.order='ZXY';const o=new T.Object3D,h=g.fx.add(o,dur,l=>{const k=a*(l<.12?1-(1-l/.12)**3:Math.exp(-(l-.12)*4.2)*Math.cos((l-.12)*7))*(l>.9?(1-l)*10:1);R.x=k*z;R.z=-k*x});const was=h.kill.bind(h);h.kill=()=>{R.x=R.z=0;was()};reeling.set(e,h);g.at(dur+.02,()=>{if(reeling.get(e)===h){R.x=R.z=0}})}
