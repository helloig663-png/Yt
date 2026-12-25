---
name: roblox-shorts
description: Make Roblox "In This World" story shorts in the style of @Gneef and @ItsBaseplate with this repo's pipeline (story.json → three.js preview video + Roblox Studio .rbxmx). Use for any request to research the style, write a story or script, build a trial, voice it with ElevenLabs Adam, re-time, render or mix a short, or change looks, camera or captions.
---

# Roblox "In This World" shorts

Everything here was taught by the user or learned while working with them. Follow it unless they say otherwise.

## How the user wants to work

- **"Start vid" command:** when the user writes "start vid", follow the **in-this-story** skill
  (`.claude/skills/in-this-story/SKILL.md`): genre, then topics, script approval, cast, video, voiceover, mix, QA, thumbnail frame and delivery.
- **Length = the channels' average: about 2:36 (156 s)**, the mean of the 8 studied shorts
  (range 1:53–2:55). With Adam at 1.4× that's about 540 words. **Only make it longer or shorter when the user says so.**
  (The 15–30 s trials were for the first style check. Don't default to them any more.)
- **Keep viewers engaged the whole way** (see "Engagement" in the playbook): a hook in the first line, an open question
  every 20–30 s, payoffs that land, nothing slow.
- Copy the two channels' **style** as closely as possible (Roblox Studio feel, not Blender). The user
  wants the Roblox look, camera, captions, pacing and voice copied, **not** the channels' story ideas. Stories are original.
  Don't lecture about copying ideas; they never asked for that.
- When they give notes, change exactly that, re-render, and send the video with SendUserFile (display: render).
- Keep spend low: don't analyse more videos unless the user asks (8 are already studied, see
  `research/STUDY_8_SHORTS.md`). Say what a paid call costs (vidIQ or ElevenLabs credits) when you make it.
- Commit and push after each meaningful step, on the branch `claude/roblox-shorts-prototype-ztpptn`.

## Main character: Ren

Every video's MC is **Ren**, the classic noob (yellow head and arms, blue torso, green legs, bald, classic smile).
His spec is in `shared/characters.json` → `ren` (uses `bodyColors` and `shirt/pants: {"style": "none"}`). In Studio he
gets BodyColors Bright yellow / Bright blue / Br. yellowish green and no clothing. Picture: `shared/ren.jpg`.

## The style (researched, plus the user's reference screenshots)

- **Format:** 9:16, 1080×1920, 30 fps. Real shorts run 2:00–2:55 (Gneef) and 2:30–2:50 (Baseplate).
- **Title:** Gneef uses "In This World, …" / "Everyone …" / "You …" plus one emoji.
  Baseplate uses one to three words plus an emoji.
- **Story structure:** see the playbook below. Gneef ends cozy or comedic. Baseplate ends dark.
- **Cuts:** average shot 1.8–2.7 s (shortest 0.7–0.8 s on action and reactions, longest 4–5.5 s on big reveals),
  1–2 cuts per sentence, and every listed example gets its own shot. Mix tracking side and front shots, low angles on
  monsters, high wides for crowds and scale, tilt-ups from feet to face for reveals, close inserts of props
  (calendar, card, crank, chains) and camera shake on impacts.
- **Captions:** 1–2 words per pop, synced to the voice. White fill, thick black outline and shadow,
  bold sans (Source Sans 3 Black / SourceSansPro Heavy), about 84 px, at about 68% down the frame,
  no punctuation or emoji. **Key words in yellow** (names, numbers, the rule, punch words); cyan for cold, red for
  danger. A slight scale pop as each word enters.
- **Characters:** **R6 only**, with classic 2010–2018 catalog hair, hats and helmets, and classic shirts and pants
  (stripes, flannel, suits, pajamas, onesies like a dino suit). Classic 2D faces swap with every emotion: smile, :3,
  happy, laugh, sleeping, drool, sad with tear decal, open-mouth scream, shock, smug or angry.
- **World:** Studio materials (SmoothPlastic, WoodPlanks, Brick, Concrete, Cobblestone, Slate, Fabric, Glass, Ice, Snow,
  Sand). Future lighting, Atmosphere and fog, default skybox by day, navy starry sky at night, warm PointLights indoors,
  spotlights under streetlamps, Neon and bloom for glowing things. Sunny suburb by day (brick or siding gable houses,
  fences, crossings, trees). Many scenes are interiors: bedrooms, attics, classrooms, town square, shops, a factory.
- **Show the rules with props and signs** (SurfaceGui text): a curfew sign, "NOTICE: … BANNED", a calendar with the
  date circled, a rule stone with tallies, missing posters, a name card.
- **VFX:** ParticleEmitters (music notes, steam, sparkles, frost), Beams (glowing strings), Highlight outlines,
  scaling characters up or down, ice on freeze. Monsters are custom tall rigs; everything else stays stock Roblox.
- **Counter UI (Gneef):** a number badge per character, white normally, red when low or zero,
  green on the twist, with a pop SFX on every change.
- **Audio:** music by act: whimsical or ambient lore → tense pulse or ticking at the inciting event →
  strings or percussion in the climax → a sting at the twist → a light resolution (Gneef) or a hollow drone or horror sting (Baseplate).
  SFX on every key noun or verb (clock chime, snip, chain clink, ice crackle, CRUNCH, gasp, creak, counter pop).
  Character lines are voiced and pitch-shifted: deeper for adults and monsters, higher for kids.
- **Titles:** Gneef: "In This World, …" / "Everyone …" / "Never …" plus an emoji, lately also short ones
  ("Sun Vs. Moon 🌗"). Baseplate: one to three words plus an emoji ("Keep Walking 🚶").

## Story and pacing playbook (from 8 top shorts)

Full shorts: **520–690 words, 2:30–2:55**. Default target: **2:36 (156 s)**, the channels' average. With Adam at 1.4×
(about 3.4–3.5 words/s as heard) that's **about 540 words**. Change the length only when the user asks.

| Time | Beat | How they write it |
|---|---|---|
| 0:00–0:05 | **Hook** | Sentence 1 states the rule: "In this world/town, …". Sentence 2 gives the consequence: "And if you …, …". First frame shows the rule or the monster. |
| 0:05–0:22 | **World** | "You see, …" plus 4–6 one-line vignettes of daily life bent around the rule, each with one specific funny or creepy detail. State the rules plainly, numbered if there are several. |
| 0:22–0:35 | **Hero** | First person ("I"), shown through one quirk, skill or weakness, e.g. "And me? I've never won a game in my life." **No "My name is…" intro** (user rule). A best friend, and a parent or grandparent with a line that pays off later. |
| 0:35–0:55 | **Inciting** | "Then one day / Until one day / Then last Tuesday": a friend is taken, a number drops, a card arrives. |
| 0:55–1:35 | **Journey / reveal** | Escalate with specific numbers and times. Reveal the monster or antagonist in 3–4 sentences of concrete visual detail. |
| 1:35–2:15 | **Climax** | Short quoted dialogue. The low point, then the hero uses a rule from the first 20 s (or the rule turns on them). Countdown cuts. |
| 2:15–2:55 | **Twist + ending** | Pay off the setup line, then end on a short callback line, recontextualised. Gneef: cozy or comic ("Honestly, it's kind of cute"). Baseplate: chilling ("Hi Mom, I'm coming home. Open the gate."). |

Engagement (keep viewers to the end):
- **First 3 s:** the rule plus a stake, over the most striking image in the story. No intro, no title card.
- **Open loops:** raise a question early ("nobody has ever seen it up close", "nobody knows who's holding the other end")
  and answer it late. Always have at least one unanswered question running.
- **Re-hook every 20–30 s:** a new reveal, a loss, a number change, a "Then one day…", or a line like "And that's when I saw it."
- **No dead air:** cut on every idea, keep sentences short, and put an SFX or visual change on every beat. Cut any line that doesn't
  advance the rule, the hero or the twist.
- **Escalate:** each act raises the stakes (a friend → the hero → the whole town).
- **Satisfying payoff:** the twist uses something the viewer already saw, so it feels clever and fair.
- **Loopable ending:** the last line echoes the first, or leaves a chill, so viewers rewatch or comment.

Rules of thumb:
- **Every twist is planted in the first 20 s.** Write the ending first, then plant its rule and setup line early.
- Repeat one motif 3× or more (a catchphrase, a sound like CRUNCH, a counter, a running joke).
- Use specific names, numbers, times and places ("9:00", "912 people", "the night before our math test").
- One cut per idea: each vignette, each listed example and each countdown number gets its own shot.

## Pipeline gaps still to close (to match them fully)

- Captions: per-word colour (yellow, cyan, red) and a scale pop on entry. Engine and Director currently draw plain white.
- SurfaceGui signs and props for showing rules; ParticleEmitters, Beams and Highlights.
- More faces (sleeping, drool, scream, :3, angry) and anims (run, sit, sleep, fall, crawl, carry, hug, T-pose).
- Night lighting preset; interior maps (bedroom, classroom, town square, shop).
- Pitch-shifted character voices (ElevenLabs dialogue, or extra takes pitched in the mix).

## Making it look more Roblox (highest impact first)

1. **Final footage is recorded in Roblox Studio**, not the three.js preview. The preview only imitates
   Studio and is for checking framing and timing. The user opens `roblox/build/<id>.rbxmx`, presses Play
   then P, and screen-records with OBS or Roblox's recorder. Say this whenever a "final" short comes up.
2. **Real catalog avatars:** prefer `Config.OUTFITS` with a `userId` or catalog item IDs (hair, hats, faces,
   classic shirts/pants) over the homemade clothing PNGs. Ask the user for avatar IDs, or pick catalog items to fit the cast.
3. **Real Roblox animations:** use the R6 default animation IDs (walk, idle, wave, cheer, laugh) and add
   extra moves (run, jump, sit, fall, dance, hug) with Roblox emote/animation IDs so actors move like players.
4. **Roblox materials and lighting:** in `MapBuilder`, use Enum.Material (Brick, Concrete, Grass, Wood,
   Slate, SmoothPlastic) and `Lighting.Technology = Future` with the default Roblox sky. That's what these channels' maps look like.
5. **Maps built like real Roblox game maps:** one generator per setting (suburb exists; next ones could be
   a school, park, houses with interiors, night town). Each is reusable once built.

## Building blocks now in the kit (reuse them)

- **Maps:** `suburb`, and `dragon_town` (suburb + Whisper Woods with trail and well, a pool with a high dive, Ren's back door,
  sign texts). Generators are in `tools/gen_map_*.py`. Parts can carry `text` (signs → SurfaceGui).
- **Models** (`tools/gen_models.py` → `shared/models.json`): brick-built `dragon` (colors main/accent/belly, wing flap), scaled
  `egg`/`egg_bottom`/`egg_top`/`egg_stone` (colors main/accent/belly/pit), `backpack`, `flashlight` (spotlight + beam), `owl`, `dog`/`dog_sleep`,
  `letter`, `eyes` (glowing), `shoes`, `footprints`. Shapes: Block, Wedge, Cylinder, Ball (non-uniform = ellipsoid), Egg.
- **story.json `props`** plus actions `show/hide/place/move(to, yaw, pitch, roll, scale)/scale/attach(actor, bone
  rhand|lhand|back|chest|torso|head|root, offset, rot)/detach/wobble`; `hover` and `flap` on the prop.
- **Actors:** `h` (height) on place/walk, `ride`/`unride` (carry someone), poses carry, hold, point, sit, scared, shiver, lookdown,
  lookup, hug, crouch, arms_out, facepalm, nod, headshake, dust, yell, climb, jump (+ Roblox wave/cheer/laugh/pointlaugh). Running
  (speed > 9) leans and swings harder.
- **Lighting** `{a:'light', preset:'day'|'dusk'|'night', d}`: lamps and windows glow at night, plus a camera fill. **FX** `{a:'fx', kind:
  fire|shards|sparkle|smoke, at, dir, d, n}`. **SFX** names are in tools/synth_audio.py (crack, roar, fire, bark, howl, heartbeat,
  splash, cheer, ...).
- **Faces** (`preview/faces.js`): one style per character, 10 emotions. **Clothing** (`preview/clothing.js`): layered outfit details.

## Voice: ElevenLabs Adam at 1.4× speed and pitch

- Voice **Adam**, ID `pNInz6obpgDQGcFmaJgB`, the built-in voice now listed as "Adam – Dominant, Firm".
  Model `eleven_multilingual_v2` (the user has also used v4). In vidIQ it's the same ID.
- The channels' sound is Adam **sped up 1.4× with pitch raised together**: a resample, not a
  time-stretch. In CapCut that's Speed 1.4× with "keep pitch" off. In Audacity it's "Change Speed and Pitch" 1.4.
- Paste the narration as **one block with no blank lines**.
- **This cloud session cannot download generated audio:** `elevenlabsusercontent.com`,
  `assets.vidiq.com` and `api.elevenlabs.io` are blocked. The user declined every network change
  (YouTube hosts twice, the ElevenLabs file host once). **Do not ask again.** The working flow is:
  1. Give the user the script. They generate it in ElevenLabs (Adam) and **attach the normal-speed MP3 in chat**.
     Check its length first: a short upload means the text was cut off, so ask for a full take.
  2. Get word timings by generating the same text with `creative_generate_speech` (Vocie/ElevenLabs connector).
     Its status result includes `words` with start/end times. Save them to
     `stories/<id>/vo_<name>_words.json`, divide every time by 1.4, and save
     `vo_<name>_1.4x_words.json`. (Only the timings are needed, not the audio.)
  3. `python3 tools/retime_to_vo.py stories/<id>/story.json stories/<id>/vo_<name>_1.4x_words.json`
     warps shots, actions and SFX to the voice and sets exact one-word captions.
  4. Re-render (below), then `tools/mix_vo.sh <raw.mp3> renders/<id>.mp4 renders/<id>_voiced.mp4 1.4`
     speeds the voice up 1.4× with pitch, ducks the music under it and muxes.
- **Word timings without spending credits (used for story 04):** Hugging Face is blocked, so no speech model can be
  downloaded. Speed the MP3 to 1.4× (`ffmpeg -af asetrate=44100*1.4,aresample=44100`), then
  `python3 tools/align_words.py fast.mp3 stories/<id>/narration.txt stories/<id>/vo_adam_1.4x_words.json`.
  It aligns the script to the pauses in the voice. Print the phrase table and check every pause that isn't at punctuation.
  Words inside a phrase can be 0.1–0.2 s off, so tell the user.
- Adam at 1.4× speaks about **3.9 words/s**. Estimates at 3.45 words/s come out ~20% too long.

## Pipeline (repo layout)

- `stories/<id>/story.json`: actors (skin, faceStyle, face, hair, shirt/pants styles, num, start
  [x, z, yaw]), `shots` (t, d, ease, fov, from/to pos and look, optional shake), `actions` (walk, place,
  turn, anim, face, num with fx/color, prop, drop), `sfx`, `captionChunks` (with {y}/{r}/{g}) and `captions`.
- `stories/<id>/SCRIPT.md`: VO, shot list, captions note, title. Include a full-length outline for trials.
- `python3 tools/split_captions.py story.json` turns chunks into one-word captions (before you have VO timings).
- `python3 tools/synth_audio.py story.json` writes the placeholder music and SFX bed to `renders/<id>_audio.wav`.
- `node preview/render.mjs --story stories/<id>/story.json --stills 1.5,4.2,...` renders stills to check
  framing. Make a contact sheet with ffmpeg tile and look at it before the full render.
- `node preview/render.mjs --story ... --out renders/<id>_trial.mp4` does the full render, about
  10 min for 20 s. Run it in the background.
- `python3 tools/build_roblox.py stories/<id>/story.json` writes `roblox/build/<id>.rbxmx` for Studio
  (drag in, press Play, P to play). Upload the clothing and face PNGs and put their IDs in `Config.CLOTHING` / `FACE_IDS`.
  Put the voice in `Config.NARRATION_ID`.
- Map: `shared/maps/suburb.json` (from `tools/gen_map_suburb.py`). North sidewalk is at z≈-10.5 and
  south at z≈10.5. Actors face the camera at +z with yaw 180. Story 01 and 02 shot positions are good templates.
- Engine anims: see "Engine and pipeline features" below (preview/engine.js `ANIMS`).

## Engine and pipeline features (built during story 04, reuse them)

**Rendering**
- `node preview/render.mjs --story S --range a:b` renders frames [a,b) into `preview/.frames/<id>/` without wiping it.
  Run 4 ranges in parallel (4 cores; ~3.3 s/frame each, ~50 min for 2:05). Then `--out renders/<id>_render.mp4 --muxOnly 1`.
  After a small fix, re-render only the affected frame ranges (e.g. one shot, or the dialogue spans), then mux again.
- `tools/finish_short.sh <raw_vo.mp3> <render.mp4> <thumb.jpg> <out.mp4> 1.4 shared/bgm/<track>.mp3`: speed+pitch, mix
  (music ducked under the voice, about 15 dB below it), 1-frame thumbnail first, format check. It ends at ≈ −13.5 LUFS.
- Run `python3 tools/synth_audio.py story.json --no-music` when the user's music track goes in at the finish (`shared/bgm/`).
- **Music level:** about 14–16 dB under the voice during speech (mix_vo.sh: volume 0.5, sidechain threshold 0.08, ratio 2.5).
  Measure the ducked music alone in LUFS against the voice; don't trust the overall loudness.
- Particle fx kinds (action `fx`): fire, smoke, shards, sparkle, **splash** (water column + droplet crown + foam + ripple rings;
  put it at the water surface, `size` ≈ 1.6).

**QA tools (run them before every full render)**
- Stills of the **first, middle and last** frame of every shot (`--stills t1,t2,...`), tiled with ffmpeg `xstack`, numbered.
- `node tools/qa_overlaps.mjs story.json t0 t1 0.25` (4 in parallel) lists bodies passing through each other: characters
  whose turned 4×1.2 footprints overlap (arms included), and props whose box reaches into a character. Big dragons' boxes include the wingspan (false alarms).
- `node tools/qa_state.mjs story.json t1,t2` prints where every actor and visible prop is at each time.
- `python3 -c "import sys; sys.path.insert(0,'tools'); from cam_check import *; frame(name, pos, look, fov, {pts}); check(name, pos)"`:
  where points land in the 9:16 frame (|x|,|y| ≤ 1 = on screen) and how far a camera is from tree trunks and canopies.
- `tools/retime_to_vo.py` scales walk speeds and every action duration with the voice, and with a 3rd argument
  (the sped-up voice MP3) writes `voiceEnv` for lip sync. Re-run `build_story.py` and then `retime_to_vo.py` after every story edit.

**Characters**
- Poses (`ANIMS` in preview/engine.js): wave, cheer, laugh, pointlaugh, sad, shock, carry, hold (one arm, flashlight),
  **cradle** (egg held in both arms against the belly, egg scale 0.75 at chest offset [0, -0.25, -0.45]), **sit_hold**
  (sitting, hugging something; a carried child uses it so her arms stay inside the carrier's), point, sit, scared, shiver,
  lookdown, lookup, hug, crouch, arms_out, facepalm, nod, headshake, dust, yell, climb, jump.
- **Lip sync:** action `{a:'talk', actor, t, d}` over every quoted line, with the speaker. Inside it the mouth follows
  `story.voiceEnv` (0 closed … 3 wide, from the voice's loudness per frame). Eyes and brows keep the emotion.
  The narrator (Ren's inner voice) doesn't move his mouth. `build_story.py` finds quotes in the narration and pairs them with `SPEAKERS`.
- Carrying someone: `ride` + carrier `carry`. The carrier drops what's in his hands (both arms carry).
- Jumps: `{a:'walk', actor, to, speed, h, arc}`. With `arc` the height follows a parabola (4·arc·u·(1−u) on top of the
  straight line): leave from the edge (e.g. the dive board tip) so the jumper clears it.
- Characters are **4 studs wide with arms** (1.2 deep). Side by side they need ≥ 4.5 studs between centres. For a 9:16
  two-shot that holds both, stagger them in depth (one a step in front, ~2.5 studs nearer the camera) instead of squeezing them sideways.

**3D layered clothing (standard from story 06)**: outfits are real parts, not just PNG templates. `tools/layers.py`
(coat, vest, sleeves, skirt, apron, lapels, flat_collar, tie, bowtie, buttons, neckerchief, necklace, watch_chain, chest_pocket,
strap_bag, fanny_pack, sleeve_stripes, zip_edges, heart, star_pin, pocket_square, leg_cuffs, ring, and 3D mustaches
walrus/handlebar/pencil) → `spec.layers` [{on: torso|rarm|larm|rleg|lleg|head|hips, shape, size, pos, rot, c|fabric}].
Keep the PNG shirt/pants as the plain base underneath. Write each story's cast as `stories/<id>/cast.py`.
Hair pieces can be `cyl` (top hats, chef hats) and `noShadow` (visor brims).

**Props and models** (`tools/gen_models.py` → `shared/models.json`)
- Dragons: chunky brick-built `dragon` and `dragon_laugh` (^ ^ eyes, jaw open, tongue, tears). Swap the model for a laughing beat
  and add prop action `laugh` {d, amp, bounce, freq} (rocks back nose-up and bounces).
- Eggs: `egg` (scaled dragon egg), crack stages `egg_c1` (one zigzag crack on the -Z side) and `egg_c2` (cracks round the
  break line, glowing light, chipped holes), then `egg_bottom` + `egg_top`. `hatch()` in stories/04_dragon_egg/build_story.py
  runs the whole sequence. In a backpack, attach the cracked eggs with yaw 180 so the crack faces out.
- `backpack`: red school bag, open top (the egg peeks out), pocket, bottle, straps visible from the front.
- Prop actions: place, move (pos/yaw/pitch/roll/scale), attach/detach (bones torso, back, chest, rhand, lhand, head, root), show/hide,
  wobble, scale, laugh. Props can have `hover`, `flap` (wings) and `light` (spotlight; keep it ≤ 80 near characters or it bleaches them).

**Maps and light**
- `shared/maps/dragon_town.json` (`tools/gen_map_dragon_town.py`): suburb + Whisper Woods (dark, dead trees, mist, glowing
  mushrooms, eyes, TURN BACK sign, mossy well), town pool with a high dive. Its docstring lists the key coordinates.
- Light presets (action `light`): day, dusk, night, **woods** (thick cold fog 6–62 studs, desaturated, heavy vignette).
  `story.mist` adds drifting ground-mist sprites. A camera fill light scales with distance² so faces read at night.
- Signs: part field `text` {text, color, bg, face}. The text follows the part's rotation; face `Front` = the part's -Z.

## Added in story 06 (reuse them)

- **Place generators:** `tools/gen_map_memory.py` builds a whole town (street shop, interiors at X0=420/560/700/840) from the suburb.
  Its docstring lists coordinates. Static glowing jars (`jar()`), `cushion()`, `room()`, `front_wall()` with holes, `chair()`.
- **Hinged doors + bell:** prop `shop_door` (limb `door` rot [0, deg, 0] about the hinge, outer door opens outward), `door(t, 'door_in'|'door_out')`
  in build_story.py, `bell(t)` swings the `door_bell` prop and plays `shopbell` (synth_audio.py).
- **Memory light:** fx kind `stream` {at, to, arc, d, n, color} = a ribbon of light between two points (head to jar); prop `glow`
  {color, i, r, halo, y} adds a point light and a halo sprite; glass props no longer write depth (they used to hide what's inside).
  Jar models fill in stages: `jar_empty` -> `jar_fill1` -> `jar_fill2` -> `jar_gold`.
- **Poses added:** handhead, tap (cane), smash (both arms up then slam), limp, slide, uncork, shove. `arms:true` layers any pose on a sit.
  `spec.armSpread` rests the arms a little out from skirts and coats.
- **Faces added:** `cry` (squeezed eyes, tear streams, sob mouth), `mia`, `gus`, `vale` (never smiles: `noSmile`), `baker`.
  Tears (`fx tears`) now start under the eyes on the face and run down the cheeks before dripping.
- **3D layered clothing and mustaches:** `tools/layers.py` + `spec.layers` (engine and Studio). Hair pieces can be `cyl` and `noShadow`.
  Add `depth` to coats worn over a waistcoat.
- **Overlap scanner** now covers interior sets (it skips only actors parked at z 600). Run it in 4 parallel parts.
- `tools/finish_short.sh <vo> <render> <thumb> <out> <speed> <bgm> [bgm_volume]`; music volume 0.6 with the "Numbers" track put
  it about 15 dB under the voice. SFX are ducked gently (threshold 0.05, ratio 3) so bells and shatters are audible over the narration.

## Channel art (Ren_story)

- `python3 stories/channel/build_branding.py` writes `banner.json` (2560x1440) and `avatar.json` (800x800) scenes
  (`story.frame` sets the render size). Render each with `--stills 0.5`, then
  `node tools/compose_branding.mjs <banner.jpg> <avatar.jpg> branding [name] [tagline]` adds the name in Fredoka One
  ("Ren" yellow, "_story" white, thick navy outline) and the profile ring. Output: `branding/`.
- Banner rules: everything important inside the centre **1546x423** (what phones show); check a crop of it.
  Ren with his arm up is ~6.7 studs: at 60 px/stud he fills the strip. Keep the camera clear of lamp posts.
- Profile: Ren's face against open sky (pool deck), the tiny dragon on his shoulder, a yellow/blue ring for the circle crop. No text.
- TikTok and Instagram use the same picture at 1080x1080 (`avatar_1080.json`, then
  `node tools/compose_branding.mjs --avatar <render.jpg> 1080 branding/profile_<platform>_1080x1080.png`). Both crop to a circle.

## Research tools that work here

- **vidIQ connector:** `vidiq_channel_videos` (5 credits) lists shorts and stats.
  `vidiq_watch_shortform_content` (10 credits) gives a scene-by-scene analysis of one short
  (camera, captions, rigs, audio, beats). Poll it with `vidiq_job_poll`.
- **ElevenLabs connector (Vocie):** `creative_list_voices`, `creative_generate_speech` (returns word timings).
- YouTube itself is blocked. Don't try proxies or mirrors.

## Added in story 12 (reuse them)
- **Instanced foliage** (`preview/foliage.js`, `map.foliage`): blossom crowns, grass, bouquets, fallen leaves. **Pastry shapes** `Swirl`, `Frost`, `Glaze`, `Berry`/`Seeds`, `Helix` + materials
  `Cream`, `Ganache`, `Berry`, `Wax`: the cakes, cupcake and candles are in `stories/12_birthday_song/bday_models.py`.
- **Quiet windows** (curtains that open and close), a **rattling window** (`par_window` + `rattle()` in `build_story.py`), a `grow` action (a character ages on screen), light presets `sunset`, `hushnight`, `memoryin`.
- **Fast checks and fixes:** `scan.sh` (flicker, ~80 s), `stills.sh out.jpg t1,t2` (quick stills), `finish.sh S01 S02 ...` (re-render only these shots, then mix and thumbnail). Copy them to the next story.

## Before calling a short done

- Check stills for blocked faces: walkers crossing the frame, backs to camera, props covering faces.
- Captions must change exactly on the words, and a caption shouldn't hang into the next shot.
- Counters must be readable in every shot that is about the number.
- Send the MP4, list known issues honestly, and ask for notes.

## THE LOOK KIT: use it in every new video (user: "save everything, like instanced foliage etc")
`tools/look_kit.py` builds any new map with ALL the look upgrades on: `K = Kit('my_town')`, then `K.tree / pine / hedge / flowers / fountain / pool / window / pane / lamp / torch / dust / emit`,
your own houses and rooms with `K.add(...)`, `K.grass(area)` LAST, `K.save()` (instanced foliage, noise displacement on stone, PBR + shadow mapping, particles, emissive light, glass transmission, water shader).
On the story side `L = story_looks(act, fx)` gives `L.grade`, `L.ps` (particles) and `L.flashback`. Picture of it all: `look_kit.jpg` in this folder (day, night, flashback, through glass);
`python3 tools/look_kit.py` rebuilds that demo. An OLD map gets the same look by adding `displace: 0.2, chunk: 70, pbr: true, particles, foliage` to its json (see the end of `gen_map_academy.py`).
Costs: about 3 renderers at once on this machine, 70 frames a minute for a fresh render. Water and glass seen through another glass pane disappear: don't film them through a window.

## Look features added for Series 117 Part 3 (user rules: these too are in EVERY new video)
- **Volumetric light** (`preview/volumetric.js`, on when the map or `look` says `volumetric`): real beams through windows, doors and trees (the sun's shadow map) and a glow round lamps. Strength per light preset in `VOLS`
  (engine.js): thin outdoors, strong indoors; `{a:'vol', t, d, k}` turns it up or down in a scene. Too strong = milky picture.
- **Real grass** (`foliage` kind `meadow`, made by `K.grass(area, density, h, y, color, wild, round_, clear, soil)`): tufts, long blades, seed heads, clover, wild flowers, wind. Never a plain green plate, not on sheets either
  (`tools/turnaround.py` photographs everything in a studio meadow).
- **Fractal trees** (`preview/trees.js`, `K.tree(x, z, s, 'green' | 'blossom' | 'autumn' | 'dead' | 'grim')`), **alpha-masked cards** for leaves, twigs, moss, ferns, ivy, cobwebs (`K.ivy`, `K.ferns`), **displacement mapping** of
  masonry and ground (part `dmap` + `dstep`; `shape: 'Terrain'` via `K.terrain`).
- **Particles everywhere** (user: "also add some particle system"): on top of the older types: `ash`, `cinders`, `spores`, `wisp` (ghost lights), `papers`, `splinters` (burst), `flame`, `wraith` (mist under a floating character).
  `field: [x, y, z]` + `area` = an endless cloud round the camera (ash, snow, dust): use it whenever the AIR should be full of something, a box far away is hardly seen. `when: 'red' | 'night' | 'day'` = only in that light.
- **A page, letter, photo or map that burns** (`preview/burn.js`): part `text: {image, burn: {dir, seed}}`, story `{a:'burn', prop, t, d, to: 1}`; it browns, chars, curls and glows along a ragged line and lights what is round it;
  `at: {burn: prop}` lets `flame`, `embers`, `smoke`, `ash` rise exactly from that line. Film it at night (preset `agofire`, grade `longfire`): in sunlight fire looks pale.
- **Red storm sky** with **meteors** that burn out high up and never land (`preview/meteors.js`, `{a:'meteors', t, d, k}`), presets `redsky`, `redback`, `redhall`, `redpass`, `redgreat`, `redwood`; `office`, `officeblast` (light through an
  exploding door), `agonight`, `agofire`, `forestnight`. Grades `crimson`, `longago`, `longfire`.
- Characters without legs: actor `legless`, `float: {h, amp, f}`, `mist: [...]`. Sliding limbs `{a:'limb', limb, pos}` (bolts, drawers). `{a:'eyes', t, on}`: blinking eyes in the dark.
- Sculpting (`tools/sdf_sculpt.py`) for anything organic; two mesh files: `shared/sculpt.json` (characters), `shared/sculpt_sets.json` (places and props), GitHub refuses files over 100 MB and warns from 50.
- **Fast looks:** `tools/look_at.py out.jpg spec.json --map <map>` (many cameras in one render, 10-15 s). **Quick maps** (one place each, `sets.py <names>`) while building, the full map only at the end.
- **Places sheet** = every place with its scene in it (people, light, effects), one generator (`stories/14_series117_part3/places.py`), three renderers at once.

## Look features added for Series 117 Part 2 (the details; `look_kit.py` switches them on)
- `foliage` (preview/foliage.js): crowns of leaves / blossom / `needle` (pines), grass, bouquets of real flowers, fallen petals.
- `displace: 0.2`: noise displacement on Cobblestone / Slate blocks and towers (`flat: true` on a part = leave it alone).
- `pbr: true`: normal, roughness and occlusion maps for every material, metal that reflects the sky, sun shadow map + two lamp shadow maps, a depth pass. `look.pbr` does it for a sheet.
- `chunk: 70`: one mesh per square, so sets out of view cost nothing.
- `particles: [{type, at, ...}]` and story action `{a:'fx', kind:'ps', type, t, d, at}`: types in preview/particles.js (dust, embers, smoke, fog, motes, enigma, hush, memory, sparks, confetti ...).
- Emissive lighting: `look.emissive` (neon, marks, flames and `glow` text bloom and light what is round them); a part or actor layer with `emit` carries a light.
- Colour grading per scene: action `{a:'grade', name, d}`: academy, golden, recap (faded memory), arcane, tense, violet, erased (grey, only violet keeps its colour), lonely, ember; `'auto'` = the preset's own grade.
- **Flashbacks / "in the last episode"** (user asked for it, Series 117 Part 2): `{a:'flashback', t, on:true}` ... `{a:'flashback', t, on:false}` on the cuts plus `{a:'grade', name:'recap'}`; helper `flashback(t, on)` in `stories/13_series117_part2/build_story.py` also adds the `flashback` sound. Sepia with only violet still in colour, soft glow, blurred cream-mist edges, warm light leak, film grain; the picture ripples and washes to white across each cut. Captions stay sharp. Anything that shows the PAST gets it, the present never does.
- Glass bends what is behind it (`Glass` parts, `glass: true` on an actor layer); materials `Water` / `WaterFall` with `water: {c, ring, rim}` for pools and fountains (`preview/water.js`).
- Part shapes `Ribbon` (cloth strips), `Torus`, `Extrude`, `Lathe`; `text.bend` (curved book pages), `text.res` (sharper pictures).
