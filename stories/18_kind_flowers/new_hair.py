"""Story 18 "Kind Flowers" hair -> shared/hair.json.   python3 stories/18_kind_flowers/new_hair.py [name ...]
  moss_hat     Mr Moss: a battered wide felt hat, long grey strands to the collar, eyebrows like two hedges, a mustache that hangs down past his chin
  moss_kind    the same, his eyebrows raised: the end (fresh flowers are stuck in the hat band as a prop)
  moss_bare    without the hat (ill at home): thin on top, strands everywhere
  bell_swirl   Mrs Bell: her hair whipped up like icing on a cupcake, a pink scarf round it, a cherry on top
  teach_afro   the teacher: a big round afro, a pencil stuck in it
  tim_cap      Tim: an orange cap worn backwards, red tufts poking out everywhere"""
import math
import multiprocessing as mp
import sys

import numpy as np

sys.path[:0] = ['tools', 'stories/17_one_hug']
want = sys.argv[1:]; sys.argv = sys.argv[:1]
from hair_sculpt import Sculpt, polar, save  # noqa: E402
from sdf_sculpt import V, box, capsule, ellipsoid, piece, smax, smin  # noqa: E402
from new_hair import line, crown  # noqa: E402

sin, cos, rad = math.sin, math.cos, math.radians
FELT, BAND = [64, 62, 58], [112, 70, 46]


def face_hair(kind=False):
    """eyebrows and mustache: their own piece, so they stay when the hat goes"""
    B = Sculpt(res=0.018, seed=5, k=0.014); R = np.random.default_rng(4)
    for s in (-1, 1):
        B.blob([s * 0.27, 0.235 + 0.06 * kind, -0.64], [0.4, 0.13, 0.12])
        for k in range(8):                                                     # a hedge over each eye, low in the middle: he always looks cross
            x = 0.09 + 0.055 * k; y = 0.32 - 0.016 * k + 0.006 * (k - 3.5) ** 2 * -0.6 if kind else 0.2 + 0.014 * k; B.clump([('xyz', s * x, y, -0.64), ('xyz', s * (x + 0.05), y + 0.06, -0.72), ('xyz', s * (x + 0.11 + 0.02 * R.uniform()), y + 0.045 + 0.05 * R.uniform(-1, 1), -0.72 + 0.01 * k)], 0.062, 0.05, hug=False, root=0.7, tip=0.15, belly=0.45, ridges=2, groove=0.22, out=[0, 0.3, -1])
        for k in range(5):                                                     # the mustache: falls over the corners of the mouth and hangs free below the chin
            B.clump([('xyz', s * (0.03 + 0.03 * k), -0.06 - 0.012 * k, -0.66), ('xyz', s * (0.2 + 0.05 * k), -0.1 - 0.015 * k, -0.71), ('xyz', s * (0.34 + 0.025 * k), -0.34, -0.65), ('xyz', s * (0.36 + 0.02 * k), -0.62, -0.62), ('xyz', s * (0.335 + 0.03 * k), -0.84 + 0.05 * k, -0.6)], 0.1, 0.075, hug=False, root=0.6, tip=0.15, belly=0.35, ridges=3, groove=0.22, out=[0.15 * s, 0.1, -1])
    return B.piece('hair')


def strands(S, top=0.3, hat=True):
    R = np.random.default_rng(8)
    for s in (-1, 1):
        for k in range(12):
            a = s * (60 + 10.5 * k); w = 7 * R.uniform(-1, 1); S.clump([(a, top, 0.05), (a + w * 0.4, -0.05, 0.12), (a + w, -0.42, 0.1), (a + w * 1.5, -0.78 - 0.16 * R.uniform(), 0.13 + 0.06 * R.uniform())], 0.13, 0.07, (0.05, 0.1, 0.1, 0.13), root=0.7, tip=0.12, belly=0.4, ridges=3, groove=0.22)


def hat(flowers=False):
    tl = lambda p: np.stack([p[:, 0], p[:, 1] - 0.13 + 0.17 * p[:, 2], p[:, 2] - 0.05], 1)                          # pushed up and back a little: his eyebrows need room
    def crownf(p):
        q = p - V(0.0, 0.66, 0.02); ang = np.arctan2(q[:, 2], q[:, 0]); r = np.hypot(q[:, 0], q[:, 2] * 0.94); h = q[:, 1]
        R0 = 0.735 - 0.16 * np.clip(h, 0, 1) + 0.018 * np.sin(ang * 3 + 1) + 0.012 * np.sin(ang * 7); dent = 0.2 * np.exp(-((q[:, 0] - 0.02) / 0.2) ** 2 - ((q[:, 2] + 0.05) / 0.42) ** 2)      # a pinched, tired crown
        return np.maximum(np.maximum(r - R0, h - (0.62 - dent + 0.03 * np.sin(ang * 2))), -h - 0.36)
    def brim(p):
        ang = np.arctan2(p[:, 2], p[:, 0]); r = np.hypot(p[:, 0], p[:, 2]); wave = 0.07 * np.sin(ang * 2 + 0.6) + 0.045 * np.sin(ang * 3 + 2.0) + 0.02 * np.sin(ang * 7); droop = -0.2 * np.clip(r - 0.72, 0, 1) ** 1.3 * (1 + 0.5 * np.sin(ang + 1.2))
        y0 = 0.47 + wave * np.clip((r - 0.7) / 0.5, 0, 1) + droop; edge = 1.3 + 0.05 * np.sin(ang * 3) + 0.02 * np.sin(ang * 11)
        return np.maximum(np.maximum(np.abs(p[:, 1] - y0) - 0.034, r - edge), 0.66 - r) * 0.8
    f = lambda p: smin(crownf(tl(p)), brim(tl(p)), 0.06) * 0.95
    band = lambda p: np.maximum(np.abs(crownf(tl(p)) - 0.012) - 0.024, np.abs(tl(p)[:, 1] - 0.62 - 0.008 * np.sin(p[:, 0] * 20)) - 0.075)
    out = [piece(f, (-1.44, 0.0, -1.44), (1.44, 1.66, 1.5), 0.025, FELT), piece(band, (-0.86, 0.5, -0.84), (0.86, 1.06, 0.92), 0.018, BAND)]
    out.append(piece(lambda p: np.maximum(np.maximum(np.abs(crownf(tl(p)) - 0.01) - 0.02, p[:, 2]), np.maximum(np.abs(p[:, 0] - 0.34 + 0.12 * (p[:, 1] - 1.14)) - 0.11, np.abs(p[:, 1] - 1.16) - 0.1)), (0.18, 1.02, -0.8), (0.52, 1.3, -0.4), 0.014, [104, 92, 66]))                       # a patch sewn on
    return out


def moss(kind=False, bare=False):
    S = Sculpt(res=0.022, seed=3, k=0.018); S.cap(line(0.5, 0.02, -0.5, f=44, sb=64), th=0.04)
    if bare:
        strands(S, 0.42); R = np.random.default_rng(12); S.blob([0, 0.48, 0.05], [1.3, 0.78, 1.3]); crown(S, (0.05, 0.86, 0.05), 0.3, a0=24, n=28, w=0.12)
        for k in range(9): a = -44 + 11 * k; S.clump([('xyz', 0.05, 0.84, -0.02), (a, 0.66, 0.06), (a + 9 * R.uniform(-1, 1), 0.46 + 0.05 * R.uniform(-1, 1), 0.1)], 0.085, 0.045, (0.04, 0.07, 0.1), root=0.5, tip=0.1, belly=0.45, ridges=2, groove=0.2)      # thin, damp, a few strands on his forehead
        for k in range(5): x = -0.3 + 0.15 * k; S.clump([('xyz', x, 0.8, 0.02), ('xyz', x * 1.2 + 0.05, 0.96, 0.1 + 0.05 * k), ('xyz', x * 1.5 + 0.12 * R.uniform(-1, 1), 1.04 + 0.05 * R.uniform(), 0.3)], 0.05, 0.03, hug=False, root=0.6, tip=0.1, belly=0.4, out=[0, 1, 0])
        return [S.piece('hair'), face_hair(True)]
    strands(S); return [S.piece('hair'), face_hair(kind)] + hat()


def bell():
    S = Sculpt(res=0.022, seed=6, k=0.018); S.cap(line(0.46, 0.06, -0.42, f=42, sb=62), th=0.06); S.blob([0, 0.46, 0.04], [1.36, 0.86, 1.36])
    for k in range(26):                                                        # everything swept up
        a = k * 360 / 26; y = 0.44 if min(a, 360 - a) < 50 else (0.1 if min(a, 360 - a) < 95 else -0.34); S.clump([(a, y, 0.05), (a + 6, 0.42, 0.12), ('xyz', 0.42 * sin(rad(a + 14)), 0.9, -0.42 * cos(rad(a + 14)))], 0.15, 0.07, hug=False, root=0.5, tip=0.5, belly=0.45, ridges=3, groove=0.2, out=list(polar(a, 0.4, 1)))
    P = []
    for k in range(64):                                                        # the swirl of icing: three turns, smaller and smaller, a little peak
        u = k / 63; a = u * math.tau * 3.15; r = 0.44 * (1 - u) ** 0.85 + 0.01; P.append(('xyz', r * sin(a), 0.98 + 0.74 * u ** 0.95, -r * cos(a)))
    S.blob([0, 1.06, 0], [0.8, 0.5, 0.8]); S.blob([0, 1.32, 0], [0.5, 0.5, 0.5])
    S.clump(P, 0.25, 0.2, hug=False, root=0.95, tip=0.18, belly=0.06, ridges=4, groove=0.16, out=[0, 1, 0.01])
    scarf = lambda p: np.maximum(np.abs(np.hypot(p[:, 0], (p[:, 2] - 0.01)) - 0.745) - 0.04, np.abs(p[:, 1] - 0.5 - 0.16 * p[:, 2]) - 0.1 + 0.03 * np.sin(np.arctan2(p[:, 2], p[:, 0]) * 9))
    out = [S.piece('hair'), piece(scarf, (-0.85, 0.2, -0.85), (0.85, 0.85, 0.85), 0.018, [244, 120, 150])]
    for s in (-1, 1): out.append(piece(lambda p, s=s: np.maximum(ellipsoid(p, (s * 0.2, 0.52 + 0.02, -0.82), (0.19, 0.13 + 0.0, 0.075)), -(np.hypot(p[:, 0] - s * 0.06, p[:, 1] - 0.54) - 0.0)), (s * 0.2 - 0.25, 0.3, -0.95), (s * 0.2 + 0.25, 0.75, -0.68), 0.014, [244, 120, 150]))
    out += [{'shape': 'ball', 'size': [0.15, 0.17, 0.12], 'pos': [0, 0.535, -0.86], 'c': [222, 92, 126]}, {'shape': 'ball', 'size': [0.24, 0.23, 0.24], 'pos': [0.0, 1.8, 0.0], 'c': [214, 30, 46]}, piece(lambda p: capsule(p, (0, 1.88, 0), (0.1, 2.1, 0.03), 0.018), (-0.06, 1.8, -0.06), (0.18, 2.16, 0.1), 0.01, [84, 130, 60])]
    return out


def teach():
    R = np.random.default_rng(5); n = 620; i = np.arange(n) + 0.5; ph = np.arccos(1 - 2 * i / n); th = math.pi * (1 + 5 ** 0.5) * i; C0, A = np.array([0, 0.36, 0.1]), np.array([1.02, 0.94, 0.98])
    P = C0 + np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1) * A * (0.97 + 0.05 * R.uniform(-1, 1, n))[:, None]; from scipy.spatial import cKDTree; T = cKDTree(P)
    def f(p):
        d = ellipsoid(p, C0, A * 0.96); q, _ = T.query(p); d = smin(d, q - 0.075, 0.03)                                                        # thousands of little curls
        face = np.maximum(np.maximum(p[:, 2] + 0.18, p[:, 1] - 0.4 + 0.25 * np.abs(p[:, 0]) ** 2), np.abs(p[:, 0]) - 0.7); return np.maximum(smax(d, -face, 0.04), -0.5 - p[:, 1] - 0.0)
    out = [{**piece(f, (-1.2, -0.66, -1.05), (1.2, 1.42, 1.25), 0.026, [0, 0, 0]), 'c': 'hair'}]
    a, b = np.array([0.62, 0.72, -0.72]), np.array([1.18, 1.3, 0.1]); u = (b - a) / np.linalg.norm(b - a)
    out += [piece(lambda p: capsule(p, a, b, 0.062), tuple(np.minimum(a, b) - 0.1), tuple(np.maximum(a, b) + 0.1), 0.014, [250, 190, 50]), piece(lambda p: capsule(p, b, b + u * 0.1, 0.066), tuple(b - 0.1), tuple(b + u * 0.1 + 0.1), 0.014, [240, 130, 140])]
    tip = a - u * 0.14; out.append(piece(lambda p: np.linalg.norm(p - (a + np.clip((p - a) @ -u, 0, 0.15)[:, None] * -u), axis=1) - 0.062 * (1 - np.clip((p - a) @ -u, 0, 0.15) / 0.17), tuple(np.minimum(a, tip) - 0.1), tuple(np.maximum(a, tip) + 0.1), 0.012, [236, 200, 150])); out.append({'shape': 'ball', 'size': [0.05, 0.05, 0.05], 'pos': [round(float(q), 3) for q in a - u * 0.15], 'c': [40, 40, 46]})
    return out


def tim():
    S = Sculpt(res=0.022, seed=9, k=0.016); R = np.random.default_rng(3); S.cap(line(0.42, 0.0, -0.42, f=42, sb=62), th=0.05)
    for k in range(7):                                                         # tufts through the gap of the cap and under its rim
        a = -30 + 10 * k; S.clump([(a, 0.5, 0.05), (a * 1.1, 0.42, 0.14), (a * 1.35 + 5 * R.uniform(-1, 1), 0.3 + 0.08 * R.uniform(-1, 1), 0.15)], 0.11, 0.06, (0.05, 0.12, 0.12), root=0.7, tip=0.12, belly=0.4)
    for s in (-1, 1):
        for k in range(8): a = s * (58 + 15 * k); S.clump([(a, 0.24, 0.05), (a + s * 3, 0.04, 0.13), (a + s * (9 + 5 * R.uniform()), -0.22 - 0.1 * (k % 2), 0.17)], 0.13, 0.07, (0.05, 0.11, 0.16), root=0.7, tip=0.12, belly=0.45)
    OR, WH = [244, 120, 40], [250, 246, 236]
    dome = lambda p: np.maximum(np.maximum(ellipsoid(p, (0, 0.3, 0.03), (0.775, 0.62, 0.79)), 0.3 - p[:, 1]), -ellipsoid(p, (0, 0.28, 0.03), (0.69, 0.55, 0.7)))
    gap = lambda p: smax(dome(p), -ellipsoid(p, (0, 0.4, -0.76), (0.34, 0.17, 0.3)), 0.02)
    def bill(p):                                                               # the peak points backwards and bends down at its sides
        q = p - V(0, 0.33, 0.66); y = -0.28 * q[:, 0] ** 2 - 0.1 * np.clip(q[:, 2], 0, 1); return np.maximum(np.abs(q[:, 1] - y) - 0.032, np.hypot(q[:, 0] / 0.64, q[:, 2] / 0.62) - 1) * 0.6
    out = [S.piece('hair'), piece(gap, (-0.85, 0.2, -0.85), (0.85, 1.0, 0.9), 0.02, OR), piece(lambda p: np.maximum(bill(p), -p[:, 2] + 0.6), (-0.7, 0.0, 0.55), (0.7, 0.45, 1.36), 0.018, WH), {'shape': 'ball', 'size': [0.14, 0.08, 0.14], 'pos': [0, 0.92, 0.03], 'c': WH}]
    strap = lambda p: np.maximum(np.abs(np.hypot(p[:, 0], p[:, 2] - 0.03) - 0.755) - 0.026, np.maximum(np.abs(p[:, 1] - 0.34) - 0.05, p[:, 2] + 0.5)); out.append(piece(strap, (-0.6, 0.25, -0.85), (0.6, 0.45, -0.45), 0.014, WH)); return out


ALL = {'moss_hat': moss, 'moss_kind': lambda: moss(kind=True), 'moss_bare': lambda: moss(bare=True), 'bell_swirl': bell, 'teach_afro': teach, 'tim_cap': tim}


def run(n): return n, ALL[n]()


if __name__ == '__main__':
    with mp.Pool(4) as pool: out = dict(pool.map(run, want or list(ALL), chunksize=1))
    save(out)
