"""thumbnail candidates (no captions), built on the night-party set: the state of the story just before a moment, plus a few changes.
-> preview/.review/thumb12.json ; node preview/render.mjs --story preview/.review/thumb12.json --stills <printed times> --stillsDir <dir>"""
import json
s = json.load(open('stories/12_birthday_song/story.json'))
T = [x for x in s['shots'] if x['id'].startswith('S104')][0]['t'] + 0.3
A = [a for a in s['actions'] if a['t'] <= T]
hat = [a for a in A if a.get('prop') == 'hat' and a['a'] == 'attach'][-1]
def place(t, w, x, z, yaw): A.append({'t': t, 'a': 'place', 'actor': w, 'pos': [x, z], 'yaw': yaw, 'h': 0})
def face(t, w, f): A.append({'t': t, 'a': 'face', 'actor': w, 'face': f})
def pose(t, w, **p): A.append({'t': t, 'a': 'anim', 'actor': w, 'name': 'pose', 'd': 0.96, 'pose': p, 'ramp': 0.01, 'snap': True, 'cut': True})
shots = []
def cand(k, cam, look, fov):
    shots.append({'id': str(k), 't': T + k, 'd': 1, 'ease': 'linear', 'fov': [fov, fov], 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
def off(t, who):
    for w in who: place(t, w, 2000, 2000, 0)
crowd = ['duffy', 'mailman', 'n1', 'n2', 'n3', 'n4', 'n5', 'bell', 'twing', 'twinb', 'mom', 'otis']
# 0: the same two friends: a boy of eleven and a man of eighty-two, one cake
t = T; off(t, crowd); place(t, 'ren', -14.3, -4.0, 172); place(t, 'otis', -9.6, -4.0, 188); face(t, 'ren', 'sad'); face(t, 'otis', 'smile'); pose(t, 'ren', rSx=0.3, lSx=0.3); pose(t, 'otis', rSx=0.3, lSx=0.3)
A.append({'t': t, 'a': 'hide', 'prop': 'cane'})
cand(0, [-12, 7.0, 7.6], [-12, 4.5, -3.6], 46)
# 1: nobody sings: Ren behind his cake, the whole street behind him with a hand over their mouths
t = T + 1; off(t, crowd); place(t, 'ren', -12, -4.2, 180); face(t, 'ren', 'sad')
for w, x, z in (('mom', -7.4, -7.0), ('mailman', -16.8, -7.0), ('duffy', -12.0, -10.6)):
    place(t, w, x, z, 180); face(t, w, 'shock'); pose(t, w, rSx=2.1, rSz=-0.62, lSx=2.1, lSz=0.62)
cand(1, [-12, 7.0, 6.6], [-12, 4.9, -4.4], 46)
# 2: closer on Ren, hat, candles; old Otis at his shoulder
t = T + 2; off(t, crowd); place(t, 'ren', -13.55, -4.2, 172); face(t, 'ren', 'sad'); place(t, 'otis', -9.75, -5.8, 190); face(t, 'otis', 'smile'); pose(t, 'ren', rSx=0.3, lSx=0.3); pose(t, 'otis', rSx=0.3, lSx=0.3)
cand(2, [-11.9, 6.5, 6.8], [-11.75, 4.35, -4.2], 46)
s.update(id='12_thumb', captions=[], captionChunks=[], sfx=[], actions=sorted(A, key=lambda a: a['t']), shots=shots, duration=T + 3)
json.dump(s, open('preview/.review/thumb12.json', 'w'))
print(','.join(str(round(T + k + 0.5, 2)) for k in range(3)))
