"""Frame-by-frame review sheets: the first, middle and last frame of every shot, labelled, 12 shots per sheet.

usage: python3 tools/contact_sheets.py stories/<id>/story.json [--out stories/<id>/review] [--jobs 4] [--per 12] [--only 3,7,12]
Renders stills with preview/render.mjs (in --jobs parallel processes), then tiles them with PIL.
"""
import argparse
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ap = argparse.ArgumentParser()
ap.add_argument('story')
ap.add_argument('--out')
ap.add_argument('--jobs', type=int, default=4)
ap.add_argument('--per', type=int, default=12)
ap.add_argument('--only', default='')
ap.add_argument('--norender', action='store_true')
a = ap.parse_args()
story_rel = os.path.relpath(os.path.abspath(a.story), ROOT)
story = json.load(open(os.path.join(ROOT, story_rel)))
out = os.path.abspath(a.out or os.path.join(os.path.dirname(a.story), 'review'))
stills = os.path.join(ROOT, 'preview', '.review', story['id'])
os.makedirs(stills, exist_ok=True)
os.makedirs(out, exist_ok=True)

shots = story['shots']
only = {int(x) for x in a.only.split(',') if x}
rows = []
for k, s in enumerate(shots):
    if only and k + 1 not in only:
        continue
    t0, d = s['t'], s['d']
    ts = [round(t0 + 0.04, 2), round(t0 + d / 2, 2), round(t0 + max(0.05, d - 0.06), 2)]
    rows.append((k + 1, s['id'], ts))
times = sorted({t for r in rows for t in r[2]})

if not a.norender:
    chunks = [times[i::a.jobs] for i in range(a.jobs)]
    procs = []
    for c in chunks:
        if not c:
            continue
        procs.append(subprocess.Popen(['node', 'preview/render.mjs', '--story', story_rel, '--stills', ','.join(map(str, sorted(c))),
                                       '--stillsDir', stills], cwd=ROOT, stdout=subprocess.DEVNULL))
    bad = [p.wait() for p in procs]
    if any(bad):
        sys.exit('render failed')

W, H = 216, 384
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except OSError:
    font = ImageFont.load_default()
LAB = 40
sheets = []
for si in range(0, len(rows), a.per):
    part = rows[si:si + a.per]
    cols = 2   # two shots (6 frames) per row
    nrow = (len(part) + cols - 1) // cols
    img = Image.new('RGB', (cols * (3 * W + 16), nrow * (H + LAB)), (20, 20, 24))
    dr = ImageDraw.Draw(img)
    for j, (num, name, ts) in enumerate(part):
        x0 = (j % cols) * (3 * W + 16)
        y0 = (j // cols) * (H + LAB)
        label = f"{num}. {name}"
        dr.text((x0 + 4, y0 + 3), label[:70], fill=(255, 230, 90), font=font)
        dr.text((x0 + 4, y0 + 21), label[70:140], fill=(255, 230, 90), font=font)
        for c, t in enumerate(ts):
            f = os.path.join(stills, f'still_{t:.2f}.jpg')
            if os.path.exists(f):
                im = Image.open(f).convert('RGB').resize((W, H))
                img.paste(im, (x0 + c * W, y0 + LAB))
            dr.text((x0 + c * W + 4, y0 + LAB + H - 18), f'{t:.2f}s', fill=(255, 255, 255), font=font)
    p = os.path.join(out, f'sheet_{si // a.per + 1:02d}.jpg')
    img.save(p, quality=86)
    sheets.append(p)
print('\n'.join(sheets))
