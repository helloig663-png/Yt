#!/bin/sh
# usage: finish.sh [S01 S20c ...]   re-render only these shots (3 at once), then mux, mix voice + music, add the thumbnail -> renders/16_feelings_soup_final.mp4
cd "$(dirname "$0")/../.."; D=stories/16_feelings_soup; R=$D/story.json
if [ $# -gt 0 ]; then python3 $D/render.py "$@"; fi
python3 tools/synth_audio.py $R --no-music > /dev/null
W=renders/16_feelings_soup_audio.wav; ffmpeg -v error -y -i $W -af volume=-3.2dB ${W%.wav}_q.wav && mv ${W%.wav}_q.wav $W                  # effects 3 dB lower: many sobs and drips under the words
node preview/render.mjs --story $R --out renders/16_raw.mp4 --muxOnly 1 > preview/.review/r16_mux.log 2>&1
tools/finish_short.sh $D/vo/vo_adam_raw.mp3 renders/16_raw.mp4 $D/thumb.jpg renders/16_feelings_soup_final.mp4 1.32 shared/bgm/fantasy_7_weeks_3_days.mp3 ${VOL:-0.46}; ls -la renders/16_feelings_soup_final.mp4
