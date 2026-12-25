"""thumbnail candidates (no captions), all in the red courtyard. User rule: never spoil the story. The question of this episode: the sky turned red and something up there wants him.
Not shown: the seventh Path, the key, what happens to Mr Sable, the hunters.   usage: thumb.py [half] -> preview/.review/thumb14.json, prints the still times"""
import json, sys
s = json.load(open('stories/14_series117_part3/story.json'))
base = [a for a in s['actions'] if a['t'] <= 0.02 and a['a'] not in ('light', 'grade', 'place', 'face', 'anim', 'fx', 'walk', 'turn', 'meteors')]
A, shots = [], []
def place(t, w, x, z, yaw, h=0.0): A.append({'t': t, 'a': 'place', 'actor': w, 'pos': [x, z], 'yaw': yaw, 'h': h})
def face(t, w, f): A.append({'t': t, 'a': 'face', 'actor': w, 'face': f})
def pose(t, w, **p): A.append({'t': t, 'a': 'anim', 'actor': w, 'name': 'pose', 'd': 1.9, 'pose': p, 'ramp': 0.01, 'snap': True, 'cut': True})
def ps(t, type_, at, **kw): A.append({'t': t, 'a': 'fx', 'kind': 'ps', 'type': type_, 'at': at, 'd': 1.95, **kw})
def cand(cam, look, fov, roll=0): k = len(shots); shots.append({'id': str(k), 't': 2.0 * k, 'd': 2.0, 'ease': 'linear', 'fov': [fov, fov], 'roll': [roll, roll], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
def lamp(n, pos, color=(255, 214, 180), i=22, r=16): s['props'][n] = {'model': 'chalk_dot', 'pos': pos, 'yaw': 0, 'scale': 0.01, 'visible': True, 'glow': {'color': list(color), 'i': i, 'r': r, 'y': 0, 'halo': 0}}
FIRE = [[1, 0.6, 0.2], [1, 0.36, 0.1], [1, 0.86, 0.5]]
ALL = ['ren_glow', 'draven', 'smash1', 'smash2', 's_dest3', 'c3', 'c4']
def off(t, *who):
    for w in who: place(t, w, 2000, 600, 0)
def burn(t, w, side=1.6): ps(t, 'embers', {'actor': w, 'y': 2.4, 'f': 0.2, 'r': side}, n=40, box=[0.3, 0.4, 0.3], size=[0.16, 0.03]); ps(t, 'flame', {'actor': w, 'y': 2.4, 'f': 0.3, 'r': side}, n=16, box=[0.25, 0.4, 0.25], size=[0.34, 0.05])
A += [{'t': 0, 'a': 'light', 'preset': 'redsky', 'd': 0.01}, {'t': 0, 'a': 'grade', 'name': 'crimson', 'd': 0.01}, {'t': 0, 'a': 'meteors', 'k': 1.6, 'd': 0.01}, {'t': 0, 'a': 'show', 'prop': 'sov'}, {'t': 0, 'a': 'lamps', 'k': 0, 'd': 0.01}]
# the bandaged hand: the cloth itself is lit violet from inside, the mark shows through it (like the thumbnail of Part 2)
import copy
RB = s['actors']['ren_blaze'] = copy.deepcopy(s['actors']['ren_glow'])
for l in RB['layers']:
    if l.get('img'): l.update(glow=1.0, c=[196, 150, 255]); l['emit'].update(i=1.5, r=6)
    elif not l.get('glow'): l['c'] = [round(v * k) for v, k in zip(l['c'], (0.66, 0.5, 0.9))]
ALL.append('ren_blaze')
def blaze(t, at, n=60, ring=0.7, hush=6): ps(t, 'enigma', at, n=n, ring=[ring, ring], size=[0.24, 0.04]); ps(t, 'hush', at, n=hush)
# his arm goes up between him and the god: the violet mark glowing through the bandage against the burning one in the sky; Draven grins behind him
for k, (f_, dy) in enumerate((('scared', 0.0), ('shock', 0.25))):
    t = 2.0 * k
    place(t, 'ren_blaze', 0.45, -13.5, 4); face(t, 'ren_blaze', f_); pose(t, 'ren_blaze', rSz=2.72, rSx=0.2, lSx=-0.15, lSz=0.0, neckX=0.1, neckY=-0.2)
    place(t, 'draven', -4.5, -7.6, -10); face(t, 'draven', 'smug'); pose(t, 'draven', lSz=-0.5, neckX=0.02); burn(t, 'draven', -1.8)
    blaze(t, {'actor': 'ren_blaze', 'y': 5.4, 'f': 0.8, 'r': 2.2}, n=46, hush=5)
    lamp(f'k{k}', [-1.6, 6.2, -18.2], i=9, r=10)
    cand([0.1, 2.7, -21.6], [-0.25, 9.4 + dy, 10.0], 68)
m = json.load(open('shared/maps/_p3_r_front.json')); m['particles'] = [p for p in m['particles'] if p.get('type') not in ('leaves', 'ash')]; json.dump(m, open('shared/maps/_p3_r_thumb.json', 'w'))      # no dark flecks on his shirt
s.update(id='14_thumb', map='_p3_r_thumb', captions=[], captionChunks=[], sfx=[], actions=sorted(base + A, key=lambda a: a['t']), shots=shots, duration=2.0 * len(shots))
s['actors'] = {k: {**v, 'start': [2000, 600, 0]} for k, v in s['actors'].items() if k in ALL}; s['actions'] = [a for a in s['actions'] if a.get('actor') is None or a['actor'] in ALL]
if 'half' in sys.argv: s['frame'] = [540, 960]
json.dump(s, open('preview/.review/thumb14.json', 'w'))
print(','.join('%.1f' % (2 * k + 1.6) for k in range(len(shots))))
