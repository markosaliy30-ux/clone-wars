// Turns readable poses into clips that fit every character.
// A pose is {bone:[x,y,z]} in degrees, turned around the CHARACTER's axes (x = its left, y = up, z = forward),
// measured from the relaxed standing pose and carried along by the parent bone. {} means standing relaxed.
//   thigh_l:[-60,0,0] lifts the left leg forward, upperarm_r:[-90,0,0] raises the right arm forward,
//   calf_l:[60,0,0] bends the knee, lowerarm_r:[-90,0,0] bends the elbow, spine_02:[0,30,0] turns the chest to its left.
// root:[x,y,z] moves the hips in metres (y negative = crouch). ik:{foot_l:[dx,dy,dz]} keeps a foot at its standing spot plus an offset.
import * as T from 'three';
const Q=T.Quaternion,V=T.Vector3,D=Math.PI/180,E=new T.Euler();
export const EASE={lin:t=>t,in:t=>t*t*t,out:t=>1-(1-t)**3,io:t=>t<.5?4*t*t*t:1-(-2*t+2)**3/2,snap:t=>1-(1-t)**5,back:t=>1+2.2*(t-1)**3+1.2*(t-1)**2,hold:t=>t<1?0:1};
// Measures one body once: standing local rotations and the parents' rotations in character space.
export function measure(body){
 const {obj,bones,idle}=body,m=new T.AnimationMixer(obj);const act=m.clipAction(idle);act.play();m.setTime(0);obj.updateMatrixWorld(true);
 const inv=obj.getWorldQuaternion(new Q).invert(),R={q:{},P:{},pos:{},at:{},len:{}};
 const wi=new T.Matrix4().copy(obj.matrixWorld).invert();
 for(const n in bones){const b=bones[n];R.q[n]=b.quaternion.clone();R.P[n]=inv.clone().multiply(b.parent.getWorldQuaternion(new Q));R.pos[n]=b.position.clone();R.at[n]=b.getWorldPosition(new V).applyMatrix4(wi)}
 m.stopAllAction();m.uncacheRoot(obj);
 R.legs=R.at.thigh_l.y-R.at.foot_l.y;R.height=R.at.head.y+.22;return R}
const qe=a=>new Q().setFromEuler(E.set(a[0]*D,a[1]*D,a[2]*D,'YXZ'));
const child={thigh:'calf',calf:'foot',upperarm:'lowerarm',lowerarm:'hand'};
// Character-space rotation deltas of every bone for one pose -> local rotations, with optional foot/hand IK.
function solve(R,parent,d,root,ik){
 const G={},pos={},loc={};
 const walk=n=>{if(G[n])return;const p=parent[n];if(p&&R.q[p]){walk(p);G[n]=G[p].clone().multiply(d[n]||new Q);pos[n]=R.at[n].clone().sub(R.at[p]).applyQuaternion(G[p]).add(pos[p])}else{G[n]=(d[n]||new Q).clone();pos[n]=R.at[n].clone()}
  if(n==='pelvis')pos[n].add(root)};
 for(const n in R.q)walk(n);
 if(ik)for(const k in ik){const s=k.slice(-2),leg=k.startsWith('foot'),a=(leg?'thigh':'upperarm')+s,b=(leg?'calf':'lowerarm')+s;const o=ik[k],tgt=o.abs?new V(...o.abs):R.at[k].clone().add(new V(o[0],o[1],o[2]));
  const A=pos[a],l1=R.at[a].distanceTo(R.at[b]),l2=R.at[b].distanceTo(R.at[k]);const dir=tgt.clone().sub(A);const dist=Math.min(dir.length(),(l1+l2)*.999);dir.normalize();
  // the bend direction follows the pose, falling back to forward knees and backward elbows
  let bend=pos[b].clone().sub(A);bend.addScaledVector(dir,-bend.dot(dir));if(bend.length()<.03)bend=new V(leg?(s==='_l'?.08:-.08):0,0,leg?1:-1).applyQuaternion(G[parent[a]]);bend.addScaledVector(dir,-bend.dot(dir)).normalize();
  const ca=Math.max(-1,Math.min(1,(l1*l1+dist*dist-l2*l2)/(2*l1*dist)));const B=A.clone().addScaledVector(dir,l1*ca).addScaledVector(bend,l1*Math.sqrt(1-ca*ca));const C=A.clone().addScaledVector(dir,dist);
  const aim=(n,ch,from,to)=>{const cur=R.at[ch].clone().sub(R.at[n]).applyQuaternion(G[n]).normalize();const want=to.clone().sub(from).normalize();G[n].premultiply(new Q().setFromUnitVectors(cur,want))};
  aim(a,b,A,B);aim(b,k,B,C);if(leg)G[k]=(d[k]||new Q).clone().premultiply(qe([0,o.yaw||0,0]));else G[k]=G[b].clone().multiply(d[k]||new Q)}
 for(const n in R.q){const p=parent[n],Gp=p&&G[p]?G[p]:new Q;const delta=Gp.clone().invert().multiply(G[n]);loc[n]=R.P[n].clone().invert().multiply(delta).multiply(R.P[n]).multiply(R.q[n])}
 return loc}
// clip: {dur, loop, keys:[[time, pose, ease?]...], mask:'upper'?, events:{name:time}}  ease shapes the move INTO that key
const FPS=30;
export function compile(name,c,R,body){
 const parent={};for(const n in body.bones)parent[n]=body.bones[n].parent?.isBone?body.bones[n].parent.name:null;
 const K=c.keys,N=Math.max(2,Math.round(c.dur*(c.fps||FPS))+1),times=new Float32Array(N),used=new Set(['pelvis']);
 for(const[,p]of K){for(const b in p)if(b!=='root'&&b!=='ik')used.add(b);if(p.ik)for(const k in p.ik){const s=k.slice(-2);(k.startsWith('foot')?['thigh','calf','foot']:['upperarm','lowerarm','hand']).forEach(x=>used.add(x+s))}}
 const upper=/spine|clavicle|arm|hand|index|middle|ring|pinky|thumb|neck|head/;
 // every bone gets a track (so blending never leaves a limb behind); masked clips only get the upper body
 const names=Object.keys(R.q).filter(n=>/tail|arm2|hand2/.test(n)?used.has(n):c.mask==='upper'?upper.test(n):true);
 const out={};for(const n of names)out[n]=new Float32Array(N*4);const hip=new Float32Array(N*3);const last={};const Rp=R.P.pelvis.clone().invert();
 for(let i=0;i<N;i++){const t=times[i]=c.dur*i/(N-1);let a=0;while(a<K.length-2&&t>=K[a+1][0])a++;const k0=K[a],k1=K[Math.min(a+1,K.length-1)],span=k1[0]-k0[0];let u=span>0?Math.min(1,Math.max(0,(t-k0[0])/span)):1;u=(EASE[k1[2]]||EASE.io)(u);
  const d={};for(const b of used){if(!R.q[b])continue;d[b]=new Q().slerpQuaternions(k0[1][b]?qe(k0[1][b]):new Q,k1[1][b]?qe(k1[1][b]):new Q,u)}
  const s=R.legs/.96,r0=k0[1].root||[0,0,0],r1=k1[1].root||[0,0,0],root=new V(...r0).lerp(new V(...r1),u).multiplyScalar(s);
  let ik=null;const i0=k0[1].ik,i1=k1[1].ik;if(i0||i1){ik={};for(const k of new Set([...Object.keys(i0||{}),...Object.keys(i1||{})])){const x=i0?.[k],y=i1?.[k];if(!x||!y)continue;const f=j=>(x[j]+(y[j]-x[j])*u)*s;ik[k]=[f(0),f(1),f(2)];ik[k].yaw=(x[3]||0)+((y[3]||0)-(x[3]||0))*u}}
  const loc=solve(R,parent,d,root,ik);
  for(const n of names){const q=loc[n];if(last[n]&&last[n].dot(q)<0)q.set(-q.x,-q.y,-q.z,-q.w);last[n]=q;q.toArray(out[n],i*4)}
  R.pos.pelvis.clone().add(root.applyQuaternion(Rp)).toArray(hip,i*3)}
 const tr=names.map(n=>new T.QuaternionKeyframeTrack(n+'.quaternion',times,out[n]));if(c.mask!=='upper')tr.push(new T.VectorKeyframeTrack('pelvis.position',times,hip));
 return new T.AnimationClip(name,c.dur,tr)}
