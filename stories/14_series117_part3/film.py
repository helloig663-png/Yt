"""contact sheet straight from the finished frames (no rendering): film.py out.jpg S14,S34 6      6 pictures spread over each shot;  film.py out.jpg all 3 [first last]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
S = json.load(open('stories/14_series117_part3/story.json')); F = 'preview/.frames/14_series117_part3/f_%05d.jpg'; out, want, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
ids = [s['id'].split()[0] for s in S['shots']]; pick = ids if want == 'all' else [i for w in want.split(',') for i in ([w] if w in ids else ids[ids.index(w.split('-')[0]):ids.index(w.split('-')[1]) + 1])]
if want == 'all' and len(sys.argv) > 5: pick = ids[ids.index(sys.argv[4]):ids.index(sys.argv[5]) + 1]
T = []
for i in pick:
    s = S['shots'][ids.index(i)]; a, b = s['t'], s['t'] + s['d']
    T += [(i, min(round(S['duration'] * 30) - 1, max(-(-round(a * 3000) // 100), int((a + (b - a) * (k + 0.5 if n == 1 else 0.04 + 0.92 * k / (n - 1) * 1.0 if n > 1 else 0.5)) * 30)))) for k in range(n)]
C = 9 if n != 6 and n != 4 and n != 8 else (12 if n != 8 else 8); W, H = (210, 373) if C == 12 else (270, 480); f_ = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
im = Image.new('RGB', (C * W, -(-len(T) // C) * H)); d = ImageDraw.Draw(im); miss = 0
for q, (i, f) in enumerate(T):
    x, y = q % C * W, q // C * H
    if os.path.exists(F % f): im.paste(Image.open(F % f).convert('RGB').resize((W - 2, H - 2), Image.LANCZOS), (x, y))
    else: miss += 1
    d.text((x + 4, y + 3), f'{i} {f / 30:.2f}', font=f_, fill='yellow', stroke_width=2, stroke_fill='black')
im.save(out, quality=88); print(out, im.size, len(T), 'pictures', miss, 'missing')
