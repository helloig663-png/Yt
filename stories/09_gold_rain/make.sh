#!/bin/sh
# rebuild story.json from the generator and re-time it to the voiceover (run after every edit)
set -e
cd "$(dirname "$0")/../.."
python3 tools/gen_map_gold.py > /dev/null
python3 tools/gen_models.py > /dev/null 2>&1
python3 tools/hair_roblox.py > /dev/null
python3 stories/09_gold_rain/new_hair.py > /dev/null
python3 stories/09_gold_rain/cast.py > /dev/null
python3 stories/09_gold_rain/build_story.py
python3 tools/retime_to_vo.py stories/09_gold_rain/story.json stories/09_gold_rain/vo_adam_1.4x_words.json stories/09_gold_rain/vo/vo_adam_1.4x.mp3
python3 tools/merge_short_shots.py stories/09_gold_rain/story.json 0.4
