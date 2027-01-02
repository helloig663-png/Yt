"""Full-quality frames, three renderers at once, each with only the region its shots need (regions.py) -> preview/.frames/18_kind_flowers/f_00000.jpg ...
usage (repo root): render.py            the missing frames only (safe to stop and start again)
                   render.py fresh      all of them again
                   render.py S01 S20b   these shots again (after a change in plan.py)
progress: ls preview/.frames/18_kind_flowers | wc -l"""
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import group, write
R, F, J = 'stories/18_kind_flowers/story.json', 'preview/.frames/18_kind_flowers', 'preview/.review/r18'
S = json.load(open(R)); n = round(S['duration'] * 30); os.makedirs(J, exist_ok=True); args = sys.argv[1:]
if 'fresh' in args:
    shutil.rmtree(F, ignore_errors=True)
os.makedirs(F, exist_ok=True)
name = lambda f: f'{F}/f_{f:05d}.jpg'
frames = {}                                                                                   # shot -> its frames (the last shot takes the rest)
for k, s in enumerate(S['shots']):
    a = s['t']; b = S['shots'][k + 1]['t'] if k + 1 < len(S['shots']) else 1e9
    frames[s['id']] = [f for f in range(n) if (a if k else -1) <= f / 30 + 1e-6 < b]
for s in S['shots']:
    if s['id'].split()[0] in args:                                                           # one frame more on both sides: the flashback's wash reaches over the cut
        for f in range(max(0, frames[s['id']][0] - 9), min(n, frames[s['id']][-1] + 10)):
            if os.path.exists(name(f)):
                os.remove(name(f))
ok = lambda f: os.path.exists(name(f)) and os.path.getsize(name(f)) > 2000
G = group(S); jobs = []
for r, shots in G.items():
    todo, mine = [], []
    for s in shots:
        miss = [f for f in frames[s['id']] if not ok(f)]
        if len(todo) + len(miss) > 150 and todo:
            jobs.append((r, todo, mine)); todo, mine = [], []
        todo += miss; mine += [s] if miss else []
    if todo:
        jobs.append((r, todo, mine))
jobs.sort(key=lambda j: -len(j[1])); total = sum(len(j[1]) for j in jobs); print(total, 'frames in', len(jobs), 'jobs', flush=True); run, t0 = [], time.time()
for k, (r, L, mine) in enumerate(jobs): write(S, r, f'{J}/{r}{k}.json', mine)      # every renderer loads only the people and flowers of its own shots
jobs = [(r, L) for r, L, _ in jobs]
def start(k, r, L, go=0):
    json.dump(L, open(f'{J}/job{k}.json', 'w'))
    return subprocess.Popen(['node', 'preview/render.mjs', '--story', f'{J}/{r}{k}.json', '--list', f'{J}/job{k}.json', '--part', '0/1'], stdout=open(f'{J}/job{k}.log', 'w'), stderr=subprocess.STDOUT), k, r, L, go
queue = list(enumerate(jobs)); done = 0
while queue or run:
    while queue and len(run) < int(os.environ.get('N', 3)):
        k, (r, L) = queue.pop(0); run.append(start(k, r, L))
    time.sleep(1)
    for q in list(run):
        p, k, r, L, go = q
        if p.poll() is not None:
            run.remove(q); miss = [f for f in L if not ok(f)]
            if miss and go < 4:
                run.append(start(k, r, miss, go + 1)); continue                              # a renderer died: only what is left
            done += len(L) - len(miss); print(f'{(time.time() - t0) / 60:.1f} min: {r} job {k} done, {done} of {total}' + (f'  MISSING {len(miss)}' if miss else ''), flush=True)
print('frames there:', sum(ok(f) for f in range(n)), 'of', n)
