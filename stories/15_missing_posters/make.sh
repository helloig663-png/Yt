#!/bin/sh
# rebuild story.json from the plan and time it to the voice (run after every edit; --all also rebuilds artwork, cast, models and map)
set -e
cd "$(dirname "$0")/../.."; D=stories/15_missing_posters
if [ "$1" = "--all" ]; then
  python3 $D/cast.py > /dev/null; python3 $D/make_assets.py > /dev/null; python3 tools/gen_models.py > /dev/null 2>&1; python3 $D/sets.py
fi
python3 $D/build_story.py
python3 tools/retime_to_vo.py $D/story.json $D/vo_words.json $D/vo/vo_fast.mp3
python3 - <<'P'
import json, os                      # half-size, caption-free copy for quick checking
os.makedirs('preview/.review', exist_ok=True)
s = json.load(open('stories/15_missing_posters/story.json')); s.update(id='15_qa', frame=[405, 720], captions=[]); s['look'] = dict(s['look'], shadow=1024, lampSteps=[12, 20, 999])      # (every new number of lamps means new shaders: 10 s each)
json.dump(s, open('preview/.review/qa15.json', 'w'))
P
