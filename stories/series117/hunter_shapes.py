"""Series 117: the hunters' sculpted pieces (tools/sdf_sculpt.py) -> shared/sculpt.json. Run from the repo root: python3 stories/series117/hunter_shapes.py [name ...]
  hunter_stag / hunter_wolf / hunter_raven = head pieces (spec.hair): a deep hood with a drooping point + a carved beast mask (the eyes glow behind the slits: layers in cast.py)
  hunter_cloth = [capelet (torso), shoulder flap (each arm), long ragged cloak (torso)], used by reference from the actors' layers"""
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt
from sdf_sculpt import V, box, capsule, ellipsoid, noise, norm, path, piece, save, smax, smin, turn

want = sys.argv[1:]
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
mirror = lambda p: np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)


crease = lambda u: (1 - np.abs(np.sin(u))) ** 2.2                                     # a sharp fold in cloth


# ---- the hood
def hood_outer(p):
    x, y, z = p.T
    th = np.arctan2(x, -z)
    o = smin(ellipsoid(p, (0, 0.03, 0.1), (0.79, 0.85, 0.8)), ellipsoid(p, (0, 0.13, -0.32), (0.655, 0.8, 0.7)), 0.18)
    o = smin(o, capsule(p, (0, 0.74, -0.6), (0, 0.76, 0.5), 0.17, 0.2), 0.22)                                # the seam over the top: a soft ridge running into the point
    o = smin(o, capsule(p, (0, 0.6, 0.4), (0, 0.5, 1.02), 0.4, 0.15), 0.25)                                 # the point falls back ...
    o = smin(o, capsule(p, (0, 0.5, 1.0), (0, 0.02, 1.3), 0.15, 0.045), 0.14)                               # ... and hangs down
    o = smin(o, ellipsoid(p, (0, -0.76, 0.06), (0.98, 0.42, 0.78)), 0.22)                                    # drapes onto the shoulders
    w = noise(p, 1.3, 3)
    o = o - 0.055 * crease(th * 2.6 + 1.5 * y + 0.7 * w) * sm(0.35, -0.5, y)                                 # long folds running down to the neck
    o = o - 0.05 * crease(y * 5.2 + 1.3 * np.cos(th) + 0.8 * w) * sm(-0.15, -0.62, y)                         # the cloth bunches up on the shoulders
    o = o - 0.04 * crease(y * 4.4 - 2.2 * z + 0.9 * w) * sm(-0.1, 0.5, z) * sm(-0.4, 0.2, y)                   # and sags at the back of the head
    return o + 0.012 * noise(p, 3.4, 8)


OPEN_W, OPEN_T, OPEN_B, OPEN_Y = 0.485, 0.8, 0.72, 0.0


def _rim():
    out = []
    for a in np.linspace(0, 2 * np.pi, 49):
        s_, c_ = np.sin(a), np.cos(a)
        x, y = OPEN_W * np.sign(s_) * abs(s_) ** 1.12, OPEN_Y + (OPEN_T if c_ > 0 else OPEN_B) * np.sign(c_) * abs(c_) ** 1.12
        zs = np.linspace(-1.35, 0, 700)
        d = hood_outer(np.stack([np.full(700, x), np.full(700, y), zs], -1))
        out.append((x, y, zs[np.argmax(d < -0.03)]))
    return out


RIM = _rim()


def hood(p):
    x, y, z = p.T
    o = hood_outer(p)
    e = ((np.abs(x) / OPEN_W) ** 1.78 + (np.abs(y - OPEN_Y) / np.where(y > OPEN_Y, OPEN_T, OPEN_B)) ** 1.78) ** (1 / 1.78) - 1
    sh = np.maximum(np.maximum(o, -(o + 0.085)), -np.maximum(e * 0.5, z + 0.1))
    d = smin(sh, path(p, RIM, [0.062] * len(RIM), 0.03), 0.035)                                             # a rolled hem round the opening
    return np.maximum(d, -(y + 1.03))


# ---- the masks: carved wood and bone
def stag(p):
    q = mirror(p)
    d = smin(ellipsoid(q, (0, 0.18, -0.58), (0.5, 0.44, 0.29)), ellipsoid(q, (0.2, -0.1, -0.6), (0.27, 0.36, 0.25)), 0.12)
    d = smin(d, capsule(q, (0, 0.02, -0.76), (0, -0.46, -1.04), 0.25, 0.16), 0.12)
    d = smin(d, ellipsoid(q, (0, -0.52, -1.1), (0.18, 0.125, 0.12)), 0.06)
    d = smin(d, capsule(q, (0.05, 0.17, -0.9), (0.42, 0.33, -0.7), 0.065, 0.045), 0.05)                    # brows
    d = smin(d, capsule(q, (0, 0.5, -0.76), (0, -0.28, -1.14), 0.045, 0.05), 0.05)                         # the ridge down the nose
    d = smax(d, -ellipsoid(turn(q, (0.235, 0.08, -0.8), rz=-20), (0.235, 0.08, -0.82), (0.15, 0.068, 0.4)), 0.02)      # eye slits
    d = smax(d, -ellipsoid(q, (0.08, -0.52, -1.21), (0.032, 0.05, 0.08)), 0.012)
    for a, b in (((0.17, -0.12, -1.0), (0.36, -0.3, -0.76)), ((0.15, -0.22, -1.05), (0.31, -0.42, -0.78)), ((0.1, 0.36, -0.84), (0.2, 0.56, -0.72))):
        d = smax(d, -capsule(q, a, b, 0.017, 0.01), 0.012)                                                # carved lines
    return np.maximum(d, p[:, 2] + 0.52)


def antlers(p):
    q = mirror(p)
    d = path(q, [(0.24, 0.5, -0.44), (0.46, 0.84, -0.34), (0.84, 1.16, -0.2), (1.06, 1.6, -0.14), (0.98, 2.06, -0.2)], [0.095, 0.082, 0.07, 0.052, 0.018])
    for a, b, r in (((0.34, 0.66, -0.4), (0.36, 0.94, -0.8), 0.052), ((0.56, 0.93, -0.3), (0.5, 1.42, -0.42), 0.058), ((0.88, 1.24, -0.18), (1.3, 1.5, -0.34), 0.055), ((1.05, 1.56, -0.14), (1.42, 1.98, -0.12), 0.046)):
        d = smin(d, capsule(q, a, b, r, 0.013), 0.05)
    d = smin(d, ellipsoid(q, (0.24, 0.49, -0.46), (0.13, 0.07, 0.13)), 0.03)                               # the burr at the root
    return d + 0.007 * noise(p, 7, 2)


def wolf(p):
    q = mirror(p)
    d = smin(ellipsoid(q, (0, 0.12, -0.58), (0.5, 0.48, 0.29)), capsule(q, (0, -0.03, -0.78), (0, -0.12, -1.24), 0.23, 0.135), 0.12)
    for a, b, r in (((0.38, 0.0, -0.68), (0.53, -0.16, -0.68), 0.1), ((0.32, -0.16, -0.7), (0.46, -0.34, -0.7), 0.1)):
        d = smin(d, capsule(q, a, b, r, 0.012), 0.045)                                                    # cheek tufts
    d = smin(d, capsule(q, (0.03, 0.05, -0.99), (0.42, 0.37, -0.7), 0.085, 0.05), 0.05)                     # angry brows
    d = smin(d, capsule(q, (0, 0.5, -0.76), (0, 0.12, -0.96), 0.05, 0.05), 0.06)
    d = smin(d, capsule(q, (0, -0.37, -0.7), (0, -0.36, -1.14), 0.14, 0.08), 0.02)                          # lower jaw
    d = smax(d, -box(q, (0, -0.262, -1.05), (0.22, 0.026, 0.26), 0.015), 0.015)                              # the open mouth
    d = smin(d, ellipsoid(q, (0, -0.045, -1.37), (0.1, 0.075, 0.075)), 0.02)
    for z, l in ((-1.27, 0.15), (-1.16, 0.08), (-1.06, 0.09), (-0.97, 0.07)):                               # fangs
        d = np.minimum(d, capsule(q, (0.105, -0.19, z), (0.11, -0.19 - l, z - 0.01), 0.034, 0.006))
    for a, b in (((0.13, -0.06, -1.14), (0.3, 0.02, -0.92)), ((0.14, -0.13, -1.16), (0.34, -0.1, -0.88))):
        d = smax(d, -capsule(q, a, b, 0.015, 0.009), 0.012)                                               # snarl lines
    # the ears: broad triangles standing up through the hood, hollow in front
    w = turn(q, (0.4, 0.62, -0.36), rz=-17)
    h = np.clip((w[:, 1] - 0.5) / 0.86, 0, 1)
    ear = np.maximum(np.maximum((np.abs(w[:, 0] - 0.4) - 0.27 * (1 - h) ** 0.8) * 0.85, np.abs(w[:, 2] + 0.36) - 0.075 * (1 - 0.6 * h)), np.maximum(0.3 - w[:, 1], w[:, 1] - 1.36))
    ear = smax(ear, -np.maximum((np.abs(w[:, 0] - 0.4) - 0.19 * (1 - h) ** 0.8 + 0.012) * 0.85, w[:, 2] + 0.385), 0.015)
    d = smin(d, ear, 0.03)
    d = smax(d, -ellipsoid(turn(q, (0.24, 0.07, -0.8), rz=-30), (0.24, 0.07, -0.84), (0.155, 0.062, 0.4)), 0.02)
    return np.maximum(d, p[:, 2] + 0.26)


def raven(p):
    q = mirror(p)
    d = ellipsoid(q, (0, 0.12, -0.58), (0.5, 0.52, 0.29))
    b = path(q * V(1, 0.86, 1), [(0, 0.03, -0.78), (0, 0.0, -1.14), (0, -0.1, -1.5), (0, -0.33, -1.8)], [0.25, 0.185, 0.11, 0.012], 0.06)
    b = smax(b, -(np.maximum(np.abs(p[:, 1] - (-0.045 - 0.42 * np.clip(-p[:, 2] - 1.05, 0, 1) ** 2)) - 0.012, p[:, 2] + 0.86)), 0.012)        # the line between the halves of the beak
    d = smin(d, b, 0.08)
    d = smin(d, capsule(q, (0.05, 0.3, -0.84), (0.42, 0.42, -0.66), 0.06, 0.04), 0.05)
    d = smax(d, -ellipsoid(q, (0.24, 0.13, -0.84), (0.115, 0.115, 0.4)), 0.02)
    return np.maximum(d, p[:, 2] + 0.52)


def feather(p, r0, r1, wide, out, curl=0.06):
    """one feather from r0 (root) to r1 (tip), its flat side facing 'out', with a rib and slightly split edges"""
    r0, r1 = V(*r0), V(*r1)
    ax = r1 - r0; L = norm(ax[None])[0]; ax = ax / L
    sd = np.cross(ax, V(*out)); sd = sd / norm(sd[None])[0]; up = np.cross(sd, ax)
    q = p - r0
    u, s_, n_ = q @ ax / L, q @ sd, q @ up
    c = np.clip(u, 0, 1)
    w = wide * np.sin(np.pi * (0.2 + 0.8 * c)) ** 0.6 * (1 - 0.1 * np.abs(np.sin(u * 21)))
    bend = n_ + curl * c * c + 0.28 * np.abs(s_)                                                              # roof-shaped: falls off to both sides of the rib
    end = np.maximum(-u, u - 1) * L
    return np.minimum(np.maximum(np.maximum(np.abs(s_) - w, np.abs(bend) - 0.024), end), np.maximum(np.maximum(np.abs(s_) - 0.022, np.abs(bend) - 0.045), end + 0.03)) * 0.75


def leaf(p, r0, r1, wide, out):
    """a broad pointed leaf with a middle vein, a little cupped"""
    r0, r1 = V(*r0), V(*r1)
    ax = r1 - r0; L = norm(ax[None])[0]; ax = ax / L
    sd = np.cross(ax, V(*out)); sd = sd / norm(sd[None])[0]; up = np.cross(sd, ax)
    q = p - r0
    u, s_, n_ = q @ ax / L, q @ sd, q @ up
    c = np.clip(u, 0, 1)
    w = wide * np.sin(np.pi * c ** 0.72) ** 0.85 + 0.012
    n_ = n_ + 0.09 * c * c - 0.3 * np.abs(s_) * (1 - c)
    d = np.maximum(np.maximum(np.abs(s_) - w, np.abs(n_) - 0.026), np.maximum(-u, u - 1) * L)
    return smax(d, -(np.maximum(np.abs(s_) - 0.012, 0.012 + n_)), 0.012) * 0.8


def _near(p, fs, one=None, who=False):
    """many leaves / feathers at once; who=True: which one is nearest (for its tone)"""
    d, w_ = np.full(len(p), 9.0), np.zeros(len(p), int)
    for i, (r0, r1, w, out) in enumerate(fs):
        lo, hi = np.minimum(r0, r1) - w - 0.12, np.maximum(r0, r1) + w + 0.12
        m = np.flatnonzero(((p > lo) & (p < hi)).all(1))
        if len(m):
            e = (one or feather)(p[m], r0, r1, w, out)
            b = e < d[m]
            d[m[b]], w_[m[b]] = e[b], i
    return w_ if who else d


def own_tone(fs, one=None, lo=0.72, hi=1.12, stripe=44):
    """every leaf / feather a little lighter or darker than the next"""
    T = np.random.default_rng(3).uniform(lo, hi, len(fs))
    return lambda v, n: T[_near(v, fs, one, True)] * (0.97 + 0.04 * np.sin(v[:, 1] * stripe + np.abs(v[:, 0]) * 20))


def _plumes(arm):
    """long black feathers: overlapping rows down the front, the back and over the shoulders (torso) / round the arm"""
    R, F = np.random.default_rng(31), []
    q_ = lambda s: R.uniform(-s, s)
    if arm:
        for row, (y0, y1, r0, r1, n) in enumerate(((0.84, -0.16, 0.6, 0.86, 9), (0.98, 0.3, 0.54, 0.9, 8))):
            for k in range(n):
                a = np.radians(-102 + 204 * k / (n - 1))
                s_, c_ = np.sin(a), np.cos(a)
                sq = 1 / max(abs(s_), abs(c_)) ** 0.75
                F.append((V(c_ * r0 * sq, y0, s_ * r0 * sq), V(c_ * r1 * sq, y1 + q_(0.06), s_ * r1 * sq + q_(0.05)), 0.17, V(c_, 0, s_)))
        return F
    for f in (-1, 1):
        for row, (y0, y1, z0, z1, n) in enumerate(((0.86, -0.12, 0.8, 0.95, 7), (1.04, 0.34, 0.74, 0.99, 8), (1.3, 0.74, 0.58, 0.98, 6))):
            for k in range(n):
                x = (k - (n - 1) / 2) * (0.31 if row < 2 else 0.27)
                F.append((V(x * 0.94, y0, f * (z0 + 0.012 * (k % 2))), V(x * 1.14 + q_(0.04), y1 + q_(0.05) + 0.12 * (abs(x) / 0.93) ** 2, f * (z1 + 0.012 * (k % 2))), 0.175, V(0, 0, f)))
    for s in (-1, 1):                                                                                        # lying outwards over the shoulders
        for i, (x0, y0, x1, y1) in enumerate(((1.35, 1.17, 2.32, 0.86), (0.85, 1.32, 1.8, 1.16), (0.45, 1.5, 1.25, 1.32))):
            for k in range(5):
                z = (k - 2) * 0.3 * (1 - 0.12 * i)
                F.append((V(s * x0, y0 + 0.012 * (k % 2), z * 0.9), V(s * x1, y1 + 0.012 * (k % 2), z * 1.12 + q_(0.04)), 0.18, V(0.25 * s, 1, 0)))
    return F


PLUMES, ARM_PLUMES = _plumes(False), _plumes(True)


# ---- lines carved into the masks and lit from inside like embers (each beast has its own pattern: it can be told apart in the dark)
def trace(fn, pts, n=16, lift=0.0):
    """a line drawn on the front of a mask: (x, y) points -> points on its surface"""
    P = np.array(pts, float)
    s = np.r_[0, np.cumsum(norm(np.diff(P, axis=0)))]
    u = np.linspace(0, s[-1], n)
    zs, out = np.linspace(-2.0, -0.35, 1100), []
    for x, y in zip(np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])):
        d = fn(np.stack([np.full(1100, x), np.full(1100, y), zs], -1)) < 0
        if d.any():
            out.append((x, y, zs[np.argmax(d)] + lift))
    return out


LINES = {'stag': [[(0, 0.6), (0, 0.3), (0, 0.0), (0, -0.34)], [(0, 0.24), (0.1, 0.36), (0.13, 0.54)], [(0, 0.38), (0.06, 0.48), (0.06, 0.6)], [(0.33, -0.05), (0.29, -0.2), (0.17, -0.4)], [(0.4, -0.02), (0.38, -0.2)]],
         'wolf': [[(0, 0.58), (0, 0.34), (0, 0.2), (0, 0.06)], [(0.07, 0.15), (0.2, 0.33), (0.34, 0.45)], [(0.07, 0.31), (0.18, 0.46), (0.24, 0.56)], [(0.33, -0.05), (0.43, -0.17)], [(0.27, -0.1), (0.36, -0.24)]],
         'raven': [[(0.24 + 0.17 * np.cos(a), 0.13 + 0.17 * np.sin(a)) for a in np.linspace(-2.15, 2.15, 21)], [(0, 0.62), (0, 0.36), (0, 0.2), (0, 0.08), (0, -0.02)], [(0.27, 0.32), (0.3, 0.46), (0.27, 0.55)], [(0.1, 0.3), (0.13, 0.44), (0.1, 0.56)], [(0.4, 0.05), (0.43, -0.08), (0.37, -0.2)]]}
_tr = {}


def lines(name, r, lift):
    """all lines of a mask as one shape of radius r (mirrored left and right)"""
    fn = {'stag': stag, 'wolf': wolf, 'raven': raven}[name]
    if name not in _tr:
        _tr[name] = [trace(fn, q, 21 if len(q) > 6 else 13) for q in LINES[name]]

    def f(p):
        q, d = mirror(p), None
        for L in _tr[name]:
            L = [(x, y, z + lift) for x, y, z in L]
            n = len(L)
            taper = [r * (0.45 + 0.55 * np.sin(np.pi * (0.1 + 0.8 * i / (n - 1)))) if n < 18 else r for i in range(n)]
            e = path(q, L, taper, 0.008)
            d = e if d is None else np.minimum(d, e)
        return d
    return f


def carved(name):
    """the mask with its lines cut in"""
    fn, cut = {'stag': stag, 'wolf': wolf, 'raven': raven}[name], lines(name, 0.03, 0.0)
    return lambda p: smax(fn(p), -cut(p), 0.012)


def wood(seed, crack=1.0, grain=26):
    """painted detail: grain running down the mask, dark hairline cracks, dirt in the hollows"""
    def tone(v, n):
        g = 0.93 + 0.07 * np.sin(v[:, 0] * grain + 1.6 * noise(v, 2.2, seed) + 0.6 * v[:, 1])
        c = np.ones(len(v))
        R = np.random.default_rng(seed)
        for _ in range(5):
            x0, y0, a, L = R.uniform(-0.4, 0.4), R.uniform(-0.2, 0.5), R.uniform(-0.5, 0.5), R.uniform(0.15, 0.4)
            t = v[:, 1] - y0
            c = np.minimum(c, np.where((np.abs(v[:, 0] - x0 - a * t - 0.03 * np.sin(t * 24)) < 0.011) & (t > 0) & (t < L), 1 - 0.55 * crack, 1))
        return g * c * (0.96 + 0.05 * noise(v, 3.1, seed + 4))
    return tone


def wolf_paint(v, n):
    q = np.abs(v[:, 0])
    dark = np.clip(1 - (norm(v - V(0, -0.045, -1.37)) - 0.09) / 0.03, 0, 1)                                     # a black nose
    dark = np.maximum(dark, np.clip(1 - np.abs(v[:, 1] + 0.262) / 0.03, 0, 1) * (v[:, 2] < -0.8))                 # the inside of the mouth
    stripe = np.clip(1 - np.abs(q - 0.07 - 0.25 * np.clip(v[:, 1] - 0.05, 0, 1)) / 0.035, 0, 1) * (v[:, 1] > 0.08) * (v[:, 1] < 0.62) * (v[:, 2] < -0.6)      # two dark streaks up the brow
    return wood(5)(v, n) * (1 - 0.82 * dark) * (1 - 0.45 * stripe)


# ---- the clothes (torso / arm coordinates)
def zig(u, n, amp):
    """leaf-shaped points along an edge"""
    t = (u * n) % 1.0
    return amp * np.abs(2 * t - 1) ** 1.3


def capelet(p):
    """a mantle lying across the shoulders in one piece: over the arms only its top and outer edge (so the arms can swing forward), in front and behind it hangs down in leaf points"""
    x, y, z = p.T
    ax = np.abs(x)
    o = box(p, (0, 0.42, 0), (2.17, 0.66, 0.74), 0.3)
    o = o - (0.5 * np.exp(-(ax / 1.02) ** 2) - 0.02) * np.exp(-(z / 0.62) ** 4) * sm(0.7, 1.15, y)              # shoulders sloping up to the neck
    w = noise(p, 1.1, 5)
    o = o - 0.035 * crease(x * 3.1 + 0.9 * w + 0.4 * np.sign(z)) * sm(1.15, 0.5, y)
    o = o - 0.03 * crease(np.hypot(x * 0.8, z) * 6.5 + 0.8 * w) * sm(0.95, 1.12, y) * sm(1.2, 0.6, ax)
    d = np.maximum(o, -(o + 0.075))
    lo = 0.2 + zig(x * 0.5 + 0.25, 3, 0.4) + 0.75 * sm(0.8, 1.02, ax)
    side = 0.94                                                                                            # (the arm's own fur / feathers / leaves carry on from here)
    lo = np.where(ax < 1.02, np.minimum(lo, 0.97), np.where(ax > 2.02, side, 0.97))                                            # (nothing hangs down in front of the arms)
    d = np.maximum(d, (lo - y) * 0.6)
    d = np.maximum(d, -(np.hypot(x / 0.62, z / 0.52) - 1) * 0.5)
    roll = path(p, [(np.sin(a) * 0.7, 1.42 + 0.05 * np.cos(2 * a + 0.4), np.cos(a) * 0.6) for a in np.linspace(0, 2 * np.pi, 17)], [0.16] * 17, 0.05)
    return smin(d, roll - 0.035 * crease(np.arctan2(x, z) * 3.5 + y * 7), 0.06)


def tabs(p):
    """leaf-shaped leather tabs hanging from the belt, front and back (hips coordinates)"""
    d = None
    for f in (-1, 1):
        for k, (x0, w, l) in enumerate(((-0.84, 0.23, 1.06), (0.84, 0.23, 1.06), (-0.44, 0.24, 1.3), (0.44, 0.24, 1.3), (0.0, 0.25, 1.5))):
            q = p - V(x0, 0.06, f * (0.6 + 0.045 * (k // 2)))
            u = np.clip(-q[:, 1] / l, 0, 1)
            zc = f * 0.2 * u
            wd = w * np.where(u < 0.62, 1.0, np.sqrt(np.clip(1 - ((u - 0.62) / 0.38) ** 2, 0, 1)) * 0.85 + 0.15 * (1 - (u - 0.62) / 0.38))
            e = np.maximum(np.maximum(np.abs(q[:, 0]) - wd, np.abs(q[:, 2] - zc) - 0.026 + 0.03 * (q[:, 0] / w) ** 2 * 0.5), np.maximum(q[:, 1], -q[:, 1] - l))
            groove = np.maximum(np.abs(np.abs(q[:, 0]) - wd + 0.055) - 0.011, np.maximum(q[:, 1] + 0.04, -q[:, 1] - l + 0.12))      # a stitched line along the edge
            e = np.maximum(e, -np.maximum(groove, 0.016 - f * (q[:, 2] - zc)))
            d = e if d is None else np.minimum(d, e)
    return d * 0.85


def flap(p):
    """the same mantle where it covers an arm (moves with it)"""
    x, y, z = p.T
    o = box(p, (0, 0.52, 0), (0.62, 0.52, 0.66), 0.16)                                                        # its top stays inside the mantle
    th = np.arctan2(x, z)
    o = o + 0.014 * np.sin(th * 8 + y * 2) * sm(0.9, 0.3, y)
    d = np.maximum(o, -(o + 0.055))
    return np.maximum(d, (0.16 + zig(th / (2 * np.pi), 7, 0.36) - y) * 0.7)


def cloak(p):
    """the long cloak down the back, wide enough to hide the arms from behind, torn along the hem"""
    x, y, z = p.T
    dn = np.clip(1.0 - y, 0, 4)
    zs = 0.78 + 0.1 * dn ** 1.2 + 0.1 * (1 - (x / 2.3) ** 2) + (0.03 + 0.045 * dn) * np.sin(x * 6.4 + 0.7 * np.sin(y * 1.4)) + 0.05 * np.sin(x * 2.3 + 1.0) * dn / 3
    d = (np.abs(z - zs) - 0.036) * 0.72
    w = 1.05 + 0.42 * dn ** 0.75
    d = np.maximum(d, (np.abs(x) - w - 0.04 * np.sin(y * 7)) * 0.9)
    hem = -2.42 + 0.34 * np.abs(np.sin(x * 2.9 + 0.6)) - 0.24 * np.abs(np.sin(x * 7.1 + 1.1)) + 0.08 * np.sin(x * 19)
    d = np.maximum(d, (hem - y) * 0.6)
    for x0, L in ((-1.72, 0.9), (-0.62, 1.25), (0.42, 0.7), (1.38, 1.15)):                                   # long tears
        u = (y + 2.7) / L
        d = np.maximum(d, -np.maximum(np.abs(x - x0 - 0.05 * np.sin(y * 5)) - 0.075 * np.clip(1 - u, 0, 1), u - 1) * 0.8)
    top = np.maximum(np.abs(np.hypot(y - 0.78, z - 0.46) - 0.36) - 0.036, np.maximum(0.72 - y, np.abs(x) - 1.03))                          # rolls over the shoulders into the mantle
    return np.minimum(np.maximum(d, y - 0.84), np.maximum(top, 0.4 - z))


def cloak_front(p):
    """the cloak closing over the chest and falling open below: two torn front panels"""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    sd = np.sign(p[:, 0])
    dn = np.clip(-y, 0, 3)
    zs = -(0.64 + 0.12 * sm(0.9, -0.25, y) + 0.07 * dn) - (0.02 + 0.035 * dn) * np.sin(x * 8.5 + 1.1 * sd + 0.7 * np.sin(y * 1.8)) - 0.03 * np.exp(-((x - 0.34 - 0.07 * dn) / 0.1) ** 2)
    d = (np.abs(z - zs) - 0.033) * 0.75
    d = np.maximum(d, (0.25 + 0.075 * (1 - np.minimum(y, 1)) + 0.02 * np.sin(y * 7 + sd) - x) * 0.9)
    d = np.maximum(d, (x - 1.07 - 0.2 * dn ** 0.9) * 0.9)
    hem = -1.86 + 0.3 * np.abs(np.sin(x * 3.6 + sd)) - 0.2 * np.abs(np.sin(x * 9.3 + 2 * sd)) + 0.06 * np.sin(x * 23)
    d = np.maximum(d, (hem - y) * 0.6)
    for x0, L in ((0.62, 0.75), (0.98, 0.5)):
        u = (y + 1.95) / L
        d = np.maximum(d, -np.maximum(np.abs(x - x0 - 0.04 * sd) - 0.06 * np.clip(1 - u, 0, 1), u - 1) * 0.8)
    return np.maximum(d, y - 1.02)


def tabard(p):
    """a torn strip of dark cloth between the cloak's front panels (hips)"""
    x, y, z = p.T
    u = np.clip(-y / 1.6, 0, 1)
    d = (np.abs(z + 0.67 + 0.13 * u + 0.03 * u * np.sin(x * 11 + y * 1.5)) - 0.028) * 0.8
    d = np.maximum(d, (np.abs(x) - 0.4 + 0.07 * u + 0.012 * np.sin(y * 13)) * 0.9)
    d = np.maximum(d, (-1.5 + 0.2 * np.abs(np.sin(x * 6 + 0.5)) - 0.09 * np.abs(np.sin(x * 17)) - y) * 0.6)
    return np.maximum(d, y - 0.12)


def bracer(p):
    """a leather arm guard with a pointed elbow, two straps and a laced seam (arm; +x = outside)"""
    x, y, z = p.T
    v = np.clip((y + 0.88) / 0.9, 0, 1)
    r = 0.545 + 0.05 * v ** 2
    d = ((np.abs(x / r) ** 5 + np.abs(z / r) ** 5) ** 0.2 - 1) * r
    for y0, w in ((-0.72, 0.055), (-0.26, 0.055)):
        d = np.minimum(d, np.maximum(d - 0.035, np.abs(y - y0 - 0.02 * np.sin(np.arctan2(x, z) * 2)) - w))
    d = d - 0.02 * crease(np.arctan2(x, z) * 2 + y * 3 + 1)
    zz = np.abs((((y * 5.5) % 1.0) - 0.5) * 2) * 0.13                                                          # lacing down the front
    d = np.where(z < -0.3, np.maximum(d, -(np.maximum(np.abs(np.abs(x) - zz) - 0.016, 0.5 - np.abs(z)))), d)
    top = 0.02 + 0.34 * np.exp(-((z / 0.3) ** 2)) * (x > 0)
    d = np.maximum(d, np.maximum(-0.88 - y, y - top))
    return np.maximum(d, -(np.maximum(np.maximum(np.abs(x), np.abs(z)) - 0.49, 0)) - 9 * (np.maximum(np.abs(x), np.abs(z)) >= 0.49)) * 0.9


def bone_guard(p):
    """a long splinter of bone strapped to the outside of the arm, with three thorns"""
    x, y, z = p.T
    u = np.clip((y + 0.78) / 1.18, 0, 1)
    w = 0.23 * np.sin(np.pi * (0.12 + 0.86 * u)) ** 0.8
    d = np.maximum(np.maximum(np.abs(z) - w, np.abs(x - 0.655 - 0.05 * np.sin(np.pi * u) + 0.5 * z * z) - 0.05), np.maximum(-0.78 - y, y - 0.42)) * 0.85
    d = smin(d, capsule(p, (0.7, -0.7, 0), (0.68, 0.34, 0), 0.045, 0.02), 0.04)
    for y0, l in ((-0.5, 0.26), (-0.16, 0.34), (0.16, 0.26)):
        d = smin(d, capsule(p, (0.68, y0, 0.0), (0.68 + l, y0 + 0.24, 0.06), 0.075, 0.008), 0.05)
    return d + 0.006 * noise(p, 9, 3)


def boot(p):
    """a soldier's boot: flat pointed toe, thick sole, leather strips wound round the shin, a torn cuff (leg)"""
    x, y, z = p.T
    leg = ((np.abs(x / 0.512) ** 6 + np.abs(z / 0.53) ** 6) ** (1 / 6) - 1) * 0.52
    a = np.arctan2(x, -z)
    d = leg - 0.028 * np.clip(1.4 * np.abs(np.sin(y * 10.5 + 0.55 * a)) - 0.35, 0, 1) * sm(-0.78, -0.7, y)          # the wound strips
    k = np.clip((-z - 0.5) / 0.44, 0, 1)
    toe = np.maximum(np.maximum(np.abs(x) - (0.508 - 0.3 * k ** 1.8), np.maximum(-z - 0.92, z)), y + 0.7 + 0.16 * k)
    d = smin(d, toe, 0.05)
    sole = np.maximum(np.maximum(np.abs(x) - (0.525 - 0.3 * k ** 1.8), np.maximum(-z - 0.95, z - 0.55)), y + 0.915)
    d = np.minimum(d, sole)
    cuff = np.maximum(leg - 0.06, np.maximum(-0.24 + 0.12 * np.abs(np.sin(a * 4 + 0.4)) - y, y + 0.02))
    d = np.minimum(np.maximum(d, y + 0.06), cuff)
    return np.maximum(d, -0.998 - y) * 0.85


# ---- what each one wears over the shoulders
def pelt(arm):
    """a wolf's fur: combed locks (tools/hair_sculpt.py) in overlapping rows"""
    S = Sculpt(res=0.03, k=0.02, seed=7)
    R = np.random.default_rng(11)
    j = lambda s: R.uniform(-s, s)

    def lock(r0, r1, out, w):
        r0, r1, out = V(*r0), V(*r1), V(*out)
        mid = (r0 + r1) / 2 + out / norm(out[None])[0] * R.uniform(0.03, 0.09)
        S.clump([('xyz', *r0), ('xyz', *mid), ('xyz', *(r1 + V(j(0.05), j(0.03), j(0.05))))], w, w * 0.5, hug=False, root=0.35, tip=0.04, belly=0.42, ridges=2, groove=0.28, out=list(out + V(0.011, 0.013, 0.017)))
    if arm:
        for row, y0 in enumerate((0.36, 0.6, 0.82, 0.98)):
            for k in range(11):
                a = np.radians(-108 + 216 * (k + 0.5 * (row % 2)) / 10.5)
                c, s_ = np.cos(a), np.sin(a)
                sq = 1 / max(abs(s_), abs(c)) ** 0.8
                lock((c * 0.56 * sq, y0, s_ * 0.56 * sq), (c * 0.82 * sq, y0 - 0.55 - R.uniform(0, 0.16), s_ * 0.82 * sq), (c, 0.15, s_), 0.15)
    else:
        for f in (-1, 1):
            for row, (y0, z0) in enumerate(((0.5, 0.76), (0.76, 0.8), (1.0, 0.76), (1.24, 0.6))):
                for k in range(9):
                    x = (k - 4 + 0.5 * (row % 2)) * 0.25 + j(0.03)
                    lock((x, y0, f * z0), (x * 1.08 + j(0.08), y0 - 0.56 - R.uniform(0, 0.16), f * (z0 + 0.17)), (0, 0.15, f), 0.155)
        for s in (-1, 1):                                                                                    # over the shoulders: combed outwards and down
            for i, (x0, y0, x1, y1) in enumerate(((1.42, 1.13, 2.36, 0.8), (1.02, 1.24, 1.98, 1.1), (0.66, 1.4, 1.52, 1.25))):
                for k in range(7):
                    z = (k - 3) * 0.235
                    lock((s * x0, y0, z), (s * x1, y1, z * 1.15), (0.3 * s, 1, 0), 0.155)
        for k in range(22):                                                                                  # a thick ruff standing up round the neck
            a = 2 * np.pi * k / 22
            c, s_ = np.cos(a), np.sin(a)
            lock((s_ * 0.6, 1.44, c * 0.52), (s_ * 1.12, 1.36 + j(0.05), c * 0.98), (s_ * 0.4, 1, c * 0.4), 0.16)
    return S.piece('hair')


def _leaves(arm):
    R, F = np.random.default_rng(21), []
    j = lambda s: R.uniform(-s, s)
    if arm:
        for row, y0 in enumerate((0.3, 0.56, 0.8, 0.98)):
            for k in range(8):
                a = np.radians(-104 + 208 * (k + 0.5 * (row % 2)) / 7.5)
                sq = 1 / max(abs(np.sin(a)), abs(np.cos(a))) ** 0.75
                c, s_, r = np.cos(a), np.sin(a), (0.6 - 0.02 * row) * sq
                F.append((V(c * r, y0, s_ * r), V(c * (r + 0.18) + j(0.06), y0 - 0.5 + j(0.06), s_ * (r + 0.18) + j(0.09)), 0.19, V(c + j(0.2), 0.2, s_ + j(0.2))))
    else:
        for f in (-1, 1):
            for row, (y0, z0) in enumerate(((0.34, 0.8), (0.6, 0.82), (0.85, 0.79), (1.08, 0.72), (1.3, 0.56))):
                for k in range(8):
                    x = (k - 3.5 + 0.5 * (row % 2)) * 0.28 + j(0.03)
                    F.append((V(x, y0, f * (z0 + 0.012 * (k % 2))), V(x * 1.05 + j(0.12), y0 - 0.52 + j(0.06), f * (z0 + 0.15 + 0.012 * (k % 2))), 0.19, V(j(0.3), 0.1, f)))
        for s in (-1, 1):
            for i, (x0, y0, x1, y1) in enumerate(((1.5, 1.13, 2.3, 0.86), (1.12, 1.23, 1.9, 1.1), (0.78, 1.36, 1.5, 1.22), (0.45, 1.5, 1.1, 1.36))):
                for k in range(6):
                    z = (k - 2.5 + 0.5 * (i % 2)) * 0.27 + j(0.03)
                    F.append((V(s * x0, y0 + 0.012 * (k % 2), z), V(s * (x1 + j(0.05)), y1 + j(0.03), z * 1.12 + j(0.08)), 0.19, V(0.25 * s + j(0.2), 1, j(0.2))))
    return F


LEAVES, ARM_LEAVES = _leaves(False), _leaves(True)


def moss(p, arm=False):
    """leaves in overlapping rows, strands of moss hanging out from under them"""
    d = _near(p, ARM_LEAVES if arm else LEAVES, leaf)
    R = np.random.default_rng(5)
    for k in range(9 if arm else 26):
        if arm:
            a = np.radians(-96 + 24 * k)
            sq = 1 / max(abs(np.sin(a)), abs(np.cos(a))) ** 0.75
            x, z = np.cos(a) * 0.68 * sq, np.sin(a) * 0.68 * sq
        else:
            f, i = (-1 if k < 13 else 1), k % 13
            x, z = (i - 6) * 0.155, f * 0.84
        L, y0, w = R.uniform(0.4, 0.95), 0.26 if not arm else 0.2, R.uniform(0, 6)
        pts = [(x + 0.035 * np.sin(w + 5 * u) * u, y0 - L * u, z * (1 + 0.05 * u) + 0.02 * np.cos(w + 4 * u)) for u in np.linspace(0, 1, 6)]
        lo, hi = np.min(pts, 0) - 0.12, np.max(pts, 0) + 0.12
        m = ((p > lo) & (p < hi)).all(1)
        if m.any():
            d[m] = np.minimum(d[m], path(p[m], pts, [0.034, 0.03, 0.027, 0.022, 0.017, 0.008], 0.01))
    return d


cloth_tone = lambda seed: (lambda v, n: 0.95 + 0.06 * noise(v, 2.0, seed) + 0.03 * np.sin((v[:, 0] + v[:, 2]) * 90) * np.sin(v[:, 1] * 90))

BONE, ASH, SOOT = (222, 212, 192), (150, 150, 152), (62, 60, 66)
BIG, ARM = ((-2.7, -0.75, -1.35), (2.7, 1.62, 1.35)), ((-1.25, -0.75, -1.25), (1.25, 1.35, 1.25))
JOBS = {   # (one hood, one cloak and one set of leather for all three: layers by reference)
    'hunter_stag': lambda: [piece(carved('stag'), (-0.6, -0.72, -1.28), (0.6, 0.72, -0.45), 0.019, BONE, wood(3)), piece(antlers, (-1.5, 0.35, -0.95), (1.5, 2.15, 0.02), 0.024, (196, 180, 152), wood(9, 0.4, 40))],
    'hunter_wolf': lambda: [piece(carved('wolf'), (-0.9, -0.74, -1.52), (0.9, 1.44, -0.2), 0.019, ASH, wolf_paint)],
    'hunter_raven': lambda: [piece(carved('raven'), (-0.6, -0.5, -1.86), (0.6, 0.72, -0.45), 0.019, SOOT, wood(8, 0.7))],
    'hunter_lines': lambda: [piece(lines(k, 0.021, 0.012), (-0.62, -0.6, -1.95), (0.62, 0.72, -0.4), 0.013, (255, 92, 28), smallest=20) for k in ('stag', 'wolf', 'raven')],
    'stag_cloth': lambda: [piece(moss, *BIG, 0.027, G, own_tone(LEAVES, leaf, 0.62, 1.2)), piece(lambda p: moss(p, True), *ARM, 0.027, G, own_tone(ARM_LEAVES, leaf, 0.62, 1.2))],
    'wolf_cloth': lambda: [pelt(False), pelt(True)],
    'raven_cloth': lambda: [piece(lambda p: _near(p, PLUMES), *BIG, 0.027, G, own_tone(PLUMES)), piece(lambda p: _near(p, ARM_PLUMES), *ARM, 0.027, G, own_tone(ARM_PLUMES))],
    'hunter_cloth': lambda: [piece(capelet, (-2.32, -0.02, -0.98), (2.32, 1.68, 0.98), 0.036, G, cloth_tone(4)), piece(flap, (-0.75, -0.1, -0.8), (0.75, 1.24, 0.8), 0.034, G, cloth_tone(5)),
                             piece(cloak, (-2.6, -2.95, 0.3), (2.6, 1.2, 1.9), 0.046, G, cloth_tone(6)), piece(hood, (-1.12, -1.1, -1.16), (1.12, 1.06, 1.42), 0.03, G, cloth_tone(1)),
                             piece(cloak_front, (-1.6, -2.25, -1.25), (1.6, 1.08, -0.5), 0.032, G, cloth_tone(7)), piece(tabard, (-0.5, -1.7, -0.95), (0.5, 0.18, -0.55), 0.024, G, cloth_tone(8))],
    'hunter_gear': lambda: [piece(bracer, (-0.72, -0.94, -0.72), (0.72, 0.42, 0.72), 0.026, G, cloth_tone(9)), piece(bone_guard, (0.5, -0.85, -0.32), (1.1, 0.5, 0.32), 0.02, BONE, wood(12, 0.6, 30)),
                            piece(boot, (-0.66, -1.05, -1.04), (0.66, 0.04, 0.66), 0.026, G, cloth_tone(10))],
}
G = (200, 200, 200)
if __name__ == '__main__':
    out = {}
    for k, f in JOBS.items():
        if not want or k in want:
            print(k); out[k] = f()
    save(out)
