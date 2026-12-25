"""Pictures for the Part 3 sets -> stories/14_series117_part3/assets/*.png      python3 make_assets.py [name ...]"""
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from path_marks import COL, symbol  # noqa: E402

OUT = os.path.join(HERE, 'assets')
GOLD, NIGHT = (214, 176, 92), (22, 26, 58)
R = random.Random(31)


def star(d, x, y, r, c, n=4, inner=0.28, rot=0.0):
    d.polygon([(x + math.sin(rot + k * math.pi / n) * (r if k % 2 == 0 else r * inner), y - math.cos(rot + k * math.pi / n) * (r if k % 2 == 0 else r * inner)) for k in range(2 * n)], fill=c)


def grain(im, k=9, seed=2):
    n = Image.effect_noise(im.size, k).convert('L')
    return ImageChops.overlay(im.convert('RGB'), Image.merge('RGB', [n] * 3))


def draw_symbol(d, path, cx, cy, s, c, w):
    for kind, data, role, k in symbol(path):
        if kind == 'dot':
            x, y, r = data; d.ellipse((cx + (x - r) * s, cy + (y - r) * s, cx + (x + r) * s, cy + (y + r) * s), fill=c)
        elif kind == 'line':
            d.line([(cx + x * s, cy + y * s) for x, y in data], fill=c, width=max(1, round(w * k)), joint='curve')
        else:
            d.polygon([(cx + x * s, cy + y * s) for x, y in data], fill=c)


def wall_stars():
    """the headmaster's wallpaper: midnight blue with small gold stars and moons, like his robe"""
    S = 1024; im = Image.new('RGB', (S, S), (30, 34, 72)); d = ImageDraw.Draw(im)
    for i in range(8):
        for j in range(8):
            x, y = (i + 0.5 + 0.5 * (j % 2)) * S / 8 % S, (j + 0.5) * S / 8
            if (i + 2 * j) % 5 == 0:                                                          # a crescent moon
                m = Image.new('L', (60, 60), 0); q = ImageDraw.Draw(m); q.ellipse((8, 8, 52, 52), fill=255); q.ellipse((20, 4, 62, 46), fill=0)
                im.paste(Image.new('RGB', (60, 60), (170, 142, 82)), (int(x) - 30, int(y) - 30), m)
            else:
                star(d, x, y, 20 if (i + j) % 3 else 13, (184, 152, 84), 4 if (i + j) % 3 else 5, 0.3 if (i + j) % 3 else 0.45)
            for _ in range(2):
                a, b = x + R.uniform(-56, 56), y + R.uniform(-56, 56); d.ellipse((a - 1.6, b - 1.6, a + 1.6, b + 1.6), fill=(130, 118, 104))
    grain(im, 7).save(OUT + '/wall_stars.png')


def rug():
    """a round rug: a gold compass star on violet, the moon's phases round the edge"""
    S, K = 1024, 2; W = S * K; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = W / 2
    ring = lambda r0, col: d.ellipse((c - r0 * c, c - r0 * c, c + r0 * c, c + r0 * c), fill=col)
    ring(0.995, (150, 116, 60, 255)); ring(0.965, (38, 24, 66, 255)); ring(0.80, (176, 140, 74, 255)); ring(0.785, (70, 40, 108, 255)); ring(0.50, (176, 140, 74, 255)); ring(0.488, (44, 28, 78, 255))
    for k in range(24):                                                                        # the moon, waxing and waning round the border
        a, r = k * math.pi / 12, 0.882 * c; x, y = c + math.sin(a) * r, c - math.cos(a) * r; q = 0.052 * c; ph = math.cos(k / 24 * 2 * math.pi * 2)
        d.ellipse((x - q, y - q, x + q, y + q), fill=(196, 164, 96, 255)); d.ellipse((x - q + ph * q * 2.0, y - q * 1.02, x + q + ph * q * 2.0, y + q * 1.02), fill=(38, 24, 66, 255))
    for k in range(16):
        a = k * math.pi / 8; r = 0.64 * c; star(d, c + math.sin(a) * r, c - math.cos(a) * r, (0.075 if k % 2 else 0.05) * c, (196, 164, 96, 255), 4, 0.28, a)
    for n, r, col, rot in ((4, 0.47, (196, 156, 82, 255), math.pi / 4), (4, 0.47, (226, 194, 118, 255), 0)):
        star(d, c, c, r * c, col, n, 0.26, rot)
    ring(0.075, (44, 28, 78, 255)); ring(0.055, (226, 194, 118, 255))
    im = im.resize((S, S), Image.LANCZOS); a = im.split()[3]
    q = grain(im, 16); weave = Image.effect_noise((S, S // 3), 26).resize((S, S)).convert('L'); q = ImageChops.overlay(q, Image.merge('RGB', [weave] * 3))
    q.putalpha(a); q.save(OUT + '/rug.png')


def ceiling():
    """the painted ceiling: SEVEN signs among the stars, the seventh in the middle, violet (nobody ever looks up)"""
    S = 1536; im = Image.new('RGB', (S, S), (14, 16, 40)); d = ImageDraw.Draw(im); c = S / 2
    for _ in range(900):
        x, y, r = R.uniform(0, S), R.uniform(0, S), R.choice((0.8, 1.2, 1.2, 2.0)); v = R.randint(90, 220); d.ellipse((x - r, y - r, x + r, y + r), fill=(v, v, min(255, v + 20)))
    for r in (0.94, 0.925, 0.36, 0.35):
        d.ellipse((c - r * c, c - r * c, c + r * c, c + r * c), outline=(150, 122, 66), width=4)
    for k in range(72):
        a = k * math.pi / 36; r0, r1 = (0.925, 0.94) if k % 6 else (0.88, 0.94); d.line((c + math.sin(a) * r0 * c, c - math.cos(a) * r0 * c, c + math.sin(a) * r1 * c, c - math.cos(a) * r1 * c), fill=(150, 122, 66), width=4)
    for k, p in enumerate(('destruction', 'hunt', 'erudition', 'preservation', 'abundance', 'harmony')):
        a = k * math.pi / 3; x, y = c + math.sin(a) * 0.63 * c, c - math.cos(a) * 0.63 * c
        d.line((c + math.sin(a) * 0.36 * c, c - math.cos(a) * 0.36 * c, x, y), fill=(96, 80, 50), width=3)
        d.ellipse((x - 0.2 * c, y - 0.2 * c, x + 0.2 * c, y + 0.2 * c), fill=(14, 16, 40), outline=(150, 122, 66), width=4); draw_symbol(d, p, x, y, 0.135 * c, tuple(int(v * 0.85) for v in COL[p]), 8)
    m = Image.open(os.path.join(HERE, '..', '..', 'shared', 'marks', 'mark_enigmata.png')).convert('RGBA').resize((int(0.6 * c), int(0.6 * c)), Image.LANCZOS)
    im = im.convert('RGBA'); im.alpha_composite(m, (int(c - 0.3 * c), int(c - 0.3 * c)))
    im.convert('RGB').save(OUT + '/ceiling.png')


def sign():
    """the board on the old wall: no students beyond this point"""
    from PIL import ImageFont
    im = Image.new('RGBA', (900, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', s)
    for y, t, s in ((112, 'THE FOREST', 100), (224, 'NO STUDENTS', 74), (322, 'BEYOND THIS WALL', 58)):
        d.text((450 + 3, y + 3), t, font=f(s), fill=(20, 12, 8, 150), anchor='mm'); d.text((450, y), t, font=f(s), fill=(236, 220, 186, 255), anchor='mm')
    n = Image.effect_noise(im.size, 90).convert('L').point(lambda v: 255 if v > 74 else 120); im.putalpha(ImageChops.multiply(im.split()[3], n)); im.save(OUT + '/sign.png')


def web():
    """a cobweb with dew on it, cut out by its alpha"""
    S = 1024; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = random.Random(9); cx, cy = S * 0.47, S * 0.45
    A_ = sorted(k * 2 * math.pi / 17 + q.uniform(-0.09, 0.09) for k in range(17)); L = [S * q.uniform(0.44, 0.62) for _ in A_]
    P_ = lambda k, u: (cx + math.cos(A_[k % 17]) * L[k % 17] * u, cy + math.sin(A_[k % 17]) * L[k % 17] * u)
    for k in range(17):
        d.line([(cx, cy), P_(k, 1.0)], fill=(226, 232, 244, 210), width=3)
    for j in range(17):
        u = 0.06 + j * 0.052
        for k in range(17):
            if q.random() < 0.045:
                continue
            a, b = P_(k, u * q.uniform(0.985, 1.015)), P_(k + 1, u); m = ((a[0] + b[0]) / 2 * 0.955 + cx * 0.045, (a[1] + b[1]) / 2 * 0.955 + cy * 0.045 + 3)
            pts = [((1 - s) ** 2 * a[0] + 2 * s * (1 - s) * m[0] + s * s * b[0], (1 - s) ** 2 * a[1] + 2 * s * (1 - s) * m[1] + s * s * b[1]) for s in [i / 6 for i in range(7)]]
            d.line(pts, fill=(214, 222, 238, 170), width=2)
            if q.random() < 0.6:
                x, y = pts[3]; r = q.uniform(1.6, 3.4); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 235))
    im.save(OUT + '/web.png')


def pages():
    """the seventh page as it was, and the same page torn out, whole and on fire (transparent PNGs, right-hand page: its torn edge is on the spine side)"""
    import ast
    import types
    f = os.path.join(HERE, '..', '13_series117_part2', 'make_assets.py'); src = open(f).read()
    m = types.SimpleNamespace(); env = {'__file__': f, '__name__': 'ma13'}                                            # only its functions and colours: running it would make all of Part 2's pictures again
    for node in ast.parse(src).body:
        if isinstance(node, (ast.FunctionDef, ast.Import, ast.ImportFrom, ast.Assign)):
            exec(ast.get_source_segment(src, node), env)
    m.LINES, m.page, m.parchment = env['LINES'], env['page'], env['parchment']
    m.LINES['enigmata'] = ('ENIGMATA', 'The power of memory.')
    im = m.page('enigmata', 71).convert('RGBA'); W, H = im.size
    glow = Image.open(os.path.join(HERE, '..', '..', 'shared', 'marks', 'mark_enigmata.png')).convert('RGBA').resize((560, 560), Image.LANCZOS)
    im.alpha_composite(glow, (W // 2 - 280, 610 - 280)); im.convert('RGB').save(os.path.join(HERE, '..', '13_series117_part2', 'assets', 'page_enigmata.jpg'), quality=90)
    burn_stages(im)


def burn_stages(im):
    """user: "I want the page of enigmata not be torn, but burned". The seventh page burning away inside the book, from the outer corner toward the spine (left):
    page_burn_1 .. 3 (transparent where it is gone) and page_burn_1_glow .. (the burning edge). The paper keeps its straight edges everywhere else"""
    import numpy as np
    W, H = im.size; out = os.path.join(HERE, '..', '13_series117_part2', 'assets')                              # beside the other pages of the book
    rnd = np.random.default_rng(7); f = np.zeros((H, W))
    for cells, amp in ((5, 0.20), (11, 0.11), (25, 0.055), (60, 0.028), (140, 0.014)):                          # ragged like real burnt paper: big bays, small teeth
        g = Image.fromarray((rnd.random((max(2, cells * H // W), cells)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC); f += (np.asarray(g, float) / 255 - 0.5) * 2 * amp
    y, x = np.mgrid[0:H, 0:W]; u, v = x / W, y / H
    front = 0.74 * u + 0.50 * v + f                                                                             # 0 at the spine's top corner, about 1.24 at the outer bottom corner
    a = np.asarray(im.convert('RGB'), float)
    for n, T in ((1, 0.98), (2, 0.70), (3, 0.36)):
        d = T - front                                                                                           # > 0 = paper still there, in "burn depth"
        scorch = np.clip(1 - d / 0.17, 0, 1)[..., None]; char = np.clip(1 - d / 0.045, 0, 1)[..., None]
        c = a * (1 - scorch * 0.85) + np.array([92, 48, 20]) * scorch * 0.85; c = c * (1 - char ** 0.7) + np.array([16, 10, 9]) * char ** 0.7
        al = np.clip(d / 0.004 + 0.5, 0, 1) * 255
        Image.fromarray(np.dstack([c, al]).clip(0, 255).astype('uint8'), 'RGBA').save(f'{out}/page_burn_{n}.png')
        spots = np.asarray(Image.fromarray((rnd.random((H // 9, W // 9)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), float) / 255
        rim = np.clip(1 - np.abs(d - 0.008) / 0.017, 0, 1) * (0.55 + 0.6 * spots) + 0.65 * np.clip((spots - 0.80) * 6, 0, 1) * np.clip(1 - d / 0.07, 0, 1) * (d > 0)      # the burning edge, sparks still crawling in the char behind it
        rim = np.clip(rim, 0, 1) * (d > -0.002); hot = np.clip((rim - 0.55) * 2.2, 0, 1)[..., None]
        col = np.array([255, 92, 16]) * (1 - hot) + np.array([255, 226, 150]) * hot
        Image.fromarray(np.dstack([col, rim * 255]).clip(0, 255).astype('uint8'), 'RGBA').save(f'{out}/page_burn_{n}_glow.png')


def painting():
    """the painting over the fireplace: the hill of the seven stones, as somebody remembered it (from a still of the real set: painting_src.jpg)"""
    im = Image.open(os.path.join(OUT, 'painting_src.jpg')).convert('RGB'); W, H = im.size
    from PIL import ImageEnhance
    a = im.filter(ImageFilter.GaussianBlur(1.2)).filter(ImageFilter.ModeFilter(9)); a = Image.blend(a, im.filter(ImageFilter.ModeFilter(5)), 0.35)
    a = ImageEnhance.Color(a).enhance(0.92); a = ImageEnhance.Contrast(a).enhance(1.12); a = Image.blend(a, Image.new('RGB', (W, H), (120, 84, 40)), 0.16)
    strokes = Image.new('L', (W, H), 128); d = ImageDraw.Draw(strokes); q = random.Random(4)
    for _ in range(26000):
        x, y, t, l, v = q.uniform(0, W), q.uniform(0, H), q.uniform(-0.6, 0.6), q.uniform(8, 26), q.randint(96, 164); d.line((x, y, x + math.cos(t) * l, y + math.sin(t) * l), fill=v, width=q.choice((1, 2, 3)))
    a = ImageChops.overlay(a, Image.merge('RGB', [strokes.filter(ImageFilter.GaussianBlur(0.7))] * 3))
    crack = Image.new('L', (W, H), 0); d = ImageDraw.Draw(crack)
    for _ in range(120):
        x, y, t = q.uniform(0, W), q.uniform(0, H), q.uniform(0, 6.28)
        for _k in range(q.randint(4, 11)):
            x1, y1 = x + math.cos(t) * 14, y + math.sin(t) * 14; d.line((x, y, x1, y1), fill=90, width=1); x, y, t = x1, y1, t + q.uniform(-0.8, 0.8)
    a = Image.composite(Image.new('RGB', (W, H), (40, 28, 20)), a, crack)
    vg = Image.new('L', (W, H), 0); d = ImageDraw.Draw(vg); d.ellipse((-W * 0.12, -H * 0.12, W * 1.12, H * 1.12), fill=255); a = Image.composite(a, Image.blend(a, Image.new('RGB', (W, H), (26, 16, 10)), 0.75), vg.filter(ImageFilter.GaussianBlur(110)))
    a.save(OUT + '/painting.jpg', quality=92)


JOBS = {f.__name__: f for f in (wall_stars, rug, ceiling, sign, web, pages, painting)}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in sys.argv[1:] or JOBS:
        JOBS[k](); print(k)
