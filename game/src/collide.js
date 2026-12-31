// Collision world: boxes turned around Y. Tops are walkable; slope makes a ramp (top goes from y1 at local -z to y1+slope at local +z).
const CELL=8;
export class Colliders{
 constructor(){this.list=[];this.grid=new Map();this.n=0}
 key(x,z){return x*4096+z}
 add(o){const b={y0:0,yaw:0,slope:0,...o};b.c=Math.cos(b.yaw);b.s=Math.sin(b.yaw);const ex=Math.abs(b.c)*b.hx+Math.abs(b.s)*b.hz,ez=Math.abs(b.s)*b.hx+Math.abs(b.c)*b.hz;b.cells=[];
  for(let x=Math.floor((b.x-ex-.6)/CELL);x<=Math.floor((b.x+ex+.6)/CELL);x++)for(let z=Math.floor((b.z-ez-.6)/CELL);z<=Math.floor((b.z+ez+.6)/CELL);z++){const k=this.key(x,z);b.cells.push(k);let a=this.grid.get(k);if(!a)this.grid.set(k,a=[]);a.push(b)}
  this.list.push(b);return b}
 remove(b){for(const k of b.cells){const a=this.grid.get(k),i=a?.indexOf(b)??-1;if(i>=0)a.splice(i,1)}const i=this.list.indexOf(b);if(i>=0)this.list.splice(i,1)}
 near(x,z){return this.grid.get(this.key(Math.floor(x/CELL),Math.floor(z/CELL)))||[]}
 top(b,lz){return b.slope?b.y1+b.slope*Math.min(1,Math.max(0,(lz/b.hz+1)/2)):b.y1}
 // Highest walkable surface under (x,z) that is not above y+step
 ground(x,z,y,step=.5){let g=0;for(const b of this.near(x,z)){const dx=x-b.x,dz=z-b.z,lx=dx*b.c-dz*b.s,lz=dx*b.s+dz*b.c;if(Math.abs(lx)>b.hx||Math.abs(lz)>b.hz)continue;const t=this.top(b,lz);if(t<=y+step&&t>g)g=t}return g}
 // Pushes a standing capsule out of walls; changes p in place, returns true when touched
 push(p,r,h=1.8,step=.5){let hit=false;for(let it=0;it<2;it++)for(const b of this.near(p.x,p.z)){if(p.y+h<b.y0)continue;const dx=p.x-b.x,dz=p.z-b.z;let lx=dx*b.c-dz*b.s,lz=dx*b.s+dz*b.c;const t=this.top(b,Math.max(-b.hz,Math.min(b.hz,lz)));if(p.y+step>=t)continue;
   const qx=Math.max(-b.hx,Math.min(b.hx,lx)),qz=Math.max(-b.hz,Math.min(b.hz,lz));let ox=lx-qx,oz=lz-qz;const d2=ox*ox+oz*oz;if(d2>=r*r)continue;
   if(d2>1e-8){const d=Math.sqrt(d2);lx=qx+ox/d*r;lz=qz+oz/d*r}else{const px=b.hx-Math.abs(lx),pz=b.hz-Math.abs(lz);if(px<pz)lx=Math.sign(lx||1)*(b.hx+r);else lz=Math.sign(lz||1)*(b.hz+r)}
   p.x=b.x+lx*b.c+lz*b.s;p.z=b.z-lx*b.s+lz*b.c;hit=true}return hit}
 // Distance along a ray to the first wall or the ground, or max. d must be unit length.
 ray(o,d,max){let best=max;if(d.y<0)best=Math.min(best,-o.y/d.y);const seen=new Set(),n=Math.ceil(max/(CELL*.5));let last=null;
  for(let i=0;i<=n;i++){const t=Math.min(i*CELL*.5,max);if(t>best+CELL)break;const x=o.x+d.x*t,z=o.z+d.z*t;for(const b of this.near(x,z)){if(seen.has(b))continue;seen.add(b);const r=this.rayBox(b,o,d);if(r>=0&&r<best){best=r;last=b}}}
  this.last=last;return best}
 rayBox(b,o,d){const x=o.x-b.x,z=o.z-b.z,O=[x*b.c-z*b.s,o.y,x*b.s+z*b.c],D=[d.x*b.c-d.z*b.s,d.y,d.x*b.s+d.z*b.c],lo=[-b.hx,b.y0,-b.hz],hi=[b.hx,b.slope?Math.max(b.y1,b.y1+b.slope)-Math.abs(b.slope)/2:b.y1,b.hz];let a=0,e=1e9;
  for(let i=0;i<3;i++){if(Math.abs(D[i])<1e-9){if(O[i]<lo[i]||O[i]>hi[i])return -1;continue}let u=(lo[i]-O[i])/D[i],v=(hi[i]-O[i])/D[i];if(u>v)[u,v]=[v,u];a=Math.max(a,u);e=Math.min(e,v);if(a>e)return -1}return a}
}
