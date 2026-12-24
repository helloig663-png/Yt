#!/bin/sh
# rebuild story.json from the plan and time it to the voice (run after every edit; --all also rebuilds artwork, hair, cast, models and map)
set -e
cd "$(dirname "$0")/../.."; D=stories/12_birthday_song
if [ "$1" = "--all" ]; then
  python3 $D/make_assets.py; python3 $D/new_hair.py > /dev/null; python3 $D/cast.py > /dev/null
  python3 tools/gen_models.py > /dev/null 2>&1; python3 tools/gen_map_hush.py
fi
[ -f $D/vo_words.json ] || python3 $D/est_words.py
python3 $D/build_story.py
if [ -f $D/vo_words.json ]; then python3 tools/retime_to_vo.py $D/story.json $D/vo_words.json $D/vo/vo_fast.mp3
else python3 tools/retime_to_vo.py $D/story.json $D/words_est.json; fi      # estimated timing: no lip-sync envelope yet
python3 $D/qa_story.py
