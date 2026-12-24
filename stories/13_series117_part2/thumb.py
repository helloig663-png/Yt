"""thumbnail candidates (no captions): the state of the story at a moment, plus a few changes.
-> preview/.review/thumb13.json ; node preview/render.mjs --story preview/.review/thumb13.json --stills <printed times> --stillsDir <dir>"""
import json
s = json.load(open('stories/13_series117_part2/story.json'))
HW, TW = -300.0, -470.0
sh = lambda k: [x for x in s['shots'] if x['id'].split()[0] == k][0]
base = [a for a in s['actions'] if a['t'] <= 0.02]
A, shots = [], []
VIO = [[0.72, 0.36, 1.0], [0.9, 0.7, 1.0], [0.5, 0.2, 0.95]]
def place(t, w, x, z, yaw, h=0.0): A.append({'t': t, 'a': 'place', 'actor': w, 'pos': [x, z], 'yaw': yaw, 'h': h})
def face(t, w, f): A.append({'t': t, 'a': 'face', 'actor': w, 'face': f})
def pose(t, w, **p): A.append({'t': t, 'a': 'anim', 'actor': w, 'name': 'pose', 'd': 1.9, 'pose': p, 'ramp': 0.01, 'snap': True, 'cut': True})
def ps(t, type_, at, **kw): A.append({'t': t, 'a': 'fx', 'kind': 'ps', 'type': type_, 'at': at, 'd': 1.95, **kw})
def cand(k, cam, look, fov): shots.append({'id': str(k), 't': 2.0 * k, 'd': 2.0, 'ease': 'linear', 'fov': [fov, fov], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
def light(t, p, g): A.extend([{'t': t, 'a': 'light', 'preset': p}, {'t': t, 'a': 'grade', 'name': g, 'd': 0.01}])
def off(t, *who):
    for w in who: place(t, w, 2000, 600, 0)
# 0: Kai's blank eyes in front, Ren behind with the blazing mark turned to us, the memories streaming from Kai into the mark
t = 0.0; light(t, 'hallday', 'violet')
place(t, 'kai', TW + 1.55, -4.6, 0); face(t, 'kai', 'blank'); pose(t, 'kai', neckX=0.05, neckY=-0.08, lSx=0.1, lSz=0.0, rSz=0.0)
place(t, 'ren_marked', TW - 2.5, -1.4, 0); face(t, 'ren_marked', 'shock'); A.append({'t': t, 'a': 'anim', 'actor': 'ren_marked', 'name': 'raise_mark', 'd': 1.95, 'snap': True})
MK = {'actor': 'ren_marked', 'y': 5.0, 'f': 1.0, 'r': 2.0}
ps(t, 'enigma', MK, n=130, ring=[0.8, 0.8], size=[0.26, 0.04]); ps(t, 'hush', MK, n=16); ps(t, 'memory', {'actor': 'kai', 'y': 5.8}, to=MK, n=300)
cand(0, [TW + 0.1, 5.5, -15.0], [TW + 0.1, 5.2, 0.0], 50)
# 1: the bandage is off: Ren's mark blazing violet, Draven staring at it
t = 2.0; light(t, 'hallday', 'violet'); off(t, 'kai')
place(t, 'ren_marked', HW - 1.3, -4.0, 0); face(t, 'ren_marked', 'shock'); pose(t, 'ren_marked', rSz=1.0, rSx=1.9, lSx=0.2)
place(t, 'draven', HW + 2.7, 0.6, 20); face(t, 'draven', 'shock'); pose(t, 'draven', rSx=0.5, lSx=1.1, lSz=-0.5, leanX=-0.12)
MK = {'actor': 'ren_marked', 'y': 5.4, 'f': 1.0, 'r': 2.0}
ps(t, 'enigma', MK, n=160, ring=[0.8, 0.8], out=1.6, size=[0.28, 0.04]); ps(t, 'hush', MK, n=20)
cand(1, [HW + 0.4, 4.8, -13.4], [HW + 0.3, 4.7, -3.0], 44)
# 2: Kai's blank eyes, half his face, the violet fire of the hand in front, his memories still in colour
t = 4.0; light(t, 'hallday', 'violet'); off(t, 'draven')
place(t, 'kai', TW, -5.0, 0); face(t, 'kai', 'blank'); pose(t, 'kai', neckX=0.05)
place(t, 'ren_marked', TW - 3.0, -7.4, 270); face(t, 'ren_marked', 'shock'); pose(t, 'ren_marked', rSx=1.62, rSz=0.0)
MK = {'actor': 'ren_marked', 'y': 3.9, 'f': 1.4, 'r': 1.0}
ps(t, 'enigma', MK, n=130, ring=[0.6, 0.6], size=[0.24, 0.04]); ps(t, 'memory', {'actor': 'kai', 'y': 5.6}, to=MK, n=260)
cand(2, [TW - 0.4, 5.2, -14.0], [TW - 0.4, 4.7, -5.0], 40)
s.update(id='13_thumb', captions=[], captionChunks=[], sfx=[], actions=sorted(base + A, key=lambda a: a['t']), shots=shots, duration=6.0)
json.dump(s, open('preview/.review/thumb13.json', 'w'))
print('1.6,3.6,5.6')
