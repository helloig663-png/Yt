"""Places sheet: one labelled 9:16 still per camera, with each place's own lighting and its story props in place.

usage: python3 tools/places_sheet.py <places.json> <out.jpg> [--cols 4] [--title "..."]
places.json = {"map": "knock_town", "look": {...optional story look...},
               "props": {"door": {"model": "front_door", "pos": [x, y, z], "yaw": 0, "limbs": {"door": [0, -60, 0]}}, ...},
               "actors": {"ren": {...spec..., "start": [x, z, yaw]}, ...}      # optional, for scale
               "items": [{"label": "REN'S HOUSE - hall", "preset": "nightin", "pos": [x, y, z], "look": [x, y, z], "fov": 50}, ...]}
Renders with preview/render.mjs --stills (one shot per item, light presets switched between them), then tiles with PIL.
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def main():
    args = sys.argv[1:]
    spec = json.load(open(args[0]))
    out = args[1]
    cols = int(args[args.index('--cols') + 1]) if '--cols' in args else 4
    title = args[args.index('--title') + 1] if '--title' in args else ''
    W, H = spec.get('frame', [540, 960])
    shots, actions, times = [], [], []
    for i, it in enumerate(spec['items']):
        t = i * 0.5
        shots.append({'id': f'p{i}', 't': t, 'd': 0.5, 'ease': 'linear', 'fov': [it.get('fov', 50)] * 2,
                      'from': {'pos': it['pos'], 'look': it['look']}, 'to': {'pos': it['pos'], 'look': it['look']}})
        actions.append({'t': t, 'a': 'light', 'preset': it.get('preset', 'day'), 'd': 0.01})
        times.append(round(t + 0.25, 3))
    props = {}
    for pid, p in spec.get('props', {}).items():
        props[pid] = {k: v for k, v in p.items() if k != 'limbs'}
        props[pid].setdefault('scale', 1)
        for limb, rot in (p.get('limbs') or {}).items():
            actions.append({'t': 0, 'a': 'limb', 'prop': pid, 'limb': limb, **(rot if isinstance(rot, dict) else {'rot': rot}), 'd': 0.01})
    actors = {}
    for aid, a in spec.get('actors', {}).items():
        actors[aid] = dict(a, num=None)
        if a.get('face'):
            actions.append({'t': 0, 'a': 'face', 'actor': aid, 'face': a['face']})
        if a.get('h'):   # standing on something (a plinth)
            actions.append({'t': 0, 'a': 'place', 'actor': aid, 'pos': [a['start'][0], a['start'][1]], 'yaw': a['start'][2], 'h': a['h']})
    for e in spec.get('fx', []):                               # particle emitters to show running
        actions.append({'t': -30, 'd': 999, 'a': 'fx', 'kind': 'ps', **e})
    base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
    look = dict(base['look'])
    look.update(spec.get('look', {}))
    REN = json.load(open(os.path.join(ROOT, 'shared', 'characters.json')))['ren']
    story = {'id': 'places', 'title': 'places', 'duration': round(len(times) * 0.5 + 0.2, 2), 'fps': 30, 'map': spec['map'], 'frame': [W, H],
             'lighting': {'clockTime': 14.5}, 'look': look, 'bgm': 'youtube',
             'actors': actors or {'dummy': dict(REN, start=[2000, 2000, 0], num=None)},
             'props': props, 'shots': shots, 'actions': sorted(actions, key=lambda a: a['t']), 'sfx': [], 'captionChunks': [], 'captions': []}
    tmp = os.path.join(ROOT, 'preview', '.places', os.path.splitext(os.path.basename(out))[0])   # one folder per sheet: several can render at once
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        if f.startswith('still_'):
            os.remove(os.path.join(tmp, f))
    sp = os.path.join(tmp, 'story.json')
    json.dump(story, open(sp, 'w'))
    subprocess.run(['node', os.path.join(ROOT, 'preview', 'render.mjs'), '--story', os.path.relpath(sp, ROOT),
                    '--stills', ','.join(str(x) for x in times), '--stillsDir', tmp], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    tw, th = 360, 640
    fp = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    font = ImageFont.truetype(fp, 24) if os.path.exists(fp) else ImageFont.load_default()
    small = ImageFont.truetype(fp, 17) if os.path.exists(fp) else font
    head = 56 if title else 10
    rows = (len(times) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (tw + 10) + 10, head + rows * (th + 44) + 6), (238, 242, 248))
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((sheet.width // 2, 30), title, fill=(25, 25, 30), font=font, anchor='mm')
    for i, (it, t) in enumerate(zip(spec['items'], times)):
        r, c = divmod(i, cols)
        im = Image.open(os.path.join(tmp, f'still_{t:.2f}.jpg')).resize((tw, th if H > W else tw * H // W))
        x, y = 10 + c * (tw + 10), head + r * (th + 44)
        sheet.paste(im, (x, y))
        d.text((x + tw // 2, y + th + 18), it['label'], fill=(25, 25, 30), font=small, anchor='mm')
    sheet.save(out, quality=88)
    print('wrote', out)


if __name__ == '__main__':
    main()
