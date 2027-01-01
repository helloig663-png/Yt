---
name: in-this-story
description: In this story. The user's "start vid" workflow for making a Roblox "In this world" YouTube Short, from genre and topic through script, cast, video, voiceover, mix, frame-by-frame QA, thumbnail frame and delivery. Run it whenever the user writes "start vid" (any capitalisation) or asks to make a new Roblox story video.
---

# In this story: the "start vid" workflow for Roblox "In this world" Shorts

The user writes **"start vid"**. Then work through the steps below **in order**, one at a time, waiting for the
user wherever it says so. Use `.claude/skills/roblox-shorts/SKILL.md` for all style, story, pacing, pipeline and
tool details. Before starting, read `LESSONS.md` in this folder and apply it.

**When you talk to the user, don't announce step numbers.** Just ask plainly, e.g. "Choose genre:".

## The steps

1. **Genre.** Say "Choose genre:" and list:
   1. Warm magical story: a magical rule in a cosy everyday place, a lonely or misjudged person, a kind secret, a twist that makes you tear up (stories 16 and 17 are the models).
      Replaced Horror (user, Jan 2027): warm stories do well, the horror one flopped. Horror is no longer listed; make one only if the user asks for it.
   2. Imagination / fantasy
   3. Weird world / strange rules
   4. Series 117 — the user's multi-part series (Part 1, 2, 3 …). Each part continues the last and ends on a
      cliffhanger that sets up the next part (overrides rule 9). Read `stories/series117/SERIES.md` first (story so far,
      recurring cast, the Enigmata path design and its mark) and keep every recurring design exactly the same across parts.

   Wait for their pick.

2. **Topics.** List 6 options in that genre:
   - **1–5:** original, interesting ideas, each with a title and a short summary (1–2 sentences: the rule
     plus a hook, without giving away the twist). Titles start "In This World, …" plus one emoji.
   - **6: My idea.** The user gives their own.

   Wait for their pick.

3. **Script.**
   - If they picked 1–5, write the script.
   - If they picked "My idea", **ask first** whether you should write the script from their idea or they'll give
     their own script. If they give one, use it as written (only suggest fixes).
   - Then present the script, **wait for approval**, and edit only what they ask until they approve.
   - Once it's approved, **lay out the cast**: every named or speaking character with name, role, and look
     (skin colour, face style, hair or hat, shirt and pants style and colours, accessories). Background NPCs aren't
     listed but must stay consistent too. Save it in `stories/<id>/CAST.md`.
   - **Send a picture of the characters**: render a lineup still (`stories/<id>/cast.json`, the cast standing side by side
     on the north sidewalk facing the camera) and send `cast.jpg`.
   - Present the script only, with no "how it's built" or structure notes.
   - Every character must look distinct: a **different hairstyle** and a **different face style** each, and **natural skin
     tones for everyone except Ren**. "Generic" hair (a plain bun or horseshoe) gets rejected: give each a silhouette plus a
     prop (visor, curlers and headscarf, top hat, chef hat). **Outfits are 3D layered clothing** (`tools/layers.py`, one
     `stories/<id>/cast.py` per story), not painted on the template, and mustaches are 3D too. Stacked garments must sit one
     cloth-thickness apart (`depth`), or they flicker through each other. Send the character sheet (one labelled full-body tile per character) **and** the face
     chart (every character × smile/happy/laugh/neutral/sad/shock/scared/angry/smug/sleep).

4. **Generate the video** (story.json, map, shots, actions, SFX, render, Studio file). Don't send it yet.
   Tell the user right away if anything goes wrong.
   - Keep the story as a generator (`stories/<id>/build_story.py`) so every fix is a one-line edit.
   - **The full look, every video (user rule):** build the map with `tools/look_kit.py` (instanced foliage for grass, flowers and trees; noise displacement for stone; PBR materials and
     shadow mapping; particle system; emissive lighting; glass transmission for any glass; water shader for any water; volumetric light; real meadow grass; fractal trees; alpha-masked leaves; displacement mapping), give every scene a colour grade, and use the flashback look for
     every scene that shows the past or the last episode. The user should never have to ask for these again.
   - Every new model or prop gets a turnaround still (front, side, back, 3/4) and a sheet the user sees (cast, faces,
     props, places). Fix the model before it goes in the video. Plain boxes get rejected.
   - Hold props realistically (`cradle` for an egg, `sit_hold` for a carried child), break things in stages (crack →
     cracks + glow → breaks), and give creatures a face for every beat (a laughing dragon gets a laughing face).
   - Read every script line literally: "Mia's dragon laughed" shows the dragon laughing, not Mia.
   - Every quoted line gets a `talk` span for its speaker (lip sync). **User rule: when a character speaks, the face must move with the words** (mouth follows the voice, head nods); check it in QA.
   - Keep a `make.sh` (map generator + build + retime) so every edit is re-timed. Poses must end where the actor is moved to
     a new place (the generator trims any anim at the next `place`), or he "sits on air" in the next scene.
   - **Continuity:** each character keeps their mark for a whole scene (Ren stays at the counter; he turns to look at whoever
     enters, he never teleports). If a line says someone points at X, they turn to X and point. Only `place` on a scene change.
   - Doors really open on their hinges (`shop_door`, `door(t)` helper) and the bell above them rings with a loud `shopbell`.
   - Anything glowing needs a halo (the engine has no bloom) and glass must not hide it; any price tag / sign faces the camera.

5. **Ask for the voiceover:** "Send the voiceover." Give the narration as **one block with no blank lines, no double spaces, no line breaks and NO space after . , ? ! or a quote (user rule: every blank costs credits; `tools/voice_script.py` does it), in ONE code box so it is ready to copy** for
   ElevenLabs Adam (`pNInz6obpgDQGcFmaJgB`). The user only provides the voice; you add every SFX and the music.

5b. **Check the voiceover against the script before anything else (user rule).** As soon as the user sends the voice,
   transcribe it (`pip install pocketsphinx` works here: its English model ships inside the wheel; see `tools/vo_check.py`)
   and match it word by word to the script. If anything is **missing, cut off, added or different**, tell the user right
   away and ask for a fixed take. **Never squeeze the script into a shorter recording.** (Story 07: the first take stopped
   70 words early; the old aligner spread all 584 words over it and the video ran up to 18 s ahead of the voice.)

5c. **Every character who speaks gets an own voice (user wish, story 16).** Adam stays the narrator and Ren. `stories/16_feelings_soup/voices.py` cuts the characters' lines into the sped-up voice and aligns the words again;
   use `vo_cast.wav` for the lip sync and the mix (finish at speed 1). A new ElevenLabs voice spends the user's credits: tell them which connected account and how many credits, and wait for their yes. Without it: Adam pitched
   down / up locally (free).

6. **Speed it up 1.3×–1.4× with the pitch raised** (chipmunk style: speed and pitch together, using a resample, not a
   time-stretch). Pick the rate that best fits the pacing.

7. **Mix voice and video.** Get word timings (`tools/align_words.py` on the sped-up voice if no speech model is
   reachable), re-time everything to them with the voice envelope for lip sync
   (`tools/retime_to_vo.py story.json words.json voice_fast.mp3`), run the QA in step 8 on stills, then do the full
   render in 4 parallel `--range` parts and finish with
   `tools/finish_short.sh <raw.mp3> <render.mp4> <thumb.jpg> <out.mp4> 1.4 shared/bgm/<track>.mp3`.
   Adjust anything that needs it. If a change would alter the story or the look, tell the user and ask.
   Give the user a time estimate up front (render ≈ 50 min for 2:05) and progress updates while it runs.

8. **Double-check frame by frame before sending.** At minimum:
   - Look at contact sheets of **every shot**: its first, middle and last frame, plus every caption change.
   - Check for: limbs or bodies **clipping** through walls, props, floors or each other; characters
     **overlapping**; faces blocked by walkers or props; backs to camera on emotional lines.
     Run `tools/qa_overlaps.mjs` over the whole story first. The user noticed "a lot of overlapping stuff" that stills missed.
   - Check the subject of every line is actually in frame (the 9:16 frame is narrow; use `tools/cam_check.py`),
     that no camera is inside a house, prop, tree or character, and that a carried or held thing doesn't hide the hero.
   - Check that speakers' mouths move on their lines.
   - For every shot with motion (pushes, walks, jumps), look at 5–10 frames across it, not only first/middle/last.
   - Check **subtitles**: every word matches the voice exactly, appears when it's said, has no typos, and doesn't
     hang into the next shot or sit over a face.
   - Check that the voiceover starts at the right time, isn't cut off at the end, and that music and SFX never drown it out.
   - Check that the **music can be heard**: measure the ducked music's LUFS against the voice (target 14–16 dB under).
   - Check that every effect the script implies is there and readable (splashes, fire, cracks, sparkles).
   - Check that characters look the same in every shot (cast sheet), that faces change with the emotion, and that
     the camera moves (push-ins, pull-outs, orbits, snap zooms) rather than sitting still.
   - Check the format: **1080×1920, 9:16, 30 fps, H.264 + AAC, under 3:00**.
   - **Clocks and counters show the right value** (3:00 really reads 3:00, 4:59, $37 adds up on the table) and the whole clock is in frame.
   - **Nothing floats**: every prop rests on a surface or is held by a hand that is still posed to hold it. Check jars on
     shelves and counters, and held items after a pose change.
   - Check stacked clothing for coplanar layers and arms through coats, desks and counters (`tools/qa_overlaps.mjs` only
     sees bodies and props; look at close-ups of every outfit too).
   - After the first full render the user sends timestamped notes. Render a still at **every** timestamp first, so you fix what
     they saw, then fix, re-render stills, scan overlaps again and re-render only the frames that changed (`--range`).

   - **No overlapping, ever (user rule).** Run `tools/qa_overlaps.mjs` over the WHOLE story (step 0.25 s) after every
     re-time or staging change, plus a 1 frame/s sheet of the finished video, and fix every real hit before sending.
     Also check what the eye reads as overlapping: queues seen at a steep angle, a head poking into a close-up, a
     character walking through a narrow space (stairs) someone else stands in.
   - **No Z-fighting, ever (user rule).** After the first video and before EVERY delivery run
     `node tools/qa_zfight.mjs stories/<id>/story.json 2` (map + props in pose + clothing layers, every shot) and get it to
     `z-fighting pairs: 0`. Map and model generators call `tools/zfight_fix.py` (pushes the smaller of two flush faces out
     0.012); poses, attachments and placements are fixed in the story (feet on treads, not in them; attached props a hair
     off the hand; decals a hair off the door).
   - **Hands never go through anything (user rule).** `qa.py hands` (tools/qa_hands.mjs, 18 s) on every story: arms, hands and heads against people, props and the map. Use `carry()`, `stir()`, `spoon()`,
     `arm()`, `seat()` of `stories/16_feelings_soup/stage.py` instead of guessed poses. No T-pose arms.
   - **Tears run down from the eyes**, never up over the head. No rain indoors. Work (cooking, chopping, stirring) must really look like that work; a thing that is knocked over is seen lying, is touched, tips, falls, bounces.
   Fix everything found, then check again.

8b. **Opening punch-in (user rule, every video):** the channels' Shorts all open on the same hit - the first ~0.33 s after the
   thumbnail frame start zoomed in (~x2) and tilted (~-24 deg) with motion blur and snap straight onto the first word.
   `tools/finish_short.sh` adds it by default (PUNCH=0 turns it off). Big monster moments (bursting in, roars, slams) get a
   screen shake too (`camkick` actions: a small rumble before, a big one on the hit/roar).

9. **Thumbnail frame.** Pick the most striking frame in the video (usually the monster, the reveal or the hook)
   and put it as **the first frame only** (1 frame, 1/30 s) at the very start, so it can be chosen as the Shorts
   thumbnail. The voice and captions start right after it. Render candidates **without captions** and pick the one that
   shows the hook (story 06: the glowing jar with its price tag).
   **Never spoil the story (user rule):** the thumbnail shows the QUESTION, not the answer. No twist, no ending, no face or effect that only makes sense after the twist. Test: could a new viewer
   guess the twist from it? Then pick another. One big face with a feeling + the mysterious thing glowing + whoever threatens the hero behind works (Series 117 Part 2: the glowing bandaged hand).
   Stage it on its own (`stories/13_series117_part2/thumb.py`), look at it 200 px wide too, and check that nothing in the background sits on a head. To change only the thumbnail of a finished
   video: `tools/swap_thumb.sh <video> <thumb.jpg> <out>` (15 s, the rest is copied bit for bit).

10. **Send the video** (SendUserFile, display: render) and ask if anything should be corrected or changed.
    Then commit and push.

**After every session, add what went wrong, what the user changed and what worked to `LESSONS.md`.**
Fold anything general into the skills, then commit.

## Rules (always)

1. Don't announce steps. Just ask ("Choose genre:", "Choose a topic:", "Approve the script?", "Send the voiceover.").
2. It's for **YouTube Shorts**: 1080×1920 vertical, 9:16, 30 fps, under 3 minutes. Default length is the channels'
   average, **about 2:36**. Only make it longer or shorter if the user says so.
3. Every story needs a **plot twist** and must be interesting all the way through (engagement rules in roblox-shorts).
4. **Every video starts with "In this world, …"** plus the topic, as the first spoken line and first captions.
5. If anything goes wrong while making the video, **tell the user**.
6. Ideas must be **original**: copy the channels' style, never their stories.
7. **As Roblox as possible:** R6, classic catalog look, classic faces, Studio materials, Future lighting, signs and props.
8. **The main character is always Ren**, the classic Roblox noob: yellow head and arms, blue torso, green legs,
   bald, classic smile face (changes with emotion), no shirt or pants. Copy his spec exactly from `shared/characters.json`
   (`ren`). Picture: `shared/ren.jpg`. Story-specific details (writing on his wrist, a prop) are added on top
   without changing his look. Ren is the narrator and hero (first person, "I"). **Never write a "My name is…" / "Hi, my name is…" intro.** Introduce him through what he does or his quirk instead.
   Choose the other characters yourself, following the learned style, unless the user asks for specific ones.
9. **Only some** videos end on a mystery that makes the audience want a part 2. Most end fully resolved.
10. Learn from every session (`LESSONS.md`) and improve.
11. **You add all SFX and the genre's BGM.** The user only gives the voice. BGM files are in `shared/bgm/` (see its README):
    Warm magical story and Fantasy → `fantasy_7_weeks_3_days.mp3`, Horror → `horror_numbers.mp3`, Weird world → `horror_numbers.mp3` (Numbers, same as horror), My idea → pick
    whichever fits. Mix with `tools/finish_short.sh <vo> <render> <thumb> <out> <speed> shared/bgm/<file>`: looped to length, about
    18% volume, ducked under the voice, fading in and out. Render with `"bgm": "youtube"` / `--no-music` so the synth music doesn't
    clash. If the genre's file is missing, ask the user to attach it. As a fallback, export voice + SFX only and tell them
    to add the track in the YouTube app at about 10–20% volume.
12. **Characters stay consistent** in every shot: same face style, hair, clothes, colours. Background NPCs too.
13. **Lay out all characters** after the script is approved (`CAST.md`). Background NPCs don't need listing.
14. **Subtitles must be correct**: exact words, exact timing.
15. **The voiceover must be placed correctly**: synced to the actions and cuts, not cut off, not buried.
16. **Expressive characters:** faces change with every emotion (happy, laugh, sad, shock, scared, angry, sleeping), with
    matching animations (cheer, point, recoil, slump, run).
17. **Camera:** always moving. Use push-ins and pull-outs, snap zooms on reactions, orbits, tracking, tilt-ups for
    reveals, low angles on threats, high wides for scale, and shake on impacts.
