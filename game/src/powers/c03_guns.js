// River's weapons, built in code. Every weapon: z = along the barrel, y = up (sights), origin = the grip. The katana: y = along the blade, z = edge.
import * as T from 'three';import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const V=T.Vector3,W='#e4ebf1',G='#9fb0bf',D='#262b31',K='#14171b',S='#6e7b87',ICE='#a9dcff';
const paint=(g,c)=>{const q=g.index?g.toNonIndexed():g;for(const k in q.attributes)if(!['position','normal'].includes(k))q.deleteAttribute(k);const n=q.attributes.normal,p=q.attributes.position,C=new Float32Array(p.count*3),a=new T.Color,f=typeof c==='function'?c:null;if(!f)a.set(c);for(let i=0;i<p.count;i++){if(f)a.set(f(p.getX(i),p.getY(i),p.getZ(i)));const k=.86+.16*n.getY(i);C[i*3]=a.r*k;C[i*3+1]=a.g*k;C[i*3+2]=a.b*k}q.setAttribute('color',new T.BufferAttribute(C,3));return q};
const M=new T.Matrix4().makeBasis(new V(0,0,1),new V(0,1,0),new V(-1,0,0));
// side profile [z,y] cut out of a plate w thick, with a small chamfer
const plate=(pts,w,c,{hole=[],b=.004,x=0}={})=>{const s=new T.Shape(pts.map(a=>new T.Vector2(...a)));for(const h of hole)s.holes.push(new T.Path(h.map(a=>new T.Vector2(...a))));const g=new T.ExtrudeGeometry(s,{depth:w-2*b,bevelEnabled:b>0,bevelSize:b,bevelThickness:b,bevelSegments:1,curveSegments:6});g.translate(0,0,-w/2+b).applyMatrix4(M).translate(x,0,0);return paint(g,c)};
const rod=(r1,r2,z0,z1,y,c,{x=0,n=12,open=false,turn=0}={})=>paint(new T.CylinderGeometry(r2,r1,z1-z0,n,1,open).rotateY(turn).rotateX(Math.PI/2).translate(x,y,(z0+z1)/2),c);
const block=(w,h,d,x,y,z,c,rx=0)=>paint(new T.BoxGeometry(w,h,d).rotateX(rx).translate(x,y,z),c);
const pin=(r,x0,x1,y,z,c)=>paint(new T.CylinderGeometry(r,r,x1-x0,10).rotateZ(Math.PI/2).translate((x0+x1)/2,y,z),c);
export const steel=new T.MeshStandardMaterial({vertexColors:true,metalness:.55,roughness:.36}),lit=new T.MeshBasicMaterial({color:ICE,fog:false,toneMapped:false}),hot=new T.MeshBasicMaterial({color:'#ff6a2a',fog:false,toneMapped:false});
const join=L=>{const g=mergeGeometries(L);return g};
const mesh=(g,m)=>{const o=new T.Mesh(g,m);o.castShadow=m===steel;o.frustumCulled=false;o.renderOrder=3;o.userData.keep=true;return o};
const grip=(c=D)=>plate([[.012,.012],[-.036,.012],[-.062,-.092],[-.052,-.104],[-.012,-.104],[.004,-.06]],.03,c,{b:.007});
const guard=()=>plate([[.012,.0],[.066,.0],[.066,-.034],[.052,-.046],[.02,-.046],[.008,-.034]],.012,K,{b:.002,hole:[[[.018,-.006],[.058,-.006],[.058,-.03],[.049,-.038],[.024,-.038],[.016,-.03]]]});
const trigger=()=>plate([[.03,-.004],[.038,-.004],[.034,-.03],[.026,-.032]],.006,S,{b:.001});
const rail=(z0,z1,y)=>{const L=[block(.018,.006,z1-z0,0,y,(z0+z1)/2,D)];for(let z=z0+.008;z<z1-.004;z+=.018)L.push(block(.022,.006,.009,0,y+.005,z,K));return L};
const cache={};
const MAKE={
 sniper(){const L=[
  // chassis, magazine well and the open skeleton stock
  plate([[-.1,.078],[.3,.078],[.31,.06],[.31,.022],[.18,.012],[.172,-.012],[.094,-.012],[.086,.004],[-.02,.004],[-.09,.022]],.044,W),
  plate([[-.06,.066],[.26,.066],[.27,.05],[.12,.04],[-.06,.044]],.05,D,{b:.003}),
  plate([[-.09,.074],[-.09,.026],[-.16,.016],[-.3,-.052],[-.338,-.052],[-.338,.082],[-.31,.088]],.03,W,{hole:[[[-.13,.056],[-.3,.064],[-.3,-.022],[-.17,.034]]]}),
  plate([[-.338,.09],[-.338,-.06],[-.356,-.056],[-.36,.02],[-.356,.088]],.038,K,{b:.005}),plate([[-.16,.09],[-.29,.098],[-.29,.112],[-.27,.118],[-.18,.112],[-.158,.1]],.036,D,{b:.006}),
  grip(),guard(),trigger(),plate([[.1,.004],[.166,.004],[.172,-.062],[.108,-.066]],.026,K,{b:.003}),block(.03,.008,.07,0,-.066,.14,W,-.05),
  // eight-sided fore-end with cooling slots, then the fluted barrel and its brake
  rod(.031,.028,.29,.6,.05,W,{n:8,turn:Math.PI/8}),rod(.0325,.0325,.288,.306,.05,D,{n:8,turn:Math.PI/8}),rod(.03,.026,.6,.625,.05,D,{n:8,turn:Math.PI/8}),
  rod(.0135,.0115,.6,.98,.05,S,{n:14}),rod(.0165,.0165,.63,.655,.05,D),rod(.021,.021,.98,1.075,.05,K,{n:10}),rod(.0235,.0235,.985,1,.05,S,{n:10}),rod(.0235,.0235,1.02,1.032,.05,S,{n:10}),rod(.0235,.0235,1.052,1.064,.05,S,{n:10}),rod(.009,.009,1.073,1.078,.05,'#000'),
  // bolt
  rod(.011,.011,-.1,-.02,.058,S,{x:-.014}),pin(.0045,-.075,-.02,.052,-.045,S),paint(new T.SphereGeometry(.011,10,8).translate(-.078,.05,-.045),K),
  ...rail(-.05,.3,.081),
  // scope: bell, tube, turrets, eyepiece and two mounts
  rod(.0165,.0165,-.03,.24,.133,K,{n:16}),rod(.0165,.029,.22,.262,.133,K,{n:18}),rod(.029,.029,.262,.32,.133,K,{n:18}),rod(.031,.031,.308,.322,.133,S,{n:18}),rod(.021,.0165,-.052,-.02,.133,K,{n:16}),rod(.0225,.0225,-.1,-.052,.133,K,{n:16}),rod(.024,.024,-.098,-.086,.133,S,{n:16}),
  paint(new T.CylinderGeometry(.011,.012,.026,12).translate(0,.16,.1),S),pin(.011,-.032,0,.133,.1,S),block(.02,.034,.018,0,.104,.02,D),block(.02,.034,.018,0,.104,.18,D),rod(.0195,.0195,.011,.029,.133,D,{n:16}),rod(.0195,.0195,.171,.189,.133,D,{n:16})];
  for(let i=0;i<5;i++)for(const s of[-1,1])L.push(plate([[.335+i*.05,.062],[.365+i*.05,.062],[.372+i*.05,.043],[.342+i*.05,.043]],.004,K,{b:0,x:s*.0272}));
  for(const s of[-1,1])L.push(rod(.0055,.0055,.4,.6,.012,D,{x:s*.014,n:8}),rod(.0075,.0065,.36,.4,.012,S,{x:s*.014,n:8}),paint(new T.SphereGeometry(.008,8,6).translate(s*.014,.012,.604),K));L.push(block(.044,.016,.02,0,.018,.37,D));
  return{parts:{body:join(L)},glow:[[rod(.0265,.0265,.3205,.3225,.133,W,{n:18})],[plate([[.0,.058],[.16,.058],[.168,.053],[.0,.053]],.0512,W,{b:0})]],muzzle:[0,.05,1.08]}},
 shotgun(){const L=[plate([[-.09,.068],[.02,.076],[.2,.076],[.215,.064],[.215,-.004],[.17,-.012],[.0,-.006],[-.07,.012]],.046,W,{b:.006}),plate([[.02,.056],[.14,.056],[.14,.03],[.02,.03]],.05,D,{b:.002}),
  plate([[-.08,.062],[-.08,.014],[-.16,-.014],[-.36,-.062],[-.375,-.06],[-.375,.046],[-.36,.052],[-.18,.05]],.036,D,{b:.009}),plate([[-.372,.05],[-.372,-.064],[-.392,-.06],[-.395,.04],[-.39,.048]],.04,K,{b:.005}),plate([[-.17,.054],[-.33,.056],[-.33,.066],[-.31,.072],[-.19,.068]],.032,W,{b:.005}),
  grip(D),guard(),trigger(),
  rod(.0165,.0155,.2,.74,.054,S,{n:16}),rod(.0185,.0185,.7,.745,.054,D,{n:16}),rod(.0115,.0115,.7452,.747,.054,'#000',{n:14}),rod(.014,.014,.2,.62,.016,D,{n:14}),rod(.0165,.0165,.6,.64,.016,K,{n:14}),
  plate([[.6,.02],[.63,.02],[.63,.056],[.6,.056]],.012,K,{b:.002}),block(.006,.006,.44,0,.075,.44,D),paint(new T.SphereGeometry(.005,8,6).translate(0,.082,.73),'#ffd9a0')];
  for(let i=0;i<13;i++)L.push(block(.006,.008,.007,0,.073,.24+i*.036,D));
  // spare shells on the left side
  L.push(block(.006,.05,.13,.027,.036,.075,K));for(let i=0;i<4;i++){const z=.028+i*.031;L.push(paint(new T.CylinderGeometry(.0105,.0105,.046,10).translate(.039,.046,z),'#c7402e'),paint(new T.CylinderGeometry(.0112,.0112,.014,10).translate(.039,.017,z),'#d9b25a'))}
  const P=[rod(.027,.027,.27,.43,.018,W,{n:8,turn:Math.PI/8})];for(let i=0;i<6;i++)P.push(rod(.0295,.0295,.284+i*.025,.296+i*.025,.018,D,{n:8,turn:Math.PI/8}));
  return{parts:{body:join(L),pump:join(P)},glow:[[plate([[.03,.046],[.13,.046],[.13,.041],[.03,.041]],.0512,W,{b:0})]],muzzle:[0,.054,.75]}},
 rocket(){const y=.115,L=[rod(.058,.058,-.42,.42,y,W,{n:22,open:true}),rod(.05,.05,-.44,.44,y,'#0a0b0d',{n:18,open:true}),rod(.066,.06,.36,.44,y,D,{n:22}),rod(.069,.069,.425,.447,y,S,{n:22}),rod(.063,.063,.1,.13,y,D,{n:22}),rod(.063,.063,-.2,-.17,y,D,{n:22}),rod(.074,.058,-.5,-.4,y,D,{n:22,open:true}),rod(.05,.066,-.5,-.41,y,'#0a0b0d',{n:20,open:true}),rod(.078,.078,-.512,-.49,y,S,{n:22,open:true}),
  rod(.0485,.0485,.446,.4475,y,'#000',{n:18}),
  // shoulder pad, two grips, side sight and carrying handle
  plate([[-.31,.062],[-.06,.062],[-.07,.044],[-.18,.034],[-.3,.044]],.06,K,{b:.008}),plate([[-.03,.07],[.09,.07],[.08,.012],[-.03,.012]],.034,D,{b:.005}),grip(D),guard(),trigger(),plate([[.145,.07],[.2,.07],[.192,.03],[.204,-.05],[.167,-.056],[.152,.02]],.03,D,{b:.007}),
  plate([[-.02,.175],[.13,.175],[.13,.19],[.11,.2],[.0,.2],[-.02,.19]],.014,D,{b:.003,hole:[[[.0,.18],[.11,.18],[.11,.187],[.1,.191],[.01,.191]]]}),
  block(.034,.052,.09,.082,y+.03,.11,W),block(.036,.038,.012,.082,y+.03,.16,K),block(.03,.016,.05,.058,y+.01,.11,D),paint(new T.CylinderGeometry(.012,.012,.02,12).translate(.082,y+.066,.1),S),
  rod(.007,.007,-.16,.09,y-.052,S,{x:-.04,n:8})];
  for(let i=0;i<3;i++)L.push(rod(.0592,.0592,.2+i*.034,.216+i*.034,y,'#ff7a35',{n:22,open:true}));for(let i=0;i<6;i++){const a=i/6*6.283;L.push(paint(new T.SphereGeometry(.006,6,5).translate(Math.cos(a)*.064,y+Math.sin(a)*.064,.4),S))}
  const R=[rod(.036,.036,.3,.45,y,G,{n:16}),paint(new T.SphereGeometry(.0365,16,8,0,6.3,0,1.571).scale(1,2.6,1).rotateX(Math.PI/2).translate(0,y,.45),(x,yy,z)=>z>.52?'#ff7a35':W),rod(.0375,.0375,.43,.448,y,D,{n:16})];
  return{parts:{body:join(L),shell:join(R)},glow:[[block(.026,.028,.002,.082,y+.03,.167,W)],[rod(.0588,.0588,-.12,-.112,y,W,{n:22,open:true})]],muzzle:[0,y,.5],back:[0,y,-.52]}},
 // blade 74 cm, gently curved; the edge is brighter with a wavy temper line
 katana(){const n=26,H=.74,pos=[],col=[],idx=[],bend=t=>-.05*t*t,a=new T.Color;for(let i=0;i<=n;i++){const t=i/n,y=.115+t*H,tip=t>.93?1-(t-.93)/.07:1,w=.031-.006*t,z0=bend(t)-w*.42+(1-tip)*w*.05,edge=bend(t)+w*.58*Math.sqrt(Math.max(0,tip))-(1-tip)*w*.36,rid=z0+(edge-z0)*.32,th=.0038*(1-.35*t)*(.25+.75*tip),wav=z0+(edge-z0)*(.62+.07*Math.sin(t*46)+.04*Math.sin(t*97));
   for(const[x,z,c]of[[0,z0,'#59636d'],[th,rid,'#8996a3'],[th*.62,wav,'#c3ced9'],[0,edge,'#ffffff'],[-th*.62,wav,'#c3ced9'],[-th,rid,'#8996a3']]){pos.push(x,y,z);a.set(c);col.push(a.r,a.g,a.b)}if(i<n)for(let k=0;k<6;k++){const p=i*6+k,q=i*6+(k+1)%6;idx.push(p,p+6,q,q,p+6,q+6)}}
  let g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g=g.toNonIndexed();g.computeVertexNormals();
  const oval=(r,h,y,c,sx=.72,n=18)=>paint(new T.CylinderGeometry(r,r,h,n).scale(sx,1,1).translate(0,y,0),c),L=[g,oval(.0185,.03,.105,'#d8b45c',.42),oval(.041,.008,.088,K,.92,24),oval(.043,.004,.088,'#c9a24e',.92,24),oval(.02,.012,.079,'#c9a24e',.62),
   paint(new T.CylinderGeometry(.0165,.0165,.235,14,30).scale(.72,1,1).translate(0,-.045,0),D),oval(.019,.018,-.166,'#c9a24e',.72),oval(.0175,.006,-.178,S,.72)];
  // wrapped cord: rows of pale diamonds on both sides
  for(let i=0;i<8;i++)for(const s of[-1,1])L.push(paint(new T.OctahedronGeometry(.0085,0).scale(.35,1.2,.85).translate(s*.0122,.052-i*.0275,0),i===3?'#c9a24e':'#dfe6ec'));
  for(let i=0;i<9;i++)for(const s of[-1,1])L.push(paint(new T.BoxGeometry(.0255,.005,.036).rotateX(s*.62).translate(0,.066-i*.0275,0),K));
  return{parts:{body:join(L)},glow:[],muzzle:[0,.115+H,-.05],base:[0,.16,0]}}
};
// One weapon as a group {obj, muzzle, pump?, shell?}. Geometry is shared by every copy.
export function gun(name){const d=cache[name]??=(()=>{const m=MAKE[name]();m.light=m.glow.length?join(m.glow.flat()):null;return m})();const o=new T.Group;o.name='riv_'+name;const w={name,obj:o,muzzle:new V(...d.muzzle),back:d.back&&new V(...d.back),base:d.base&&new V(...d.base)};for(const k in d.parts){w[k]=mesh(d.parts[k],steel);o.add(w[k])}if(d.light)o.add(mesh(d.light,lit));return w}
export const shape=name=>{gun(name);return cache[name].solid??=join(Object.values(cache[name].parts))}; // one geometry, for ghost copies
// Where a weapon sits in the right hand: axes of the hand bone from the clips
const F=new V(-.192,.979,-.062),TH=new V(.829,.196,.524),PA=new V(-.526,-.049,.849);
export const HOLD=(()=>{const z=F.clone().normalize(),y=TH.clone().addScaledVector(z,-TH.dot(z)).normalize(),x=new V().crossVectors(y,z);const q=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z)),at=F.clone().multiplyScalar(.095).addScaledVector(PA,.03);return{gun:{q,p:at.clone().addScaledVector(TH,.045)},blade:{q,p:at}}})();
