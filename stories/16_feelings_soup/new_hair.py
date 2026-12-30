"""Story 16 "Food Tastes Like the Cook's Feelings" hair -> shared/hair.json. Run from the repo root: python3 stories/16_feelings_soup/new_hair.py [name ...]
  rosa_net        Miss Rosa: a big copper roll and bun under a hairnet, a pencil stuck through it
  cobb_tufts      Mr Cobb: a shiny bald head, two wild white tufts over the ears, three hairs on top
  stone_flattop   Principal Stone: a flat-top you could put a cup on
  briggs_sweat    Coach Briggs: ginger curls bursting out of a striped sweatband
  tyler_curls     Tyler: faded sides, a pile of loose curls falling on his forehead
  pizza_cap       the pizza guy: red and white cap with a pizza slice on it, floppy fringe
  perm_daisy      Grandma: a tight lilac perm with a daisy
  clown_wig       the clown: red puffs at the sides, a tiny green hat with a flower
  mom_braid       Mom: combed back into one thick braid over her shoulder, a mint scrunchie"""
import math
import multiprocessing as mp
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt, polar, save
from sdf_sculpt import V, box, capsule, ellipsoid, noise, path, piece, smax, smin

want = sys.argv[1:]
sin, cos, rad = math.sin, math.cos, math.radians


def line(front, side, back, f=42, sb=70):
    return lambda a: float(np.interp(abs(a), [0, f, sb, 105, 140, 180], [front, front, side, side, back, back]))


def spread(n, y0, y1, turn=2.399963):
    """n directions evenly over a dome, heights y1 (top) .. y0"""
    for i in range(n):
        y = y1 + (y0 - y1) * (i + 0.5) / n; q = math.sqrt(max(0, 1 - y * y)); a = i * turn
        yield i, np.array([q * sin(a), y, -q * cos(a)])


def curl(S, c, d, r, w, seed, turns=1.35):
    """one loose curl lying on the head at c, its axis along d"""
    d = d / np.linalg.norm(d); u = np.cross(d, [0.31, 0.2, 0.9]); u /= np.linalg.norm(u); v = np.cross(d, u)
    pts = [('xyz', *(c + (u * cos(seed + t * 6.283 * turns) + v * sin(seed + t * 6.283 * turns)) * r * (1 - 0.5 * t) + d * (0.05 + 0.1 * t))) for t in np.linspace(0, 1, 9)]
    S.clump(pts, w, w * 0.8, hug=False, root=0.75, tip=0.45, belly=0.4, ridges=2, groove=0.2, out=list(d + np.array([0.011, 0.017, 0.013])))
    S.blob(c + d * 0.045, [r * 2.1] * 3, tone=1.0)                             # no hole in the middle


def rosa():
    S = Sculpt(res=0.024, seed=5, k=0.02)
    S.cap(line(0.43, -0.06, -0.46, f=40, sb=62), th=0.05)
    B = np.array([0, 0.92, 0.2])
    for k in range(17):                                                        # combed up from all round
        a = -168 + 21 * k; side = abs(((a + 180) % 360) - 180); y0 = np.interp(side, [0, 42, 66, 100, 180], [0.44, 0.42, 0.0, -0.06, -0.44])
        S.clump([(a, y0, 0.03), (a, (y0 + 0.62) / 2 + 0.06, 0.1), ('xyz', *(polar(a, 0.74, 0.5) + [0, 0, 0.05])), ('xyz', *(B + polar(a, -0.08, 0.3)))], 0.15, 0.075, hug=False, root=0.75, tip=0.45, belly=0.4, out=[sin(rad(a)), 0.9, -cos(rad(a))])
    for s in (-1, 1):                                                          # the roll over her forehead
        S.clump([('xyz', s * 0.03, 0.72, -0.62), ('xyz', s * 0.3, 0.74, -0.62), ('xyz', s * 0.54, 0.58, -0.46), ('xyz', s * 0.62, 0.36, -0.22)], 0.19, 0.15, hug=False, root=0.8, tip=0.3, belly=0.3, ridges=3, groove=0.18, out=[0, 0.5, -1])
    S.blob(B + [0, 0.1, 0], [1.0, 0.7, 0.96])
    for k in range(9):
        t0 = k * 2 * math.pi / 9; pts = [('xyz', *(B + [0.5 * cos(t0 + t * 0.9) * (1 - 0.45 * t / 2.2), 0.02 + 0.2 * t, 0.48 * sin(t0 + t * 0.9) * (1 - 0.45 * t / 2.2)])) for t in np.linspace(0, 2.2, 7)]
        S.clump(pts, 0.15, 0.09, hug=False, root=0.75, tip=0.3, belly=0.4, ridges=2, groove=0.2, out=[0.05, 1, 0.03])

    def net(p):
        """the hairnet: a thin skin over the bun, only its threads"""
        e = S.field(p)                                                         # it hugs the hair
        a = np.arctan2(p[:, 0], -p[:, 2] + 0.12); h = p[:, 1] * 4.6
        th = np.minimum(np.abs(np.sin(a * 7 + h)), np.abs(np.sin(a * 7 - h))) * 0.09 - 0.012
        return np.maximum(np.maximum(np.abs(e - 0.012) - 0.011, th), 0.5 - p[:, 1])
    band = lambda p: np.hypot(np.hypot(p[:, 0], p[:, 2] * 0.98) - 0.735, p[:, 1] - 0.47 - 0.1 * p[:, 2]) - 0.026
    pen = [piece(lambda p: capsule(p, (-0.72, 1.2, 0.3), (0.62, 1.0, 0.1), 0.045), (-0.8, 0.9, 0.0), (0.7, 1.3, 0.4), 0.016, [246, 190, 60]), piece(lambda p: capsule(p, (0.63, 1.0, 0.1), (0.8, 0.974, 0.074), 0.044, 0.008), (0.55, 0.88, 0.0), (0.86, 1.1, 0.2), 0.012, [236, 206, 170]),
           piece(lambda p: capsule(p, (-0.73, 1.2, 0.3), (-0.8, 1.212, 0.31), 0.052), (-0.9, 1.1, 0.2), (-0.65, 1.3, 0.42), 0.014, [236, 120, 140])]
    return [S.piece('hair'), piece(net, (-0.8, 0.4, -0.8), (0.8, 1.62, 0.9), 0.015, [70, 44, 40], ao=(0.02,)), piece(band, (-0.8, 0.35, -0.8), (0.8, 0.62, 0.8), 0.016, [70, 44, 40])] + pen


def cobb():
    S = Sculpt(res=0.018, seed=7, k=0.02)
    R = np.random.default_rng(3)
    for s in (-1, 1):
        for k in range(6):                                                     # the ring of hair he still has
            a = s * (84 + 18 * k); S.clump([(a, 0.24 - 0.02 * k, 0.02), (a, 0.02, 0.06), (a + s * 4, -0.18 - 0.03 * k, 0.04)], 0.15, 0.06, (0.03, 0.07, 0.04), root=0.75, tip=0.4, belly=0.4)
        for k in range(11):                                                    # tufts blown out sideways
            a, y = s * (84 + 9 * (k % 6)), 0.2 - 0.12 * (k // 4) + 0.03 * R.uniform(-1, 1); L = 0.36 + 0.1 * R.uniform(-1, 1)
            p = polar(a, y, 0.6); d = np.array([s * 0.95, 0.45 - 0.22 * (k // 4) + 0.2 * R.uniform(-1, 1), 0.18 + 0.2 * R.uniform(-1, 1)])
            S.clump([('xyz', *p), ('xyz', *(p + d * L * 0.55)), ('xyz', *(p + d * L + [0, 0.1, 0.02]))], 0.085, 0.055, hug=False, root=0.9, tip=0.1, belly=0.35, sharp=1.6, ridges=2, groove=0.2, out=[0.05, 1, 0.1])
    for k in range(9):                                                         # the fringe round the back
        a = 128 + 13 * k
        S.clump([(a, 0.02, 0.03), (a, -0.16, 0.06), (a + 3, -0.4, 0.05)], 0.11, 0.05, (0.04, 0.07, 0.05), root=0.8, tip=0.3, belly=0.4)
    for x, h, b in ((-0.05, 0.3, 0.12), (0.03, 0.36, -0.05), (0.1, 0.27, -0.15)):
        S.clump([('xyz', x, 0.57, -0.05), ('xyz', x + b * 0.3, 0.62 + h * 0.6, -0.06), ('xyz', x + b, 0.6 + h, 0.02)], 0.018, 0.016, hug=False, root=1, tip=0.4, ridges=0, out=[0.1, 0.05, 1])
    return [S.piece('hair')]


def stone():
    def flat(p):
        x, y, z = p.T
        br = 0.016 * np.sin(x * 46 + 1.2 * np.sin(z * 9)) * np.sin(z * 44 + np.sin(x * 11))
        d = box(p, (0, 0.7, 0.03), (0.6, 0.3, 0.6), 0.08) - 0.4 * br * np.clip((y - 0.8) / 0.2, 0, 1) - 0.2 * br
        d = smax(d, -(y - 0.44 - 0.1 * np.clip(-z - 0.3, -0.3, 0.3)), 0.04)
        return d
    S = Sculpt(res=0.02, seed=2)
    S.cap(lambda a: float(np.interp(abs(a), [0, 46, 56, 70, 92, 98, 130, 180], [0.42, 0.42, 0.26, -0.2, -0.2, 0.0, -0.4, -0.44])), th=0.045)
    for s in (-1, 1):
        for k in range(8):
            a = s * (64 + 14 * k); S.clump([(a, 0.52, 0.05), (a, 0.2, 0.05), (a + s * 2, np.interp(abs(a), [60, 96, 130, 180], [-0.12, 0.02, -0.34, -0.4]), 0.03)], 0.1, 0.035, (0.06, 0.06, 0.03), root=0.8, tip=0.4, belly=0.4)
    return [dict(S.piece('hair')), piece(flat, (-0.72, 0.36, -0.7), (0.72, 1.1, 0.74), 0.018, 'hair', tone=lambda p, n: (0.82 + 0.2 * np.clip((p[:, 1] - 0.6) / 0.4, 0, 1)) * (1 + 0.08 * np.sin(p[:, 0] * 60) * np.sin(p[:, 2] * 57)))]


def briggs():
    S = Sculpt(res=0.024, seed=9)
    S.cap(line(0.44, -0.16, -0.46, f=44, sb=64), th=0.06); S.blob([0, 0.66, 0.06], [1.34, 0.8, 1.34])
    C = np.array([0, 0.42, 0.06])
    for i, d in spread(118, -0.85, 1.0):
        ang = abs(math.degrees(math.atan2(d[0], -d[2])))
        if d[1] < np.interp(ang, [0, 44, 62, 100, 180], [0.42, 0.42, -0.1, -0.75, -0.95]) or -0.02 < d[1] < 0.2:
            continue
        curl(S, C + d * [0.68, 0.66, 0.68], d, 0.13, 0.075, i * 1.7)
    band = lambda y0, w: (lambda p: np.maximum(np.maximum(np.abs(np.hypot(p[:, 0], p[:, 2]) - 0.715) - 0.045, np.abs(p[:, 1] - y0) - w) * 0.9, -9) - 0.012 * (np.abs(np.sin(np.arctan2(p[:, 0], p[:, 2]) * 60))) * 0)
    return [S.piece('hair'), piece(band(0.44, 0.115), (-0.8, 0.3, -0.8), (0.8, 0.58, 0.8), 0.018, [246, 246, 244]), piece(lambda p: np.maximum(np.abs(np.hypot(p[:, 0], p[:, 2]) - 0.735) - 0.036, np.abs(p[:, 1] - 0.44) - 0.04), (-0.82, 0.38, -0.82), (0.82, 0.5, 0.82), 0.016, [40, 90, 190])]


def tyler():
    S = Sculpt(res=0.02, seed=4, k=0.018)
    S.cap(lambda a: float(np.interp(abs(a), [0, 44, 52, 72, 96, 130, 180], [0.42, 0.42, 0.2, -0.1, -0.02, -0.36, -0.42])), th=0.025)
    S.blob([0, 0.62, 0.0], [1.24, 0.56, 1.24])
    C = np.array([0, 0.4, -0.02])
    for i, d in spread(74, 0.1, 1.0):
        curl(S, C + d * [0.62, 0.48, 0.63], d, 0.115, 0.062, i * 2.1, 1.5)
    for k, x in enumerate((-0.42, -0.24, -0.06, 0.13, 0.31, 0.46)):                # the ones that fall in his eyes
        p = np.array([x, 0.56, -0.6 + 0.35 * x * x]); curl(S, p + [0, -0.06 - 0.05 * (k % 2), -0.04], np.array([x * 0.6, -0.1, -1.0]), 0.11, 0.058, k * 1.9, 1.5)
    return [S.piece('hair')]


def pizza():
    S = Sculpt(res=0.022, seed=12)
    S.cap(line(0.4, -0.18, -0.48, f=44, sb=62), th=0.05)
    for k, a in enumerate((-46, -31, -16, -2, 13, 28, 42)):                     # floppy fringe under the visor
        S.clump([(a * 0.8, 0.56, 0.07), (a, 0.42, 0.1), (a + 7, 0.24 + 0.05 * (k % 2), 0.07)], 0.12, 0.05, (0.08, 0.1, 0.06), root=0.7, tip=0.2, belly=0.4)
    for s in (-1, 1):
        for k in range(7):
            a = s * (62 + 18 * k); S.clump([(a, 0.46, 0.05), (a, 0.1, 0.1), (a + s * 5, -0.24 - 0.04 * k, 0.09)], 0.14, 0.06, (0.06, 0.1, 0.08), root=0.7, tip=0.2, belly=0.45)

    def crown(p):
        a = np.arctan2(p[:, 0], p[:, 2]); d = ellipsoid(p, (0, 0.5, 0.05), (0.78, 0.62, 0.8)) + 0.012 * (1 - np.abs(np.sin(a * 3))) ** 8
        return np.maximum(np.maximum(d, 0.48 - p[:, 1]), -ellipsoid(p, (0, 0.46, 0.05), (0.7, 0.5, 0.72)))
    red = lambda p: np.maximum(crown(p), -(p[:, 2] + 0.18))
    white = lambda p: np.maximum(crown(p), p[:, 2] + 0.18)

    def visor(p):
        x, y, z = p.T; r = np.hypot(x / 0.72, (z + 0.42) / 0.78)
        return np.maximum(np.maximum((r - 1) * 0.6, np.abs(y - 0.53 + 0.14 * np.clip(-z - 0.6, 0, 1) + 0.22 * x * x) - 0.03), z + 0.42) * 0.8

    def slice_(p):
        q = p - V(0, 0.88, -0.66); q = np.stack([q[:, 0], q[:, 1] * 0.86 - q[:, 2] * 0.5, q[:, 1] * 0.5 + q[:, 2] * 0.86], -1)
        w = 0.24 * np.clip((q[:, 1] + 0.24) / 0.42, 0, 1.2)
        return np.maximum(np.maximum(np.abs(q[:, 0]) - w, np.abs(q[:, 1] + 0.02) - 0.22), np.abs(q[:, 2] - 0.02) - 0.05) * 0.8
    crust = lambda p: path(p, [(-0.23, 1.0, -0.5), (0, 1.03, -0.53), (0.23, 1.0, -0.5)], [0.05] * 3)
    pep = [{'shape': 'ball', 'size': [0.12, 0.12, 0.05], 'pos': [x, y, z], 'rot': [30, 0, 0], 'c': [190, 44, 36]} for x, y, z in ((-0.08, 0.93, -0.645), (0.09, 0.9, -0.66), (0.0, 0.78, -0.72))]
    b = lambda f, c, lo, hi, r=0.018: piece(f, lo, hi, r, c)
    return [S.piece('hair'), b(white, [250, 248, 240], (-0.85, 0.42, -0.85), (0.85, 1.2, 0.9)), b(red, [214, 44, 40], (-0.85, 0.42, -0.3), (0.85, 1.2, 0.95)), b(visor, [214, 44, 40], (-0.8, 0.2, -1.3), (0.8, 0.65, -0.35), 0.02)]


def perm():
    S = Sculpt(res=0.024, seed=6)
    S.cap(line(0.42, -0.2, -0.5, f=38, sb=60), th=0.07); S.blob([0, 0.5, 0.1], [1.5, 1.05, 1.44]); S.blob([0, 0.0, 0.34], [1.4, 1.0, 0.9])
    C = np.array([0, 0.3, 0.08])
    for i, d in spread(136, -0.8, 1.0):
        ang = abs(math.degrees(math.atan2(d[0], -d[2])))
        if d[1] < np.interp(ang, [0, 38, 58, 74, 180], [0.3, 0.3, -0.05, -0.75, -0.9]):
            continue
        curl(S, C + d * [0.76, 0.66, 0.74], d, 0.105, 0.072, i * 1.3, 1.25)
    P = Sculpt(res=0.014, k=0.012, seed=1); o = np.array([0.56, 0.72, -0.5]); n = np.array([0.55, 0.45, -0.7]); n /= np.linalg.norm(n); u = np.cross([0, 1, 0], n); u /= np.linalg.norm(u); v = np.cross(n, u)
    for k in range(10):
        a = k * 0.6283; e = u * cos(a) + v * sin(a); P.clump([('xyz', *(o + n * 0.05)), ('xyz', *(o + e * 0.12 + n * 0.07)), ('xyz', *(o + e * 0.25 + n * 0.04))], 0.055, 0.02, hug=False, root=0.5, tip=0.6, belly=0.65, ridges=1, groove=0.3, out=list(n))
    return [S.piece('hair'), P.piece([252, 250, 246]), {'shape': 'ball', 'size': [0.15, 0.15, 0.15], 'pos': [round(float(q), 3) for q in o + n * 0.09], 'c': [250, 196, 50]}]


def clown():
    S = Sculpt(res=0.026, seed=8); S.cap(lambda a: float(np.interp(abs(a), [0, 68, 78, 120, 180], [9, 9, -0.2, -0.4, -0.44])), th=0.06)
    for s in (-1, 1):
        c = np.array([s * 0.86, 0.2, 0.06]); S.blob(c, [0.84, 0.95, 0.9])
        for i, d in spread(40, -1, 1):
            if d[0] * s > -0.6:
                curl(S, c + d * [0.44, 0.5, 0.48], d, 0.12, 0.08, i * 1.6, 1.3)
    for k in range(7):
        a = 140 + 13.3 * k; p = polar(a, -0.04, 0.66); curl(S, p, polar(a, 0, 1), 0.17, 0.09, k, 1.3)
    hat = lambda p: smin(np.maximum(ellipsoid(p, (0.1, 0.72, 0), (0.33, 0.42, 0.33)), 0.66 - p[:, 1]), np.maximum(np.hypot(p[:, 0] - 0.1, p[:, 2]) - 0.5, np.abs(p[:, 1] - 0.66 - 0.25 * (np.hypot(p[:, 0] - 0.1, p[:, 2]) - 0.3) ** 2) - 0.035), 0.04)
    band = lambda p: np.maximum(np.abs(np.hypot(p[:, 0] - 0.1, p[:, 2]) - 0.325) - 0.035, np.abs(p[:, 1] - 0.76) - 0.05)
    stem = lambda p: path(p, [(0.38, 0.74, -0.12), (0.46, 1.0, -0.16), (0.42, 1.24, -0.2)], [0.022] * 3)
    F = Sculpt(res=0.016, k=0.012, seed=1); o = np.array([0.42, 1.27, -0.22])
    for k in range(6):
        a = k * 1.0472; e = np.array([cos(a), sin(a), 0]); F.clump([('xyz', *o), ('xyz', *(o + e * 0.1 + [0, 0, -0.03])), ('xyz', *(o + e * 0.2))], 0.075, 0.025, hug=False, root=0.5, tip=0.7, belly=0.65, ridges=1, groove=0.3, out=[0.02, 0.03, -1])
    return [S.piece('hair'), piece(hat, (-0.45, 0.55, -0.55), (0.65, 1.2, 0.55), 0.016, [60, 160, 84]), piece(band, (-0.3, 0.68, -0.4), (0.5, 0.84, 0.4), 0.014, [250, 206, 60]), piece(stem, (0.3, 0.7, -0.3), (0.55, 1.3, -0.05), 0.012, [70, 150, 70]), F.piece([246, 120, 170]), {'shape': 'ball', 'size': [0.13, 0.13, 0.1], 'pos': [0.42, 1.27, -0.27], 'c': [255, 214, 70]}]


def braid():
    S = Sculpt(res=0.022, seed=14)
    S.cap(line(0.43, -0.02, -0.46, f=42, sb=64), th=0.05); S.blob([0, 0.5, 0.04], [1.3, 0.7, 1.3])
    for k in range(13):                                                        # combed over from the parting on her left to the braid on her right
        z = -0.56 + 0.095 * k; S.clump([('xyz', -0.34, 0.74 - 0.06 * abs(k - 5) / 5, z * 0.9), ('xyz', 0.1, 0.86 - 0.05 * abs(k - 5) / 5, z), ('xyz', 0.52, 0.6, z * 0.86 + 0.04), ('xyz', 0.68, 0.1, z * 0.4 + 0.14), ('xyz', 0.64, -0.26, 0.12)], 0.13, 0.06, hug=False, root=0.6, tip=0.35, belly=0.45, out=[0.3, 0.9, 0.05])
    for k in range(9):
        a = -62 - 13 * k; S.clump([(a, 0.6, 0.06), (a, 0.2, 0.08), (a - 26, -0.12, 0.09), (min(a - 70, -170) if a > -100 else a - 60, -0.34, 0.1)], 0.15, 0.06, (0.07, 0.1, 0.1, 0.08), root=0.7, tip=0.3, belly=0.45)
    AX = np.array([[0.62, -0.22, 0.12], [0.7, -0.46, -0.3], [0.66, -0.68, -0.72], [0.62, -1.0, -0.8], [0.6, -1.35, -0.8], [0.58, -1.7, -0.78]])
    ax = lambda t: np.array([np.interp(t, np.linspace(0, 1, 6), AX[:, q]) for q in range(3)])
    for k in range(11):                                                        # three strands, over and under
        t0 = 0.02 + k * 0.083; s = 1 if k % 2 else -1; w = 0.17 * (1 - 0.35 * t0)
        S.clump([('xyz', *(ax(t0) + [s * w, 0.07, -0.02])), ('xyz', *(ax(t0 + 0.05) + [s * w * 0.55, 0, -0.1])), ('xyz', *(ax(t0 + 0.12) + [-s * w * 0.75, -0.04, -0.03]))], 0.115 * (1 - 0.3 * t0), 0.085, hug=False, root=0.55, tip=0.45, belly=0.5, ridges=2, groove=0.2, out=[0, 0.1, -1])
    e = ax(1.0)
    for k in range(5):
        S.clump([('xyz', *e), ('xyz', *(e + [0.05 * (k - 2), -0.16, -0.01])), ('xyz', *(e + [0.07 * (k - 2), -0.32, 0.0]))], 0.06, 0.04, hug=False, root=0.7, tip=0.1, belly=0.4, out=[0, 0.1, -1])
    q = V(*ax(0.985)); scr = lambda p: np.hypot(np.hypot(p[:, 0] - q[0], p[:, 2] - q[2]) - 0.1, p[:, 1] - q[1]) - 0.07 - 0.014 * np.sin(np.arctan2(p[:, 0] - q[0], p[:, 2] - q[2]) * 9)
    return [S.piece('hair'), piece(scr, (q[0] - 0.25, q[1] - 0.12, q[2] - 0.25), (q[0] + 0.25, q[1] + 0.12, q[2] + 0.25), 0.012, [130, 214, 190])]


ALL = {'rosa_net': rosa, 'cobb_tufts': cobb, 'stone_flattop': stone, 'briggs_sweat': briggs, 'tyler_curls': tyler, 'pizza_cap': pizza, 'perm_daisy': perm, 'clown_wig': clown, 'mom_braid': braid}


def run(n):
    return n, ALL[n]()


if __name__ == '__main__':
    with mp.Pool(4) as pool:
        out = dict(pool.map(run, want or list(ALL), chunksize=1))
    save(out)
