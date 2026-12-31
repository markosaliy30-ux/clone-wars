// Big single pieces: the broken river bridge, the overpass, scaffolds and the tube station.
import {rng,L} from './layout_tex.js';import {hash} from './layout_geo.js';import {ramp,talus} from './layout_build.js';
const PI=Math.PI,H=PI/2,ST=[L.stone,'#f2e6d0'],GO=[L.gothic,'#efe2c8'],CO=[L.concrete,'#d8d0c4'],RU=[L.rust,'#8a7a6c'],E=[L.debris,'#d6c8b4'];
// Flat road or walkway from (x,z) along yaw. rag = torn end. Local z runs 0..len.
export function deck(X,x,z,yaw,{w,len,y,th=.6,rag=0,layer=L.asphalt,tint='#d8d2c8',seed=3}){const{pen:P}=X,C=X.frame(x,z,yaw),nx=Math.max(3,Math.round(w/1.6)),ny=Math.max(3,Math.round(len/2)),dx=w/nx,dz=len/ny,r=rng(seed),keep=(i,j)=>j>=rag||hash(i,j,seed)<(j+.6)/rag*.8;
 P.at(x,y,z,yaw);P.r=r;P.at(0,0,len,0,-H);P.sheet(0,{nx,ny,w,h:len,x0:-w/2,th,keep,f:[layer,tint],b:CO,e:E,seed,jit:.36});P.up();
 for(const s of[1,-1])P.box(0,s*(w/2-.45),-th-.55,len/2+rag*dz/2,.5,.6,len-rag*dz,...CO,{skip:'Y'});
 if(C){C(0,(len-rag*dz)/2,w/2,(len-rag*dz)/2,y-th,y);for(let j=0;j<rag;j++)for(let i=0;i<nx;i++)if(keep(i,j))C((i+.5)*dx-w/2,len-(j+.5)*dz,dx/2,dz/2,y-th,y)}
 if(rag)for(let i=0;i<w*2.2;i++){const a=-w/2+.3+r()*(w-.6),b=len-rag*dz*r(),l=.8+r()*1.4;P.bar(1,[a,-.3,b],[a+(r()-.5)*.6,-.35-r()*.3,b+l],.05,...RU,3);P.bar(2,[a,-.35,b+l],[a+(r()-.5),-1-r()*.8,b+l*1.25],.05,...RU,3)}P.up()}
// Low concrete wall along a road edge, pieces knocked out
function rail(X,x,z,yaw,len,y,seed,h=.95){const{pen:P}=X,C=X.frame(x,z,yaw),n=Math.round(len/2.4),d=len/n;P.at(x,y,z,yaw);for(let i=0;i<n;i++){const k=hash(i,1,seed);if(k<.2)continue;const q=k<.36?h*.5:h;P.r=rng(seed*50+i);P.box(0,0,0,(i+.5)*d,.3,q,d-.06,...CO,{skip:'y',taper:q<h?1:1,jit:q<h?.18:0});C?.(0,(i+.5)*d,.15,d/2-.03,y,y+q)}P.up()}
export function stairs(X,x,z,yaw,w,len,y0,y1,{layer=L.paving,tint='#d6cdbf',base=0}={}){const{pen:P}=X,C=X.frame(x,z,yaw),rise=y1-y0,n=Math.round(Math.abs(rise)/.3),s=Math.ceil(Math.abs(rise)/.9);for(let i=0;i<s;i++)C?.(0,(i+.5)*len/s,w/2,len/s/2,base,y0+rise*i/s,0,rise/s);
 P.at(x,0,z,yaw);for(let i=0;i<n;i++){const a=i*len/n,b=(i+1)*len/n,t=y0+rise*(i+(rise>0?1:0))/n,lo=y0+rise*(i+(rise>0?0:1))/n;P.quad(0,[-w/2,t,b],[w/2,t,b],[w/2,t,a],[-w/2,t,a],layer,tint);const f=rise>0?a:b;P.quad(0,[-w/2,lo,f],[w/2,lo,f],[w/2,t,f],[-w/2,t,f],L.stone,'#a89e8e')}
 for(const q of[1,-1])P.quad(0,[q*w/2,base,0],[q*w/2,base,len],[q*w/2,y1,len],[q*w/2,y0,0],...ST);P.up()}
// Gothic bridge tower: two legs, pointed arch over the road, corner turrets
function bridgeTower(X,z,broken){const{pen:P}=X,C=X.frame(0,z,0),W=6.2,D=3.5,seed=broken?61:60,r=rng(seed),gone=(s,u,y)=>broken&&(y>19.5+u*3*(s%2?1:-1)+(hash(u*4,y,s)-.5)*3||s===0&&Math.hypot(u*5-1.5,(y-15)*.8)<1.9);P.at(0,0,z);P.r=r;
 // stone pier in the water
 P.box(0,0,-.4,0,14.6,4.8,9.6,...ST,{skip:'y',taper:.95});P.box(1,0,4.4,0,14.4,.35,9.4,L.stone,'#fff4e0',{skip:'y'});C?.(0,0,7.1,4.7,0,4.6);
 for(const s of[1,-1]){P.box(0,s*4.85,4.4,0,2.7,7.8,D*2,...GO,{skip:'yY'});C?.(s*4.85,0,1.35,D,0,12)}
 for(let s=0;s<4;s++){const[len,off]=s%2?[D*2,W]:[W*2,D],nx=s%2?3:6;P.at(0,0,0,s*H);
  P.at(0,12,off);P.sheet(0,{nx,ny:6,w:len,h:13,x0:-len/2,th:.7,keep:(i,j)=>!gone(s,(i+.5)/nx*2-1,12+(j+.5)*13/6),f:GO,b:[L.brick,'#9a8f86'],e:E,backTier:5,edgeTier:5,seed:seed+s});P.up();
  for(const y of[11.9,16.2,20.4,24.6])if(!broken||y<17)P.box(0,0,y,off+.08,len+.4,.42,.4,...ST,{skip:'z'});
  for(const y of[12.8,17,21.2])for(const u of s%2?[0]:[-3,0,3]){if(gone(s,u/len*2,y+1)||gone(s,u/len*2+.2,y+2)||broken&&y>16)continue;P.face(0,[[u-.5,y,off+.04],[u+.5,y,off+.04],[u+.5,y+1.9,off+.04],[u,y+2.7,off+.04],[u-.5,y+1.9,off+.04]],L.glass,'#23262a');for(const k of[-.62,.62])P.box(1,u+k,y-.1,off+.1,.18,2.2,.22,...ST,{skip:'yz'})}
  if(!(s%2)){const n=10,ar=u=>8.4+3.1*Math.pow(1-Math.abs(u)/3.5,.62);for(let i=0;i<n;i++){const a=-3.5+7*i/n,b=a+7/n;P.quad(0,[a,ar(a),D],[b,ar(b),D],[b,12,D],[a,12,D],...ST);P.quad(0,[a,ar(a),D],[a,ar(a),-D],[b,ar(b),-D],[b,ar(b),D],L.stone,'#9d9280')}}P.up()}
 C?.(0,0,W,D,12,broken?17:25);P.box(0,0,12,0,W*2-1,.3,D*2-1,...CO,{skip:''});
 for(const[a,b,k]of[[1,1,0],[-1,1,1],[-1,-1,2],[1,-1,3]]){const h=broken?[14.6,19.5,22,16.5][k]:k===1?24:27;P.lathe(0,a*W,4.4,b*D,[[1.15,0],[1.15,h-4.4]],8,...ST);for(const y of[12,16.3,20.5])if(y<h-1)P.lathe(1,a*W,y,b*D,[[1.18,0],[1.38,.12],[1.38,.42],[1.18,.5]],8,L.stone,'#fff4e0',false);C?.(a*W,b*D,1,1,0,h);
  if(!broken&&k!==1){P.lathe(0,a*W,h,b*D,[[1.5,0],[1.3,.5],[.6,3.2],[0,6]],8,L.slate,'#d6d2c4');for(let q=0;q<4;q++)P.box(1,a*W+Math.cos(q*H+.4)*1.2,h,b*D+Math.sin(q*H+.4)*1.2,.35,1,.35,...ST,{skip:'y'})}else for(let q=0;q<7;q++)P.rock(q%2,a*W+(r()-.5)*1.7,h+r()*.3,b*D+(r()-.5)*1.7,.5+r()*.6,...ST)}
 if(!broken){P.at(0,25,0);const g=(u,v,k)=>[u*(W-.4)*(1-k*.62),k*6.6,v*(D-.3)*(1-k*.8)];for(const[a,b]of[[[-1,1],[1,1]],[[1,1],[1,-1]],[[1,-1],[-1,-1]],[[-1,-1],[-1,1]]])for(let i=0;i<4;i++)for(let j=0;j<3;j++){if(hash(i,j,a[0]*3+a[1]*7+40)<(j===2?.45:.12))continue;const l=q=>[a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q],p=l(i/4),q=l((i+1)/4);P.quad(0,g(...p,j/3),g(...q,j/3),g(...q,(j+1)/3),g(...p,(j+1)/3),L.slate,'#d6d2c4')}for(const a of[-1,1])for(const b of[-1,1])P.bar(0,g(a,b,0),g(a,b,1),.25,...RU);P.bar(0,g(-1,0,1),g(1,0,1),.25,...RU);P.up()}
 P.up()}
export function bridge(X){const{pen:P}=X;ramp(X,0,-54,PI,7,16,.02,5.6,{seed:21,layer:L.asphalt,tint:'#d8d2c8'});deck(X,0,-69.8,PI,{w:7,len:23.8,y:5.6,seed:22});
 for(const s of[1,-1]){rail(X,s*3.35,-70,PI,16.3,5.6,s+30);for(const z of[-71,-81.6]){P.at(s*2.6,0,z);P.box(0,0,0,0,1,4.5,1,...CO,{skip:'y'});P.up();X.frame(s*2.6,z,0)?.(0,0,.5,.5,0,5)}}
 for(const z of[-71,-81.6]){P.at(0,4.2,z);P.box(0,0,0,0,7,.8,1.2,...CO,{skip:''});P.up()}
 bridgeTower(X,-90,false);bridgeTower(X,-114.8,true);
 // the middle span broke in two and hangs into the river
 ramp(X,0,-102.2,0,6.6,8.8,.02,5.6,{seed:23,layer:L.asphalt,tint:'#cfc8bd'});ramp(X,0,-102.9,PI,6.6,8.5,.02,5.6,{seed:24,layer:L.asphalt,tint:'#cfc8bd'});deck(X,0,-111.2,PI,{w:6.8,len:8,y:5.6,seed:25});
 // chains and hangers
 for(const s of[1,-1]){const f=t=>[s*(5.4-t*1.9),24-t*17+Math.sin(t*PI)*-3.4,-86.6+t*17];for(let i=0;i<8;i++){P.bar(0,f(i/8),f((i+1)/8),.26,L.metal,'#4d6a72');if(i>1){const p=f(i/8);P.bar(0,p,[p[0],6,p[2]],.07,L.metal,'#4d6a72',3)}}let p=[s*5.2,23.5,-93.6];for(const q of[[s*5,17,-96],[s*4.7,10,-97],[s*4.6,4,-98.4],[s*4.3,.2,-101]]){P.bar(0,p,q,.26,L.metal,'#4d6a72');p=q}}
 // stub of the high walkway
 for(const s of[1,-1])for(const[y,a]of[[18.4,3.8],[21,2.6]]){P.bar(0,[s*2.6,y,-93.4],[s*2.6,y-.3,-93.4-a-1],.34,L.metal,'#4d6a72')}for(let i=0;i<3;i++)for(const s of[1,-1])P.bar(1,[s*2.6,18.4,-93.6-i*1.3],[s*2.6,21,-94.9-i*1.3],.14,L.metal,'#4d6a72');P.at(0,18.3,-95.3);P.box(0,0,0,0,5,.16,3.6,L.planks,'#a89a88',{skip:'',jit:.3});P.up()}
export function overpass(X){const{pen:P}=X,z=-5.5,y=6.6;ramp(X,-72,z,H,6.8,14.1,.02,y,{seed:31,layer:L.asphalt,tint:'#d8d2c8'});deck(X,-58,z,H,{w:7,len:24.4,y,th:.7,rag:2,seed:32});for(const s of[1,-1])rail(X,-58,z+s*3.3,H,19.6,y,s+40);
 for(const x of[-39.5,-47,-54.5]){P.at(x,0,z);P.lathe(0,0,0,0,[[.75,0],[.62,.5],[.62,4.6],[.95,5.2]],10,...CO);P.box(0,0,5.1,0,1.5,.85,6.4,...CO,{skip:'Y'});P.up();X.frame(x,z,0)?.(0,0,.6,.6,0,5.4)}
 for(let i=0;i<7;i++){P.at(-57+i*3.1,y+.02,z);P.quad(1,[-.9,0,.08],[.9,0,.08],[.9,0,-.08],[-.9,0,-.08],L.paint,'#efe9da');P.up()}
 // slab dangling from the torn end
 P.at(-33.6,5.9,-7.2,H,1.25,.1);P.sheet(0,{nx:3,ny:3,w:3,h:3.4,x0:-1.5,y0:0,th:.5,keep:(i,j)=>!(i===0&&j===2),f:[L.asphalt,'#cfc8bd'],b:CO,e:E,seed:35});P.up();
 // lamp and a road sign that still stands
 P.at(-50,y,-8.6);P.lathe(0,0,0,0,[[.12,0],[.08,1],[.06,5.4]],6,L.metal,'#5a5d5e');P.bar(0,[0,5.3,0],[0,5.7,1.7],.09,L.metal,'#5a5d5e');P.box(0,0,5.55,1.9,.34,.14,.7,L.metal,'#5a5d5e',{skip:''});P.up();P.at(-43.6,y,-8.5,H);P.sign(1,'street',0,1.6,.06,2.2,.46);P.box(0,0,1.36,0,2.3,.5,.08,L.metal,'#2a2c2c',{skip:''});for(const s of[-.9,.9])P.box(0,s,0,0,.08,1.4,.08,L.metal,'#2a2c2c');P.up()}
// Steel scaffold with plank decks. Local -x is the open side, ramps run at the back (+x). levels of 3.6 m
export function scaffold(X,x,z,yaw,levels,seed=1){const{pen:P}=X,C=X.frame(x,z,yaw),R=[L.metal,'#8d9294'],B=[L.planks,'#e0cdb0'],h=3.6,r=rng(seed);P.at(x,0,z,yaw);P.r=r;const top=levels*h+1.1;
 for(const a of[-1.9,0,1.9])for(const b of[-5,-1.7,1.7,5]){if(!a&&Math.abs(b)<2)continue;P.bar(0,[a,0,b],[a+(r()-.5)*.1,top+(r()-.3)*.8,b],.075,...R);C?.(a,b,.05,.05,0,top)}
 for(let k=1;k<=levels;k++){const y=k*h;const slab=(x0,x1,z0,z1)=>{const n=Math.max(1,Math.round((z1-z0)/2.5));for(let i=0;i<n;i++){const a=z0+(z1-z0)*i/n;P.box(0,(x0+x1)/2,y-.12+(r()-.5)*.02,a+(z1-z0)/n/2,x1-x0,.12,(z1-z0)/n-.05,...B,{skip:'',jit:.05})}C?.((x0+x1)/2,(z0+z1)/2,(x1-x0)/2,(z1-z0)/2,y-.14,y)};slab(-1.95,.05,-5.1,5.1);slab(.05,1.95,3.4,5.1);slab(.05,1.95,-5.1,-3.4);
  for(const a of[-1.9,1.9])for(const q of[.55,1.05])P.bar(q>1?0:1,[a,y+q,-5.2],[a,y+q,5.2],.06,...R,3);for(const b of[-5,5])P.bar(0,[-2,y+1.05,b],[2,y+1.05,b],.06,...R,3);P.bar(1,[-1.95,y-h+.2,-5],[-1.95,y-.2,-1.7],.06,...R,3);P.bar(1,[-1.95,y-.2,5],[-1.95,y-h+.2,1.7],.06,...R,3);
  // plank ramp with boarded sides, solid below
  const y0=y-h;for(let i=0;i<4;i++)C?.(1,-3.4+(i+.5)*1.7,.9,.85,y0,y0+h*i/4,0,h/4);P.quad(0,[1.9,y0+.01,-3.4],[.1,y0+.01,-3.4],[.1,y,3.4],[1.9,y,3.4],...B);for(let i=1;i<14;i++){const v=-3.4+i*6.8/14;P.box(1,1,y0+h*i/14,v,1.8,.05,.07,L.planks,'#a08a6c',{skip:'y'})}for(const a of[.1,1.9])P.face(0,[[a,y0,-3.4],[a,y0,3.4],[a,y,3.4]],L.boards,'#d8c6a8');P.quad(0,[.1,y0,3.4],[1.9,y0,3.4],[1.9,y,3.4],[.1,y,3.4],L.boards,'#d8c6a8')}
 // torn tarpaulin
 for(const[b,k]of[[-5.1,0],[1.8,1]])if(k<levels){const y=k*h+h;P.at(-2.02,0,b,-H);for(let i=0;i<3;i++){const u=i*1.05,l=[2.6,1.5,2.9][i],m=[1.5,2.9,1.9][i];P.quad(0,[u,y+.9-l,.05*i],[u+1.05,y+.9-m,.12],[u+1.05,y+.9,0],[u,y+.9,0],L.plaster,'#5f7f86')}P.up()}
 for(let k=0;k<5;k++)P.rock(2,(r()-.5)*3,levels*h+.08,(r()-.5)*8,.25,L.brick,'#cfc6b8');P.up()}
// ASHGATE STATION: raised stone terrace, stairs up from the square, stairwell down into the ticket hall, way out to the avenue
export function station(X){const{pen:P}=X,C=X.frame(0,0,0),T=4.3,x0=-23.7,x1=-9.9,z0=38.2,z1=54,PV=[L.paving,'#e4dccd'],TI=[L.paving,'#c9d2c4'];
 const top=(a,b,c,d)=>{P.at((a+b)/2,0,(c+d)/2);P.quad(0,[-(b-a)/2,T,(d-c)/2],[(b-a)/2,T,(d-c)/2],[(b-a)/2,T,-(d-c)/2],[-(b-a)/2,T,-(d-c)/2],...PV);P.up()},solid=(a,b,c,d,y0=0,y1=T)=>C?.((a+b)/2,(c+d)/2,(b-a)/2,(d-c)/2,y0,y1);
 // solid parts of the terrace, then the slab over the hall
 for(const b of[[-19.5,x1,z0,44.5],[x0,-19.5,z0,42],[x0,-22.9,42,52],[x0,x1,52,z1]]){top(...b);solid(...b)}top(-19.7,x1,44.5,52);solid(-19.7,x1,44.5,52,3.85,T);top(-22.9,-19.7,50.4,52);solid(-22.9,-19.7,50.4,52,3.85,T);
 solid(-19.7,-19.4,42,49.4);solid(-10.3,x1,44.5,45.4);solid(-10.3,x1,50.6,52);
 // outer walls: rusticated stone with blind arches
 P.at(0,0,0);const wall=(a,b,yaw,off)=>{const len=b-a;P.at(0,0,0);P.up();P.at(...off,yaw);P.quad(0,[0,0,0],[len,0,0],[len,T,0],[0,T,0],...ST);P.box(0,len/2,T-.05,.05,len+.3,.35,.5,L.stone,'#fff4e0',{skip:'y'});P.box(1,len/2,0,.1,len+.2,.5,.25,L.stone,'#c8bda9',{skip:'yz'});for(let u=1.6;u<len-1;u+=2.8){const p=[];for(let i=0;i<=6;i++){const g=i/6*PI;p.push([u+Math.cos(g)*.8,2.3+Math.sin(g)*.8,.03])}P.face(0,[[u-.8,.5,.03],[u+.8,.5,.03],...p],L.boards,'#8f8372');P.box(1,u,3.05,.08,.35,.5,.2,...ST,{skip:'z'})}P.up()};
 wall(0,x1-x0,PI,[x1,0,z0]);wall(0,x1-x0,0,[x0,0,z1]);wall(0,z1-z0,-H,[x0,0,z0]);wall(0,z1-52+1.4,H,[x1,0,z1]);wall(0,45.4-z0,H,[x1,0,45.4]);P.up();
 // way out to the avenue: 5 m wide, sign above
 P.at(x1,0,48,H);P.quad(0,[-2.6,3.75,0],[2.6,3.75,0],[2.6,T,0],[-2.6,T,0],...ST);P.box(0,0,3.7,.12,5.6,.75,.3,L.metal,'#16305e',{skip:'z'});P.sign(0,'station',0,4.08,.28,5.3,.7,true);for(const s of[1,-1]){P.quad(0,[s*2.6,0,0],[s*2.6,0,-.4],[s*2.6,3.8,-.4],[s*2.6,3.8,0],...ST)}P.up();
 // ticket hall
 const hx0=-22.9,hx1=-10.3;P.ao=false;const D=.62,t=c=>[c[0],'#7f877c'];P.at(0,0,0);P.quad(0,[hx0,.15,52],[hx1+.4,.15,52],[hx1+.4,.15,44.5],[hx0,.15,44.5],L.paving,'#8d877b');P.quad(0,[-19.6,3.85,44.5],[hx1,3.85,44.5],[hx1,3.85,52],[-19.6,3.85,52],L.concrete,'#77716a');P.quad(0,[hx0,3.85,50.4],[-19.6,3.85,50.4],[-19.6,3.85,52],[hx0,3.85,52],L.concrete,'#6a655e');P.quad(0,[hx0,3.85,50.4],[hx0,T,50.4],[-19.7,T,50.4],[-19.7,3.85,50.4],...ST);
 P.quad(0,[hx1,0,52],[hx0,0,52],[hx0,3.85,52],[hx1,3.85,52],...t(TI));P.quad(0,[-19.4,0,44.5],[hx1,0,44.5],[hx1,3.85,44.5],[-19.4,3.85,44.5],...t(TI));P.quad(0,[-19.4,0,49.4],[-19.4,0,44.5],[-19.4,3.85,44.5],[-19.4,3.85,49.4],...t(TI));P.quad(0,[-19.4,0,49.4],[-19.4,3.85,49.4],[-19.7,3.85,49.4],[-19.7,0,49.4],...t(TI));P.quad(0,[-19.7,0,42],[-19.7,0,49.4],[-19.7,T,49.4],[-19.7,T,42],...TI);P.quad(0,[hx0,0,52],[hx0,0,42],[hx0,T,42],[hx0,T,52],...TI);P.quad(0,[hx1,0,44.5],[hx1,0,45.4],[hx1,3.85,45.4],[hx1,3.85,44.5],...t(TI));P.quad(0,[hx1,0,50.6],[hx1,0,52],[hx1,3.85,52],[hx1,3.85,50.6],...t(TI));P.ao=true;
 // blocked tunnel mouth, posters, lamps, ticket gates
 P.at(-15.2,0,51.95,PI);const a=[];for(let i=0;i<=8;i++){const g=i/8*PI;a.push([Math.cos(g)*1.9,1.5+Math.sin(g)*1.9,.03])}P.face(0,[[-1.9,0,.03],[1.9,0,.03],...a],L.glass,'#0d0c0c');P.sign(1,'station',0,3.62,.05,2.6,.34,true);P.up();talus(X,-15.2,51.95,PI,3.9,1.7,1.5,{seed:71});
 P.at(-16.5,1.9,44.53);P.sign(1,'posters',0,0,0,4.6,2.1);P.up();P.at(-22.87,2.6,46.5,H);P.sign(1,'posters',0,.6,0,3.4,1.5);P.up();for(const x of[-17.4,-13]){P.at(x,3.6,48);P.box(0,0,0,0,.3,.14,1.8,L.metal,'#6a6a66',{skip:''});P.ao=false;P.at(0,-.01,0,0,H);P.sign(0,'lamp',0,0,0,.24,1.7,true);P.up();P.ao=true;P.up()}
 for(const z of[45.6,47.1,48.6]){P.at(-14.4,.14,z);P.box(0,0,0,0,1.3,1,.28,L.metal,'#8f9698');P.box(1,.2,.5,.32,.06,.36,.45,L.metal,'#b3261f',{skip:''});P.up();solid(-15.05,-13.75,z-.14,z+.14,0,1.14)}for(const[x,z]of[[-18.2,49.8],[-11.6,46]]){P.at(x,0,z);P.lathe(0,0,.1,0,[[.42,0],[.32,.4],[.3,3.3],[.45,3.75]],10,...ST);P.up();solid(x-.3,x+.3,z-.3,z+.3,0,3.85)}P.up();
 // stairs: down into the hall and up from the square
 stairs(X,-21.3,50.3,PI,3.2,8.3,.14,T,{tint:'#c4bcae'});stairs(X,-14.6,31.6,0,4.6,6.7,.0,T);for(const s of[1,-1]){P.at(-14.6+s*2.5,0,31.4);P.box(0,0,0,0,.6,1.2,.6,...ST);P.lathe(0,0,1.2,0,[[.3,0],[.34,.3],[0,.6]],8,...ST);P.bar(0,[0,1.4,.2],[0,5.4,6.7],.1,L.metal,'#2b3532');P.up();X.frame(-14.6+s*2.5,31.4,0)?.(0,0,.3,.3,0,1.3)}
 // entrance frame with the name, broken glass roof ribs
 P.at(-21.3,T,41.7,PI);for(const s of[1,-1]){P.box(0,s*1.85,0,0,.35,3.1,.35,L.metal,'#1d3a5c');C?.(-21.3+s*1.85,41.7,.18,.18,T,T+3.1)}P.box(0,0,2.55,0,4.3,.85,.26,L.metal,'#16305e',{skip:''});P.sign(0,'station',0,2.97,.2,4.1,.72,true);P.up();P.at(-21.3,T+2.97,41.92);P.sign(0,'station',0,0,0,4.1,.72);P.up();
 for(let i=0;i<5;i++){const z=43+i*1.8;let p=[-23.1,T,z];for(let k=1;k<=(i===3?3:6);k++){const g=PI-k/6*PI,q=[-21.3+Math.cos(g)*1.8,T+1.3+Math.sin(g)*1.5,z];P.bar(0,p,q,.09,L.metal,'#1d3a5c');p=q}if(i!==3)P.bar(0,p,[-19.5,T,z],.09,L.metal,'#1d3a5c');if(i<4&&i!==2)P.quad(1,[-22.6,T+2.36,z],[-22.6,T+2.36,z+1.8],[-21.4,T+2.8,z+1.8],[-21.4,T+2.8,z],L.glass,'#aac0c4')}
 for(const[a,b]of[[42.2,50.2]])for(const x of[-19.55]){P.bar(0,[x,T+1,a],[x,T+1,b],.08,L.metal,'#1d3a5c');for(let z=a;z<=b;z+=1.33)P.bar(1,[x,T,z],[x,T+1,z],.07,L.metal,'#1d3a5c',3)}
 // parapet, sign on the front, bits on top
 rail(X,-23.4,z0+.3,0,15,T,51);rail(X,x1-.25,z0+.3,0,15.2,T,52);P.at((x0+x1)/2-4.3,3.15,z0-.02,PI);P.box(0,0,-.42,0,4.7,.84,.12,L.metal,'#16305e',{skip:'z'});P.sign(0,'station',0,0,.13,4.5,.76,true);P.up()}
