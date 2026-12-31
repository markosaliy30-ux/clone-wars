// Shared look for Cyberevan and Jemimah: many glowing lines (beams, flames, threads) in ONE draw call.
import * as T from 'three';
const C=new T.Color,cc=new Map,rgb=c=>{let v=cc.get(c);if(!v){C.set(c);cc.set(c,v=[C.r,C.g,C.b])}return v};
export const BEAM=0,FLAME=1,THREAD=2,PULSE=3,SOFT=4;
// Every frame: s.begin(); s.line(from,to,width,color,strength,mode); s.end();
export class Streaks{
 constructor(g,max=24){this.g=g;this.max=max;this.n=0;const q=new T.InstancedBufferGeometry;q.setAttribute('position',new T.Float32BufferAttribute([0,-1,0,1,-1,0,1,1,0,0,1,0],3));q.setIndex([0,1,2,0,2,3]);const at=n=>{const a=new T.InstancedBufferAttribute(new Float32Array(max*4),4);a.setUsage(T.DynamicDrawUsage);q.setAttribute(n,a);return a};this.A=at('A');this.B=at('B');this.K=at('K');q.instanceCount=0;
  this.m=new T.Mesh(q,new T.ShaderMaterial({transparent:true,depthWrite:false,fog:false,toneMapped:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,uniforms:{t:g.fx.time},
   vertexShader:`attribute vec4 A,B,K;varying vec2 q;varying vec4 k;varying float L,m,u,id;void main(){vec3 a=(viewMatrix*vec4(A.xyz,1.)).xyz,b=(viewMatrix*vec4(B.xyz,1.)).xyz,d=b-a;float l=max(length(d),.001),w=A.w;d/=l;L=l/w;m=B.w;k=K;id=fract(A.w*37.7+float(gl_InstanceID)*.37);
float x=mix(-w,l+w,position.x);vec3 p=a+d*x;vec3 s=cross(d,normalize(p));float sl=length(s);s=sl>.02?s/sl:vec3(1.,0.,0.);q=vec2(x/w,position.y);u=x/l;p+=s*position.y*w;gl_Position=projectionMatrix*vec4(p,1.);}`,
   fragmentShader:`varying vec2 q;varying vec4 k;varying float L,m,u,id;uniform float t;float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
void main(){float e=min(q.x,0.)+max(q.x-L,0.);vec3 c=k.rgb;float a=0.,hot=0.;
if(m<.5){float d=length(vec2(e,q.y));if(d>1.)discard;float f=n(vec2(q.x*.35-t*38.,q.y*2.+id*9.))*.7+n(vec2(q.x*1.1-t*60.,q.y*5.))*.5;hot=exp(-d*d*34.);a=exp(-d*d*6.5)*(.35+.75*f)+hot*1.6;a*=smoothstep(1.,.6,d);}
else if(m<1.5){float x=clamp(u,0.,1.),y=q.y/mix(.62,.12,x);float d=length(vec2(min(q.x,0.)*1.6,y));float f=n(vec2(q.y*4.+id*20.,u*5.-t*17.));a=exp(-d*d*2.2)*pow(1.-x,1.3)*(.55+.9*f);hot=exp(-d*d*9.)*pow(1.-x,2.4)*(.8+.35*sin(u*42.+id*6.));a+=hot;a*=step(u,1.);}
else if(m<2.5){float w=(n(vec2(q.x*.22-t*9.,id*31.+floor(t*18.)))-.5)*1.05*smoothstep(0.,.12,u)*smoothstep(1.,.88,u);float d=abs(q.y-w)+abs(e);a=.05/(d*d+.03)-.045;a=max(a,0.)*(.6+.4*sin(q.x*.5-t*40.))*smoothstep(1.,.55,abs(q.y));hot=exp(-d*d*90.);a+=hot;}
else if(m<3.5){float d=length(vec2(e,q.y));if(d>1.)discard;float p=fract(q.x*.09-t*2.6+id);p=smoothstep(0.,.75,p)*smoothstep(1.,.92,p);a=exp(-d*d*7.)*(.16+1.1*p)*smoothstep(1.,.6,d);hot=exp(-d*d*40.)*(.3+p);a+=hot*.6;}
else{float y=q.y/mix(.25,1.,u);a=exp(-y*y*3.)*(1.-u)*smoothstep(0.,.05,u)*step(u,1.)*(.8+.3*n(vec2(q.x*.3-t,q.y*3.)));}
gl_FragColor=vec4(mix(c,vec3(1.),clamp(hot,0.,1.))*a*k.a,1.);
#include <colorspace_fragment>
}`}));this.m.frustumCulled=false;this.m.renderOrder=19;this.m.visible=false;(g.arena.root||g.scene).add(this.m)}
 begin(){this.n=0}
 line(a,b,w,color,s=1,mode=0){if(this.n>=this.max||s<=.003)return;const i=this.n++*4,A=this.A.array,B=this.B.array,K=this.K.array,c=rgb(color);A[i]=a.x;A[i+1]=a.y;A[i+2]=a.z;A[i+3]=w;B[i]=b.x;B[i+1]=b.y;B[i+2]=b.z;B[i+3]=mode;K[i]=c[0];K[i+1]=c[1];K[i+2]=c[2];K[i+3]=s}
 end(){this.m.geometry.instanceCount=this.n;this.m.visible=this.n>0;if(this.n)for(const x of[this.A,this.B,this.K])x.needsUpdate=true}
 dispose(){this.m.removeFromParent();this.m.geometry.dispose();this.m.material.dispose()}
}
export const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ease=t=>1-(1-clamp(t))**3,back=t=>{t=clamp(t);return 1+2.4*(t-1)**3+1.4*(t-1)**2},span=(t,a,b)=>clamp((t-a)/(b-a)),smooth=t=>{t=clamp(t);return t*t*(3-2*t)};
