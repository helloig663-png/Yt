# Story 18: In This World, Flowers Grow Where Kind People Walk
Genre warm magical story, topic 2 of the list. Script **APPROVED** (535 words, about 2:17; `script.txt`, voice block `flowers_voice.txt`).
- Cast, props, places and flowers **APPROVED** (Jan 2). Waiting for the user's Adam voiceover. Mr Moss's voice: ElevenLabs account approved by the user; voice Grampa Werthers - Old & Cranky (MKlLqCItoCkvdhrxgtLv), eleven_v4, one take, about 150 credits: **made** (153 credits), `vo/cast/moss.mp3` + `moss_words.json` (yell 0.45-2.4 s, "Because" 2.6-5.3, "And nobody" 5.35-8.5, soft one 8.55-10.16; the quiet lines need about +12 dB in the mix). Put together like story 17 `voices.py`.
- **Flowers**: `preview/bloom.js` (8 kinds, petal by petal, they GROW from the time alone; `story.blooms` / `map.blooms`, model part `Bloom`); lists from `flowers.py` (`steps` = out of somebody's footsteps, `meadow`, `one`). Lights: kindday kindnight kinddawn kindmorn kindclass classnight kindbed mossroom (`bloomGlow`, skies `rich` and `dawn`).
- Nothing blooms in the maps by itself (wild=0): flowers only where somebody was kind. Nobody has ever seen one behind Mr Moss.
- Build: `new_hair.py`, `shirts.py`, `cast.py`, `shapes.py`, `make_assets.py`, `tools/gen_models.py` (`kind_props.py`), `sets18.py`; sheets: `cast_sheet.py`, `props.py` + `props_big.py`, `places.py`, `flower_test.py`; checks `qa_cast.py`.
- For the staging: broom, sack and wrench solved with the arms (hands never through things); on a door mat stand 0.1 higher; the sunflower of a saved life is scale 3.15 (bus 9.6 high).

## Video: v1 delivered (Jan 2, 2027), waiting for the user's corrections
- 109 shots, 141.2 s, 4236 frames, -16.3 LUFS, peak -2.0 dBFS, music 14.1 dB under the voice (VOL 0.43), voice offset 0.038 s. `plan.py` -> `sh make.sh` -> `render.py` (about 2 h) -> `VOL=0.43 sh finish.sh [S01 S20b ...]`. Full file `renders/18_kind_flowers_final.mp4` (270 MB, not in git), small copy `renders/18_kind_flowers_save.mp4`.
- Voice: user's Adam take at 1.3x + Mr Moss (`voices.py`). Thumbnail: `thumb.py` -> `thumb.jpg` (Ren, one daisy, the huge black sack; never the flowers in the sack, the map or Mr Moss being kind).
- User asked during staging: flowers shine a little (sheen + glints in `bloom.js`), a tuft of grass round every flower (`turf`, added by `blo()` in `stage.py`).
