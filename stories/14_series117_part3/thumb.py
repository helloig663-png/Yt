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
# 0: Ren runs at us, looking back over his shoulder; the pack behind him; the god over the castle
t = 0.0
place(t, 'ren_glow', 0.7, -12.6, 8); face(t, 'ren_glow', 'scared'); pose(t, 'ren_glow', rHx=0.95, lHx=-0.9, rSx=1.2, rSz=0.25, lSx=-0.7, leanX=-0.1, neckY=-0.12, neckX=0.05)
for w, x, z, yw in (('draven', -2.7, -3.4, -6), ('smash1', 3.9, -2.8, 6), ('smash2', -6.4, 1.4, -8), ('s_dest3', 7.6, 1.8, 8)):
    place(t, w, x, z, yw); face(t, w, 'angry'); pose(t, w, rHx=0.8, lHx=-0.8, rSx=0.9, lSx=-0.6, leanX=-0.16); burn(t, w, -1.6 if w == 'draven' else 1.6)
lamp('k0', [-1.0, 7.4, -17.0], i=16, r=12)
cand([0.9, 2.5, -20.2], [0.3, 9.6, 10.0], 74)
# 1: his face big, the god right over his head, Draven's grin behind him
t = 2.0; off(t, 'smash1', 'smash2', 's_dest3')
place(t, 'ren_glow', 1.5, -12.4, 14); face(t, 'ren_glow', 'shock'); pose(t, 'ren_glow', rSx=1.5, rSz=-0.35, lSx=0.3, neckX=0.1)
place(t, 'draven', -2.4, -7.0, -8); face(t, 'draven', 'smug'); pose(t, 'draven', lSz=-0.5, neckX=0.02); burn(t, 'draven', -1.8)
ps(t, 'enigma', {'actor': 'ren_glow', 'y': 3.6, 'f': 1.5, 'r': 0.8}, n=50, ring=[0.6, 0.6])
cand([0.2, 2.9, -19.6], [-0.2, 10.4, 10.0], 72)
# 2: low, from behind Ren: he stands alone in front of the thing in the sky
t = 4.0; off(t, 'draven')
place(t, 'ren_glow', 0.0, -9.0, 180); pose(t, 'ren_glow', rSz=0.45, lSz=-0.45, neckX=0.35)
cand([0.5, 1.6, -16.4], [0.0, 20.0, 40.0], 72)
s.update(id='14_thumb', map='_p3_r_front', captions=[], captionChunks=[], sfx=[], actions=sorted(base + A, key=lambda a: a['t']), shots=shots, duration=2.0 * len(shots))
s['actors'] = {k: v for k, v in s['actors'].items() if k in ALL}; s['actions'] = [a for a in s['actions'] if a.get('actor') is None or a['actor'] in ALL]
if 'half' in sys.argv: s['frame'] = [540, 960]
json.dump(s, open('preview/.review/thumb14.json', 'w'))
print(','.join('%.1f' % (2 * k + 1.6) for k in range(len(shots))))
