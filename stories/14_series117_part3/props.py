"""Part 3 prop sheets -> sheets/props<k>.jpg, all at once.   usage: python3 stories/14_series117_part3/props.py [1 2 3 ...]"""
import json
import os
import subprocess
import sys

D = 'stories/14_series117_part3/'
sys.path.insert(0, D)
from p3_props import shards  # noqa: E402

os.makedirs(D + 'sheets', exist_ok=True)
V = {'color': [150, 96, 255], 'i': 5, 'r': 7, 'y': 0.6, 'halo': 1.3}
it = lambda label, model, h, y=0.0, views=('front', '3/4'), limbs=None, p=None, **kw: {'label': label, 'prop': {'model': model, 'scale': 1, 'colors': {}, **(p or {})}, 'h': h, 'y': y, 'views': list(views), **({'limbs': limbs} if limbs else {}), **kw}
ex = lambda model, pos=(0, 0, 0), **k: {'model': model, 'dpos': list(pos), **k}
S = {
    1: [it("MR SABLE'S DOOR: locked, barred, bolted", 'office_door', 10, dist=16, yaw=180, views=('front', '3/4', 'side')),
        it('THE LIGHT BREAKS THROUGH', 'office_door', 10, dist=16, yaw=180, views=('front', '3/4', 'side'), props_extra=[ex('office_door_glow', (0, 0, -0.012), yaw=180)])],
    2: [it('IT EXPLODES: 18 pieces', 'chalk_dot', 10, dist=17, views=('front', '3/4', 'side'), props_extra=[ex(m, (-x * 1.16 * (1 + 0.02 * k), y * 1.06 + 0.2, -0.6 - 0.5 * (k % 5)), yaw=180 + 23 * (k % 7) - 60) for k, (m, (x, y, z)) in enumerate(shards())]),
        it('HIS WINDOW', 'office_window', 9.4, dist=15, yaw=180, views=('front', '3/4')), it('... FLUNG OPEN', 'office_window', 9.4, dist=19, yaw=180, views=('front', '3/4'), limbs={'winL': [0, 78, 0], 'winR': [0, -78, 0]})],
    3: [it('THE SILVER KEY', 'silver_key', 2.5, y=2.2, cy=0.0, dist=4.7, p={'glow': V}, views=('front', '3/4', 'side')), it('... ON ITS CHAIN', 'silver_key_chain', 5.6, y=5.6, cy=-0.42, dist=9.0, p={'glow': {**V, 'y': -0.65}}, views=('front', '3/4', 'side'))],
    4: [it('THE OLD PAINTING', 'old_painting', 6.8, y=4.4, cy=0.0, dist=17, views=('front', '3/4', 'side')), it('... UNDER ITS CLOTH', 'old_painting', 6.8, y=4.4, cy=0.0, dist=17, views=('front', '3/4', 'side'), props_extra=[ex('dust_cloth')])],
    5: [it('THE BOOK, THE SEVENTH PAGE STILL IN IT', 'oldbook_7', 4.0, stand=2.2, dist=8.4, cy=0.05, views=('high', '3/4', 'top')), it('THE SEVENTH PAGE BURNS', 'oldbook_burn', 4.0, stand=2.2, dist=8.4, cy=0.05, views=('high', '3/4', 'top'), p={'burn': 0.44, 'fire': 5}), it('WHAT IS LEFT OF IT', 'oldbook_burn', 4.0, stand=2.2, dist=8.4, cy=0.05, views=('high', '3/4', 'top'), p={'burn': 1})],
    6: [it('THE SEVENTH STONE', 'stone7', 8.6, dist=14.5, views=('front', '3/4', 'side')), it('ITS EYE HACKED OUT', 'stone7_dead', 8.6, dist=14.5, views=('front', '3/4', 'side')), it('BROKEN', 'stone7_broken', 7.0, dist=17, cy=0.4, views=('front', '3/4', 'side'))],
    7: [it("THE HUNTERS' BOW, DRAWN", 'hunter_bow_drawn', 7.4, y=4.0, cy=0.0, dist=11.5, views=('side', '3/4', 'front')), it('THE HAND OF LIGHT', 'light_claw', 5.0, y=3.2, cy=0.0, dist=12, yaw=180, views=('front', '3/4', 'side'))],
}
want = [int(a) for a in sys.argv[1:]] or list(S)
ps = []
for k in want:
    json.dump(S[k], open(f'{D}sheets/props{k}.json', 'w'))
    while sum(p.poll() is None for p in ps) >= 3:
        ps[0].wait() if ps[0].poll() is None else ps.pop(0)
    ps.append(subprocess.Popen(['python3', 'tools/turnaround.py', f'{D}sheets/props{k}.json', f'{D}sheets/props{k}.jpg', '--pbr'], stdout=subprocess.DEVNULL))
bad = max([p.wait() for p in ps] + [0])
if all(os.path.exists(f'{D}sheets/props{k}.jpg') for k in S):                                              # everything on one page
    from PIL import Image, ImageDraw, ImageFont
    A = {k: Image.open(f'{D}sheets/props{k}.jpg').convert('RGB') for k in S}; cols = [[A[1], A[3], A[4]], [A[2], A[5]], [A[6], A[7]]]; w = max(a.width for a in A.values())
    im = Image.new('RGB', (3 * w + 20, max(sum(a.height for a in c) for c in cols) + 90), (238, 242, 248))
    ImageDraw.Draw(im).text((im.width // 2, 46), 'PART 3: PROPS', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 46), fill=(25, 25, 30), anchor='mm')
    for i, c in enumerate(cols):
        y = 90
        for a in c:
            im.paste(a, (10 + i * w, y)); y += a.height
    im.thumbnail((2400, 2400)); im.save(D + 'sheets/props_all.jpg', quality=90)
sys.exit(bad)
