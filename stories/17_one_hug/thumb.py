"""thumbnail candidates (no captions). User rule: never spoil the story. The question of this one: why is the old man not cold?
Not shown: any mitten, the golden frame, Mom, the girl, who saves Ren.   usage: thumb.py [half] -> preview/.review/thumb17.json, prints the still times"""
import json, sys
s = json.load(open('stories/17_one_hug/story.json')); A, shots, P = [], [], {}
def act(t, a, **k): A.append({'t': t, 'a': a, **k})
def who(t, w, x, z, yaw, h=0.0, f='cry', **p): act(t, 'place', actor=w, pos=[x, z], yaw=yaw, h=h); act(t, 'face', actor=w, face=f); act(t, 'anim', actor=w, name='pose', d=1.95, pose=p, ramp=0.01, snap=True, cut=True)
def cand(cam, look, fov, roll=0): k = len(shots); shots.append({'id': str(k), 't': 2.0 * k, 'd': 2.0, 'ease': 'linear', 'fov': [fov, fov], 'roll': [roll, roll], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
def prop(t, n, model, pos=None, yaw=0, scale=1.0, hold=None, **k):
    P[n] = {'model': model, 'pos': pos or [2000, 0, 0], 'yaw': yaw, 'scale': scale, 'visible': False, **k}
    act(t, 'attach', prop=n, **hold, scale=scale) if hold else act(t, 'place', prop=n, pos=pos, yaw=yaw); act(t, 'show', prop=n); act(t + 1.97, 'hide', prop=n)
def lamp(t, n, pos, c, i, r): prop(t, n, 'chalk_dot', pos, 0, 0.01, glow={'color': list(c), 'i': i, 'r': r, 'y': 0, 'halo': 0})
def tears(t, w, up=0, big=1.8):                                                 # big drops that run out of the eyes and fall
    for r in (-0.27, 0.27): act(t, 'fx', kind='ps', type='crowns', at={'actor': w, 'y': 4.6, 'f': 0.72, 'r': r}, d=1.95, n=round(9 * big), box=[0.05, 0.02, 0.02], vel=[0.5 if r > 0 else -0.5, 0.1, 0], jit=0.12, g=-7, size=[0.1 * big ** 0.5, 0.085 * big ** 0.5], cols=[[0.2, 0.6, 1.0]], life=[0.62, 0.78], op=0.95, add=0.0, stretch=0.03)
def heart(t, n, w, kind, z, s=0.9, **k): prop(t, n, 'hug_' + kind, hold=dict(actor=w, bone='torso', offset=[0, 0.42, z], rot=[0, 0, 0]), scale=s, **k)
def storm(t, n=2200): act(t, 'fx', kind='ps', type='dust', at=[0, 0, 0], d=1.95, n=n, field=[24, 14, 24], vel=[15, -5, 3.5], jit=1.6, turb=0.8, tf=1.4, size=[0.16, 0.16], cols=[[1, 1, 1], [0.88, 0.94, 1]], op=0.95, add=0)
for k in range(3):
    t = 2.0 * k; act(t, 'light', preset='blizzard', d=0.01); act(t, 'lamps', k=1, d=0.01); act(t, 'grade', name='auto', d=0.01); storm(t); prop(t, f'df{k}', 'door_finch', [-1.9, 0.62, 30.45], 0); act(t, 'warm', actor='finch', r=6.5, d=0.01)
    rx, rz, fx_, fz = [(1.0, 11.0, -2.3, 18.6), (1.0, 10.6, -2.0, 17.6), (0.8, 11.2, -2.1, 17.6)][k]
    who(t, 'ren_frozen', rx, rz, (10, 12, 8)[k], 0, 'scared', rSx=0.25, lSx=0.25, rSz=-0.12, lSz=0.12, neckX=0.02); heart(t, f'hr{k}', 'ren_frozen', 'out', -0.57)
    who(t, 'finch', fx_, fz, (-10, -10, -10)[k], 0, 'happy', rSx=1.75, rSz=-0.1, lSx=0.15); heart(t, f'hf{k}', 'finch', 'full', -0.68, 1.15, glow={'color': [255, 176, 80], 'i': 2.5, 'r': 8, 'y': 0, 'halo': 1.2})
    prop(t, f'c{k}', 'ice_cone', hold=dict(actor='finch', bone='rhand', offset=[0, -0.18, -0.34], rot=[-82, 0, 0]), scale=0.95); act(t, 'fx', kind='ps', type='steam', at=[fx_, 5.6, fz + 0.2], d=1.95, n=18, box=[1.0, 0.1, 0.4], size=[0.5, 1.8], op=0.35)
    lamp(t, f'a{k}', [fx_ - 0.2, 4.6, fz - 2.6], (255, 176, 90), 2.6, 10); lamp(t, f'b{k}', [rx - 1.2, 5.4, rz - 4.2], (150, 200, 255), 5, 9)
    cand(*[([-0.2, 4.9, 2.6], [-0.25, 4.35, 14.0], 50, 3), ([-0.3, 3.7, 2.4], [-0.2, 4.45, 14.0], 52, 4), ([-0.45, 5.0, 2.2], [-0.45, 4.15, 14.0], 41, 2)][k])
ACT = {a['actor'] for a in A if 'actor' in a}
s.update(id='17_thumb', map='hug_street', props=P, captions=[], captionChunks=[], sfx=[], actions=sorted(A, key=lambda a: a['t']), shots=shots, duration=2.0 * len(shots)); s.pop('voiceEnv', None)
s['actors'] = {k: {**v, 'start': [2000, 600, 0]} for k, v in s['actors'].items() if k in ACT}
s['frame'] = [540, 960] if 'half' in sys.argv else [1080, 1920]
json.dump(s, open('preview/.review/thumb17.json', 'w')); print(','.join('%.1f' % (2 * k + 1.6) for k in range(len(shots))))
