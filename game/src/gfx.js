import * as T from 'three';
// Everything a graphics level changes. fx scales particle counts, file is your own model, others is teammates.
export const LEVELS=[
 {name:'Low',   file:'low',   others:'low',   px:.75,shadow:0,   fx:.45,detail:0},
 {name:'Medium',file:'medium',others:'low',   px:1,  shadow:1024,fx:.75,detail:1},
 {name:'High',  file:'high',  others:'medium',px:1.5,shadow:2048,fx:1,  detail:2},
 {name:'Ultra', file:'ultra', others:'high',  px:2,  shadow:4096,fx:1.4,detail:3}];
export class Gfx{
 constructor(test){this.R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:test,powerPreference:'high-performance'});const R=this.R;document.body.prepend(R.domElement);
  R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.12;R.shadowMap.type=T.PCFSoftShadowMap;
  this.scene=new T.Scene();this.cam=new T.PerspectiveCamera(58,1,.08,600);this.scene.add(this.cam);
  let l=1;try{l=+(localStorage.getItem('gfx')??1)}catch{}this.level=Math.max(0,Math.min(3,l|0));try{this.soft=localStorage.getItem('soft')==='1'}catch{}this.listeners=[];addEventListener('resize',()=>this.size());this.apply()}
 // Softer flashes: for people who are sensitive to flashing light. Whole-screen flashes check this.
 setSoft(on){this.soft=on;try{localStorage.setItem('soft',on?1:0)}catch{}}
 get L(){return LEVELS[this.level]}
 set(l){this.level=l;try{localStorage.setItem('gfx',l)}catch{}this.apply();for(const f of this.listeners)f(this.L)}
 apply(){const p=this.L.px;this.R.setPixelRatio(p<1?devicePixelRatio*p>1?1:devicePixelRatio*p:Math.min(devicePixelRatio,p));this.R.shadowMap.enabled=!!this.L.shadow;this.scene.traverse(o=>{if(o.isMesh)[].concat(o.material).forEach(m=>m.needsUpdate=true)});this.size()}
 size(){this.R.setSize(innerWidth,innerHeight,false);this.cam.aspect=innerWidth/innerHeight;this.cam.updateProjectionMatrix()}
 // film: another scene shown instead of the game for a moment (Marko's ultimate)
 render(){const f=this.film||this;this.R.render(f.scene,f.cam)}
}
