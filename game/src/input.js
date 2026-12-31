// Mouse and keyboard, plus a keyboard-only way to turn the camera and attack for trackpads. Change keys in MAP.
export const MAP={KeyW:'f',KeyS:'b',KeyA:'l',KeyD:'r',ShiftLeft:'sprint',ShiftRight:'sprint',Space:'dodge',KeyV:'jump',KeyC:'drop',KeyQ:'q',KeyE:'e',KeyR:'r2',KeyF:'ult',Tab:'lock',KeyJ:'light',KeyK:'heavy',ArrowLeft:'tl',ArrowRight:'tr',ArrowUp:'tu',ArrowDown:'td'};
export const KEYNAMES={light:'Click / J',heavy:'Right click / K',q:'Q',e:'E',r:'R',ult:'F'};
export class Input{
 constructor(el){this.el=el;this.on=false;this.keys={};this.q=[];this.dx=this.dy=0;this.sens=1;
  addEventListener('keydown',e=>{if(!this.on||e.target.closest?.('input,select'))return;const k=MAP[e.code];if(!k)return;e.preventDefault();if(!e.repeat)this.press(k)});
  addEventListener('keyup',e=>{const k=MAP[e.code];if(k)this.lift(k)});addEventListener('blur',()=>this.clear());
  el.addEventListener('mousedown',e=>{if(!this.on)return;if(document.pointerLockElement!==el){try{el.requestPointerLock()?.catch?.(()=>{this.noLock=true})}catch{}this.drag=true;if(!this.noLock)return}this.press(e.button===2?'heavy':e.button===0?'light':'lock')});
  addEventListener('mouseup',e=>{this.drag=false;this.lift(e.button===2?'heavy':'light')});addEventListener('contextmenu',e=>{if(this.on)e.preventDefault()});
  document.addEventListener('pointerlockerror',()=>this.noLock=true); // some embedded pages forbid it: then clicking attacks and moving the mouse still looks around
  addEventListener('mousemove',e=>{if(this.on&&(document.pointerLockElement===el||this.noLock)){this.dx+=e.movementX;this.dy+=e.movementY;this.edge=this.noLock?(e.clientX<innerWidth*.05?-1:e.clientX>innerWidth*.95?1:0):0}})}
 name(k){return k==='r2'?'r':k==='r'?'right':k}
 press(k){k=this.name(k);if(!this.keys[k])this.q.push(k);this.keys[k]=true}
 lift(k){this.keys[this.name(k)]=false}
 clear(){this.keys={};this.q=[]}
 down(k){return !!this.keys[k]}
 take(){const q=this.q;this.q=[];return q.filter(k=>!['f','b','l','right','sprint','jump','drop','tl','tr','tu','td'].includes(k))}
 move(){const k=this.keys;return{x:(k.right?1:0)-(k.l?1:0),y:(k.f?1:0)-(k.b?1:0)}}
 look(){const k=this.keys,r={x:this.dx*.0023*this.sens+((k.tr?1:0)-(k.tl?1:0)+(this.edge||0))*.04,y:this.dy*.002*this.sens+((k.td?1:0)-(k.tu?1:0))*.025};this.dx=this.dy=0;return r}
}
