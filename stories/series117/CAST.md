# Series 117 cast (recurring: same look in every part)

Specs: `cast.py` → `cast_actors.json`. Hair: `new_hair.py` (→ `shared/hair.json`). Faces: `preview/faces.js` (milo, draven, sable).
Sheets: `cast.jpg` (fronts), `sheets/cast_3d.jpg` (front / 3/4 / side / back), `faces.png`.
**Magic academy look** (user): students wear navy academy blazers/vests with gold trim, a cape lined in their Path's colour,
a gold clasp with a glowing gem in the Path colour, a Path crest on the chest and a big Path emblem on the cape's back.
Path colours: Destruction crimson, The Hunt teal, Erudition blue, Preservation gold, Abundance green, Harmony pink, Enigmata violet.

## Ren (hero)
- Role: the Pathless noob, swept the training hall. Born with the forgotten Enigmata Path.
- Look: classic noob, exactly `shared/characters.json` → `ren`. **No uniform** (Pathless: the contrast is the point).
- After Part 1's ending: `ren_marked` = the Enigmata mark (glowing violet hooded eye with a star pupil) on the back/outside
  of his RIGHT forearm/hand (front face, big). Same place in every later part.

## Milo (Harmony, little kid, Part 1)
- Role: the kid Ren saves; the first to forget the monster ("What monster?").
- Size: 0.78 scale (little). Skin: warm brown. Face **milo** (big sparkly eyes, gap tooth, blush, band-aid on his cheek).
- Hair **wizard_floppy**: an oversized floppy midnight-blue wizard hat with a **gold** band, a yellow star on the front and a star
  pompom on the bent tip, over **thick dark curls** (three staggered rows round the sides and back, a curly fringe under the brim).
- Outfit (kept **off pink** so his pink Harmony mark and badge stand out): navy/gold/cream argyle sweater vest over a short-sleeved white shirt,
  gold bow tie, Harmony badge, small navy cape lined pink (the only pink), gold sleeve stripes, navy shorts, white knee socks with
  a gold stripe, white sneakers with navy toes. Mark: Harmony, big and glowing on the front of his right forearm.

## Draven (Destruction, the bully, Parts 1-2)
- Role: strongest Destruction student; freezes in front of the monster.
- Skin: tan. Face **draven** (narrow eyes, stern brows, smirk, scar through the left brow and eye).
- Hair **sweatband_spikes** + 3D spikes: short black hair, black sweatband with a crimson stripe, big black spikes with crimson
  tips swept back.
- Outfit: open navy academy blazer with crimson lapels and gold trim, sleeves shoved up (crimson cuffs), loose crimson tie over a
  black tee, Destruction crest (shattered burst), navy cape lined crimson with the burst emblem on the back, spiked steel shoulder
  guard on the left arm, steel Destruction gauntlet with a glowing crimson stone on the right hand, black fingerless glove (left),
  crimson studded wristband, black cargo pants with a crimson side stripe, black boots.

## Mr Sable (headmaster, Parts 1 and 3)
- Role: the headmaster hiding secrets about the mark; goes pale when he sees it.
- Size 1.06. Skin: brown. Face **sable** (heavy-lidded eyes, stern silver brows, round silver spectacles, wrinkles, never smiles).
- Hair **mortarboard**: black mortarboard with a gold tassel over slicked silver hair and a low knot; 3D pointed silver goatee and
  thin mustache.
- Outfit: long midnight starry robe (silver stars) to the ankles with gold trim, wide sleeves with silver cuffs, a tall stiff mage
  collar lined **violet** (a quiet Enigmata hint), plum waistcoat, white collar, silver lapels, a long silver chain with an **old
  silver key** with a glowing violet stone (the forgotten Path's secret), plain starry cape lined violet (no badge: he isn't shown with a Path).

## Kai (Erudition, Ren's best friend, Part 2) - APPROVED
- Role: notices everything; the only one who never called Ren "Pathless"; the first memory Ren erases.
- Skin: fair, freckles. Face **kai** (big amber eyes, one brow up, copper brows). When his memory goes: face kind **blank** (pale violet empty irises).
- Hair **kai_swept** (`kai_hair.py`, sculpted): copper, parted on his right, fringe swept to his left; brass magnifier goggles pushed up on it, a white
  feather quill behind his right ear.
- Outfit (kept **off blue** so his blue Erudition mark and badge stand out): open navy blazer with gold trim, tan lapels and cream cuffs rolled to the elbow,
  cream knit vest, oversized cream scarf with brown stripes and a fringe, navy cape lined blue with the Erudition badge on the back, brown trousers and
  leather boots, a leather satchel (left hip) with a scroll and two books. Mark: Erudition, big, front of his right forearm.

## Ren in Part 2
- `ren_bandaged` = classic Ren with a gauze bandage wound round his RIGHT forearm and hand; `ren_glow` = the same with the violet mark soaking through;
  `ren_marked` = the bandage ripped off.

## Part 3 (details: `stories/14_series117_part3/CAST.md`)
- The hunters `hunter_stag`, `hunter_wolf`, `hunter_raven` (sheets `sheets/hunters.jpg`, `sheets/hunters_night.jpg`); long ago: `eni_girl`, `eni_boy`, `eni_little`, `sable_boy`.
- Sculpted pieces: `hunter_shapes.py`, `enigmata_kids.py`, `old_days.py` -> `shared/sculpt.json` (tool: `tools/sdf_sculpt.py`).
- The three Enigmata kids of long ago are always `serious` (user), never smiling.
- Everything "long ago" uses the `flashback` action with the grade `longago` (not `recap`): violet stays a true violet there.

## Later parts (designed when they first appear, then fixed here)
- Lumi (Preservation, Part 4), Noct (hunters' leader, same mark, Part 4), Destruction Sovereign (Part 3+),
  Enigmata Sovereign (Part 5: the hooded figure in `ref/`, the hood is the giant eye).

## Background NPCs (keep the same in every shot)
- Students in the same academy uniform with their Path's colour; teachers in plain dark academy robes with Path-coloured stoles.
