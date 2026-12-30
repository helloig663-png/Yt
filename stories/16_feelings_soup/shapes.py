"""Story 16: sculpted clothes -> shared/sculpt.json. Run from the repo root: python3 stories/16_feelings_soup/shapes.py [name ...]
  rosa_wear    [0 bib of the apron over her round belly (torso), 1 apron skirt with a frill (hips), 2 puffed sleeve (arm), 3 frilled shoulder straps (torso)]
  cobb_wear    [0 folded coverall collar (torso), 1 rolled-up sleeve (arm), 2 work boot (leg), 3 its sole (leg), 4 white eyebrows (head)]
  briggs_wear  [0 track jacket stretched over a big belly (torso), 1 ribbed collar (torso), 2 horseshoe mustache (head)]
  rain_wear    [0 hood pulled up (torso), 1 cape of the raincoat (torso), 2 its skirt (hips), 3 rubber boot (leg)]
  clown_wear   [0 ruff collar (torso), 1 giant shoe (leg), 2 baggy trousers (hips)]
  cobb_cast    [0 the plaster cast (leg), 1 toes]        coil_scarf  a hospital blanket is a prop"""
import multiprocessing as mp
import sys

import numpy as np

sys.path.insert(0, 'tools')
from sdf_sculpt import V, box, capsule, ellipsoid, noise, path, piece, save, smax, smin, turn

want = sys.argv[1:]
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
crease = lambda u: (1 - np.abs(np.sin(u))) ** 2.2
sq = lambda x, z, a, b, n=5: ((np.abs(x / a) ** n + np.abs(z / b) ** n) ** (1 / n) - 1) * np.minimum(a, b)


def belly(x, y, bulge, y0=-0.45, w=0.8):
    """how far the front is pushed out"""
    return bulge * np.exp(-((y - y0) / 0.62) ** 2) * np.sqrt(np.clip(1 - (x / (1.06 * w / 0.8)) ** 2, 0, 1))


def rosa_bib(p):
    x, y, z = p.T
    f = -0.55 - belly(x, y, 0.42)
    w = np.where(y > 0.1, 0.62 - 0.1 * sm(0.5, 1.0, y), 0.62 + 0.38 * sm(0.1, -0.25, y))
    d = np.maximum(np.maximum(np.abs(z - f + 0.02 * np.cos(x * 9) * sm(0.0, -0.8, y)) - 0.035, np.abs(x) - w), np.maximum(y - 0.72, -1.0 - y))
    frill = np.maximum(np.abs(z - f + 0.045 + 0.035 * np.sin((x + y) * 26)) - 0.024, np.maximum(np.abs(np.abs(x) - w - 0.03) - 0.085, np.maximum(y - 0.74, 0.04 - y)))
    top = np.maximum(np.abs(z - f + 0.045 + 0.03 * np.sin(x * 30)) - 0.024, np.maximum(np.abs(y - 0.74) - 0.08, np.abs(x) - 0.6))
    return np.minimum(d, np.minimum(frill, top)) * 0.6


def rosa_skirt(p):
    x, y, z = p.T
    u = np.clip(-y / 1.35, 0, 1); a, b = 1.12 + 0.34 * u, 0.86 + 0.3 * u - 0.12 * u * u
    th = np.arctan2(x / a, z / b)
    d = (np.abs(sq(x, z, a, b, 3) + 0.035 * u * np.sin(th * 14)) - 0.03) * 0.7
    d = np.maximum(d, np.maximum(y - 0.1, -1.2 - y))
    fr = np.maximum((np.abs(sq(x, z, a + 0.05, b + 0.05, 3) + 0.05 * np.sin(th * 34)) - 0.024) * 0.55, np.maximum(y + 1.02, -1.34 - y))
    d = np.minimum(d, fr)
    return np.maximum(d, (np.cos(th) + 0.18) * 0.6)                                                       # open behind


def puff(p):
    x, y, z = p.T
    r = 0.62 + 0.13 * np.sin(np.clip((y - 0.18) / 0.9, 0, 1) * np.pi)
    o = sq(x, z, r, r, 3) - 0.028 * np.cos(np.arctan2(x, z) * 13) * sm(1.0, 0.7, y)
    d = np.maximum(np.maximum(o, y - 1.09), 0.2 - y)
    d = np.maximum(d, -np.maximum(sq(x, z, 0.52, 0.52, 7), y - 1.02))
    cuff = np.maximum(np.abs(sq(x, z, 0.575, 0.575, 6)) - 0.045, np.abs(y - 0.17) - 0.07)
    return np.minimum(d, cuff) * 0.8


def straps(p):
    x, y, z = p.T
    q = np.stack([np.abs(x), y, z], -1)
    d = path(q, [(0.5, 0.66, -0.62), (0.56, 1.05, -0.5), (0.58, 1.1, 0), (0.56, 1.04, 0.52), (0.44, 0.0, 0.58), (0.2, -0.7, 0.58)], [0.05] * 6, 0.03)
    fr = path(q, [(0.62, 0.8, -0.6), (0.72, 1.08, -0.42), (0.76, 1.14, 0), (0.72, 1.08, 0.42), (0.6, 0.8, 0.6)], [0.05, 0.1, 0.12, 0.1, 0.05], 0.05) + 0.03 * np.sin(z * 24 + y * 9)
    bow = np.minimum(ellipsoid(turn(q, (0.24, -0.78, 0.66), rz=14), (0.24, -0.78, 0.66), (0.24, 0.13, 0.08)), ellipsoid(p, (0, -0.78, 0.68), (0.08, 0.09, 0.09)))
    tail = path(q, [(0.05, -0.8, 0.66), (0.16, -1.15, 0.72), (0.26, -1.6, 0.76)], [0.05, 0.08, 0.1], 0.03)
    return np.minimum(np.minimum(d, fr * 0.8), np.minimum(bow, np.maximum(tail, np.abs(z - 0.7 - 0.05 * (-y - 0.8)) - 0.03)))


def cobb_collar(p):
    x, y, z = p.T
    q = np.stack([np.abs(x), y, z], -1)
    d = path(q, [(0.0, 1.14, 0.55), (0.42, 1.13, 0.46), (0.6, 1.1, 0.1), (0.52, 1.02, -0.4), (0.34, 0.86, -0.62)], [0.12, 0.12, 0.12, 0.1, 0.06], 0.05)
    lap = np.maximum(np.maximum(np.abs(z + 0.625 + 0.06 * (y - 0.8)) - 0.03, (np.abs(q[:, 0] - 0.36 + 0.3 * (0.82 - y)) + 0.55 * np.abs(y - 0.78)) - 0.24), 0.05 - q[:, 0])
    return np.minimum(d, lap * 0.8)


def cobb_roll(p):
    x, y, z = p.T
    e = 1e9
    for y0, r in ((0.0, 0.05), (0.11, 0.055), (-0.1, 0.045)):
        e = np.minimum(e, np.hypot(sq(x, z, 0.58, 0.58, 5) - 0.006 * np.sin(np.arctan2(x, z) * 7 + y0 * 20), y - y0) - r - 0.02)
    return e * 0.9


def work_boot(p):
    x, y, z = p.T
    d = sq(x, z, 0.55, 0.57, 5) - 0.012 * crease(y * 13) * sm(-0.3, -0.6, y)
    toe = np.maximum(ellipsoid(p, (0, -0.86, -0.56), (0.56, 0.36, 0.6)), y + 0.4)
    d = smin(d, toe, 0.08)
    pad = np.hypot(sq(x, z, 0.55, 0.57, 5), y + 0.2) - 0.075
    lace = np.minimum(*[path(np.stack([s * x, y, z], -1), [(-0.16, -0.36 - 0.0, -0.6), (0.16, -0.44, -0.66), (-0.16, -0.52, -0.72), (0.16, -0.6, -0.82)], [0.028] * 4) for s in (-1, 1)])
    return np.minimum(np.maximum(np.minimum(np.maximum(d, y + 0.2), pad), -0.9 - y), lace) * 0.85


def boot_sole(p):
    x, y, z = p.T
    s = smin(sq(x, z, 0.585, 0.6, 5), np.maximum(ellipsoid(p, (0, -0.9, -0.56), (0.6, 0.5, 0.65)), -9), 0.06)
    return np.maximum(np.maximum(s, y + 0.86), -0.996 - y) + 0.0


def brows(p):
    q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)
    d = path(q, [(0.1, 0.3, -0.62), (0.24, 0.37, -0.61), (0.42, 0.3, -0.5)], [0.045, 0.065, 0.035], 0.03)
    return d - 0.02 * np.abs(np.sin(q[:, 0] * 44 + q[:, 1] * 20))


def track(p):
    x, y, z = p.T
    b = belly(x, y, 0.5, -0.5, 0.82)
    o = sq(x, np.where(z < 0, z * 0.58 / (0.58 + b), z), 1.03, 0.6, 7) - 0.014 * crease(x * 4 + np.sin(y * 3)) * sm(-0.4, -1.0, y)
    d = np.maximum(np.maximum(o, y - 1.075), -1.06 - y)
    d = np.maximum(d, -np.maximum(sq(x, z, 1.002, 0.53, 9), y - 1.01))
    d = np.maximum(d, -(np.hypot(x / 0.44, (z + 0.02) / 0.46) - 1) * 0.4 * (y > 0.9) - 9 * (y <= 0.9))
    zipd = np.maximum(np.abs(x) - 0.03, np.abs(z + 0.6 + b) - 0.02)
    rib = np.hypot(sq(x, np.where(z < 0, z * 0.58 / (0.58 + b), z), 1.03, 0.6, 7), y + 0.98) - 0.075
    return np.minimum(np.minimum(d * 0.7, np.maximum(zipd, np.abs(y) - 1.0)), rib * 0.7)


def track_collar(p):
    x, y, z = p.T
    r = np.hypot(x / 0.62, z / 0.56); a = np.arctan2(x, -z)
    d = np.maximum((np.abs(r - 1 - 0.1 * (y - 1)) - 0.09) * 0.56, np.maximum(y - 1.32 - 0.02 * np.cos(a), 0.98 - y))
    return np.maximum(d, (0.2 - np.abs(a)) * 0.5) - 0.006 * np.sin(a * 60)


def horseshoe(p):
    q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)
    d = path(q, [(0.0, -0.045, -0.64), (0.14, -0.04, -0.655), (0.27, -0.09, -0.6), (0.335, -0.24, -0.53), (0.33, -0.46, -0.52)], [0.075, 0.1, 0.095, 0.085, 0.06], 0.04)
    return d + 0.012 * np.sin(np.where(q[:, 0] > 0.22, q[:, 0] * 90, np.arctan2(q[:, 0], 0.3 - q[:, 1]) * 26)) * sm(0.02, 0.1, q[:, 0])


def hood(p):
    """pulled up over the head (torso: the head's centre is at y 1.62)"""
    q = p - V(0, 1.62, 0.02); x, y, z = q.T
    d = smin(ellipsoid(q, (0, 0.14, 0.05), (0.86, 0.86, 0.86)), ellipsoid(q, (0, 0.42, 0.42), (0.42, 0.42, 0.5)), 0.2)
    d = np.maximum(d, -0.66 - y)
    inn = ellipsoid(q, (0, 0.12, 0.0), (0.785, 0.78, 0.8))
    d = np.maximum(d, -inn)
    face = np.maximum(np.hypot(x / 0.66, (y + 0.02) / 0.62) - 1, z + 0.1) * 0.6
    d = np.maximum(d, -face)
    rim = np.maximum(np.hypot((np.hypot(x / 0.66, (y + 0.02) / 0.62) - 1) * 0.64, z + 0.5 - 0.35 * x * x - 0.22 * y * y) - 0.055, -0.62 - y)
    return np.minimum(d, rim) * 0.85


def cape(p):
    x, y, z = p.T
    u = np.clip((1.05 - y) / 2.0, 0, 1)
    a, b = 1.06 + 0.06 * u, 0.64 + 0.16 * u
    o = sq(x, z, a, b, 6)
    d = np.maximum(np.maximum(o, y - 1.09), -1.02 - y)
    d = np.maximum(d, -np.maximum(sq(x, z, 1.004, 0.55, 8), y - 1.02))
    ply = np.maximum(np.maximum(np.abs(x - 0.12) - 0.12, np.abs(z + b + 0.02) - 0.03), np.maximum(y - 0.95, -1.0 - y))
    return np.minimum(d, ply) * 0.8


def cape_skirt(p):
    x, y, z = p.T
    u = np.clip(-y / 1.2, 0, 1); a, b = 1.14 + 0.24 * u, 0.82 + 0.26 * u; th = np.arctan2(x / a, z / b)
    d = (np.abs(sq(x, z, a, b, 4) + 0.03 * u * np.sin(th * 9)) - 0.035) * 0.75
    return np.maximum(d, np.maximum(y - 0.12, -1.15 - y))


def rubber_boot(p):
    x, y, z = p.T
    d = smin(sq(x, z, 0.565, 0.59, 5), np.maximum(ellipsoid(p, (0, -0.84, -0.54), (0.57, 0.36, 0.6)), y + 0.45), 0.1)
    d = np.maximum(np.maximum(d, y + 0.02), -0.93 - y)
    d = np.minimum(d, np.hypot(sq(x, z, 0.565, 0.59, 5), y + 0.05) - 0.06)
    sole = np.maximum(np.maximum(smin(sq(x, z, 0.6, 0.62, 5), ellipsoid(p, (0, -0.9, -0.54), (0.61, 0.5, 0.66)), 0.06), y + 0.88), -0.996 - y)
    return np.minimum(d, sole) * 0.85


def ruff(p):
    x, y, z = p.T; r, a = np.hypot(x, z * 1.05), np.arctan2(x, z); d = 9.0
    for y0, r1, n, f in ((1.14, 1.02, 15, 0.0), (1.02, 1.14, 17, 0.5)):
        w = 0.085 * np.sin(a * n + f) * np.clip((r - 0.4) / 0.6, 0, 1)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(y - y0 - w + 0.1 * (r - 0.6)) - 0.028, r - r1 - 0.03 * np.sin(a * n * 2)), 0.42 - r))
    return d * 0.5


def clown_shoe(p):
    x, y, z = p.T
    d = smin(np.maximum(sq(x, z, 0.55, 0.56, 5), y + 0.5), ellipsoid(p, (0, -0.72, -1.15), (0.66, 0.34, 0.78)), 0.22)
    d = np.maximum(d, -0.93 - y)
    s = np.maximum(np.maximum(smin(sq(x, z, 0.57, 0.6, 5), ellipsoid(p, (0, -0.9, -1.15), (0.7, 0.6, 0.83)), 0.2), y + 0.88), -0.996 - y)
    return np.minimum(d, s) * 0.8


def cast(p):
    """a plaster cast from the knee down, bumpy bandage, a rounded walking heel"""
    x, y, z = p.T
    d = smin(sq(x, z, 0.62, 0.63, 4), np.maximum(ellipsoid(p, (0, -0.78, -0.5), (0.6, 0.42, 0.56)), y + 0.35), 0.12)
    d = np.maximum(np.maximum(d - 0.016 * np.abs(np.sin(y * 13 + 1.4 * np.sin(np.arctan2(x, z)))) ** 0.7, y - 0.62), -1.04 - y)
    return d * 0.8


toes = lambda p: np.min([ellipsoid(p, (-0.32 + 0.16 * k, -0.8 + 0.02 * (k == 0), -1.0 - 0.02 * (k < 2)), (0.09 if k else 0.12, 0.1, 0.12)) for k in range(5)], 0)
cloth = lambda p, n: 0.95 + 0.08 * noise(p, 2.6, 2) + 0.03 * noise(p, 19, 1)
B = lambda fn, x, y0, y1, z0, z1, res, c, **k: piece(fn, (-x, y0, z0), (x, y1, z1), res, c, **k)
ALL = {
    'rosa_wear': lambda: [B(rosa_bib, 1.2, -1.1, 0.95, -1.2, -0.4, 0.019, [250, 248, 242], tone=cloth), B(rosa_skirt, 1.75, -1.45, 0.2, -1.4, 0.5, 0.026, [250, 248, 242], tone=cloth), B(puff, 0.9, 0.0, 1.2, -0.9, 0.9, 0.024, [240, 130, 150], tone=cloth), B(straps, 1.0, -1.8, 1.4, -0.8, 0.95, 0.02, [250, 248, 242], tone=cloth)],
    'cobb_wear': lambda: [B(cobb_collar, 0.85, 0.5, 1.35, -0.8, 0.8, 0.018, [58, 84, 126], tone=cloth), B(cobb_roll, 0.8, -0.25, 0.3, -0.8, 0.8, 0.02, [58, 84, 126], tone=cloth), B(work_boot, 0.72, -1.0, 0.0, -1.3, 0.75, 0.022, [150, 100, 56], tone=cloth), B(boot_sole, 0.75, -1.02, -0.8, -1.35, 0.75, 0.022, [52, 42, 38]), B(brows, 0.55, 0.15, 0.5, -0.75, -0.35, 0.012, [246, 246, 246])],
    'briggs_wear': lambda: [B(track, 1.2, -1.15, 1.15, -1.25, 0.75, 0.027, [214, 50, 46], tone=cloth), B(track_collar, 0.85, 0.9, 1.45, -0.8, 0.8, 0.018, [246, 246, 244]), B(horseshoe, 0.5, -0.6, 0.15, -0.8, -0.35, 0.012, [196, 104, 44])],
    'rain_wear': lambda: [B(hood, 1.0, 0.85, 2.75, -1.0, 1.1, 0.026, [250, 206, 50]), B(cape, 1.25, -1.1, 1.2, -0.95, 0.95, 0.028, [250, 206, 50]), B(cape_skirt, 1.55, -1.25, 0.2, -1.25, 1.25, 0.028, [250, 206, 50]), B(rubber_boot, 0.72, -1.02, 0.1, -1.3, 0.75, 0.024, [60, 120, 190])],
    'clown_wear': lambda: [B(ruff, 1.3, 0.75, 1.35, -1.3, 1.3, 0.021, [252, 250, 246]), B(clown_shoe, 0.85, -1.02, -0.3, -2.1, 0.75, 0.026, [226, 54, 50])],
    'cobb_cast': lambda: [B(cast, 0.8, -1.08, 0.75, -1.25, 0.85, 0.022, [248, 246, 240]), B(toes, 0.6, -1.0, -0.6, -1.25, -0.75, 0.014, [240, 196, 168])],
}


def run(n):
    return n, ALL[n]()


if __name__ == '__main__':
    with mp.Pool(4) as pool:
        out = dict(pool.map(run, want or list(ALL), chunksize=1))
    save(out)
