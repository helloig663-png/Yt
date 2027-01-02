# Lessons from past sessions

Read before every "start vid". Add to it at the end of every session.

## Before the start-vid workflow (stories 01 and 02)

- The user cares most about the **Roblox look** (R6, classic faces, catalog-style clothes, brick suburb), **camera
  movement** and **captions**. Their reference frames showed one-word white captions at about 68% height, eye-level shots and warm light.
- Walkers crossing in front of the camera blocked the hook shot twice. Keep extras behind or beside the subject.
- In side-tracking walk shots the hero ended up with their back to the camera. Frame walk-ups at three-quarters.
- A caption hung about 0.15 s into the next shot after re-timing. Check the caption and cut boundaries after every re-time.
- The voice is ElevenLabs **Adam** sped up with the pitch raised. The user generates it and attaches the MP3, since
  this session can't download it. A first upload was only 4.6 s long (text cut off), so check the upload's length.
- The user wants the **style** copied, never the channels' story ideas. Don't lecture about copying.
- Keep vidIQ and ElevenLabs credit use low, and say the cost when spending.

## Session: story 03 "Last Words" (test run, 5 s)

- After the script, **don't add a "how it's built" section**. Just give the script and ask "Approve the script?".
- After laying out the cast, **send a picture of the characters** (render a lineup still: `stories/<id>/cast.json` → `cast.jpg`).
- During the testing phase the user wants tiny clips (5 s). Keep test runs small and fast.
- Stories without counters showed "null" badges. They're hidden now when `num` is null.
- The sun comes from +z: characters facing −z (south sidewalk) have dark faces. Put heroes on the north sidewalk (z≈−9…−10.5, yaw 180) for lit faces.
- Wrist text and wristbands are drawn into the shirt template (`wristText`, `wristband`), so they work in Studio too. Use a tee (short sleeve) so the wrist shows.
- The user set a permanent MC: **Ren, the classic noob** (`shared/characters.json`). Use him in every video.
- QA caught a tilt-up from wrist to face that spent about 0.5 s filled with the torso. Cut between two shots instead of tilting through the body.
- The first thumbnail frame was taken mid-move and came out blurry. Pick a still from a steady part of a shot, render it without captions, and check it.
- Text on arms is low resolution (64 px wide template), so it reads but is soft. Fine for close-ups. Use a sign or note for long text.
- `tools/finish_short.sh` does mix + 1-frame thumbnail + format check in one step. The voice's word timings can come from
  silencedetect pauses on the user's MP3 (split the words in each phrase by length), which avoids extra ElevenLabs spend.
- The user doesn't want "Hi, my name is…" / "My name is…" lines. Introduce the hero by what he does, not by name.

## Session: story 04 "Dragon Egg"

- The user wants **character sheets**: one full-body front picture per character with the name under it, in a grid (`cast.jpg`).
- **Every character needs a different hairstyle.** Two characters with buns or long hair felt "too common". Available in `shared/hair.json`:
  bald (Ren only), messy, short, buns, long, curly, cap, beanie, bucket, pigtails, ponytail, granny_bun, horseshoe. Add new ones as needed.
- The user edits scripts themselves. Clean typos and keep their changes; point out anything that clashes with the look (Ren has no hoodie).
- **Only Ren is a yellow noob. Everyone else gets natural skin tones** (light to dark), never Roblox yellow.
- **Plain, generic smiles were rejected.** Every character gets their own face style (`preview/faces.js` FACE_STYLES: sparkle, lady,
  granny, smug, confident, elder, plus classic for Ren). Add new styles when needed. Send the face chart
  (`preview/faces.html` rendered with all 10 emotions) with the character sheet.
- **Plain tee + pants outfits were too generic.** Give every non-MC a distinct, catalog-style outfit with layers and details
  (clothing.js: jacket with sleeves/letter, cardigan with buttons, vest, pinafore, collar, bowtie, necklace, strap, patch
  heart/star/envelope, belt; patterns stripes/polka/plaid/argyle/floral/gingham/knit/denim; pants stripe, socks, cuffs).
  Check front **and** back views.

### Story 04, building it (big lessons)

**Props and models must look good before they go in the video.** Render a turnaround/still of every new model and fix it first.
- Dragons: blobby balloon spheres were rejected ("what's that dragon 😭"). The chunky **brick-built** style (blocks + wedges,
  big head, big eyes, wings as flat plates in the wing arm's plane, horns/spikes as wedges) reads as Roblox. Reuse `dragon` in models.json.
- Eggs: plain ovals with bumps, two-ball "snowman" eggs and pointy lemon shapes were all rejected. The user's reference was a
  **scaled dragon egg**: overlapping scale plates over the top 2/3 (dark top to lighter), a rough golden pitted base, and a true egg profile
  (shape `Egg`, rounded ends, wider bottom). That's `egg` / `egg_bottom` / `egg_top` / `egg_stone`.
- When the user sends a reference image, match its shape, materials and colour gradient closely.

**Sizes must match the script's words** (5-stud character ≈ 1.8 m, so 1 stud ≈ 0.36 m): "bus-sized" ≈ 32 studs long (dragon scale 3.0),
"tiny" ≈ cat-sized (scale 0.25), "smaller than a mouse" ≈ 0.3 studs (scale 0.03, shown in extreme close-ups next to a head/hand,
with sparkle trails when it flies). Keep the same size for the same creature in every shot.

**Hatching** = wobble, then a harder wobble (crack SFX each), then the cap pops off and tumbles, shards + smoke + sparkle, and the
creature scales up out of the bottom half, which stays put (`hatch()` in stories/04_dragon_egg/build_story.py).

**Camera QA found these every time. Check them before rendering:**
- cameras inside houses (north houses: walls x±14 around each door, z -45..-27; a backyard camera must be at z ≤ -46),
  inside props, inside a head (keep ≥ 0.9 studs from a head centre), inside tree canopies (crane shots stay below y≈9 in the woods);
- the subject out of frame in a vertical 9:16 frame: the horizontal view is narrow. Pan across wide groups instead of one wide shot;
- props hidden behind other characters (move the prop, not the camera).
Render the middle frame of **every** shot as contact sheets (5×5) and look at all of them.

**Night:** the first night was pitch black, then overexposed by a fixed camera light. Now: a brighter night preset plus a camera fill light
whose intensity scales with distance² (`camFill`), so faces read in the woods. The sun sits high (`look.sunDir` ≈ [-0.35, 0.85, 0.3]) so
faces on both sides of the street are lit.

**Workflow:** the full render takes about an hour, so before the voiceover render stills/QA only, then do one full render after re-timing
to the voice. Keep the story as a generator script (`build_story.py`) so fixes are one-line edits.

### Story 04: woods, backpack and second QA pass

- **The plain brown box backpack was rejected ("wth is that bagpack").** Carried props need the same care as hero props:
  `backpack` is now a red school bag with an open, unzipped top (the egg peeks out), a navy front pocket with a smiley patch,
  side pockets with a water bottle, and straps over the shoulders that show from the front. Check front, back and side views.
- **A new attached prop can hide another one.** The new shoulder straps covered the tiny dragon perched on Ren's shoulder.
  After changing a model, re-render every shot that uses it.
- **The user wanted Whisper Woods "more mysterious and scary".** Now: dark bark and near-black canopies, about 28% dead trees with
  crooked bare limbs, roots, hanging moss, bare branches reaching over the trail above head height, thorny bushes, a muddy path,
  glowing mushrooms (the only colour in there), pairs of eyes in the dark, rotten logs, mossy rocks, a broken fence, a crooked
  KEEP OUT sign plus a red TURN BACK sign, a mossy well with a caved-in roof, and a giant dead tree over the clearing.
  The engine has a `woods` light preset (thick cold fog 6–62 studs, desaturated, heavy vignette) and `story.mist` ground-mist
  sprites. Sprites are unlit, so the mist colour is dimmed at night.
- **Engine bug:** sign text ignored the part's rotation, so rotated signs hid their text inside the board. Fixed; face `Front` = -Z rotated by `rot`.
- **The earlier QA missed a lot.** A full middle-frame pass found subjects out of frame (tiny mail dragon, the dog, Grandma's dragon, flashlight),
  cameras inside a house or a bus-sized dragon, cameras too close in the running shots, and Pip washed out by the flashlight (now `light` 80).
  Bus-sized (scale 3) dragons don't fit a 9:16 frame from close: shoot them from high and far.
  Use `tools/qa_state.mjs` (where every actor and prop is at time t) and `tools/cam_check.py` (tree clearance and in-frame test)
  before re-rendering, then render the **first, middle and last** frame of every changed shot.

### Story 04: voiceover and re-timing

- Adam's raw take was 2:55; at 1.4× it's 2:05 (483 words). The estimate in `build_story.py` (3.45 words/s) was too slow:
  Adam at 1.4× speaks about 3.9 words/s. Expect the real video to be roughly 20% shorter than the estimate.
- **No speech model can be downloaded here (Hugging Face is blocked).** Word timings come from pauses: silencedetect
  (-35 dB, 0.08 s) on the sped-up voice, short blips merged into neighbours, then the script's words are partitioned over
  the speech phrases (DP: duration fit + a penalty for pauses away from punctuation and for sentence ends inside a phrase),
  and words inside a phrase are spaced by length. Print the phrase table and look at every "mid-sentence" pause before using it.
- **`retime_to_vo.py` used to keep walk speeds and prop-move durations**, so with a faster voice people arrived late in their
  shots. It now scales walk speeds and every action duration with the local warp.
- After re-timing, render first/middle/last of **every** shot before the full render (222 stills ≈ 9 min). It still found
  6 bad shots, mostly "subject out of frame" and "carried character blocks the hero" (Pip rides in front of Ren:
  shoot the carry from the side, never from behind).
- The full render is about 1.5–2 s per frame here (~1.5–2 h for 2:05). Don't render stills at the same time: it slows the render.

### Story 04: feedback on the first full video

- **"There's a lot of overlapping stuff."** Run `tools/qa_overlaps.mjs story.json t0 t1 0.25` (4 in parallel) before every full
  render. It flags characters closer than 1.7 studs, and props whose box reaches into a character. Dragon AABBs include the
  wingspan (false alarms for people standing clear of the body); everything else is usually real. Found: a carried child's
  arms through the carrier's arms, a flashlight through the carried child, a dog inside Ren's legs, mom running through Ren,
  a hatchling against a kid's legs.
- **Carrying someone:** the carried child sits (`sit_hold`: legs forward, arms hugging what she holds, inside the carrier's
  arms) and the carrier drops anything in his hands (both arms carry).
- **Holding an egg "more realistic":** not arms straight out with the egg floating in front. `cradle`: both forearms angled
  in, the egg (scale 0.75, `HOLD` offset) nestled between the hands against the belly. Check front, side and 3/4.
- **Egg cracking "more realistic":** `egg_c1` (one zigzag crack on the front) → `egg_c2` (cracks right round the break line,
  branches, glowing light inside, chipped holes) → the top breaks off. Each stage gets a wobble, chips and a crack sound.
  The crack is on the egg's -Z side: in a backpack attach it with yaw 180 so it faces out.
- **Read the script literally:** "Mia's dragon laughed" means the dragon laughs, not Mia. `dragon_laugh` (^ ^ eyes, jaw open,
  tongue, tears) + prop action `laugh` (rocks back, bounces). Check cartoon faces in a still: a shadowed or hidden eye reads as angry.

- **"Make the face move when they talk so it looks realistic."** Lip sync is now standard: `talk` spans over every quoted
  line (speaker from `SPEAKERS`), mouth level from the voice's loudness per frame (`voiceEnv`). Narration doesn't move Ren's mouth.
  Only the dialogue frames change, so re-render just those ranges (`--range`) and mux again.
- **"Save everything you learned as a skill."** The tools and techniques are in `roblox-shorts/SKILL.md` ("Engine and
  pipeline features"), the workflow changes in this skill's steps 4, 7 and 8, and the details in this file.
- **"Mia phases through the board."** A walk from the board top straight down to the water passes through the board.
  Jumps are now walk actions with `arc` (h follows a parabola: up first, then falls): start at the board's tip and land
  well past it. Check jumps, falls and climbs frame by frame against the thing they leave or land on.
- **"Grandma and the MC glitched out of camera" (34–35 s).** Two people 5 studs apart with a camera pushing in between them
  slid off both edges of the 9:16 frame and left only the door. Keep a two-shot's people ≤ 2.6 studs apart and check with
  `cam_check.frame` at the shot's start and end. Long two-shots also look static: cut to the speaker when their line starts.
- Middle-frame contact sheets miss things that happen during a shot (people sliding out of frame, passing through props).
  For every shot with motion, also look at 5–10 frames across it.
- **"Grandma just overlapped with the MC" (again).** The overlap check treated characters as 1.7 studs wide; with arms a
  Roblox character is **4 studs wide** (1.2 deep). `qaOverlaps` now tests turned 4×1.2 footprints. Side by side, people need
  ≥ 4.5 studs between centres; for a tight 9:16 two-shot, **stagger them in depth** (one a step in front) instead of squeezing
  them sideways. The stricter scan also caught the crowd at the woods' edge (3.5 apart), Pip next to Ren after being put down,
  and Mia next to Hobbs. Moving one person can create a new overlap: re-scan after every move.
- **"Where's the music?"** It was in the mix but 32 dB under the voice (music at 0.18 then hard-ducked, ratio 6 from 0.02):
  inaudible. `mix_vo.sh` now uses volume 0.5 and a gentle duck (threshold 0.08, ratio 2.5), which puts it about 16 dB under
  the voice. **Measure it:** run the ducked music alone through the same filter and compare its LUFS with the voice (×1.6).
  Target 14–16 dB under. A good overall loudness (−13.5 LUFS) says nothing about whether the music can be heard.
- **"Make the water splash."** 40 tiny light-blue specks don't read on blue water. fx kind `splash`: a tall white column, a crown
  of big droplets with gravity, thick foam spreading on the surface, and three ripple rings (`size`, `height`, `n` ≈ 160).
  Effects must be big, white and opaque enough to read at phone size: check them frame by frame.

## Session: story 05 "Drawings Come to Life at Midnight" (script + cast)

- **"Make all of them one paragraph"**: present the script as **one block with no blank lines** (same as the voiceover block).
  "Shorten it" plus "what's up with the blank" meant the blank lines, not the story. Ask before cutting content.
- Bag feedback: a rounded red rectangle with blobs read as "weird". A school bag needs a top handle, a zip arc, a front
  pocket with its own zip, side pockets and a bottle. **Attached parts must visibly connect** ("why is the handle floating"):
  handles, straps and hinges get tabs/anchors that overlap the body. Check every joint on a still.
- `preview/node_modules` is not committed. In a session without package installs the engine can't run: check for
  `preview/node_modules/three` at the very start of "start vid" and tell the user right away if it's missing.

## Story 05 (Midnight Drawings) — what went wrong, what the user asked, what worked
- **The user asked for "frame by frame" before the voiceover.** `python3 tools/contact_sheets.py stories/<id>/story.json --out stories/<id>/review`
  renders the first/middle/last frame of every shot (4 parallel renders, ~1.5 min for 92 shots), labelled, 12 shots per sheet.
  `--only 3,7,12` re-checks just the fixed shots. Send the sheets and wait for the go-ahead before asking for the voice.
- **"Make sure camera movement is very good"**: the engine now has per-shot `orbit` (degrees arced around the subject), `roll`
  [from,to] dutch angle, `hand` (handheld sway), eases `snap`/`whip`/`drift`, tracking cameras (`pos: {actor, off}`) and
  `{a:'camkick', t, amp, d}` impact shakes (generated from the stomp/crash/roar/rip SFX). Keep a CAMFX table in build_story.py.
  Orbits in small rooms swing into walls or turn flat props edge-on: keep them ≤ 15° indoors and check the last frame.
- **Check the voiceover's speed before speeding it up.** The first upload was the wrong voice. The right one ran 178.6 s raw for 531 words:
  1.4× would have been 4.2 words/s, so 1.3× (3.9 words/s, 2:17) matched the channels' pace. `finish_short.sh ... 1.3`.
  Keep a `make.sh` (build + retime) so every edit is re-timed.
- Night lighting: the engine's 'night' reads as daylight in close shots. Use `moon` (street) and `nightin` (indoors, lamps on),
  and include some sky in exterior night shots.
- Flat cut-out props (paper drawings come alive) vanish edge-on: face them to the camera (yaw), and attached ones need the
  attach `rot` checked from the front (Scribbles on the shoulder needed rot [0,90,0]).
- An attached prop stays attached to its actor even after the actor is moved off-screen: `place` it back before reusing it
  (the giant drawing went missing from the desk inserts until this was fixed).
- Arm-only anims (`anim ... arms: true`) layer on top of a sit; a plain anim replaces the sit and stands the character up in the chair.
- Wedge geometry was wound inside-out in the engine (fixed); dragons from older stories now light correctly too.
- Captions keep their chunk colours now ({y} yellow keywords, {r} red danger words) through retime_to_vo.py.
- A 2:18 final at finish_short's bitrate is ~105 MB: over GitHub's 100 MB limit. Send it to the user, keep it out of git.
- **Round-1 notes on story 05 (and the fixes):** "monster didn't duck" (it must visibly bump the ceiling, then bow under it);
  "monster on paper not the same" (draw the page from the 3D model: `giant_picture()` flattens the real giant);
  "house overlaps the monster" (keep drawn objects apart); "add light particles when a picture comes alive" (`alive()` =
  fx `motes` + sparkle); "dog has 2 legs" (engine bug: parts sharing a tag also shared ONE pivot, so back legs swung from
  the front hip; limbs are now grouped by tag+pivot); "lock far from the box" (hang it on a staple at the lid seam, flush);
  "Leo in a sit pose while standing" (end anims exactly when the pose changes); "sleeping inside the chair" (chair back
  must stay below a slumped head); "FOR REN not seen" (frame the whole sign); "hands disappear more realistic" (`partfade`:
  named parts go grey, then fade, one segment after another, with dust); "walked past streetlights" (big creatures break
  what they touch: the lamp is a prop that topples with sparks); "crying not realistic" (fx `tears` + `sob` anim);
  "wipe tears realistic" (both forearms up to the eyes, rubbing: rSx 2.72, rSz -0.74 right / +0.74 left).
- R6 arm angles: for the right arm, negative rSz swings it INWARD across the body (left arm: positive). Test poses with a
  one-actor-per-shot still sheet before using them.
- The user said: "Don't change the camera movement except for wrong ones." Once camera work is approved, only fix broken shots.

## Session: story 06 "Sell Your Memories" (script + cast)

- Topic lists: the user had "heard" mirror/shadow/mood-cloud/height ideas before. Avoid the well-worn rules; they asked for more twice.
- Too many names in the opening montage confused who's who ("I thought it's Mr Patel"). Name only the characters who matter;
  give montage people roles ("the baker", "my neighbour's grandma"). Introduce the key adult in the first line ("Old Gus's pawn shop").
- **"Make all of their outfit have a little bit of layer… I want layers, not just PNG"**: outfits must be **3D layered clothing**,
  not details painted on the template. `tools/layers.py` builds parts welded to torso/arms/legs/hips/head (cardigans and jackets
  with open fronts, vests with a V, sleeves with cuffs, flared skirts, aprons, collars, lapels, ties, bow ties, buttons, straps
  and bags, necklaces, watch chains, fanny packs, sleeve stripes) and **3D mustaches** ("like Gus's and Baker's mustache").
  Story specs live in `stories/<id>/cast.py`. Engine: `spec.layers`; Studio: ActorBuilder welds the same parts.
- Hair the user called generic: the plain horseshoe and the plain granny bun. Distinct hair = a silhouette plus a prop
  (Gus: wild white tufts + green dealer visor; Grandma: lilac perm + pink curlers + headscarf bow). Brims get `noShadow`
  so the face stays readable.
- Things hidden by the R6 arms: anything at the hips' sides above leg-middle (a satchel) sits inside the arm. Hang bags at thigh level.

### Story 06: building it (what the frame-by-frame passes caught)
- **9:16 is narrow.** Close-ups closer than ~5.6 studs or narrower than 40 degrees fill the frame with one head. `front_cam` now clamps
  to 5.6 and people shots get fov >= 40. Two-shots need the pair <= ~3 studs apart sideways at 9-10 studs, or staggered in depth.
- **Over-the-shoulder cameras ended up inside hair** (Gus's wild tufts, hats). Keep them >= 5 studs to the side and above the head (y 7+).
- **Counters, desks and front-row chairs hide what's held below them.** A jar held at the chest disappeared behind the counter:
  turn the holder side-on so nothing is between the camera and the prop. Put the hero desk in the front row.
- **Solid door frames filled the doorways** (the "white slab" behind Ren). Frames are jambs + lintel. **The user wants doors that
  really open on their hinges with the bell ringing** whenever someone enters or leaves: model 'shop_door' (limb 'door'),
  build_story `door(t)` opens it, holds, swings it shut and knocks the bell (sfx 'shopbell').
- **"Why is Ren sitting on air"**: a sit anim ran past the cut into a walking shot. build_story now trims any anim at the
  actor's next `place` (scene change). Keep that pass in every generator.
- **The overlap scanner skipped every interior set** (it ignored x > 400). Fixed: it skips only actors parked at z 600.
  It then found desk-mates 3.2 apart (sitting arms overlap: seats need >= 4.6) and a walk straight through seated kids.
  Route walks along aisles (waypoints) and leave >= 2.4-stud aisles between desks.
- Price tags face the viewer: a jar on a counter/shelf seen from the room needs yaw 0 (tag at model -Z); in a street window yaw 180.
- Glass must not write depth (it hid the glowing light inside the jars); glowing props need a halo sprite (no bloom in the engine).
- Voiceover check: compare pitch and spectral centroid with the last approved Adam take (same timbre = same voice) and check the
  last second still fades out (not cut). This take ran 219.6 s raw for 607 words -> 1.4x = 2:37 (3.9 words/s).

### Story 06: the user's 27 notes on the first full video (and the fixes)
- Clocks: the hands turned the wrong way (3:00 read 9:00). Positive limb angle = clockwise seen from the front. Frame the WHOLE clock.
- Price tags must face the camera/room, including on side-wall shelves (static jar(): `face` angle).
- Props must rest on something real: Mia's jar floated past the end of a shelf -> its own stand + cushion. Hero jar on a red cushion.
- Two copies of a jar overlapped (an insert prop on top of a static shelf jar) -> do inserts where nothing static sits.
- Model z-fighting (truck headlights vs grille) reads as "overlapping": keep coplanar parts apart.
- Layered coats/vests: side panels poked into the arms -> coats are front + back + shoulders, 2.0 wide; `armSpread` (0.06-0.16)
  keeps arms off skirts. A held jar upside down (attach rot sign); a held jar floating = the holding anim ended (keep cradle on).
- Money must add up on screen ($20+$10+$5+$1+$1 = $37), laid beside the shards, readable from the camera (yaw 180 from above).
- Continuity: characters keep their marks between cuts (Ren stays at the counter; he turns to look at the door, not teleports).
  No `place` to fix a position mid-scene: walk earlier/faster and use `turn`. If a line says someone points at X, they turn to X and point.
- Arms through furniture: desks 2.7 from chairs; people at a counter stand a step back (z 0.4 / 0.6 with the counter at 2.8).
- Doors: whoever walks through must clear the door's swing (outer door opens outward here); the bell must be audible over the
  narration: louder 'shopbell' and gentler SFX ducking in mix_vo.sh (threshold 0.05, ratio 3).
- Crying: tears spawn under the eyes ON the face and run down before dripping, plus a 'cry' face (squeezed eyes, tear streams, sob mouth).
- A camera inside a prop (cash register) = "what's that bro": re-check camera paths after moving props.
- **"Mr Vale's outfit is still overlapping"** after the first fix: the real cause was two garments on the SAME plane (waistcoat and
  jacket fronts/backs both at z -0.54, tie inside the waistcoat) -> flicker. Stacked layers need `depth` (one cloth thickness each,
  inner to outer: waistcoat < tie < jacket < lapels/pins). Check a cast for coplanar overlapping pieces before rendering.
  After a look-only fix, re-render just the frames where that character is on screen (--range per span), then mux again.

### Story 06: wrap-up (what worked, in order)
- Flow that worked: genre -> 5 topics -> user asked for "more" twice (avoid already-heard rules) -> script with a named-characters
  fix -> cast (user pushed three rounds: hair, outfit layers, then real 3D layers and 3D mustaches) -> props sheets (jars needed a
  glow + halo and glass fixes) -> "frame by frame" sheets for the user BEFORE the voice -> voice (Adam, 219.6 s raw, 1.4x) ->
  re-time -> full render (4 parts, ~25 min for 2:37) -> 27 timestamped notes -> fixes -> re-render -> one more note (Vale) -> done.
- The user checks **their own timestamps** in the final video and sees details stills missed: clock hands, floating jars,
  hands through furniture, flicker between overlapping garments. Check those categories before the first send.
- Keep a re-render shortcut ready: compute the frame ranges where a character is on screen and render only those, then mux
  (`node preview/render.mjs --range a:b`, then `--muxOnly 1`). A look-only fix then costs ~8 min instead of ~25.
- The model switched mid-session; the repo workflow (skills, lessons, generators) carries everything, so keep notes in the repo.

## Session: story 07 "Night Knocks" (script, cast, props, places)

- Genre horror, topic "a visitor knocks once for everyone who lives in your house". Script approved first time (~590 words);
  twist planted in the first 20 s (Mrs. Pell's two knocks, "Harold died in 1985"), Mom's line pays off at the end.
- **The user designs monsters by sketch.** They drew the Visitor: hat + hourglass face, then asked "make the hourglass 3D", then
  "make his hand longer" (= the ARMS, not the fingers: ask or make the whole arm longer), then "details on the coat, especially behind".
  Show the back of every model LIT (turn the model 180° toward the sun in the sheet, or it renders black).
- "What's that black line on his picture": a mourning ribbon read as a scratch. Prefer obvious symbols (a plaque with years).
  Pictures on props: `text.image` on a sign panel (engine preloads them); render the portrait from the actor's own model.
- **Layered coats over a second layer left a gap under the shoulder piece** (a dark line across the shoulders): `layers.coat`
  now extends outer layers up to their raised shoulder piece.
- **Hair the user called bad**: flat cap with wisps that read as horns/ears. Hair must HUG the head (a rim of small overlapping
  balls around the back half) — big side balls read as earmuffs.
- **"The house design looks so generic"**: the suburb template houses are one design copied. Story houses are now built by
  `house()` in tools/gen_map_knock.py (two storeys, clapboard + corner boards, gable to the street with a round attic window,
  porch with columns/railing, shutters, flower boxes, chimney) with a hollow dark hall behind prop doors so doors can open inward.
  The other street houses get palette colours.
- Interiors the user called plain (Ren's room, kitchen): dress them like real rooms — two-tone walls, shelves with small props,
  posters, string lights, a desk setup, rugs, clutter on counters, a checkerboard floor, a breakfast table. Check every poster /
  sign faces INTO the room (a text face pointing at the wall renders as a blank colour block).
- **Set walls are solid**: a window built inside the wall is invisible (only its light shows as a bright patch). Build the view
  ON the wall surface (sky, stars, moon, glass, frame). A kitchen window used for day and night scenes gets blinds.
- **Map point lights shine through walls** (porch lamp, street lamp, a prop's spotlight tag lit the inside of the hall). Keep lights
  inside their own set; give props a `glow`, not a `light` tag.
- **"Why kitchen chair overlapped"**: a chair was inside the couch arm. Before showing places, run a box-overlap scan of the set
  furniture + a "resting on something" scan + a text-facing scan (this session found: counter items inside each other, a curtain in
  a cabinet, a porch roof poking into the hall, floating shoe racks / candle / table base, house numbers facing the wall, a clock
  face rotated sideways, shutters in the door's swing).
- **Careful with string-replace edits**: an anchor that also appears in a comment wiped half the kitchen. Assert the anchor occurs
  exactly once and diff part counts by name against the last commit after every generator edit.
- Closet doors that open "the wrong way" swing into the closet and vanish: check limb signs on a sheet (closed / half / open).

### Story 07: building it (voice, camera, QA)
- **Word timings**: `tools/align_words.py` drifted badly on the 1.3× Adam take (168 words crammed into the last 32 s). `tools/align_prop.py`
  spreads words over the voiced time by length (+ bonus pauses at sentence ends and commas) and snaps each sentence start to a real
  pause; rates came out an even 3.6–4.1 words/s. Check the words/s per sentence after any aligner run.
- `tools/merge_short_shots.py story.json 0.4` folds shots the re-time squeezed under 0.4 s into the shot before (fast counting
  beats like "One. Two. Three. Four." get merged — stage them so the surviving shot still shows the beat).
- `stories/<id>/make.sh` = map → models → story → retime → merge, run after every edit so story.json is always in sync with the voice.
- **Camera QA tools**: `tools/qa_cams.py` (camera inside / blocked by map parts) and `tools/qa_framing.py --only <shots>` (CLOSE /
  BLOCK / BACK per sample, from real engine state). Then contact sheets with `--only`. The first sheets after "make sure camera is good"
  found ~20 bad shots: Ren standing in the door line, cameras inside the gaming chair (white blow-out from camFill), back-of-head
  shots, door inserts that were only red wood. Fixes that worked:
  - Stage the hero OFF the line between the door and the camera (a step back and to the knob side) so door + face both read.
  - Door inserts at 6–7 units with fov ~58: the whole door + frame, not a texture close-up.
  - A seated character's close-up must look at the HEAD height (Harold seated on the floor: look y 5.0, camera y 4.4–4.6, not 3).
  - Something hanging in front of a hidden character (closet clothes) hides the face in every close-up: swap to a "parted" model
    at the reveal (`closet_parted`).
  - Over-the-shoulder from behind the monster, high enough (y 10.6) that the ray clears whoever stands in between.
  - A two-shot into a doorway: the person inside is hidden by the wall from any profile angle; go over their shoulder from inside.
- **A walk after a place resets the yaw**: a `walk` to the spot an actor was just `place`d on (from an earlier section) turned Ren's
  back to camera. Give walks an explicit `yaw=` whenever the actor must keep facing something.
- `qa_state.mjs <story> t` (actor x,z,yaw) is the fastest way to explain a wrong shot: check it before guessing.
- **Make the SFX track before muxing**: run `python3 tools/synth_audio.py story.json --no-music` BEFORE `render.mjs --muxOnly 1`.
  Without `renders/<id>_audio.wav` the render has no audio stream and `finish_short.sh` fails ("[0:a] matches no streams").
  (Without `--no-music` synth_audio also crashed on its own music bed.) Story 07: render 4 parts ≈ 42 min for 2:33; the music at
  0.5 sat ≈ 15 dB under the voice; the final MP4 was 111 MB (gitignored).

### Story 07: the user's notes on the first full video
- **"Why the heck subtitles is wrong?"** The voiceover file stopped at "He just waved." (70 words missing) and nobody checked.
  Now: transcribe every voiceover with pocketsphinx (`tools/vo_check.py <vo.mp3> <narration.txt> <speed>`), list every
  mismatch, and ask the user for a fixed take. Word timings come from the recognised words matched to the script.
- **"So many overlapping"**: a kids' queue crammed at 1.75 spacing with two people inside the back wall, a head poking into a
  close-up, a monster's arm through the man it grabs. Always scan the whole story and look at a 1 fps sheet of the final.
- **"If there's no counting in the script then don't"**: knock SFX only where the line names a number (no 3 knocks under
  "once for every person who lives inside"; "I knocked on her door" = one knock).
- **"Make the Visitor's coat dripping wet... It has to be realistic"**: wet cloth = a little darker + glossy (`Wet` material),
  water tracks are DARK glossy lines (`WetGloss`), not light stripes; small clear drops falling continuously off the hem
  and hat brim (`fx kind:'drips'` on the prop), a dark mirror puddle that spreads where it stands. Not a splash column.
- **"Make the knock a little more noticeable"**: the knock is ducked under the voice by the SFX sidechain; it needs a sharp
  knuckle crack on top of the thump (synth `knock` ×0.85 with a 1.8–5.2 kHz crack).
- A line that says "slowly" can't be staged as a 27-unit dash: split it (turn slowly / cut to it already climbing).
- **"From now on, scan for Z-fighting"** (story 07, after the v2 video). `tools/qa_zfight.mjs` + engine `window.qaZFight()`: every
  visible triangle of the map, props (posed) and actors (clothing layers) bucketed by plane; two different-looking faces in the
  same plane, facing the same way, overlapping = flicker. First run: 194 pairs. Causes and fixes:
  - map/model parts built flush (trim on walls, door jambs, rug rings, quilt edges, clapboards vs bands, couch arms, garage
    doors, brass backplates on door panels, a fork beside a napkin): `tools/zfight_fix.py` now runs in gen_map_* and
    gen_models (1550 + 282 faces pushed out 0.012);
  - layered clothing: sleeve tops flush with the arm top, cuffs flush with the sleeve bottom (layers.py offsets);
  - sitting characters: the thigh's outer side flush with the torso side (legs are now 0.99 wide in the engine);
  - poses/placement: feet at the stair block top = inside the tread (use `step_h`), a plate attached flush to the hand, a
    handprint decal flush with the door, Harold dragged exactly in line with the Visitor's coat side, Ren's leg on a quilt seam.
  Undersides at floor level are skipped (no camera sees them).

## Session: Series 117 setup
- The user planned Series 117 (the Enigmata design, the mark, the script) in a separate Claude chat. That chat isn't
  visible from a Claude Code session, and nothing from it reached the repo, so the design and the script were lost here.
  **User rule: save everything about the series as soon as it's agreed**: lore, designs, the chosen mark, scripts,
  cast, and how each part ends, all in `stories/series117/SERIES.md` plus images in `ref/`. Commit and push right away.
  If the user mentions something "we agreed on in chat", search the repo and earlier session logs, then ask them to
  paste it or send screenshots.
- **Path colours vs outfits**: Milo's pink Harmony mark "blended right in" with a pink-trimmed outfit. Keep a character's outfit
  OFF their own Path colour (only the cape lining / badge carry it), so the mark and badge pop.
- **"Hair loss season"**: a single thin rim of curls under a hat reads as balding. Curly hair under a hat = several staggered rows
  of overlapping curls round the sides and back, a dense middle and a fringe under the brim, all kept BELOW the brim.
- The user's Path icon set (from another chat) is now `tools/path_marks.py` -> `shared/marks/` (glowing marks + enamel badges),
  put on characters as picture decals (`shape: 'decal', img: ...` in layers).
- **Don't invent lore**: an "academy" emblem was read as a new Path ("since when there's academy path?"). Only use the Paths,
  symbols and names the user defined; ask before adding a new symbol or faction.
- **Marks must read on camera**: a mark on the outer side of a small R6 hand was too small. Put it BIG (0.8-0.9 studs) on the
  FRONT face of the forearm, give kids short sleeves so it shows, keep wristbands/gloves off it, and lower the glow on light skin
  so the colour doesn't wash out.
- **Each Path (faction) gets a place that LOOKS like it** (user: "make all of the specific path places resemble the path"):
  its colour, its symbol big on the floor / over the gate, its banners only, and set dressing that matches what the Path does
  (Destruction = scorched, cracked, broken; Hunt = forest, targets; Erudition = floating books, stars; Preservation = gold
  fort, shields; Abundance = greenhouse, healing tree; Harmony = music pavilion). Generic shared sets were not enough.
- **Magic weapons must look magic** ("make the bow realistic... made from magic"): a real silhouette (recurve) plus glowing
  energy edges, a crystal, a string of light, orbiting runes. A plain stick bow was rejected.
- The user can change the script any time before the video is built; say so when asked.
- **"Z-fighting spotted" on a map the scanner said was clean**: the scanner and `zfight_fix.py` ignored overlaps between parts of
  the SAME colour + material, but textured materials (stone, planks, metal, glass) flicker even then (each part lays the texture
  out differently). Both now treat same-look textured overlaps as Z-fighting; only plain untextured looks may share a plane.
  Also: arms are 0.99 deep (never coplanar with the torso), stacked cape folds sit deeper than vest straps, alternating ring
  segments (benches, hoops, bow limbs) differ by a hair.
- **Nothing floats** (user rule): every object rests on something or hangs from a chain / cord / rod, except what the story says
  floats (the Erudition book of light). Check crystals on pedestals (cups / cradles), signs over arches (plaques standing on the
  lintel), rings (on a plinth), telescope legs, orbiting runes (removed).
- The great hall: each Path gets a table under its banner with an object that stands for it (cracked orb, magic bow, lectern
  with a book, gold shield, small tree in a pot, golden lyre); chairs only on the wall side, never in the aisle.
- Ren narrates in the first person ("I") even when the user writes the script in the third person: ask, and convert if so.
- **Opening punch-in** (user sent a screen recording of the channel): every Short opens zoomed in and tilted with blur that
  snaps straight within ~0.33 s on "In this world". Now built into `finish_short.sh` for every video.
- **Monster entrances need a build-up**: rumble shakes + glowing cracks first, then the burst (stone flying, a big dust cloud,
  a heavy shake), eyes in the dust, a claw slamming out first, then the body dragging itself out; the roar = jaw drop + snap
  zoom + a long strong shake.
- **Sovereigns are designed by the user one by one** (Destruction, Harmony: symbol head, halo, faceted starry robe, dripping
  particles; Harmony's hands clasped at the belly). Undesigned ones are shown as their glowing 3D symbol.
- **A code comment swallowed real code**: a `//` comment appended mid-line in engine.js cut off `piv.add(m)`, so every
  character rendered WITHOUT arms and legs for a while (and the z-fight scans "passed" because limbs were missing). After any
  one-line engine edit, render one character still and look at it before anything else.
- **Shields read as magic when they are hexagonal**: a big hexagon of honeycomb hex cells (engine shape `Hex`), a glowing rim,
  the Path mark in the middle; breaking = crack lines, a beat, then the cells fly apart with a gold particle burst.
- **People hit by a monster fly**: the student is thrown high and far back (walk with a big `arc`, `knocked` pose), lands on her
  back (`downed`, whole-body tilt `rootX`), skids, dust bursts up.

## Speaking characters (user rule, Series 117 onward)
- **Whenever a character speaks, the face has to move with the words.** Every quoted line gets a `talk` span for its speaker
  (build_story.py SPEAKERS list) and the mouth follows the voice loudness frame by frame (`story.voiceEnv`, written by
  `tools/retime_to_vo.py` from the real voiceover). The head nods a little on each syllable and turns slowly while talking (engine).
  Check it in the QA stills: inside a talk span the mouth must open and close in step with the words, and never move outside one.

## Faces and hair (user: "make their face based on Roblox faces... make the hair better")
- Faces are drawn 1.85x bigger with bolder strokes (faces.js FACE_SCALE, INK_W) so they fill the front of the head like Roblox
  catalog faces. Tiny features on a big head "sting the eyes".
- Hair is built from many tapered, curved locks ('lock' shape) on a skull cap, with a combed-strand texture and a soft sheen:
  never a few smooth blobs (they read as helmets). Keep fringe tips above the brows (head y >= 0.4) so the face stays readable.

## Series 117 Part 1 - what the user's notes taught (Dec 2026)
- **No flat full-screen flashes.** Power moments use `edgeglow` (dark smoky colour tendrils creeping in from the screen edges,
  pulsing - the user's own reference clip) plus a real light `burst` that lights the scene. Keep a burst small when the camera
  is close to it, or it whites out the frame.
- **Opening = a clean shake, no blur** (finish_short.sh: jolts + slight roll + a zoom that eases out; no tmix).
- **A monster that "vanishes" turns to ash** like the Thanos snap: `disintegrate` (patchy dissolve, dark ash blowing away,
  its shadow goes with it). Give it ~3 s so it is still crumbling as the hero opens his eyes.
- **Hits must land.** Punches, smashes and arrows have to reach what they hit: a fist reaches ~2 studs in front of the shoulder,
  so stand the striker 2.3 from a stone's centre / put the boulder's face there; archers shoot down their OWN lane at their own
  target. "Training on air?" and "why wasn't the arrow accurate?" were both this.
- **Real-looking props** beat blocky ones: rocks are faceted lumps (shape 'Rock'), crystals are six-sided points (Hex + Cone),
  candles have drips, a wick and a teardrop flame (shape 'Flame'), a broom has a bound straw head and many bristles, a clock
  needs a face. A plain disc or cube reads as "what's that circle?".
- **Heroic poses:** protecting someone = arms spread wide (`arms_out`), eyes screwed shut (`brace` face) - not a flinch.
- **"Went pale" keeps the character's own skin tone**, only a little ashen. A big skin change reads as "he changed his race".
- **Camera checks that kept failing:** inside a character/prop/wall (the sweep shot ended up outside the training hall),
  behind the hero on an emotional beat, the gate plaque blocking the teachers' box, the 9:16 frame being narrow (side-by-side
  actors fall out of frame). Render a still of every changed shot before the full render.
- **Comments in engine one-liners:** never append `// ...` to the middle of a JS line that still has code after it - it comments
  out the rest (it hid every limb once, and broke page load once). Put comments at the end of the statement's line or above it.
- **Off-stage parking:** the overlap scanner skips far actors, so real hits are real. Fleeing crowds must spread out and leave,
  never pile up in a doorway; crowds running along the stands must not run past the end of the stands.
- **Render memory:** 3 parallel `--range` parts are fine; a 4th process (scanner) on top can crash. Videos over 100 MB stay
  local (.gitignore), never commit them.
- The user prefers to watch the full video and give timestamped notes rather than review stills (saves their usage); still run
  the overlap and z-fighting scans and fix every real hit before rendering.

## Session: story 09 "Rain Is Gold" (script + cast)
- The newest lessons were on another branch (stories 06, 07, Series 117). At the start of "start vid", check the other remote
  branches for newer LESSONS.md / tools and merge them first (`git log HEAD..origin/<branch>`), or old ideas get repeated
  (the first topic list re-used "Sell your memories").
- "Other" after a topic list meant "more topics", and "choose topic" meant "let ME choose": never pick a topic for the user.
- `turnaround.py --grid 5` makes the labelled lineup grid (`--cols` does nothing).
- Hair: the `ring()` helper's locks flare out like a grass skirt on short/black hair, and big balls at the ears read as earmuffs or
  headphones. Short sides = a `rim()` of overlapping flattened balls hugging the back half (±86°), or a smooth `back_shell`.
  Flat coloured patches on the side of the head read as stickers. Things resting on top of hair (sunglasses) float: put them
  on the clothes instead (shades hooked on the polo).
- A big afro must sit high and back (centre y 0.8, z 0.3) with a dense coat of small curls, or it hides the eyes.
- **"Why is some of them bald? Why is it still a BLOB?" / "Why is some of their hair floating?"** I broke two standing rules:
  nobody bald except Ren, and hair = many tapered LOCKS, never smooth balls (a ball may only be a hidden core under locks).
  Hat-like pieces that hide the hair (a full headwrap) also count as "no hair". Rebuilt every style from locks:
  curl clouds (afro, puffs) = `pompom()` (short curly locks radiating from a hidden core), tall styles get a hidden core ball
  that the locks lie on, sides use `tight_sides()` (ring hugging the head: r_tip 0.615, bend 0.04).
  Locks that taper to a point at the TOP of a pompadour read as a row of spikes; a slick-back (hairline to crown to nape) reads clean.
- **`tools/qa_hair.py <styles>`**: measures every lock's root / middle / tip against the head and the style's balls (engine lock
  geometry: bend offset = bend × depth). Run it on every new style: 0 floating before any sheet is shown. Long hair needs a
  hidden fill behind the neck or it flares out like a bell. Then render `sheets/heads.jpg` (each head front / 3/4 / side / back).
- Two `turnaround.py` renders at once share a server and swap their pictures: render sheets one at a time.
- Props (story 09): a sack of gold made of two stacked balls read as a snowman / a gourd; a single Egg read as an egg. A money
  bag = a squat round body + a smooth Cone taper to a pinched neck + a flared ruffle. Thin "crease" blocks on a curved surface
  stick out like sticks: leave them off. Euler XYZ rotates Z first: rot [0, -a, +30] tilts a radial panel's outer end UP
  (an upside-down umbrella = a bowl); check bowls and cones from the side on a sheet before trusting the sign.
- `turnaround.py`: the sheet's lawn is at y 0 (map floors at 0.2), so props there need "y": -0.2 or small ones hover; the lawn
  ends after ~15 items (white ground): split long prop lists into several sheets. Extras can be any actor spec and stand at "h".
- Engine: actor spec `statue: true` (or a colour) turns a character into a solid polished-metal statue (the Mayor's gold statue).
- **"Revamp all of them to make them very good"** (props round 2). What made the difference:
  - Engine shapes `Lathe` (any turned profile [[r,y],...], optional `phi` sector; the engine flips a profile traced the wrong
    way so faces point out; UVs at stud scale) and `Torus` (`tube`, `arc`). Round things (coins, buckets, sacks, bowls, tubs,
    knobs, rings, rims, the hook's bend and eye) must be smooth turned shapes, not stacks of balls and boxes.
  - Materials `Gold` (metal + its own soft sky environment map, `goldEnv()`), `Burlap` / `Fabric` (woven, 1024 px so threads
    are small), `Shiny` (glossy plastic). Bright environments wash gold out to cream: keep the env darkish and the gold deep
    ([238,168,34]). `statue: true` actors use the same gold.
  - An umbrella upside down = the crook handle UP, the canopy a bowl hanging below it (8 alternating panels, ribs, tips, a
    ferrule pointing down), coins lying in the bowl. A coin = a raised rim, a sunken field, a reeded edge, an embossed emblem.
    A pile = coins lying ON the slope (tilted to the surface) in two layers, some on edge, short stacks and strays. A net =
    telescopic pole, foam grip, yoke, lashed hoop, a deep bag of crossing spiral cords (diamond mesh).
  - Flat parallelogram panels for a tapered box (a wheelbarrow tub) left seams and let coins poke through: a single Lathe shell
    with a Torus rim is cleaner. Balls stuck on a surface for "rust" or "patches" read as blobs: leave them off.
  - Screens and signs with real graphics: draw them with PIL (`make_assets.py`) and put them on a part with `text.image`.
- Places (story 09): **"The living room is so plain the hell. Also, why is the TV floating?"** A room needs layers like a real
  home: patterned wallpaper (engine material `Wallpaper`), chair rail, crown moulding, baseboards, a patterned rug with a
  fringe, a cushioned couch with throw pillows and a throw, an armchair, side tables with lamps, a coffee table WITH things on
  it (doily, teapot, cups, magazines, remote, fruit bowl), a full bookshelf, photos, a clock, a mirror, a window with a view built
  on the wall, curtains, plants, a radiator, doors with trim - and walls on ALL sides (a reverse shot showed a black void).
  A TV on a thin pole above a low cabinet reads as floating: stand it on its feet on a real media cabinet.
  Render every room from 4-5 angles (toward / away / both sides / a close-up of the main surface) before showing it.
- The sky dome is a sphere r 900 round the origin: outdoor sets must be inside it (the first town square at x 1500 was black).
  Interior sets can sit far away. A camera put "in the street" landed inside a south house: check positions against lots.
- A pool below ground level is hidden by the baseplate (top y 0): build it as a raised deck with the basin inside it.
- Engine: `goldstorm` / `goldnight` light presets and a `gold` sky uniform (yellow clouds) for the coin rain.
- Pre-video check of the places (story 09) found, besides the obvious: a basement window hidden behind the porch deck, stairs
  with no stringers (floating treads), a solid window frame covering the window's own sky, flower beds that read as candy,
  19 parts floating 0.1-0.35 off their shelf / wall / ceiling, and 4 Z-fighting pairs (pool tile wall flush with the deck, two
  ground coins at the same height, a backpack pocket against the bag, a sideburn sharing its root with a hair ring lock).
  New tool `tools/qa_floating.py <map>` (every part must touch the ground or another part) - run it with qa_zfight on every map.
  Hair: `lock()` now nudges each lock 0-0.01 outward so neighbours never share a plane; sideburns and side rings must not start
  at the same point.

### Story 09: building the video (what the first contact sheets caught)
- **Yaw convention bit me everywhere**: yaw 0 faces -Z, yaw 180 faces +Z, yaw 90 faces -X, yaw 270 faces +X (fwd = (-sin, -cos)).
  A sofa whose back is at +Z seats people facing -Z (yaw 0). Two people facing each other along X: the one at +X has yaw 90.
  Check every `place` against the furniture's back side before rendering; sitters facing the wrong way sit on the backrest.
- **Sit height** = seat top - 0.2 - 2 x scale (the hips stay at standing height, legs go forward). Seated neighbours need >= 4 apart.
- **Inserts must sit inside the sky dome (r 900)**: a macro at x 2400 rendered on a black void. Do macros on real ground in the map.
- **A front camera on someone facing a second person lands inside the second person.** Restage (stand them side by side / 3/4) or
  use an explicit side camera; front_cam() with a big side offset still clipped furniture.
- **The giant hook's bend hides whoever it is attached to** from the front: shoot hooked/hanging characters from the side (the bend
  turns edge-on) or from above-front.
- Camera inside a lamp pole / a parked car / a studio camera / a chair back / a window mullion: all happened. Keep a list of the
  set's tall props (lamp posts every ~23 studs on both sidewalks) and keep cameras >= 1.5 from them.
- Night presets: a plain night sky is pitch black in 9:16 (no clouds). `goldnight` = night 0.68 + gold 1 keeps dark golden clouds.
- 3D rain: engine fx `coinrain` / `candyrain` (instanced coins / sweets that fall, spin, land and stay). Sprites read as dots.
- `qa_zfight.mjs` on a 2:48 story with step 1.0 takes > 20 min: run it with a big step (shot start/middle/end only) in the background,
  never inside a 20-min timeout, and not while the 3-part render runs.
- Synth SFX: a new sound must not create a local named `rng` inside `sfx()` (it shadows the module rng and breaks other sounds).
- Story 09 delivery: Adam take 234.8 s raw -> 1.4x = 2:48 (639 words); 3-part render ~38 min (~0.7 fps per part); music at 0.5 was
  17.1 dB under the voice (too quiet) -> `finish_short.sh ... 0.65` = 14.9 dB under. Final 160 MB (stays local, over GitHub's limit).
  Thumbnail frame: the golden hook hanging over Mr. Henderson's roof (caption-free still rendered from a copy of story.json with no captions).

## Story 09 — fix round after the first cut (user's 14 notes)
- ONE coin everywhere: rain coins (engine coinrain) now instance the parts of models `coin_rain` (`coin_rain_hero` for macro shots via
  rain(..., model=)), the map driveway uses the same Lathe profile + emblem. A plain cylinder next to the detailed prop coin = "inconsistent".
- Coins must never cut into each other: rain landing = dart throwing (pieces a width apart, extra pieces stack a layer up); spill/pile models
  use `spaced()` + layers 0.15 apart; stacks 0.134 apart (coin 0.13 thick). Landing height comes from the low map parts under each coin
  (road 0.2 / curb / sidewalk 0.4 / lawn 0) — never one fixed gy for a whole street.
- "Street covered in gold" = scatter (landed:true rain over road + sidewalks), never a few coin_spill clumps (reads "in one spot").
- Keep one sky per sequence: don't fade day->gold inside the opening run of shots (user saw it as inconsistent).
- Watch for leftover extras: an NPC placed in an earlier shot stays there and can end up in front of the next camera (S04 bucket girl).
- walk(t, who, x, z, SPEED) — the 5th arg is speed, not duration.
- Attached props take the arm's rotation: an umbrella on a raised arm ended up sideways ("beach balls"). Use attach(upright=True)
  for things that hang (umbrella, bucket) + pose `hold_side`. User's sketch: crook in hand, shallow bowl hanging at the side.
- Gold statue: flat R6 boxes in a uniform env read as plastic. Statue now = RoundedBoxGeometry bevels + castBump hammered surface +
  metalness 1 / roughness .24 + live CubeCamera reflections (engine statueCams).
- Car realism: Extrude shape (side profile extruded across X, bevel, dents[[x,y,z,r,depth]] that push the surface in). Dented car:
  roof crater with the coin in it, glass dented with the same crush, crazed windscreen, smashed side window, low on its wheels.
  Frame damage from a high front 3/4, not a close side angle.
- Roof breaks: engine fx 'debris' (3D shingles/planks/plaster, tumble, settle on a roof plane `land` or the ground, stay for later shots)
  + brown smoke with radius (a lone smoke at one point = a flat white disc).
- Hanging on: compute where the hands are (shoulder 3.5*scale, arm 2) and put the held thing there; pose `hang_sack` angles the arms in.
- Basement crate at (X1+2.6, z 1.6): don't stand anyone at (X1+3, 2) — Leo is at (X1+3.4, -0.7).
- Bea's boots: a ring whose end is flush with the leg end z-fights on close-ups of seated legs: let it run 0.03 past.

## Session: story 10 "Snowmen Come Alive on the First Night of Winter" (Dec 2026)
- Flow: genre 2 (fantasy) -> 5 topics -> picked 1 -> script. The user wants the script presented as **ONE paragraph** (no blank lines).
  "Pip" was rejected as too generic: give named characters distinctive names (Bartholomew). They asked to trim 569 -> 540 words (2:36).
- Cast round: "the red scarf sinks into him" (a torus round a neck must clear BOTH balls: size it to the neck gap, centre it on the
  head's z), "improve or remove the shoes" (removed), "improve the snow texture" -> engine material `Snow` (cold-blue hollows, pat
  marks, grain, crystals, a strong lumpy bump) and `WetSnow` (same grain, glossy) for melting.
- Props/places round 1 (12 notes): every prop needs real detail (sled: slats + curled runners; wagon: stake rails, rolled rim,
  wheels as limbs that spin; shovel: curved scoop + wear strip + D grip; mug: thick rim, curled handle, whipped cream; cards: real
  printed faces + patterned back as images; snowballs: hand-packed, a few chunks). **"All the houses look the same"** -> five
  house builders in tools/gen_map_snow.py (front-gable porch house, side-gabled colonial, hipped bungalow with stone base + garage,
  Tudor cottage, Victorian with a turret), never the same design twice in a row, thick roof snow with a rounded lip + icicles,
  drifts against the walls, snowy bushes. **"The hall is too plain"**: furnish interiors densely (chandelier, clock, rocking chair +
  knitting basket, console with a frozen teacup, gilt mirror, umbrella stand, painting, radiator, drifts in corners).
  Wall photos are best **rendered from the 3D cast** (places_sheet stills -> crop -> age with sepia/dust: photos_from_renders.py),
  never PIL stick figures. make_assets.py must not overwrite rendered pictures.
- South-side houses: build them with the north builder, then turn the parts half round (x' = 2cx - x, z' = -z, rot (-rx, ry+180, rz)).
- Night on snow: 'night' presets blew out (white snow + warm street lamps). `snownight` = lamps 0.18, sun 0.9, amb 1.0.
  The sun is at +z: south-house fronts are always backlit.
- **Contact sheets caught (3 passes before the first render)**: cameras inside porch columns (columns at z F+6.6 every 6.5 from the
  corner), lamp posts (lamps every 34 on both sidewalks: keep snowmen/cameras 6+ away), a mailbox, a freezer, the roof (crane paths
  must clear roof heights), actors; sitters facing the wrong way on the couch (couch faces +Z -> yaw 180); a character standing
  inside a freezer (leave 4+ between a wall row and the rink boards); duplicate props on one spot (hide the hero prop while a stand-in
  is shown); "porch underside" reading as a black night sky in day shots (frame lower/wider).
- Render processes started with `nohup ... &` inside a normal Bash call died after ~7 min. Start long renders with run_in_background
  and `wait` inside; frames are per-file, so a stopped render resumes with --range from the last frame.
- **The user's 28 notes on the first cut** (fix list for every future video):
  - "Camera work is bad" x9: tight crops, heads cut, characters at the frame edge. Default to medium shots with the whole character,
    the subject centred, the camera 7-10 away (9:16 is narrow); close-ups only for faces.
  - Nobody mimes with nothing: a kid "dressing" a snowman must carry the hat (attach a prop) and it must land on the snowman (swap model);
    a ticket comes OUT of the hand (pworld(local hand) -> pmove to where it lands) and lies flat where it lands.
  - Sleeping characters get cartoon **Zzz** (letter_z props rising, small -> big, looping: zzz()).
  - Chimney smoke must be a soft drifting column (engine fx 'chimney'), not puffs.
  - "Make the sun rise when the narration says so": a visible sun prop (Neon ball + halos) rising in the shot, placed CLOSE (<= 80 out)
    and high enough to clear the rooftops from the camera, plus a dusk -> thaw light fade.
  - A reaction line belongs to the listener's FACE: Ren turns to Tess and his face reacts; don't change the snowman's face instead.
  - Pointing: turn the whole body to the target and point forward (armR [0, 90, 0]); a turned head on a front-facing body reads "wrong way".
    Reset head/arm limbs when the scene changes (a head left at -90 walked sideways across the street).
  - Knocking: the arm must reach the door (put the snowman's front at the door, armL [0, -90, 0], tap it).
  - Melt water: NEVER a PNG/picture on a flat plane (user, round 2: "why the hell the melting water is a PNG?"). Build it as geometry:
    low overlapping flattened Balls of the glossy 'MeltWater' material (dark blue-grey [58,78,104], reflects the sky envMap, ripple bump)
    sitting in a grey soaked-slush bed, a thin lumpy WetSnow rim and a few floating slush bits; a trail of water = puddles JOINED by
    narrow wet streaks (wet_streak props scaled to the gap), not separate dots. No ice "teeth" at the base.
  - Wave AT someone in frame or at the camera, never at a wall; a pulled wagon's handle must be in the hand (turn the wagon so the
    handle points at her, put her right hand on the grip); a carried prop must sit in the arms.
  - Kids standing still don't shake (no shiver/scared idle anims) and never overlap (3+ apart in parkas).
  - A sticky note must not cover the month on a calendar.

- Round 2 notes on story 10 (things marked fixed in round 1 that still failed). Lesson: check EVERY fix in a still at the exact
  timestamp the user gave, at full size, before saying it's fixed.
  - attach() to a prop that was never pplace()d shows nothing: the kid "held" an invisible hat. Place the prop at the hands
    (pplace at actor pos + fwd*1.3, hand height) and pmove it onto the target; then see the prop in the still.
  - A camera ending 2.6 from a 3x4 calendar showed only the picture and "ARY". Insert shots of a printed thing: frame the readable
    part (note + month), distance >= 3.5, no snap.
  - "The kids huddled": 3 kids spread 8.4 wide don't fit a 9:16 frame at 9 away. Keep a group within ~5.5 wide (2.4 apart) and
    check the frame width: half-width = dist * tan(fov/2) * 9/16.
  - A count in the narration ("three more freezers") must be countable on screen: all three in frame at the payoff. For 9:16,
    stack (two on the pallet, one on top) instead of a wide row.

## Story 11 - "Gosh those hair are disgusting, make it better" (Dec 2026)
- The building blocks were the problem, not the tuning: balls + `lock` spikes always read as stuck-on clumps, whatever the layout.
  **New hair is sculpted with `tools/hair_sculpt.py`**: broad tapered chunks that follow the scalp, melted into ONE mesh per colour
  (shape `mesh`), with soft combed grooves and baked shading. Examples: `stories/11_call_tomorrow/new_hair.py`. Do not build new
  styles from `lock` / `ball` pieces any more.
- Recipe: `cap(hairline)` for coverage (scalp and nape never bare) -> 5-10 WIDE chunks per area (w 0.13-0.2) that overlap -> a few loose
  accents. A `blob` is a hidden body only: where it shows, it reads as a bald spot. Keep fringe tips at y >= 0.36, off the eyes.
- Look at every head at full size from front, 3/4, side and back BEFORE sending: the small sheet hid a clip floating off the hair, a
  hollow ledge under the quiff and a bald-looking crown. `tools/qa_hair.py` now checks meshes too, but it only finds chunks that touch
  nothing: it passed that clip, because its ends touched. The eye check is still needed.
- `ActorBuilder.lua` skips `mesh` hair: in Roblox Studio these characters need a catalog hair (`outfit.hair`) or they are bald.
- Props and places (story 11): `call_models.py` + `gen_map_call.py` (`--draft` skips the 80 s flicker fix while checking looks; the last
  build must run without it). Screens = PIL picture + `text.screen` (lights itself, true colours, full bleed). The house is REALLY hollow:
  the kitchen seen through the window is the kitchen we stand in. Doorbell footage and family photos are rendered from the cast
  (`places.py` -> `places_sheet.py` -> `photos_from_renders.py` -> `make_assets.py`), never drawn. Several `places_sheet.py` can now run at once.
- **"Improve snapped chain"**: a chain made of little blocks was not enough. `chain(path)` builds a real roller chain (figure-of-eight
  plates, pins, rollers) along any path; broken = one end swinging off the cog, the rest pouring down into loops on the ground.
- `latenight` = the quiet, scary street (dim lamps). `moon` / `night` light the road up like day next to a white house.
- Look out for: mirrored text and numbers on models (front is -Z, so screen left = +x), hats floating above tall hair, people blocking
  each other in posed photos, shade on faces, door props with light showing round the edges.
- The user sent the voice before the props were approved (209.6 s raw = 2:30 at 1.4x, all words correct): save it and carry on.

### Story 11: building the video
- **Memory:** a random tint per leaf / bush made 838 Grass textures and 9 GB per renderer (4 workers = out of memory). Every colour +
  textured material costs a texture: pick tints from 3 fixed shades (`tint()` in gen_map_call.py). Now ~2.5 GB per worker.
- **Speed:** the engine switches off lights whose reach does not touch the view (`cullLights()`, pixel-identical, ~40% faster).
- **Quick checking:** `qa_story.py` writes a half-size, caption-free copy; `contact_sheets.py` on it does 95 shots x 3 frames in < 2 min.
- Generic poses: `pose(t, who, d, ramp, rSx=..., neckY=...)` (engine `anim` with a `pose` dict) for a phone at the ear, a slow head turn,
  a hand on a lock. Turning the head to the character's own right is NEGATIVE neckY.
- `attach()` keeps the prop's old yaw / pitch (a phone that lay on the table sticks out sideways at the ear): the helper resets it first.
- `shot(..., feed=<overlay png>)` = live security-camera look (tint, scan lines, grain, app frame); fx kind `rain`; presets `rainy`, `softday`.
- front_cam() goes toward where the character FACES: a "front" of yaw 52 pointed into the next character. Check yaw against the seat.
- A tablet or cake between the camera and seated people hides them: shoot from above it or from the side.
- Cuts placed 0.04 s before a scene change flash the old scene: the builder now snaps such cuts onto the change.
- Matching shots pay off: Dad checking the locks and the other Ren checking them use the same camera.
- **Everything that belongs to a cut happens ON the cut** (the builder snaps place / light / show / attach within 0.06 s onto it, and poses
  start already formed with `snap`). Before that, people vanished or popped into their pose for 1-3 frames. Check the frame before
  and the two after every cut (`render.mjs --list frames.json --part i/n --frames dir`), contact sheets miss it.
- `--list` also redoes only the frames a fix touched (1,428 of 4,499 here) instead of the whole video.
- Captions sit at 0.68 of the height: aim inserts lower (`low=`) so a message or phone text is never under the word.
- Finish: 0.65 music = 14.4 dB under the voice; the mix peaked at +0.7 dBFS, so -1.8 dB on the final audio (video stream copied).
- Render: 4 workers ~2 fps = 38 min for 2:30; joining + finishing ~8 min. Thumbnail staged on its own (`thumb.py`).
- After delivery the user said "Particle system", then "Never mind, remove it": v1 stayed final. A full particle engine + per-scene
  placement is in git history (commit 37e4759) if it is ever wanted again; do not add it unasked.
- Keep the finished file until the new one is approved (rename to `_v1`, never overwrite): undoing cost nothing.

## Session: story 12 "Birthday Song" (script, cast, props, places)
- Topics, script (544 words) and cast were approved first time: each character = one silhouette hair + a prop + an outfit in its own colours; the same person at
  three ages is tied together by skin, hair shape, tooth gap and two signature colours.
- **"Instanced foliage"** (after seeing the ball trees and flat lawns): from now on outdoor maps use `preview/foliage.js` (`map.foliage`: crown / grass / fallen).
  The leaves must hide the core: shrink the core balls to about 0.8 and use ~1500 sprigs per near tree (560 left bald balls showing). Look at a close-up, not only the wide shot.
  Studio does not draw `map.foliage`: there the green / pink core balls are what you see.
- Speed: `turnaround.py` / `places_sheet.py` render several sheets at once (one folder per sheet); `zfight_fix.py` tests bounding boxes first (95 s -> 3 s, same output);
  flicker scan of a still set: `ZF_TIMES=0.25 node tools/qa_zfight.mjs <story> 50`.
- Engine: a `limb` action takes `scale` too (curtains drawn along a rod); layered skirts: `layers.round_skirt`; hair pieces honour `noShadow` (curls no longer shade the face).
- Flush faces that always come back: folds / curtains side by side at one height, belts ending at the torso's bottom edge, trouser tops, left and right leg pieces. Offset them in the generator.
- Interior sets on the horizon show at the end of a long street: close the street with a hedge and trees.
- **"What about the flower in house"**: when one kind of thing is upgraded (foliage), upgrade EVERY instance of it in the same pass, indoors too: vases, shelf pots, house plants,
  seedlings, porch pots, baskets. Balls on sticks are never flowers: use `flowers()` / `plant()` (kind `bouquet`). Vases need a smooth profile (15+ points). No blue daisies.

### Story 12, build + delivery (after the voice arrived)
- **Checks are fast now, so run them after every change:** `qa_overlaps.mjs` skips drawing (~40 s for the whole story in 4 ranges),
  `stories/12_birthday_song/scan.sh [.12|.6|.92]` flicker-scans every shot (~80 s; copy it per story), `vo_check.py` uses 4 cores (~28 s).
  Scan at three points of each shot: seated and walking poses only touch at some of them.
- **`vo_check.py` says "stops early" only after a second look:** it now aligns the script's own words in every misheard gap
  ("like ketchup" = "I catch up"), which also gives exact word times. Silence is trimmed off word edges so captions do not hang.
- **A faster voice makes shots shorter: motion written with fixed steps leaks into the next shot** (twins' tug of war put the girl inside
  the cake table). `build_story.py` drops movements planned before a re-placement but timed after it, and prints them.
- **Frame 0:** the picture must start at 0, not on the first word (`retime_to_vo.py` does it now, size changes included). Always look at the
  first 24 frames of the finished file one by one.
- **The ending was silent:** ducking stopped with the last word. `mix_vo.sh` pads the voice to the picture's length. Check that the last 2 s have sound.
- **Opening shake:** done with a centred `zoompan`; the old crop drifted and let black corners in. Test it on a white picture (0 black pixels).
- **Faces under a porch roof at sunset are too dark:** put the `plight` bounce light in every porch shot where a face carries the emotion.
- Shoe soles were flush with the feet (visible when a leg lifts or someone sits): `build_story.py` lowers them 0.012 / 0.024.
- Fix single shots after a full render with `stories/12_birthday_song/finish.sh S01 S89` (redo only those frames, then mux + mix + thumbnail).
- After stopping or timing out a script, check that its renderers/encoders are gone (they keep running and slow everything, or write the same file).
- `alimiter` raises everything back to full level unless `level=disabled`: lowering its limit made the mix louder (+0.9 dBFS). Fixed in `mix_vo.sh`; the final peak must read below -1 dBFS.

### Story 12, v2 (user's corrections)
- **"The boy standing behind pillar. Make all of them standing between the two pillars, camera in the middle":** nobody may be half hidden by a column, and a group in front of a
  building is framed symmetrically: everyone between two columns, camera on the centre line, no sideways drift. If they do not fit, widen the building (Miller porch is now +-5.7).
- **"Actually make the window shake":** when the narrator says a THING moves, that thing itself must visibly move. A camera rumble does not count. Make it a prop with limbs (`par_window`, `rattle()`),
  one knock = 2 frames (0.067 s), big angles (18-32 deg), strong contrast (oak on white), everything round it still, and show the cause in the same shot.
- **"Make the cake more realistic":** no shiny plastic food. Pastry shapes in the engine: `Swirl` (piped cream), `Frost` (combed buttercream), `Glaze` (one sheet of running ganache), `Berry` + `Seeds`,
  `Helix` (candle stripes); materials `Cream`, `Ganache`, `Berry`, `Wax`. Food is matte cream + glossy glaze + real fruit.
- A prop's `scale` stays until it is set again: give `scale=1.0` when it returns at full size (a small table left the next cake floating).
- To re-render only what changed: keep the old stills, make new contact sheets, diff them per shot, then `finish.sh S01 S02 ...`.
- **v2 was approved ("Alright, save everything").** Saved copy: `renders/12_birthday_song_save.mp4` (81 MB, under GitHub's 100 MB limit; the full-quality 144 MB file only goes to the user).

## Session: Series 117 Part 2 (script, cast, props, places)
- A series part opens with "In this world, ..." first and "In the last episode, ..." right after the world is explained (user asked which is better; agreed).
  Check that a character only knows what they can know (Kai forgot the monster too, so Ren has to have told him).
- Kai was approved first time: hair, prop (goggles + quill), scarf, satchel, his Path colour ONLY on mark / badge / lining. A scarf or collar must stay below the mouth
  (lip sync), and a mark needs bare skin under it (short sleeves), not a white shirt sleeve.
- Straps round hair: measure the hair (`hair_radius()` in series117/cast.py) and let the strap follow it; a plain ring floats at the back.
- **User rule from now on (outdoor and stone sets): "Instanced foliage for grass, flowers, trees", "Noise displacement for stone", "PBR materials and shadow mapping",
  "Particle system too".** New maps set `'foliage'`, `'displace': 0.2`, `'pbr': True`, `'chunk': 70`, `'particles': [...]` in the map json. Old maps stay as they were.
  Noise pushes stone faces IN, read at the world position, only along the thin axis of a wall: blocks keep meeting, nothing mounted on them is buried. Mark carved
  pieces that others sit flush against with `flat=True`.
- **Frame time with all of it was 3.8 s; now 1.5 s** (1080x1920, hallway). What cost most: see-through light sheets nobody could see, anisotropic filtering on PBR maps.
  What helped: a depth pass first, lamp shadows every second frame, one mesh per 70-stud square. Profile with `window.__dbg` before the long render.
- Real window openings + a low sun (`sunDir` in a light preset) give bars of light on the floor: far better than painted windows. Keep the window tops below the vault.
- Cloth (bandage, ribbon, bookmark) = shape `Ribbon` (a swept strip), never a row of little blocks. Book pages = `text.bend` (a picture lying on a curved page).
- Leather / slate relief: keep it fine (n about 0.5-1); a large-scale bump reads as wet meat. Squares flying off a head read as confetti: use glowing sparks with a target.
- Gaps to look for between a room and its lobby: the grass baseplate shows as a green strip at the threshold.

## Session: Series 117 Part 2 (video)
- **User, during props and places: "Emissive lighting", "Lastly, color grading", "Glass transmission for any glass in the video", "For water fountain, water shader".** All four are engine features now (see roblox-shorts SKILL.md); use them in every new story.
- Memory: a renderer of the academy map needs about 3.6 GB. Three at once is the limit on 16 GB; do not run a browser check next to a full render. `render.sh` works in blocks of 270 frames and re-makes whatever is missing.
- `tools/qa_furniture.py` (new) tests bodies against walls, desks and pillars; `qa_overlaps.mjs` only tests bodies against bodies and props. It found a crowd kid inside a pillar. Its prop test uses the whole box of a prop: a character
  walking between two open gate leaves is reported although nothing touches (check the angle of the leaves).
- Look at the FIRST and LAST moment of every shot too (`sheet.py out.jpg 1-27 0.06,0.95`), not only the middle: a pillar in front of the lens, an empty doorway and a covered notebook only showed there.
- A thing that breaks must break TOWARDS the camera: a boulder split seen along its crack looks whole. Film from the far side, the one who did it standing in the gap.
- Looking down on a book over someone's shoulder: keep the head out of the frame (the top of a head with a strap looks like a face).
- Background heads: a training dummy straight behind someone looks like a ball on their head; move the camera sideways.
- A recap or a memory needs a flashback look the viewer reads at once (user, Series 117 Part 2): a slightly faded grade alone was not enough. Use the `flashback` action (roblox-shorts skill) from the first draft on, for every scene that shows the past.
- Only the changed frames have to be rendered again: delete them (0.3 s before the first cut to 0.5 s after the last one) and run `render.sh` without `fresh`.
- The music volume does not carry over from the last part: a quieter voice take needs quieter music (Part 1 0.65, Part 2 0.46, both 14.9 dB under). Measure for every new voice. If only the audio changes, mix again and copy the picture (`-c:v copy`), no new encode.
- Before `git add -A` add the new video files to `.gitignore`: a file over 100 MB blocks the push.
- **The look upgrades are standard now** (user, after Part 2: "save everything, like instanced foliage etc"): start every new map from `tools/look_kit.py`, never from a plain old generator.
- **A picture of a set shows the WHOLE set** (user: "make all 6 paths visible"): when the line or the board is about N things, all N are in frame, readable, from the first frame of the shot to the last. A wide thing in 9:16 needs a wide lens (75-78 deg) from inside the room; stand the hero nearer to the camera so they stay big, and look down an aisle so no desk hides them.

## After Series 117 Part 2 (thumbnail) and Part 3 (script)
- **"Can u change the thumbnail of last part? Because it kinda spoiled the story away":** it showed Kai's blank eyes and the memories flying into Ren's mark = the twist. A thumbnail asks a question and never
  answers it. New one: Ren shielding the glowing bandaged hand, Draven and Mr Sable staring from behind.
- For a glow to look violet instead of white: tint the glowing thing itself (cloth, skin) and keep lamps next to it weak (`i` 1-3 within 3 studs); strong lamps close up wash everything out.
- **Cast of Part 3, two rounds of "improve / enhance the design":** the first hunters had great masks on dull bodies (brown leather "apron", striped arms), the first Enigmata kids all wore the same plain robe.
  What worked: (1) go back to the USER'S reference art and take its motifs (eye hood, mask, arched panel, eye cards); (2) one strong silhouette + one prop + one habit per character (tall with a key, trickster with cards,
  tiny with a doll); (3) sculpted cloth with folds, fur, feathers and leaves (`tools/sdf_sculpt.py`) instead of blocks; (4) lines that glow, so a character can be recognised in the dark; (5) show every design
  also in the light of its real scene (`mood.py`, `mood_old.py`): the user judges the picture, not the sheet. Do this in the FIRST round.
- A ring of feathers round a head reads as a Native American headdress: never on a villain. Feathers go on the shoulders.
- Glow colours next to a warm grade turn pink (= Harmony): grade `longago` leaves violet alone.

## Session: Series 117 Part 3 (props and places)
- The user kept adding wishes while the places were being built (instanced foliage "it looks so plain", volumetric light, "make the forest more intimidating", floating kids, fractal trees, alpha masking, displacement mapping, meteors,
  "also add some particle system", "I want the page of enigmata not be torn, but burned"). All of them are now standard (roblox-shorts skill, "Look features added for Series 117 Part 3"). Build every new place with them from the start.
- "Update" = send pictures of what is there right now, with one line about what is still missing; then go on working.
- An unclear wish ("does have leg instead floats and with clouds of purple mist around their leg") was built in the likeliest reading and SAID in plain words with the pictures, so the user could correct it. No question needed.
- A change to a fact that a script line also tells ("tore the page from the books") must be asked about before the voice is recorded.
- What makes a burning page real: a continuous burn (not three pictures), char before glow, its own flickering firelight, sparks from the edge, and it ends in EXACTLY the scrap the last part showed ("Enigmata").
- All seven signs, all seven stones, in every picture that says "seven" (user's rule from Part 2): signs over white clouds need their own dark halo; people must not stand in front of a sign.
- First pictures that failed: light so strong that the hero vanished in it (keep the beams at half, the figure dark against them); particles too small and too far away to see (use `field`); a camera inside a branch; a prop floating in front of
  a face; fx of one view leaking into the next (start them at the view's own time); two faces of a prop in one plane.
- Checks that found something: `qa_zfight.mjs` on the places stories (belts, a quiver, candle dish, book rows), `qa_floating.py <map> --skip FaintStar,...` (a lamp ball, two old hedges).

## Session: Series 117 Part 3 (video)
- **Speed of the voice is chosen per take:** this take was read faster, so 1.35x (not 1.4x) was enough: 3.75 words a second, Part 1 had 3.72, Part 2 3.43. Compare words per second with the last parts before picking the number.
- **Cut the map into regions** (`regions.py`: front, back, tower, hallway ...): a renderer that loads only what it films needs about half the memory and is much faster. The full render of 2985 frames took about 1 hour with 4 renderers.
  4 renderers + a test sheet at the same time ran out of memory: with a render going, look at finished frames with `film.py` only.
- **A lamp inside a hidden prop used to keep shining** (at the map's origin, or where it was last seen): white glare on the ground, wrong light on faces. The engine now skips lamps whose prop is hidden. If something is lit and nobody knows
  why: `node tools/lights_at.mjs <story.json> <t>` lists every light that burns at that moment.
- When a lamp prop is hidden the scene gets darker than on the sheets made before the fix: give the scene its own light on purpose (`plight`, `dlight`).
- **Look at first, middle and last frame of every finished shot** (`film.py out.jpg S01,S02 3`). Only found there: the camera backing into a wall (a white flash of a third of a second), Draven running through the camera, the cut-off end of a
  floating arm, one kid's back filling the picture, only three of six kids in frame, an arm in front of the hunters. Middle frames alone looked fine.
- "Everyone has a mark" = all six kids in frame, whole, at the END of the shot too (9:16 is narrow: put them in a bow and pull the camera back, do not stand them in a line).
- When a shot is about somebody ("just like Ren had stood in front of Milo"), both must be readable in it. Moving one out of the way must not push them out of the picture.
- A strong coloured lamp close to a face changes the skin (purple headmaster): keep it 3+ studs away and add a warm light.
- Music level measured again: 0.55 = 15 dB under this voice (`tools/mix_levels.py`).
- A floating body part (hand, claw, arm of light) needs its cut end HIDDEN BEHIND something solid: here the arm comes round the door frame. A glow on the end only lit the stump up, and haze in front swallowed the hand.
- Thumbnail, checked at full size, 180 px and 110 px wide: the glowing hand whole in frame, the second person's face not behind the hero, no dark flecks (falling ash) on the shirt (`_p3_r_thumb.json` = the map without ash).
- When a plan edit fails to build, the test sheet still shows the OLD story: run `build_story.py` first with `set -e`.
- **v1 was approved without a single correction** ("good job"): the first/middle/last look at every finished shot and re-rendering about 15 of them BEFORE sending paid off. Keep doing that.

## Session: story 15 "Missing Posters" (script)
- **The user's average watch time is 1:15** (Dec 2026), said right after a 2:40 script. Put the twist BEFORE 1:15 and keep standalone stories near 1:30 unless the user wants them longer; the old 2:36 default was the other channels' average.
- "Approved, start making the cast prop and locations immediately" = build cast, props AND places in one go and show them together; no stop in between.

### Story 15, cast + props + places
- **Night rooms looked flat, milky and not scary, with black cracks in the hair:** the soft light on the camera (`fill`, 1 by default) burned everything out. Night presets need `fill` 0.1-0.2, `vol` under 1 and `volLamp` about 0.4 in small rooms. Do this first in every horror story.
- Real house, real rooms (bedroom upstairs behind the real window, porch roof outside): shots through the window from both sides work without tricks (`house.py`).
- What is taped to a window must be an OPAQUE picture behind a CLEAR pane (SmoothPlastic, transp 0.9): see-through pictures vanish behind `Glass`, and `Glass` blurs text.
- Lenses in glasses hide the eyes (glass drops the face decal): rims only.
- Light painted wood: SmoothPlastic, not Wood (the grain stretches into stripes on long trims and ceilings).
- Hundreds of posters / tiles: one prop with a list of spots, small shared pictures (one texture per picture), flat blocks instead of sculpted tape.
- Two posters round a thin pole cross at the corners: hang them at different heights.
- A group of N in a narrow room: camera high in a corner, wide lens (94), everyone in rows; check that all N heads are in the picture.
- Map generators call `fix_zfighting(K.parts)` before `K.save()`; leave roof tiles out of it and stagger them by hand. Ignore scan hits that face straight down.
- **User rule: "make sure there's no unnecessary blank in the script, it kinda wasted my tokens"** (ElevenLabs counts every character): give the voiceover script as ONE block in a code box: single spaces, no line breaks, no blank lines, no trailing space, nothing else in the box. Clean it with `' '.join(text.split())`.
- "I want them to have their own light": everything that glows (stars on the ceiling, string lights, a clock's digits) must really light what is round it: a soft halo picture + a weak real light (i 0.4-1; 2 and more burns a small room out).
- Glow stars must be star-shaped (squares read as strange lamps).

### Story 15, the video
- **Three maps in one story:** a shot says `reg='town' | 'hide' | 'hat'`; `regions.py` gives every map its own renderer. Much simpler than one giant map.
- **Haze and a white blob in the middle of the road = lamps of hidden props lit the air** (volumetric.js did not ask whether the prop was visible). Fixed in the engine; if a day scene ever looks milky, render it once with `look.volumetric = 0` and once without the props' `glow`.
- `pose` values REPLACE each other per joint (they are not added): small moves on top of a pose must be written as full values.
- Props keep the tilt of an earlier fall: `pplace` of story 15's `stage.py` always writes pitch and roll. Use `lands()` for anything that falls and must stay (`tumble` fades it away).
- `wobble` now adds to a prop's own tilt (it used to stand an upside-down hat up again).
- Reading a poster: 5 studs away at fov 40 shows the whole 2-stud width in 9:16; nearer than 4.5 cuts words.
- An arm between the camera and the story is the most common bad frame: stand people so the NEAR arm is down or the camera looks at their front, and check at 15 % and 85 % of each shot.
- A camera that looks at an actor who is then taken off the set swings away with them: fixed points for such shots.
- "Covered in my face" needs 130 posters (rows on every shop front and fence), 60 looked empty.
- A strip of paper that shows the twist line must not appear before the twist (the torn-off piece in shot 5 did: scraps instead).
- `limb` in a crowded row: people with arms are 4 studs wide; put neighbours 1.4 studs behind each other instead of side by side.
- **Subtitles sit at 67 % of the height:** when a sign or poster is read, frame it so its words end above 63 %, or the subtitle covers the very name it says. Look for this in the test sheets by drawing the captions there.
- A camera right under a window sill flashes white: stay 1 stud inside the room.
- A hat (or anything with a drooping rim) rests on its LOWEST point: measure the sculpt before choosing `half` / the floor height.
- Thumbnail: keep the face between 50 % and 75 % of the height (YouTube's buttons cover the bottom), arms down, 6+ repeats of the hook object behind.


## What the channel's real numbers say (checked 30 Dec 2026, YouTube Analytics through the Windsor connector: free, last 30 days only)
| video | length | views | watched |
|---|---|---|---|
| birthday song | 2:32 | 118,000 | 76 % |
| call from tomorrow | 2:30 | 32,000 | 81 % |
| snowmen | 2:27 | 23,000 | 78 % |
| gold rain | 2:49 | 11,600 | 79 % |
| dragon egg | 2:06 | 5,600 | 76 % |
| Series 117 part 1 / part 2 | 1:35 / 1:47 | 1,900 / 1,200 | 52 % / 54 % |
| memory pawn, drawings, night knocks | 2:19-2:43 | about 1,400 each | 51-56 % |
| missing posters | 1:38 | 6 after 9.5 hours: not shown in the feed yet, so NO verdict on the video | - |
- **Every video above 75 % watched took off, every one near 50 % stopped at the first 1,000-2,000 views.** Long is fine: the best ones run 2:06-2:49. "1:15 average watch time" is the channel's average, NOT a reason to make stories short.
- **The two groups split between second 6 and 15.** At 15 s the birthday song and the phone call still had about 95 %, Part 2 and Night Knocks about 70-78 %. In Part 2 that is exactly where "In the last episode" starts.
- So: rule understood by second 7, then at once people it happens to (the twins, the teacher), and Ren's own problem before second 18. No recap at the start, no list of rules, no second round of explaining. (Missing Posters explained the posters and the sheriff until second 20.)
- The winners are warm, funny or magical ideas everybody gets at once (birthday, snowmen, a call from yourself). Horror and the series are the weakest so far (few videos: a hint, not proof).
- **User rule: "After a . , or anything, don't blank":** in the script for the voice there is NO space after punctuation (`feeling.When the pizza guy got dumped,the whole town`). `python3 tools/voice_script.py script.txt <name>_voice.txt` makes it. Give it in ONE code box ("I also wanted it to be ready to copy": the box has the copy button), nothing else in the box. Warn once that a word glued to a dot could be read as "dot"; if the voice does that, only that spot gets its space back. Our own `script.txt` / `narration.txt` keep normal spaces for captions and matching.

### Story 16, cast + props + places
- Curls made of one spiral look like cereal rings: put a small blob in the middle of every curl.
- Something that lies on hair (a net, a band) uses the hair's own field (`S.field(p)`) as its distance: it hugs it.
- A pot on a stove: its rim must stay under the cook's chin (y about 4.3), or nobody can look into it: low stove, pot at 0.62.
- `Marble` on walls draws cracks: SmoothPlastic for painted walls, Marble only for floors and china. `Metal` looks nearly black in dark rooms: SmoothPlastic grey for big machines and stoves.
- Trays and bowls held in both hands: arms rSx 1.0-1.1, rSz -0.3 to -0.55, prop at torso y -0.35 to -0.5, z -1.7.
- Seated people: the sole of a shoe shares a plane with the leg's end: `cast.py` puts it 0.008 below.

### Story 16, the video
- Subtitles sit at ~67 % of the height: before the full render make one sheet WITH captions (qa json gets the story's captions) and look for words on mouths, on names (the bucket!) and red words on red things.
- A spoon at the lips is solved, not guessed: `spoon()` in `stories/16_feelings_soup/stage.py` (rotation from the grip to the lips).
- Talking faces: sad / crying people get an arch mouth, startled ones a round mouth (faces.js), never the grin.
- Rain and other `fx` must end 0.06 s before the next shot, or they fall in the next place too.
- Two people on one bench: shoulder width is 4 x scale; the seats need that distance.
- Flashbacks that switch on and off within 6 s are four white flashes: use the look only for the real memory.
- z-fighting: `zf_split.py <region> 4` = 23 s instead of 10 minutes.
- Many sobs/drips: effects 3 dB lower (finish.sh); fantasy music at VOL 0.46 = 14.7 dB under the voice.
- A mystery cook: film the pot and the hands from above, the head out of the picture; the pens in his pocket are the clue.

### Story 16, the user's corrections on v1 (rules from now on)
- **Tears run down from the eyes.** Never fountains that shoot up over the head.
- **Hands never go through anything**: run `qa.py hands` (tools/qa_hands.mjs: exact boxes for arms, hands, heads against people, props, map; 18 s) on every story, not only the body check. People at a table keep their hands in the lap; behind a counter they stand back or on a hidden box; carrying = `carry()` (flat hands on both sides).
- **Cooking must look like cooking**: `stir()` (hand and ladle solved, the ladle's bowl goes round IN the soup), chopping with a rocking knife, slices that fall (S46), vegetables dropped into the pot (S47).
- A thing that gets knocked over is seen lying somewhere first, is touched, tips, falls, bounces, comes to rest.
- No rain indoors, no T-pose arms, nothing inside a bowl that does not belong there. A broken heart = a whole heart that cracks into two clean halves.
- **Every character who speaks gets an own voice**: `voices.py` (ElevenLabs lines cut into Adam's track, words aligned again by sound). The user's connected ElevenLabs account is on the Free plan: say what it costs and which account before making anything.

## Story 17 (One Hug) - building cast, props and places
- White hair + white beard + red suspenders = Santa. Old men get steel-grey hair, a shorter beard and another colour.
- After editing a prop file run `tools/gen_models.py`, else the old model is still in the picture (the counter still read 463).
- Digits or letters made of several blocks on a front that looks to -Z: the first one goes to +X.
- A storm needs snow round the camera (`ps` with `field`), not a box of flakes somewhere; the sky must take the fog colour (`veil`), or stars shine over the blizzard.
- A glowing heart on a chest lights the beard from below with ugly white lines: tiny light on the heart, a separate soft light 2-3 studs in front.
- Things behind a pane need a lamp IN FRONT of them (`glow()`), not inside the frame.
- Carrying somebody: `rootX 1.5` turned 90 degrees, on forearms at rSx/lSx 0.72, below the beard, so both faces show.
- Two people hugging: camera at the side, both heads turned a little to the lens; from the front one head hides the other.
- User: "Can you make their shirt more interesting?" Plain one-colour T-shirts are boring: from the start give every person a printed shirt that says who they are (`stories/17_one_hug/shirts.py`; `printed()` in its cast.py; engine: `img` + `solid` for a whole shirt, shape `drape` for a print on a round belly). Ren and approved outfits stay as they are.
- User saw prop names without props: send the prop sheet big, one picture per prop (`props_big.py`), under a new file name whenever a sheet was fixed.

### Story 17, the video stage
- **Look at the finished frames at full size, not only at the test sheets.** Found only there: black nicks in Mr Finch's hair (thin webs between strands with normals pointing inwards, `fix_normals.py`; a square
  strand end pressed back in), a shovel blade touching the lower arm (the shaft was too short: a tool needs at least 0.9 studs between the lower hand and its head), a character walking THROUGH a helper light (he flashes
  orange, then goes dark: put the light on the camera's side of where he stops), a caption over the hero's sleeping face (move the camera round until the listener's head is at the edge, the speaker in the middle).
- Test sheets have no captions: when a big face sits between 62 % and 72 % of the height, the word lands on it. Check that place on every close-up before the render.
- Gliding people: end the glide 0.07 s before the cut and purge from t - 0.035, or they jump back for one frame at the cut.
- Hugs with R6 arms: high arm ~2.1, low arm ~0.5, one face to the camera; whose face is hidden by an arm gets the other side. A carried kid is held upright against the chest (h 1.45), not lying across the arms.
- Real glass blurs text drawn behind it (TV, stopwatch): no glass there. Wet map: weak mirror (fresnel) and only a little darkening, or people look dirty.
- A full render of 4,000 frames takes ~95 min here: fix everything that can be seen on sheets first, then re-render single shots with `render.py S17 S45`.
- **User on v1: "This video doesn't even have a mistake for me to nitpick." No corrections.** What was different: every shot checked at full size after the render, and the faults fixed BEFORE sending. Keep doing exactly that. Warm magical stories (16, 17) are the format that works.

## What the numbers say (Jan 1, 2027, YouTube + Instagram + TikTok, 12 videos, 361K views; `stories/channel/stats/`)
- All 8 magical stories have more views than both horror and both Series 117 videos (7.6K-131K against 3.0K-6.5K).
- Most views: Birthday Song 131K, Golden Rain 70K, Call Future Self 43K, Feelings Soup 40K after one day (Jan 2: 74K views and 3.2K likes on YouTube alone, more likes than the other 11 videos there together). Most likes per 100 views: Soup 7.3, Golden Rain 5.7 (the others 1.8-3.5).
- Every app has its own winner (Birthday on YouTube, Golden Rain on TikTok and Instagram): always post on all three.
- People watch about 1m15s of a 2m+ video, whatever the topic: the big beat must come before that, and the idea must be clear from the title and the first seconds.

## Story 18 (Kind Flowers) - building cast, props and places
- User: "Make the flower very good and make no mistake." Flowers are now a shared system (`preview/bloom.js`): look at every kind from 1 stud away before using it. Base colours in code are sRGB, multiply tints only on petals; leaves were too pale until then. Rounded petal tips need crowded points at the tip.
- A bud must ride up on its stem and then open; a flower that appears on a finished stem looks wrong.
- 3D eyebrows cannot move: make two hair styles (cross / kind) and swap the actor.
- 'Fabric' on a sculpted thing makes it look knitted; smooth plastic with folds (or stripes in `tone`) looks like cloth or fur.
- Place pictures: blooms of one view must be born in that view (t0 = its start), or they stand in the pictures before it too.
- A portrait picture (9:16) is only ~25 degrees wide: nobody next to a wide thing (map, chart); show the thing alone, then the face.
- Night skies: `rich: 1` (stars, Milky Way, moon); sunrise: `dawn: 1` with very little volumetric light (0.03), or everything turns milky.
- User: "Instanced foliage" and "Give the flower more better texture" came AFTER the first sheets: gardens need leafy bushes at every house (`bush` in `sets18.py`), dense grass and ivy from the start, and every petal its own painted texture with bumps (`atlas` in `bloom.js`: ridge, silk, velvet, crepe, pleat, fiber, leaf, blade).
- Dew drops: take the colour of the petal below, dark on the light's side, bright on the far side, one glint. White drops look like beads.
- `flower_test.py` writes one shared story file: never run two at the same time.

### Story 18 - video
- User: "make the flower shine a little to feel more magical" and "a little bit of grass around the flower": both are now automatic (`bloom.js` glints, `blo()` adds `turf`). First version was far too bright at night: petals must keep their texture.
- Blooms per scene: `blo(t, list)` shows them from t on, `clear(t)` ends them on the cut, regions.py hands each renderer only its own scenes. Without that every renderer held 40,000 flowers and the 4th one was killed for lack of memory: never start a test render beside three renderers.
- Giant flowers need the close build from far away (size counts in `bloomLOD`).
- Things carried on both hands hang on the TORSO (0, 0.68, -1.5) with both arms forward (rSx 1.35, a little inward), not on one hand: they floated. Look at every carried thing from the side.
- Two people carrying a sack: 3.7 / 3.45 studs from its middle, only the fists on its neck.
- R6 arms cannot reach their own face: to wipe eyes aim past the face (1.5 - 1.8, 5.1, -2.25).
- A script that waits with `pgrep -f name` finds itself: wait for a line in the log instead. Add big render files to .gitignore BEFORE the first mix.
- User: "Make Ren's shoe better, since he's a boy maybe a shark instead of a bunny." Ren's own things are boyish and cool (sharks, dinos, rockets), never cute-pink; visible shoes get sculpted, with a real sole (it is seen in every step).
- To know which shots an outfit change touches: render 4 tiny stills (216 x 384) per shot with the old and the new outfit and count the changed pixels (story 18: 11 of 36 shots).
- `shared/hair.json` is 93 MB now and GitHub refuses files over 100 MB: the next new hair style has to go into a second file.
