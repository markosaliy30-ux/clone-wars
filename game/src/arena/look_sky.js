// Sky painting, the haze colour everything fades into, and the environment light made from it.
// Sky and haze are painted straight in screen colours (no tone mapping), so far walls and sky always meet without a seam.
import * as T from 'three';
export const SUN=new T.Vector3(-.45,.15,-.89).normalize(); // where the glow sits in the sky
const v3=v=>`vec3(${v.x.toFixed(4)},${v.y.toFixed(4)},${v.z.toFixed(4)})`,flat=SUN.clone().setY(0).normalize();
// haze(direction): screen colour of the distance in that direction
export const HAZE=`vec3 haze(vec3 d){float s=dot(normalize(d.xz+vec2(1e-4)),vec2(${flat.x.toFixed(4)},${flat.z.toFixed(4)}));vec3 c=mix(vec3(.385,.435,.505),vec3(.50,.455,.47),smoothstep(-.75,.35,s));c=mix(c,vec3(.80,.475,.315),smoothstep(.1,1.,s)*.92);float g=max(dot(normalize(d),${v3(SUN)}),0.);return c+vec3(.13,.10,.055)*pow(g,14.);}`;
// All fog in the game: scene.fog.near = density, scene.fog.far = most it may cover. Direction aware, thinner high up.
export function installFog(){const C=T.ShaderChunk;C.fog_pars_vertex='#ifdef USE_FOG\nvarying vec3 vFogPos;\n#endif';C.fog_vertex='#ifdef USE_FOG\nvFogPos=(vec4(mvPosition.xyz,0.)*viewMatrix).xyz;\n#endif';
 C.fog_pars_fragment=`#ifdef USE_FOG\nuniform vec3 fogColor;uniform float fogNear,fogFar;varying vec3 vFogPos;\n${HAZE}\n#endif`;
 C.fog_fragment='#ifdef USE_FOG\n{float fd=length(vFogPos),fy=cameraPosition.y+vFogPos.y,ff=(1.-exp(-pow(fd*fogNear,1.35)))*fogFar*(1.-.3*smoothstep(8.,60.,fy));gl_FragColor.rgb=mix(gl_FragColor.rgb,haze(vFogPos)*fogColor,ff);}\n#endif'}
// One small tileable cloud texture feeds clouds, smoke and fire: r soft, g finer, b wispy ridges, a plain noise
let tex;export function noiseTex(){if(tex)return tex;const N=256,D=new Uint8Array(N*N*4);const lat=(n,seed)=>{let s=seed;const a=new Float32Array(n*n);for(let i=0;i<a.length;i++){s=s*16807%2147483647;a[i]=s/2147483647}return(x,y)=>{x*=n;y*=n;const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);const q=(p,r)=>a[(p%n)+(r%n)*n];return(q(i,j)*(1-u)+q(i+1,j)*u)*(1-v)+(q(i,j+1)*(1-u)+q(i+1,j+1)*u)*v}};
 const O=(base,oct,seed,f=x=>x)=>{const l=[];for(let i=0;i<oct;i++)l.push(lat(base<<i,seed+i*77));return(x,y)=>{let s=0,w=.5,t=0;for(const q of l){s+=f(q(x,y))*w;t+=w;w*=.52}return s/t}};
 const r=O(4,5,11),g=O(8,5,523),b=O(5,5,901,x=>1-Math.abs(x*2-1)),a=O(16,3,77),st=(v,lo,hi)=>Math.max(0,Math.min(255,(v-lo)/(hi-lo)*255));
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N,v=y/N,k=(y*N+x)*4;D[k]=st(r(u,v),.2,.8);D[k+1]=st(g(u,v),.2,.8);D[k+2]=st(b(u,v),.25,.95);D[k+3]=st(a(u,v),.15,.85)}
 tex=new T.DataTexture(D,N,N);tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.anisotropy=4;tex.needsUpdate=true;return tex}
export function makeSky(u){const m=new T.ShaderMaterial({depthWrite:false,fog:false,toneMapped:false,side:T.BackSide,uniforms:{n:{value:noiseTex()},t:u.t,bolt:u.bolt},defines:{FINE:1},
 vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}',
 fragmentShader:HAZE+`varying vec3 d;uniform sampler2D n;uniform float t;uniform vec4 bolt;
void main(){vec3 v=normalize(d);float y=max(v.y,0.),g=max(dot(v,${v3(SUN)}),0.),s=dot(normalize(v.xz+1e-4),vec2(${flat.x.toFixed(4)},${flat.z.toFixed(4)}))*.5+.5;
vec2 q=v.xz/(y+.16);vec2 w=(texture2D(n,q*.035+t*.0004).rg-.5)*.16;
// two cloud decks moving at different speeds, lit by comparing with the density a little nearer the sun
vec2 a=q*.052+w+vec2(t*.0011,t*.0007),b=q*.13+w*1.6+vec2(t*.0026,t*.0012),l=vec2(${flat.x.toFixed(3)},${flat.z.toFixed(3)});
float A=texture2D(n,a).r,B=texture2D(n,b).g;float c=A*.68+B*.32,lit=(A-texture2D(n,a+l*.02).r)*1.5+(B-texture2D(n,b+l*.03).g)*.7;
#ifdef FINE
float F=texture2D(n,q*.34+w*3.+vec2(t*.004,0.)).b;c+=(F-.5)*.13;lit+=(F-.5)*.16;
#endif
float th=smoothstep(.30,.74,c);
vec3 back=mix(vec3(.40,.455,.53),vec3(.90,.55,.37),pow(s,2.6));back=mix(back,vec3(.30,.33,.41),smoothstep(.1,.75,y)*.8);
vec3 dark=mix(vec3(.185,.215,.27),vec3(.27,.185,.20),pow(s,2.));
vec3 edge=mix(vec3(.50,.55,.62),vec3(1.,.56,.29),pow(s,1.7));
vec3 k=mix(back,dark,th);k+=edge*clamp(lit,-.12,.5)*mix(.75,1.5,s*s)*(1.-.45*smoothstep(.2,.9,y));
// burning underside near the glow
k+=vec3(.55,.20,.05)*pow(s,5.)*smoothstep(.75,.35,c)*exp(-y*3.2)*.55;
k+=vec3(.62,.30,.14)*pow(g,9.)*(.16+.34*(1.-th))+vec3(.55,.42,.27)*pow(g,60.)*.45;float disc=smoothstep(.9958,.9966,g);k=mix(k,vec3(1.,.86,.66),disc*(.85-.55*th));
k+=vec3(.36,.42,.60)*bolt.w*pow(max(dot(v,bolt.xyz),0.),18.)*(.12+1.3*smoothstep(.68,.34,c));
k=mix(k,haze(v),exp(-y*mix(9.,7.5,s))*(1.-.75*disc));gl_FragColor=vec4(k,1.);}`});
 const o=new T.Mesh(new T.SphereGeometry(10,32,20),m);o.frustumCulled=false;o.renderOrder=.5;return o}
// Soft room light for skin, cloth and metal, computed once. Calm and nearly neutral; the drama comes from the sun light.
let env;export function envMap(R){if(env)return env;const m=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,toneMapped:false,fog:false,uniforms:{n:{value:noiseTex()}},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 d;uniform sampler2D n;void main(){vec3 v=normalize(d);float s=dot(normalize(v.xz+1e-4),vec2(${flat.x.toFixed(4)},${flat.z.toFixed(4)}))*.5+.5,y=v.y;
vec3 c=mix(vec3(.62,.68,.78),vec3(1.30,.88,.62),pow(s,2.5));c=mix(c,vec3(.58,.62,.72),smoothstep(.05,.7,y));float k=texture2D(n,v.xz/(abs(y)+.3)*.12).r;c*=.65+.7*k;
c+=vec3(9.,5.2,2.7)*pow(max(dot(v,${v3(SUN)}),0.),50.);c+=vec3(1.5,1.45,1.4)*smoothstep(.80,.97,dot(v,normalize(vec3(-.55,.6,.65))))+vec3(1.,1.1,1.3)*smoothstep(.86,.98,dot(v,normalize(vec3(.75,.5,.4))));
c=mix(c,vec3(.24,.205,.185),smoothstep(.03,-.12,y));gl_FragColor=vec4(c,1.);}`});
 const e=new T.Scene();e.add(new T.Mesh(new T.SphereGeometry(20,32,16),m));const p=new T.PMREMGenerator(R);env=p.fromScene(e,.02).texture;p.dispose();m.dispose();return env}
