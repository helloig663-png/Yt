"""Pictures for Series 117 Part 2: the oldest Book of Paths, the torn page, Kai's notebook, the blackboard, signs. usage: python3 make_assets.py (from the repo root)"""
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, 'tools')
from path_marks import COL, symbol  # noqa: E402

OUT = 'stories/13_series117_part2/assets'
os.makedirs(OUT, exist_ok=True)
SER, SERB, SERI = ['/usr/share/fonts/truetype/freefont/FreeSerif%s.ttf' % k for k in ('', 'Bold', 'BoldItalic')]
F = lambda f, s: ImageFont.truetype(f, s)
W, H = 1000, 1450
INK = (62, 40, 26)
R = random.Random(117)


def parchment(w, h, seed=1, base=(246, 222, 172)):
    r = random.Random(seed)
    im = Image.new('RGB', (w, h), base)
    n = Image.effect_noise((w // 6, h // 6), 60).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(7))
    im = ImageChops.multiply(im, Image.merge('RGB', [n.point(lambda v, k=k: int(228 + (v - 128) * k)) for k in (0.55, 0.65, 0.8)]))
    fine = Image.effect_noise((w, h), 26).point(lambda v: int(236 + (v - 128) * 0.35))
    im = ImageChops.multiply(im, Image.merge('RGB', (fine,) * 3))
    st = Image.new('L', (w, h), 0); d = ImageDraw.Draw(st)
    for _ in range(7):                                                            # old water stains
        x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(60, 210)
        d.ellipse([x - q, y - q * 0.8, x + q, y + q * 0.8], outline=60, width=5, fill=22)
    edge = Image.new('L', (w, h), 150); ImageDraw.Draw(edge).rounded_rectangle([46, 46, w - 46, h - 46], 60, fill=0)
    st = ImageChops.add(st.filter(ImageFilter.GaussianBlur(5)), edge.filter(ImageFilter.GaussianBlur(44)))
    return Image.composite(Image.new('RGB', (w, h), (104, 66, 30)), im, st.point(lambda v: int(v * 0.8)))


def spaced(d, cx, y, text, font, fill, gap):
    ws = [d.textlength(c, font=font) for c in text]
    x = cx - (sum(ws) + gap * (len(text) - 1)) / 2
    for c, w_ in zip(text, ws):
        d.text((x, y), c, font=font, fill=fill, anchor='lm'); x += w_ + gap


def draw_symbol(im, path, cx, cy, sc, col, w=16, soft=0):
    """the Path symbol drawn in ink / chalk"""
    L = Image.new('L', im.size, 0); d = ImageDraw.Draw(L)
    for kind, data, role, wd in symbol(path):
        if kind == 'dot':
            x, y, r_ = data; d.ellipse([cx + (x - r_) * sc, cy + (y - r_) * sc, cx + (x + r_) * sc, cy + (y + r_) * sc], fill=255); continue
        pts = [(cx + x * sc, cy + y * sc) for x, y in data]
        if kind == 'fill':
            d.polygon(pts, fill=255)
        else:
            q = max(3, int(w * wd))
            d.line(pts, fill=255, width=q, joint='curve')
            for x, y in (pts[0], pts[-1]):
                d.ellipse([x - q / 2, y - q / 2, x + q / 2, y + q / 2], fill=255)
    if soft:
        L = L.filter(ImageFilter.GaussianBlur(soft))
    im.paste(Image.new('RGB', im.size, col), (0, 0), L)


def border(d, w, h, col=INK):
    for q, t in ((58, 5), (74, 2)):
        d.rectangle([q, q, w - q, h - q], outline=col, width=t)
    for x in (66, w - 66):
        for y in (66, h - 66):
            d.polygon([(x, y - 30), (x + 30, y), (x, y + 30), (x - 30, y)], fill=(236, 214, 168), outline=col, width=4)
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=col)


def script(d, x0, x1, y, r, col=(96, 68, 46), amp=9, t=3):
    """a line of unreadable old handwriting"""
    x = x0
    while x < x1 - 30:
        n = r.randint(3, 8); pts = []
        for k in range(n * 4):
            pts.append((x, y + math.sin(k * 1.55 + r.random()) * amp * (1.7 if r.random() < 0.1 else 0.7))); x += 4.4
            if x > x1:
                break
        if len(pts) > 1:
            d.line(pts, fill=col, width=t, joint='curve')
        x += r.uniform(13, 22)


LINES = {'destruction': ('DESTRUCTION', 'The power to break anything.'), 'hunt': ('THE HUNT', 'The gift of speed and aim.'), 'erudition': ('ERUDITION', 'The gift of knowledge.'),
         'preservation': ('PRESERVATION', 'The power to protect others.'), 'abundance': ('ABUNDANCE', 'The power to heal.'), 'harmony': ('HARMONY', 'The power to lift everyone.')}


def page(path, seed):
    im = parchment(W, H, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
    border(d, W, H)
    name, line = LINES[path]
    col = tuple(int(v * 0.72) for v in COL[path])
    spaced(d, W / 2, 178, name, F(SERB, 92 if len(name) < 11 else 80), INK, 9)
    d.line([(210, 250), (W - 210, 250)], fill=INK, width=4); d.polygon([(W / 2, 236), (W / 2 + 16, 250), (W / 2, 264), (W / 2 - 16, 250)], fill=INK)
    c = (W / 2, 610)
    for q, t in ((300, 7), (282, 2)):
        d.ellipse([c[0] - q, c[1] - q, c[0] + q, c[1] + q], outline=INK, width=t)
    for k in range(36):
        a = math.radians(k * 10); q = 326 if k % 3 == 0 else 314
        d.line([(c[0] + math.cos(a) * 304, c[1] + math.sin(a) * 304), (c[0] + math.cos(a) * q, c[1] + math.sin(a) * q)], fill=INK, width=4)
    draw_symbol(im, path, c[0] + 5, c[1] + 6, 208, tuple(int(v * 0.5) for v in col), 30, 3); draw_symbol(im, path, *c, 208, col, 26)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 1015), line, font=F(SERI, 60), fill=INK, anchor='mm')
    for k in range(5):
        script(d, 150, W - (150 if k < 4 else 420), 1105 + k * 52, r)
    im.save(f'{OUT}/page_{path}.jpg', quality=90)
    return im


def title():
    im = parchment(W, H, 77); d = ImageDraw.Draw(im); border(d, W, H)
    for y, t, s in ((330, 'THE', 80), (460, 'BOOK OF', 112), (610, 'PATHS', 170)):
        spaced(d, W / 2, y, t, F(SERB, s), INK, 12)
    c = (W / 2, 980)
    d.ellipse([c[0] - 230, c[1] - 230, c[0] + 230, c[1] + 230], outline=INK, width=4)
    for k, p in enumerate(LINES):
        a = math.radians(k * 60 - 90); x, y = c[0] + math.cos(a) * 230, c[1] + math.sin(a) * 230
        d.ellipse([x - 72, y - 72, x + 72, y + 72], fill=(232, 210, 164), outline=INK, width=4)
        draw_symbol(im, p, x, y, 46, tuple(int(v * 0.72) for v in COL[p]), 9); d = ImageDraw.Draw(im)
    im.save(f'{OUT}/page_title.jpg', quality=90)


def fragment(blank=False):
    """what is left of the seventh page: a ragged strip along the spine (image left), wider at the bottom, its edge burnt, one word"""
    r = random.Random(5)
    prof = [(0, 0.09), (0.12, 0.13), (0.24, 0.08), (0.36, 0.14), (0.46, 0.1), (0.54, 0.2), (0.6, 0.42), (0.64, 0.68), (0.7, 0.86), (0.79, 0.9), (0.87, 0.84), (0.93, 0.76), (0.985, 0.7)]
    pts = []
    for (y0, x0), (y1, x1) in zip(prof, prof[1:]):
        for k in range(14):
            u = k / 14; pts.append(((x0 + (x1 - x0) * u) * W + r.uniform(-13, 13), (y0 + (y1 - y0) * u) * H + r.uniform(-5, 5)))
    poly = [(-20, 0)] + pts + [(prof[-1][1] * W, H * 0.985), (-20, H * 0.985)]
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    paper = parchment(W, H, 41, (226, 188, 126))
    inner = m.filter(ImageFilter.GaussianBlur(26)).point(lambda v: max(0, min(255, int((v - 136) * 2.6))))     # 0 at the torn edge -> 255 inside
    burn = Image.composite(paper, Image.new('RGB', (W, H), (34, 16, 10)), inner)
    ember = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(7)))
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(burn)
    f = F(SERB, 168); tx, ty = 78, int(H * 0.795)
    T = Image.new('L', (W, H), 0); ImageDraw.Draw(T).text((tx, ty), '' if blank else 'Enigmata', font=f, fill=255, anchor='lm')
    halo = T.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.5)))
    burn.paste(Image.new('RGB', (W, H), (118, 66, 40)), (0, 0), halo.point(lambda v: int(v * 0.55)))              # scorched paper round the letters
    burn.paste(Image.new('RGB', (W, H), (150, 84, 246)), (0, 0), T.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(3)))   # violet embers at the letters' rims
    burn.paste(Image.new('RGB', (W, H), (24, 8, 30)), (0, 0), T)
    burn.paste(Image.new('RGB', (W, H), (170, 110, 255)), (0, 0), ember.point(lambda v: int(v * 0.6)))
    sh = ImageChops.offset(m, 16, 14).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.75))
    out = Image.new('RGBA', (W, H), (20, 10, 6, 0)); out.putalpha(sh)                                         # the soft shadow it throws on the page below
    b = burn.convert('RGBA'); b.putalpha(m); out.alpha_composite(b)
    out.save(f'{OUT}/fragment{"_blank" if blank else ""}.png')
    g = Image.new('RGBA', (W, H), (176, 116, 255, 0)); a = ImageChops.add(T.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.9)), ember.filter(ImageFilter.GaussianBlur(6)))
    g.putalpha(ImageChops.subtract(a, T.point(lambda v: int(v * 0.8)))); g.save(f'{OUT}/fragment_glow{"_blank" if blank else ""}.png')


def hand(im, x, y, text, size, col, seed, ang=0):
    """handwriting: letters leaning and hopping a little"""
    r = random.Random(seed); f = F('/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf', size)
    for c in text:
        w = ImageDraw.Draw(im).textlength(c, font=f)
        g = Image.new('L', (int(size * 1.8), int(size * 1.8)), 0); ImageDraw.Draw(g).text((size * 0.5, size * 0.9), c, font=f, fill=255, anchor='lm', stroke_width=max(1, size // 38), stroke_fill=255)
        g = g.rotate(r.uniform(-7, 7) + ang, resample=Image.BICUBIC)
        im.paste(Image.new('RGB', g.size, col), (int(x - size * 0.5), int(y - size * 0.9 + r.uniform(-0.05, 0.05) * size)), g)
        x += w * 0.98


def notebook():
    BL = (30, 44, 104)
    for side in ('l', 'r'):
        im = parchment(800, 1100, 9 if side == 'l' else 10, (246, 236, 210)); d = ImageDraw.Draw(im)
        for k in range(16):
            d.line([(60, 130 + k * 60), (740, 130 + k * 60)], fill=(186, 198, 214), width=2)
        if side == 'l':                                                          # a sketch: Ren's bandaged arm, light leaking out between the strips
            hand(im, 90, 110, "Ren's hand", 96, BL, 3)
            jig = lambda x, y: (x + R.uniform(-3, 3), y + R.uniform(-3, 3))
            for rep in range(2):
                d.line([jig(270, 250), jig(530, 250), jig(530, 860), jig(270, 860), jig(270, 250)], fill=BL, width=6)
            for k in range(7):
                y = 420 + k * 62
                for rep in range(2):
                    d.line([jig(262, y + (14 if k % 2 else -14)), jig(538, y + (-14 if k % 2 else 14))], fill=BL, width=6)
            draw_symbol(im, 'erudition', -900, 0, 1, BL)
            for k in range(14):
                a = math.radians(k * 360 / 14 + 8); q0, q1 = (215, 300 if k % 2 else 268)
                d.line([(400 + math.cos(a) * q0, 640 + math.sin(a) * q0 * 1.15), (400 + math.cos(a) * q1, 640 + math.sin(a) * q1 * 1.15)], fill=(140, 84, 236), width=10)
            hand(im, 150, 1000, "it GLOWS ?!", 104, (140, 60, 220), 5)
        else:
            for k, (t, s, c) in enumerate((("Burned it", 92, BL), ("sweeping? NO.", 92, BL), ("Flinches when", 88, BL), ("it glows.", 88, BL), ("Mr Sable is", 92, (170, 40, 40)), ("ALWAYS watching", 82, (170, 40, 40)), ("him. WHY?", 104, (170, 40, 40)))):
                hand(im, 84, 150 + k * 128 + (30 if k > 1 else 0) + (30 if k > 3 else 0), t, s, c, 20 + k)
            d.line([(84, 262 + 22), (400, 268 + 22)], fill=BL, width=6)
        im.save(f'{OUT}/note_{side}.jpg', quality=90)


def board():
    w, h = 1600, 640
    im = Image.new('RGB', (w, h), (38, 62, 54)); n = Image.effect_noise((w // 4, h // 4), 40).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(9))
    im = ImageChops.add(im, Image.merge('RGB', [n.point(lambda v: max(0, int((v - 128) * 0.5) + 8))] * 3))
    d = ImageDraw.Draw(im); CH = (238, 238, 226)
    spaced(d, w / 2, 90, 'THE SIX PATHS', F(SERB, 104), CH, 14)
    d.line([(380, 164), (1220, 158)], fill=CH, width=6)
    for k, p in enumerate(LINES):
        x = 150 + k * 260
        draw_symbol(im, p, x, 330, 84, tuple(int(v * 0.6 + 100) for v in COL[p]), 13, 1); d = ImageDraw.Draw(im)
        d.text((x, 476), LINES[p][0].title(), font=F(SERB, 40), fill=CH, anchor='mm')
        script(d, x - 90, x + 90, 540, R, CH, 6, 3)
    g = Image.effect_noise((w, h), 70).point(lambda v: 255 if v > 74 else 150)                                     # chalk grain
    base = Image.new('RGB', (w, h), (42, 66, 58)); im = Image.composite(im, base, g)
    im.save(f'{OUT}/blackboard.jpg', quality=90)


def signs():
    im = Image.new('RGBA', (900, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    spaced(d, 454, 134, 'FORBIDDEN', F(SERB, 132), (20, 16, 18, 255), 10); spaced(d, 450, 128, 'FORBIDDEN', F(SERB, 132), (214, 60, 52, 255), 10)
    im.save(f'{OUT}/forbidden.png')
    for k, (t, c) in enumerate((('PATH TRIALS', (150, 40, 36)), ('CHOIR', (150, 60, 110)), ('LOST: 1 HAT', (40, 60, 130)), ('SHIELD CLUB', (150, 110, 20)))):   # notice board papers
        im = parchment(420, 540, 60 + k, (244, 234, 208)); d = ImageDraw.Draw(im); r = random.Random(k)
        spaced(d, 210, 90, t, F(SERB, 54 if len(t) < 8 else 44), c, 2)
        if k != 2:
            draw_symbol(im, ('destruction', 'harmony', '', 'preservation')[k], 210, 250, 92, c, 14)
        else:                                                                     # Milo's hat
            d.polygon([(130, 320), (290, 320), (230, 190), (262, 160), (206, 170)], fill=c); d.ellipse([96, 304, 324, 344], fill=c); d.rectangle([140, 290, 280, 308], fill=(226, 180, 60))
        for j in range(3):
            script(d, 60, 360, 400 + j * 40, r, amp=6, t=2)
        im.save(f'{OUT}/notice{k}.jpg', quality=90)


for i, p_ in enumerate(LINES):
    page(p_, 11 + i)
title(); fragment(); fragment(True); notebook(); board(); signs()
th = [Image.open(f'{OUT}/{n}').convert('RGBA') for n in ('page_title.jpg', 'page_destruction.jpg', 'page_erudition.jpg', 'page_preservation.jpg', 'fragment.png', 'note_l.jpg', 'note_r.jpg')]
sheet = Image.new('RGB', (len(th) * 340, 500 + 280), (90, 110, 90))
for k, t in enumerate(th):
    t = t.resize((330, int(330 * t.height / t.width))); sheet.paste(t, (k * 340 + 5, 5), t)
b = Image.open(f'{OUT}/blackboard.jpg').resize((680, 272)); sheet.paste(b, (5, 504)); f = Image.open(f'{OUT}/forbidden.png').resize((520, 150)); sheet.paste(f, (700, 540), f)
for k in range(4):
    sheet.paste(Image.open(f'{OUT}/notice{k}.jpg').resize((200, 257)), (1240 + k * 210, 510))
sheet.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/sheet.jpg')
