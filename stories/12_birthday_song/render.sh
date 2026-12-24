#!/bin/sh
# full render, 4 parts at once -> renders/12_raw.mp4 (picture + effects, no voice)
cd "$(dirname "$0")/../.."; R=stories/12_birthday_song/story.json
N=$(python3 -c "import json;print(round(json.load(open('$R'))['duration']*30))")
for k in 0 1 2 3; do node preview/render.mjs --story $R --range $((N*k/4)):$((N*(k+1)/4)) > preview/.review/r12_$k.log 2>&1 & done; wait
node preview/render.mjs --story $R --out renders/12_raw.mp4 --muxOnly 1 > preview/.review/r12_mux.log 2>&1
ls preview/.frames/12_birthday_song | wc -l; ls -la renders/12_raw.mp4
