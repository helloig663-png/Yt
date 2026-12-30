"""Story 16 prop sheets -> sheets/props<k>.jpg + props_all.jpg.   usage (repo root): python3 stories/16_feelings_soup/props.py [1 2 3 ...]"""
import json
import os
import subprocess
import sys

D = 'stories/16_feelings_soup/'
it = lambda label, model, h, y=0.0, views=('front', '3/4'), limbs=None, p=None, **kw: {'label': label, 'prop': {'model': model, 'scale': 1, 'colors': {}, **(p or {})}, 'h': h, 'y': y, 'views': list(views), **({'limbs': limbs} if limbs else {}), **kw}
ex = lambda model, pos=(0, 0, 0), **k: {'model': model, 'dpos': list(pos), **k}
S = {
    1: [it('THE BIG SILVER POT', 'soup_pot', 4.6, y=1.0, dist=11, p={'pitch': -32}, props_extra=[ex('pot_lid', (3.2, 0, 0.4))]), it('... FULL OF HAPPY SOUP', 'soup_pot_happy', 4.6, y=1.0, dist=11, p={'pitch': -32}), it('... SAD', 'soup_pot_sad', 4.6, y=1.0, dist=11, p={'pitch': -32}), it('... WITH A CRUSH', 'soup_pot_crush', 4.6, y=1.0, dist=11, p={'pitch': -32})],
    2: [it('TASTES LIKE A SNOW DAY', 'tray_happy', 2.2, y=1.3, stand=0.9, cy=0.1, dist=5.6, p={'pitch': -42}), it('TASTES LIKE CRYING', 'tray_sad', 2.2, y=1.3, stand=0.9, cy=0.1, dist=5.6, p={'pitch': -42}), it('TASTES LIKE A PARKING GARAGE', 'tray_machine', 2.2, y=1.3, stand=0.9, cy=0.1, dist=5.6, p={'pitch': -42}), it('TASTES LIKE A CRUSH', 'tray_crush', 2.2, y=1.3, stand=0.9, cy=0.1, dist=5.6, p={'pitch': -42})],
    3: [it('THE LUNCH-O-MATIC', 'lunch_machine', 9.4, dist=17), it('THE VENDING MACHINE', 'vending', 8.6, dist=16)],
    4: [it("MR COBB'S MOP AND BUCKET", 'mop_bucket', 6.4, dist=13, props_extra=[ex('mop', (0.35, 0.3, 0.1)), ex('wet_sign', (3.0, 0, 0.2))]), it('THE PUPPY', 'puppy_sit', 2.2, dist=5.4), it('FLOWERS', 'bouquet', 2.8, dist=6.4, y=0.0)],
    5: [it("THE PIZZA GUY'S PIZZA", 'pizza_box16', 3.8, dist=8), it("GRANDMA'S COOKIES", 'cookies', 1.6, stand=2.0, dist=5), it("REN'S DINNER", 'dinner_plain', 1.6, stand=2.0, dist=5), it('SOUP TIME', 'board_veg', 1.7, stand=2.0, dist=5.6)],
    6: [it('GET WELL', 'get_well', 3.4, y=2.6, cy=-0.6, dist=9.6), it('HEART MONITOR', 'heart_monitor', 2.2, stand=1.6, dist=6), it('THE RECIPE', 'recipe_up', 2.2, y=1.4, cy=0, dist=5), it("COACH BRIGGS' POEM", 'poem', 2.2, y=1.4, cy=0, dist=5), it('FIVE IN THE MORNING', 'clock_5', 2.6, y=1.6, cy=0, dist=6)],
    7: [it('CRUTCHES', 'crutches', 5.4, dist=11), it('DRIP', 'iv_stand', 7.4, dist=14), it('LADLE', 'ladle', 3.8, y=3.9, cy=-0.8, dist=8), it('THANK YOU', 'banner_cobb', 4.0, y=2.2, cy=0, dist=16)],
}
want = [int(a) for a in sys.argv[1:]] or list(S); ps = []
for k in want:
    json.dump(S[k], open(f'{D}sheets/props{k}.json', 'w'))
    while sum(p.poll() is None for p in ps) >= 4:
        next(p for p in ps if p.poll() is None).wait()
    ps.append(subprocess.Popen(['python3', 'tools/turnaround.py', f'{D}sheets/props{k}.json', f'{D}sheets/props{k}.jpg', '--pbr'], stdout=subprocess.DEVNULL))
bad = max([p.wait() for p in ps] + [0])
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
A = {k: Image.open(f'{D}sheets/props{k}.jpg').convert('RGB') for k in S if os.path.exists(f'{D}sheets/props{k}.jpg')}
cols = [[] for _ in range(4)]
for k in sorted(A, key=lambda k: -A[k].height):
    min(cols, key=lambda c: sum(a.height for a in c)).append(A[k])
w = max(a.width for a in A.values()); im = Image.new('RGB', (4 * w + 20, max(sum(a.height for a in c) for c in cols) + 90), (238, 242, 248))
ImageDraw.Draw(im).text((im.width // 2, 46), "FOOD TASTES LIKE THE COOK'S FEELINGS: PROPS", font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 46), fill=(25, 25, 30), anchor='mm')
for i, c in enumerate(cols):
    y = 90
    for a in c:
        im.paste(a, (10 + i * w, y)); y += a.height
im.thumbnail((2400, 2400)); im.save(D + 'sheets/props_all.jpg', quality=90); print(im.size, 'exit', bad)
