// Plain punches that every character can fall back on.
export const punches={light:{name:'Punch',cd:0,desc:'Quick punches. This character\'s own powers are still being made.'}};
export function basicPunch(k,{dmg=12,color='#fff'}={}){let n=0;const{p,g}=k;return c=>{const s=n++%2?'l':'r';c.play('punch_'+s,{chain:.3,move:.15});c.dash(.7,.12);g.sound('swing',p.pos);c.at(.17,()=>{const at=p.bone('hand_'+s).addScaledVector(p.forward,.35);for(const h of g.sphere(p,at,1,{dmg,push:2}))g.impact(h.point,{color})})}}
export default {abilities:punches,create(k){return{light:basicPunch(k)}}};
