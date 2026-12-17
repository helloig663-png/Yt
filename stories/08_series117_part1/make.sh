#!/bin/sh
# rebuild story.json from the generator and re-time it to the voiceover (run after every edit)
set -e
cd "$(dirname "$0")/../.."
python3 tools/gen_map_academy.py
python3 tools/gen_models.py > /dev/null
python3 tools/hair_roblox.py > /dev/null
python3 stories/series117/cast.py > /dev/null
python3 stories/08_series117_part1/build_story.py
python3 tools/retime_to_vo.py stories/08_series117_part1/story.json stories/08_series117_part1/vo_adam_1.4x_words.json stories/08_series117_part1/vo/vo_adam_1.4x.mp3
python3 tools/merge_short_shots.py stories/08_series117_part1/story.json 0.4
