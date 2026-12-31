// Sienna, who bends time. Clock faces everywhere: strikes that tick, an echo that repeats her last move, a slow dome, a boost for a friend, a rewind, and a full stop.
import * as T from 'three';import {BANK} from '../sfx.js';import {clock,flat,bubble,MINT,PALE} from './c02_clock.js';import {direct} from '../cine.js';import {plate,warm as warmPlate,fit} from './m03_cine.js';import {pose,Ghost,warmGhost} from './c02_ghost.js';
const V=T.Vector3,UP=new V(0,1,0),out3=x=>1-(1-x)**3,out5=x=>1-(1-x)**5,io=x=>x*x*(3-2*x),clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const bell=(s,f,d,g,at=0)=>[[1,1],[2,.55],[2.4,.4],[3,.32],[4.2,.22],[5.4,.12]].forEach(([m,a])=>s.tone({f:f*m,d:d/Math.sqrt(m),g:g*a,at}));
BANK.t_tick=s=>{s.tone({f:2600,to:2100,d:.03,g:.16,type:'square'});s.tone({f:900,to:700,d:.05,g:.14,type:'triangle'})};
BANK.t_tock=s=>{s.tone({f:1700,to:1300,d:.04,g:.16,type:'square'});s.tone({f:560,to:430,d:.07,g:.2,type:'triangle'})};
BANK.t_hit=s=>{s.tone({f:210,to:60,d:.13,g:.6});s.noise({d:.06,f:2600,to:900,g:.4});s.tone({f:2300,d:.16,g:.09,type:'triangle'})};
BANK.t_wind=s=>{for(let i=0;i<7;i++)s.tone({f:1500+i*130,to:1300+i*130,d:.025,g:.1+i*.012,type:'square',at:i*i*.0098});s.noise({d:.5,f:500,to:3000,q:2,g:.12})};
BANK.t_echo=s=>{s.tone({f:150,to:40,d:.26,g:.8});s.noise({d:.14,f:2000,to:300,g:.45});bell(s,1180,.5,.13)};
BANK.t_slow=s=>{s.tone({f:620,to:70,d:1,g:.4,type:'triangle'});s.tone({f:930,to:104,d:1,g:.16,type:'sine'});s.noise({d:.8,f:1800,to:120,q:1.4,g:.25});[0,.12,.29,.52,.82].forEach(at=>s.tone({f:1900-at*900,d:.03,g:.14,type:'square',at}))};
BANK.t_fast=s=>{for(let i=0;i<12;i++)s.tone({f:1300*1.07**i,d:.025,g:.11,type:'square',at:.3*Math.sqrt(i/12)});[784,1175,1568].forEach((f,i)=>s.tone({f,d:.32,g:.14,type:'triangle',at:.12+i*.06}))};
BANK.t_snap=s=>{s.noise({d:.035,f:2400,q:1,g:.7});s.tone({f:1500,to:800,d:.03,g:.25,type:'square'})};
BANK.t_back=s=>{s.noise({d:.42,f:250,to:4200,q:1.6,g:.4});s.tone({f:120,to:980,d:.4,g:.3,type:'triangle'});for(let i=0;i<9;i++)s.tone({f:2300-i*110,d:.022,g:.12,type:'square',at:i*.042});s.tone({f:90,to:40,d:.2,g:.6,at:.4});bell(s,1568,.6,.12,.4)};
BANK.t_stop=s=>{s.tone({f:160,to:18,d:1.5,g:1});s.noise({d:1.1,f:5200,to:60,q:.7,g:.6});s.tone({f:2400,to:1500,d:.05,g:.4,type:'square'});s.tone({f:1200,to:50,d:.7,g:.3,type:'sawtooth'})};
BANK.t_chime=s=>{bell(s,262,4,.6);bell(s,392,3.2,.3,.02);bell(s,523,3,.24,.04);s.tone({f:74,to:24,d:1.3,g:1});s.noise({d:.7,f:1200,to:80,g:.6})};
const STOP=6,SLOW=5,BOOST=6,BACK=3;
const dropG=new T.SphereGeometry(1,8,6),dropM=new T.MeshStandardMaterial({color:'#dffff4',emissive:'#4fe0b4',emissiveIntensity:.35,roughness:.08,metalness:.2,transparent:true,opacity:.9});
let warm=false; // the shaders are prepared once, while loading, so the first cast does not stutter
const prepare=g=>{if(warm)return;warm=true;const o=new T.Group;o.add(clock(g.fx),bubble(g.fx));g.gfx.R.compile(o,g.gfx.cam,g.scene)};
export default {
 abilities:{
  light:{name:'Second hand',short:'Strike',cd:0,desc:'Quick, precise palm strikes. Every third one makes the enemy lose a beat.'},
  heavy:{name:'Echo',short:'Echo',cd:4.5,desc:'Turns the clock, and her last strike happens again, three times.'},
  q:{name:'Slow bubble',short:'Slow',cd:13,desc:'A dome where enemies and their attacks crawl for five seconds.'},
  e:{name:'Fast forward',short:'Speed up',cd:12,desc:'Aim at a teammate: their attacks get faster and stronger for six seconds, ultimates too. With nobody aimed at, she does it to herself.'},
  r:{name:'Rewind',short:'Rewind',cd:12,desc:'Jumps back to where she was three seconds ago, with the health she had then.'},
  ult:{name:'Stop time',short:'Stop time',desc:'The world stops. Your team does not. After her scene you have about four seconds. All the damage lands at once when time starts again.'}},
 create(k){const{p,g}=k,fx=g.fx;prepare(g);warmGhost(p);let n=0,rec=null,last=null,hist=[],hT=0,back=null,mood=null,stopped=null,film=null;const mine=()=>p.id===g.net.id;if(mine())warmPlate(g,'drain');
  const face=(m,at)=>{m.position.copy(at);m.quaternion.copy(g.gfx.cam.quaternion);return m};
  // A small clock that jumps one beat where a strike lands
  const tick=(at,{size=.5,dur=.34,turns=1/12,color=MINT}={})=>{const m=clock(fx,{color,size,rich:.6,back:.12}),b=Math.floor(Math.random()*12)/12;fx.add(m,dur,l=>{face(m,at);const s=out5(clamp(l*3.2));m.scale.setScalar(size*(.55+.45*s));m.u.big.value=b+turns*s;m.u.small.value=b*.3;m.u.blur.value=1.4*(1-s);m.u.hot.value=Math.max(0,.45-l*3);m.u.op.value=l<.45?1:1-(l-.45)/.55})};
  // A thin flash of light in the shape of a clock hand, swept through an arc
  const sweep=(at,quat,o)=>{fx.slash(at,quat,{color:MINT,radius:1.25,arc:2.6,dur:.2,width:.16,...o})};
  const near=(t,r=3.6)=>t&&t.enemy&&!t.dead&&t.pos.distanceTo(p.pos)-t.radius<r?t:null;
  const close=(c,t,dur,gapTo=.8)=>{const d=t.pos.clone().sub(p.pos).setY(0),gap=d.length()-t.solid-gapTo;if(gap>.05)c.dash(gap,dur,d)};
  const bm=new T.Matrix4,tilt=(f,roll)=>{const d=f.clone().setY(0).normalize(),z=new V(0,.62,0).addScaledVector(d,-.78).applyAxisAngle(d,roll),x=d.addScaledVector(z,-d.dot(z)).normalize();return new T.Quaternion().setFromRotationMatrix(bm.makeBasis(x,new V().crossVectors(z,x),z))};
  const swat=(t,at,side)=>{g.impact(at,{color:MINT,power:.9,dir:p.forward,sound:'t_hit'});tick(at.clone().addScaledVector(p.forward,-.12))};
  // The slow bubble
  const dome=(at,R)=>{const b=bubble(fx),f=flat(clock(fx,{size:R*.99,open:0,back:.25}),at,p.face+Math.PI),old=new Map;b.position.copy(at);let beat=0,st=0;
   g.sound('t_slow',at);fx.ring(at,{color:PALE,from:.4,to:R*1.12,dur:.45});fx.burst(at,{n:26,color:MINT,color2:PALE,speed:7,gravity:0,drag:4,size:.045,life:1.1,jitter:.6});
   const inside=q=>Math.hypot(q.x-at.x,q.z-at.z)<R&&q.y<at.y+R+1;
   fx.add(b,SLOW+.45,l=>{const t=l*(SLOW+.45),o=clamp((SLOW+.45-t)/.45),s=out5(clamp(t/.4));b.scale.setScalar(R*(.2+.8*s)*(1+.05*(1-o)));b.u.op.value=o;b.u.hot.value=Math.max(0,1-t*4)+(t>SLOW?.5*o:0)});
   fx.add(f,SLOW+.45,(l,dt)=>{const t=l*(SLOW+.45),o=clamp((SLOW+.45-t)/.45);f.u.open.value=io(clamp(t/.55))*1.01;
     // the hands drag, one heavy beat each second
     const q=Math.floor(t),fr=t-q;f.u.big.value=(q+out5(clamp(fr*2.4)))/12;f.u.small.value=f.u.big.value/12+.6;f.u.blur.value=.9*(1-clamp(fr*2));f.u.fill.value=clamp(t/SLOW);f.u.op.value=.85*o;
     if(q>beat&&q<SLOW){beat=q;g.sound('t_tock',at,{rate:.75,gain:.8})}
     // enemies that are really inside; refreshed four times a second
     st-=dt;if(st<=0&&t<SLOW){st=.25;for(const x of g.enemies)if(!x.dead&&Math.hypot(x.pos.x-at.x,x.pos.z-at.z)-x.radius*.8<R&&x.pos.y<at.y+R){g.status(p,x,{id:'slow',dur:Math.min(.55,SLOW-t+.05),mul:.18});if(Math.random()<.5)fx.burst(x.chest,{n:2,color:MINT,speed:.4,gravity:0,life:.9,size:.04,jitter:x.radius})}}
     // thrown things that do not belong to a player crawl too
     for(const s of g.shots)if(!s.p||s.p.enemy){const i=inside(s.pos)&&t<SLOW;if(i&&!old.has(s)){old.set(s,s.v.length());s.v.multiplyScalar(.18)}else if(!i&&old.has(s)){s.v.setLength(old.get(s));old.delete(s)}}});
   k.at(SLOW,()=>{g.sound('t_tick',at);fx.ring(at,{color:MINT,from:R*.7,to:R*1.25,dur:.4})})};
  // The boost on somebody: a clock racing round at their feet and a ring of ticks climbing up the body
  const haste=to=>{const f=clock(fx,{size:.95,back:.2}),r=clock(fx,{size:.62,rich:.4});let a=0,puff=0;fx.add(f,BOOST+.1,(l,dt)=>{const t=l*(BOOST+.1),on=to.has('haste')&&to.up&&!to.gone;const o=on?Math.min(clamp(t/.15),clamp((BOOST-t)/.35)):0;a+=dt*2.1;flat(f,to.pos,to.face+Math.PI,.05);f.scale.setScalar(.95*(1+.7*(1-out5(clamp(t/.35)))));f.u.big.value=a;f.u.small.value=a/12;f.u.blur.value=1.3;f.u.op.value=.95*o;f.u.hot.value=Math.max(0,1-t*3.5);
     if((puff-=dt)<0&&o>.5){puff=.09;fx.burst(to.pos.clone().setY(to.pos.y+.1),{n:1,color:MINT,color2:PALE,speed:1.8,gravity:1,dir:UP,spread:.12,life:.55,size:.035,jitter:.42,drag:.5})}});
   fx.add(r,.6,l=>{flat(r,to.pos,to.face,.1+1.9*io(l));r.scale.setScalar(.75-.15*l);r.u.big.value=l*3;r.u.small.value=l*.6;r.u.blur.value=2;r.u.op.value=l<.7?1:(1-l)/.3})};
  // Everything stands still. Runs on every computer; the enemies' own status saves up the damage.
  const shell=new T.SphereGeometry(1,40,24);
  const shots=(t,HIT)=>{const S=[
    {t:.52,from:{o:[2.75,-.35,1.12],look:[.4,0,1.36],fov:33},to:{o:[2.5,-.1,1.2],fov:29},ease:'out'},
    {t:.5,from:{o:[-.5,0,15],look:[0,0,0],fov:44,roll:0},to:{o:[-.3,0,12],fov:44,roll:5},ease:'line',ghost:true},
    {t:HIT-1.05,from:{o:[1.55,.5,1.58],look:'face',fov:21},to:{o:[1.45,.44,1.57],fov:19},ease:'line'},
    {t:.53,from:{o:[-4.2,1.7,.5],look:[6,0,2.6],fov:88,roll:-5},to:{o:[-5,1.9,.7],fov:80,roll:-2},ease:'out'}];
   // a slow glide through a world that stands still
   if(t){const b=t.type==='giant'?1:2.6;S.push({t:1.3,from:{on:'target',o:[-1.05*b,.62*b,.34],look:[0,0,.62],fov:44},to:{o:[-.62*b,-.72*b,.58],look:[0,0,.72],fov:38},on:'target',ease:'line'})}
   else S.push({t:1.3,from:{o:[4.6,2.6,.6],look:[1,0,1.4],fov:44},to:{o:[3.6,-2.4,1.5],fov:38},ease:'line'});return S};
  const stop=(at,f,foes,t)=>{const S=stopped={left:STOP},c0=at.clone().setY(at.y+1.2),p0=Math.atan2(f.x,f.z);mood?.end(.12);mood=g.arena.mood?.({grey:1,dark:.16,in:mine()?.7:.35,hold:true,dur:.5});if(mine())plate(g,p,'drain',.7,{color:MINT,order:30});g.sound('t_stop',at);fx.shake(1.1,at);if(p.id===g.net.id||at.distanceTo(g.me?.pos||at)<25)fx.hitstop(.13);
   fx.flash(c0,{color:MINT,size:1.9,dur:.16});const m=new T.Mesh(shell,fx.mat(MINT,{frag:'float e=1.-abs(dot(normalize(vN),normalize(-vP)));a=(pow(e,3.)*.9+.05)*(1.-life);c=mix(c,vec3(1.),pow(e,8.)*.7);'}));m.position.copy(c0);m.renderOrder=6;fx.add(m,.75,l=>{m.scale.setScalar(.5+44*out3(l));m.material.uniforms.life.value=l});
   for(let i=0;i<3;i++)k.at(i*.07,()=>fx.ring(at,{color:i?MINT:PALE,from:.5,to:15+i*7,dur:.7}));
   // dust and sparks hang in the air
   for(let i=0;i<14;i++){const a=i*2.4,d=2+i*.75;fx.burst(new V(at.x+Math.sin(a)*d,at.y+1.6+(i%4)*.7,at.z+Math.cos(a)*d),{n:7,color:MINT,color2:'#fff',speed:.12,gravity:0,drag:.6,size:.035,life:STOP*.95,jitter:1.7,bright:1.2})}
   const D=STOP+.75,faces=[];const add=(size,place,o)=>{const m=clock(fx,{size,open:0,...o});faces.push(m);fx.add(m,D,l=>{const t=l*D;if(S.dead){m.u.op.value=0;return}place(m,t);const q=Math.min(STOP,t),i=Math.floor(q),fr=q-i,go=t<STOP?(i+(i<STOP?out5(clamp(fr*2.6)):0))/STOP:1;m.u.open.value=io(clamp(t/.5))*1.01;m.u.big.value=go*.999;m.u.small.value=go/12+11/12;m.u.blur.value=t<STOP?.8*(1-clamp(fr*1.6)):0;m.u.fill.value=go;const e=t<STOP?0:(t-STOP)/.75;m.u.hot.value=t<STOP?Math.max(0,1-t*3):1.2*(1-e);m.u.op.value=(o.o||1)*(1-e*e);m.scale.setScalar(size*(1+.5*out3(e)))});return m};
   add(9,(m)=>flat(m,at,p0+Math.PI,.09),{o:.5,thin:.38});
   // the great clock in the sky ahead of her
   const sky=at.clone().addScaledVector(f,34).setY(at.y+8.6),big=add(6.6,m=>{m.position.copy(sky);m.rotation.set(0,p0+Math.PI,0)},{o:.8,depth:false,rich:1,thin:.8});big.renderOrder=2.6;big.material.transparent=false; // behind the fighters
   for(const e of foes.filter(e=>e.pos.distanceTo(at)<26).slice(0,5))add(e.solid+1,m=>flat(m,e.pos,p0+Math.PI,.12),{o:.8,rich:.4});
   for(let i=1;i<STOP;i++)k.at(i,()=>{if(!S.dead)g.sound(i%2?'t_tock':'t_tick',at,{rate:.6})});
   k.at(STOP-.12,()=>{if(S.dead)return;for(const e of foes)if(!e.dead&&e.status.control==null)g.hit(p,e,300,{at:e.chest,quiet:true,crit:true,meter:0})});
   // drops of dust and rain that simply stay where they were
   const tall=t?.height||2,wet=1+Math.min(1.5,Math.max(0,tall-3)*.2),N=Math.round(40+70*fx.q),dm=new T.InstancedMesh(dropG,dropM,N),o3=new T.Object3D,Ds=[],mid=t?t.pos.clone().lerp(at,.35):at.clone().addScaledVector(f,3);for(let i=0;i<N;i++){const a=i*2.4,d=1+Math.sqrt(i/N)*13;Ds.push(new V(mid.x+Math.sin(a)*d,at.y+.3+((i*.618)%1)*(5.2+Math.max(0,tall-3)*.75),mid.z+Math.cos(a)*d))}dm.frustumCulled=false;dm.userData.keep=true;let set=false;const de=fx.add(dm,STOP+.6,(l)=>{const t=l*(STOP+.6),fall=Math.max(0,t-STOP);if(set&&!fall&&!S.dead)return;set=true;Ds.forEach((v,i)=>{const s=S.dead?0:(.028+.052*((i*.37)%1))*wet*(1-fall/.6);o3.position.set(v.x,Math.max(at.y+.03,v.y-fall*fall*14),v.z);o3.scale.set(s,s*(1.25+fall*9),s);o3.updateMatrix();dm.setMatrixAt(i,o3.matrix)});dm.instanceMatrix.needsUpdate=true});de.geo={dispose:()=>dm.dispose()};
   k.at(STOP-.45,()=>{if(!S.dead&&p.up&&p.state!=='act'&&!g.cine){film=direct(g,p,{target:t&&!t.dead?t:null,letterbox:true,back:.35,shots:[{t:1.35,from:{o:[-2.5,-1.55,.62],look:[4,.2,2.3],fov:70,roll:4},to:{o:[-3.3,-1.9,.55],fov:80,roll:0},ease:'out'}]})}});
   k.at(STOP,()=>{if(S.dead)return;if(stopped===S)stopped=null;if(p.aura)p.aura.power=0;mood?.end(.45);mood=null;g.sound('t_chime',at);fx.shake(1.3,at);fx.hitstop(.12);fx.ring(at,{color:PALE,from:1,to:26,dur:.7});fx.flash(sky,{color:PALE,size:16,dur:.3});fx.burst(c0,{n:50,color:MINT,color2:'#fff',speed:16,size:.05,life:.8,gravity:-3});
     foes.forEach((e,i)=>k.at(.02+Math.min(i,6)*.045,()=>{const b=e.chest,big=e.type==='giant';g.impact(b,{color:MINT,power:big?3:2.2,sound:'t_echo'});for(let j=0;j<3;j++)sweep(b,new T.Quaternion().setFromEuler(new T.Euler(j*1.1+i,j*2.1,i*.7+j)),{radius:big?4.4:1.5,arc:3,dur:.3+.05*j,width:.1,color:j?MINT:PALE});fx.burst(b,{n:big?50:20,color:MINT,color2:'#fff',speed:big?16:9,size:.05,life:.7,jitter:e.radius*.6});fx.ring(e.pos,{color:MINT,to:e.solid+4,dur:.45})}))})};
  return{clips:['strike_1','strike_2','clock_hand','snap','rewind','stop_time','cast_point_r'],
   prep:{e(a){let to=a.ally||p;if(to.has('haste')){if(a.ally){if(p.id===g.net.id)g.say(`${to.name} is already sped up`)}else if(p.id===g.net.id)g.say('You are already sped up');return false}return{who:to.id}},
    q(a){const t=a.target,at=(t?t.pos:a.point).clone(),d=at.clone().sub(p.pos).setY(0),R=Math.max(5,(t?.radius||0)+3.6);if(d.length()>16+(t?.radius||0))d.setLength(16),at.copy(p.pos).add(d);at.y=g.col.ground(at.x,at.z,Math.max(p.pos.y,at.y)+1,.5);return{q:[+at.x.toFixed(2),+at.y.toFixed(2),+at.z.toFixed(2),+R.toFixed(1)]}},
    r(){const h=hist[0];if(!h||g.clock-h.t<.4)return false;return{h:Math.round(h.hp),b:[+h.at.x.toFixed(2),+h.at.y.toFixed(2),+h.at.z.toFixed(2),+h.face.toFixed(2)]}}},
   light(c){const i=n++%2,big=n%3===0,t=near(c.target),s=i?'l':'r';c.play('strike_'+(i+1),{chain:.25,move:.1});g.sound('swing',p.pos,{rate:1.35,gain:.8});if(t)close(c,t,.1);else c.dash(.55,.1);rec={t:0,f:[],end:.3,clip:i};
    c.at(.075,()=>{const f=p.forward;sweep(p.chest.addScaledVector(f,.1),tilt(f,i?1:-1),{radius:1.3,arc:2.9,dur:.2,width:.36})});
    c.at(.117,()=>{const at=p.bone('hand_'+s).addScaledVector(p.forward,.3);const H=g.sphere(p,at,1.05,{dmg:big?15:11.5,push:big?4:2});last={face:p.face,at:p.pos.clone(),t:g.clock};for(const h of H){swat(h.target,h.point,s);if(big){g.status(p,h.target,{id:'slow',dur:.9,mul:.45});g.sound('t_tock',h.point);tick(h.point,{size:.95,dur:.5,turns:.25})}}if(!H.length)fx.burst(at,{n:4,color:MINT,speed:2.5,dir:p.forward,life:.25,size:.03})})},
   heavy(c){const t=near(c.target,9)||null,f=p.forward,D=[24,17,12];c.play('clock_hand',{chain:.62,move:.15});g.sound('t_wind',p.pos);const old=last&&g.clock-last.t<8&&last.f?.length?last:null;if(!old)rec={t:0,f:[],end:.62,clip:2,wait:.28};if(p.aura)p.aura.power=.9;
    // a tall clock face turns with her arm
    const m=clock(fx,{size:1.25,op:0,back:.18}),r=new V(f.z,0,-f.x);fx.add(m,.8,l=>{const T0=l*.8/.483;m.position.copy(p.pos).addScaledVector(p.forward,.42).setY(p.pos.y+1.32);m.rotation.set(0,p.face+Math.PI,0);const u=clamp(T0),w=.12*u+.88*u*u*u;m.u.big.value=c.live||T0>=1?w:m.u.big.value;m.u.small.value=.4+w/12;m.u.blur.value=1.8*u;m.u.open.value=clamp(T0*2.2)*1.01;m.u.hot.value=T0>1?Math.max(0,1-(T0-1)*3):0;m.scale.setScalar(1.25*(T0>1?1+.35*out3(clamp((T0-1)/.65)):.9+.1*u));m.u.op.value=!c.live&&T0<1?0:T0>1?1-clamp((T0-1)/.62):clamp(T0*4)});
    c.at(.483,()=>{if(p.aura)p.aura.power=0;g.sound('t_tick',p.pos);fx.flash(p.bone('hand_r'),{color:MINT,size:1.1,dur:.16});fx.shake(.12,p.pos);const ps=old||last||rec,E=(old||rec);const aim=near(t,9),mid=aim?aim.pos.clone():p.pos.clone().addScaledVector(p.forward,2.1),R=(aim?aim.solid:0)+.85,f0=mid.clone().sub(p.pos).setY(0).normalize();if(!f0.lengthSq())f0.copy(p.forward);
     // the echo: images of her come from three hours of the clock and repeat the strike, each a little weaker
     [1.45,-1.5,2.85].forEach((a,i)=>k.at(.03+i*.13,()=>{const now=aim&&!aim.dead?aim.pos:mid,d=f0.clone().applyAxisAngle(UP,Math.PI+a*(aim?1:.22)),end=now.clone().addScaledVector(d,R).setY(p.pos.y>now.y+.6?p.pos.y:now.y),from=end.clone().addScaledVector(d,1.9),yaw=Math.atan2(-d.x,-d.z),F=E?.f;
      const land=()=>{const dir=d.clone().negate(),at=end.clone().addScaledVector(dir,.62).setY(end.y+1.3);const H=g.sphere(p,at,1.15,{dmg:D[i],push:3+i,stun:.25});sweep(at.clone().addScaledVector(dir,-.35),tilt(dir,i%2?.8:-.8),{radius:1.35-.12*i,dur:.22,width:.36});for(const h of H){g.impact(h.point,{color:i?MINT:PALE,power:1.6-.35*i,dir,sound:'t_echo'});tick(h.point.clone().addScaledVector(dir,-.2),{size:.85-.13*i,dur:.45,turns:.25})}if(!H.length)g.sound('swing',at,{rate:.8})};
      if(!F?.length){land();return}const G=new Ghost(fx,F[0],MINT,{solid:.12}),L=F[F.length-1].t,hit=E.hit??.117;G.at(from,yaw);let hitDone=false;k.at(hit,land);
      G.show(L+.34,(l,dt,o)=>{const t=l*(L+.34);let j=0;while(j<F.length-1&&F[j+1].t<=t)j++;o.set(F[j]);o.at(from.clone().lerp(end,out3(clamp(t/hit))),yaw);o.u.hot.value=Math.max(0,.3-Math.abs(t-hit)*3);o.u.op.value=1.05-.18*i;o.u.gone.value=clamp((t-hit-.12)/(L+.34-hit-.12))})}))})},
   q(c){const[x,y,z,R]=c.d.q,at=new V(x,y,z);c.play('cast_point_r',{chain:.34,move:.55,lock:.45});if(p.aura)p.aura.power=1;c.at(.06,()=>{const h=p.bone('hand_r');const m=clock(fx,{size:.3,rich:.4});fx.add(m,.22,l=>{const q=out3(l);face(m,h.clone().lerp(at.clone().setY(at.y+.6),q));m.scale.setScalar(.3+q*.9);m.u.big.value=-l*2;m.u.blur.value=2;m.u.op.value=1-l*.3})});c.at(.15,()=>{if(p.aura)p.aura.power=0;fx.flash(p.bone('hand_r'),{color:MINT,size:.8});k.at(.11,()=>dome(at,R))})},
   e(c){const to=g.find(c.d.who);c.play('snap',{chain:.28,move:.8});c.free=true;c.at(.133,()=>{const h=p.bone('hand_r');g.sound('t_snap',h);fx.flash(h,{color:PALE,size:.7,dur:.12});tick(h,{size:.26,dur:.3,turns:1});if(!to||!to.up)return;if(to!==p){const b=to.chest,B=fx.beam(h,b,{color:MINT,width:.035,dur:.28});const L=h.distanceTo(b),m=clock(fx,{size:.28,rich:.3});fx.add(m,.12+Math.min(.14,L*.012),l=>{face(m,h.clone().lerp(to.chest,io(l)));m.u.big.value=l*3;m.u.blur.value=2})}
     g.buff(p,to,{id:'haste',dur:BOOST,rate:1.5,dmg:1.4,speed:1.2,cdr:1.5,color:MINT,label:to===p?'Fast forward':'Sienna sped you up: faster and stronger'});k.at(to===p?0:.12,()=>{g.sound('t_fast',to.pos);haste(to);fx.flash(to.chest,{color:MINT,size:2,dur:.2});fx.burst(to.pos.clone().setY(to.pos.y+.2),{n:22,color:MINT,color2:PALE,speed:5,dir:UP,spread:.35,gravity:0,life:.6,size:.04,jitter:.4});if(to.aura){to.aura.power=1.2;k.at(.8,()=>{if(to.aura)to.aura.power=0})}})})},
   r(c){const[x,y,z,f]=c.d.b,H=hist.filter(h=>h.at),dur=.4,to=new V(x,y,z);c.play('rewind',{chain:.44,lock:.5});c.free=true;g.sound('t_back',p.pos);p.iframes=Math.max(p.iframes,.5);
    const path=[{at:p.pos.clone(),face:p.face},...H.slice().reverse()];path[path.length-1]={at:to,face:f};back={t:0,dur,path,face:f};
    fx.burst(p.chest,{n:16,color:MINT,color2:PALE,speed:3,gravity:0,life:.5,size:.04,jitter:.3});if(p.aura)p.aura.power=1.6;
    // her real poses of the last seconds, standing where she stood; each lights up as she passes through it backwards and then falls to dust
    const P=H.filter(h=>h.ps),max=[4,6,7,8][g.gfx.level]||6,pick=[];for(let i=0;i<max&&P.length;i++){const h=P[Math.round(i*(P.length-1)/Math.max(1,max-1))];if(h&&!pick.includes(h)&&!pick.some(q=>q.at.distanceTo(h.at)<.35)&&h.at.distanceTo(p.pos)>.35)pick.push(h)}
    const L=H.length;for(const h of pick){const when=dur*(1-H.indexOf(h)/Math.max(1,L-1)),G=new Ghost(fx,h.ps,MINT,{solid:.05});G.at(h.at,h.face).show(when+.55,(l,dt,o)=>{const t=l*(when+.55);o.u.op.value=t<when?.55*clamp(t/.08):1;o.u.hot.value=Math.max(0,.3-Math.abs(t-when)*2.5);o.u.gone.value=clamp((t-when-.08)/.47)})}
    // a clock behind her running backwards
    const m=clock(fx,{size:1.15,back:.1});fx.add(m,.75,l=>{const t=l*.75;m.position.copy(p.pos).addScaledVector(new V(Math.sin(p.face),0,Math.cos(p.face)),.6).setY(p.pos.y+1.25);m.rotation.set(0,p.face+Math.PI,0);const u=io(clamp(t/dur));m.u.big.value=.0-u*3;m.u.small.value=.25-u*.25;m.u.blur.value=0;m.u.fill.value=1-u;m.u.op.value=(t<dur?clamp(t*14):1-(t-dur)/.35)*clamp((m.position.distanceTo(g.gfx.cam.position)-1.6)/1.6);m.scale.setScalar(1.15*(t<dur?1:1+(t-dur)*1.4))});
    k.at(dur,()=>{if(p.aura)p.aura.power=0;const up=p.up;fx.ring(p.pos,{color:MINT,to:3,dur:.4});fx.flash(p.chest,{color:PALE,size:1.6,dur:.16});fx.burst(p.pos,{n:16,color:MINT,speed:4,gravity:0,life:.5,size:.04});fx.shake(.18,p.pos);if(up&&c.d.h>p.hp+.5)g.heal(p,p,c.d.h-p.hp)})},
   // One gesture, very exact: the hands of a clock, then the same hands from above, then her eyes. A breath. Then nothing moves but the camera.
   ult(c){const HIT=1.5,rate=p.stat('rate')||1,on=(s,f)=>c.at(s*rate,f),f=p.forward,t=c.target?.enemy&&!c.target.dead?c.target:g.foes(p.pos,30).sort((a,b)=>a.pos.distanceTo(p.pos)-b.pos.distanceTo(p.pos))[0]||null;c.play('stop_time');c.lock((HIT+.6)*rate,(HIT+1.5)*rate);fit(p,'stop_time',.7,HIT);g.buff(p,p,{id:'steady',dur:HIT+1.9,take:.2,steady:0});if(p.aura)p.aura.power=1.6;
    mood?.end(.1);mood=g.arena.mood?.({dark:.35,tint:'#1c3a34',in:.7,hold:true,dur:.3});
    film?.end();film=direct(g,p,{target:t,title:'Stop time',shots:shots(t,HIT)});
    // the ticking slows down until it is gone
    [0,.12,.27,.46,.70,1.02].forEach((at,i)=>on(at+.02,()=>{g.sound(i%2?'t_tock':'t_tick',p.pos,{rate:1.15-i*.11});if(i<5)fx.ring(p.pos,{color:MINT,from:7-i*.8,to:.5,dur:.32,opacity:.55})}));
    const hands=l=>{const e=1-(1-l)**2.2;return[e*2,e/6]};
    const sm=clock(fx,{size:.8,op:0});fx.add(sm,HIT,l=>{if(!c.live){sm.u.op.value=0;return}sm.position.copy(p.pos).addScaledVector(p.forward,-.34).setY(p.pos.y+1.52) /* behind her head, like a halo: nothing crosses her face */;sm.rotation.set(0,p.face,0);const[b,q]=hands(l);sm.u.big.value=b;sm.u.small.value=q;sm.u.blur.value=1.6*(1-l);sm.u.open.value=clamp(l*5)*1.01;sm.u.op.value=l>.66?.35:1;sm.scale.setScalar(1.06-.2*l*l)});
    // the same hands, now as wide as the street
    const fl=clock(fx,{size:10,op:0});fx.add(fl,HIT,l=>{if(!c.live){fl.u.op.value=0;return}flat(fl,p.pos,Math.atan2(f.x,f.z)+Math.PI,.08);const[b,q]=hands(l),o=clamp((l*HIT-.25)/.3);fl.u.big.value=b;fl.u.small.value=q;fl.u.blur.value=1.6*(1-l);fl.u.open.value=io(o)*1.01;fl.u.op.value=.9*o;fl.scale.setScalar(10)});
    on(HIT-.12,()=>{if(p.aura)p.aura.power=0});
    on(HIT,()=>{if(p.aura)p.aura.power=.8;const at=p.pos.clone(),foes=g.enemies.filter(e=>!e.dead);for(const e of foes)g.status(p,e,{id:'pause',dur:STOP});stop(at,f,foes,t)})},
   update(dt){if(stopped)stopped.left-=dt;
    // what she did in the last three seconds
    if(!p.up){hist.length=0;return}if((hT-=dt)<=0&&!back){hT=.1;hist.push({t:g.clock,at:p.pos.clone(),face:p.face,hp:p.hp});while(hist.length&&g.clock-hist[0].t>BACK)hist.shift()}},
   late(dt){const h=hist[hist.length-1];if(h&&!h.seen){h.seen=true;if((hist.length%3===1||hist.length<3)&&!p.hideBody){if(!hist.some(q=>q.ps&&h.t-q.t<.26))h.ps=pose(p)}}
    if(rec){rec.t+=dt;if(p.hideBody||p.state==='down')rec=null;else if(rec.t>=(rec.wait||0)){const q=pose(p);if(q){q.t=rec.t-(rec.wait||0);rec.f.push(q)}if(rec&&rec.t>=rec.end){if(rec.clip<2)last={...(last||{}),f:rec.f,t:g.clock,hit:.117};rec=null}}}
    if(back){back.t+=dt;const u=io(clamp(back.t/back.dur)),P=back.path,x=u*(P.length-1),i=Math.min(P.length-2,Math.floor(x)),a=P[i],b=P[i+1]||a,w=x-i;if(p.mine&&P.length>1){p.pos.lerpVectors(a.at,b.at,w);p.vel.set(0,0,0);p.push.set(0,0,0);p.dashV=null;p.face=p.yaw=a.face+Math.atan2(Math.sin(b.face-a.face),Math.cos(b.face-a.face))*w;p.root.position.copy(p.pos);p.root.rotation.y=p.face}if(back.t>=back.dur)back=null;if(!back)hist.length=0}},
   cancel(){if(p.aura)p.aura.power=0;if(film&&film.t<1.45){film.end();film=null}if(mood&&!stopped){mood.end(.2);mood=null}rec=null;if(back&&p.mine){p.pos.copy(back.path[back.path.length-1].at);p.vel.set(0,0,0)}back=null},
   hud(){const h=hist[0];return stopped?`Time stopped ${Math.max(0,stopped.left).toFixed(1)}`:h&&h.hp-p.hp>4?`Rewind heals ${Math.round(h.hp-p.hp)}`:''},
   end(){film?.end();mood?.end(.2);mood=null;if(stopped){stopped.dead=true;stopped=null}rec=back=null;if(p.aura)p.aura.power=0}}
 }};
