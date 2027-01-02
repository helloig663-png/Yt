"""thumbnail candidates (no captions). User rule: never spoil the story. The question of this one: what is in that black sack, and why does nothing grow behind him?
Not shown: flowers in the sack, the map, Mr Moss kind.   usage: thumb.py [half] -> preview/.review/thumb18.json, prints the still times"""
import json, sys, random, math
sys.path[:0] = ['stories/18_kind_flowers']
import flowers as Fl
s = json.load(open('stories/18_kind_flowers/story.json')); A, shots, P, B = [], [], {}, []
def act(t, a, **k): A.append({'t': t, 'a': a, **k})
def who(t, w, x, z, yaw, h=0.0, f='sad', **p): act(t, 'place', actor=w, pos=[x, z], yaw=yaw, h=h); act(t, 'face', actor=w, face=f); act(t, 'anim', actor=w, name='pose', d=1.95, pose=p, ramp=0.01, snap=True, cut=True)
def prop(t, n, model, pos=None, yaw=0, scale=1.0, hold=None, **k):
    P[n] = {'model': model, 'pos': pos or [2000, 0, 0], 'yaw': yaw, 'scale': scale, 'visible': False, **k}
    act(t, 'attach', prop=n, **hold, scale=scale) if hold else act(t, 'place', prop=n, pos=pos, yaw=yaw); act(t, 'show', prop=n); act(t + 1.97, 'hide', prop=n)
def lamp(t, n, pos, c, i, r): prop(t, n, 'chalk_dot', pos, 0, 0.01, glow={'color': list(c), 'i': i, 'r': r, 'y': 0, 'halo': 0})
def grow(t, L):
    R = random.Random(4)
    for b in L:
        b = (list(b) + [None] * 14)[:14]; b[7], b[8], b[9], b[10], b[11], b[12], b[13] = None, t + 1.98, 0, 0, t, True, t; B.append(b); g = list(b); g[5], g[6], g[4] = 'turf', None, 0.95 * b[4]; R.random() < 0.8 and B.append(g)
C = [([-2.0, 4.9, 1.1], [7.0, 5.1, 0.55], 54, 3)]
for k, (c, l, fov, roll) in enumerate(C):
    t = 2.0 * k; act(t, 'light', preset='kindnight', d=0.01); act(t, 'grade', name='auto', d=0.01)
    who(t, 'ren', 6.4, 1.95, 84, 0, 'scared', rSx=1.3, rSz=0.02, lSx=0.1, neckY=0.1); prop(t, f'd{k}', 'fl_daisy', hold=dict(actor='ren', bone='rhand', offset=[0, -0.95, -0.35], rot=[-92, 0, 0]), scale=1.05, glow={'color': [255, 236, 170], 'i': 3, 'r': 9, 'y': 0.8, 'halo': 0.0})
    who(t, 'moss', 11.8, -1.5, 78, 0.0, 'angry', rSx=0.25, lSx=0.3, leanX=-0.1, neckX=-0.12); act(t, 'attach', prop=f's{k}', actor='moss', bone='torso', offset=[-2.55, 3.05, 0.9], rot=[0, 0, 0], scale=1.35); P[f's{k}'] = {'model': 'sack_slung', 'pos': [2000, 0, 0], 'yaw': 0, 'scale': 1.35, 'visible': False}; act(t, 'show', prop=f's{k}'); act(t + 1.97, 'hide', prop=f's{k}'); act(t, 'anim', actor='moss', name='pose', d=1.95, pose={'lSx': 3.45, 'lSz': -0.3, 'rSx': 0.3}, ramp=0.01, snap=True, cut=True)
    grow(t, Fl.meadow([1.6, 10.0, -5.5, 6.5], 110, seed=12 + k, size=0.85, sun=0.03, keep=lambda x, z: math.hypot(x - 6.4, z - 2.1) > 1.9 and x > 2.4))
    lamp(t, f'a{k}', [3.4, 6.0, 3.4], (255, 222, 170), 2.4, 10); lamp(t, f'b{k}', [14.6, 8.0, -4.6], (130, 170, 255), 22, 12); lamp(t, f'c{k}', [10.2, 3.2, -1.6], (150, 190, 255), 5, 8)
    act(t, 'fx', kind='ps', type='twinkle', at=[6.0, 4.6, 0.4], d=1.95, n=12, box=[1.2, 1.2, 1.2]); shots.append({'id': str(k), 't': t, 'd': 2.0, 'ease': 'linear', 'fov': [fov, fov], 'roll': [roll, roll], 'from': {'pos': c, 'look': l}, 'to': {'pos': c, 'look': l}})
ACT = {a['actor'] for a in A if 'actor' in a}
s.update(id='18_thumb', map='kind_street', props=P, captions=[], captionChunks=[], sfx=[], actions=sorted(A, key=lambda a: a['t']), shots=shots, duration=2.0 * len(shots), blooms=B); s.pop('voiceEnv', None); s.pop('bloomsBy', None)
s['actors'] = {k: {**v, 'start': [2000, 600, 0]} for k, v in s['actors'].items() if k in ACT}
s['actors']['moss']['scale'] = 1.42                                                # he looms
s['frame'] = [540, 960] if 'half' in sys.argv else [1080, 1920]
json.dump(s, open('preview/.review/thumb18.json', 'w')); print(','.join('%.1f' % (2 * k + 1.6) for k in range(len(shots))))
