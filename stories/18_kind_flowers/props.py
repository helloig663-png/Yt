"""Story 17 prop sheets -> sheets/props<k>.jpg + props_all.jpg.   usage (repo root): python3 stories/18_kind_flowers/props.py [1 2 3 ...]"""
import json
import os
import subprocess
import sys

D = 'stories/18_kind_flowers/'
it = lambda label, model, h, y=0.0, views=('front', '3/4'), limbs=None, p=None, **kw: {'label': label, 'prop': {'model': model, 'scale': 1, 'colors': {}, **(p or {})}, 'h': h, 'y': y, 'views': list(views), **({'limbs': limbs} if limbs else {}), **kw}
ex = lambda model, pos=(0, 0, 0), **k: {'model': model, 'dpos': list(pos), **k}
S = {
    1: [it("THE BLACK SACK", 'sack_shut', 4.4, dist=9), it('FULL OF FLOWERS', 'sack_open', 4.6, dist=9), it('OVER HIS SHOULDER', 'sack_slung', 4.6, y=4.0, cy=-1.6 + 1.6, dist=9)],
    2: [it("THE MAP: 63 RED CROSSES", 'map18', 4.6, y=2.6, cy=0, dist=8), it('FLOWER FRIDAY', 'chart18', 6.0, y=3.2, cy=0, dist=10), it('THE LIST', 'list18', 3.4, y=2.2, cy=0, dist=6.4)],
    3: [it('A DAISY', 'fl_daisy', 1.9, y=1.0, cy=0.1, dist=3.4), it('A TULIP', 'fl_tulip', 2.3, y=1.0, cy=0.2, dist=4.0), it('A ROSE', 'fl_rose', 2.3, y=1.0, cy=0.25, dist=4.0), it('A POPPY', 'fl_poppy', 2.3, y=1.0, cy=0.2, dist=4.0)],
    4: [it("THE TEACHER'S LAWN MOWER", 'mower18', 5.0, dist=10), it('MR MOSS HATES VISITORS', 'sign18', 5.4, dist=10), it("MRS BELL'S BREAD", 'bread18', 2.4, dist=5.4)],
    5: [it('ONE OF THE CATS', 'cat_sit', 2.6, dist=5.0), it('ANOTHER ONE', 'cat_grey', 2.6, dist=5.0), it('SUPPER', 'cat_eat', 2.8, dist=5.6, props_extra=[ex('cat_bowl', (0, 0, -0.92))]), it('FULL AND ASLEEP', 'cat_curl', 1.6, dist=4.0)],
    6: [it("REN'S DOOR", 'door_ren18', 9.0, dist=16), it("MR MOSS'S DOOR", 'door_moss', 9.0, dist=16), it("MRS BELL'S DOOR", 'door_bell', 9.0, dist=16)],
    7: [it('HIS LANTERN', 'lantern18', 2.4, dist=4.6), it('FLOWERS IN A JAM JAR', 'jar18_tulip', 2.3, dist=4.4), it('A WARM BLANKET', 'blanket18', 1.8, dist=5.0), it('OIL FOR THE BIKES', 'oilcan18', 1.9, dist=4.2)],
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
ImageDraw.Draw(im).text((im.width // 2, 46), "KIND FLOWERS: PROPS", font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 46), fill=(25, 25, 30), anchor='mm')
for i, c in enumerate(cols):
    y = 90
    for a in c:
        im.paste(a, (10 + i * w, y)); y += a.height
im.thumbnail((2400, 2400)); im.save(D + 'sheets/props_all.jpg', quality=90); print(im.size, 'exit', bad)
