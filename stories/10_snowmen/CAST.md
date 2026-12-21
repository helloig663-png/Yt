# Cast: "In This World, Snowmen Come Alive on the First Night of Winter ☃️" (story 10)

Specs: `cast.py` → `cast_actors.json` (engine + Studio). Outfits are **3D layered clothing** (`tools/layers.py`). New hair in
`new_hair.py` (→ `shared/hair.json`), new faces in `preview/faces.js` (mom10, tess10, patel10, holl10, wx10; new face features
`rednose`, `dimples`, glasses `square`). Snowmen in `snow_models.py` (→ `shared/models.json`, engine material `Snow`).
Sheets: `cast.jpg` (fronts), `sheets/heads.jpg` (hair from 4 sides), `faces.png` (every human × 11 emotions),
`sheets/snowmen.jpg` (snowmen turnarounds), `sheets/snow_faces.jpg` (Lumpy and Bartholomew × 7 faces).

## Ren (MC, narrator, "I")
- Role: builds the worst snowmen in town; his snowman Lumpy leads him to Mrs. Holloway's secret.
- Look: classic noob, exactly `shared/characters.json` → `ren`. Face classic (changes with emotion).

## Mom
- Role: "Don't get attached, Ren. Everything made of snow says goodbye." (Proved wrong at the end.)
- Skin: warm tan. Face **mom10** (lashes, arched brows, red square glasses, coral lips, blush).
- Hair **waves_band**: shoulder-length chestnut waves, a centre parting, the ends curling out, a red knit headband at the hairline.
- Outfit: forest-green cable-knit long cardigan (wooden buttons, patch pockets) over a cream turtleneck, dark jeans, red slippers.

## Tess (best friend)
- Role: builds a giant snowman in a police cap. "Ren, your snowman looks sick." Cries on Melting Day; pulls her snowman over in a wagon.
- Skin: deep brown. Face **tess10** (big anime eyes, thick brows, dimples, freckles, blush).
- Hair **braids_muffs**: long box braids down her back with gold beads on the ends, fluffy pink earmuffs on a pink band.
- Outfit: purple quilted puffer jacket with a white zip, long mint-and-white striped scarf with a fringe, mint cuffs, black
  leggings, white snow boots with fur cuffs. Scale 0.86 (a kid).

## Mr. Patel (neighbour)
- Role: his snowman wears a bathrobe and just sleeps on the lawn; he carries it across the street, still asleep.
- Skin: brown. Face **patel10** (sleepy lidded eyes, bushy dark brows, nose, eye bags) + a **3D chevron mustache**.
- Hair **ushanka**: short grey hair under a brown trapper hat with a puffy tan fur roll and fur ear flaps folded up.
- Outfit: fluffy teal bathrobe with a belt over red plaid flannel pyjamas, yellow rubber boots. Scale 1.06.

## Mrs. Holloway (the house across the street)
- Role: never comes outside in winter, curtains shut, a chimney that never smokes; "a witch who can't feel the cold". Really
  she keeps her house freezing and saves every snowman in her basement. "Get him inside before he drips on my carpet."
  "Nobody ever asked."
- Skin: fair. Face **holl10** (kind eyes, half-moon gold glasses, white brows, a red nose from the cold, rosy cheeks, wrinkles).
- Hair **cloud_bun_needles**: white hair swept up into a big twisted bun with a pink and a blue knitting needle through it.
- Outfit: FOUR sweaters (a teal turtleneck, a mustard sweater with the longest hem, a cranberry one, a long grey cardigan with
  buttons and pockets: every cuff shows at the wrist), a long red-and-white striped scarf, a brown plaid tweed skirt, fuzzy boots.

## The weatherman (on TV)
- Role: "Big warm front coming. Melting Day is tomorrow."
- Skin: light tan. Face **wx10** (raised brows, big toothy TV grin, smile lines).
- Hair **anchor_wave**: glossy chestnut anchor hair, deep side parting, a big front wave.
- Outfit: navy suit, white shirt, ice-blue tie with a snowflake pin, ice-blue pocket square.

## The snowmen (models, one per face: smile, happy, laugh, neutral, sad, shock, sleep)
Limbs: `head` (turns / nods), `armR`, `armL` (point, wave). Coal eyes, mouths and buttons, carrot noses, stick arms.
- **Lumpy** (Ren's, ~4.6 tall = Ren's height): lopsided and leaning, lumps packed on, an upside-down tin pail tipped over one
  eye, one of Ren's yellow-and-green striped socks as a scarf (red heel and toe hanging down), a crooked carrot, one button
  missing, a shorter crooked left arm. Turns his head and points across the street.
- **Tess's police snowman** (~10 tall, perfect balls): navy police cap with a shiny visor, gold cord and badge. Writes tickets.
- **The chef snowman** (~6.4 tall): tall chef hat, red neckerchief, a curled twig mustache. Bakes snow cakes.
- **Mr. Patel's bathrobe snowman** (~6 tall): fluffy pink bathrobe with a shawl collar and belt, a sleep mask pushed up,
  pink slippers in the snow, arms hanging; always asleep.
- **Bartholomew** (~2.2 tall, 63 years old): old grey-blue snow, a red knitted scarf with a fringe, small round wire glasses,
  frosted twig eyebrows, a tweed flat cap, a droopy carrot, a crooked walking stick in his hand.

## Background (keep the same in every shot)
- The other snowmen on the street and the hundreds in Mrs. Holloway's basement (skating, playing cards, hats from fifty years
  ago), neighbours and kids on the street, all from a fixed list.
