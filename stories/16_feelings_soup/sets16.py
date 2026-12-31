"""Story 16 maps -> shared/maps/*.json.   usage (repo root): python3 stories/16_feelings_soup/sets16.py [school | hospital | home | town ...]
  soup_school    CAFETERIA x -24 .. 24, z -16 .. 16, floor top 0.2 (actors h 0), ceiling 13. Tables TABLES (centre x, z; 11 long, top 3.2), benches top 1.75 on both sides. South wall z 16: big windows to the lawn.
                 North wall z -16: the serving hatch x -13 .. 5, y 3.5 .. 8.8 (counter top 3.5), kitchen door x 9 .. 13. East wall x 24: double doors z -3.4 .. 3.4 (Mr Cobb's place: (21.6, 5.2) / (22, 0)), the hallway with lockers x 24.4 .. 38. Vending machine: prop at VEND
                 KITCHEN x -18 .. 18, z -35 .. -16.4. Stove island x -4.6 .. 4.6, z -28.6 .. -24.4, its top y 2.6: the pot (scale 0.62, rim y 4.35) stands at POT. Back wall z -35: window (dawn), steel counters, sink, fridge; back door x 18, z -30. Ren hides behind the sacks at HIDE
  soup_hospital  room x -10 .. 10, z -9 .. 8, floor 0.2, ceiling 10.6. Bed along z, head at the +Z wall: BED (sitting: h = BED_H); window on the +X wall, door on the -X wall z -5.6 .. -1.6, corridor behind it
  soup_home      REN'S KITCHEN x -8 .. 8, z -7 .. 7: table (0, 0.6) for two, stove, fridge, night window at the back (+Z).   GRANDMA'S KITCHEN the same size at x 60.   PARKING GARAGE x 120 .. 176, z -20 .. 20, ceiling 9
  soup_town      the street (x) with Tony's pizzeria on the south side (z 13.6), its terrace of round tables TERRACE, lawn and trees"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '15_missing_posters'), os.path.join(HERE, '..', '..', 'tools')]
from house import cut, lamp, tools  # noqa: E402
from look_kit import Kit  # noqa: E402
from zfight_fix import fix_zfighting  # noqa: E402

A = '/stories/16_feelings_soup/assets/'
sin, cos, rad = math.sin, math.cos, math.radians
F = 0.2
TABLES = [(x, z) for z in (-7.0, 1.0, 9.0) for x in (-11.5, 9.5)]
TOP, SEAT = 3.2, 1.75
VEND, POT, HIDE = (-22.4, F, 2.4, 270), (0.0, 2.68, -26.5), (-12.8, -31.6)
BED, BED_H, BED_TOP = (0.0, 3.6), 2.9, 2.95
CREAM, MINT, MINT_D, TEAK, STEEL, STEEL_D, WHITE = (250, 240, 214), (150, 206, 184), (104, 166, 146), (206, 152, 96), (214, 220, 228), (160, 166, 176), (250, 250, 246)
TERRACE = [(-9.0, 8.2), (-3.0, 9.4), (3.2, 8.0), (9.0, 9.6)]


def kit(K):
    B, L, wall_x, wall_z, siding, _ = tools(K)

    def sign(text, x, y, z, w, h, yaw=0, c=(60, 50, 60), bg=(255, 250, 236), size=120, frame=None, d=0.08, res=768, **kw):
        a = rad(yaw); fx, fz = -sin(a), -cos(a)
        if frame:
            B((w + 0.24, h + 0.24, d), (x - fx * 0.03, y, z - fz * 0.03), frame, 'Wood', rot=(0, yaw, 0), name='SignFrame')
        B((w, h, d), (x, y, z), bg, 'SmoothPlastic', rot=(0, yaw, 0), name='Sign')
        B((w * 0.98, h * 0.96, 0.01), (x + fx * (d / 2 + 0.018), y, z + fz * (d / 2 + 0.018)), bg, 'SmoothPlastic', rot=(0, yaw, 0), name='SignText', transp=1, noShadow=True, text={'text': text, 'color': list(c), 'bg': None, 'size': size, 'res': res, **kw})

    def pic(img, x, y, z, w, h, yaw=0, frame=(120, 84, 56), res=420):
        a = rad(yaw); fx, fz = -sin(a), -cos(a)
        B((w + 0.24, h + 0.24, 0.1), (x, y, z), frame, 'Wood', rot=(0, yaw, 0), name='Frame')
        B((w / 0.96, h / 0.92, 0.02), (x + fx * 0.07, y, z + fz * 0.07), WHITE, rot=(0, yaw, 0), name='Picture', transp=1, noShadow=True, text={'text': '', 'image': A + img, 'bg': [250, 250, 246], 'res': res})

    def pendant(x, y, z, c=(255, 224, 168), i=9, r=17, shade=(226, 92, 72), top=13.0, lit=True):
        K.add('Cylinder', (top - y - 0.6, 0.07, 0.07), (x, (top + y + 0.6) / 2, z), (50, 48, 54), rot=(0, 0, 90), name='LampCord', noShadow=True)
        K.add('Lathe', (2.2, 0.9, 2.2), (x, y + 0.3, z), shade, 'Metal', name='LampShade', double=True, seg=40, profile=[[0.5, -0.5], [0.46, -0.2], [0.3, 0.2], [0.08, 0.4], [0.06, 0.5], [0, 0.5]], noShadow=True)
        K.add('Ball', (0.6, 0.5, 0.6), (x, y - 0.02, z), c, 'Neon', name='LampBulb', noShadow=True, **({'light': {'color': list(c), 'i': i, 'r': r}} if lit else {}))

    def tiles(x0, x1, z0, z1, s, cs, y=F, name='FloorTile', mat='Marble', gap=0.03):
        nx, nz = round((x1 - x0) / s), round((z1 - z0) / s)
        B((x1 - x0, y - 0.02, z1 - z0), ((x0 + x1) / 2, (y - 0.02) / 2, (z0 + z1) / 2), [v * 0.7 for v in cs[0]], 'SmoothPlastic', name='FloorBed', flat=True)
        for i in range(nx):
            for j in range(nz):
                w, d = (x1 - x0) / nx, (z1 - z0) / nz; c = cs[(i + j) % len(cs)]; f = 0.97 + 0.03 * ((i * 7 + j * 3) % 3)
                B((w - gap, 0.1, d - gap), (x0 + (i + 0.5) * w, y - 0.05, z0 + (j + 0.5) * d), [min(255, v * f) for v in c], mat, name=name, flat=True)

    def win(x, y, z, w, h, yaw=0, nx=2, ny=2, frame=(246, 244, 236), sill=True):
        """a window in a wall opening: frame, bars, clear glass"""
        a = rad(yaw); at = lambda u, v, o=0.0: (x + cos(a) * u - sin(a) * o, y + v, z - sin(a) * u - cos(a) * o)
        for u, v, p, q in ((0, h / 2, w + 0.5, 0.32), (0, -h / 2, w + 0.5, 0.32), (-w / 2, 0, 0.3, h), (w / 2, 0, 0.3, h)):
            B((p, q, 0.62), at(u, v), frame, rot=(0, yaw, 0), name='WindowFrame')
        for i in range(1, nx):
            B((0.16, h - 0.3, 0.2), at(-w / 2 + i * w / nx, 0), frame, rot=(0, yaw, 0), name='WindowBar')
        for j in range(1, ny):
            B((w - 0.3, 0.16, 0.18), at(0, -h / 2 + j * h / ny), frame, rot=(0, yaw, 0), name='WindowBar')
        B((w - 0.28, h - 0.3, 0.04), at(0, 0), (206, 228, 240), 'SmoothPlastic', rot=(0, yaw, 0), name='WindowGlass', transp=0.9, noShadow=True)
        if sill:
            B((w + 0.9, 0.18, 0.9), at(0, -h / 2 - 0.2, 0.42), frame, rot=(0, yaw, 0), name='WindowSill')
    return B, L, wall_x, wall_z, sign, pic, pendant, tiles, win


def finish(K):
    print('flush faces pushed apart:', fix_zfighting(K.parts, verbose=False)); K.save()


def counter(B, x0, x1, z0, z1, top, y=F, doors=0, front=-1):
    """a stainless counter with a shelf"""
    x, z, w, d = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    B((w, 0.16, d), (x, top - 0.08, z), STEEL, 'Metal', name='SteelTop'); B((w - 0.12, 0.3, d - 0.12), (x, top - 0.3, z), STEEL_D, 'Metal', name='SteelRim'); B((w - 0.2, 0.1, d - 0.2), (x, y + 0.9, z), STEEL_D, 'Metal', name='SteelShelf')
    for a in (x0 + 0.16, x1 - 0.16):
        for b in (z0 + 0.16, z1 - 0.16):
            B((0.17, top - 0.4 - y, 0.17), (a, (top - 0.4 + y) / 2, b), STEEL_D, 'Metal', name='SteelLeg')


def school():
    K = Kit('soup_school', ground=(500, 500), ground_color=(110, 150, 70), seed=16); B, L, wall_x, wall_z, sign, pic, pendant, tiles, win = kit(K); R = random.Random(6)
    X, Z, H = 24.0, 16.0, 13.0
    tiles(-X, X, -Z, Z, 3.0, (CREAM, (170, 214, 196)))
    wins = [(-21.4, -12.6, 3.6, 11.2), (-9.8, -1.0, 3.6, 11.2), (1.8, 10.6, 3.6, 11.2), (13.4, 22.2, 3.6, 11.2)]
    hatch, kdoor = (-13.0, 5.0, 3.5, 8.8), (9.0, 13.0, 0.0, 8.2)
    for z, holes, s in ((Z + 0.3, wins, -1), (-Z - 0.2, [hatch, kdoor], 1)):                    # plaster above, glazed tiles below, a stripe between
        wall_x(-X, X, 0, 3.3, z, 0.4, MINT, 'SmoothPlastic', holes, name='Wainscot'); wall_x(-X, X, 3.3, 3.62, z - 0.0, 0.5, (226, 92, 72), 'SmoothPlastic', holes, name='Stripe'); wall_x(-X, X, 3.62, H, z, 0.4, CREAM, 'SmoothPlastic', holes, name='Wall')
    for x, holes in ((-X - 0.2, []), (X + 0.2, [(-3.4, 3.4, 0.0, 8.6)])):
        wall_z(-Z, Z, 0, 3.3, x, 0.4, MINT, 'SmoothPlastic', holes, name='Wainscot'); wall_z(-Z, Z, 3.3, 3.62, x, 0.5, (226, 92, 72), 'SmoothPlastic', holes, name='Stripe'); wall_z(-Z, Z, 3.62, H, x, 0.4, CREAM, 'SmoothPlastic', holes, name='Wall')
    for x0, x1, y0, y1 in wins:
        win((x0 + x1) / 2, (y0 + y1) / 2, Z + 0.3, x1 - x0, y1 - y0, 0, nx=3, ny=2)
    B((2 * X + 1, 0.4, 2 * Z + 1), (0, H + 0.2, 0), (240, 234, 218), 'SmoothPlastic', name='Ceiling')
    for k in range(5):
        B((0.7, 0.8, 2 * Z), (-18 + 9 * k, H - 0.4, 0), (170, 120, 80), 'Wood', name='Beam')
    for k, (x, z) in enumerate(((-11.5, -6.6), (9.5, -6.6), (-11.5, 5.4), (9.5, 5.4))):
        pendant(x, 9.2, z, i=10, r=19)
    for x in (-1.0,):
        for z in (-6.6, 5.4):
            pendant(x, 9.2, z, lit=False)
    for x, z in TABLES:                                                                       # long tables, benches on both sides
        B((11.0, 0.22, 2.7), (x, TOP - 0.11, z), (246, 214, 150), 'SmoothPlastic', name='TableTop'); B((11.1, 0.1, 2.8), (x, TOP - 0.17, z), (226, 92, 72), 'SmoothPlastic', name='TableEdge')
        for s in (-1, 1):
            B((0.3, TOP - 0.4, 1.7), (x + s * 4.3, (TOP - 0.2) / 2 + 0.05, z), STEEL_D, 'Metal', name='TableLeg'); B((11.0, 0.18, 1.1), (x, SEAT - 0.09, z + s * 2.35), (90, 160, 200), 'SmoothPlastic', name='Bench')
            for t in (-1, 1):
                B((0.22, SEAT - 0.35, 0.8), (x + t * 4.3, (SEAT - 0.18 + F) / 2, z + s * 2.35), STEEL_D, 'Metal', name='BenchLeg')
        for t in (-1, 1):
            B((0.2, 0.2, 4.6), (x + t * 4.3, 0.62, z), STEEL_D, 'Metal', name='TableBar')
    # the serving hatch: counter with tray rail, glass guard, heat lamps, menu
    x0, x1, y0, y1 = hatch; hx, hw = (x0 + x1) / 2, x1 - x0
    B((hw + 0.6, 0.24, 2.6), (hx, 3.5 - 0.12, -Z + 0.5), STEEL, 'Metal', name='HatchCounter'); B((hw + 0.4, 3.1, 1.0), (hx, 1.75, -Z + 0.6), (226, 92, 72), 'SmoothPlastic', name='HatchFront')
    for k in range(6):
        B((hw / 6 - 0.3, 2.3, 0.08), (x0 + (k + 0.5) * hw / 6, 1.75, -Z + 1.13), (250, 214, 150), 'SmoothPlastic', name='HatchPanel')
    for q in range(3):
        K.add('Cylinder', (hw + 0.6, 0.14, 0.14), (hx, 3.0, -Z + 1.5 + 0.34 * q), STEEL, 'Metal', name='TrayRail')
    for k in range(5):
        B((0.2, 0.12, 1.9), (x0 + 0.6 + k * (hw - 1.2) / 4, 2.88, -Z + 1.86), STEEL_D, 'Metal', name='RailArm')
    for a, b, p, q in ((hx, 8.95, hw + 0.8, 0.34), (x0 - 0.18, 6.2, 0.36, 5.4), (x1 + 0.18, 6.2, 0.36, 5.4)):
        B((p, q, 0.9), (a, b, -Z - 0.15), STEEL_D, 'Metal', name='HatchFrame')
    K.pane(-9.0, 5.35, -Z + 1.2, 7.0, 1.5, transp=0.86); K.pane(1.6, 5.35, -Z + 1.2, 6.0, 1.5, transp=0.86)
    for x in (-12.4, -5.6, -1.3, 4.5):
        K.vcyl(x, 3.5, -Z + 1.2, 2.7, 0.12, STEEL_D, 'Metal', name='GuardPost')
    sign('TODAY:  SOUP', hx, 10.7, -Z + 0.06, 10.4, 2.0, 180, (250, 246, 226), (46, 78, 64), 150, frame=(150, 100, 60), res=1024)
    sign('KITCHEN', 11.0, 9.1, -Z + 0.06, 3.2, 0.9, 180, (250, 250, 246), (226, 92, 72), 170, res=512)
    # posters, clock, bunting, plants, bins
    for t, x, y, z, yaw, w, h, c, bg, s in (('EAT WELL\nBE KIND', -X + 0.06, 7.6, 10.0, 270, 3.0, 3.8, (250, 250, 240), (70, 130, 200), 110), ('WASH\nYOUR\nHANDS', -X + 0.06, 7.8, -6.0, 270, 2.6, 3.4, (60, 60, 70), (250, 214, 90), 110), ('SCHOOL\nPICNIC\nFRIDAY', X - 0.06, 7.4, 10.5, 90, 2.8, 3.6, (250, 250, 240), (110, 180, 110), 110), ('CHESS\nCLUB', X - 0.06, 7.4, -9.5, 90, 2.6, 3.2, (250, 250, 240), (150, 90, 180), 130), ('NO CRYING\nIN THE SOUP', 17.6, 7.4, -Z + 0.06, 180, 4.4, 2.6, (60, 50, 60), (255, 250, 236), 110)):
        sign(t, x, y, z, w, h, yaw, c, bg, s)
    K.vcyl(-18.3, 0, 0, 0.01, 0.01, WHITE, name='x'); K.parts.pop()
    K.add('Cylinder', (0.3, 2.6, 2.6), (-18.4, 9.4, -Z + 0.12), (226, 92, 72), rot=(0, 90, 0), name='ClockRim'); K.add('Cylinder', (0.1, 2.3, 2.3), (-18.4, 9.4, -Z + 0.3), WHITE, rot=(0, 90, 0), name='ClockFace'); B((0.12, 0.62, 0.05), (-18.4 + 0.02, 9.68, -Z + 0.38), (40, 36, 44), rot=(0, 0, 0), name='ClockHand'); B((0.08, 0.9, 0.05), (-18.4 - 0.2, 9.8, -Z + 0.41), (40, 36, 44), rot=(0, 0, 25), name='ClockHand')
    C = ((226, 92, 72), (250, 206, 90), (110, 180, 210), (150, 206, 150), (240, 150, 180))
    for row, z in enumerate((-10.5, 0.0, 10.5)):
        n = 26
        for i in range(n):
            u = (i + 0.5) / n; x = -X + 2 * X * u; y = 12.0 - 1.0 * sin(math.pi * ((u * 4) % 1)); K.add('Wedge' if False else 'Block', (0.86, 0.86, 0.03), (x, y - 0.35, z), C[(i + row) % 5], 'Fabric', rot=(0, 0, 45), name='Bunting', noShadow=True)
            K.add('Cylinder', (2 * X / n + 0.1, 0.05, 0.05), (x, y + 0.12, z), (240, 236, 226), rot=(0, 0, math.degrees(math.atan2(-cos(math.pi * ((u * 4) % 1)) * math.pi * 4, 2 * X))), name='BuntingString', noShadow=True)
    for x, z in ((-22.0, 13.6), (22.0, 13.6)):
        L(x, F, z, 2.0, 1.8, [[0, -0.5], [0.36, -0.5], [0.5, 0.5], [0.44, 0.5], [0.42, 0.35], [0, 0.35]], (214, 120, 80), name='PlantPot'); K.foliage.append({'kind': 'crown', 'look': 'leaf', 'lumps': [[x, 3.4, z, 1.3, 1.5, 1.3], [x, 4.8, z, 0.9, 1.0, 0.9]], 'n': 420, 'size': 0.7, 'colors': [(86, 150, 80), (104, 170, 90), (70, 130, 66)], 'seed': int(x) + 40}); K.vcyl(x, 1.7, z, 2.4, 0.3, (110, 80, 56), 'Wood', name='PlantStem')
    for z, c in ((-13.2, (90, 160, 200)), (-11.0, (104, 166, 110))):
        L(22.3, F, z, 1.7, 2.8, [[0, -0.5], [0.42, -0.5], [0.5, 0.4], [0.46, 0.5], [0.4, 0.45], [0, 0.3]], c, name='Bin')
    # the double doors to the hallway stand open; the hallway: lockers, a board, the broom cupboard with his name
    for s in (-1, 1):
        B((3.2, 8.3, 0.24), (X + 1.9, 4.35, s * 3.55), (110, 170, 190), 'SmoothPlastic', name='HallDoor'); K.pane(X + 1.9, 6.0, s * 3.4, 1.6, 2.4, transp=0.8); B((0.5, 8.7, 0.4), (X + 0.2, 4.35, s * 3.55), (246, 244, 236), name='DoorFrame')
    B((0.62, 0.5, 7.6), (X + 0.2, 8.8, 0), (246, 244, 236), name='DoorFrame')
    tiles(X + 0.4, X + 14.8, -10, 10, 2.4, ((214, 200, 176), (196, 180, 156)), name='HallTile')
    for x in (X + 15.0,):
        wall_z(-10, 10, 0, 11, x, 0.4, (226, 214, 190), 'SmoothPlastic', name='HallWall')
        for k in range(12):
            z = -9 + k * 1.64; c = ((90, 150, 196), (104, 166, 206))[k % 2]; B((0.9, 6.6, 1.56), (x - 0.65, 3.6, z), c, 'Metal', name='Locker'); B((0.05, 0.5, 0.14), (x - 1.13, 3.6, z + 0.5), STEEL, 'Metal', name='LockerGrip')
            for q in range(4):
                B((0.05, 0.08, 0.9), (x - 1.12, 5.8 + 0.2 * q, z), (60, 110, 150), name='LockerVent')
    for z in (-10.2, 10.2):
        wall_x(X + 0.4, X + 15, 0, 11, z, 0.4, (226, 214, 190), 'SmoothPlastic', name='HallWall')
    B((3.6, 7.4, 0.3), (X + 6.5, 3.9, 9.9), (150, 100, 66), 'Wood', name='CobbDoor'); sign('MR COBB', X + 6.5, 6.0, 9.66, 2.2, 0.7, 0, (250, 250, 246), (60, 92, 138), 150, res=384); K.add('Ball', (0.34, 0.34, 0.34), (X + 7.9, 3.9, 9.6), (206, 164, 82), 'Metal', name='Knob')
    B((15, 0.4, 21), (X + 7.6, 11.2, 0), (240, 234, 218), name='HallCeiling'); K.add('Block', (6, 0.16, 1.0), (X + 7.4, 10.9, 0), (255, 246, 226), 'Neon', name='HallLight', noShadow=True, light={'color': [255, 236, 206], 'i': 9, 'r': 18})

    # ---------------- the kitchen
    kz0, kz1, kx = -35.0, -16.4, 18.0
    tiles(-kx, kx, kz0, kz1, 1.86, ((176, 88, 66), (190, 100, 74)), name='KitchenTile')
    kwin, kback = (-9.0, 1.0, 5.4, 10.4), (-32.2, -28.2, 0.0, 8.0)
    wall_x(-kx, kx, 0, H, kz0 - 0.2, 0.4, (240, 244, 240), 'SmoothPlastic', [kwin], name='KitchenWall'); win((kwin[0] + kwin[1]) / 2, 7.9, kz0 - 0.2, 10.0, 5.0, 180, nx=3, ny=2)
    for x, holes in ((-kx - 0.2, []), (kx + 0.2, [kback])):
        wall_z(kz0, kz1, 0, H, x, 0.4, (240, 244, 240), 'SmoothPlastic', holes, name='KitchenWall')
    for i in range(27):                                                                        # a band of green tiles round the room
        B((1.28, 0.5, 0.06), (-kx + 0.67 + i * 1.333, 4.6, kz0 + 0.05), (MINT, MINT_D)[i % 2], 'Marble', name='BandTile') if not kwin[0] - 0.4 < -kx + 0.67 + i * 1.333 < kwin[1] + 0.4 or True else None
    B((2 * kx + 1, 0.4, kz1 - kz0 + 1), (0, H + 0.2, (kz0 + kz1) / 2 - 0.4), (236, 232, 220), name='Ceiling')
    B((3.8, 7.9, 0.24), (11.0, 4.1, -Z - 0.2), (104, 166, 146), 'SmoothPlastic', name='SwingDoor'); K.add('Cylinder', (0.3, 1.7, 1.7), (11.0, 6.2, -Z - 0.2), (220, 236, 240), 'SmoothPlastic', rot=(0, 90, 0), name='PortHole', transp=0.3)
    B((0.24, 7.8, 3.8), (kx + 0.2, 4.0, -30.2), (150, 100, 66), 'Wood', name='BackDoor'); K.add('Ball', (0.34, 0.34, 0.34), (kx - 0.1, 3.9, -31.6), (206, 164, 82), 'Metal', name='Knob'); B((0.4, 0.4, 4.6), (kx + 0.1, 8.2, -30.2), WHITE, name='DoorFrame')
    # the stove island: six burners, oven doors, the hood above
    sx, sz = 9.2, 4.2; zc = -26.5
    B((sx, 2.2, sz), (0, 1.4, zc), (112, 120, 134), 'SmoothPlastic', name='Stove'); B((sx + 0.2, 0.16, sz + 0.2), (0, 2.52, zc), (74, 78, 88), 'SmoothPlastic', name='StoveTop')
    for x in (-3.0, 3.0):
        for z in (zc - 1.0, zc + 1.0):
            K.add('Torus', (1.5, 1.5, 0.9), (x, 2.64, z), (24, 24, 28), 'Metal', rot=(90, 0, 0), tube=0.07, name='Burner'); [B((1.7, 0.06, 0.12), (x, 2.67 + 0.004 * q, z), (24, 24, 28), 'Metal', rot=(0, 90 * q, 0), name='Grate') for q in (0, 1)]
    K.add('Torus', (3.0, 3.0, 0.8), (0, 2.63, zc), (24, 24, 28), 'Metal', rot=(90, 0, 0), tube=0.05, name='BigBurner')
    for s in (-1, 1):
        for x in (-2.3, 2.3):
            B((3.9, 1.5, 0.12), (x, 1.3, zc + s * (sz / 2 + 0.05)), (140, 148, 162), 'SmoothPlastic', name='OvenDoor'); B((2.6, 0.7, 0.06), (x, 1.25, zc + s * (sz / 2 + 0.12)), (30, 26, 30), name='OvenGlass'); K.add('Cylinder', (3.0, 0.14, 0.14), (x, 1.86, zc + s * (sz / 2 + 0.3)), STEEL, 'Metal', name='OvenGrip'); [B((0.14, 0.14, 0.3), (x + e * 1.3, 1.86, zc + s * (sz / 2 + 0.2)), STEEL, 'Metal', name='GripFoot') for e in (-1, 1)]
        for k in range(6):
            K.add('Cylinder', (0.16, 0.34, 0.34), (-3.6 + 1.44 * k, 2.26, zc + s * (sz / 2 + 0.06)), (226, 92, 72), rot=(0, 90, 0), name='StoveKnob')
    K.add('Lathe', (10.6, 2.2, 5.6), (0, 11.0, zc), STEEL, 'Metal', name='Hood', seg=4, double=True, flat=True, rot=(0, 0, 0), profile=[[0.5, -0.5], [0.5, -0.3], [0.2, 0.5], [0, 0.5]]) if False else None
    B((8.4, 1.0, 4.4), (0, 10.4, zc), STEEL, 'Metal', name='Hood'); B((8.6, 0.24, 4.6), (0, 9.9, zc), STEEL_D, 'Metal', name='HoodRim'); B((4.0, 2.2, 2.4), (0, 11.9, zc), STEEL, 'Metal', name='HoodPipe'); B((5.0, 0.08, 0.5), (0, 9.76, zc), (255, 232, 190), 'Neon', name='HoodLight', noShadow=True, light={'color': [255, 220, 170], 'i': 12, 'r': 15})
    for k in range(9):                                                                         # a rail of pans and ladles
        x = -3.6 + 0.9 * k; K.add('Cylinder', (0.9, 0.09, 0.09), (x, 9.3, zc + 2.4), STEEL_D, 'Metal', rot=(0, 0, 90), name='PanHook')
        if k % 3 == 1:
            K.add('Cylinder', (0.24, 1.3, 1.3), (x, 8.1, zc + 2.4), (196, 116, 70), 'Metal', rot=(0, 90, 0), name='CopperPan')
        elif k % 3 == 2:
            K.add('Cylinder', (0.2, 0.9, 0.9), (x, 8.2, zc + 2.4), STEEL, 'Metal', rot=(0, 90, 0), name='SteelPan')
        else:
            K.add('Ball', (0.6, 0.44, 0.5), (x, 7.6, zc + 2.4), STEEL, 'Metal', name='HungLadle'); K.add('Cylinder', (1.3, 0.07, 0.07), (x, 8.3, zc + 2.4), STEEL, 'Metal', rot=(0, 0, 90), name='HungLadle')
    K.add('Cylinder', (8.6, 0.16, 0.16), (0, 9.72, zc + 2.4), STEEL_D, 'Metal', name='PanRail')
    # counters along the back wall: sink under the window, bread, jars; the fridge; shelves
    counter(B, -15.8, 9.4, -34.8, -32.2, 3.3); B((3.4, 0.1, 1.6), (-4.0, 3.32, -33.4), (120, 126, 136), 'Metal', name='Sink'); K.vcyl(-4.0, 3.3, -34.3, 1.5, 0.2, STEEL, 'Metal', name='Tap'); K.add('Torus', (0.9, 0.9, 0.9), (-4.0, 4.8, -33.86), STEEL, 'Metal', rot=(0, 90, 0), tube=0.1, arc=180, name='Tap')
    B((5.4, 9.0, 3.2), (13.6, 4.7, -33.2), STEEL, 'Metal', name='Fridge')
    for s in (-1, 1):
        B((2.56, 8.4, 0.16), (13.6 + s * 1.32, 4.8, -31.54), (226, 230, 236), 'Metal', name='FridgeDoor'); K.vcyl(13.6 + s * 0.36, 3.6, -31.28, 2.6, 0.16, STEEL_D, 'Metal', name='FridgeGrip'); [B((0.12, 0.12, 0.24), (13.6 + s * 0.36, y, -31.38), STEEL_D, 'Metal', name='GripFoot') for y in (3.9, 5.9)]
    for y in (6.0, 8.0):
        B((5.6, 0.16, 1.4), (-14.0, y, -34.2), TEAK, 'Wood', name='Shelf')
        for k in range(7):
            c = ((206, 70, 60), (90, 140, 90), (226, 180, 80), (90, 140, 190))[(k + int(y)) % 4]; x = -16.3 + 0.76 * k
            K.vcyl(x, y + 0.08, -34.2, 0.95 if k % 2 else 1.2, 0.62, c, 'Metal' if k % 3 else 'SmoothPlastic', name='Tin'); K.vcyl(x, y + 0.3, -34.2, 0.5, 0.64, (250, 244, 226), name='TinLabel')
    for x in (3.4, 5.2, 7.0):
        L(x, 3.3, -33.9, 1.1, 1.5, [[0, -0.5], [0.44, -0.5], [0.5, -0.4], [0.5, 0.26], [0.36, 0.4], [0, 0.4]], (226, 236, 236), 'Glass', name='Jar', transp=0.5); K.vcyl(x, 3.36, -33.9, 0.9, 0.86, {3.4: (250, 226, 150), 5.2: (196, 120, 70), 7.0: (230, 230, 220)}[x], 'Sand', name='JarStuff'); K.vcyl(x, 4.7, -33.9, 0.24, 0.8, (206, 60, 60), name='JarLid')
    # the work table with the vegetables, sacks and crates in the corner (where Ren hides)
    counter(B, 8.4, 15.6, -26.0, -22.8, 3.3)
    for x, z, h, c in ((-14.6, -30.0, 2.6, (206, 176, 126)), (-12.4, -29.4, 2.3, (214, 186, 140)), (-13.4, -28.0, 1.5, (196, 166, 116))):
        L(x, F, z, 2.3, h, [[0, -0.5], [0.42, -0.5], [0.5, -0.3], [0.48, 0.1], [0.3, 0.34], [0.36, 0.5], [0.2, 0.46], [0, 0.4]], c, 'Fabric', name='Sack')
    for x, y, z, r in ((-16.2, F, -26.8, 0), (-16.1, F + 1.5, -26.9, 5), (-16.3, F, -24.4, -4)):
        for q in range(3):
            B((2.6, 0.42, 1.9), (x, y + 0.25 + 0.5 * q, z), (190, 140, 88), 'Wood', rot=(0, r, 0), name='Crate')
        for k in range(8):
            K.add('Ball', (0.5, 0.46, 0.5), (x - 0.9 + 0.58 * (k % 4), y + 1.6, z - 0.4 + 0.8 * (k // 4)), (240, 130, 50) if y > 1 else (222, 170, 100), name='CrateVeg') if y > 1 or z > -25 else None
    B((3.0, 0.24, 1.6), (-14.6, 5.0, -18.0), STEEL, 'Metal', name='PlateShelf')
    for k in range(3):
        for j in range(5):
            L(-15.5 + 0.95 * k, 5.12 + 0.12 * j, -18.0, 0.9, 0.12, [[0, -0.5], [0.3, -0.5], [0.5, 0.5], [0, -0.1]], WHITE, 'Marble', name='Plate')
    pendant(-10.0, 9.4, -24.5, shade=(104, 166, 146), i=7, r=15); pendant(11.0, 9.4, -24.5, shade=(104, 166, 146), i=7, r=15)
    # outside: lawn, trees, a path, blue hills
    B((60, 0.1, 5), (0, 0.06, 21.5), (206, 196, 176), 'Concrete', name='Path', flat=True)
    for x, z, s, k in ((-18, 30, 1.1, 'green'), (-4, 34, 1.2, 'blossom'), (9, 31, 1.1, 'green'), (22, 35, 1.2, 'blossom'), (-30, 40, 1.4, 'green'), (34, 42, 1.4, 'green'), (2, 48, 1.5, 'green'), (-14, 50, 1.5, 'green'), (-10, -46, 1.3, 'green'), (6, -48, 1.4, 'green'), (18, -44, 1.2, 'green')):
        K.tree(x, z, s, k)
    K.hedge(0, 26.5, 52, h=1.8, d=1.6); K.flowers([-24, 24, 24.3, 25.2], n=34)
    K.grass([-60, 60, 16.8, 62], density=2.2, h=0.5); K.grass([-40, 40, -64, -36], density=1.2, h=0.5)
    K.dust([0, 6, 4], [20, 5, 10], 130); K.dust([0, 6, -27], [12, 4, 6], 70); finish(K)


def hospital():
    K = Kit('soup_hospital', ground=(400, 400), ground_color=(110, 150, 70), seed=5); B, L, wall_x, wall_z, sign, pic, pendant, tiles, win = kit(K)
    X, Z0, Z1, H = 10.0, -9.0, 8.0, 10.6; SKY, W = (196, 222, 232), (246, 248, 246)
    tiles(-X, X, Z0, Z1, 2.0, ((226, 232, 230), (212, 222, 222)))
    door, wn = (-5.6, -1.6, 0.0, 8.0), (-4.6, 4.2, 3.4, 9.0)
    for x, holes in ((-X - 0.2, [door]), (X + 0.2, [wn])):
        wall_z(Z0, Z1, 0, 3.4, x, 0.4, SKY, 'SmoothPlastic', holes, name='WallLow'); wall_z(Z0, Z1, 3.4, 3.62, x, 0.5, (120, 170, 190), 'SmoothPlastic', holes, name='Rail'); wall_z(Z0, Z1, 3.62, H, x, 0.4, W, 'SmoothPlastic', holes, name='Wall')
    for z in (Z1 + 0.2, Z0 - 0.2):
        wall_x(-X, X, 0, 3.4, z, 0.4, SKY, name='WallLow'); wall_x(-X, X, 3.4, 3.62, z, 0.5, (120, 170, 190), name='Rail'); wall_x(-X, X, 3.62, H, z, 0.4, W, name='Wall')
    win(X + 0.2, 6.2, -0.2, 8.8, 5.6, 90, nx=3, ny=1)
    for s in (-1, 1):                                                                           # curtains
        for k in range(6):
            K.add('Lathe', (0.62, 7.4, 0.36), (X - 0.42 - 0.07 * (k % 2), 5.6, -0.2 + s * (5.5 - 0.42 * k)), (250, 214, 130) if k % 2 else (244, 200, 110), 'Fabric', name='Curtain', rot=(0, 90, 0), profile=[[0, -0.5], [0.5, -0.5], [0.45, 0.2], [0.38, 0.46], [0.42, 0.5], [0, 0.5]], seg=20)
    K.add('Cylinder', (12.6, 0.18, 0.18), (X - 0.44, 9.3, -0.2), (120, 90, 66), 'Wood', rot=(0, 90, 0), name='CurtainRod')
    B((2 * X + 1, 0.4, Z1 - Z0 + 1), (0, H + 0.2, -0.5), (246, 246, 240), name='Ceiling'); B((5.0, 0.16, 1.4), (0, H - 0.02, -2.6), (255, 250, 236), 'Neon', name='CeilingLight', noShadow=True, light={'color': [255, 242, 220], 'i': 9, 'r': 18})
    # the bed: raised back, rails, blanket turned down
    bx, bz = BED
    B((4.4, 0.5, 8.6), (bx, 1.7, bz - 0.1), STEEL_D, 'Metal', name='BedFrame'); B((4.3, 0.7, 5.6), (bx, 2.3, bz - 1.5), WHITE, 'Fabric', name='Mattress'); B((4.3, 0.7, 3.6), (bx, 3.44, bz + 2.6), WHITE, 'Fabric', rot=(-48, 0, 0), name='MattressBack'); K.add('Ball', (3.2, 0.9, 1.7), (bx, 4.35, bz + 3.05), (236, 242, 248), 'Fabric', rot=(-48, 0, 0), name='Pillow')
    for z, h in ((bz + 4.2, 4.4), (bz - 4.5, 2.9)):
        B((4.6, h - 0.8, 0.24), (bx, 0.8 + (h - 0.8) / 2, z), (206, 176, 136), 'Wood', name='BedBoard'); K.add('Cylinder', (4.7, 0.3, 0.3), (bx, h, z), STEEL, 'Metal', name='BedRail')
    for s in (-1, 1):
        for y in (3.1, 3.6):
            K.add('Cylinder', (4.2, 0.14, 0.14), (bx + s * 2.34, y, bz - 1.2), STEEL, 'Metal', rot=(0, 90, 0), name='SideRail')
        for z in (bz - 3.3, bz - 1.2, bz + 0.9):
            K.vcyl(bx + s * 2.34, 2.0, z, 1.7, 0.12, STEEL, 'Metal', name='SidePost')
        for z in (bz - 4.0, bz + 3.8):
            K.vcyl(bx + s * 1.9, F + 0.5, z, 1.2, 0.2, STEEL, 'Metal', name='BedLeg'); K.add('Cylinder', (0.2, 0.6, 0.6), (bx + s * 1.9, F + 0.3, z), (50, 50, 56), name='BedWheel')
    # bedside table, visitor's chair (empty), cupboard, chart, tv, poster
    B((2.0, 2.7, 1.9), (3.9, F + 1.35, 6.5), (206, 176, 136), 'Wood', name='Bedside'); B((1.8, 1.0, 0.08), (3.9, 2.1, 5.52), (190, 156, 116), 'Wood', name='Drawer'); K.add('Ball', (0.2, 0.2, 0.2), (3.9, 2.1, 5.42), STEEL, 'Metal', name='Knob')
    B((2.0, 2.7, 1.9), (-3.9, F + 1.35, 6.5), (206, 176, 136), 'Wood', name='Bedside'); L(-3.9, 2.9, 6.4, 0.7, 1.2, [[0, -0.5], [0.36, -0.5], [0.5, -0.1], [0.3, 0.3], [0.4, 0.5], [0.34, 0.5], [0.24, 0.3], [0, -0.3]], (190, 220, 236), 'Glass', name='EmptyVase', transp=0.5)
    for p, q in (((2.6, 0.4, 2.4), (6.4, 1.75, 1.0)), ((2.6, 2.8, 0.4), (6.4, 3.2, 2.1))):
        B(p, q, (110, 170, 190), 'Fabric', name='VisitorChair')
    for x in (5.3, 7.5):
        for z in (0.0, 2.0):
            K.vcyl(x, F, z, 1.4, 0.2, STEEL, 'Metal', name='ChairLeg')
    sign('QUIET\nPLEASE', -X + 0.06, 6.4, 3.0, 2.0, 2.0, 270, (250, 250, 246), (110, 170, 190), 120, res=384); sign('ROOM 5', -X + 0.06, 8.7, -3.6, 2.2, 0.8, 270, (60, 70, 90), (250, 250, 246), 150, res=384)
    B((3.0, 7.0, 2.0), (-8.3, F + 3.5, 6.8), (226, 230, 226), 'Wood', name='Wardrobe'); B((0.05, 6.4, 0.06), (-8.3, F + 3.6, 5.78), (170, 176, 176), name='WardrobeGap'); [K.add('Ball', (0.2, 0.3, 0.2), (-8.3 + s * 0.3, F + 3.4, 5.72), STEEL, 'Metal', name='Knob') for s in (-1, 1)]
    # door, corridor
    B((0.22, 7.8, 3.9), (-X - 1.9, 4.1, -5.9), (214, 184, 146), 'Wood', rot=(0, 82, 0), name='RoomDoor')
    for z in (-5.75, -1.45):
        B((0.6, 8.2, 0.3), (-X - 0.2, 4.1, z), WHITE, name='DoorFrame')
    B((0.6, 0.3, 4.6), (-X - 0.2, 8.15, -3.6), WHITE, name='DoorFrame')
    tiles(-X - 9.4, -X - 0.4, -14, 8, 2.0, ((206, 218, 218), (194, 208, 210)), name='HallTile'); wall_z(-14, 8, 0, H, -X - 9.6, 0.4, (226, 236, 236), name='HallWall'); wall_x(-X - 9.4, -X - 0.4, 0, H, -14.2, 0.4, (226, 236, 236), name='HallWall'); wall_x(-X - 9.4, -X - 0.4, 0, H, 8.2, 0.4, (226, 236, 236), name='HallWall'); B((9.6, 0.4, 22.6), (-X - 5, H + 0.2, -3), (246, 246, 240), name='HallCeiling')
    B((1.2, 0.16, 6), (-X - 5, H - 0.02, -3.4), (255, 250, 236), 'Neon', name='CeilingLight', noShadow=True, light={'color': [255, 242, 220], 'i': 8, 'r': 15}); K.add('Cylinder', (18, 0.24, 0.24), (-X - 9.2, 3.3, -3), (206, 152, 96), 'Wood', rot=(0, 90, 0), name='HandRail'); [B((0.3, 0.12, 0.12), (-X - 9.32, 3.24, -11 + 4 * k), STEEL, 'Metal', name='RailFoot') for k in range(5)]
    for x, z, s, k in ((26, -8, 1.2, 'blossom'), (30, 4, 1.3, 'green'), (24, 12, 1.1, 'green'), (40, -2, 1.5, 'green'), (38, 14, 1.4, 'green'), (36, -16, 1.4, 'green')):
        K.tree(x, z, s, k)
    K.hedge(19, 0, 34, h=1.6, d=1.6, along='z'); K.grass([10.8, 60, -36, 36], density=2.0, h=0.5); K.dust([2, 5, 0], [7, 4, 7], 80); finish(K)


def small_kitchen(K, kt, ox, wall, low, floor, cab, warm, night):
    """a little family kitchen 16 x 14 round (ox, 0): cupboards and stove along the back (+Z), a table in the middle"""
    B, L, wall_x, wall_z, sign, pic, pendant, tiles, win = kt; X, Z, H = 8.0, 7.0, 10.4
    tiles(ox - X, ox + X, -Z, Z, 1.6, floor); wn = (ox - 3.4, ox + 3.0, 4.6, 8.8)
    for z, holes in ((Z + 0.2, [wn]), (-Z - 0.2, [])):
        wall_x(ox - X, ox + X, 0, 3.4, z, 0.4, low, 'SmoothPlastic', holes, name='WallLow'); wall_x(ox - X, ox + X, 3.4, H, z, 0.4, wall, 'SmoothPlastic', holes, name='Wall')
    dr = (-3.6, 0.2, 0.0, 7.8)
    for s in (-1, 1):
        wall_z(-Z, Z, 0, 3.4, ox + s * (X + 0.2), 0.4, low, 'SmoothPlastic', [dr] if s < 0 else (), name='WallLow'); wall_z(-Z, Z, 3.4, H, ox + s * (X + 0.2), 0.4, wall, 'SmoothPlastic', [dr] if s < 0 else (), name='Wall')
    B((0.24, 7.6, 3.7), (ox - X - 0.2, 4.0, -1.7), (150, 100, 66), 'Wood', name='Door'); K.add('Ball', (0.32, 0.32, 0.32), (ox - X + 0.05, 3.8, -0.3), (206, 164, 82), 'Metal', name='Knob')
    B((2 * X + 1, 0.4, 2 * Z + 1), (ox, H + 0.2, 0), (244, 238, 224), name='Ceiling'); win(ox - 0.2, 6.7, Z + 0.2, 6.4, 4.2, 0, nx=2, ny=2)
    # base cupboards with a worktop, stove, fridge
    for x0, x1 in ((-7.9, -4.9), (-1.9, 4.6)):
        w = x1 - x0; B((w, 2.8, 2.2), (ox + (x0 + x1) / 2, F + 1.4, Z - 1.1), cab, name='Cupboard'); B((w + 0.1, 0.2, 2.4), (ox + (x0 + x1) / 2, 3.1, Z - 1.16), (206, 152, 96), 'Wood', name='Worktop'); n = max(1, round(w / 1.7))
        for k in range(n):
            B((w / n - 0.16, 2.2, 0.08), (ox + x0 + (k + 0.5) * w / n, 1.6, Z - 2.23), [min(255, v * 1.08) for v in cab], name='CupboardDoor'); K.add('Ball', (0.18, 0.18, 0.18), (ox + x0 + (k + 0.82) * w / n, 2.2, Z - 2.32), (206, 164, 82), 'Metal', name='Knob')
    B((2.9, 3.0, 2.3), (ox - 3.4, F + 1.5, Z - 1.15), (240, 240, 236), 'Metal', name='Stove'); B((2.1, 1.3, 0.06), (ox - 3.4, 1.6, Z - 2.33), (40, 36, 40), name='OvenGlass'); K.add('Cylinder', (2.2, 0.14, 0.14), (ox - 3.4, 2.5, Z - 2.46), STEEL, 'Metal', name='OvenGrip'); [B((0.12, 0.12, 0.24), (ox - 3.4 + e * 0.9, 2.5, Z - 2.38), STEEL, 'Metal', name='GripFoot') for e in (-1, 1)]
    for x in (-4.1, -2.7):
        for z in (Z - 1.7, Z - 0.7):
            K.add('Torus', (0.9, 0.9, 0.8), (ox + x, 3.24, z), (30, 28, 32), 'Metal', rot=(90, 0, 0), tube=0.08, name='Burner')
    B((2.9, 7.2, 2.4), (ox + 6.3, F + 3.6, Z - 1.2), warm, name='Fridge'); B((2.8, 0.06, 0.1), (ox + 6.3, 5.2, Z - 2.42), [v * 0.7 for v in warm], name='FridgeGap'); [K.vcyl(ox + 5.3, y, Z - 2.55, h, 0.14, STEEL, 'Metal', name='FridgeGrip') for y, h in ((3.4, 1.5), (5.5, 1.0))]
    for x0, x1 in ((-7.9, -4.0), (3.6, 4.9)):
        B((x1 - x0, 2.6, 1.2), (ox + (x0 + x1) / 2, 7.9, Z - 0.6), cab, name='WallCupboard')
        for k in range(max(1, round((x1 - x0) / 1.9))):
            n = max(1, round((x1 - x0) / 1.9)); B(((x1 - x0) / n - 0.14, 2.3, 0.08), (ox + x0 + (k + 0.5) * (x1 - x0) / n, 7.9, Z - 1.23), [min(255, v * 1.08) for v in cab], name='CupboardDoor')
    # table and two chairs
    K.vcyl(ox, 3.0, 0.4, 0.2, 5.0, (206, 152, 96), 'Wood', name='TableTop'); L(ox, F, 0.4, 2.4, 2.8, [[0, -0.5], [0.5, -0.5], [0.4, -0.4], [0.12, -0.3], [0.12, 0.3], [0.3, 0.5], [0, 0.5]], (170, 118, 76), 'Wood', name='TableFoot')
    for s in (-1, 1):
        x = ox + s * 3.4; B((2.0, 0.24, 2.0), (x, SEAT - 0.12, 0.4), cab, name='ChairSeat'); [K.vcyl(x + a * 0.8, F, 0.4 + b * 0.8, SEAT - 0.4, 0.2, (170, 118, 76), 'Wood', name='ChairLeg') for a in (-1, 1) for b in (-1, 1)]
        for b in (-1, 1):
            K.vcyl(x + s * 0.86, SEAT, 0.4 + b * 0.8, 2.6, 0.2, (170, 118, 76), 'Wood', name='ChairPost')
        for y in (2.7, 3.7):
            B((0.16, 0.5, 1.8), (x + s * 0.86, y, 0.4), cab, name='ChairBack')
    pendant(ox, 7.0, 0.4, c=(255, 214, 150), i=11 if night else 7, r=15, shade=warm, top=H)
    return B, L, sign, pic


def home():
    K = Kit('soup_home', ground=(700, 500), ground_color=(100, 140, 66), seed=8); kt = kit(K); B, L, wall_x, wall_z, sign, pic, pendant, tiles, win = kt
    small_kitchen(K, kt, 0.0, (150, 178, 196), (110, 140, 164), ((226, 222, 210), (176, 190, 200)), (92, 124, 156), (226, 92, 72), True)
    for (x, y, c, r) in ((5.9, 6.4, (255, 250, 236), 4), (6.8, 6.6, (250, 226, 140), -6), (6.3, 4.4, (200, 226, 240), 3)):                      # notes on the fridge: Mom's, mostly
        B((0.7, 0.8, 0.03), (x, y, 4.55), c, rot=(0, 0, r), name='FridgeNote'); K.add('Ball', (0.13, 0.13, 0.1), (x, y + 0.34, 4.52), (206, 60, 60), name='Magnet')
    sign('LOVE YOU.\nBACK AT 7.\n- MOM', 5.9, 6.4, 4.52, 0.66, 0.72, 0, (60, 60, 90), (255, 250, 236), 92, d=0.012, res=256)
    L(1.6, 3.2, 5.9, 0.7, 0.8, [[0, -0.5], [0.4, -0.5], [0.5, 0.5], [0.44, 0.5], [0.36, -0.4], [0, -0.4]], (240, 180, 80), name='Mug'); L(-3.4, 3.26, 5.6, 1.3, 0.9, [[0, -0.5], [0.46, -0.5], [0.5, 0.5], [0.46, 0.5], [0.42, -0.4], [0, -0.4]], (206, 70, 60), 'Metal', name='LittlePot')
    small_kitchen(K, kt, 60.0, (255, 236, 180), (246, 180, 150), ((250, 244, 230), (244, 200, 170)), (240, 150, 130), (130, 200, 190), False)
    for x in (56.6, 63.0):                                                                    # Grandma's: curtains with frills, geraniums, plates, a cuckoo clock
        for k in range(4):
            K.add('Lathe', (0.5, 4.6, 0.3), (x + (0.36 * k if x < 60 else -0.36 * k), 6.7, 6.6 - 0.06 * (k % 2)), (250, 250, 246) if k % 2 else (244, 160, 170), 'Fabric', name='Curtain', profile=[[0, -0.5], [0.5, -0.5], [0.42, 0.3], [0.36, 0.5], [0, 0.5]], seg=18)
    for x in (58.6, 60.0, 61.4):
        L(x, 4.6, 6.5, 0.8, 0.7, [[0, -0.5], [0.36, -0.5], [0.5, 0.5], [0, 0.4]], (206, 110, 74), name='FlowerPot'); [K.add('Ball', (0.3, 0.26, 0.3) if q > 5 else (0.4, 0.2, 0.34), (x + (0.2 if q > 5 else 0.3) * cos(q * 2.4), 5.42 + (0.34 + 0.07 * (q % 3) if q > 5 else 0.04 * (q % 3)), 6.4 + (0.18 if q > 5 else 0.26) * sin(q * 2.4)), ((226, 60, 70), (240, 100, 110), (250, 150, 160))[q % 3] if q > 5 else (90, 160, 80), name='Geranium') for q in range(13)]
    B((1.5, 1.8, 0.6), (65.6, 7.6, -6.7), (150, 96, 58), 'Wood', name='Cuckoo'); [B((1.3, 0.16, 0.8), (65.6 + s * 0.45, 8.7, -6.7), (120, 74, 46), 'Wood', rot=(0, 0, -s * 35), name='CuckooRoof') for s in (-1, 1)]; K.add('Cylinder', (0.08, 0.9, 0.9), (65.6, 7.6, -6.36), WHITE, rot=(0, 90, 0), name='CuckooFace')
    K.vcyl(60, 3.2, 0.4, 0.03, 3.4, (250, 250, 246), 'Fabric', name='Doily'); sign('BAKED WITH\nGIGGLES', 54.6, 6.4, -6.94, 3.4, 2.0, 180, (206, 80, 110), (255, 246, 230), 100, frame=(150, 96, 58))
    # the parking garage
    G0, G1 = 120.0, 176.0
    B((G1 - G0, 0.2, 40), ((G0 + G1) / 2, 0.1, 0), (120, 122, 126), 'Concrete', name='GarageFloor'); B((G1 - G0, 0.6, 40), ((G0 + G1) / 2, 9.4, 0), (142, 144, 146), 'Concrete', name='GarageCeiling')
    for z in (-20.2, 20.2):
        wall_x(G0, G1, 0, 9.2, z, 0.4, (150, 152, 152), 'Concrete', name='GarageWall'); wall_x(G0, G1, 2.2, 3.4, z - math.copysign(0.22, z), 0.05, (240, 190, 50), name='GarageStripe')
    for x in (G0 - 0.2, G1 + 0.2):
        wall_z(-20, 20, 0, 9.2, x, 0.4, (150, 152, 152), 'Concrete', name='GarageWall')
    for i in range(5):
        x = G0 + 6 + i * 11
        for z in (-8.5, 8.5):
            B((1.6, 9.0, 1.6), (x, 4.6, z), (164, 166, 166), 'Concrete', name='GaragePillar'); B((1.66, 1.2, 1.66), (x, 1.6, z), (240, 190, 50), name='PillarPaint'); B((1.66, 0.4, 1.66), (x, 1.6, z), (40, 40, 44), name='PillarPaint')
            sign('P3', x, 5.6, z - 0.82, 1.3, 1.3, 0, (250, 250, 246), (60, 100, 170), 220, d=0.03, res=256)
        for z in (-14.5, 14.5):
            B((0.2, 0.02, 9.0), (x + 5.5, 0.215, z), (240, 240, 236), name='BayLine', noShadow=True); B((0.2, 0.02, 9.0), (x, 0.215, z), (240, 240, 236), name='BayLine', noShadow=True)
            B((2.4, 0.4, 0.5), (x + 2.7, 0.4, z + math.copysign(3.6, z)), (170, 172, 172), 'Concrete', name='WheelStop')
        B((0.5, 0.12, 5.0), (x + 5.5, 9.0, 0), (226, 246, 236), 'Neon', name='TubeLight', noShadow=True, light={'color': [206, 236, 222], 'i': 16, 'r': 20})
        K.add('Cylinder', (12, 0.5, 0.5), (x + 5.5, 8.6, -5.2), (150, 60, 50), 'Metal', name='GaragePipe')
    K.emit('dust', [148, 5, 0], box=[20, 3, 10], n=60)
    # outside the windows
    for x, z, s, k in ((-5, 24, 1.2, 'green'), (7, 27, 1.3, 'green'), (54, 24, 1.1, 'blossom'), (66, 26, 1.2, 'green'), (60, 36, 1.4, 'green')):
        K.tree(x, z, s, k)
    K.hedge(60, 15, 24, h=1.8, d=1.6); K.flowers([50, 70, 11, 13.6], n=26); K.grass([-24, 24, 7.6, 46], density=1.8, h=0.5); K.grass([40, 84, 7.6, 46], density=1.8, h=0.5)
    K.dust([0, 5, 0], [6, 3, 5], 50); K.dust([60, 5, 0], [6, 3, 5], 60); finish(K)


def town():
    K = Kit('soup_town', ground=(700, 600), ground_color=(110, 150, 70), seed=11); B, L, wall_x, wall_z, sign, pic, pendant, tiles, win = kit(K)
    import sets as s15
    B((200, 0.12, 13), (0, 0.02, -2), (84, 84, 90), 'Asphalt', name='Road', flat=True)
    for i in range(22):
        B((2.6, 0.03, 0.3), (-90 + i * 8.4, 0.095, -2), (230, 220, 190), name='LaneDash', noShadow=True)
    for i in range(40):
        for j, z in enumerate((6.9, 11.2)):
            B((4.92, 0.4, 4.2), (-97.5 + i * 5, 0.14 + 0.012 * ((i * 7 + j) % 3), z), [v * (0.95 + 0.03 * ((i * 5 + j) % 4)) for v in (206, 190, 168)], 'Concrete', name='Sidewalk', flat=True)
        B((4.92, 0.4, 4.2), (-97.5 + i * 5, 0.14 + 0.012 * ((i * 7) % 3), -11.0), (196, 184, 166), 'Concrete', name='Sidewalk', flat=True)
    for z in (4.7, -8.7):
        B((200, 0.5, 0.4), (0, 0.2, z), (176, 170, 162), 'Concrete', name='Curb', flat=True)
    s15.shop(K, 0, "TONY'S PIZZA", (176, 96, 74), (206, 50, 46), 1); s15.shop(K, -22.4, 'BOOKS', (196, 160, 120), (70, 110, 150), 2); s15.shop(K, 22.4, 'FLOWERS', (190, 130, 110), (90, 150, 96), 3)
    for x in (-44.8, 44.8):
        s15.shop(K, x, 'BAKERY' if x < 0 else 'TOYS', (170, 120, 96), (230, 170, 60), 5)
    B((3.4, 3.4, 0.4), (0, 14.9, 13.2), (250, 214, 100), rot=(0, 0, 45), name='PizzaSign') if False else None
    for x, z in TERRACE:                                                                      # round tables with checked cloths, stools, parasols
        K.vcyl(x, 0.34, z, 2.7, 0.3, STEEL_D, 'Metal', name='TerraceLeg'); K.vcyl(x, 3.02, z, 0.16, 3.4, (250, 246, 236), name='TerraceTop'); K.vcyl(x, 3.18, z, 0.03, 3.46, (214, 60, 52), 'Fabric', name='TableCloth')
        for i in range(4):
            for j in range(4):
                if (i + j) % 2:
                    B((0.72, 0.02, 0.72), (x - 1.1 + 0.73 * i, 3.222, z - 1.1 + 0.73 * j), (252, 248, 240), 'Fabric', name='Check', noShadow=True)
        for s in (-1, 1):
            K.vcyl(x + s * 2.7, 0.34, z, 1.4, 0.24, STEEL_D, 'Metal', name='StoolLeg'); K.vcyl(x + s * 2.7, 1.6, z, 0.2, 1.7, (206, 50, 46), 'Fabric', name='StoolSeat')
    for x, z in ((-14, 6.4), (14, 6.4), (-34, 6.4), (34, 6.4), (-24, -10.6), (4, -10.6), (30, -10.6)):
        K.lamp(x, z, y=0.3, i=14, r=22)
    for x, z, s, k in ((-20, -20, 1.2, 'blossom'), (-6, -24, 1.3, 'green'), (10, -21, 1.2, 'blossom'), (25, -24, 1.3, 'green'), (-36, -22, 1.3, 'green'), (40, -21, 1.2, 'blossom'), (-52, -20, 1.3, 'green'), (55, -22, 1.3, 'green'), (0, -42, 1.6, 'green'), (-18, -40, 1.5, 'green'), (20, -42, 1.5, 'green')):
        K.tree(x, z, s, k)
    K.hedge(-16, -14.6, 26, h=1.6, d=1.4); K.hedge(18, -14.6, 26, h=1.6, d=1.4); K.fountain(0, -30); K.flowers([-26, 26, -18, -16], n=30); K.hedge(98, 0, 50, h=9, d=5, along='z'); K.hedge(-98, 0, 50, h=9, d=5, along='z')
    K.grass([-90, 90, -70, -13.3], density=2.0, h=0.5); finish(K)


ALL = {'school': school, 'hospital': hospital, 'home': home, 'town': town}
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL:
        ALL[n]()
