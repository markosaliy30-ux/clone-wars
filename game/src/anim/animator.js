// Plays clips on one body: movement clips blend by speed, action clips play over the top, masked ones only on the upper body.
import * as T from 'three';import {CLIPS} from './clips.js';import {compile,measure} from './pose.js';
const compiled={}; // per character id, because heels and heights differ
export class Animator{
 constructor(id,body){this.id=id;this.body=body;const C=compiled[id]??={rest:measure(body),clips:{}};this.C=C;this.m=new T.AnimationMixer(body.obj);this.act=null;this.over=null;this.ups=[];this.loco={};this.rate=1;
  for(const n of['stand','walk','run','sprint','fall','guard_walk'])if(CLIPS[n]){const a=this.m.clipAction(this.clip(n));a.play();a.setEffectiveWeight(n==='stand'?1:0);this.loco[n]=a}this.w={stand:1}}
 clip(n){const c=CLIPS[n];if(!c){console.warn('missing clip',n);return this.clip('stand')}return this.C.clips[n]??=compile(n,c,this.C.rest,this.body)}
 has(n){return !!CLIPS[n]}
 info(n){return CLIPS[n]||CLIPS.stand}
 // opts: speed, fade, hold (stay on the last frame), loop. Returns the clip's length in seconds at that speed.
 play(n,{speed=1,fade=.07,hold=false,loop=false,out=.14}={}){const def=CLIPS[n]||{},upper=def.mask==='upper';const slot=upper?'over':'act',old=this[slot];
  const a=this.m.clipAction(this.clip(n));if(!upper&&old&&old.a!==a)old.a.fadeOut(fade);if(this.over)this.drop(fade);
  a.reset();a.setLoop(loop?T.LoopRepeat:T.LoopOnce,Infinity);a.clampWhenFinished=true;a.timeScale=speed;a.enabled=true;if(upper){this.ups=this.ups.filter(o=>o.a!==a);this.ups.push({a,n,w:0,r:1/Math.max(.01,fade)});a.setEffectiveWeight(0)}else{a.setEffectiveWeight(1);a.fadeIn(fade)}a.play();
  this[slot]={a,n,hold,loop,out,left:a.getClip().duration/speed};return a.getClip().duration/speed}
 stop(fade=.12){if(this.act){this.act.a.fadeOut(fade);this.act=null}this.drop(fade)}
 drop(fade){const o=this.over&&this.ups.find(o=>o.a===this.over.a);if(o)o.r=-1/Math.max(.01,fade);this.over=null}
 // masked clips: three.js averages by weight, so a share w of the upper body needs weight w/(1-w). Their pose is drawn on a fixed pelvis, so undo the hips' turn at the spine.
 upper(dt){for(const o of this.ups){o.w=Math.min(1,o.w+o.r*dt);if(o.w<=0){o.a.stop();o.dead=true}else o.a.setEffectiveWeight(o.w>.999?1e3:o.w/(1-o.w))}this.ups=this.ups.filter(o=>!o.dead)}
 square(){const o=this.ups[this.ups.length-1],pel=o&&CLIPS[o.n].pel;if(!pel)return;const R=this.C.rest,B=this.body.bones,d=Math.PI/180,P=R.P.pelvis,au=P.clone().invert().multiply(new T.Quaternion().setFromEuler(new T.Euler(pel[0]*d,pel[1]*d,pel[2]*d,'YXZ'))).multiply(P).multiply(R.q.pelvis);
  this.raw=B.spine_01.quaternion.clone();B.spine_01.quaternion.premultiply(new T.Quaternion().slerp(B.pelvis.quaternion.clone().invert().multiply(au),o.w))}
 update(dt,mv){ // mv: {speed, air}
  for(const s of['act','over']){const c=this[s];if(!c||c.loop)continue;c.left-=dt*this.rate;if(c.left<=c.out&&!c.hold){if(s==='over')this.drop(Math.max(.05,c.out));else{c.a.fadeOut(Math.max(.05,c.out));this.act=null}}}
  const v=mv.speed,t={stand:0,walk:0,run:0,sprint:0,fall:0};if(mv.air)t.fall=1;else if(v<.15)t.stand=1;else if(v<2){t.walk=Math.min(1,v/1.2);t.stand=1-t.walk}else if(v<5.6){t.run=Math.min(1,(v-2)/1.6);t.walk=1-t.run}else{t.sprint=Math.min(1,(v-5.6)/1.6);t.run=1-t.sprint}
  const k=1-Math.exp(-dt*12);let phase=null;const busy=this.act?.a.getEffectiveWeight()??0;
  for(const n in this.loco){this.w[n]=(this.w[n]||0)+((t[n]||0)-(this.w[n]||0))*k;const a=this.loco[n];a.setEffectiveWeight(Math.max(1e-4,this.w[n]*(1-busy)));}
  // keep the feet of walk, run and sprint in step
  const sp=CLIPS,mix=['walk','run','sprint'].filter(n=>this.w[n]>.01);if(mix.length){let len=0,sum=0;for(const n of mix){len+=sp[n].speed*sp[n].dur*this.w[n]*this.C.rest.legs/.96;sum+=this.w[n]}const cyc=v/(len/sum);this.ph=((this.ph||0)+cyc*dt*this.rate*(mv.back?-1:1)+1)%1;for(const n of['walk','run','sprint']){this.loco[n].time=this.ph*sp[n].dur;this.loco[n].timeScale=0}}
  this.upper(dt*this.rate);if(this.raw){this.body.bones.spine_01.quaternion.copy(this.raw);this.raw=null}this.m.update(dt*this.rate);this.square()}
}
