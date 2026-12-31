// Pamir after the Void: back in his own body, he looks at his hands and does not understand what they did.
import {CLIPS} from '../anim/clips.js';import {clip,relax,claw} from '../anim/kit.js';import {STANCE} from '../anim/clips_move.js';
CLIPS.pam_after=clip({dur:1.5,fps:60,events:{},base:STANCE,keys:[[0,{hips:[0,-.03,-.08],pel:[-3,0,0],sp:[-10,0,0],hd:[-12,0,0],al:[.22,-.36,.2],ar:[.22,-.36,.2],gl:claw,gr:claw}],
 [.2,{hips:[0,-.1,-.05],pel:[6,0,0],sp:[16,0,0],hd:[16,0,3],al:[-.03,-.2,.36],ar:[-.03,-.18,.38],el:[.7,-.7,-.2],er:[.7,-.7,-.2],tl:[95,0,0],tr:[95,0,0],gl:relax,gr:relax,cl:[8,8],cr:[8,8]},'out'],[.55,{hd:[20,-12,4]}],[.8,{hd:[-4,10,0],sp:[8,4,0],cl:[12,6],cr:[12,6]},'out'],[1.1,{hd:[0,-6,0],al:[.1,-.36,.2],ar:[.1,-.36,.2]}],[1.5,{}]],
 fx:(c,t)=>{const k=Math.min(1,t*6)*Math.max(0,1-t/1.2);c.al[1]+=.01*Math.sin(t*61)*k;c.ar[1]+=.012*Math.sin(t*67+1)*k;c.hd[2]+=1.3*Math.sin(t*53)*k;c.sp[0]+=2.2*Math.sin(t*11)*k}});
