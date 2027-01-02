"""Story 18: sculpted things -> shared/sculpt_sets.json.   python3 stories/18_kind_flowers/shapes.py
  sack18 [0 tied shut, 1 open with a rolled rim (hollow), 2 slung over a shoulder (hangs from its neck at the origin)]      cat18 [0 sitting, 1 eating (head down), 2 curled up asleep]  (bodies; faces are parts in kind_props.py)"""
import multiprocessing as mp, sys
import numpy as np
sys.path.insert(0, 'tools')
from sdf_sculpt import V, capsule, ellipsoid, noise, path, piece, save, smax, smin  # noqa: E402
B = lambda fn, x, y0, y1, z0, z1, res, c, **k: piece(fn, (-x, y0, z0), (x, y1, z1), res, c, **k)
cloth = lambda p, n: 0.9 + 0.1 * noise(p, 2.4, 2) + 0.06 * noise(p, 9, 1)
fold = lambda p, y, k: (0.05 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 9 + 1.2 * y) + 0.03 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 17 + 3)) * k


def shut(p):
    x, y, z = p.T; body = ellipsoid(p, (0, 1.02, 0), (1.14, 1.12, 1.0)); body = smin(body, ellipsoid(p, (0.34, 0.62, -0.28), (0.82, 0.66, 0.78)), 0.4); body = smin(body, ellipsoid(p, (-0.4, 0.6, 0.22), (0.78, 0.64, 0.74)), 0.4)
    r = np.hypot(x, z); neck = np.maximum(r - (0.26 + 0.34 * np.clip((y - 2.34) / 0.5, 0, 1) ** 1.2 + 0.3 * np.clip((2.2 - y) / 0.5, 0, 1) ** 1.5), np.abs(y - 2.3) - 0.56); d = smin(body, neck, 0.22) + fold(p, y, 0.25 + np.clip((y - 1.2) / 1.0, 0, 1.4)); d = d - 0.07 * noise(p, 1.3, 2)
    return np.maximum(np.maximum(d, -y), -(np.maximum(r - 0.3 - 0.2 * (y - 2.6), 2.62 - y)))


def opened(p):
    x, y, z = p.T; r = np.hypot(x * 0.95, z); R = 1.02 + 0.16 * np.sin(np.clip(y / 2.0, 0, 1) * np.pi * 0.8) - 0.1 * np.clip(y - 1.3, 0, 1); R = R + fold(p, y, 0.8 * np.clip(y / 1.8, 0, 1)) + 0.05 * noise(p, 1.4, 2)
    out = np.maximum(r - R, np.maximum(y - 1.96, -y)); hole = np.maximum(r - R + 0.1, 0.5 - y); wall = np.maximum(out, -hole); a = np.arctan2(x, z); rim = np.hypot(r - R + 0.03, y - 1.9 - 0.07 * np.sin(a * 3 + 1)) - 0.14; return smin(wall, rim, 0.06) * 0.9


def slung(p):
    x, y, z = p.T; q = p - V(0, -1.9, 0.1); d = ellipsoid(q, (0, 0, 0), (1.02, 1.12, 0.86)); d = smin(d, ellipsoid(q, (0.2, -0.45, 0.1), (0.84, 0.72, 0.8)), 0.4); r = np.hypot(x, z); neck = np.maximum(r - (0.2 + 0.34 * np.clip((-y - 0.1) / 0.9, 0, 1) ** 1.3 + 0.2 * np.clip(y - 0.05, 0, 1)), np.abs(y + 0.35) - 0.75)
    return (smin(d, neck, 0.26) + fold(p, y, 0.25 + np.clip((y + 1.7) / 1.0, 0, 1.3)) - 0.06 * noise(p, 1.3, 2)) * 0.9


def head(p, c, a=0.0):
    """a cat's head looking to -z, tipped down by a"""
    q = p - V(*c); ca, sa = np.cos(a), np.sin(a); q = np.stack([q[:, 0], ca * q[:, 1] - sa * q[:, 2], sa * q[:, 1] + ca * q[:, 2]], 1); x, y, z = q.T; d = ellipsoid(q, (0, 0, 0), (0.37, 0.31, 0.31)); d = smin(d, ellipsoid(q, (0, -0.1, -0.2), (0.19, 0.13, 0.15)), 0.08)
    for s in (-1, 1): u = V(s * 0.24, 0.3, 0.0); w = q - u; ear = np.maximum(np.abs(w[:, 0] - s * 0.1 * (w[:, 1])) + 0.55 * np.maximum(w[:, 1] + 0.14, 0) - 0.17, np.maximum(np.abs(w[:, 2]) - 0.075 + 0.1 * w[:, 1], -0.2 - w[:, 1])) * 0.75; d = smin(d, ear, 0.05)
    return d


def fur(p): return 0.008 * noise(p * np.array([1, 0.5, 1]), 26, 1)
def sit(p):
    d = ellipsoid(p, (0, 0.42, 0.14), (0.42, 0.46, 0.44)); d = smin(d, ellipsoid(p, (0, 0.86, -0.06), (0.29, 0.44, 0.28)), 0.22)
    for s in (-1, 1): d = smin(d, capsule(p, (s * 0.13, 0.75, -0.22), (s * 0.14, 0.08, -0.3), 0.095), 0.08); d = smin(d, ellipsoid(p, (s * 0.14, 0.06, -0.38), (0.1, 0.075, 0.13)), 0.05); d = smin(d, ellipsoid(p, (s * 0.34, 0.28, 0.02), (0.17, 0.27, 0.32)), 0.1); d = smin(d, ellipsoid(p, (s * 0.38, 0.06, -0.2), (0.11, 0.08, 0.17)), 0.06)
    d = smin(d, head(p, (0, 1.4, -0.14)), 0.1); d = smin(d, path(p, [(0.1, 0.12, 0.52), (0.46, 0.1, 0.56), (0.66, 0.1, 0.22), (0.56, 0.1, -0.16), (0.4, 0.1, -0.34)], [0.1, 0.095, 0.09, 0.085, 0.075]), 0.07); return np.maximum(d - fur(p), 0.0 - p[:, 1])
def eat(p):
    d = ellipsoid(p, (0, 0.62, 0.26), (0.32, 0.33, 0.62)); d = smin(d, ellipsoid(p, (0, 0.64, 0.62), (0.34, 0.37, 0.36)), 0.16); d = smin(d, ellipsoid(p, (0, 0.56, -0.28), (0.25, 0.27, 0.3)), 0.16)
    for s in (-1, 1): d = smin(d, capsule(p, (s * 0.15, 0.52, -0.16), (s * 0.15, 0.08, -0.2), 0.09), 0.07); d = smin(d, capsule(p, (s * 0.18, 0.5, 0.64), (s * 0.19, 0.08, 0.66), 0.1), 0.09); d = smin(d, ellipsoid(p, (s * 0.15, 0.06, -0.27), (0.1, 0.07, 0.13)), 0.05); d = smin(d, ellipsoid(p, (s * 0.19, 0.06, 0.58), (0.11, 0.07, 0.14)), 0.05)
    d = smin(d, head(p, (0, 0.5, -0.64), 0.75), 0.1); d = smin(d, path(p, [(0, 0.76, 0.92), (0.04, 1.1, 1.1), (0.0, 1.5, 1.02), (-0.1, 1.72, 0.88)], [0.1, 0.085, 0.08, 0.07]), 0.07); return np.maximum(d - fur(p), 0.0 - p[:, 1])
def curl(p):
    d = ellipsoid(p, (0, 0.26, 0), (0.68, 0.3, 0.56)); d = smin(d, head(p, (-0.34, 0.34, -0.34), 0.3), 0.08); d = smin(d, path(p, [(0.62, 0.16, 0.1), (0.5, 0.14, -0.42), (0.1, 0.13, -0.6), (-0.3, 0.13, -0.66)], [0.11, 0.1, 0.095, 0.08]), 0.06); return np.maximum(d - fur(p), 0.0 - p[:, 1])


def tabby(k):
    return lambda p, n: 0.94 + 0.05 * noise(p, 30, 1) - 0.2 * k * np.clip(np.sin(p[:, 2] * 17 + 2.2 * np.abs(p[:, 0]) + 1.5 * p[:, 1] + 1.4 * noise(p, 2.5, 2)) * 1.6 - 0.5, 0, 1)


ALL = {'sack18': lambda: [B(shut, 1.4, -0.05, 3.0, -1.35, 1.35, 0.036, [44, 44, 50], tone=cloth), B(opened, 1.45, -0.05, 2.2, -1.4, 1.4, 0.034, [44, 44, 50], tone=cloth), B(slung, 1.3, -3.3, 0.55, -1.1, 1.2, 0.036, [44, 44, 50], tone=cloth)],
       'cat18': lambda: [B(sit, 0.85, -0.02, 1.98, -0.75, 0.75, 0.02, [230, 140, 60], tone=tabby(1)), B(eat, 0.55, -0.02, 1.85, -1.1, 1.25, 0.02, [150, 154, 168], tone=tabby(0.7)), B(curl, 0.85, -0.02, 0.95, -0.85, 0.7, 0.02, [60, 58, 64], tone=tabby(0.3))]}
def run(n): return n, ALL[n]()
if __name__ == '__main__':
    with mp.Pool(3) as pool: save(dict(pool.map(run, list(ALL), chunksize=1)), 'sculpt_sets.json')
