#!/bin/sh
# flicker scan of every shot at [fraction, default .6] of its length, 3 at once -> prints each pair, then "PAIRS n" (about a minute)
cd "$(dirname "$0")/../.."; S=$(mktemp -d)
for k in ${2:-0 1 2}; do T=$(python3 -c "
import json
s=json.load(open('stories/13_series117_part2/story.json'))['shots'];print(','.join(str(round(x['t']+x['d']*${1:-.6},2)) for x in s[$k::3]))")
ZF_TIMES=$T timeout 170 node tools/qa_zfight.mjs preview/.review/qa13.json 500 > "$S/$k.txt" 2> "$S/$k.err" & done; wait
cat "$S"/*.txt | grep area | cut -c1-250; tail -qn1 "$S"/*.err; echo "PAIRS $(cat "$S"/*.txt | grep pairs: | awk '{n+=$NF} END {print n, "from", NR, "parts"}')"
