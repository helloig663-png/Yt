"""The three Enigmata kids from all sides (they float: no legs, clouds of purple mist) -> sheets/enigmata_kids.jpg.   usage (repo root): python3 stories/series117/kids_sheet.py   (after cast.py; one renderer per kid)"""
import json
import subprocess

from PIL import Image, ImageDraw, ImageFont

D = 'stories/series117/sheets/'
I = json.load(open(D + 'old_items.json'))
kids = [it for it in I if 'ENIGMATA' in it['label']]
ps = []
for k, it in enumerate(kids):
    it = {**it, 'cy': 0.5, 'h': it['h'] * 1.16, 'plinth': 3.0}
    json.dump([it], open(f'preview/.places/kid{k}.json', 'w')); ps.append(subprocess.Popen(['python3', 'tools/turnaround.py', f'preview/.places/kid{k}.json', f'preview/.places/kid{k}.jpg', '--pbr'], stdout=subprocess.DEVNULL))
assert not [p for p in ps if p.wait()]
rows = [Image.open(f'preview/.places/kid{k}.jpg').convert('RGB') for k in range(len(kids))]
im = Image.new('RGB', (rows[0].width, 64 + sum(r.height for r in rows)), (238, 242, 248)); y = 64
ImageDraw.Draw(im).text((im.width // 2, 34), 'THE KIDS OF THE SEVENTH PATH: THEY FLOAT', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26), fill=(25, 25, 30), anchor='mm')
for r in rows:
    im.paste(r, (0, y)); y += r.height
im.save(D + 'enigmata_kids.jpg', quality=92); print('sheet', im.size)
