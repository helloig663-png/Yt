# Story 17: In This World, One Hug Keeps You Warm for a Year

- Script approved (507 words, `script.txt`; voice block `hug_voice.txt`).
- Cast, props and places built, checked (floating, z-fighting) and sent; Mr Finch approved. New printed shirts (`shirts.py`) for everybody but Ren, Mr Finch and the stranger sent, all approved.

Build: `new_hair.py`, `shapes.py`, `cast.py`, `make_assets.py`, `tools/gen_models.py` (`hug_props.py`), `sets17.py [street inside wild school]`; sheets: `props.py`, `places.py`, `cast_sheet.py`.
Engine, new here: snow ground (`Terrain` with `snow: true`), `veil` (0..1: the sky takes the fog colour, no stars in a snowstorm), light `snowday stormcoming blizzard oldstorm oldsunrise warmhall coldmorning finchnight`, grades `winterday icy`.
Useful in `places.py`: `storm()` (snow flying round the camera), `flakes()` (a storm behind an open door), `carry()` (someone carried across both arms), `shovel()`, `HILL(z)`.

## Video: done
- 99 shots, 132.4 s, 3972 frames. `plan.py` -> `sh make.sh` -> `render.py` -> `sh finish.sh [S01 S20b ...]` (re-renders those shots, mixes, adds the thumbnail frame) -> `renders/17_one_hug_final.mp4` (too big for git; `renders/17_one_hug_save.mp4` is the small copy).
- Voice: user's Adam take at 1.3x (`vo/vo_fast_adam.mp3`) + Mr Finch's lines, put together by `voices.py` -> `vo/vo_cast.wav`, `vo_words.json`.
- After `new_hair.py finch_mane` always run `fix_normals.py finch_mane` (black nicks in his hair).
- **Mr Finch's voice: done.** User approved the connected ElevenLabs account for his three lines. Voice Clauson - Soft-Spoken Grandfather (57 credits), `vo/cast/finch.mp3`, word times `finch_words.json`.

**Approved by the user without corrections (v1).**
