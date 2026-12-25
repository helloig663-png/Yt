"""mood pictures of the hunters in the forest -> preview/.review/mood14.json; render: --stills 1.5,3.5,5.5,7.5,9.5"""
import json, sys
sys.path.insert(0, 'stories/14_series117_part3')
from forest import perch
C = json.load(open('stories/series117/cast_actors.json'))
base = json.load(open('stories/13_series117_part2/story.json'))
A, shots, props = [], [], {}
act = lambda t, a, **k: A.append({'t': t, 'a': a, **k})
def place(t, w, x, z, yaw, h=0.0): act(t, 'place', actor=w, pos=[x, z], yaw=yaw, h=h - 0.2)
def pose(t, w, d=1.95, **p): act(t, 'anim', actor=w, name='pose', d=d, pose=p, ramp=0.01, snap=True, cut=True)
def shot(cam, look, fov, roll=0): k = len(shots); shots.append({'id': str(k), 't': 2.0 * k, 'd': 2.0, 'ease': 'linear', 'fov': [fov, fov], 'roll': [roll, roll], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
def bow(n, who, drawn): props[n] = {'model': 'hunter_bow_drawn' if drawn else 'hunter_bow', 'scale': 1.0, 'attach': {'actor': who, 'bone': 'lhand', 'offset': [0, 0, 0], 'rot': [-90, 0, 0]}}
act(0, 'light', preset='forestnight', d=0.01); act(0, 'grade', name='arcane', d=0.01)
who = {k: {**C[k], 'start': [500 + 20 * i, 500, 0]} for i, k in enumerate(('hunter_stag', 'hunter_wolf', 'hunter_raven', 'ren_marked'))}
def lamp(n, pos, c, i, r): props[n] = {'model': 'chalk_dot', 'pos': pos, 'yaw': 0, 'scale': 0.01, 'visible': True, 'glow': {'color': c, 'i': i, 'r': r, 'y': 0, 'halo': 0}}
lamp('key', [5.5, 9.0, -9.0], [150, 184, 255], 46, 34); lamp('key2', [-7.0, 6.5, -8.0], [120, 160, 255], 22, 30)
def off(t, *names):
    for n in names: place(t, n, 600, 600, 0)
W3 = ('hunter_stag', 'hunter_wolf', 'hunter_raven')
# 0: the three of them coming out of the mist
place(0, 'hunter_stag', 0.0, 5.4, 0); pose(0, 'hunter_stag', lSx=0.95, lSz=-0.1, rSx=0.15, neckX=-0.08)
place(0, 'hunter_wolf', 3.0, 1.0, -10); pose(0, 'hunter_wolf', lSx=0.55, lSz=-0.35, rSx=0.2, leanX=0.1, neckX=-0.1, neckY=0.1)
place(0, 'hunter_raven', -3.0, 1.2, 10); pose(0, 'hunter_raven', lSx=0.6, lSz=-0.25, rSx=0.1, neckX=-0.05, neckY=-0.1)
for n, w in (('b0', 'hunter_stag'), ('b1', 'hunter_wolf'), ('b2', 'hunter_raven')): bow(n, w, False)
shot([0.0, 3.0, -15.0], [0.0, 5.4, 3.0], 50)
# 1-3: one at a time
for k, (w, hy, dx) in enumerate((('hunter_stag', 6.4, -1.9), ('hunter_wolf', 5.9, 1.9), ('hunter_raven', 5.7, 2.2))):
    t = 2.0 * (k + 1)
    off(t, *W3); place(t, w, 0, 1.0, 0); pose(t, w, lSx=1.1, lSz=-0.28, rSx=0.2, neckX=-0.06, neckY=0.1 if dx < 0 else -0.1)
    shot([dx, hy - 0.9, -8.6], [0.0, hy - 0.35, 1.0], 47)
# 4: what Ren sees when he looks up: eyes in the dark, one bow already drawn
T = 8.0; off(T, *W3)
for w, name, q in (('hunter_stag', 'stag', 0.62), ('hunter_raven', 'raven', 0.55)):
    x, y, z = perch(name, q); place(T, w, x, z, 6 if w == 'hunter_stag' else -6, y); pose(T, w, lSx=1.25, lSz=0.05, rSx=1.2, rSz=-0.5, twist=0.3, leanX=0.12, neckX=-0.3)
place(T, 'hunter_wolf', -5.0, 3.4, 10); pose(T, 'hunter_wolf', lSx=0.9, lSz=-0.1, rSx=0.3, leanX=0.2, neckX=-0.1)
place(T, 'ren_marked', 1.2, -4.6, 180); pose(T, 'ren_marked', neckX=0.35, rSx=0.55, rSz=0.25)
act(T, 'fx', kind='ps', type='enigma', at={'actor': 'ren_marked', 'y': 3.2, 'f': 0.9, 'r': 1.6}, d=1.95, n=50)
shot([0.2, 3.0, -16.0], [-0.3, 7.0, 6.0], 58)
base.update(id='mood14', map='forest_test', actors=who, props=props, actions=sorted(A, key=lambda a: a['t']), shots=shots, duration=10.0, captions=[], captionChunks=[], sfx=[]); base.pop('voiceEnv', None)
if 'half' in sys.argv: base['frame'] = [540, 960]
json.dump(base, open('preview/.review/mood14.json', 'w'))
