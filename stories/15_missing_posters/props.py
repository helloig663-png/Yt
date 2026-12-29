"""Story 15 prop sheets -> sheets/props<k>.jpg + props_all.jpg.   usage (repo root): python3 stories/15_missing_posters/props.py [1 2 3 ...]"""
import json
import os
import subprocess
import sys

D = 'stories/15_missing_posters/'
sys.path.insert(0, D)
from mp_props import win_shards  # noqa: E402

it = lambda label, model, h, y=0.0, views=('front', '3/4'), limbs=None, p=None, **kw: {'label': label, 'prop': {'model': model, 'scale': 1, 'colors': {}, **(p or {})}, 'h': h, 'y': y, 'views': list(views), **({'limbs': limbs} if limbs else {}), **kw}
ex = lambda model, pos=(0, 0, 0), **k: {'model': model, 'dpos': list(pos), **k}
OPEN = {'curtL': {'scale': [0.34, 1, 1]}, 'curtR': {'scale': [0.34, 1, 1]}}
V = {'color': [130, 80, 255], 'i': 4, 'r': 6, 'y': 0.2, 'halo': 0}
S = {
    1: [it('A POSTER (the bottom is always torn off)', 'poster_ren', 3.4, y=2.2, cy=0, dist=6.4), it('THE ONE ON THE WINDOW (whole)', 'poster_ren_whole', 3.4, y=2.2, cy=0, dist=7.2), it('THE LAST POSTER', 'poster_barlow_whole', 3.4, y=2.2, cy=0, dist=7.2)],
    2: [it("SHERIFF BARLOW'S HAT", 'big_hat', 3.4, y=1.8, cy=0.15, dist=8.2, views=('front', '3/4', 'side')), it('IT HAS NO BOTTOM', 'big_hat_void', 3.4, y=1.9, cy=0.0, dist=7.4, views=('front', '3/4', 'side'), p={'glow': V, 'pitch': 112}), it('BOOTS LAST', 'big_hat_boots', 3.9, dist=10, views=('front', '3/4', 'side'))],
    3: [it("REN'S WINDOW", 'ren_window', 9.0, y=4.6, cy=0, dist=16, views=('front', '3/4')), it('... CURTAINS OPEN, POSTER OUTSIDE', 'ren_window', 9.0, y=4.6, cy=0, dist=16, views=('front', '3/4'), limbs=OPEN, props_extra=[ex('poster_ren_whole_bare', (0, -0.95, 0.2))]),
        it('... AFTER GOLDIE', 'ren_window_broken', 9.0, y=4.6, cy=0, dist=16, views=('front', '3/4'), limbs=OPEN, props_extra=[ex(m, (x * 1.5, y * 1.3 - 0.4, -1.2 - 0.33 * (k % 7)), yaw=31 * k % 80 - 40) for k, (m, (x, y, z)) in enumerate(win_shards())])],
    4: [it("REN'S DOOR (from the hallway)", 'ren_door', 8.6, dist=14.5, views=('front', '3/4')), it('... (from his room)', 'ren_door', 8.6, dist=14.5, yaw=180, views=('front', '3/4')), it('ONE MINUTE LEFT', 'clock_859', 1.9, stand=1.6, views=('front', '3/4')), it("NINE O'CLOCK", 'clock_900', 1.9, stand=1.6, views=('front', '3/4'))],
    5: [it('PURPLE TAPE', 'tape_roll', 2.7, y=1.5, cy=-0.2, dist=5.6, stand=1.4, views=('front', '3/4', 'side')), it("THE SHERIFF'S LITTLE BLACK BOOK", 'notebook', 2.0, y=1.0, cy=0, dist=4.4, stand=1.4, views=('front', '3/4', 'side')), it('... TONIGHT', 'notebook_open', 2.2, y=1.1, cy=0, dist=4.8, stand=1.4, views=('front', '3/4', 'side')), it("MOM'S PICTURE OF GOLDIE", 'goldie_frame', 2.5, dist=5.4, stand=1.4, views=('front', '3/4', 'side'))],
    6: [it('THE LINE HE TEARS OFF', 'poster_strip', 1.5, y=1.2, cy=0, dist=4.6), it('OZZIE', 'poster_dino', 3.4, y=2.2, cy=0, dist=6.4), it('VIVIAN', 'poster_mask', 3.4, y=2.2, cy=0, dist=6.4), it('GOLDIE, TWO YEARS AGO', 'poster_goldie_past', 3.4, y=2.2, cy=0, dist=6.4)],
}
want = [int(a) for a in sys.argv[1:]] or list(S)
ps = []
for k in want:
    json.dump(S[k], open(f'{D}sheets/props{k}.json', 'w'))
    while sum(p.poll() is None for p in ps) >= 3:
        next(p for p in ps if p.poll() is None).wait()
    ps.append(subprocess.Popen(['python3', 'tools/turnaround.py', f'{D}sheets/props{k}.json', f'{D}sheets/props{k}.jpg', '--pbr'], stdout=subprocess.DEVNULL))
bad = max([p.wait() for p in ps] + [0])
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
A = {k: Image.open(f'{D}sheets/props{k}.jpg').convert('RGB') for k in S if os.path.exists(f'{D}sheets/props{k}.jpg')}; n = len(A)
cols = [[A[k] for k in c if k in A] for c in ((1, 2), (3, 5), (4, 6))]; w = max(a.width for a in A.values())
im = Image.new('RGB', (3 * w + 20, max(sum(a.height for a in c) for c in cols) + 90), (238, 242, 248))
ImageDraw.Draw(im).text((im.width // 2, 46), 'MISSING POSTERS: PROPS', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 46), fill=(25, 25, 30), anchor='mm')
for i, c in enumerate(cols):
    y = 90
    for a in c:
        im.paste(a, (10 + i * w, y)); y += a.height
im.thumbnail((2400, 2400)); im.save(D + 'sheets/props_all.jpg', quality=90); print(im.size, 'exit', bad)
