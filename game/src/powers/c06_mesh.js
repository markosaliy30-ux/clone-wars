// Makes smooth animals out of soft shapes: capsules and egg shapes melted together, turned into one skinned mesh.
// Everything is one draw call per animal. Axes: the animal looks along +z, y is up. Bones do not have parents: the pose code places each one.
import * as T from 'three';
const V=T.Vector3;
export const hash=(x,y,z)=>{const s=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return s-Math.floor(s)};
export function noise3(x,y,z){const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z),f=x-X,g=y-Y,h=z-Z,u=f*f*(3-2*f),v=g*g*(3-2*g),w=h*h*(3-2*h),L=(a,b,t)=>a+(b-a)*t,H=(i,j,k)=>hash(X+i,Y+j,Z+k);return L(L(L(H(0,0,0),H(1,0,0),u),L(H(0,1,0),H(1,1,0),u),v),L(L(H(0,0,1),H(1,0,1),u),L(H(0,1,1),H(1,1,1),u),v),w)}
// ---- soft shapes ----
export class Soft{
 constructor(bones){this.P=[];this.B=bones;this.names=Object.keys(bones)}
 // capsule from a to b with radii ra, rb. bone name ending in _ makes a left (+x) and right (-x) copy.
 cap(bone,a,b,ra,rb,c){return this.put({t:0,bone,a,b,ra,rb,c})}
 // egg with half sizes r, tilted by rx degrees (nose up)
 egg(bone,a,r,c,rx=0){return this.put({t:1,bone,a,r,c,rx:rx*Math.PI/180})}
 put(o){if(o.bone.endsWith('_')){const m=p=>p&&[-p[0],p[1],p[2]];this.one({...o,bone:o.bone+'l'});this.one({...o,bone:o.bone+'r',a:m(o.a),b:m(o.b)})}else this.one(o);return this}
 one(o){o.i=this.names.indexOf(o.bone);if(o.i<0)throw Error('no bone '+o.bone);o.col=new T.Color(o.c||'#888');if(o.t===0){o.d=[o.b[0]-o.a[0],o.b[1]-o.a[1],o.b[2]-o.a[2]];o.q=1/(o.d[0]**2+o.d[1]**2+o.d[2]**2||1)}else{o.s=Math.sin(o.rx);o.k=Math.cos(o.rx)}this.P.push(o)}
 dist(o,x,y,z){x-=o.a[0];y-=o.a[1];z-=o.a[2];if(o.t===0){const d=o.d,t=Math.max(0,Math.min(1,(x*d[0]+y*d[1]+z*d[2])*o.q));x-=d[0]*t;y-=d[1]*t;z-=d[2]*t;return Math.sqrt(x*x+y*y+z*z)-(o.ra+(o.rb-o.ra)*t)}const Y=y*o.k-z*o.s,Z=y*o.s+z*o.k,r=o.r,a=x/r[0],b=Y/r[1],c=Z/r[2],A=a/r[0],Q=b/r[1],C=c/r[2],k0=Math.sqrt(a*a+b*b+c*c),k1=Math.sqrt(A*A+Q*Q+C*C);return k1<1e-6?-Math.min(...r):k0*(k0-1)/k1}
 at(x,y,z){let s=0;const k=this.k;for(const o of this.P)s+=Math.exp(-Math.max(-1,this.dist(o,x,y,z))/k);return -k*Math.log(s+1e-30)+(this.bump?this.bump(x,y,z):0)}
 // the point on the skin seen from outside along d, starting at a inside point p; sink = how deep below the skin
 skinAt(p,d,melt,sink=0){this.k=melt;const l=Math.hypot(...d);d=d.map(v=>v/l);let t=.4;for(let i=0;i<60;i++){const e=this.at(p[0]+d[0]*t,p[1]+d[1]*t,p[2]+d[2]*t);if(e<.0004)break;t-=e*.7;if(t<0)break}return p.map((v,i)=>v+d[i]*(t-sink))}
 // turns the shapes into triangles. xs: half axis from 0 outwards; ys, zs: grid lines. melt = how softly shapes join
 mesh(out,xs,ys,zs,melt,paint){this.k=melt;const X=[...xs.slice(1).map(v=>-v).reverse(),...xs],nx=X.length,ny=ys.length,nz=zs.length,h=xs.length-1,D=new Float32Array(nx*ny*nz),id=(i,j,k)=>(k*ny+j)*nx+i;const S=4;
  // a block of the grid far from the skin needs only one sample
  for(let K=0;K<nz;K+=S)for(let J=0;J<ny;J+=S)for(let I=h;I<nx;I+=S){const i1=Math.min(nx,I+S),j1=Math.min(ny,J+S),k1=Math.min(nz,K+S),x=(X[I]+X[i1-1])/2,y=(ys[J]+ys[j1-1])/2,z=(zs[K]+zs[k1-1])/2,c=this.at(x,y,z),far=c>Math.hypot(X[i1-1]-x,ys[j1-1]-y,zs[k1-1]-z)*2+melt*2;for(let k=K;k<k1;k++)for(let j=J;j<j1;j++)for(let i=I;i<i1;i++){const d=far?c:this.at(X[i],ys[j],zs[k]);D[id(i,j,k)]=d;D[id(2*h-i,j,k)]=d}}
  const vid=new Int32Array(nx*ny*nz).fill(-1),e=.004,col=new T.Color,W=new Float32Array(this.names.length);
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){let n=0,sx=0,sy=0,sz=0;const o=id(i,j,k),s0=D[o]<0;if(D[o+1]<0===s0&&D[o+nx]<0===s0&&D[o+nx+1]<0===s0&&D[o+nx*ny]<0===s0&&D[o+nx*ny+1]<0===s0&&D[o+nx*ny+nx]<0===s0&&D[o+nx*ny+nx+1]<0===s0)continue;
    for(const[a,b]of EDGES){const p=D[id(i+a[0],j+a[1],k+a[2])],q=D[id(i+b[0],j+b[1],k+b[2])];if(p<0===q<0)continue;const t=p/(p-q);n++;sx+=X[i+a[0]]+(X[i+b[0]]-X[i+a[0]])*t;sy+=ys[j+a[1]]+(ys[j+b[1]]-ys[j+a[1]])*t;sz+=zs[k+a[2]]+(zs[k+b[2]]-zs[k+a[2]])*t}
    let x=sx/n,y=sy/n,z=sz/n,gx,gy,gz;for(let s=0;s<3;s++){const d=this.at(x,y,z);gx=this.at(x+e,y,z)-d;gy=this.at(x,y+e,z)-d;gz=this.at(x,y,z+e)-d;const l=Math.hypot(gx,gy,gz)||1;gx/=l;gy/=l;gz/=l;if(s===2)break;const m=Math.max(-.02,Math.min(.02,d));x-=gx*m;y-=gy*m;z-=gz*m}
    // colours and bones from the nearest shapes
    let sum=0;col.setRGB(0,0,0);W.fill(0);for(const o of this.P){const d=Math.max(.004,this.dist(o,x,y,z)+.012),w=1/d**4;sum+=w;col.r+=o.col.r*w;col.g+=o.col.g*w;col.b+=o.col.b*w;W[o.i]+=1/d**this.sharp}col.multiplyScalar(1/sum);paint?.(col,x,y,z,gx,gy,gz);
    const top=[...W.keys()].sort((a,b)=>W[b]-W[a]).slice(0,4);vid[id(i,j,k)]=out.vert([x,y,z],[gx,gy,gz],col,[0,0,0],top.map(q=>[q,W[q]]))}
  const q=(a,b,c,d,f)=>{if(a<0||b<0||c<0||d<0)return;f?out.tri(a,b,c,d):out.tri(a,d,c,b)};
  for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const s=D[id(i,j,k)]<0;if(s!==D[id(i+1,j,k)]<0)q(vid[id(i,j-1,k-1)],vid[id(i,j,k-1)],vid[id(i,j,k)],vid[id(i,j-1,k)],s);if(s!==D[id(i,j+1,k)]<0)q(vid[id(i-1,j,k-1)],vid[id(i-1,j,k)],vid[id(i,j,k)],vid[id(i,j,k-1)],s);if(s!==D[id(i,j,k+1)]<0)q(vid[id(i-1,j-1,k)],vid[id(i,j-1,k)],vid[id(i,j,k)],vid[id(i-1,j,k)],s)}}
}
Soft.prototype.sharp=5;
const EDGES=[];for(let a=0;a<8;a++)for(const b of[1,2,4])if(!(a&b)){const f=v=>[v&1,v>>1&1,v>>2&1];EDGES.push([f(a),f(a|b)])}
// grid lines: list of [until, step]
export const lines=(from,...L)=>{const r=[from];let v=from;for(const[to,s]of L){const n=Math.max(1,Math.round((to-v)/s)),d=(to-v)/n,v0=v;for(let i=1;i<=n;i++)r.push(v=v0+d*i)}return r};
// ---- collecting vertices ----
// fx = [kind,u,v]: 0 fur or body, 1 feather (u across, v along), 2 hard and shiny, 3 eye, 4 tail (v along), 5 mouth
export class Out{
 constructor(bones){this.names=Object.keys(bones);this.p=[];this.n=[];this.c=[];this.f=[];this.i=[];this.si=[];this.sw=[]}
 b(n){const i=this.names.indexOf(n);if(i<0)throw Error('no bone '+n);return i}
 vert(p,n,c,f,w){const s=w.reduce((a,[,v])=>a+v,0);this.p.push(...p);this.n.push(...n);this.c.push(c.r,c.g,c.b);this.f.push(...f);for(let i=0;i<4;i++){this.si.push(w[i]?.[0]??0);this.sw.push(w[i]?w[i][1]/s:0)}return this.p.length/3-1}
 tri(a,b,c,d){this.i.push(a,b,c);if(d!=null)this.i.push(a,c,d)}
 // any three.js geometry, stuck to one bone
 solid(g,bone,color,kind,{pos=[0,0,0],rot=[0,0,0],scale=1}={}){const m=new T.Matrix4().compose(new V(...pos),new T.Quaternion().setFromEuler(new T.Euler(...rot.map(x=>x*Math.PI/180),'YXZ')),Array.isArray(scale)?new V(...scale):new V(scale,scale,scale)),nm=new T.Matrix3().getNormalMatrix(m),p=g.attributes.position,n=g.attributes.normal,c=new T.Color(color),v=new V,o=this.p.length/3,b=this.b(bone);
  for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const y=v.y;v.applyMatrix4(m);const P=v.toArray();v.fromBufferAttribute(n,i).applyMatrix3(nm).normalize();this.vert(P,v.toArray(),c,[kind,0,y],[[b,1]])}const flip=m.determinant()<0,ix=g.index;for(let i=0;i<ix.count;i+=3){const q=[0,1,2].map(k=>o+ix.getX(i+k));flip?this.tri(q[0],q[2],q[1]):this.tri(...q)}return this}
 both(geo,bone,color,kind,o){const m=o.pos||[0,0,0],r=o.rot||[0,0,0];this.solid(geo,bone==='head'?bone:bone+'l',color,kind,o);const s=Array.isArray(o.scale)?o.scale:[o.scale??1,o.scale??1,o.scale??1];return this.solid(geo,bone==='head'?bone:bone+'r',color,kind,{pos:[-m[0],m[1],m[2]],rot:[r[0],-r[1],-r[2]],scale:[-s[0],s[1],s[2]]})}
 // a tube through points [x,y,z,rx,ry,color,bones]; rx across, ry up
 tube(L,{seg=8,kind=4,close=true}={}){const rows=[],W=q=>q[6].map(([b,w])=>[this.b(b),w]);L.forEach((q,j)=>{const a=L[Math.max(0,j-1)],b=L[Math.min(L.length-1,j+1)],d=new V(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize(),x=Math.abs(d.x)>.8?new V(0,0,-Math.sign(d.x)):new V(1,0,0);const u=new V().crossVectors(d,x).normalize();x.crossVectors(u,d).normalize();const c=new T.Color(q[5]),r=[];for(let i=0;i<seg;i++){const t=i/seg*6.2832,n=x.clone().multiplyScalar(Math.cos(t)*q[3]).addScaledVector(u,Math.sin(t)*q[4]),N=x.clone().multiplyScalar(Math.cos(t)*q[4]).addScaledVector(u,Math.sin(t)*q[3]).normalize();r.push(this.vert([q[0]+n.x,q[1]+n.y,q[2]+n.z],N.toArray(),c,[kind,i/seg,j/(L.length-1)],W(q)))}rows.push(r)});
  for(let j=0;j<rows.length-1;j++)for(let i=0;i<seg;i++){const k=(i+1)%seg;this.tri(rows[j][i],rows[j][k],rows[j+1][k],rows[j+1][i])}
  if(close)for(const[j,s]of[[0,1],[rows.length-1,0]]){const q=L[j],o=this.vert(q.slice(0,3),[0,0,s?-1:1],new T.Color(q[5]),[kind,0,j?1:0],W(q));for(let i=0;i<seg;i++){const k=(i+1)%seg;s?this.tri(o,rows[j][k],rows[j][i]):this.tri(o,rows[j][i],rows[j][k])}}return this}
 // One feather: base point, direction, flat side up, length, width, bend (down at the tip), wf = bones, shape: 0 round, 1 long finger, 2 plume
 feather(base,dir,up,len,wid,{bend=.06,sweep=0,color='#5a3d24',tip=color,wf,rows=6,shape=0,cup=.12,kind=1}={}){const d=new V(...dir).normalize(),u=new V(...up).normalize(),s=new V().crossVectors(d,u).normalize();u.crossVectors(s,d).normalize();const a=new T.Color(color),b=new T.Color(tip),c=new T.Color,R=[];for(let j=0;j<=rows;j++){const v=j/rows,w=wid*(shape===2?(.25+.75*Math.pow(v,.8))*Math.min(1,(1-v)*3.2+.03):shape===1?(v<.5?.8+.4*v:1.0-.55*(v-.5)*2)*Math.min(1,Math.sqrt(Math.max(0,1-v))*2.6+.02):Math.min(1,.55+v*1.2)*Math.min(1,Math.sqrt(Math.max(0,1-v))*1.9+.03)),P=new V(...base).addScaledVector(d,len*v).addScaledVector(u,-bend*len*v*v).addScaledVector(s,sweep*len*v*v);c.copy(a).lerp(b,v);const N=u.clone().addScaledVector(d,2*bend*v).normalize(),W=typeof wf==='function'?wf(v):wf,r=[];for(const e of[-1,0,1]){const p=P.clone().addScaledVector(s,e*w*.5).addScaledVector(u,e?0:cup*w*.5),n=N.clone().addScaledVector(s,e*.35).normalize();r.push(this.vert(p.toArray(),n.toArray(),c,[kind,e,v],W.map(([q,x])=>[this.b(q),x])))}R.push(r)}for(let j=0;j<rows;j++)for(let i=0;i<2;i++)this.tri(R[j][i],R[j][i+1],R[j+1][i+1],R[j+1][i]);return this}
 geometry(){const g=new T.BufferGeometry;const F=(n,a,s)=>g.setAttribute(n,new T.Float32BufferAttribute(a,s));F('position',this.p,3);F('normal',this.n,3);F('color',this.c,3);F('fx',this.f,3);F('skinWeight',this.sw,4);g.setAttribute('skinIndex',new T.Uint16BufferAttribute(this.si,4));g.setIndex(this.i);return g}
}
// ---- the look: one lit material per kind of animal, patterns drawn from where a point sits on the resting body ----
const N3='float h3(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}';
const SKIN={
 cheetah:`if(k<.5||k>3.5&&k<4.5){vec3 q=vR*vec3(21.);vec3 c=floor(q);float d=9.,sz=.4;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec3 g=c+vec3(x,y,z);vec3 o=g+.5+(vec3(h3(g),h3(g+7.),h3(g+13.))-.5)*.6;float e=length(q-o);if(e<d){d=e;sz=.36+.12*h3(g+3.);}}float tan_=(diffuseColor.r-diffuseColor.b)/max(diffuseColor.r,.01);float body=smoothstep(.42,.62,tan_)*smoothstep(.07,.2,vR.y)*(1.-smoothstep(.60,.68,vR.z)*smoothstep(1.045,1.02,vR.y));if(k>3.5)body=1.-smoothstep(.5,.6,vF.z);
float s=smoothstep(sz+.05,sz-.05,d)*body;if(k>3.5){float r=smoothstep(.28,.34,abs(fract(vF.z*11.)-.5))*smoothstep(.55,.62,vF.z);s=max(s,r);}
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.016,.011,.008),s*.94);}`,
 bear:`if(k<.5){float a=n3(vR*vec3(26.,9.,26.)+n3(vR*7.)*2.);diffuseColor.rgb*=.62+.75*a;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.42,.27,.13),smoothstep(.58,.9,a)*.45*smoothstep(.75,1.25,vR.y));}`,
 eagle:`if(k<.5){float z=vR.z*15.+vR.y*6.;float row=floor(z);float a=atan(vR.x,vR.y+.3)*9.+mod(row,2.)*.5;vec2 q=vec2(fract(a)-.5,fract(z));float e=length(vec2(q.x*1.5,q.y-1.02));float r=smoothstep(.72,.98,e);diffuseColor.rgb*=mix(1.15,.55,r)*(.8+.4*h3(vec3(floor(a),row,1.)));}`};
export function skin(kind,time,{rim='#9fe85a',rimPower=.32,rough=.82}={}){const m=new T.MeshStandardMaterial({vertexColors:true,roughness:rough,metalness:0,side:kind==='eagle'?T.DoubleSide:T.FrontSide});m.customProgramCacheKey=()=>'c06'+kind;m.userData.glow={value:0};
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uT:time,uRim:{value:new T.Color(rim)},uRp:{value:rimPower},uGlow:m.userData.glow});
  s.vertexShader='attribute vec3 fx;varying vec3 vR,vF;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvR=position;vF=fx;');
  s.fragmentShader='varying vec3 vR,vF;uniform float uT,uRp,uGlow;uniform vec3 uRim;'+N3+'\n'+s.fragmentShader
   .replace('#include <color_fragment>',`#include <color_fragment>\nfloat k=vF.x;float fur=k<.5||(k>3.5&&k<4.5)?n3(vR*vec3(150.,150.,46.))*.6+n3(vR*vec3(60.,60.,22.))*.4:.5;diffuseColor.rgb*=.74+.52*fur;${SKIN[kind]}
if(k>.5&&k<1.5){float u=abs(vF.y),v=vF.z;float barb=.5+.5*sin((v*46.-u*9.));float shaft=smoothstep(.09,.03,u)*(1.-v*.6);diffuseColor.rgb*=(.80+.22*barb)*(1.-.30*smoothstep(.55,1.,v));diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*1.9+.03,shaft*.55);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*1.7+.02,smoothstep(.82,.98,u)*.45);}`)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nif(k>1.5&&k<2.5)roughnessFactor=.32;if(k>2.5&&k<3.5)roughnessFactor=.15;')
   .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nif(k<.5||(k>3.5&&k<4.5)){vec3 q=vR*vec3(120.,120.,40.);float a=n3(q);normal=normalize(normal+vec3(a-n3(q+vec3(1.3,0.,0.)),a-n3(q+vec3(0.,1.3,0.)),0.)*.34);}')
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\nif(k>2.5&&k<3.5)totalEmissiveRadiance+=mix(diffuseColor.rgb,vec3(.25,.75,.06),.45+.2*sin(uT*2.))*.75;')
   .replace('#include <opaque_fragment>','float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),4.);outgoingLight+=uRim*fr*(uRp+uGlow*1.4)*(k>.5&&k<1.5?.35:1.)+uRim*uGlow*.35;\n#include <opaque_fragment>')};return m}
// ---- skeleton: one flat list of bones; each is placed directly ----
const inv=(p)=>new T.Matrix4().makeTranslation(-p[0],-p[1],-p[2]);
export class Rig{
 constructor(bones,geo,mat){this.rest={};this.b={};this.group=new T.Group;const B=[],I=[];for(const n in bones){const b=new T.Bone;b.position.set(...bones[n]);this.rest[n]=new V(...bones[n]);this.b[n]=b;B.push(b);I.push(inv(bones[n]));this.group.add(b)}this.sk=new T.Skeleton(B,I);this.mesh=this.add(geo,mat)}
 add(geo,mat){const m=new T.SkinnedMesh(geo,mat);m.frustumCulled=false;m.castShadow=true;m.receiveShadow=true;m.renderOrder=3;this.group.add(m);m.bind(this.sk,new T.Matrix4);return m}
 // where a point of the resting body is now, in the animal's own space
 local(bone,p,out=new V){const b=this.b[bone];return out.set(...p).sub(this.rest[bone]).applyQuaternion(b.quaternion).add(b.position)}
 world(bone,p,out=new V){this.local(bone,p,out);this.group.updateWorldMatrix(true,false);return this.group.localToWorld(out)}
 dispose(){this.sk.dispose()}
}
const _a=new V,_b=new V,_c=new V,_m=new T.Matrix4,_q=new T.Quaternion,_r=new T.Quaternion;
// rotation that carries (dir0,pole0) onto (dir1,pole1)
const basis=(q,d,p)=>{_a.copy(d).normalize();_c.crossVectors(_a,p).normalize();_b.crossVectors(_c,_a);_m.makeBasis(_a,_b,_c);return q.setFromRotationMatrix(_m)};
export function frame(out,d0,p0,d1,p1){basis(_q,d1,p1);basis(_r,d0,p0);return out.copy(_q).multiply(_r.invert())}
// Two-bone reach from s to t (t is moved if it is too far). Returns the middle joint.
const _d=new V,_p=new V;
export function reach(s,t,la,lb,pole,mid){_d.copy(t).sub(s);let L=_d.length();const m=(la+lb)*.995;if(L>m){_d.multiplyScalar(m/L);L=m;t.copy(s).add(_d)}const n=Math.abs(la-lb)*1.03+.01;if(L<n){_d.setLength(n);L=n;t.copy(s).add(_d)}_d.divideScalar(L);const c=(la*la+L*L-lb*lb)/(2*la*L),h=Math.sqrt(Math.max(0,1-c*c));_p.copy(pole).addScaledVector(_d,-pole.dot(_d)).normalize();return mid.copy(s).addScaledVector(_d,la*c).addScaledVector(_p,la*h)}
