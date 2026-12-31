// Bundles src/ into dist/game.js. OUT=path writes somewhere else, so agents can build side by side.
import {build} from 'esbuild';
const out=process.env.OUT||'dist/game.js';
await build({entryPoints:['src/main.js'],bundle:true,format:'esm',minify:!process.env.DEV,outfile:out,target:'es2022',logLevel:'warning'});
console.log('built',out);
