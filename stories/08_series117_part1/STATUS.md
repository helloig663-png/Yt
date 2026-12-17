# Series 117 Part 1 - status

DELIVERED v2 (94.8 s, 2026-12-17): `renders/08_series117_part1_final.mp4` (local only, >100 MB). Voice: ElevenLabs Adam
(`vo/vo_adam_raw.mp3`, 1.4x), BGM `shared/bgm/fantasy_7_weeks_3_days.mp3`, thumbnail frame = the monster's roar (f_01584).
v2 = the user's 14 fixes (broom, archer accuracy, shake without blur, boulder, Destruction kids hitting their stones, ending
camera, crystal, candles, castle clock, 1:05 camera, pale Sable keeps his skin tone, Thanos-snap disintegration, real light
burst, Ren spreads his arms) + the edge-glow effect from the user's reference clip instead of flashes.

Rebuild: `sh stories/08_series117_part1/make.sh`; render in 3 `--range` parts, `--muxOnly 1`, then
`tools/finish_short.sh vo/vo_adam_raw.mp3 renders/08_series117_part1.mp4 thumb.jpg renders/08_series117_part1_final.mp4 1.4 shared/bgm/fantasy_7_weeks_3_days.mp3`.
Everything reusable for later parts (cast, props, places, effects, coordinates) is listed in `stories/series117/SERIES.md`
under "Reusable kit". Next: Part 2 (Kai; Ren erases his memory) when the user sends the script.
