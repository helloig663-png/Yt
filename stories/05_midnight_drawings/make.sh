#!/bin/sh
# rebuild story.json from the generator and re-time it to the voiceover (run after every edit)
set -e
cd "$(dirname "$0")/../.."
python3 stories/05_midnight_drawings/build_story.py
python3 tools/retime_to_vo.py stories/05_midnight_drawings/story.json stories/05_midnight_drawings/vo_adam_1.3x_words.json stories/05_midnight_drawings/vo/vo_adam_1.3x.mp3
