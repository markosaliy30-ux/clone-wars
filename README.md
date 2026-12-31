# clone-wars

**London Souls**

A souls-like boss game for the browser. Up to 8 friends join with a room code and fight together in the ruins of London. Based on our own anime.

**Play it (solo):** https://markosaliy30-ux.github.io/clone-wars/

## Run it
    cd game
    npm install
    npm run build
    npm start
Then open http://localhost:8080. The secret code on the character screen is in `game/src/progress.js`.

## Put it online
[Deploy to Render](https://render.com/deploy?repo=https://github.com/markosaliy30-ux/clone-wars), sign in, and confirm. Share the address it gives you; friends join with the room code.

## Where it stands
- 13 of 15 characters are playable. Anna Maia and Arfah still need powers. There is no boss yet, only a practice giant and small enemies.
- Rooms with a code work through `game/server.mjs`. To play over the internet it needs a host that runs Node and allows WebSockets.
- Film-style ultimates finished and checked: Miguel, River, Pamir, Gojemi, Melissa, Sienna, Ceecee.
- Work was stopped halfway on: film-style ultimates of Marko, Sukanemi, Emilio, Cyberevan, Jemimah and Mark; the arena upgrade; lighter 8-player fights; facial expressions; film sound for the ultimates.

## Still to do
- Finish the list above. Remove the attack-speed workarounds in `c04.js`, `c08.js` and check `m01.js` (see the end of `game/BRIEF_GAME.md`).
- Low graphics with 8 fighters averages about 130,000 to 160,000 triangles; the goal is 110,000.
- Now and then a WebGL "sampler" warning appears on High; the cause is not known yet.
- Listen to all sounds. Test on a real Chromebook.
- Run all tests in `game/tools` again: rooms, keys, unlock, film_rooms, sound, eight.
- Then the real boss (call `g.victory()` when it is beaten).

## Notes
`IDEAS.md` has every character's powers, `game/BRIEF_GAME.md` how the code works, `CREDITS.md` and `CREDITS_SOUNDS.md` the licences.
