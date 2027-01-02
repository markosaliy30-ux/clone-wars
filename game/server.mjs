// Static files plus rooms. The server owns: who is in a room, who has which character, who is host. Everything else is relayed.
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';import {WebSocketServer} from 'ws';
import {CAST,MAX_PLAYERS} from './src/cast.js';
const ROOT=path.dirname(fileURLToPath(import.meta.url)),PORT=+process.env.PORT||8080;
const MIME={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.json':'application/json','.glb':'model/gltf-binary','.jpg':'image/jpeg','.png':'image/png','.webp':'image/webp','.txt':'text/plain; charset=utf-8','.mp3':'audio/mpeg'};
const OPEN=/^\/(index\.html|license\.txt|dist\/[\w.-]+\.js|(models|thumbs|sounds)\/[\w\/.-]+|assets\/[\w\/.-]+)$/; // only these are served
const file=u=>path.join(ROOT,u);
const srv=http.createServer((q,r)=>{let u;try{u=decodeURIComponent(q.url.split('?')[0])}catch{r.writeHead(400).end();return}
 if(u==='/')u='/index.html';if(!OPEN.test(u)||u.includes('..')){r.writeHead(404).end('Not found');return}
 fs.stat(file(u),(e,s)=>{if(e||!s.isFile()){r.writeHead(404).end('Not found');return}
  r.writeHead(200,{'content-type':MIME[path.extname(u)]||'application/octet-stream','content-length':s.size,'cache-control':/^\/(models|thumbs|sounds)/.test(u)?'public, max-age=3600':'no-cache'});
  if(q.method==='HEAD')r.end();else fs.createReadStream(file(u)).pipe(r)})});
const rooms=new Map(),ABC='ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const code=()=>{let c;do c=Array.from({length:4},()=>ABC[Math.random()*ABC.length|0]).join('');while(rooms.has(c));return c};
const send=(w,m)=>w.readyState===1&&w.send(JSON.stringify(m));
const cast=(R,m,not)=>{const s=JSON.stringify(m);for(const p of R.players.values())if(p.ws!==not&&p.ws.readyState===1)p.ws.send(s)};
const roster=R=>({t:'room',code:R.code,host:R.host,started:R.started,mode:R.mode,players:[...R.players.values()].map(({id,name,char,ready})=>({id,name,char,ready}))});
const wss=new WebSocketServer({server:srv,maxPayload:16384});
wss.on('connection',ws=>{let R=null,me=null,budget=240;const tick=setInterval(()=>{budget=Math.min(480,budget+240)},1000);ws.alive=true;ws.on('pong',()=>ws.alive=true);
 ws.on('error',()=>{});
 ws.on('message',raw=>{if(--budget<0)return;let m;try{m=JSON.parse(raw)}catch{return}if(!m||typeof m.t!=='string')return;
  if(!R){ // not in a room yet
   if(m.t!=='make'&&m.t!=='join')return;
   if(m.t==='make'){R={code:code(),players:new Map(),host:0,next:1,started:false,mode:'practice'};rooms.set(R.code,R)}
   else{const r=rooms.get(String(m.code||'').toUpperCase());if(!r)return send(ws,{t:'err',why:'No room has that code.'});if(r.players.size>=MAX_PLAYERS)return send(ws,{t:'err',why:'That room is full.'});R=r}
   me={id:R.next++,ws,name:String(m.name||'Player').replace(/[^\p{L}\p{N} _.'-]/gu,'').trim().slice(0,16)||'Player',char:null,ready:false};R.players.set(me.id,me);R.host||=me.id;
   send(ws,{t:'you',id:me.id});cast(R,roster(R));return}
  if(m.t==='pick'){const c=m.char;if(c!==null&&(!CAST[c]||CAST[c].locked))return;for(const p of R.players.values())if(c&&p!==me&&p.char===c)return send(ws,{t:'taken',char:c,by:p.name});me.char=c;me.ready=false;return cast(R,roster(R))}
  if(m.t==='ready'){me.ready=!!m.on&&!!me.char;return cast(R,roster(R))}
  if(m.t==='mode'){if(me.id!==R.host||R.started)return;R.mode=m.mode==='episode'?'episode':'practice';return cast(R,roster(R))}
  if(m.t==='start'){if(me.id!==R.host)return;for(const p of R.players.values())if(!p.char)return send(ws,{t:'err',why:'Everyone needs a character first.'});R.started=true;return cast(R,roster(R))}
  if(m.t==='ev'){m.from=me.id;if(m.to){const p=R.players.get(m.to);if(p)send(p.ws,m)}else cast(R,m,ws)} // game traffic
 });
 ws.on('close',()=>{clearInterval(tick);if(!R)return;R.players.delete(me.id);if(!R.players.size){rooms.delete(R.code);return}if(R.host===me.id)R.host=R.players.keys().next().value;cast(R,{t:'left',id:me.id});cast(R,roster(R))})});
setInterval(()=>{for(const w of wss.clients){if(!w.alive){w.terminate();continue}w.alive=false;w.ping()}},15000);
srv.listen(PORT,()=>console.log('Clone Wars on http://localhost:'+PORT));
