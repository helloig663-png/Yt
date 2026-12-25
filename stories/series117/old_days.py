"""Series 117, long ago: Mr Sable as a boy -> shared/sculpt.json. Run from the repo root: python3 stories/series117/old_days.py   (the Enigmata kids: enigmata_kids.py)
  sable_boy = his hair: slicked straight back into the same small low knot he still wears, two strands that won't stay put
  old_hood  = [a hood lying on the back, its lining] (torso)"""
import math
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt
from sdf_sculpt import capsule, ellipsoid, noise, path, piece, save, smin

sin, cos, rad = math.sin, math.cos, math.radians
crease = lambda u: (1 - np.abs(np.sin(u))) ** 2.2


def sable_boy():
    S = Sculpt(seed=9)
    S.cap(lambda a: float(np.interp(abs(a), [0, 28, 46, 60, 82, 100, 140, 180], [0.5, 0.47, 0.36, 0.04, -0.06, -0.16, -0.36, -0.42])), th=0.045)
    S.blob([0, 0.5, 0.1], [1.12, 0.62, 1.1])
    S.blob([0, 0.05, 0.36], [1.16, 0.95, 0.66])
    for k in range(9):                                                             # combed straight back from the hairline to the knot
        u = -1 + k / 4
        S.clump([('xyz', u * 0.4, 0.5, -0.5 + 0.1 * u * u), ('xyz', u * 0.44, 0.735 - 0.04 * u * u, -0.3), ('xyz', u * 0.47, 0.81 - 0.08 * u * u, 0.08), ('xyz', u * 0.45, 0.67 - 0.09 * u * u, 0.5 - 0.08 * u * u), ('xyz', u * 0.3, 0.32, 0.75 - 0.1 * u * u), ('xyz', u * 0.1, 0.0, 0.78)],
                0.13, 0.07, hug=False, root=0.5, tip=0.4, belly=0.45, ridges=3, groove=0.14, out=[u * 0.4, 1, 0.3])
    for s in (-1, 1):
        for k in range(5):                                                         # the sides, swept back
            S.clump([(s * (56 + 5 * k), 0.46 - 0.11 * k), (s * (84 + 5 * k), 0.36 - 0.11 * k), (s * (124 + 4 * k), 0.17 - 0.08 * k), ('xyz', s * 0.08, -0.05, 0.78)], 0.135, 0.06, (0.045, 0.09, 0.1, 0.13), root=0.5, tip=0.4, belly=0.5, ridges=2)
    for k in range(5):
        a = 148 + 16 * k
        S.clump([(a, -0.38), (a + (180 - a) * 0.4, -0.22), ('xyz', 0, -0.08, 0.77)], 0.13, 0.05, (0.04, 0.09, 0.12), root=0.6, tip=0.5, belly=0.5)
    b = np.array([0, -0.05, 0.92])                                                  # the small low knot
    S.blob(b, [0.32, 0.3, 0.3])
    for j in range(6):
        pts = []
        for i in range(6):
            f = i / 5
            t, r = rad(j * 60 + f * 170), 0.19 * cos(rad(-20 + 105 * f))
            pts.append(('xyz', b[0] + r * cos(t), b[1] + r * sin(t), b[2] - 0.05 + 0.2 * sin(rad(-20 + 105 * f))))
        S.clump(pts, 0.085, 0.05, hug=False, root=0.8, tip=0.35, belly=0.4, ridges=2, groove=0.2, out=[0.01, 0.02, 1])
    S.clump([('xyz', 0.12, 0.62, -0.44), (15, 0.6), (25, 0.46), (23, 0.28)], 0.075, 0.045, (0.1, 0.13, 0.1, 0.09), root=0.6, tip=0.06, ridges=1)          # two strands that fall into his face
    S.clump([('xyz', 0.0, 0.63, -0.45), (3, 0.6), (9, 0.42)], 0.06, 0.04, (0.1, 0.12, 0.09), root=0.6, tip=0.06, ridges=1)
    S.clump([('xyz', -0.2, 0.62, -0.42), (-24, 0.59), (-34, 0.44)], 0.06, 0.04, (0.1, 0.11, 0.08), root=0.6, tip=0.08, ridges=1)
    W = Sculpt(res=0.018, k=0.02)
    W.clump([('xyz', cos(rad(a)) * 0.14, -0.05 + sin(rad(a)) * 0.14, 0.79) for a in range(0, 361, 24)], 0.035, 0.035, hug=False, root=1, tip=1, ridges=0, out=[0, 0.01, 1])
    return [S.piece('hair'), W.piece('hat')]


def hood_down(inner):
    def f(p):
        x, y, z = p.T
        if inner:
            return np.maximum(ellipsoid(p, (0, 0.72, 0.74), (0.56, 0.42, 0.24)), y - 0.98 + 0.12 * (x / 0.5) ** 2)
        roll = path(p, [(np.sin(t) * 0.7, 1.12 + 0.07 * np.cos(t) + 0.02 * np.cos(2 * t), np.cos(t) * 0.58) for t in np.linspace(0, 2 * np.pi, 17)], [0.13] * 17, 0.05) - 0.03 * crease(np.arctan2(x, z) * 3.5 + y * 6)
        bag = ellipsoid(p, (0, 0.7, 0.76), (0.64, 0.5, 0.31)) - 0.03 * crease(x * 5 + 0.8 * np.sin(y * 4))
        tip = capsule(p, (0, 0.36, 0.92), (0, -0.12, 1.0), 0.2, 0.05)
        bag = np.maximum(smin(bag, tip, 0.18), -np.maximum(ellipsoid(p, (0, 0.98, 0.72), (0.52, 0.36, 0.22)), 0.62 - y))
        return smin(roll, bag, 0.06)
    return f


if __name__ == '__main__':
    G = (200, 200, 200)
    save({'sable_boy': sable_boy(), 'old_hood': [piece(hood_down(0), (-1.0, -0.25, -0.85), (1.0, 1.42, 1.25), 0.028, G, lambda v, n: 0.96 + 0.05 * noise(v, 2.0, 2)), piece(hood_down(1), (-0.7, 0.2, 0.4), (0.7, 1.1, 1.1), 0.028, G)]})
