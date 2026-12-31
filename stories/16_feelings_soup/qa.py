"""All checks of the whole story, region by region (each loads only its own place), three at once. usage (repo root): python3 stories/16_feelings_soup/qa.py overlaps | hands | zfight | furniture   [regions ...]
overlaps: bodies against bodies and props (step 0.2 s)   zfight: flickering surfaces (3 times per shot)   furniture: bodies inside walls and desks"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import group, write
what, only = sys.argv[1], sys.argv[2:]
S = json.load(open('preview/.review/qa16.json')); D = 'preview/.review/qa_' + what; os.makedirs(D, exist_ok=True); run = []
for r, shots in sorted(group(S).items(), key=lambda q: -len(q[1])):
    if only and r not in only:
        continue
    sp = f'{D}/{r}.json'; write(S, r, sp, shots); st = json.load(open(sp)); st['shots'] = shots; json.dump(st, open(sp, 'w'))                       # (only its own shots)
    if what == 'overlaps':
        T = sorted({round(s['t'] + 0.03 + k * 0.2, 2) for s in shots for k in range(int((s['d'] - 0.04) / 0.2) + 1)}); cmd = ['node', 'tools/qa_overlaps.mjs', sp, 't', ','.join(map(str, T))]
    elif what == 'hands':
        T = sorted({round(s['t'] + s['d'] * f, 2) for s in shots for f in (0.12, 0.5, 0.9)}); cmd = ['node', 'tools/qa_hands.mjs', sp, 't', ','.join(map(str, T))]
    elif what == 'zfight':
        T = sorted({round(s['t'] + s['d'] * f, 2) for s in shots for f in (0.1, 0.55, 0.92)}); cmd = ['node', 'tools/qa_zfight.mjs', sp, '500']
    else:
        T = None; cmd = ['python3', 'tools/qa_furniture.py', sp, '--skip', 'Maw,RootRib,DreadTree,SillOut']
    while sum(p.poll() is None for _, p in run) >= 3:
        time.sleep(0.3)
    run.append((r, subprocess.Popen(cmd, stdout=open(f'{D}/{r}.txt', 'w'), stderr=subprocess.STDOUT, env={**os.environ, **({'ZF_TIMES': ','.join(map(str, T))} if what == 'zfight' else {})})))
[p.wait() for _, p in run]
name = lambda t: next((s['id'].split()[0] for s in S['shots'] if s['t'] - 0.001 <= t < s['t'] + s['d']), '?')
for r, _ in run:
    out = open(f'{D}/{r}.txt').read().splitlines()
    if what == 'hands':
        agg = {}
        for l in out:
            if not l.startswith('{'): print(r, l[:200]); continue
            q = json.loads(l)
            if (q['b'] in ('own chest',) and q['d'] < 0.56) or (q['b'] == 'own leg' and q['d'] < 0.32) or (q['b'] == 'own head' and q['d'] < 0.12) or ('arm' in q['a'] and q['b'].split(' (')[0] in ('prop lad', 'prop knife', 'prop spo')): continue      # a tool sits in its hand; the block arms cross the own chest a little
            a = agg.setdefault((name(q['t']), q['a'], q['b']), [q['t'], q['t'], 0, q['at']]); a[1] = q['t']; a[2] = max(a[2], q['d'])
        print(f'== {r}: {len(agg)}'); [print(f'   {k[0]:6s} {v[0]:6.2f}-{v[1]:6.2f}  {k[1]:22s} in {k[2]:30s} {v[2]:.2f}  {v[3]}') for k, v in agg.items()]
    elif what == 'overlaps':
        agg = {}
        for l in out:
            q = l.split(None, 1)
            try:
                t = float(q[0])
            except ValueError:
                print(r, l[:200]); continue
            for e in q[1].split('  '):
                w, _, d = e.strip().rpartition(' '); a = agg.setdefault((name(t), w), [t, t, 0]); a[1] = t; a[2] = max(a[2], float(d) if d.replace('.', '').isdigit() else 0)
        print(f'== {r}: {len(agg)}'); [print(f'   {k[0]:6s} {v[0]:6.2f}-{v[1]:6.2f}  {k[1]:44s} {v[2]:.2f}') for k, v in agg.items()]
    else:
        print(f'== {r}'); print('\n'.join('   ' + l[:210] for l in out if l.strip())[:6000])
