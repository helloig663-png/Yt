"""thumbnail candidates (no captions). User rule: never spoil the story. The question of this one: whose hands put MY face on my window?
Not shown: the bottom line, Sheriff Barlow, Goldie, the hat.   usage: thumb.py [half] -> preview/.review/thumb15.json, prints the still times"""
import json, sys
s = json.load(open('stories/15_missing_posters/story.json')); U = 11.6
A, shots = [], []
def act(t, a, **k): A.append({'t': t, 'a': a, **k})
def place(t, w, x, z, yaw, h): act(t, 'place', actor=w, pos=[x, z], yaw=yaw, h=h)
def pose(t, w, **p): act(t, 'anim', actor=w, name='pose', d=1.95, pose=p, ramp=0.01, snap=True, cut=True)
def cand(cam, look, fov, roll=0): k = len(shots); shots.append({'id': str(k), 't': 2.0 * k, 'd': 2.0, 'ease': 'linear', 'fov': [fov, fov], 'roll': [roll, roll], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
def lamp(n, pos, color=(170, 194, 255), i=6, r=10): s['props'][n] = {'model': 'chalk_dot', 'pos': pos, 'yaw': 0, 'scale': 0.01, 'visible': True, 'glow': {'color': list(color), 'i': i, 'r': r, 'y': 0, 'halo': 0}}
s['props'] = {k: v for k, v in s['props'].items() if k in ('win', 'rdoor', 'ck859')}
def poster(n, pos, scale=1.0, roll=0, model='poster_ren', yaw=0): s['props'][n] = {'model': model, 'pos': [2000, 0, 0], 'visible': False}; return dict(prop=n, pos=pos, yaw=yaw, roll=roll, scale=scale, pitch=0)
for n in ('curtL', 'curtR'): act(0, 'limb', prop='win', limb=n, scale=[0.34, 1, 1], d=0.01, ease='inout')
# 0, 1: the street at night, a wall of him behind him; 2: his window, two hands press his poster on the glass
X = 14.6; WALL = [(X + 3.3, 6.1, 1.2, 5), (X + 0.15, 6.35, 1.3, -4), (X - 3.1, 6.05, 1.2, 6), (X + 3.2, 2.9, 1.2, -6), (X + 0.2, 3.0, 1.2, 4), (X - 3.2, 2.85, 1.2, -4), (X + 6.3, 6.2, 1.2, -5), (X - 6.2, 6.2, 1.2, -3), (X + 6.3, 3.0, 1.2, 4), (X - 6.3, 3.0, 1.2, 5)]
for k in range(3):
    t = 2.0 * k
    if k < 2:
        act(t, 'light', preset='postnight', d=0.01); act(t, 'grade', name='dread', d=0.01); act(t, 'lamps', k=1, d=0.01)
        for q, (x, y, sc, r) in enumerate(WALL):
            act(t, 'place', **poster(f'w{q}', [x, y, 13.24 - 0.02 * (q % 3)], sc, r)); act(t, 'show', prop=f'w{q}')
        place(t, 'ren', X - (0 if k == 0 else 0.9), 7.9, 2 if k == 0 else 348, -0.75); act(t, 'face', actor='ren', face='shock' if k == 0 else 'scared'); pose(t, 'ren', rSz=0.12, lSz=-0.12, neckX=0.05)
        lamp(f'a{k}', [2000, 0, 0]); act(t, 'place', prop=f'a{k}', pos=[X + 1.6, 6.6, 4.4], yaw=0)
        s['props'][f'a{k}']['glow'].update(color=[255, 206, 150], i=15, r=13); place(t, 'goldie', 2000, 600, 0, 0)
        cand([X + (0.2 if k == 0 else 0.6), 4.9, 2.5], [X, 4.65, 13.0], 57, 0 if k == 0 else 5)
    else:
        for q in range(len(WALL)): act(t, 'hide', prop=f'w{q}')
        for q in range(2): act(t, 'hide', prop=f'a{q}')
        act(t, 'light', preset='bednight', d=0.01)
        act(t, 'place', **poster('thp', [-5.0, 15.35, -30.12], 0.95, 0, 'poster_ren_whole')); act(t, 'show', prop='thp')
        place(t, 'ren', -5.0, -35.0, 2, U - 2.75); act(t, 'face', actor='ren', face='shock'); pose(t, 'ren', rSz=0.1, lSz=-0.1, neckX=0.12)
        place(t, 'goldie', -5.0, -28.72, 0, 10.6); pose(t, 'goldie', rSx=2.3, rSz=0.1, lSx=2.2, lSz=-0.1)
        lamp('l0', [2000, 0, 0], (255, 196, 140), 4, 7); act(t, 'place', prop='l0', pos=[-3.6, U + 5.2, -37.6], yaw=0)
        cand([-4.9, 16.4, -38.6], [-5.0, 14.9, -31.0], 56, 0)
s.update(id='15_thumb', map='poster_town', captions=[], captionChunks=[], sfx=[], actions=sorted(A, key=lambda a: a['t']), shots=shots, duration=2.0 * len(shots)); s.pop('voiceEnv', None)
s['actors'] = {k: {**v, 'start': [2000, 600, 0]} for k, v in s['actors'].items() if k in ('ren', 'goldie')}
s['frame'] = [540, 960] if 'half' in sys.argv else [1080, 1920]
json.dump(s, open('preview/.review/thumb15.json', 'w'))
print(','.join('%.1f' % (2 * k + 1.6) for k in range(len(shots))))
