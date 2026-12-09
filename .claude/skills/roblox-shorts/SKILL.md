---
name: roblox-shorts
description: Make Roblox "In This World" story shorts in the style of @Gneef and @ItsBaseplate with this repo's pipeline (story.json → three.js preview video + Roblox Studio .rbxmx). Use for any request to research the style, write a story or script, build a trial, voice it with ElevenLabs Adam, re-time, render or mix a short, or change looks, camera or captions.
---

# Roblox "In This World" shorts

Everything here was taught by the user or learned while working with them. Follow it unless they say otherwise.

## How the user wants to work

- **Trial first.** The first version of any new story is a 15–30 s trial for notes on animations, models,
  map, camera and captions. Build the full ~2 min short only once they ask for it.
- Copy the two channels' **style** as closely as possible (Roblox Studio feel, not Blender). The user
  wants the Roblox look, camera, captions, pacing and voice copied, **not** the channels' story ideas. Stories are original.
  Don't lecture about copying ideas; they never asked for that.
- When they give notes, change exactly that, re-render, and send the video with SendUserFile (display: render).
- Keep spend low: don't analyse many videos ("no need watch all"). One short per channel was enough.
  Say what a paid call costs (vidIQ or ElevenLabs credits) when you make it.
- Commit and push after each meaningful step, on the branch `claude/roblox-shorts-prototype-ztpptn`.

## The style (researched, plus the user's reference screenshots)

- **Format:** 9:16, 1080×1920, 30 fps. Real shorts run 2:00–2:55 (Gneef) and 2:30–2:50 (Baseplate).
- **Title:** Gneef uses "In This World, …" / "Everyone …" / "You …" plus one emoji.
  Baseplate uses one to three words plus an emoji.
- **Story structure:** hook that states the world's rule (first 3–12 s) → how people live with it →
  a flawed hero who breaks or lacks it → crisis → sacrifice or choice → twist on the rule →
  town-wide gag ending (Gneef). Baseplate ends dark: false win → twist → ending.
- **Cuts:** a new shot every 0.8–2.5 s. Mix medium close-ups (faces plus counters), wides for scale,
  low or tilted angles in action, snap-ins on reactions, and slow push-ins, orbits or tracking.
- **Captions:** one word at a time, synced to the voice. White fill, thick black outline and shadow,
  bold sans (Source Sans 3 Black / SourceSansPro Heavy), about 84 px, at about 68% down the frame,
  no punctuation.
- **Characters:** classic R6 blocky rigs, classic 2D faces that swap with the emotion (smile, happy,
  laugh, sad with tear, shock, neutral), and 2D classic shirt/pants templates (585×559). Hair and
  hats are rounded mesh-style.
- **World:** sunny, saturated suburb. Brick or siding gable houses with shingle roofs, picket fences,
  zebra crossings, trees, cumulus sky, warm grade with light bloom. Baseplate also uses sunset turning to night.
- **Counter UI (Gneef):** a number badge per character, white normally, red when low or zero,
  green on the twist, with a pop SFX on every change.
- **Audio:** fast narrator, light music that turns tense, SFX on every counter change, cut and gag.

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
- Engine anims: wave, cheer, laugh, pointlaugh, sad, shock (preview/engine.js `ANIMS`, mirrored in Roblox).

## Research tools that work here

- **vidIQ connector:** `vidiq_channel_videos` (5 credits) lists shorts and stats.
  `vidiq_watch_shortform_content` (10 credits) gives a scene-by-scene analysis of one short
  (camera, captions, rigs, audio, beats). Poll it with `vidiq_job_poll`.
- **ElevenLabs connector (Vocie):** `creative_list_voices`, `creative_generate_speech` (returns word timings).
- YouTube itself is blocked. Don't try proxies or mirrors.

## Before calling a short done

- Check stills for blocked faces: walkers crossing the frame, backs to camera, props covering faces.
- Captions must change exactly on the words, and a caption shouldn't hang into the next shot.
- Counters must be readable in every shot that is about the number.
- Send the MP4, list known issues honestly, and ask for notes.
