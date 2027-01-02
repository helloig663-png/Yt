"""Story 18 artwork -> assets/*.png   python3 stories/18_kind_flowers/make_assets.py      map.png (exactly 63 red crosses, the first one at Ren's house), list.png + list_l / list_r (torn), chart.png, sign.png"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT, F = 'stories/18_kind_flowers/assets/', 'shared/fonts/'; R = random.Random(18); B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FT = lambda z, n=B: ImageFont.truetype(n if '/' in n and os.path.exists(n) else F + n + '.ttf', z); INK = (70, 52, 40)


def paper(W, H, c=(238, 222, 186), fold=True):
    im = Image.new('RGB', (W, H), c); n = Image.effect_noise((W // 8, H // 8), 60).resize((W, H), Image.BICUBIC); im = Image.blend(im, Image.merge('RGB', [n.point(lambda v, k=k: max(0, min(255, int(c[k] + (v - 128) * 0.2)))) for k in range(3)]), 0.7); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(26): x, y, r = R.randrange(W), R.randrange(H), R.randrange(20, 90); d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 110, 60, 10))
    if fold:
        for k in (1, 2): x = W * k // 3; d.line((x, 0, x, H), fill=(120, 92, 56, 90), width=3); d.line((x + 4, 0, x + 4, H), fill=(255, 250, 230, 110), width=3)
        d.line((0, H // 2, W, H // 2), fill=(120, 92, 56, 90), width=3); d.line((0, H // 2 + 4, W, H // 2 + 4), fill=(255, 250, 230, 110), width=3)
    return im


def house(d, x, y, s, wall, roof, big=False):
    w = s * (1.5 if big else 1); d.rectangle((x - w, y - s * 0.7, x + w, y + s * 0.8), fill=wall, outline=INK, width=4); d.polygon([(x - w - s * 0.3, y - s * 0.7), (x, y - s * 1.6), (x + w + s * 0.3, y - s * 0.7)], fill=roof, outline=INK, width=4); d.rectangle((x - s * 0.2, y + s * 0.15, x + s * 0.2, y + s * 0.8), fill=(120, 76, 50), outline=INK, width=3)
    for q in (-1, 1): d.rectangle((x + q * w * 0.62 - s * 0.16, y - s * 0.4, x + q * w * 0.62 + s * 0.16, y - s * 0.05), fill=(250, 226, 130), outline=INK, width=3)


def cross(d, x, y, r):
    for a in (0.72, -0.85):
        a += R.uniform(-0.12, 0.12); k = r * R.uniform(0.9, 1.12); p = [(x - k * math.cos(a) + R.uniform(-2, 2), y - k * math.sin(a)), (x + R.uniform(-3, 3), y + R.uniform(-3, 3)), (x + k * math.cos(a), y + k * math.sin(a) + R.uniform(-2, 2))]; d.line(p, fill=(206, 24, 34), width=max(6, round(r * 0.34)), joint='curve')
        for q in (p[0], p[-1]): w = max(3, round(r * 0.17)); d.ellipse((q[0] - w, q[1] - w, q[0] + w, q[1] + w), fill=(206, 24, 34))


def town():
    W, H = 2048, 1480; im = paper(W, H); d = ImageDraw.Draw(im); RD = (214, 196, 158); rows = [300, 610, 920, 1230]; WALL = [(250, 236, 206), (206, 224, 236), (244, 206, 186), (222, 232, 200), (236, 214, 236)]; ROOF = [(196, 92, 72), (96, 120, 160), (120, 150, 100), (150, 100, 76), (206, 150, 70)]
    for y in rows: d.line((90, y, W - 90, y), fill=INK, width=58); d.line((92, y, W - 92, y), fill=RD, width=50); [d.line((x, y, x + 24, y), fill=(250, 246, 226), width=4) for x in range(110, W - 110, 56)]
    for x in (150, W - 480): d.line((x, rows[0] - 20, x, rows[-1] + 20), fill=INK, width=58); d.line((x, rows[0] - 10, x, rows[-1] + 10), fill=RD, width=50)
    d.ellipse((W - 410, 690, W - 120, 850), fill=(150, 196, 214), outline=INK, width=5); d.text((W - 265, 770), 'pond', font=FT(44, 'caveat'), fill=(50, 90, 120), anchor='mm')
    S = []
    for i, y in enumerate(rows):
        for k in range(11): S += ([(250 + k * 128, y - 92)] if i else []) + [(250 + k * 128, y + 108)]
    S = [q for q in S if q[0] < W - 540]; spots = S; ren = (250 + 3 * 128, rows[1] - 92); school, bakery = (250 + 8 * 128, rows[1] - 92), (250 + 6 * 128, rows[2] - 92); moss = (W - 300, rows[1] - 100)
    for i, (x, y) in enumerate(spots):
        if (x, y) in (school, bakery): continue
        house(d, x, y, 30, WALL[i % 5], ROOF[(i * 3) % 5])
    house(d, *school, 40, (226, 130, 100), (110, 70, 60), True); d.text((school[0], school[1] + 46), 'SCHOOL', font=FT(24), fill=INK, anchor='mm'); house(d, *bakery, 36, (250, 200, 214), (230, 100, 130), True); d.text((bakery[0], bakery[1] + 44), 'BAKERY', font=FT(24), fill=INK, anchor='mm')
    house(d, *moss, 40, (120, 124, 112), (64, 66, 62)); d.text((moss[0], moss[1] - 104), 'me', font=FT(58, 'caveat'), fill=INK, anchor='mm'); d.rectangle((0, 0, W - 1, H - 1), outline=(150, 116, 70), width=14)
    homes = [q for q in spots if q not in (school, bakery, ren)]; R.shuffle(homes); C = [ren] + homes[:62]; assert len(C) == 63 and len(set(C)) == 63
    for i, (x, y) in enumerate(C): cross(d, x + 4, y - 2, 31 if i else 44)
    x, y = ren
    for k in range(2): d.arc((x - 78 - 5 * k, y - 84 + 3 * k, x + 84 + 3 * k, y + 74 + 5 * k), 10 * k - 70, 285 + 20 * k, fill=(206, 24, 34), width=9)
    d.text((x - 92, y - 88), '1', font=FT(92, 'caveat'), fill=(206, 24, 34), anchor='mm')
    d.text((W // 2 - 150, 128), 'Our Town', font=FT(170, 'pacifico'), fill=INK, anchor='mm'); cx, cy = W - 230, 200
    for k in range(8): a = k * math.pi / 4; L = 84 if k % 2 == 0 else 46; d.polygon([(cx + L * math.sin(a), cy - L * math.cos(a)), (cx + 15 * math.sin(a + 0.8), cy - 15 * math.cos(a + 0.8)), (cx + 15 * math.sin(a - 0.8), cy - 15 * math.cos(a - 0.8))], fill=(150, 90, 60) if k % 2 else INK)
    d.text((cx, cy - 108), 'N', font=FT(40), fill=INK, anchor='mm')
    for k in range(5): x, y, a = W - 250 + 40 * k, 1090 + 22 * (k % 2), k; [d.ellipse((x + 15 * math.cos(q) - 11, y + 15 * math.sin(q) - 11, x + 15 * math.cos(q) + 11, y + 15 * math.sin(q) + 11), fill=[(236, 120, 150), (250, 206, 80), (130, 170, 240), (250, 250, 246), (230, 80, 70)][k]) for q in [j * 1.256 + a for j in range(5)]]; d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(250, 190, 50))
    im.save(OUT + 'map.png'); print('crosses:', len(C))


def petition():
    W, H = 900, 1280; im = paper(W, H, (250, 246, 232), False); d = ImageDraw.Draw(im); d.rectangle((40, 46, W - 40, 300), fill=(206, 40, 44)); d.text((W // 2, 118), 'MR MOSS', font=FT(104), fill='white', anchor='mm'); d.text((W // 2, 232), 'MUST GO BY SUNDAY', font=FT(66), fill=(255, 226, 110), anchor='mm'); d.text((60, 346), 'We all agree:', font=FT(56, 'indie-flower'), fill=INK, anchor='lm')
    N = [('Mrs Bell', 'pacifico', (200, 50, 100)), ('Big Joe', 'gochi-hand', (40, 60, 120)), ('Mrs Plum', 'dancing-script', (100, 60, 140)), ('the mailman', 'homemade-apple', (40, 50, 70)), ('Nina', 'caveat', (20, 110, 100)), ('Mr Otto', 'indie-flower', (40, 40, 50)), ('TIM', 'gochi-hand', (230, 110, 30)), ('Zuri', 'caveat', (120, 60, 170)), ('Omar', 'gochi-hand', (30, 90, 150)), ('your teacher', 'dancing-script', (60, 60, 70)), ('Mei', 'indie-flower', (60, 130, 70)), ('Finn', 'caveat', (180, 60, 50)), ('The Millers', 'pacifico', (60, 90, 60)), ('Jonah', 'homemade-apple', (40, 50, 100)), ('Ida', 'gochi-hand', (210, 70, 120))]
    for k in range(8): d.line((60, 462 + 96 * k, W - 60, 462 + 96 * k), fill=(170, 190, 214), width=3)
    for i, (n, f, c) in enumerate(N): x, y = 84 + (i % 2) * 400, 424 + 96 * (i // 2); t = Image.new('RGBA', (400, 120)); ImageDraw.Draw(t).text((10, 60), n, font=FT(60 if f != 'homemade-apple' else 44, f), fill=c, anchor='lm'); t = t.rotate(R.uniform(-3, 5), Image.BICUBIC); im.paste(t, (x - 10, y - 58), t)
    t = Image.new('RGBA', (400, 140)); ImageDraw.Draw(t).text((10, 70), 'Ren', font=FT(100, 'gochi-hand'), fill=(26, 90, 200), anchor='lm'); im.paste(t, (500, 424 + 96 * 7 - 86), t); im.save(OUT + 'list.png')
    edge = [(W // 2 + 30 * math.sin(k * 1.7) + 24 * math.sin(k * 0.6) + R.uniform(-9, 9), H * k / 60) for k in range(61)]
    for s, n in ((0, 'list_l'), (W, 'list_r')): m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(s, 0)] + edge + [(s, H)], fill=255); o = im.convert('RGBA'); w = Image.new('RGBA', (W, H)); ImageDraw.Draw(w).line(edge, fill=(255, 255, 252, 255), width=13); o = Image.alpha_composite(o, w); o.putalpha(m); o.save(OUT + n + '.png')


def fl(d, x, y, r, c, mid=(250, 200, 60)): [d.ellipse((x + r * 0.62 * math.cos(a) - r * 0.44, y + r * 0.62 * math.sin(a) - r * 0.44, x + r * 0.62 * math.cos(a) + r * 0.44, y + r * 0.62 * math.sin(a) + r * 0.44), fill=c) for a in [k * 1.0472 for k in range(6)]]; d.ellipse((x - r * 0.34, y - r * 0.34, x + r * 0.34, y + r * 0.34), fill=mid)


def chart(end=False):
    """the class counts its flowers every Friday: a row of flowers for everybody; Ren has one"""
    W, H = 1400, 1120; im = Image.new('RGB', (W, H), (252, 248, 236)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 170), fill=(92, 168, 120)); d.text((W // 2, 88), 'FLOWER FRIDAY', font=FT(104), fill='white', anchor='mm'); P = [('Zuri', 41, (150, 110, 226)), ('Mei', 38, (240, 110, 140)), ('Omar', 35, (250, 150, 60)), ('Ida', 33, (240, 120, 170)), ('Tim', 29, (80, 160, 230)), ('Finn', 26, (230, 70, 70)), ('Jonah', 24, (90, 180, 170)), ('REN', 1, (250, 250, 250))]
    if end: P = [(a, 63 if a == 'REN' else b, e) for a, b, e in P]
    for i, (n, k, c) in enumerate(P):
        y = 234 + i * 113; d.rectangle((0, y - 56, W, y + 56), fill=(244, 236, 214) if i % 2 else (252, 248, 236)); d.text((40, y), n, font=FT(66, 'gochi-hand') if n != 'REN' else FT(80, 'gochi-hand'), fill=INK if n != 'REN' else (26, 90, 200), anchor='lm')
        if n == 'REN': d.rectangle((6, y - 54, W - 6, y + 54), outline=(206, 40, 44) if not end else (236, 170, 40), width=7)
        if end and n == 'REN':
            for j in range(63): fl(d, 300 + (j % 21) * 43, y + (j // 21 - 1) * 33, 18, [(216, 20, 44), (255, 190, 46), (240, 110, 176), (96, 156, 250), (150, 110, 226), (255, 255, 255)][j * 5 % 6])
            k = 0
        for j in range(k): x = 300 + (j % 21) * 43; yy = y + (-25 if j < 21 else 25) * (k > 21); fl(d, x, yy, 21 if k > 1 else 34, c if k > 1 else (255, 255, 255)); k == 1 and d.ellipse((x - 46, yy - 46, x + 46, yy + 46), outline=(150, 150, 160), width=3)
        d.text((W - 36, y), str(k) if not (end and n == 'REN') else '?', font=FT(72 if not (end and n == 'REN') else 104), fill=(206, 40, 44) if k == 1 else INK, anchor='rm')
    im.save(OUT + ('chart2.png' if end else 'chart.png'))


def sign():
    im = Image.new('RGB', (1024, 620), (150, 112, 74)); d = ImageDraw.Draw(im)
    for y in (206, 412): d.rectangle((0, y - 5, 1024, y + 5), fill=(84, 58, 38))
    for _ in range(140): x, y = R.randrange(1024), R.randrange(620); d.line((x, y, x + R.randrange(40, 200), y + R.randrange(-2, 3)), fill=R.choice([(132, 96, 62), (168, 128, 86), (120, 84, 54)]), width=3)
    for (x, y, t, z, a) in ((512, 120, 'GET OFF', 170, 2), (512, 316, 'MY', 150, -3), (512, 506, 'GRASS!', 180, 1)): q = Image.new('RGBA', (1024, 260)); ImageDraw.Draw(q).text((512, 130), t, font=FT(z), fill=(250, 244, 226), anchor='mm'); q = q.rotate(a, Image.BICUBIC); im.paste(q, (0, y - 130), q)
    im.save(OUT + 'sign.png')


if __name__ == '__main__': town(); petition(); chart(); sign(); chart(True)
