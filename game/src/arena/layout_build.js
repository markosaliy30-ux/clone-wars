// Ruined buildings, rubble, ramps and the clock tower. b(ctx,...) draws with ctx.pen and adds collision with ctx.solid, both in the same local frame.
import * as T from 'three';import {L,rng} from './layout_tex.js';import {hash,mul,lin,joinRects} from './layout_geo.js';
const lerp=(a,b,t)=>a+(b-a)*t,cl=(v,a,b)=>v<a?a:v>b?b:v;
// Collision in a building's own frame: C(x,z,hx,hz,y0,y1,yaw,slope)
export const frame=(col,x,z,yaw,list)=>{const c=Math.cos(yaw),s=Math.sin(yaw);return(lx,lz,hx,hz,y0,y1,ya=0,slope=0)=>{if(!col)return;const o=[lx*c+lz*s+x,-lx*s+lz*c+z],b=col.add({x:o[0],z:o[1],hx,hz,y0,y1,yaw:yaw+ya,slope});list?.push(b);return b}};
export const STYLE={
 stock:{out:[L.stock,'#fff4e2'],trim:[L.stone,'#e8dfcf'],base:[L.stone,'#d9cfbd'],bay:2.3,win:[1.1,1.75,.8],gh:3.9,fh:3.2,room:['#b9a98c','#8fa08a','#a98f86','#8c97a8','#c2ab7a'],floor:L.planks,roof:'slate'},
 brick:{out:[L.brick,'#fff'],trim:[L.stone,'#e8dfcf'],base:[L.brick,'#d8ccc4'],bay:2.4,win:[1.15,1.8,.75],gh:3.9,fh:3.2,room:['#9fb0a4','#c4a886','#8a8f9e','#b28a80','#d2c49a'],floor:L.planks,roof:'slate'},
 stone:{out:[L.stone,'#fffaf0'],trim:[L.stone,'#fff6e6'],base:[L.stone,'#cfc5b4'],bay:3,win:[1.5,2.2,.8],gh:4.4,fh:3.7,room:['#cfc6b0','#a8aea8','#c0a88c'],floor:L.concrete,roof:'flat',band:true},
 office:{out:[L.concrete,'#f2eee6'],trim:[L.concrete,'#d6d0c4'],base:[L.concrete,'#b9b2a6'],bay:3.2,win:[2.5,1.7,.95],gh:4.2,fh:3.5,room:['#c9c9c2','#aab4ba','#c8bda6'],floor:L.concrete,roof:'flat'}};
const STY={stock:L.fstock,brick:L.fbrick,stone:L.fstone,office:L.foffice};
// Ruin height over the ground plan: a slope of destruction coming from one direction, plus bites
export function ruin(w,d,top,low,{dir=0,from=.1,to=1.1,seed=1,bites=[]}={}){const c=Math.cos(dir),s=Math.sin(dir);const n=(x,z,q)=>{const u=x/q,v=z/q,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,h=(p,r)=>hash(p,r,seed+q);return lerp(lerp(h(i,j),h(i+1,j),a),lerp(h(i,j+1),h(i+1,j+1),a),b)};
 return(x,z)=>{const t=cl(((x/(w/2)*c+z/(d/2)*s)-from)/(to-from),0,1);let y=lerp(top,low,t*t*(3-2*t));if(t>.01)y+=(n(x,z,3.1)-.5)*4.4*Math.min(1,t*3)+(n(x,z,.9)-.5)*1.5;for(const b of bites){const q=Math.hypot(x-b[0],z-b[1])/b[2];if(q<1.25)y=Math.min(y,b[3]+Math.max(0,q-.7)*9+(n(x,z,.9)-.5)*1.6)}return t<=.01&&y>top-.01?top+.001:Math.max(low,Math.min(top,y))}}
// One storey of one wall bay. Local: x along the wall, y up, z out. H(x)=height of the ruin there above this storey's floor.
function bay(P,o){const{x0,w,h,H,win,th,S,room,glass,seed,rects,y,plain}=o,r=rng(seed),n=plain?3:5,xs=[],hs=[];const ww=win?win[0]:0,wl=x0+(w-ww)/2,wr=wl+ww,sill=win?win[2]:0,wt=win?sill+win[1]:0;
 for(let i=0;i<n;i++){let x=x0+w*i/(n-1);if(win&&i===1)x=wl;if(win&&i===n-2)x=wr;xs.push(x);hs.push(cl(H(x),0,h))}
 const mx=Math.max(...hs),mn=Math.min(...hs);if(mx<.12)return;const full=mn>h-.02,[lo,co]=S.out;let mw=1e9;if(win)for(let i=1;i<n-1;i++)mw=Math.min(mw,hs[i]);const mode=!win?0:mw>=Math.min(h-.01,wt+.15)?2:mw>sill+.1?1:0;
 const e=[L.debris,'#c9b7a4'],q=(t,a,b,c,d,ly,tn)=>P.quad(t,a,b,c,d,ly,tn);
 const strip=(xa,xb,ya0,yb0,ya,yb,brk)=>{if(ya<=ya0+.01&&yb<=yb0+.01)return;q(5,[xa,ya0,0],[xb,yb0,0],[xb,yb,0],[xa,ya,0],lo,co);q(4,[xb,yb0,-th],[xa,ya0,-th],[xa,ya,-th],[xb,yb,-th],L.plaster,room);if(brk)q(4,[xa,ya,0],[xb,yb,0],[xb,yb,-th],[xa,ya,-th],e[0],e[1])};
 // the ragged top climbs in brick-sized steps
 const col=(i,base,cap=h)=>{const a=Math.min(hs[i],cap),b=Math.min(hs[i+1],cap),xa=xs[i],xb=xs[i+1];if(a>cap-.02&&b>cap-.02){strip(xa,xb,base,base,cap,cap,cap===h?false:false);return}const st=plain?2:3;for(let k=0;k<st;k++){const u=lerp(xa,xb,k/st),v=lerp(xa,xb,(k+1)/st),yy=Math.max(base,lerp(a,b,(k+r())/st)),y2=Math.max(base,yy+(r()-.5)*.25);if(yy<=base+.02)continue;strip(u,v,base,base,yy,y2,true);const prev=k?lerp(a,b,(k-1+.5)/st):a;for(const[x,f]of[[u,1],[v,0]])q(2,...(f?[[x,Math.min(prev,yy),-th],[x,Math.min(prev,yy),0],[x,yy,0],[x,yy,-th]]:[[x,Math.min(b,y2),0],[x,Math.min(b,y2),-th],[x,y2,-th],[x,y2,0]]),e[0],e[1])}};
 if(mode===0){if(full)strip(x0,x0+w,0,0,h,h,false);else for(let i=0;i<n-1;i++)col(i,0)}
 else{col(0,0);col(n-2,0);strip(wl,wr,0,0,sill,sill,false);
  const top=mode===2?wt:null;if(top){if(full)strip(wl,wr,top,top,h,h,false);else for(let i=1;i<n-2;i++)col(i,top)}
  const yl=mode===2?wt:Math.max(sill,Math.min(hs[1],wt)),yr=mode===2?wt:Math.max(sill,Math.min(hs[n-2],wt)),R=[S.trim[0],mul(S.trim[1],.62)];
  q(1,[wl,sill,-th],[wl,sill,0],[wl,yl,0],[wl,yl,-th],...R);q(1,[wr,sill,0],[wr,sill,-th],[wr,yr,-th],[wr,yr,0],...R);q(1,[wl,sill,0],[wl,sill,-th],[wr,sill,-th],[wr,sill,0],...R);if(top)q(1,[wl,wt,-th],[wl,wt,0],[wr,wt,0],[wr,wt,-th],...R);
  P.box(1,(wl+wr)/2,sill-.16,.06,ww+.3,.16,.18,...S.trim,{skip:'z'});if(top){P.box(2,(wl+wr)/2,wt,.02,ww+.34,.26,.1,...S.trim,{skip:'z'});
   // what is left of the window: bent bars and teeth of glass
   const k=r();if(k<.55){P.box(2,(wl+wr)/2,sill,-th*.5,.07,win[1]*(k<.3?1:.55),.07,L.planks,'#d8d2c4',{});if(k<.3)P.box(2,(wl+wr)/2,sill+win[1]*.5,-th*.5,ww,.07,.06,L.planks,'#d8d2c4',{skip:'xX'})}
   if(glass&&k>.25)for(let j=0;j<3;j++){const u=lerp(wl,wr,r()),s=.2+r()*.5,up=r()<.5,yy=up?wt:sill,dy=up?-s:s;const A=[u-s*.4,yy,-th*.5],B=[u+s*.4,yy,-th*.5],C=[u+(r()-.5)*s*.4,yy+dy,-th*.5];P.face(2,up?[B,A,C]:[A,B,C],L.glass,'#c8dde0');P.face(2,up?[A,B,C]:[B,A,C],L.glass,'#c8dde0')}}}
 // collision, a little lower than the ragged top
 if(rects){const Y=v=>y+v;if(mode===0){for(let i=0;i<n-1;i++){const v=(hs[i]+hs[i+1])/2;if(v>.5)rects.push([xs[i],xs[i+1],y,full?Y(h):Y(v)])}}else{rects.push([x0,wl,y,Y(full?h:(hs[0]+hs[1])/2)],[wr,x0+w,y,Y(full?h:(hs[n-1]+hs[n-2])/2)],[wl,wr,y,Y(sill)]);if(mode===2)rects.push([wl,wr,Y(wt),Y(full?h:Math.max(wt+.1,mw))])}}
}
// The same storey seen from far away: one quad for each unbroken run, a ragged shape for broken bays
function farStorey(P,{x0,bw,nb,h,H,S,style,plain}){const ly=plain?S.out[0]:style,t=S.out[1];let run=0;const flush=i=>{if(!run)return;const a=x0+(i-run)*bw,b=x0+i*bw,k=(i-run)/2,m=i/2;P.face(6,[[a,0,0],[b,0,0],[b,h,0],[a,h,0]],ly,t,null,plain?null:[[k,.498],[m,.498],[m,.003],[k,.003]]);run=0};
 for(let i=0;i<nb;i++){const xs=[0,.3,.7,1].map(q=>x0+(i+q)*bw),hs=xs.map(x=>cl(H(x),0,h));if(Math.min(...hs)>h-.02){run++;continue}flush(i);if(Math.max(...hs)<.15)continue;for(let k=1;k<3;k++)hs[k]=cl(hs[k]+(hash(xs[k]+h,H(xs[k]),k)-.5)*1.7,0,h);const U=(x,y)=>[i/2+(x-x0-i*bw)/bw/2,.498-.495*y/h];for(let k=0;k<3;k++){const a=xs[k],b=xs[k+1],y0=hs[k],y1=hs[k+1];if(y0<.05&&y1<.05)continue;P.face(6,[[a,0,0],[b,0,0],[b,Math.max(.02,y1),0],[a,Math.max(.02,y0),0]],ly,t,null,plain?null:[U(a,0),U(b,0),U(b,y1),U(a,y0)])}}flush(nb)}
// A whole building. o:{w,d,floors,style,seed,ruin:{},blank:[front,right,back,left],shop:'bakery',open:[..] storeys with missing front}
// Front looks to +z. The ground floor is choked with rubble (solid); upper floors are hollow and can be walked on.
export function building(X,x,z,yaw,o){const{pen:P}=X,S={...STYLE[o.style||'stock'],...o.look},{w,d,floors,seed=1}=o,th=.42,r=rng(seed+500),C=X.frame(x,z,yaw),low=S.gh+.55,top=S.gh+floors*S.fh+(S.roof==='flat'?.9:0),H=ruin(w,d,top,low,{seed,...o.ruin}),blank=o.blank||[0,0,0,0],roomC=S.room;
 P.at(x,0,z,yaw);P.r=r;const Y=k=>k===0?0:S.gh+(k-1)*S.fh,sides=[[0,w,d/2],[Math.PI/2,d,w/2],[Math.PI,w,d/2],[-Math.PI/2,d,w/2]];
 if(C)C(0,0,w/2,d/2,0,S.gh);
 sides.forEach(([a,len,off],si)=>{const pl=blank[si],nb=Math.max(1,Math.round(len/(pl?3.8:S.bay*(o.far?1.5:si===2?1.6:1)))),bw=len/nb,rects=C?[]:null;P.at(0,0,0,a);P.at(0,0,off);const ca=Math.cos(a),sa=Math.sin(a),toL=(u,zz=0)=>[u*ca+(off+zz)*sa,-u*sa+(off+zz)*ca];
  // street level
  if(!pl){const infill=(u,ww,y0,y1,k)=>{const deep=-.3;P.quad(5,[u-ww/2,y0,deep],[u+ww/2,y0,deep],[u+ww/2,y1,deep],[u-ww/2,y1,deep],k<.55?L.boards:k<.8?L.debris:L.rust,k<.55?'#c4b8a6':'#8a8178')};
   for(let i=0;i<nb;i++){const u=-len/2+(i+.5)*bw,k=r(),shop=si===0&&o.shop,door=!shop&&i%3===1&&k<.7,ww=shop?bw-.5:door?1.15:S.win[0],y0=shop?.55:door?.0:.95,y1=shop?2.75:door?2.6:Math.min(S.gh-.8,.95+S.win[1]);const[ly,c]=S.base,a0=u-bw/2,b0=u+bw/2,wl=u-ww/2,wr=u+ww/2,q=(A,B,p0,p1)=>P.quad(5,[A,p0,0],[B,p0,0],[B,p1,0],[A,p1,0],ly,c);q(a0,wl,0,S.gh);q(wr,b0,0,S.gh);if(y0>0)q(wl,wr,0,y0);q(wl,wr,y1,S.gh);infill(u,ww,y0,y1,k);
    const R=[S.trim[0],mul(S.trim[1],.6)];P.quad(1,[wl,y0,-.3],[wl,y0,0],[wl,y1,0],[wl,y1,-.3],...R);P.quad(1,[wr,y0,0],[wr,y0,-.3],[wr,y1,-.3],[wr,y1,0],...R);P.quad(1,[wl,y1,-.3],[wl,y1,0],[wr,y1,0],[wr,y1,-.3],...R);if(y0>0)P.quad(1,[wl,y0,0],[wl,y0,-.3],[wr,y0,-.3],[wr,y0,0],...R);
    if(!shop){P.box(2,u,y1,.03,ww+.4,.3,.14,...S.trim,{skip:'z'});if(!door)P.box(1,u,y0-.15,.07,ww+.3,.15,.2,...S.trim,{skip:'z'});else P.box(1,u,0,.35,ww+.5,.18,.7,...S.trim,{skip:'zy'})}else P.box(1,a0,0,.08,.4,3,.3,L.planks,'#7d8f86',{skip:'zy'})}
   if(si===0&&o.shop){P.box(1,0,2.85,.14,len,.75,.34,L.planks,'#6d7a74',{skip:'z'});const sw=Math.min(len*.8,5.4);P.sign(1,o.shop,(r()-.5)*(len-sw)*.6,3.22,.33,sw,.62)}
   // cornice between street level and upper floors
   P.face(6,[[-len/2,0,0],[len/2,0,0],[len/2,S.gh,0],[-len/2,S.gh,0]],STY[o.style||'stock'],S.out[1],null,[[0,.998],[nb/2,.998],[nb/2,.502],[0,.502]]);
   P.box(5,0,S.gh-.28,.1,len+.1,.28,.3,...S.trim,{skip:'z'})}else P.quad(0,[-len/2,0,0],[len/2,0,0],[len/2,S.gh,0],[-len/2,S.gh,0],...S.out);
  for(let f=1;f<=floors+(S.roof==='flat'?1:0);f++){const attic=f>floors,h=attic?.9:S.fh,y=Y(f);if(o.gone?.some(g=>g[0]===si&&g[1]===f))continue;P.at(0,y,0);farStorey(P,{x0:-len/2,bw,nb,h,S,style:STY[o.style||'stock'],plain:pl||attic||bw<1.7,H:v=>{const[lx,lz]=toL(v,-.2);return H(lx,lz)-y}});for(let i=0;i<nb;i++){const u=-len/2+i*bw;bay(P,{x0:u,w:bw,h,y,H:v=>{const[lx,lz]=toL(v,-.2);return H(lx,lz)-y},win:pl||attic||(bw<1.7)?null:S.win,th,S,room:roomC[(f*3+i+seed)%roomC.length],glass:true,seed:seed*131+si*37+f*11+i,rects,plain:pl||attic})}P.up();
   if(S.band&&!pl&&!attic&&f>1){let run=null;for(let i=0;i<=nb;i++){const ok=i<nb&&[0,.5,1].every(q=>{const[lx,lz]=toL(-len/2+(i+q)*bw,-.2);return H(lx,lz)>y+.4});if(ok&&run==null)run=i;if(!ok&&run!=null){P.box(1,-len/2+(run+i)/2*bw,y-.15,.08,(i-run)*bw,.3,.26,...S.trim,{skip:'z'});run=null}}}}
  if(rects)for(const[u0,u1,y0,y1]of joinRects(rects)){if(y1-y0<.05)continue;const[lx,lz]=toL((u0+u1)/2,-th/2);C(lx,lz,(u1-u0)/2,th/2,y0,y1,a)}
  P.up();P.up()});
 // floors
 const nx=Math.max(3,Math.round(w/2.3)),nz=Math.max(3,Math.round(d/2.3)),cx=w/nx,cz=d/nz;for(let f=1;f<=floors+(S.roof==='flat'?1:0);f++){const y=Y(f),keep=(i,j)=>f===1||H((i+.5)*cx-w/2,d/2-(j+.5)*cz)>y+(f>floors?.05:.9)&&!(o.hole&&o.hole(f,(i+.5)*cx-w/2,d/2-(j+.5)*cz));
  P.at(0,y,0,0,-Math.PI/2);{const fx=Math.max(2,Math.round(nx/2)),fz=Math.max(2,Math.round(nz/2)),D=d-.1,W=w-.1;if(f===1)P.quad(6,[-W/2,-D/2,0],[W/2,-D/2,0],[W/2,D/2,0],[-W/2,D/2,0],L.debris,'#c8bdae');else P.sheet(6,{nx:fx,ny:fz,w:W,h:D,x0:-W/2,y0:-D/2,th:.3,back:false,edge:false,keep:(i,j)=>H((i+.5)/fx*w-w/2,d/2-(j+.5)/fz*d)>y+(f>floors?.05:.9),f:f>floors?[L.concrete,'#9a948a']:[S.floor,'#d8cfc0'],seed:seed+f})}P.sheet(5,{backTier:4,edgeTier:4,nx,ny:nz,w:w-.1,h:d-.1,x0:-w/2+.05,y0:-d/2+.05,th:.3,keep,back:f>1,edge:f>1,f:f===1?[L.debris,'#c8bdae']:f>floors?[L.concrete,'#9a948a']:[S.floor,'#d8cfc0'],b:[L.plaster,'#b5ad9f'],e:[L.debris,'#d5c6b2'],seed:seed+f});P.up();
  if(f>1)for(let j=0;j<nz;j++){let s=-1;for(let i=0;i<=nx;i++){const k=i<nx&&keep(i,j);if(k&&s<0)s=i;if(!k&&s>=0){C&&C((s+i)/2*cx-w/2,d/2-(j+.5)*cz,(i-s)*cx/2,cz/2,y-.3,y);s=-1}
    // broken floor edge: steel or joists hang out
    if(i<nx&&k&&(i+1<nx&&!keep(i+1,j)||j+1<nz&&!keep(i,j+1))&&r()<.75){const ex=(i+.5)*cx-w/2,ez=d/2-(j+.5)*cz;if(S.floor===L.planks)P.bar(2,[ex,y-.15,ez],[ex+(r()-.3)*3,y-.3-r()*1.2,ez-(r()-.2)*2.6],.13,L.planks,'#6b5a48');else for(let q=0;q<3;q++){const a=ex+(r()-.5)*2,b=ez+(r()-.5)*2,dx=(r()-.4)*1.6,dz=-(r()-.3)*1.6;P.bar(2,[a,y-.12,b],[a+dx,y-.15,b+dz],.035,L.rust,'#a9826a',3);P.bar(2,[a+dx,y-.15,b+dz],[a+dx*1.4,y-.7-r()*.5,b+dz*1.5],.035,L.rust,'#a9826a',3)}}}}
  // lumps on the floors
  for(let k=0;k<w*d/26;k++){const lx=(r()-.5)*(w-1.6),lz=(r()-.5)*(d-1.6),i=((lx+w/2)/cx)|0,j=((d/2-lz)/cz)|0;const s=.2+r()*.5;if(keep(i,j))P.rock(2,lx,y+s*.15,lz,s,r()<.5?S.out[0]:L.concrete,'#c4b8a8')}}
 // one wall across the middle, so the rooms read as rooms
 if(w>9&&!o.noInner)for(let f=1;f<=floors;f++){const y=Y(f),lx=(o.innerX??0)*w/2;P.at(lx,y,-d/2+.4,-Math.PI/2);P.sheet(1,{nx:4,ny:2,w:d-.8,h:S.fh-.3,x0:0,th:.2,keep:(i,j)=>i!==1&&H(lx,-d/2+.4+(i+.5)*(d-.8)/4)>y+(j+1)*S.fh/2-.4,f:[L.plaster,roomC[(f+seed)%roomC.length]],b:[L.plaster,roomC[(f+seed+2)%roomC.length]],e:[L.debris,'#cbb8a4'],seed:seed+f*7});P.up();
  if(C)for(let i=0;i<4;i++){const q=-d/2+.4+(i+.5)*(d-.8)/4;if(i!==1&&H(lx,q)>y+S.fh/2-.4)C(lx,q,.12,(d-.8)/8,y,H(lx,q)>y+S.fh-.4?y+S.fh-.3:y+S.fh/2)}}
 // pitched slate roof on what still stands
 if(S.roof==='slate'){const y=top,rh=d*.3,sl=Math.hypot(d/2+.3,rh),n=Math.max(3,Math.round(w/1.5));const ok=(i,j,s)=>{const lx=(i+.5)*w/n-w/2,lz=s*(d/2-(j+.5)*d/2/4);return H(lx,lz*.98)>=top-.01&&hash(i,j+s*7,seed)>.07};
  for(const s of[1,-1]){P.at(0,y-.1,0,s>0?0:Math.PI);P.at(0,0,d/2+.3,0,-Math.PI/2+Math.atan2(rh,d/2+.3));{let a=-1;for(let i=0;i<=n;i++){const k=i<n&&[0,1,2,3].filter(j=>ok(s>0?i:n-1-i,j,s)).length>1;if(k&&a<0)a=i;if(!k&&a>=0){P.quad(6,[a*w/n-w/2,0,0],[i*w/n-w/2,0,0],[i*w/n-w/2,sl,0],[a*w/n-w/2,sl,0],L.slate,'#fff');a=-1}}}P.sheet(5,{backTier:4,edgeTier:4,nx:n,ny:4,w,h:sl,x0:-w/2,th:.12,keep:(i,j)=>ok(s>0?i:n-1-i,j,s),f:[L.slate,'#fff'],b:[L.planks,'#6d6053'],e:[L.planks,'#8c7a66'],seed:seed+s});P.up();P.up();
   for(let i=0;i<=n;i++){const lx=i*w/n-w/2;if(H(lx*.98,s*d/4)>=top-1.5)P.bar(1,[lx,y-.2,s*(d/2+.1)],[lx,y+rh-.2,0],.13,L.planks,'#6b5a48')}
   if(C)for(let i=0;i<n;i++)for(const j of[0,1]){const lx=(i+.5)*w/n-w/2;if(ok(i,j*2,s)||ok(i,j*2+1,s)){const y0=y-.1+rh*j/2;C(lx,s*(d/2-(j+.5)*d/4),w/n/2,d/8,y0-.1,y0,s>0?Math.PI:0,rh/2)}}}
  // gable ends and chimneys
  for(const s of[1,-1])if(H(s*(w/2-.3),0)>=top-.01){const gx=s*(w/2-.02),A=[gx,y-.1,d/2],B=[gx,y-.1,-d/2],K=[gx,y+rh-.1,0],g=s*(w/2-.4);P.face(0,s>0?[A,B,K]:[B,A,K],...S.out);P.face(0,s>0?[[g,y-.1,-d/2],[g,y-.1,d/2],[g,y+rh-.1,0]]:[[g,y-.1,d/2],[g,y-.1,-d/2],[g,y+rh-.1,0]],...S.out);
   P.box(0,s*(w/2-.55),y+rh*.4,-d*.12,.9,rh*.6+1.5,1.8,...S.out);P.box(1,s*(w/2-.55),y+rh+1.4,-d*.12,1.1,.2,2,...S.trim);for(let k=0;k<3;k++)P.lathe(1,s*(w/2-.55),y+rh+1.6,-d*.12-.6+k*.6,[[.17,0],[.13,.55]],6,L.brick,'#d08a66')}}
 // parapet coping, tanks
 if(S.roof==='flat'&&!o.noTank)for(let k=0;k<2;k++){const lx=(r()-.5)*w*.6,lz=(r()-.5)*d*.6;if(H(lx,lz)>=top-.01)P.box(1,lx,Y(floors+1),lz,2.2,1.5,1.8,L.metal,'#7f7b74')}
 P.up();return{H,top}}
// Concrete frame: columns and torn slabs, open on all sides. o:{w,d,floors,gh,fh,ruin,walls}
export function skeleton(X,x,z,yaw,o){const{pen:P}=X,{w,d,floors,gh=4.6,fh=3.6,seed=1}=o,C=X.frame(x,z,yaw),r=rng(seed),top=gh+floors*fh,H=ruin(w,d,top,gh-.2,{seed,...o.ruin}),Y=k=>gh+(k-1)*fh,cx=Math.round(w/5.5),cz=Math.round(d/5.5),nx=Math.round(w/1.9),nz=Math.round(d/1.9);P.at(x,0,z,yaw);P.r=r;const hole=(f,lx,lz)=>o.holes?.some(h=>h[0]===f&&lx>h[1]&&lx<h[2]&&lz>h[3]&&lz<h[4]);
 for(let i=0;i<=cx;i++)for(let j=0;j<=cz;j++){const lx=i*(w-.9)/cx-w/2+.45,lz=j*(d-.9)/cz-d/2+.45;for(let f=0;f<=floors;f++){const y0=f?Y(f):0,y1=(f?y0+fh:gh)-.35,h=H(lx,lz);if(f&&h<y0+1.1||f===floors&&r()<.5)break;const t=f?Math.min(y1,Math.max(y0+.7,h)):y1;P.box(0,lx,y0,lz,.62,t-y0,.62,L.concrete,'#e6e0d5',{skip:'y',jit:t<y1?.12:0});if(t<y1)for(let q=0;q<4;q++)P.bar(2,[lx+(q%2-.5)*.4,t,lz+((q>>1)-.5)*.4],[lx+(q%2-.5)*.4+(r()-.5)*.6,t+.4+r()*.7,lz+((q>>1)-.5)*.4+(r()-.5)*.6],.035,L.rust,'#a9826a',3);C&&C(lx,lz,.31,.31,y0,t)}}
 for(let f=1;f<=floors;f++){const y=Y(f),dx=w/nx,dz=d/nz,keep=(i,j)=>{const lx=(i+.5)*dx-w/2,lz=d/2-(j+.5)*dz;return H(lx,lz)>y-.05&&!hole(f,lx,lz)};
  P.at(0,y,0,0,-Math.PI/2);P.sheet(0,{backTier:4,nx,ny:nz,w,h:d,x0:-w/2,y0:-d/2,th:.36,keep,f:[L.concrete,'#d8d0c4'],b:[L.concrete,'#a49d92'],e:[L.debris,'#d9cbb8'],seed:seed+f,jit:.36});P.up();
  for(let j=0;j<nz;j++){let s=-1;for(let i=0;i<=nx;i++){const k=i<nx&&keep(i,j);if(k&&s<0)s=i;if(!k&&s>=0){C&&C((s+i)/2*dx-w/2,d/2-(j+.5)*dz,(i-s)*dx/2,dz/2,y-.36,y);s=-1}
   if(k&&(i+1<nx&&!keep(i+1,j)||j+1<nz&&!keep(i,j+1)||i&&!keep(i-1,j)||j&&!keep(i,j-1))){const ex=(i+.5)*dx-w/2,ez=d/2-(j+.5)*dz,sx=i+1<nx&&!keep(i+1,j)?1:i&&!keep(i-1,j)?-1:0,sz=j+1<nz&&!keep(i,j+1)?-1:j&&!keep(i,j-1)?1:0;for(let q=0;q<3;q++){const a=ex+(sx?sx*dx*.4:(r()-.5)*1.6),b=ez+(sz?sz*dz*.4:(r()-.5)*1.6),l=.6+r()*.7;P.bar(2,[a,y-.18,b],[a+sx*l+(r()-.5)*.3,y-.18-r()*.2,b+sz*l+(r()-.5)*.3],.035,L.rust,'#a9826a',3);P.bar(3,[a+sx*l,y-.25,b+sz*l],[a+sx*l*1.3+(r()-.5)*.5,y-.8-r()*.5,b+sz*l*1.3],.035,L.rust,'#a9826a',3)}}}}
  for(let k=0;k<w*d/22;k++){const lx=(r()-.5)*(w-1),lz=(r()-.5)*(d-1),i=((lx+w/2)/dx)|0,j=((d/2-lz)/dz)|0,s=.15+r()*.4;if(keep(i,j))P.rock(2,lx,y+s*.1,lz,s,L.concrete,'#c9c0b2')}
  // a few hanging wall panels
  for(const[wf,side,i0,i1,h]of o.walls||[])if(wf===f){const a=side*Math.PI/2,len=side%2?d:w,off=(side%2?w:d)/2,n=Math.round(len/2.4);P.at(0,y,0,a);P.at(0,0,off-.05);P.sheet(0,{nx:n,ny:3,w:len,h,x0:-len/2,th:.22,keep:(i,j)=>i>=i0&&i<i1&&!(j===2&&hash(i,j,seed+f)<.45),f:[L.brick,'#e8dcd0'],b:[L.plaster,'#b8c0b8'],e:[L.debris,'#cbb8a4'],seed:seed+side});P.up();P.up();if(C)for(let i=i0;i<i1;i++){const u=-len/2+(i+.5)*len/n,ca=Math.cos(a),sa=Math.sin(a);C(u*ca+(off-.16)*sa,-u*sa+(off-.16)*ca,len/n/2,.13,y,y+h*(hash(i,2,seed+f)<.45?.66:1),a)}}}
 P.up();return{H,Y}}
// Fallen slab you can walk up. Goes from (x,z) at height y0 along yaw (+z) for len metres to height y1. base = height of what is below it.
export function ramp(X,x,z,yaw,w,len,y0,y1,o={}){const{pen:P}=X,C=X.frame(x,z,yaw),rise=y1-y0,n=Math.max(1,Math.ceil(Math.abs(rise)/.9)),base=o.base??0,sl=Math.hypot(len,rise),r=rng(o.seed||7);for(let i=0;i<n;i++)C&&C(0,(i+.5)*len/n,w/2,len/n/2,base,y0+rise*i/n,0,rise/n);
 P.at(x,0,z,yaw);P.r=r;const nx=Math.max(3,Math.round(w/1.3)),ny=Math.max(4,Math.round(sl/1.7));
 P.at(0,y1,len,0,-Math.PI/2-Math.atan2(rise,len));P.sheet(0,{nx,ny,w:w+.3,h:sl+.25,x0:-w/2-.15,y0:0,th:.34,keep:()=>true,f:[o.layer??L.concrete,o.tint||'#ddd5c8'],e:[L.debris,'#d9cbb8'],back:false,seed:o.seed||7});P.up();P.up();
 // rubble that carries the slab
 P.at(x,0,z,yaw);for(const s of[1,-1])for(let i=0;i<n;i++){const a=i*len/n,b=(i+1)*len/n,ha=y0+rise*i/n-.2,hb=y0+rise*(i+1)/n-.2,f=k=>s*(w/2+.1+(k-base)*.10),A=[f(ha),base,a],B=[f(hb),base,b],D=[s*w/2,Math.max(base,hb),b],E=[s*w/2,Math.max(base,ha),a];s>0?P.quad(0,B,A,E,D,L.debris,'#c2b5a4'):P.quad(0,A,B,D,E,L.debris,'#c2b5a4')}
 for(let k=0;k<len*3;k++){const u=r(),s=r()<.5?-1:1;P.rock(k%3?2:1,s*(w/2+.15+r()*.5),base+r()*Math.max(.1,rise*u*.6),u*len,.25+r()*.6,r()<.4?L.brick:L.concrete,'#cdc2b2')}
 for(let k=0;k<w*2;k++){const u=-w/2+k/2+r()*.3;P.bar(2,[u,y0-.1,-.05],[u+(r()-.5)*.4,y0+r()*.25,-.4-r()*.6],.035,L.rust,'#a9826a',3)}P.up()}
// Rubble leaning on a wall: the wall is at local z=0, it runs out to z=d. h = height at the wall.
export function talus(X,x,z,yaw,w,d,h,o={}){const{pen:P}=X,C=X.frame(x,z,yaw),r=rng(o.seed??Math.abs(x*31+z*17|0)+3),n=Math.max(2,Math.round(w/1.7)),m=3,G=(i,j)=>{const u=i/n,v=j/m,t=Math.min(1,Math.min(u,1-u)*4+.0),e=i===0||i===n;return[(u-.5)*w+(e||j===0?0:(r()-.5)*.7),j===m||e?-.02:h*(1-v)*(.45+.55*t)*(.85+r()*.35),v*d*(e?.7:.85+r()*.3)]},g=[];for(let i=0;i<=n;i++){g.push([]);for(let j=0;j<=m;j++)g[i].push(G(i,j))}
 P.at(x,0,z,yaw);P.r=r;for(let i=0;i<n;i++)for(let j=0;j<m;j++)P.quad(j<2?0:0,g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j],L.debris,o.tint||'#cfc3b3');
 const s=Math.ceil(h/.9);if(C)for(let i=0;i<s;i++)C(0,d*(i+.5)/s,w*.42,d/s/2,0,h*(1-i/s)*.95,0,-h/s*.95);
 for(let k=0;k<w*d*1.1;k++){const u=r()-.5,v=r()**1.3,q=.12+r()**2.2*.75,t=Math.min(1,(.5-Math.abs(u))*4);P.rock(q>.42?1:k%2?2:3,u*w,h*(1-v)*(.45+.55*t),v*d*1.1,q,[L.brick,L.concrete,L.stone,L.stock][r()*4|0],'#cfc6b8')}
 for(let k=0;k<w/3;k++){const u=(r()-.5)*w*.8,v=.2+r()*.6,a=(r()-.5)*2;P.bar(1,[u,h*(1-v)*.8,v*d],[u+a*1.4,h*(1-v)+.5+r()*.9,v*d+r()],.12,r()<.6?L.planks:L.rust,'#8a7a68')}P.up()}
// Free heap you can climb from all sides (steps of at most 0.45 m)
export function pile(X,x,z,rad,h,o={}){const{pen:P}=X,C=X.frame(x,z,o.yaw||0),r=rng(o.seed??Math.abs(x*13+z*29|0)+5),n=Math.max(7,Math.round(rad*2.6)),st=Math.ceil(h/.42);if(C)for(let i=0;i<st;i++){const q=rad*(1-(i+.35)/st)*.84;for(const a of[0,Math.PI/4])C(0,0,q*.93,q*.93,0,h*(i+1)/st*.93,a)}
 P.at(x,0,z,o.yaw||0);P.r=r;const R=[[1.12,-.03],[.78,.27],[.45,.62],[.17,.98]],g=R.map(([q,y],k)=>Array.from({length:n},(_,i)=>{const a=i/n*6.283,s=rad*q*(.86+r()*.28);return[Math.cos(a)*s,k?y*h*(.85+r()*.3):-.03,Math.sin(a)*s]}));for(let k=0;k<3;k++)for(let i=0;i<n;i++){const j=(i+1)%n;P.quad(0,g[k][j],g[k][i],g[k+1][i],g[k+1][j],L.debris,o.tint||'#cfc3b3')}P.face(0,[...g[3]].reverse(),L.debris,'#cfc3b3');
 for(let k=0;k<rad*rad*2.4;k++){const a=r()*6.283,v=Math.sqrt(r()),q=.14+r()**2*.85;P.rock(q>.42?1:k%2?2:3,Math.cos(a)*v*rad,h*(1-v)*.95,Math.sin(a)*v*rad,q,[L.brick,L.concrete,L.stone,L.debris][r()*4|0],'#cfc6b8')}
 for(let k=0;k<rad;k++){const a=r()*6.283,v=.2+r()*.5;P.bar(1,[Math.cos(a)*v*rad,h*(1-v)*.7,Math.sin(a)*v*rad],[Math.cos(a+.5)*v*rad*1.4,h*(1-v)+.6+r(),Math.sin(a+.5)*v*rad*1.4],.11,r()<.5?L.planks:L.rust,'#8a7a68')}P.up()}
// The great clock tower. Own mesh frame, base at 0; about 60 m, leaning, crown torn open.
export const LEAN=[.035,-.055];// rx, rz
export function clockTower(P){const S=[L.stone,'#fff1d8'],G=[L.gothic,'#fff0d6'],E=[L.debris,'#d8c8ae'],D=[L.glass,'#2a2c30'],r=rng(77);P.r=r;const gone=(si,u,y)=>{// u -1..1 across the face; side 0 = south, 1 = east
  if(y>47&&(si===0&&u>-.1+(56-y)*.05||si===1&&u<.35))return true;if(si===0&&Math.hypot((u-.42)*4.6,(y-27.5)*.62)<2.5)return true;if(si===1&&Math.hypot((u+.55)*4.6,(y-26)*.62)<2)return true;if(si===3&&Math.hypot(u*4.6,(y-15)*.7)<1.7)return true;return false};
 for(let s=0;s<4;s++){P.at(0,0,0,s*Math.PI/2);
  P.box(0,0,0,6.35,12.7,2.6,.9,...S,{skip:'yz'});P.box(0,0,2.6,6.1,12.2,.6,.6,...S,{skip:'yz',taper:.97});
  const sheet=(y0,h,half,nx,ny,f,o={})=>{P.at(0,y0,half);P.sheet(0,{nx,ny,w:half*2,h,x0:-half,th:.8,keep:(i,j)=>!gone(s,(i+.5)/nx*2-1,y0+(j+.5)*h/ny),f,b:[L.brick,'#9a8f86'],e:E,seed:s*3+y0|0,backTier:4,edgeTier:4,...o});P.up()};
  sheet(3,34,5.2,6,14,G);
  // storey bands and tall dark windows
  for(const y of[3.2,10,16.8,23.6,30.4,36.2])if(!gone(s,.42,y)&&!gone(s,-.55,y))P.box(0,0,y,5.32,10.9,.5,.35,...S,{skip:'z'});else for(const u of[-3.6,3.9])P.box(0,u,y,5.32,3.4,.5,.35,...S,{skip:'z'});
  for(const y of[5,12,18.5,25,31.6])for(const u of[-2.6,0,2.6]){const q=[u/5.2,y+1.5];if(gone(s,q[0],q[1])||gone(s,q[0]+.12,q[1]+1)||gone(s,q[0]-.12,q[1]))continue;P.face(0,[[u-.42,y,5.23],[u+.42,y,5.23],[u+.42,y+2.6,5.23],[u,y+3.5,5.23],[u-.42,y+2.6,5.23]],...D);for(const k of[-.55,.55])P.box(1,u+k,y-.1,5.3,.16,3,.2,...S,{skip:'yz'})}
  // corner piers
  P.box(0,5.1,3,5.1,1.7,34.6,1.7,...S,{skip:'yY'});for(let y=8;y<37;y+=7)P.box(1,5.1,y,5.1,2.05,.45,2.05,...S,{skip:'y'});
  // corbels under the clock room
  P.box(0,0,37,0,11.2,1.2,11.2,...S,{skip:'yYxXz',taper:1.12});for(let k=-5;k<=5;k++)P.box(1,k*1.05,36.3,5.85,.42,1.5,.5,...S,{skip:'z'});
  sheet(38.2,8.6,6.25,6,4,S);P.box(0,0,38.2,6.4,13.2,.55,.5,...S,{skip:'z'});P.box(0,0,46.3,6.5,13.6,.7,.7,...S,{skip:'z'});P.box(0,6,38.2,6,1.9,9.2,1.9,...S,{skip:'y'});P.lathe(1,6,47.4,6,[[.95,0],[.55,1.2],[.14,3.4],[0,3.6]],6,...S);
  // clock: gilded square, ring, face, hands stopped at 10:52
  P.box(0,0,38.95,6.35,7.5,7.3,.16,L.metal,'#6b5326',{skip:'z'});const n=28,pts=[],uv=[];for(let i=0;i<n;i++){const a=i/n*6.2832;pts.push([Math.cos(a)*3.45,42.6+Math.sin(a)*3.45,6.5]);uv.push([.5+Math.cos(a)*.495,.5-Math.sin(a)*.495])}const ao=P.ao;P.ao=false;P.face(0,pts,L.clock,s===3?'#6a6a6a':'#ffffff',null,uv);P.ao=ao;
  for(let i=0;i<n;i++){const a=i/n*6.2832,b=(i+1)/n*6.2832,q=(R,g,z)=>[Math.cos(g)*R,42.6+Math.sin(g)*R,z];P.quad(0,q(3.42,b,6.68),q(3.42,a,6.68),q(3.72,a,6.68),q(3.72,b,6.68),L.metal,'#a8842f');P.quad(1,q(3.42,a,6.5),q(3.42,a,6.68),q(3.42,b,6.68),q(3.42,b,6.5),L.metal,'#7a5f22')}
  for(const[ang,len,w]of[[52/60,3.05,.13],[(10+52/60)/12,2.05,.24]]){const a=-ang*6.2832,c=[-Math.sin(a),Math.cos(a)],t=[c[1],-c[0]],p=(l,k,z)=>[c[0]*l+t[0]*k,42.6+c[1]*l+t[1]*k,z];P.quad(0,p(-.6,-w,6.72),p(-.6,w,6.72),p(len*.7,w,6.72),p(len*.7,-w,6.72),L.metal,'#17181b');P.face(0,[p(len*.7,-w*1.5,6.72),p(len*.7,w*1.5,6.72),p(len,0,6.72)],L.metal,'#17181b')}
  // belfry: arches between piers
  for(let k=0;k<6;k++){const u=(k-2.5)*2.15;if(gone(s,u/6,50))continue;P.box(0,u,47,5.35,.55,4.6,.7,...S,{skip:'y'});if(k<5&&!gone(s,(u+1)/6,51)){P.quad(0,[u+.2,50.2,5.5],[u+1.95,50.2,5.5],[u+1.95,51.6,5.5],[u+.2,51.6,5.5],...S);P.quad(1,[u+1.95,50.2,5.1],[u+.2,50.2,5.1],[u+.2,51.6,5.1],[u+1.95,51.6,5.1],...S)}}
  P.up()}
 // crown: iron roof with one corner gone, ribs showing
 const roof=(y0,h0,y1,h1,seed)=>{for(let s=0;s<4;s++){P.at(0,0,0,s*Math.PI/2);const nx=6,ny=5,g=(i,j)=>{const v=j/ny,H=lerp(h0,h1,v),j0=(hash(i,j+s*9,seed)-.5),n=[[-1,-1],[0,-1],[-1,0],[0,0]].some(([a,b])=>i+a>=0&&i+a<nx&&j+b>=0&&j+b<ny&&cut(i+a,j+b));return[(i/nx*2-1)*H+(n?j0*.8:0),lerp(y0,y1,v)+(n?(hash(j,i,seed+4)-.5)*.9:0),H]},cut=(i,j)=>gone(s,(i+.5)/nx*2-1,lerp(y0,y1,(j+.5)/ny));for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){if(cut(i,j))continue;const a=g(i,j),b=g(i+1,j),c=g(i+1,j+1),d=g(i,j+1),q=p=>[p[0]*.94,p[1]-.1,p[2]*.94];P.quad(0,a,b,c,d,L.slate,'#d6d2c4');P.quad(0,q(b),q(a),q(d),q(c),L.rust,'#7a6a5c')}
   for(let i=0;i<=nx;i+=2){const u=i/nx*2-1;P.bar(0,[u*h0,y0,h0*.97],[u*h1,y1,h1*.97],.24,L.rust,'#8f8378')}P.up()}};
 roof(51.4,6.1,56.6,2.9,5);P.box(0,0,51.2,0,11.6,.35,11.6,L.concrete,'#b8ad9b',{skip:''});
 // snapped spire: only its ribs and a stump
 for(const[a,b]of[[1,1],[-1,1],[-1,-1],[1,-1]]){const k=a>0&&b>0?.25:.75+r()*.3;P.bar(0,[a*2.8,56.6,b*2.8],[a*lerp(2.8,.3,k)+(r()-.5)*.6,56.6+7*k,b*lerp(2.8,.3,k)],.22,L.rust,'#7d7268')}P.at(-1.4,56.4,-1.2,0,0,.12);P.lathe(0,0,0,0,[[1.6,0],[1.3,2.2],[.7,4.4],[.3,6.6]],6,L.slate,'#c9c5b8');P.up();
 // dark inside, so holes show floors and beams
 for(const y of[14,22,26,30,37.4,46.6])P.box(0,0,y,0,8.8,.4,8.8,L.concrete,'#8a8175',{skip:''});for(const[x,z]of[[2.2,-1],[-1.5,2]])P.bar(0,[x,20,z],[x*.4,34,z*.5],.3,L.rust,'#7d7268');P.at(.4,47,.2,0,.2,-.25);P.lathe(0,0,.2,0,[[1.75,0],[1.5,.5],[1.1,1.7],[.7,2.4],[0,2.6]],12,L.metal,'#8c7440');P.up();
 // cracks painted as thin dark wedges
 for(const[s,p]of[[0,[[1.2,24.6],[.4,20],[1.1,16.4],[-.2,12.6],[.3,8.6]]],[0,[[2.2,30.4],[1.4,33],[2.3,36]]],[1,[[-2,23],[-1.2,18.5],[-2.1,14],[-1.4,10]]]]){P.at(0,0,0,s*Math.PI/2);for(let i=0;i<p.length-1;i++){const w=.34*(1-i/p.length)+.05,w2=.34*(1-(i+1)/p.length)+.02,[a,b]=p[i],[c,d]=p[i+1],z=5.27;const q=[[a-w,b,z],[c-w2,d,z],[c+w2,d,z],[a+w,b,z]];P.face(0,b>d?q:q.reverse(),L.glass,'#0a0908')}P.up()}
}
