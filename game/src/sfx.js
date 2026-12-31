// All sound goes through here.
//  Sfx.play(name,{gain,pan,rate,dist,prio,mine})  one sound. Recorded sounds (sfx_map.js, files in game/sounds) win; until their file has
//                                       arrived, or when it is missing, the synth recipe of the same name in BANK plays instead.
//  Sfx.loop(name,{gain,pan,rate,dist,fade}) -> {set({gain,pan,rate,dist},seconds),stop(fadeSeconds)}   always call stop()
//  Sfx.need('m05','c08')                load the sounds of these characters early (sfx_world.js does it for everyone in the match)
//  Sfx.set(v) master, Sfx.setFx(v) effects, Sfx.setAmb(v) background; Sfx.pause(true/false); Sfx.muffle(hertz|0,seconds) dulls everything
//  Scene sounds: g.sound('c03_held',me()?null:p.pos,{mine:me()}): on 'film' they stay loud and full while everything else holds its breath
//  BANK[name]=s=>{s.tone({f,to,d,g,type,at});s.noise({d,f,to,q,g,at,type})}   synth recipes, any file may add some
import {PACKS,MAP} from './sfx_map.js';
let ctx=null,out=null,nbuf=null,N=null,hidden=false,paused=false;
export const BANK={
 swing:s=>s.noise({d:.16,f:900,to:3200,q:1.2,g:.22}),
 punch:s=>{s.tone({f:150,to:45,d:.14,g:.7});s.noise({d:.07,f:1800,to:500,g:.5})},
 heavy:s=>{s.tone({f:110,to:28,d:.4,g:.95});s.noise({d:.25,f:900,to:120,g:.6})},
 boom:s=>{s.tone({f:80,to:22,d:1,g:1});s.noise({d:1,f:600,to:60,g:.8})},
 dodge:s=>s.noise({d:.22,f:500,to:1800,g:.2}),
 step:s=>s.noise({d:.05,f:420,to:180,g:.07}),
 hurt:s=>{s.tone({f:220,to:70,d:.2,g:.5,type:'sawtooth'});s.noise({d:.1,f:700,g:.3})},
 tick:s=>s.tone({f:1500,to:1200,d:.03,g:.12,type:'square'}),
 ui:s=>s.tone({f:620,to:820,d:.07,g:.15}),
 ready:s=>[523,659,784].forEach((f,i)=>s.tone({f,d:.25,g:.2,at:i*.07,type:'triangle'})),
};
const MAXV=30,RATE=32000,clamp=(v,a,b)=>v<a?a:v>b?b:v;
const voices=[],loops=new Set,bufs={},wait={},lastVar={},lastAt={},lv={fx:1,amb:1};
// MAP[name]=[pack, gain, prio, most at once, jitter, duck, bus, [[start,length],...]]  loops: length is the loop, with spare sound on both sides
const now=()=>ctx.currentTime;
// A shared name played much slower means something heavier: use the recording made for that instead of a slowed-down light one
const ALT={swing:[[.72,'swing_h',1.55],[.95,'swing_m',1.15]],punch:[[.85,'punch_m',1.1]],heavy:[[.75,'slam',1.25]]};
// ---- files ----
function need(k){const P=PACKS[k];if(!P||typeof fetch!=='function')return Promise.resolve();return wait[k]??=(async()=>{try{const r=await fetch('sounds/'+P.f);if(!r.ok)throw new Error(r.status);const a=await r.arrayBuffer();
  let b;try{const O=window.OfflineAudioContext||window.webkitOfflineAudioContext,o=new O(1,1,P.r||RATE);b=await new Promise((y,n)=>{const q=o.decodeAudioData(a.slice(0),y,n);q?.then?.(y,n)})}catch(e){if(!ctx)throw e;b=await ctx.decodeAudioData(a)}
  // each file starts with a tiny click at .1 s: browsers add different amounts of silence, this measures how much
  const c=b.getChannelData(0),n=Math.min(c.length,b.sampleRate*.2|0);let m=0,at=0;for(let i=0;i<n;i++){const v=Math.abs(c[i]);if(v>m){m=v;at=i}}b.off=m>.2?at/b.sampleRate-.1:0;bufs[k]=b;for(const l of[...loops])l.begin()}catch(e){bufs[k]=null;console.info?.('sound file missing, using synth:',P.f)}})()}
// ---- mixer, made once: voices -> lo | hi | mid | far -> limiter -> volume; lo+hi also feed one shared reverb; background and menus have their own way in
function build(){const G=(v,to)=>{const g=ctx.createGain();g.gain.value=v;if(to)g.connect(to);return g},lpf=(f,to)=>{const l=ctx.createBiquadFilter();l.type='lowpass';l.frequency.value=f;l.Q.value=.3;l.connect(to);return l};
 const vol=Sfx.g=G(Sfx.vol,ctx.destination),lim=ctx.createDynamicsCompressor();lim.threshold.value=-9;lim.knee.value=5;lim.ratio.value=14;lim.attack.value=.002;lim.release.value=.16;const post=G(.92,vol);lim.connect(post);
 const dull=lpf(20000,lim),loud=G(1.02,dull),world=G(1,loud),fx=G(lv.fx,world),film=G(1,fx),calm=G(1,fx),still=lpf(20000,calm),lo=G(1,still),hi=G(1,still),mid=lpf(4200,lo),far=lpf(1300,lo),duck=G(1),amb=G(lv.amb,world),calmA=G(1,amb),ui=G(1.2,vol);duck.connect(calmA);
 const wet=G(.16),pre=ctx.createDelay(.1);pre.delayTime.value=.018;pre.channelCount=1;pre.channelCountMode='explicit';const farw=G(.35);far.connect(farw).connect(pre);lo.connect(wet);hi.connect(wet);wet.connect(pre);
 // a street of broken stone: short, darkening, a few early slaps from the walls
 try{const sr=ctx.sampleRate,len=1.1*sr|0,ir=ctx.createBuffer(2,len,sr);for(let c=0;c<2;c++){const d=ir.getChannelData(c);let y=0;for(let i=0;i<len;i++){const t=i/len,k=.55*(1-t)**2+.05;y+=k*((Math.random()*2-1)*Math.exp(-6.5*t)-y);d[i]=y*.5}for(const[t,g]of[[.013,.5],[.029,.38],[.047,.3],[.083,.2]])d[(t+c*.004)*sr|0]+=g}const cv=ctx.createConvolver();cv.buffer=ir;pre.connect(cv).connect(still);cv.normalize=true}catch{}
 N={film,calm,calmA,still,vol,lim,dull,world,fx,lo,hi,mid,far,duck,amb,ui,wet};
 nbuf=ctx.createBuffer(1,ctx.sampleRate,ctx.sampleRate);const d=nbuf.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;out=lo}
const bus=(b,prio,dist)=>b==='ui'?N.ui:b==='amb'?N.duck:b==='film'?N.film:dist>34&&prio<3?N.far:dist>15&&prio<3?N.mid:prio>1?N.hi:N.lo;
function drop(v,f=.03){const i=voices.indexOf(v);if(i>=0)voices.splice(i,1);if(v.dead)return;v.dead=true;try{v.g.gain.cancelScheduledValues(now());v.g.gain.setTargetAtTime(0,now(),f/3);v.src.stop(now()+f*1.6)}catch{}}
// Room for one more? Same sound: at most `most`. All together: at most MAXV, the least important and oldest goes first.
function room(n,prio,most,gain){const t=now();if(t-(lastAt[n]||-1)<.016)return false;let same=0,old=null;for(const v of voices)if(v.n===n){same++;if(!old||v.gain*(1-(t-v.t)*.5)<old.gain*(1-(t-old.t)*.5))old=v}if(same>=most){if(t-old.t<.05&&old.gain>=gain)return false;drop(old)}
 if(voices.length>=MAXV){let w=null;for(const v of voices)if(!w||v.prio<w.prio||v.prio===w.prio&&v.t<w.t)w=v;if(w.prio>prio)return false;drop(w)}lastAt[n]=t;return true}
// Many small sounds in the same moment get quieter together, so eight fighters do not become mush
function crowd(prio){if(prio>1)return 1;const t=now();let m=0;for(const v of voices)if(v.prio<2&&t-v.t<.18)m++;return 1/(1+m*.13)}
function duckTo(k,sec){const t=now();for(const[g,a]of[[N.duck.gain,k*.6],[N.lo.gain,k]]){g.cancelScheduledValues(t);g.setTargetAtTime(a,t,.03);g.setTargetAtTime(1,t+sec,.35)}}
// The held breath of a scene: everything except the scene's own sounds sinks away, until the next scene sound says it is over (or the time runs out)
let hushed=0;function hush(sec,hz=500,level=.05){if(!N)return;const t=now(),on=sec>0;if(!on&&!hushed)return;if(on&&level<.1)for(const v of[...voices])if(MAP[v.n]?.[6]==='film')drop(v,.07);hushed=on?1:0;const k=on?.05:.012,set=(p,v,back)=>{p.cancelScheduledValues(t);p.setTargetAtTime(v,t,k);if(on)p.setTargetAtTime(back,t+sec,.25)};set(N.calm.gain,on?level:1,1);set(N.calmA.gain,on?level:1,1);set(N.still.frequency,on?hz:20000,20000)}
const panner=(pan,to)=>{if(!ctx.createStereoPanner){const g=ctx.createGain();g.connect(to);return g}const p=ctx.createStereoPanner();p.pan.value=clamp(pan,-1,1);p.connect(to);return p};
export const Sfx={vol:.6,
 wake(){if(ctx){if(!hidden)ctx.resume();return}try{ctx=new(window.AudioContext||window.webkitAudioContext)({latencyHint:'interactive'})}catch{try{ctx=new AudioContext()}catch{return}}build();if(paused)N.world.gain.value=0;for(const k of['ui','core','amb'])need(k);for(const l of[...loops])l.begin()},
 set(v){this.vol=v;if(this.g){this.g.gain.cancelScheduledValues(now());this.g.gain.value=v}},
 setFx(v){lv.fx=v;if(N)N.fx.gain.value=v},setAmb(v){lv.amb=v;if(N)N.amb.gain.value=v},get fx(){return lv.fx},get amb(){return lv.amb},
 need(...k){return Promise.all(k.map(need))},
 has(n){return !!(MAP[n]&&bufs[MAP[n][0]])},
 // gain 0..1, pan -1..1, dist metres from the camera (quieter is up to the caller, duller happens here), prio 0..3, mine:false = a friend's sound
 play(n,{gain=1,pan=0,rate=1,dist=0,prio,mine}={}){if(!ctx||hidden||gain<.02||!(gain<9))return;if(ALT[n]&&bufs.core)for(const[r,m,k]of ALT[n])if(rate<r){n=m;rate*=k;break}const M=MAP[n],B=BANK[n];if(!M&&!B)return;let P=prio??(M?M[2]:1);const b=M?M[6]:0;if(paused&&b!=='ui')return;if(mine===false){gain*=.8;P=Math.max(0,P-1)}
  const buf=M&&bufs[M[0]];if(M&&!buf)need(M[0]);if(!buf&&!B)return;if(!room(n,P,M?M[3]:4,gain))return;gain*=crowd(P);if(M&&M[5]&&gain>.15&&mine!==false)duckTo(1-M[5],M[7][0][1]*.6);
  if(M&&M[8]!=null&&mine!==false)hush(...[].concat(M[8]));const p=panner(pan,bus(b,P,dist));if(!buf)return synth(n,p,gain,rate,P);
  const L=M[7],jit=M[4];let i=L.length>1?Math.random()*(L.length-1)|0:0;if(L.length>1&&i>=(lastVar[n]??L.length))i++;lastVar[n]=i;const[st,len]=L[i];
  const s=ctx.createBufferSource(),g=ctx.createGain(),r=clamp(rate*(1+(Math.random()*2-1)*jit),.2,4);s.buffer=buf;s.playbackRate.value=r;g.gain.value=gain*M[1]*(jit?1-Math.random()*.16:1);s.connect(g).connect(p);s.start(now(),Math.max(0,st+buf.off),len);
  const v={n,src:s,g,prio:P,gain,t:now()};voices.push(v);s.onended=()=>{v.dead=true;const i=voices.indexOf(v);if(i>=0)voices.splice(i,1);p.disconnect()};return{stop(f=.08){drop(v,f)},set({gain:q}={}){if(q!=null&&!v.dead)g.gain.setTargetAtTime(q*M[1],now(),.05)}}},
 // A sound that keeps going until stop(). Works before its file has arrived: it fades in when it does.
 loop(n,{gain=1,pan=0,rate=1,dist=0,fade=.15}={}){const M=MAP[n],o={gain,pan,rate,dist};let s=null,g,p,over=false;
  const h={n,o,get on(){return !!s},begin(){if(s||over||!ctx||!M)return;const buf=bufs[M[0]];if(!buf){need(M[0]);return}let c=0;for(const l of loops)if(l.on)c++;if(c>=16)return;const[st,len]=M[7][Math.random()*M[7].length|0],a=st+buf.off;p=panner(o.pan,bus(M[6],M[2],o.dist));g=ctx.createGain();g.gain.value=0;g.gain.setTargetAtTime(o.gain*M[1],now(),fade/3+.004);s=ctx.createBufferSource();s.buffer=buf;s.loop=true;s.loopStart=a;s.loopEnd=a+len;s.playbackRate.value=o.rate;s.connect(g).connect(p);s.start(now(),a+Math.random()*len*(M[4]?1:0))},
   set(q={},sec=.08){Object.assign(o,q);if(!s)return h.begin();const t=now(),k=sec/3+.002;if(q.gain!=null)g.gain.setTargetAtTime(o.gain*M[1],t,k);if(q.pan!=null&&p.pan)p.pan.setTargetAtTime(clamp(o.pan,-1,1),t,k);if(q.rate!=null)s.playbackRate.setTargetAtTime(clamp(o.rate,.2,4),t,k)},
   stop(f=.2){if(over)return;over=true;loops.delete(h);if(!s)return;const q=s,P=p;try{g.gain.cancelScheduledValues(now());g.gain.setTargetAtTime(0,now(),f/3+.004);q.stop(now()+f*1.7+.03);q.onended=()=>P.disconnect()}catch{}s=null}};
  loops.add(h);h.begin();return h},
 hush, // hush(seconds,hertz,level), hush(0) ends it. Scene sounds (way out 'film' in the map) do it by themselves
 // the caster fell: the scene's music must not play on
 cutFilm(){hush(0);for(const v of[...voices])if(MAP[v.n]?.[6]==='film')drop(v,.35)},
 // Everything except menu sounds goes silent; one-shots end, loops wait
 pause(on){on=!!on;if(on===paused)return;paused=on;if(!ctx)return;const t=now();N.world.gain.cancelScheduledValues(t);N.world.gain.setTargetAtTime(on?0:1,t,on?.03:.08);if(on)for(const v of[...voices])if(!MAP[v.n]||MAP[v.n][6]!=='ui')drop(v,.12)},
 // Leaving the match: no loop may survive
 silence(){for(const l of[...loops])l.stop(.15);for(const v of[...voices])if(!MAP[v.n]||MAP[v.n][6]!=='ui')drop(v,.15);hush(0);this.muffle(0,.1);this.space(0)},
 muffle(f=0,sec=.3){if(N)N.dull.frequency.setTargetAtTime(clamp(f||20000,80,20000),now(),sec/3+.005)},
 space(k=0){if(N)N.wet.gain.setTargetAtTime(k?.5:.16,now(),.15)}, // 1 = inside a tunnel
 stats(){return{voices:voices.length,loops:[...loops].filter(l=>l.on).length,waiting:loops.size,packs:Object.keys(bufs).filter(k=>bufs[k]),missing:Object.keys(bufs).filter(k=>!bufs[k]),paused,hidden}}
};
function synth(n,p,gain,rate,P){const t0=now();let end=.05;const e0=ctx.createGain();e0.connect(p);const env=(g,d,at)=>{const e=ctx.createGain(),t=t0+at;end=Math.max(end,at+d);e.gain.setValueAtTime(1e-4,t);e.gain.linearRampToValueAtTime(g*gain,t+.004);e.gain.exponentialRampToValueAtTime(1e-4,t+d);e.connect(e0);return e};
 BANK[n]({tone({f,to=f,d=.2,g=.5,type='sine',at=0}){const o=ctx.createOscillator();o.type=type;o.frequency.setValueAtTime(f*rate,t0+at);o.frequency.exponentialRampToValueAtTime(Math.max(10,to*rate),t0+at+d);o.connect(env(g,d,at));o.start(t0+at);o.stop(t0+at+d+.02)},
  noise({d=.2,f=1000,to=f,q=.8,g=.4,at=0,type='bandpass'}){const b=ctx.createBufferSource(),l=ctx.createBiquadFilter();b.buffer=nbuf;b.loop=true;l.type=type;l.Q.value=q;l.frequency.setValueAtTime(f*rate,t0+at);l.frequency.exponentialRampToValueAtTime(Math.max(20,to*rate),t0+at+d);b.connect(l).connect(env(g,d,at));b.start(t0+at,Math.random());b.stop(t0+at+d+.02)}});
 // a silent source marks the end, so synth sounds count towards the limits too
 const s=ctx.createConstantSource?ctx.createConstantSource():ctx.createOscillator(),z=ctx.createGain();z.gain.value=0;s.connect(z).connect(e0);s.start(t0);s.stop(t0+end+.03);const v={n,src:s,g:e0,prio:P,gain,t:t0};voices.push(v);s.onended=()=>{v.dead=true;const i=voices.indexOf(v);if(i>=0)voices.splice(i,1);p.disconnect()};return{stop(f=.08){drop(v,f)},set(){}}}
if(typeof document!=='undefined'){document.addEventListener('visibilitychange',()=>{hidden=document.hidden;if(ctx)hidden?ctx.suspend():ctx.resume()});
 // fetch the small packs once the page itself is done, so nothing waits for them
 const go=()=>setTimeout(()=>need('ui').then(()=>need('core')),400);document.readyState==='complete'?go():addEventListener('load',go)}
