#!/bin/sh
# rebuild story.json from the generator and re-time it to the voiceover (run after every edit)
set -e
cd "$(dirname "$0")/../.."
python3 tools/gen_map_snow.py > /dev/null
python3 tools/gen_models.py > /dev/null 2>&1
python3 tools/hair_roblox.py > /dev/null
python3 stories/10_snowmen/new_hair.py > /dev/null
python3 stories/10_snowmen/cast.py > /dev/null
python3 stories/10_snowmen/build_story.py
python3 tools/retime_to_vo.py stories/10_snowmen/story.json stories/10_snowmen/vo_adam_1.3x_words.json stories/10_snowmen/vo/vo_adam_1.3x.mp3
