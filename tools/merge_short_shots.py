"""After re-timing: a shot shorter than MIN seconds is dropped and the previous shot runs on (no flash cuts).
usage: python3 tools/merge_short_shots.py stories/<id>/story.json [min=0.4]"""
import json
import sys

p = sys.argv[1]
mn = float(sys.argv[2]) if len(sys.argv) > 2 else 0.4
s = json.load(open(p))
sh = sorted(s['shots'], key=lambda x: x['t'])
changed = True
dropped = []
while changed:
    changed = False
    for k in range(1, len(sh)):
        if sh[k]['d'] < mn:
            sh[k - 1]['d'] = round(sh[k - 1]['d'] + sh[k]['d'], 3)
            dropped.append(sh[k]['id'][:50])
            del sh[k]
            changed = True
            break
s['shots'] = sh
json.dump(s, open(p, 'w'), indent=1, ensure_ascii=False)
print(f'merged {len(dropped)} short shots:', '; '.join(dropped))
