"""Story 15 artwork -> assets/*.png|jpg.   usage (repo root): python3 stories/15_missing_posters/make_assets.py     (portraits: sheets/photo0..2_items.json rendered by tools/turnaround.py)
  poster_<who>.png        a missing poster with its bottom torn off (alpha): the tips of the letters of the missing line can still be seen
  poster_ren_whole.png, poster_barlow_whole.png   whole ones        strip_ren.png   the piece the sheriff tore off"""
import glob
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

D = 'stories/15_missing_posters/'
OUT, F = D + 'assets/', 'shared/fonts/'
R = random.Random(15)
W, H, CUT = 1000, 1560, 1262                                                       # a whole poster; where the sheriff tears it
INK, RED = (28, 24, 30), (196, 30, 40)


def oswald(s, w=700):
    return ImageFont.truetype(F + 'oswald.ttf', s)


_text = ImageDraw.ImageDraw.text


def bold(self, xy, text, font=None, fill=None, **kw):
    """Oswald is a regular cut: thicken it like a fat marker pen"""
    if font is not None and 'swald' in font.path:
        kw = {'stroke_width': max(1, round(font.size / 36)), 'stroke_fill': fill, **kw}
    return _text(self, xy, text, font=font, fill=fill, **kw)


ImageDraw.ImageDraw.text = bold
hand = lambda s: ImageFont.truetype(F + 'gochi-hand.ttf', s)
photos = {}
for n in range(3):
    I = json.load(open(D + f'sheets/photo{n}_items.json')); st = sorted(glob.glob(f'preview/.turnaround/photo{n}/still*.jpg'), key=lambda q: float(q.split('_')[-1][:-4]))
    photos.update({it['label']: Image.open(q).convert('RGB') for it, q in zip(I, st)})


def fit(d, text, font, wmax, s):
    while d.textlength(text, font=font(s)) > wmax:
        s -= 4
    return font(s)


def grain(im, k=10):
    n = Image.effect_noise(im.size, k).convert('L')
    return ImageChops.overlay(im.convert('RGB'), Image.merge('RGB', [n] * 3))


def poster(who, name, when, where, last, seed=1):
    """name, 'FRIDAY, 9 O'CLOCK', 'IN HIS BEDROOM', the person last seen with"""
    rnd = np.random.default_rng(seed)
    im = Image.new('RGB', (W, H), (246, 238, 218)); d = ImageDraw.Draw(im)
    d.rectangle((34, 34, W - 34, H - 34), outline=INK, width=7)
    d.rectangle((60, 60, W - 60, 262), fill=RED)
    d.text((W / 2, 158), 'MISSING', font=fit(d, 'MISSING', oswald, 760, 210), fill=(252, 246, 232), anchor='mm')
    p = photos[who]; w, h = p.size
    y0 = {'mask': 0.27, 'barlow': 0.27, 'bath': 0.27, 'barber': 0.29, 'gramps': 0.29, 'nana': 0.29}.get(who, 0.35)
    p = p.crop((int(w * 0.06), int(h * y0), int(w * 0.94), int(h * y0) + int(w * 0.88 * 560 / 720))).resize((720, 560), Image.LANCZOS)
    p = ImageEnhance.Color(ImageEnhance.Contrast(p).enhance(1.08)).enhance(0.86)
    d.rectangle((W / 2 - 372, 288, W / 2 + 372, 872), fill=INK); im.paste(p, (W // 2 - 360, 300))
    d.text((W / 2, 962), name, font=fit(d, name, oswald, 860, 170), fill=INK, anchor='mm')
    d.text((W / 2, 1082), 'LAST SEEN: ' + when, font=fit(d, 'LAST SEEN: ' + when, oswald, 870, 84), fill=RED, anchor='mm')
    d.text((W / 2, 1172), where, font=fit(d, where, oswald, 870, 84), fill=RED, anchor='mm')
    d.text((W / 2, 1300), 'LAST SEEN WITH:', font=oswald(92), fill=INK, anchor='mm')
    d.text((W / 2, 1424), last, font=fit(d, last, oswald, 860, 150), fill=(104, 44, 176), anchor='mm')
    im = grain(im, 9)                                                               # cheap copier paper: creases, a fold, stains
    sh = np.ones((H, W))
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(3):
        a, c = rnd.uniform(-0.25, 0.25), rnd.uniform(0.15, 0.85) * H
        q = yy - c - a * (xx - W / 2); sh -= 0.1 * np.exp(-(q / 3.0) ** 2) - 0.05 * np.exp(-((q - 7) / 6.0) ** 2)
    q = xx - W * 0.5 + 8 * np.sin(yy / 200); sh -= 0.08 * np.exp(-(q / 3.0) ** 2) - 0.04 * np.exp(-((q - 7) / 6.0) ** 2)
    edge = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)); sh -= 0.12 * np.exp(-edge / 28)
    a = np.asarray(im, float) * sh[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))


def tear(im, seed, top=True):
    """tear along a wandering line just through the tips of 'LAST SEEN WITH': white paper fibres along the rip"""
    rnd = np.random.default_rng(seed)
    x = np.arange(W)
    line = CUT + 13 * np.sin(x / 170 + rnd.uniform(0, 6)) + 8 * np.sin(x / 61 + rnd.uniform(0, 6)) + np.interp(x, np.arange(0, W + 9, 9), rnd.normal(0, 3.4, W // 9 + 2)) + np.interp(x, np.arange(0, W + 3, 3), rnd.normal(0, 1.4, W // 3 + 2))
    line = np.clip(line, CUT - 22, CUT + 24)
    core = 9 + 5 * np.sin(x / 47 + 1) + np.interp(x, np.arange(0, W + 6, 6), rnd.uniform(0, 7, W // 6 + 2))              # the bare white inside of the paper
    yy = np.mgrid[0:H, 0:W][0]
    a = np.asarray(im.convert('RGBA')).copy()
    if top:
        m = (yy > line - core) & (yy <= line); a[m] = (255, 253, 247, 255); a[yy > line, 3] = 0
    else:
        a[yy <= line, 3] = 0
    o = Image.fromarray(a)
    return o.crop((0, 0, W, CUT + 26)) if top else o.crop((0, CUT - 24, W, H))


who = {'ren': ('REN', "FRIDAY, 9 O'CLOCK", 'IN HIS BEDROOM'), 'goldie_past': ('GOLDIE', "SUNDAY, 9 O'CLOCK", 'IN HER BEDROOM'), 'nana': ('NANA ROSE', "MONDAY, 9 O'CLOCK", 'IN HER KITCHEN'), 'gramps': ('OLD WILBUR', "THURSDAY, 9 O'CLOCK", 'IN HIS ATTIC'),
       'dino': ('OZZIE', "TUESDAY, 9 O'CLOCK", 'UNDER HIS BED'), 'star': ('NOVA', "SATURDAY, 9 O'CLOCK", 'IN HER BATHROOM'), 'bath': ('HANK', "WEDNESDAY, 9 O'CLOCK", 'IN HIS SHOWER'), 'mask': ('VIVIAN', "SUNDAY, 9 O'CLOCK", 'ON HER COUCH'),
       'gamer': ('DEX', "FRIDAY, 9 O'CLOCK", 'IN HIS BASEMENT'), 'barber': ('MR. TULLY', "THURSDAY, 9 O'CLOCK", 'IN HIS CLOSET'), 'teach': ('MISS APPLEWOOD', "TUESDAY, 9 O'CLOCK", 'IN HER BEDROOM'), 'mail': ('GUS', "MONDAY, 9 O'CLOCK", 'IN HIS HALLWAY')}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k, (n, (name, when, where)) in enumerate(who.items()):
        p = poster(n, name, when, where, 'SHERIFF BARLOW', seed=k + 3)
        t = tear(p, k + 20); t.save(OUT + f'poster_{n}.png'); t.resize((t.width // 2, t.height // 2), Image.LANCZOS).save(OUT + f'poster_{n}_s.png')
        if n not in ('ren', 'goldie_past'):
            p.resize((500, 780), Image.LANCZOS).save(OUT + f'poster_{n}_whole.png')      # as Goldie made them, with the line that matters
        if n == 'ren':
            p.save(OUT + 'poster_ren_whole.png'); b = Image.new('RGBA', t.size, (232, 222, 200, 255)); b.putalpha(t.getchannel('A')); b.transpose(Image.FLIP_LEFT_RIGHT).resize((500, 644)).save(OUT + 'poster_back.png'); tear(p, k + 20, top=False).save(OUT + 'strip_ren.png')
    poster('barlow', 'SHERIFF BARLOW', "FRIDAY, 9 O'CLOCK", "IN REN'S BEDROOM", 'REN', seed=40).save(OUT + 'poster_barlow_whole.png')

    # the billboard over the road: the nicest man in town
    b = Image.new('RGB', (1600, 800)); d = ImageDraw.Draw(b)
    for y in range(800):
        u = y / 800; d.line((0, y, 1600, y), fill=(int(24 + 60 * u), int(34 + 56 * u), int(78 + 70 * u)))
    for _ in range(110):
        x, y, r = R.uniform(0, 1600), R.uniform(0, 640) ** 1.0, R.uniform(1, 3.4); d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 244, 214))
    q = Image.new('L', (1600, 800), 0); e = ImageDraw.Draw(q); e.ellipse((1380, 60, 1530, 210), fill=255); e.ellipse((1340, 36, 1488, 184), fill=0); b.paste((250, 238, 190), (0, 0, 1600, 800), q)
    p = photos['barlow']; m = Image.new('L', p.size, 0); ImageDraw.Draw(m).ellipse((30, 110, 570, 690), fill=255); m = m.filter(ImageFilter.GaussianBlur(3))
    d.ellipse((36, 100, 664, 728), fill=(226, 180, 72)); b.paste(p.resize((620, 827)), (40, 0), m.resize((620, 827)))
    d.text((1130, 330), 'SLEEP TIGHT!', font=fit(d, 'SLEEP TIGHT!', oswald, 780, 180), fill=(252, 246, 226), anchor='mm')
    d.text((1130, 500), 'SHERIFF BARLOW', font=fit(d, 'SHERIFF BARLOW', oswald, 720, 108), fill=(240, 196, 84), anchor='mm'); d.text((1130, 624), 'is right outside your door', font=fit(d, 'is right outside your door', hand, 840, 104), fill=(252, 246, 226), anchor='mm')
    grain(b, 6).save(OUT + 'billboard.jpg', quality=92)

    # looking down into the hat: brown felt winding into the dark, the light of the opening above, tiny far lights
    S = 1024; yy, xx = np.mgrid[0:S, 0:S]; x, y = (xx - S / 2) / (S / 2), (yy - S / 2) / (S / 2); r = np.hypot(x, y) + 1e-6; a = np.arctan2(y, x)
    dep = 1 / np.clip(r, 0.04, 1)                                                      # how deep the wall is that you see there
    sp = 0.5 + 0.5 * np.sin(a * 2 + 5.2 * np.log(dep) * 2 + 0.2 * np.sin(a * 5)); lit = np.clip(r - 0.1, 0, 1) ** 1.9
    c = np.stack([(44 + 44 * sp) * lit, (24 + 26 * sp) * lit, (15 + 16 * sp) * lit], -1) + np.stack([26 * np.exp(-(r / 0.3) ** 2), 12 * np.exp(-(r / 0.3) ** 2), 52 * np.exp(-(r / 0.3) ** 2)], -1)
    v = Image.fromarray(np.clip(c, 0, 255).astype('uint8')); d = ImageDraw.Draw(v)
    for k in range(10):
        t, q = k * 2.4, 40 + 13 * k; X, Y = S / 2 + q * math.cos(t), S / 2 + q * math.sin(t); d.ellipse((X - 5, Y - 5, X + 5, Y + 5), fill=(255, 226, 160))
    v = ImageChops.screen(v, v.filter(ImageFilter.GaussianBlur(10))); m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((2, 2, S - 2, S - 2), fill=255); v.putalpha(m); v.save(OUT + 'void.png')

    y, x = np.mgrid[0:256, 0:256]; r = np.hypot(x - 127.5, y - 127.5) / 127.5; a = np.clip(1 - r, 0, 1) ** 2.4 * 150                    # the pool of light round a glowing star, on the ceiling
    for n, c in (('halo_star', (170, 255, 150)), ('halo_warm', (255, 190, 110))):
        Image.fromarray(np.dstack([np.full((256, 256), v) for v in c] + [a]).astype('uint8'), 'RGBA').save(OUT + n + '.png')
    # the sheriff's little black notebook: tonight's name
    n = Image.new('RGB', (900, 1200), (240, 232, 208)); d = ImageDraw.Draw(n)
    for y in range(150, 1180, 84):
        d.line((30, y, 870, y), fill=(170, 186, 206), width=3)
    d.line((130, 0, 130, 1200), fill=(214, 120, 120), width=3)
    for k, (t, gone) in enumerate((('Goldie   Sun 9:00', 1), ('Gus   Mon 9:00', 1), ('Ozzie   Tue 9:00', 1), ('Hank   Wed 9:00', 1), ('Mr. Tully   Thu 9:00', 1), ('Dex   Fri 9:00', 1), ('Nova   Sat 9:00', 1), ('Vivian   Sun 9:00', 1), ('Nana Rose   Mon 9:00', 1), ('Miss Applewood   Tue 9:00', 1), ('Old Wilbur   Thu 9:00', 1), ('REN   Fri 9:00', 0))):
        y = 140 + 84 * k; f = fit(d, t, hand, 680, 78) if gone else hand(96); d.text((158, y), t, font=f, fill=(44, 40, 60) if gone else RED, anchor='ls')
        if gone:
            d.line((150, y - 26 + R.uniform(-5, 5), 160 + d.textlength(t, font=f), y - 26 + R.uniform(-5, 5)), fill=(60, 40, 50), width=6)
        else:
            d.ellipse((144, y - 84, 176 + d.textlength(t, font=f), y + 22), outline=RED, width=7)
    grain(n, 8).save(OUT + 'notebook.jpg', quality=92)
    for n_ in ('goldie_past',):                                                        # the framed picture Mom keeps by the window
        p = photos[n_]; p.crop((40, 60, 560, 760)).save(OUT + 'photo_goldie.jpg', quality=93)
    print(sorted(os.listdir(OUT)))
