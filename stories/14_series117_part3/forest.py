"""Series 117 Part 3: the forest behind the academy, at night (user: "make the forest more intimidating"; "alpha masking and fractal tree and displacement mapping").
forest(K, cx, cz) adds it to a map (K = a tools/look_kit.py Kit). Middle of the clearing = (cx, cz). Ren comes in along the trail from +Z (flip=True: from -Z, the academy's side).

  THE MAW      z +51: two trees grown together over the path into a face with an open mouth, roots for teeth, eyes that open (ambient 'eyes'); mist comes out of it
  THE THROAT   z +20 .. +46: the trail (2.6 * sin(z / 9)) under ribs of roots, thorns on both sides
  THE CLEARING r 9 round the middle, claw trees leaning in from all sides; perch trees for the hunters: perch(name, q) = a point on a branch ('stag', 'raven', 'left', 'high')
  Everywhere   fractal dead trees, trees with hollow faces, stag-skull totems and old arrows (hunters' ground), bone charms, cobwebs, eyes between the trunks. No birds."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p3_sculpts import limb_top

BARK, BARK2, ROCK, BONE = (66, 58, 54), (54, 48, 47), (88, 90, 92), (206, 196, 172)
FERN = [(48, 78, 56), (38, 64, 50), (60, 88, 60)]
S = 4.0
TREES = {'A': (0, -7.5, 8.5, -8), 'B': (1, 9.0, 12.5, 176)}                       # perch trees: (model, x, z, yaw) from the middle of the clearing
LIMBS = {'stag': ('A', 0), 'high': ('A', 1), 'raven': ('B', 0), 'left': ('B', 1)}
trail = lambda z: 2.6 * math.sin(z / 9.0) * min(1.0, max(0.0, (53 - z) / 8))      # the way in, winding; straight through the mouth


def perch(name, q, cx=0.0, cz=0.0, flip=False):
    tr, limb = LIMBS[name]
    i, x, z, yaw = TREES[tr]
    lx, ly, lz = limb_top(i, limb, q)
    a, g = math.radians(yaw), -1 if flip else 1
    return cx + g * (x + S * (lx * math.cos(a) + lz * math.sin(a))), S * ly, cz + g * (z + S * (-lx * math.sin(a) + lz * math.cos(a)))


def forest(K, cx=0.0, cz=0.0, half=(46, 46), seed=5, flip=False):
    R = random.Random(seed)
    g, turn_ = (-1, 180) if flip else (1, 0)                                          # flip: the whole wood turned round by 180 degrees
    W = lambda x, z: (cx + g * x, cz + g * z)

    def sculpt(ref, i, x, y, z, s, yaw=0, c=BARK, mat='Wood', name='OldTree', tilt=(0, 0)):
        s = s if isinstance(s, tuple) else (s, s, s); X, Z = W(x, z)
        K.add('Sculpt', s, (X, y, Z), c, mat, rot=(tilt[0], yaw + turn_, tilt[1]), name=name, ref=ref, refI=i, tile=1)

    def tree(kind, x, z, s, far=False, tatters=0):
        X, Z = W(x, z); look = 'leaf' if tatters else None
        K._fractal(kind, look, [(34, 48, 38), (28, 40, 34), (42, 56, 40)] if tatters else None, X, Z, s, 0.0, leaves=tatters, size=1.5, twigs=16 if far else 44, moss=2 if far else 6, bark=(70, 62, 60))
        if far:
            K._groves_last['trees'][-1][5] += 10

    def eyes(x, y, z, size=0.5, c=(214, 222, 128), at=(0, 0)):
        X, Z = W(x, z); tx, tz = W(*at)
        K.ambient.append({'kind': 'eyes', 'at': [round(X, 2), y, round(Z, 2)], 'yaw': round(math.degrees(math.atan2(tx - X, tz - Z)), 1), 'color': list(c), 'size': size})
    # ================================================================ the ground
    n = 8
    lanes = [(*W(trail(8 + k * 6), 8 + k * 6), *W(trail(14 + k * 6), 14 + k * 6), 2.3) for k in range(n)]
    x0, x1 = sorted((cx - 48, cx + 48)); z0, z1 = sorted((cz + g * -46, cz + g * 57))
    K.terrain([x0, x1, z0, z1], 1.5, y=0.03, color=(58, 50, 44), flat=[(*W(0, 0), 8.6)], lanes=lanes, seed=4)
    # ================================================================ the maw
    MZ, MS = 51.0, 4.6
    sculpt('maw', 0, 0, 0, MZ, MS, 180, BARK2, name='Maw')
    for s, k in ((-1, 1.0), (1, 0.9)):                                             # its eyes, deep in the hollows: closed most of the time
        X, Z = W(s * 0.5 * MS, MZ + 0.36 * MS)
        K.ambient.append({'kind': 'eyes', 'at': [round(X, 2), round(2.77 * MS, 2), round(Z, 2)], 'yaw': turn_ + s * g * 8, 'color': [255, 92, 26], 'size': round(1.9 * k, 2), 'gap': 0.0})
    X, Z = W(1.5, MZ + 13)
    K.add('Ball', (0.1, 0.1, 0.1), (X, 8.5, Z), (150, 170, 220), 'Neon', name='MawLight', transp=1, light={'color': [150, 172, 230], 'i': 9, 'r': 26})          # so the face can be read in the dark
    K.emit('fog', [W(0, MZ)[0], 1.0, W(0, MZ)[1]], 110, box=[4.4, 0.7, 1.5], n=26, size=[2.6, 5.5], vel=[0, 0.05, 0.9 * g], life=[5, 8], op=0.55, cols=[[0.22, 0.27, 0.34], [0.14, 0.18, 0.25]])
    taken = [(0.0, MZ, 9.5)]
    for i, x, z, yaw in TREES.values():
        sculpt('perch_tree', i, x, 0, z, S, yaw, name='PerchTree'); taken.append((x, z, 6.0))
    # trees with faces: beside the path and round the clearing, all looking at whoever walks there
    for x, z, s, i in ((-10.5, 45, 5.4, 0), (10.8, 41, 5.0, 1), (-7.6, 31, 4.7, 2), (9.2, 25.5, 5.2, 0), (-9.6, 19.5, 5.0, 1), (13.4, -5.5, 5.4, 2), (-13.2, -4.5, 5.6, 0), (2.8, -14.2, 5.8, 1), (-7.0, -12.5, 5.0, 2)):
        tx, tz = (trail(z), z) if z > 15 else (0, 0)
        sculpt('dread_tree', i, x, 0, z, (s * 0.95, s * R.uniform(1.0, 1.15), s * 0.95), math.degrees(math.atan2(x - tx, z - tz)), tuple(round(v * R.uniform(0.85, 1.1)) for v in BARK), name='DreadTree'); tree('dead', x, z, s * 0.21); taken.append((x, z, 4.6))                # (a fractal tree grows on out of the trunk with the face)
    # the wall of the wood on both sides of the mouth, then the wood itself
    for s in (-1, 1):
        for k in range(6):
            for row in range(2):
                x, z = s * (12.8 + k * 6.0 + R.uniform(-1.2, 1.2) + 3 * row), 53.5 - 5.5 * row + R.uniform(-1.3, 1.3)
                if any(math.hypot(x - a, z - b) < 4.4 for a, b, _ in taken):
                    continue
                tree('grim' if (k + row) % 3 else 'dead', x, z, R.uniform(0.95, 1.3), far=k > 3, tatters=240 if (k + row) % 2 else 0); taken.append((x, z, 4))
    tries = 0
    while len(taken) < 84 and tries < 9000:
        tries += 1
        x, z = R.uniform(-half[0], half[0]), R.uniform(-half[1], 45)
        if math.hypot(x, z) < 12.5 or (z > 0 and abs(x - trail(z)) < 6.0) or any(math.hypot(x - a, z - b) < 5.2 for a, b, _ in taken):
            continue
        d = min(math.hypot(x, z), abs(x - trail(z)) + (0 if z > 0 else 99))
        tree('grim' if R.random() < 0.62 else 'dead', x, z, R.uniform(0.85, 1.35), far=d > 21, tatters=240 if R.random() < 0.4 else 0); taken.append((x, z, 4))
    # ================================================================ the throat: ribs of roots over the trail, thorns, crawling roots
    for z, s in ((44.0, 5.0), (37.5, 4.7), (31.0, 5.2), (25.0, 4.6), (19.0, 4.9)):
        dx = trail(z + 1) - trail(z - 1)
        sculpt('root_rib', 0, trail(z), 0, z, (s, s * R.uniform(0.95, 1.12), s), math.degrees(math.atan2(dx, 2)) + R.uniform(-5, 5), BARK2, name='RootRib')
    z = 47.5
    k = 0
    while z > 12:
        for s in (-1, 1):
            q = R.uniform(1.5, 2.2)
            sculpt('bramble', k % 2, trail(z) + s * R.uniform(4.3, 5.4), 0.02, z + R.uniform(-1, 1), (q, q * R.uniform(0.9, 1.4), q), 90 + R.uniform(-25, 25), (52, 42, 44), name='Thorns'); k += 1
        z -= R.uniform(3.6, 4.6)
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.3
        if abs(math.sin(a) * 10.4) < 3.4 and math.cos(a) > 0:
            continue
        sculpt('bramble', k % 2, math.sin(a) * 10.8, 0.02, math.cos(a) * 10.8, (2.0, 2.4, 2.0), math.degrees(a) + R.uniform(-20, 20), (52, 42, 44), name='Thorns')
    for x, z, s, yaw in ((5.0, 41, 1.9, 80), (-3.0, 34, 1.7, -75), (6.4, 28.5, 2.0, 60), (-3.6, 22.4, 1.8, -95), (-7.8, 3.5, 2.2, -110), (8.2, 0.5, 2.0, 95), (3.4, -9.0, 2.1, 165), (-5.4, -7.6, 1.8, -150)):
        sculpt('claw_root', 0, x, 0.0, z, s, yaw, BARK2, name='ClawRoot')
    for x, z, s, yaw, i in ((-11.2, 1.0, 1.6, 40, 0), (11.6, 5.0, 1.3, 200, 1), (7.4, 34.5, 1.1, 10, 0), (-6.2, 39.0, 0.9, 300, 1)):                                      # boulders
        sculpt('mossy_rock', i, x, 0, z, s, yaw, ROCK, 'Slate', 'MossyRock')
    # ================================================================ hunters' ground: stag skulls on stakes, arrows nobody came back for, bones on strings
    B = lambda size, x, y, z, c, mat='Wood', rot=(0, 0, 0), name='Totem', **kw: K.add('Block', size, (W(x, z)[0], y, W(x, z)[1]), c, mat, rot=(rot[0], rot[1] + turn_, rot[2]), name=name, **kw)

    def rod(p0, p1, d, c, mat='Wood', name='Rod'):
        (ax, az), (bx, bz) = W(p0[0], p0[2]), W(p1[0], p1[2]); dx, dy, dz = bx - ax, p1[1] - p0[1], bz - az; h = math.hypot(dx, dz)
        K.add('Cylinder', (math.hypot(h, dy), d, d), ((ax + bx) / 2, (p0[1] + p1[1]) / 2, (az + bz) / 2), c, mat, rot=(0, -math.degrees(math.atan2(dz, dx)), math.degrees(math.atan2(dy, h))), name=name)

    def charm(x, y, z, l, k):
        """a string with little bones and a feather"""
        rod((x, y, z), (x, y - l, z), 0.035, (120, 104, 84), 'Fabric', 'CharmString')
        for j in range(3):
            yy = y - l * (0.42 + 0.26 * j); a = 40 * j + 25 * k
            X, Z = W(x, z)
            K.add('Cylinder', (0.42 - 0.05 * j, 0.075, 0.075), (X, yy, Z), BONE, rot=(0, a, 14 - 9 * j), name='CharmBone')
            for e in (-1, 1):
                K.add('Ball', (0.13, 0.12, 0.13), (X + math.cos(math.radians(a)) * e * (0.2 - 0.02 * j), yy + e * 0.05, Z - math.sin(math.radians(a)) * e * (0.2 - 0.02 * j)), BONE, name='CharmBone')

    def totem(x, z, face, s=1.0, tilt=0.0):
        """the hunters' warning: a stag's skull on a stake, a ragged strip of cloth, bones on strings"""
        a = math.degrees(math.atan2(x - face[0], z - face[1]))
        rod((x, -0.3, z), (x + math.sin(math.radians(tilt)) * 6.4 * s, 6.4 * s, z), 0.34 * s, (62, 46, 36), 'Wood', 'Totem')
        tx = x + math.sin(math.radians(tilt)) * 6.4 * s
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        rod((tx * 0.97 + x * 0.03 - c * 1.35 * s, 5.0 * s, z + q * 1.35 * s), (tx * 0.97 + x * 0.03 + c * 1.35 * s, 5.2 * s, z - q * 1.35 * s), 0.2 * s, (70, 52, 40), 'Wood', 'TotemBar')
        fx, fz = tx - q * -0.62 * s, z - c * -0.62 * s
        for i, col in ((0, (214, 204, 180)), (1, (186, 170, 142))):
            sculpt('hunter_stag', i, tx + q * 0.75 * s, 6.3 * s, z + c * 0.75 * s, 1.55 * s, a, col, 'SmoothPlastic', 'TotemSkull')
        for e in (-1, 1):
            charm(tx + e * c * 1.15 * s, 5.05 * s, z - e * q * 1.15 * s, 1.7 * s, e + 2)
        for k in range(2):                                                              # rags
            X, Z = W(tx + (0.3 - 0.5 * k) * c, z - (0.3 - 0.5 * k) * q)
            K.add('Ribbon', (1, 1, 1), (X, 5.1 * s, Z), ((92, 26, 26), (58, 44, 40))[k], 'Fabric', name='TotemRag', path=[[0, 0, 0], [0.1, -0.7 * s, 0.12], [-0.08, -1.5 * s, 0.05], [0.14, -2.3 * s - 0.5 * k, 0.16]], ups=[[0, 0, 1], [0.3, 0, 1], [-0.2, 0, 1], [0.3, 0, 1]], w=0.5 * s, dside=True)
        taken.append((x, z, 1.5))
    totem(-8.8, 56.0, (-1.0, 70), 1.15, -5); totem(8.6, 55.6, (1.0, 70), 1.05, 6)
    totem(6.3, 33.6, (trail(36), 38), 0.9, 7); totem(-9.0, -7.6, (0, 0), 1.05, -6); totem(9.8, -1.6, (0, 0), 0.95, 5)

    def old_arrow(x, y, z, yaw, pitch):
        """an old black arrow stuck in something: (x, y, z) = where it went in, it sticks out toward yaw / pitch"""
        a, e = math.radians(yaw), math.radians(pitch); L = 2.5; ux, uy, uz = math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)
        rod((x - ux * 0.2, y - uy * 0.2, z - uz * 0.2), (x + ux * L, y + uy * L, z + uz * L), 0.075, (44, 36, 34), 'Wood', 'OldArrow')
        for k in range(3):
            q = 0.86 + 0.0 * k; X, Z = W(x + ux * L * q, z + uz * L * q)
            K.add('Block', (0.55, 0.24, 0.02), (X, y + uy * L * q, Z), (92, 32, 28), 'Fabric', rot=(120 * k, -math.degrees(math.atan2(g * uz, g * ux)), math.degrees(e)), name='OldArrowVane')
    for (tx, tz), hs in (((-10.5, 45), (4.6, 7.2)), ((9.2, 25.5), (3.6, 5.4, 6.1)), ((-7.6, 31), (5.0,)), ((13.4, -5.5), (4.2, 6.6)), ((-13.2, -4.5), (3.8, 5.0, 7.4)), ((-7.5, 8.5), (6.5,))):
        for j, h in enumerate(hs):
            px, pz = (trail(tz), tz) if tz > 15 else (0, 0); a = math.degrees(math.atan2(px - tx, pz - tz)) + (-28, 14, 34)[j]
            old_arrow(tx + math.sin(math.radians(a)) * 0.95, h, tz + math.cos(math.radians(a)) * 0.95, a, 18 + 9 * j)
    for x, z, a in ((-4.6, 6.4, 30), (5.2, -5.6, 200), (3.6, 24, 250), (-1.6, 40.5, 80)):
        old_arrow(x, 0.0, z, a, 62)
    for z, s, k in ((44.0, 5.0, 0), (31.0, 5.2, 1), (25.0, 4.6, 2)):                       # charms hanging in the ribs
        charm(trail(z) + (0.9, -1.2, 0.7)[k], 9.4 if k != 2 else 8.7, z, (2.8, 3.4, 2.2)[k], k)
    # cobwebs, dead still
    for x, y, z, yaw, w in ((-8.6, 5.6, 26.5, 62, 6.5), (8.6, 6.4, 35.0, -70, 7.5), (-10.4, 5.2, 2.0, 84, 7.0), (6.0, 7.4, -12.0, 168, 7.0)):
        X, Z = W(x, z)
        K.add('Block', (w, w, 0.02), (X, y, Z), (220, 226, 240), name='Cobweb', rot=(0, yaw + turn_, 0), transp=1, noShadow=True, text={'text': '', 'image': '/stories/14_series117_part3/assets/web.png', 'bg': None, 'res': 1024, 'both': True})
    # ================================================================ what looks back
    for k in range(20):
        for _ in range(60):
            z = R.uniform(-22, 48); s = R.choice((-1, 1)); x = trail(max(0, z)) + s * R.uniform(8.5, 19)
            if math.hypot(x, z) > 11 and not any(math.hypot(x - a, z - b) < 1.7 for a, b, _r in taken):
                break
        eyes(round(x, 2), round(R.choice((1.0, 1.6, 2.4, 4.4, 6.8, 9.0)), 2), round(z, 2), round(R.uniform(0.34, 0.62), 2), R.choice(((214, 222, 128), (226, 214, 150), (190, 214, 170))), at=(trail(max(0, z)), z + (5 if z > 0 else 0)) if z > 12 else (0, 0))
    # ================================================================ undergrowth
    spots = []
    for a, b, _r in taken:
        for _ in range(2):
            t, r = R.uniform(0, 6.28), R.uniform(1.7, 3.3); x, z = a + math.cos(t) * r, b + math.sin(t) * r
            if (math.hypot(x, z) > 9.5 and (z < 0 or abs(x - trail(z)) > 3.6)) and abs(x) < 40 and z < 58:
                spots.append((*W(x, z), R.uniform(0.9, 1.7)))
    K.ferns(spots, FERN)
    K.foliage.append({'kind': 'fallen', 'at': [cx, cz], 'r': 14, 'n': 420, 'colors': [(82, 58, 42), (64, 54, 42), (94, 70, 46)], 'y': 0.08, 'seed': 9})
    # mist at the ankles, dust in the moonlight
    K.emit('fog', [cx, 0.8, cz + g * 2], 90, box=[22, 0.35, 18], n=44, op=0.62, cols=[[0.2, 0.3, 0.42], [0.12, 0.19, 0.3]])
    K.emit('fog', [cx, 0.8, cz + g * 32], 90, box=[13, 0.35, 17], n=40, op=0.6, cols=[[0.18, 0.25, 0.36], [0.11, 0.16, 0.26]])
    K.emit('spores', [cx, 4.0, cz + g * 2], 90, box=[17, 4.5, 15], n=110); K.emit('spores', [cx, 4.0, cz + g * 32], 90, box=[9, 4, 17], n=80)
    for x, y, z in ((-13.5, 2.2, 2.0), (12.5, 3.0, -8.5), (-5.0, 2.0, -17.0), (15.0, 2.4, 8.5), (-11.5, 2.6, 27.0), (12.0, 2.0, 33.0), (-12.5, 3.2, 40.0)):                # ghost lights between the trunks
        X, Z = W(x, z); K.emit('wisp', [X, y, Z], 100, when='night')
    K.emit('leaves', [cx, 9.5, cz + g * 34], 90, box=[8, 3, 15], n=14, vel=[0.05, -0.55, 0], turb=0.5, cols=[[0.3, 0.2, 0.12], [0.22, 0.17, 0.1]])
    K.emit('motes', [cx, 4.0, cz + g * 4], 60, box=[12, 4, 10], n=26, vel=[0.02, 0.03, 0], size=[0.05, 0.03], op=0.4, cols=[[0.5, 0.66, 0.9]])


if __name__ == '__main__':                                                            # a small map of its own for looking at it
    sys.path.insert(0, 'tools')
    from look_kit import Kit
    K = Kit('forest_test', ground=(260, 260), ground_color=(46, 46, 40))
    forest(K)
    K.grass([-48, 48, 57, 96], density=2.2, h=0.6, color=(70, 104, 52), wild=0.1)
    K.save()
