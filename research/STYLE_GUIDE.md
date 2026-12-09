# "In This World" Roblox shorts: style research

Target channels: **@Gneef** and **@ItsBaseplate** (YouTube Shorts).

## What I could and couldn't check

YouTube itself (and the sites that mirror it) is blocked from the cloud machine this was built on, so
**I could not watch any of the videos frame by frame.** Everything below comes from web search results
(titles, view counts, descriptions, compilation credits, guides that break the format down) plus my
own knowledge of the format. Anything not confirmed by a source is marked *(inferred)*.

**Please treat this as v1 and correct me.** The fastest fix is for you to tell me what's off after
watching the preview next to a real Gneef/ItsBaseplate short: camera speed, caption size and position,
voice, cut speed.

## Confirmed from your reference frames (3 screenshots, Dec 8)

| Element | What the frames show | Implemented as |
|---|---|---|
| Rig | **R6** (single-block arms and legs, no elbows or knees), classic cylinder head | `HumanoidRigType.R6` + Roblox's R6 default animations |
| Clothing | Classic **2D shirt/pants templates** with real detail: white tank top over yellow "noob" skin, red gingham dress with a white apron, floral grandma dress, striped knit sweater, white shirt with a blue tie | `preview/clothing.js` draws real 585×559 templates → `roblox/clothing/*.png` → `Shirt/Pants` |
| Hair / hats | Smooth **mesh hair** (red double buns, white curls, braids under a bucket hat), beanie with a pom-pom | rounded ellipsoid pieces (`shared/hair.json`); real catalog hair can be set in `Config.OUTFITS` |
| Faces | **Classic catalog faces**: small black oval eyes, thin smile, lashes for girls, a mustache face, anime big-eye faces for shock | `faceStyle` = classic / lashes / mustache / anime × expression |
| Environment | **Realistic textures**: brick houses with white shingle gable roofs, white trim, multi-pane windows, coloured front door, stained beige concrete sidewalk, textured lawn, real cumulus sky. British-style brick street with a zebra crossing | Brick / RoofShingles / WoodPlanks / Concrete materials, gable roofs from WedgeParts, a zebra crossing |
| Light & grade | Warm late-afternoon sun with long soft shadows and a punchy, saturated, slightly warm grade (day). Deep blue-violet grade for night, bright cold grade for snow | `ClockTime 16.4`, warm ColorCorrection tint, bloom and haze (day only for now) |
| Framing | Mostly **eye-level medium-wide** shots with characters centred and full body visible, plus low angles for drama | the shots were restaged this way |
| Captions | **One word at a time**, plain white, heavy humanist sans (Source Sans / Open Sans-like), thin black outline + soft drop shadow, centred about **68% down**, about 22% of the width for a 6-letter word. No colour highlights | Source Sans Black at 84 px (1080×1920), y = 0.68 |

## Confirmed by sources

| Thing | Evidence |
|---|---|
| Gneef titles use the pattern **"In This World, \<rule\> \<emoji\>"** | "In This World, Everyone Follows One Rule 🧐" (~9.9M views, Aug 2026), "In This World, Every Family Has A Magic Tree 🌳", "In This World, You Have A Price 💸" |
| Several Gneef shorts reach **10M+ views**; some were in the weekly US trending top 35 | trending trackers, compilation playlists ("Love Chains 💘" 10M, "The Garden 🌸" 3.4M) |
| ItsBaseplate makes the same "In This World / In This Town" stories | credited in many fan compilations ("Credits @ItsBaseplate") |
| The originals are **made in Roblox Studio**, not AI or Blender. Creators animate the characters, use catalog face packs, record the screen and cut fast | explainer articles citing Reddit answers |
| Story shape: **one strange rule stated as fact → shown through quick beats → a character who breaks or doesn't fit the rule → twist / reason / moral** | multiple how-to guides |
| Narration is **first person** ("me", "I"), a kid telling their own story | guides |
| Captions are **1-3 words at a time**, big, centred, white with a thick black outline. Some use a yellow highlight on key words | guides (one says 1-2 words, another 2-3 with the spoken word yellow) |
| A cut or camera change **at least every ~3 s**, hard cuts, whooshes on scene changes. Close and tight for the hook, low wides with action crossing the frame | open-source pipeline built to mimic the format |
| First 1-2 s must show the rule happening and have motion | same |
| Instrumental music only, ducked well under the voice. SFX on every beat (pop, ding, sparkle, thud) | same |
| 9:16, 1080×1920, 15-60 s | same + Shorts spec |

## Inferred from the format *(verify against real videos)*

- **Look:** see the reference-frame table above (that part is now confirmed).
- **Camera:** smooth tweened moves (Moon Animator style camera keyframes): slow push-ins on faces,
  snap zooms on reveals, low angles on "popular" characters, high angles on the sad one, a
  crane/pull-back for the ending.
- **The rule made visible:** the rule is shown as an on-screen object above or on characters
  (numbers, bars, price tags, timers) using BillboardGuis.
- **Voice:** a natural-sounding narrator, often TTS-like, fast and cheerful even on sad beats.
- **Ending:** a one-line moral and/or a comedic sting (the popular character gets their comeuppance).

## How this repo implements the style

| Style element | Where |
|---|---|
| Story, captions, shot list, actor actions, SFX cues | `stories/<id>/story.json` (single source of truth) |
| Map (suburb street, houses, trees, moving truck) | `tools/gen_map_suburb.py` → `shared/maps/suburb.json` |
| Blocky hair/hats | `shared/hair.json` |
| Roblox Studio playback (real R6 rigs + default Roblox animations) | `roblox/` → `roblox/build/<id>.rbxmx` |
| Quick preview video rendered without Studio | `preview/` → `renders/<id>_preview.mp4` |

Caption spec used (from your reference frames): one word at a time, Source Sans Black (Roblox:
`SourceSansPro` Heavy), 84 px on a 1080×1920 frame (4.4% of height), centred 68% down, white, thin black
outline and soft drop shadow, no colours.

## Sources

- [In This World, Everyone Follows One Rule 🧐 (Gneef)](https://www.youtube.com/shorts/ssXaUAIVQ7M)
- [Gneef: In This World Roblox Animation Epic Stories Compilation (#6)](https://www.youtube.com/watch?v=5anjrk3xTL8)
- [Gneef on Viewstats](https://www.viewstats.com/@gneef/videos/B9FR1J2LpHw) · [In This World, You Have A Price 💸 (Tubestats)](https://tubestats.io/@gneef/videos/TsyAEsZ7zi0)
- [HORROR In This World / In This Town compilation (credits ItsBaseplate)](https://www.youtube.com/watch?v=wUn5cufIrt0) · [Full Story Collection #2](https://www.youtube.com/watch?v=u2CeBYxWb-Q) · [IN THIS TOWN/WORLD playlist](https://www.youtube.com/playlist?list=PLBc5lnNYEaN4)
- [Are the In This Town videos AI? How they are really made](https://ovideo.io/resources/are-in-this-town-videos-ai)
- [How to make "In This Town" Roblox-style story shorts (tryzyvo)](https://www.tryzyvo.com/blog/how-to-make-in-this-town-story-shorts) · [bloxdevguides](https://www.bloxdevguides.com/guides/in-this-town-roblox-video/) · [fableclip](https://fableclip.com/blog/how-to-make-in-this-town-roblox-videos)
- [town-story-engine (open-source pipeline; read its README + STORY_PIPELINE for caption, cut and sound rules)](https://github.com/CocajolaOffical/town-story-engine)

## Findings from watching the channels (vidIQ analysis, Dec 2026)

Data on top shorts plus an automated watch-through of one short per channel. Font names in the analysis are guesses.

| | Gneef ("In This Town, You Get 1,000,000 Steps", 1:53) | Baseplate ("Shadow Tag", 2:39) |
|---|---|---|
| Length | top shorts 1:50–2:55 | recent 2:30–2:50; older ones 20–40 s |
| Cuts | every 1.0–2.5 s | every 0.8–1.5 s |
| Camera | mostly medium close-ups, slow orbit during dialogue, chase cam, low and tilted angles in action, wide shots for scale | wide, medium and extreme close-ups (feet, clocks); mostly static cuts plus some pans |
| Captions | one or two words, white with a black outline, lower third (70–75% down) | same, no colour emphasis |
| Rigs | R6 blocky with 2D faces that swap expressions, classic shirts and pants | R6, classic 2D faces |
| Look | sunny, saturated, suburb and park | golden sunset turning to blue night with stars |
| UI | a counter badge on every character's chest; green when high, red when low | none |
| Audio | fast narrator (about 150–160 words per minute), playful music that turns tense, SFX on each counter tick | single male narrator, dark synth drone, minimal SFX |
| Structure | hook with the rule → how people live with it → a flawed hero → crisis → sacrifice → twist on the rule → whole-town gag | hook → rules → escalation → false win → twist → dark ending |

Titles: Gneef uses "In This World / Everyone … / You …" plus an emoji. Baseplate uses one to three words plus an emoji.
