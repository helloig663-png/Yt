"""Sculpted standing stones for the seven Paths of long ago -> shared/sculpt_sets.json. Run from the repo root: python3 stories/14_series117_part3/p3_stones.py [name ...]   (front -Z, foot at y 0)
  path_stone   3 rough monoliths, about 1.5 wide, 3.5 tall (use size 2): a round polished field for the sign at (0, 2.35, -0.42), r 0.62
  stone7       the seventh: taller (4.0), cut like a hood coming to a point, a field for the eye at (0, 2.55, -0.44), r 0.72
  stone7_dead  the same with the eye hacked out and a crack right through
  stone7_low / stone7_top   the two halves after it broke (top: origin = its middle)
  stone_table  a long low stone table, 3.6 x 1 x 1.2 (top y 1.0)
  sov_beam_    -"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from sdf_sculpt import V, box, capsule, ellipsoid, noise, norm, path, piece, save, smax, smin

want = sys.argv[1:]
G = (200, 200, 200)
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def chips(p, d, seed, n=16, lo=0.0, hi=3.5, w=0.8, dep=0.62):
    """planes split off all round, like stone cut with a hammer"""
    R = np.random.default_rng(seed)
    for k in range(n):
        a = R.uniform(0, 6.283); y = R.uniform(lo, hi); nrm = V(np.sin(a), R.uniform(-0.35, 0.45), np.cos(a)); nrm /= norm(nrm[None])[0]
        o = V(np.sin(a) * w * R.uniform(0.86, 1.0), y, np.cos(a) * dep * R.uniform(0.86, 1.0))
        far = np.sqrt((((p - o) / V(1.0, 0.85, 1.0)) ** 2).sum(-1))
        d = np.where(far < 0.95, smax(d, (p - o) @ nrm, 0.03), d)
    return d


def ring(p, y, r, z=-0.45, w=0.045, dep=0.05):
    q = np.hypot(p[:, 0], p[:, 1] - y)
    return np.maximum(np.abs(q - r) - w, np.abs(p[:, 2] - z) - dep)


def monolith(seed, H=3.5, lean=0.0):
    def f(p):
        x, y, z = p.T
        t = np.clip(y / H, 0, 1)
        w = 0.80 - 0.10 * t - 0.42 * np.clip((t - 0.86) / 0.14, 0, 1) ** 2 + 0.03 * np.sin(y * 2.1 + seed)
        dz = 0.50 - 0.09 * t - 0.2 * np.clip((t - 0.9) / 0.1, 0, 1) ** 2
        xx = x - lean * y - 0.05 * np.sin(y * 1.3 + seed)
        d = np.maximum(np.maximum(np.abs(xx) - w, np.abs(z) - dz), y - H - 0.12 * np.sin(x * 3 + seed))
        q = np.stack([np.maximum(np.abs(xx) - w + 0.12, 0), np.maximum(np.abs(z) - dz + 0.12, 0)], -1)
        d = np.maximum(d, np.sqrt((q ** 2).sum(-1)) - 0.12)
        d = chips(p, d, seed, 18, 0.0, H, 0.84, 0.52)
        d = d - 0.03 * noise(p, 2.4, seed) - 0.012 * noise(p, 8, seed + 1)
        r = np.hypot(x, y - 2.35)
        d = smax(d, -np.maximum(r - 0.66, z + 0.415), 0.02)                                   # the polished field, sunk a little
        d = np.minimum(d, np.maximum(ring(p, 2.35, 0.70, -0.44, 0.05, 0.05), -9))
        for k in range(3):                                                                    # three worn lines of writing under it
            yy = 1.38 - 0.24 * k
            g = np.maximum(np.abs(y - yy - 0.03 * np.sin(x * 17 + k)) - 0.022, np.maximum(np.abs(x) - 0.5 + 0.09 * k, np.abs(z + 0.46) - 0.07)); g = np.maximum(g, -(np.abs(np.sin(x * (13 + 2 * k) + k)) - 0.34))
            d = smax(d, -g, 0.008)
        return np.maximum(d, -0.12 - y) * 0.85
    return f


def hood(dead=False, part=None):
    H = 4.0
    crack = lambda p: p[:, 1] - 1.92 - 0.42 * p[:, 0] - 0.10 * np.sin(p[:, 0] * 7 + 1) - 0.06 * np.sin(p[:, 0] * 17 + p[:, 2] * 5)

    def f(p):
        if part == 'top':
            p = p + V(0, 2.95, 0)
        x, y, z = p.T
        t = np.clip(y / H, 0, 1)
        w = np.interp(t, [0, 0.12, 0.45, 0.68, 0.84, 0.94, 1.0], [0.98, 0.94, 1.0, 0.93, 0.62, 0.30, 0.03])
        dz = 0.54 - 0.08 * t - 0.16 * np.clip((t - 0.8) / 0.2, 0, 1)
        d = np.maximum((np.abs(x) - w) * 0.85, np.abs(z) - dz)
        q = np.stack([np.maximum(np.abs(x) - w + 0.12, 0), np.maximum(np.abs(z) - dz + 0.12, 0)], -1)
        d = np.maximum(d, np.sqrt((q ** 2).sum(-1)) * 0.9 - 0.12)
        d = chips(p, d, 71, 12, 0.0, 1.25, 1.03, 0.56)                                       # hammered foot; the hood above it is whole
        d = d - 0.026 * noise(p, 2.2, 7) - 0.010 * noise(p, 8, 9)
        for s in (-0.07, 0.05):                                                                # the folds of a hood round the field
            r = np.hypot(x / (0.86 + s), (y - 2.5) / (1.02 + s)); arch = np.where(y > 2.5, r + 0.12 * np.abs(x) * 0, np.hypot(x / (0.86 + s), (y - 2.5) / (0.9 + s)))
            d = smin(d, np.maximum(np.abs(arch - 1) * 0.8 - 0.036, np.abs(z + 0.46) - 0.11), 0.03)
        r = np.hypot(x, y - 2.55)
        d = smax(d, -np.maximum(r - 0.74, z + 0.43), 0.02)
        if dead or part:
            g = np.maximum(r - 0.62 - 0.1 * noise(p, 5, 4), z + 0.33 + 0.10 * noise(p, 6, 8))                            # hacked out
            d = smax(d, -g, 0.03)
            for a, l in ((0.5, 0.75), (2.4, 0.7), (4.0, 0.9), (5.3, 0.62)):                                               # cuts of the chisel
                e = path(p, [(0, 2.55, -0.42), (np.cos(a) * l, 2.55 + np.sin(a) * l, -0.5)], [0.05, 0.03]); d = smax(d, -e, 0.015)
        if dead and not part:
            d = smax(d, -(np.abs(crack(p)) - 0.022 - 0.02 * np.clip(noise(p, 3, 2), 0, 1)), 0.012)
        if part == 'low':
            d = smax(d, crack(p), 0.02)
        if part == 'top':
            d = smax(d, -crack(p), 0.02); return np.maximum(d, -0.12 - y) * 0.85
        return np.maximum(d, -0.12 - y) * 0.85
    return f


def table(p):
    x, y, z = p.T
    d = box(p, (0, 0.86, 0), (1.8, 0.14, 0.62), 0.05)
    for s in (-1, 1):
        d = smin(d, box(p, (s * 1.2, 0.36, 0), (0.24, 0.42, 0.46), 0.06), 0.05)
    d = chips(p, d, 5, 10, 0.7, 1.0, 1.75, 0.62)
    return np.maximum(d - 0.022 * noise(p, 2.6, 3) - 0.008 * noise(p, 9, 1), -0.08 - y) * 0.9


moss = lambda v, n: (0.8 + 0.16 * noise(v, 2.6, 4)) * (0.72 + 0.28 * sm(0.0, 1.1, v[:, 1])) * (0.94 + 0.1 * np.clip(n[:, 1], 0, 1))
JOBS = {
    'path_stone': lambda: [piece(monolith(k, 3.5, l), (-1.15, -0.1, -0.8), (1.15, 3.8, 0.8), 0.03, G, moss) for k, l in ((3, 0.02), (8, -0.025), (15, 0.012))],
    'stone7': lambda: [piece(hood(), (-1.25, -0.1, -0.8), (1.25, 4.06, 0.8), 0.028, G, moss)],
    'stone7_dead': lambda: [piece(hood(True), (-1.25, -0.1, -0.8), (1.25, 4.06, 0.8), 0.028, G, moss)],
    'stone7_low': lambda: [piece(hood(True, 'low'), (-1.25, -0.1, -0.8), (1.25, 2.6, 0.8), 0.03, G, moss)],
    'stone7_top': lambda: [piece(hood(True, 'top'), (-1.25, -1.6, -0.8), (1.25, 1.15, 0.8), 0.03, G, lambda v, n: 0.92 + 0.12 * noise(v, 2.6, 4))],
    'stone_table': lambda: [piece(table, (-2.0, -0.06, -0.8), (2.0, 1.12, 0.8), 0.028, G, moss)],
}
if __name__ == '__main__':
    out = {}
    for k, f in JOBS.items():
        if not want or k in want:
            print(k); out[k] = f()
    save(out, 'sculpt_sets.json')
