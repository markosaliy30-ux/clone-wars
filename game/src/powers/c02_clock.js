// Sienna's clock faces: thin glowing rings, ticks and hands, drawn entirely in one small shader.
import * as T from 'three';
const G=new T.PlaneGeometry(2,2),TAU=Math.PI*2;
export const MINT='#5affc8',PALE='#d8fff0';
// m.u: big, small (hands, in turns), op, open (0..1, the face draws itself clockwise), fill (0..1 shaded part), blur (trail behind the big hand), hot, life
export function clock(fx,{color=MINT,size=1,big=0,small=0,op=1,open=1,fill=0,blur=0,depth=true,rich=1,back=0,thin=1}={}){
 const m=new T.Mesh(G,new T.ShaderMaterial({transparent:true,depthWrite:false,depthTest:depth,fog:false,toneMapped:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,uniforms:{col:{value:new T.Color(color)},t:fx.time,big:{value:big},small:{value:small},op:{value:op},open:{value:open},fill:{value:fill},blur:{value:blur},hot:{value:0},rich:{value:rich},back:{value:back},thin:{value:thin}},
 vertexShader:'varying vec2 p;void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec2 p;uniform vec3 col;uniform float t,big,small,op,open,fill,blur,hot,rich,back,thin;float px;
float ln(float d,float w){float k=max(w,px*.55);return smoothstep(k+px,k-px*.2,abs(d))*min(1.,.35+w/k)+.045*exp(-abs(d)*30.);}
vec2 turn(vec2 q,float a){a*=6.2831853;float c=cos(a),s=sin(a);return vec2(q.x*c-q.y*s,q.x*s+q.y*c);}
float hand(vec2 q,float len,float w){float y=q.y/len;float in_=step(-.16,y)*step(y,1.);float k=w*thin*(y<0.?1.:y<.72?mix(.45,1.35,y/.72):mix(1.35,.0,(y-.72)/.28));k=max(k,px*.6);float hole=y>.42&&y<.74?1.-.75*smoothstep(k*.62+px,k*.5,abs(q.x)):1.;return in_*smoothstep(k+px,k-px*.2,abs(q.x))*hole+.09*exp(-abs(q.x)*34.)*smoothstep(-.2,0.,y)*smoothstep(1.1,.95,y);}
void main(){float r=length(p);if(r>1.)discard;px=length(vec2(dFdx(r),dFdy(r)))+1e-5;float a=atan(p.x,p.y)/6.2831853;a=fract(a+1.);float shown=smoothstep(open+.004,open-.004,a)*step(.001,open)+step(.999,open);shown=min(shown,1.);
 float o=ln(r-.955,.006)+ln(r-.90,.003)*smoothstep(.045,.02,px)+rich*.6*ln(r-.60,.002)+rich*.5*ln(r-.30,.002);
 float m=abs(fract(a*60.+.5)-.5)/60.*6.2831853*r,h=abs(fract(a*12.+.5)-.5)/12.*6.2831853*r,q=abs(fract(a*4.+.5)-.5)/4.*6.2831853*r;
 o+=ln(m,.0025)*smoothstep(.86-px,.86,r)*step(r,.90)*(.55+.45*rich);
 o+=ln(h,.0075)*smoothstep(.76-px,.76,r)*step(r,.88);
 o+=ln(q,.017)*smoothstep(.70-px,.70,r)*step(r,.88);
 float g=abs(fract(a*24.+t*.03)-.5)/24.*6.2831853*r;o+=rich*.5*ln(g,.002)*step(.56,r)*step(r,.60);
 o*=shown;
 float bA=fract(big),d=fract(bA-a+1.);float tr=blur*exp(-d*7.)*smoothstep(.1,.2,r)*step(r,.9)*.2;
 float sec=step(a,fill)*step(r,.90)*(.02+.07*smoothstep(.3,.9,r));
 float H=hand(turn(p,big),.86,.020)+hand(turn(p,small),.54,.026)+ln(r-.045*thin,.012*thin)+smoothstep(.022*thin,.01*thin,r);
 vec3 c=col*(o*1.05+tr+sec)+mix(col,vec3(1.),.62)*H*1.15*min(1.,open*3.)+col*.02*rich;c+=hot*(col*.07+(col*.6+vec3(.35))*(o+H));
 gl_FragColor=vec4(c*op,back*op*smoothstep(1.,.94,r));
#include <colorspace_fragment>
}`}));m.scale.setScalar(size);m.renderOrder=5;m.frustumCulled=false;m.u=m.material.uniforms;return m}
export const flat=(m,at,yaw=0,y=.07)=>{m.rotation.set(-Math.PI/2,0,yaw);m.position.copy(at);m.position.y+=y;return m};
// The slow bubble: a glass dome with turning meridians
const dome=new T.SphereGeometry(1,40,20,0,TAU,0,Math.PI*.5);
export function bubble(fx){const m=new T.Mesh(dome,new T.ShaderMaterial({transparent:true,depthWrite:false,fog:false,toneMapped:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{col:{value:new T.Color(MINT)},t:fx.time,op:{value:0},hot:{value:0}},
 vertexShader:'varying vec2 u;varying vec3 n,e;void main(){u=uv;n=normalize(normalMatrix*normal);vec4 v=modelViewMatrix*vec4(position,1.);e=v.xyz;gl_Position=projectionMatrix*v;}',
 fragmentShader:`varying vec2 u;varying vec3 n,e;uniform vec3 col;uniform float t,op,hot;float ln(float d,float w){float px=fwidth(d)+1e-5;float k=max(w,px*.6);return smoothstep(k+px,k,abs(d))*min(1.,.4+w/k);}
void main(){float f=1.-abs(dot(normalize(n),normalize(-e)));float y=u.y;float a=pow(f,4.5)*.55+.02;float x=u.x*24.+t*.12;float mer=ln((fract(x+.5)-.5),.012)*smoothstep(.96,.7,y);float lat=ln(fract(y*5.+.5)-.5,.012);float gap=step(.35,fract(floor(x)*.381+floor(y*5.)*.27));a+=mer*.16*gap+lat*.12;
 float base=smoothstep(.10,.0,y);a+=base*.16;float tk=ln(fract(u.x*120.+.5)-.5,.08)*step(y,.04)*.45;a+=tk;a+=hot*(.04+f*f*.35);gl_FragColor=vec4(mix(col,vec3(1.),pow(f,6.)*.6+hot*.25),a*op);
#include <colorspace_fragment>
}`}));m.renderOrder=5;m.frustumCulled=false;m.u=m.material.uniforms;return m}
