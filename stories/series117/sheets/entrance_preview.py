"""Preview clip: the Crawler's entrance + roar in the Destruction arena (improved entrance, screen shake on the roar).
usage: python3 stories/series117/sheets/entrance_preview.py  -> renders/s117_entrance_preview.mp4"""
import json, os, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
base = json.load(open(f'{ROOT}/stories/03_last_words/story.json'))
look = dict(base['look']); look.update(sunDir=[-0.35, 0.85, 0.45])
REN = json.load(open(f'{ROOT}/shared/characters.json'))['ren']
props = {'mon': {'model': 'crawler', 'pos': [0, 0.2, -170], 'yaw': 180, 'scale': 1},
         'wall': {'model': 'arena_wall', 'pos': [0, 0.2, -161.0], 'yaw': 0, 'scale': 1},
         'wallc': {'model': 'arena_wall_c1', 'pos': [0, 0.2, -161.0], 'yaw': 0, 'scale': 1},
         'rubble': {'model': 'rubble', 'pos': [0, 0.2, -161], 'yaw': 0, 'scale': 0.6}}
A = [
 # rumble: the wall glows and cracks, the ground shakes twice
 {'t': 0, 'a': 'hide', 'prop': 'wallc'}, {'t': 0, 'a': 'hide', 'prop': 'rubble'},
 {'t': 0.5, 'a': 'camkick', 'amp': 0.35, 'd': 0.45}, {'t': 0.55, 'a': 'hide', 'prop': 'wall'}, {'t': 0.55, 'a': 'show', 'prop': 'wallc'},
 {'t': 0.6, 'a': 'fx', 'kind': 'shards', 'at': [0, 6.5, -160.2], 'd': 0.6, 'n': 8, 'color': [0.62, 0.58, 0.54]},
 {'t': 1.15, 'a': 'camkick', 'amp': 0.55, 'd': 0.5}, {'t': 1.2, 'a': 'fx', 'kind': 'smoke', 'at': [0, 1.0, -160.4], 'd': 0.8, 'n': 14, 'color': [0.7, 0.65, 0.6]},
 # BURST: the wall blows inward, stone flies, a big dust cloud
 {'t': 1.7, 'a': 'hide', 'prop': 'wallc'}, {'t': 1.7, 'a': 'show', 'prop': 'rubble'},
 {'t': 1.7, 'a': 'move', 'prop': 'rubble', 'to': [0, 0.2, -151], 'scale': 1.0, 'd': 0.45, 'ease': 'out'},
 {'t': 1.7, 'a': 'camkick', 'amp': 1.4, 'd': 0.8},
 {'t': 1.7, 'a': 'fx', 'kind': 'shards', 'at': [0, 4.0, -159.5], 'd': 1.1, 'n': 46, 'color': [0.62, 0.58, 0.54]},
 {'t': 1.72, 'a': 'fx', 'kind': 'smoke', 'at': [0, 3.0, -157], 'd': 2.6, 'n': 70, 'color': [0.74, 0.68, 0.6]},
 # in the dust: six violet eyes, then the claw slams out first
 {'t': 1.7, 'a': 'move', 'prop': 'mon', 'to': [0, 0.2, -165], 'd': 0.9, 'ease': 'linear', 'stomp': 14, 'freq': 5},
 {'t': 2.65, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [70, 0, 0], 'd': 0.25},
 {'t': 2.95, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [-8, 0, 0], 'd': 0.18, 'ease': 'in'},
 {'t': 3.12, 'a': 'camkick', 'amp': 0.9, 'd': 0.5}, {'t': 3.12, 'a': 'fx', 'kind': 'smoke', 'at': [6, 0.8, -157], 'd': 1.0, 'n': 20, 'color': [0.74, 0.68, 0.6]},
 # it drags itself out, low and heavy
 {'t': 3.2, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [0, 0, 0], 'd': 0.3},
 {'t': 3.2, 'a': 'move', 'prop': 'mon', 'to': [0, 0.2, -155], 'd': 1.5, 'ease': 'linear', 'stomp': 20, 'freq': 5},
 {'t': 3.6, 'a': 'camkick', 'amp': 0.3, 'd': 0.3}, {'t': 4.2, 'a': 'camkick', 'amp': 0.3, 'd': 0.3},
 # ROAR: the jaw drops, the head throws forward, the whole screen shakes
 {'t': 4.9, 'a': 'limb', 'prop': 'mon', 'limb': 'jaw', 'rot': [-36, 0, 0], 'd': 0.25, 'ease': 'out'},
 {'t': 4.95, 'a': 'camkick', 'amp': 1.6, 'd': 1.5},
 {'t': 5.05, 'a': 'fx', 'kind': 'smoke', 'at': [0, 5.2, -143], 'd': 1.2, 'n': 24, 'color': [0.75, 0.66, 0.9]},
 {'t': 6.4, 'a': 'limb', 'prop': 'mon', 'limb': 'jaw', 'rot': [0, 0, 0], 'd': 0.4},
]
shots = [
 {'id': 'rumble + burst (wide)', 't': 0, 'd': 2.6, 'ease': 'out', 'fov': [52, 46], 'from': {'pos': [9, 5, -127], 'look': [0, 5, -159]}, 'to': {'pos': [7, 4.6, -132], 'look': [0, 5, -159]}},
 {'id': 'claw slams out (low angle)', 't': 2.6, 'd': 2.2, 'ease': 'out', 'fov': [58, 52], 'from': {'pos': [7, 1.6, -141], 'look': [0, 6, -158]}, 'to': {'pos': [5, 1.4, -143], 'look': [0, 6.5, -156]}},
 {'id': 'roar (snap zoom)', 't': 4.8, 'd': 2.4, 'ease': 'snap', 'fov': [60, 40], 'from': {'pos': [4, 8, -136], 'look': [0, 7.5, -150]}, 'to': {'pos': [3, 8, -137], 'look': [0, 7.6, -150]}},
]
story = {'id': 's117_entrance_preview', 'title': 'entrance', 'duration': 7.2, 'fps': 30, 'map': 'academy', 'frame': [1080, 1920],
         'lighting': {'clockTime': 14.5}, 'look': look, 'bgm': 'youtube', 'actors': {'dummy': dict(REN, start=[2000, 2000, 0], num=None)},
         'props': props, 'shots': shots, 'actions': sorted(A, key=lambda a: a['t']), 'sfx': [], 'captionChunks': [], 'captions': []}
os.makedirs(f'{ROOT}/stories/series117/preview', exist_ok=True)
sp = 'stories/series117/preview/entrance_story.json'
json.dump(story, open(f'{ROOT}/{sp}', 'w'))
subprocess.run(['node', 'preview/render.mjs', '--story', sp, '--out', 'renders/s117_entrance_preview.mp4'], check=True, cwd=ROOT)
