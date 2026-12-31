// Loads character files, fixes duplicate names, applies the hair, skin and lens materials.
import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {clone} from 'three/addons/utils/SkeletonUtils.js';
const loader=new GLTFLoader(),cache={};
function skin(m){m.roughness=Math.max(m.roughness,.7);m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`{vec3 L=normalize(vec3(-.55,.6,.75));float w=dot(normal,L);outgoingLight+=diffuseColor.rgb*vec3(.26,.09,.05)*(1.-.75*smoothstep(.05,.35,diffuseColor.g))*smoothstep(-.45,.05,w)*(1.-smoothstep(.05,.6,w));}\n#include <opaque_fragment>`)}}
export function loadModel(id,q){const n=id+'/'+q;return cache[n]??=loader.loadAsync(`models/${n}.glb`).then(g=>{
 // A bone and a mesh can both be called "head"; three renames the second. Give bones their real names back.
 const bones=new Set,fix={};g.scene.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.bones.forEach(b=>bones.add(b))});
 g.scene.traverse(o=>{if(o.isMesh)o.name='mesh_'+o.name});
 for(const b of bones){const r=b.name.replace(/^(head|neck_01|pelvis)_\d$/,'$1');if(r!==b.name){fix[b.name]=r;b.name=r}}
 for(const a of g.animations)for(const t of a.tracks){const i=t.name.lastIndexOf('.'),b=t.name.slice(0,i);if(fix[b])t.name=fix[b]+t.name.slice(i)}
 g.scene.traverse(o=>{if(!o.isMesh)return;o.frustumCulled=false;o.castShadow=!/stud|lens/.test(o.name);o.receiveShadow=true;const m=o.material;for(const k of['map','normalMap'])if(m[k])m[k].anisotropy=4;
  if(m.name.startsWith('hair')){m.side=T.DoubleSide;m.transparent=false;m.alphaTest=.35;m.alphaToCoverage=true;o.receiveShadow=false;m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;float faceDirection=1.;')}}
  if(m.name==='lash'){m.side=T.DoubleSide;m.transparent=false;m.alphaTest=.35;m.alphaToCoverage=true;o.castShadow=false}
  if(m.name==='lens'){m.transparent=true;m.depthWrite=false;o.castShadow=false}
  if(m.name==='face'||m.name==='back'||m.name==='hands')skin(m)});
 return g}).catch(e=>{delete cache[n];throw e})}
export async function makeBody(id,q){const g=await loadModel(id,q),o=clone(g.scene);const bones={};o.traverse(b=>{if(b.isBone)bones[b.name]=b});return{obj:o,bones,idle:g.animations[0]}}
