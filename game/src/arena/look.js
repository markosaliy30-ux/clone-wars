// Sky, light, air and ambient effects. Owned by the arena look agent. Parts: look_sky.js (sky, haze, room light), look_air.js (smoke, fire, embers, mood).
import * as T from 'three';import {SUN,installFog,makeSky,envMap} from './look_sky.js';import {groundSmoke,plumes,flames,fireGlow,embers,skyline,blobs,grade,murk,vignette} from './look_air.js';
installFog();
const V=T.Vector3;
// Spots for small fires when the layout gives none (g.arena.fires = [[x,y,z,size],...]); y is found from the collision world
const FIRES=[[-9,-7,1],[13,-14,1.2],[-17,-22,1.4],[8,-34,1.1],[-6,-46,1.5],[24,-4,1],[-26,6,1.2],[16,20,1.1],[-12,24,1.3],[34,14,1.4],[-38,-12,1.3],[3,42,1.4],[40,-30,1.5],[-34,34,1.2]];
export function buildLook(g,root){const S=g.scene,R=g.gfx.R,u={t:{value:0},px:{value:720},mood:{value:new T.Vector4(1,1,1,0)},grey:{value:0},lift:{value:new T.Color(0,0,0)},bolt:{value:new T.Vector4(0,.5,1,0)}};
 S.background=null;S.fog=new T.Fog('#ffffff',.0125,.93);S.environment=envMap(R);S.environmentIntensity=.5;R.setClearColor('#8a7f7c');
 const hemi=new T.HemisphereLight('#c3cfe6','#80644f',1.25),sun=new T.DirectionalLight('#ffd6b2',2.6),hero=new T.DirectionalLight('#fff0e2',1.15),cool=new T.DirectionalLight('#a9c4f2',.55);
 root.add(hemi,sun,sun.target,hero,hero.target,cool,cool.target);const sd=new V(SUN.x,.62,SUN.z).normalize(),CD=new V(.8,.95,.45);
 sun.castShadow=true;sun.shadow.bias=-.0005;sun.shadow.normalBias=.035;
 const sky=makeSky(u),far=skyline(),smoke=groundSmoke(u),plume=plumes(u),fire=flames(u),glow=fireGlow(u),dust=embers(u),blob=blobs(u),over=grade(u),mk=murk(u),vig=vignette();root.add(sky,far,smoke,plume,fire,glow,dust,blob,over,mk,vig);
 let fires=null,L=g.gfx.L,half=22,moods=[],on=false,next=9,flash=0,fl=null,span=0;const base=[hemi.intensity,sun.intensity,hero.intensity,cool.intensity];
 const setFires=f=>{fires=f;plume.set(f);fire.set(f);glow.set(f.filter(q=>q[1]<3).map(q=>[q[0],0,q[2],q[3]]));dust.set(f,[110,200,340,520][L.detail])};
 // Lights that follow the view: the hero light always comes over the camera's left shoulder, so a face or a back is never lost in the dark
 const q=new T.Quaternion,a=new V;const prev=S.onBeforeRender;S.onBeforeRender=(r,s,cam)=>{cam.getWorldQuaternion(q);a.set(-.55,.35,.75).applyQuaternion(q);a.y=Math.max(.25,a.y+.25);cam.getWorldPosition(hero.target.position);hero.position.copy(hero.target.position).add(a);hero.updateMatrixWorld();hero.target.updateMatrixWorld();u.px.value=r.domElement.height};
 // shadow box: centre moves in whole shadow pixels, so edges never crawl
 const X=new V().crossVectors(new V(0,1,0),sd).normalize(),Y=new V().crossVectors(sd,X),c=new V,f=new V;
 function shadow(p,cam){const m=sun.shadow.mapSize.x,k=half*2/m;f.set(0,0,-1).applyQuaternion(cam.quaternion).setY(0);if(f.lengthSq()>.01)f.normalize();c.copy(p).addScaledVector(f,half*.35);const x=Math.round(c.dot(X)/k)*k,y=Math.round(c.dot(Y)/k)*k,z=Math.round(c.dot(sd));c.set(0,0,0).addScaledVector(X,x).addScaledVector(Y,y).addScaledVector(sd,z);sun.target.position.copy(c);sun.position.copy(c).addScaledVector(sd,75)}
 const tint=new T.Color,W=new T.Color;
 function moodStep(dt){let d=0,gr=0;tint.setRGB(0,0,0);let w=0;for(let i=moods.length-1;i>=0;i--){const m=moods[i];m.t+=dt;let k;if(m.t<m.in)k=m.t/m.in;else if(m.hold===true||m.t<m.in+m.hold)k=1;else{k=1-(m.t-m.in-(m.hold===true?0:m.hold))/m.out;if(k<=0){moods.splice(i,1);continue}}k=k*k*(3-2*k)*(m.from??1);m.k=k;d=1-(1-d)*(1-m.dark*k);gr=Math.max(gr,m.grey*k);if(m.tint){tint.r+=m.tint.r*k;tint.g+=m.tint.g*k;tint.b+=m.tint.b*k;w+=k}}
  const live=moods.length>0;if(live&&!on)front();on=live;over.set(live,gr>.003);mk.visible=live&&d>.02;const v=1-.82*d,M=u.mood.value;W.setRGB(1,1,1);if(w>0){tint.multiplyScalar(1/w);const mx=Math.max(tint.r,tint.g,tint.b,.01);W.setRGB(1-(1-tint.r/mx)*.72*Math.min(1,w),1-(1-tint.g/mx)*.72*Math.min(1,w),1-(1-tint.b/mx)*.72*Math.min(1,w))}M.set(W.r*v,W.g*v,W.b*v,d);u.grey.value=gr;u.lift.value.setRGB(.13,.145,.18);if(w>0)u.lift.value.lerp(tint.multiplyScalar(.30/Math.max(tint.r,tint.g,tint.b,.01)),Math.min(1,w));u.lift.value.multiplyScalar(d*(1-.4*gr));
  sun.intensity=base[1]*(1-.3*d);cool.intensity=base[3]*(1+3.5*d);hero.intensity=base[2]*(1+.7*d);S.environmentIntensity=.5*(1-.15*d)}
 // fighters, enemies and what they carry are drawn after the mood overlay, so they stay lit
 function front(){for(const l of[g.players,g.enemies])for(const e of l)e.root?.traverse(o=>{if(o.isMesh&&o.renderOrder===0)o.renderOrder=3})}
 return{fires:setFires,
  setLevel(l){L=l;sun.castShadow=!!L.shadow;half=[22,22,27,32][L.detail];Object.assign(sun.shadow.camera,{left:-half,right:half,top:half,bottom:-half,near:1,far:170});sun.shadow.camera.updateProjectionMatrix();
   if(L.shadow&&sun.shadow.mapSize.x!==L.shadow){sun.shadow.mapSize.set(L.shadow,L.shadow);sun.shadow.map?.dispose();sun.shadow.map=null}
   blob.material.uniforms.s.value=L.shadow?.6:.85;smoke.geometry.instanceCount=[10,18,28,40][L.detail];vig.visible=L.detail>0;const s=sky.material;if(!!s.defines.FINE!==L.detail>0){if(L.detail>0)s.defines.FINE=1;else delete s.defines.FINE;s.needsUpdate=true}
   if(fires)setFires(fires)},
  update(dt,t,cam){u.t.value+=dt;if(!fires)over.warm(R,cam),setFires(g.arena?.fires?.length?g.arena.fires:FIRES.map(([x,z,s])=>[x,g.col.ground(x,z,1.5,0),z,s]).filter(([x,y,z])=>!g.col.push(new V(x,y,z),.2,1.5,.1)));
   shadow(g.me?.pos||cam.position,cam);cool.target.position.set(0,0,0);cool.position.copy(CD);blob.update(g);if(moods.length||on)moodStep(dt);
   // distant lightning: two soft pulses inside a cloud every 14 to 34 seconds
   if((next-=dt)<0){next=14+Math.random()*20;const z=(.4+Math.random()*3.2)-.6;u.bolt.value.set(Math.cos(z),.28+Math.random()*.25,Math.sin(z),0);a.copy(u.bolt.value).normalize();u.bolt.value.set(a.x,a.y,a.z,0);flash=1.1}
   if(flash>0){flash-=dt;const x=1.1-flash;u.bolt.value.w=Math.max(0,Math.exp(-((x-.1)**2)*260)*.7+Math.exp(-((x-.36)**2)*60)-.01)*.8}},
  // Powers may change the whole world for a moment while the fighters stay lit. Times in seconds.
  // mood({dark:0..1, tint:'#hex', grey:0..1, in:.15, hold:0, dur:1}) = fade in, stay for hold (true = until ended), then return; dur is the whole length unless hold is given, then it is the way back.
  // Returns {end(sec)} to stop it early. Several at once blend.
  mood(o={}){const i=o.in??.15,m={t:0,dark:Math.max(0,Math.min(1,o.dark??(o.grey?.15:o.tint?.25:0))),grey:Math.max(0,Math.min(1,+o.grey||0)),tint:o.tint?new T.Color().setStyle(o.tint,T.LinearSRGBColorSpace):null,in:Math.max(.01,i)};
   if(o.hold!=null){m.hold=o.hold;m.out=Math.max(.05,o.dur??.5)}else{const d=Math.max(.2,o.dur??1);m.out=Math.max(.1,Math.min(.6,d*.4));m.hold=Math.max(0,d-m.in-m.out)}
   moods.push(m);return{end(s=.4){if(!moods.includes(m)||m.t>=1e6)return;m.from=m.k??0;m.in=.001;m.hold=0;m.t=.001;m.out=Math.max(.05,s)}}},
  dispose(){S.onBeforeRender=prev;S.fog=null;S.environment=null;over.free();for(const o of[sky,far,smoke,plume,fire,glow,dust,blob,mk,vig]){if(o!==vig&&o!==mk)o.geometry.dispose();o.material.dispose()}sun.shadow.map?.dispose()}}}
