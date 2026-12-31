// Film strips of the real game, stepped exactly, so results are the same on any machine.
// node tools/shot.mjs --char c08 --do "light@0,light@.35" --at 0,.05,.1,.15,.2,.3 --out /tmp/x.png
//  --do   list of slot@time to press (slot~time@time to hold: "q~1.2@0"), or dodge/jump/fwd~2 (walk)/sprint~2
//  --cam  game | side | front | back | wide | top | "x,y,z" (offset from the fighter; looks at the chest)
//  --near dummy|giant|grunt|none  stand in front of that target (default dummy)   --dist metres from it
//  --bots c02,c09   --level 0..3 (default 0)  --size 480x400  --cols 6  --eval "js run before the strip, T.game available"
//  --clip name   just play one animation clip   --hud 1 also shows the page (one frame only)
import {createRequire} from 'node:module';import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const {chromium}=createRequire(import.meta.url)('playwright');const A={};for(let i=2;i<process.argv.length;i+=2)A[process.argv[i].slice(2)]=process.argv[i+1];
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),JSF=process.env.OUT||'dist/game.js';
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u==='/')u='/index.html';if(u==='/dist/game.js')u='/'+JSF;const f=u.startsWith('//')?u.slice(1):path.join(ROOT,u);fs.readFile(f,(e,b)=>{if(e)return r.writeHead(404).end();r.writeHead(200,{'content-type':u.endsWith('.js')?'text/javascript':u.endsWith('.html')?'text/html':'application/octet-stream'}).end(b)})});await new Promise(k=>srv.listen(0,k));
const [w,h]=(A.size||'480x400').split('x').map(Number),b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),pg=await b.newPage({viewport:{width:w,height:h}});let bad=0;
pg.on('pageerror',e=>{bad++;console.log('PAGE ERROR',e.stack?.slice(0,600)||e.message)});pg.on('console',m=>{if(['error','warning'].includes(m.type())&&!/GPU stall|fonts\.g|ERR_|GL Driver/.test(m.text())){console.log(m.type(),m.text().slice(0,300))}});
await pg.route(/fonts\.g/,r=>r.abort());await pg.goto(`http://localhost:${srv.address().port}/?test`);await pg.waitForFunction('window.T');
const res=await pg.evaluate(async A=>{const T=window.T;await T.solo(A.char||'c08',{level:+(A.level??0),bots:A.bots?A.bots.split(','):[]});const g=T.game,p=g.me;p.meter=100;for(const q of g.players)q.idle=q!==p;
 const type=A.near||'dummy',e=type==='none'?null:g.enemies.filter(e=>e.type===type)[type==='dummy'?1:0];if(e){const d=+(A.dist||(type==='giant'?6:1.5)),dir=e.home.clone().setY(0).normalize().multiplyScalar(-1);if(type==='grunt'){for(const x of g.enemies)if(x.type==='grunt'&&x!==e)x.dead=true,x.t=-99}p.pos.copy(e.pos).addScaledVector(dir,d+(type==='giant'?0:0));p.pos.y=g.col.ground(p.pos.x,p.pos.z,60,0)}
 const look=e?Math.atan2(e.pos.x-p.pos.x,e.pos.z-p.pos.z):p.face;p.face=p.yaw=look;g.camYaw=look+Math.PI;g.players.filter(q=>q!==p).forEach((q,i)=>{const s=p.forward,r=s.clone().set(s.z,0,-s.x);q.pos.copy(p.pos).addScaledVector(r,(i%2?-1:1)*(2+i)).addScaledVector(s,-1);q.pos.y=p.pos.y;q.face=q.yaw=look});g.snapCam=true;
 if(e&&!A.bots)for(const x of g.enemies)if(x!==e&&x.type==='dummy'){x.pos.y=-50;x.dead=true}
 if(A.eval)await (0,eval)('(async()=>{'+A.eval+'})()');T.step(.6);if(A.near!=='none')p.face=p.yaw=look;
 const acts=(A.do||'').split(',').filter(Boolean).map(s=>{const m=s.match(/^(\w+)(?:~([\d.]+))?(?:@([\d.]+))?$/);return{k:m[1],hold:+(m[2]||.05),t:+(m[3]||0)}}),at=(A.at||'0,.1,.2,.3,.4,.5').split(',').map(Number),W=innerWidth,H=innerHeight,cols=Math.min(+(A.cols||6),at.length);
 const sheet=document.createElement('canvas');sheet.width=W*cols;sheet.height=H*Math.ceil(at.length/cols);const x=sheet.getContext('2d');const K={fwd:'f',back:'b',left:'l',right:'right'};let t=0;const f=p.forward,r=f.clone().set(-f.z,0,f.x),base=p.pos.clone();
 if(A.clip)p.anim.play(A.clip,{hold:true});
 const pose=()=>{const c=g.gfx.cam,m=A.cam||'side';if(m==='game')return;const o={side:[3.4,1.2,.6],front:[1,1.3,3.4],back:[-1.2,1.7,-3.6],wide:[7,4,-3],top:[1,8,-3]}[m]||m.split(',').map(Number);const P=A.fixed?base:p.pos;c.position.copy(P).addScaledVector(r,o[0]).addScaledVector(f,o[2]);c.position.y+=o[1];c.lookAt(P.x,P.y+1,P.z);c.updateMatrixWorld()};
 for(let i=0;i<at.length;i++){while(t<at[i]-1e-6){for(const a of acts){if(!a.on&&t>=a.t-1e-6){a.on=true;T.input.press(K[a.k]||a.k)}if(a.on&&!a.off&&t>=a.t+a.hold){a.off=true;T.input.lift(K[a.k]||a.k)}}T.step(1/60);t+=1/60}pose();g.fx.update(0);T.render();x.drawImage(T.gfx.R.domElement,(i%cols)*W,(i/cols|0)*H,W,H);g.camera(0);x.fillStyle='#fff';x.font='16px sans-serif';x.fillText(at[i].toFixed(2)+'s',8,20)}
 return{img:sheet.toDataURL('image/jpeg',.88),info:{calls:T.gfx.R.info.render.calls,tris:T.gfx.R.info.render.triangles,hp:p.hp,foe:e&&Math.round(e.maxHp-e.hp)+' damage dealt'}}},A);
const out=A.out||'/tmp/strip.jpg';if(A.hud)await pg.screenshot({path:out});else fs.writeFileSync(out,Buffer.from(res.img.split(',')[1],'base64'));console.log(out,JSON.stringify(res.info),bad?bad+' PAGE ERRORS':'no page errors');await b.close();srv.close();process.exit(bad?1:0);
