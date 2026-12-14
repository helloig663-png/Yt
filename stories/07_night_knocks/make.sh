#!/bin/sh
# rebuild story.json from the generator and re-time it to the voiceover (run after every edit)
set -e
cd "$(dirname "$0")/../.."
python3 tools/gen_map_knock.py
python3 tools/gen_models.py > /dev/null
python3 stories/07_night_knocks/build_story.py
python3 tools/retime_to_vo.py stories/07_night_knocks/story.json stories/07_night_knocks/vo_adam_1.3x_words.json stories/07_night_knocks/vo/vo_adam_1.3x.mp3
python3 tools/merge_short_shots.py stories/07_night_knocks/story.json 0.4
