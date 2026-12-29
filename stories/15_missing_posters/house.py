"""Ren's house: really there, inside and out. The front looks to +Z (the street).
  footprint x -13.6 .. 13.6, z -54 .. -30 (front wall z -30.6 .. -30).   ground floor top G = 1.0, upstairs floor top U = 11.6 (actors: h = 0.8 / 11.4), ceilings 10.6 / 21.2, roof ridge y 32
  PORCH     floor top 1.0, z -30 .. -20.4, steps at x 7.4; its roof is what Goldie stands on: top y 11.0 at the wall, 10.3 at the edge (h = 10.5 at z -27)
  BEDROOM   x -13 .. 3, z -46 .. -30.6, y U.   WINDOW hole x -7.5 .. -2.5, y 14.3 .. 19.9: story prop 'ren_window' at WIN = (-5, 17.1, -30.3) yaw 0.   DOOR: prop 'ren_door' at DOOR = (-1.6, 11.6, -46.3) yaw 0 (hinge at -X, opens into the room with rot [0, 80, 0])
            bed along the -X wall, nightstand + clock spot CLOCK = (-6.6, 14.35, -44.4), desk on the +X wall, round rug in the middle (-4.6, -38.2)
  HALL      x -13 .. 13, z -53.4 .. -46.6, y U: his door on the +Z side, the grandfather clock at x 3.4, stairs going down at x 6 .. 12
  LIVING    x -13 .. 3, z -46 .. -30.6, y G: the window Mom waits at: hole x -8.6 .. -1.4, y 3.9 .. 9.1; armchair (-5.6, -34.6), table with Goldie's picture FRAME = (-1.7, 3.62, -33.2)
  FRONT DOOR x 7.4 (closed)"""
import math
import random

G, U = 1.0, 11.6
WIN, DOOR, CLOCK, FRAME = (-5.0, 17.1, -30.309), (-1.6, 11.6, -46.3), (-6.6, 14.35, -44.4), (-1.7, 3.62, -33.2)
A = '/stories/15_missing_posters/assets/'
OAK, WAL, WAL_D, CREAM, BRASS = (150, 104, 66), (112, 72, 46), (78, 50, 34), (242, 236, 222), (206, 164, 82)
SID, TRIM, ROOF = (120, 150, 150), (240, 236, 226), (92, 62, 58)
sin, cos, rad = math.sin, math.cos, math.radians


def cut(x0, x1, y0, y1, holes):
    """a rectangle minus holes [(x0, x1, y0, y1)] -> rectangles"""
    xs = sorted({x0, x1, *[min(max(v, x0), x1) for h in holes for v in h[:2]]}); out = []
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2; y = y0
        for h in sorted((h for h in holes if h[0] < m < h[1]), key=lambda h: h[2]):
            if h[2] > y:
                out.append((a, b, y, min(h[2], y1)))
            y = max(y, h[3])
        if y < y1:
            out.append((a, b, y, y1))
    return out


def tools(K):
    # painted (light) wood has no visible grain: SmoothPlastic, or its fibres stretch over the long trims
    B = lambda size, pos, c, mat='Wood', rot=None, name='House', **kw: K.add('Block', size, pos, c, 'SmoothPlastic' if mat == 'Wood' and min(c) > 165 and name not in ('Siding', 'Sheath') else mat, rot=rot, name=name, **kw)
    L = lambda x, y0, z, d, h, prof, c, mat='SmoothPlastic', name='Turned', **kw: K.add('Lathe', (d, h, d), (x, y0 + h / 2, z), c, mat, name=name, profile=prof, **kw)

    def wall_x(x0, x1, y0, y1, z, t, c, mat='SmoothPlastic', holes=(), name='Wall', **kw):
        for a, b, p, q in cut(x0, x1, y0, y1, holes):
            B((b - a, q - p, t), ((a + b) / 2, (p + q) / 2, z), c, mat, name=name, **kw)

    def wall_z(z0, z1, y0, y1, x, t, c, mat='SmoothPlastic', holes=(), name='Wall', **kw):
        for a, b, p, q in cut(z0, z1, y0, y1, holes):
            B((t, q - p, b - a), (x, (p + q) / 2, (a + b) / 2), c, mat, name=name, **kw)

    def siding(x0, x1, y0, y1, z, holes=(), along='x', c=SID, s=1, h=0.62):
        """clapboards, every one leaning over the next"""
        n = round((y1 - y0) / h)
        for k in range(n):
            a, b = y0 + k * (y1 - y0) / n, y0 + (k + 1) * (y1 - y0) / n
            for p, q, _, _ in cut(x0, x1, a, b, [q for q in holes if q[2] < b - 0.05 and q[3] > a + 0.05]):
                f = 0.97 + 0.03 * ((k * 7) % 3); col = [v * f for v in c]; q, p = q - 0.007 * (k % 3) - 0.018, p + 0.007 * (k % 3) + 0.018      # no two ends in one plane
                if along == 'x':
                    B((q - p, b - a + 0.08, 0.11), ((p + q) / 2, (a + b) / 2, z), col, 'Wood', rot=(s * 7, 0, 0), name='Siding')
                else:
                    B((0.11, b - a + 0.08, q - p), (z, (a + b) / 2, (p + q) / 2), col, 'Wood', rot=(0, 0, -s * 7), name='Siding')

    def picture(img, x, y, z, w, h, yaw=0, frame=WAL_D, res=420):
        """a framed picture; yaw 0 = looks to -Z"""
        a = rad(yaw); fx, fz = -sin(a), -cos(a)
        B((w + 0.26, h + 0.26, 0.12), (x, y, z), frame, rot=(0, yaw, 0), name='Frame')
        B((w / 0.96, h / 0.92, 0.02), (x + fx * 0.075, y, z + fz * 0.075), CREAM, 'SmoothPlastic', rot=(0, yaw, 0), name='Picture', transp=1, noShadow=True, text={'text': '', 'image': A + img, 'bg': [242, 236, 222], 'res': res})
    return B, L, wall_x, wall_z, siding, picture


def lamp(K, B, L, x, y0, z, c=(236, 200, 140), i=10, r=15, h=2.2, shade=(238, 214, 170), foot=BRASS):
    """a table lamp that really lights the room"""
    L(x, y0, z, 0.8, h * 0.62, [[0, -0.5], [0.5, -0.5], [0.42, -0.42], [0.14, -0.32], [0.34, -0.05], [0.4, 0.12], [0.16, 0.34], [0.09, 0.5], [0, 0.5]], foot, 'Metal', name='LampFoot')
    K.add('Lathe', (1.7, h * 0.42, 1.7), (x, y0 + h * 0.8, z), shade, 'Neon', name='LampShade', profile=[[0.48, -0.5], [0.5, -0.5], [0.33, 0.5], [0.31, 0.5]], double=True, glowk=0.6, noShadow=True)
    K.add('Ball', (0.34, 0.42, 0.34), (x, y0 + h * 0.78, z), (255, 236, 200), 'Neon', name='LampBulb', noShadow=True, light={'color': list(c), 'i': i, 'r': r})


def outside(K):
    B, L, wall_x, wall_z, siding, picture = tools(K)
    R = random.Random(3)
    X, Z0, Z1, TOP = 13.6, -54.0, -30.0, 21.8
    front = [(-7.5, -2.5, 14.3, 19.9), (-8.6, -1.4, 3.9, 9.1), (5.3, 9.5, G, 9.2), (5.4, 9.4, 14.6, 19.6)]
    B((2 * X + 0.5, 1.1, Z1 - Z0 + 0.5), (0, 0.42, (Z0 + Z1) / 2), (150, 144, 136), 'Cobblestone', name='Foundation', dmap=0.1, dstep=0.3)
    wall_x(-X, X, G, TOP, Z1 - 0.16, 0.2, SID, 'Wood', front, name='Sheath'); siding(-X, X, G, TOP, Z1 + 0.02, front)
    wall_x(-X, X, G, TOP, Z0 + 0.16, 0.2, SID, 'Wood', name='Sheath'); siding(-X, X, G, TOP, Z0 - 0.02, s=-1)
    for s in (-1, 1):
        wall_z(Z0, Z1, G, TOP, s * (X - 0.16), 0.2, SID, 'Wood', name='Sheath'); siding(Z0, Z1, G, TOP, s * (X + 0.02), along='z', s=s)
        for z in (Z0, Z1):
            B((0.7, TOP - G + 0.2, 0.7), (s * (X - 0.05), (TOP + G) / 2, z + (0.05 if z == Z1 else -0.05)), TRIM, name='CornerBoard')
    # the gable roof: ridge along X, shingles in rows
    run, rise = 14.2, 11.0; ang = math.degrees(math.atan2(rise, run)); Lr = math.hypot(run, rise); zc = (Z0 + Z1) / 2
    for s in (-1, 1):
        n = 15
        for k in range(n):
            u = (k + 0.5) / n; w = 2 * X + 2.4
            for j in range(11):
                a = -w / 2 + (j + 0.5 * (k % 2)) * w / 11; bw = w / 11 - 0.05
                x0, x1 = max(a, -w / 2), min(a + bw, w / 2)
                if x1 - x0 < 0.3:
                    continue
                f = R.uniform(0.86, 1.1)
                B((x1 - x0, 0.17, Lr / n + 0.34), ((x0 + x1) / 2 + s * 0.007 + 0.017 * (k % 3), TOP - 0.3 + rise * u + 0.24, zc + s * run * (1 - u)), [v * f for v in ROOF], 'Slate', rot=(s * (ang - 5), 0, 0), name='Shingle', flat=True)
        B((2 * X + 2.2, 0.2, Lr), (0, TOP - 0.35 + rise / 2, zc + s * run / 2), (70, 52, 46), 'Wood', rot=(s * ang, 0, 0), name='RoofDeck')
        for e in (-1, 1):
            B((0.3, 0.75, Lr + 0.3), (e * (X + 1.15), TOP - 0.2 + rise / 2, zc + s * run / 2), TRIM, rot=(s * ang, 0, 0), name='Barge')
    B((2 * X + 2.6, 0.34, 0.8), (0, TOP + rise + 0.05, zc), (74, 50, 48), 'Slate', name='Ridge', flat=True)
    for s in (-1, 1):                                                               # gable ends, boarded
        n = 17
        for k in range(n):
            y = TOP + (k + 0.5) * (rise - 0.6) / n; hw = (run - 1.4) * (1 - (y - TOP) / rise)
            B((0.24, (rise - 0.6) / n + 0.05, 2 * hw), (s * (X - 0.06 - 0.012 * (k % 2)), y, zc), SID, 'Wood', name='Gable')
    B((2.53, 9.0, 2.53), (9.46, 30.5, zc - 4), (150, 84, 66), 'Brick', name='Chimney'); B((3.1, 0.5, 3.1), (9.4, 35.2, zc - 4), (120, 70, 58), 'Brick', name='ChimneyCap')
    K.emit('smoke', [9.4, 35.8, zc - 4], far=160, box=[0.4, 0.1, 0.4], n=16, size=[0.9, 3.2], vel=[0.5, 1.1, 0], op=0.2)
    # trim round the openings; the other upstairs window and the front door
    for x0, x1, y0, y1 in front:
        w, h, x, y = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
        B((w + 1.1, 0.5, 0.3), (x, y1 + 0.25, Z1 + 0.12), TRIM, name='Casing')
        for s in (-1, 1):
            B((0.5, h, 0.28), (x + s * (w / 2 + 0.26), y, Z1 + 0.12), TRIM, name='Casing')
        if y0 > 2:
            B((w + 1.3, 0.3, 0.7), (x, y0 - 0.14, Z1 + 0.2), TRIM, name='Sill')
        if y0 > 12:
            for s in (-1, 1):                                                       # shutters
                xs = x + s * (w / 2 + 1.55); B((1.9, h + 0.3, 0.16), (xs, y, Z1 + 0.14), (66, 56, 84), name='Shutter')
                for k in range(12):
                    B((1.5, 0.3, 0.09), (xs, y0 + 0.35 + k * (h - 0.4) / 11.5, Z1 + 0.26), (78, 66, 98), rot=(26, 0, 0), name='Louvre')
    B((4.0, 5.0, 0.12), (7.4, 17.1, Z1 - 0.22), (38, 44, 66), 'SmoothPlastic', name='DarkRoom'); K.pane(7.4, 17.1, Z1 - 0.02, 3.96, 4.96, transp=0.5)
    B((0.14, 4.96, 0.16), (7.4, 17.1, Z1 + 0.05), TRIM, name='Bar'); B((3.96, 0.14, 0.15), (7.4, 17.1, Z1 + 0.05), TRIM, name='Bar')
    B((4.14, 8.1, 0.3), (7.4, G + 4.06, Z1 - 0.12), (150, 52, 44), 'Wood', name='FrontDoor')
    for x in (-0.95, 0.95):
        for y, h in ((2.2, 2.4), (5.6, 3.2)):
            B((1.4, h, 0.08), (7.4 + x, G + y, Z1 + 0.06), (126, 42, 36), 'Wood', name='FrontDoorPanel')
    K.add('Ball', (0.42, 0.42, 0.42), (8.95, G + 3.7, Z1 + 0.28), BRASS, 'Metal', name='FrontKnob')
    K.add('Torus', (1.9, 1.9, 1.9), (7.4, G + 6.3, Z1 + 0.22), (84, 116, 62), 'Grass', name='Wreath', tube=0.16)
    for k in range(9):
        K.add('Ball', (0.24, 0.24, 0.2), (7.4 + 0.95 * sin(k * 0.7), G + 6.3 + 0.95 * cos(k * 0.7), Z1 + 0.42), ((214, 110, 40), (190, 50, 44), (236, 176, 60))[k % 3], name='WreathBerry')
    # ---- the porch and its roof (Goldie's way up)
    B((27.0, 0.36, 9.3), (0, G - 0.18, -25.2), (132, 98, 68), 'WoodPlanks', name='PorchFloor', flat=True); B((26.8, 0.8, 9.1), (0, 0.4, -25.2), (96, 74, 56), 'Wood', name='PorchSkirt')
    for k in range(3):
        B((6.0, 0.32, 1.3), (7.4, 0.16 + 0.3 * (2 - k) - 0.02, -20.0 + 1.15 * k), (140, 104, 72), 'Wood', name='PorchStep')
    posts = (-12.8, -10.0 + 0.2, 3.9, 10.9, 12.8)
    for x in (-12.8, 0.6, 3.9, 10.9):
        B((0.7, 8.4, 0.7), (x, G + 4.2, -21.2), TRIM, name='PorchPost'); B((1.0, 0.4, 1.0), (x, G + 0.2, -21.2), TRIM, name='PostBase'); B((1.0, 0.36, 1.0), (x, G + 8.3, -21.2), TRIM, name='PostCap')
    B((27.2, 0.7, 0.6), (0, 9.75, -21.2), TRIM, name='PorchBeam')
    for a, b in ((-12.4, 0.2), (1.0, 3.5), (11.3, 13.2)):
        for y in (1.55, 3.4):
            B((b - a, 0.2, 0.24), ((a + b) / 2, y, -21.2), TRIM, name='Rail')
        for k in range(int((b - a) / 0.62)):
            B((0.15, 1.7, 0.15), (a + 0.35 + k * 0.62, 2.48, -21.2), TRIM, name='Baluster')
    n = 7
    for k in range(n):                                                               # porch roof: shingle rows on boards
        z = -29.6 + (k + 0.5) * 9.6 / n; y = 11.02 - 0.72 * (k + 0.5) / n
        for j in range(12):
            w = 28.0 / 12; x = -14 + (j + 0.5 + 0.5 * (k % 2)) * w
            if x > 14:
                continue
            f = R.uniform(0.86, 1.1); B((w - 0.05, 0.14, 9.6 / n + 0.28), (min(x, 14 - w / 2 + 0.6) if k % 2 else x, y - 0.03, z), [v * f for v in ROOF], 'Slate', rot=(-1.5, 0, 0), name='PorchShingle', flat=True)
    B((28.0, 0.3, 9.7), (0, 10.44, -25.0), (106, 80, 62), 'Wood', rot=(4.3, 0, 0), name='PorchDeck'); B((28.2, 0.4, 0.24), (0, 10.2, -20.1), TRIM, name='Gutter')
    K.add('Ball', (0.5, 0.6, 0.5), (4.4, 9.1, -26.0), (255, 214, 150), 'Neon', name='PorchLamp', light={'color': [255, 206, 140], 'i': 12, 'r': 18}); L(4.4, 9.3, -26.0, 0.9, 0.5, [[0, -0.5], [0.5, -0.5], [0.3, 0.5], [0, 0.5]], (44, 42, 48), 'Metal', name='PorchLampCap')
    # autumn on the porch: pumpkins, a bench, a mat, boots
    for x, z, s in ((11.6, -22.6, 1.7), (12.3, -24.0, 1.15), (10.8, -23.6, 0.95), (3.6, -22.7, 1.35), (4.4, -23.4, 0.8)):
        K.add('Sculpt', (s, s, s), (x, G, z), (232, 122, 34), 'SmoothPlastic', name='Pumpkin', ref='pumpkin', refI=0, rot=(0, x * 40, 0)); K.add('Sculpt', (s, s, s), (x, G, z), (96, 104, 52), 'Wood', name='PumpkinStem', ref='pumpkin', refI=1, rot=(0, x * 40, 0))
    B((3.6, 0.1, 2.0), (7.4, G + 0.04, -27.6), (120, 84, 58), 'Fabric', name='Doormat')
    K.ivy(12.9, 0.4, Z1 + 0.12, 180, 5.4, 15, seed=3)


def bedroom(K):
    B, L, wall_x, wall_z, siding, picture = tools(K)
    X0, X1, Z0, Z1, C = -13.0, 3.0, -46.0, -30.6, 21.2
    PAPER, WAIN, PLUM = (214, 164, 122), (134, 92, 60), (104, 70, 48)
    hole = [(-7.5, -2.5, 14.3, 19.9)]; dh = [(DOOR[0] - 2.2, DOOR[0] + 2.2, U, U + 7.8)]
    B((X1 - X0 + 0.6, 0.5, Z1 - Z0 + 0.6), ((X0 + X1) / 2, U - 0.25, (Z0 + Z1) / 2), (158, 112, 74), 'WoodPlanks', name='RoomFloor', flat=True)
    B((X1 - X0 + 0.6, 0.4, Z1 - Z0 + 0.6), ((X0 + X1) / 2, C + 0.2, (Z0 + Z1) / 2), (226, 214, 196), 'SmoothPlastic', name='RoomCeiling')
    W = [(wall_x, X0, X1, Z1 + 0.14, 0.28, hole, 1), (wall_x, X0, X1, Z0 - 0.14, 0.28, dh, -1), (wall_z, Z0, Z1, X0 - 0.14, 0.28, [], -1), (wall_z, Z0, Z1, X1 + 0.14, 0.28, [], 1)]
    for fn, a, b, z, t, h, s in W:
        fn(a, b, U + 3.0, C, z, t, PAPER, 'SmoothPlastic', h, name='Wallpaper'); fn(a, b, U, U + 3.0, z - s * 0.03, t, WAIN, 'WoodPlanks', h, name='Wainscot')
        fn(a, b, U + 2.95, U + 3.2, z - s * 0.1, t, PLUM, 'Wood', h, name='ChairRail'); fn(a, b, U, U + 0.55, z - s * 0.08, t, PLUM, 'Wood', h, name='Skirting'); fn(a, b, C - 0.5, C, z - s * 0.09, t, PLUM, 'Wood', h, name='Cornice')
    x, y, z = DOOR
    for s in (-1, 1):                                                                # the door's casing, seen from both sides
        B((0.5, 8.0, 0.95), (x + s * 2.42, U + 4.0, z), CREAM, name='DoorCasing')
    B((5.7, 0.55, 0.97), (x, U + 8.1, z), CREAM, name='DoorCasing'); B((4.4, 0.06, 0.9), (x, U + 0.03, z), WAL, name='Threshold')
    # stars painted on the wallpaper, planets on strings, paper stars that glow in the dark
    R = random.Random(8)
    star = lambda r, spin: [[round(r * (1 if i % 2 == 0 else 0.45) * sin(spin + i * math.pi / 5), 4), round(r * (1 if i % 2 == 0 else 0.45) * cos(spin + i * math.pi / 5), 4)] for i in range(10)]      # a real five-pointed star
    for k in range(46):
        side = k % 3; y = U + R.uniform(3.7, 9.0); s = R.uniform(0.1, 0.22)
        if side == 0:
            px, pz, yaw = X0 + 0.012, R.uniform(Z0 + 0.5, Z1 - 0.5), 90
        elif side == 1:
            px, pz, yaw = X1 - 0.012, R.uniform(Z0 + 0.5, Z1 - 0.5), 90
        else:
            px, pz, yaw = R.uniform(X0 + 0.6, X1 - 0.6), Z0 + 0.012, 0
            if DOOR[0] - 2.9 < px < DOOR[0] + 2.9:
                continue
        K.add('Extrude', (0.03, 1, 1), (px, y, pz), (250, 226, 170), 'SmoothPlastic', rot=(0, 90 if side == 2 else 0, 0), name='WallStar', noShadow=True, bevel=0, profile=star(s * 1.25, R.uniform(-0.3, 0.3)))
    spots = []
    while len(spots) < 26:                                                            # spread out: no two stars on top of each other
        q = (R.uniform(X0 + 0.9, X1 - 0.9), R.uniform(Z0 + 0.9, Z1 - 1.6))
        if all(math.hypot(q[0] - a, q[1] - b) > 2.1 for a, b in spots):
            spots.append(q)
    zone = [X0 - 4, X1 + 4, Z0 - 2, Z1 + 6]
    for k, (sx, sz) in enumerate(spots):                                              # stars that glow in the dark: each one lights the ceiling round it, nine of them really light the room
        s = 0.46 if k % 3 == 0 else R.uniform(0.2, 0.34)
        K.add('Extrude', (0.05, 1, 1), (sx, C - 0.05, sz), (176, 255, 150), 'Neon', rot=(0, 0, 90), name='GlowStar', noShadow=True, bevel=0, profile=star(s, R.uniform(0, 1.2)), **({'light': {'color': [150, 255, 140], 'i': 0.42, 'r': 10, 'zone': zone}} if k % 3 == 0 else {}))
        B((s * 7, s * 7, 0.004), (sx, C - 0.012 - 0.0011 * k, sz), (170, 255, 150), 'SmoothPlastic', rot=(-90, 0, 0), name='StarHalo', transp=1, noShadow=True, text={'text': '', 'image': A + 'halo_star.png', 'bg': None, 'res': 256, 'glow': 0.4})
    for px, pz, d, c, h in ((-9.6, -34.4, 1.3, (226, 150, 80), 2.6), (-7.9, -33.6, 0.8, (90, 150, 210), 3.3), (-10.9, -36.0, 0.9, (200, 90, 80), 3.5)):
        K.add('Ball', (d, d, d), (px, C - h, pz), c, name='Planet'); K.vcyl(px, C - h + d / 2 - 0.02, pz, h - d / 2 + 0.02, 0.03, (230, 230, 230), name='String')
    K.add('Torus', (2.3, 2.3, 0.6), (-9.6, C - 2.6, -34.4), (240, 210, 150), name='PlanetRing', rot=(74, 14, 0), tube=0.05)
    # the bed: turned posts, a mattress, a quilt with patches, pillow
    bx, bz0, bz1 = -10.3, -45.6, -37.4
    for sx in (-1, 1):
        for zz, h in ((bz0 + 0.2, 5.4), (bz1 - 0.2, 3.2)):
            K.vcyl(bx + sx * 2.35, U, zz, h, 0.42, WAL, 'Wood', name='BedPost'); K.add('Ball', (0.62, 0.62, 0.62), (bx + sx * 2.35, U + h + 0.16, zz), WAL, 'Wood', name='BedKnob')
        B((0.24, 0.7, bz1 - bz0 - 0.5), (bx + sx * 2.35, U + 1.25, (bz0 + bz1) / 2), WAL, name='BedSide')
    for zz, h in ((bz0 + 0.2, 4.6), (bz1 - 0.2, 2.5)):
        B((4.4, h - 0.9, 0.22), (bx, U + 0.9 + (h - 0.9) / 2, zz), OAK, name='BedBoard')
    B((4.44, 1.0, bz1 - bz0 - 0.7), (bx, U + 1.75, (bz0 + bz1) / 2), CREAM, 'Fabric', name='Mattress')
    Q = ((70, 116, 176), (230, 178, 80), (196, 84, 70), (104, 148, 104), (236, 226, 204))
    for i in range(5):
        for j in range(6):
            B((0.94, 0.2, 0.96), (bx - 1.9 + i * 0.95, U + 2.33 + 0.008 * ((i + j) % 2), bz1 - 0.95 - j * 0.96), Q[(i * 2 + j * 3) % 5], 'Fabric', name='Quilt')
    for sx in (-1, 1):
        for j in range(6):
            B((0.12, 1.5, 0.95), (bx + sx * 2.5, U + 1.62, bz1 - 0.95 - j * 0.96), Q[(j * 3 + 2 + sx) % 5], 'Fabric', name='QuiltSide')
    K.add('Ball', (3.2, 0.95, 1.7), (bx, U + 2.62, bz0 + 1.35), (250, 248, 240), 'Fabric', name='Pillow'); K.add('Sculpt', (0.92, 0.92, 0.92), (bx + 1.15, U + 2.42, bz0 + 2.4), (176, 120, 72), 'Fabric', name='Teddy', ref='teddy', refI=0, rot=(-12, 200, 0)); K.add('Sculpt', (0.92, 0.92, 0.92), (bx + 1.15, U + 2.42, bz0 + 2.4), (236, 206, 164), 'Fabric', name='Teddy', ref='teddy', refI=1, rot=(-12, 200, 0))
    # nightstand: the lamp, the clock's place, a glass of water, a comic
    nx, nz = -6.6, -44.7
    B((2.0, 0.2, 1.9), (nx, U + 2.65, nz), WAL, name='NightTop'); B((1.7, 2.0, 1.6), (nx, U + 1.55, nz), OAK, name='NightBody'); B((1.4, 0.7, 0.08), (nx, U + 2.0, nz + 0.83), WAL, name='NightDrawer'); K.add('Ball', (0.2, 0.2, 0.2), (nx, U + 2.0, nz + 0.95), BRASS, 'Metal', name='Knob')
    for sx in (-1, 1):
        for sz in (-1, 1):
            B((0.22, 0.6, 0.22), (nx + sx * 0.7, U + 0.3, nz + sz * 0.65), WAL, name='NightLeg')
    # the desk with his lunchbox (Goldie taped it once), a lamp, books, pencils
    dx, dz = 1.5, -38.6
    B((2.7, 0.24, 6.0), (dx, U + 3.0, dz), WAL, name='DeskTop')
    for zz in (-2.5, 2.5):
        B((2.4, 2.88, 0.9), (dx + 0.05, U + 1.44, dz + zz), OAK, name='DeskSide')
        for k in range(3):
            B((0.08, 0.76, 0.74), (dx - 1.17, U + 0.5 + k * 0.92, dz + zz), WAL, name='DeskDrawer'); K.add('Ball', (0.16, 0.16, 0.16), (dx - 1.26, U + 0.5 + k * 0.92, dz + zz), BRASS, 'Metal', name='Knob')
    lamp(K, B, L, dx + 0.5, U + 3.12, dz + 2.1, c=(255, 178, 96), i=10, r=17)
    B((1.0, 0.95, 1.5), (dx - 0.1, U + 3.6, dz - 0.2), (214, 66, 60), 'Metal', name='Lunchbox'); B((1.03, 0.09, 1.53), (dx - 0.1, U + 3.78, dz - 0.2), (170, 46, 44), 'Metal', name='LunchboxRim'); K.add('Torus', (0.7, 0.7, 0.5), (dx - 0.1, U + 4.1, dz - 0.2), (40, 36, 40), name='LunchboxHandle', rot=(0, 90, 0), tube=0.09, arc=180)
    B((1.045, 0.3, 0.34), (dx - 0.1, U + 3.62, dz + 0.1), (126, 58, 200), name='LunchboxTape'); B((1.05, 0.98, 0.26), (dx - 0.1, U + 3.61, dz - 0.62), (112, 50, 180), name='LunchboxTape')
    for k, (h, w, c) in enumerate(((1.5, 0.3, (60, 96, 160)), (1.3, 0.36, (196, 90, 60)), (1.6, 0.26, (90, 130, 90)), (1.4, 0.3, (220, 180, 90)), (1.2, 0.34, (120, 80, 140)))):
        B((1.0, h, w - 0.02), (dx + 0.6, U + 3.12 + h / 2, dz - 2.6 + k * 0.34), c, 'Fabric', name='Book')
    L(dx + 0.7, U + 3.12, dz + 0.9, 0.55, 0.75, [[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0.42, 0.5], [0.42, -0.4], [0, -0.4]], (240, 236, 226), name='Cup')
    for k in range(4):
        B((0.07, 1.0, 0.07), (dx + 0.7 + 0.09 * cos(k * 1.7), U + 3.75, dz + 0.9 + 0.09 * sin(k * 1.7)), ((240, 190, 60), (200, 70, 60), (70, 130, 200), (90, 160, 90))[k], rot=(9 * sin(k * 2), 0, 9 * cos(k * 2)), name='Pencil')
    # the chair, pushed under
    B((1.7, 0.2, 1.7), (dx - 1.15, U + 1.8, dz), WAL, name='ChairSeat'); B((0.16, 1.9, 1.5), (dx - 1.95, U + 2.9, dz), OAK, name='ChairBack', rot=(0, 0, 5))
    for sx in (-1, 1):
        for sz in (-1, 1):
            K.vcyl(dx - 1.15 + sx * 0.68, U, dz + sz * 0.68, 1.72, 0.17, WAL, 'Wood', name='ChairLeg')
    # over the desk: shelf with a rocket, a globe, a radio; pictures; the rug
    B((1.2, 0.18, 6.2), (X1 - 0.62, U + 6.6, dz), WAL, name='Shelf')
    for zz in (-2.4, 2.4):
        B((0.9, 0.5, 0.16), (X1 - 0.5, U + 6.28, dz + zz), WAL_D, name='Bracket')
    L(X1 - 0.65, U + 6.69, dz - 2.1, 0.9, 2.1, [[0, -0.5], [0.26, -0.5], [0.44, -0.3], [0.46, 0.0], [0.3, 0.32], [0.0, 0.5]], (240, 240, 244), 'SmoothPlastic', name='Rocket'); K.add('Ball', (0.36, 0.36, 0.36), (X1 - 1.0, U + 7.85, dz - 2.1), (80, 160, 220), 'Neon', name='RocketWindow', noShadow=True)
    for k in range(3):
        B((0.1, 0.8, 0.5), (X1 - 0.65 + 0.42 * cos(k * 2.09), U + 7.05, dz - 2.1 + 0.42 * sin(k * 2.09)), (214, 66, 60), rot=(0, -math.degrees(k * 2.09) + 90, 0), name='RocketFin')
    K.add('Ball', (1.25, 1.25, 1.25), (X1 - 0.65, U + 7.62, dz + 0.1), (84, 144, 200), name='Globe'); K.vcyl(X1 - 0.65, U + 6.69, dz + 0.1, 0.32, 0.7, BRASS, 'Metal', name='GlobeFoot')
    for a, b, s in ((0.3, 0.5, 0.5), (2.2, 0.1, 0.62), (4.0, -0.3, 0.5), (5.1, 0.4, 0.4)):
        K.add('Ball', (s, s * 0.8, s), (X1 - 0.65 + 0.44 * cos(a) * cos(b), U + 7.62 + 0.44 * sin(b), dz + 0.1 + 0.44 * sin(a) * cos(b)), (110, 164, 92), name='Continent')
    B((0.8, 1.0, 1.7), (X1 - 0.65, U + 7.19, dz + 2.1), (196, 120, 60), 'Wood', name='Radio')
    for zz in (-0.45, 0.45):
        K.add('Cylinder', (0.06, 0.6, 0.6), (X1 - 1.08, U + 7.2, dz + 2.1 + zz), (60, 46, 40), name='RadioDial')
    picture('photo_goldie.jpg', 2.93, U + 5.2, -43.6, 1.5, 2.0, 90)
    K.add('Lathe', (8.2, 0.1, 8.2), (-4.4, U + 0.06, -38.4), (74, 96, 150), 'Fabric', name='Rug', flat=True, seg=64, profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.4], [0.49, 0.5], [0, 0.5]])
    for r, c in ((7.2, (232, 190, 100)), (6.7, (58, 76, 128)), (3.4, (232, 190, 100)), (3.0, (74, 96, 150))):
        K.add('Lathe', (r, 0.1, r), (-4.4, U + 0.072 + (7.2 - r) * 0.004, -38.4), c, 'Fabric', name='Rug', flat=True, seg=56, profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]])
    # things on the floor: a ball, blocks, a toy car; a string of little lights round the window
    K.add('Ball', (1.3, 1.3, 1.3), (-11.9, U + 0.65, -34.2), (214, 80, 64), name='ToyBall'); K.add('Torus', (1.32, 1.32, 1.2), (-11.9, U + 0.65, -34.2), (246, 240, 226), rot=(70, 20, 0), tube=0.05, name='ToyBallRing')
    for k, (px, py, pz, r, c) in enumerate(((-9.8, 0.4, -32.6, 12, (232, 180, 70)), (-8.9, 0.4, -32.3, -20, (80, 140, 190)), (-9.4, 1.2, -32.45, 30, (200, 80, 70)))):
        B((0.8, 0.8, 0.8), (px, U + py, pz), c, rot=(0, r, 0), name='ToyBlock')
    for k in range(17):
        u = k / 16; px, py = -8.6 + 7.2 * u, U + 9.15 - 0.55 * (1 - (2 * ((u * 4) % 1) - 1) ** 2)
        K.add('Ball', (0.15, 0.2, 0.15), (px, py, Z1 - 0.3), ((255, 206, 120), (255, 170, 110))[k % 2], 'Neon', name='FairyLight', noShadow=True, **({'light': {'color': [255, 180, 100], 'i': 0.7, 'r': 8, 'zone': zone}} if k % 4 == 2 else {}))
    K.dust([-5, U + 4.5, -37], [6.5, 3.6, 6], 90)


def hall(K):
    B, L, wall_x, wall_z, siding, picture = tools(K)
    X0, X1, Z0, Z1, C = -13.0, 13.0, -53.4, -46.6, 21.2
    PAP, WAIN, DK = (122, 60, 58), (92, 60, 42), (66, 42, 30); dh = [(DOOR[0] - 2.2, DOOR[0] + 2.2, U, U + 7.8)]
    B((X1 - X0 + 0.6, 0.5, Z1 - Z0 + 0.6), (0, U - 0.25, (Z0 + Z1) / 2), (118, 78, 52), 'WoodPlanks', name='HallFloor', flat=True); B((X1 - X0 + 0.6, 0.4, Z1 - Z0 + 0.6), (0, C + 0.2, (Z0 + Z1) / 2), (196, 176, 152), 'SmoothPlastic', name='HallCeiling')
    for fn, a, b, z, t, h, s in ((wall_x, X0, X1, Z1 + 0.14, 0.28, dh, 1), (wall_x, X0, X1, Z0 - 0.14, 0.28, [], -1), (wall_z, Z0, Z1, X0 - 0.14, 0.28, [(-51.6, -48.4, U + 3, U + 8)], -1), (wall_z, Z0, Z1, X1 + 0.14, 0.28, [], 1)):
        fn(a, b, U + 3.4, C, z, t, PAP, 'SmoothPlastic', h, name='HallPaper'); fn(a, b, U, U + 3.4, z - s * 0.03, t, WAIN, 'WoodPlanks', h, name='HallWainscot'); fn(a, b, U + 3.35, U + 3.62, z - s * 0.1, t, DK, 'Wood', h, name='ChairRail')
        fn(a, b, U, U + 0.6, z - s * 0.08, t, DK, 'Wood', h, name='Skirting'); fn(a, b, C - 0.55, C, z - s * 0.09, t, DK, 'Wood', h, name='Cornice')
    for k in range(13):                                                                # stripes in the wallpaper
        for z, s in ((Z1 - 0.004, 1), (Z0 + 0.004, -1)):
            x = X0 + 1.0 + 2.0 * k
            if s == 1 and DOOR[0] - 2.8 < x < DOOR[0] + 2.8:
                continue
            B((0.5, C - U - 4.2, 0.012), (x, U + 3.62 + (C - U - 4.2) / 2, z), (140, 74, 68), name='PaperStripe', noShadow=True)
    B((3.4, 0.07, X1 - X0 - 1.0), (0, U + 0.05, (Z0 + Z1) / 2), (54, 74, 96), 'Fabric', rot=(0, 90, 0), name='Runner'); B((3.0, 0.07, X1 - X0 - 1.4), (0, U + 0.062, (Z0 + Z1) / 2), (176, 134, 74), 'Fabric', rot=(0, 90, 0), name='Runner'); B((2.7, 0.07, X1 - X0 - 1.7), (0, U + 0.074, (Z0 + Z1) / 2), (54, 74, 96), 'Fabric', rot=(0, 90, 0), name='Runner')
    for x, z, s in ((-6.6, Z1, 1), (8.4, Z1, 1), (-9.5, Z0, -1), (1.0, Z0, -1)):        # wall lamps: warm pools of light, dark between them
        B((0.5, 1.0, 0.16), (x, U + 6.2, z - s * 0.1), BRASS, 'Metal', name='Sconce'); K.add('Lathe', (1.0, 1.0, 1.0), (x, U + 6.9, z - s * 0.62), (250, 220, 170), 'Neon', name='SconceShade', profile=[[0.3, -0.5], [0.33, -0.5], [0.5, 0.5], [0.47, 0.5]], double=True, noShadow=True)
        B((0.1, 0.1, 0.6), (x, U + 6.3, z - s * 0.4), BRASS, 'Metal', name='SconceArm'); K.add('Ball', (0.26, 0.4, 0.26), (x, U + 6.95, z - s * 0.62), (255, 236, 200), 'Neon', name='SconceBulb', noShadow=True, light={'color': [255, 196, 120], 'i': 9 if x < 0 else 6, 'r': 13, 'flicker': True} if x in (-6.6, 1.0) else {'color': [255, 196, 120], 'i': 6, 'r': 11})
    # the grandfather clock: five to nine
    cx, cz = 3.7, Z1 - 0.95
    B((2.3, 0.9, 1.5), (cx, U + 0.45, cz), WAL_D, name='ClockBase'); B((1.7, 4.6, 1.15), (cx, U + 3.2, cz), WAL, name='ClockCase'); B((2.3, 2.3, 1.5), (cx, U + 6.6, cz), WAL_D, name='ClockHead'); B((1.2, 3.6, 0.06), (cx, U + 3.3, cz - 0.6), (40, 28, 24), name='ClockDoor')
    K.add('Extrude', (1.46, 1, 1), (cx, U + 7.76, cz), WAL, 'Wood', rot=(0, 90, 0), name='ClockTop', bevel=0.03, profile=[[-1.15, 0], [-1.0, 0.45], [-0.4, 0.62], [0, 1.0], [0.4, 0.62], [1.0, 0.45], [1.15, 0]])
    K.add('Cylinder', (0.08, 1.8, 1.8), (cx, U + 6.6, cz - 0.77), (246, 238, 216), rot=(0, 90, 0), name='ClockFace')
    for k in range(12):
        a = rad(30 * k); B((0.07, 0.22 if k % 3 == 0 else 0.13, 0.02), (cx - 0.72 * sin(a), U + 6.6 + 0.72 * cos(a), cz - 0.82), (40, 30, 26), rot=(0, 0, 30 * k), name='ClockMark')
    for a, l, w in ((269, 0.42, 0.09), (354, 0.62, 0.06)):
        q = rad(a); B((w, l, 0.02), (cx - sin(q) * l / 2, U + 6.6 + cos(q) * l / 2, cz - 0.84 - 0.01 * (l > 0.5)), (24, 18, 18), rot=(0, 0, a), name='ClockHand')
    K.vcyl(cx, U + 2.4, cz - 0.66, 2.2, 0.08, BRASS, 'Metal', name='Pendulum'); K.add('Cylinder', (0.08, 0.8, 0.8), (cx, U + 2.4, cz - 0.7), BRASS, 'Metal', rot=(0, 90, 0), name='PendulumBob')
    picture('photo_goldie.jpg', -9.6, U + 6.4, Z1 - 0.06, 1.7, 2.2, 0); picture('photo_goldie.jpg', 6.0, U + 6.2, Z0 + 0.06, 1.3, 1.7, 180)
    # the head of the stairs: railing and the dark below
    for k in range(9):
        B((0.18, 2.6, 0.18), (6.2 + 0.72 * k, U + 1.3, -51.2), CREAM, name='StairBaluster')
    B((6.4, 0.24, 0.34), (9.1, U + 2.72, -51.2), WAL_D, name='StairRail'); B((0.6, 3.3, 0.6), (5.9, U + 1.65, -51.2), WAL_D, name='Newel'); K.add('Ball', (0.8, 0.8, 0.8), (5.9, U + 3.6, -51.2), WAL_D, 'Wood', name='NewelBall')
    B((6.6, 0.08, 2.0), (9.2, U + 0.02, -52.35), (16, 12, 14), name='StairDark')
    # a window at the end, moonlight; a fern on a stand; the chair they gave the sheriff
    K.window(X0 - 0.14, U + 5.5, -50.0, 3.2, 5.0, 90, frame=(240, 234, 220)); B((0.1, 5.4, 3.6), (X0 - 0.5, U + 5.5, -50.0), (96, 124, 170), 'Neon', name='MoonGlass')
    K.vcyl(-11.4, U, -47.9, 2.2, 0.9, WAL, 'Wood', name='PlantStand'); L(-11.4, U + 2.2, -47.9, 1.3, 1.0, [[0, -0.5], [0.34, -0.5], [0.5, 0.5], [0.42, 0.5], [0.3, -0.3], [0, -0.3]], (170, 92, 62), name='Pot'); K.foliage.append({'kind': 'fern', 'at': [[-11.4, U + 3.0, -47.9, 0.55]], 'colors': [[62, 110, 62], [80, 128, 70]]})
    K.dust([0, U + 4.5, -50], [11, 3.6, 3], 60)


def living(K):
    B, L, wall_x, wall_z, siding, picture = tools(K)
    X0, X1, Z0, Z1, C = -13.0, 3.0, -46.0, -30.6, 10.6
    PAP, WAIN, DK = (96, 118, 104), (228, 218, 198), (206, 194, 170); hole = [(-8.6, -1.4, 3.9, 9.1)]
    B((X1 - X0 + 0.6, 0.4, Z1 - Z0 + 0.6), (-5, G - 0.19, (Z0 + Z1) / 2), (140, 94, 60), 'WoodPlanks', name='LivingFloor', flat=True); B((X1 - X0 + 0.6, 0.3, Z1 - Z0 + 0.6), (-5, C + 0.15, (Z0 + Z1) / 2), (232, 222, 204), name='LivingCeiling')
    for fn, a, b, z, t, h, s in ((wall_x, X0, X1, Z1 + 0.14, 0.28, hole, 1), (wall_x, X0, X1, Z0 - 0.14, 0.28, [], -1), (wall_z, Z0, Z1, X0 - 0.14, 0.28, [], -1), (wall_z, Z0, Z1, X1 + 0.14, 0.28, [], 1)):
        fn(a, b, G + 2.8, C, z, t, PAP, 'SmoothPlastic', h, name='LivingPaper'); fn(a, b, G, G + 2.8, z - s * 0.03, t, WAIN, 'Wood', h, name='LivingWainscot'); fn(a, b, G + 2.75, G + 3.0, z - s * 0.1, t, DK, 'Wood', h, name='ChairRail'); fn(a, b, G, G + 0.5, z - s * 0.08, t, DK, 'Wood', h, name='Skirting'); fn(a, b, C - 0.45, C, z - s * 0.09, t, DK, 'Wood', h, name='Cornice')
    x, y, w, h = -5.0, 6.5, 7.17, 5.17                                                     # the window she waits at: clear panes, a deep sill
    for u, v, a, b in ((0, h / 2 - 0.12, w, 0.26), (0, -h / 2 + 0.12, w, 0.26), (-w / 2 + 0.12, 0, 0.26, h), (w / 2 - 0.12, 0, 0.26, h), (-1.75, 0, 0.16, h), (1.75, 0, 0.17, h), (0, 1.3, w, 0.15)):
        B((a, b, 0.3 if a not in (0.16, 0.17) else 0.27), (x + u, y + v, Z1 + 0.3), CREAM, name='LivingSash')
    B((w - 0.2, h - 0.2, 0.05), (x, y, Z1 + 0.3), (190, 216, 236), 'SmoothPlastic', name='ClearPane', transp=0.92, noShadow=True); B((w + 1.4, 0.24, 1.3), (x, 3.84, Z1 - 0.5), CREAM, name='DeepSill')
    for s in (-1, 1):                                                                  # heavy curtains, drawn aside
        for k in range(5):
            K.add('Lathe', (0.62, 8.2, 0.42), (x + s * (w / 2 + 0.2 + 0.42 * k), G + 4.55, Z1 - 0.62 - 0.12 * (k % 2)), (150, 66, 62) if k % 2 else (134, 56, 54), 'Fabric', name='Curtain', profile=[[0, -0.5], [0.5, -0.5], [0.46, 0.0], [0.36, 0.42], [0.42, 0.5], [0, 0.5]])
    K.add('Cylinder', (w + 5.4, 0.2, 0.2), (x, G + 8.75, Z1 - 0.68), BRASS, 'Metal', name='CurtainRod')
    # her armchair (its back to the room), a blanket, the little table: Goldie's picture, a candle that never goes out, tea gone cold
    ax, az = -6.4, -35.2; C1, C2 = (92, 78, 120), (108, 92, 138)
    B((3.6, 1.3, 3.2), (ax, G + 1.05, az), C1, 'Fabric', name='ChairBase'); B((2.5, 0.6, 2.7), (ax, G + 1.95, az + 0.2), C2, 'Fabric', name='ChairCushion')
    for s in (-1, 1):
        B((0.75, 2.2, 3.2), (ax + s * 1.75, G + 1.5, az), C1, 'Fabric', name='ChairArm'); K.add('Cylinder', (3.2, 0.9, 0.9), (ax + s * 1.75, G + 2.65, az), C2, 'Fabric', rot=(0, 90, 0), name='ChairArmRoll')
    B((3.6, 3.9, 0.8), (ax, G + 2.7, az - 1.6), C1, 'Fabric', rot=(-6, 0, 0), name='ChairBack'); K.add('Cylinder', (3.6, 1.0, 1.0), (ax, G + 4.6, az - 1.8), C2, 'Fabric', name='ChairBackRoll')
    tx, tz = -1.7, -33.2
    L(tx, G, tz, 2.5, 2.6, [[0, -0.5], [0.34, -0.5], [0.3, -0.44], [0.07, -0.36], [0.09, 0.0], [0.07, 0.38], [0.2, 0.44], [0.5, 0.46], [0.5, 0.5], [0, 0.5]], WAL, 'Wood', name='RoundTable')
    K.vcyl(tx + 0.75, G + 2.62, tz + 0.35, 0.9, 0.24, (250, 240, 216), 'Wax', name='Candle'); K.vcyl(tx + 0.75, G + 2.6, tz + 0.35, 0.08, 0.7, BRASS, 'Metal', name='CandleDish'); K.add('Ball', (0.16, 0.36, 0.16), (tx + 0.75, G + 3.7, tz + 0.35), (255, 206, 110), 'Neon', name='CandleFlame', noShadow=True, light={'color': [255, 176, 90], 'i': 9, 'r': 13, 'flicker': True})
    L(tx - 0.7, G + 2.6, tz + 0.45, 0.62, 0.5, [[0, -0.5], [0.3, -0.5], [0.5, 0.5], [0.44, 0.5], [0.26, -0.3], [0, -0.3]], (240, 236, 228), name='Teacup')
    lamp(K, B, L, -11.4, G + 2.6, -33.4, i=9, r=15, foot=(96, 120, 150)); L(-11.4, G, -33.4, 2.0, 2.6, [[0, -0.5], [0.4, -0.5], [0.36, -0.42], [0.1, -0.3], [0.1, 0.36], [0.5, 0.44], [0.5, 0.5], [0, 0.5]], WAL, 'Wood', name='SideTable')
    K.add('Lathe', (9.5, 0.09, 7.5), (-6, G + 0.05, -37.0), (150, 92, 76), 'Fabric', name='LivingRug', flat=True, seg=64, profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]]); K.add('Lathe', (8.3, 0.09, 6.4), (-6, G + 0.064, -37.0), (206, 176, 130), 'Fabric', name='LivingRug', flat=True, seg=64, profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]]); K.add('Lathe', (7.7, 0.09, 5.8), (-6, G + 0.078, -37.0), (126, 74, 66), 'Fabric', name='LivingRug', flat=True, seg=64, profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]])
    # bookcase, a set place for Goldie at the table in the back, pictures
    B((7.0, 7.6, 1.5), (-8.2, G + 3.8, Z0 + 0.8), WAL_D, name='Bookcase'); R = random.Random(5)
    for r in range(4):
        B((6.6, 1.55, 0.2), (-8.2, G + 1.1 + 1.78 * r, Z0 + 1.52), (40, 28, 24), name='ShelfDark'); xx = -11.3
        while xx < -5.3:
            bw, bh = R.uniform(0.2, 0.42), R.uniform(0.95, 1.4); B((bw - 0.02, bh, 0.5), (xx + bw / 2, G + 0.36 + 1.78 * r + bh / 2, Z0 + 1.72 + 0.01 * (int(xx * 10) % 3)), R.choice(((150, 60, 52), (60, 90, 130), (190, 150, 80), (80, 112, 84), (110, 74, 110), (206, 196, 172))), 'Fabric', name='Book'); xx += bw
        B((6.8, 0.16, 1.0), (-8.2, G + 0.28 + 1.78 * r, Z0 + 1.6), WAL, name='Shelf')
    picture('photo_goldie.jpg', 2.93, G + 6.2, -38.0, 1.7, 2.3, 90); K.dust([-5, G + 5, -36], [6, 3, 4.5], 70)


def house(K):
    outside(K); bedroom(K); hall(K); living(K)
