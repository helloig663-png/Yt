"""Series 117, long ago (Part 3's flashback): hair and sculpted old-fashioned robes -> shared/sculpt.json. Run from the repo root: python3 stories/series117/old_days.py [name ...]
  eni_braid = the last Enigmata girl: a long plait over her left shoulder, a violet ribbon wound round it
  sable_boy = Mr Sable as a boy: slicked straight back into the same small low knot he still wears, two strands that won't stay put
  old_robe  = [robe skirt, its lining (hips), hood lying on the back, its lining (torso), bell sleeve, its lining (each arm), hem braid (hips), sleeve braid (each arm)]"""
import math
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt
from sdf_sculpt import V, capsule, ellipsoid, noise, path, piece, save, smin

want = sys.argv[1:]
sin, cos, rad = math.sin, math.cos, math.radians
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
crease = lambda u: (1 - np.abs(np.sin(u))) ** 2.2


def line(front, side, back, f=42, sb=70):
    return lambda a: float(np.interp(abs(a), [0, f, sb, 105, 140, 180], [front, front, side, side, back, back]))


def braid():
    S = Sculpt(seed=4)
    S.cap(line(0.46, -0.1, -0.48, f=36, sb=60), th=0.05)
    S.blob([0, 0.54, 0.08], [1.22, 0.62, 1.16])
    S.blob([-0.08, -0.1, 0.34], [1.24, 1.0, 0.74])
    for s in (-1, 1):                                                              # from the middle parting: down over the temples and back behind the ears
        for k in range(6):
            z = -0.47 + 0.15 * k
            S.clump([('xyz', s * 0.015, 0.65, z), (s * (22 + 15 * k), 0.62, 0.1), (s * (46 + 15 * k), 0.42 - 0.02 * k, 0.1), (s * (70 + 14 * k), 0.1 - 0.05 * k), (s * (92 + 13 * k), -0.2 - 0.03 * k)],
                    0.165, 0.072, (0.07, 0.13, 0.12, 0.11, 0.09), root=0.5, tip=0.35, belly=0.5, ridges=3)
        S.clump([(s * 34, 0.56), (s * 52, 0.34), (s * 60, 0.02, 0.03), (s * 57, -0.32, 0.07), (s * 50, -0.62, 0.11), (s * 53, -0.8, 0.13)], 0.085, 0.05, (0.08, 0.12, 0.09, 0.09, 0.1, 0.1), tip=0.08)   # a long strand framing the cheek
    for k in range(9):                                                             # the back, gathered round to her left shoulder
        a = -(250 - k * 17)
        S.clump([(a, 0.4, 0.06), (a + 4, 0.0, 0.1), (a + 18, -0.34, 0.12), ('xyz', -0.62, -0.62, 0.05)], 0.16, 0.075, (0.06, 0.11, 0.12, 0.12), root=0.6, tip=0.45, belly=0.5)
    track = [(0, -0.6, -0.3, 0.1), (0.12, -0.64, -0.4, -0.25), (0.26, -0.68, -0.52, -0.66), (0.38, -0.68, -0.76, -0.84), (1, -0.62, -2.15, -0.8)]
    at = lambda f: np.array([np.interp(f, [q[0] for q in track], [q[j] for q in track]) for j in (1, 2, 3)])
    n = 17
    for k in range(n):                                                             # the plait: fat strands crossing left and right
        s, f0, f1 = 1 if k % 2 else -1, k / n, min(1, (k + 1.9) / n)
        p0, p1 = at(f0), at(f1)
        t = p1 - p0; t /= np.linalg.norm(t)
        up = np.array([0, 0.45, -1.0]) if f0 > 0.3 else np.array([0.1, 1.0, -0.2])
        side = np.cross(t, up); side /= np.linalg.norm(side); up = np.cross(side, t)
        w = 0.155 * (1 - 0.42 * f0)
        S.clump([('xyz', *(p0 + s * side * w * 0.95)), ('xyz', *((p0 * 0.6 + p1 * 0.4) + s * side * w * 0.62 + up * 0.05)), ('xyz', *(p1 - s * side * w * 0.5 - up * 0.01))], w, 0.085 * (1 - 0.35 * f0), hug=False, root=0.55, tip=0.4, belly=0.45, ridges=2, groove=0.16, out=list(up))
    end = at(1.0)
    for k in range(5):                                                             # the loose brush at the end
        d = (k - 2) * 0.05
        S.clump([('xyz', *end), ('xyz', end[0] + d, end[1] - 0.16, end[2] - 0.02), ('xyz', end[0] + d * 1.7, end[1] - 0.34 - 0.04 * (k % 2), end[2])], 0.06, 0.05, hug=False, root=0.9, tip=0.1, belly=0.4, out=[d, 0, -1])
    W = Sculpt(res=0.018, k=0.02)                                                    # a violet ribbon wound round the plait in three places, a small bow at its end
    for f in (0.1, 0.42, 0.7):
        c, q1 = at(f), at(min(1, f + 0.04))
        ax = q1 - c; ax /= np.linalg.norm(ax)
        e1 = np.cross(ax, [0.3, 0.2, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
        w = 0.155 * (1 - 0.42 * f)
        W.clump([('xyz', *(c + e1 * cos(rad(a)) * w * 1.5 + e2 * sin(rad(a)) * w * 1.18)) for a in range(0, 361, 24)], 0.05, 0.035, hug=False, root=1, tip=1, ridges=0, out=list(ax + np.array([0.01, 0.0, 0.0])))
    W.clump([('xyz', end[0] + cos(rad(a)) * 0.115, end[1] + 0.03, end[2] + sin(rad(a)) * 0.1) for a in range(0, 361, 24)], 0.05, 0.04, hug=False, root=1, tip=1, ridges=0, out=[0.01, 1, 0])
    o = np.array([end[0], end[1] + 0.03, end[2] - 0.12])
    q = lambda x, y, z=0.0: ('xyz', o[0] + x, o[1] + y, o[2] + z)
    for t in (-1, 1):
        W.clump([q(0, 0), q(t * 0.1, 0.06, -0.03), q(t * 0.2, 0.06, 0.0)], 0.09, 0.035, hug=False, root=0.3, tip=0.55, belly=0.75, ridges=1, groove=0.3, out=[0, 0, -1])
        W.clump([q(0, 0), q(t * 0.07, -0.14, -0.01), q(t * 0.12, -0.3, 0.0)], 0.045, 0.02, hug=False, root=0.5, tip=0.6, belly=0.8, ridges=1, groove=0.3, out=[0, 0, -1])
    return [S.piece('hair'), W.piece('hat')]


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


# ---- the robes
def ring4(x, z, rx, rz):
    """a rounded rectangle seen from above (the blocky body has to fit inside)"""
    return ((np.abs(x / rx) ** 4 + np.abs(z / rz) ** 4) ** 0.25 - 1) * np.minimum(rx, rz)


def robe(inner):
    off, th, low = (0.06, 0.03, -1.76) if inner else (0.0, 0.055, -1.8)

    def f(p):
        x, y, z = p.T
        u = np.clip((0.16 - y) / 1.96, 0, 1)
        a = np.arctan2(x, -z)
        d = ring4(x, z, 1.15 + 0.4 * u ** 1.1, 0.67 + 0.42 * u ** 1.1) - 0.07 * u * crease(a * 4.5 + 0.5 * np.sin(y * 1.6)) + 0.03 * u * np.sin(a * 9 + 1) + off
        d = np.maximum(d, -(d + th))
        d = np.maximum(d, np.maximum(low + 0.03 * np.sin(a * 5) - y, y - 0.16))
        return np.maximum(d, -np.maximum(np.maximum(np.abs(x) - 0.03 - 0.34 * np.clip(-y - 0.25, 0, 2) ** 1.2, z), y + 0.2) * 0.7) * 0.9       # open in front
    return f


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


def bell(inner):
    off, th, low = (0.05, 0.03, 0.0) if inner else (0.0, 0.05, -0.03)

    def f(p):
        x, y, z = p.T
        v = np.clip((1.05 - y) / 1.08, 0, 1)
        r = 0.585 + 0.2 * v ** 1.7
        a = np.arctan2(x, z)
        d = ring4(x, z, r, r) - 0.03 * v * crease(a * 4 + 0.8 * np.sin(y * 3)) - 0.02 * crease(y * 7 + np.cos(a)) * sm(0.2, 0.7, v) + off
        d = np.maximum(d, -np.maximum(d + th, y - 1.0))
        return np.maximum(d, np.maximum(low - y, y - (0.94 if inner else 1.05))) * 0.9
    return f


def hem(p):
    """a band of violet braid just above the robe's hem"""
    x, y, z = p.T
    u = np.clip((0.16 - y) / 1.96, 0, 1)
    a = np.arctan2(x, -z)
    d = ring4(x, z, 1.15 + 0.4 * u ** 1.1, 0.67 + 0.42 * u ** 1.1) - 0.07 * u * crease(a * 4.5 + 0.5 * np.sin(y * 1.6)) + 0.03 * u * np.sin(a * 9 + 1)
    e = np.maximum(np.maximum(d - 0.022, -(d + 0.03)), np.abs(y + 1.58 - 0.03 * np.sin(a * 5)) - 0.055)
    return np.maximum(e, -np.maximum(np.maximum(np.abs(x) - 0.05 - 0.34 * np.clip(-y - 0.25, 0, 2) ** 1.2, z), y + 0.2) * 0.7) * 0.9


def cuff(p):
    """the same braid round the wide sleeve"""
    x, y, z = p.T
    v = np.clip((1.05 - y) / 1.08, 0, 1)
    r = 0.585 + 0.2 * v ** 1.7
    a = np.arctan2(x, z)
    d = ring4(x, z, r, r) - 0.03 * v * crease(a * 4 + 0.8 * np.sin(y * 3))
    return np.maximum(np.maximum(d - 0.022, -(d + 0.03)), np.abs(y - 0.12) - 0.05) * 0.9


weave = lambda seed: (lambda v, n: 0.96 + 0.05 * noise(v, 2.0, seed) + 0.025 * np.sin((v[:, 0] + v[:, 2]) * 90) * np.sin(v[:, 1] * 90))
G = (200, 200, 200)
JOBS = {
    'eni_braid': braid, 'sable_boy': sable_boy,
    'old_robe': lambda: [piece(robe(0), (-1.75, -1.9, -1.3), (1.75, 0.22, 1.3), 0.034, G, weave(1)), piece(robe(1), (-1.75, -1.9, -1.3), (1.75, 0.22, 1.3), 0.034, G),
                         piece(hood_down(0), (-1.0, -0.25, -0.85), (1.0, 1.42, 1.25), 0.028, G, weave(2)), piece(hood_down(1), (-0.7, 0.2, 0.4), (0.7, 1.1, 1.1), 0.028, G),
                         piece(bell(0), (-0.95, -0.12, -0.95), (0.95, 1.12, 0.95), 0.028, G, weave(3)), piece(bell(1), (-0.95, -0.12, -0.95), (0.95, 1.12, 0.95), 0.028, G),
                         piece(hem, (-1.78, -1.75, -1.32), (1.78, -1.4, 1.32), 0.03, G), piece(cuff, (-0.95, 0.0, -0.95), (0.95, 0.24, 0.95), 0.026, G)],
}
if __name__ == '__main__':
    out = {}
    for k, f in JOBS.items():
        if not want or k in want:
            print(k); out[k] = f()
    save(out)
