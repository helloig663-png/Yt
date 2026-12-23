# Cast: "In This World, Your Phone Gets One Call From Tomorrow 📞" (story 11)

Specs: `cast.py` → `cast_actors.json` (engine + Studio). Outfits are **3D layered clothing** (`tools/layers.py`). New hair in
`new_hair.py` (→ `shared/hair.json`), new faces in `preview/faces.js` (mom11, dad11, bea11, milo11, double11).
Sheets: `cast.jpg` (fronts), `sheets/heads.jpg` (hair from 4 sides), `faces.png` (every character × 11 emotions).

## Ren (MC, narrator, "I")
- Role: turns twelve; his call from tomorrow screams "Don't go home!"; he obeys, and something takes his place.
- Look: classic noob, exactly `shared/characters.json` → `ren`. Face classic (changes with emotion).

## The other Ren (the thing that takes his place)
- Role: walks into the house with a key, eats pancakes with the family, looks at Ren through the window, whispers
  "I told you not to come home.", locks every door and waves goodbye.
- Look: **identical to Ren** (same spec). Face **double11**: Ren's eyes, but his smile/happy face is a grin far too wide,
  lined with little teeth. Every other emotion is Ren's own, so he only gives himself away when he smiles.

## Mom
- Role: "Future you is just being dramatic." Texts "So glad you changed your mind, sweetie! Pancakes for dinner!"
  "Very funny. You're sitting right next to me."
- Skin: light warm. Face **mom11** (lashes, arched brows, berry lips, freckles, a beauty mark, blush).
- Hair **claw_clip**: long chestnut hair twisted up the back of her head in a big tortoiseshell claw clip, side-swept top,
  two loose strands framing her face.
- Outfit: lilac knit sweater (knit collar and cuffs), mustard apron with white ties and a pocket, dark jeans, pink slippers.

## Dad
- Role: wears the party hat at the birthday; checks every lock twice. The locks turning at the end echo him.
- Skin: medium brown. Face **dad11** (small eyes, thick brows, black square glasses, nose, tired bags) + a **3D boxed beard**.
- Hair **flat_top**: dark hair brushed straight up into a flat, squared-off top, grey at the temples.
- Outfit: light-blue shirt with rolled sleeves under a navy argyle sweater vest, brown belt with a **big ring of house keys**,
  khakis, brown shoes. Scale 1.06.

## Bea (little sister)
- Role: stays up for Ren's call, cries, asks "did future me sound scared?"; later sits on the other Ren's lap.
- Skin: light. Face **bea11** (big sparkly green eyes, lashes, a tooth gap, blush).
- Hair **bow_pigtails**: two high brown pigtails with big pink bows, short bangs.
- Outfit: pink pyjamas with yellow stars, white piping, fluffy white bunny slippers with ears. Scale 0.72.

## Milo (best friend)
- Role: Ren sleeps over at his house; sees the doorbell camera: "Dude... that's you."; bikes home with Ren in the dark.
- Skin: deep brown. Face **milo11** (thick brows, one raised, a cheeky toothy grin, freckles).
- Hair **hightop_phones**: a tall hi-top of short twists, faded at the sides, big red gaming headphones over it.
- Outfit: orange zip hoodie (hood down, white drawstrings, kangaroo pocket) over a green tee, grey joggers, red high-tops. Scale 0.92.

## Background (keep the same in every shot)
- Neighbours on the street at night (a fixed list), all lights off except Ren's house.
