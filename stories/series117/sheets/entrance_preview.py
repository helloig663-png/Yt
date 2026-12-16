"""Preview clip: the Crawler's entrance + roar in the Destruction arena (improved entrance, screen shake on the roar).
usage: python3 stories/series117/sheets/entrance_preview.py  -> renders/s117_entrance_preview.mp4"""
import json, math, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
base = json.load(open(f'{ROOT}/stories/03_last_words/story.json'))
look = dict(base['look']); look.update(sunDir=[-0.35, 0.85, 0.45])
REN = json.load(open(f'{ROOT}/shared/characters.json'))['ren']
sys.path.insert(0, f'{ROOT}/tools')
from physics_fx import arrow_bounce, shatter_shards
props = {'mon': {'model': 'crawler', 'pos': [0, 0.2, -178], 'yaw': 180, 'scale': 1},
         'wall': {'model': 'arena_wall', 'pos': [0, 0.2, -161.0], 'yaw': 0, 'scale': 1},
         'wallc': {'model': 'arena_wall_c1', 'pos': [0, 0.2, -161.0], 'yaw': 0, 'scale': 1},
         'rubble': {'model': 'rubble', 'pos': [0, 0.2, -161], 'yaw': 0, 'scale': 0.6},
         'shield': {'model': 'barrier', 'pos': [-6.3, 0.2, -142.0], 'yaw': 0, 'scale': 1.2},
         'shieldc': {'model': 'barrier_cracked', 'pos': [-6.3, 0.2, -142.0], 'yaw': 0, 'scale': 1.2}}
# the shield's hex pieces (same layout as models_s117 barrier()), in world space
SC, SX, SZ = 1.2, -6.3, -142.0
centres = []
for row in range(-2, 3):
    for col in range(-2, 3):
        x = col * 1.4 + (0.7 if row % 2 else 0); y = 3.4 + row * 1.2
        if x * x / 9 + (y - 3.4) ** 2 / 9 <= 1.0:
            centres.append([SX + x * SC, 0.2 + y * SC, SZ])
for k in range(len(centres)):
    props[f'hex{k}'] = {'model': 'barrier_shard', 'pos': [0, -80, 0], 'yaw': 0, 'scale': SC}
for k in range(3):
    props[f'arrow{k}'] = {'model': 'arrow', 'pos': [0, -80, 0], 'yaw': 0, 'scale': 1.3}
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
 {'t': 1.72, 'a': 'fx', 'kind': 'smoke', 'at': [0, 3.0, -157], 'd': 2.6, 'n': 110, 'size': 5.0, 'radius': 5.0, 'color': [0.74, 0.68, 0.6]},
 {'t': 1.9, 'a': 'fx', 'kind': 'smoke', 'at': [0, 1.5, -154], 'd': 2.4, 'n': 80, 'size': 4.0, 'radius': 6.0, 'color': [0.7, 0.64, 0.56]},
 # in the dust: six violet eyes, then the claw slams out first
 {'t': 1.7, 'a': 'move', 'prop': 'mon', 'to': [0, 0.2, -168], 'd': 0.9, 'ease': 'linear', 'stomp': 14, 'freq': 5},
 {'t': 2.65, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [70, 0, 0], 'd': 0.25},
 {'t': 2.95, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [-8, 0, 0], 'd': 0.18, 'ease': 'in'},
 {'t': 3.12, 'a': 'camkick', 'amp': 0.9, 'd': 0.5}, {'t': 3.12, 'a': 'fx', 'kind': 'smoke', 'at': [6, 0.8, -157], 'd': 1.0, 'n': 20, 'color': [0.74, 0.68, 0.6]},
 # it drags itself out, low and heavy
 {'t': 3.2, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [0, 0, 0], 'd': 0.3},
 {'t': 3.2, 'a': 'move', 'prop': 'mon', 'to': [0, 0.2, -156], 'd': 1.5, 'ease': 'linear', 'stomp': 20, 'freq': 5},
 {'t': 3.45, 'a': 'camkick', 'amp': 0.32, 'd': 0.3}, {'t': 3.85, 'a': 'camkick', 'amp': 0.32, 'd': 0.3}, {'t': 4.25, 'a': 'camkick', 'amp': 0.32, 'd': 0.3}, {'t': 4.65, 'a': 'camkick', 'amp': 0.32, 'd': 0.3},   # every heavy step
 # ROAR: the jaw drops, the head throws forward, the whole screen shakes
 {'t': 4.9, 'a': 'limb', 'prop': 'mon', 'limb': 'jaw', 'rot': [-36, 0, 0], 'd': 0.25, 'ease': 'out'},
 {'t': 4.95, 'a': 'camkick', 'amp': 1.6, 'd': 1.5},
 {'t': 5.05, 'a': 'fx', 'kind': 'smoke', 'at': [0, 5.2, -143], 'd': 1.2, 'n': 24, 'color': [0.75, 0.66, 0.9]},
 {'t': 6.4, 'a': 'limb', 'prop': 'mon', 'limb': 'jaw', 'rot': [0, 0, 0], 'd': 0.4},
 # PRESERVATION'S SHIELD: the claw comes down on it - it cracks with a flash, holds a beat, then shatters into hex pieces
 {'t': 0, 'a': 'hide', 'prop': 'shield'}, {'t': 0, 'a': 'hide', 'prop': 'shieldc'},
 {'t': 7.2, 'a': 'show', 'prop': 'shield'},
 {'t': 7.35, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [118, 0, 0], 'd': 0.4, 'ease': 'out'},
 {'t': 7.85, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [30, 0, 0], 'd': 0.13, 'ease': 'in'},
 {'t': 7.98, 'a': 'hide', 'prop': 'shield'}, {'t': 7.98, 'a': 'show', 'prop': 'shieldc'},
 {'t': 7.98, 'a': 'camkick', 'amp': 0.8, 'd': 0.45},
 {'t': 7.98, 'a': 'fx', 'kind': 'sparkle', 'at': [-6.3, 5.0, -142.3], 'd': 0.5, 'n': 28, 'radius': 2.6, 'color': [1.0, 0.9, 0.6]},
 {'t': 8.05, 'a': 'wobble', 'prop': 'shieldc', 'amp': 4, 'd': 0.3},
 {'t': 8.32, 'a': 'hide', 'prop': 'shieldc'}, {'t': 8.32, 'a': 'camkick', 'amp': 0.6, 'd': 0.4},
 {'t': 8.32, 'a': 'fx', 'kind': 'shards', 'at': [-6.3, 4.4, -142.2], 'd': 0.8, 'n': 34, 'color': [1.0, 0.86, 0.45]},
 {'t': 8.6, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [0, 0, 0], 'd': 0.5},
]
for k in range(len(centres)):
    A.append({'t': 0, 'a': 'hide', 'prop': f'hex{k}'})
sh, ids = shatter_shards('hex', 8.32, centres, impact=[-6.3, 5.0], away=[0.25, 0, 1.0], seed=11)
A += sh
# THE HUNT'S ARROWS: three light-arrows hit the skull mask, a shoulder plate and the snout, glance off, tumble, land, fade
for k, (st, hit, n, t0) in enumerate((([9, 6.0, -121], [0.2, 9.1, -143.1], [0, 0.3, 0.95], 9.4),
                                      ([3, 5.0, -120], [4.6, 10.0, -151.6], [0.45, 0.6, 0.66], 9.75),
                                      ([-3, 6.5, -121], [0.6, 7.0, -140.1], [0, 0.1, 0.99], 10.1))):
    A.append({'t': 0, 'a': 'hide', 'prop': f'arrow{k}'})
    A += arrow_bounce(f'arrow{k}', t0, st, hit, n, seed=k + 3)
shots = [   # every shot keeps moving: handheld sway, pushes, orbits, tracking (user: "the camera is kinda still")
 {'id': 'rumble + burst (wide push-in)', 't': 0, 'd': 2.6, 'ease': 'inout', 'fov': [54, 44], 'hand': 0.18, 'orbit': -8,
  'from': {'pos': [12, 5.5, -120], 'look': [0, 5, -159]}, 'to': {'pos': [6, 4.4, -133], 'look': [0, 5.5, -159]}},
 {'id': 'claw slams out (low angle, orbiting)', 't': 2.6, 'd': 2.2, 'ease': 'out', 'fov': [60, 50], 'hand': 0.22, 'orbit': 22, 'roll': [-6, 3],
  'from': {'pos': [11, 1.8, -131], 'look': [0, 6, -156]}, 'to': {'pos': [8, 1.5, -134], 'look': [0, 7, -153]}},
 {'id': 'roar (snap zoom)', 't': 4.8, 'd': 2.4, 'ease': 'snap', 'fov': [62, 38], 'hand': 0.15, 'orbit': 10, 'roll': [4, -3],
  'from': {'pos': [6, 9, -125], 'look': [0, 8, -146]}, 'to': {'pos': [4.5, 8.6, -128], 'look': [0, 8.2, -146]}},
 {'id': 'shield cracks + shatters', 't': 7.2, 'd': 2.1, 'ease': 'inout', 'fov': [58, 50], 'hand': 0.16, 'orbit': -14,
  'from': {'pos': [10, 7, -124], 'look': [-3.5, 5.5, -146]}, 'to': {'pos': [7, 6.2, -129], 'look': [-4.5, 5, -144]}},
 {'id': 'arrows bounce off (tracking)', 't': 9.3, 'd': 3.6, 'ease': 'inout', 'fov': [60, 52], 'hand': 0.16, 'orbit': 18,
  'from': {'pos': [20, 5, -128], 'look': [5, 6, -136]}, 'to': {'pos': [16, 4.2, -132], 'look': [1, 3, -142]}},
]
story = {'id': 's117_entrance_preview', 'title': 'entrance', 'duration': 12.9, 'fps': 30, 'map': 'academy', 'frame': [1080, 1920],
         'lighting': {'clockTime': 14.5}, 'look': look, 'bgm': 'youtube', 'actors': {'dummy': dict(REN, start=[2000, 2000, 0], num=None)},
         'props': props, 'shots': shots, 'actions': sorted(A, key=lambda a: a['t']), 'sfx': [], 'captionChunks': [], 'captions': []}
os.makedirs(f'{ROOT}/stories/series117/preview', exist_ok=True)
sp = 'stories/series117/preview/entrance_story.json'
json.dump(story, open(f'{ROOT}/{sp}', 'w'))
subprocess.run(['node', 'preview/render.mjs', '--story', sp, '--out', 'renders/s117_entrance_preview.mp4'], check=True, cwd=ROOT)
