"""Ren's shark slippers (user: "he's a boy, maybe a shark instead of a bunny") -> shared/hair.json 'shark18r', 'shark18l'.   python3 stories/18_kind_flowers/shark_shoe.py
Coordinates of a leg: its middle is 0, the ground y -1, front -z. Pieces: 0 blue back with fins and tail, 1 white belly and jaw, 2 red mouth, 3 teeth, 4 eye whites, 5 dark things (pupils, nostrils), 6 eyelids, 7 glints, 8 rubber sole with a tread, 9 the white fin on it"""
import sys
import multiprocessing as mp
import numpy as np
sys.path.insert(0, 'tools')
from hair_sculpt import save  # noqa: E402
from sdf_sculpt import V, box, capsule, ellipsoid, noise, piece, smax, smin, turn  # noqa: E402
O = 0.1                                                                         # pushed outward: the two sharks never touch each other


def make(s):
    """s = +1 right foot, -1 left foot (the side fin looks outward)"""
    X = lambda p: p - V(s * O, 0, 0)
    def foot(q, r=0.0):                                                        # the sock part: round all over, and wide enough for the whole foot
        d = box(q, (0, -0.79, 0.06), (0.62, 0.235, 0.66), 0.225); return d - r
    def body(q):
        d = foot(q); d = smin(d, ellipsoid(q, (0, -0.61, -0.68), (0.57, 0.32, 0.46)), 0.14); d = smin(d, ellipsoid(q, (0, -0.55, -1.04), (0.37, 0.19, 0.3)), 0.16); d = smin(d, ellipsoid(q, (0, -0.94, -0.78), (0.47, 0.11, 0.46)), 0.05)      # head, a snout that sticks out, the lower jaw
        return np.maximum(d, -0.985 - q[:, 1])
    def mouth(q): a = ellipsoid(q, (0, -0.795, -1.12), (0.43, 0.105, 0.42)); return smin(a, ellipsoid(q, (0, -0.76, -0.95), (0.6, 0.05, 0.3)), 0.05)      # wide open, the corners turned up: he grins
    def split(q): return q[:, 1] + 0.78 - 0.1 * np.clip(q[:, 2] - 0.2, 0, 1) + 0.02 * np.sin(q[:, 2] * 7)       # the line between blue and white
    fuzz = lambda q: 0.0016 * noise(q, 70, 3)
    def fins(q):
        y, z = q[:, 1], q[:, 2]; u = np.clip((y + 0.36) / 0.5, 0, 1)            # the fin everybody knows, on the instep: a curved front edge, leaning back
        f = np.maximum(np.maximum(-0.98 + 0.5 * u ** 0.8 - z, z + 0.5 - 0.02 * u), np.maximum(y - 0.16, -0.5 - y)) * 0.8; f = smax(f, np.abs(q[:, 0]) - 0.07 * (1 - 0.6 * u), 0.05) - 0.015
        w = turn(q, (s * 0.58, -0.8, -0.16), 0, 0, s * 24); x = s * w[:, 0] - 0.5; v = np.clip(x / 0.34, 0, 1); g = np.maximum(np.maximum(-x - 0.1, x - 0.34), np.abs(w[:, 2] + 0.18 - 0.2 * v) - 0.17 * (1 - 0.72 * v)) * 0.8; g = smax(g, np.abs(w[:, 1] + 0.8) - 0.04, 0.04) - 0.012      # the side fin, outward
        m = y + 0.56; t = np.maximum(np.maximum(0.6 - z, z - 0.72 - 0.62 * np.abs(m + 0.02)), np.abs(z - 0.72 - 0.66 * np.abs(m)) - 0.2 * (1 - np.clip(np.abs(m) * 1.8, 0, 0.9))) ; t = np.maximum(t, np.maximum(m - 0.5, -m - 0.28)) * 0.75; t = smax(t, np.abs(q[:, 0]) - 0.075, 0.05) - 0.018      # the tail at the heel
        return smin(smin(f, g, 0.03), t, 0.03)
    def gills(q): return np.min([box(turn(q, (0, -0.58, -0.2 + 0.1 * k), 16), (0, -0.58, -0.2 + 0.1 * k), (2, 0.095 - 0.012 * k, 0.014), 0.01) for k in range(3)], 0)
    def blue(p):
        q = X(p); d = smin(body(q) + fuzz(q), fins(q), 0.06); d = np.maximum(d, -np.maximum(gills(q), 0.585 - np.abs(q[:, 0]))); d = np.maximum(d, -mouth(q)); return np.maximum(d, -np.where(fins(q) < 0.03, np.minimum(split(q), 9.0) + (np.abs(q[:, 0]) > 0.5) * 0.3, split(q)) * 0.95)
    def white(p):
        q = X(p); return np.maximum(np.maximum(body(q) + fuzz(q) + 0.003, -mouth(q)), split(q) * 0.95)
    def red(p):
        q = X(p); return np.maximum(np.maximum(ellipsoid(q, (0, -0.8, -0.68), (0.52, 0.15, 0.34)), body(q) + 0.03), -0.95 - q[:, 1])
    def teeth(p):
        q = X(p); d = None
        for up in (-1, 1):
            n = 4 if up < 0 else 3
            for k in range(-n, n + 1):                                          # clean little triangles along both lips
                a = k * (0.3 if up < 0 else 0.34); R = (0.415, 0.4) if up < 0 else (0.375, 0.36); x, z = R[0] * np.sin(a), -0.86 - R[1] * np.cos(a) * 0.98; y = (-0.69 + 0.012 * abs(k)) if up < 0 else -0.895 + 0.01 * abs(k); h = (0.14 if up < 0 else 0.085) - 0.01 * abs(k)
                c, sn = np.cos(a), np.sin(a); ux, uz = (q[:, 0] - x) * c + (q[:, 2] - z) * sn * 1, -(q[:, 0] - x) * sn + (q[:, 2] - z) * c; t = (q[:, 1] - y) * up / h; e = np.maximum(np.maximum(np.abs(ux) - 0.066 * (1 - np.clip(t, 0, 1)), np.abs(uz) - 0.03 * (1 - 0.6 * np.clip(t, 0, 1))), np.maximum(-t * h - 0.03, t * h - h)) * 0.8; d = e if d is None else np.minimum(d, e)
        return d - 0.006
    eye = lambda p: np.minimum(*[ellipsoid(X(p), (k * 0.33, -0.4, -0.87), (0.15, 0.17, 0.13)) for k in (-1, 1)])
    def dark(p):
        q = X(p); d = np.minimum(*[ellipsoid(q, (k * 0.33 - k * 0.03, -0.41, -0.975), (0.082, 0.105, 0.045)) for k in (-1, 1)])
        for k in (-1, 1): d = np.minimum(d, ellipsoid(q, (k * 0.11, -0.47, -1.295), (0.03, 0.02, 0.03)))
        return d
    lids = lambda p: np.minimum(*[np.maximum(ellipsoid(X(p), (k * 0.33, -0.4, -0.87), (0.168, 0.188, 0.148)), -(X(p)[:, 1] + 0.325 - k * 0.5 * (X(p)[:, 0] - k * 0.33))) for k in (-1, 1)])      # eyelids, cheeky: lower towards the nose
    glint = lambda p: np.minimum(*[ellipsoid(X(p), (k * 0.33 - k * 0.03 + 0.03, -0.37, -1.005), (0.026, 0.032, 0.018)) for k in (-1, 1)])
    def sole(p):                                                               # rubber, with a tread of zigzags like rows of teeth
        q = X(p); d = np.maximum(body(q * V(1, 0, 1) + V(0, -0.9, 0)) - 0.025, np.abs(p[:, 1] + 0.972) - 0.03); tri = np.abs(((q[:, 0] * 5.0) % 1.0) - 0.5) * 2; g = np.abs(((q[:, 2] + 0.09 * tri) * 6.2) % 1.0 - 0.5) - 0.2       # grooves
        ring = body(q * V(1, 0, 1) + V(0, -0.9, 0)) + 0.07; plate = np.hypot(q[:, 0] * 1.0, q[:, 2] + 0.02) - 0.31; gr = np.maximum(np.maximum(g * 0.1, ring), np.maximum(-plate, q[:, 1] + 0.986)); return np.maximum(d, -gr)
    def badge(p):                                                              # a white shark fin and two waves in the middle of the sole
        q = X(p); u, v = q[:, 0] * -s, -(q[:, 2] + 0.02); t = np.clip((v + 0.06) / 0.28, 0, 1); f = np.maximum(np.maximum(-0.06 - v, v - 0.22), np.maximum(-0.15 + 0.2 * t ** 0.8 - u, u - 0.15 - 0.03 * np.sin(t * 3.14) + 0.07 * t))
        w = np.minimum(np.abs(v + 0.11 + 0.02 * np.sin(u * 28)), np.abs(v + 0.18 + 0.02 * np.sin(u * 28))) - 0.018; w = np.maximum(w, np.abs(u) - 0.2); return np.maximum(np.minimum(f, w), np.abs(q[:, 1] + 1.004) - 0.008)
    plush = lambda v, n: 0.98 + 0.025 * noise(v, 40, 2) + 0.03 * noise(v, 90, 5); deep = lambda v, n: plush(v, n) * (0.9 + 0.16 * np.clip((v[:, 1] + 0.8) * 2, 0, 1))
    lo, hi = (-1.1, -1.03, -1.42), (1.1, 0.3, 1.16); P = lambda f, r, c, t=None, **k: piece(f, lo, hi, r, c, tone=t, smallest=20, **k)
    return [P(blue, 0.018, [74, 128, 178], deep), P(white, 0.018, [240, 245, 250], plush), P(red, 0.03, [206, 62, 82]), P(teeth, 0.012, [255, 255, 250]), P(eye, 0.018, [255, 255, 255]), P(dark, 0.012, [22, 26, 34]), P(lids, 0.016, [58, 104, 150], plush), P(glint, 0.008, [255, 255, 255]), P(sole, 0.014, [66, 104, 150]), P(badge, 0.01, [250, 252, 255])]


if __name__ == '__main__':
    with mp.Pool(2) as pool: a, b = pool.map(make, (1, -1))
    save({'shark18r': a, 'shark18l': b})
