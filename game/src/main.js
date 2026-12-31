import {Gfx} from './gfx.js';import {Solo,Online} from './net.js';import {Input} from './input.js';import {UI} from './ui.js';import {Sfx} from './sfx.js';import {Game} from './game.js';import {CAST} from './cast.js';import {progress} from './progress.js';
const $=i=>document.getElementById(i),test=new URLSearchParams(location.search).has('test');const gfx=new Gfx(test),input=new Input(gfx.R.domElement),ui=new UI;let net=null,game=null,playing=false,paused=false,choosing=false;
const store={get(k){try{return localStorage.getItem(k)}catch{return null}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};$('name').value=store.get('name')||'';
const name=()=>{const n=$('name').value.trim()||'Player';store.set('name',n);return n};
function home(msg=''){Sfx.silence();Sfx.pause(false);playing=false;input.on=false;document.exitPointerLock?.();net?.close();net=null;if(game){game.dispose();game=null}ui.show('home');$('herr').textContent=msg}
for(const[id,put]of[['fxv','setFx'],['ambv','setAmb']])try{const v=localStorage.getItem(id);if(v!==null&&v>=0&&v<=1)Sfx[put](+v)}catch{} // sound settings from last time
addEventListener('pointerover',e=>{const b=e.target.closest?.('button');if(b&&!b.disabled&&!b.contains(e.relatedTarget))Sfx.play('ui_hover')});addEventListener('click',e=>{if(e.target.closest?.('button')&&!e.target.closest('#pick'))Sfx.play('ui')});
async function enter(){Sfx.play('ui_start');ui.show('load');choosing=false;const first=!game;if(first){game=new Game(gfx,net,input);game.ui=ui}
 if(net.solo&&first){const taken=net.players[0].char;const mates=Object.values(CAST).filter(c=>!c.locked&&c.id!==taken&&(window.TRIAL||['c08','c02','c09']).includes(c.id)).slice(0,2);net.bots(mates)}
 await game.sync(net.players);if(first&&net.solo&&game.me)game.me.meter=100;ui.kitOf=null;gfx.apply();playing=true;resume()}
function resume(){if(paused)Sfx.play('ui_resume');Sfx.pause(false);paused=false;input.clear();input.on=true;ui.show('hud');$('hint').textContent='Esc or P for controls and settings'}
function pause(){if(!playing||paused||choosing)return;Sfx.play('ui_pause');Sfx.pause(true);paused=true;input.on=false;input.clear();document.exitPointerLock?.();ui.menu(gfx,input,Sfx,{resume,change(){choosing=true;input.on=false;lobby()},quit(){home()}})}
function lobby(){ui.picker({code:net.code,host:net.host,started:net.started||playing,players:net.players},net.id,{pick(c){Sfx.wake();Sfx.play('ui_choose');net.pick(c)},start(){Sfx.wake();if(net.solo||net.started)(net.solo&&(net.started=true),enter());else net.start()},leave(){home()}})}
function join(n){net=n;let was=false;n.on('room',()=>{if(playing&&!choosing){game.sync(n.players.filter(p=>p.char));return}if(n.started&&!was&&!choosing&&n.players.find(p=>p.id===n.id)?.char&&!n.solo){was=true;enter();return}lobby()}).on('taken',m=>ui.err(`${m.by} already has ${CAST[m.char].name}.`)).on('err',m=>ui.err(m)).on('lost',()=>home('The connection to the room was lost.'));lobby()}
$('solo').onclick=()=>{Sfx.wake();join(new Solo(name()))};
const online=async m=>{Sfx.wake();$('herr').textContent='Connecting';try{const n=new Online;await n.open({...m,name:name()});$('herr').textContent='';join(n)}catch(e){$('herr').textContent=e.message}};
$('make').onclick=()=>online({t:'make'});$('joinb').onclick=()=>online({t:'join',code:$('join').value.trim()});$('join').onkeydown=e=>{if(e.key==='Enter')$('joinb').click()};
document.addEventListener('pointerlockchange',()=>{if(!document.pointerLockElement&&playing&&!paused&&!test)pause()});
addEventListener('keydown',e=>{if((e.code==='KeyP'||e.code==='Escape')&&playing&&!e.target.closest?.('input')){if(paused&&!choosing)resume();else pause()}});
addEventListener('keydown',e=>{if(!$('pick').hidden&&progress.type(e.key)){Sfx.wake();Sfx.play('ready');lobby();ui.err('Secret code accepted. Everyone is unlocked.')}});
let last=performance.now();gfx.R.setAnimationLoop(t=>{const dt=(t-last)/1000;last=t;if(!game||(test&&window.__hold))return;if(!(paused&&net?.solo))game.frame(dt);gfx.render()});
if(test)window.T={progress,get game(){return game},gfx,input,ui,net:()=>net,
 async solo(char,{level,bots=[]}={}){if(level!=null)gfx.level=level;window.__hold=true;const n=new Solo('Tester');n.started=true;n.players[0].char=char;n.bots(bots.map(b=>CAST[b]));net=n;game=new Game(gfx,n,input);game.ui=ui;await game.sync(n.players);gfx.apply();playing=true;resume();game.mute=true;return true},
 step(sec,dt=1/60){for(let t=0;t<sec-1e-6;t+=dt)game.frame(dt)},render(){gfx.render()}};
ui.show('home');
