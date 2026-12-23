# Cast: "In This World, You Only Get Older When Someone Sings You Happy Birthday 🎂" (story 12)

Specs: `cast.py` -> `cast_actors.json`. Outfits are **3D layered clothing** (`tools/layers.py`, round skirts = `round_skirt`). Hair is
**sculpted one-piece meshes** (`new_hair.py` -> `shared/hair.json`). Faces in `preview/faces.js` (`*12`).
Sheets (`sh sheets.sh` renders them all at once): `cast.jpg`, `sheets/heads1.jpg` + `heads2.jpg`, `sheets/body1.jpg` + `body2.jpg`, `faces.png`.

| Who | Role | Look |
|---|---|---|
| **Ren** | MC, narrator; eleven for seventy years | classic noob, exactly `shared/characters.json` -> `ren` |
| **Mom** | "Maybe next year, sweetie"; cough syrup; never gets a song either | still dressed like the 1950s: auburn **victory rolls** + red ribbon bow, red lips, beauty mark, teal polka swing dress with petticoat, white collar, pearls, red sash and shoes |
| **Otis (82)** | made the street promise; became a doctor; the cure | deep brown skin, **white coils**, white brows, gold round glasses, **gap in his teeth**; white coat, red braces, mustard bow tie, stethoscope, plaid trousers. Props: cane, doctor's bag |
| **Otis (kid, 11-12)** | sang so loud the windows shook | same skin, coils (black), gap and red braces; mustard striped tee, green shorts, knee socks. Scale 0.82 |
| **Otis (20)** | packs a suitcase and leaves | black coils, gap, brown suit, mustard tie |
| **Mrs. Duffy** | guards the promise; garden hose; the paper behind her calendar | copper **roller-set curls** with a daisy, freckles, stern brows; floral dress, green garden apron with a trowel, yellow rubber gloves and boots |
| **The mailman** | five dollars; "Happy birth..." | shaggy blond hair under a **navy postman's cap**, stubble, sleepy eyes; light-blue shirt, navy tie and shorts, knee socks, leather mail bag |
| **Miss Bell** | plugs her ears; twenty-nine since 1985 | teased bangs + **crimped side ponytail** in a neon scrunchie, blue eyeshadow; magenta power blazer, turquoise skirt, leg warmers, gold earrings |
| **Miller twin (9)** | got a song | black **twin buns** with red ribbons; rainbow tee, dungarees with a star, red shoes. Scale 0.8 |
| **Miller twin (8)** | nobody sang to him | black **bowl cut** with a cowlick; same outfit with a heart, yellow shoes. Scale 0.68 |
| **The lady at the bus station** | kind stranger who starts to sing | long dark **plait** over her shoulder, violet **beret**; long violet coat with cream buttons, yellow scarf |

What ties the three Otises together: skin, coils, tooth gap, mustard + red.

Background people (the street, the bus station) aren't listed but keep the same look in every shot.

## Props and places
- Props: `bday_models.py` (docstring lists every model, its origin and limbs), artwork `make_assets.py` -> `assets/`, sheets `python3 props.py` -> `sheets/props1..5.jpg`.
- Map `hush_town` (`tools/gen_map_hush.py`, coordinates in its docstring), sheets `python3 places.py` -> `sheets/places_*.jpg`, flicker scan `sh qa_places.sh <dir>`.
- The windows that "go quiet" are props listed in `windows.json`: draw the curtains with a limb action, scale [0.3,1,1] = open, [1,1,1] = shut.
- Hidden jokes / plants: the height chart ends in seventy years of "11"; the calendar has June 10 circled with "SHHH!"; the blackboard says "Happy 29th Miss Bell! (again)";
  Otis's name is first on the promise; his porch has two rocking chairs.
- **Instanced foliage** (user): `preview/foliage.js` draws `map.foliage` (written by gen_map_hush.py): blossom / leaf sprigs on shrunken dark cores, 3D grass tufts on the
  front lawns (clear of paths, porches, beds), petals on the ground; all sway a little. Costs about +40% render time on wide street shots, nothing indoors.
- **Real flowers** (user): every vase, pot, basket, bush flower and tulip is petal-by-petal (`bouquet` in `preview/foliage.js`: daisy, rose, cosmos, tulip, arching leaves, curved
  stems); `flowers()` and `plant()` in gen_map_hush.py place them, indoors and out.
