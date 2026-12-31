# Main characters (leader). Read BRIEF.md and FIT2.md first; budgets, bones, naming, Idle, LODs, credits, "own folder only", no publishing, no spawning all still apply.
Folders: mains/<id>/ with out/{low,medium,high,ultra}.glb, review.png, credits.txt.
Ids: m01 Emilio, m02 Sukanemi, m03 Gojemi, m04 Cyberevan, m05 Calmed Marko.

## Faces: new designs, no photo
- Do NOT open, trace, fit or bake the user's five reference pictures. Everything you need is written below. No portrait is baked into any main.
- Every main is a clearly adult man, 22 to 26: adult jaw, neck and shoulders, adult body proportions, height 1.76 to 1.84 m.
- Head = ICT FaceKit identity made from coefficients (seeded, tuned by eye), neutral or as noted. Skin = generated in the ICT UVs: base tone, pores, redness/freckle variation, painted brows, lips, light stubble shadow. Must not reuse any of the ten portraits' face textures.
- m01, m02, m03 are ONE person: they share mains/emilio_head/ (Agent 1 makes it: head.npz with vertices, skin.png + normal, notes.txt). Until it lands, build body, clothes, hair and effects on a plain ICT mean head.
## Clothing
- Torsos and legs fully covered, no bare chest or bare body mesh shipped under clothes.
## Designs
- m01 Emilio: olive-tan skin, very short dark buzz cut with faded sides, strong dark brows, brown eyes, faint confident smirk. Open black padded hooded coat (metal zip, snap buttons), black V-neck jumper, white shirt collar, dark green tie, black trousers, black shoes. No school badge.
- m02 Sukanemi: Emilio's head, wide toothy grin, short dark hair. FOUR arms: a second pair below the first, extra bones parented to spine_03, named upperarm2_l/r, lowerarm2_l/r, hand2_l/r (fingers may be rigid); the 53 standard bones stay unchanged so shared animations work. Sleeveless closed cross-over robe covering the whole chest and stomach, wide off-white worn trousers with black patches, black sash tied in front. ORIGINAL black markings on face and arms: jagged flame/shard shapes, not copied from any existing anime character. Red glow.
- m03 Gojemi: Emilio's head, white buzz cut, black cloth blindfold, high-collared dark navy coat with an ORIGINAL gold storm-spiral clasp, dark trousers, boots. Purple glow with lightning.
- m04 Cyberevan: own new head. Short tousled dark hair, navy cloth blindfold with long tails; his LEFT half is dark gunmetal machine plating (face side, neck, chest, arm, leg) with cyan light strips and a red glowing eye. Right half: charcoal T-shirt over a pale grey long sleeve, dark cargo trousers. White trainers. Cyan glow.
- m05 Calmed Marko: own new head, ADULT. Fair skin, short brown hair, relaxed closed smile, red headband with tails, white karate suit closed to the collarbone, red belt, bare hands, simple white shoes. Blue glow.
## Glow
Emissive textures/strips in the GLB, plus fx.json {"color":"#rrggbb","style":"aura|lightning"}. The aura itself is drawn by the viewer, so do not model it.
Judge under the roster light with shotw.js style renders. Say plainly what is weak. At most 4 heavy jobs run on this machine in total: use nice and one build at a time each.
