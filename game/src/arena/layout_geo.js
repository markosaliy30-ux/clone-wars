// Mesh builder: every shape goes into plain arrays that share one material (see layout_tex.js), sorted by place and by how close you must be to see it.
import * as T from 'three';import {L,SIZE,SIGN,N,rng} from './layout_tex.js';
const V=T.Vector3,M4=T.Matrix4;
export const hash=(x,z,s=0)=>{let h=(Math.imul(Math.round(x*8)|0,374761393)+Math.imul(Math.round(z*8)|0,668265263)+Math.imul(s|0,2147483647^s*7919))|0;h=Math.imul(h^h>>>13,1274126177);return((h^h>>>16)>>>0)/4294967296};
const cols=new Map;export const lin=c=>{if(Array.isArray(c))return c;let v=cols.get(c);if(!v){const k=new T.Color(c);cols.set(c,v=[k.r,k.g,k.b])}return v};
export const mul=(c,k)=>{c=lin(c);return[c[0]*k,c[1]*k,c[2]*k]};
export class Geo{constructor(){this.p=[];this.n=[];this.u=[];this.c=[];this.i=[]}
 build(){const g=new T.BufferGeometry;g.setAttribute('position',new T.BufferAttribute(new Float32Array(this.p),3));const n=new Int8Array(this.n.length);for(let i=0;i<n.length;i++)n[i]=Math.round(this.n[i]*127);g.setAttribute('normal',new T.BufferAttribute(n,4,true));g.setAttribute('uv',new T.BufferAttribute(new Float32Array(this.u),2));g.setAttribute('color',new T.BufferAttribute(new Uint8Array(this.c),4,true));const k=this.p.length/3;g.setIndex(new T.BufferAttribute(k>65535?new Uint32Array(this.i):new Uint16Array(this.i),1));g.computeBoundingSphere();g.computeBoundingBox();return g}
 get tris(){return this.i.length/3}}
// tiers: 0 always, 1 up to middle distance, 2 near, 3 near and only on High/Ultra; 4 and 5 modelled walls (4 = their insides), 6 the flat painted walls that replace them far away
export class Pen{
 constructor(get){this.get=get;this.m=new M4;this.stack=[];this.ao=true;this.r=rng(1)}
 // Local frame: move, then turn (yaw around y, then rx, rz)
 at(x,y,z,yaw=0,rx=0,rz=0){this.stack.push(this.m.clone());this.m.multiply(new M4().compose(new V(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,yaw,rz,'YXZ')),new V(1,1,1)));return this}
 up(){this.m=this.stack.pop();return this}
 in(x,y,z,yaw,rx,rz,f){this.at(x,y,z,yaw,rx,rz);f();this.up()}
 world(x,y,z){const e=this.m.elements;return[e[0]*x+e[4]*y+e[8]*z+e[12],e[1]*x+e[5]*y+e[9]*z+e[13],e[2]*x+e[6]*y+e[10]*z+e[14]]}
 out(tier){return this.get(tier,this.m.elements[12],this.m.elements[14])}
 // Flat polygon. pts in local space, counter-clockwise seen from the front; idx = triangles; o:{uv:[[u,v]..], n}
 face(tier,pts,layer,tint,idx,uv){const G=this.out(tier);if(!G)return;const a=pts[0],b=pts[1],c=pts[pts.length>3?3:2],e=this.m.elements;let ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=c[0]-a[0],vy=c[1]-a[1],vz=c[2]-a[2],nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,l=Math.hypot(nx,ny,nz)||1;nx/=l;ny/=l;nz/=l;
  const X=Math.abs(nx),Y=Math.abs(ny),Z=Math.abs(nz),S=SIZE[layer],wx=e[0]*nx+e[4]*ny+e[8]*nz,wy=e[1]*nx+e[5]*ny+e[9]*nz,wz=e[2]*nx+e[6]*ny+e[10]*nz,t=lin(tint),s=G.p.length/3,j=.94+.12*hash(a[0]+e[12],a[1]*3+a[2]+e[14],3);
  for(let i=0;i<pts.length;i++){const p=pts[i],w=this.world(p[0],p[1],p[2]);G.p.push(w[0],w[1],w[2]);G.n.push(wx,wy,wz,0);if(uv)G.u.push(uv[i][0],uv[i][1]);else if(Y>=X&&Y>=Z)G.u.push(p[0]/S,p[2]/S);else if(X>Z)G.u.push(p[2]/S,-p[1]/S);else G.u.push(p[0]/S,-p[1]/S);
   const k=(this.ao&&wy<.6?.55+.45*Math.min(1,Math.max(0,w[1])/2.6):1)*(wy<-.5?.6:1)*j;G.c.push(Math.min(255,t[0]*k*255),Math.min(255,t[1]*k*255),Math.min(255,t[2]*k*255),layer)}
  if(idx)for(const q of idx)G.i.push(s+q);else for(let i=2;i<pts.length;i++)G.i.push(s,s+i-1,s+i)}
 quad(tier,a,b,c,d,layer,tint){this.face(tier,[a,b,c,d],layer,tint)}
 // Part of the sign sheet on a rectangle facing +z; glow=lit
 sign(tier,name,x,y,z,w,h,glow=false,tint=null){const[u,v,W,H]=SIGN[name],k=N,a=this.ao;this.ao=false;const t=tint?lin(tint):glow?[1.2,1.2,1.2]:[.8,.8,.8];this.face(tier,[[x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]],L.signs,t,null,[[(u+1)/k,(v+H-1)/k],[(u+W-1)/k,(v+H-1)/k],[(u+W-1)/k,(v+1)/k],[(u+1)/k,(v+1)/k]]);this.ao=a}
 // Box from its bottom centre. o:{skip:'xXyYzZ' faces to leave out (lower case = negative side), jit = crooked corners, top = other layer for the top, ttint, taper}
 box(tier,x,y,z,w,h,d,layer,tint,o={}){const a=w/2,b=d/2,k=o.taper??1,P=[[-a,0,-b],[a,0,-b],[a,0,b],[-a,0,b],[-a*k,h,-b*k],[a*k,h,-b*k],[a*k,h,b*k],[-a*k,h,b*k]].map(p=>[p[0]+x,p[1]+y,p[2]+z]),s=o.skip||'y';if(o.jit)for(const p of P)for(let i=0;i<3;i++)p[i]+=(this.r()-.5)*o.jit;
  if(!s.includes('Z'))this.quad(tier,P[3],P[2],P[6],P[7],layer,tint);if(!s.includes('z'))this.quad(tier,P[1],P[0],P[4],P[5],layer,tint);if(!s.includes('X'))this.quad(tier,P[2],P[1],P[5],P[6],layer,tint);if(!s.includes('x'))this.quad(tier,P[0],P[3],P[7],P[4],layer,tint);if(!s.includes('Y'))this.quad(tier,P[7],P[6],P[5],P[4],o.top??layer,o.ttint??tint);if(!s.includes('y'))this.quad(tier,P[0],P[1],P[2],P[3],layer,tint)}
 // Bar between two points
 bar(tier,a,b,w,layer,tint,n=4){const A=new V(...a),B=new V(...b),d=B.clone().sub(A).normalize(),q=Math.abs(d.y)>.9?new V(1,0,0):new V(0,1,0),s=new V().crossVectors(d,q).normalize(),t=new V().crossVectors(d,s),R=[];for(let i=0;i<n;i++){const g=(i+.5)/n*6.283,x=s.clone().multiplyScalar(Math.cos(g)*w*.6).addScaledVector(t,Math.sin(g)*w*.6);R.push([A.clone().add(x).toArray(),B.clone().add(x).toArray()])}
  for(let i=0;i<n;i++){const j=(i+1)%n;this.quad(tier,R[i][0],R[j][0],R[j][1],R[i][1],layer,tint)}this.face(tier,R.map(r=>r[1]),layer,tint);this.face(tier,R.map(r=>r[0]).reverse(),layer,tint)}
 // Round thing: rings [[radius,y],...] turned around y
 lathe(tier,x,y,z,rings,n,layer,tint,cap=true){for(let k=0;k<rings.length-1;k++){const[r0,y0]=rings[k],[r1,y1]=rings[k+1];for(let i=0;i<n;i++){const a=i/n*6.2832,b=(i+1)/n*6.2832,p=(r,h,g)=>[x+Math.cos(g)*r,y+h,z+Math.sin(g)*r];if(r1<.001)this.face(tier,[p(r0,y0,b),p(r0,y0,a),p(0,y1,a)],layer,tint);else if(r0<.001)this.face(tier,[p(0,y0,a),p(r1,y1,a),p(r1,y1,b)],layer,tint);else this.quad(tier,p(r0,y0,b),p(r0,y0,a),p(r1,y1,a),p(r1,y1,b),layer,tint)}}
  const[r,h]=rings.at(-1);if(cap&&r>.01){const q=[];for(let i=n;i--;)q.push([x+Math.cos(i/n*6.2832)*r,y+h,z+Math.sin(i/n*6.2832)*r]);this.face(tier,q,layer,tint)}}
 // Wheel lying along x
 wheel(tier,x,y,z,r,w,n=10,flat=false){this.at(x,y,z,0,0,Math.PI/2);this.lathe(tier,0,-w/2,0,[[r*.6,0],[r,0],[r,w],[r*.6,w]],n,L.rust,'#2a2826',false);for(const s of[0,1]){const q=[];for(let i=0;i<n;i++){const a=(s?-1:1)*i/n*6.2832;q.push([Math.cos(a)*r*.62,s?w/2-.02:-w/2+.02,Math.sin(a)*r*.62])}this.face(tier,q,L.metal,'#6a6763')}this.up()}
 // Broken lump: a box with moved corners
 rock(tier,x,y,z,s,layer,tint){const r=this.r;this.at(x,y,z,r()*6.28,(r()-.5)*1.2,(r()-.5)*1.2);this.box(tier,0,-s*.35,0,s*(.7+r()*.8),s*(.35+r()*.5),s*(.6+r()*.6),layer,tint,{jit:s*.42,skip:''});this.up()}
 // Sheet of cells in the local xy plane (front = +z, thickness th behind it). keep(i,j) says which cells survived; corners next to a hole are moved, so the edge is ragged.
 sheet(tier,o){const{nx,ny,w,h,th=.25,keep,f=[L.concrete,'#fff'],b=f,e=[L.concrete,'#bbb'],jit=.42,seed=1,x0=0,y0=0,back=true,edge=true,edgeTier=tier}=o,dx=w/nx,dy=h/ny,K=(i,j)=>i>=0&&j>=0&&i<nx&&j<ny&&!!keep(i,j);
  const P=(i,j)=>{let x=x0+i*dx,y=y0+j*dy;const n=K(i,j)+K(i-1,j)+K(i,j-1)+K(i-1,j-1),bx=i===0||i===nx,by=j===0||j===ny;if(n<(bx&&by?1:bx||by?2:4)){if(!bx||n===0)x+=(hash(i,j,seed)-.5)*dx*jit*2;if(!by)y+=(hash(i,j,seed+9)-.5)*dy*jit*2}return[x,y]};
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){if(!K(i,j))continue;const a=P(i,j),c=P(i+1,j),d=P(i+1,j+1),g=P(i,j+1);const z=p=>[p[0],p[1],0],q=p=>[p[0],p[1],-th];this.quad(tier,z(a),z(c),z(d),z(g),f[0],f[1]);if(back)this.quad(o.backTier??tier,q(c),q(a),q(g),q(d),b[0],b[1]);
   if(edge){if(!K(i,j-1))this.quad(edgeTier,q(a),q(c),z(c),z(a),e[0],e[1]);if(!K(i,j+1))this.quad(edgeTier,z(g),z(d),q(d),q(g),e[0],e[1]);if(!K(i-1,j))this.quad(edgeTier,q(a),z(a),z(g),q(g),e[0],e[1]);if(!K(i+1,j))this.quad(edgeTier,z(c),q(c),q(d),z(d),e[0],e[1])}}}
 // Body of a vehicle: cross-sections along z, each {z,w,y0,y1,c (cut corner)}. skin(section,side)=>[layer,tint]; sides 0 bottom 1,3,5,7 corners 2 right 4 top 6 left
 loft(tier,rings,skin){const R=rings.map(({z,w,y0,y1,c=.1,wt})=>{const a=w/2,t=(wt??w)/2;return[[-a+c,y0],[a-c,y0],[a,y0+c],[t,y1-c],[t-c,y1],[-t+c,y1],[-t,y1-c],[-a,y0+c]].map(p=>[p[0],p[1],z])});for(let k=0;k<R.length-1;k++)for(let i=0;i<8;i++){const j=(i+1)%8,s=skin(k,i);if(s)this.quad(tier,R[k+1][i],R[k][i],R[k][j],R[k+1][j],s[0],s[1])}
  for(const[k,fl]of[[0,1],[R.length-1,0]]){const s=skin(fl?-1:R.length-1,8);if(s)this.face(tier,fl?[...R[k]].reverse():R[k],s[0],s[1],[0,1,2,0,2,7,7,2,3,7,3,6,6,3,4,6,4,5].map(q=>q))}}
}
// Joins touching rectangles [u0,u1,y0,y1] so there are fewer collision boxes
export function joinRects(a){const e=(p,q)=>Math.abs(p-q)<.02;let go=true;while(go){go=false;for(let i=0;i<a.length;i++)for(let j=0;j<a.length;j++){if(i===j)continue;const p=a[i],q=a[j];if(e(p[1],q[0])&&e(p[2],q[2])&&e(p[3],q[3])){p[1]=q[1];a.splice(j,1);if(j<i)i--;j=-1;go=true}else if(e(p[3],q[2])&&e(p[0],q[0])&&e(p[1],q[1])){p[3]=q[3];a.splice(j,1);if(j<i)i--;j=-1;go=true}}}return a}
