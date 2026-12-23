"""the thumbnail frame (no captions): Ren holds up the ringing phone, the other Ren grins right behind him, the bright kitchen window at their backs.
-> preview/.review/thumb_story.json ; render: node preview/render.mjs --story preview/.review/thumb_story.json --stills 0.5,1.5,2.5 --stillsDir <dir>"""
import json
s = json.load(open('stories/11_call_tomorrow/story.json'))
keep = [a for a in s['actions'] if a.get('prop') in ('ldoor', 'bell', 'mat') and a['t'] < 0.1]
EX = -5.4
A = keep + [{'t': 0, 'a': 'light', 'preset': 'latenight', 'd': 0.01},
    {'t': 0, 'a': 'place', 'actor': 'ren', 'pos': [EX, -10.4], 'yaw': 180, 'h': 0}, {'t': 0, 'a': 'face', 'actor': 'ren', 'face': 'scared'},
    {'t': 0, 'a': 'anim', 'actor': 'ren', 'name': 'pose', 'd': 9, 'pose': {'rSx': 1.78, 'rSz': -0.42, 'neckY': 0.0}, 'ramp': 0.01, 'snap': True},
    {'t': 0, 'a': 'place', 'actor': 'double', 'pos': [EX + 2.3, -13.0], 'yaw': 178, 'h': 0.35}, {'t': 0, 'a': 'face', 'actor': 'double', 'face': 'smile'},
    {'t': 0, 'a': 'model', 'prop': 'ph', 'model': 'phone_call_night'}, {'t': 0, 'a': 'place', 'prop': 'ph', 'pos': [0, -50, 0], 'yaw': 0, 'pitch': 0, 'scale': 1.35},
    {'t': 0, 'a': 'attach', 'prop': 'ph', 'actor': 'ren', 'bone': 'rhand', 'offset': [0, -0.75, 0.75], 'rot': [-98, 0, 0]}, {'t': 0, 'a': 'show', 'prop': 'ph'}]
cams = [([EX - 0.4, 5.4, -3.2], [EX + 0.55, 4.45, -11.2], 47)]
s.update(id='11_thumb', duration=3, captions=[], actions=A, sfx=[], shots=[{'id': str(i), 't': i, 'd': 1, 'ease': 'linear', 'fov': [f, f], 'from': {'pos': p, 'look': l}, 'to': {'pos': p, 'look': l}} for i, (p, l, f) in enumerate(cams)])
json.dump(s, open('preview/.review/thumb_story.json', 'w'))
