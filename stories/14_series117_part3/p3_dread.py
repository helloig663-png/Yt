"""Sculpted horrors for the forest (user: "make the forest more intimidating") -> shared/sculpt_sets.json. Run from the repo root: python3 stories/14_series117_part3/p3_dread.py [name ...]
All stand on y 0, front -Z.
  dread_tree  3 dead trees, 4 units tall: trunks wrung like cloth, bare branches ending in claws, hollows that nearly make a face
  maw         the way in: two trees grown together over the path into a face, the path runs into its open mouth (roots for teeth). 5.2 wide, mouth 2.3 wide
  root_rib    a pair of roots curving up over the trail like ribs, 2 units tall, open at the top
  bramble     2 tangles of thorn vines, about 2.6 long, 0.8 high
  claw_root   a root like a hand crawling over the ground, 2 long"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from sdf_sculpt import V, capsule, ellipsoid, noise, norm, path, piece, save, smax, smin

want = sys.argv[1:]
G = (200, 200, 200)
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def wrung(p, d, seed, amp=0.055, tw=1.5):
    """bark twisted round the trunk like a wrung cloth, split by deep cracks"""
    a = np.arctan2(p[:, 0], p[:, 2]); w = noise(p, 1.9, seed)
    r = np.abs(np.sin(a * 3.0 + tw * p[:, 1] * 2.2 + 1.5 * w + seed)) ** 0.6
    return d - amp * (r - 0.55) - 0.014 * noise(p, 8, seed + 2)


def add_paths(p, d, L, k=0.09):
    """smoothly add many thin rods, each only computed near itself"""
    for pts, r in L:
        g = max(r) + 0.3
        m = np.flatnonzero(((p > np.min(pts, 0) - g) & (p < np.max(pts, 0) + g)).all(1))
        if len(m):
            d[m] = smin(d[m], path(p[m], pts, r, 0.03), k)
    return d


def claw_branch(R, o, a, L, r, rise, droop, top=3.92):
    """a limb that climbs, bends over at a knuckle and ends in four or five long thin fingers hooked downward. Nothing goes above 'top' (the box it is cut from)"""
    c, s = np.cos(a), np.sin(a); u = np.linspace(0, 1, 8)
    P_ = [np.array([o[0] + c * L * q + 0.07 * np.sin(q * 9 + a * 3) * L, min(top - 0.1, o[1] + rise * np.sin(q * 2.3) - droop * q ** 3 + 0.05 * np.sin(q * 11 + a)), o[2] + s * L * q + 0.07 * np.cos(q * 8 + a) * L]) for q in u]
    out = [([tuple(q) for q in P_], [r * (1.0 - 0.72 * q ** 0.9) + 0.012 * (np.sin(q * 14 + a) > 0.6) for q in u])]
    e, q0 = P_[-1], P_[-2]; dr = (e - q0) / np.linalg.norm(e - q0)
    for k in range(R.integers(4, 6)):
        sd = (k - 1.9) * 0.38 + R.uniform(-0.12, 0.12); l = L * R.uniform(0.36, 0.6)
        dx, dz = dr[0] * np.cos(sd) - dr[2] * np.sin(sd), dr[0] * np.sin(sd) + dr[2] * np.cos(sd)
        b = e + np.array([dx * l * 0.42, 0.07 + R.uniform(0, 0.06), dz * l * 0.42]); m = b + np.array([dx * l * 0.3, -l * 0.18, dz * l * 0.3]); t_ = m + np.array([dx * l * 0.12, -l * R.uniform(0.35, 0.6), dz * l * 0.12])
        out.append(([tuple(e), tuple(b), tuple(m), tuple(t_)], [r * 0.3, r * 0.27, r * 0.17, 0.004]))
    for q in (0.3, 0.5, 0.7, 0.85):                                                # broken side twigs, all hooked
        b = np.array([np.interp(q, u, [w[j] for w in P_]) for j in range(3)]); sd = R.choice((-1, 1)); l = L * R.uniform(0.2, 0.42)
        k1 = b + np.array([-s * sd * l * 0.55 + c * 0.08, 0.1, c * sd * l * 0.55 + s * 0.08]); k2 = b + np.array([-s * sd * l + c * 0.16, -0.12 * R.uniform(0.4, 2), c * sd * l + s * 0.16]); k1[1], k2[1] = min(k1[1], top), min(k2[1], top)
        out.append(([tuple(b), tuple(k1), tuple(k2)], [r * 0.34, r * 0.22, 0.004]))
    return out


def dread(seed, lean, limbs, face=True):
    R = np.random.default_rng(seed)
    hs = [-0.12, 0.35, 0.9, 1.5, 2.1, 2.7, 3.2, 3.7]
    trunk = [(lean * h / 3 + 0.13 * np.sin(h * 1.7 + seed), h, 0.13 * np.sin(h * 1.4 + 2 * seed)) for h in hs]
    rr = [0.44, 0.33, 0.27, 0.255, 0.2, 0.15, 0.1, 0.03]
    at = lambda h: np.array([np.interp(h, hs, [q[j] for q in trunk]) for j in range(3)])
    L = []
    for k in range(9):                                                             # roots like fingers dug into the ground
        a = 2 * np.pi * (k + R.uniform(-0.3, 0.3)) / 9; l = R.uniform(0.7, 1.3); c, s = np.cos(a), np.sin(a); b = trunk[1]
        L.append(([(b[0] + c * 0.12, 0.6, b[2] + s * 0.12), (b[0] + c * 0.34, 0.3, b[2] + s * 0.34), (b[0] + c * (0.3 + l * 0.45), 0.2, b[2] + s * (0.3 + l * 0.45)), (b[0] + c * (0.3 + l * 0.8), 0.07, b[2] + s * (0.3 + l * 0.8)), (b[0] + c * (0.4 + l), -0.1, b[2] + s * (0.4 + l))], [0.12, 0.115, 0.095, 0.06, 0.02]))
    for h, a, l, r, rise, droop in limbs:
        L += claw_branch(R, at(h), a, l, r, rise, droop)
    c0 = at(1.55)

    def f(p):
        d = add_paths(p, path(p, trunk, rr, 0.1), L)
        d = wrung(p, d, seed)
        if face:                                                                  # two hollows and a torn mouth, never quite a face
            q = p - c0
            for sx, sy, sz in ((-0.115, 0.2, 0.085), (0.12, 0.235, 0.07)):
                d = smax(d, -ellipsoid(q, (sx, sy, -0.27), (sz * 0.9, sz * 1.5, 0.2)), 0.03)
            m = ellipsoid(q, (0.0, -0.16, -0.27), (0.1, 0.23, 0.2)) + 0.014 * np.sin(q[:, 1] * 40)
            d = smax(d, -m, 0.03)
        return np.maximum(d, -0.06 - p[:, 1]) * 0.75
    return f


def maw():
    """two trunks leaning together over the path: brow, sunken eyes, an open mouth full of roots"""
    R = np.random.default_rng(77)
    side = lambda s, w: [(s * 1.75, -0.12, 0.05), (s * 1.82, 0.5, 0.02), (s * (1.86 + w), 1.2, -0.03), (s * 1.62, 2.0, -0.06), (s * 1.12, 2.62, -0.05), (s * 0.5, 2.98, 0.0), (s * -0.1, 3.1, 0.02)]
    rr = [0.52, 0.43, 0.4, 0.4, 0.42, 0.42, 0.36]
    L = []
    for s in (-1, 1):
        for k in range(7):                                                         # roots
            a = np.pi * (k + 0.5) / 7 - np.pi / 2 + R.uniform(-0.15, 0.15); l = R.uniform(0.5, 0.85); c, z = np.cos(a), np.sin(a)
            L.append(([(s * 1.78, 0.5, 0.04), (s * (1.78 + c * 0.4), 0.26, z * 0.4), (s * (1.78 + c * (0.4 + l * 0.6)), 0.12, z * (0.4 + l * 0.5)), (s * (1.78 + c * (0.4 + l)), -0.1, z * (0.4 + l * 0.8))], [0.18, 0.15, 0.1, 0.03]))
        L += claw_branch(R, np.array([s * 1.72, 2.05, 0]), 0.25 if s > 0 else np.pi - 0.2, 1.2, 0.15, 0.8, 0.55)
        L += claw_branch(R, np.array([s * 1.2, 2.7, 0]), 0.7 if s > 0 else np.pi - 0.9, 1.1, 0.13, 0.75, 0.4)
        L += claw_branch(R, np.array([s * 0.55, 3.15, 0]), 1.2 if s > 0 else np.pi - 1.5, 0.95, 0.11, 0.6, 0.35)
    teeth = []
    for k in range(9):                                                             # upper teeth: roots hanging from the lip
        u = (k + 0.5) / 9 * 2 - 1; x = u * 1.22; y = 2.62 - 0.75 * abs(u) ** 2.4; l = (0.62, 0.95, 0.55, 0.8, 0.5, 0.86, 0.6, 1.0, 0.58)[k]
        teeth.append(([(x, y + 0.12, -0.12), (x * 0.99 + 0.03 * np.sin(k * 3), y - l * 0.45, -0.2), (x * 0.95 + 0.05 * np.sin(k * 5), y - l, -0.13)], [0.13, 0.085, 0.008]))
    for s in (-1, 1):                                                              # lower teeth at both corners, the middle is free to walk through
        for j, (x, l) in enumerate(((1.34, 0.72), (1.1, 0.5), (0.93, 0.32))):
            teeth.append(([(s * x, -0.1, -0.16), (s * (x - 0.02), l * 0.5, -0.24), (s * (x - 0.1), l, -0.2)], [0.12, 0.085, 0.008]))

    def f(p):
        x, y, z = p.T
        d = np.minimum(path(p, side(1, 0.0), rr, 0.12), 9.0); d = smin(d, path(p, side(-1, 0.04), rr, 0.12), 0.2)
        d = smin(d, path(p, [(-0.95, 2.95, -0.16), (0, 2.86, -0.26), (0.95, 2.95, -0.16)], [0.26, 0.2, 0.26], 0.1), 0.16)     # the heavy brow
        d = smin(d, path(p, [(0, 3.0, -0.3), (0.02, 2.74, -0.44), (0, 2.6, -0.36)], [0.12, 0.13, 0.09], 0.05), 0.12)           # something like a nose
        d = add_paths(p, d, L)
        d = wrung(p, d, 5, 0.06, 0.7)
        for s, w in ((-1, 1.0), (1, 0.88)):                                        # sunken eyes, slanting down to the middle
            q = p - V(s * 0.5, 2.78, -0.42); u = q[:, 0] * s; q = np.stack([u, q[:, 1] - 0.42 * u, q[:, 2]], -1)
            d = smax(d, -ellipsoid(q, (0.02, 0, 0), (0.235 * w, 0.115 * w, 0.27)), 0.035)
        d = add_paths(p, d, teeth, 0.06)
        return np.maximum(d, -0.06 - y) * 0.75
    return f


def rib():
    L = []
    for s, w in ((-1, 1.0), (1, 0.94)):
        L.append(([(s * 1.22, -0.12, 0.0), (s * 1.42, 0.55, 0.03), (s * 1.34 * w, 1.2, -0.02), (s * 0.95 * w, 1.75, 0.04), (s * 0.42, 2.02 * w, 0.0), (s * 0.12, 2.0 * w, -0.04)], [0.21, 0.185, 0.16, 0.125, 0.08, 0.008]))
        L.append(([(s * 1.36, 0.95, 0), (s * 1.75, 1.25, 0.1), (s * 1.95, 1.75, 0.05)], [0.09, 0.055, 0.006])); L.append(([(s * 1.1, 1.6, 0), (s * 1.3, 2.05, -0.12), (s * 1.25, 2.4, -0.1)], [0.075, 0.05, 0.006]))
        for dz in (-1, 1):
            L.append(([(s * 1.25, 0.1, 0), (s * 1.4, 0.06, dz * 0.35), (s * 1.5, -0.08, dz * 0.7)], [0.13, 0.09, 0.02]))

    def f(p):
        d = np.full(len(p), 9.0)
        for pts, r in L:
            d = smin(d, path(p, pts, r, 0.05), 0.08)
        return np.maximum(wrung(p, d, 9, 0.03, 0.4), -0.06 - p[:, 1]) * 0.8
    return f


def bramble(seed):
    R = np.random.default_rng(seed); L = []
    for k in range(5):
        x0, z0, ph = R.uniform(-0.3, 0.3), R.uniform(-0.35, 0.35), R.uniform(0, 6.28); n = 15
        P_ = [np.array([-1.35 + 2.7 * q / (n - 1) + x0 * 0.4, max(-0.05, 0.1 + 0.55 * abs(np.sin(q * 0.72 + ph)) * R.uniform(0.7, 1.1)), z0 + 0.36 * np.sin(q * 0.95 + ph * 2)]) for q in range(n)]
        L.append(([tuple(q) for q in P_], [0.05 * (1 - 0.55 * abs(q / (n - 1) * 2 - 1) ** 3) for q in range(n)]))
        for q in range(1, n - 1):                                                  # thorns
            for _ in range(2):
                t = P_[q] + (P_[q + 1] - P_[q]) * R.uniform(0, 1); v = R.normal(size=3); v /= np.linalg.norm(v); v[1] = abs(v[1])
                L.append(([tuple(t), tuple(t + v * R.uniform(0.13, 0.22))], [0.034, 0.003]))

    def f(p):
        d = np.full(len(p), 9.0)
        return np.maximum(add_paths(p, d, L, 0.02), -0.06 - p[:, 1]) * 0.85
    return f


def claw_root():
    L = [([(-0.15, -0.1, 0.75), (0, 0.2, 0.55), (0.02, 0.26, 0.2)], [0.24, 0.22, 0.17])]
    for j, (dx, l) in enumerate(((-0.62, 0.95), (-0.24, 1.25), (0.16, 1.3), (0.55, 1.0))):
        L.append(([(dx * 0.22, 0.24, 0.18), (dx * 0.7, 0.36, -0.2 * l), (dx * 1.05, 0.2, -0.62 * l), (dx * 1.12, -0.08, -0.85 * l)], [0.12, 0.1, 0.072, 0.012]))
    L.append(([(-0.12, 0.2, 0.4), (-0.6, 0.26, 0.3), (-0.95, -0.06, 0.05)], [0.12, 0.09, 0.012]))

    def f(p):
        d = np.full(len(p), 9.0)
        for pts, r in L:
            d = smin(d, path(p, pts, r, 0.05), 0.08)
        return np.maximum(wrung(p, d, 13, 0.028, 1.2), -0.06 - p[:, 1]) * 0.8
    return f


dark = lambda v, n: (0.74 + 0.24 * noise(v, 2.6, 4)) * (0.62 + 0.38 * sm(-0.1, 1.2, v[:, 1]))
TREES = ((21, 0.25, [(2.0, 0.3, 1.1, 0.125, 0.7, 0.55), (2.45, 2.6, 1.05, 0.105, 0.6, 0.45), (2.85, 4.4, 0.95, 0.09, 0.5, 0.35)]),
         (34, -0.32, [(1.8, 3.0, 1.15, 0.13, 0.75, 0.6), (2.35, 0.9, 1.0, 0.105, 0.65, 0.4), (2.8, 5.2, 0.95, 0.09, 0.5, 0.35)]),
         (55, 0.15, [(2.15, 1.7, 1.1, 0.115, 0.75, 0.55), (2.1, 4.5, 1.1, 0.12, 0.65, 0.6), (2.75, 0.1, 0.95, 0.09, 0.55, 0.3)]))
JOBS = {
    'dread_tree': lambda: [piece(dread(*q), (-2.45, -0.08, -2.45), (2.45, 4.05, 2.45), 0.05, G, dark, ao=(0.05, 0.14, 0.3), smallest=900) for q in TREES],
    'maw': lambda: [piece(maw(), (-3.9, -0.08, -1.7), (3.9, 4.06, 1.9), 0.05, G, dark, ao=(0.06, 0.16, 0.34), smallest=900)],
    'root_rib': lambda: [piece(rib(), (-2.1, -0.08, -0.85), (2.1, 2.55, 0.85), 0.042, G, dark, smallest=400)],
    'bramble': lambda: [piece(bramble(k), (-1.75, -0.07, -1.0), (1.75, 1.15, 1.0), 0.034, G, dark, ao=(0.04, 0.1)) for k in (3, 8)],
    'claw_root': lambda: [piece(claw_root(), (-1.2, -0.07, -1.3), (0.9, 0.55, 1.0), 0.034, G, dark)],
}
if __name__ == '__main__':
    out = {}
    for k, f in JOBS.items():
        if not want or k in want:
            print(k); out[k] = f()
    save(out, 'sculpt_sets.json')
