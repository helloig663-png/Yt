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
- The story so far and the recurring cast (grows with each part).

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
