// Miguel's extra moves: a taunt, a shoulder rush and its impact.
import {CLIPS} from '../anim/clips.js';import {clip,fist,open,claw} from '../anim/kit.js';import {STANCE} from '../anim/clips_move.js';
const P=(dur,hit,keys,o)=>clip({dur,fps:60,events:hit?{hit}:{},base:STANCE,keys,...o});
// thumps his chest once with the right fist, then throws the arms wide: come on then
CLIPS.mig_taunt=P(1,.4,[[.16,{hips:[0,-.07,-.03],pel:[-2,14,0],sp:[-6,16,0],hd:[2,0,0],ar:[.34,-.02,.2],er:[1,.2,-.2],gr:fist,al:[.2,-.44,.02],gl:fist,fl:[.08,0,.1,16,0],fr:[.1,0,-.1,30,0]},'out'],
 [.25,{ar:[-.2,-.13,.17],er:[1,.05,.3],sp:[4,2,0],pel:[2,0,0],hd:[4,0,0],cr:[0,10]},'in'],[.31,{ar:[-.19,-.13,.18],sp:[2,2,0],hips:[0,-.1,0]},'out'],
 [.4,{hips:[0,-.16,.07],pel:[8,0,0],sp:[-14,0,0],hd:[-12,0,0],al:[.42,-.2,.16],ar:[.42,-.2,.16],el:[.7,-.6,-.7],er:[.7,-.6,-.7],gl:claw,gr:claw,tl:[-70,-10,0],tr:[-70,-10,0],fl:[.12,0,.2,18,0],fr:[.14,0,-.16,34,10],cl:[4,-12],cr:[4,-12]},'in'],
 [.5,{hips:[0,-.18,.09],sp:[-17,0,0],hd:[-14,0,3],al:[.44,-.16,.2],ar:[.44,-.16,.2]},'out'],[.76,{hips:[0,-.17,.08],pel:[8,0,0],sp:[-14,0,0],hd:[-11,0,4],al:[.42,-.2,.22],ar:[.42,-.2,.22],gl:[.7,.7,.75,.8,.2,0],gr:[.7,.7,.75,.8,.2,0],tl:[-70,-10,0],tr:[-70,-10,0],fl:[.12,0,.2,18,0],fr:[.14,0,-.16,34,10],cl:[4,-12],cr:[4,-12]}],[.9,{fl:[.06,.03,.1,10,2]}],[1,{}]],
 {fx:(c,t)=>{if(t>.4&&t<.8){const k=Math.sin((t-.4)/.4*Math.PI);c.sp[1]+=1.6*Math.sin(t*44)*k;c.hd[2]+=1.4*Math.sin(t*38)*k}}});
// left shoulder first, chin tucked, long driving steps
CLIPS.mig_rush=P(.36,0,[[0,{}],[.36,{}]],{loop:true,ground:false,base:{...STANCE,xl:1,xr:1,hips:[0,-.24,.04],pel:[34,-38,0],sp:[28,-20,-8],hd:[2,4,8],al:[-.04,-.24,.17],el:[.7,-.2,.8],gl:fist,ar:[.16,-.34,-.24],er:[.6,.2,-1],gr:fist,tl:[0,10,0],cl:[14,20],jl:[34,4,70,10],jr:[34,4,70,10]},
 fx:(c,t)=>{const w=t/.36*2*Math.PI,s=Math.sin(w),q=Math.cos(w);c.jl[0]=38+52*s;c.jl[2]=62-52*q*.9;c.jl[3]=20-24*s;c.jr[0]=38-52*s;c.jr[2]=62+52*q*.9;c.jr[3]=20+24*s;c.hips[1]+=.035*Math.sin(2*w+.6);c.pel[1]+=7*s;c.sp[1]-=6*s;c.pel[2]+=4*q;c.ar[2]+=.1*s;c.ar[1]+=.05*Math.abs(s)}});
// the shoulder lands, he drives through and stands tall
CLIPS.mig_ram=P(.6,.05,[[0,{hips:[0,-.24,.1],pel:[24,-40,0],sp:[20,-20,-6],hd:[2,4,8],al:[-.04,-.24,.17],el:[.7,-.2,.8],gl:fist,ar:[.16,-.34,-.24],er:[.6,.2,-1],gr:fist,cl:[14,20],fl:[.04,0,.36,8,0],fr:[.08,0,-.34,30,36]}],
 [.05,{hips:[0,-.2,.26],pel:[16,-54,0],sp:[8,-26,-14],cl:[24,26],fr:[.08,0,-.4,30,44]},'out'],[.13,{hips:[0,-.17,.29],pel:[12,-58,0],sp:[4,-28,-16]},'out'],[.26,{hips:[0,-.2,.24],pel:[14,-46,0],sp:[10,-20,-10],hd:[2,0,4],cl:[14,14],fl:[.04,0,.36,8,0],fr:[.08,0,-.3,30,30],al:[.0,-.28,.16],ar:[.18,-.34,-.1]}],[.45,{fl:[.02,.03,.18,8,2],fr:[.03,0,-.06,24,6]}],[.6,{}]]);
