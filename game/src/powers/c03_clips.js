// How River carries his weapons between shots (upper body only), and the quick draw.
import {CLIPS} from '../anim/clips.js';import {clip,fist} from '../anim/kit.js';import {STANCE} from '../anim/clips_move.js';
const TRIG=[.2,.95,.95,.95,.7,0],HOLD=[.55,.6,.62,.65,.0,0],P=(dur,hit,keys,o)=>clip({dur,fps:60,events:hit?{hit}:{},base:STANCE,keys,...o});
const breathe=(c,t,d)=>{const s=Math.sin(t/d*6.283),q=Math.sin(t/d*6.283+1.1);c.sp[0]+=.9*s;c.cl[0]+=1.3*s;c.cr[0]+=1.3*s;c.hd[1]+=1.5*q};
const G=(dur,base,o)=>clip({dur,loop:true,fps:20,mask:'upper',events:{},base,keys:[[0,{}],[dur,{}]],fx:(c,t)=>breathe(c,t,dur),...o});
const low={...STANCE,pel:[0,-24,0],sp:[7,-10,0],hd:[1,0,0],hr:[.2,1.08,.12],er:[.8,-.5,-.9],hl:[-.005,.965,.35],el:[.7,-.8,-.2],wl:1,wr:1,qr:[-.5,-.4,.77,-.2,.92,.35],ql:[-.45,-.25,.86,.85,.2,.5],gr:TRIG,gl:HOLD,cr:[2,4],cl:[0,8]};delete low.al;delete low.ar;
CLIPS.riv_low=G(2.6,low);
CLIPS.riv_blade=G(2.8,{...STANCE,pel:[0,-14,0],sp:[4,-6,0],hd:[1,0,0],ar:[.17,-.5,.08],er:[.7,.1,-1],gr:fist,wr:1,qr:[.1,-.82,-.5,.45,-.35,.82],al:[.06,-.46,.12],cr:[0,0]});
const tube={...low,sp:[6,-14,0],hd:[1,4,-7],hr:[.18,1.25,.19],hl:[.0,1.27,.42],er:[.75,-1,0],el:[.5,-1,.1],qr:[0,0,1,0,1,0],ql:[-.3,.8,.5,.9,.1,.4],cr:[8,0],cl:[0,8]};
CLIPS.riv_tube=G(2.6,tube);
// low and still with the sword at the left hip, then he is already past you, blade out
CLIPS.riv_draw=P(.95,.3,[[.14,{hips:[.02,-.34,-.06],pel:[16,30,0],sp:[24,22,4],hd:[-4,0,0],hr:[-.2,.93,.12],er:[1,.1,.3],gr:fist,wr:1,qr:[-.75,-.2,.55,-.45,-.1,-.88],hl:[.22,.93,.1],el:[.6,.2,-1],gl:HOLD,fl:[.05,0,.42,6,0],fr:[.1,0,-.36,36,28]},'out'],
 [.26,{hips:[.02,-.38,-.08],sp:[27,25,4],hr:[-.21,.92,.11],hl:[.22,.92,.1]}],
 [.32,{hips:[-.03,-.3,.2],pel:[14,-44,0],sp:[14,-34,-6],hd:[2,0,0],ar:[.36,.02,.36],er:[.9,-.4,-.3],qr:[.9,.05,-.35,.4,.05,.9],wr:1,al:[.3,-.3,-.2],el:[.8,.2,-1],fl:[.05,0,.6,6,0],fr:[.08,0,-.42,30,44]},'in'],
 [.38,{ar:[.46,.08,.2],qr:[.85,.1,-.5,.55,.15,.82],pel:[14,-54,0],sp:[13,-40,-6]},'out'],[.72,{hips:[-.03,-.28,.19],pel:[13,-52,0],sp:[13,-38,-5],hd:[2,0,0],ar:[.45,.04,.2],er:[.9,-.4,-.3],qr:[.85,.1,-.5,.55,.15,.82],wr:1,gr:fist,al:[.3,-.32,-.2],fl:[.05,0,.6,6,0],fr:[.08,0,-.42,30,44]}],[.95,{wr:1,qr:[.2,-.45,.9,0,.85,.45]}]]);
