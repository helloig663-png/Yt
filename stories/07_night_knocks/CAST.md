# Cast: "In This World, Something Knocks Once for Everyone in Your House 🚪" (story 07)

Specs: `cast.py` → `cast_actors.json` (engine + Studio). Outfits are **3D layered clothing** (`tools/layers.py`). New hair in
`new_hair.py` (→ `shared/hair.json`), new faces in `preview/faces.js` (mom7, dad7, pell, harold), the Visitor in `tools/gen_models.py`.
Sheets: `cast.jpg` (fronts), `sheets/cast_3d.jpg` (front / 3/4 / side / back), `sheets/visitor.jpg`, `faces.png`.

## Ren (MC, narrator, "I")
- Role: "the door kid": has opened the door at midnight every night since he was six, never late. Breaks the streak on purpose.
- Look: classic noob, exactly `shared/characters.json` → `ren`. Face style classic (changes with emotion).

## Mom
- Role: "It's not counting to scare us, Ren. It's counting to keep us safe." (pays off at the end)
- Skin: light peach. Face **mom7** (lashes, arched brows, pink lips, blush).
- Hair **sleepmask_pony**: auburn high ponytail with a yellow scrunchie, pink sleep mask pushed up on her forehead.
- Outfit: lavender fluffy bathrobe (shawl collar, wide cuffs, belt with a knot and hanging ends) over pink star pajamas,
  purple star pajama pants, white bunny slippers (ears, pink nose).

## Dad
- Role: "It miscounted, buddy." Runs down the stairs: "Ren! What did you do?!"
- Skin: tan. Face **dad7** (thick brows, stubble, tired bags, nose).
- Hair **nightcap**: short brown hair under a long floppy blue-and-white striped nightcap with a pompom.
- Outfit: open red buffalo-flannel shirt with rolled sleeves over a white tee, grey joggers with cuffs, wristwatch, brown slippers.

## Mrs. Pell
- Role: lives alone at the end of the street for forty years, gets two knocks, sets a plate for "Harold" (died 1985).
  Says Harold "found a nicer family". At the end she lets him back in.
- Skin: fair. Face **pell** (kind eyes, cat-eye glasses on a gold chain, plum lipstick, wrinkles, mole).
- Hair **beehive_pin**: tall silver beehive, a front swoop, pearl pins, pink-plum velvet bow at the back.
- Outfit: plum cardigan with pearl buttons, cream blouse with a high collar and a cameo brooch, long grey skirt, black shoes.

## Harold (the Lodger)
- Role: the thing that "lived" with Mrs. Pell, moves into Ren's closet, eats the leftovers. "Hello, Ren. I'm Harold. Can I stay?"
  Dragged out by the Visitor; doesn't scream, just waves.
- Skin: **grey**. Face **harold** (wet-marble eyes that never close, too-wide toothy smile, wrinkles).
- Hair **flatcap_wisps** (reworked on request): a puffy brown newsboy cap (darker band, button, brim) over a rim of white hair
  hugging the head from ear to ear, with short sideburns.
- Outfit: brown cardigan with suede elbow patches, mustard shirt, green knit tie, grey slacks with cuffs, maroon slippers.
- Prop: Mrs. Pell's dinner plate / the leftovers.

## The mailman (opening example: one knock)
- Skin: brown. Face **confident** (stubble, raised brow). Hair **mail_cap**: navy postal cap with a black band and a gold badge.
- Outfit: light-blue shirt, navy collar trim, pocket and sleeve hems, heart patch, crossbody mail satchel, navy shorts, white knee socks.

## The Visitor (monster, prop model `visitor`, `visitor_point`, `visitor_grab`; design from the user's sketch)
- ~8.4 studs to the head, ~9.4 with the hat (ducks under the 7.4-stud front door). Long dripping grey double-breasted trench coat,
  collar up, belt. **Long arms** (user: "make his hand longer" meant the arms): the sleeves hang to the knees and the pale,
  bony hands with long fanned-out claw fingers dangle below the coat hem, near the ankles (coat sides flare only 3°).
- **Coat details** (user: "add some details, especially behind"): back yoke across the shoulder blades with piping, centre and side
  seams, a half-belt with two big buttons, a deep back vent with a buttoned flap, a brown mended patch with cross stitches,
  darker water stains, a ragged torn hem; epaulettes, buckled sleeve straps, flapped hip pockets and a brass pocket-watch chain.
- **Its head IS a 3D hourglass** (user's sketch, then "make it 3D"): bone-white caps and four posts, see-through glass bulbs,
  glowing gold sand heaped in the bottom bulb, a little left in the top, a thin stream through the neck (Neon: give it a halo at
  night). A wide-brimmed black hat with a tall round crown sits on the top cap.
- Limb tags armL/armR/legL/legR/head. Leaves wet handprints.

## Background NPCs (keep the same in every shot)
- The family next door: two parents and six kids in pajamas, lined up at their door.

## Props (`tools/gen_models.py`, sheet `sheets/props.jpg`)
- `front_door`: Ren's red six-panel front door, brass knob + key plate, peephole, mail slot, brass "12" plate. Limb `door`.
- `knob_insert`: close-up of the knob turning by itself (limb `knob`, rot [0,0,deg]; an embossed bar shows the turn).
- `handprint`: the Visitor's wet handprint (dark, glossy, very long fingers, drips). Goes on the door, 0.02 in front of it.
- `doormat` (WELCOME), `alarm_1159` / `alarm_1200` (Ren's red digital clock), `wall_clock` (reused, set to 12:00).
- `closet`: Ren's louvred two-door closet (limbs `doorL` / `doorR`, open OUTWARD with [0,100,0] / [0,-100,0]), shirts, a hoodie and a striped tee on hangers, boxes on
  the shelf; empty floor behind the clothes for Harold to sit on.
- `fridge` (leftovers in tubs, foil plate, "LEFTOVERS DO NOT EAT" note) / `fridge_empty` (empty tubs, crumbs). Limb `door`.
- `takeout` (opened noodle box), `drumstick` (Harold's hand prop), `plate_food` / `plate_empty`.
- `pell_table` (antique dark-wood pedestal table with claw feet, lace doilies, brass candlestick, two place settings) / `pell_table_one` (only her plate: Harold "moved out").
- `photo_harold`: a faded 1985 snapshot rendered from his own model (normal warm skin, kind eyes, same cap and cardigan),
  under glass in a dark wooden frame with a brass "HAROLD 1921-1985" plate (the black ribbon was removed: it read as a line).
