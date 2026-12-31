// The arena = layout (what you can walk on and break) + look (sky, light, air).
import * as T from 'three';import {buildLayout} from './layout.js';import {buildLook} from './look.js';
export function buildArena(g){const root=new T.Group;g.scene.add(root);const lay=buildLayout(g,root),look=buildLook(g,root);
 return{...lay,root,look,mood:o=>look.mood(o),setLevel(L){lay.setLevel(L);look.setLevel(L)},update(dt,t,cam){lay.update(dt,t,cam);look.update(dt,t,cam)},dispose(){g.scene.remove(root);lay.dispose?.();look.dispose?.()}}}
