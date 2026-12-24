#!/bin/sh
# quick draft: half size, 15 fps, small shadows, captions + sound effects -> renders/12_draft.mp4 (about 10 min)
cd "$(dirname "$0")/../.."
python3 - <<'P'
import json
s = json.load(open('stories/12_birthday_song/story.json'))
s.update(id='12_draft', frame=[540, 960], fps=15); s['look'] = dict(s['look'], shadow=1024)
json.dump(s, open('preview/.review/draft12.json', 'w')); print(round(s['duration'] * 15))
P
python3 tools/synth_audio.py stories/12_birthday_song/story.json --no-music > /dev/null; cp renders/12_birthday_song_audio.wav renders/12_draft_audio.wav
rm -rf preview/.frames/12_draft; N=$(python3 -c "import json;s=json.load(open('preview/.review/draft12.json'));print(round(s['duration']*15))")
for k in 0 1 2 3; do node preview/render.mjs --story preview/.review/draft12.json --range $((N*k/4)):$((N*(k+1)/4)) > /dev/null 2>&1 & done; wait
node preview/render.mjs --story preview/.review/draft12.json --out renders/12_draft.mp4 --muxOnly 1 > /dev/null 2>&1; ls -la renders/12_draft.mp4
