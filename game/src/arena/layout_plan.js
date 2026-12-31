// The map: what stands where. x = east, z = south; the fighters start in the south and look north (-z). Streets: two wide avenues cross at the square, lanes at 38..45, ring road at 72..80, river north of -84.
import {rng,L} from './layout_tex.js';import {building,skeleton,ramp,talus,pile,clockTower,LEAN} from './layout_build.js';import {hash} from './layout_geo.js';import {bridge,overpass,scaffold,station} from './layout_big.js';
const PI=Math.PI,H=PI/2;
export const RIVER=-84,BOUNDS=120;
// Buildings Jemimah can rip out. base = drawn at the origin, moved into place.
export const TOWERS=[
 {id:'clock',pos:[-24,0,-47],w:13,h:62,d:13,build(X){const P=X.pen;P.at(-24,-.3,-47,0,LEAN[0],LEAN[1]);clockTower(P);P.up();const C=X.frame(-24,-47,0);for(let y=0;y<62;y+=5){const k=y+2.5,h=y<37?5.35:y<51?6.4:y<57?4.4:1.4;C&&C(-Math.sin(LEAN[1])*k,Math.sin(LEAN[0])*k,h,h,y,y+5)}C&&C(0,0,6.5,6.5,0,2.4)}},
 {id:'t1',pos:[26,0,-46.5],w:21,h:24,d:13,build(X){building(X,26,-46.5,0,{w:21,d:13,floors:5,style:'stone',seed:12,shop:'books',ruin:{dir:2.3,from:-.35,to:1.25}})}},
 {id:'t2',pos:[46,0,24],w:13,h:19,d:18,build(X){building(X,46,24,-H,{w:18,d:13,floors:4,style:'office',seed:31,ruin:{dir:1.1,from:-.3,to:1.2}})}},
 {id:'t3',pos:[24,0,46],w:20,h:17,d:12,build(X){building(X,24,46,PI,{w:20,d:12,floors:4,style:'brick',seed:44,shop:'pub',ruin:{dir:.5,from:-.2,to:1.1}})}}];
// [x,z,yaw,width,depth,floors,style,seed,ruin{dir,from,to},extra]
const S='stock',R='brick',T='stone',O='office',row=(x,z,yaw,n,w,d,fl,st,seed,ru,ex=[])=>Array.from({length:n},(_,i)=>{const k=(i-(n-1)/2)*w;return[x+Math.cos(yaw)*k,z-Math.sin(yaw)*k,yaw,w,d,fl[i%fl.length],st,seed+i,ru[i%ru.length],{blank:[0,i<n-1?1:0,0,i>0?1:0],...ex[i]}]});
const A={dir:H,from:-.5,to:.9},Bk={dir:H,from:.1,to:1},Lf={dir:PI,from:-.2,to:1},Rt={dir:0,from:-.2,to:1},Ok={dir:.6,from:1.2,to:1.5},Mid={dir:1.9,from:-.1,to:1.2},Low={dir:2.6,from:-1.4,to:.6};
export const HOUSES=[
 // north side of the square, facing it, then the river road
 ...row(24,-65.5,PI,2,14,12,[5,4],T,70,[Mid,Rt]),[-25,-66,PI,26,10,3,T,75,{dir:0,from:-.4,to:.9},{look:{bay:2.6,win:[1.2,2.9,.6]}}],
 // west side
 ...row(-45,-24,H,4,7,12,[3,3,3,4],S,20,[A,Ok,Bk,Lf],[{shop:'bakery'},{},{shop:'chips'},{}]),...row(-65,-24,-H,2,14,13,[4,5],T,26,[Mid,A]),...row(-66,24,-H,2,14,12,[4,3],R,28,[Lf,Mid]),
 // east side
 ...row(45,-24,-H,2,14,13,[5,3],T,36,[A,Low]),...row(65.5,-24,H,4,7,12,[3,4,3,3],R,40,[Bk,A,Ok,Rt]),...row(65.5,24,H,2,14,13,[5,4],O,46,[Mid,A]),
 // south side
 ...row(-31,45.5,PI,2,7,12,[4,3],S,50,[A,Mid],[{shop:'bakery'},{}]),...row(-24,65.5,0,2,14,12,[4,4],T,56,[Lf,Mid]),...row(24,65.5,0,4,7,12,[3,3,4,3],R,58,[Bk,Ok,A,Mid]),
 // corner blocks, back to back
 ...[[1,-1],[-1,-1],[1,1],[-1,1]].flatMap(([a,b],q)=>[...row(a*58.5,b*51.8,b>0?PI:0,2,13.5,13.5,[4,5],[T,R,O,S][q],80+q*10,[A,Mid]),...row(a*58.5,b*65.3,b>0?0:PI,2,13.5,13.3,[5,3],[O,S,R,T][q],84+q*10,[Mid,Rt])])];
// outer ring behind the ring road
const OUT=[];{let s=200;const st=[R,T,S,O,R,S,T];for(const[side,yaw]of[[1,-H],[-1,H]])for(let z=-73;z<92;z+=15.2){if(Math.abs(z)<15)continue;OUT.push([side*87.5,z,yaw,15,13.5,2+(hash(z,side,3)*4|0),st[++s%7],s,[A,Mid,Lf,Bk,Low][s%5],{far:1}])}for(let x=-73;x<74;x+=15.2){if(Math.abs(x)<15)continue;OUT.push([x,87.5,PI,15,13.5,2+(hash(x,7,3)*4|0),st[++s%7],s,[A,Mid,Rt,Bk,Low][s%5],{far:1}])}
 for(const[x,z,y,w]of[[113,0,-H,26],[-113,0,H,26],[0,113,PI,26]])OUT.push([x,z,y,w,13,4,O,++s,A,{far:1}])}
// street furniture: [kind,x,z,yaw,{y,rx,rz,tint}]
export const PROPS=[
 ['bus',-14.5,-21,1.05],['bus',19.5,-27,2.2,{side:1}],['bus',57,2.2,-H+.1,{tint:'#e8d8c8'}],['bus',-3.6,70,.12],
 ['cab',9,31,2.0],['cab',-28.5,-13,.35],['cab',30,6.5,-.5],['cab',6.2,-50,2.9],['cab',-41.6,48,.1],['cab',-55,6.4,1.4],['cab',75,-31,.2],
 ['car',-30.5,14,-.25,{tint:'#5f86a8'}],['car',25,-9,2.5,{tint:'#b7b0a2'}],['car',-5,-39,.5,{tint:'#7a8f62'}],['car',31.6,-11,.3,{tint:'#a35a3a'}],['car',-52,3.6,1.5,{tint:'#c9b14e'}],['car',4,56,-.1,{tint:'#4d5f80'}],['car',-75.5,33,.1,{tint:'#9a9a98'}],['car',41.6,56,3.0,{tint:'#8a3030'}],['car',22,76,1.6,{tint:'#d8d2c4'}],
 ['burnt',-11,-31,1.9],['burnt',28,14,.3],['burnt',-34,-31,2.4],['burnt',50,-4,1.2],['burnt',-7.4,-66,.1],['burnt',-49,-6.2,1.8,{y:6.6}],['burnt',-57,41.8,1.45],['burnt',76,18,3.0],['burnt',-23,33.6,1.75],['burnt',5,92,.4],
 ['slab',-9,-15,.4],['slab',12,-19,1.2],['slab',-22,3,2.1],['slab',21,1,.7],['slab',-31,30,1],['slab',3,-31,2.7],['slab',60,-5,.4],['slab',-41.5,-55,.3],
 ['wallChunk',-19,-29,.7],['wallChunk',31,-20,2],['wallChunk',31.5,27,.4],['wallChunk',-6,45,1.1],['wallChunk',-48,-3.5,.2],['wallChunk',41.5,-52,1.7],
 ['boulder',-13,-6,0],['boulder',15,-13,1],['boulder',-25,-23,2],['boulder',26,22,3],['boulder',-17,17,4],['boulder',7,-58,5],['boulder',-74,-20,2],
 ['phone',-34.5,20,H],['phone',-34.5,21.3,H],['phone',35.3,-13,-H],['phone',13,34.8,PI],['phone',-11.8,-57,H],['phone',11.8,60,-H],['phone',54,-11.2,0],
 ['post',-35,-11.5,H],['post',34.9,34,-2],['post',12,-36.4,0],['post',-60,11.3,PI],
 ['lamp',-26,-26,.4],['lamp',26,-26,.8],['lamp',27,26,.2],['lampBent',-26.5,25.5,2.5],['lamp',-11.5,41,0],['lampBent',11.7,-61,2],['lamp',-11.7,60,0],['lamp',55,11.4,H],['lamp',-55,-11.4,H],['lampBent',62,-11.4,-1],['lamp',11.6,70,0],
 ['lights',11.6,36.2,.2],['lights',-11.6,-36.4,PI],['lights',36.4,11.6,-H],['lights',-36.4,-11.6,H],
 ['barrier',-8,36,.1],['barrier',-5.2,36.3,-.15],['barrier',7,-36.5,.2],['barrier',36.5,-6,1.5],['barrier',36.4,-3,1.7],['barrier',-36.6,5,1.55],['barrier',18,10,.8],['barrier',-14,-14,2.2],
 ['crate',19.2,31.4,.2],['crate',20.4,31.6,.5],['crate',19.8,31.5,.3,{y:.92}],['crate',24.6,28.6,.9],['crate',-32,33.7,.3],['crate',-33.2,33.6,.7],['crate',-17,43.6,.2,{y:3.9}],['bench',-12,42.5,-1.57,{y:3.9}],['barrier',-40.5,-5.6,1.5,{y:6.6}],['crate',36.2,-27.6,.3,{y:10.8}],['crate',34.8,18,.1],['crate',34.8,19.2,.3],['crate',-52,-10.9,.2],
 ['sandbags',21.9,19.4,-H],['sandbags',21.8,22.2,-H+.1],['sandbags',15,31.8,PI],['sandbags',-28,9,1.2],['sandbags',7,-24,.2],
 ['bench',-18.5,22.5,2.4],['bench',22,-17,-.8],['bench',-22,-16,.8],['bench',11.9,48,-H],['bin',-20.4,20.8,0],['bin',12.2,50,0],['bin',35,8.8,0],
 ['nameplate',11.4,33.6,PI-.2],['nameplate',-34.2,-34.2,.8],['noentry',-10.6,-37.5,.1],['noentry',11,38.6,PI],
 ...[[-9.5,33.5],[-11.5,33.8],[33.5,-9.5],[33.6,-11.4],[-33.6,9.4],[-33.7,11.4],[9.6,-33.7]].map(([x,z])=>['bollard',x,z,0])];
export const SPAWNS=[0,1,2,3,4,5,6,7].map(i=>[(i%4-1.5)*2.1,0,i>3?29:26.4]);
export const ENEMIES=[[13.5,0,24.8],[16.5,0,26.6],[18.6,0,24],[18.8,0,20.4]].map(at=>({type:'dummy',at})).concat({type:'giant',at:[0,0,-5]},[[57,0,-3.4],[62,0,5.6],[64,0,-3],[65.5,0,-6],[67,0,3.4]].map(at=>({type:'grunt',at})));
export const FIRES=[[-11.3,.9,-31,1.5],[28,.9,14,1.3],[-34,.8,-30.6,1.4],[50.4,.9,-4,1.4],[-23,.9,33.6,1.1],[19.5,2.4,-27,1.9],[-7.4,.9,-66,1.4],[-45,7.2,-20,1.6],[30,8.1,-63,1.9],[45.5,4.4,-20,1.8],[-57,.9,41.8,1.2],[76,.9,18,1.2],[-28,7.1,46,1.5],[59,8,-52,1.8]];
// good places for a sniper, looking over the square (feet)
export const PERCHES=[{name:'West frame, top floor',at:[-41,11.8,24]},{name:'West frame, first floor',at:[-40.5,4.6,18]},{name:'Overpass end',at:[-38,6.6,-5.5]},{name:'East scaffold, top',at:[35.2,10.8,-23]},{name:'South scaffold, top',at:[-31,7.2,36.3]},{name:'Station terrace',at:[-12,4.3,40]}];
export const CRATERS=[[2,-14,5.5],[-19,-7,3.6],[17,5,3.2],[-9,12,2.6],[27,-20,4],[-5,-46,4],[55,-1,3.4],[-46,2,4],[3,62,3.6],[-76,-50,4],[76,46,4],[-42,-40,3]];
export function plan(X){const{pen:P}=X;
 // pavements: one slab per block, 14 cm high
 const pave=(x0,x1,z0,z1)=>{const x=(x0+x1)/2,z=(z0+z1)/2,w=x1-x0,d=z1-z0;P.at(x,0,z);const nx=Math.ceil(w/9),nz=Math.ceil(d/9);for(let i=0;i<nx;i++)for(let j=0;j<nz;j++){const a=-w/2+i*w/nx,b=-d/2+j*d/nz,e=i>0&&i<nx-1&&j>0&&j<nz-1;if(e)continue;P.quad(0,[a,.14,b+d/nz],[a+w/nx,.14,b+d/nz],[a+w/nx,.14,b],[a,.14,b],L.paving,'#e9e2d6')}P.ao=false;for(const[a,l,o]of[[0,w,d/2],[H,d,w/2],[PI,w,d/2],[-H,d,w/2]]){P.at(0,0,0,a);P.quad(0,[-l/2,-.02,o],[l/2,-.02,o],[l/2,.14,o],[-l/2,.14,o],L.stone,'#a8a196');P.quad(1,[-l/2,.145,o],[l/2,.145,o],[l/2,.145,o-.28],[-l/2,.145,o-.28],L.stone,'#cfc7ba');P.up()}P.ao=true;P.up();X.frame(x,z,0)?.(0,0,w/2,d/2,0,.14)};
 for(const a of[1,-1])for(const b of[1,-1]){const s=(p,q)=>a>0?[p,q]:[-q,-p],t=(p,q)=>b>0?[p,q]:[-q,-p];pave(...s(9.5,38.8),...t(37.5,72.6));pave(...s(37.5,72.6),...t(9.5,38.8));pave(...s(44.2,72.6),...t(44.2,72.6));pave(...s(79.4,96),...t(9.5,96));if(b>0)pave(...s(9.5,79.4),...t(79.4,96))}
 for(const[x,z,yaw,w,d,floors,style,seed,ru,ex]of[...HOUSES,...OUT]){building(X,x,z,yaw,{w,d,floors,style,seed,ruin:ru,...ex});
  // rubble at the foot of the walls, in front and behind
  const r=rng(seed+9000);for(const[f,p]of[[1,.85],[-1,.5]])if(r()<p){const tw=w*(.45+r()*.4),k=(r()-.5)*(w-tw)*.9,o=d/2*f,c=Math.cos(yaw),s=Math.sin(yaw);talus(X,x+k*c+o*s,z-k*s+o*c,yaw+(f<0?PI:0),tw,1.6+r()*1.5,.7+r()*1.1,{seed:seed+f})}}
 // what stays when a tower is ripped out
 for(const t of TOWERS){P.at(t.pos[0],0,t.pos[2]);P.r=rng(t.w*7);P.quad(0,[-t.w/2,.17,t.d/2],[t.w/2,.17,t.d/2],[t.w/2,.17,-t.d/2],[-t.w/2,.17,-t.d/2],L.debris,'#7d7368');P.up()}
 // rubble around the clock tower and the fallen spire
 for(const[a,w,d,h]of[[0,9,3.4,1.7],[H,10,3.2,1.5],[-H,8,2.6,1.2]])talus(X,-24+Math.sin(a)*6.4,-47+Math.cos(a)*6.4,a,w,d,h,{seed:300+a*10|0,tint:'#dacdb6'});
 P.at(-13.5,.95,-36,.55,0,H-.13);P.r=rng(5);P.lathe(0,0,0,0,[[1.9,-3],[1.5,-.5],[.95,2.4],[.5,4.6],[.12,6.6],[0,7]],6,L.slate,'#dcd8ca');P.lathe(1,0,-3.4,0,[[2.2,0],[2.2,.5]],6,L.stone,'#e8dcc4');P.up();{const C=X.frame(-13.5,-36,.55);C&&(C(1.6,0,2.2,1.5,0,1.9),C(-1.6,0,1.4,.9,0,1.3),C(-4.2,0,1.6,.45,0,.8))}
 // perch 1: concrete frame on the west side, reached over a fallen slab
 skeleton(X,-47,24,H,{w:24,d:16,floors:3,seed:91,ruin:{dir:.45,from:.45,to:1.25},holes:[[2,-10.6,-6.6,-6.4,2.2],[3,-3.4,.6,-6.4,2.2]],walls:[[1,2,1,7,2.6],[2,2,0,8,3],[1,3,0,5,2.8],[2,3,1,6,3],[3,2,0,5,1.2],[3,3,1,5,1.1]]});
 ramp(X,-29.8,28,-H,3.6,9.3,.02,4.6,{seed:11}); ramp(X,-45,32.3,-H,3.1,8,4.6,8.2,{seed:12,base:4.6});ramp(X,-53,24.95,H,3.1,8,8.2,11.8,{seed:13,base:8.2});
 bridge(X);overpass(X);scaffold(X,36.2,-24,0,3,5);scaffold(X,-31,37.3,-H,2,6);station(X);
 // craters: broken lip around the painted pit
 for(const[x,z,q]of CRATERS){P.at(x,0,z);const r=rng(x*7+z*3+900|0);P.r=r;const n=Math.round(q*3.2);for(let i=0;i<n;i++){const a=(i+r()*.7)/n*6.283,k=q*(.92+r()*.22),w=1+r()*1.1;P.at(Math.cos(a)*k,-.08,Math.sin(a)*k,-a+H,0,0);P.at(0,0,0,0,.16+r()*.2,(r()-.5)*.2);P.box(0,0,0,0,w,.2+r()*.1,.8+r()*.6,r()<.65?L.asphalt:L.paving,'#d2ccc2',{jit:.24,skip:'y'});P.up();P.up()}for(let i=0;i<q*9;i++){const a=r()*6.283,k=q*(.2+r()*1.3),s=.08+r()**3*.42;P.rock(s>.25?1:i%2?2:3,Math.cos(a)*k,s*.15,Math.sin(a)*k,s,r()<.5?L.asphalt:L.concrete,'#cbc4b8')}P.up()}
 // loose stones and broken flags everywhere people walk
 {const r=rng(4242);for(let i=0;i<900;i++){const a=r()*6.283,q=i<420?Math.sqrt(r())*36:0,x=q?Math.cos(a)*q:i%2?(r()-.5)*17:(r()-.5)*220,z=q?Math.sin(a)*q:i%2?(r()-.5)*220:(r()-.5)*17;if(z<-81||Math.hypot(x,z)>112)continue;const s=.07+r()**5*.5;P.at(x,.0,z);P.r=r;P.rock(s>.2?1:s>.12?2:3,0,s*.15,0,s,[L.concrete,L.brick,L.stone,L.asphalt][r()*4|0],'#c4bbae');P.up()}}
 // free heaps
 for(const[x,z,r,h]of[[-31.5,-5,3.4,1.9],[30.5,-35,3.6,2.2],[-8,51,2.6,1.4],[41.8,41.5,2,1],[-41.5,-62,2.2,1.2],[47,-6.5,2.4,1.3],[-68,5.5,3,1.7],[-26,-76.4,2.6,1.4],[106,0,6,3.4],[-106,0,6,3.4],[0,106,6,3.4],[75.8,-12,2.2,1.1],[-76,70,2.8,1.5],[76.4,70,2.6,1.4]])pile(X,x,z,r,h);
 // road paint: lane dashes, zebra crossings, stop lines
 const line=(x,z,w,d,yaw=0,t='#efe9da')=>{P.at(x,.02,z,yaw);P.quad(1,[-w/2,0,d/2],[w/2,0,d/2],[w/2,0,-d/2],[-w/2,0,-d/2],L.paint,t);P.up()},pit=(x,z,m=.8)=>CRATERS.some(c=>Math.hypot(c[0]-x,c[1]-z)<c[2]+m);
 for(let q=40;q<104;q+=5.5)for(const[x,z,y]of[[0,q,0],[0,-q,0],[q,0,H],[-q,0,H]])if(z>-82&&!pit(x,z))line(x,z,.16,2.6,y);
 for(const s of[1,-1])for(let k=-6;k<=6;k++){line(k*1.15,s*38.6,.62,3,0);line(s*38.6,k*1.15,.62,3,H)}
 for(const s of[1,-1])for(let q=40;q<72;q+=10){for(const k of[1,-1]){line(k*8.9,s*(q+5),.12,9,0,'#d9b84a');line(s*(q+5),k*8.9,.12,9,H,'#d9b84a')}}
 for(let i=0;i<34;i++){const a=(i+.5)/34*6.283,x=Math.cos(a)*30.4,z=Math.sin(a)*30.4;if(!pit(x,z,.4))line(x,z,.16,2.6,-a)}
 for(let i=0;i<60;i++){const a=i/60*6.283,b=(i+1)/60*6.283,p=(R,g,y)=>[Math.cos(g)*R,y,Math.sin(g)*R];const m=(a+b)/2;if(pit(Math.cos(m)*25.6,Math.sin(m)*25.6,.2)||hash(i,3,8)<.06)continue;P.ao=false;P.quad(0,p(25.3,b,.05),p(25.3,a,.05),p(25.9,a,.05),p(25.9,b,.05),L.stone,'#cfc7ba');P.quad(1,p(25.9,b,.05),p(25.9,a,.05),p(25.95,a,-.02),p(25.95,b,-.02),L.stone,'#948d82');P.ao=true}
 // river wall with two breaches
 for(const[a,b]of[[-120,-62],[-54,-9],[9,46],[54,120]]){const w=b-a,x=(a+b)/2;P.at(x,0,-82.6);const n=Math.round(w/6);for(let i=0;i<n;i++){P.box(0,-w/2+(i+.5)*w/n,-.4,0,w/n,1.4,.7,L.stone,'#cfc5b4',{skip:'yxX'});P.box(1,-w/2+(i+.5)*w/n,1,0,w/n-.03,.16,.95,L.stone,'#ddd4c4',{skip:'y'})}for(const s of[-w/2,w/2])P.box(0,s,-.3,0,1.1,1.75,1.1,L.stone,'#d8cebc',{skip:'y',jit:.2});P.up();X.frame(x,-82.6,0)?.(0,0,w/2+.5,.45,0,1.16)}
 for(const[x,w]of[[-58,8.6],[0,18.6],[50,8.6]]){talus(X,x,-82.4,0,w*1.06,2.6,.5,{seed:x+400});talus(X,x,-82.4,PI,w*1.06,3,.5,{seed:x+401})}
 // broken office towers beyond the streets
 for(let i=0;i<24;i++){const a=i/24*6.283+hash(i,1,5)*.2,R=138+hash(i,2,5)*42,w=15+hash(i,3,5)*13,d=14+hash(i,4,5)*9,h=22+hash(i,5,5)**1.6*62,x=Math.cos(a)*R,z=Math.sin(a)*R;P.at(x,-1,z,-a+H+(hash(i,6,5)-.5)*.7);const N=6,lean=hash(i,7,5),top=(u,v)=>h*(1-lean*.45*Math.max(0,u*.7+v*.5))*(.86+hash(u*5+i,v*5,6)*.18),t=['#cfc4b4','#b8b4ae','#d8c3aa','#a8a8a6'][i%4];
  // the skin is torn lower than the floors behind it, so the storeys stand open at the top
  const torn=(u,v)=>top(u,v)-(3+lean*9)*Math.max(.15,Math.min(1,.45+u*.6+v*.4))*(.6+hash(u*9,v*9,i)*.8);
  for(let s=0;s<4;s++){const[l,o]=s%2?[d,w/2]:[w,d/2],aa=s*H,c=Math.cos(aa),n=Math.sin(aa);P.at(0,0,0,aa);for(let k=0;k<N;k++){const u=-l/2+k*l/N,v=u+l/N,f=q=>torn((q*c+o*n)/(w/2),(-q*n+o*c)/(d/2)),m=(u+v)/2,y0=f(u+.1),y1=f(v-.1),ym=Math.min(y0,y1)-hash(k,s,i+9)*3;P.face(0,[[u,0,o],[v,0,o],[v,y1,o],[m+.3,y1-.4,o],[m-.2,ym,o],[u,y0,o]],L.tower,t)}P.up()}
  for(let y=4.6*Math.floor(h*.58/4.6);y<h;y+=4.6){let any=0;P.at(0,y,0,0,-H);P.sheet(0,{nx:3,ny:2,w:w-.8,h:d-.8,x0:-w/2+.4,y0:-d/2+.4,th:.5,back:false,edge:false,jit:.5,seed:i*40+y|0,keep:(a,b)=>{const k=top((a+.5)/1.5-1,.5-b)>y+.6;any+=k;return k},f:[L.concrete,'#988f84']});P.up();if(!any)break;for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]])if(top(a*.9,b*.9)>y+4){const g=a*(w/2-1),q=b*(d/2-1);P.box(0,g,y,q,.8,4.6,.8,L.concrete,'#a39a8e',{skip:'yY'})}}
  P.box(0,(hash(i,9,5)-.5)*w*.4,h*.4,0,w*.22,h*.6+3*lean,d*.3,L.concrete,'#8d857a',{skip:'y'});P.up()}
}
