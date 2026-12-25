"""Series 117 Part 3 props (added by p3_models.py -> tools/gen_models.py). y up, front = -Z, origin on the ground / in the hand unless noted.
  office_door        Mr Sable's door seen from inside (its inside looks at +Z), origin = the middle of the threshold, 5.5 wide, 9.3 high at the top of the arch.
                     limbs: 'door' (rot [0, -75, 0] = open into the passage), 'bar' (rot [0, 0, 82] = the iron bar swung up, 0 = across the door), 'bolt1' / 'bolt2' (pos [-0.9, 0, 0] = drawn back), 'latch' (rot z)
  office_door_glow   the cracks of light that run through it before it bursts (same origin, put it on top and fade it in)
  door_shard_0 .. N  the pieces it breaks into (origin = the middle of the piece); shards() gives where each one sits in the door
  office_window      two leaded leaves, origin = the middle of the sill, looks out to +Z; limbs 'winL' (+x side, rot [0, 100, 0] = flung open) / 'winR' ([0, -100, 0])
  silver_key         the key with the violet stone, upright, 2.1 long (origin = its middle)      silver_key_chain   the same on its chain (origin = the ring, hangs down)
  old_painting       the big painting over the fireplace (7 x 5.2), origin = its middle, front -Z      dust_cloth   the cloth over it      dust_cloth_heap   lying on the floor
  (the burning page: oldbook_burn, 13_series117_part2/p2_models.py + preview/burn.js, action {a: 'burn'})
  light_claw         a hand of light reaching along +Z (wrist at the origin, 7 long)
  hunter_* and the rest: p3_models.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A, A2 = '/stories/14_series117_part3/assets/', '/stories/13_series117_part2/assets/'
sin, cos, rad = math.sin, math.cos, math.radians
OAKS = [[88, 58, 38], [78, 50, 33], [96, 64, 42], [82, 54, 36], [90, 60, 40], [74, 48, 32]]
IRON, GOLD, SILVER, BRASS = [52, 50, 56], [214, 172, 76], [206, 212, 224], [196, 150, 70]
W, SPRING, R0 = 5.5, 6.6, 2.75                                                   # the door: width, where the arch starts, its radius
top = lambda x: SPRING + math.sqrt(max(0.0, R0 * R0 - x * x))


def cuts():
    """how the six planks break: for every plank the heights where it snaps"""
    rnd = random.Random(6)
    out = []
    for k in range(6):
        h = top(-W / 2 + (k + 0.5) * W / 6)
        a = rnd.uniform(1.6, 2.6); b = a + rnd.uniform(2.0, 2.9)
        out.append([0.04, a, b, h])
    return out


def plank(k, y0, y1, jag0=0.0, jag1=0.0, seed=0):
    """outline of a plank between two heights [(x, y)...]; jagged where it broke, round where the arch cuts it"""
    rnd = random.Random(seed * 31 + k)
    x0, x1 = -W / 2 + k * W / 6 + 0.02, -W / 2 + (k + 1) * W / 6 - 0.02
    n = 7
    low = [(x0 + (x1 - x0) * i / n, y0 + (rnd.uniform(-jag0, jag0) if jag0 else 0)) for i in range(n + 1)]
    up = [(x0 + (x1 - x0) * i / n, min(top(x0 + (x1 - x0) * i / n), y1 + (rnd.uniform(-jag1, jag1) if jag1 else 0) if jag1 else 99)) for i in range(n + 1)]
    return low + up[::-1]


def shards():
    """[(model, (x, y, z)), ...]: the door in pieces, each where it sits before it flies"""
    out, C = [], cuts()
    for k in range(6):
        for j in range(3):
            y0, y1 = C[k][j], C[k][j + 1]
            out.append((f'door_shard_{len(out)}', (round(-W / 2 + (k + 0.5) * W / 6, 3), round((y0 + y1) / 2, 3), 0.0)))
    return out


def add_props(M, P):
    rnd = random.Random(1403)

    def poly(pts, t, pos, color, mat='Wood', bevel=0.02, **kw):
        """a flat shape (x, y) with thickness t in z"""
        return P('Extrude', [t, 1, 1], pos, color, mat, rot=[0, 90, 0], profile=[[round(x, 4), round(y, 4)] for x, y in pts], bevel=bevel, **kw)

    def rod(a, b, d, c, mat='Metal', **kw):
        dx, dy, dz = (b[i] - a[i] for i in range(3)); h = math.hypot(dx, dz)
        return P('Cylinder', [round(math.hypot(h, dy), 4), d, d], [round((a[i] + b[i]) / 2, 4) for i in range(3)], c, mat, rot=[0, round(-math.degrees(math.atan2(dz, dx)), 2), round(math.degrees(math.atan2(dy, h)), 2)], **kw)
    # ------------------------------------------------------------------------------------------------ the door
    hinge = [-W / 2, 0, 0]; D = dict(tag='door', pivot=hinge)
    d = []
    for k in range(6):
        d.append(poly(plank(k, 0.04, 99), 0.36, [0, 0, 0], OAKS[k], bevel=0.03, **D))
        for q in range(3):                                                       # knots and long cracks in the wood
            x = -W / 2 + (k + rnd.uniform(0.25, 0.75)) * W / 6; y = rnd.uniform(0.8, top(x) - 1.0)
            d.append(P('Block', [0.022, rnd.uniform(0.5, 1.5), 0.02], [x, y, 0.182], [44, 28, 20], 'Wood', **D))
    for y, l in ((1.25, 5.0), (4.3, 5.2), (7.3, 4.6)):                              # three iron straps with leaf-shaped ends, big nails
        d.append(P('Block', [l - 0.5, 0.42, 0.09], [-W / 2 + 0.05 + (l - 0.5) / 2, y, 0.22], IRON, 'Metal', **D))
        x = -W / 2 + 0.05 + l - 0.5
        d.append(poly([(x, y - 0.21), (x + 0.12, y - 0.36), (x + 0.32, y - 0.28), (x + 0.62, y), (x + 0.32, y + 0.28), (x + 0.12, y + 0.36), (x, y + 0.21)], 0.1, [0, 0, 0.232], IRON, 'Metal', bevel=0.015, **D))
        for q in range(6):
            d.append(P('Ball', [0.2, 0.2, 0.14], [-W / 2 + 0.35 + q * (l - 0.9) / 5, y, 0.27], [78, 76, 84], 'Metal', **D))
        d.append(P('Cylinder', [0.62, 0.3, 0.3], [-W / 2 - 0.02, y, 0.16], IRON, 'Metal', rot=[0, 0, 90], **D))
    for k in range(1, 6):                                                        # nails along the joints
        for y in (0.5, 2.7, 5.8):
            d.append(P('Ball', [0.12, 0.12, 0.09], [-W / 2 + k * W / 6 + 0.14, y, 0.19], [70, 68, 76], 'Metal', **D))
    # the lock: a round plate like an eye, the key hole is the pupil
    lx, ly = 1.75, 3.05
    d += [P('Cylinder', [0.12, 1.55, 1.55], [lx, ly, 0.23], IRON, 'Metal', rot=[0, 90, 0], **D), P('Torus', [1.5, 1.5, 1.0], [lx, ly, 0.29], SILVER, 'Metal', tube=0.045, **D),
          poly([(lx + 0.56 * u, ly + 0.27 * (1 - abs(u) ** 1.8) * s) for s in (1, -1) for u in ([i / 8 - 1 for i in range(17)] if s > 0 else [1 - i / 8 for i in range(17)])], 0.05, [0, 0, 0.3], SILVER, 'Metal', bevel=0.012, **D),
          P('Cylinder', [0.05, 0.36, 0.36], [lx, ly, 0.335], [96, 74, 150], 'Metal', rot=[0, 90, 0], **D), P('Cylinder', [0.03, 0.13, 0.13], [lx, ly + 0.03, 0.365], [10, 8, 12], rot=[0, 90, 0], **D), P('Block', [0.06, 0.17, 0.03], [lx, ly - 0.07, 0.365], [10, 8, 12], **D)]
    d += [P('Torus', [0.95, 0.95, 0.9], [lx, 4.95, 0.42], IRON, 'Metal', tube=0.075, **D), P('Ball', [0.34, 0.34, 0.34], [lx, 5.4, 0.36], IRON, 'Metal', **D)]
    for i, y in enumerate((2.05, 5.95)):                                          # two sliding bolts
        T = dict(tag=f'bolt{i + 1}', pivot=[2.1, y, 0.36])
        d += [P('Block', [0.2, 0.42, 0.34], [1.2, y, 0.34], IRON, 'Metal', **D), P('Block', [0.2, 0.42, 0.34], [2.3, y, 0.34], IRON, 'Metal', **D),
              P('Cylinder', [2.2, 0.21, 0.21], [2.0, y, 0.38], [120, 118, 128], 'Metal', **T), P('Ball', [0.2, 0.2, 0.42], [1.55, y, 0.58], [120, 118, 128], 'Metal', **T)]
    T = dict(tag='bar', pivot=[-1.85, 6.3 - 0.72, 0.52])                                # a heavy bar that drops across
    yb = 6.3 - 0.72
    d += [P('Block', [4.7, 0.4, 0.26], [0.35, yb, 0.56], [70, 66, 72], 'Metal', **T), P('Cylinder', [0.4, 0.62, 0.62], [-1.85, yb, 0.5], IRON, 'Metal', rot=[0, 90, 0], **D)]
    d += [P('Block', [0.34, 0.2, 0.62], [2.5, yb - 0.32, 0.42], IRON, 'Metal', **D), P('Block', [0.34, 0.62, 0.14], [2.5, yb - 0.1, 0.72], IRON, 'Metal', **D)]
    M['office_door'] = d
    # ---- light breaking through
    g, C = [], cuts()
    hot = lambda a, b, w, c=(255, 150, 60): rod((*a, 0.21), (*b, 0.21), w, list(c), 'Neon')
    for k in range(6):
        x0, x1 = -W / 2 + k * W / 6, -W / 2 + (k + 1) * W / 6
        for y in C[k][1:3]:
            pts = [(x0 + (x1 - x0) * i / 7, y + rnd.uniform(-0.2, 0.2)) for i in range(8)]
            g += [hot(a, b, 0.055) for a, b in zip(pts, pts[1:])] + [hot(a, b, 0.024, (255, 240, 210)) for a, b in zip(pts, pts[1:])]
        if k:
            g += [hot((x0, 0.05), (x0, top(x0)), 0.05), hot((x0, 0.05), (x0, top(x0)), 0.022, (255, 240, 210))]
    ring = [(-W / 2 - 0.02, 0.0), (-W / 2 - 0.02, SPRING)] + [(-R0 * cos(math.pi * i / 16) * 1.01, SPRING + R0 * sin(math.pi * i / 16) * 1.01) for i in range(1, 16)] + [(W / 2 + 0.02, SPRING), (W / 2 + 0.02, 0.0), (-W / 2 - 0.02, 0.0)]
    g += [hot(a, b, 0.09) for a, b in zip(ring, ring[1:])]
    M['office_door_glow'] = g
    # ---- the pieces
    n = 0
    for k in range(6):
        for j in range(3):
            y0, y1 = C[k][j], C[k][j + 1]; cx, cy = -W / 2 + (k + 0.5) * W / 6, (y0 + y1) / 2
            pts = [(x - cx, y - cy) for x, y in plank(k, y0, y1 if j < 2 else 99, 0.2 if j else 0, 0.2 if j < 2 else 0, seed=j + 1)]
            q = [poly(pts, 0.36, [0, 0, 0], OAKS[k], bevel=0.02)]
            for y in (1.25, 4.3, 7.3):                                           # a bit of iron strap still nailed to it
                if y0 + 0.25 < y < y1 - 0.25:
                    q += [P('Block', [W / 6 - 0.06, 0.42, 0.09], [0, y - cy, 0.22], IRON, 'Metal', rot=[0, 0, rnd.uniform(-5, 5)]), P('Ball', [0.2, 0.2, 0.14], [0.1, y - cy, 0.27], [78, 76, 84], 'Metal')]
            for _ in range(3):                                                   # splinters
                x = rnd.uniform(-0.35, 0.35); s = rnd.choice((-1, 1)); q.append(P('Cone', [rnd.uniform(0.35, 0.8), 0.13, 0.08], [x, s * (y1 - y0) / 2 * 0.97, 0], [176, 128, 84], 'Wood', rot=[0, 0, 90 * s + rnd.uniform(-22, 22)], sides=4))
            M[f'door_shard_{n}'] = q; n += 1
    # ------------------------------------------------------------------------------------------------ the window
    w = []
    HW, HS = 3.2, 5.5                                                             # half width, where its arch starts (above the sill)
    wt = lambda x: HS + math.sqrt(max(0.0, HW * HW - x * x))
    LEAD, FR = [44, 42, 50], [70, 46, 32]
    for s, tag in ((1, 'winL'), (-1, 'winR')):
        T = dict(tag=tag, pivot=[s * HW, 0, 0])
        xs = [s * (HW - 0.02 - (HW - 0.06) * i / 14) for i in range(15)]
        w.append(poly([(x, 0.05) for x in xs] + [(x, wt(x) - 0.04) for x in xs[::-1]], 0.05, [0, 0, 0], [206, 214, 236], 'Glass', bevel=0, transp=0.9, **T))
        out = [(x, wt(x) - 0.12) for x in xs]
        for a, b in zip(out, out[1:]):                                            # the frame
            w.append(rod((*a, 0), (*b, 0), 0.26, FR, 'Wood', **T))
        w += [P('Block', [0.26, HS + 0.42, 0.24], [s * (HW - 0.14), HS / 2 + 0.21, 0], FR, 'Wood', **T), P('Block', [0.2, HS + HW - 0.1, 0.26], [s * 0.12, (HS + HW - 0.1) / 2, 0], FR, 'Wood', **T), P('Block', [HW - 0.1, 0.3, 0.25], [s * HW / 2, 0.16, 0], FR, 'Wood', **T)]
        for i in range(-3, 13):                                                    # diamonds of lead
            for sl in (1, -1):
                p0 = None
                for q in range(41):
                    u = q / 40 * 9.0; x = u * 0.7071 * sl + (0 if sl > 0 else HW); y = u * 0.7071 + i * 0.95 - 1.0
                    ok = 0.22 < x < HW - 0.25 and 0.3 < y < wt(x) - 0.25
                    if ok and p0 is None: p0 = (x, y)
                    if (not ok or q == 40) and p0 is not None:
                        x1, y1 = x - 9 / 40 * 0.7071 * sl, y - 9 / 40 * 0.7071
                        if math.hypot(x1 - p0[0], y1 - p0[1]) > 0.3: w.append(rod((s * p0[0], p0[1], 0), (s * x1, y1, 0), 0.055, LEAD, 'Metal', **T))
                        p0 = None
        w += [P('Block', [0.1, 0.42, 0.14], [s * 0.3, 2.9, -0.2], BRASS, 'Metal', **T), P('Ball', [0.2, 0.2, 0.2], [s * 0.3, 3.12, -0.24], BRASS, 'Metal', **T)]
        # a violet star set in the glass
        for k in range(4):
            a = rad(90 * k); w.append(P('Cone', [0.5, 0.26, 0.05], [s * 1.62 + cos(a) * 0.25, 5.9 + sin(a) * 0.25, 0.0], [150, 104, 236], 'Glass', rot=[0, 0, 90 * k], sides=4, transp=0.5, **T))
    M['office_window'] = w
    # ------------------------------------------------------------------------------------------------ the key
    K = lambda pos=(0, 0, 0), rot=None: [P('Sculpt', [1, 1, 1], list(pos), SILVER, 'Metal', ref='silver_key', refI=0, **({'rot': list(rot)} if rot else {})), P('Sculpt', [1, 1, 1], list(pos), [136, 74, 255], 'Neon', ref='silver_key', refI=1, **({'rot': list(rot)} if rot else {})),
                                        P('Ball', [0.3, 0.3, 0.2], [pos[0], pos[1] + 0.62, pos[2] - 0.05], [170, 124, 255], 'Neon', transp=0.72)]
    M['silver_key'] = K()
    links = []
    for k in range(15):                                                           # the chain runs up from the ring in both hands' directions
        links.append(P('Torus', [0.2, 0.28, 0.2], [0.012 * (-1) ** k, -0.13 - k * 0.2 + 3.0, 0], SILVER, 'Metal', rot=[0, 90 * (k % 2), 0], tube=0.13, seg=18))
    M['silver_key_chain'] = links + K((0, -1.27, 0))
    # ------------------------------------------------------------------------------------------------ painting + cloth
    pw, ph = 7.0, 5.2
    f = [P('Block', [pw, ph, 0.12], [0, 0, 0.1], [60, 44, 34], 'Wood'), P('Block', [pw / 0.96, ph / 0.92, 0.02], [0, 0, 0.02], [90, 80, 70], transp=1, text={'text': '', 'image': A + 'painting.jpg', 'bg': None, 'res': 1400})]
    for s in (-1, 1):
        f += [P('Block', [0.62, ph + 0.9, 0.34], [s * (pw / 2 + 0.2), 0, 0], GOLD, 'Metal'), P('Block', [pw + 0.6, 0.62, 0.34], [0, s * (ph / 2 + 0.2), 0.005], GOLD, 'Metal'), P('Block', [0.18, ph + 0.1, 0.44], [s * (pw / 2 - 0.02), 0, 0], [170, 128, 48], 'Metal'), P('Block', [pw, 0.18, 0.44], [0, s * (ph / 2 - 0.02), 0.005], [170, 128, 48], 'Metal')]
        for q in (-1, 1):                                                        # carved corners: a moon and a leaf
            x, y = s * (pw / 2 + 0.2), q * (ph / 2 + 0.2)
            f += [P('Cylinder', [0.48, 1.0, 1.0], [x, y, 0], GOLD, 'Metal', rot=[0, 90, 0]), P('Torus', [1.0, 1.0, 1.0], [x, y, -0.26], [240, 206, 116], 'Metal', tube=0.07), P('Ball', [0.42, 0.42, 0.24], [x, y, -0.28], [150, 104, 236], 'Metal')]
        for k in range(9):
            f.append(P('Ball', [0.24, 0.24, 0.2], [-pw / 2 + 0.75 + k * (pw - 1.5) / 8, s * (ph / 2 + 0.2), -0.19], [240, 206, 116], 'Metal'))
    M['old_painting'] = f
    M['dust_cloth'] = [P('Sculpt', [1.22, 1.24, 1.15], [0, 0.0, 0.05], [104, 70, 128], 'Fabric', ref='dust_cloth', refI=0)]
    M['dust_cloth_heap'] = [P('Sculpt', [1.25, 1.25, 1.25], [0, 0, 0], [104, 70, 128], 'Fabric', ref='dust_cloth', refI=1)]
    # ------------------------------------------------------------------------------------------------ the hand of light
    M['light_claw'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], [255, 112, 36], 'Neon', ref='light_claw', refI=0, transp=0.45), P('Sculpt', [1, 1, 1], [0, 0, 0], [255, 226, 176], 'Neon', ref='light_claw', refI=1, transp=0.08)]
