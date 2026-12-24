#!/bin/sh
# full render, 3 renderers at once (each needs ~3 GB), in blocks of 270 frames; a block whose renderer dies is picked up again -> preview/.frames/13_series117_part2
# usage: render.sh [fresh]     fresh = wipe old frames first; without it only the missing frames are made.   progress: ls preview/.frames/13_series117_part2 | wc -l
cd "$(dirname "$0")/../.."; R=stories/13_series117_part2/story.json; F=preview/.frames/13_series117_part2; J=preview/.review/r13; mkdir -p "$J"
[ "$1" = fresh ] && rm -rf "$F"; mkdir -p "$F"
work() { python3 - "$1" <<'P'
import json, os, subprocess, sys
w = int(sys.argv[1]); R = 'stories/13_series117_part2/story.json'; F = 'preview/.frames/13_series117_part2'
n = round(json.load(open(R))['duration'] * 30); ok = lambda f: os.path.exists(f'{F}/f_{f:05d}.jpg') and os.path.getsize(f'{F}/f_{f:05d}.jpg') > 2000
for b in range(w, (n + 269) // 270, 3):
    for go in range(5):
        miss = [f for f in range(b * 270, min(n, b * 270 + 270)) if not ok(f)]
        if not miss: break
        L = f'preview/.review/r13/{b}.json'; json.dump(miss, open(L, 'w'))
        subprocess.run(['node', 'preview/render.mjs', '--story', R, '--list', L, '--part', '0/1'], stdout=open(f'preview/.review/r13/{b}.log', 'a'), stderr=subprocess.STDOUT)
P
}
for k in 0 1 2; do work $k & done; wait
echo "frames: $(ls $F | wc -l) of $(python3 -c "import json;print(round(json.load(open('$R'))['duration']*30))")"
