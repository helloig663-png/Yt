# Series 117

A multi-part series (Part 1, Part 2, Part 3 …) picked as genre 4 in "start vid".

## Rules (from the user)
- **Save everything about the series here the moment it's agreed** (lore, designs, mark, scripts, cast, endings), then commit and push.
- It's a series, so it comes in parts. Each part picks up where the last one ended.
- Every part ends on a **cliffhanger** that makes viewers want the next part.

## The Path marks (user's icon set, built by `tools/path_marks.py` -> `shared/marks/`)
Sheet: `sheets/marks.jpg`. Every Path has one symbol and one colour, the same in every part:
- Destruction (orange-red): a broken ring split by a lightning crack, a dot in the middle, three triangles flying off.
- The Hunt (teal): a target (two rings, centre dot) with an arrow shot through it diagonally.
- Erudition (blue): an open book with lines on its pages and a white four-point star above it.
- Preservation (gold): a shield inside a shield, a small cream shield in the middle.
- Abundance (green): a sprout with two leaves on a ground line, a pale green drop above it.
- Harmony (pink): three overlapping rings with a white music note in the middle.
- **Enigmata (violet, improved)**: a ring broken at the bottom where a drip hangs, a solid violet hood draped over a white
  almond eye, a dark pupil with a glowing four-point star, shards breaking off the ring. Matches the hooded-eye logo.
Two versions each: `mark_<path>.png` = the glowing mark on a hand (as if lit under the skin); `badge_<path>.png` = an enamel
medallion with a bevelled gold rim for uniforms (chest badge + big badge on the cape's back).
There are only these seven Paths (no 'academy' Path: the user asked). Marks sit BIG on the FRONT of the forearm/hand, glowing,
so they read on camera: Ren right arm, Milo right arm (short sleeves), Draven left arm (his right wears the gauntlet).

## Places and props (Part 1; reuse them in later parts)
- Map `academy` (`tools/gen_map_academy.py`, sheet `sheets/places.jpg`): cobblestone castle academy with six Path banners,
  the Erudition tower (blue windows), courtyard + crystal fountain, the ARENA (sand, stands, teachers' box, a breakable south
  wall over a dark tunnel), the Hunt's RANGE, the GREAT HALL (marble checker floor, stained glass, Path banners, stage with the
  sorting pedestal), the TRAINING HALL (where Ren sweeps), the ERUDITION STUDY, and the SKY of the Sovereigns (each Path's
  symbol drawn as a constellation).
  **Every Path's place is themed in its colour and symbol** (user): DESTRUCTION = the arena (scorched reddish sand with the
  burnt-in mark, dark battle-worn walls with glowing orange cracks and iron spikes, broken pillars, Destruction banners, the mark
  over the gate); THE HUNT = the range (pine forest, teal targets and pennants, an antler arch with the mark, a lookout tower);
  ERUDITION = the tower (blue windows, long banners, the mark near the top) and the study (floating glowing books, star-chart
  ceiling, blue rune ring and the mark on the floor, telescope); PRESERVATION = the bastion (gold-trimmed sandstone fort, gold
  domes, the shield mark over the gate, ward circle, pylons with gold crystals, shield racks); ABUNDANCE = the greenhouse (glass
  house, the healing tree with glowing drops, flower beds, a healing cot); HARMONY = the pavilion (round marble pavilion, pink
  dome, three glowing interlocking rings, chimes, harp, drums, cushions).
- Props (`tools/models_s117.py`, sheets `sheets/props.jpg`, `sheets/monster.jpg`): **the Crawler** (Part 1 monster: dark
  armoured brick beast, six glowing eyes, bone claws and horns, crystal spikes and cracks glowing **violet**, a quiet hint of
  the forgotten Path), the breakable arena wall (+ cracked + rubble), Ren's broom, the Book of Paths (six marks, a page with
  only '?'), the sorting crystal (glows in the kid's Path colour), a **magic** recurve bow (glowing teal energy limbs, a string of light, a crystal above the grip) + light arrows (user), Preservation barrier (+ cracked), boulder
  (+ split), teacher's lens, glowing book, wilted/healed flower.

## Lore (from the user)
- **Ren was born with the Enigmata path.** It's his from birth, not something he finds or joins.
- **The path itself is long forgotten.** Nobody around him knows what it is any more.
- Ren carries the Enigmata mark (below). Where it sits on him (hand, wrist, palm) is decided in Part 1 and then never
  changes. It's added on top of his standard noob look, which stays exactly as in `shared/characters.json`.

## The Enigmata (design agreed with the user)
References: `ref/enigmata_front.jpg`, `ref/enigmata_back.jpg`, `ref/enigmata_mark_options.jpg`.
Build it in 3D and match these closely (shape, colours, layering). Palette: night-sky black background, deep purple cloak,
violet outlines/glow, cream-white mask and robe panel, lavender accents.

**Front**
- Tall hooded cloak, deep purple, falling wide to the ground.
- Huge almond/eye-shaped hood opening, outlined in violet, black inside. A glowing violet ring sits in the middle of it,
  so the hood itself reads as a giant eye.
- Inside the ring: an oval cream-white mask. A dark purple diamond on the forehead with a small purple dot under it,
  closed eyes (two short lines), dashed tear streaks running down from both eyes, a soft smile, a crack at the upper right.
- Violet outlined triangle shards float around the head like a broken crown.
- Down the front: a cream robe panel with a pointed-arch top and faint vertical seam lines, with a dark purple
  almond-shaped slit across it (a closed eye).
- Around it: small lavender cards with an eye on each, little rings and star specks drifting (layers at different
  depths, drifting at different speeds).

**Back**
- A second eye is hidden in the back of the hood (dark purple oval, open violet eye with lashes, a seam down the
  middle), so it's watching even when it turns away.
- The mask's white ribbons are tied at the back of the hood, the tails hanging down.
- The cream back panel has a purple band with a tied ribbon hanging from it.
- Same floating shards, eye cards and specks as the front.

## The Enigmata mark (logo)
Four options were generated (`ref/enigmata_mark_options.jpg`, white + lavender on black):
1. A hood over an eye with a four-point star pupil, inside a ring with a drip at the bottom.
2. A shattered eye with a star pupil and crescent, shards flying off.
3. A keyhole inside a ring, a closed lashed eye in the keyhole and a star below.
4. A crescent mask with flowing ribbons.
**Chosen mark: option 1, the hooded eye** (`ref/enigmata_mark.png`): a lavender hood over a white almond eye with a black
pupil holding a white four-point star, inside a white ring with a small drip/spike at the bottom. The user said "use any
but make sure it's consistent": use exactly this mark, same shape and colours, every time it appears in every part
(signs, doors, skin, cards, the title card). Never switch to the other three.

## Still missing
- Sovereign designs for Hunt, Erudition, Preservation, Abundance (the user sends them one by one).

## World (from the Part 1 script)
- Everyone is born with a mark that shows their Path. Paths: Destruction (break anything), The Hunt (speed and aim),
  Erudition (knowledge), Preservation (protect others), Abundance (heal), Harmony (lift everyone around you).
- Each Path is watched over by a Sovereign, a god among the stars.
- School: on the first day kids show their marks and get sorted. Destruction trains in the arena, The Hunt at the range,
  Erudition in the tower. The Path Trials = the day every student fights to prove their Path is worthy.
- Ren seemed Pathless (no mark, no glow); he swept the training hall. His mark (the Enigmata hooded eye) first appears
  ON HIS HAND in Part 1, burning, after the monster vanishes.

## Recurring cast (from the user) and the parts they belong to
- **Ren**: the Pathless noob with the unknown mark (Enigmata). Every part.
- **Milo**: the little kid Ren saves, the first to forget the monster. Part 1.
- **Draven**: the Destruction bully, who freezes in front of the monster. Parts 1–2.
- **Mr Sable**: the headmaster hiding secrets about the mark. Parts 1 and 3.
- **Kai**: Ren's best friend, the first whose memory Ren erases. Part 2.
- **Lumi**: the Preservation classmate who helps Ren escape. Part 4.
- **Noct**: the hunters' leader, who secretly has the same mark. Part 4.
- **Destruction Sovereign**: the god who wants Ren captured. Part 3 onward.
- **Enigmata Sovereign**: the vanished god, appearing as the giant eye. Part 5.
- **Destruction Sovereign** (user's improved sketch `ref/sovereign_destruction_v2.png` is the one to follow; v1 `ref/sovereign_destruction.png`):
  v2: arms go straight OUT from the shoulders, then the hands turn UP with open clawed fingers; the round head has a bright ring
  outline with the Destruction symbol inside; an ORANGE HALO behind the head (a ring with short spiky rays crossing it, a bit
  higher than the head), seen from the front and the back (`ref/sovereign_destruction_back.png`: from behind the head is a plain
  white circle). ARMS (latest, `ref/sovereign_destruction_arms.png`): hang down the sides from the shoulders in a soft curve,
  opening out at the hips, hands turned out with palms up and fingers spread (natural); POSE (latest, `ref/sovereign_pose_reference.jpg`):
  arms out wide, down to the elbows, forearms reaching out almost level, open hands palms up at waist height.
  HEAD = the Destruction symbol itself, in glowing 3D (no ball). ROBE: shaped like the Enigmata Sovereign's cloak, soft faceted
  folds that fade into darkness at the hem, no visible outline (`ref/robe_style_reference.jpg`, drapery style only). Otherwise as v1: its HEAD is the Destruction symbol (glowing); a long
  bell-shaped DRESS filled with stars; ARMS spread wide behind the body like someone opening for a hug (but it isn't one),
  elbows bent down, long clawed fingers; at the dress's hem, lots of glowing orange PARTICLES dripping down.
- Sovereign designs arrive one by one from the user (Harmony next). Until a Sovereign is designed it is shown only as its
  constellation in the sky.
- **Harmony Sovereign** (user): the same as Destruction (symbol head - the Harmony rings in 3D, halo, faceted starry robe fading at
  the hem, dripping particles), all in Harmony pink, but the HANDS are clasped in front at belly height with the fingers
  interlaced (`ref/sovereign_harmony_hands.jpg`).
- Designed so far: Enigmata (the hooded eye), Destruction, Harmony.
- **Sky layout** (user, `ref/sky_layout.png`): Destruction (left) and Harmony (right) stand BIG in front, side by side (they matter
  most); Hunt, Erudition, Preservation and Abundance are small and far, high up behind them. Don't show the Enigmata Sovereign before Part 5.
  (Use the hooded Enigmata figure in `ref/` for this: the hood is the giant eye.)

Arc implied by the cast: Part 1 the mark appears and everyone forgets the monster; Part 2 Ren erases Kai's memory
(the Enigmata power touches memory); Part 3 the Destruction Sovereign wants Ren captured, Mr Sable's secrets;
Part 4 on the run from hunters, Lumi helps him escape, Noct has the same mark; Part 5 the Enigmata Sovereign appears.
Each character keeps the exact same look in every part: specs in `stories/series117/cast.py`, descriptions in `CAST.md`.
Look of the school: **magic academy** (user's call): capes lined in Path colours, glowing gem clasps, gold trim, crests.

## Parts so far
- **Part 1** (`stories/08_series117_part1/script.txt`, user's own script, told ABOUT Ren in the third person - "Ren ... he" - user's final version; "Ren's POV" meant the story follows Ren): Pathless Ren saves Milo from a monster at the
  Path Trials; the monster vanishes, the mark burns onto his hand. Cliffhanger: nobody remembers the monster except Ren,
  and his mark belongs to a Path nobody was supposed to know.
  **DELIVERED (v2, 94.8 s)** - `renders/08_series117_part1_final.mp4` (local; over GitHub's 100 MB limit). Where Part 2 picks up:
  Ren (`ren_marked`) has the violet Enigmata mark on the FRONT of his RIGHT forearm; the monster turned to ASH and blew away
  (Thanos-snap style) when the claw came down on Ren, who stood arms spread in front of Milo; the breached arena wall is whole
  again, no dust; Milo and everyone else remember NO monster; Mr Sable went pale in the teachers' box and watched Ren.

- **Part 2** (`stories/13_series117_part2/script.txt`, user's own script + a short recap for new viewers; SCRIPT APPROVED by the user, one
  paragraph). Agreed with the user (Dec 2026):
  - Opens with "In this world, ..." (the marks), then "In the last episode, a monster attacked, ..." = a small recap for new viewers; third person, like Part 1.
  - Kai is an ERUDITION student: he notices things, and finds the torn-out page ("Enigmata" burned into the edge) in the oldest Book of Paths.
  - Kai is the FIRST real memory erased. Draven only PRETENDS to forget (he saw the mark blaze violet).
  - Ren's mark stays on his right forearm, hidden under a bandage until Draven rips it off.
  - Characters speak only a few short lines, always with moving mouths.
  - Cliffhanger into Part 3: Draven kneels under the stars and reports Ren to the Destruction Sovereign ("I found him"), who then wants Ren captured.
  **DELIVERED AND APPROVED (v2, 106.3 s)** - `renders/13_series117_part2_save.mp4` (smaller copy in git; the user has the full-quality file). Where Part 3 picks up:
  - Ren (`ren_marked`): bandage GONE (Draven ripped it off), the mark is bare on the right forearm; Ren ran out of the Erudition tower alone, shaking.
  - Kai: every memory of Ren is erased ("Who are you?"), does not know what happened; the knowledge of the torn page and the notebook ("it GLOWS ?!", "Mr Sable is
    ALWAYS watching him. WHY?") still exist on paper in the tower: a way back for later.
  - Draven remembers everything, saw Kai's memory go from the tower stairs, and has told the Destruction Sovereign. Ren does not know.
  - Mr Sable follows Ren around and has not been told anything.
  - Look: every scene from the past uses the `flashback` action + `recap` grade (user). Recaps of Part 2 in Part 3 get it too.

- **Part 3** (`stories/14_series117_part3/script.txt`, the user's own script + opening and recap in the Part 2 format; SCRIPT, CAST, PROPS AND PLACES APPROVED by the user, Dec 2026). What it fixes for the series:
  - The Destruction Sovereign hears Draven's prayer: the sky over the academy turns RED, every Destruction mark burns, its voice shakes the walls ("Bring me the Pathless boy."), every Destruction kid hunts Ren.
  - Kai walks past Ren and does not even look at him.
  - **The secret of the seventh Path** (Mr Sable tells it): long ago there were SEVEN Paths. Enigmata = the Path of MEMORY; its kids could make anyone forget anything, even the gods. So the Sovereigns hunted
    every Enigmata mark until none were left, BURNED its page out of the books (user: "not be torn, but burned"; what the fire left is the scrap with the word "Enigmata" that Kai and Ren found) and made the whole world forget. Mr Sable remembers "because I was there" (how he can remember, and how the Sovereigns made the world
    forget, is left open: mysteries for later parts).
  - **Where the key comes from (approved by the user):** Mr Sable was a boy when the seventh Path was hunted down, and he saw it. The last Enigmata kid (a girl) pressed her silver key into his hand. He has kept it ever since.
  - Mr Sable gives Ren the old silver key with the violet stone: it opens **a door beyond the forest** (never shown yet).
  - Mr Sable stands in front of Ren, arms spread wide, like Ren in front of Milo; the Sovereign's light takes the office; it goes silent. What happened to him is NOT shown.
  - Cliffhanger into Part 4: Ren alone in the silent night forest with the key; a bowstring is drawn in the dark above him: the Sovereign has called **the hunters**.
  **DELIVERED (v1, 99.5 s), waiting for the user's corrections** - `renders/14_series117_part3_save.mp4` (smaller copy in git; the user has the full-quality file). Where Part 4 picks up (as the pictures show it):
  - Ren (`ren_bandaged`): bandage on the RIGHT forearm, alone in a clearing of the dead forest at night, looking up; he has the silver key with the violet stone.
  - Three hunters stand on the branches above him, one of them with an antlered bone mask, bows drawn on him (no arrow is shot yet). Noct and Lumi have not appeared yet.
  - The sky over the academy is red, the god stands over the castle; the office window is open and dark, the door is in pieces. Nobody knows what happened to Mr Sable.
  - Kai walked past Ren and does not know him. Draven and the Destruction kids hunted him inside the academy; none followed into the forest on screen.

## Part 3 kit (props, places, look) - `stories/14_series117_part3/`
Map `academy3` = the old places + the new ones (`sets.py`; quick maps with `sets.py court | hall | hallway | tower | office | stones | star valley`). Sheets: `sheets/places_1..4.jpg` (every place with its scene), `sheets/props_all.jpg`.
- **THE RED MORNING** (presets `redsky`, `redback`, `redhall`, `redpass`, `redgreat`): the same academy under a dark blood-red storm; the **Destruction Sovereign stands over the castle** (prop `sky_sovereign` at (0, -96, 152), scale 5: head = the
  symbol, halo, crystal robe) and **burning meteors fall in the sky, never to the ground** (user). Ash and embers fill the air.
- **MR SABLE'S OFFICE** (`tower_set.py`, a tower behind the castle, OX -16, floor 6.2): ceiling = a star chart with ALL SEVEN signs, rug, desk, fireplace, door with bar, bolts and an eye lock (`office_door`, `office_door_glow`, 18 `door_shard_*`,
  `light_claw` = the Sovereign's hand of light), window over the lawn (`office_window`, limbs winL / winR), **the old painting** under a violet cloth (`old_painting`, `dust_cloth`: seven signs, seven stones, the three kids), and **what he kept**: an
  Enigmata mask under glass, a rag doll, an eye card.
- **THE LAWN, THE OLD WALL, THE FOREST WITH A FACE** (`forest.py`; user: "make the forest more intimidating"): a gate, then a mouth of roots with hollow eyes, ribs, thorns, bone charms, stag skulls, old arrows, blinking eyes, ghost lights; a clearing at
  (-16, 262) where the hunters stand in the trees (`perch('stag' | 'raven', q, ...)`).
- **LONG AGO** (`stones_set.py`, always `flashback` + grade `longago`): the hill of the seven stones (`stone7`, `stone7_dead` eye hacked out, `stone7_broken`), the seven signs in the sky (`sky_sign_<path>`), the stone table with the books
  (`oldbook_7` whole -> `oldbook_burn` + action `burn`), the valley of violet lights under the six gods (`mark_light`, `sov_beam`, map `star valley`), the last night (`agonight`).
- **The silver key** (`silver_key`, `silver_key_chain`): a ring that is an open eye with a violet stone. After he gives it away Mr Sable is `sable_nokey`.
- **The Enigmata kids float** (user): no legs, the robe ends in torn points, clouds of purple mist underneath. In every part.

## Part 2 kit (props, places, look) - `stories/13_series117_part2/`
**Look upgrade for the whole academy (user, Part 2):** instanced foliage for every tree, pine, hedge, vine, flower and lawn (`tools/academy_foliage.py`), noise
displacement on all stone (`map.displace`), PBR surfaces (`map.pbr`: normal + roughness + occlusion maps, sky reflections), shadow mapping from the sun AND the
two main lamps of a shot, and a particle system (`preview/particles.js`, `map.particles` + story `{a:'fx', kind:'ps', type, t, d, at}`). Part 1's places have it too.
**Places** (`tools/academy_part2.py`, coordinates in its docstring; sheets `places_a.jpg`, `places_b.jpg`):
- HALLWAY (x -300): vaulted, windows on +X, classroom doors, notice board, suits of armour, a dark side passage at z 12.75 where Kai watches.
- CLASSROOM (x -385): "The six Paths" blackboard, nine desks, shelves of potions, turning orrery, Mr Sable's doorway in the back wall (x +7).
- ERUDITION TOWER (x -470): round reading room, stone stairs up the -X side (`stair_h(angle)`: Draven's shadow), way out on -Z (prop `tower_door`), the
  FORBIDDEN ARCHIVE behind the iron gate on +Z (prop `forbidden_gate` at z 18), book pedestal at z 24.6, top y 3.6.
- DESTRUCTION ALTAR (-670, -14), inside the star sky: look +Z and the Destruction Sovereign fills the sky.
- Light presets: `hallday` (sun through the windows), `hallmoon` (night indoors), `altarnight`.
**Props** (`p2_models.py`, sheet `props.jpg`): oldbook_closed (six gems round an EMPTY seventh socket), oldbook_0 / _1 / _2 (limb `page` turns), oldbook_torn
("Enigmata"), forbidden_gate + gate_chain + padlock_open, tower_door, kai_lantern (blue flame), kai_notebook, bandage_roll / _strip / _heap.
**Magic** (particles): `enigma` + `hush` on the mark, `memory` with `to` = gold sparks leave a head and are pulled into Ren's mark, turning violet (sheet `magic.jpg`).

**Emissive lights, colour grades, glass, water** (user, Part 2) are on in this map. Grades used: golden (everyday), `recap` (last episode), `tense` (the tower), `violet` (the power at work),
`erased` -> `lonely` (after the memory is gone), `ember` (altar). Face kinds `blank` (wiped: grey irises) and `blink`.

## Reusable kit (built for Part 1 - use it again in every later part)
Rebuild everything with `sh stories/08_series117_part1/make.sh` (map, models, hair, cast, story, re-time). A new part: copy
`stories/08_series117_part1/build_story.py` (helpers, coordinates, crowd, physics, effects are all in it) and `make.sh`.

**Characters** - specs `stories/series117/cast.py` -> `cast_actors.json`; close-up sheet `sheets/heads.jpg`, students/teachers `sheets/npcs.jpg`.
- Main: `ren` (classic bald yellow noob - his signature look, keep it), `ren_marked` (+ Enigmata mark, right forearm), `milo`
  (little Harmony kid, wizard hat over curls, band-aid, scale 0.78), `draven` (Destruction bully: black hair swept into
  crimson-tipped spikes + black sweatband, scar, spiked shoulder guard, gauntlet; mark on his LEFT forearm), `sable` (headmaster:
  mortarboard over slicked silver hair, round glasses, goatee, starry robe, violet-lined cape, old silver key), `sable_pale`
  (same man, skin only a little ashen - user: never a different skin tone), `pres` (the Preservation girl: dark bob, gold clip).
- 12 students (uniform: navy coat, Path-colour tie/lapels/cuffs/cape lining, crest + back emblem, sleeves ROLLED TO THE
  ELBOW so the forearm mark shows): archer, reader, healer, smash1, smash2, s_hunt2, s_ero2, s_pres2, s_abun2, s_harm2, s_dest3, s_hunt3.
- 3 teachers in robes with Path-colour stoles: t_ero (grey bun, glasses), t_hunt (full grey swept-back hair), t_pres (auburn bob).
- Crowd: `build_story.py` clones the students into c0..c21 with other hair/skin/faces (`STU`, `HAIRS`, `SKINS`, `FACES`).
- Faces (`preview/faces.js`): big bold Roblox-catalog style (FACE_SCALE 1.85, INK_W 1.3); kinds smile, happy, laugh, neutral,
  sad, shock, scared, angry, smug, sleep, cry, **brace** (> < eyes, gritted teeth), **confused**.
- Hair (`tools/hair_roblox.py` -> `shared/hair.json`, the `r_*` styles): r_short, r_messy, r_spiky, r_curly, r_long, r_ponytail,
  r_pigtails, r_buns, r_bob, r_swept, r_cap, r_beanie, r_bucket, r_granny_bun, r_horseshoe, r_draven, r_mortarboard - many
  tapered curved LOCKS + sub-strands, strand texture with sheen. Nobody bald except Ren.
- Poses (engine ANIMS): raise_mark (arm up and out, the forearm mark faces the camera), show_mark (looks at his own hand),
  arms_out (spread to protect), brace, hold_low, sweep, punch, smash, bow_aim, shield_up, knocked, downed, trip, kneel, sit,
  pointlaugh, cheer, shrug, headshake, lookup, hand_out.
- Talking: every line has a `talk` span; the mouth follows the voice and the head nods (user rule).

**Props** (`tools/models_s117.py`): crawler (limbs armR/armL/legL/legR/jaw/tail; claw raise armR [110,0,0]); arena_wall /
arena_wall_c1 (cracked) / rubble / debris_l,m,s; **broom** (real corn broom; grips in build_story: BROOM_SWEEP, BROOM_UP,
BROOM_SPEAR, BROOM_ARMOUT); **sort_crystal** (six-sided quartz point, glass shell + glowing heart, colour 'main'; make one prop
per colour and show/hide); **boulder / boulder_split** (real faceted rock, engine shape 'Rock'); bow (magic, attach BOW_GRIP to
the left hand) + arrow; barrier / barrier_cracked / barrier_shard (+ `_barrier_cells` for the shatter); book_paths (six marks +
a '?' page; yaw 0 reads the right way up from the hall side); lens (LENS_GRIP); glow_book (the only thing that may float);
flower_wilt / flower_bloom.

**Places** (map `academy`, `tools/gen_map_academy.py`; floor tops y 0.2; actor h = height above 0.2):
- Courtyard (0, 30): fountain + crystal at (0, 20); castle facade z 72 with a real clock face on the spire.
- Arena AC (0, -130): sand r 30, wall r 31, breach south (beast tunnel behind), gate north (z -99), teachers' box over the gate
  (Sable's seat (0, 12.8 top, -94); a stone plaque on the gate lintel blocks the view from the sand - film the box from the side
  or from inside it); stands: tier t bench top 7.7 + 1.6t at r 32.8 + 2.6t (`seat()`, `stand_on()` helpers); Ren's lonely
  seat tier 2 at 103.5 deg (east); rough rock training stones at AC + (-14,-8), (-17,-4), (-12,-2).
- Range RX -150, RZ 30: targets at x RX-16+8k, z RZ+44 (shoot down your OWN lane: x = target x).
- Great hall X0 420: stage top 2.6 (h 2.4), dais top tier h 3.92, crystal cradle (420, 7.8, 30), teachers' table top 5.45 z 36.
- Training hall X1 560 (z -16..16; keep cameras INSIDE the walls), study X2 700 (reading table top 3.7 with realistic candles,
  four stools at r 6.4 - sit on them: h = 2.0 - 1.5 x scale), Preservation bastion (170, 20), Abundance greenhouse (170, -80),
  Harmony pavilion (-150, -80; floor h 0.8; drums on the west side), the Sovereign sky X3 -700 (light 'night').

**Effects** (engine, story actions): `disintegrate` (Thanos-snap: patchy shader dissolve + drifting dark ash, prop must stay
visible until it ends), `fx` kind `burst` (a real light source flaring + glow + ground shockwave; size scales it - keep it
small close to the camera), `edgeglow` (user's reference: dark smoky colour tendrils creeping in from the screen edges and
pulsing - use INSTEAD of full-screen flashes), physics in `tools/physics_fx.py` (tumble, arrow_bounce, shatter_shards),
smoke/shards/sparkle/motes, camkick on every impact. Engine shapes: Rock, Cone, Flame, Hex.
