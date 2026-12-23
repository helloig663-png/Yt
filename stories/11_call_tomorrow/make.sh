#!/bin/sh
# rebuild story.json from the generator and re-time it to the voiceover (run after every edit; add --all to rebuild map, models, hair and cast too)
set -e
cd "$(dirname "$0")/../.."
if [ "$1" = "--all" ]; then
  python3 stories/11_call_tomorrow/new_hair.py > /dev/null
  python3 stories/11_call_tomorrow/cast.py > /dev/null
  python3 stories/11_call_tomorrow/make_assets.py
  python3 tools/gen_models.py > /dev/null 2>&1
  python3 tools/gen_map_call.py > /dev/null
fi
python3 stories/11_call_tomorrow/build_story.py
python3 tools/retime_to_vo.py stories/11_call_tomorrow/story.json stories/11_call_tomorrow/vo_adam_1.4x_words.json stories/11_call_tomorrow/vo/vo_adam_1.4x.mp3
