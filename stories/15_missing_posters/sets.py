"""Story 15 maps (everything with tools/look_kit.py).   usage (repo root): python3 stories/15_missing_posters/sets.py [town hide hat]
  poster_town   the street (along X at z 0; road z -7 .. 7, sidewalks to +-12.6) and Ren's real house on its north side (house.py says where everything is).
                South side: four shops, fronts at z 13.6 looking to -Z: x -33 Tully's barber shop, -11 the diner, 11 the hardware store, 33 the toy shop. Neighbours at x +-46 (north). A billboard closes the street at x 92.
                SPOTS = where posters hang: props 'street_posters_town' (the others) and 'street_posters_ren' (his face everywhere), both at (0, 0, 0) yaw 0; from sets import SPOTS
  poster_hide   Goldie's treehouse, floor top y 12.3 (actors: h = 12.1), x -7 .. 7, z -6 .. 6, open to +Z (the wood at night); the trunk comes through at (5.0, -3.8)
  poster_hat    inside the hat: a shaft of felt, the opening at y 46.8 (radius 18). Ledges to stand on (top y): 19.9 (r 12.6), -9.6 (r 9.6), -32.5 (r 8.4)"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'tools')]
from house import house, lamp, tools  # noqa: E402
from look_kit import Kit  # noqa: E402
from zfight_fix import fix_zfighting  # noqa: E402

A = '/stories/15_missing_posters/assets/'
sin, cos, rad = math.sin, math.cos, math.radians
SHOPS = ((-33, "TULLY'S BARBER SHOP", (150, 72, 58), (196, 60, 56)), (-11, 'SUNNY SIDE DINER', (196, 150, 96), (232, 176, 66)), (11, 'HARDWARE', (120, 92, 84), (70, 104, 92)), (33, "PIP'S TOYS", (164, 100, 78), (66, 110, 168)))
POLES = ((-38, -8.6), (-17.5, -8.6), (19, -8.6), (41, -8.6), (-22, 8.7), (0, 8.7), (22, 8.7), (46, 8.7))
HERO = (19, -8.6)
TREES = ((-28, -10.2, 0.95), (30, -10.4, 1.0), (-44, 9.8, 0.85), (55, -10.6, 1.0), (-58, -11, 1.05), (66, 10, 1.0), (-66, 10.4, 1.0))


def spots():
    """[(x, y, z, yaw, roll, scale)]: every place in the street where a poster hangs (yaw 0 = looks to -Z)"""
    R, out = random.Random(77), []
    put = lambda x, y, z, yaw, s=1.0: out.append((round(x, 3), round(y, 3), round(z, 3), yaw, round(R.uniform(-5, 5), 1), s))
    for k, (x, z) in enumerate(POLES):
        if (x, z) == HERO:                                                              # the pole of the close-ups: its posters are props of their own
            continue
        n = 1 if z < 0 else -1                                                          # the side that looks at the street first
        put(x, 7.75, z + n * 0.52, 180 if n > 0 else 0, 0.86); put(x - 0.52, 4.95 + 0.2 * (k % 2), z, 90); put(x + 0.52, 5.0 + 0.1 * (k % 3), z, 270)      # one above the other: two sheets never cross at a corner
    for k, (x, z, s) in enumerate(TREES):
        n = 1 if z < 0 else -1; r = 0.98 * s
        put(x, 4.4, z + n * r, 180 if n > 0 else 0, 0.9); put(x - r, 4.8, z, 90, 0.9); put(x + r, 4.5, z, 270, 0.9)
    for x, _, _, _ in SHOPS:
        for dx, y in ((-7.6, 5.0), (-4.9, 5.6), (-2.0, 4.9), (7.4, 5.4)):
            put(x + dx, y, 13.3, 0)
    for x in (-24.6, -21.6, -12.0, -9.0, 13.4, 16.2, 23.0, 26.0):                        # on the picket fences
        put(x, 2.5, -12.32, 180, 0.72)
    return out


SPOTS = spots()


def ren_spots():
    """the morning his face is everywhere: rows of him on every shop front, along both fences, three high on every pole"""
    R, out = random.Random(5), [q for q in SPOTS if q[2] < 13 and q[1] > 3.0]
    put = lambda x, y, z, yaw, s, r=6: out.append((round(x + R.uniform(-0.1, 0.1), 3), round(y + R.uniform(-0.14, 0.14), 3), round(z, 3), yaw, round(R.uniform(-r, r), 1), s))
    for x, _, _, _ in SHOPS:
        for i in range(8):
            for j, y in enumerate((2.75, 5.75)):
                put(x - 9.0 + i * 2.55 + 0.35 * (j % 2), y, 13.3 - 0.02 * ((i + j) % 2), 0, 0.92)
    for x0, x1 in ((-30, 3.6), (11.4, 30.4)):
        n = int((x1 - x0) / 2.1)
        for i in range(n):
            if not 17.6 < x0 + (i + 0.5) * (x1 - x0) / n < 20.4:
                put(x0 + (i + 0.5) * (x1 - x0) / n, 2.2, -12.32, 180, 0.72)
    return out


REN_SPOTS = ren_spots()


def cottage(K, x, c, roof, door, seed):
    """a neighbour's house: clapboards, gable, porch, warm windows"""
    B, L, wall_x, wall_z, siding, picture = tools(K); R = random.Random(seed); X, Z0, Z1, T = 11.0, -52.0, -31.0, 13.6
    B((2 * X, T, Z1 - Z0), (x, T / 2, (Z0 + Z1) / 2), c, 'Wood', name='Cottage'); siding(x - X, x + X, 0.8, T, Z1 + 0.05, c=c, h=0.8); B((2 * X + 0.5, 0.9, Z1 - Z0 + 0.5), (x, 0.4, (Z0 + Z1) / 2), (146, 140, 132), 'Cobblestone', name='Foundation')
    for s in (-1, 1):
        siding(Z0, Z1, 0.8, T, x + s * (X + 0.05), along='z', c=c, s=s, h=0.8); B((0.6, T, 0.6), (x + s * X, T / 2, Z1 + 0.05), (240, 236, 226), name='CornerBoard')
    zc, run, rise = (Z0 + Z1) / 2, 12.0, 9.0; ang = math.degrees(math.atan2(rise, run)); Lr = math.hypot(run, rise)
    for s in (-1, 1):
        for k in range(11):
            u = (k + 0.5) / 11
            for j in range(8):
                w = (2 * X + 2) / 8; xx = x - X - 1 + (j + 0.5) * w; f = R.uniform(0.86, 1.1)
                B((w - 0.12, 0.2, Lr / 11 + 0.36), (xx + 0.031 * (k % 3) - 0.03 + s * 0.007, T - 0.3 + rise * u + 0.2 + 0.024 * (j % 2), zc + s * run * (1 - u)), [v * f for v in roof], 'Slate', rot=(s * (ang - 5), 0, 0), name='Shingle', flat=True)
    for s in (-1, 1):
        for k in range(12):
            y = T + (k + 0.5) * (rise - 0.5) / 12; hw = (run - 1.3) * (1 - (y - T) / rise); B((0.24, (rise - 0.5) / 12 + 0.05, 2 * hw), (x + s * (X - 0.06 - 0.012 * (k % 2)), y, zc), c, 'Wood', name='Gable')
    for wx in (-6.4, 6.4):
        B((4.6, 5.0, 0.14), (x + wx, 6.0, Z1 + 0.16), (56, 60, 76), name='CottageDark'); K.window(x + wx, 6.0, Z1 + 0.34, 4.2, 4.6, frame=(240, 236, 226))
        for s in (-1, 1):
            B((1.5, 5.0, 0.16), (x + wx + s * 3.3, 6.0, Z1 + 0.2), door, name='Shutter')
    B((3.8, 7.6, 0.24), (x, 4.6, Z1 + 0.14), door, name='CottageDoor'); K.add('Ball', (0.4, 0.4, 0.4), (x + 1.4, 4.4, Z1 + 0.4), (206, 164, 82), 'Metal', name='Knob'); B((5.4, 0.4, 3.0), (x, 0.4, Z1 + 1.6), (150, 144, 136), 'Cobblestone', name='Step', flat=True); B((6.4, 0.3, 3.4), (x, 9.3, Z1 + 1.5), roof, 'Slate', rot=(8, 0, 0), name='Hood', flat=True)
    for s in (-1, 1):
        K.vcyl(x + s * 2.7, 0.5, Z1 + 2.7, 8.5, 0.4, (240, 236, 226), name='HoodPost')


def shop(K, x, name, brick, awn, k):
    """a shop front: brick, a big window with things in it, a striped awning, two windows upstairs"""
    B, L, wall_x, wall_z, siding, picture = tools(K); W, H, Z = 21.6, 19.0 + 1.6 * (k % 2), 13.6; R = random.Random(k + 40)
    holes = [(x - 9.2, x + 0.6, 2.2, 8.4), (x + 3.0, x + 6.2, 0.4, 8.4), (x - 7.4, x - 2.6, 12.4, 16.8), (x + 2.6, x + 7.4, 12.4, 16.8)]
    wall_x(x - W / 2, x + W / 2, 0, H, Z + 0.5, 1.0, brick, 'Brick', holes, name='ShopFront'); B((W, H, 9.6), (x, H / 2, Z + 8.0), brick, 'Brick', name='ShopBody')
    B((W + 0.5, 0.9, 1.8), (x, H + 0.3, Z + 0.5), (232, 226, 212), name='ShopCornice'); B((W + 0.2, 0.4, 1.3), (x, H - 0.6, Z + 0.45), (214, 206, 190), name='ShopCornice2')
    for i in range(12):
        B((0.5, 0.6, 0.5), (x - W / 2 + 0.9 + i * (W - 1.8) / 11, H - 1.05, Z - 0.25), (232, 226, 212), name='Dentil')
    B((W - 0.6, 1.7, 0.4), (x, 10.6, Z - 0.16), [v * 0.55 for v in awn], 'Wood', name='SignBoard'); B((W - 1.4, 1.6, 0.02), (x, 10.6, Z - 0.38), (250, 240, 214), name='SignText', transp=1, noShadow=True, text={'text': name, 'color': [250, 238, 206], 'bg': None, 'size': 200, 'res': 1024})
    for i in range(12):                                                                  # the awning, striped, scalloped
        a = x - W / 2 + 0.9 + (i + 0.5) * (W - 1.8) / 12; c = awn if i % 2 else (244, 238, 222); w = (W - 1.8) / 12 - 0.01
        B((w, 0.14, 4.2), (a, 8.95, Z - 1.9), c, 'Fabric', rot=(-20, 0, 0), name='Awning'); B((w, 0.62, 0.1), (a, 7.98, Z - 3.86), c, 'Fabric', name='AwningEdge'); K.add('Cylinder', (0.09, w * 0.98, 0.7), (a, 7.7, Z - 3.86), c, 'Fabric', rot=(0, 90, 0), name='AwningEdge')
    for x0, x1, y0, y1 in holes:
        w, h, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
        if y0 < 1:
            B((w - 0.1, h - 0.1, 0.22), (cx, cy, Z + 0.7), [v * 0.7 for v in awn], 'Wood', name='ShopDoor'); K.pane(cx, cy + 1.1, Z + 0.55, w - 1.0, h - 3.4, transp=0.5); B((1.4, 0.8, 0.05), (cx, cy + 1.2, Z + 0.44), (246, 240, 224), name='ShopHours', text={'text': 'CLOSED', 'color': [190, 40, 40], 'bg': [246, 240, 224], 'size': 200})
            K.add('Ball', (0.3, 0.5, 0.3), (x0 + 0.5, cy - 0.3, Z + 0.44), (206, 164, 82), 'Metal', name='Knob'); continue
        for u, v, a, b in ((0, h / 2, w + 0.5, 0.3), (0, -h / 2, w + 0.5, 0.34), (-w / 2, 0, 0.3, h), (w / 2, 0, 0.3, h), (0, 0, 0.16, h)):
            B((a, b, 0.4), (cx + u, cy + v, Z + (0.16 if a < 1 else 0.14)), [v_ * 0.8 for v_ in awn] if y0 < 5 else (236, 230, 216), 'Wood', name='ShopSash')
        if y0 > 9:
            B((w, h, 0.1), (cx, cy, Z + 0.9), (44, 50, 70), name='UpstairsDark'); K.pane(cx, cy, Z + 0.4, w - 0.1, h - 0.1, transp=0.5); B((w + 1.0, 0.4, 0.8), (cx, y0 - 0.3, Z - 0.2), (222, 214, 198), name='ShopSill')
        else:
            B((w, h, 0.1), (cx, cy, Z + 2.9), (90, 70, 58), name='DisplayBack'); B((w, 0.2, 2.6), (cx, y0 + 0.1, Z + 1.7), (150, 112, 74), 'Wood', name='DisplayFloor'); B((w - 0.1, h - 0.1, 0.05), (cx, cy, Z + 0.36), (186, 212, 226), 'SmoothPlastic', name='ShopGlass', transp=0.86, noShadow=True)
            K.add('Ball', (0.4, 0.4, 0.4), (cx, y1 - 0.5, Z + 1.8), (255, 214, 150), 'Neon', name='DisplayBulb', light={'color': [255, 206, 140], 'i': 4, 'r': 9})
            for q in range(9):                                                             # what is in the window
                px, pz, s = x0 + 0.9 + q * (w - 1.8) / 8, Z + R.uniform(1.3, 2.3), R.uniform(0.6, 1.2); c = R.choice(((206, 80, 66), (74, 120, 176), (236, 190, 86), (96, 146, 104), (226, 216, 196)))
                (K.add('Ball', (s, s, s), (px, y0 + 0.2 + s / 2, pz), c, name='Goods') if (q + k) % 3 == 0 else K.vcyl(px, y0 + 0.2, pz, s * 1.5, s * 0.8, c, name='Goods') if (q + k) % 3 == 1 else B((s, s * 1.2, s), (px, y0 + 0.2 + s * 0.6, pz), c, 'Wood', rot=(0, 17 * q, 0), name='Goods'))
    if k == 0:                                                                           # the barber's pole
        K.vcyl(x + 8.6, 3.6, Z - 0.6, 3.6, 0.8, (246, 244, 240), name='BarberPole')
        for i in range(5):
            K.add('Cylinder', (0.3, 0.83, 0.83), (x + 8.6, 4.1 + i * 0.7, Z - 0.6), ((206, 44, 50), (50, 80, 170))[i % 2], rot=(0, 0, 90 + 14), name='BarberStripe')
        for y in (3.45, 7.2):
            K.add('Ball', (1.0, 0.7, 1.0), (x + 8.6, y, Z - 0.6), (206, 210, 218), 'Metal', name='BarberCap')


def town():
    K = Kit('poster_town', ground=(900, 700), ground_color=(112, 118, 62), seed=5); B, L, wall_x, wall_z, siding, picture = tools(K)
    house(K)
    B((230, 0.12, 14.2), (0, 0.02, 0), (74, 74, 80), 'Asphalt', name='Road', flat=True)
    for i in range(26):
        B((2.6, 0.03, 0.3), (-104 + i * 8.2, 0.095, 0), (214, 190, 110), name='LaneDash', noShadow=True)
    for s in (-1, 1):
        B((230, 0.5, 0.5), (0, 0.2, s * 7.3), (170, 166, 160), 'Concrete', name='Curb', flat=True)
        for i in range(46):
            B((4.92, 0.4, 5.0), (-112.5 + i * 5.0, 0.14 + 0.012 * ((i * 7) % 3), s * 10.06), [v * (0.95 + 0.03 * ((i * 5) % 4)) for v in (186, 178, 166)], 'Concrete', name='Sidewalk', flat=True)
    for i, z in enumerate((-13.4, -15.3, -17.2)):                                        # stepping stones to the porch
        B((3.6, 0.3, 1.6), (7.4 + 0.12 * (i % 2), 0.12, z), (166, 158, 148), 'Cobblestone', rot=(0, 4 * (i - 1), 0), name='PathStone', flat=True)
    for k, (x, name, brick, awn) in enumerate(SHOPS):
        shop(K, x, name, brick, awn, k)
    cottage(K, -46, (196, 178, 140), (84, 76, 84), (92, 60, 50), 3); cottage(K, 46, (158, 120, 116), (72, 66, 74), (70, 96, 104), 9)
    for x, z in POLES:                                                                   # telephone poles, wires hanging between them
        K.vcyl(x, 0, z, 17.5, 0.92, (118, 88, 64), 'Wood', name='Pole'); B((0.4, 0.4, 5.0), (x, 16.2, z), (100, 74, 54), name='PoleArm')
        for dz in (-2.1, 2.1):
            K.vcyl(x, 16.4, z + dz, 0.5, 0.3, (120, 160, 170), name='Insulator')
    for side in (-1, 1):
        P = sorted(p for p in POLES if p[1] * side > 0)
        for (xa, za), (xb, zb) in zip(P, P[1:]):
            for dz in (-2.1, 2.1):
                n = 6
                for i in range(n):
                    u, v = i / n, (i + 1) / n; ya, yb = 16.95 - 6.0 * u * (1 - u), 16.95 - 6.0 * v * (1 - v); x0, x1 = xa + (xb - xa) * u, xa + (xb - xa) * v
                    K.add('Cylinder', (math.hypot(x1 - x0, yb - ya) + 0.02, 0.07, 0.07), ((x0 + x1) / 2, (ya + yb) / 2, za + dz), (34, 32, 36), rot=(0, 0, math.degrees(math.atan2(yb - ya, x1 - x0))), name='Wire', noShadow=True)
    for x, z in ((-8.5, -8.8), (29.8 - 1.8, -8.8), (-32, -8.8), (-10.5, 8.8), (11.5, 8.8), (33, 8.8), (-34, 8.8), (56, 8.8)):
        K.lamp(x, z, y=0.3, i=16, r=24)
    for x, z, s in TREES:
        K.tree(x, z, s, 'autumn', y=0.2)
    for x, z, s in ((-20, -24, 1.15), (23.5, -26, 1.2), (-26, -44, 1.3), (27, -46, 1.35), (-70, -30, 1.3), (70, -34, 1.3), (-84, -16, 1.2), (84, 22, 1.2), (-88, 22, 1.3), (0, -72, 1.4), (-14, -68, 1.3), (16, -70, 1.4)):
        K.tree(x, z, s, 'autumn')
    for i in range(12):
        K.pine(-66 + i * 12, -84 - 5 * (i % 2), 1.7 + 0.3 * (i % 3))
    for x0, x1 in ((-31, 4.2), (10.6, 31)):                                              # white picket fences
        n = int((x1 - x0) / 0.72)
        for i in range(n):
            h = 2.7; xx = x0 + (i + 0.5) * (x1 - x0) / n; B((0.42, h, 0.14), (xx, 0.2 + h / 2, -12.5), (242, 238, 228), name='Picket'); B((0.3, 0.3, 0.13), (xx, 0.2 + h, -12.5), (242, 238, 228), rot=(0, 0, 45), name='PicketTip')
        for y in (1.0, 2.3):
            B((x1 - x0, 0.24, 0.14), ((x0 + x1) / 2, y, -12.66), (232, 228, 216), name='FenceRail')
    # mailbox, hydrant, benches, bins, the billboard that closes the street
    K.vcyl(12.2, 0.3, -8.8, 3.2, 0.4, (110, 82, 60), 'Wood', name='MailPost'); B((1.1, 1.0, 1.9), (12.2, 3.9, -8.7), (70, 96, 140), 'Metal', name='Mailbox'); K.add('Cylinder', (1.9, 1.1, 1.1), (12.2, 4.4, -8.7), (70, 96, 140), 'Metal', rot=(0, 90, 0), name='MailboxTop'); B((0.08, 0.9, 0.4), (12.82, 4.7, -8.9), (206, 50, 50), name='MailFlag')
    K.vcyl(-14.6, 0.3, 9.0, 1.9, 0.9, (206, 60, 48), 'Metal', name='Hydrant'); K.add('Ball', (1.0, 0.8, 1.0), (-14.6, 2.3, 9.0), (206, 60, 48), 'Metal', name='HydrantTop'); K.add('Cylinder', (1.5, 0.45, 0.45), (-14.6, 1.6, 9.0), (226, 206, 90), 'Metal', name='HydrantNozzle')
    for x in (-27.5, 5.0, 27.5):
        for y, z, r in ((1.8, 11.2, 0), (2.7, 11.95, 72), (3.4, 12.15, 72)):
            B((5.0, 0.16, 0.62 if r == 0 else 0.5), (x, y, z), (134, 88, 56), rot=(-r, 0, 0), name='BenchSlat')
        for s in (-1, 1):
            B((0.24, 1.5, 1.4), (x + s * 2.1, 1.05, 11.3), (46, 46, 52), 'Metal', name='BenchLeg'); B((0.22, 2.4, 0.2), (x + s * 2.1, 2.7, 12.2), (46, 46, 52), 'Metal', name='BenchBack')
    for s in (-1, 1):
        K.vcyl(93.2, 0, s * 8.0, 12, 1.0, (96, 74, 58), 'Wood', name='BillboardPost')
    B((0.6, 13.4, 26.0), (93.0, 16.0, 0), (84, 64, 52), 'Wood', name='BillboardBack'); B((24.6 / 0.96, 12.3 / 0.92, 0.02), (92.62, 16.0, 0), (30, 40, 84), rot=(0, 90, 0), name='Billboard', transp=1, noShadow=True, text={'text': '', 'image': A + 'billboard.jpg', 'bg': [30, 40, 84], 'res': 1400})
    K.hedge(98, 0, 60, h=9, d=5, along='z'); K.hedge(-98, 0, 60, h=9, d=5, along='z')
    for x in (100, -100):
        for i in range(5):
            K.tree(x + 6 * (1 if x > 0 else -1), -28 + i * 14, 1.5, 'autumn')
    K.hedge(-13.9 + 5.4, -19.4, 10.5, h=2.0, d=1.5); K.flowers([-13, 1, -18.2, -14.6], n=20, colors=((226, 120, 50), (240, 190, 80), (190, 60, 50), (250, 240, 214)))
    # fallen leaves over everything, leaves in the air, morning mist
    for x in range(-60, 61, 15):
        for z in (-16, -10, 0, 10):
            K.foliage.append({'kind': 'fallen', 'at': [x, z], 'r': 8.5, 'n': 60 if z == 0 else 100, 'colors': [(214, 120, 44), (232, 156, 58), (190, 82, 40), (240, 188, 84)], 'y': 0.12 if z == 0 else 0.42 if abs(z) == 10 else 0.3, 'seed': x + z * 3 + 500})
    K.particles.append({'type': 'leaves', 'at': [0, 6, 0], 'far': 400, 'field': [36, 14, 36], 'area': [-90, 90, -22, 13], 'n': 130, 'vel': [1.5, -0.8, 0.4], 'size': [0.34, 0.34], 'cols': [[0.86, 0.46, 0.16], [0.93, 0.63, 0.24], [0.76, 0.32, 0.16]]})
    K.grass([-90, 90, -90, -12.7], density=2.2, h=0.6, color=(126, 132, 62), wild=0.2)
    tiles = [p for p in K.parts if p['name'] == 'Shingle']; rest = [p for p in K.parts if p['name'] != 'Shingle']      # (roof tiles are already staggered by hand)
    print('flush faces pushed apart:', fix_zfighting(rest, verbose=False)); K.parts[:] = rest + tiles; K.save()


def hide():
    K = Kit('poster_hide', ground=(500, 500), ground_color=(46, 50, 40), seed=9); B, L, wall_x, wall_z, siding, picture = tools(K); R = random.Random(12)
    F, X, Z, H = 12.3, 7.0, 6.0, 9.0; P1, P2, DK = (146, 104, 68), (124, 86, 56), (84, 58, 40)
    for i in range(12):                                                                  # floor boards, one short, one new
        B((2 * X + 0.6, 0.3, 0.98), (0, F - 0.15 + 0.01 * (i % 3), -Z + 0.5 + i), (P1, P2, (156, 114, 76))[i % 3], 'Wood', name='TreeFloor')
    for x in (-5, 0, 5):
        B((0.7, 0.8, 2 * Z + 1.6), (x, F - 0.75, 0), DK, 'Wood', name='Joist')
    for i in range(15):                                                                  # back wall, side walls: boards of every kind, gaps between them, taped where they split
        x = -X + 0.47 + i * 0.94; h = H + 0.4 * math.sin(i * 1.7)
        B((0.88, h, 0.24), (x, F + h / 2, -Z), (P1, P2, (134, 96, 66), (110, 78, 54))[(i * 3) % 4], 'Wood', rot=(0, 0, R.uniform(-0.7, 0.7)), name='BackBoard')
    for s in (-1, 1):
        for i in range(13):
            z = -Z + 0.45 + i * 0.93
            if s == -1 and 4 <= i <= 7:                                                  # a round-ish lookout to the town
                B((0.24, 2.6, 0.88), (s * X, F + 1.3, z), P2, 'Wood', name='SideBoard'); B((0.24, H - 6.4, 0.88), (s * X, F + 6.4 + (H - 6.4) / 2, z), P2, 'Wood', name='SideBoard'); continue
            B((0.24, H, 0.88), (s * X, F + H / 2, z), (P1, P2, (134, 96, 66))[(i + 1) % 3], 'Wood', rot=(R.uniform(-0.7, 0.7), 0, 0), name='SideBoard')
    for z in (-Z, Z):
        for x in (-X, X):
            K.vcyl(x, F - 1, z, H + 2, 0.6, DK, 'Wood', name='CornerPost')
    for i in range(15):                                                                  # the roof: planks and a tarpaulin
        B((1.0, 0.2, 2 * Z + 3), (-X + i * 1.0, F + H + 0.5 + 0.9 * (1 - abs(i - 7) / 7), 0.4), (P2, DK)[i % 2], 'Wood', rot=(0, 0, 7 * (1 if i < 7 else -1 if i > 7 else 0)), name='RoofPlank')
    for y in (1.6, 3.0):
        B((2 * X, 0.24, 0.24), (0, F + y, Z), DK, 'Wood', name='Railing')
    K.tree(5.0, -3.8, 1.3, 'grim', y=F + H + 0.6); K.vcyl(5.0, 0, -3.8, 23, 3.0, (84, 72, 64), 'Wood', name='TrunkCore')
    # strings of posters drying: whole ones, with the line that matters
    who = ['nana', 'gamer', 'star', 'teach', 'dino', 'mail', 'bath', 'gramps', 'mask', 'barber']; k = 0
    for z, y0, xs in ((-5.0, 7.9, (-5.6, -3.2, -0.8, 1.6)), (-2.2, 8.4, (-5.2, -2.6))):
        a, b = xs[0] - 1.4, xs[-1] + 1.6
        for i in range(10):
            u, v = i / 10, (i + 1) / 10; ya, yb = F + y0 - 1.6 * u * (1 - u), F + y0 - 1.6 * v * (1 - v); x0, x1 = a + (b - a) * u, a + (b - a) * v
            K.add('Cylinder', (math.hypot(x1 - x0, yb - ya) + 0.02, 0.05, 0.05), ((x0 + x1) / 2, (ya + yb) / 2, z), (220, 206, 176), rot=(0, 0, math.degrees(math.atan2(yb - ya, x1 - x0))), name='String')
        for x in xs:
            u = (x - a) / (b - a); y = F + y0 - 1.6 * u * (1 - u); r = R.uniform(-4, 4); s = 0.92
            B((2 * s / 0.96, 3.12 * s / 0.92, 0.02), (x, y - 1.5 * s, z + 0.03), (246, 238, 218), 'SmoothPlastic', rot=(0, 180, r), name='DryingPoster', transp=1, noShadow=True, text={'text': '', 'image': A + f'poster_{who[k]}_whole.png', 'bg': [246, 238, 218], 'res': 500}); B((2 * s, 3.12 * s, 0.014), (x, y - 1.5 * s, z), (236, 226, 204), rot=(0, 180, r), name='DryingPaper')
            for d in (-0.6, 0.6):
                B((0.13, 0.42, 0.13), (x + d, y - 0.05, z), (196, 150, 96), 'Wood', name='Peg')
            k += 1
    # her worktable: a door on two crates; paper, marker pens, scissors, tape, the lantern
    tx, tz = -3.2, -3.4
    B((5.8, 0.24, 2.5), (tx, F + 2.9, tz), (150, 60, 50), 'Wood', name='TableDoor')
    for y in (0,):
        for s in (-1, 1):
            B((1.7, 2.75, 2.0), (tx + s * 1.9, F + 1.4, tz), P1, 'Wood', name='Crate')
            for q in (0.5, 1.4, 2.3):
                B((1.78, 0.5, 2.08), (tx + s * 1.9, F + q, tz), P2, 'Wood', name='CrateSlat')
    for i in range(7):
        B((1.9, 0.03, 2.2), (tx + 1.5, F + 3.04 + 0.033 * i, tz + 0.05), (246, 240, 222), rot=(0, 5 * math.sin(i * 2.3), 0), name='PaperStack')
    B((2.0 / 0.96, 0.02, 2.2 / 0.92), (tx - 0.9, F + 3.05, tz + 0.1), (246, 238, 218), rot=(0, 188, 0), name='PosterInWork', transp=1, noShadow=True, text={'text': '', 'image': A + 'poster_ren_whole.png', 'bg': [246, 238, 218], 'res': 700, 'face': 'Top'})
    for q, (x, z, r) in enumerate(((tx - 2.4, tz - 0.6, 0), (tx - 2.35, tz - 0.62, 30), (tx + 0.3, tz - 0.8, 0))):
        K.add('Lathe', (0.95, 0.36, 0.95), (x, F + 3.02 + 0.18 + 0.37 * (q == 1), z), (126, 58, 200), name='TapeRoll', profile=[[0.34, -0.5], [0.49, -0.5], [0.5, 0], [0.49, 0.5], [0.34, 0.5]], seg=40)
    L(tx - 1.3, F + 3.02, tz - 0.95, 0.6, 0.8, [[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0.42, 0.5], [0.42, -0.4], [0, -0.4]], (190, 196, 204), 'Metal', name='Tin')
    for i in range(5):
        B((0.1, 1.1, 0.1), (tx - 1.3 + 0.1 * math.cos(i * 1.4), F + 3.75, tz - 0.95 + 0.1 * math.sin(i * 1.4)), ((206, 40, 50), (30, 28, 34), (126, 58, 200), (206, 40, 50), (240, 190, 70))[i], rot=(10 * math.sin(i * 2), 0, 10 * math.cos(i * 2)), name='Marker')
    K.vcyl(tx + 2.5, F + 3.02, tz - 0.7, 0.2, 0.9, (60, 56, 60), 'Metal', name='LanternFoot'); K.add('Hex', (1.0, 0.8, 0.8), (tx + 2.5, F + 3.72, tz - 0.7), (255, 236, 200), 'Glass', rot=(0, 0, 90), name='LanternGlass', transp=0.6); K.add('Ball', (0.34, 0.5, 0.34), (tx + 2.5, F + 3.7, tz - 0.7), (255, 200, 110), 'Neon', name='LanternFlame', noShadow=True, light={'color': [255, 176, 96], 'i': 15, 'r': 19, 'flicker': True}); K.add('Cone', (0.5, 1.0, 1.0), (tx + 2.5, F + 4.46, tz - 0.7), (60, 56, 60), 'Metal', rot=(0, 0, 90), name='LanternRoof')
    # the wall that knows: Ren's poster at home, the town's photo row with purple threads, two years counted in chalk
    picture('photo_goldie.jpg', 2.9, F + 6.8, -Z + 0.2, 0.9, 1.2, 180)
    for i in range(24):
        for j in range(4):
            B((0.05, 0.42, 0.02), (1.7 + 0.42 * (i % 8) + 0.085 * j, F + 5.0 - 0.6 * (i // 8), -Z + 0.18), (236, 232, 220), name='Tally', noShadow=True)
        B((0.05, 0.56, 0.022), (1.83 + 0.42 * (i % 8), F + 5.0 - 0.6 * (i // 8), -Z + 0.186), (236, 232, 220), rot=(0, 0, 62), name='Tally', noShadow=True)
    for x, y, r in ((-X + 0.16, 2.0, 20), (-X + 0.16, 7.4, -30)):
        B((0.03, 0.3, 1.6), (x, F + y, -3.6), (126, 58, 200), rot=(r, 0, 0), name='TapePatch', noShadow=True)
    B((1.7, 0.3, 0.03), (-0.6, F + 1.6, -Z + 0.16), (126, 58, 200), rot=(0, 0, 24), name='TapePatch', noShadow=True)
    # where she sleeps: a mattress of leaves and quilts, cushions, a jar of fireflies, tins, a telescope at the lookout (she watches their window)
    K.add('Ball', (4.6, 0.9, 3.0), (3.6, F + 0.3, 1.6), (92, 110, 150), 'Fabric', name='SleepingBag'); K.add('Ball', (1.7, 0.7, 1.3), (5.4, F + 0.75, 1.5), (226, 178, 84), 'Fabric', name='Cushion'); K.add('Ball', (3.2, 0.5, 2.7), (2.9, F + 0.62, 1.7), (178, 80, 70), 'Fabric', name='Blanket')
    L(1.9, F, 3.6, 1.0, 1.5, [[0, -0.5], [0.46, -0.5], [0.5, -0.42], [0.5, 0.28], [0.36, 0.38], [0.36, 0.5], [0, 0.5]], (190, 226, 226), 'Glass', name='FireflyJar', transp=0.6)
    for i in range(7):
        K.add('Ball', (0.1, 0.1, 0.1), (1.9 + 0.26 * math.sin(i * 2.1), F + 0.3 + 0.13 * i, 3.6 + 0.26 * math.cos(i * 3.3)), (210, 255, 130), 'Neon', name='Firefly', noShadow=True, **({'light': {'color': [190, 240, 120], 'i': 3, 'r': 7}} if i == 3 else {}))
    for i in range(5):
        K.vcyl(6.0 - 0.7 * (i % 3), F + 0.02 + 0.75 * (i // 3), 4.6 + 0.3 * (i // 3), 0.74, 0.62, ((206, 70, 60), (90, 140, 90), (226, 180, 80))[i % 3], 'Metal', name='FoodTin')
    q = (-5.7, 4.6, 1.0)
    K.add('Cylinder', (2.8, 0.42, 0.42), (q[0], F + q[1], q[2]), (206, 164, 82), 'Metal', rot=(0, 0, -5), name='Telescope'); K.add('Cylinder', (0.5, 0.56, 0.56), (q[0] - 1.4, F + q[1] + 0.12, q[2]), (150, 112, 56), 'Metal', rot=(0, 0, -5), name='TelescopeRim')
    for a in (0, 120, 240):
        x1, z1 = q[0] + 1.3 * cos(rad(a)), q[2] + 1.3 * sin(rad(a)); K.add('Cylinder', (4.72, 0.13, 0.13), ((q[0] + x1) / 2, F + 2.3, (q[2] + z1) / 2), DK, 'Wood', rot=(0, -a, -74), name='TripodLeg')
    # the wood round it
    for i in range(26):
        a = i * 2.399; r = 17 + 2.1 * i; K.tree(r * math.sin(a), r * math.cos(a) + 4, 1.1 + 0.4 * ((i * 7) % 3) / 2, 'grim' if i % 3 else 'dead')
    K.particles.append({'type': 'wisp', 'at': [0, 12, 24], 'far': 200, 'box': [22, 8, 12], 'n': 9}); K.emit('fog', [0, 4, 20], far=200, box=[40, 3, 24], n=26); K.particles.append({'type': 'motes', 'at': [0, F + 4, 0], 'far': 60, 'box': [6, 3.5, 5], 'n': 50}); K.dust([0, F + 4, 0], [6, 3.5, 5], 70)
    K.grass([-60, 60, -50, 70], density=1.2, h=0.7, color=(66, 78, 50), wild=0.05)
    print('flush faces pushed apart:', fix_zfighting(K.parts, verbose=False)); K.save()


def inside_hat():
    K = Kit('poster_hat', ground=(4, 4), ground_color=(20, 14, 12), seed=2); K.parts.clear(); S = 12.0; R = random.Random(4)
    K.add('Sculpt', (S, S, S), (0, 0, 0), (92, 56, 38), 'Fabric', name='HatWell', ref='hat_well', refI=0)
    K.add('Lathe', (60, 3.0, 60), (0, 48.0, 0), (124, 78, 48), 'Fabric', name='Brim', seg=72, profile=[[0.31, -0.5], [0.5, 0.2], [0.5, 0.5], [0.31, 0.0]])      # the brim, seen from below: a horizon of felt
    for y, r, n in ((18.6, 10.25, 40), (-10.8, 7.4, 30), (-33.6, 6.0, 24)):                    # the stitches along each sweatband, as thick as ropes
        for i in range(n):
            a = 2 * math.pi * i / n; K.add('Cylinder', (1.1, 0.22, 0.22), (r * math.sin(a), y + 0.9, r * math.cos(a)), (226, 190, 130), 'Fabric', rot=(0, math.degrees(a), 14), name='Stitch')
    K.add('Block', (500, 1, 500), (0, 150, 0), (10, 7, 12), name='NoSky', noShadow=True)                 # nothing above him but the dark
    img = ['ren', 'nana', 'gamer', 'star', 'teach', 'dino', 'mail', 'bath', 'gramps', 'mask', 'barber', 'goldie_past']
    for i in range(26):                                                                   # what fell in with them: posters, slippers, pillows, clocks, tumbling for ever
        a, r, y = R.uniform(0, 6.28), R.uniform(1.0, 6.5), R.uniform(-38, 14); rot = [R.uniform(-60, 60), R.uniform(0, 360), R.uniform(-60, 60)]
        if i % 3 == 0:
            K.add('Block', (2.0, 2.58, 0.02), (r * math.sin(a), y, r * math.cos(a)), (246, 238, 218), name='LostPoster', rot=rot, text={'text': '', 'image': A + f'poster_{img[i % 12]}_s.png', 'bg': [246, 238, 218], 'res': 300})
        elif i % 3 == 1:
            K.add('Ball', (1.8, 0.7, 1.2), (r * math.sin(a), y, r * math.cos(a)), R.choice(((240, 236, 226), (178, 200, 226), (240, 190, 196))), 'Fabric', rot=rot, name='LostPillow')
        else:
            K.add('Block', (0.9, 0.5, 1.6), (r * math.sin(a), y, r * math.cos(a)), R.choice(((214, 80, 70), (90, 140, 190), (236, 190, 90))), 'Fabric', rot=rot, name='LostSlipper')
    K.emit('dust', [0, 10, 0], far=400, box=[10, 34, 10], n=260); K.particles.append({'type': 'motes', 'at': [0, 0, 0], 'far': 400, 'box': [9, 38, 9], 'n': 120}); K.emit('fog', [0, -30, 0], far=400, box=[8, 6, 8], n=26, op=0.3)
    for y, i in ((2, 9), (-26, 8)):
        K.add('Ball', (0.1, 0.1, 0.1), (0, y, 0), (150, 110, 255), name='DeepGlow', transp=0.99, noShadow=True, light={'color': [150, 116, 255] if y < 20 else [255, 206, 160], 'i': i * 3, 'r': 34})
    print('flush faces pushed apart:', fix_zfighting(K.parts, verbose=False)); K.save()


ALL = {'town': town, 'hide': hide, 'hat': inside_hat}
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL:
        ALL[n]()
