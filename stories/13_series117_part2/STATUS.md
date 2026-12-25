# Series 117 Part 2 - status
- Script, cast, props, places, voice: APPROVED. `narration.txt` = 364 words; `vo/vo_adam_raw.mp3` (the user's Adam take, 145.7 s, played at 1.4x with the pitch up = 104.1 s); `vo_words.json` = word times.
- Video: 81 shots, 106.3 s. The scenes are in `plan.py` (one block per sentence), run by `build_story.py`; BGM `shared/bgm/fantasy_7_weeks_3_days.mp3` (same as Part 1).
- **After every edit:** `sh stories/13_series117_part2/make.sh` (`--all` also rebuilds artwork, cast, models, map), then
  `python3 .../sheet.py out.jpg 1-27 0.1,0.5,0.95` (contact sheet of those shots at those points), `sh .../scan.sh .55 0` (flicker, parts 0 1 2), `tools/qa_overlaps.mjs`, `tools/qa_furniture.py`, `tools/qa_cams.py`, `tools/qa_framing.py`.
- **Render:** `sh .../render.sh fresh` (3 renderers, about 45 min; a renderer that dies is restarted, only missing frames are made). Fix some shots: `sh .../finish.sh S20c S24` (also mixes voice + music + thumbnail).
- Never start another browser check during the render: each renderer needs about 3.6 GB, a fourth one gets one of them killed.
- **v1 sent to the user** (106.3 s, 154 MB, stays local): flashback look on the recap and on Draven's memory (user), thumbnail `thumb.jpg` (Kai's blank eyes + Ren's blazing mark, from `thumb.py`), music 0.46 = 14.9 dB under the voice, peak -1.0 dBFS.
- **v2 sent** (user: "at the blackboard scene, can u make all 6 paths visible in camera"): S10 filmed wide down the aisle, Ren nearer at (CX - 3.3, 7.9); S11 unchanged. Peak -1.3 dBFS.
- **FINISHED: v2 approved by the user ("Part 2 is finished, save everything").** A smaller copy of the video is in git: `renders/13_series117_part2_save.mp4`; the full-quality file (154 MB) was sent to the user.
- **v3 = v2 with a new thumbnail** (user: the old one spoiled the story): only the first frame changed (`tools/swap_thumb.sh`), checked frame by frame. `renders/13_series117_part2_save.mp4` has it too.
