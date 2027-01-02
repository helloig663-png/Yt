"""Ren's slippers from all sides -> out.jpg.   python3 stories/18_kind_flowers/shoe_test.py out.jpg"""
import json, subprocess, sys, os
sys.path[:0] = ['stories/18_kind_flowers']
from places import C, STEP
from PIL import Image
s = json.load(open('preview/.places/kind_day/story.json')); acts, shots = [], []; V = [('kindday', (-1.6, 2.6, -5.2), (0, 0.7, -0.2), 0, {}), ('kindday', (4.6, 1.8, -3.2), (0, 0.7, -0.2), 0, {}), ('kindday', (4.4, 2.4, 3.6), (0, 0.7, 0), 0, {}), ('kindday', (0.2, 5.4, -3.6), (0, 0.5, -0.3), 0, {}), ('kindnight', (-2.6, 1.5, -5.0), (0, 0.8, -0.2), 0, dict(rHx=0.5, lHx=-0.5)), ('kindday', (-1.0, 3.6, -11.0), (0, 2.9, 0), 0, {})]
for i, (l, c, k, y, p) in enumerate(V):
    t = 4.0 * i; acts += [dict(t=t, a='light', preset=l, d=0.01), dict(t=t, a='place', actor='ren_slip', pos=[-30, -2.6], yaw=y, h=0), dict(t=t, a='anim', actor='ren_slip', name='pose', d=4, pose={**dict(rSx=0.01), **p}, ramp=0.001, snap=True)]
    q = dict(pos=[c[0] - 30, c[1], c[2] - 2.6], look=[k[0] - 30, k[1], k[2] - 2.6]); shots.append(dict(id=str(i), t=t, d=4.0, ease='linear', fov=[38, 38], **{'from': q, 'to': q}))
s.update(id='shoes', actors={'ren_slip': {**C['ren_slip'], 'start': [-30, -2.6, 0]}}, props={}, blooms=[], actions=acts, shots=shots, duration=24.1, frame=[640, 640]); os.makedirs('preview/.review/shoes', exist_ok=True); json.dump(s, open('preview/.review/shoes.json', 'w'))
T = [4 * i + 2.0 for i in range(6)]; subprocess.run(['node', 'preview/render.mjs', '--story', 'preview/.review/shoes.json', '--stills', ','.join(map(str, T)), '--stillsDir', 'preview/.review/shoes'], stdout=subprocess.DEVNULL)
im = Image.new('RGB', (1920, 1280)); [im.paste(Image.open(f'preview/.review/shoes/still_{t:.2f}.jpg').resize((640, 640)), (640 * (i % 3), 640 * (i // 3))) for i, t in enumerate(T)]; im.save(sys.argv[1], quality=92)
