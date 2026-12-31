// Images of a fighter: the whole body as one glowing shape in one draw call. Used by Sienna (echo, rewind) and Ceecee (mirror image).
// A pose is the fighter's real pose at one moment, stored relative to where they stand, so an image can be put anywhere or play a recorded move again.
import * as T from 'three';import {loadModel} from '../models.js';
const V=T.Vector3,M=new T.Matrix4,R=new T.Matrix4,cache=new Map,key=b=>{let k='';b.obj.traverse(o=>{if(o.isSkinnedMesh&&!k)k=o.geometry.uuid});return k};
function shape(body){const k=key(body);let S=cache.get(k);if(S)return S;const P=[],N=[],U=[],I=[],W=[],H=[],X=[];let ref=null,hair=null,base=0;const a=new V,b=new T.Matrix3;
 body.obj.traverse(o=>{if(!o.isSkinnedMesh||/lens|lash|stud/.test(o.material.name))return;ref??=o.skeleton;const g=o.geometry,p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv,s=g.attributes.skinIndex,w=g.attributes.skinWeight,is=o.material.name.startsWith('hair')?1:0;if(is)hair??=o.material.map;
  const map=o.skeleton===ref?null:o.skeleton.bones.map(q=>Math.max(0,ref.bones.findIndex(r=>r.name===q.name)));b.getNormalMatrix(o.bindMatrix);
  for(let i=0;i<p.count;i++){a.fromBufferAttribute(p,i).applyMatrix4(o.bindMatrix);P.push(a.x,a.y,a.z);a.fromBufferAttribute(n,i).applyMatrix3(b).normalize();N.push(a.x,a.y,a.z);U.push(u?u.getX(i):0,u?u.getY(i):0);for(let j=0;j<4;j++){const q=s.getComponent(i,j);I.push(map?map[q]:q);W.push(w.getComponent(i,j))}H.push(is)}
  if(g.index)for(let i=0;i<g.index.count;i++)X.push(base+g.index.getX(i));else for(let i=0;i<p.count;i++)X.push(base+i);base+=p.count});
 if(!ref)return null;const g=new T.BufferGeometry,F=(n,d,s)=>g.setAttribute(n,new T.Float32BufferAttribute(d,s));F('position',P,3);F('normal',N,3);F('uv',U,2);g.setAttribute('skinIndex',new T.Uint16BufferAttribute(I,4));F('skinWeight',W,4);F('hr',H,1);g.setIndex(X);
 S={g,hair,inv:ref.boneInverses,names:ref.bones.map(q=>q.name)};cache.set(k,S);return S}
// Images always use the lightest version of the model, whatever the graphics level. It is fetched early; until it is there the current body stands in.
const low={};const who=p=>p.look||p.char;
export function warmGhost(p,id=who(p)){if(low[id]===undefined){low[id]=null;loadModel(id,'low').then(m=>low[id]=shape({obj:m.scene})).catch(()=>{delete low[id]})}return low[id]}
const of=p=>warmGhost(p)||shape(p.body);
export const ready=p=>!!(p.body&&!p.hideBody&&shape(p.body));
// The pose right now: {m (matrices), shape, at, face}
export function pose(p,out){if(!p.body)return null;const S=of(p);if(!S)return null;p.root.updateMatrixWorld(true);R.copy(p.root.matrixWorld).invert();const n=S.names.length,m=out||new Float32Array(n*16);for(let i=0;i<n;i++){M.multiplyMatrices(R,(p.body.bones[S.names[i]]||p.root).matrixWorld).multiply(S.inv[i]).toArray(m,i*16)}return{m,S,at:p.pos.clone(),face:p.face}}
const white=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);white.needsUpdate=true;
export function ghostMat(fx,color,{solid=0,mirror=0}={}){return new T.ShaderMaterial({transparent:true,depthWrite:true,fog:false,toneMapped:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,uniforms:{col:{value:new T.Color(color)},t:fx.time,op:{value:1},gone:{value:0},solid:{value:solid},mirror:{value:mirror},hot:{value:0},map:{value:white}},
 vertexShader:`attribute float hr;varying float h;varying vec2 u;varying vec3 n,e,w;
#include <common>
#include <skinning_pars_vertex>
void main(){u=uv;h=hr;
#include <beginnormal_vertex>
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <begin_vertex>
#include <skinning_vertex>
n=normalize(normalMatrix*objectNormal);vec4 v=modelViewMatrix*vec4(transformed,1.);e=v.xyz;w=transformed;gl_Position=projectionMatrix*v;}`,
 fragmentShader:`varying float h;varying vec2 u;varying vec3 n,e,w;uniform vec3 col;uniform float t,op,gone,solid,mirror,hot;uniform sampler2D map;float r3(vec3 p){return fract(sin(dot(p,vec3(41.3,289.1,97.7)))*43758.5);}
void main(){if(h>.5&&texture2D(map,u).a<.35)discard;vec3 c=floor(w*26.);float k=r3(c)*.6+.4*clamp(w.y/1.8,0.,1.);if(k<gone*1.05)discard;
vec3 N=normalize(n);float f=1.-abs(dot(N,normalize(-e)));float rim=pow(f,1.7);float edge=smoothstep(.09,0.,k-gone*1.05)*step(.001,gone);
vec3 L=col*(rim*1.25+.07+.13*clamp(N.y*.6+N.x*.5+.2,0.,1.))+vec3(1.)*pow(f,5.)*.6+mix(col,vec3(1.),.5)*edge;
float band=smoothstep(.75,1.,sin((N.x*2.2+N.y*3.+w.y*1.6)*3.+t*1.7)*.5+.5);L+=mirror*(vec3(1.)*band*.5+mix(col,vec3(1.),.35)*(.25+.35*N.y));L+=hot*mix(col,vec3(1.),.35)*(.5+f);
float a=clamp(solid+rim*.35,0.,1.);gl_FragColor=vec4(L*op,a*op);
#include <colorspace_fragment>
}`})}
// One image. .set(pose) changes the pose, .at(pos,face) places it, .u are the uniforms (op, gone 0..1 dissolves, hot)
export class Ghost{
 constructor(fx,ps,color,o){const S=ps.S;this.fx=fx;const mat=ghostMat(fx,color,o);if(S.hair)mat.uniforms.map.value=S.hair;const m=this.mesh=new T.SkinnedMesh(S.g,mat),sk=this.sk=new T.Skeleton([new T.Bone]);this.u=mat.uniforms;sk.boneMatrices=new Float32Array(S.names.length*16);sk.bones={length:S.names.length};sk.update=()=>{};m.bindMode='detached';m.bind(sk,new T.Matrix4);m.frustumCulled=false;m.boundingSphere=new T.Sphere(new V,3);m.renderOrder=4;this.set(ps);this.at(ps.at,ps.face)}
 set(ps){this.sk.boneMatrices.set(ps.m);if(this.sk.boneTexture){this.sk.boneTexture.image.data.set(ps.m);this.sk.boneTexture.needsUpdate=true}return this}
 at(pos,face){this.mesh.position.copy(pos);this.mesh.rotation.y=face;return this}
 // shows it for dur seconds; tick(life 0..1, dt, this)
 show(dur,tick){const e=this.fx.add(this.mesh,dur,(l,dt)=>tick?.(l,dt,this));e.geo={dispose:()=>this.sk.dispose()};this.kill=()=>e.kill();return this}
}
