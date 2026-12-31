// Everyone in the game. Numbers for one character live here; what their powers do lives in powers/<id>.js.
export const MAX_PLAYERS=8;
export const ROLES={attack:'Attack',support:'Support',tank:'Tank'};
const C=(name,role,color,hp,speed,dmg,extra)=>({name,role,color,hp,speed,dmg,...extra});
// wins: boss wins needed to unlock. mul: strength, defence and speed compared with a normal fighter.
export const CAST={
 m01:C('Emilio','attack','#ffc56b',110,1,1,{wins:1,mul:{str:2,def:2,spd:2}}),
 m02:C('Sukanemi','attack','#ff2a1a',100,1,1,{wins:10,mul:{str:10,def:10,spd:10}}),
 m03:C('Gojemi','attack','#8a3dff',100,1,1,{wins:50,mul:{str:20,def:20,spd:20},pity:true}),
 m05:C('Marko','attack','#3fa2ff',120,1,1.15),
 c08:C('Mark','attack','#ffd23c',110,1.02,1),
 c03:C('River','attack','#c8d4e0',95,1.04,1),
 m04:C('Cyberevan','support','#19c8ff',115,.98,.9),
 c01:C('Ceecee','support','#ff7ad9',95,1.03,.9),
 c02:C('Sienna','support','#5affc8',95,1.03,.9),
 c04:C('Jemimah','support','#b07bff',95,1,.9),
 c09:C('Miguel','tank','#ff8a3c',160,.98,1.1),
 c06:C('Melissa','tank','#8fd44a',150,1,1),
 c05:C('Anna Maia','support','#888',100,1,1,{locked:true}),
 c07:C('Pamir','tank','#ffe27a',150,1,1.1),
 c10:C('Arfah','support','#888',100,1,1,{locked:true}),
};
for(const id in CAST)CAST[id].id=id;
