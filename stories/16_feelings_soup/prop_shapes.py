"""Story 16: sculpted props -> shared/sculpt_sets.json. Run from the repo root: python3 stories/16_feelings_soup/prop_shapes.py [name ...]
  puppy  [0 body, 1 brown patches + ears, 2 nose]   (sits, front -Z, 1.5 high)      roll16  a bread roll      cookie16 [0 dough, 1 chocolate]      tear_drop   one fat tear"""
import multiprocessing as mp
import sys

import numpy as np

sys.path.insert(0, 'tools')
from sdf_sculpt import V, box, capsule, ellipsoid, noise, path, piece, save, smax, smin, turn

want = sys.argv[1:]


def pup(p):
    q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)
    d = smin(ellipsoid(p, (0, 0.46, 0.12), (0.36, 0.44, 0.38)), ellipsoid(p, (0, 0.62, -0.08), (0.29, 0.34, 0.28)), 0.12)
    d = smin(d, ellipsoid(p, (0, 1.08, -0.14), (0.38, 0.35, 0.36)), 0.08)                          # the big head
    d = smin(d, ellipsoid(p, (0, 0.98, -0.44), (0.2, 0.155, 0.17)), 0.07)                         # muzzle
    d = smin(d, capsule(q, (0.17, 0.55, -0.2), (0.19, 0.06, -0.28), 0.105, 0.1), 0.06); d = smin(d, ellipsoid(q, (0.19, 0.07, -0.34), (0.125, 0.085, 0.16)), 0.05)
    d = smin(d, ellipsoid(q, (0.32, 0.22, 0.14), (0.17, 0.23, 0.26)), 0.07); d = smin(d, ellipsoid(q, (0.36, 0.07, -0.08), (0.12, 0.08, 0.2)), 0.05)
    d = smin(d, path(p, [(0, 0.24, 0.46), (0.05, 0.4, 0.68), (0.1, 0.66, 0.76)], [0.085, 0.07, 0.04], 0.04), 0.05)
    return d - 0.006 * noise(p, 14, 2)


def pup_ears(p):
    q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)
    e = smin(ellipsoid(turn(q, (0.42, 1.12, -0.1), rz=-14), (0.42, 1.06, -0.1), (0.1, 0.3, 0.19)), ellipsoid(q, (0.34, 1.3, -0.1), (0.13, 0.11, 0.15)), 0.06)
    patch = np.maximum(pup(p) - 0.012, np.minimum(np.linalg.norm(p - V(0.17, 1.16, -0.44), axis=1) - 0.2, np.linalg.norm(p - V(-0.12, 0.62, 0.45), axis=1) - 0.27))
    return np.minimum(e, patch)


nose = lambda p: np.minimum(ellipsoid(p, (0, 1.05, -0.61), (0.075, 0.055, 0.05)), np.minimum(ellipsoid(p, (-0.15, 1.16, -0.475), (0.055, 0.068, 0.04)), ellipsoid(p, (0.15, 1.16, -0.49), (0.055, 0.068, 0.04))))


def roll(p):
    d = ellipsoid(p, (0, 0.17, 0), (0.32, 0.2, 0.24)) - 0.012 * noise(p, 6, 1)
    for x in (-0.13, 0, 0.13):
        d = smax(d, -capsule(p, (x - 0.05, 0.37, -0.12), (x + 0.05, 0.37, 0.12), 0.035), 0.03)
    return np.maximum(d, 0.01 - p[:, 1])


def cookie(p):
    r, a = np.hypot(p[:, 0], p[:, 2]), np.arctan2(p[:, 0], p[:, 2])
    return smax(np.abs(p[:, 1] - 0.05) - 0.045 - 0.02 * np.cos(np.clip(r / 0.34, 0, 1) * 1.57), r - 0.33 - 0.012 * np.sin(a * 7) - 0.01 * np.sin(a * 3), 0.05) - 0.008 * noise(p, 13, 3)


chips = lambda p: np.min([ellipsoid(p, (r * np.sin(a), 0.105, r * np.cos(a)), (0.05, 0.035, 0.045)) for r, a in ((0.05, 0), (0.2, 0.4), (0.22, 1.7), (0.17, 2.8), (0.23, 3.9), (0.2, 5.2))], 0)
tear = lambda p: smin(ellipsoid(p, (0, 0.2, 0), (0.17, 0.19, 0.17)), path(p, [(0, 0.28, 0), (0, 0.45, 0), (0, 0.6, 0)], [0.12, 0.055, 0.006], 0.05), 0.07)
B = lambda fn, x, y0, y1, z0, z1, res, c, **k: piece(fn, (-x, y0, z0), (x, y1, z1), res, c, **k)
ALL = {'puppy': lambda: [B(pup, 0.65, -0.03, 1.55, -0.75, 0.95, 0.02, [252, 246, 234]), B(pup_ears, 0.65, 0.3, 1.5, -0.7, 0.8, 0.018, [176, 112, 64]), B(nose, 0.3, 0.95, 1.3, -0.72, -0.4, 0.01, [30, 24, 26])],
       'roll16': lambda: [B(roll, 0.38, -0.01, 0.45, -0.3, 0.3, 0.016, [222, 160, 88], tone=lambda p, n: 0.82 + 0.3 * np.clip(p[:, 1] / 0.35, 0, 1))],
       'cookie16': lambda: [B(cookie, 0.4, -0.05, 0.2, -0.4, 0.4, 0.014, [216, 160, 96]), B(chips, 0.34, 0.03, 0.18, -0.34, 0.34, 0.009, [74, 42, 28])],
       'tear_drop': lambda: [B(tear, 0.22, -0.02, 0.64, -0.22, 0.22, 0.012, [150, 210, 246])]}


def run(n):
    return n, ALL[n]()


if __name__ == '__main__':
    with mp.Pool(4) as pool:
        out = dict(pool.map(run, want or list(ALL), chunksize=1))
    save(out, 'sculpt_sets.json')
