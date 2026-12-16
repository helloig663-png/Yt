# Series 117 Part 1 - status (pick up here next session)

Done and approved / in progress:
- Script: APPROVED - the user's third-person version in `script.txt` (352 words), with "the power" and "But Ren was".
- Cast (`stories/series117/cast.py`, CAST.md, sheets): Ren, Ren (marked), Milo, Draven, Mr Sable. Path marks + badges (`tools/path_marks.py`).
- Map `academy` (`tools/gen_map_academy.py`): courtyard + castle, Erudition tower + study (book of light), Destruction arena, Hunt range,
  great hall (Path tables, dais, emblem), training hall, Preservation bastion + golden dome, Abundance greenhouse, Harmony pavilion,
  the Sovereign sky (realistic stars, Milky Way, nebulae). Z-fighting scan: 0. Nothing floats except the book of light.
- Props (`tools/models_s117.py`): the Crawler monster, arena wall (+cracked, rubble), broom, Book of Paths, sorting crystal (stands in
  the dais cradle at (420, 7.8, 30)), magic bow + arrow, barrier, boulder, lens, glow book, flowers.
- Sovereigns: Destruction designed (`ref/sovereign_destruction*.png`, pose ref, robe style ref) - big, front LEFT in the sky shot.
  Harmony - big, front RIGHT; designed (same as Destruction, pink, hands clasped at the belly, fingers interlaced). Hunt/Erudition/Preservation/Abundance =
  their 3D symbols, small, high behind. Enigmata not shown before Part 5.

Sky shot plan (told the user): open low looking UP (tilt-up reveal through the stars to the Sovereigns), push in on Destruction
and Harmony, a slow orbit; camera spot (-700, 8, 0) looking +Z.

Next steps: (script APPROVED, third person, both fixes) build story.json (build_story.py + make.sh) -> review sheets ->
ask for the voiceover -> re-time -> render -> QA -> deliver.
