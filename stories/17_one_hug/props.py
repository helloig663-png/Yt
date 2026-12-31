"""Story 17 prop sheets -> sheets/props<k>.jpg + props_all.jpg.   usage (repo root): python3 stories/17_one_hug/props.py [1 2 3 ...]"""
import json
import os
import subprocess
import sys

D = 'stories/17_one_hug/'
it = lambda label, model, h, y=0.0, views=('front', '3/4'), limbs=None, p=None, **kw: {'label': label, 'prop': {'model': model, 'scale': 1, 'colors': {}, **(p or {})}, 'h': h, 'y': y, 'views': list(views), **({'limbs': limbs} if limbs else {}), **kw}
ex = lambda model, pos=(0, 0, 0), **k: {'model': model, 'dpos': list(pos), **k}
S = {
    1: [it("MR FINCH'S MITTEN", 'mitten_frame', 4.6, y=2.4, cy=0.2, dist=8), it("MOM'S MITTEN", 'mitten_nail', 3.0, y=2.0, cy=0, dist=6), it('THE RED MITTEN', 'mitten', 1.5, y=1.4, cy=0.4, dist=3.4)],
    2: [it('A FULL HUG', 'hug_full', 1.2, y=1.6, cy=0, dist=3), it('ALMOST EMPTY', 'hug_low', 1.2, y=1.6, cy=0, dist=3), it('GONE', 'hug_out', 1.2, y=1.6, cy=0, dist=3), it('364 DAYS', 'days_364', 3.6, y=2.0, cy=0.2, dist=8)],
    3: [it('THE WEATHER', 'tv_storm', 6.6, dist=13), it('MINUS FORTY', 'thermo17', 4.8, y=2.4, cy=0, dist=9), it('ELEVEN MINUTES', 'stopwatch17', 3.4, y=1.8, cy=0.2, dist=6.6)],
    4: [it('SNOW SHOVEL', 'shovel17_full', 7.0, y=4.6, cy=-0.3, dist=14), it('THE SLED', 'sled17', 3.4, dist=8), it('SNOWBALLS', 'snowball_pile', 1.8, dist=5)],
    5: [it('ICE CREAM IN A BLIZZARD', 'ice_tub', 2.4, dist=5), it('ONE MORE SCOOP', 'ice_cone', 2.6, y=1.0, cy=0.1, dist=5), it('HOT PEPPERS?', 'chilis', 2.0, dist=4.8), it('SPY GLASSES', 'binos', 1.5, y=1.0, cy=0, dist=4)],
    6: [it("REN'S FRONT DOOR", 'door_ren', 9.0, dist=16, props_extra=[ex('mat17', (1.9, 0, -1.6))]), it("MR FINCH'S FRONT DOOR", 'door_finch', 9.0, dist=16)],
    7: [it('ICICLES', 'icicles17', 2.6, y=2.4, cy=-0.5, dist=6), it('SNOW', 'snowheap0', 4.6, dist=9)],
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
ImageDraw.Draw(im).text((im.width // 2, 46), "ONE HUG KEEPS YOU WARM: PROPS", font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 46), fill=(25, 25, 30), anchor='mm')
for i, c in enumerate(cols):
    y = 90
    for a in c:
        im.paste(a, (10 + i * w, y)); y += a.height
im.thumbnail((2400, 2400)); im.save(D + 'sheets/props_all.jpg', quality=90); print(im.size, 'exit', bad)
