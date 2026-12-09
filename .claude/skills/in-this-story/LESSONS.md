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
