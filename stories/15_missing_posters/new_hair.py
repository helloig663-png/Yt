"""Story 15 "Missing Posters" hair -> shared/hair.json. Run from the repo root: python3 stories/15_missing_posters/new_hair.py [name ...]
  sheriff_wave   Sheriff Barlow: a perfect combed wave with silver temples and long sideburns (he never puts his hat on)
  goldie_wild    Goldie after two years in hiding: a huge mop of golden ringlets, a strip of purple tape
  goldie_bunches Goldie two years ago: centre parting, two curly bunches with yellow ribbons
  messy_bun      Mom: a bun she made without looking, loose strands, one grey streak
  shower_cap     a frilly shower cap      towel_turban   a twisted bath towel"""
import math
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt, polar, save
from sdf_sculpt import ellipsoid, noise, path, piece, smin

want = sys.argv[1:]
sin, cos, rad = math.sin, math.cos, math.radians
PURPLE = [138, 74, 206]


def line(front, side, back, f=42, sb=70):
    """hairline height by angle: forehead | temple | nape"""
    return lambda a: float(np.interp(abs(a), [0, f, sb, 105, 140, 180], [front, front, side, side, back, back]))


def sheriff():
    S = Sculpt(seed=2, k=0.02)
    S.cap(lambda a: float(np.interp(abs(a), [0, 40, 54, 66, 84, 96, 130, 180], [0.44, 0.44, 0.34, -0.24, -0.24, 0.06, -0.4, -0.44])), th=0.055)
    S.blob([0.02, 0.62, 0.02], [1.3, 0.74, 1.3])
    S.blob([0.04, 0.72, -0.1], [1.12, 0.62, 1.0])
    for k in range(9):                                                         # combed straight back from the forehead, high in front, not a hair out of place
        x = -0.26 + 0.1 * k
        lift = 0.17 * (1 - ((k - 3.6) / 5.4) ** 2)
        S.clump([('xyz', x * 0.96, 0.47, -0.55), ('xyz', x * 1.02 + 0.02, 0.76 + lift * 0.7, -0.66), ('xyz', x * 1.08 + 0.05, 0.82 + lift, -0.36), ('xyz', x * 1.1 + 0.05, 0.78 + lift * 0.7, 0.08), ('xyz', x * 1.0 + 0.02, 0.6, 0.46), ('xyz', x * 0.86, 0.26, 0.64)],
                0.095, 0.085, hug=False, root=0.75, tip=0.5, belly=0.4, ridges=2, groove=0.2, out=[x * 0.5, 0.9, 0.12])
    for s, n0 in ((1, 5), (-1, 5)):                                            # the sides, combed back above the ears; on his left the parting
        for k in range(n0):
            S.clump([(s * (38 + 5 * k), 0.5 - 0.055 * k, 0.03), (s * (66 + 6 * k), 0.52 - 0.075 * k), (s * (100 + 5 * k), 0.42 - 0.085 * k), (s * (136 + 4 * k), 0.24 - 0.08 * k)], 0.09, 0.05, (0.05, 0.09, 0.09, 0.06), root=0.7, tip=0.25, belly=0.45)
    for k in range(9):                                                         # the back of his head
        a = 112 + 17 * k
        S.clump([(a, 0.6, 0.05), (a, 0.24), (a + (4 if a < 180 else -4), -0.12), (a, -0.4)], 0.13, 0.055, (0.07, 0.09, 0.07, 0.04), root=0.7, tip=0.2, belly=0.4)
    W = Sculpt(seed=6, k=0.018)                                                # silver temples and sideburns
    for s in (-1, 1):
        for k in range(4):
            W.clump([(s * (62 + 7 * k), 0.24 - 0.03 * k), (s * (76 + 9 * k), 0.14 - 0.03 * k), (s * (98 + 9 * k), 0.06 - 0.03 * k), (s * (120 + 8 * k), 0.05 - 0.05 * k)], 0.075, 0.04, (0.06, 0.09, 0.09, 0.06), root=0.6, tip=0.15, belly=0.4)
        for k in range(3):
            W.clump([(s * (63 + 7 * k), 0.12), (s * (63 + 7 * k), -0.12), (s * (61 + 8 * k), -0.3 - 0.02 * k)], 0.07, 0.045, (0.06, 0.085, 0.05), root=0.7, tip=0.3, belly=0.5)
    return [S.piece('hair'), W.piece('hair2')]


def ringlet(S, p, d, L, r, turns, w, seed, drop=0.6):
    """a corkscrew curl leaving the scalp at p along d and falling: thick, close turns that touch each other, thinner to the end"""
    d = d / np.linalg.norm(d)
    n, pts = max(8, int(turns * 7)), []
    for i in range(n + 1):
        t = i / n
        ax = p + d * L * (t - 0.35 * t * t) + np.array([0, -1, 0]) * drop * L * t * t
        f = d * (1 - 0.7 * t) + np.array([0, -1, 0]) * drop * 2 * t; f /= np.linalg.norm(f)
        u = np.cross(f, [0.31, 0.2, 0.9]); u /= np.linalg.norm(u); v = np.cross(f, u)
        a = seed + 2 * math.pi * turns * t
        pts.append(('xyz', *(ax + (u * cos(a) + v * sin(a)) * r * (1 - 0.45 * t))))
    S.clump(pts, w, w * 0.62, hug=False, root=0.95, tip=0.3, belly=0.4, ridges=2, groove=0.26, out=list(d + np.array([0.011, 0.017, 0.013])))


def goldie_wild():
    S = Sculpt(res=0.026, seed=8, k=0.022)
    S.cap(line(0.42, -0.1, -0.5, f=38, sb=60), th=0.07)
    S.blob([0, 0.62, 0.12], [1.5, 0.95, 1.4])
    S.blob([0, 0.02, 0.36], [1.56, 1.5, 1.0])
    R = np.random.default_rng(4)
    C, Rr, n = np.array([0, 0.34, 0.08]), np.array([0.72, 0.62, 0.7]), 118
    for i in range(n):
        y = 1 - 1.72 * (i + 0.5) / n
        q, a = math.sqrt(max(0, 1 - y * y)), i * 2.399963 + 0.3
        d = np.array([q * sin(a), y, -q * cos(a)])
        ang = abs(math.degrees(math.atan2(d[0], -d[2])))
        if y < np.interp(ang, [0, 34, 52, 70, 180], [0.42, 0.42, 0.1, -0.7, -0.9]):               # her face stays clear
            continue
        L = 0.5 + 0.08 * R.uniform(-1, 1) + 0.1 * (y < 0.1)
        out = d + np.array([0, 0.1, 0]) + R.uniform(-0.16, 0.16, 3)
        if ang < 60:
            out[2] *= 0.7
        ringlet(S, C + d * Rr, out, L, 0.1 + 0.018 * R.uniform(-1, 1), 2.4 + 0.4 * R.uniform(-1, 1), 0.1, i * 1.9, drop=0.7 if y > 0.2 else 1.25)
    for s, x in ((-1, 0.24), (1, 0.36)):                                         # two curls that always fall into her face
        ringlet(S, np.array([s * x, 0.6, -0.56]), np.array([s * 0.6, -0.1, -0.5]), 0.42, 0.07, 1.9, 0.07, 1.0 + s, drop=1.5)
    P = Sculpt(res=0.018, k=0.02, seed=3)                                        # a strip of purple tape holding one bunch back
    P.clump([('xyz', *polar(a, 0.6 + 0.04 * sin(a / 20), r)) for a, r in ((54, 0.95), (62, 1.0), (68, 1.04), (78, 1.03), (88, 1.0), (98, 0.92))], 0.1, 0.02, hug=False, root=1, tip=1, ridges=0, out=[0.8, 0.5, -0.3])
    return [dict(S.piece('hair'), noShadow=True), P.piece([104, 44, 176])]


def bow(W, o, size=1.0, out=(0, 0, -1)):
    o, n = np.array(o, float), np.array(out, float); n /= np.linalg.norm(n)
    x = np.cross([0, 1, 0], n); x /= np.linalg.norm(x); y = np.cross(n, x)
    q = lambda a, b, c=0.0: ('xyz', *(o + (x * a + y * b + n * c) * size))
    for t in (-1, 1):
        W.clump([q(0, 0), q(t * 0.15, 0.08, 0.05), q(t * 0.32, 0.09, 0.0)], 0.14 * size, 0.055 * size, hug=False, root=0.3, tip=0.55, belly=0.75, ridges=1, groove=0.35, out=list(n))
        W.clump([q(0, 0), q(t * 0.09, -0.16, 0.02), q(t * 0.16, -0.34, 0.0)], 0.075 * size, 0.03 * size, hug=False, root=0.5, tip=0.6, belly=0.8, ridges=1, groove=0.3, out=list(n))
    W.blob(o + n * 0.03 * size, [0.16 * size] * 3)


def goldie_bunches():
    S = Sculpt(res=0.024, seed=4)
    S.cap(line(0.44, -0.06, -0.46, f=40, sb=62), th=0.05)
    S.blob([0, 0.56, 0.02], [1.3, 0.62, 1.3])
    S.blob([0, 0.2, 0.2], [1.32, 1.1, 1.0])
    for s in (-1, 1):
        for k in range(8):                                                     # combed from the parting to each bunch
            z = -0.5 + 0.15 * k
            S.clump([('xyz', s * 0.03, 0.85 - 0.028 * (k - 3.6) ** 2, z), ('xyz', s * 0.36, 0.78 - 0.02 * (k - 3.6) ** 2, z * 0.98), ('xyz', s * 0.62, 0.42, z * 0.7 + 0.03), ('xyz', s * 0.72, 0.2, 0.06)], 0.13, 0.055, hug=False, root=0.6, tip=0.3, belly=0.5, out=[s * 0.6, 0.8, 0.02])
        S.blob([s * 0.95, 0.06, 0.08], [0.5, 0.6, 0.5])
        for k in range(15):
            a = k * 2.4; e = np.array([s * (0.55 + 0.4 * cos(a)), 0.25 * sin(a * 1.3), 0.6 * sin(a)])
            ringlet(S, np.array([s * 0.9, 0.2, 0.08]) + e * 0.1, e, 0.5, 0.085, 2.2, 0.09, a, drop=1.6)
    W = Sculpt(res=0.018, k=0.02)
    for s in (-1, 1):
        bow(W, [s * 0.82, 0.42, -0.2], 1.0, out=(s * 0.45, 0.3, -0.85))
    return [dict(S.piece('hair'), noShadow=True), W.piece([250, 206, 60])]


def messy_bun():
    S = Sculpt(res=0.023, seed=11)
    S.cap(line(0.42, -0.02, -0.46, f=40, sb=62), th=0.06)
    B = np.array([0.08, 0.98, 0.3])
    for k in range(17):                                                        # pulled up towards the bun from all round
        a = -168 + 21 * k
        side = abs(((a + 180) % 360) - 180)
        y0 = np.interp(side, [0, 42, 66, 100, 180], [0.45, 0.42, 0.06, -0.02, -0.44])
        S.clump([(a, y0, 0.03), (a, (y0 + 0.62) / 2 + 0.05, 0.09), ('xyz', *(polar(a, 0.72, 0.46) * [1, 1, 1] + [0, 0.02, 0.06])), ('xyz', *(B + polar(a, -0.16, 0.2)))], 0.15, 0.07, hug=False, root=0.7, tip=0.4, belly=0.4, out=[sin(rad(a)), 0.9, -cos(rad(a))])
    S.blob(B + [0, 0.06, 0], [0.62, 0.5, 0.6])
    for k in range(13):                                                        # the bun: loops of hair wound over each other
        t0, tilt = k * 1.7, 0.7 * sin(k * 2.1)
        pts = [('xyz', *(B + [0.33 * cos(t0 + t) * cos(tilt), 0.08 + 0.2 * sin(t0 + t) * sin(tilt * 2.2) + 0.05 * sin(k * 3.0), 0.33 * sin(t0 + t)])) for t in np.linspace(0, 2.7, 7)]
        S.clump(pts, 0.095, 0.075, hug=False, root=0.6, tip=0.2, belly=0.5, ridges=2, groove=0.18, out=[0.05, 1, 0.03])
    for a, y1, c in ((-52, -0.42, 9), (50, -0.3, -12), (-70, -0.2, 5), (74, -0.5, -6), (150, -0.72, 8), (-160, -0.66, -7), (178, -0.6, 4)):      # strands that got away
        S.clump([(a * 0.86, 0.46, 0.05), (a, 0.14, 0.12), (a + c, (y1 + 0.1) * 0.5, 0.15), ('xyz', *polar(a + c * 0.4, y1, 0.76))], 0.055, 0.035, hug=False, root=0.6, tip=0.05, belly=0.35, ridges=1, out=[sin(rad(a)), 0.03, -cos(rad(a))])
    G = Sculpt(res=0.02, seed=1)                                                 # the grey streak
    G.clump([(-20, 0.44, 0.06), (-24, 0.6, 0.11), ('xyz', -0.2, 0.84, -0.18), ('xyz', -0.08, 0.98, 0.04)], 0.085, 0.045, hug=False, root=0.7, tip=0.3, belly=0.4, out=[-0.3, 0.9, -0.5])
    return [S.piece('hair'), G.piece([206, 202, 200])]


def shower_cap():
    def puff(p):
        a = np.arctan2(p[:, 0], -p[:, 2])
        d = ellipsoid(p, (0, 0.72, 0.06), (0.9, 0.66, 0.9)) - 0.02 * np.abs(np.sin(a * 13 + noise(p, 1.5))) * np.clip(1.15 - p[:, 1], 0, 1) + 0.03 * noise(p, 2.2, 3)
        return np.maximum(d, 0.34 - p[:, 1])

    def frill(p):
        a, r = np.arctan2(p[:, 0], -p[:, 2]), np.hypot(p[:, 0], p[:, 2])
        return (np.hypot((r - 0.8 - 0.05 * np.sin(a * 22)) / 1.5, p[:, 1] - 0.36 - 0.04 * np.cos(a * 22)) - 0.045) * 0.7
    dots = [{'shape': 'ball', 'size': [0.2, 0.2, 0.07], 'pos': [round(0.9 * cos(e) * sin(a) * 0.985, 3), round(0.72 + 0.66 * sin(e) * 0.985, 3), round(0.06 - 0.9 * cos(e) * cos(a) * 0.985, 3)], 'rot': [round(math.degrees(e), 1), round(-math.degrees(a), 1), 0], 'c': [255, 214, 70], 'plain': True}
            for e, n, o in ((0.12, 9, 0.0), (0.62, 7, 0.4), (1.1, 4, 0.2)) for a in [o + 2 * math.pi * k / n for k in range(n)]]
    return [piece(puff, (-1.1, 0.2, -1.1), (1.1, 1.6, 1.2), 0.03, [120, 206, 226]), piece(frill, (-1.05, 0.2, -1.05), (1.05, 0.55, 1.05), 0.022, [240, 250, 252])] + dots


def towel_turban():
    def wrap(p):
        d = ellipsoid(p, (0, 0.52, 0.06), (0.74, 0.5, 0.76)) + 0.025 * noise(p, 2.4, 1)
        for k in range(5):
            y, t = 0.3 + 0.13 * k, 0.5 * (1 if k % 2 else -1)
            d = smin(d, path(p, [(np.sin(a) * (0.74 - 0.05 * k), y + 0.08 * np.sin(a + t), 0.05 + np.cos(a) * (0.74 - 0.05 * k)) for a in np.linspace(0, 2 * np.pi, 17)], [0.085] * 17, 0.03), 0.035)
        twist = path(p, [(0, 0.5, -0.62), (0.05, 0.96, -0.52), (-0.02, 1.3, -0.16), (0.03, 1.32, 0.26), (0, 0.98, 0.62)], [0.2, 0.25, 0.22, 0.17, 0.08], 0.08)
        a = np.arctan2(p[:, 0], p[:, 1] - 0.6)
        d = smin(d, twist - 0.03 * np.sin(a * 3 + p[:, 2] * 9), 0.05)
        return np.maximum(d, 0.2 - p[:, 1]) + 0.004 * np.sin(p[:, 0] * 70) * np.sin(p[:, 1] * 70)
    return [piece(wrap, (-1.0, 0.1, -1.05), (1.0, 1.7, 1.05), 0.026, [250, 148, 160])]


ALL = {'sheriff_wave': sheriff, 'goldie_wild': goldie_wild, 'goldie_bunches': goldie_bunches, 'messy_bun': messy_bun, 'shower_cap': shower_cap, 'towel_turban': towel_turban}
if __name__ == '__main__':
    out = {}
    for n in want or ALL:
        print(n); out[n] = ALL[n]()
    save(out)
