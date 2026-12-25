"""Series 117 Part 3: sculpted pieces for props and places -> shared/sculpt_sets.json (part shape 'Sculpt'). Run from the repo root: python3 stories/14_series117_part3/p3_sculpts.py [name ...]
  hunter_bow = [black twisted wood, horn tips, glowing carved lines]  grip at the origin, string toward +Z, arrows leave toward -Z"""
import sys

import numpy as np

sys.path.insert(0, 'tools')
from sdf_sculpt import V, box, capsule, ellipsoid, noise, norm, path, piece, save, smax, smin, turn

want = sys.argv[1:]
G = (200, 200, 200)


# ---- the hunters' bow
def limb_z(t):
    """t -1..1 from tip to tip: drawn back toward the string, the tips curl forward"""
    a = np.abs(t)
    return 0.92 * a ** 1.9 - (np.maximum(0.0, a - 0.74) / 0.26) ** 2 * 0.62


BT = np.linspace(-1, 1, 41)
BOW = [(0.03 * np.sin(9 * t), 2.75 * t, limb_z(t)) for t in BT]
BR = [0.165 - 0.1 * abs(t) ** 0.8 + 0.035 * np.exp(-(t / 0.12) ** 2) for t in BT]


def bow_wood(p):
    a = p[:, 1] * 4.2
    q = p + 0.035 * np.stack([np.cos(a), 0 * a, np.sin(a)], -1) * np.clip(np.abs(p[:, 1:2]) - 0.5, 0, 1)            # twisted like a root
    d = path(q, BOW, BR, 0.03) - 0.02 * np.sin(np.arctan2(q[:, 0], q[:, 2] - limb_z(np.clip(q[:, 1] / 2.75, -1, 1))) * 3 + q[:, 1] * 9)
    for y, l in ((0.85, 0.3), (1.35, 0.36), (1.85, 0.28), (-0.85, 0.3), (-1.35, 0.36), (-1.85, 0.28)):                  # thorns on its back
        z = limb_z(np.array([y / 2.75]))[0]
        d = smin(d, capsule(p, (0, y, z), (0, y + np.sign(y) * l * 0.8, z - l), 0.075, 0.006), 0.05)
    wrap = np.maximum(path(p, [(0, -0.42, 0.02), (0, 0.42, 0.02)], [0.2, 0.2]) - 0.018 * np.abs(np.sin(p[:, 1] * 26 + p[:, 0] * 5)), np.abs(p[:, 1]) - 0.42)       # leather wound round the grip
    return np.minimum(d, wrap)


def bow_tips(p):
    d = None
    for s in (-1, 1):
        e = path(p, [(0, s * 2.62, limb_z(np.array([0.953]))[0]), (0, s * 2.95, 0.22), (0, s * 3.2, -0.02), (0, s * 3.3, -0.36), (0, s * 3.2, -0.6)], [0.1, 0.095, 0.075, 0.045, 0.008], 0.03)
        d = e if d is None else np.minimum(d, e)
    return d - 0.008 * np.sin(p[:, 1] * 40)


def bow_lines(p):
    """a crack of light down the front of each limb"""
    d = None
    for s in (-1, 1):
        ts = np.linspace(0.2, 0.86, 17)
        L = [(0.035 * np.sin(23 * t), s * 2.75 * t, limb_z(np.array([t]))[0] - (0.165 - 0.1 * t ** 0.8) - 0.004) for t in ts]
        e = path(p, L, [0.03 * (0.4 + 0.6 * np.sin(np.pi * k / 16)) for k in range(17)], 0.005)
        d = e if d is None else np.minimum(d, e)
    return d


# ---- old trees (1 unit = 4 studs: use size [4, 4, 4]); the ground is y 0
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def bark(p, d, seed, amp=0.05):
    """deep ridges running up the wood, twisting a little"""
    a = np.arctan2(p[:, 0] + 0.02 * np.sin(p[:, 1] * 3), p[:, 2])
    w = noise(p, 2.2, seed)
    r = np.abs(np.sin(a * 5.5 + 1.1 * np.sin(p[:, 1] * 1.6 + seed) + 1.3 * w + 0.6 * p[:, 1])) ** 0.7
    return d - amp * (r - 0.5) - 0.012 * noise(p, 9, seed + 2)


def tree(seed, lean=0.12, limbs=(), top=3.98):
    """a gnarled trunk standing on spread roots; limbs = [(height, angle, length, radius, rise)]: broken stubs, or branches big enough to stand on"""
    R = np.random.default_rng(seed)
    trunk = [(0, -0.12, 0)] + [(lean * np.sin(h * 1.1 + seed) * h / 2.5, h, lean * np.cos(h * 0.9 + 2 * seed) * h / 3) for h in (0.5, 1.2, 2.0, 2.8, 3.4, top)]
    rad_ = [0.36, 0.27, 0.235, 0.215, 0.19, 0.165, 0.13]
    at = lambda h: np.array([np.interp(h, [q[1] for q in trunk], [q[j] for q in trunk]) for j in range(3)])
    roots = []
    n = 8
    for k in range(n):
        a = 2 * np.pi * (k + R.uniform(-0.3, 0.3)) / n
        L, r = R.uniform(0.55, 1.0), R.uniform(0.09, 0.14)
        c, s = np.cos(a), np.sin(a)
        roots.append(([(c * 0.12, 0.5, s * 0.12), (c * 0.3, 0.17, s * 0.3), (c * (0.3 + L * 0.5) - s * 0.08, 0.055, s * (0.3 + L * 0.5) + c * 0.08), (c * (0.3 + L), -0.06, s * (0.3 + L))], [r, r * 1.05, r * 0.7, r * 0.25]))
    arms = []
    for h, a, L, r, rise in limbs:
        o, c, s = at(h), np.cos(a), np.sin(a)
        pts, u = [], np.linspace(0, 1, 6)
        for q in u:
            pts.append((o[0] + c * L * q - s * 0.1 * np.sin(q * 5), h + rise * q + 0.09 * np.sin(q * 4 + h), o[2] + s * L * q + c * 0.1 * np.sin(q * 5)))
        arms.append((pts, [r * (1.15 - 0.95 * q ** 1.4) for q in u]))
        if L > 1.2:                                                                                          # twigs on the big ones
            for q0, sd in ((0.55, 1), (0.72, -1), (0.9, 1)):
                b = np.array([np.interp(q0, u, [w[j] for w in pts]) for j in range(3)])
                arms.append(([tuple(b), (b[0] + c * 0.2 - s * 0.25 * sd, b[1] + 0.2, b[2] + s * 0.2 + c * 0.25 * sd), (b[0] + c * 0.32 - s * 0.6 * sd, b[1] + 0.28, b[2] + s * 0.32 + c * 0.6 * sd)], [r * 0.4, r * 0.26, 0.012]))

    def f(p):
        d = path(p, trunk, rad_, 0.1)
        for pts, r in roots:
            d = smin(d, path(p, pts, r, 0.05), 0.12)
        for pts, r in arms:
            lo, hi = np.min(pts, 0) - 0.35, np.max(pts, 0) + 0.35
            m = np.flatnonzero(((p > lo) & (p < hi)).all(1))
            if len(m):
                d[m] = smin(d[m], path(p[m], pts, r, 0.04), 0.09)
        d = bark(p, d, seed)
        return np.maximum(d, -0.06 - p[:, 1]) * 0.8
    return f


# trees with branches a hunter can stand on (seed, lean, limbs)
PERCH = [(5, 0.1, [(2.35, 0.12, 2.6, 0.17, 0.12), (3.0, 3.5, 1.5, 0.11, 0.5), (1.5, 4.6, 0.35, 0.09, 0.12)]), (11, 0.12, [(2.0, 0.0, 2.2, 0.165, 0.2), (2.8, 3.0, 2.0, 0.14, 0.25)])]


def limb_top(i, limb, q):
    """the point on top of a branch of PERCH[i], a share q (0..1) of the way out, in the tree's own units"""
    seed, lean, limbs = PERCH[i]
    h, a, L, r, rise = limbs[limb]
    ox, oz = [float(np.interp(h, [-0.12, 0.5, 1.2, 2.0, 2.8, 3.4, 3.98], [0] + [f(k) for k in (0.5, 1.2, 2.0, 2.8, 3.4, 3.98)])) for f in (lambda k: lean * np.sin(k * 1.1 + seed) * k / 2.5, lambda k: lean * np.cos(k * 0.9 + 2 * seed) * k / 3)]
    c, s = np.cos(a), np.sin(a)
    return (ox + c * L * q - s * 0.1 * np.sin(q * 5), h + rise * q + 0.09 * np.sin(q * 4 + h) + r * (1.15 - 0.95 * q ** 1.4) - 0.02, oz + s * L * q + c * 0.1 * np.sin(q * 5))


def boulder(seed):
    def f(p):
        d = ellipsoid(p, (0, 0.25, 0), (1.0, 0.62, 0.8)) - 0.13 * noise(p, 1.5, seed) - 0.04 * noise(p, 4.5, seed + 1)
        for k in range(5):                                                                                   # chipped planes
            a = np.random.default_rng(seed * 10 + k).normal(size=3); a /= norm(a[None])[0]
            d = smax(d, p @ a - 0.62 - 0.05 * k, 0.06)
        return np.maximum(d, -0.1 - p[:, 1]) * 0.8
    return f


moss_low = lambda v, n: (0.78 + 0.2 * noise(v, 3, 4)) * (0.72 + 0.28 * sm(0.0, 0.9, v[:, 1]))
TBOX = ((-1.75, -0.08, -1.75), (1.75, 4.05, 1.75))
JOBS = {
    'old_tree': lambda: [piece(tree(3, 0.14, [(2.5, 0.8, 0.5, 0.09, 0.3), (3.1, 3.4, 0.7, 0.08, 0.4), (1.7, 5.0, 0.28, 0.08, 0.1)]), *TBOX, 0.062, G, moss_low),
                         piece(tree(8, 0.22, [(2.1, 2.2, 0.45, 0.09, 0.22), (2.9, 5.2, 0.8, 0.09, 0.45)]), *TBOX, 0.062, G, moss_low),
                         piece(tree(14, 0.09, [(3.0, 1.2, 0.6, 0.08, 0.35), (2.2, 4.0, 0.3, 0.085, 0.12), (3.4, 2.9, 0.8, 0.07, 0.4)]), *TBOX, 0.062, G, moss_low)],
    'perch_tree': lambda: [piece(tree(*PERCH[0]), (-1.75, -0.08, -1.75), (3.1, 4.05, 1.75), 0.056, G, moss_low), piece(tree(*PERCH[1]), (-2.6, -0.08, -1.75), (2.9, 4.05, 1.75), 0.056, G, moss_low)],
    'mossy_rock': lambda: [piece(boulder(k), (-1.4, -0.12, -1.2), (1.4, 1.15, 1.2), 0.05, G, moss_low) for k in (2, 7)],
    'hunter_bow': lambda: [piece(bow_wood, (-0.3, -2.95, -0.6), (0.3, 2.95, 1.05), 0.026, G, lambda v, n: 0.9 + 0.16 * noise(v, 5, 2)), piece(bow_tips, (-0.2, -3.45, -0.75), (0.2, 3.45, 1.0), 0.026, G, lambda v, n: 0.95 + 0.06 * np.sin(v[:, 1] * 40)),
                           piece(bow_lines, (-0.12, -2.5, -0.35), (0.12, 2.5, 0.75), 0.016, G, smallest=20)],
}
if __name__ == '__main__':
    out = {}
    for k, f in JOBS.items():
        if not want or k in want:
            print(k); out[k] = f()
    save(out, 'sculpt_sets.json')
