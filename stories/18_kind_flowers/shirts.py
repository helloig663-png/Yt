"""Story 18 prints -> assets/shirts/*.png   python3 stories/18_kind_flowers/shirts.py     day clothes, and everybody's pajamas (a small picture repeated; whole / sleeve / leg)"""
import math, os, random, sys
sys.path[:0] = ['stories/17_one_hug']
import shirts as s17
from shirts import C, flower, leaf, star, N
from PIL import Image
OUT = s17.OUT = 'stories/18_kind_flowers/assets/shirts/'; os.makedirs(OUT, exist_ok=True); sin, cos = math.sin, math.cos
W = (252, 250, 244)


def heart(c, x, y, r, col): c.ball(x - r * 0.48, y - r * 0.2, r * 0.54, col); c.ball(x + r * 0.48, y - r * 0.2, r * 0.54, col); c.poly([(x - r * 0.98, y + r * 0.02), (x + r * 0.98, y + r * 0.02), (x, y + r * 1.05)], col)
def cupcake(c, x, y, r, ice=(255, 190, 210)):
    c.poly([(x - r * 0.62, y + r * 0.05), (x + r * 0.62, y + r * 0.05), (x + r * 0.44, y + r), (x - r * 0.44, y + r)], (214, 120, 70)); [c.line([(x + u * r * 0.3, y + r * 0.14), (x + u * r * 0.22, y + r * 0.92)], (180, 92, 54), r * 0.06) for u in (-1, 0, 1)]
    for yy, w in ((0.0, 0.78), (-0.3, 0.6), (-0.58, 0.38)): c.oval(x, y + yy * r, w * r, r * 0.25, ice)
    c.ball(x, y - r * 0.9, r * 0.17, (220, 40, 60)); [c.ball(x + r * u, y + r * v, r * 0.055, q) for u, v, q in ((-0.4, -0.02, (90, 160, 230)), (0.2, -0.28, (250, 210, 70)), (0.46, 0.04, (110, 190, 110)), (-0.15, -0.52, (150, 110, 220)))]
def cat(c, x, y, r, f=(244, 150, 60), d=(200, 104, 36), stash=False):
    for s in (-1, 1): c.poly([(x + s * r * 0.86, y - r * 0.95), (x + s * r * 0.24, y - r * 0.66), (x + s * r * 0.84, y - r * 0.18)], f); c.poly([(x + s * r * 0.76, y - r * 0.76), (x + s * r * 0.42, y - r * 0.58), (x + s * r * 0.74, y - r * 0.32)], (252, 190, 180))
    c.oval(x, y, r * 0.95, r * 0.82, f); [c.line([(x + u * r, y - r * 0.78), (x + u * r * 0.8, y - r * 0.46)], d, r * 0.1) for u in (-0.24, 0, 0.24)]; c.oval(x, y + r * 0.36, r * 0.42, r * 0.28, (255, 240, 220))
    for s in (-1, 1): c.oval(x + s * r * 0.4, y - r * 0.06, r * 0.19, r * 0.24, W); c.oval(x + s * r * 0.38, y - r * 0.04, r * 0.1, r * 0.19, (40, 60, 50)); [c.line([(x + s * r * 0.5, y + r * (0.3 + k * 0.11)), (x + s * r * 1.16, y + r * (0.2 + k * 0.2))], (90, 60, 50), r * 0.035) for k in (0, 1)]
    c.poly([(x - r * 0.1, y + r * 0.2), (x + r * 0.1, y + r * 0.2), (x, y + r * 0.32)], (230, 100, 110)); [c.d.arc(((x + s * r * 0.13 - r * 0.13) * N, (y + r * 0.28) * N, (x + s * r * 0.13 + r * 0.13) * N, (y + r * 0.54) * N), 10, 170, fill=(110, 60, 50), width=max(2, round(r * 0.05 * N))) for s in (-1, 1)]
def sheep(c, x, y, r):
    [c.oval(x + u * r, y + r * 0.72, r * 0.07, r * 0.26, (60, 56, 70)) for u in (-0.4, -0.15, 0.25, 0.5)]; [c.ball(x + r * 0.58 * cos(a), y + r * 0.4 * sin(a), r * 0.34, W) for a in [k * 0.785 for k in range(8)]]; c.oval(x, y, r * 0.6, r * 0.42, W)
    c.oval(x - r * 0.84, y - r * 0.12, r * 0.25, r * 0.31, (60, 56, 70)); c.ball(x - r * 0.9, y - r * 0.17, r * 0.06, W); c.ball(x - r * 0.76, y - r * 0.44, r * 0.17, W)
def envelope(c, x, y, r): c.rect(x - r, y - r * 0.64, x + r, y + r * 0.64, W, 0.01); c.line([(x - r * 0.95, y - r * 0.58), (x, y + r * 0.1), (x + r * 0.95, y - r * 0.58)], (150, 160, 190), r * 0.09); heart(c, x, y + r * 0.08, r * 0.24, (226, 60, 70))
def teddy(c, x, y, r, f=(176, 116, 66)):
    for s in (-1, 1): c.ball(x + s * r * 0.64, y - r * 0.6, r * 0.32, f); c.ball(x + s * r * 0.64, y - r * 0.6, r * 0.17, (236, 190, 140))
    c.ball(x, y, r * 0.86, f); c.oval(x, y + r * 0.26, r * 0.42, r * 0.34, (240, 206, 160)); c.oval(x, y + r * 0.1, r * 0.14, r * 0.1, (50, 34, 30)); [c.ball(x + s * r * 0.34, y - r * 0.14, r * 0.09, (40, 28, 26)) for s in (-1, 1)]; c.d.arc(((x - r * 0.2) * N, (y + r * 0.16) * N, (x + r * 0.2) * N, (y + r * 0.46) * N), 20, 160, fill=(50, 34, 30), width=max(2, round(r * 0.06 * N)))
def moon(c, x, y, r, col=(252, 226, 120), bg=(0, 0, 0)): c.ball(x, y, r, col); c.ball(x + r * 0.45, y - r * 0.2, r * 0.82, bg)


def pajama(name, bg, pics, r=0.085, n=14, seed=1, dots=None, stripe=None):
    """one set: body, sleeve, leg, the same little pictures strewn over the cloth"""
    for part, k, m in (('', 1, n), ('_sleeve', 1.75, 5), ('_leg', 1.75, 5)):
        c = C(bg)
        if stripe: [c.rect((i + 0.2) / 7, 0, (i + 0.62) / 7, 1, stripe) for i in range(7)]
        P = s17.scatter(m, (0.205 if part == '' else 0.34), seed + len(part), lambda x, y: 0.1 * k < x < 1 - 0.1 * k and 0.08 < y < 0.93)
        if dots: [c.ball(x, y, 0.011 * k, dots) for x, y in s17.scatter(60, 0.07, seed + 9, lambda x, y: all(math.hypot(x - a, y - b) > r * k * 1.25 for a, b in P))]
        [pics[i % len(pics)](c, x, y, r * k) for i, (x, y) in enumerate(P) if pics]; c.save(name + part)


def day():
    # TIM: he is sure Mr Moss steals cats; he wears his own on his chest
    c = C((60, 130, 190)); [c.poly([(0.5, 0.5), (0.5 + 1.2 * cos(a), 0.5 + 1.2 * sin(a)), (0.5 + 1.2 * cos(a + 0.2), 0.5 + 1.2 * sin(a + 0.2))], (82, 156, 212)) for a in [k * math.tau / 16 for k in range(16)]]; cat(c, 0.5, 0.5, 0.33); c.save('tim'); c = C((60, 130, 190)); [c.rect(0, y, 1, y + 0.13, q) for y, q in ((0.3, W), (0.5, (244, 150, 60)))]; c.save('tim_sleeve')
    # MRS BELL: a cherry dress, cupcakes on her apron
    for part, m, d, k in (('bell', 20, 0.17, 1), ('bell_sleeve', 6, 0.3, 1.7)):
        c = C((250, 232, 214))
        for i, (x, y) in enumerate(s17.scatter(m, d, 7, lambda x, y: 0.05 < x < 0.95 and 0.08 < y < 0.92)): a = (i % 5 - 2) * 0.3; q = 0.034 * k; X, Y = x + sin(a) * 0.08 * k, y - 0.07 * k; [c.line([(x + s * q * 1.1, y + q), (X, Y)], (90, 140, 70), 0.007 * k) for s in (-1, 1)]; [c.ball(x + s * q * 1.1, y + q, q, (214, 34, 52)) for s in (-1, 1)]; [c.ball(x + s * q * 1.1 - q * 0.3, y + q * 0.6, q * 0.25, (255, 180, 180)) for s in (-1, 1)]; leaf(c, X, Y, 0.06 * k, 0.014 * k, 0.4 + a, (90, 150, 80))
        c.save(part)
    c = C(); cupcake(c, 0.5, 0.55, 0.36); c.save('bell_apron', weave=False)
    # THE TEACHER: a hand-knitted jumper, pencils marching round it, sums on the sleeves
    c = C((240, 186, 60)); [c.rect(0, y, 1, y + h, q) for y, h, q in ((0.16, 0.05, (200, 70, 60)), (0.84, 0.05, (200, 70, 60)), (0.235, 0.02, W), (0.8, 0.02, W))]
    for i, q in enumerate(((60, 120, 200), (220, 70, 70), (80, 160, 100), (150, 90, 190), (240, 130, 60))): x = 0.1 + i * 0.2; c.rect(x - 0.045, 0.42, x + 0.045, 0.7, q); c.rect(x - 0.045, 0.7, x + 0.045, 0.725, (220, 220, 226)); c.rect(x - 0.045, 0.725, x + 0.045, 0.76, (244, 150, 160)); c.poly([(x - 0.045, 0.42), (x + 0.045, 0.42), (x, 0.31)], (250, 224, 180)); c.poly([(x - 0.016, 0.35), (x + 0.016, 0.35), (x, 0.31)], (50, 46, 54)); c.rect(x - 0.012, 0.43, x + 0.012, 0.69, tuple(min(255, v + 30) for v in q))
    c.save('teach'); c = C((240, 186, 60)); [c.text(0.5, y, t, 0.2, (150, 60, 50)) for y, t in ((0.28, '2+2'), (0.68, '=4'))]; c.save('teach_sleeve')
    # MR MOSS: what he wears under the dark coat, and the coat's lining: flowers, everywhere
    for part, bg, m, d, k in (('moss', (244, 236, 214), 26, 0.15, 1), ('moss_sleeve', (244, 236, 214), 8, 0.27, 1.6), ('moss_lining', (150, 40, 60), 24, 0.16, 1)):
        c = C(bg); P = s17.scatter(m, d, 4, lambda x, y: 0.03 < x < 0.97 and 0.03 < y < 0.97); G = (96, 140, 80) if part != 'moss_lining' else (120, 170, 100)
        for i, (x, y) in enumerate(P): a = i * 1.3; [leaf(c, x + 0.03 * k * cos(a + u), y + 0.03 * k * sin(a + u), 0.075 * k, 0.017 * k, a + u, G) for u in (0.6, 2.6, 4.4)]
        for i, (x, y) in enumerate(P): q, mid = (((226, 60, 60), (60, 40, 50)), ((250, 250, 246), (250, 190, 50)), ((110, 160, 240), (252, 226, 110)), ((250, 196, 60), (120, 76, 46)), ((236, 130, 176), (252, 226, 110)))[i % 5]; flower(c, x, y, (0.056 if i % 2 else 0.068) * k, q, mid, 6 if i % 2 else 9, 0.8 if i % 2 else 0.5, i)
        if part == 'moss_lining': c.im = c.im.crop((int(N * 0.3), 0, int(N * 0.3 + N / 6.5), N)).resize((N, N))      # (a narrow strip: 0.3 x 1.96 on the coat)
        c.save(part)
    # neighbours
    c = C((96, 150, 130)); [flower(c, x, y, 0.1, (250, 226, 200), (230, 120, 90), 7, 0.7, i) for i, (x, y) in enumerate(s17.scatter(12, 0.23, 3))]; c.save('gran'); c = C((96, 150, 130)); [flower(c, x, y, 0.16, (250, 226, 200), (230, 120, 90), 7, 0.7, i) for i, (x, y) in enumerate(s17.scatter(4, 0.4, 3))]; c.save('gran_sleeve')
    c = C((206, 64, 58))
    for i in range(7): [c.rect(i / 7, 0, (i + 0.5) / 7, 1, (40, 34, 44, 255))] if False else None
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); from PIL import ImageDraw; d = ImageDraw.Draw(im)
    for i in range(6): d.rectangle((i * N / 6, 0, (i + 0.5) * N / 6, N), fill=(40, 30, 40, 110))
    c.im = Image.alpha_composite(c.im, im); im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(6): d.rectangle((0, i * N / 6, N, (i + 0.5) * N / 6), fill=(40, 30, 40, 110)); d.rectangle((0, (i + 0.23) * N / 6, N, (i + 0.27) * N / 6), fill=(250, 220, 120, 200))
    c.im = Image.alpha_composite(c.im, im); c.save('big'); c.save('big_sleeve')
    c = C((90, 200, 190)); [c.poly([(0, 0.2 + k * 0.2), (0.5, 0.42 + k * 0.2), (1, 0.2 + k * 0.2), (1, 0.28 + k * 0.2), (0.5, 0.5 + k * 0.2), (0, 0.28 + k * 0.2)], q) for k, q in enumerate(((250, 120, 110), (250, 210, 90), W))]; c.save('jog'); c.save('jog_sleeve')


if __name__ == '__main__':
    day(); Z = lambda col, bg: lambda c, x, y, r: star(c, x, y, r * 0.8, col, x * 9)
    pajama('bell_pj', (255, 214, 224), [cupcake, lambda c, x, y, r: cupcake(c, x, y, r, (200, 236, 226))], 0.09, dots=(240, 130, 160), seed=3); pajama('teach_pj', (110, 160, 214), [sheep, Z((252, 232, 140), 0)], 0.1, 13, seed=5, dots=(214, 232, 250)); pajama('tim_pj', (52, 62, 110), [cat, lambda c, x, y, r: cat(c, x, y, r, (170, 176, 196), (110, 116, 140))], 0.088, seed=7, dots=(120, 134, 190))
    pajama('gran_pj', (196, 170, 226), [lambda c, x, y, r: flower(c, x, y, r, (250, 236, 250), (250, 200, 90), 8, 0.7)], 0.085, seed=9, dots=(150, 116, 190)); pajama('mail_pj', (236, 196, 110), [envelope], 0.085, seed=11, dots=(214, 90, 70)); pajama('big_pj', (246, 232, 206), [teddy], 0.1, 12, seed=13, dots=(206, 160, 110))
    pajama('jog_pj', (70, 56, 130), [Z((252, 226, 120), 0), lambda c, x, y, r: moon(c, x, y, r * 0.8, bg=(70, 56, 130))], 0.085, seed=15, dots=(200, 190, 250)); pajama('cap_pj', (240, 246, 252), [], 0.08, seed=17, stripe=(90, 136, 200)); pajama('kid_pj', (150, 220, 190), [lambda c, x, y, r: heart(c, x, y, r * 0.8, (240, 100, 130)), Z((250, 210, 80), 0)], 0.085, seed=19)
    F = sorted(f for f in os.listdir(OUT) if f.endswith('.png')); o = Image.new('RGB', (9 * 220, -(-len(F) // 9) * 220), (150, 150, 160))
    for k, f in enumerate(F): i = Image.open(OUT + f).resize((212, 212)); o.paste(i, (k % 9 * 220 + 4, k // 9 * 220 + 4), i)
    o.save('/tmp/claude-0/s/090513980590/scratchpad/shirts18.png'); print(len(F), F)
