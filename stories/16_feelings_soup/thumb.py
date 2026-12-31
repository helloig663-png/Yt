"""thumbnail candidates (no captions). User rule: never spoil the story. The question of this one: why is a whole school crying over soup?
Not shown: Mr Cobb, the bucket, the hospital, the empty pot.   usage: thumb.py [half] -> preview/.review/thumb16.json, prints the still times"""
import json, sys
s = json.load(open('stories/16_feelings_soup/story.json')); A, shots, P = [], [], {}
def act(t, a, **k): A.append({'t': t, 'a': a, **k})
def who(t, w, x, z, yaw, h=0.0, f='cry', **p): act(t, 'place', actor=w, pos=[x, z], yaw=yaw, h=h); act(t, 'face', actor=w, face=f); act(t, 'anim', actor=w, name='pose', d=1.95, pose=p, ramp=0.01, snap=True, cut=True)
def cand(cam, look, fov, roll=0): k = len(shots); shots.append({'id': str(k), 't': 2.0 * k, 'd': 2.0, 'ease': 'linear', 'fov': [fov, fov], 'roll': [roll, roll], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
def prop(t, n, model, pos=None, yaw=0, scale=1.0, hold=None, **k):
    P[n] = {'model': model, 'pos': pos or [2000, 0, 0], 'yaw': yaw, 'scale': scale, 'visible': False, **k}
    act(t, 'attach', prop=n, **hold, scale=scale) if hold else act(t, 'place', prop=n, pos=pos, yaw=yaw); act(t, 'show', prop=n); act(t + 1.97, 'hide', prop=n)
def lamp(t, n, pos, c, i, r): prop(t, n, 'chalk_dot', pos, 0, 0.01, glow={'color': list(c), 'i': i, 'r': r, 'y': 0, 'halo': 0})
def tears(t, w, up=0, big=1.8):                                                 # big drops that run out of the eyes and fall
    for r in (-0.27, 0.27): act(t, 'fx', kind='ps', type='crowns', at={'actor': w, 'y': 4.6, 'f': 0.72, 'r': r}, d=1.95, n=round(9 * big), box=[0.05, 0.02, 0.02], vel=[0.5 if r > 0 else -0.5, 0.1, 0], jit=0.12, g=-7, size=[0.1 * big ** 0.5, 0.085 * big ** 0.5], cols=[[0.2, 0.6, 1.0]], life=[0.62, 0.78], op=0.95, add=0.0, stretch=0.03)
OFFS = lambda t, *W: [act(t, 'place', actor=w, pos=[2000, 600], yaw=0, h=0) for w in W]
R = dict(rSx=1.0, rSz=-0.2, lSx=1.0, lSz=0.2); TR = lambda w: dict(actor=w, bone='torso', offset=[0, -0.42, -1.72], rot=[0, 180, 0])
for k in range(3):
    t = 2.0 * k; act(t, 'light', preset='lunchsad', d=0.01); act(t, 'lamps', k=0.6, d=0.01); act(t, 'grade', name='cozy', d=0.01)
    if k < 2:                                                      # Wednesday: raincoats, trays, crying, the soup glows
        ap = [('ren_rain', 0, -3.4, 2), ('tyler_rain', 3.5, 0.8, 12), ('zuri_rain', -3.4, 0.4, 350), ('briggs_rain', 0.9, 4.8, 4), ('mei_rain', -4.6, 5.2, 352), ('omar_rain', 5.4, 5.6, 10)]
        for q, (w, x, z, y) in enumerate(ap):
            who(t, w, x, z, y, 0, 'cry', **R, neckX=-0.04 if q else 0.02); prop(t, f'y{k}{q}', 'tray_sad', hold=TR(w), scale=0.92); tears(t, w)
        for q, (x, z, c) in enumerate(((0.2, -7.4, 0.95), (3.8, -4.2, 0.7), (-3.9, -4.0, 0.7), (-1.6, 1.6, 0.8), (2.4, 3.0, 0.7))): prop(t, f'p{k}{q}', 'puddle', [x, 0.215, z], 40 * q, c)
        lamp(t, f'a{k}', [0.5, 4.3, -6.3], (110, 190, 255), 9, 7); lamp(t, f'b{k}', [-2.6, 6.4, -7.6], (255, 226, 190), 4, 12)
        cand(*(([0.7, 5.5, -10.3], [0.1, 4.0, -2.6], 52, 0) if k == 0 else ([-0.9, 4.0, -9.3], [0.15, 4.35, -2.4], 60, 5)))
    else:                                                          # one bowl, one face
        OFFS(t, 'ren_rain', 'tyler_rain', 'zuri_rain', 'briggs_rain', 'mei_rain', 'omar_rain'); S_ = dict(rHx=1.5, lHx=1.5, rSx=0.15, lSx=0.15)
        who(t, 'ren', 9.5, 3.2, 0, 0.05, 'cry', **S_)
        for w, x, z, y, h in (('briggs', 12.35, 9.6, 14, 0.4), ('bully1', 6.75, 9.2, 346, 0.7)):
            who(t, w, x, z, y, h, 'cry', rSx=0.4, lSx=0.4); tears(t, w, 0, 1.4)
        tears(t, 'ren', 0, 2.6); prop(t, 'bb', 'bowl_sad', [9.5, 3.2, 1.25], 0, 1.7); lamp(t, 'c', [9.5, 4.5, 0.9], (60, 150, 255), 7, 5); lamp(t, 'd', [6.8, 6.6, -2.0], (255, 226, 190), 3.5, 12)
        cand([9.7, 5.5, -1.9], [9.5, 4.35, 3.0], 58, 0)
ACT = {a['actor'] for a in A if 'actor' in a}
s.update(id='16_thumb', map='soup_school', props=P, captions=[], captionChunks=[], sfx=[], actions=sorted(A, key=lambda a: a['t']), shots=shots, duration=2.0 * len(shots)); s.pop('voiceEnv', None)
s['actors'] = {k: {**v, 'start': [2000, 600, 0]} for k, v in s['actors'].items() if k in ACT}
s['frame'] = [540, 960] if 'half' in sys.argv else [1080, 1920]
json.dump(s, open('preview/.review/thumb16.json', 'w')); print(','.join('%.1f' % (2 * k + 1.6) for k in range(len(shots))))
