// One interface, two transports: Solo (no server, computer teammates) and Online (WebSocket rooms).
// send(msg,to) goes to everyone else, or to one player. on(type,fn) receives. Handlers get (data,fromId).
class Base{constructor(){this.h={};this.id=1;this.host=1;this.players=[]}on(t,f){(this.h[t]??=[]).push(f);return this}fire(t,...a){for(const f of this.h[t]||[])f(...a)}get isHost(){return this.id===this.host}}
export class Solo extends Base{
 constructor(name){super();this.solo=true;this.players=[{id:1,name,char:null,ready:false}]}
 room(){this.fire('room',{code:null,host:1,started:this.started,players:this.players})}
 pick(c){this.players[0].char=c;this.room()}
 start(){this.started=true;this.room()}
 bots(list){list.forEach((c,i)=>this.players.push({id:101+i,name:c.name,char:c.id,bot:true}))}
 send(){}close(){}
}
export class Online extends Base{
 constructor(){super()}
 open(first){return new Promise((ok,no)=>{const url=(window.GAME_SERVER||location.origin).replace(/^http/,'ws');let ws;try{ws=this.ws=new WebSocket(url)}catch(e){return no(new Error('Rooms need the game server. Practice works without it.'))}
  let done=false;const fail=setTimeout(()=>{ws.close();no(new Error('The game server did not answer.'))},8000);
  ws.onopen=()=>ws.send(JSON.stringify(first));
  ws.onerror=()=>{clearTimeout(fail);if(!done)no(new Error('Rooms need the game server. Practice works without it.'))};
  ws.onclose=()=>{clearTimeout(fail);if(done)this.fire('lost')};
  ws.onmessage=e=>{const m=JSON.parse(e.data);
   if(m.t==='you'){this.id=m.id;done=true;clearTimeout(fail);ok()}
   else if(m.t==='err'){if(!done){clearTimeout(fail);no(new Error(m.why));ws.close()}else this.fire('err',m.why)}
   else if(m.t==='room'){this.host=m.host;this.players=m.players;this.code=m.code;this.started=m.started;this.fire('room',m)}
   else if(m.t==='ev')this.fire(m.k,m.d,m.from);
   else this.fire(m.t,m)}})}
 raw(m){if(this.ws?.readyState===1)this.ws.send(JSON.stringify(m))}
 pick(char){this.raw({t:'pick',char})}ready(on){this.raw({t:'ready',on})}start(){this.raw({t:'start'})}
 send(k,d,to){this.raw({t:'ev',k,d,to})}close(){this.ws?.close()}
}
