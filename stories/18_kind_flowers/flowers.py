"""Where the flowers grow: lists for story.blooms / map.blooms (preview/bloom.js): [x, y, z, yaw, size, kind, colour, t0, t1, pitch, roll]
  steps(path, t0, v, ...)   somebody walks along path = [(x, z), ...] from second t0 with v studs/s: out of every footstep flowers pop up, a moment after the foot has left
  meadow(area, n)           flowers standing everywhere in [x0, x1, z0, z1]        one(kind, x, z, ...)   a single one"""
import math, random
MIX = ['daisy', 'daisy', 'tulip', 'rose', 'poppy', 'cosmos', 'lavender', 'forget', 'forget', 'daisy', 'tulip', 'cosmos']
SIZE = dict(daisy=0.92, tulip=0.82, rose=0.78, poppy=0.84, cosmos=0.84, lavender=0.9, forget=1.15, sunflower=0.72)


def along(path, d):
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        if d <= L: return x0 + (x1 - x0) * d / L, z0 + (z1 - z0) * d / L, math.atan2(x1 - x0, z1 - z0)
        d -= L
    return None


def length(path): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:]))


def steps(path, t0=None, v=4.0, kinds=MIX, per=(2, 4), stride=1.5, gait=0.55, spread=0.5, size=0.8, seed=1, t1=None, lag=0.3, y=0.2, sun=0.0, keep=None, start=0.0):
    R = random.Random(seed); out = []; n = int(length(path) / stride)
    for i in range(int(start / stride), n + 1):
        q = along(path, i * stride)
        if not q: break
        x, z, a = q; s = 1 if i % 2 else -1; fx, fz = x + math.cos(a) * s * gait, z - math.sin(a) * s * gait
        for k in range(R.randint(*per)):
            r, b = spread * math.sqrt(R.random()), R.uniform(0, 6.283); X, Z = fx + r * math.cos(b), fz + r * math.sin(b); kd = 'sunflower' if R.random() < sun else R.choice(kinds)
            if keep and not keep(X, Z): continue
            out.append([round(X, 3), y if not callable(y) else y(X, Z), round(Z, 3), round(R.uniform(0, 360), 1), round(size * SIZE[kd] * R.uniform(0.84, 1.16), 3), kd, None, None if t0 is None else round(t0 + i * stride / v + lag + 0.11 * k, 3), t1])
    return out


def meadow(area, n, kinds=MIX, size=0.85, seed=2, y=0.2, t0=None, t1=None, keep=None, sun=0.0, when=None):
    R = random.Random(seed); x0, x1, z0, z1 = area; out = []
    for i in range(n):
        x, z = R.uniform(x0, x1), R.uniform(z0, z1); kd = 'sunflower' if R.random() < sun else R.choice(kinds)
        if keep and not keep(x, z): continue
        out.append([round(x, 3), y, round(z, 3), round(R.uniform(0, 360), 1), round(size * SIZE[kd] * R.uniform(0.8, 1.2), 3), kd, None, when(x, z) if when else t0, t1])
    return out


def one(kind, x, z, size=1.0, y=0.2, yaw=0, color=None, t0=None, t1=None, pitch=0, roll=0): return [x, y, z, yaw, size, kind, color, t0, t1, pitch, roll]
