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

- **Look:** default-style blocky R15 avatars in normal clothes, classic 2D faces that change with the
  emotion (smile → sad → shock), bright midday Future lighting, suburban or school maps built from
  simple parts or free models.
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
| Roblox Studio playback (real R15 rigs + default Roblox animations) | `roblox/` → `roblox/build/<id>.rbxmx` |
| Quick preview video rendered without Studio | `preview/` → `renders/<id>_preview.mp4` |

Caption spec used: Fredoka One (Roblox `Enum.Font.FredokaOne`), cap size ≈ 5.4% of screen height,
centred at 64% down, white fill, black stroke ≈ 20% of the font size, soft drop shadow, 0.12 s pop-in.
Yellow marks key nouns and numbers, red marks bad things, green marks good things.

## Sources

- [In This World, Everyone Follows One Rule 🧐 (Gneef)](https://www.youtube.com/shorts/ssXaUAIVQ7M)
- [Gneef: In This World Roblox Animation Epic Stories Compilation (#6)](https://www.youtube.com/watch?v=5anjrk3xTL8)
- [Gneef on Viewstats](https://www.viewstats.com/@gneef/videos/B9FR1J2LpHw) · [In This World, You Have A Price 💸 (Tubestats)](https://tubestats.io/@gneef/videos/TsyAEsZ7zi0)
- [HORROR In This World / In This Town compilation (credits ItsBaseplate)](https://www.youtube.com/watch?v=wUn5cufIrt0) · [Full Story Collection #2](https://www.youtube.com/watch?v=u2CeBYxWb-Q) · [IN THIS TOWN/WORLD playlist](https://www.youtube.com/playlist?list=PLBc5lnNYEaN4)
- [Are the In This Town videos AI? How they are really made](https://ovideo.io/resources/are-in-this-town-videos-ai)
- [How to make "In This Town" Roblox-style story shorts (tryzyvo)](https://www.tryzyvo.com/blog/how-to-make-in-this-town-story-shorts) · [bloxdevguides](https://www.bloxdevguides.com/guides/in-this-town-roblox-video/) · [fableclip](https://fableclip.com/blog/how-to-make-in-this-town-roblox-videos)
- [town-story-engine (open-source pipeline; read its README + STORY_PIPELINE for caption, cut and sound rules)](https://github.com/CocajolaOffical/town-story-engine)
