"""Story 15: sculpted props -> shared/sculpt_sets.json. Run from the repo root: python3 stories/15_missing_posters/prop_shapes.py [name ...]
  big_hat   [0 felt, 1 leather band, 2 the dark lining]: Sheriff Barlow's hat; the opening is at y 0, the crown goes up to 1.25, the front is -Z
  teddy     [0 body, 1 muzzle + pads]      duck  [0 body, 1 beak]"""
import sys

import numpy as np

sys.path.insert(0, 'tools')
from sdf_sculpt import V, ellipsoid, noise, path, piece, save, smax, smin

want = sys.argv[1:]
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def crown(p, g=0.0):
    """the outside of the crown: an oval dome, a deep crease along the top, two finger dents in front"""
    x, y, z = p.T
    t = np.clip(y / 1.25, 0, 1)
    a, b = 0.86 - 0.16 * t ** 1.6 + g, 0.98 - 0.14 * t ** 1.4 + g
    r = np.hypot(x / a, z / b)
    d = (r - 1) * np.minimum(a, b)
    top = 1.2 + g + 0.14 * sm(0.4, -0.8, z) - 0.34 * np.exp(-(x / 0.24) ** 2) * sm(0.95, 0.5, np.abs(z)) + 0.05 * np.cos(np.clip(np.abs(x) / 0.5, 0, 1) * np.pi)
    d = smax(d, (y - top) * 0.8, 0.13)
    for s in (-1, 1):                                                                                      # where thumb and finger take hold of it
        d = smax(d, -(ellipsoid(p, (s * 0.72, 1.02, -0.74), (0.3, 0.42, 0.36))), 0.14)
    return d


def brim_y(x, z, r):
    """how high the brim is: dipping in front and behind, rolled up at both sides"""
    a = np.arctan2(x, -z)
    u = np.clip((r - 0.85) / 1.0, 0, 1.2)
    return -0.03 + (0.62 * np.sin(a) ** 2 * u ** 1.9 - 0.2 * np.cos(a) ** 2 * u ** 1.4)


def hat(p):
    x, y, z = p.T
    r = np.hypot(x / 0.96, z / 1.06)
    out = crown(p)
    br = np.maximum((np.abs(y - brim_y(x, z, r)) - 0.048) * 0.72, (r - 1.72) * 0.9)
    edge = np.hypot((r - 1.71) * 0.95, y - brim_y(x, z, np.full_like(r, 1.71))) - 0.066                       # the bound edge
    d = smin(smin(np.maximum(out, -0.03 - y), br, 0.09), edge * 0.8, 0.02)
    inner = np.maximum(crown(p, -0.075), -y - 0.4)
    return np.maximum(d, -inner) + 0.003 * noise(p, 26, 2)


def lining(p):
    """a thin black skin on the inside"""
    d = crown(p, -0.068)
    return np.maximum(np.maximum(d, -(d + 0.03)), 0.02 - p[:, 1])


def band(p):
    d = crown(p)
    k = np.maximum(d - 0.05, np.abs(p[:, 1] - 0.15 - 0.02 * p[:, 2]) - 0.1)
    st = np.minimum(np.abs(p[:, 1] - 0.15 - 0.02 * p[:, 2] - 0.075), np.abs(p[:, 1] - 0.15 - 0.02 * p[:, 2] + 0.075)) - 0.008
    k = np.maximum(k, -np.maximum(st, 0.035 - d))
    return np.maximum(k, -(d + 0.03))


def hat_tone(p, n):
    """worn felt: paler on the edges and the crease, a sweat line above the band"""
    r = np.hypot(p[:, 0] / 0.96, p[:, 2] / 1.06)
    inside = (crown(p, -0.05) < 0) & (p[:, 1] > 0.03)
    t = 0.95 + 0.1 * noise(p, 2.1, 5) + 0.05 * noise(p, 30, 1) + 0.2 * sm(1.6, 1.74, r) - 0.22 * np.exp(-((p[:, 1] - 0.3) / 0.07) ** 2) * (r < 1.1)
    return np.where(inside, 0.12, t)


def teddy(p):
    fur = lambda d: d - 0.012 * np.abs(noise(p, 15, 2))
    d = ellipsoid(p, (0, 0.42, 0), (0.36, 0.42, 0.3))
    d = smin(d, ellipsoid(p, (0, 1.05, -0.02), (0.36, 0.33, 0.32)), 0.05)
    for s in (-1, 1):
        d = smin(d, ellipsoid(p, (s * 0.29, 1.33, 0.02), (0.13, 0.13, 0.08)), 0.04)
        d = smin(d, path(p, [(s * 0.27, 0.68, -0.02), (s * 0.5, 0.5, -0.12), (s * 0.55, 0.32, -0.24)], [0.12, 0.13, 0.12], 0.04), 0.04)
        d = smin(d, path(p, [(s * 0.2, 0.12, -0.05), (s * 0.3, 0.06, -0.3), (s * 0.33, 0.1, -0.5)], [0.15, 0.15, 0.15], 0.04), 0.04)
    return fur(d)


def teddy_pads(p):
    d = smin(ellipsoid(p, (0, 0.96, -0.3), (0.16, 0.13, 0.12)), ellipsoid(p, (0, 0.4, -0.2), (0.22, 0.27, 0.13)), 0.01)
    for s in (-1, 1):
        d = np.minimum(d, np.minimum(ellipsoid(p, (s * 0.33, 0.1, -0.62), (0.1, 0.11, 0.05)), ellipsoid(p, (s * 0.29, 1.33, -0.05), (0.08, 0.08, 0.04))))
    return d


def duck(p):
    d = ellipsoid(p, (0, 0.24, 0.05), (0.27, 0.23, 0.34))
    d = smin(d, path(p, [(0, 0.28, 0.3), (0, 0.42, 0.42)], [0.12, 0.03], 0.03), 0.05)
    d = smin(d, ellipsoid(p, (0, 0.6, -0.12), (0.2, 0.2, 0.2)), 0.06)
    for s in (-1, 1):
        d = smin(d, ellipsoid(p, (s * 0.25, 0.28, 0.08), (0.06, 0.12, 0.2)), 0.02)
    return d


beak = lambda p: ellipsoid(p, (0, 0.55, -0.34), (0.11, 0.045, 0.1))
def tape(p):
    """a strip of cloth tape, 0.78 x 0.22, stuck down at both ends, bubbles and a wrinkle in the middle, its ends cut in teeth (front -Z)"""
    x, y, z = p.T
    zc = -0.012 - 0.016 * np.exp(-((x + 0.06 + 0.3 * y) / 0.035) ** 2) - 0.012 * np.exp(-((x - 0.17 + 0.2 * y) / 0.03) ** 2) - 0.007 * np.abs(noise(p, 8, 2))
    end = 0.39 - 0.028 * np.abs(((y * 13) % 1.0) - 0.5) * 2 + 0.01 * np.sin(y * 30)
    return np.maximum(np.maximum(np.abs(z - zc) - 0.0085, np.abs(y) - 0.11), np.abs(x) - end) * 0.7


def well(p):
    """the inside of the hat, seen from inside: a shaft of brown felt winding down and down (scale it up 12 times). The opening is at the top, y 3.9"""
    x, y, z = p.T
    a, r = np.arctan2(x, z), np.hypot(x, z)
    u = np.clip((3.9 - y) / 7.8, 0, 1)
    R = 1.55 - 0.72 * u ** 0.8 + 0.05 * np.sin(a * 2 + y * 0.9)
    fold = 0.1 * (1 - np.abs(np.sin((a * 3 + y * 2.6 + 0.5 * np.sin(a * 2)) / 2))) ** 1.6 + 0.045 * (1 - np.abs(np.sin(a * 5 - y * 1.7))) ** 2
    inn = r - R + fold * (0.6 + 0.6 * u)
    for y0, w in ((1.55, 0.1), (-0.9, 0.09), (-2.8, 0.08)):                                               # the sweatband, again and again: a leather ledge one can stand on
        inn = np.where(np.abs(y - y0) < w, np.maximum(inn, r - R + 0.42), inn)
    return np.maximum(-inn, r - 1.86) * 0.7


def well_tone(p, n):
    u = np.clip((3.9 - p[:, 1]) / 7.8, 0, 1)
    band = np.zeros(len(p))
    for y0, w in ((1.55, 0.11), (-0.9, 0.1), (-2.8, 0.09)):
        band = np.maximum(band, np.abs(p[:, 1] - y0) < w)
    return (0.95 - 0.5 * u) * (1 + 0.05 * noise(p, 16, 2)) * np.where(band > 0, 0.6, 1.0)


def pumpkin(p):
    x, y, z = p.T
    a = np.arctan2(x, z)
    d = ellipsoid(p, (0, 0.4, 0), (0.56, 0.42, 0.56)) + 0.075 * (1 - np.abs(np.sin(a * 4.5))) ** 2 * np.clip(np.hypot(x, z) / 0.4, 0, 1)
    return smax(d, -ellipsoid(p, (0, 0.86, 0), (0.16, 0.1, 0.16)), 0.08)


stem = lambda p: path(p, [(0, 0.7, 0), (0.02, 0.88, 0), (0.12, 1.0, 0.03)], [0.09, 0.055, 0.05], 0.03)


B = lambda fn, x, y0, y1, z0, z1, res, c, **k: piece(fn, (-x, y0, z0), (x, y1, z1), res, c, **k)
ALL = {'hat_well': lambda: [piece(well, (-1.95, -3.95, -1.95), (1.95, 3.95, 1.95), 0.045, [116, 72, 44], tone=well_tone)], 'pumpkin': lambda: [B(pumpkin, 0.66, -0.06, 0.95, -0.66, 0.66, 0.026, [232, 122, 34]), B(stem, 0.25, 0.65, 1.08, -0.15, 0.2, 0.016, [96, 104, 52])],
       'tape_strip': lambda: [piece(tape, (-0.42, -0.14, -0.07), (0.42, 0.14, 0.02), 0.0055, [126, 58, 200], tone=lambda p, n: 0.96 + 0.05 * np.sin(p[:, 1] * 190) + 0.12 * np.clip(-n[:, 2], 0, 1) * (np.abs(n[:, 0]) > 0.2))],
       'big_hat': lambda: [B(hat, 1.85, -0.45, 1.6, -2.0, 2.0, 0.03, [112, 70, 40], tone=hat_tone), B(band, 1.1, -0.05, 0.4, -1.2, 1.2, 0.018, [58, 34, 22]), B(lining, 1.0, -0.05, 1.5, -1.1, 1.1, 0.03, [16, 10, 9])],
       'teddy': lambda: [B(teddy, 0.8, -0.2, 1.6, -0.8, 0.5, 0.024, [176, 120, 72]), B(teddy_pads, 0.6, -0.1, 1.5, -0.8, 0.1, 0.018, [236, 206, 164])],
       'duck': lambda: [B(duck, 0.4, -0.05, 0.9, -0.5, 0.6, 0.02, [255, 208, 40]), B(beak, 0.2, 0.4, 0.7, -0.5, -0.2, 0.012, [246, 130, 34])]}
if __name__ == '__main__':
    out = {}
    for n in want or ALL:
        print(n); out[n] = ALL[n]()
    save(out, 'sculpt_sets.json')
