# Story 17: In This World, One Hug Keeps You Warm for a Year

- Script approved (507 words, `script.txt`; voice block `hug_voice.txt`).
- Cast, props and places built, checked (floating, z-fighting) and sent; Mr Finch approved. New printed shirts (`shirts.py`) for everybody but Ren, Mr Finch and the stranger sent; **waiting for approval of the rest and the voiceover**.
- Mr Finch speaks 3 short lines and needs his own voice: ask before using the connected ElevenLabs account (the user never confirmed which account it is), or pitch Adam locally (`voices.py` of story 16).

Build: `new_hair.py`, `shapes.py`, `cast.py`, `make_assets.py`, `tools/gen_models.py` (`hug_props.py`), `sets17.py [street inside wild school]`; sheets: `props.py`, `places.py`, `cast_sheet.py`.
Engine, new here: snow ground (`Terrain` with `snow: true`), `veil` (0..1: the sky takes the fog colour, no stars in a snowstorm), light `snowday stormcoming blizzard oldstorm oldsunrise warmhall coldmorning finchnight`, grades `winterday icy`.
Useful in `places.py`: `storm()` (snow flying round the camera), `flakes()` (a storm behind an open door), `carry()` (someone carried across both arms), `shovel()`, `HILL(z)`.

## Video (staged, waiting for the voice)
- `plan.py` has all 99 shots on GUESSED word times (`vo_words.json`, 140.9 s). When the voice comes: vo_check, speed 1.3-1.4x, real words into `vo_words.json`, `vo/vo_cast.wav`, `sh make.sh`, then look at every shot again.
- Left to fix: S44-S46 Mr Finch's left arm touches Ren's (0.5), S48/S49 his right arm in the open door (0.45), S02 arms of neighbours (0.4), S50 mitten near Mom's head; then overlaps, z-fighting, first/middle/last of every shot.
- New look (user asked): wet map `preview/wet.js`, roughness maps `map.rough`, `FrostGlass`, `ClearIce`. Words drawn on a see-through panel vanish behind real glass (stopwatch): no glass in front of them.

- **Mr Finch's voice: done.** User approved the connected ElevenLabs account for his three lines. Voice Clauson - Soft-Spoken Grandfather (57 credits), `vo/cast/finch.mp3`, word times `finch_words.json`. Waiting for the user's Adam recording.
