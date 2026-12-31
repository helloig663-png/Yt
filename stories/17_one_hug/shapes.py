"""Story 17: sculpted things -> shared/sculpt.json (worn) and shared/sculpt_sets.json (props).   python3 stories/17_one_hug/shapes.py
  bear17   [0 his round belly in a T-shirt (torso)]        muscle17 [0 a tank top over a broad chest (torso)]
  mitten17 [0 knitted mitten, 1 its ribbed white cuff, 2 the white snowflake]   (props; the thumb to +x, the cuff up, 1.0 high)
  drift17  [0..2 three snowdrifts, 6 wide]    snowcap17 [0 a snow cap for posts and heads]"""
import multiprocessing as mp
import sys

import numpy as np

sys.path.insert(0, 'tools')
from sdf_sculpt import V, capsule, ellipsoid, noise, path, piece, save, smax, smin
sq = lambda x, z, a, b, n=5: ((np.abs(x / a) ** n + np.abs(z / b) ** n) ** (1 / n) - 1) * np.minimum(a, b)
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
B = lambda fn, x, y0, y1, z0, z1, res, c, **k: piece(fn, (-x, y0, z0), (x, y1, z1), res, c, **k)
cloth = lambda p, n: 0.95 + 0.08 * noise(p, 2.6, 2) + 0.03 * noise(p, 19, 1)


def belly(p):
    x, y, z = p.T
    b = 0.46 * np.exp(-((y + 0.42) / 0.62) ** 2) * np.sqrt(np.clip(1 - (x / 1.08) ** 2, 0, 1)); o = sq(x, np.where(z < 0, z * 0.58 / (0.58 + b), z), 1.03, 0.6, 7) - 0.012 * np.abs(np.sin(x * 4 + 2 * y)) * sm(-0.4, -1, y)
    d = np.maximum(np.maximum(o, y - 1.075), -1.05 - y); d = np.maximum(d, -np.maximum(sq(x, z, 1.002, 0.53, 9), y - 1.01)); return np.maximum(d, -(np.hypot(x / 0.4, (z + 0.02) / 0.44) - 1) * 0.4 * (y > 0.9) - 9 * (y <= 0.9)) * 0.7


def tank(p):
    """a white ribbed tank top: broad straps, deep neck, a strong chest under it"""
    x, y, z = p.T
    b = 0.13 * np.exp(-((y - 0.42) / 0.32) ** 2) * (np.exp(-((np.abs(x) - 0.42) / 0.34) ** 2)) + 0.06 * np.exp(-((y + 0.5) / 0.5) ** 2) * np.sqrt(np.clip(1 - x * x, 0, 1))
    o = sq(x, np.where(z < 0, z * 0.56 / (0.56 + b), z), 1.022, 0.56, 8) - 0.007 * np.cos(x * 60) * (np.abs(x) < 1)
    d = np.maximum(np.maximum(o, y - 1.055), -1.03 - y); d = np.maximum(d, -np.maximum(sq(x, z, 1.002, 0.52, 9), y - 1.01))
    neck = np.maximum(np.hypot(x / 0.5, (y - 1.05) / 0.56) - 1, z + 0.1) * 0.5; back = np.maximum(np.hypot(x / 0.46, (y - 1.1) / 0.34) - 1, -z - 0.1) * 0.35; arm = (0.34 - np.hypot((np.abs(x) - 1.12) / 1.0, (y - 0.86) / 1.3)) * 0.8
    d = np.maximum(np.maximum(d, -neck), np.maximum(-back, arm)); return d * 0.75


def mitten(p):
    x, y, z = p.T
    d = smin(ellipsoid(p, (0, 0.3, 0), (0.27, 0.32, 0.15)), ellipsoid(p, (0, 0.52, 0), (0.24, 0.26, 0.135)), 0.1)
    d = smin(d, capsule(p, (0.13, 0.44, 0), (0.36, 0.3, 0), 0.115, 0.085), 0.05)
    r = np.sin(y * 78) * np.sin(np.arctan2(x, z) * 15 + np.where((np.floor(y * 78 / np.pi) % 2) > 0, 0.5, -0.5))       # knitting
    return np.maximum(d - 0.007 * r, y - 0.72) * 0.8


cuff = lambda p: np.maximum(np.maximum(sq(p[:, 0], p[:, 2], 0.255, 0.165, 2.2) - 0.018 * np.cos(np.arctan2(p[:, 0], p[:, 2] * 1.4) * 22), np.abs(p[:, 1] - 0.82) - 0.13), -sq(p[:, 0], p[:, 2], 0.2, 0.11, 2.2)) * 0.7


def flake(p):
    x, y, z = p.T; y = y - 0.34; f = -0.158 + 0.35 * (x * x + 0.5 * y * y)
    d = np.min([np.maximum(np.abs(x * np.cos(a) + y * np.sin(a)) - 0.014, np.abs(-x * np.sin(a) + y * np.cos(a)) - 0.13) for a in (0, 1.047, 2.094)] + [np.maximum(np.abs((x * np.cos(a) + y * np.sin(a))) + np.abs(np.abs(-x * np.sin(a) + y * np.cos(a)) - 0.09) - 0.035, 0 * x - 1) for a in (0, 1.047, 2.094)], 0)
    return np.maximum(d, np.abs(z - f) - 0.022)


def drift(seed):
    R = np.random.default_rng(seed); q = [(R.uniform(-2.2, 2.2), R.uniform(-0.4, 0.4), R.uniform(0.9, 1.5), R.uniform(0.55, 1.0)) for _ in range(6)]

    def f(p):
        d = 9.0
        for x, z, r, h in q: d = smin(d, ellipsoid(p, (x, 0, z), (r, h, r * 0.72)), 0.35)
        d = smin(d, ellipsoid(p, (0, 0, 0), (3.0, 0.42, 1.2)), 0.3); return np.maximum(d - 0.03 * noise(p, 2.2, 2), -0.12 - p[:, 1])
    return f


def cap(p):
    d = smin(ellipsoid(p, (0, 0.1, 0), (0.62, 0.34, 0.62)), ellipsoid(p, (0.16, 0.22, -0.08), (0.4, 0.28, 0.4)), 0.14); return np.maximum(d - 0.03 * noise(p, 4, 2), -0.06 - 0.1 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 5) * 0.6 - p[:, 1])


WORN = {'bear17': lambda: [B(belly, 1.2, -1.15, 1.15, -1.25, 0.75, 0.027, [230, 120, 60], tone=cloth)], 'muscle17': lambda: [B(tank, 1.15, -1.12, 1.12, -0.95, 0.72, 0.022, [250, 250, 248], tone=cloth)]}
PROPS = {'mitten17': lambda: [B(mitten, 0.52, -0.06, 0.78, -0.22, 0.22, 0.011, [206, 34, 44]), B(cuff, 0.32, 0.66, 0.98, -0.24, 0.24, 0.011, [250, 248, 244]), B(flake, 0.2, 0.14, 0.54, -0.22, -0.08, 0.008, [250, 250, 250])],
         'drift17': lambda: [B(drift(k), 3.6, -0.13, 1.25, -1.6, 1.6, 0.06, [244, 248, 254]) for k in (1, 2, 3)], 'snowcap17': lambda: [B(cap, 0.75, -0.25, 0.6, -0.75, 0.75, 0.022, [246, 250, 255])]}


def run(n):
    return n, (WORN.get(n) or PROPS[n])()


if __name__ == '__main__':
    with mp.Pool(4) as pool:
        out = dict(pool.map(run, list(WORN) + list(PROPS), chunksize=1))
    save({k: out[k] for k in WORN}); save({k: out[k] for k in PROPS}, 'sculpt_sets.json')
