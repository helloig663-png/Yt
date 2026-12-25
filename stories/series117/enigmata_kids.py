"""Series 117, long ago: the three kids of the seventh Path, dressed after the user's Enigmata design (ref/enigmata_front.jpg, _back.jpg): deep violet cloaks with glowing
edges, a cream robe panel with a pointed arch and a closed eye, the cream mask, the eye cards, the hood that is itself an eye. -> shared/sculpt.json
Run from the repo root: python3 stories/series117/enigmata_kids.py [name ...]
  eni_wear  = [0 long cloak, 1 its lining, 2 its glowing edge (torso) | 3 shoulder cape, 4 its edge (torso) | 5 robe skirt, 6 hem line (hips) | 7 short tunic skirt, 8 hem line (hips)
               | 9 arched panel, 10 its outline, 11 the closed eye (torso) | 12 lower panel, 13 its outline (hips) | 14 lower panel for the short tunic, 15 its outline (hips)
               | 16 bell sleeve, 17 lining, 18 edge (each arm) | 19 hood lying on the back, 20 its lining (torso)]
  eye_hood  = [0 hood whose opening is an eye, 1 its glowing outline, 2 the second eye on the back]   (head)
  eni_mask  = [0 cream mask, 1 dark lines, 2 violet diamond + tears]   (own centre, front -Z)
  eni_doll  = [0 cloth body, 1 cream face, 2 lines, 3 glowing edge]     (own centre, about 1.1 tall)
  eni_last / eni_trick / eni_tiny = their hair
  eni_float = [0 skirt torn into tongues, 1 its glowing hem, 2 the tail that takes the place of the legs, 3 glowing wisps round it (hips) | 4 pointed cream panel, 5 its outline (hips)
               | 6 torn cloak, 7 its lining, 8 its glowing edge (torso)]     (user: they have no legs, they float, clouds of purple mist)"""
import math
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt
from sdf_sculpt import V, box, capsule, ellipsoid, noise, norm, path, piece, save, smax, smin, turn

want = sys.argv[1:]
sin, cos, rad = math.sin, math.cos, math.radians
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
crease = lambda u: (1 - np.abs(np.sin(u))) ** 2.2
G = (200, 200, 200)
weave = lambda seed: (lambda v, n: 0.96 + 0.05 * noise(v, 2.0, seed) + 0.02 * np.sin((v[:, 0] + v[:, 2]) * 90) * np.sin(v[:, 1] * 90))


def ring4(x, z, rx, rz):
    return ((np.abs(x / rx) ** 4 + np.abs(z / rz) ** 4) ** 0.25 - 1) * np.minimum(rx, rz)


# ---------- cloak: (distance to the cloth's middle, how far inside its edge)
def _cloak(p):
    x, y, z = p.T
    ax, dn = np.abs(x), np.clip(1.0 - y, 0, 4)
    zs = 0.63 + 0.13 * sm(0.55, -0.15, y) + 0.075 * dn ** 1.25 + 0.08 * (1 - (x / 2.1) ** 2) * sm(0.6, -0.2, y) + (0.012 + 0.036 * dn) * np.sin(x * 5.0 + 0.6 * np.sin(y * 1.3)) * sm(0.6, 0.0, y) + 0.03 * np.sin(x * 2.1 + 1) * dn / 3
    b = (z - zs) * 0.78
    eb = np.minimum(1.0 + 0.46 * dn ** 0.8 - ax, y + 2.76 - 0.06 * np.cos(x * 1.6))
    zf = -(0.64 + 0.03 * sm(0.4, 0.0, y) + 0.055 * dn + (0.01 + 0.022 * dn) * np.sin(ax * 9 + 0.5 * np.sin(y * 1.5)))
    f = (z - zf) * 0.85
    ef = np.minimum(np.minimum(ax - 0.84 - 0.05 * dn, 1.02 + 0.62 * sm(-0.85, -2.5, y) - ax), y + 2.7)
    return b, eb, f, ef


def cloak(kind):
    def f(p):
        b, eb, fr, ef = _cloak(p)
        y = p[:, 1]
        if kind == 'edge':
            return np.minimum(np.maximum(np.maximum(np.abs(b) - 0.052, np.abs(eb - 0.1) - 0.028), y - 0.3), np.maximum(np.maximum(np.abs(fr) - 0.052, np.abs(ef - 0.075) - 0.024), y - 0.4))
        if kind == 'lining':
            return np.maximum(np.minimum(np.maximum(np.abs(b + 0.045) - 0.016, 0.03 - eb), np.maximum(np.abs(fr - 0.045) - 0.016, 0.03 - ef)), y - 0.45)
        return np.minimum(np.maximum(np.maximum(np.abs(b) - 0.034, -eb), y - 0.86), np.maximum(np.maximum(np.abs(fr) - 0.034, -ef), y - 0.5))
    return f


def _cape(p):
    x, y, z = p.T
    ax = np.abs(x)
    o = box(p, (0, 0.44, 0), (1.17, 0.66, 0.73), 0.26)
    o = o - 0.26 * np.exp(-((x / 0.8) ** 2 + (z / 0.62) ** 2)) * sm(0.8, 1.15, y) - 0.022 * crease(ax * 3.6 + 0.5 * noise(p, 1.2, 2)) * sm(1.1, 0.4, y)
    arch = 0.42 - 0.3 * np.clip(1 - (ax / 0.98) ** 1.5, 0, 1) * (z > 0) + 0.42 * np.clip(1 - (ax / 0.62) ** 1.3, 0, 1) * (z < 0)            # comes to a point behind, rises to a point over the panel in front
    return o, (y - arch) * 0.8


def cape(edge):
    def f(p):
        x, y, z = p.T
        o, e = _cape(p)
        neck = -(np.hypot(x / 0.6, z / 0.5) - 1) * 0.5
        if edge:
            return np.maximum(np.maximum(o - 0.018, -(o + 0.07)), np.abs(e - 0.075) - 0.026)
        roll = path(p, [(np.sin(a) * 0.66, 1.2 + 0.05 * np.cos(a), np.cos(a) * 0.56) for a in np.linspace(0, 2 * np.pi, 17)], [0.12] * 17, 0.05) - 0.022 * crease(np.arctan2(x, z) * 3 + y * 6)
        return smin(np.maximum(np.maximum(np.maximum(o, -(o + 0.065)), -e), neck), roll, 0.05)
    return f


# ---------- robes: a long one and a knee-length tunic, the front lies flat behind the panel
def radii(y, long):
    u = np.clip((0.16 - y) / 1.96, 0, 1)
    return u, 1.15 + (0.44 if long else 0.62) * u ** 1.1, 0.67 + (0.44 if long else 0.6) * u ** 1.1


def _robe(p, long):
    x, y, z = p.T
    u, rx, rz = radii(y, long)
    a = np.arctan2(x, -z)
    flat = 1 - sm(1.0, 0.7, np.abs(x)) * (z < 0)
    return ring4(x, z, rx, rz) - (0.08 * u * crease(a * 4.5 + 0.5 * np.sin(y * 1.6)) - 0.025 * u * np.sin(a * 9 + 1)) * flat


def robe(long, edge=False):
    low = -1.84 if long else -1.02

    def f(p):
        y = p[:, 1]
        d = _robe(p, long)
        jag = 0.0 if long else 0.1 * np.abs(np.sin(np.arctan2(p[:, 0], -p[:, 2]) * 4))                       # the tunic's hem: soft points
        if edge:
            return np.maximum(np.maximum(d - 0.02, -(d + 0.03)), np.abs(y - low - 0.14 - jag) - 0.032) * 0.9
        return np.maximum(np.maximum(d, -(d + 0.055)), np.maximum(low + jag - y, y - 0.16)) * 0.9
    return f


def _arch(p):
    """inside the pointed arch of the panel (chest)"""
    x, y = p[:, 0], p[:, 1]
    w = 0.62 * np.clip(1 - np.clip((y + 0.25) / 0.98, 0, 1) ** 1.75, 0, 1) ** 0.8
    return (w - np.abs(x)) * 0.8


def panel(kind):
    def f(p):
        x, y, z = p.T
        e = np.minimum(_arch(p), y + 1.0)
        if kind == 'edge':
            return np.maximum(np.abs(z + 0.628) - 0.034, np.abs(e) - 0.026)
        if kind == 'eye':
            h = 0.135 * np.clip(1 - (np.abs(x) / 0.4) ** 1.7, 0, 1)
            return np.maximum(np.abs(z + 0.65) - 0.026, (np.abs(y - 0.02) - h) * 0.7)
        d = np.maximum(np.abs(z + 0.613) - 0.032, -e)
        return d
    return f


def seams(chest):
    """three faint lines running down the panel (painted)"""
    def tone(v, n):
        x, y = v[:, 0], v[:, 1]
        w = 0.25 * (1 - 0.35 * sm(-0.6, 0.6, y)) if chest else 0.25 + 0.1 * np.clip((0.16 - y) / 1.96, 0, 1)
        c = np.min([np.abs(x - k * w) for k in (-1, 0, 1)], 0)
        return (0.97 + 0.03 * noise(v, 2, 5)) * (1 - 0.2 * np.clip(1.5 - c / 0.012, 0, 1))
    return tone


def lower(long, edge=False):
    low = -1.72 if long else -1.0

    def f(p):
        x, y, z = p.T
        u, rx, rz = radii(y, long)
        zs = -(rz + 0.036)
        e = np.minimum(0.62 + 0.24 * u - np.abs(x), y - low - (0.0 if long else 0.12 * (np.abs(x) / 0.8)))
        if edge:
            return np.maximum(np.abs(z - zs + 0.012) - 0.034, np.maximum(np.abs(e) - 0.026, y - 0.12)) * 0.9
        d = np.maximum(np.abs(z - zs) - 0.03, np.maximum(-e, y - 0.14)) * 0.9
        return d
    return f


def bell(kind):
    def f(p):
        x, y, z = p.T
        v = np.clip((1.05 - y) / 1.08, 0, 1)
        r = 0.585 + 0.24 * v ** 2
        a = np.arctan2(x, z)
        d = ring4(x, z, r, r) - 0.03 * v * crease(a * 4 + 0.8 * np.sin(y * 3)) - 0.02 * crease(y * 7 + np.cos(a)) * sm(0.2, 0.7, v)
        d = np.maximum(d, y - 1.05 + 0.1 * (np.maximum(np.abs(x), np.abs(z)) / 0.6) ** 4 * 0.6)
        low = -0.02 - 0.16 * np.clip(z / 0.7, 0, 1)                                                           # longer at the back
        if kind == 'edge':
            return np.maximum(np.maximum(d - 0.02, -(d + 0.03)), np.abs(y - low - 0.09) - 0.03) * 0.9
        if kind == 'lining':
            d = d + 0.05
            return np.maximum(np.maximum(d, -(d + 0.03)), np.maximum(low + 0.03 - y, y - 0.9)) * 0.9
        return np.maximum(np.maximum(d, -np.maximum(d + 0.05, y - 0.98)), low - y) * 0.9
    return f


def hood_down(inner):
    def f(p):
        x, y, z = p.T
        if inner:
            return np.maximum(ellipsoid(p, (0, 0.82, 0.92), (0.6, 0.44, 0.25)), y - 1.1 + 0.12 * (x / 0.5) ** 2)
        bag = ellipsoid(p, (0, 0.78, 0.94), (0.7, 0.54, 0.33)) - 0.035 * crease(x * 4.6 + 0.8 * np.sin(y * 4))
        bag = smin(bag, capsule(p, (0, 0.4, 1.1), (0, -0.22, 1.22), 0.22, 0.045), 0.2)
        return np.maximum(bag, -np.maximum(ellipsoid(p, (0, 1.1, 0.9), (0.56, 0.4, 0.23)), 0.7 - y))
    return f


# ---------- the hood that is an eye
EW, ET, EB, EY = 1.2, 0.7, 0.66, -0.02


def eye_outer(p):
    x, y, z = p.T
    q = np.stack([np.abs(x), y, z], -1)
    o = smin(ellipsoid(p, (0, 0.06, 0.1), (0.93, 0.95, 0.88)), ellipsoid(p, (0, 0.06, -0.3), (0.9, 0.86, 0.66)), 0.18)
    o = smin(o, capsule(q, (0.5, -0.01, -0.28), (1.34, -0.02, -0.56), 0.46, 0.05), 0.26)                       # the corners of the eye
    o = smin(o, capsule(p, (0, 0.62, 0.2), (0, 0.84, 0.8), 0.46, 0.17), 0.28)                                 # a soft point on top ...
    o = smin(o, capsule(p, (0, 0.84, 0.78), (0, 0.5, 1.08), 0.16, 0.05), 0.14)                                # ... that flops over
    o = smin(o, ellipsoid(p, (0, -0.8, 0.08), (1.02, 0.4, 0.8)), 0.24)
    w = noise(p, 1.2, 4)
    o = o - 0.04 * crease(y * 5 + 1.2 * np.cos(np.arctan2(x, -z)) + 0.8 * w) * sm(-0.2, -0.66, y) - 0.035 * crease(y * 3.6 - 2 * z + 0.9 * w) * sm(0.1, 0.6, z)
    return o


def almond(x, y, g=0.0):
    s = np.clip(np.abs(x) / EW, 0, 1)
    return np.where(y > EY, ET + g, EB + g) * (1 - s ** 1.7) ** 0.95 - np.abs(y - EY)                          # > 0 inside the eye


front_z = lambda x: np.interp(np.abs(x), [0, 0.45, 0.8, 1.05, 1.34], [-0.05, -0.1, -0.36, -0.48, -0.57])        # only the front half is cut open: the corners stay whole behind


def _rim(g=0.0, n=41):
    curves = []
    for up in (1, -1):
        c = []
        for s in np.linspace(-0.985, 0.985, n):
            x, h = EW * s, (ET if up > 0 else EB) * (1 - abs(s) ** 1.7) ** 0.95 + g * (1 - s ** 8)
            zs = np.linspace(-1.35, float(front_z(x)) + 0.06, 700)
            d = eye_outer(np.stack([np.full(700, x), np.full(700, EY + up * h), zs], -1))
            if (d < -0.015).any():
                c.append((x, EY + up * h, zs[np.argmax(d < -0.015)]))
        curves.append(c)
    return curves


def eye_hood(kind):
    R = _rim() if kind == 'cloth' else _rim(0.105) if kind == 'line' else None

    def f(p):
        x, y, z = p.T
        if kind == 'back':                                                                                   # the second eye: open, with lashes, watching from behind
            lines = [[(-0.42 + 0.84 * k / 12, 0.1 + s * 0.19 * (1 - abs(-1 + k / 6) ** 1.8)) for k in range(13)] for s in (1, -1)]
            lines += [[(0.075 * cos(rad(a)), 0.1 + 0.075 * sin(rad(a))) for a in range(0, 361, 40)]]
            lines += [[(k * 0.15, -0.08 + 0.03 * abs(k)), (k * 0.19, -0.2 + 0.03 * abs(k))] for k in (-2, -1, 0, 1, 2)]
            d = np.full(len(p), 9.0)
            zs = np.linspace(1.6, 0.0, 500)
            for L in lines:
                P3 = []
                for a, b in L:
                    e = eye_outer(np.stack([np.full(500, a), np.full(500, b), zs], -1))
                    P3.append((a, b, zs[np.argmax(e < 0)] + 0.004))
                d = np.minimum(d, path(p, P3, [0.026] * len(P3), 0.004))
            return d
        o = eye_outer(p)
        if kind == 'line':
            return np.minimum(*[path(p, c, [0.03] * len(c), 0.01) for c in R])
        cut = np.maximum(-almond(x, y) * 0.6, (z - front_z(x)) * 0.8)
        if kind == 'inside':
            d = o + 0.1
            return np.maximum(np.maximum(np.maximum(d, -(d + 0.03)), -np.maximum(cut, -9)), -(y + 0.9))
        d = np.maximum(np.maximum(o, -(o + 0.085)), -cut)
        for c in R:
            d = smin(d, path(p, c, [0.055] * len(c), 0.02), 0.03)
        return np.maximum(d, -(y + 1.03))
    return f


# ---------- the cream mask
def mask_base(p):
    d = np.maximum(ellipsoid(p, (0, 0, 0.18), (0.46, 0.6, 0.42)), p[:, 2] - 0.02)
    return np.maximum(d, -np.maximum(ellipsoid(p, (0, 0, 0.24), (0.42, 0.56, 0.4)), -9))


def on_mask(L, lift=0.0):
    zs = np.linspace(-0.5, 0.05, 700)
    out = []
    for x, y in L:
        d = mask_base(np.stack([np.full(700, x), np.full(700, y), zs], -1)) < 0
        out.append((x, y, (zs[np.argmax(d)] if d.any() else 0) + lift))
    return out


arc = lambda x0, x1, y0, dip, n=9: [(x0 + (x1 - x0) * k / (n - 1), y0 - dip * (1 - (2 * k / (n - 1) - 1) ** 2)) for k in range(n)]


def mask_lines(kind):
    if kind == 'dark':                                                                                         # closed eyes, a soft smile
        L = [arc(-0.29, -0.08, 0.06, -0.012), arc(0.08, 0.29, 0.06, -0.012), arc(-0.2, 0.2, -0.2, 0.1)]
        r = 0.018
    else:                                                                                                    # broken lines of tears under both eyes
        L = [[(s * 0.17, y), (s * 0.172, y - 0.075)] for s in (-1, 1) for y in (0.015, -0.1, -0.215, -0.33)]
        r = 0.02
    P3 = [on_mask(q, 0.004) for q in L]

    def f(p):
        d = np.full(len(p), 9.0)
        for q in P3:
            d = np.minimum(d, path(p, q, [r] * len(q), 0.004))
        if kind != 'dark':
            c = on_mask([(0, 0.34)])[0]
            d = np.minimum(d, np.maximum((np.abs(p[:, 0]) / 0.075 + np.abs(p[:, 1] - 0.34) / 0.13 - 1) * 0.07, np.abs(p[:, 2] - c[2]) - 0.02))          # the diamond
        return d
    return f


# ---------- the rag doll
DK, DY = 0.31, 0.27                                                                                         # the doll wears the little one's own hood, in small


def doll(kind):
    small = lambda g: [[(x * DK, y * DK + DY, z * DK) for x, y, z in c] for c in _rim(g)]
    R = small(0.0) if kind == 'cloth' else small(0.12) if kind == 'edge' else None

    def f(p):
        x, y, z = p.T
        q = np.stack([np.abs(x), y, z], -1)
        if kind == 'face':
            return np.maximum(ellipsoid(p, (0, 0.26, -0.115), (0.172, 0.195, 0.13)), -9)
        if kind == 'lines':
            P3 = [[(s * 0.1, 0.27, -0.228), (s * 0.04, 0.265, -0.247)] for s in (-1, 1)] + [[(-0.05, 0.185, -0.235), (0, 0.17, -0.243), (0.05, 0.185, -0.235)]]
            return np.minimum.reduce([path(p, L, [0.011] * len(L), 0.003) for L in P3])
        if kind == 'edge':
            return np.minimum(*[path(p, c, [0.0135] * len(c), 0.004) for c in R])
        big = (p - np.array([0, DY, 0])) / DK
        hood = eye_outer(big) * DK
        hood = np.maximum(hood, -np.maximum(-almond(big[:, 0], big[:, 1]) * 0.6, (big[:, 2] - front_z(big[:, 0])) * 0.8) * DK)
        for c in R:
            hood = smin(hood, path(p, c, [0.019] * len(c), 0.006), 0.01)
        body = capsule(p, (0, 0.0, 0), (0, -0.38, 0), 0.14, 0.29)
        body = np.maximum(body - 0.02 * np.sin(np.arctan2(x, z) * 7) * sm(0, -0.4, y), -0.52 - y)
        arms = capsule(q, (0.12, -0.06, 0), (0.33, -0.22, -0.05), 0.075, 0.09)
        d = smin(smin(body, arms, 0.04), hood, 0.03)
        return np.maximum(d, -np.maximum(np.abs(np.hypot(x, y + 0.24) - 0.075) - 0.012, z + 0.2))              # a stitched button ring on the belly
    return f


# ---------- floating: no legs. The skirt is torn into long tongues, underneath a tail of cloth winds down to a point and goes over into the mist
NT = 11
tri = lambda u: 1 - np.abs(2 * (u - np.floor(u)) - 1)


def tongues(p):
    """(distance to the cloth, how far above its torn hem)"""
    x, y, z = p.T
    a = np.arctan2(x, -z)
    u = np.clip((0.16 - y) / 1.9, 0, 1)
    k = a * NT / (2 * np.pi) + 0.5
    n = np.floor(k)
    long_ = 0.75 + 0.5 * np.modf(np.abs(np.sin(n * 91.7) * 437.5))[0]                       # every tongue has its own length
    hem = -0.62 - 1.35 * long_ * tri(k) ** 0.85
    pull = 0.12 * np.clip((-0.6 - y) / 1.2, 0, 1) ** 2                                    # the points blow outward
    rx, rz = 1.15 + 0.4 * u ** 1.1 + pull, 0.67 + 0.42 * u ** 1.1 + pull
    flat = 1 - sm(1.0, 0.7, np.abs(x)) * (z < 0) * sm(-1.3, -0.9, y)
    d = ring4(x, z, rx, rz) - (0.075 * u * crease(a * 4.5 + 0.7 * np.sin(y * 2.1)) - 0.03 * u * np.sin(a * 9 + 1)) * flat
    return d, (y - hem) * 0.55


def skirt(edge):
    def f(p):
        d, e = tongues(p)
        if edge:
            return np.maximum(np.maximum(d - 0.02, -(d + 0.035)), np.maximum(np.abs(e - 0.055) - 0.02, p[:, 1] - 0.0)) * 0.85
        return np.maximum(np.maximum(d, -(d + 0.05)), np.maximum(-e, p[:, 1] - 0.16)) * 0.85
    return f


TAIL = [(0, 0.12, 0.0), (0.0, -0.55, 0.03), (0.05, -1.1, 0.1), (-0.06, -1.65, 0.22), (0.06, -2.15, 0.44), (0.2, -2.5, 0.74), (0.12, -2.66, 1.08), (-0.1, -2.6, 1.34)]
TRAD = [0.98, 0.86, 0.66, 0.46, 0.29, 0.17, 0.085, 0.01]


def tail(p):
    q = p * V(1.0, 1.0, 1.36)
    L = [(x, y, z * 1.36) for x, y, z in TAIL]
    d = path(q, L, TRAD, 0.16)
    a = np.arctan2(p[:, 0], p[:, 2] - 0.1)
    return (d - 0.07 * crease(a * 2.5 + p[:, 1] * 1.9) * sm(0.1, -0.7, p[:, 1])) * 0.62


def wisps(p):
    """three thin streams of light winding round the tail"""
    d = np.full(len(p), 9.0)
    for j in range(3):
        L, r = [], []
        for t in np.linspace(0, 1, 26):
            y = -0.75 - 1.75 * t; k = np.interp(-y, [-0.12, 0.55, 1.1, 1.65, 2.15, 2.5, 2.66], [0, 1, 2, 3, 4, 5, 6])
            cx, cz, rr = (np.interp(k, range(8), [q[i] for q in TAIL]) for i in (0, 2, 2)); rr = np.interp(k, range(8), TRAD)
            a = j * 2.094 + t * 5.2
            L.append((cx + np.sin(a) * (rr * 1.12 + 0.13 + 0.12 * t), y + 0.05 * np.sin(t * 9 + j), cz + np.cos(a) * (rr * 0.8 + 0.13 + 0.12 * t))); r.append(0.034 * np.sin(np.pi * min(1, 0.08 + t * 0.95)) + 0.004)
        d = np.minimum(d, path(p, L, r, 0.004))
    return d


def stole(edge):
    """the cream front running out to a point"""
    def f(p):
        x, y, z = p.T
        u = np.clip((0.16 - y) / 1.9, 0, 1)
        zs = -(0.67 + 0.42 * u ** 1.1 + 0.12 * np.clip((-0.6 - y) / 1.2, 0, 1) ** 2 + 0.05)
        w = (0.62 + 0.1 * u) * np.clip((y + 1.78) / 0.95, 0, 1) ** 0.62
        e = (w - np.abs(x)) * 0.75
        if edge:
            return np.maximum(np.abs(z - zs + 0.012) - 0.034, np.maximum(np.abs(e) - 0.025, y - 0.12)) * 0.85
        return np.maximum(np.abs(z - zs) - 0.03, np.maximum(-e, y - 0.14)) * 0.85
    return f


def _torn(p):
    b, eb, fr, ef = _cloak(p)
    x, y = p[:, 0], p[:, 1]
    k = x * 1.35 + 0.5
    long_ = 0.7 + 0.6 * np.modf(np.abs(np.sin(np.floor(k) * 57.3 + 3) * 211.7))[0]
    low = (y + 1.62 + 1.12 * long_ * tri(k) ** 0.85) * 0.55
    lf = (y + 1.5 + 0.9 * tri(np.abs(x) * 1.9) ** 0.85) * 0.55
    return b, np.minimum(eb, low), fr, np.minimum(ef, lf)


def torn_cloak(kind):
    def f(p):
        b, eb, fr, ef = _torn(p)
        y = p[:, 1]
        if kind == 'edge':
            return np.minimum(np.maximum(np.maximum(np.abs(b) - 0.052, np.abs(eb - 0.07) - 0.024), y - 0.3), np.maximum(np.maximum(np.abs(fr) - 0.052, np.abs(ef - 0.06) - 0.022), y - 0.4))
        if kind == 'lining':
            return np.maximum(np.minimum(np.maximum(np.abs(b + 0.045) - 0.016, 0.03 - eb), np.maximum(np.abs(fr - 0.045) - 0.016, 0.03 - ef)), y - 0.45)
        return np.minimum(np.maximum(np.maximum(np.abs(b) - 0.034, -eb), y - 0.86), np.maximum(np.maximum(np.abs(fr) - 0.034, -ef), y - 0.5))
    return f


# ---------- hair
def line(front, side, back, f=42, sb=70):
    return lambda a: float(np.interp(abs(a), [0, f, sb, 105, 140, 180], [front, front, side, side, back, back]))


def plait(S, track, n, w0, shrink=0.42):
    """fat strands crossing left and right along a track [(share, x, y, z), ...]"""
    at = lambda f: np.array([np.interp(f, [q[0] for q in track], [q[j] for q in track]) for j in (1, 2, 3)])
    for k in range(n):
        s, f0, f1 = 1 if k % 2 else -1, k / n, min(1, (k + 1.9) / n)
        p0, p1 = at(f0), at(f1)
        t = p1 - p0; t /= np.linalg.norm(t)
        up = np.array([0, 0.45, -1.0]) if abs(t[1]) > 0.5 else np.array([0.1, 1.0, -0.2])
        side = np.cross(t, up); side /= np.linalg.norm(side); up = np.cross(side, t)
        w = w0 * (1 - shrink * f0)
        S.clump([('xyz', *(p0 + s * side * w * 0.95)), ('xyz', *((p0 * 0.6 + p1 * 0.4) + s * side * w * 0.62 + up * 0.05 * w0 / 0.155)), ('xyz', *(p1 - s * side * w * 0.5 - up * 0.01))], w, w * 0.55, hug=False, root=0.55, tip=0.4, belly=0.45, ridges=2, groove=0.16, out=list(up))
    return at


def ribbon_round(W, at, f, w):
    c, q1 = at(f), at(min(1, f + 0.04))
    ax = q1 - c; ax /= np.linalg.norm(ax)
    e1 = np.cross(ax, [0.3, 0.2, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    W.clump([('xyz', *(c + e1 * cos(rad(a)) * w * 1.5 + e2 * sin(rad(a)) * w * 1.18)) for a in range(0, 361, 24)], 0.05, 0.035, hug=False, root=1, tip=1, ridges=0, out=list(ax + np.array([0.01, 0, 0])))


def small_bow(W, o, k=1.0):
    q = lambda x, y, z=0.0: ('xyz', o[0] + x * k, o[1] + y * k, o[2] + z * k)
    for t in (-1, 1):
        W.clump([q(0, 0), q(t * 0.1, 0.06, -0.03), q(t * 0.2, 0.06, 0.0)], 0.09 * k, 0.035 * k, hug=False, root=0.3, tip=0.55, belly=0.75, ridges=1, groove=0.3, out=[0, 0, -1])
        W.clump([q(0, 0), q(t * 0.07, -0.14, -0.01), q(t * 0.12, -0.3, 0.0)], 0.045 * k, 0.02 * k, hug=False, root=0.5, tip=0.6, belly=0.8, ridges=1, groove=0.3, out=[0, 0, -1])


def last_hair():
    """long black hair: a braid lying round the head like a crown, soft waves down the back, a thick plait over her left shoulder with violet tips"""
    S = Sculpt(seed=4)
    S.cap(line(0.46, -0.1, -0.48, f=36, sb=60), th=0.05)
    S.blob([0, 0.5, 0.1], [1.24, 0.66, 1.2])
    S.blob([0, -0.1, 0.34], [1.3, 1.1, 0.78])
    for s in (-1, 1):                                                              # from the parting over the temples, then falling in waves
        for k in range(5):
            z = -0.47 + 0.15 * k
            S.clump([('xyz', s * 0.015, 0.65, z), (s * (22 + 15 * k), 0.62, 0.1), (s * (46 + 15 * k), 0.4 - 0.02 * k, 0.11), (s * (66 + 15 * k), 0.08 - 0.05 * k, 0.1), (s * (84 + 14 * k), -0.24 - 0.03 * k, 0.12)],
                    0.17, 0.075, (0.07, 0.13, 0.13, 0.12, 0.12), root=0.5, tip=0.35, belly=0.5, ridges=3)
        S.clump([(s * 32, 0.56), (s * 50, 0.34), (s * 60, 0.04, 0.04), (s * 57, -0.3, 0.09), (s * 49, -0.6, 0.14), (s * 54, -0.86, 0.15)], 0.095, 0.055, (0.08, 0.12, 0.1, 0.1, 0.12, 0.12), tip=0.06)
    for row, (y0, y1, n, lay, w) in enumerate(((0.55, -1.25, 9, 0.16, 0.19), (0.62, -0.75, 8, 0.24, 0.18))):       # the back: long waves in two layers, no ledge under the crown
        for k in range(n):
            a = 100 + 160 * (k + 0.5 * row) / (n - 0.5 * (1 - row))
            c, s_ = -cos(rad(a)), sin(rad(a))
            r = lambda q: 0.6 + q
            wv = 0.05 * (-1) ** k
            S.clump([('xyz', s_ * 0.3, 0.72, 0.18 + c * 0.24), ('xyz', s_ * r(lay * 0.8), y0 - 0.12, c * r(lay * 0.8)), ('xyz', s_ * r(lay + wv), 0.05, c * r(lay + wv)), ('xyz', s_ * r(lay - wv), (y1 + 0.05) / 2, c * r(lay - wv + 0.03)), ('xyz', s_ * r(lay + 0.05), y1 + 0.08 * (k % 2), c * r(lay + 0.08))],
                    w, 0.085, hug=False, root=0.4, tip=0.1, belly=0.5, ridges=3, groove=0.13, out=[s_, 0.12, c])
    # the crown braid: lies on the hair from ear to ear over the top
    C = Sculpt(seed=8)
    ring = []
    for a in np.linspace(-88, 88, 15):
        t = rad(a)
        k_ = 1 - 0.2 * max(0, (abs(a) - 62) / 24) ** 1.5
        ring.append((None, sin(t) * 0.86 * k_, 0.34 + cos(t) * 0.5, -0.1 - 0.1 * cos(t) + 0.12 * (1 - k_) * 5))
    track = [(k / 14, *q[1:]) for k, q in enumerate(ring)]
    plait(C, track, 19, 0.1, 0.0)
    P = Sculpt(seed=5)                                                             # the long plait, starting behind her left ear
    tr = [(0, -0.6, -0.26, 0.12), (0.12, -0.68, -0.4, -0.25), (0.26, -0.72, -0.54, -0.72), (0.38, -0.74, -0.8, -0.96), (1, -0.72, -2.2, -0.94)]
    at = plait(P, tr, 17, 0.165)
    T = Sculpt(seed=6)
    end = at(1.0)
    for k in range(6):                                                             # violet tips
        d = (k - 2.5) * 0.045
        T.clump([('xyz', end[0] + d * 0.3, end[1] + 0.05, end[2]), ('xyz', end[0] + d, end[1] - 0.17, end[2] - 0.02), ('xyz', end[0] + d * 1.7, end[1] - 0.4 - 0.05 * (k % 2), end[2])], 0.065, 0.05, hug=False, root=0.9, tip=0.08, belly=0.4, out=[d, 0, -1])
    W = Sculpt(res=0.018, k=0.02)
    for f in (0.42, 0.7):
        ribbon_round(W, at, f, 0.165 * (1 - 0.42 * f))
    W.clump([('xyz', end[0] + cos(rad(a)) * 0.12, end[1] + 0.03, end[2] + sin(rad(a)) * 0.105) for a in range(0, 361, 24)], 0.055, 0.04, hug=False, root=1, tip=1, ridges=0, out=[0.01, 1, 0])
    small_bow(W, [end[0], end[1] + 0.03, end[2] - 0.13], 1.15)
    return [S.piece('hair'), C.piece('hair'), P.piece('hair'), T.piece('hat'), W.piece('hat')]


def trick_hair():
    """a boy's windblown hair: many pointed locks thrown out from a whorl at the back, the fringe swept to his right (the mask sits on the left), ends flicking up"""
    S = Sculpt(seed=13)
    S.cap(line(0.42, -0.06, -0.38, f=38, sb=60), th=0.05)
    S.blob([0.02, 0.48, 0.08], [1.24, 0.66, 1.2])
    o = np.array([-0.06, 0.8, 0.26])
    for row, (n, y1, r1, w, flick) in enumerate(((19, -0.12, 0.74, 0.115, 0.1), (16, 0.2, 0.8, 0.12, 0.13), (13, 0.5, 0.78, 0.115, 0.15))):
        for k in range(n):
            a = 360 * (k + 0.5 * (row % 2)) / n + 7 * sin(k * 2.3 + row)
            c, s_ = -cos(rad(a)), sin(rad(a))
            fr = max(0, cos(rad(a)))
            if fr > (0.55, 0.62, 0.7)[row]:                                          # (the fringe has its own locks)
                continue
            y = y1 - 0.22 * (row == 0) * max(0, -cos(rad(a))) + 0.03 * sin(k * 1.9)
            tw = 0.1 * (1 if k % 3 else -1)                                         # some swing the other way
            S.clump([('xyz', *(o + np.array([s_ * 0.08, 0.02, c * 0.08]))), ('xyz', s_ * 0.42, 0.84 - 0.02 * row, 0.06 + c * 0.42), ('xyz', s_ * r1, y + (0.42 - 0.08 * row), c * r1), ('xyz', s_ * (r1 + 0.03) - c * tw * 0.5, y + 0.1, c * (r1 + 0.03) + s_ * tw * 0.5),
                     ('xyz', s_ * (r1 + flick) - c * tw, y - 0.02 + 0.06 * (k % 2), c * (r1 + flick) + s_ * tw)], w, 0.07, hug=False, root=0.5, tip=0.03, belly=0.45, ridges=2, groove=0.16, out=[s_, 0.6, c], sharp=1.6)
    for k, (a0, a1, y, w) in enumerate(((-46, -30, 0.36, 0.11), (-33, -14, 0.33, 0.12), (-20, 2, 0.36, 0.125), (-8, 17, 0.32, 0.125), (6, 32, 0.3, 0.12), (20, 46, 0.2, 0.115), (34, 58, 0.08, 0.1))):      # the fringe, swept across
        S.clump([('xyz', -0.1 + a0 * 0.006, 0.8, -0.12), (a0, 0.66, 0.13), (a0 * 0.45 + a1 * 0.55, 0.53, 0.14), (a1, y + 0.07, 0.1), (a1 + 6, y - 0.02, 0.13)], w, 0.065, (0.2, 0.18, 0.17, 0.12, 0.15), root=0.5, tip=0.03, belly=0.45, ridges=2, groove=0.16, sharp=1.6)
    for x, y, z, dx, dy, dz in ((0.04, 0.84, 0.26, 0.16, 0.22, 0.1), (-0.12, 0.85, 0.14, -0.1, 0.24, -0.08), (-0.2, 0.82, 0.34, -0.2, 0.17, 0.12), (0.12, 0.83, 0.4, 0.14, 0.14, 0.2)):          # a few standing up on top
        S.clump([('xyz', x, y - 0.08, z), ('xyz', x + dx * 0.4, y + dy * 0.7, z + dz * 0.4), ('xyz', x + dx, y + dy, z + dz)], 0.1, 0.06, hug=False, root=0.95, tip=0.03, belly=0.25, out=[-dx, 0.6, -dz], sharp=1.5)
    return [S.piece('hair')]


def tiny_hair():
    """under the hood: a thick straight fringe, cheeks framed, two short plaits hanging out in front with violet bows"""
    S = Sculpt(seed=17)
    S.cap(line(0.42, -0.2, -0.45, f=44, sb=62), th=0.05)
    S.blob([0, 0.3, 0.1], [1.3, 0.95, 1.2])
    for k, a in enumerate((-42, -29, -15, 0, 14, 28, 41)):
        S.clump([('xyz', a * 0.007, 0.64, -0.24), (a, 0.57), (a, 0.33 + 0.015 * (k % 2))], 0.105, 0.06, (0.08, 0.13, 0.08), root=0.7, tip=0.5, belly=0.55)
    W = Sculpt(res=0.018, k=0.02)
    for s in (-1, 1):
        for k in range(3):
            S.clump([(s * (46 + 12 * k), 0.52), (s * (57 + 9 * k), 0.2), (s * (60 + 7 * k), -0.18), ('xyz', s * 0.56, -0.5, -0.36)], 0.12, 0.06, (0.08, 0.1, 0.09, 0.09), root=0.6, tip=0.4, belly=0.5)
        at = plait(S, [(0, s * 0.56, -0.44, -0.38), (0.3, s * 0.62, -0.66, -0.72), (1, s * 0.66, -1.36, -0.84)], 9, 0.13, 0.25)
        e = at(1.0)
        for k in range(4):
            d = (k - 1.5) * 0.05
            S.clump([('xyz', *e), ('xyz', e[0] + d, e[1] - 0.12, e[2] - 0.02), ('xyz', e[0] + d * 1.8, e[1] - 0.24, e[2])], 0.055, 0.045, hug=False, root=0.9, tip=0.1, belly=0.4, out=[d, 0, -1])
        W.clump([('xyz', e[0] + cos(rad(a)) * 0.11, e[1] + 0.02, e[2] + sin(rad(a)) * 0.1) for a in range(0, 361, 24)], 0.05, 0.035, hug=False, root=1, tip=1, ridges=0, out=[0.01, 1, 0])
        small_bow(W, [e[0], e[1] + 0.02, e[2] - 0.12], 1.0)
    return [S.piece('hair'), W.piece('hat')]


HB = ((-1.8, -1.95, -1.4), (1.8, 0.24, 1.4))
JOBS = {
    'eni_wear': lambda: [piece(cloak('cloth'), (-2.35, -2.9, -1.1), (2.35, 1.0, 1.6), 0.04, G, weave(1)), piece(cloak('lining'), (-2.35, -2.9, -1.1), (2.35, 1.0, 1.6), 0.036, G), piece(cloak('edge'), (-2.35, -2.9, -1.15), (2.35, 1.0, 1.65), 0.028, G),
                         piece(cape(0), (-1.35, -0.1, -0.95), (1.35, 1.5, 0.95), 0.03, G, weave(2)), piece(cape(1), (-1.35, -0.1, -0.95), (1.35, 1.3, 0.95), 0.024, G),
                         piece(robe(True), *HB, 0.034, G, weave(3)), piece(robe(True, True), (-1.8, -1.85, -1.4), (1.8, -1.5, 1.4), 0.024, G),
                         piece(robe(False), (-1.6, -1.15, -1.2), (1.6, 0.24, 1.2), 0.032, G, weave(4)), piece(robe(False, True), (-1.6, -1.05, -1.2), (1.6, -0.7, 1.2), 0.024, G),
                         piece(panel('cloth'), (-0.75, -1.08, -0.72), (0.75, 0.85, -0.54), 0.018, G, seams(True)), piece(panel('edge'), (-0.75, -1.08, -0.72), (0.75, 0.85, -0.54), 0.014, G), piece(panel('eye'), (-0.5, -0.2, -0.72), (0.5, 0.24, -0.58), 0.012, G),
                         piece(lower(True), (-0.95, -1.8, -1.3), (0.95, 0.2, -0.6), 0.02, G, seams(False)), piece(lower(True, True), (-0.95, -1.8, -1.3), (0.95, 0.2, -0.6), 0.016, G),
                         piece(lower(False), (-0.95, -1.12, -1.15), (0.95, 0.2, -0.6), 0.02, G, seams(False)), piece(lower(False, True), (-0.95, -1.12, -1.15), (0.95, 0.2, -0.6), 0.016, G),
                         piece(bell('cloth'), (-1.0, -0.3, -1.0), (1.0, 1.12, 1.0), 0.028, G, weave(7)), piece(bell('lining'), (-1.0, -0.3, -1.0), (1.0, 1.0, 1.0), 0.026, G), piece(bell('edge'), (-1.0, -0.2, -1.0), (1.0, 0.18, 1.0), 0.022, G),
                         piece(hood_down(0), (-0.85, -0.35, 0.4), (0.85, 1.3, 1.45), 0.028, G, weave(8)), piece(hood_down(1), (-0.7, 0.3, 0.55), (0.7, 1.2, 1.25), 0.028, G)],
    'eye_hood': lambda: [piece(eye_hood('cloth'), (-1.45, -1.12, -1.15), (1.45, 1.16, 1.1), 0.03, G, weave(9)), piece(eye_hood('line'), (-1.6, -1.0, -1.2), (1.6, 1.0, 0.1), 0.02, G), piece(eye_hood('back'), (-0.5, -0.3, 0.5), (0.5, 0.45, 1.3), 0.015, G, smallest=10)],
    'eni_mask': lambda: [piece(mask_base, (-0.55, -0.68, -0.4), (0.55, 0.68, 0.1), 0.014, G), piece(mask_lines('dark'), (-0.4, -0.4, -0.4), (0.4, 0.2, 0.05), 0.01, G, smallest=10), piece(mask_lines('violet'), (-0.4, -0.5, -0.4), (0.4, 0.55, 0.05), 0.01, G, smallest=10)],
    'eni_doll': lambda: [piece(doll('cloth'), (-0.5, -0.6, -0.4), (0.5, 0.62, 0.4), 0.014, G, weave(11)), piece(doll('face'), (-0.25, 0.0, -0.32), (0.25, 0.52, 0.05), 0.012, G), piece(doll('lines'), (-0.16, 0.1, -0.32), (0.16, 0.34, -0.18), 0.006, G, smallest=10),
                         piece(doll('edge'), (-0.5, -0.05, -0.4), (0.5, 0.6, 0.05), 0.01, G)],
    'eni_float': lambda: [piece(skirt(0), (-1.95, -2.35, -1.55), (1.95, 0.24, 1.55), 0.032, G, weave(3)), piece(skirt(1), (-1.95, -2.35, -1.55), (1.95, 0.1, 1.55), 0.024, G, smallest=30),
                          piece(tail, (-1.15, -2.85, -0.95), (1.15, 0.24, 1.5), 0.03, G, lambda v, n: weave(4)(v, n) * (0.74 + 0.26 * sm(-2.6, -0.4, v[:, 1]))), piece(wisps, (-1.5, -2.7, -1.3), (1.5, -0.6, 1.6), 0.018, G, smallest=20),
                          piece(stole(0), (-0.9, -1.85, -1.4), (0.9, 0.2, -0.6), 0.02, G, seams(False)), piece(stole(1), (-0.9, -1.85, -1.4), (0.9, 0.2, -0.6), 0.016, G),
                          piece(torn_cloak('cloth'), (-2.4, -3.0, -1.1), (2.4, 1.0, 1.65), 0.036, G, weave(1)), piece(torn_cloak('lining'), (-2.4, -3.0, -1.1), (2.4, 1.0, 1.65), 0.036, G), piece(torn_cloak('edge'), (-2.4, -3.0, -1.15), (2.4, 1.0, 1.7), 0.026, G, smallest=30)],
    'eni_last': last_hair, 'eni_trick': trick_hair, 'eni_tiny': tiny_hair,
}
if __name__ == '__main__':
    out = {}
    for k, f in JOBS.items():
        if not want or k in want:
            print(k); out[k] = f()
    if 'eni_wear' in out:                                                                  # straight skirts and cloak: replaced by eni_float; tiny stand-ins keep the numbering
        for i in (0, 1, 2, 5, 6, 7, 8, 12, 13, 14, 15):
            out['eni_wear'][i] = piece(lambda p: norm(p) - 0.02, (-0.03,) * 3, (0.03,) * 3, 0.02, G, smallest=1)
    save(out)
