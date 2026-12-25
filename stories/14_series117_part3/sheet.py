"""contact sheet of chosen shots at chosen points of each: sheet.py out.jpg 1-27 0.5   (or 0.1,0.5,0.9 ...), shot names work too: S09,S10a ...; or explicit times: sheet.py out.jpg t 12.3,14.1
One renderer per region (regions.py), three at once. BIG=1: 540 x 960 pictures, five per row"""
import json, os, subprocess, sys, shutil, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import group, region, write
from PIL import Image, ImageDraw, ImageFont
S = json.load(open('preview/.review/qa14.json')); out, rng = sys.argv[1], sys.argv[2]; N = {s['id'].split()[0]: k + 1 for k, s in enumerate(S['shots'])}
big = bool(os.environ.get('BIG'))
if big:
    S['frame'] = [540, 960]
if rng == 't':
    T = [(next(k + 1 for k, s in enumerate(S['shots']) if s['t'] - 0.001 <= float(v) < s['t'] + s['d'] + 0.02 or k == len(S['shots']) - 1), 0, float(v)) for v in sys.argv[3].split(',')]
else:
    ids = []
    for p in rng.split(','):
        if p in N:
            ids.append(N[p]); continue
        a, _, b = p.partition('-'); a, b = (N.get(a) or int(a)), (N.get(b) or int(b or a) if b else (N.get(a) or int(a))); ids += range(a, b + 1)
    T = [(k, f, round(S['shots'][k - 1]['t'] + S['shots'][k - 1]['d'] * f, 2)) for k in ids for f in [float(v) for v in sys.argv[3].split(',')]]
d = 'preview/.review/s14_' + os.path.basename(out)[:-4]; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
jobs = {}
for k, _, t in T:
    jobs.setdefault(region(S['shots'][k - 1]), {}).setdefault(t, S['shots'][k - 1])
J = []
for r, q in jobs.items():
    ts = sorted(q); m = 14                                                                    # long lists are cut in two
    parts = [ts[i::max(1, -(-len(ts) // m))] for i in range(max(1, -(-len(ts) // m)))]
    for i, part in enumerate(parts):
        sp = f'{d}/{r}{i}.json'; n = write(S, r, sp, list({s['id']: s for s in (q[t] for t in part)}.values())); J.append((len(part), r, sp, part))
J.sort(key=lambda j: -j[0]); run = []; t0 = time.time()
for n, r, sp, part in J:
    while sum(p.poll() is None for p in run) >= 3:
        time.sleep(0.2)
    run.append(subprocess.Popen(['node', 'preview/render.mjs', '--story', sp, '--stills', ','.join(map(str, part)), '--stillsDir', d], stdout=subprocess.DEVNULL, stderr=open(sp[:-5] + '.err', 'w')))
[p.wait() for p in run]
for n, r, sp, part in J:
    e = open(sp[:-5] + '.err').read().strip()
    if e:
        print(r, e[:300])
W, H, C = (400, 711, 5) if big else (270, 480, 9); f_ = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
C = min(C, len(T)); sh = Image.new('RGB', (C * W, ((len(T) + C - 1) // C) * H)); dr = ImageDraw.Draw(sh)
for q, (k, f, t) in enumerate(T):
    x, y = (q % C) * W, (q // C) * H; p = f'{d}/still_{t:.2f}.jpg'
    if os.path.exists(p): sh.paste(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS), (x, y))
    dr.text((x + 5, y + 4), f"{k} {S['shots'][k - 1]['id'].split()[0]} {t:.2f}", font=f_, fill='yellow', stroke_width=2, stroke_fill='black')
sh.save(out, quality=88); print(out, sh.size, f'{time.time() - t0:.0f} s')
