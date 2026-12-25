"""The Destruction Sovereign, sculpted for close-ups as big as the sky (the figure of Parts 1-2, same design and proportions: symbol head, spiked halo, a robe of
crystal folds full of stars, open arms with clawed hands). -> shared/sculpt_sets.json 'sov_sky'. Run from the repo root: python3 stories/14_series117_part3/p3_sovereign.py
Pieces (unit = 10 studs of the 60-stud figure, origin = its feet): [0 dark folds, 1 blue folds, 2 pale folds, 3 ember folds, 4 arms, 5 glowing cracks in the arms, 6 symbol, 7 its white-hot core]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from path_marks import symbol
from sdf_sculpt import capsule, facets, noise, path, piece, save, smax, smin

U = 10.0
HEAD_Y, SC = 49.8, 10.5
G = (200, 200, 200)


def robe():
    """long crystal shards from the shoulders to the ground: ridge, valley, ridge ... every facet flat, some catching the light, all of it sinking into darkness at the hem"""
    R = np.random.default_rng(11)
    NA, rows = 46, [0.0, 0.035, 0.09, 0.19, 0.33, 0.5, 0.7, 1.0]
    base = np.interp(rows, [0, 0.035, 0.09, 0.19, 0.33, 0.5, 0.7, 1.0], [2.6, 5.4, 7.2, 7.9, 9.0, 10.8, 13.2, 17.2])
    amp = np.interp(rows, [0, 0.05, 0.2, 1.0], [0.1, 0.45, 0.9, 1.9])
    aj = R.uniform(-0.32, 0.32, NA) * 2 * math.pi / NA
    P = np.zeros((len(rows), NA, 3))
    for i, v in enumerate(rows):
        for k in range(NA):
            a = 2 * math.pi * k / NA + aj[k] + R.uniform(-0.05, 0.05)
            r = base[i] + (1 if k % 2 else -1) * amp[i] * R.uniform(0.6, 1.25) + R.uniform(-0.25, 0.25) * amp[i]
            P[i, k] = (math.cos(a) * r, 41.0 * (1 - v) - 20.5 + (R.uniform(-1.1, 1.1) if 0 < i < len(rows) - 1 else 0), math.sin(a) * r * 0.74)
    out = {0: ([], []), 1: ([], []), 2: ([], []), 3: ([], [])}
    for i in range(len(rows) - 1):
        for k in range(NA):
            a, b, c, d = P[i, k], P[i, (k + 1) % NA], P[i + 1, k], P[i + 1, (k + 1) % NA]
            v = (rows[i] + rows[i + 1]) / 2
            for tri in (((a, b, c), (b, d, c)) if (k + i) % 2 else ((a, b, d), (a, d, c))):
                u = R.random()
                cl = 0 if u < 0.56 else 1 if u < 0.86 else 2 if u < 0.92 else 3
                m = np.mean(tri, 0); t3 = np.array(tri)
                n = np.cross(t3[1] - t3[0], t3[2] - t3[0])
                if n @ np.array([m[0], 0, m[2]]) < 0:
                    t3 = t3[::-1]
                out[cl][0].append(t3 / U); out[cl][1].append(R.uniform(0.62, 1.25) * (1 - 0.78 * v ** 1.6))
    return [facets(*out[q]) for q in range(4)]


ARM = [(4.6, 39.4, 0.2), (7.4, 36.9, 0.0), (9.9, 33.6, -0.4), (12.3, 30.6, -1.4), (15.6, 29.1, -2.8), (19.0, 28.2, -4.0), (22.0, 27.8, -4.8)]
RAD = [1.75, 1.7, 1.45, 1.3, 1.15, 0.95, 0.78]


def arms(kind):
    """bare arms opening outward, palms up, long fingers running out into claws"""
    def f(p):
        q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1) * U
        d = path(q, ARM, RAD, 0.7)
        w = np.array(ARM[-1])
        palm = np.maximum(capsule(q, w, w + (2.0, 0.25, -0.5), 1.0, 1.25), np.abs(q[:, 1] - w[1] - 0.15) - 0.62)
        d = smin(d, palm, 0.5)
        for j, (dz, l, up) in enumerate(((-1.35, 3.0, 0.8), (-0.5, 3.6, 1.0), (0.4, 3.5, 1.0), (1.25, 2.8, 0.8))):                 # four fingers, curling up at the tips
            a = w + (2.4, 0.15, -0.5 + dz)
            b, c, e = a + (l * 0.46, 0.35, dz * 0.25), a + (l * 0.82, up + 0.45, dz * 0.4), a + (l * 0.98, up + 1.6, dz * 0.45)
            d = smin(d, path(q, [a, b, c, e], [0.52, 0.42, 0.33, 0.05], 0.12), 0.25)
        a = w + (0.9, 0.3, -1.5)
        d = smin(d, path(q, [a, a + (0.7, 0.7, -1.0), a + (1.5, 1.5, -1.5), a + (1.8, 2.5, -1.6)], [0.5, 0.42, 0.32, 0.05], 0.12), 0.25)  # the thumb
        n = noise(q, 0.42, 3)
        vein = np.abs(noise(q, 0.33, 8)) - 0.05                                                                                          # where it glows from inside
        if kind == 'glow':
            return np.maximum(d - 0.03, vein * 2.2) / U
        return smax(d - 0.12 * n, -(vein * 2.2 + 0.05), 0.08) / U
    return f


def head(kind):
    L = []
    for k, data, role, w in symbol('destruction'):
        if k == 'dot':
            L.append(('dot', (-data[0] * SC, HEAD_Y - data[1] * SC, 0.0), data[2] * SC + 0.3)); continue
        pts = [(-x * SC, HEAD_Y - y * SC, 0.0) for x, y in (list(data) + ([data[0]] if k == 'fill' else []))]
        if len(pts) > 24:
            pts = pts[::max(1, len(pts) // 24)] + [pts[-1]]
        pts = [q for i, q in enumerate(pts) if i == 0 or math.dist(q, pts[i - 1]) > 1e-3]
        L.append(('line', pts, (0.62 * w if k == 'line' else 0.45)))

    def f(p):
        q = p * U
        d = np.full(len(q), 99.0)
        for e in L:
            if e[0] == 'dot':
                r = e[2] if kind == 'main' else e[2] * 0.86
                d = np.minimum(d, np.sqrt(((q - np.array(e[1]) + (0, 0, 0 if kind == 'main' else 0.35)) ** 2).sum(-1)) - r)
            else:
                o = 0.0 if kind == 'main' else -e[2] * 0.72
                k = 1.0 if kind == 'main' else 0.5
                d = np.minimum(d, path(q, [(x, y, z + o) for x, y, z in e[1]], [e[2] * k] * len(e[1]), 0.1))
        return d / U
    return f


if __name__ == '__main__':
    import multiprocessing as mp
    jobs = [('arms', (-3.05, 2.55, -0.8), (3.05, 4.09, 0.4), 0.026), ('glow', (-3.05, 2.55, -0.8), (3.05, 4.09, 0.4), 0.022)]
    out = robe()
    # the arms are stored 3 units lower and the head 4.98 lower (a sculpted piece must stay within 4 units of its origin)
    for k, lo, hi, res in jobs:
        g = arms('cloth' if k == 'arms' else 'glow')
        out.append(piece(lambda p, g=g: g(p + (0, 3.0, 0)), np.array(lo) - (0, 3.0, 0), np.array(hi) - (0, 3.0, 0), res, G, smallest=20))
    for k in ('main', 'hot'):
        g = head(k)
        out.append(piece(lambda p, g=g: g(p + (0, HEAD_Y / U, 0)), (-1.35, -1.35, -0.16), (1.35, 1.35, 0.16), 0.014, G, smallest=20))
    save({'sov_sky': out}, 'sculpt_sets.json')
