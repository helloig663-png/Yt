"""Story 17 "One Hug Keeps You Warm for a Year" hair -> shared/hair.json.   python3 stories/17_one_hug/new_hair.py [name ...]
  finch_mane   Mr Finch: silver hair combed back in waves, a huge soft beard with a curled mustache (young Mr Finch: the same in brown)
  mom_star     Mom: dark wavy hair to her shoulders, parted on the side, a yellow star clip
  girl_star    Mom when she was six: two short bunches, a fringe, the same yellow star clip
  swim_cap     the teacher: a turquoise swimming cap with rubber daisies, goggles pushed up
  bear_hair    her husband: a shaggy brown mop with two round tufts like bear ears, and a beard up to his eyes"""
import math
import multiprocessing as mp
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt, polar, save
from sdf_sculpt import V, box, capsule, ellipsoid, piece, smax, smin

want = sys.argv[1:]
sin, cos, rad = math.sin, math.cos, math.radians


def line(front, side, back, f=42, sb=70):
    return lambda a: float(np.interp(abs(a), [0, f, sb, 105, 140, 180], [front, front, side, side, back, back]))


def star(c, r, tilt, c2=(250, 206, 60)):
    """a little five-pointed clip lying on the hair at c, looking along (-z)"""
    def f(p):
        q = p - V(*c); a = np.arctan2(q[:, 0], q[:, 1]) + rad(tilt); d = np.hypot(q[:, 0], q[:, 1]); k = np.abs(((a / (2 * np.pi / 5)) % 1) - 0.5) * 2
        return np.maximum((d - r * (0.52 + 0.48 * k ** 1.4)) * 0.6, np.abs(q[:, 2]) - 0.045)
    return piece(f, tuple(np.array(c) - r - 0.05), tuple(np.array(c) + r + 0.05), 0.011, list(c2))


def beard(S, top=-0.4, low=-1.0, n=17, wide=82, w=0.15, puff=0.13, seed=0):
    """from the sideburns round the chin; the mouth stays free above 'top'"""
    R = np.random.default_rng(seed)
    S.blob([0, (top + low) / 2 - 0.02, -0.36], [0.98, abs(low - top) + 0.16, 0.62])
    for row, (r0, dy) in enumerate(((0.62, 0.0), (0.7, -0.14), (0.74, -0.28))):
        for k in range(n):
            a = -wide + 2 * wide * k / (n - 1); f = 1 - (abs(a) / wide) ** 2.2                     # f: 1 at the chin, 0 at the ears
            y0 = (0.16 if row == 0 else 0.0) * (1 - f) + top * f + dy * (0.4 + 0.6 * f); y1 = y0 - 0.2 - 0.3 * f - 0.05 * R.uniform(0, 1)
            y1 = max(y1, low + 0.12 * (1 - f) * 3); p0, p1 = polar(a, y0, r0 - 0.02), polar(a * 0.86, y1, r0 + puff * (0.4 + f) - 0.05 * row)
            m = (p0 + p1) / 2 + polar(a, 0, 0.07); S.clump([('xyz', *p0), ('xyz', *m), ('xyz', *(p1 + [0.03 * R.uniform(-1, 1), 0, 0]))], w, w * 0.62, hug=False, root=0.7, tip=0.25, belly=0.5, ridges=3, groove=0.2, out=list(polar(a, 0.1, 1)))


def stache(S, y=-0.05, curl=True, w=0.12):
    for s in (-1, 1):
        S.clump([('xyz', s * 0.02, y + 0.03, -0.63), ('xyz', s * 0.17, y + 0.04, -0.68), ('xyz', s * 0.34, y - 0.04, -0.62), ('xyz', s * 0.5, y + (0.05 if curl else -0.14), -0.52)] + ([('xyz', s * 0.53, y + 0.17, -0.5)] if curl else []), w, w * 0.8, hug=False, root=0.7, tip=0.2, belly=0.5, ridges=3, groove=0.2, out=[0.02, 0.1, -1])


def crown(S, top, y0, n=20, a0=60, w=0.17, drop=0.0, r=0.1):
    """strands from the crown down over the sides and the back: no bare helmet"""
    T = np.array(top)
    for k in range(n):
        a = a0 + (360 - 2 * a0) * k / (n - 1); u = polar(a, 0.6, 0.5); v = polar(a, 0.36, 0.7); S.clump([('xyz', *(T + (u - T) * 0.08)), ('xyz', *(T * 0.45 + u * 0.55 + [0, 0.13, 0])), ('xyz', *v), ('xyz', *(polar(a + 3, y0, 0.71 + drop)))], w, 0.07, hug=False, root=0.35, tip=0.55, belly=0.5, ridges=3, groove=0.22, out=list(polar(a, 0.7, 1)))


def finch():
    S = Sculpt(res=0.024, seed=3, k=0.02)
    S.cap(line(0.46, 0.02, -0.46, f=38, sb=60), th=0.05); S.blob([0, 0.5, 0.08], [1.42, 0.8, 1.42]); crown(S, (0, 0.92, 0.1), 0.06, a0=74); [S.blob([q * 0.42, 0.56, -0.1], [0.44, 0.5, 0.84]) for q in (-1, 1)]      # (filled: a gap was left between the waves and the sides, black in close-ups)
    for k in range(9):                                                         # waves combed back from the forehead
        x = -0.46 + 0.115 * k; b = 0.05 * math.cos(k * 1.7)
        S.clump([('xyz', x * 0.9, 0.44 + 0.1 * (1 - (x / 0.55) ** 2), -0.58 + 0.34 * x * x), ('xyz', x, 0.82 - 0.4 * x * x + b, -0.5), ('xyz', x * 1.06, 0.86 - 0.42 * x * x - b, -0.1), ('xyz', x * 0.98, 0.7 - 0.36 * x * x, 0.34), ('xyz', x * 0.92, 0.42, 0.56), ('xyz', x * 0.86, 0.06, 0.64)], 0.17, 0.12, hug=False, root=0.6, tip=0.5, belly=0.45, ridges=3, groove=0.2, out=[0, 1, -0.1])
    for s in (-1, 1):
        for k in range(8):                                                     # sides swept back over the ears
            y = 0.44 - 0.11 * k; S.clump([(s * 62, y + 0.06, 0.05), (s * 92, y, 0.12), (s * 124, y - 0.06, 0.12), (s * 152, y - 0.16, 0.07)], 0.13, 0.07, (0.05, 0.1, 0.1, 0.06), root=0.6, tip=0.35, belly=0.5)
    for k in range(9):
        a = 128 + 13 * k; S.clump([(a, 0.3, 0.07), (a, 0.0, 0.1), (a + 4, -0.42, 0.07)], 0.15, 0.07, (0.06, 0.1, 0.07), root=0.7, tip=0.3, belly=0.45)
    B = Sculpt(res=0.022, seed=4, k=0.02); beard(B, low=-0.84, puff=0.09); stache(B)
    return [S.piece('hair'), B.piece('hair')]


def bear():
    S = Sculpt(res=0.026, seed=9, k=0.022); R = np.random.default_rng(5)
    S.cap(line(0.36, -0.1, -0.48, f=40, sb=60), th=0.08); S.blob([0, 0.52, 0.04], [1.5, 0.9, 1.44])
    for s in (-1, 1):                                                          # the two round tufts
        S.blob([s * 0.5, 0.98, 0.0], [0.46, 0.46, 0.3]); [S.clump([('xyz', s * 0.5 + 0.1 * cos(q), 0.96 + 0.1 * sin(q), -0.02), ('xyz', s * 0.5 + 0.24 * cos(q), 0.98 + 0.24 * sin(q), -0.06 + 0.1 * (int(q) % 2)), ('xyz', s * 0.5 + 0.3 * cos(q), 0.98 + 0.3 * sin(q), 0.04)], 0.13, 0.09, hug=False, root=0.7, tip=0.3, belly=0.4, out=[0, 0.1, -1]) for q in np.linspace(0, 5.6, 8)]
    for k in range(13):                                                        # shaggy fringe
        a = -60 + 10 * k; S.clump([(a, 0.66, 0.07), (a, 0.46, 0.13), (a + 8 * R.uniform(-1, 1), 0.31 + 0.06 * (k % 2), 0.11)], 0.15, 0.08, (0.08, 0.13, 0.1), root=0.7, tip=0.2, belly=0.5)
    crown(S, (0, 0.95, 0.0), 0.2, a0=50, r=0.12)
    for k in range(46):
        a = -178 + 7.8 * k
        if abs(a) < 52: continue
        y = 0.5 - 0.3 * (k % 4) * 0.9; S.clump([(a, y, 0.07), (a + 4, y - 0.16, 0.14), (a + 10 * R.uniform(-1, 1), y - 0.36, 0.11)], 0.16, 0.08, (0.08, 0.13, 0.1), root=0.7, tip=0.2, belly=0.5)
    B = Sculpt(res=0.024, seed=6, k=0.022); beard(B, top=-0.5, low=-1.2, wide=88, w=0.17, puff=0.2, seed=2); stache(B, y=0.0, curl=False, w=0.12)
    for s in (-1, 1): [B.clump([(s * (46 + 9 * k), 0.12 - 0.05 * k, 0.04), (s * (40 + 9 * k), -0.12, 0.1), (s * (36 + 9 * k), -0.34, 0.12)], 0.13, 0.08, (0.05, 0.1, 0.12), root=0.6, tip=0.3, belly=0.5) for k in range(4)]
    return [S.piece('hair'), B.piece('hair')]


def mom():
    S = Sculpt(res=0.024, seed=11, k=0.02)
    S.cap(line(0.42, -0.04, -0.46, f=40, sb=62), th=0.06); S.blob([0, 0.5, 0.06], [1.38, 0.8, 1.38]); crown(S, (0.3, 0.9, 0.0), 0.1, a0=46, n=24)
    for k in range(9):                                                         # the long side fringe, from the parting on her right (+x) to her left cheek
        z = -0.62 + 0.09 * k; S.clump([('xyz', 0.34, 0.8 - 0.03 * k, z * 0.86), ('xyz', 0.0, 0.84, z - 0.03), ('xyz', -0.38, 0.62 - 0.02 * k, z * 0.94), ('xyz', -0.62, 0.22, z * 0.62), ('xyz', -0.66, -0.16, z * 0.4)], 0.16, 0.09, hug=False, root=0.55, tip=0.35, belly=0.45, ridges=3, groove=0.2, out=[-0.2, 1, -0.5])
    for k in range(5):
        z = -0.5 + 0.13 * k; S.clump([('xyz', 0.34, 0.8, z * 0.9), ('xyz', 0.56, 0.58, z * 0.9), ('xyz', 0.66, 0.2, z * 0.6)], 0.15, 0.08, hug=False, root=0.6, tip=0.4, belly=0.45, out=[0.7, 0.7, -0.2])
    for s in (-1, 1):                                                          # soft waves down to the shoulders
        for k in range(9):
            a = s * (64 + 13.5 * k); w = 0.05 * (1 if k % 2 else -1); S.clump([(a, 0.36, 0.08), (a + 3, 0.0, 0.14 + w), (a - 3, -0.34, 0.12 - w), (a + 4, -0.68, 0.16 + w), (a, -0.92 + 0.05 * (k % 3), 0.1)], 0.17, 0.09, (0.08, 0.13, 0.12, 0.14, 0.1), root=0.6, tip=0.3, belly=0.5, ridges=3, groove=0.2)
    return [S.piece('hair'), star((0.44, 0.44, -0.67), 0.16, 12)]


def girl():
    S = Sculpt(res=0.022, seed=12, k=0.018)
    S.cap(line(0.36, -0.02, -0.44, f=42, sb=62), th=0.05); S.blob([0, 0.5, 0.04], [1.3, 0.76, 1.32]); crown(S, (0, 0.88, 0.0), 0.26, a0=40, n=24, w=0.15)
    for k in range(9):                                                         # straight fringe
        a = -40 + 10 * k; S.clump([(a, 0.68, 0.07), (a, 0.46, 0.1), (a * 1.04, 0.2 + 0.03 * (k % 2), 0.06)], 0.13, 0.05, (0.08, 0.1, 0.06), root=0.7, tip=0.35, belly=0.45)
    for s in (-1, 1):
        for k in range(9):                                                     # combed to the bunches
            a = s * (54 + 15 * k); S.clump([(a, 0.5 - 0.02 * k, 0.06), (a + s * 4, 0.24, 0.08), ('xyz', s * 0.66, 0.3, 0.1)], 0.14, 0.06, hug=False, root=0.7, tip=0.35, belly=0.4, out=list(polar(a, 0.2, 1)))
        c = np.array([s * 0.86, 0.26, 0.08]); S.blob(c, [0.4, 0.46, 0.4])
        for k in range(9):
            q = k * 0.698; e = np.array([0.3 * s, cos(q) * 0.3, sin(q) * 0.3]); S.clump([('xyz', *(c - [s * 0.14, 0, 0])), ('xyz', *(c + e * 0.7)), ('xyz', *(c + e * [1.5, 1.1, 1.1] - [0, 0.2, 0]))], 0.14, 0.09, hug=False, root=0.5, tip=0.2, belly=0.6, ridges=2, groove=0.2, out=[s, 0.2, -0.1])
    tie = [piece(lambda p, s=s: np.hypot(np.hypot(p[:, 1] - 0.28, p[:, 2] - 0.09) - 0.1, p[:, 0] - s * 0.68) - 0.05, (s * 0.68 - 0.1, 0.1, -0.1), (s * 0.68 + 0.1, 0.46, 0.28), 0.012, [214, 50, 56]) for s in (-1, 1)]
    return [S.piece('hair'), star((0.36, 0.52, -0.64), 0.16, 12)] + tie


def swim():
    capf = lambda p: np.maximum(np.maximum(ellipsoid(p, (0, 0.2, 0.03), (0.76, 0.76, 0.78)), 0.2 + 0.32 * np.clip(-p[:, 2], 0, 1) - 0.5 * np.clip(p[:, 2], 0, 1) - p[:, 1]), -ellipsoid(p, (0, 0.18, 0.03), (0.68, 0.7, 0.7)))
    out = [piece(capf, (-0.85, -0.4, -0.85), (0.85, 1.05, 0.9), 0.02, [60, 190, 190])]
    rim = lambda p: np.hypot(np.hypot(p[:, 0] / 0.98, p[:, 2]) - 0.74, p[:, 1] - 0.2 - 0.32 * np.clip(-p[:, 2], 0, 1) + 0.5 * np.clip(p[:, 2], 0, 1)) - 0.045
    out.append(piece(rim, (-0.85, -0.35, -0.85), (0.85, 0.6, 0.9), 0.016, [250, 250, 248]))
    for x, y, z, c in ((-0.34, 0.78, -0.46, (250, 210, 80)), (0.3, 0.86, -0.3, (250, 130, 160)), (0.0, 0.92, 0.12, (250, 250, 246)), (-0.56, 0.62, 0.1, (250, 130, 160)), (0.62, 0.52, 0.12, (250, 250, 246)), (0.2, 0.7, 0.55, (250, 210, 80))):
        n = np.array([x, y - 0.2, z]); n /= np.linalg.norm(n); u = np.cross([0.1, 1, 0.2], n); u /= np.linalg.norm(u); v = np.cross(n, u); o = np.array([0, 0.2, 0.03]) + n * 0.78; F = Sculpt(res=0.016, k=0.012, seed=1)
        for k in range(6):
            e = u * cos(k * 1.047) + v * sin(k * 1.047); F.clump([('xyz', *o), ('xyz', *(o + e * 0.09 + n * 0.03)), ('xyz', *(o + e * 0.19))], 0.09, 0.03, hug=False, root=0.5, tip=0.7, belly=0.65, ridges=1, groove=0.3, out=list(n))
        out += [F.piece(list(c)), {'shape': 'ball', 'size': [0.12, 0.12, 0.12], 'pos': [round(float(q), 3) for q in o + n * 0.05], 'c': [250, 170, 60]}]
    for s in (-1, 1):                                                          # goggles pushed up on the forehead
        out.append(piece(lambda p, s=s: np.maximum(np.abs(np.hypot((p[:, 0] - s * 0.2) / 1.15, p[:, 1] - 0.6 + 0.0) - 0.135) - 0.035, np.abs(p[:, 2] + 0.74 - 0.2 * (p[:, 1] - 0.6)) - 0.07), (s * 0.2 - 0.25, 0.4, -0.9), (s * 0.2 + 0.25, 0.8, -0.58), 0.012, [240, 90, 60]))
        out.append({'shape': 'ball', 'size': [0.27, 0.24, 0.07], 'pos': [s * 0.2, 0.6, -0.76], 'c': [80, 120, 160]})
    return out


ALL = {'finch_mane': finch, 'mom_star': mom, 'girl_star': girl, 'swim_cap': swim, 'bear_hair': bear}


def run(n):
    return n, ALL[n]()


if __name__ == '__main__':
    with mp.Pool(4) as pool:
        out = dict(pool.map(run, want or list(ALL), chunksize=1))
    save(out)
