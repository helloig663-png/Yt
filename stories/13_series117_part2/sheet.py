"""contact sheet of chosen shots at chosen points of each: sheet.py out.jpg 1-27 0.5   (or 0.1,0.5,0.9 ...); 4 renderers at once"""
import json, os, subprocess, sys, shutil
from PIL import Image, ImageDraw, ImageFont
S = json.load(open('preview/.review/qa13.json')); out, rng, fr = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3].split(',')]
ids = []
for p in rng.split(','):
    a, _, b = p.partition('-'); ids += range(int(a), int(b or a) + 1)
T = [(k, f, round(S['shots'][k - 1]['t'] + S['shots'][k - 1]['d'] * f, 2)) for k in ids for f in fr]
d = 'preview/.review/s13_' + os.path.basename(out)[:-4]; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
ts = sorted({t for _, _, t in T}); n = int(os.environ.get('N', 3)); m = (len(ts) + n - 1) // n
ps = [subprocess.Popen(['node', 'preview/render.mjs', '--story', 'preview/.review/qa13.json', '--stills', ','.join(map(str, ts[i * m:(i + 1) * m])), '--stillsDir', d], stdout=subprocess.DEVNULL) for i in range(n) if ts[i * m:(i + 1) * m]]
[p.wait() for p in ps]
W, H = 270, 480; C = 9; f_ = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
sh = Image.new('RGB', (C * W, ((len(T) + C - 1) // C) * H)); dr = ImageDraw.Draw(sh)
for q, (k, f, t) in enumerate(T):
    x, y = (q % C) * W, (q // C) * H; p = f'{d}/still_{t:.2f}.jpg'
    if os.path.exists(p): sh.paste(Image.open(p).resize((W, H)), (x, y))
    dr.text((x + 5, y + 4), f"{k} {S['shots'][k - 1]['id'].split()[0]} {t:.2f}", font=f_, fill='yellow', stroke_width=2, stroke_fill='black')
sh.save(out, quality=88); print(out, sh.size)
