#!/bin/sh
# flicker scan of every place with its props and people (one moment each: nothing moves), 3 at a time
cd "$(dirname "$0")/../.."; O=${1:-/tmp}; shift 2>/dev/null
for g in "${*:-street2 night parlour}" "class kitchen station" "bedroom"; do
  for k in $g; do ZF_TIMES=0.25 timeout 100 node tools/qa_zfight.mjs preview/.places/places_$k/story.json 50 > $O/z_$k.txt 2>&1 & done; wait
done
for f in $O/z_*.txt; do echo "$(basename $f) $(tail -1 $f)"; done
cat $O/z_*.txt | grep area | cut -c14- | awk '{k=$0; sub(/area [0-9.]+ */,"",k)} !s[k]++' | cut -c1-230
