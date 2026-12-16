import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = '/home/user/Yt'
A = json.load(open(f'{ROOT}/stories/series117/cast_actors.json'))
base = json.load(open(f'{ROOT}/stories/03_last_words/story.json'))
look = dict(base['look']); look.update(sunDir=[-0.35, 0.85, 0.45])
actors = {'ren': dict(A['ren'], start=[0, -137.8, 0], num=None, face='scared'),
          'milo': dict(A['milo'], start=[1.4, -134.2, 0], num=None, face='scared')}
props = {'mon': {'model': 'crawler', 'pos': [0, 0.2, -170], 'yaw': 180, 'scale': 1},
         'wall': {'model': 'arena_wall', 'pos': [0, 0.2, -161.0], 'yaw': 0, 'scale': 1},
         'rubble': {'model': 'rubble', 'pos': [0, 0.2, -154], 'yaw': 0, 'scale': 1},
         'shield': {'model': 'barrier_cracked', 'pos': [0, 0.2, -142.5], 'yaw': 0, 'scale': 1.2},
         'arrow1': {'model': 'arrow', 'pos': [2.5, 6.5, -146], 'yaw': 200, 'scale': 1.2},
         'arrow2': {'model': 'arrow', 'pos': [-2.2, 4.0, -145], 'yaw': 150, 'scale': 1.2},
         'broom': {'model': 'broom', 'pos': [0, -50, 0], 'yaw': 0, 'scale': 1}}
acts = [
 # 1. the wall bursts, it crawls out of the dust
 {'t': 0, 'a': 'hide', 'prop': 'wall'}, {'t': 0, 'a': 'hide', 'prop': 'shield'}, {'t': 0, 'a': 'hide', 'prop': 'arrow1'}, {'t': 0, 'a': 'hide', 'prop': 'arrow2'},
 {'t': 0, 'a': 'place', 'actor': 'ren', 'pos': [2000, 2000], 'yaw': 0, 'h': 0}, {'t': 0, 'a': 'place', 'actor': 'milo', 'pos': [2004, 2000], 'yaw': 0, 'h': 0},
 {'t': 0, 'a': 'move', 'prop': 'mon', 'to': [0, 0.2, -161], 'yaw': 180, 'd': 1.6, 'ease': 'linear', 'stomp': 22, 'freq': 6},
 {'t': 0, 'a': 'fx', 'kind': 'smoke', 'at': [0, 2.5, -156], 'd': 1.8, 'n': 46, 'color': [0.72, 0.66, 0.58]},
 {'t': 0.2, 'a': 'fx', 'kind': 'shards', 'at': [0, 4, -158], 'd': 1.0, 'n': 16, 'color': [0.6, 0.55, 0.5]},
 # 2. Preservation's shield cracks on the first hit, the Hunt's arrows bounce off
 {'t': 2.0, 'a': 'place', 'prop': 'mon', 'pos': [0, 0.2, -159], 'yaw': 180}, {'t': 2.0, 'a': 'show', 'prop': 'shield'},
 {'t': 2.0, 'a': 'show', 'prop': 'arrow1'}, {'t': 2.0, 'a': 'show', 'prop': 'arrow2'},
 {'t': 2.0, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [70, 0, 0], 'd': 0.3},
 {'t': 2.2, 'a': 'fx', 'kind': 'shards', 'at': [0, 4.5, -143.3], 'd': 0.9, 'n': 20, 'color': [1.0, 0.85, 0.45]},
 # 3. Ren with his broom between the monster and Milo; the claw goes up
 {'t': 3.9, 'a': 'hide', 'prop': 'shield'}, {'t': 3.9, 'a': 'hide', 'prop': 'arrow1'}, {'t': 3.9, 'a': 'hide', 'prop': 'arrow2'},
 {'t': 3.95, 'a': 'place', 'prop': 'mon', 'pos': [0, 0.2, -158], 'yaw': 180}, {'t': 4.0, 'a': 'place', 'actor': 'ren', 'pos': [0, -140.0], 'yaw': 0, 'h': 0}, {'t': 4.0, 'a': 'place', 'actor': 'milo', 'pos': [1.8, -136.4], 'yaw': 20, 'h': 0},
 {'t': 4.0, 'a': 'anim', 'actor': 'ren', 'name': 'hold', 'd': 4, 'arms': True}, {'t': 4.0, 'a': 'anim', 'actor': 'milo', 'name': 'crouch', 'd': 4},
 {'t': 4.0, 'a': 'attach', 'prop': 'broom', 'actor': 'ren', 'bone': 'rhand', 'offset': [0, 0.0, -0.3], 'rot': [-60, 0, 0]},
 {'t': 4.0, 'a': 'limb', 'prop': 'mon', 'limb': 'armR', 'rot': [118, 0, 0], 'd': 0.3}, {'t': 4.0, 'a': 'limb', 'prop': 'mon', 'limb': 'jaw', 'rot': [-28, 0, 0], 'd': 0.3},
]
for k, v in (('ren', 'scared'), ('milo', 'scared')):
    acts.append({'t': 0, 'a': 'face', 'actor': k, 'face': v})
shots = [
 {'id': '1 bursts out', 't': 0, 'd': 2.0, 'fov': [56, 56], 'from': {'pos': [10, 6, -126], 'look': [0, 6.5, -156]}, 'to': {'pos': [10, 6, -126], 'look': [0, 6.5, -156]}},
 {'id': '2 shield cracks', 't': 2.0, 'd': 2.0, 'fov': [56, 56], 'from': {'pos': [18, 7, -128], 'look': [0, 6, -150]}, 'to': {'pos': [18, 7, -128], 'look': [0, 6, -150]}},
 {'id': '3 claw up over Ren + Milo', 't': 4.0, 'd': 2.0, 'fov': [62, 62], 'from': {'pos': [12, 4.5, -126], 'look': [0, 8.5, -148]}, 'to': {'pos': [12, 4.5, -126], 'look': [0, 8.5, -148]}},
 {'id': '4 roar', 't': 6.0, 'd': 2.0, 'fov': [50, 50], 'from': {'pos': [6, 9, -131], 'look': [0, 7.5, -150]}, 'to': {'pos': [6, 9, -131], 'look': [0, 7.5, -150]}},
]
story = {'id': 'attack', 'title': 'attack', 'duration': 8.2, 'fps': 30, 'map': 'academy', 'frame': [540, 960], 'lighting': {'clockTime': 14.5},
         'look': look, 'bgm': 'youtube', 'actors': actors, 'props': props, 'shots': shots, 'actions': sorted(acts, key=lambda a: a['t']),
         'sfx': [], 'captionChunks': [], 'captions': []}
d = f'{ROOT}/preview/.attack'; os.makedirs(d, exist_ok=True)
for f in os.listdir(d):
    if f.startswith('still_'): os.remove(os.path.join(d, f))
json.dump(story, open(f'{d}/story.json', 'w'))
times = [1.3, 2.9, 5.0, 7.0]
subprocess.run(['node', f'{ROOT}/preview/render.mjs', '--story', 'preview/.attack/story.json', '--stills', ','.join(map(str, times)), '--stillsDir', d], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
tw, th = 360, 640
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
sheet = Image.new('RGB', (4 * (tw + 10) + 10, th + 100), (238, 242, 248)); dr = ImageDraw.Draw(sheet)
dr.text((sheet.width // 2, 26), 'THE CRAWLER ATTACKS (preview)', fill=(25, 25, 30), font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24), anchor='mm')
for i, (t, sh) in enumerate(zip(times, shots)):
    im = Image.open(f'{d}/still_{t:.2f}.jpg').resize((tw, th)); x = 10 + i * (tw + 10)
    sheet.paste(im, (x, 50)); dr.text((x + tw // 2, 50 + th + 22), sh['id'].upper(), fill=(25, 25, 30), font=font, anchor='mm')
sheet.save(f'{ROOT}/stories/series117/sheets/monster_attack.jpg', quality=90)
print('ok')
