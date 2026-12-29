"""Story 15: sculpted clothes -> shared/sculpt.json. Run from the repo root: python3 stories/15_missing_posters/shapes.py [name ...]
  barlow_wear  [0 duster body (torso), 1 collar + lapels (torso), 2 shoulder flap (each arm), 3 duster skirt (hips), 4 mustache (head), 5 star badge (torso), 6 cowboy boot (leg), 7 boot sole + spur (leg)]
  goldie_wear  [0 corduroy collar (torso), 1 poster tube on her back (torso), 2 rolled posters in it (torso)]
  mom_wear     [0 long knitted cardigan, lower half (hips), 1 fluffy slipper (leg), 2 cardigan collar (torso)]
  dino_hood    [0 hood pushed back with spikes (torso), 1 the spikes, 2 tail (hips)]"""
import sys

import numpy as np

sys.path.insert(0, 'tools')
from sdf_sculpt import V, box, capsule, ellipsoid, noise, path, piece, save, smin, turn

want = sys.argv[1:]
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
crease = lambda u: (1 - np.abs(np.sin(u))) ** 2.2
sq = lambda x, z, a, b, n=5: ((np.abs(x / a) ** n + np.abs(z / b) ** n) ** (1 / n) - 1) * np.minimum(a, b)       # a rounded rectangle


# ---------------------------------------------------------------- Sheriff Barlow
def duster(p):
    """the coat's body: a heavy shell over the torso, open in front, soft folds at the waist"""
    x, y, z = p.T
    o = sq(x, z, 1.045, 0.625, 7) - 0.018 * crease(x * 4.2 + 0.8 * np.sin(y * 2.2) + np.sign(z)) * sm(0.4, -0.7, y) - 0.012 * crease(y * 5 + x * 1.7) * sm(0.6, 0.95, np.abs(x))
    o = np.maximum(o, y - 1.085)
    d = np.maximum(o, -(np.maximum(sq(x, z, 1.004, 0.545, 9), y - 1.02)))
    d = np.maximum(d, -1.02 - y)
    gap = 0.4 + 0.12 * sm(0.2, 1.0, y) + 0.05 * sm(-0.2, -1.0, y)                                                  # the opening down the front
    d = np.maximum(d, -np.maximum(np.maximum(np.abs(x) - gap, z), -2 - y))
    return np.maximum(d, -(np.hypot(x / 0.5, (z + 0.02) / 0.5) - 1) * 0.5)


def collar(p):
    """a tall leather collar standing at the back, falling into wide lapels"""
    x, y, z = p.T
    a = np.arctan2(x, z)
    r = np.hypot(x / 0.8, z / 0.68)
    top = 1.2 + 0.3 * np.cos(a / 2) ** 2
    st = np.maximum(np.maximum((np.abs(r - 0.98 - 0.12 * np.clip(y - 1.0, 0, 1)) - 0.06) * 0.6, y - top), 1.0 - y)
    st = np.maximum(st, -(np.abs(a) - 2.35)) if False else np.maximum(st, (np.abs(a) - 2.3) * 0.6)
    q = np.stack([np.abs(x), y, z], -1)
    e = np.abs(q[:, 2] + 0.665) - 0.032 + 0.02 * np.abs(q[:, 0] - 0.62)                                   # a broad pointed lapel, flat on the chest
    out_ = 0.93 - 0.42 * np.clip((0.62 - y) / 0.72, 0, 1) - 0.2 * np.clip((y - 0.62) / 0.4, 0, 1)
    in_ = 0.44 + 0.09 * np.clip(y, 0, 1)
    lap = np.maximum(np.maximum(e, np.maximum(q[:, 0] - out_, in_ - q[:, 0])), np.maximum(y - 1.06, -0.12 - y)) * 0.8
    notch = np.maximum(np.maximum(np.abs(y - 0.66 - 0.3 * (q[:, 0] - 0.7)) - 0.028, 0.74 - q[:, 0]), z)
    return np.minimum(st, np.maximum(lap, -notch))


def flap(p):
    """the short cape of the duster where it covers a shoulder (moves with the arm)"""
    x, y, z = p.T
    o = sq(x, z, 0.6, 0.625, 5) - 0.02 * crease(np.arctan2(x, z) * 4 + y * 1.4) * sm(0.95, 0.3, y) - 0.05 * sm(0.7, 0.1, y)
    o = np.maximum(o, y - 1.075)
    d = np.maximum(o, -np.maximum(sq(x, z, 0.545, 0.565, 7) - 0.045 * sm(0.7, 0.1, y), y - 1.015))
    return np.maximum(d, (0.18 + 0.03 * np.sin(np.arctan2(x, z) * 2) - y) * 0.9)


def coat_skirt(p):
    """the long coat below the belt: flared, split in front and behind, deep folds, the hem worn (hips: top y 0)"""
    x, y, z = p.T
    u = np.clip(-y / 1.75, 0, 1)
    a, b = 1.05 + 0.32 * u ** 1.2, 0.635 + 0.36 * u ** 1.1
    th = np.arctan2(x / a, z / b)
    o = sq(x, z, a, b, 4) + (0.02 + 0.075 * u) * np.sin(th * 9 + 0.6 * np.sin(th * 3 + 1)) * sm(0.02, 0.5, u) * 0.8
    d = (np.abs(o) - 0.038) * 0.75
    d = np.maximum(d, np.maximum(y - 0.16, (-1.7 + 0.05 * np.sin(th * 5) + 0.02 * np.sin(th * 23) - y) * 0.8))
    d = np.maximum(d, -np.maximum((np.abs(x) - 0.45 - 0.22 * u), z) * 0.9)
    return np.maximum(d, -np.maximum(np.maximum(np.abs(x + 0.02 * np.sin(y * 4)) - 0.012 - 0.1 * sm(0.25, 1.0, u), -z), y + 0.35) * 0.9)


def mustache(p):
    """a thick sheriff's mustache, combed, the ends turned down past the mouth (head)"""
    q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)
    d = path(q, [(0.0, -0.05, -0.64), (0.12, -0.045, -0.655), (0.26, -0.1, -0.6), (0.355, -0.22, -0.52), (0.385, -0.36, -0.47)], [0.062, 0.098, 0.092, 0.066, 0.022], 0.05)
    s = np.hypot(q[:, 0], (q[:, 1] - 0.2) * 1.2)
    d = d + 0.011 * np.sin(np.arctan2(q[:, 0], 0.32 - q[:, 1]) * 24 + 2 * s) * sm(0.02, 0.1, q[:, 0])
    return np.maximum(d, 0.014 - q[:, 0]) if False else smin(d, ellipsoid(q, (0, -0.02, -0.63), (0.05, 0.05, 0.05)), 0.03)


def badge(p):
    """a six-pointed star with ball tips on a ring (torso; its centre at x -0.62, y 0.34)"""
    q = p - V(-0.62, 0.34, -0.735)
    r, a = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 0], q[:, 1])
    k = np.abs((a / (np.pi / 3) + 0.5) % 1.0 - 0.5) * 2                                                          # 0 on a point, 1 between two
    R = 0.255 - 0.125 * k ** 0.85
    dome = 0.052 - 0.035 * r / 0.25 - 0.03 * k * np.clip(r / 0.2, 0, 1)
    d = np.maximum((r - R) * 0.72, np.abs(q[:, 2]) - dome)
    for i in range(6):
        t = i * np.pi / 3
        d = np.minimum(d, ellipsoid(q, (0.265 * np.sin(t), 0.265 * np.cos(t), 0), (0.036, 0.036, 0.034)))
    ring = np.hypot(r - 0.092, q[:, 2] + 0.034) - 0.013
    return np.minimum(d, ring)


def boot(p):
    """a cowboy boot: tall shaft dipping to a V, pointed toe, stitched flames (leg)"""
    x, y, z = p.T
    a = np.arctan2(x, -z)
    leg = sq(x, z, 0.525 + 0.02 * sm(-0.5, 0.0, y), 0.545 + 0.02 * sm(-0.5, 0.0, y), 6)
    st = np.abs(np.abs(x) - 0.2 - 0.13 * np.sin((y + 0.55) * 7)) - 0.012                                               # the stitching
    d = leg - 0.014 * (st < 0) * (z < -0.4) * (y > -0.55) - 0.012 * crease(y * 14) * sm(-0.45, -0.62, y) * sm(-0.8, -0.62, y)
    k = np.clip((-z - 0.45) / 0.62, 0, 1)
    toe = np.maximum(np.maximum(np.abs(x) - 0.5 * np.sqrt(np.clip(1 - k ** 2.1, 0.0, 1)) - 0.02, np.maximum(-z - 1.08, z)), y + 0.62 + 0.2 * k ** 0.8)
    d = smin(d, toe * 0.8, 0.07)
    top = 0.06 + 0.1 * np.cos(2 * a) ** 2 - 0.16 * np.exp(-(np.sin(a) / 0.35) ** 2)
    d = np.maximum(d, np.maximum(y - top, -0.915 - y))
    return d * 0.85


def sole(p):
    x, y, z = p.T
    k = np.clip((-z - 0.45) / 0.62, 0, 1)
    s = np.maximum(np.maximum(np.abs(x) - 0.52 * np.sqrt(np.clip(1 - k ** 2.1, 0, 1)) - 0.03, np.maximum(-z - 1.1, z - 0.56)), np.maximum(y + 0.9, -0.965 - y))
    heel = np.maximum(np.maximum(np.abs(x) - 0.47, np.maximum(z - 0.56, -0.02 - z)), np.maximum(y + 0.9, -0.997 - y))
    ball = np.maximum(np.maximum(np.abs(x) - 0.44, np.maximum(-z - 0.98, z + 0.2)), np.maximum(y + 0.9, -0.997 - y))
    return np.minimum(np.minimum(s, heel), ball) * 0.9


def spur(p):
    x, y, z = p.T
    band = np.maximum(np.hypot(sq(x, z, 0.575, 0.6, 6), y + 0.66) - 0.03, -0.2 - z)
    neck = capsule(p, (0, -0.66, 0.58), (0, -0.7, 0.8), 0.035, 0.028)
    q = p - V(0, -0.7, 0.87); a, r = np.arctan2(q[:, 1], q[:, 2]), np.hypot(q[:, 1], q[:, 2])
    k = np.abs((a / (np.pi / 4)) % 1.0 - 0.5) * 2
    return np.minimum(np.minimum(band, neck), np.maximum((r - 0.07 - 0.1 * k ** 1.3) * 0.7, np.abs(q[:, 0]) - 0.018))


# ---------------------------------------------------------------- Goldie
def cord_collar(p):
    """a thick woolly sherpa collar, open at the throat"""
    q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)
    d = path(q, [(0.0, 1.17, 0.66), (0.46, 1.17, 0.56), (0.8, 1.13, 0.16), (0.82, 1.08, -0.3), (0.66, 0.98, -0.62), (0.52, 0.7, -0.68)], [0.19, 0.19, 0.18, 0.17, 0.15, 0.1], 0.08)
    return d - 0.03 * np.abs(noise(p, 7.5, 3)) - 0.012 * noise(p, 17, 1)


def tube(p):
    """a cardboard poster tube slung across her back"""
    q = turn(p, (0, 0.25, 0.86), rz=-32)
    r = np.hypot(q[:, 0], q[:, 2] - 0.86)
    d = np.maximum(r - 0.3, np.abs(q[:, 1] - 0.25) - 1.0)
    d = np.maximum(d, -np.maximum(r - 0.25, 0.9 - (q[:, 1] - 0.25)))
    for y0 in (-0.72, 1.22):
        d = np.minimum(d, np.maximum(np.maximum(r - 0.33, np.abs(q[:, 1] - y0) - 0.06), 0.24 - r))
    return d


def rolls(p):
    """three rolled posters sticking out of it: each one a spiral of paper"""
    q = turn(p, (0, 0.25, 0.86), rz=-32)
    d = None
    for cx, cz, top, r0 in ((-0.1, 0.78, 1.72, 0.12), (0.11, 0.86, 1.56, 0.115), (-0.03, 0.99, 1.86, 0.1)):
        x, z = q[:, 0] - cx, q[:, 2] - cz
        r, a = np.hypot(x, z), np.arctan2(x, z)
        sp = np.abs((r - 0.02 - (a + np.pi) / (2 * np.pi) * 0.034 + 0.017) % 0.034 - 0.017) - 0.009
        e = np.maximum(np.maximum(r - r0, np.abs(q[:, 1] - top + 0.6) - 0.6), np.where(q[:, 1] > top - 0.05, sp, -9))
        d = e if d is None else np.minimum(d, e)
    return d * 0.8


# ---------------------------------------------------------------- Mom
def cardigan(p):
    """the long hanging half of a chunky knitted cardigan, open in front (hips)"""
    x, y, z = p.T
    u = np.clip(-y / 1.45, 0, 1)
    a, b = 1.12 + 0.2 * u, 0.74 + 0.2 * u                                                                         # clear of the night dress under it
    th = np.arctan2(x / a, z / b)
    d = (np.abs(sq(x, z, a, b, 4) + 0.05 * u * np.sin(th * 7 + 0.5)) - 0.05) * 0.8
    d = np.maximum(d, np.maximum(y - 0.14, -1.42 - y))
    d = np.maximum(d, -np.maximum(np.abs(x) - 0.52 - 0.1 * u, z) * 0.9)
    return d - 0.011 * np.abs(np.sin(th * 30)) * sm(-1.2, -1.15, y) - 0.02 * sm(-1.18, -1.22, y) - 0.006 * np.sin(y * 60)


def cardigan_collar(p):
    x, y, z = p.T
    q = np.stack([np.abs(x), y, z], -1)
    d = path(q, [(0.0, 1.22, 0.62), (0.42, 1.21, 0.5), (0.7, 1.16, 0.12), (0.66, 1.08, -0.36), (0.5, 0.86, -0.66), (0.46, 0.4, -0.71), (0.47, -0.3, -0.71), (0.5, -1.0, -0.72)], [0.15, 0.15, 0.145, 0.14, 0.11, 0.09, 0.085, 0.08], 0.06)
    return d - 0.01 * np.sin(np.arctan2(q[:, 0] - 0.5, z) * 9 + y * 26)


def slipper(p):
    """a fluffy slipper with bunny ears (leg)"""
    x, y, z = p.T
    d = smin(sq(x, z, 0.52, 0.55, 5), ellipsoid(p, (0, -0.78, -0.55), (0.52, 0.28, 0.5)), 0.1)
    d = np.maximum(d, y + 0.56)
    for s in (-1, 1):
        d = smin(d, capsule(p, (s * 0.17, -0.62, -0.5), (s * 0.27, -0.28, -0.42), 0.09, 0.06), 0.03)
    d = d - 0.022 * np.abs(noise(p, 9, 4))
    return np.maximum(d, -0.996 - y) * 0.85


# ---------------------------------------------------------------- the boy in the dinosaur pyjamas
def dino(p):
    """the hood pushed back between his shoulders"""
    x, y, z = p.T
    d = smin(ellipsoid(p, (0, 0.92, 0.66), (0.72, 0.52, 0.34)), path(p, [(-0.62, 1.1, -0.3), (-0.78, 1.14, 0.1), (-0.5, 1.22, 0.5), (0, 1.26, 0.62), (0.5, 1.22, 0.5), (0.78, 1.14, 0.1), (0.62, 1.1, -0.3)], [0.1, 0.14, 0.16, 0.17, 0.16, 0.14, 0.1], 0.05), 0.12)
    d = np.maximum(d, -ellipsoid(p, (0, 1.34, 0.5), (0.52, 0.42, 0.26)))
    return d - 0.02 * crease(x * 5 + y * 2)


def dino_spikes(p):
    d = None
    for y0, z0, r in ((0.95, 1.0, 0.22), (0.55, 0.92, 0.2), (0.15, 0.68, 0.22), (-0.3, 0.68, 0.2), (-0.72, 0.66, 0.18)):
        q = p - V(0, y0, z0)
        e = np.maximum(np.maximum(np.abs(q[:, 1]) - r * (1 - np.clip(q[:, 2] / (r * 1.5), 0, 1)), np.abs(q[:, 0]) - 0.07 * (1.15 - np.clip(q[:, 2] / (r * 1.5), 0, 1))), np.maximum(q[:, 2] - r * 1.5, -0.2 - q[:, 2])) * 0.7
        d = e if d is None else np.minimum(d, e)
    return d


def dino_tail(p):
    return path(p, [(0, -0.1, 0.4), (0, -0.5, 0.86), (0.06, -0.92, 1.3), (0.2, -1.2, 1.75), (0.36, -1.24, 2.1)], [0.34, 0.3, 0.22, 0.13, 0.04], 0.1)


worn = lambda p, n: 0.94 + 0.09 * noise(p, 2.6, 2) + 0.05 * noise(p, 17, 1)
grain = lambda p, n: 0.96 + 0.07 * noise(p, 6, 3) + 0.04 * noise(p, 40, 2)
COAT, HIDE, SILVER = [92, 58, 34], [64, 38, 22], [206, 208, 214]
B = lambda fn, x, y0, y1, z0, z1, res, c, **k: piece(fn, (-x, y0, z0), (x, y1, z1), res, c, **k)
ALL = {
    'barlow_wear': lambda: [B(duster, 1.15, -1.1, 1.2, -0.75, 0.75, 0.03, COAT, tone=worn), B(collar, 1.1, 0.0, 1.65, -0.85, 0.95, 0.022, HIDE, tone=grain), B(flap, 0.75, 0.05, 1.15, -0.8, 0.8, 0.026, COAT, tone=worn),
                            B(coat_skirt, 1.6, -1.85, 0.25, -1.2, 1.2, 0.032, COAT, tone=lambda p, n: worn(p, n) * (0.8 + 0.2 * sm(-1.7, -1.2, p[:, 1]))), B(mustache, 0.5, -0.45, 0.1, -0.8, -0.3, 0.012, [150, 118, 92]),
                            piece(badge, (-0.95, 0.0, -0.85), (-0.29, 0.68, -0.64), 0.009, [236, 190, 72], shiny=True), B(boot, 0.65, -1.0, 0.25, -1.2, 0.7, 0.024, [112, 62, 32], tone=grain),
                            B(sole, 0.65, -1.02, -0.85, -1.2, 0.7, 0.022, [38, 24, 18]), B(spur, 0.7, -0.95, -0.45, -0.3, 1.1, 0.016, SILVER, shiny=True)],
    'goldie_wear': lambda: [B(cord_collar, 1.15, 0.5, 1.5, -0.95, 1.0, 0.022, [246, 232, 204]), B(tube, 1.2, -1.1, 1.6, 0.4, 1.3, 0.026, [186, 144, 98], tone=grain), B(rolls, 1.4, 0.3, 2.4, 0.5, 1.25, 0.018, [246, 238, 216])],
    'mom_wear': lambda: [B(cardigan, 1.5, -1.5, 0.25, -1.1, 1.1, 0.026, [206, 112, 122]), B(slipper, 0.68, -1.02, -0.15, -1.15, 0.65, 0.026, [250, 246, 240]), B(cardigan_collar, 0.95, -1.12, 1.45, -0.9, 0.85, 0.022, [206, 112, 122])],
    'dino_hood': lambda: [B(dino, 1.0, 0.3, 1.5, -0.5, 1.1, 0.026, [94, 172, 88]), B(dino_spikes, 0.12, -1.0, 1.25, 0.45, 1.4, 0.018, [250, 190, 70]), B(dino_tail, 0.6, -1.4, 0.35, 0.05, 2.2, 0.03, [94, 172, 88])],
}
if __name__ == '__main__':
    out = {}
    for n in want or ALL:
        print(n); out[n] = ALL[n]()
    save(out)
