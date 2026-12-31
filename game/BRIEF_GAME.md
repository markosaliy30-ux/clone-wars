# London Souls: rules for everyone working on version 1

A browser souls-like for up to 8 friends, based on the user's own anime. Version 1 = 13 playable characters with all their powers, a ruined London arena and practice targets. **There is no boss fight yet.** Ideas and exact powers: `../IDEAS.md`. The user cares most about **amazing, crisp animations**. It must run smoothly on a Ryzen 5 7000 Chromebook on Low/Medium.

## Where things are (`/home/user/london-souls/game`)
| File | What | Who may edit |
|---|---|---|
| `src/anim/clips.js` + `src/anim/clips_*.js` | every body animation | Animation agent |
| `src/powers/<id>.js` | one character's powers | that character's powers agent |
| `src/arena/layout.js` (+ `layout_*.js`) | streets, buildings, props, collision | Arena layout agent |
| `src/arena/look.js` (+ `look_*.js`) | sky, light, smoke, fire | Arena look agent |
| everything else (`game.js player.js fx.js pose.js animator.js net.js ui.js sfx.js enemies.js server.mjs`) | the base | **leader only** |
If you need a change in a file you do not own, say so in your report (or, if it blocks you, work around it in your own file). New sounds: `import {BANK} from '../sfx.js'; BANK.myname=s=>{...}` in your own file.

## Build and look
- `OUT=dist/<yourname>.js node build.mjs` then `OUT=dist/<yourname>.js node tools/shot.mjs ...` (see the comment at the top of `tools/shot.mjs`). Needs `export NODE_PATH=$(npm root -g)`. It steps the real game exactly and writes a film strip; then open the picture with Read. Always use your own OUT, others are working in the same folder.
- The machine has 4 cores and no graphics card, shared by several agents: at most 2 pictures at once, `nice`, one command under a minute, small sizes (about 400x400 per frame). fps numbers from here mean nothing; count draw calls and triangles instead (the tool prints them).
- Never leave a file you own half-written: others bundle it. Write the full file, then build at once.
- Temporary files go in `/tmp/claude-0/s/950779553037/scratchpad/<yourname>/`. No git, no npm installs, no internet, nothing published. Everything you make must be your own code (no downloaded assets).

## How the game works
- Units are metres, y up, a fighter faces `(sin face, 0, cos face)`. The camera is behind the player.
- **The caster's computer decides, everyone draws.** Each cast is sent to all players and the same power code runs everywhere. `g.sphere/hit/status/buff/heal/warp` already do nothing on computers that do not own the caster, so write effects and damage together and do not check yourself. Anything random must come from `c.rnd` or from `prep` (its return value is sent along).
- Powers must work on ANY player `p`, not only their own character (Ceecee steals them). Never read `p.char` for logic. Clean up everything in `end()`.

## Clips (Animation agent)
Format and axes: top of `src/anim/pose.js`. A clip is a list of key poses in degrees around the character's own axes, measured from relaxed standing. `keys:[[time,pose,ease]]`; eases `in out io snap back lin hold`. `ik:{foot_l:[dx,dy,dz,yaw]}` plants feet; `ik:{hand_r:[..]}` for hands (offset from the relaxed hand position); `root` moves the hips. Bones: pelvis spine_01 spine_02 spine_03 neck_01 head, clavicle/upperarm/lowerarm/hand, thigh/calf/foot/ball + `_l`/`_r`, fingers `index_01_l`.. (also middle ring pinky thumb). `mask:'upper'` keeps the legs walking. `events:{hit:.18}` marks the moment of impact.
**What crisp means here:** a readable silhouette in every key pose; a clear wind-up (anticipation), a very fast strike (2 to 4 frames), an overshoot, a short hold on contact, then a relaxed recovery with overlapping parts (hips lead, then chest, shoulder, elbow, wrist; head stays on the target). Weight in the legs: hips drop and turn, the back foot pivots, feet never slide or sink. No stiff arms, no robotic symmetric timing, no limbs through the body. Fingers matter: real fists, open palms.

## Powers
```js
export default {
 abilities:{ light:{name,desc,cd,short}, heavy:{...}, q, e, r, ult },   // desc = one short plain sentence shown in character select
 create(k){ const {p,g}=k;                                             // p = the fighter, g = the game (src/game.js "helpers for powers")
  return { prep:{ q(aim){ return {who:aim.ally?.id} /* sent to all */ || false /* cancels the cast */ } },
   light(c){...}, q(c){...}, qUp(aimPoint){ /* key released */ }, ult(c){...},
   on:{ myevent(d){...} },          // k.emit('myevent',d) runs this on every computer
   can(slot){}, update(dt){}, late(dt){}, onHit(enemy,amount){}, onHurt(amount,info){ return false /* blocks */ }, cancel(){}, hud(){ return 'text' }, end(){},
   zoom:1, camDist:4.4 } } }
```
In a cast: `c.play('clip',{speed,chain,move})` (chain = when the next attack may start, move = walking speed meanwhile 0..1), `c.at(t,fn)` (dropped if the fighter is interrupted), `k.at(t,fn)` (always happens), `c.dash(dist,dur,dir)`, `c.target`, `c.point`, `c.d` (sent data), `c.rnd()`, `c.live`.
World: `g.sphere(p,at,r,{dmg,push,launch,stun,crit,once,meter})`, `g.hit(p,enemy,dmg,o)`, `g.ray(from,dir,max)`, `g.projectile(p,from,dir,o)`, `g.status(p,enemy,{id:'freeze'|'slow'|'stun'|'hold'|'control'|'mark'|'weak'|'steer',dur,mul,at})`, `g.buff(p,to,{id,dur,dmg,speed,rate,take,charge,jump,cdr,color,label})`, `g.heal`, `g.charge`, `g.warp`, `g.allies`, `g.foes`, `g.cinematic(p,dur,f(cam,0..1))`, `g.arena.mood`.
Look and feel: `g.impact(point,{color,power})` (hit spark + sound + freeze frame + shake), `g.fx.burst ring flash beam bolt slash telegraph pop add mat shake hitstop`, `p.bone('hand_r')`, `p.aura.power=2`, `g.sound(name,pos)`.
**A finished power has:** a clip that fits it, a wind-up you can read, a strong hit (freeze frame, sparks, shake sized to the power), a recovery, its own look in the character's colour, its own sound, and it looks right to teammates too. Normal attacks about 12 damage per 0.35 s; Q/E/R about 40 to 90 with 5 to 14 s cooldown; ultimates 400 to 900.
**Cheap:** share geometries/materials, dispose what you make, no new lights, no per-frame allocations in big loops, particles through `g.fx.burst`. A power may add at most about 15 draw calls.

## Arena
Contract in `src/arena/layout.js` and `look.js` (keep every returned field). Collision is boxes only: `g.col.add({x,z,hx,hz,y0,y1,yaw,slope})`; `slope` makes a ramp or stairs. Draw calls are the budget: whole arena at most 60 on Low, 120 on Ultra, and 60k / 120k / 250k / 450k triangles (Low..Ultra) in view; merge or instance everything; textures drawn in code, at most 1024.

## Report
Under 300 words: what is finished, what you checked and how, known flaws (honestly), changes you need from the leader. Look at your own pictures critically first and fix what looks wrong.

## Added for the powers agents
- Clip names, lengths, hit times and weapon axes: `CLIPS_TODO.md` (bottom). List every clip your kit uses in `clips:[...]`. Clips marked H need `hold:true`. Mark (`src/powers/c08.js`) is the quality example the user has played and approved ("the moves are decent"), so match or beat him.
- **All moves in this table are agreed with the user; the exact rules in `../IDEAS.md` marked "from the user" or "agreed" must be followed exactly.** Fill gaps with your own good ideas in the same spirit. Six slots: light, heavy, q, e, r, ult.
- Flying: `p.fly=true` (V goes up, C goes down); set it back to false. Give flight a limited energy, shown in `hud()`.
- `p.wear('m02')` / `p.wear(null)`: look like another character. List them in `bodies:['m02']` so they load early. `p.hide(true)`: hide the body while an own mesh stands in for it. `p.setKit(char)`: use another character's powers (`p.setKit(p.char)` to go back); this ends the current kit, so anything that must undo it has to run from `g.at(...)`.
- Stop time: status `{id:'pause',dur}` freezes an enemy and saves up all damage, which lands at once when it ends. `freeze` on the giant gets weaker each time by itself.
- Enemy statuses: freeze stun hold slow(mul) control mark(+30% damage taken) weak(mul, hits softer) steer(at:[x,y,z], giant slams there) pause.
- Mark's casino luck is the buff id `luck`.
- `g.arena.throwables / take / giveBack`, `towers / takeBuilding / giveBackBuilding`, `perches`; `g.arena.mood({dark,tint,grey,in,hold,dur})` returns `{end(sec)}`; always end a mood in `end()` too. Things spawned during a mood need renderOrder 3 or more to stay bright.
- Balance: ultimates may be spectacular but must be over in about 5 s. Another player's screen must stay usable: camera moves only through `g.cinematic` (caster only).
- Interruption: a caster who is hit loses the rest of the cast (`c.at` tasks are dropped and `cancel()` runs), so put cleanup in `cancel()`/`end()`. Test by calling `p.hurt(5,{})` in the middle, by switching kit in the middle, and by casting everything twice.
- Test for teammates too: `--bots` plus `--eval` to make a bot cast (`const b=T.game.players[1]; b.aim=T.game.aimFor(b); b.tryCast('q')`), and an online check: run your power with two real browsers once (copy `tools/rooms.mjs` to your scratch folder and extend it).
- Extra files of your own go in `src/powers/<id>_*.js`.

## Changed base (read this)
- `g.fx.burst` particles were invisible until now (culled), and smoke piled up to white. Both fixed in fx.js: rebuild and look at your sparks and smoke again; amounts may be too much now.
- `p.setKit` now cancels the running cast (its c.at tasks) before the old kit ends.
- `CAST[id].mul={str,def,spd}` gives Emilio 2x, Sukanemi 10x, Gojemi 20x. The base applies it by itself in `p.stat()` for damage, damage taken, run speed, attack speed and dodge, and it follows `kitOf`, so Ceecee gets it with the stolen powers. Keep the base damage numbers in your kit normal. `p.mul.spd` is there for dash moves: cross the distance at that many times normal speed (short time, same distance).
- tools/shot.mjs: `r2@0` presses R (`r` walks right); options need a value, for example `--meter 100`.

## Cinematography (the user: "make the ultimates feel way more significant", "use cinematography techniques on all the ultimates")
- `import {direct,slow} from '../cine.js'` and read the notes at its top. It gives shots in game time, hard cuts or glides, lens (fov), dutch angle (roll), hand-held movement, wall avoidance, black bars, a title in the character's colour, and a smooth way back. Replace each ultimate's own `g.cinematic` camera with it (keep a hand-written camera only where it is clearly better).
- Every ultimate tells a tiny story: (1) an opening beat that says who this is (face, eyes, hand, feet; long lens fov 20 to 32, very little movement), (2) a build-up with rising tension (slow push in, orbit, low angle, light and sound draining away), (3) one held breath of silence, (4) the release: a hard cut on the exact frame of the hit, wide lens fov 75 to 95, a freeze frame, (5) the scale: a wide or crane shot that shows how big it was, with the character small in the picture, (6) the aftermath: a short beat of the fighter in dust or glow, then back to play.
- Vary shot sizes strongly (extreme close-up next to extreme wide). Cut on movement. Keep the action's direction the same on screen across cuts. Never more than 5 shots in 2 seconds. Frame on thirds; put debris, sparks or a hand in the foreground for depth; use silhouettes against light. Each character needs an own camera language, not the same recipe 13 times.
- `slow(g,.25,.4)` = slow motion for everyone. At most once or twice per ultimate.
- Length: up to about 6 s from press to control (Marko is the exception, his is the grandest). The caster is hard to hurt while it runs (buff take .2, steady 0) so the scene is not cut off by a small hit.
- Teammates do not get the camera, so what they see from outside must be spectacular too: sky, light on the ground, shock waves across the arena.
- `g.gfx.soft` is true when the player asked for softer flashes: no inverted frames, whole-screen flashes at a quarter. `screen()` in m05_fx.js does it by itself. No more than 3 strong full-screen flashes per second, ever.
- Low must stay light: at most about 25 extra draw calls at the peak; pre-build heavy things.

- FIXED in player.js: c.play used to apply the attack speed twice (clip ran at rate x rate). Now clips, c.at and locks all run at the same rate. Never divide or multiply a clip's speed by p.stat('rate') in c.play or p.anim.play.
