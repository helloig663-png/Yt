"""Sculpted pieces for the Part 3 sets and props -> shared/sculpt_sets.json. Run from the repo root: python3 stories/14_series117_part3/p3_shapes.py [name ...]
  p3_roof    a steep hipped roof, unit box -1..1, courses of real shingles (size = half width, half height, half depth)      p3_hat   the same for a round turret
  silver_key = [0 metal, 1 the stone]      light_claw = [0 shell, 1 hot core]      dust_cloth = [0 hanging, 1 a heap]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from sdf_sculpt import V, box, capsule, ellipsoid, noise, norm, path, piece, save, smax, smin, turn

want = sys.argv[1:]
sin, cos, rad = math.sin, math.cos, math.radians
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
G = (200, 200, 200)
h2 = lambda a, b: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7) * 43758.5453))[0]                                 # a random number per cell


def roof():
    N, M = 19, 15                                                                    # courses, shingles across half a side

    def parts(p):
        x, y, z = p.T
        u = (y + 1) / 2                                                             # 0 = eave, 1 = tip
        c = np.floor(np.clip(u, 0, 0.999) * N); f = np.clip(u, 0, 1) * N - c        # which course, how far up in it
        side = np.abs(x) > np.abs(z)                                                # which of the four faces
        a = np.where(side, z, x)
        k = np.floor(a * M + 0.5 * (c % 2)); g = a * M + 0.5 * (c % 2) - k
        return x, y, z, u, c, f, side, k, g

    def f(p):
        x, y, z, u, c, fr, side, k, g = parts(p)
        w = np.clip(1 - u, 0, 9) ** 1.42 * 0.94 + 0.03 * (1 - u) + 0.03 * (1 - np.clip(u * 5, 0, 1)) ** 2      # hollow slopes running up to a needle: a wizard's hat
        r = h2(k + 57 * side, c)
        lift = 0.022 * (1 - fr) + 0.012 * r - 0.02 * np.exp(-((np.minimum(g, 1 - g)) / 0.045) ** 2)
        d = (np.maximum(np.abs(x), np.abs(z)) - w - lift) * 0.72
        return np.maximum(np.maximum(d, -1.0 - y), y - 0.985)

    def tone(v, n):
        x, y, z, u, c, fr, side, k, g = parts(v)
        return 0.78 + 0.34 * h2(k + 57 * side + 3, c + 9) + 0.1 * noise(v, 3, 2)
    return [piece(f, (-1.08, -1.04, -1.08), (1.08, 1.04, 1.08), 0.0175, G, tone, ao=(0.02, 0.05))]


def round_roof():
    """the same for a round turret: a pointed hat, its tip bent a little"""
    N, M = 17, 22

    def parts(p):
        u = (p[:, 1] + 1) / 2
        q = p.copy(); q[:, 0] -= 0.16 * np.clip(u - 0.45, 0, 1) ** 2 * 4 * 0.5
        a = np.arctan2(q[:, 0], q[:, 2]) / (2 * math.pi) + 0.5
        c = np.floor(np.clip(u, 0, 0.999) * N); f = np.clip(u, 0, 1) * N - c
        k = np.floor(a * M + 0.5 * (c % 2)); g = a * M + 0.5 * (c % 2) - k
        return np.hypot(q[:, 0], q[:, 2]), u, c, f, k % M, g

    def f(p):
        r, u, c, fr, k, g = parts(p)
        w = np.clip(1 - u, 0, 9) ** 1.38 * 0.93 + 0.03 * (1 - u) + 0.04 * (1 - np.clip(u * 5, 0, 1)) ** 2
        d = (r - w - 0.03 * (1 - fr) - 0.014 * h2(k, c) + 0.022 * np.exp(-((np.minimum(g, 1 - g)) / 0.05) ** 2)) * 0.72
        return np.maximum(np.maximum(d, -1.0 - p[:, 1]), p[:, 1] - 0.985)

    def tone(v, n):
        r, u, c, fr, k, g = parts(v)
        return 0.78 + 0.34 * h2(k + 3, c + 9) + 0.1 * noise(v, 3, 2)
    return [piece(f, (-1.1, -1.04, -1.1), (1.1, 1.04, 1.1), 0.022, G, tone, ao=(0.02, 0.05))]


def torus(p, c, R, r, ax=2):
    q = p - V(*c); i, j = [k for k in range(3) if k != ax]
    return np.hypot(np.hypot(q[:, i], q[:, j]) - R, q[:, ax]) - r


def key():
    """the old silver key: a round bow with an open eye in it, the violet stone is the pupil; a collared stem, two teeth. Standing upright, 2.1 long, front -Z"""
    almond = lambda s, y0: [(0.29 * u, y0 + s * 0.155 * (1 - abs(u) ** 1.9), 0.0) for u in np.linspace(-1, 1, 13)]

    def metal(p):
        x, y, z = p.T
        d = torus(p, (0, 0.62, 0), 0.37, 0.062)
        d = np.minimum(d, torus(p, (0, 0.62, -0.012), 0.435, 0.02))
        for s in (1, -1):
            d = smin(d, path(p, almond(s, 0.62), [0.034] * 13, 0.01), 0.03)
        for a in range(0, 360, 30):                                                   # small beads round the bow
            d = smin(d, norm(p - V(0.37 * sin(rad(a)), 0.62 + 0.37 * cos(rad(a)), -0.055)) - 0.03, 0.012)
        d = smin(d, torus(p, (0, 0.62, -0.02), 0.115, 0.022), 0.02)                   # the setting of the stone
        for a in (45, 135, 225, 315):
            d = np.minimum(d, capsule(p, (0.12 * sin(rad(a)), 0.62 + 0.12 * cos(rad(a)), -0.02), (0.075 * sin(rad(a)), 0.62 + 0.075 * cos(rad(a)), -0.085), 0.018, 0.012))
        d = np.minimum(d, torus(p, (0, 1.12, 0), 0.095, 0.03)); d = smin(d, norm(p - V(0, 1.02, 0)) - 0.055, 0.03)        # the loop for the chain
        d = smin(d, capsule(p, (0, 0.27, 0), (0, -0.98, 0), 0.062, 0.052), 0.04)
        for yy, r in ((0.22, 0.125), (0.13, 0.095), (-0.46, 0.1), (-0.98, 0.075)):
            d = smin(d, ellipsoid(p, (0, yy, 0), (r, 0.042, r)), 0.015)
        for yy, w in ((-0.6, 0.27), (-0.86, 0.33)):                                    # the teeth, notched
            t_ = box(p, (w / 2 + 0.03, yy, 0), (w / 2, 0.062, 0.036), 0.012)
            t_ = np.maximum(t_, -box(p, (w * 0.62, yy - 0.05, 0), (0.032, 0.045, 0.1), 0.004))
            d = smin(d, t_, 0.02)
        d = smin(d, box(p, (0.31, -0.74, 0), (0.024, 0.09, 0.03), 0.008), 0.012)
        return d - 0.004 * noise(p, 9, 3)

    def stone(p):
        return ellipsoid(p, (0, 0.62, -0.02), (0.098, 0.098, 0.075))
    worn = lambda v, n: 0.9 + 0.16 * noise(v, 5, 2) - 0.25 * np.clip(noise(v, 12, 7) - 0.35, 0, 1)
    return [piece(metal, (-0.55, -1.12, -0.18), (0.55, 1.3, 0.18), 0.0105, G, worn, ao=(0.02, 0.05), smallest=20), piece(stone, (-0.14, 0.48, -0.14), (0.14, 0.76, 0.1), 0.008, G)]


def claw():
    """a hand made of light, reaching out of a doorway: forearm along +Z, palm down, long clawed fingers. About 7 long, wrist at the origin"""
    def hand(p, fat):
        x, y, z = p.T
        d = path(p, [(0.1, 0.55, -3.6), (0.0, 0.3, -1.9), (0, 0, 0)], [0.72, 0.5, 0.42], 0.3)
        d = smin(d, np.maximum(capsule(p, (0, 0, 0.1), (0, 0.02, 1.0), 0.55, 0.78), np.abs(y) - 0.34), 0.25)
        for j, (dx, l, bend) in enumerate(((-0.62, 2.2, 0.15), (-0.2, 2.65, 0.05), (0.24, 2.55, 0.1), (0.64, 2.05, 0.2))):
            a = V(dx, 0.04, 1.45); sp = dx * 0.55
            pts = [a, a + V(sp * 0.45, 0.34, l * 0.36), a + V(sp * 0.9, 0.22 - bend, l * 0.68), a + V(sp * 1.12, -0.5 - bend, l * 0.92), a + V(sp * 1.14, -1.02 - bend, l * 0.9)]
            d = smin(d, path(p, pts, [0.27, 0.225, 0.19, 0.12, 0.012], 0.06), 0.14)
        a = V(-0.62, -0.02, 0.35)
        d = smin(d, path(p, [a, a + V(-0.55, 0.12, 0.45), a + V(-0.85, -0.05, 1.05), a + V(-0.8, -0.6, 1.4)], [0.27, 0.23, 0.17, 0.012], 0.06), 0.14)
        return d + fat - 0.03 * noise(p, 2.2, 5)
    return [piece(lambda p: hand(p, 0.0), (-2.3, -1.8, -4.0), (2.3, 1.5, 4.05), 0.045, G), piece(lambda p: hand(p, 0.115), (-2.3, -1.8, -4.0), (2.3, 1.5, 4.05), 0.045, G)]


def dust_cloth():
    """an old velvet cloth: 0 hanging over a big picture frame (6.4 x 4.8 before scaling, back at z 0, front -Z), 1 lying in a heap on the floor"""
    crease = lambda u: (1 - np.abs(np.sin(u))) ** 2.0

    def hang(p):
        x, y, z = p.T
        low = -2.75 + 0.34 * np.sin(x * 1.25 + 0.7) + 0.12 * np.sin(x * 4.1)
        dn = np.clip((2.3 - y) / 5.0, 0, 1)
        hang_ = 0.5 + 0.5 * np.sin(x * 2.7 + 0.8 * np.sin(y * 0.55) + 0.6)
        sag = 1.55 - 1.0 * (1 - (x / 3.3) ** 2)                                                         # the cloth sags between the two corners it hangs from
        f = 0.05 + 0.24 * dn ** 0.8 * hang_ ** 1.6 + 0.10 * np.exp(-((y - sag) / 0.2) ** 2) + 0.07 * np.exp(-((y - sag + 0.75) / 0.28) ** 2) + 0.03 * np.sin(x * 6.3 + y * 1.1) * dn
        corner = 0.3 * np.exp(-((np.abs(x) - 3.05) / 0.35) ** 2) * sm(2.4, 1.2, y)
        zs = -(0.34 + f + corner)
        sheet = np.maximum(np.abs(z - zs) * 0.8 - 0.045, np.maximum(np.abs(x) - 3.36 - 0.06 * np.sin(y * 2.4), low - y))
        top = np.maximum(np.maximum(np.abs(y - 2.42 - 0.05 * np.sin(x * 3)) - 0.045, np.abs(z + 0.2) - 0.3), np.abs(x) - 3.34)
        sides = np.maximum(np.maximum(np.abs(np.abs(x) - 3.34 - 0.05 * np.sin(y * 3.3)) - 0.045, np.abs(z + 0.2 - 0.02 * np.sin(y * 4)) - 0.3 - 0.1 * dn), np.maximum(low - y, y - 2.42))
        return smin(smin(np.maximum(sheet, y - 2.42), top, 0.1), sides, 0.1)

    def heap(p):
        x, y, z = p.T
        r = np.hypot(x / 2.6, z / 1.5); a = np.arctan2(z, x)
        h = 0.62 * np.exp(-(r / 0.62) ** 2) + 0.2 * np.clip(1 - r, 0, 1) + (0.17 * crease(a * 4 + 3.0 * r + 0.8 * noise(p, 0.9, 4)) + 0.1 * crease(x * 2.6 + z * 1.7 + 1.5)) * np.clip(1.15 - r, 0, 1)
        return np.maximum(np.maximum((y - h) * 0.55, -y), (r - 1 - 0.12 * np.sin(a * 5 + 1)) * 1.2)
    vel = lambda v, n: 0.86 + 0.2 * np.clip(n[:, 1], 0, 1) + 0.09 * noise(v, 1.6, 3)
    return [piece(hang, (-3.75, -3.4, -1.15), (3.75, 2.65, 0.25), 0.055, G, vel), piece(heap, (-3.2, -0.05, -2.0), (3.2, 1.1, 2.0), 0.05, G, vel)]


JOBS = {'p3_roof': roof, 'p3_hat': round_roof, 'silver_key': key, 'light_claw': claw, 'dust_cloth': dust_cloth}
if __name__ == '__main__':
    out = {}
    for k, f in JOBS.items():
        if not want or k in want:
            print(k); out[k] = f()
    save(out, 'sculpt_sets.json')
