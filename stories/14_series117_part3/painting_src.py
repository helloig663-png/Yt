"""renders the picture the painting over the fireplace is made from -> assets/painting_src.jpg (needs the map _p3_stones: sets.py stones), then: make_assets.py painting"""
import json, os, shutil, subprocess
C = json.load(open('stories/series117/cast_actors.json')); s = json.load(open('stories/13_series117_part2/story.json')); s.pop('voiceEnv', None)
acts = [{'t': 0, 'a': 'light', 'preset': 'sunset', 'd': 0.01}, {'t': 0, 'a': 'grade', 'name': 'golden', 'd': 0.01}]; who = {}
for k, x, z, yaw, h in (('eni_girl', 0, -341.2, 180, 5.2), ('eni_boy', -2.35, -337.2, 177, 2.5), ('eni_little', 2.3, -337.3, 183, 2.5)):
    who[k] = {**C[k], 'start': [x, z, yaw]}; acts += [{'t': 0, 'a': 'place', 'actor': k, 'pos': [x, z], 'yaw': yaw, 'h': h}]
cam = {'pos': [0, 5.6, -310], 'look': [0, 9.6, -342]}
SIGNS = (('enigmata', 0, 60.5, 1.05), ('hunt', -14, 59, 0.78), ('erudition', 14, 59, 0.78), ('preservation', -26.5, 55.5, 0.78), ('abundance', 26.5, 55.5, 0.78), ('destruction', -39, 50.5, 0.78), ('harmony', 39, 50.5, 0.78))      # all seven, stones and signs
s.update(id='painting', map='_p3_stones', frame=[1400, 1040], actors=who, props={'st': {'model': 'stone7', 'pos': [0, 5.4, -344.6], 'yaw': 180, 'scale': 1}, **{'s' + k: {'model': 'sky_sign_' + k, 'pos': [x, y, -413], 'yaw': 180, 'scale': z} for k, x, y, z in SIGNS}}, shots=[{'id': '0', 't': 0, 'd': 1, 'ease': 'linear', 'fov': [49, 49], 'from': cam, 'to': cam}],
         duration=1.0, actions=acts, captions=[], captionChunks=[], sfx=[])
os.makedirs('preview/.review/pt', exist_ok=True); json.dump(s, open('preview/.review/pt/story.json', 'w'))
subprocess.run(['node', 'preview/render.mjs', '--story', 'preview/.review/pt/story.json', '--stills', '0.5', '--stillsDir', 'preview/.review/pt'], check=True, stdout=subprocess.DEVNULL)
shutil.copy('preview/.review/pt/still_0.50.jpg', 'stories/14_series117_part3/assets/painting_src.jpg')
