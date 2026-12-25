"""Series 117 Part 3: the forest behind the academy, at night. forest(K, cx, cz) adds it to a map (K = a tools/look_kit.py Kit, or anything with its methods).
Middle of the clearing = (cx, cz). Ren comes in along the trail from +Z (the academy's side). Branches to stand on: perch(k, q) -> (x, y, z) on top of
branch k ('stag', 'raven', 'left', 'high'), a share q of the way out."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p3_sculpts import limb_top

BARK, ROCK = (74, 64, 58), (96, 100, 98)
NEEDLE = [(26, 50, 46), (34, 62, 52), (22, 42, 42), (40, 70, 54)]
FERN = [(54, 92, 58), (44, 78, 54), (66, 104, 60)]
S = 4.0
TREES = {'A': (0, -7.5, 8.5, -8), 'B': (1, 9.0, 12.5, 176)}                       # perch trees: (model, x, z, yaw) from the middle of the clearing
LIMBS = {'stag': ('A', 0), 'high': ('A', 1), 'raven': ('B', 0), 'left': ('B', 1)}


def perch(name, q, cx=0.0, cz=0.0, flip=False):
    tr, limb = LIMBS[name]
    i, x, z, yaw = TREES[tr]
    lx, ly, lz = limb_top(i, limb, q)
    a, g = math.radians(yaw), -1 if flip else 1
    return cx + g * (x + S * (lx * math.cos(a) + lz * math.sin(a))), S * ly, cz + g * (z + S * (-lx * math.sin(a) + lz * math.cos(a)))


def forest(K, cx=0.0, cz=0.0, half=(46, 46), seed=5, flip=False):
    R = random.Random(seed)
    g, turn_ = (-1, 180) if flip else (1, 0)                                          # flip: the whole wood turned round by 180 degrees, the trail comes in from -Z
    sculpt = lambda ref, i, x, y, z, s, yaw=0, c=BARK, mat='Wood', name='OldTree', tilt=(0, 0): K.add('Sculpt', (s, s, s) if not isinstance(s, tuple) else s, (cx + g * x, y, cz + g * z), c, mat, rot=(tilt[0], yaw + turn_, tilt[1]), name=name, ref=ref, refI=i)

    def crown(x, z, s, y0, n=420, r=3.6):
        lumps = [[round(cx + g * x + R.uniform(-1.6, 1.6) * r / 3, 2), round(y0 + k * 2.6, 2), round(cz + g * z + R.uniform(-1.6, 1.6) * r / 3, 2), round(r * w, 2), round(r * 0.42 * w, 2), round(r * w, 2)] for k, w in enumerate((1.25, 1.1, 0.8))]
        K.foliage.append({'kind': 'crown', 'look': 'leaf', 'lumps': lumps, 'n': n, 'size': 1.7, 'colors': NEEDLE, 'seed': len(K.foliage) * 7 + 3})
    taken = []
    for i, x, z, yaw in TREES.values():
        sculpt('perch_tree', i, x, 0, z, S, yaw)
        crown(x * 1.25, z * 1.3, S, 20.0, 460, 4.6); taken.append((x, z, 6.0))
    trail = lambda z: 2.6 * math.sin(z / 9.0)                                      # the way in, winding a little
    tries = 0
    while len(taken) < 74 and tries < 6000:
        tries += 1
        x, z = R.uniform(-half[0], half[0]), R.uniform(-half[1], half[1])
        if math.hypot(x, z) < 11.5 or (z > 0 and abs(x - trail(z)) < 5.2) or any(math.hypot(x - a, z - b) < 5.4 for a, b, _ in taken):
            continue
        s = R.uniform(3.4, 5.4)
        sculpt('old_tree', R.randrange(3), x, 0, z, (s * R.uniform(0.85, 1.1), s * R.uniform(1.0, 1.3), s * R.uniform(0.85, 1.1)), R.uniform(0, 360), tuple(max(0, round(v * R.uniform(0.8, 1.08))) for v in BARK))
        taken.append((x, z, s))
        if 15 < math.hypot(x, z) < 44:                                                # (open sky over the clearing: the moon comes in)
            crown(x, z, s, s * R.uniform(3.7, 4.3), 280)
    for x, z, s, yaw, i in ((-10.5, -3.5, 1.7, 40, 0), (10.8, 2.0, 1.3, 200, 1), (12.6, 3.6, 0.8, 80, 0), (-12.0, -1.8, 0.8, 120, 1), (5.5, 18.0, 1.1, 10, 0), (-6.5, 21.0, 0.9, 300, 1)):   # mossy boulders
        sculpt('mossy_rock', i, x, 0, z, s, yaw, ROCK, 'Slate', 'MossyRock')
    sculpt('old_tree', 1, 14.0, 0.95, -3.0, (2.4, 3.2, 2.4), 0, BARK, name='FallenTree', tilt=(0, -80))                # one that fell long ago (pointing away from the clearing)
    # undergrowth: ferns at the feet of the trees, low bushes, dead leaves, thin dark grass
    lv = []
    spots = [(a + math.cos(t) * r, b + math.sin(t) * r) for a, b, s in taken for t, r in [(R.uniform(0, 6.28), R.uniform(1.8, 3.4)) for _ in range(2)]]
    for x, z in spots:
        if math.hypot(x, z) > 34 or math.hypot(x, z) < 6:
            continue
        n = R.randint(9, 13)
        for k in range(n):
            L = R.uniform(1.3, 2.3)
            lv.append([round(cx + g * x, 3), 0.02, round(cz + g * z, 3), round(360 * k / n + R.uniform(-12, 12), 1), round(R.uniform(28, 62), 1), round(L, 3), round(L * 0.2, 3), FERN[k % 3]])
    K.foliage.append({'kind': 'bouquet', 'stems': [], 'blooms': [], 'leaves': lv})
    for _ in range(26):
        a, r = R.uniform(0, 6.28), R.uniform(11, 32)
        x, z = math.cos(a) * r, math.sin(a) * r
        if z > 0 and abs(x - trail(z)) < 4:
            continue
        w = R.uniform(1.1, 2.0)
        K.foliage.append({'kind': 'crown', 'look': 'leaf', 'lumps': [[round(cx + g * x + R.uniform(-0.8, 0.8), 2), round(w * 0.45, 2), round(cz + g * z + R.uniform(-0.8, 0.8), 2), round(w, 2), round(w * 0.7, 2), round(w, 2)] for _ in range(2)], 'n': 170, 'size': 0.9, 'colors': NEEDLE, 'seed': len(K.foliage) * 5 + 1, 'floor': 0.05})
    K.foliage.append({'kind': 'fallen', 'at': [cx, cz], 'r': 15, 'n': 520, 'colors': [(92, 66, 44), (70, 58, 42), (104, 80, 50)], 'y': 0.05, 'seed': 9})
    K.emit('fog', [cx, 0.9, cz + g * 6], 90, box=[24, 0.4, 20], n=46, op=0.5, cols=[[0.2, 0.3, 0.44], [0.14, 0.22, 0.34]])
    K.emit('motes', [cx, 4.0, cz + g * 4], 60, box=[12, 4, 10], n=26, vel=[0.05, 0.05, 0], size=[0.05, 0.03], op=0.4, cols=[[0.5, 0.66, 0.9]])


if __name__ == '__main__':                                                            # a small map of its own for looking at it
    sys.path.insert(0, 'tools')
    from look_kit import Kit
    K = Kit('forest_test', ground=(240, 240), ground_color=(46, 58, 40))
    forest(K)
    K.grass([-44, 44, -40, 40], density=1.5, h=0.5, color=(58, 88, 48), wild=0.05)
    K.save()
