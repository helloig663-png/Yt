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
s['props']['thp'] = {'model': 'poster_ren_whole', 'pos': [-4.6, 15.4, -30.12], 'yaw': 0, 'scale': 1.3, 'visible': True}
act(0, 'light', preset='bednight', d=0.01); act(0, 'grade', name='dread', d=0.01); act(0, 'lamps', k=1, d=0.01)
for n in ('curtL', 'curtR'): act(0, 'limb', prop='win', limb=n, scale=[0.34, 1, 1], d=0.01, ease='inout')
for k, (rx, rz, cam, look, fov, roll, f) in enumerate(((-6.55, -34.4, [-4.9, U + 3.5, -39.2], [-5.35, U + 4.95, -31.0], 56, 4, 'shock'), (-6.4, -34.8, [-5.2, U + 3.0, -39.0], [-5.3, U + 5.3, -31.0], 58, -4, 'scared'), (-5.2, -35.6, [-5.0, U + 4.2, -39.6], [-4.95, U + 5.0, -31.0], 58, 0, 'shock'))):
    t = 2.0 * k
    place(t, 'ren', rx, rz, 356 if k < 2 else 0, U - 0.2); act(t, 'face', actor='ren', face=f); pose(t, 'ren', rSx=0.9 if k < 2 else 0.3, rSz=-0.2, lSx=0.9 if k < 2 else 0.3, lSz=0.2, neckX=0.06)
    place(t, 'goldie', -4.6, -28.72, 0, 10.5 if k < 2 else 11.0); pose(t, 'goldie', rSx=2.3, rSz=0.12, lSx=2.2, lSz=-0.12)
lamp('l0', [-4.4, U + 7.0, -38.0], (255, 196, 140), 7, 9); lamp('l1', [-4.4, 18.6, -33.6], (190, 206, 255), 7, 9)
s.update(id='15_thumb', map='poster_town', captions=[], captionChunks=[], sfx=[], actions=sorted(A, key=lambda a: a['t']), shots=shots, duration=2.0 * len(shots)); s.pop('voiceEnv', None)
s['actors'] = {k: {**v, 'start': [2000, 600, 0]} for k, v in s['actors'].items() if k in ('ren', 'goldie')}
s['frame'] = [540, 960] if 'half' in sys.argv else [1080, 1920]
json.dump(s, open('preview/.review/thumb15.json', 'w'))
print(','.join('%.1f' % (2 * k + 1.6) for k in range(len(shots))))
