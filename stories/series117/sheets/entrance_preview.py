"""Preview clip: the Crawler's entrance + roar in the Destruction arena (improved entrance, screen shake on the roar).
usage: python3 stories/series117/sheets/entrance_preview.py  -> renders/s117_entrance_preview.mp4"""
import json, math, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
base = json.load(open(f'{ROOT}/stories/03_last_words/story.json'))
look = dict(base['look']); look.update(sunDir=[-0.35, 0.85, 0.45])
REN = json.load(open(f'{ROOT}/shared/characters.json'))['ren']
CAST = json.load(open(f'{ROOT}/stories/series117/cast_actors.json'))
sys.path.insert(0, f'{ROOT}/tools')
from physics_fx import arrow_bounce, shatter_shards, tumble
import random
props = {'mon': {'model': 'crawler', 'pos': [0, 0.2, -181], 'yaw': 180, 'scale': 1},     # waits deep in the dark beast tunnel
         'wall': {'model': 'arena_wall', 'pos': [0, 0.2, -130.0], 'yaw': 0, 'scale': 1},     # the breach wall (origin = arena centre)
         'wallc': {'model': 'arena_wall_c1', 'pos': [0, 0.2, -130.0], 'yaw': 0, 'scale': 1},
         'rubble': {'model': 'rubble', 'pos': [0, 0.2, -158.5], 'yaw': 0, 'scale': 1.3},
         'shield': {'model': 'barrier', 'pos': [-6.3, 0.2, -141.2], 'yaw': 0, 'scale': 1.2},
         'shieldc': {'model': 'barrier_cracked', 'pos': [-6.3, 0.2, -141.2], 'yaw': 0, 'scale': 1.2}}
# the shield's hex pieces (same layout as models_s117 barrier()), in world space
SC, SX, SZ = 1.2, -6.3, -141.2
MODELS = json.load(open(f'{ROOT}/shared/models.json'))
centres = [[SX + q['pos'][0] * SC, 0.2 + q['pos'][1] * SC, SZ] for q in MODELS['_barrier_cells']]   # the shield's hex cells, in world space
for k in range(len(centres)):
    props[f'hex{k}'] = {'model': 'barrier_shard', 'pos': [0, -80, 0], 'yaw': 0, 'scale': SC}
for k in range(3):
    props[f'arrow{k}'] = {'model': 'arrow', 'pos': [0, -80, 0], 'yaw': 0, 'scale': 1.3}
# chunks of the burst wall, thrown into the arena with real gravity, bouncing and rolling to rest
RD = random.Random(5)
debris = []
for k in range(30):
    a = math.radians(RD.uniform(165, 195))
    p0 = [math.sin(a) * 30.6, RD.uniform(1.0, 17.0), -130 + math.cos(a) * 30.6]
    v = [-math.sin(a) * RD.uniform(4, 9) + RD.uniform(-5, 5), RD.uniform(4, 11), -math.cos(a) * RD.uniform(10, 22)]
    nm = ('debris_l', 'debris_m', 'debris_s')[k % 3]
    props[f'deb{k}'] = {'model': nm, 'pos': [0, -80, 0], 'yaw': 0, 'scale': 1}
    debris.append((f'deb{k}', p0, v, (RD.uniform(-500, 500), RD.uniform(-300, 300), RD.uniform(-500, 500)), (0.5, 0.35, 0.3)[k % 3]))
A = [
 # the monster is NOT visible until the wall breaks (it waits deep in the tunnel behind the wall)
 {'t': 0, 'a': 'hide', 'prop': 'mon'}, {'t': 0, 'a': 'hide', 'prop': 'wallc'}, {'t': 0, 'a': 'hide', 'prop': 'rubble'},
 # rumble: two thuds from behind the wall, the crack spreads, grit trickles down
 {'t': 0.5, 'a': 'camkick', 'amp': 0.35, 'd': 0.45}, {'t': 0.55, 'a': 'fx', 'kind': 'smoke', 'at': [0, 6.8, -160.6], 'd': 0.6, 'n': 10, 'size': 1.4, 'color': [0.72, 0.66, 0.58]},
 {'t': 1.05, 'a': 'camkick', 'amp': 0.6, 'd': 0.5}, {'t': 1.05, 'a': 'hide', 'prop': 'wall'}, {'t': 1.05, 'a': 'show', 'prop': 'wallc'},
 {'t': 1.1, 'a': 'fx', 'kind': 'shards', 'at': [0, 5.0, -160.4], 'd': 0.6, 'n': 10, 'color': [0.55, 0.5, 0.46]},
 {'t': 1.1, 'a': 'fx', 'kind': 'smoke', 'at': [0, 0.8, -160.2], 'd': 0.9, 'n': 18, 'size': 2.0, 'radius': 3.0, 'color': [0.72, 0.66, 0.58]},
 {'t': 1.7, 'a': 'show', 'prop': 'mon'},
 # BURST: the whole breach blows in - chunks fly with gravity, a pile of rubble, a huge rolling dust cloud
 {'t': 1.7, 'a': 'hide', 'prop': 'wallc'}, {'t': 1.7, 'a': 'show', 'prop': 'rubble'},
 {'t': 1.7, 'a': 'camkick', 'amp': 1.5, 'd': 0.9},
 {'t': 1.7, 'a': 'fx', 'kind': 'shards', 'at': [0, 4.0, -160.0], 'd': 1.2, 'n': 60, 'color': [0.58, 0.52, 0.48]},
 {'t': 1.7, 'a': 'fx', 'kind': 'smoke', 'at': [0, 6.0, -158], 'd': 2.8, 'n': 130, 'size': 7.0, 'radius': 8.0, 'color': [0.72, 0.65, 0.56]},
 {'t': 1.8, 'a': 'fx', 'kind': 'smoke', 'at': [0, 1.0, -153], 'd': 2.6, 'n': 90, 'size': 4.5, 'radius': 9.0, 'color': [0.76, 0.69, 0.58]},
 # it charges out of the tunnel through the dust: heavy steps, the body swaying and dipping with each one
 {'t': 1.7, 'a': 'move', 'prop': 'mon', 'to': [0, 0.2, -168], 'd': 1.0, 'ease': 'in', 'stomp': 22, 'freq': 5, 'sway': 3},
 {'t': 2.65, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [70, 0, 0], 'd': 0.25},
 {'t': 2.95, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [-8, 0, 0], 'd': 0.18, 'ease': 'in'},
 {'t': 3.12, 'a': 'camkick', 'amp': 0.9, 'd': 0.5}, {'t': 3.12, 'a': 'fx', 'kind': 'smoke', 'at': [-6, 0.8, -157], 'd': 1.0, 'n': 24, 'size': 2.4, 'radius': 2.5, 'color': [0.74, 0.68, 0.6]},
 {'t': 3.2, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [0, 0, 0], 'd': 0.3},
 {'t': 3.2, 'a': 'move', 'prop': 'mon', 'to': [0, 0.2, -156], 'd': 1.6, 'ease': 'linear', 'stomp': 24, 'freq': 4.6, 'sway': 3.2},
 {'t': 3.45, 'a': 'camkick', 'amp': 0.32, 'd': 0.3}, {'t': 3.9, 'a': 'camkick', 'amp': 0.32, 'd': 0.3}, {'t': 4.35, 'a': 'camkick', 'amp': 0.32, 'd': 0.3},   # every heavy step
 # ROAR: the jaw drops, the head throws forward, the whole screen shakes
 {'t': 4.9, 'a': 'limb', 'prop': 'mon', 'limb': 'jaw', 'rot': [-36, 0, 0], 'd': 0.25, 'ease': 'out'},
 {'t': 4.95, 'a': 'camkick', 'amp': 1.6, 'd': 1.5},
 {'t': 5.05, 'a': 'fx', 'kind': 'smoke', 'at': [0, 5.2, -143], 'd': 1.2, 'n': 24, 'color': [0.75, 0.66, 0.9]},
 {'t': 6.4, 'a': 'limb', 'prop': 'mon', 'limb': 'jaw', 'rot': [0, 0, 0], 'd': 0.4},
 # PRESERVATION'S SHIELD: the claw comes down on it - it cracks with a flash, holds a beat, then shatters into hex pieces
 {'t': 0, 'a': 'hide', 'prop': 'shield'}, {'t': 0, 'a': 'hide', 'prop': 'shieldc'},
 # the Preservation student steps in front of it, throws up her golden barrier and braces
 {'t': 0, 'a': 'place', 'actor': 'pres', 'pos': [2000, 2000], 'yaw': 0, 'h': 0},
 {'t': 7.2, 'a': 'place', 'actor': 'pres', 'pos': [-6.3, -138.7], 'yaw': 0, 'h': 0},
 {'t': 7.2, 'a': 'anim', 'actor': 'pres', 'name': 'shield_up', 'd': 1.12}, {'t': 7.2, 'a': 'face', 'actor': 'pres', 'face': 'angry'},
 {'t': 7.2, 'a': 'show', 'prop': 'shield'},
 {'t': 7.2, 'a': 'fx', 'kind': 'sparkle', 'at': [-6.3, 4.3, -141.0], 'd': 0.4, 'n': 18, 'radius': 2.4, 'color': [1.0, 0.86, 0.5]},
 {'t': 7.35, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [118, 0, 0], 'd': 0.4, 'ease': 'out'},
 {'t': 7.85, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [30, 0, 0], 'd': 0.13, 'ease': 'in'},
 {'t': 7.98, 'a': 'hide', 'prop': 'shield'}, {'t': 7.98, 'a': 'show', 'prop': 'shieldc'},
 {'t': 7.98, 'a': 'camkick', 'amp': 0.8, 'd': 0.45},
 {'t': 7.98, 'a': 'fx', 'kind': 'sparkle', 'at': [-6.3, 5.0, -142.3], 'd': 0.5, 'n': 28, 'radius': 2.6, 'color': [1.0, 0.9, 0.6]},
 {'t': 8.05, 'a': 'wobble', 'prop': 'shieldc', 'amp': 4, 'd': 0.3},
 {'t': 7.98, 'a': 'face', 'actor': 'pres', 'face': 'shock'},
 {'t': 8.32, 'a': 'hide', 'prop': 'shieldc'}, {'t': 8.32, 'a': 'camkick', 'amp': 0.6, 'd': 0.4},
 # the blast throws her back off her feet: she flies, lands on her back and skids, dust puffing up
 # SENT FLYING: high and far back, she lands hard on her back, skids, dust bursting up
 {'t': 8.34, 'a': 'walk', 'actor': 'pres', 'to': [-4.8, -127.8], 'speed': 17, 'arc': 3.4, 'yaw': 0},
 {'t': 8.34, 'a': 'anim', 'actor': 'pres', 'name': 'knocked', 'd': 0.66}, {'t': 9.0, 'a': 'anim', 'actor': 'pres', 'name': 'downed', 'd': 4.0},
 {'t': 9.0, 'a': 'walk', 'actor': 'pres', 'to': [-4.6, -126.0], 'speed': 5, 'yaw': 0},
 {'t': 9.0, 'a': 'camkick', 'amp': 0.45, 'd': 0.35}, {'t': 9.0, 'a': 'face', 'actor': 'pres', 'face': 'scared'},
 {'t': 9.0, 'a': 'fx', 'kind': 'smoke', 'at': [-4.8, 0.6, -127.6], 'd': 1.0, 'n': 26, 'size': 2.6, 'radius': 2.0, 'color': [0.76, 0.69, 0.58]},
 {'t': 8.32, 'a': 'fx', 'kind': 'shards', 'at': [-6.3, 4.4, -141.4], 'd': 0.9, 'n': 40, 'color': [1.0, 0.86, 0.45]},
 {'t': 8.32, 'a': 'fx', 'kind': 'sparkle', 'at': [-6.3, 4.3, -141.4], 'd': 0.8, 'n': 45, 'radius': 4.0, 'color': [1.0, 0.9, 0.55]},   # a burst of golden light
 {'t': 8.36, 'a': 'fx', 'kind': 'motes', 'at': [-6.3, 3.4, -141.0], 'd': 1.6, 'n': 50, 'radius': 3.6, 'size': 0.5, 'color': [1.0, 0.86, 0.5]},
 {'t': 8.6, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [0, 0, 0], 'd': 0.5},
]
for k in range(len(centres)):
    A.append({'t': 0, 'a': 'hide', 'prop': f'hex{k}'})
for pid, p0, v, sp, half in debris:
    A.append({'t': 0, 'a': 'hide', 'prop': pid})
    A += tumble(pid, 1.7, p0, v, spin=sp, half=half, rest=0.3, friction=0.6, life=11.0, fade_at_rest=99)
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
  'from': {'pos': [10, 6.5, -120], 'look': [-5, 4.5, -140]}, 'to': {'pos': [8, 5.0, -118], 'look': [-5, 2.0, -131]}},
 {'id': 'arrows bounce off (tracking)', 't': 9.3, 'd': 3.6, 'ease': 'inout', 'fov': [60, 52], 'hand': 0.16, 'orbit': 18,
  'from': {'pos': [20, 5, -128], 'look': [5, 6, -136]}, 'to': {'pos': [16, 4.2, -132], 'look': [1, 3, -142]}},
]
story = {'id': 's117_entrance_preview', 'title': 'entrance', 'duration': 12.9, 'fps': 30, 'map': 'academy', 'frame': [1080, 1920],
         'lighting': {'clockTime': 14.5}, 'look': look, 'bgm': 'youtube', 'actors': {'pres': dict(CAST['pres'], start=[2000, 2000, 0], num=None)},
         'props': props, 'shots': shots, 'actions': sorted(A, key=lambda a: a['t']), 'sfx': [], 'captionChunks': [], 'captions': []}
os.makedirs(f'{ROOT}/stories/series117/preview', exist_ok=True)
sp = 'stories/series117/preview/entrance_story.json'
json.dump(story, open(f'{ROOT}/{sp}', 'w'))
subprocess.run(['node', 'preview/render.mjs', '--story', sp, '--out', 'renders/s117_entrance_preview.mp4'], check=True, cwd=ROOT)
