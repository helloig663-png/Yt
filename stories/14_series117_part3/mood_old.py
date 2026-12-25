"""mood picture of the three Enigmata kids in the flashback look -> preview/.review/mood_old.json; render: --stills 1.4,3.4,5.4,7.4"""
import json, sys
C = json.load(open('stories/series117/cast_actors.json'))
base = json.load(open('stories/13_series117_part2/story.json'))
A, shots, props = [], [], {}
act = lambda t, a, **k: A.append({'t': t, 'a': a, **k})
def pose(t, w, **p): act(t, 'anim', actor=w, name='pose', d=9, pose=p, ramp=0.01, snap=True)
def held(n, model, who, off, rot, scale): props[n] = {'model': model, 'scale': scale, 'attach': {'actor': who, 'bone': 'lhand', 'offset': off, 'rot': rot}}
def shot(cam, look, fov): k = len(shots); shots.append({'id': str(k), 't': 2.0 * k, 'd': 2.0, 'ease': 'linear', 'fov': [fov, fov], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
who = {k: {**C[k], 'start': [500, 500, 0]} for k in ('eni_girl', 'eni_boy', 'eni_little')}
act(0, 'light', preset='day', d=0.01); act(0, 'grade', name='academy', d=0.01)
if 'plain' not in sys.argv:
    act(0, 'grade', name='longago', d=0.01); act(0, 'flashback', on=True)
for w, x, z, yaw, f in (('eni_girl', 0.1, -2.6, 0, 'serious'), ('eni_boy', -2.7, -5.2, 12, 'serious'), ('eni_little', 2.5, -6.4, -10, 'serious')):
    act(0, 'place', actor=w, pos=[x, z], yaw=yaw, h=0.0); act(0, 'face', actor=w, face=f)
pose(0, 'eni_girl', rSz=2.75, rSx=0.15, neckY=0.05); pose(0, 'eni_boy', lSx=1.75, lSz=0.1, rSz=0.16, neckZ=0.0); pose(0, 'eni_little', lSx=1.15, lSz=0.42, rSz=0.1, neckX=0.1)
held('cards', 'eye_cards', 'eni_boy', [0, -0.02, 0.12], [-100, 0, 0], 1.25); held('doll', 'eni_doll', 'eni_little', [0.3, 0.1, -0.62], [-66, 0, 0], 1.25)
act(0, 'fx', kind='ps', type='enigma', at={'actor': 'eni_girl', 'y': 6.2, 'f': 0.4, 'r': 1.7}, d=8, n=46); act(0, 'fx', kind='ps', type='motes', at=[0, 4, -5], box=[4, 2.5, 2], d=8, n=50)
shot([-0.1, 3.7, -20.6], [-0.1, 3.7, -4.0], 50); shot([1.4, 5.0, -10.6], [0.35, 4.7, -2.6], 44); shot([-2.0, 4.4, -13.6], [-3.5, 4.0, -5.2], 46); shot([1.4, 3.4, -13.4], [2.55, 3.0, -6.4], 42)
base.update(id='mood_old', map='look_demo', actors=who, props=props, actions=sorted(A, key=lambda a: a['t']), shots=shots, duration=8.0, captions=[], captionChunks=[], sfx=[]); base.pop('voiceEnv', None)
json.dump(base, open('preview/.review/mood_old.json', 'w'))
