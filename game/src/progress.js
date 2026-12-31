// What this player has earned, kept in this browser: boss wins, Gojemi's pity, and the secret code.
import {CAST} from './cast.js';
const KEY='progress',CODE='sheshe',PITY=15;let s={wins:0,pity:0,code:false};
try{s={...s,...JSON.parse(localStorage.getItem(KEY)||'{}')}}catch{}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(s))}catch{}};
export const progress={
 get wins(){return s.wins},get pity(){return s.pity},
 need(id){return CAST[id]?.wins||0},
 open(id){return !CAST[id]?.locked&&(s.code||s.wins>=this.need(id))},
 // Call once for every player when the real boss is beaten. Also ends Gojemi's pity.
 win(){s.wins++;s.pity=0;save()},
 // Gojemi was knocked down. True when this one doubles his stats.
 fall(){s.pity++;save();return s.pity%PITY===0},
 get pityMul(){return 2**Math.floor(s.pity/PITY)},get pityLeft(){return PITY-s.pity%PITY},
 // Feed it typed letters; true when the code is complete
 type(k){if(!/^[a-z]$/i.test(k))return false;this.buf=((this.buf||'')+k.toLowerCase()).slice(-CODE.length);if(this.buf!==CODE)return false;this.buf='';s.code=true;save();return true},
};
