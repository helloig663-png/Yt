"""Story 17 shirt prints -> assets/shirts/*.png   python3 stories/17_one_hug/shirts.py
A shirt front is 2 x 2 studs = 768 px. The glowing chest heart sits at x 0.35-0.65, y 0.12-0.45, so grown-ups' pictures live around and below it.
Bodies and sleeves are full pictures (engine: img + solid); *_print.png are see-through prints that are draped over a sculpted shirt."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = 'stories/17_one_hug/assets/shirts/'; os.makedirs(OUT, exist_ok=True)
S, Q = 768, 2; N = S * Q; R = random.Random(17); sin, cos = math.sin, math.cos
FT = lambda z, n='LilitaOne': ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)


class C:
    """a canvas in 0..1 units, drawn twice as big and shrunk"""
    def __init__(s, bg=(0, 0, 0, 0)): s.im = Image.new('RGBA', (N, N), bg); s.d = ImageDraw.Draw(s.im)
    def poly(s, P, c): s.d.polygon([(x * N, y * N) for x, y in P], fill=c)
    def oval(s, x, y, rx, ry, c, rot=0): s.poly([(x + rx * cos(a) * cos(rot) - ry * sin(a) * sin(rot), y + rx * cos(a) * sin(rot) + ry * sin(a) * cos(rot)) for a in [k * math.tau / 60 for k in range(60)]], c)
    def ball(s, x, y, r, c): s.oval(x, y, r, r, c)
    def line(s, P, c, w):
        s.d.line([(x * N, y * N) for x, y in P], fill=c, width=max(1, round(w * N)), joint='curve')
        for x, y in (P[0], P[-1]): s.ball(x, y, w / 2, c)
    def rect(s, x0, y0, x1, y1, c, r=0): s.d.rounded_rectangle((x0 * N, y0 * N, x1 * N, y1 * N), r * N, fill=c)
    def text(s, x, y, t, z, c, stroke=None): s.d.text((x * N, y * N), t, font=FT(round(z * N)), fill=c, anchor='mm', **({'stroke_width': round(z * N * 0.12), 'stroke_fill': stroke} if stroke else {}))
    def dash(s, P, c, w=0.006, on=0.022, off=0.014):
        """a row of stitches"""
        q, L = 0.0, 0.0
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            d = math.hypot(x1 - x0, y1 - y0); u = 0.0
            while u < d:
                k = (L + u) % (on + off); e = min(d, u + ((on - k) if k < on else (on + off - k))) + 1e-5
                if k < on: s.line([(x0 + (x1 - x0) * u / d, y0 + (y1 - y0) * u / d), (x0 + (x1 - x0) * min(e, d) / d, y0 + (y1 - y0) * min(e, d) / d)], c, w)
                u = e
            L += d
    def save(s, name, weave=True, fade=None):
        a = np.asarray(s.im.resize((S, S), Image.LANCZOS)).astype(float)
        if weave: y, x = np.mgrid[0:S, 0:S]; a[..., :3] *= (0.965 + 0.035 * np.sin(x * 1.57) * np.sin(y * 1.57) + 0.02 * np.random.default_rng(3).standard_normal((S, S)))[..., None]
        if fade:                                                                # an old print: pale, cracked, washed a thousand times
            g = np.random.default_rng(8).standard_normal((96, 96)); n = np.asarray(Image.fromarray(((g - g.min()) / np.ptp(g) * 255).astype('uint8')).resize((S, S), Image.BICUBIC)) / 255.0; n2 = np.random.default_rng(9).random((S // 3, S // 3)); n2 = np.kron(n2, np.ones((3, 3)))
            a[..., :3] = a[..., :3] * (1 - fade) + np.array([214, 208, 200]) * fade; a[..., 3] *= 0.82 * (n > 0.36) * (n2 > 0.06)
        Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA').save(OUT + name + '.png')


def flower(c, x, y, r, petal, mid, n=8, w=0.42, rot=0.0):
    for k in range(n): a = rot + k * math.tau / n; c.oval(x + r * 0.62 * cos(a), y + r * 0.62 * sin(a), r * 0.46, r * w * 0.5, petal, a)
    c.ball(x, y, r * 0.34, mid)


def star(c, x, y, r, col, rot=0.0): c.poly([(x + (r if k % 2 == 0 else r * 0.45) * sin(rot + k * math.pi / 5), y - (r if k % 2 == 0 else r * 0.45) * cos(rot + k * math.pi / 5)) for k in range(10)], col)


def leaf(c, x, y, L, w, a, col, vein=None):
    P = [(0, 0)] + [(L * t, w * sin(math.pi * t ** 0.8)) for t in [k / 14 for k in range(1, 14)]] + [(L, 0)] + [(L * t, -w * sin(math.pi * t ** 0.8)) for t in [k / 14 for k in range(13, 0, -1)]]
    c.poly([(x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)) for u, v in P], col)
    if vein: c.line([(x, y), (x + L * 0.9 * cos(a), y + L * 0.9 * sin(a))], vein, 0.004)


def scatter(n, d, seed, keep=lambda x, y: True):
    r = random.Random(seed); P = []
    for _ in range(9000):
        x, y = r.random(), r.random()
        if keep(x, y) and all(min(abs(x - a), 1 - abs(x - a)) ** 2 + min(abs(y - b), 1 - abs(y - b)) ** 2 > d * d for a, b in P): P.append((x, y))
        if len(P) == n: break
    return P


def mom():
    """a sunflower field under her glowing heart: the heart is the sun"""
    Y, G, G2, CR = (250, 200, 88), (86, 146, 82), (60, 116, 70), (255, 248, 226)
    for name, sl in (('mom', False), ('mom_sleeve', True)):
        c = C(Y)
        if not sl:
            for k in range(20): a = k * math.tau / 20; c.line([(0.5 + 0.25 * cos(a), 0.29 + 0.25 * sin(a)), (0.5 + (0.31 + 0.03 * (k % 2)) * cos(a), 0.29 + (0.31 + 0.03 * (k % 2)) * sin(a))], (255, 232, 150), 0.012)
            hill = lambda b, h, p: [(0, 1)] + [(x / 30, b + h * sin(x / 30 * 5 + p)) for x in range(31)] + [(1, 1)]
            c.poly(hill(0.72, 0.03, 0.4), (126, 178, 96)); c.poly(hill(0.8, 0.025, 2.2), G)
            for x, y, r in ((0.12, 0.6, 0.105), (0.33, 0.71, 0.09), (0.55, 0.64, 0.1), (0.75, 0.72, 0.09), (0.92, 0.58, 0.11)):
                c.line([(x, y), (x + 0.015, y + 0.2), (x, 1)], G2, 0.014); leaf(c, x, y + 0.2, 0.1, 0.028, -0.5, G2, G); leaf(c, x, y + 0.24, 0.1, 0.028, 3.6, G2, G); flower(c, x, y, r, (236, 122, 34), (104, 62, 40), 13, 0.36); flower(c, x, y, r * 0.86, (255, 176, 40), (104, 62, 40), 13, 0.32, 0.24); c.ball(x, y, r * 0.3, (84, 50, 34))
            for x, y in ((0.05, 0.86), (0.22, 0.9), (0.44, 0.86), (0.64, 0.9), (0.84, 0.88), (0.97, 0.92)): flower(c, x, y, 0.045, CR, (250, 200, 70), 7)
            c.dash([(0, 0.97), (1, 0.97)], CR)
        else:
            for x, y in scatter(9, 0.27, 5): flower(c, x, y, 0.1, CR, (236, 130, 40), 8)
            c.dash([(0, 0.95), (1, 0.95)], CR)
        c.save(name)


def girl():
    """the white bib of her dress: red tulips, a scalloped edge"""
    c = C(); W, RD, G = (252, 250, 244), (214, 50, 56), (84, 150, 92)
    for k in range(9): c.ball(0.1 + 0.1 * k, 0.86, 0.062, W)
    c.rect(0.05, 0.0, 0.95, 0.86, W, 0.03); c.dash([(0.09, 0.03), (0.09, 0.84), (0.91, 0.84), (0.91, 0.03)], RD, 0.009, 0.03, 0.018)
    for x, h in ((0.22, 0.5), (0.78, 0.5), (0.36, 0.64), (0.64, 0.64)):
        c.line([(x, h), (x, 0.8)], G, 0.014); leaf(c, x, 0.79, 0.12, 0.022, -2.2, G); leaf(c, x, 0.79, 0.12, 0.022, -0.95, G); c.poly([(x - 0.055, h - 0.06), (x - 0.02, h - 0.02), (x, h - 0.075), (x + 0.02, h - 0.02), (x + 0.055, h - 0.06), (x + 0.045, h + 0.045), (x, h + 0.075), (x - 0.045, h + 0.045)], RD)
    for x, y in ((0.22, 0.2), (0.78, 0.2)):
        for k in range(3): a = k * math.pi / 3; c.line([(x - 0.06 * cos(a), y - 0.06 * sin(a)), (x + 0.06 * cos(a), y + 0.06 * sin(a))], (100, 164, 210), 0.012)
    c.save('girl_bib')


def pine(c, x, y, h, col, snow=None):
    for k in range(4): w = h * (0.16 + 0.07 * k); y0 = y - h + h * 0.2 * k; c.poly([(x, y0), (x + w, y0 + h * 0.34), (x - w, y0 + h * 0.34)], col); snow and c.poly([(x, y0), (x + w * 0.42, y0 + h * 0.14), (x, y0 + h * 0.11), (x - w * 0.42, y0 + h * 0.14)], snow)
    c.rect(x - h * 0.03, y - h * 0.08, x + h * 0.03, y, (110, 74, 50))


def finch():
    """the same tank top, forty years apart: mountains, pines and a red sun. New on the stranger, washed out on Mr Finch"""
    c = C(); B1, B2, B3 = (74, 120, 160), (48, 88, 128), (36, 78, 66)
    c.poly([(0.03, 0.76), (0.17, 0.5), (0.26, 0.6), (0.42, 0.3), (0.56, 0.52), (0.7, 0.36), (0.97, 0.76)], B1); c.poly([(0.42, 0.3), (0.485, 0.4), (0.44, 0.385), (0.41, 0.43), (0.38, 0.39), (0.35, 0.41)], 'white'); c.poly([(0.7, 0.36), (0.765, 0.44), (0.72, 0.43), (0.69, 0.47), (0.65, 0.43)], 'white')
    c.poly([(0.03, 0.8), (0.28, 0.62), (0.5, 0.72), (0.74, 0.6), (0.97, 0.8)], B2)
    for x, h in ((0.09, 0.3), (0.24, 0.24), (0.4, 0.2), (0.6, 0.2), (0.76, 0.26), (0.92, 0.32)): pine(c, x, 0.86, h, B3, (236, 244, 250))
    c.rect(0.03, 0.85, 0.97, 0.9, B3, 0.02)
    for x in (0.2, 0.5, 0.8): star(c, x, 0.945, 0.026, (196, 62, 50))
    c.save('finch_new_print', False); c.save('finch_old_print', False, fade=0.36)


def teach():
    """sailor stripes and a whale that is far too happy about January; it blows its fountain up to her heart"""
    NV, CR = (38, 60, 112), (250, 246, 236)
    c = C(CR)
    for k in range(9): c.rect(-0.1, 0.02 + k * 0.115, 1.1, 0.075 + k * 0.115, NV)
    T, T2, Wh = (60, 170, 196), (40, 140, 172), (232, 250, 252)
    c.oval(0.5, 0.75, 0.36, 0.215, CR); c.oval(0.47, 0.75, 0.31, 0.175, T); c.poly([(0.72, 0.72), (0.86, 0.58), (0.8, 0.53), (0.93, 0.5), (0.985, 0.62), (0.91, 0.62), (0.8, 0.82)], T)
    c.poly([(0.17, 0.78)] + [(0.47 - 0.3 * cos(a), 0.78 + 0.143 * sin(a)) for a in [k * math.pi / 20 for k in range(21)]], Wh)
    for k in range(5): c.line([(0.25 + 0.055 * k, 0.84 + 0.012 * k * (4 - k) / 2), (0.25 + 0.055 * k, 0.88 + 0.01 * k * (4 - k) / 2)], (170, 214, 226), 0.007)
    leaf(c, 0.5, 0.84, 0.15, 0.045, 0.9, T2); c.ball(0.29, 0.72, 0.026, (24, 34, 54)); c.ball(0.298, 0.711, 0.009, 'white'); c.d.arc((0.2 * N, 0.7 * N, 0.36 * N, 0.82 * N), 20, 110, fill=(24, 34, 54), width=round(0.011 * N)); c.oval(0.24, 0.775, 0.022, 0.013, (250, 150, 150))
    for s in (-1, 1): c.line([(0.46, 0.575), (0.46 + s * 0.02, 0.51), (0.46 + s * 0.085, 0.49), (0.46 + s * 0.11, 0.54)], (120, 206, 226), 0.02)
    c.save('teach')


def bear():
    """a bear face as big as his belly"""
    c = C(); BR, DK, CR, IN = (150, 92, 54), (70, 42, 30), (250, 226, 184), (224, 150, 120)
    for s in (-1, 1): c.ball(0.5 + s * 0.31, 0.17, 0.125, BR); c.ball(0.5 + s * 0.31, 0.18, 0.07, IN)
    c.oval(0.5, 0.49, 0.43, 0.4, BR); c.oval(0.5, 0.63, 0.235, 0.18, CR); c.oval(0.5, 0.545, 0.075, 0.05, DK); c.oval(0.48, 0.53, 0.02, 0.01, (190, 150, 130))
    c.line([(0.5, 0.58), (0.5, 0.66)], DK, 0.013); [c.d.arc(((0.5 - 0.055 + s * 0.055) * N, 0.6 * N, (0.5 + 0.055 + s * 0.055) * N, 0.72 * N), 10, 170, fill=DK, width=round(0.013 * N)) for s in (-1, 1)]
    for s in (-1, 1): c.ball(0.5 + s * 0.2, 0.43, 0.042, DK); c.ball(0.5 + s * 0.2 - 0.012, 0.417, 0.014, 'white'); c.oval(0.5 + s * 0.31, 0.55, 0.055, 0.034, (232, 130, 100)); c.line([(0.5 + s * 0.14, 0.335), (0.5 + s * 0.25, 0.325)], DK, 0.018)
    c.save('bear_print', False)
    c = C((226, 122, 62))
    for k in range(4): c.rect(-0.1, 0.12 + 0.25 * k, 1.1, 0.2 + 0.25 * k, (250, 214, 160)); c.dash([(0, 0.16 + 0.25 * k), (1, 0.16 + 0.25 * k)], (206, 100, 48), 0.012, 0.04, 0.04)
    c.save('bear_sleeve')


def gent():
    """an office argyle: diamonds, thin crossing lines"""
    A, B, D, W = (164, 200, 226), (60, 92, 142), (238, 244, 248), (250, 236, 200)
    for name, n in (('gent', 4), ('gent_sleeve', 2)):
        c = C(A); w = 1 / n; h = w * 1.35
        for j in range(-1, 9):
            for i in range(-1, n + 1):
                x, y = (i + 0.5 * (j % 2)) * w + w / 2, j * h / 2; c.poly([(x, y - h / 2), (x + w / 2, y), (x, y + h / 2), (x - w / 2, y)], [B, D][j % 2])
        for i in range(-n, 2 * n + 1):
            for s in (-1, 1): c.dash([(i * w + (0 if s > 0 else 0) + w / 2 * 0, 0), (i * w + s * 1.0 / (h / w), 1.0)], W, 0.006, 0.02, 0.012)
        c.save(name)


def lady():
    """hibiscus and big leaves, holiday weather all year"""
    V, PK, OR, YE = (112, 62, 150), (244, 96, 140), (250, 146, 70), (252, 214, 90)
    for name, sl, k0 in (('lady', False, 1.0), ('lady_sleeve', True, 1.6)):
        c = C(V); P = scatter(16 if not sl else 6, 0.2 * k0, 11)
        for i, (x, y) in enumerate(P):
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    X, Y = x + ox, y + oy
                    if -0.25 < X < 1.25 and -0.25 < Y < 1.25: [leaf(c, X, Y, 0.17 * k0, 0.032 * k0, i * 1.3 + q * 2.1, [(54, 156, 122), (90, 184, 120), (34, 120, 112)][q], (180, 226, 160)) for q in range(3)]
        for i, (x, y) in enumerate(P):
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    X, Y, r = x + ox, y + oy, (0.095 if i % 3 else 0.075) * k0
                    if -0.2 < X < 1.2 and -0.2 < Y < 1.2:
                        flower(c, X, Y, r, [PK, OR, (252, 236, 240)][i % 3], (190, 40, 90), 5, 0.95, i); c.line([(X, Y), (X + r * 0.6 * cos(i), Y + r * 0.6 * sin(i))], YE, 0.012 * k0); c.ball(X + r * 0.62 * cos(i), Y + r * 0.62 * sin(i), 0.013 * k0, YE)
        c.save(name)


def strawberry(c, x, y, r):
    c.poly([(x + r * 0.95 * sin(a) * (1 - 0.32 * max(0, -cos(a))), y - r * 0.9 * cos(a) + 0.12 * r) for a in [k * math.tau / 40 for k in range(40)]] , (228, 48, 66)); c.poly([(x - r * 0.6, y + r * 0.5), (x, y + r * 1.32), (x + r * 0.6, y + r * 0.5)], (228, 48, 66))
    for k in range(5): leaf(c, x, y - r * 0.72, r * 0.7, r * 0.17, -math.pi / 2 + (k - 2) * 0.82, (76, 160, 84))
    for i, (u, v) in enumerate(((-0.45, -0.1), (0.05, -0.25), (0.5, -0.05), (-0.2, 0.3), (0.28, 0.35), (0.02, 0.78))): c.oval(x + u * r, y + v * r, r * 0.055, r * 0.09, (255, 226, 130))


def kids():
    # IDA: strawberries on pink gingham
    for name, n, k in (('ida', 8, 1.0), ('ida_sleeve', 5, 1.7)):
        c = C((255, 240, 242)); w = 1 / n
        for i in range(n): c.im.alpha_composite(Image.new('RGBA', (round(w * N / 2), N), (250, 130, 156, 120)), (round(i * w * N), 0)); c.im.alpha_composite(Image.new('RGBA', (N, round(w * N / 2)), (250, 130, 156, 120)), (0, round(i * w * N)))
        c.d = ImageDraw.Draw(c.im)
        if k == 1.0: [strawberry(c, x, y, 0.082) for x, y in ((0.17, 0.2), (0.83, 0.2), (0.5, 0.36), (0.17, 0.55), (0.83, 0.55), (0.5, 0.72), (0.17, 0.88), (0.83, 0.88))]
        else: [strawberry(c, x, y, 0.13) for x, y in ((0.28, 0.3), (0.74, 0.68))]
        c.save(name)
    # OMAR: a rocket on its way round a planet
    def sky(top, low, name=None):
        a = np.zeros((N, N, 4), 'uint8'); u = np.linspace(0, 1, N)[:, None, None]; a[..., :3] = (np.array(top) * (1 - u) + np.array(low) * u); a[..., 3] = 255; c = C(); c.im = Image.fromarray(a, 'RGBA'); c.d = ImageDraw.Draw(c.im); return c
    c = sky((24, 38, 92), (52, 160, 184))
    for i, (x, y) in enumerate(scatter(30, 0.1, 3)): star(c, x, y, 0.012 + 0.01 * (i % 3), (255, 240, 180), i) if i % 3 == 0 else c.ball(x, y, 0.006, (230, 240, 255))
    c.oval(0.33, 0.68, 0.36, 0.075, (250, 210, 90), -0.35); c.oval(0.33, 0.68, 0.29, 0.045, (38, 90, 140), -0.35); c.ball(0.33, 0.67, 0.19, (242, 122, 74)); c.oval(0.28, 0.6, 0.11, 0.03, (255, 170, 110), -0.35); c.oval(0.39, 0.74, 0.12, 0.028, (214, 90, 60), -0.35)
    c.poly([(0.33 + 0.36 * cos(a) * cos(-0.35) - 0.075 * sin(a) * sin(-0.35), 0.68 + 0.36 * cos(a) * sin(-0.35) + 0.075 * sin(a) * cos(-0.35)) for a in [k * math.pi / 20 for k in range(21)]] + [(0.33 + 0.29 * cos(a) * cos(-0.35) - 0.03 * sin(a) * sin(-0.35), 0.68 + 0.29 * cos(a) * sin(-0.35) + 0.03 * sin(a) * cos(-0.35)) for a in [k * math.pi / 20 for k in range(20, -1, -1)]], (250, 210, 90))
    t = 0.6; M = lambda u, v: (0.68 + u * cos(t) - v * sin(t), 0.33 + u * sin(t) + v * cos(t))
    c.poly([M(-0.05, 0.17), M(0, 0.36), M(0.05, 0.17)], (255, 150, 50)); c.poly([M(-0.025, 0.17), M(0, 0.28), M(0.025, 0.17)], (255, 236, 130)); [c.poly([M(s * 0.07, 0.04), M(s * 0.15, 0.19), M(s * 0.06, 0.16)], (220, 60, 60)) for s in (-1, 1)]
    c.poly([M(0.085 * sin(math.pi * min(1, k / 16)) ** 0.75, -0.22 + 0.4 * k / 16) if k < 14 else M(0.055, 0.17) for k in range(17)] + [M(-0.085 * sin(math.pi * min(1, k / 16)) ** 0.75, -0.22 + 0.4 * k / 16) if k < 14 else M(-0.055, 0.17) for k in range(16, -1, -1)], (250, 250, 248))
    c.poly([M(0, -0.22), M(0.062, -0.12), M(-0.062, -0.12)], (220, 60, 60)); c.ball(*M(0, -0.02), 0.043, (60, 80, 120)); c.ball(*M(0, -0.02), 0.03, (140, 214, 244)); c.save('omar')
    c = sky((24, 38, 92), (52, 160, 184)); [star(c, x, y, 0.09, (250, 210, 90), i) for i, (x, y) in enumerate(((0.25, 0.25), (0.72, 0.42), (0.34, 0.74)))]; c.save('omar_sleeve')
    # ZURI: a rainbow between two clouds
    c = sky((110, 70, 190), (176, 120, 224)); [star(c, x, y, 0.024 + 0.012 * (i % 2), (255, 226, 120), i) for i, (x, y) in enumerate(((0.12, 0.12), (0.34, 0.09), (0.66, 0.11), (0.88, 0.15), (0.08, 0.38), (0.93, 0.4), (0.2, 0.93), (0.52, 0.9), (0.82, 0.94)))]
    for k, q in enumerate(((240, 70, 80), (250, 150, 60), (252, 220, 90), (110, 200, 120), (80, 160, 236), (170, 110, 230))): r = 0.4 - 0.043 * k; c.d.pieslice(((0.5 - r) * N, (0.68 - r) * N, (0.5 + r) * N, (0.68 + r) * N), 180, 360, fill=q)
    r = 0.4 - 0.043 * 6; c.d.pieslice(((0.5 - r) * N, (0.68 - r) * N, (0.5 + r) * N, (0.68 + r) * N), 180, 360, fill=(158, 104, 214))
    for x in (0.21, 0.79): [c.ball(x + u, 0.7 + v, q, (252, 250, 255)) for u, v, q in ((-0.1, 0.02, 0.07), (0, -0.03, 0.095), (0.1, 0.02, 0.07), (-0.03, 0.04, 0.07), (0.05, 0.05, 0.065))]; [c.ball(x + s * 0.035, 0.7, 0.011, (70, 50, 90)) for s in (-1, 1)]; c.d.arc(((x - 0.03) * N, 0.695 * N, (x + 0.03) * N, 0.745 * N), 20, 160, fill=(70, 50, 90), width=round(0.009 * N))
    c.save('zuri'); c = C((130, 90, 200))
    for k, q in enumerate(((240, 70, 80), (250, 150, 60), (252, 220, 90), (110, 200, 120), (80, 160, 236))): c.rect(-0.1, 0.34 + 0.085 * k, 1.1, 0.34 + 0.085 * (k + 1), q)
    c.save('zuri_sleeve')
    # FINN: a small dinosaur with big plans
    c = C((252, 212, 84)); G, G2, L = (84, 168, 92), (52, 126, 70), (206, 232, 150)
    for x, y in scatter(18, 0.17, 4): c.poly([(x, y - 0.025), (x + 0.02, y + 0.015), (x - 0.02, y + 0.015)], (246, 180, 60))
    body = [(0.12, 0.8), (0.3, 0.74), (0.36, 0.56), (0.44, 0.44), (0.44, 0.24), (0.54, 0.17), (0.74, 0.18), (0.8, 0.26), (0.79, 0.35), (0.62, 0.39), (0.62, 0.5), (0.66, 0.62), (0.63, 0.76), (0.66, 0.86), (0.52, 0.86), (0.5, 0.79), (0.42, 0.8), (0.42, 0.87), (0.29, 0.87), (0.3, 0.82)]
    for x, y, a in ((0.45, 0.2, -2.2), (0.405, 0.3, -2.7), (0.395, 0.4, -2.8), (0.355, 0.5, -2.6), (0.31, 0.6, -2.5), (0.25, 0.7, -2.0)): c.poly([(x + 0.075 * cos(a), y + 0.075 * sin(a)), (x + 0.055 * cos(a + 1.9), y + 0.055 * sin(a + 1.9)), (x + 0.055 * cos(a - 1.9), y + 0.055 * sin(a - 1.9))], (238, 98, 60))
    c.poly(body, G); [c.ball(x, y, 0.045, G) for x, y in ((0.5, 0.24), (0.75, 0.27), (0.6, 0.72), (0.36, 0.68), (0.47, 0.5))]; c.oval(0.55, 0.64, 0.075, 0.14, L, 0.1); c.line([(0.6, 0.52), (0.69, 0.54), (0.69, 0.58)], G2, 0.03); c.ball(0.61, 0.25, 0.034, 'white'); c.ball(0.62, 0.252, 0.018, (30, 40, 40)); c.line([(0.62, 0.345), (0.76, 0.33)], G2, 0.012); [c.poly([(x, 0.34), (x + 0.03, 0.337), (x + 0.015, 0.37)], 'white') for x in (0.65, 0.7)]; c.save('finn')
    c = C((84, 168, 92)); [c.poly([(i / 5, 0.62), (i / 5 + 0.1, 0.36), (i / 5 + 0.2, 0.62)], (238, 98, 60)) for i in range(5)]; c.rect(0, 0.62, 1, 1, (252, 212, 84)); c.save('finn_sleeve')
    # MEI: a panda having lunch
    c = C((132, 208, 150)); K, W = (44, 44, 54), (252, 252, 248)
    for x in (0.07, 0.93):
        c.line([(x, 0), (x, 1)], (84, 160, 92), 0.05); [c.line([(x - 0.03, y), (x + 0.03, y)], (60, 130, 74), 0.012) for y in (0.2, 0.45, 0.7, 0.95)]; [leaf(c, x, y, 0.12, 0.022, (0.5 if x < 0.5 else 2.6), (70, 150, 84)) for y in (0.22, 0.47, 0.72)]
    for s in (-1, 1): c.ball(0.5 + s * 0.24, 0.25, 0.105, K); c.ball(0.5 + s * 0.24, 0.26, 0.05, (90, 90, 104))
    c.oval(0.5, 0.52, 0.34, 0.31, W)
    for s in (-1, 1): c.oval(0.5 + s * 0.145, 0.49, 0.07, 0.095, K, s * 0.5); c.ball(0.5 + s * 0.135, 0.485, 0.032, 'white'); c.ball(0.5 + s * 0.13, 0.49, 0.021, (20, 20, 30)); c.oval(0.5 + s * 0.235, 0.62, 0.042, 0.026, (250, 160, 170))
    c.oval(0.5, 0.6, 0.038, 0.026, K); [c.d.arc(((0.5 - 0.035 + s * 0.035) * N, 0.61 * N, (0.5 + 0.035 + s * 0.035) * N, 0.68 * N), 10, 170, fill=K, width=round(0.01 * N)) for s in (-1, 1)]; c.line([(0.3, 0.82), (0.7, 0.7)], (84, 160, 92), 0.035); leaf(c, 0.68, 0.7, 0.13, 0.026, -0.9, (70, 150, 84)); [c.ball(x, y, 0.06, K) for x, y in ((0.36, 0.81), (0.58, 0.745))]; c.save('mei')
    c = C((132, 208, 150)); [(c.line([(x, 0), (x, 1)], (84, 160, 92), 0.08), [leaf(c, x, y, 0.2, 0.04, 0.6, (60, 136, 76)) for y in (0.2, 0.6)]) for x in (0.22, 0.72)]; c.save('mei_sleeve')
    # JONAH: tie-dye, made in the bathtub
    y, x = np.mgrid[0:N, 0:N] / N; pal = np.array([(236, 70, 60), (250, 146, 50), (252, 218, 90), (70, 180, 150), (56, 120, 200)], float); rg = np.random.default_rng(5)
    for name, cx, cy, sw in (('jonah', 0.5, 0.52, 9), ('jonah_sleeve', 0.5, 0.4, 7)):
        g = np.asarray(Image.fromarray((rg.random((14, 14)) * 255).astype('uint8')).resize((N, N), Image.BICUBIC)) / 255.0; r = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx); u = ((a / math.tau * 5 + r * sw * 0.5 + 0.5 * (g - 0.5)) % 5); i = u.astype(int) % 5; f = np.clip((u - np.floor(u) - 0.6) / 0.4, 0, 1)[..., None]; col = pal[i] * (1 - f) + pal[(i + 1) % 5] * f
        white = np.clip(np.sin(r * 58 + 3 * a + 4 * g) - 0.55, 0, 1)[..., None] * 1.1; col = col * (1 - white * 0.8) + 255 * white * 0.8; c = C(); c.im = Image.fromarray(np.dstack([col, np.full((N, N), 255)]).clip(0, 255).astype('uint8'), 'RGBA').filter(ImageFilter.GaussianBlur(3)); c.save(name)


if __name__ == '__main__':
    mom(); girl(); finch(); teach(); bear(); gent(); lady(); kids()
    F = sorted(f for f in os.listdir(OUT) if f.endswith('.png')); o = Image.new('RGB', (8 * 250, -(-len(F) // 8) * 250), (150, 150, 160))
    for k, f in enumerate(F): i = Image.open(OUT + f).resize((240, 240)); o.paste(i, (k % 8 * 250 + 5, k // 8 * 250 + 5), i)
    o.save('/tmp/claude-0/s/090513980590/scratchpad/shirts.png'); print(len(F), F)
