#!/bin/sh
# rebuild story.json from the generator and re-time it to the voiceover (run after every edit)
set -e
cd "$(dirname "$0")/../.."
python3 tools/gen_map_memory.py
python3 stories/06_memory_pawn/build_story.py
python3 tools/retime_to_vo.py stories/06_memory_pawn/story.json stories/06_memory_pawn/vo_adam_1.4x_words.json stories/06_memory_pawn/vo/vo_adam_1.4x.mp3
