# clone-wars

**Clone Wars**

A souls-like boss game for the browser. Up to 8 friends join with a room code and fight together in the ruins of London. Based on our own anime.

**Play it:** https://markosaliy30-ux.github.io/clone-wars/

You need a code to play. Ask the owner. To play together, one person chooses "Make a room" and shares the four letters. The players' browsers then connect straight to each other; the free public service PeerJS only introduces them, so nobody has to run a server.

## Run it
    cd game
    npm install
    npm start
Then open http://localhost:8080.

## Your own server (optional)
Only needed if a network blocks direct connections. [Deploy to Render](https://render.com/deploy?repo=https://github.com/markosaliy30-ux/clone-wars), sign in, and confirm. Share the address it gives you; friends join with the room code.

## Notes
The game files in `game/d` are encrypted and only open with the code. `CREDITS.md` and `CREDITS_SOUNDS.md` hold the licences.
