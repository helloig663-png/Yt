#!/bin/sh
# usage: stills.sh out.jpg t1,t2,...   caption-free stills (405x720), 4 at once, tiled 6 per row
cd "$(dirname "$0")/../.."; D=$(mktemp -d)
for k in 0 1 2 3; do node preview/render.mjs --story preview/.review/qa12.json --stills "$(python3 -c "print(','.join('$2'.split(',')[$k::4]))")" --stillsDir "$D" > /dev/null 2>&1 & done; wait
python3 - "$D" "$1" <<'P'
import glob, sys
from PIL import Image, ImageDraw
f = sorted(glob.glob(sys.argv[1] + '/still*'), key=lambda x: float(x.split('still_')[1][:-4])); W, H = 330, 587
m = Image.new('RGB', (W * min(6, len(f)), H * ((len(f) + 5) // 6)))
for k, x in enumerate(f):
    i = Image.open(x).resize((W, H)); ImageDraw.Draw(i).text((5, 5), x.split('still_')[1][:-4], fill='yellow'); m.paste(i, (W * (k % 6), H * (k // 6)))
m.save(sys.argv[2], quality=92)
P
