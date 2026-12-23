#!/bin/sh
# character sheets, all at once: line-up, bodies and heads from 4 sides, faces
cd "$(dirname "$0")/../.."; D=stories/12_birthday_song
python3 $D/cast.py || exit 1
[ "$1" = heads ] && { for p in 1 2; do python3 tools/turnaround.py $D/sheets/heads${p}_items.json $D/sheets/heads$p.jpg & done; wait; exit; }
python3 tools/turnaround.py $D/sheets/lineup_items.json $D/cast.jpg --title "Birthday Song: the cast" --grid 5 &
for p in 1 2; do
  python3 tools/turnaround.py $D/sheets/heads${p}_items.json $D/sheets/heads$p.jpg &
  python3 tools/turnaround.py $D/sheets/body${p}_items.json $D/sheets/body$p.jpg &
done
node tools/face_chart.mjs preview $D/faces.png "$(cat $D/sheets/faces_rows.json)" &
wait
