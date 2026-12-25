"""renders the picture the painting over the fireplace is made from -> assets/painting_src.jpg (needs the map _p3_stones: sets.py stones), then: make_assets.py painting"""
import json, os, shutil, subprocess
C = json.load(open('stories/series117/cast_actors.json')); s = json.load(open('stories/13_series117_part2/story.json')); s.pop('voiceEnv', None)
acts = [{'t': 0, 'a': 'light', 'preset': 'sunset', 'd': 0.01}, {'t': 0, 'a': 'grade', 'name': 'golden', 'd': 0.01}]; who = {}
for k, x, z, yaw, h in (('eni_girl', 0, -341.2, 180, 5.2), ('eni_boy', -3.6, -338.5, 175, 3.4), ('eni_little', 3.4, -338.6, 185, 3.4)):
    who[k] = {**C[k], 'start': [x, z, yaw]}; acts += [{'t': 0, 'a': 'place', 'actor': k, 'pos': [x, z], 'yaw': yaw, 'h': h}]
cam = {'pos': [0, 5.6, -310], 'look': [0, 8.6, -342]}
s.update(id='painting', map='_p3_stones', frame=[1400, 1040], actors=who, props={'st': {'model': 'stone7', 'pos': [0, 5.4, -344.6], 'yaw': 180, 'scale': 1}}, shots=[{'id': '0', 't': 0, 'd': 1, 'ease': 'linear', 'fov': [46, 46], 'from': cam, 'to': cam}],
         duration=1.0, actions=acts, captions=[], captionChunks=[], sfx=[])
os.makedirs('preview/.review/pt', exist_ok=True); json.dump(s, open('preview/.review/pt/story.json', 'w'))
subprocess.run(['node', 'preview/render.mjs', '--story', 'preview/.review/pt/story.json', '--stills', '0.5', '--stillsDir', 'preview/.review/pt'], check=True, stdout=subprocess.DEVNULL)
shutil.copy('preview/.review/pt/still_0.50.jpg', 'stories/14_series117_part3/assets/painting_src.jpg')
