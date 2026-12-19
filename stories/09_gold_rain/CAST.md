# Cast: "In This World, Rain Is Gold 🌧️" (story 09)

Specs: `cast.py` → `cast_actors.json` (engine + Studio). Outfits are **3D layered clothing** (`tools/layers.py`). New hair in
`new_hair.py` (→ `shared/hair.json`), new faces in `preview/faces.js` (gran9, bea9, leo9, hend9, mayor9, wx9, gpa9; new face
features `toothy`, `goldTooth`, `shadow`). Sheets: `cast.jpg` (fronts), `sheets/heads.jpg` (hair from 4 sides), `faces.png` (every character × 11 emotions).

## Ren (MC, narrator, "I")
- Role: "Basement Boy": lives in the only house in town with a plastic doorknob, never catches gold, runs out into the rain
  for the first time to save Leo.
- Look: classic noob, exactly `shared/characters.json` → `ren`. Face classic (changes with emotion).

## Grandma
- Role: locks the doors and takes the kids to the basement whenever the clouds turn yellow. "Nothing falls from the sky for free."
  Shows Ren the 1979 photo: "The sky isn't giving us gold, Ren. It's fishing. And the gold is the bait."
- Skin: deep brown. Face **gran9** (kind eyes, round gold glasses, white brows, pink lips, wrinkles, nose).
- Hair **gran_bun**: silver hair combed up from the nape and temples into a high twisted bun, soft waves at the temples, a low magenta headband with a bow and a gold bead.
- Outfit: mustard knitted shawl with a fringe, long green floral dress, big wooden-bead necklace, gold ball earrings, maroon slippers. Scale 1.04.

## Bea (Ren's little sister)
- Role: "Why can't we catch gold too?" At the end she runs out with her bucket when it rains candy.
- Skin: medium brown. Face **bea9** (big anime eyes with lashes, brown irises, freckles, blush, gap tooth).
- Hair **afro_puffs**: two big curly afro puffs (radiating curls) with pink bobbles, hair pulled up into them, baby curls on the hairline.
- Outfit: yellow raincoat with wooden toggles, pockets and the hood down at the back, pink polka-dot leggings, red rain boots. Scale 0.78.
- Prop: pink sand bucket.

## Leo (best friend)
- Role: the richest kid; gold sneakers, gold backpack, a net as big as a car. Tries to give Ren a coin after every storm.
  "I'm catching a thousand coins, Ren." "You're just jealous, Basement Boy." Lets go of the gold at the end.
- Skin: light. Face **leo9** (big toothy grin, thick brows, one raised).
- Hair **quiff**: big blond quiff of layered locks rolling back over the top, short combed sides, sideburns.
- Outfit: pink polo with a white popped collar, gold chain, gold sunglasses hooked on the placket, gold watch, gold backpack with
  straps over the shoulders, navy chino shorts, white socks, gold sneakers.
- Props: giant gold net, his sack of a thousand coins.

## Mr. Henderson (neighbour)
- Role: the first one the hook takes: he won't let go of his sack of gold and goes up into the clouds, kicking. Next morning: For Sale sign.
- Skin: fair pink. Face **hend9** (small eyes, bushy ginger brows, nose, bags) + a **3D ginger walrus mustache**.
- Hair **side_swoop**: thick ginger hair, deep side parting, a big swoop combed across the top, short sides, sideburns (not bald).
- Outfit: maroon satin robe with a belt and dark lapels over blue-and-white striped pyjamas, gold slippers. Scale 1.08.

## The Mayor
- Role: built a 20-foot solid gold statue of himself in the town square. At the end the hook takes the statue; he runs out in his pyjamas, screaming.
- Skin: dark brown. Face **mayor9** (thick brows, wide toothy grin with a gold tooth, nose).
- Hair **slick_back**: glossy dark hair combed straight back over a full crown, short sides.
- Outfit (and the statue): purple suit with dark lapels, white shirt, red tie, gold buttons and watch chain, gold sash. Scale 1.1.
- Pyjamas (`mayor_pj`): purple silk pyjamas with gold stars, the gold sash still on, gold slippers.

## The weather lady (on TV)
- Role: the most famous person in town. "Tomorrow, seventy percent chance of gold!" / "Tomorrow, one hundred percent chance of gold!"
- Skin: olive. Face **wx9** (lashes, arched brows, teal eyeshadow, red lips, beauty mark).
- Hair **glam_curls**: long glossy red hair lying on the shoulders, ends flipping up, a swept side fringe.
- Outfit: teal blazer with dark lapels and a gold star pin, white blouse, black pencil skirt, red heels. Scale 1.06.

## Grandpa (1979 photo only)
- Role: in Grandma's photo next to a wheelbarrow full of gold. "He didn't move to the city either."
- Skin: brown. Face **gpa9** (thick brows, big mustache, blush). Hair **afro_pick**: big round afro of radiating curls with a red afro pick.
- Outfit: brown leather jacket with wide lapels, orange shirt with a big 70s collar, denim bell-bottoms. Scale 1.08.

## Background NPCs (keep the same in every shot)
- Townspeople with upside-down umbrellas and buckets, the baker (driveway paved in coins), kids on new bikes, kids at school
  ("Basement Boy"), the Henderson street neighbours. Cloned from a fixed list with set skins, hair and outfits.

## Monster / key props (to build next)
- **The Hook**: a giant golden fishing hook (barb, eye, line as thick as a tree) coming down out of yellow clouds; swings and
  "sniffs" over roofs, goes through roofs, rises with whatever gold it caught.
- Gold coins (cookie-sized), the gold rain, the 20-foot gold statue of the Mayor (from his own model), For Sale signs,
  Ren's plastic doorknob, the basement (flashlight), the 1979 photo + wheelbarrow, Leo's net and sack, Bea's bucket, candy rain.
