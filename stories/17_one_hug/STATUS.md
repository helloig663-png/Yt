# Story 17: In This World, One Hug Keeps You Warm for a Year

- Script approved (507 words, `script.txt`; voice block `hug_voice.txt`).
- Cast, props and places built, checked (floating, z-fighting) and sent; Mr Finch approved. New printed shirts (`shirts.py`) for everybody but Ren, Mr Finch and the stranger sent; **waiting for approval of the rest and the voiceover**.
- Mr Finch speaks 3 short lines and needs his own voice: ask before using the connected ElevenLabs account (the user never confirmed which account it is), or pitch Adam locally (`voices.py` of story 16).

Build: `new_hair.py`, `shapes.py`, `cast.py`, `make_assets.py`, `tools/gen_models.py` (`hug_props.py`), `sets17.py [street inside wild school]`; sheets: `props.py`, `places.py`, `cast_sheet.py`.
Engine, new here: snow ground (`Terrain` with `snow: true`), `veil` (0..1: the sky takes the fog colour, no stars in a snowstorm), light `snowday stormcoming blizzard oldstorm oldsunrise warmhall coldmorning finchnight`, grades `winterday icy`.
Useful in `places.py`: `storm()` (snow flying round the camera), `flakes()` (a storm behind an open door), `carry()` (someone carried across both arms), `shovel()`, `HILL(z)`.
