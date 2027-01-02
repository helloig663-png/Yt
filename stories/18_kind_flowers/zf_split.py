"""z-fighting of one region in parallel parts: python3 .../zf_split.py school [parts=4]   (one renderer per part; every shot at 0.1, 0.55, 0.92)"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import group, write
r, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4; S = json.load(open('preview/.review/qa18.json')); D = 'preview/.review/zf'; os.makedirs(D, exist_ok=True); shots = group(S)[r]; P = []; k0 = -(-len(shots) // n)
for i in range(n):
    q = shots[i * k0:(i + 1) * k0]
    if q:
        sp = f'{D}/{r}{i}.json'; write(S, r, sp, q); T = sorted({round(s['t'] + s['d'] * f, 2) for s in q for f in (0.1, 0.55, 0.92)}); st = json.load(open(sp)); st['shots'] = q; json.dump(st, open(sp, 'w'))
        P.append((sp, subprocess.Popen(['node', 'tools/qa_zfight.mjs', sp, '500'], stdout=open(sp[:-5] + '.txt', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'ZF_TIMES': ','.join(map(str, T))})))
[p.wait() for _, p in P]
for sp, _ in P:
    print('==', sp); print('\n'.join('  ' + l[:215] for l in open(sp[:-5] + '.txt').read().splitlines() if 'samples,' not in l)[:5000])
