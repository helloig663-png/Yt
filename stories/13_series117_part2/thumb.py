"""thumbnail candidates (no captions): the state of the story at a moment, plus a few changes.
User rule: a thumbnail must never give the story away (the first one showed Kai's blank eyes and the memories leaving him). Show the QUESTION
of the episode (what is under that bandage?), never the twist (it erases memories), the ending or a face that only makes sense after it.
usage: thumb.py [half]  -> preview/.review/thumb13.json ; node preview/render.mjs --story preview/.review/thumb13.json --stills <printed times> --stillsDir <dir>"""
import json, sys
s = json.load(open('stories/13_series117_part2/story.json'))
HW, TW = -300.0, -470.0
base = [a for a in s['actions'] if a['t'] <= 0.02 and a['a'] not in ('light', 'grade')]
A, shots = [], []
def place(t, w, x, z, yaw, h=0.0): A.append({'t': t, 'a': 'place', 'actor': w, 'pos': [x, z], 'yaw': yaw, 'h': h})
def face(t, w, f): A.append({'t': t, 'a': 'face', 'actor': w, 'face': f})
def pose(t, w, **p): A.append({'t': t, 'a': 'anim', 'actor': w, 'name': 'pose', 'd': 1.9, 'pose': p, 'ramp': 0.01, 'snap': True, 'cut': True})
def ps(t, type_, at, **kw): A.append({'t': t, 'a': 'fx', 'kind': 'ps', 'type': type_, 'at': at, 'd': 1.95, **kw})
def cand(cam, look, fov, roll=0): k = len(shots); shots.append({'id': str(k), 't': 2.0 * k, 'd': 2.0, 'ease': 'linear', 'fov': [fov, fov], 'roll': [roll, roll], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
def light(t, p, g): A.extend([{'t': t, 'a': 'light', 'preset': p, 'd': 0.01}, {'t': t, 'a': 'grade', 'name': g, 'd': 0.01}])
def lamp(n, pos, color=(150, 84, 255), i=22, r=16): s['props'][n] = {'model': 'chalk_dot', 'pos': pos, 'yaw': 0, 'scale': 0.01, 'visible': True, 'glow': {'color': list(color), 'i': i, 'r': r, 'y': 0, 'halo': 0}}
# the bandaged hand for a thumbnail: the cloth itself is lit violet from inside, the mark shows clearly through it
import copy
RB = s['actors']['ren_blaze'] = copy.deepcopy(s['actors']['ren_glow'])
for l in RB['layers']:
    if l.get('img'): l.update(glow=1.0, c=[196, 150, 255]); l['emit'].update(i=1.5, r=6)
    elif not l.get('glow'): l['c'] = [round(v * k) for v, k in zip(l['c'], (0.66, 0.5, 0.9))]
def off(t, *who):
    for w in who: place(t, w, 2000, 600, 0)
def blaze(t, at, n=110, ring=0.75, hush=14):
    ps(t, 'enigma', at, n=n, ring=[ring, ring], size=[0.24, 0.04]); ps(t, 'hush', at, n=hush)

# 0: Ren shields his bandaged hand with his body and it glows anyway; Draven and Mr Sable stand right behind him, staring
t = 0.0; light(t, 'towerdim', 'violet'); DZ = 2.6      # (clear of the lantern over z -9: it put a white spot on his head)
place(t, 'ren_blaze', HW - 0.1, -6.0 + DZ, 30); face(t, 'ren_blaze', 'scared'); pose(t, 'ren_blaze', rSx=1.0, rSz=-0.2, lSx=0.35, lSz=0.1, neckX=0.02, neckY=-0.52, leanX=0.05)
place(t, 'draven', HW + 1.95, -2.0 + DZ, 0); face(t, 'draven', 'angry'); pose(t, 'draven', neckY=-0.1)
place(t, 'sable', HW - 2.1, 0.2 + DZ, 0); face(t, 'sable', 'neutral'); pose(t, 'sable', neckY=0.1)
blaze(t, [HW + 0.75, 3.5, -7.7 + DZ], n=80, ring=0.85, hush=6)
lamp('v0', [HW + 0.6, 4.4, -9.6 + DZ], i=1.3, r=8); lamp('v0b', [HW, 6.0, -4.2 + DZ], color=(214, 190, 255), i=4.4, r=10)
cand([HW + 0.1, 6.3, -14.2 + DZ], [HW + 0.0, 4.5, -5.6 + DZ], 40)
# 1: the same secret from closer: the glowing bandaged hand held up beside his face, Mr Sable watching from the dark behind him
t = 2.0; light(t, 'towerdim', 'violet'); off(t, 'draven')
place(t, 'ren_blaze', HW - 1.0, -6.0, 0); pose(t, 'ren_blaze', rSz=2.45, rSx=0.2, lSx=0.2, neckY=-0.3, neckX=0.05)
place(t, 'sable', HW + 0.75, 2.2, 0); pose(t, 'sable', neckY=0.05)
blaze(t, {'actor': 'ren_blaze', 'y': 5.5, 'f': 0.8, 'r': 2.1}, n=70, hush=8)
lamp('v1', [HW + 1.5, 7.2, -7.4], i=1.6, r=8)
cand([HW + 0.1, 5.4, -14.0], [HW + 0.05, 5.0, -5.0], 42)
# 2: "What are you hiding?": Draven has him by the arm, violet light breaks out from under the cloth
t = 4.0; off(t, 'sable'); light(t, 'towerdim', 'violet')
place(t, 'ren_blaze', HW - 1.75, -4.4, 300); face(t, 'ren_blaze', 'shock'); pose(t, 'ren_blaze', rSx=1.35, rSz=0.1, lSx=0.4, lSz=-0.5, leanX=-0.12, neckY=0.55)
place(t, 'draven', HW + 2.0, -4.4, 60); face(t, 'draven', 'angry'); pose(t, 'draven', rSx=0.6, lSx=1.4, lSz=0.05, leanX=0.12, neckY=-0.6)
blaze(t, [HW + 0.2, 3.9, -5.4], n=80, hush=8)
lamp('v2', [HW + 0.1, 4.6, -6.6], i=4.5, r=9)
cand([HW + 0.15, 5.4, -16.6], [HW + 0.15, 4.2, -4.4], 47, roll=-4)
# 3: Kai and the oldest Book of Paths, violet light on his face from the page that is missing
t = 6.0; off(t, 'ren_blaze', 'draven'); light(t, 'hallmoon', 'arcane')
s['props']['bookc']['visible'] = False; A.append({'t': 0.0, 'a': 'hide', 'prop': 'bookc'}); s['props']['bookq'].update(visible=True)
place(t, 'kai', TW, 21.4, 180); face(t, 'kai', 'shock'); pose(t, 'kai', lSx=1.2, lSz=-0.6, rSx=1.5, rSz=0.3, neckX=-0.12, leanX=0.05)
ps(t, 'enigma', [TW - 0.6, 4.1, 24.0], box=[1.0, 0.05, 0.7], ring=None, n=70, size=[0.12, 0.02], vel=[0, 1.0, 0], jit=0.3); ps(t, 'motes', [TW, 4.4, 24.0], box=[1.8, 0.4, 1.2], n=40)
lamp('v3', [TW - 0.4, 4.7, 23.8], i=3.0, r=9)
cand([TW + 1.9, 5.9, 28.6], [TW + 0.0, 4.7, 21.6], 44)
# the suit of armour right behind Mr Sable read as a helmet on his hat: the thumbnail has its own copy of the map without it (not in git)
m = json.load(open('shared/maps/academy.json'))
m['parts'] = [q for q in m['parts'] if not (q['name'].startswith('Arm') and abs(q['pos'][0] - HW) < 9 and q['pos'][2] > -2)]
json.dump(m, open('shared/maps/_thumb.json', 'w'), separators=(',', ':')); s['map'] = '_thumb'
s.update(id='13_thumb', captions=[], captionChunks=[], sfx=[], actions=sorted(base + A, key=lambda a: a['t']), shots=shots, duration=2.0 * len(shots))
if 'half' in sys.argv: s['frame'] = [540, 960]
json.dump(s, open('preview/.review/thumb13.json', 'w'))
print(','.join('%.1f' % (2 * k + 1.6) for k in range(len(shots))))
