// Shared clip library. Owned by the animation agent. Written with kit.js (read its top comment for the channels); baked for pose.js.
// speed: metres per second a looping move was drawn for, so feet do not slide.   events.hit: the moment of impact.
import {MOVE} from './clips_move.js';import {BOXING} from './clips_boxing.js';
import {A} from './clips_a.js';
import {B} from './clips_b.js';
import {C} from './clips_c.js';import {D} from './clips_d.js';
import {E} from './clips_e.js';
export const CLIPS={...MOVE,...BOXING,...A,...B,...C,...D,...E};
