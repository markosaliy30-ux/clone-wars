// Authoring kit for clips. You describe WHERE hands, feet and hips are, the kit works out every joint and bakes dense keys for pose.js.
// clip({dur,loop,base,keys:[[t,pose,ease]],lag,fx}): every channel has its own keys (leave a channel out of a key and it glides past),
// smooth through its keys unless an ease is named. The first key starts from `base`, the last returns to `end` (default base).
// Channels. Metres and degrees, sized for Mark (c08); "out" = away from the body, so left and right read the same.
//   hips:[x,y,z] pel:[x,y,z] sp:[x,y,z] (whole spine) hd:[pitch,yaw,roll] (where the face points, whatever the chest does) hf: 1 = head follows the chest
//   al/ar:[out,up,fwd] hand measured from its own shoulder (full reach .56), or hl/hr:[out,up,fwd] hand measured from the ground under the hips
//   el/er:[out,up,fwd] where the elbow points   tl/tr:[palm-down twist, bend to the palm, side bend]   gl/gr: fingers (fist, relax, open, claw, point, or [index,middle,ring,pinky,thumb,spread])
//   cl/cr:[lift,forward] shoulder blade   fl/fr:[out,up,fwd,yaw out,heel lift] foot, offsets from the standing spot   kl/kr: knee turned out
//   ql/qr:[finger direction out,up,fwd, thumb direction out,up,fwd] aims the hand itself, used when wl/wr is 1. A held blade points along the thumb, a gun along the fingers.
//   (fx may set c.steps=[l,r]: how far each foot has turned, so the feet step round instead of swivelling)
//   bl/br, dl/dr: hand and elbow of the second pair of arms   turn: spins the whole pose, feet included, around the spot
//   roll:[from,to] on a clip keeps a tumbling body resting on the ground between those times
//   jl/jr:[thigh forward,thigh out,knee bend,toe point] free leg, used when xl/xr is 1 (0 = foot planted by fl/fr)
import * as T from 'three';import {EASE} from './pose.js';
const V=T.Vector3,Q=T.Quaternion,D=Math.PI/180,v=(a,b,c)=>new V(a,b,c),E=new T.Euler();
const AT={pelvis:v(0,1.056,.007),spine_01:v(0,1.149,-.026),spine_02:v(0,1.226,-.016),spine_03:v(0,1.296,-.024),clavicle:v(.027,1.586,.031),upperarm:v(.202,1.554,.023),lowerarm:v(.276,1.28,.014),hand:v(.303,1.006,.085),thigh:v(.117,1.05,-.004),calf:v(.152,.573,.013),foot:v(.179,.094,-.011),ball:v(.165,.024,.128)};
const side=(p,s)=>v(p.x*s,p.y,p.z);
const eq=(x,y,z)=>new Q().setFromEuler(E.set(x*D,y*D,z*D,'YXZ')),ex=q=>{E.setFromQuaternion(q,'YXZ');return[E.x/D,E.y/D,E.z/D]};
export const fist=[1,1,1,1,1,0],relax=[.28,.34,.4,.45,.2,0],open=[.02,.02,.04,.06,-.15,1],claw=[.45,.45,.48,.5,-.1,1],point=[0,1,1,1,.8,0],flat=[.04,.03,.04,.05,.35,0],soft=[.5,.55,.6,.65,.4,0];
// relaxed standing; everything a pose leaves out comes from here
export const REST={hips:[0,0,0],pel:[0,0,0],sp:[0,0,0],hd:[0,0,0],hf:0,al:[.1,-.54,.06],ar:[.1,-.54,.06],el:[.25,-.3,-1],er:[.25,-.3,-1],tl:[0,0,0],tr:[0,0,0],gl:relax,gr:relax,cl:[0,0],cr:[0,0],fl:[0,0,0,0,0],fr:[0,0,0,0,0],kl:4,kr:4,jl:[0,0,0,0],jr:[0,0,0,0],xl:0,xr:0,ql:[0,-1,0,0,0,1],qr:[0,-1,0,0,0,1],wl:0,wr:0,turn:0};
// Sukanemi's lower arms: hand from its own shoulder, elbow direction (used only by clips that key them; otherwise they follow the upper arms, late and small)
const LOW={bl:[.12,-.34,.29],br:[.12,-.34,.29],dl:[.6,-.6,-.6],dr:[.6,-.6,-.6]};
const NEG={hips:[0],pel:[1,2],sp:[1,2],hd:[1,2]};
// left and right swapped
export const mirror=p=>{const o={};for(const k in p){const x=p[k];if(NEG[k])o[k]=x.map((a,i)=>NEG[k].includes(i)?-a:a);else if(k==='hf')o[k]=x;else if(k==='turn')o[k]=-x;else if(/^[a-z][lr]$/.test(k))o[k[0]+(k[1]==='l'?'r':'l')]=x;else o[k]=x}return o};
export const mirrorKeys=ks=>ks.map(([t,p,e])=>[t,mirror(p),e]);
// one channel: keys through time, monotone cubic so it never overshoots unless you key it
function track(ks,loop,dur){const n=ks.length,m=ks.map(()=>[]),dim=ks[0][1].length;
 for(let c=0;c<dim;c++){const d=[];for(let i=0;i<n-1;i++)d.push((ks[i+1][1][c]-ks[i][1][c])/Math.max(1e-5,ks[i+1][0]-ks[i][0]));
  for(let i=0;i<n;i++){let a=d[i-1],b=d[i];if(loop&&n>2){if(i===0)a=d[n-2];if(i===n-1)b=d[0]}m[i][c]=a==null||b==null||a*b<=0?0:3*a*b/(Math.sign(a)*(Math.max(Math.abs(a),Math.abs(b))+2*Math.min(Math.abs(a),Math.abs(b))))}}
 return t=>{if(n<2)return ks[0][1].slice();if(loop)t=((t%dur)+dur)%dur;if(t<=ks[0][0])return ks[0][1].slice();if(t>=ks[n-1][0])return ks[n-1][1].slice();let i=0;while(t>=ks[i+1][0])i++;const A=ks[i],B=ks[i+1],h=B[0]-A[0],u=(t-A[0])/h,ez=B[2]&&B[2]!=='flow'&&EASE[B[2]];
  if(ez){const w=ez(u);return A[1].map((a,c)=>a+(B[1][c]-a)*w)}const u2=u*u,u3=u2*u;return A[1].map((a,c)=>(2*u3-3*u2+1)*a+(u3-2*u2+u)*h*m[i][c]+(-2*u3+3*u2)*B[1][c]+(u3-u2)*h*m[i+1][c])}}
const arr=x=>Array.isArray(x)?x:[x];
const frame=(axis,pole)=>{const y=axis.clone().normalize(),z=pole.clone().addScaledVector(y,-pole.dot(y)).normalize(),x=new V().crossVectors(y,z);return new Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z))};
const align=(a0,p0,a,p)=>frame(a,p).multiply(frame(a0,p0).invert());
// hips, spine and shoulders in character space
function trunk(c){const sp=c.sp,G={},P={};G.pelvis=eq(...c.pel);P.pelvis=AT.pelvis.clone().add(v(...c.hips));const share=[.3,.35,.35],d={pelvis:G.pelvis};let g=G.pelvis,pp='pelvis';
 for(let i=0;i<3;i++){const n='spine_0'+(i+1);d[n]=eq(sp[0]*share[i],sp[1]*share[i],sp[2]*share[i]);P[n]=AT[n].clone().sub(AT[pp]).applyQuaternion(g).add(P[pp]);g=G[n]=g.clone().multiply(d[n]);pp=n}
 return{d,G,P,chest:g}}
function shoulder(t,c,s,dir,len){const k=s>0?'l':'r',m=c['c'+k],up=Math.max(0,dir.y)*22+m[0],fw=Math.max(-.6,dir.z)*len/.56*16+m[1];const q=eq(0,-s*fw,s*up),g=t.chest.clone().multiply(q);const C=side(AT.clavicle,s).sub(AT.spine_03).applyQuaternion(t.chest).add(t.P.spine_03);return{q,g,at:side(AT.upperarm,s).sub(side(AT.clavicle,s)).applyQuaternion(g).add(C)}}
// where the three thumb joints point: at rest, and folded over the fingers (TIN) or stretched away (TOUT)
const U=(x,y,z)=>v(x,y,z).normalize(),t1=U(-.025,-.013,.023),t2=U(-.022,-.03,.024),TIN=[[t1,U(-.33,.0,.09)],[t2,U(-.32,-.24,-.22)],[t2,U(-.3,.05,-.9)]],TOUT=[[t1,U(-.25,-.55,.8)],[t2,U(-.1,-.75,.65)],[t2,U(-.05,-.85,.5)]];
function pose(c){const t=trunk(c),d=t.d,ik={};
 // head: keeps facing hd, shared with the neck
 const want=eq(...c.hd),rel=t.chest.clone().invert().multiply(want).slerp(eq(...c.hd),c.hf[0]),nk=new Q().slerp(rel,.45);d.neck_01=nk;d.head=nk.clone().invert().multiply(rel);
 for(const s of[1,-1]){const k=s>0?'l':'r',S='_'+k,X=a=>v(a[0]*s,a[1],a[2]);
  // arm
  const dir=X(c['a'+k]).normalize(),L1=.2843,L2=.2845,len=Math.min(.566,Math.max(.12,c['n'+k][0])),sh=shoulder(t,c,s,dir,len);d['clavicle'+S]=sh.q;
  let b=X(c['e'+k]);b.addScaledVector(dir,-b.dot(dir));if(b.length()<.02)b.set(s*.3,-1,-.5).addScaledVector(dir,-dir.dot(v(s*.3,-1,-.5)));b.normalize();
  const ca=Math.max(-1,Math.min(1,(L1*L1+len*len-L2*L2)/(2*L1*len))),el=dir.clone().multiplyScalar(L1*ca).addScaledVector(b,L1*Math.sqrt(1-ca*ca)),fo=dir.clone().multiplyScalar(len).sub(el),z0=v(0,0,-1);
  const u0=side(AT.lowerarm,s).sub(side(AT.upperarm,s)),f0=side(AT.hand,s).sub(side(AT.lowerarm,s)),tw=c['t'+k];
  const Gu=align(u0,z0,el,b);let Gf=align(f0,z0,fo,b);Gf.premultiply(new Q().setFromAxisAngle(fo.clone().normalize(),s*tw[0]*.55*D));
  const wq=Math.min(1,Math.max(0,c['w'+k][0]));let Hd=null;if(wq>0){const q=c['q'+k],want=align(v(0,-1,0),v(0,0,1),v(q[0]*s,q[1],q[2]),v(q[3]*s,q[4],q[5])),rel=Gf.clone().invert().multiply(want),ax=f0.clone().normalize(),dt=rel.x*ax.x+rel.y*ax.y+rel.z*ax.z,tq=new Q(ax.x*dt,ax.y*dt,ax.z*dt,rel.w).normalize();if(tq.w<0)tq.set(-tq.x,-tq.y,-tq.z,-tq.w);Gf.multiply(new Q().slerp(tq,.5*wq));Hd=Gf.clone().invert().multiply(want)}
  d['upperarm'+S]=sh.g.clone().invert().multiply(Gu);d['lowerarm'+S]=Gu.clone().invert().multiply(Gf);d['hand'+S]=eq(0,-s*tw[0]*.45,0).multiply(eq(tw[2],0,-s*tw[1]));if(Hd)d['hand'+S].slerp(Hd,wq);
  // second pair of arms
  {const B=X(c['b'+k]),len=Math.min(.5,Math.max(.14,B.length())),q=v(.152*s,1.349,.033).sub(AT.spine_03).applyQuaternion(t.chest).add(t.P.spine_03);if(q.y+B.y<.16)B.y=.16-q.y;const dir=B.normalize();let b=X(c['d'+k]);b.addScaledVector(dir,-b.dot(dir)).normalize();
   const L=.253,e=dir.clone().multiplyScalar(len/2).addScaledVector(b,Math.sqrt(Math.max(0,L*L-len*len/4))),u0=v(.079*s,-.225,.084),f0=v(.033*s,-.144,.206),l0=v(.112*s,-.369,.29).normalize(),p0=u0.clone().addScaledVector(l0,-u0.dot(l0)),Gu=align(u0,p0,e,b),Gf=align(f0,p0,dir.clone().multiplyScalar(len).sub(e),b);
   d['upperarm2'+S]=t.chest.clone().invert().multiply(Gu);d['lowerarm2'+S]=Gu.invert().multiply(Gf);d['hand2'+S]=eq(c.b2?-18*c.b2:0,0,0)}
  // fingers
  const g=c['g'+k];['index','middle','ring','pinky'].forEach((f,i)=>{const q=g[i];const sp=(1.3-i)*7*g[5];d[f+'_01'+S]=eq(-sp,0,-s*74*q);d[f+'_02'+S]=eq(0,0,-s*76*q);d[f+'_03'+S]=eq(0,0,-s*26*q)});
  const th=g[4],W=(th<0?TOUT:TIN).map(d=>[new Q().slerp(new Q().setFromUnitVectors(side(d[0],s),side(d[1],s)),Math.min(1,Math.abs(th)))][0]);d['thumb_01'+S]=W[0];d['thumb_02'+S]=W[0].clone().invert().multiply(W[1]);d['thumb_03'+S]=W[1].clone().invert().multiply(W[2]);
  // leg: planted foot and free leg, mixed by x
  const hip=side(AT.thigh,s).sub(AT.pelvis).applyQuaternion(t.G.pelvis).add(t.P.pelvis),fa=side(AT.foot,s),ba=side(AT.ball,s),f=c['f'+k],x=Math.min(1,Math.max(0,c['x'+k][0]));
  const Fq=eq(f[4],s*f[3],0),piv=f[4]>=0?ba.clone().setY(.0):v(fa.x,0,fa.z-.05);let ank=fa.clone().sub(piv).applyQuaternion(eq(f[4],0,0)).add(piv);ank.sub(ba).applyQuaternion(eq(0,s*f[3],0)).add(ba).add(v(f[0]*s,f[1],f[2]));
  const j=c['j'+k],l1=.4797,l2=.4804;let Gf2=Fq;const kn=(c['k'+k][0]+f[3]*.8)*D*s;let pole=v(Math.sin(kn),0,Math.cos(kn));
  if(x>0){const Gt=t.G.pelvis.clone().multiply(eq(-j[0],0,s*j[1])),Gc=Gt.clone().multiply(eq(j[2],0,0)),K=side(AT.calf,s).sub(side(AT.thigh,s)).applyQuaternion(Gt).add(hip),F=fa.clone().sub(side(AT.calf,s)).applyQuaternion(Gc).add(K);ank.lerp(F,x);Gf2=Fq.clone().slerp(Gc.multiply(eq(j[3],0,0)),x);const line=ank.clone().sub(hip).normalize(),fp=K.clone().sub(hip);fp.addScaledVector(line,-fp.dot(line));if(fp.length()<.06)fp.copy(v(0,0,1).applyQuaternion(Gt));pole.lerp(fp.normalize(),x)}
  const to=ank.clone().sub(hip),dl=Math.min(to.length(),(l1+l2)*.999),dn=to.normalize();pole.addScaledVector(dn,-pole.dot(dn));if(pole.length()<.05)pole=v(0,0,1).applyQuaternion(t.G.pelvis).addScaledVector(dn,-v(0,0,1).applyQuaternion(t.G.pelvis).dot(dn));pole.normalize();
  const cb=Math.min(1,(l1*l1+dl*dl-l2*l2)/(2*l1*dl)),kp=dn.clone().multiplyScalar(l1*cb).addScaledVector(pole,l1*Math.sqrt(1-cb*cb)+.004),sp=dn.clone().multiplyScalar(dl).sub(kp),zf=v(0,0,1);
  const Gt=align(side(AT.calf,s).sub(side(AT.thigh,s)),zf,kp,pole),Gk=align(fa.clone().sub(side(AT.calf,s)),zf,sp,pole);
  d['thigh'+S]=t.G.pelvis.clone().invert().multiply(Gt);d['calf'+S]=Gt.clone().invert().multiply(Gk);d['foot'+S]=Gf2;ik['foot'+S]=ank.sub(fa).toArray().concat(0);
  const touch=(1-x)*Math.max(0,1-Math.max(0,f[1])/.05);d['ball'+S]=eq(-Math.max(0,f[4])*touch,0,0)}
 let root=c.hips.slice();const tn=c.turn[0];if(tn||c.steps){const Y=eq(0,tn,0);d.pelvis=Y.clone().multiply(d.pelvis);root=t.P.pelvis.clone().applyQuaternion(Y).sub(AT.pelvis).toArray();for(const s of[1,-1]){const n='foot'+(s>0?'_l':'_r'),fa=side(AT.foot,s),Y=eq(0,c.steps?c.steps[s>0?0:1]:tn,0);d[n]=Y.clone().multiply(d[n]);ik[n]=v(...ik[n]).add(fa).applyQuaternion(Y).sub(fa).toArray().concat(0)}}
 const o={root,ik};for(const n in d)o[n]=ex(d[n]);return o}

// lowest point of a tucked body (bone points with rough flesh thickness), to keep rolls resting on the ground
function lowest(c){const t=trunk(c),pts=[[t.P.pelvis,.13],[t.P.spine_02,.13],[t.P.spine_03,.14]];const hd=t.chest.clone().multiply(new Q().slerp(eq(...c.hd),.7));pts.push([v(0,1.67,.02).sub(AT.spine_03).applyQuaternion(t.chest).add(t.P.spine_03).add(v(0,.17,.03).applyQuaternion(hd)),.11]);
 for(const s of[1,-1]){const k=s>0?'l':'r',dir=v(c['a'+k][0]*s,c['a'+k][1],c['a'+k][2]).normalize(),sh=shoulder(t,c,s,dir,c['n'+k][0]);pts.push([sh.at,.09],[dir.clone().multiplyScalar(c['n'+k][0]).add(sh.at),.05],[dir.multiplyScalar(c['n'+k][0]+.11).add(sh.at),.04]);
  if(c['x'+k][0]>.02){const x=Math.min(1,c['x'+k][0]),f=c['f'+k];const j=c['j'+k],Gt=t.G.pelvis.clone().multiply(eq(-j[0],0,s*j[1])),K=side(AT.calf,s).sub(side(AT.thigh,s)).applyQuaternion(Gt).add(side(AT.thigh,s).sub(AT.pelvis).applyQuaternion(t.G.pelvis)).add(t.P.pelvis);if(x>.5)pts.push([K,.06]);const Gc=Gt.multiply(eq(j[2],0,0)),an=side(AT.foot,s).add(v(f[0]*s,f[1],f[2])).lerp(side(AT.foot,s).sub(side(AT.calf,s)).applyQuaternion(Gc).add(K),x);pts.push([an,.09],[side(AT.ball,s).sub(side(AT.foot,s)).applyQuaternion(eq(f[4],s*f[3],0).slerp(Gc.multiply(eq(j[3],0,0)),x)).add(an),.024])}}
 return Math.min(...pts.map(([p,r])=>p.y-r))}
export function clip({dur,loop,base=REST,end,keys,lag={},fx,roll,ground=true,...rest}){base={...REST,...base};let last=end==='stay'?keys.reduce((o,k)=>({...o,...k[1]}),base):{...base,...end};let baked;
 return{dur,loop,pel:base.pel,...rest,get keys(){if(baked)return baked;
  const ks=keys.map(k=>[k[0],{...k[1]},k[2]]);if(ks[0][0]>0)ks.unshift([0,{}]);if(ks.at(-1)[0]<dur-1e-6)ks.push([dur,{}]);ks[0][1]={...base,...ks[0][1]};
  {const z=ks.at(-1),src=loop?ks[0][1]:last,had=z[1];z[1]={};for(const c in src)z[1][c]=c in had?had[c]:src[c];for(const c in had)z[1][c]=had[c]}
  const T1={};const get=(ch)=>{const l=[];for(const[t,p,e]of ks)if(ch in p)l.push([t,arr(p[ch]).map(Number),e]);return l};
  const chans=Object.keys(REST);for(const ch of chans)if(!/^a[lr]$/.test(ch))T1[ch]=track(get(ch),loop,dur);
  for(const ch of['ql','qr']){const l=keys.filter(k=>ch in k[1]).map(k=>[k[0],k[1][ch],k[2]]);T1[ch]=track(l.length?l:[[0,base[ch]]],false,dur)} // a hand aim simply stays until the next one
  const at=(ch,t)=>T1[ch](t-(lag[ch]||0));
  const bodyAt=t=>{const c={};for(const ch in T1)if(!/^[an][lr]$/.test(ch))c[ch]=at(ch,t);return c};
  for(const k of'lr'){const s=k==='l'?1:-1,l=[],nn=[];for(const[t,p,e]of ks){let a=p['a'+k];const h=p['h'+k];if(h){const c=bodyAt(t),tr=trunk(c);let q=v(.2*s,0,1),sh;for(let i=0;i<3;i++){sh=shoulder(tr,c,s,q.clone().normalize(),Math.min(.56,q.length()));q=v(h[0]*s,h[1],h[2]).sub(sh.at)}a=[q.x*s,q.y,q.z]}if(!a)continue;const n=Math.hypot(...a)||1;l.push([t,a.map(x=>x/n),e]);nn.push([t,[n],e])}
   T1['a'+k]=track(l,loop,dur);T1['n'+k]=track(nn,loop,dur)}
  const own=keys.some(k=>k[1].bl||k[1].br)||base.bl;if(own)for(const ch in LOW){const b0=base[ch]||LOW[ch],l=ks.filter(k=>ch in k[1]).map(k=>[k[0],k[1][ch],k[2]]);if(!l.length||l[0][0]>0)l.unshift([0,b0]);if(l.at(-1)[0]<dur-1e-6)l.push([dur,end==='stay'?l.at(-1)[1]:l[0][1]]);T1[ch]=track(l,loop,dur)}
  const fps=rest.fps||30,N=Math.max(2,Math.round(dur*fps)+1);baked=[];
  for(let i=0;i<N;i++){const t=dur*i/(N-1),c={};for(const ch in T1)c[ch]=at(ch,loop&&i===N-1?0:Math.min(t,dur));if(!own)for(const k of'lr'){const q=loop?t-.08:Math.max(0,t-.08),a=T1['a'+k](q),n=Math.hypot(...a)||1,m=T1['n'+k](q)[0]/n;c['b'+k]=LOW['b'+k].map((x,i)=>x+(a[i]*m-x)*.38);c['d'+k]=LOW['d'+k]}fx?.(c,loop&&i===N-1?0:t);
   // never let a planted leg over-stretch: sink the hips instead
   if(ground)for(let q=0;q<2;q++)for(const k of'lr')if(c['x'+k][0]<.4){const s=k==='l'?1:-1,G=eq(...c.pel),hip=side(AT.thigh,s).sub(AT.pelvis).applyQuaternion(G).add(AT.pelvis).add(v(...c.hips)),f=c['f'+k],fa=side(AT.foot,s),ba=side(AT.ball,s),pv=f[4]>=0?ba.clone().setY(0):v(fa.x,0,fa.z-.05),a=fa.clone().sub(pv).applyQuaternion(eq(f[4],0,0)).add(pv).sub(ba).applyQuaternion(eq(0,s*f[3],0)).add(ba).add(v(f[0]*s,f[1],f[2]));const h=Math.hypot(a.x-hip.x,a.z-hip.z),R=.957,max=a.y+Math.sqrt(Math.max(.01,R*R-h*h));if(hip.y>max)c.hips[1]-=(hip.y-max)*(1-c['x'+k][0]/.4)}
   if(roll){const w=Math.max(0,Math.min(1,(t-roll[0])/.05,(roll[1]-t)/.05));if(w>0)for(let q=0;q<4;q++)c.hips[1]-=lowest(c)*w}
   baked.push([t,pose(c),'lin'])}
  return baked}}}
