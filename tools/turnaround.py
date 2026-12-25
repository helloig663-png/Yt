"""Turnaround sheets: front, 3/4, side and back of every model or character, one labelled row each.

usage: python3 tools/turnaround.py <items.json> <out.jpg> [--title "..."] [--cols 4]
items.json = [{"label": "THE GIANT (grin)",
               "prop": {"model": "giant_grin", "scale": 1, "colors": {...}},      # or
               "actor": {...actor spec...}, "face": "happy", "anim": "wave",
               "limbs": {"lid": [-105, 0, 0]},                                    # prop limb poses (degrees)
               "h": 23,                                                          # height to frame (studs)
               "y": 0,                                                           # prop height off the ground
               "extra": [{"actor": "ren", "dx": 8}],                             # optional size reference
               "views": ["front", "3/4", "side", "back"]}]
Renders on the suburb lawn (z = 150, away from houses) in daylight with the preview engine, then tiles with PIL.
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
REN = json.load(open(os.path.join(ROOT, 'shared', 'characters.json')))['ren']
VIEW = {'front': 0, '3/4': 40, 'side': 90, 'back': 180, '3/4 back': 140, 'left': -90}


def main():
    args = sys.argv[1:]
    items = json.load(open(args[0]))
    out = args[1]
    title = args[args.index('--title') + 1] if '--title' in args else ''
    W, H = 600, 800
    actors, props, actions, shots, times = {}, {}, [], [], []
    t = 0.0
    for i, it in enumerate(items):
        x, z = -280 + i * 46, 150
        y0 = it.get('y', 0)
        if 'prop' in it:
            pid = f'p{i}'
            pd = dict(it['prop'])
            pd['pos'] = [x - it.get('dx', 0), 0.2 + y0, z - it.get('dz', 0)]                # dx: the model's own centre line (a door hangs off its hinge)
            pd['yaw'] = it.get('yaw', 0)
            props[pid] = pd
            for limb, rot in (it.get('limbs') or {}).items():
                actions.append({'t': 0, 'a': 'limb', 'prop': pid, 'limb': limb, **(rot if isinstance(rot, dict) else {'rot': rot}), 'd': 0.01})
        if 'actor' in it:
            aid = f'a{i}'
            spec = dict(it['actor'])
            spec['start'] = [x, z, 0]
            spec['num'] = None
            actors[aid] = spec
            if it.get('face'):
                actions.append({'t': 0, 'a': 'face', 'actor': aid, 'face': it['face']})
            if it.get('anim'):
                actions.append({'t': 0, 'a': 'anim', 'actor': aid, 'name': it['anim'], 'd': 999})
            if it.get('pose'):                                                          # joint angles, e.g. {"lSx": 1.4}
                actions.append({'t': 0, 'a': 'anim', 'actor': aid, 'name': 'pose', 'd': 999, 'pose': it['pose'], 'ramp': 0.001, 'snap': True})
            for k, at in enumerate(it.get('attach', [])):
                props[f'at{i}_{k}'] = {'model': at['model'], 'scale': at.get('scale', 1), 'colors': at.get('colors', {}),
                                       'attach': {'actor': aid, 'bone': at.get('bone', 'rhand'), 'offset': at.get('offset', [0, 0, 0]), 'rot': at.get('rot', [0, 0, 0])}}
        for k, ep in enumerate(it.get('props_extra', [])):
            dp = ep.get('dpos', [0, 0, 0])
            props[f'ex{i}_{k}'] = {'model': ep['model'], 'scale': ep.get('scale', 1), 'pos': [x + dp[0], 0.2 + y0 + dp[1], z + dp[2]], 'yaw': ep.get('yaw', 0), 'colors': ep.get('colors', {})}
        for k, ex in enumerate(it.get('extra', [])):
            aid = f'x{i}_{k}'
            spec = dict(REN if ex.get('actor') == 'ren' else (ex['actor'] if isinstance(ex.get('actor'), dict) else ex['spec']))
            spec['start'] = [x + ex.get('dx', 6), z + ex.get('dz', 0), ex.get('yaw', 0)]
            spec['num'] = None
            actors[aid] = spec
            if ex.get('h'):   # standing on something (a plinth, a stair)
                actions.append({'t': 0, 'a': 'place', 'actor': aid, 'pos': [x + ex.get('dx', 6), z + ex.get('dz', 0)], 'yaw': ex.get('yaw', 0), 'h': ex['h']})
        h = it.get('h', 5.5)
        cy = y0 + 0.2 + h * it.get('cy', 0.52)
        dist = it.get('dist', max(4.2, h * 1.75))
        for v in it.get('views', ['front', '3/4', 'side', 'back']):
            if v in ('back', '3/4 back') and 'prop' in it and not it.get('extra'):
                # a prop's back, lit: a twin turned 180 deg toward the sun
                pid = f'pb{i}_{v}'
                pd = dict(it['prop']); pd['pos'] = [x + it.get('dx', 0), 0.2 + y0, z + 90]; pd['yaw'] = it.get('yaw', 0) + 180
                props[pid] = pd
                for limb, rot in (it.get('limbs') or {}).items():
                    actions.append({'t': 0, 'a': 'limb', 'prop': pid, 'limb': limb, **(rot if isinstance(rot, dict) else {'rot': rot}), 'd': 0.01})
                a = math.radians(VIEW[v] - 180)
                pos = [round(x + math.sin(a) * dist, 3), round(cy + h * 0.08, 3), round(z + 90 - math.cos(a) * dist, 3)]
                shots.append({'id': f'{i} {v}', 't': round(t, 3), 'd': 0.1, 'ease': 'linear', 'fov': [40, 40],
                              'from': {'pos': pos, 'look': [x, cy, z + 90]}, 'to': {'pos': pos, 'look': [x, cy, z + 90]}})
                times.append(round(t + 0.05, 3))
                t += 0.1
                continue
            if v in ('back', '3/4 back') and 'actor' in it and 'prop' not in it:
                # backs lit: a twin turned 180 deg toward the sun, seen from the sunny side (a back in shadow renders black); twins stand 90 studs behind, clear of every other item's cameras
                aid = f'b{i}_{v}'
                spec = dict(it['actor']); spec['start'] = [900, 900, 180]; spec['num'] = None
                actors[aid] = spec
                # on stage only for its own shot, or it peeks out from behind the heads in the front views
                actions.append({'t': round(t, 3), 'a': 'place', 'actor': aid, 'pos': [x, z + 90], 'yaw': 180})
                actions.append({'t': round(t + 0.1, 3), 'a': 'place', 'actor': aid, 'pos': [900, 900], 'yaw': 180})
                if it.get('face'):
                    actions.append({'t': 0, 'a': 'face', 'actor': aid, 'face': it['face']})
                if it.get('pose'):
                    actions.append({'t': round(t, 3), 'a': 'anim', 'actor': aid, 'name': 'pose', 'd': 0.1, 'pose': it['pose'], 'ramp': 0.001, 'snap': True})
                a = math.radians(VIEW[v] - 180)
                pos = [round(x + math.sin(a) * dist, 3), round(cy + h * 0.08, 3), round(z + 90 - math.cos(a) * dist, 3)]
                shots.append({'id': f'{i} {v}', 't': round(t, 3), 'd': 0.1, 'ease': 'linear', 'fov': [40, 40],
                              'from': {'pos': pos, 'look': [x, cy, z + 90]}, 'to': {'pos': pos, 'look': [x, cy, z + 90]}})
                times.append(round(t + 0.05, 3))
                t += 0.1
                continue
            if v in ('top', 'high'):
                el = math.radians(84 if v == 'top' else 50)
                pos = [x, round(cy + math.sin(el) * dist, 3), round(z - math.cos(el) * dist, 3)]
            else:
                a = math.radians(VIEW[v])
                # model front faces -Z: the 'front' camera sits at -Z looking +Z; positive angles go round to the model's right (+X)
                pos = [round(x + math.sin(a) * dist, 3), round(cy + h * 0.08, 3), round(z - math.cos(a) * dist, 3)]
            shots.append({'id': f'{i} {v}', 't': round(t, 3), 'd': 0.1, 'ease': 'linear', 'fov': [40, 40],
                          'from': {'pos': pos, 'look': [x, cy, z]}, 'to': {'pos': pos, 'look': [x, cy, z]}})
            times.append(round(t + 0.05, 3))
            t += 0.1
    base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
    look = dict(base['look'])
    look.update(sunDir=[0.4, 0.8, -0.5])
    if '--pbr' in args:                              # physically based surfaces, like the maps that use them
        look.update(pbr=True)
    story = {'id': 'turnaround', 'title': 'turnaround', 'duration': round(t + 0.2, 2), 'fps': 30, 'map': 'suburb', 'frame': [W, H],
             'lighting': {'clockTime': 14.5}, 'look': look, 'actors': actors or {'dummy': dict(REN, start=[900, 900, 0], num=None)},
             'props': props, 'shots': shots, 'actions': actions, 'sfx': [], 'captionChunks': [], 'captions': []}
    tmp = os.path.join(ROOT, 'preview', '.turnaround', os.path.splitext(os.path.basename(out))[0])   # one folder per sheet: several can render at once
    os.makedirs(tmp, exist_ok=True)
    sp = os.path.join(tmp, 'story.json')
    json.dump(story, open(sp, 'w'))
    for f in os.listdir(tmp):
        if f.startswith('still_'):
            os.remove(os.path.join(tmp, f))
    subprocess.run(['node', os.path.join(ROOT, 'preview', 'render.mjs'), '--story', os.path.relpath(sp, ROOT),
                    '--stills', ','.join(str(x) for x in times), '--stillsDir', tmp], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    # tile
    tw, th = 300, 400
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default()
    small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else font
    head = 60 if title else 10
    grid = int(args[args.index('--grid') + 1]) if '--grid' in args else 0
    if grid:   # one tile per item (its first view), labelled underneath
        rows = (len(items) + grid - 1) // grid
        sheet = Image.new('RGB', (grid * tw + 20, head + rows * (th + 40) + 10), (238, 242, 248))
        d = ImageDraw.Draw(sheet)
        if title:
            d.text((sheet.width // 2, 32), title, fill=(25, 25, 30), font=font, anchor='mm')
        k = 0
        for i, it in enumerate(items):
            r, c = divmod(i, grid)
            im = Image.open(os.path.join(tmp, f'still_{times[k]:.2f}.jpg')).resize((tw - 6, th - 6))
            sheet.paste(im, (10 + c * tw + 3, head + r * (th + 40)))
            d.text((10 + c * tw + tw // 2, head + r * (th + 40) + th + 12), it['label'], fill=(25, 25, 30), font=small, anchor='mm')
            k += len(it.get('views', ['front', '3/4', 'side', 'back']))
        sheet.save(out, quality=90)
        print('wrote', out)
        return
    ncol = max(len(it.get('views', ['front', '3/4', 'side', 'back'])) for it in items)
    sheet = Image.new('RGB', (ncol * tw + 20, head + len(items) * (th + 40) + 10), (238, 242, 248))
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((sheet.width // 2, 32), title, fill=(25, 25, 30), font=font, anchor='mm')
    k = 0
    for r, it in enumerate(items):
        y = head + r * (th + 40)
        d.text((14, y + 4), it['label'], fill=(25, 25, 30), font=font)
        for c, v in enumerate(it.get('views', ['front', '3/4', 'side', 'back'])):
            im = Image.open(os.path.join(tmp, f'still_{times[k]:.2f}.jpg')).resize((tw - 6, th - 6))
            sheet.paste(im, (10 + c * tw + 3, y + 34))
            d.text((10 + c * tw + 10, y + 40), v, fill=(255, 255, 255), font=small, stroke_width=2, stroke_fill=(0, 0, 0))
            k += 1
    sheet.save(out, quality=90)
    print('wrote', out)


if __name__ == '__main__':
    main()
