#!/bin/sh
# usage: finish.sh S01 S89 ...   re-render only these shots (4 at once), then mux, mix voice + music, add the thumbnail -> renders/12_final.mp4
cd "$(dirname "$0")/../.."; D=stories/12_birthday_song; R=$D/story.json
python3 - "$@" <<'P'
import json, math, sys
s = json.load(open('stories/12_birthday_song/story.json')); n = round(s['duration'] * 30); F = set()
for x in s['shots']:
    if x['id'].split()[0] in sys.argv[1:]: F |= set(range(max(0, math.floor(x['t'] * 30) - 1), min(n, math.ceil((x['t'] + x['d']) * 30) + 2)))
json.dump(sorted(F), open('preview/.review/redo12.json', 'w')); print(len(F), 'frames to redo')
P
if [ $# -gt 0 ]; then for k in 0 1 2 3; do node preview/render.mjs --story $R --list preview/.review/redo12.json --part $k/4 > /dev/null 2>&1 & done; wait; fi
python3 tools/synth_audio.py $R --no-music > /dev/null
node preview/render.mjs --story $R --out renders/12_raw.mp4 --muxOnly 1 > preview/.review/r12_mux.log 2>&1
tools/finish_short.sh $D/vo/vo_raw.mp3 renders/12_raw.mp4 $D/thumb.jpg renders/12_final.mp4 1.4 shared/bgm/horror_numbers.mp3 0.65; ls -la renders/12_final.mp4
