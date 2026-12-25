"""Quick look at a map: a few cameras, one contact picture. For building sets.
usage: python3 tools/look_at.py <out.jpg> '<json>' [--map academy] [--w 360] [--cols 4]
json = {"views": [[preset, grade, [cam], [look], fov], ...], "props": {...}, "actors": {id: {"spec": key in series117 cast, "at": [x, z, yaw], "h": 0, "face": ".."}}, "actions": [...raw story actions...], "look": {...}}
"""
import json, os, shutil, subprocess, sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
opt = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
out, q = sys.argv[1], json.loads(sys.argv[2] if sys.argv[2].lstrip().startswith('{') else open(sys.argv[2]).read())
W = int(opt('--w', 360)); H = W * 16 // 9
s = json.load(open(os.path.join(ROOT, 'stories', '13_series117_part2', 'story.json')))
C = json.load(open(os.path.join(ROOT, 'stories', 'series117', 'cast_actors.json')))
acts, shots = list(q.get('actions', [])), []
for i, (preset, grade, cam, look, fov) in enumerate(q['views']):
    t = 0.5 * i
    acts += [{'t': t, 'a': 'light', 'preset': preset, 'd': 0.01}, {'t': t, 'a': 'grade', 'name': grade, 'd': 0.01}]
    shots.append({'id': str(i), 't': t, 'd': 0.5, 'ease': 'linear', 'fov': [fov, fov], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
actors = {}
for k, a in q.get('actors', {}).items():
    x, z, yaw = a['at']
    actors[k] = {**C[a.get('spec', k)], 'start': [x, z, yaw]}
    acts.append({'t': 0, 'a': 'place', 'actor': k, 'pos': [x, z], 'yaw': yaw, 'h': a.get('h', 0)})
    if a.get('face'): acts.append({'t': 0, 'a': 'face', 'actor': k, 'face': a['face']})
    if a.get('pose'): acts.append({'t': 0, 'a': 'anim', 'actor': k, 'name': 'pose', 'd': 999, 'pose': a['pose'], 'ramp': 0.001, 'snap': True})
s.update(id='look_at', map=opt('--map', 'academy'), frame=[W, H], actors=actors or {'ren_bandaged': {**C['ren_bandaged'], 'start': [700, 400, 0]}}, props=q.get('props', {}), shots=shots, duration=0.5 * len(shots) + 0.1,
         actions=sorted(acts, key=lambda a: a['t']), captions=[], captionChunks=[], sfx=[])
s.pop('voiceEnv', None)
s['look'] = {**s['look'], **q.get('look', {})}
if os.path.exists(out): os.remove(out)                                             # never look at an old picture by mistake
tag = os.path.splitext(os.path.basename(out))[0]
d = os.path.join(ROOT, 'preview', '.places', 'la_' + tag); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
json.dump(s, open(os.path.join(d, 'story.json'), 'w'))
times = [round(0.5 * i + 0.25, 2) for i in range(len(shots))]
r = subprocess.run(['node', 'preview/render.mjs', '--story', os.path.relpath(os.path.join(d, 'story.json'), ROOT), '--stills', ','.join(map(str, times)), '--stillsDir', d], cwd=ROOT, capture_output=True, text=True)
if r.returncode or 'rror' in r.stdout + r.stderr:
    print((r.stdout + r.stderr)[-1500:])
cols = int(opt('--cols', 4)); n = len(times)
im = Image.new('RGB', (min(n, cols) * (W + 6), ((n + cols - 1) // cols) * (H + 6)), (30, 30, 34))
for i, t in enumerate(times):
    im.paste(Image.open(os.path.join(d, f'still_{t:.2f}.jpg')).convert('RGB').resize((W, H)), ((i % cols) * (W + 6), (i // cols) * (H + 6)))
im.save(out, quality=90)
print('wrote', out)
