#!/bin/sh
# usage: finish.sh [S01 S20c ...]   re-render only these shots (3 at once), then mux, mix voice + music, add the thumbnail -> renders/15_missing_posters_final.mp4
cd "$(dirname "$0")/../.."; D=stories/15_missing_posters; R=$D/story.json
if [ $# -gt 0 ]; then python3 $D/render.py "$@"; fi
python3 tools/synth_audio.py $R --no-music > /dev/null
node preview/render.mjs --story $R --out renders/15_raw.mp4 --muxOnly 1 > preview/.review/r15_mux.log 2>&1
tools/finish_short.sh $D/vo/vo_adam_raw.mp3 renders/15_raw.mp4 $D/thumb.jpg renders/15_missing_posters_final.mp4 1.4 shared/bgm/horror_numbers.mp3 ${VOL:-0.6}; ls -la renders/15_missing_posters_final.mp4
