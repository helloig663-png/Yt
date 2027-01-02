"""Story 18 maps -> shared/maps/*.json.   usage (repo root): python3 stories/18_kind_flowers/sets18.py [street] [inside]     (actors: h 0 = feet at y 0.2)
  kind_street  the street runs along X, road z -6 .. 6, sidewalks z +-9.6. North houses (front z -21, looking to +Z) at x -48, -16 (REN, door prop door_ren18 at DOOR_R, his doorstep STEP_R), 16, 48; south x -48, -16, 48 (front z 21), BELL'S BAKERY at x 16 (front z 13.6).
               MR MOSS'S HOUSE closes the street at its east end: front x 80, looking to -X (door prop door_moss at DOOR_M, yaw 90), crooked fence x 66, his tall bare grass between them. Nothing blooms anywhere until somebody is kind: no wild flowers in this map
  kind_in      REN'S ROOM x 0: bed along the -X wall, window in the +Z wall; THE CLASSROOM x 60: chart prop on the +Z wall at CHART, desks DESKS, windows in the -X wall; MR MOSS'S ROOM x 130: door opening in the -Z wall at x 124.1 .. 127.9 (prop at DOOR_MI), the map on the +X wall at MAP18, shelves full of
               flowers in jam jars on the +Z wall, his cot, a workbench with bicycle wheels, an iron stove"""
import math, os, random, sys
import numpy as np
from scipy.spatial.transform import Rotation as Ro
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE] + [os.path.join(HERE, '..', n) for n in ('16_feelings_soup', '15_missing_posters')] + [os.path.join(HERE, '..', '..', 'tools')]
import sets as s15  # noqa: E402
import sets16 as s16  # noqa: E402
from house import tools  # noqa: E402
from look_kit import Kit  # noqa: E402
from zfight_fix import fix_zfighting  # noqa: E402
s16.A = '/stories/18_kind_flowers/assets/'; sin, cos, rad = math.sin, math.cos, math.radians
WHITE, STEEL, GOLD, OAK, WAL, IRON, GRASS, F = (250, 250, 246), (206, 212, 222), (222, 176, 74), (176, 124, 76), (112, 72, 46), (58, 60, 66), (96, 150, 62), 0.2
DOOR_R, STEP_R = (-14.1, 0.62, -20.45), (-16.0, 0.6, -18.2)                   # Ren's front door: hinge (yaw 180), the step in front of it
DOOR_M = (79.45, 0.62, 1.9)                                                 # Mr Moss's door: hinge (yaw 90: its outside looks to -X)
DOOR_MI, MAP18, CHART = (124.1, F, -8.1), (138.9, 5.7, 1.2), (60.0, 6.3, 9.7)
DESKS = [(54.0, -3.6), (60.0, -3.6), (66.0, -3.6), (54.0, 1.4), (60.0, 1.4), (66.0, 1.4)]


def turn(parts, deg, cx, cz):
    """parts built round (0, 0), turned round the Y axis and moved"""
    a = rad(deg); Q = Ro.from_euler('Y', deg, degrees=True)
    for p in parts:
        x, y, z = p['pos']; p['pos'] = [round(x * cos(a) + z * sin(a) + cx, 3), y, round(-x * sin(a) + z * cos(a) + cz, 3)]
        e = (Q * Ro.from_euler('XYZ', p.get('rot') or [0, 0, 0], degrees=True)).as_euler('XYZ', degrees=True); p['rot'] = [round(float(v), 3) for v in e]


def house(K, cx, cz, deg, wall, roof, door, seed, kind=None):
    """a cottage of story 15 in spring, its front 21 studs from the middle of the street. kind 'open': the door is a story prop; 'moss': neglected"""
    i0 = len(K.parts); s15.cottage(K, 0, wall, roof, door, seed); B = lambda s, p, c, m='SmoothPlastic', **k: K.add('Block', s, p, c, m, **k); Z1, T = -31.0, 13.6; R = random.Random(seed)
    if kind: K.parts[i0:] = [p for p in K.parts[i0:] if p['name'] not in ('CottageDoor', 'Knob')]; B((4.2, 7.9, 0.2), (0, 4.55, Z1 + 0.12), (46, 36, 32), name='DoorWay'); [B((0.42, 8.2, 0.5), (s * 2.12, 4.6, Z1 + 0.3), (150, 146, 132) if kind == 'moss' else WHITE, name='DoorFrame') for s in (-1, 1)]; B((4.7, 0.42, 0.5), (0, 8.66, Z1 + 0.3), (150, 146, 132) if kind == 'moss' else WHITE, name='DoorFrame')
    for wx in (-6.4, 6.4):
        if kind == 'moss' and wx > 0: [B((5.2, 0.7, 0.16), (wx, 4.9 + 1.05 * k, Z1 + 0.66), (122, 92, 66), 'Wood', rot=(0, 0, (-7, 5, -3)[k]), name='Board') for k in range(3)]; continue       # one window nailed shut
        for s in (-1, 1): B((0.9, 4.3, 0.06), (wx + s * 1.55, 6.0, Z1 + 0.25), [(214, 96, 84), (236, 200, 120), (120, 160, 190), (230, 190, 200)][seed % 4] if kind != 'moss' else (70, 72, 66), 'Fabric', name='Curtain')
    K.add('Block', (2.2, 5.6, 2.2), (6.4, T + 9.2, -44.6), (150, 90, 72), 'Brick', rot=(0, 0, 5 if kind == 'moss' else 0), name='Chimney'); K.add('Block', (2.6, 0.4, 2.6), (6.4 - (0.25 if kind == 'moss' else 0), T + 12.1, -44.6), (130, 76, 62), 'Brick', rot=(0, 0, 5 if kind == 'moss' else 0), name='ChimneyTop')
    B((4.0, 0.16, 9.6), (0, 0.11, Z1 + 7.6), (206, 198, 184), 'Cobblestone', name='Path', flat=True); B((3.2, 0.09, 1.7), (0, 0.645, Z1 + 1.9), [(150, 108, 66), (120, 84, 60)][kind == 'moss'], 'Fabric', name='DoorMat', flat=True)
    for p in K.parts[i0:]: p['pos'] = [p['pos'][0], p['pos'][1], p['pos'][2]]
    turn(K.parts[i0:], deg, 0, 0); a = rad(deg)
    for p in K.parts[i0:]: p['pos'][0] = round(p['pos'][0] + cx, 3); p['pos'][2] = round(p['pos'][2] + cz, 3)


def fence(K, P0, P1, c=(244, 240, 232), broken=False, h=2.6, seed=1):
    (x0, z0), (x1, z1) = P0, P1; L = math.hypot(x1 - x0, z1 - z0); n = max(2, int(L / 0.78)); yaw = -math.degrees(math.atan2(z1 - z0, x1 - x0)); R = random.Random(seed); ux, uz = (x1 - x0) / L, (z1 - z0) / L
    for i in range(n):
        if broken and R.random() < 0.13: continue
        q = (i + 0.5) / n; x, z = x0 + (x1 - x0) * q, z0 + (z1 - z0) * q; lean = R.uniform(-9, 9) if broken else 0; hh = h * (R.uniform(0.8, 1.06) if broken else 1); K.add('Block', (0.46, hh, 0.14), (x, hh / 2, z), [v * R.uniform(0.92, 1.0) for v in c], 'Wood' if broken else 'SmoothPlastic', rot=(0, yaw, lean), name='Picket'); K.add('Block', (0.32, 0.32, 0.13), (x - hh / 2 * sin(rad(lean)) * ux, hh, z - hh / 2 * sin(rad(lean)) * uz), c, 'Wood' if broken else 'SmoothPlastic', rot=(0, yaw, 45 + lean), name='PicketTip')
    for y in (0.34, 0.76): K.add('Block', (L, 0.24, 0.13), ((x0 + x1) / 2 + uz * 0.14, h * y, (z0 + z1) / 2 - ux * 0.14), [v * 0.93 for v in c], 'Wood' if broken else 'SmoothPlastic', rot=(0, yaw, 0), name='FenceRail')


def bush(K, x, z, s=1.0, seed=1, c=((86, 140, 66), (104, 160, 74), (72, 124, 60), (122, 172, 84))):
    """a round leafy bush: three lumps, hundreds of instanced leaves, a dark core"""
    R = random.Random(seed); L = [[x, 1.0 * s, z, 1.35 * s, 1.15 * s, 1.15 * s]] + [[round(x + 1.05 * s * sx + R.uniform(-0.2, 0.2), 2), round(0.75 * s, 2), round(z + R.uniform(-0.25, 0.25), 2), round(0.95 * s, 2), round(0.85 * s, 2), round(0.9 * s, 2)] for sx in (-1, 1)]
    for l in L: K.add('Ball', (1.7 * l[3], 1.7 * l[4], 1.7 * l[5]), l[:3], (40, 74, 40), 'Grass', name='BushCore')
    K.foliage.append({'kind': 'crown', 'look': 'leaf', 'lumps': L, 'n': int(190 * s), 'size': 0.62, 'colors': [list(q) for q in c], 'seed': seed, 'floor': 0.1})


def finish(K, **kw): print('flush faces pushed apart:', fix_zfighting(K.parts, verbose=False)); K.save(displace=0.12, **kw)


def street():
    K = Kit('kind_street', ground=(900, 900), ground_color=GRASS, seed=18); B, L, wall_x, wall_z, siding, picture = tools(K)
    B((196, 0.12, 12.4), (-32, 0.06, 0), (92, 96, 104), 'Asphalt' if False else 'Concrete', name='Road', flat=True); K.vcyl(64.4, 0.0, 0, 0.119, 12.4, (92, 96, 104), 'Concrete', name='RoadEnd', flat=True)
    for i in range(24): B((3.0, 0.03, 0.3), (-126 + i * 8, 0.13, 0), (244, 240, 226), name='RoadLine', flat=True, noShadow=True)
    for i in range(7): B((1.0, 0.03, 10.6), (-3.0 + i * 1.7 + 0.0, 0.132, 0), (250, 248, 240), name='Zebra', flat=True, noShadow=True)
    for s in (-1, 1):
        B((188, 0.34, 0.5), (-32, 0.13, s * 6.45), (196, 192, 184), 'Concrete', name='Kerb', flat=True)
        for i in range(47): B((3.94, 0.3, 5.3), (-124 + i * 4, 0.05 + 0.006 * (i % 3), s * 9.5), [v * (0.95 + 0.025 * (i % 3)) for v in (206, 200, 190)], 'Concrete', name='Sidewalk', flat=True)
    N = [(-48, (244, 214, 170), (150, 84, 66), (92, 140, 110), 3), (-16, (176, 206, 226), (104, 72, 66), (60, 120, 190), 5), (16, (250, 232, 180), (96, 104, 120), (206, 110, 90), 6), (48, (226, 190, 200), (110, 84, 78), (130, 100, 160), 9)]; S_ = [(-48, (206, 224, 190), (120, 84, 70), (220, 150, 70), 11), (-16, (246, 220, 200), (90, 96, 116), (70, 130, 130), 12), (48, (214, 206, 230), (140, 90, 74), (200, 90, 100), 14)]
    for x, w, r, d, k in N: house(K, x, 10.0, 0, w, r, d, k, 'open' if x == -16 else None)
    for x, w, r, d, k in S_: house(K, x, -10.0, 180, w, r, d, k)
    for x in (-88, -122): house(K, x, 10.0, 0, N[(x // 34) % 4][1], N[x % 4][2], N[1][3], abs(x)); house(K, x, -10.0, 180, S_[x % 3][1], S_[(x + 1) % 3][2], S_[2][3], abs(x) + 1)
    s15.shop(K, 16, "BELL'S BAKERY", (244, 206, 196), (226, 96, 130), 1)                                                       # the bakery: bread and cakes in the window
    K.parts[:] = [p for p in K.parts if not (p['name'] == 'ShopHours')]
    for q in [q for q in K.parts if q['name'] == 'DisplayBulb']: K.vcyl(q['pos'][0], q['pos'][1], q['pos'][2], 0.95, 0.06, (50, 48, 54), name='BulbCord')
    for k in range(5): x = 16 - 8.0 + 1.55 * k; L(x, 2.5, 15.1, 1.2, 0.14, [[0, -0.5], [0.5, -0.5], [0.44, 0.5], [0, 0.5]], WHITE, name='CakeStand'); (K.add('Ball', (1.1, 0.62, 0.7), (x, 2.95, 15.1), (206, 130, 64), 'Wood', name='Loaf') if k % 2 else [L(x, 2.64, 15.1, 1.0, 0.5, [[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], [(250, 200, 214), (240, 226, 190), (200, 226, 236)][k // 2], name='Cake'), K.add('Ball', (0.24, 0.24, 0.24), (x, 3.26, 15.1), (214, 30, 46), name='Cherry')])
    # ---- MR MOSS'S HOUSE at the end of the street
    house(K, 49.0, 0, -90, (118, 124, 110), (62, 64, 62), (70, 76, 66), 21, 'moss'); K.ivy(79.2, 0.3, -7.6, 90, 6.0, 8.6, seed=4); K.ivy(79.2, 0.3, 9.2, 90, 3.6, 11.0, seed=5)
    for a, b in (((66, -19), (66, -2.6)), ((66, 2.6), (66, 19)), ((66, -19), (92, -19)), ((66, 19), (92, 19))): fence(K, a, b, (124, 104, 84), True, 3.0, int(a[1]) + 40)
    for z in (-2.9, 2.9): K.add('Block', (0.5, 4.2, 0.5), (66, 2.1, z), (104, 86, 70), 'Wood', rot=(3 * (1 if z > 0 else -1), 0, 2), name='GatePost'); K.add('Ball', (0.7, 0.7, 0.7), (66, 4.4, z), (104, 86, 70), 'Wood', name='GateKnob')
    K.tree(73, -13.5, 0.95, 'dead'); K.tree(71.5, 14.5, 0.8, 'dead'); K.vcyl(77.6, 0.2, -4.6, 7.0, 0.26, IRON, 'Metal', name='LanternPost'); K.add('Block', (0.2, 0.2, 1.1), (77.6, 7.0, -4.1), IRON, 'Metal', name='LanternArm')
    for s in (-1, 1): [K.add('Ball', (1.3, 1.5, 1.3), (80.6 + 2.6 * k, 0.5, s * 15.4), (104, 84, 62), 'Slate', name='Woodpile') for k in range(3)]
    # ---- the gardens: hedges, fences, trees, mail boxes, lamps, a bench, a bus stop
    for x in (-64, -32, 0, 32): K.hedge(x, -15.6, 9.6, h=2.2, d=1.5) if x != 0 else None; (K.hedge(x, 16.6, 8.6, h=2.2, d=1.5) if x in (-64, -32) else None)
    for a, b, s in ((-59, -51.4, -1), (-44.6, -37, -1), (5.4, 13, -1), (19, 27, -1), (-59, -51.4, 1), (-44.6, -37, 1), (37.4, 45, 1), (51, 58.6, 1)): fence(K, (a, s * 13.2), (b, s * 13.2))
    for x, z, s, k in ((-32, -24, 1.2, 'green'), (0, -25, 1.25, 'green'), (32, -23, 1.15, 'green'), (62, -24, 1.0, 'green'), (-64, -23, 1.25, 'green'), (-32, 25, 1.2, 'green'), (-64, 26, 1.3, 'green'), (33, 26, 1.1, 'green'), (62, 26, 1.0, 'green'), (0, 30, 1.3, 'green'), (-98, -4 + 24, 1.3, 'green'), (-104, -24, 1.3, 'green')): K.tree(x, z, s, k)
    LIME, DEEP = ((130, 176, 78), (150, 192, 92), (112, 160, 70)), ((58, 112, 66), (72, 130, 76), (48, 96, 58))
    for s_, XS in ((-1, (-122, -88, -48, -16, 16, 48)), (1, (-122, -88, -48, -16, 48))):                                       # bushes under the windows, two by the gate, ivy on a few walls
        for n, x in enumerate(XS):
            for k, dx in enumerate((-9.4, -6.2, 6.0, 9.2)): bush(K, x + dx, s_ * 19.3, 0.92 + 0.12 * ((n + k) % 3), 100 * n + k + (50 if s_ > 0 else 0), (LIME if (n + k) % 3 == 1 else DEEP if (n + k) % 3 == 2 else ((86, 140, 66), (104, 160, 74), (72, 124, 60))))
            for dx in (-3.3, 3.3): bush(K, x + dx, s_ * 14.9, 0.62, 900 + 10 * n + int(dx) + (5 if s_ > 0 else 0))
            if n % 2: K.ivy(x - 10.2 * s_ * -1, 0.3, s_ * 20.72, 0 if s_ > 0 else 180, 1.9, 9.0, seed=n + 30)
    K.ferns([(x, z, 0.8) for x in (-34.6, -29.2, -2.6, 2.4, 29.6, 34.8) for z in (-21.4, -20.2, 20.6)])
    for i in range(14): K.tree(-120 + i * 17, -66 if i % 2 else 64, 1.7 + 0.2 * (i % 3)); (K.pine if i % 3 else K.tree)(-110 + i * 17, 84 if i % 2 else -88, 2.0)
    for k in range(7): (K.pine if k % 2 else K.tree)(112 + 5 * (k % 3), -48 + 16 * k, 1.8); K.tree(-146 - 6 * (k % 2), -48 + 16 * k, 1.8)
    for s in (-1, 1):
        for x in (-80, -56, -24, 8, 40): K.lamp(x + ({8: -5.0, 40: -11.6}.get(x, 4) if s > 0 else 0), s * 7.6, y=0.2, i=17, r=26)
        for x, c in ((-43, (206, 70, 60)), (-11, (60, 120, 190)), (21, (230, 170, 60)), (53, (130, 100, 160))):
            if s > 0 and x == 21: continue
            K.vcyl(x, 0.2, s * 12.6, 3.0, 0.34, WAL, 'Wood', name='MailPost'); B((1.0, 1.0, 1.8), (x, 3.6, s * 12.6), c, name='Mailbox'); K.add('Cylinder', (1.8, 1.0, 1.0), (x, 4.1, s * 12.6), c, rot=(0, 90, 0), name='MailboxTop'); B((0.08, 0.9, 0.3), (x + 0.56, 4.3, s * 12.6), (220, 50, 50), name='MailFlag')
    for x, z in ((-30.0, 11.2), (27.8, 11.0)):                                    # benches
        B((5.0, 0.2, 1.3), (x, 1.9, z), OAK, 'Wood', name='BenchSeat'); [B((5.0, 0.46, 0.14), (x, 2.7 + 0.62 * k, z + 0.72 + 0.06 * k), OAK, 'Wood', rot=(8, 0, 0), name='BenchBack') for k in range(2)]; [B((0.2, 1.7, 1.2), (x + s * 2.1, 1.05, z), IRON, 'Metal', name='BenchLeg') for s in (-1, 1)]; [B((0.18, 1.7, 0.16), (x + s * 2.1, 2.7, z + 0.86), IRON, 'Metal', name='BenchPost') for s in (-1, 1)]
    K.vcyl(-4.6, 0.2, -11.4, 1.4, 0.9, (214, 50, 44), 'Metal', name='Hydrant'); K.add('Ball', (0.9, 0.7, 0.9), (-4.6, 1.64, -11.4), (214, 50, 44), 'Metal', name='HydrantCap'); K.add('Cylinder', (1.3, 0.36, 0.36), (-4.6, 1.1, -11.4), (190, 40, 38), 'Metal', name='HydrantArm')
    K.particles.append({'type': 'dust', 'at': [-10, 6, 0], 'far': 400, 'field': [34, 16, 34], 'n': 90, 'vel': [0.35, 0.08, 0.1], 'size': [0.05, 0.05], 'cols': [[1, 0.98, 0.9], [1, 0.95, 0.8]], 'op': 0.55})      # pollen in the sun
    K.grass([66.4, 96, -18.6, 18.6], density=3.0, h=0.95, wild=0.0, color=(92, 132, 62)); K.grass([-132, 66, 11.9, 24], density=3.1, h=0.55, wild=0.0); K.grass([-132, 66, -24, -11.9], density=3.1, h=0.55, wild=0.0); K.grass([-132, 66, 24, 60], density=1.3, h=0.55, wild=0.0); K.grass([-132, 66, -60, -24], density=1.3, h=0.55, wild=0.0); K.grass([66, 110, -60, -19], density=1.3, h=0.5, wild=0.0); K.grass([66, 110, 19, 60], density=1.3, h=0.5, wild=0.0)
    finish(K, wet={'amount': 0.12, 'spots': [[-22, 3.4, 2.6, 0.9], [9, -4.0, 2.2, 0.8], [38, 3.0, 2.8, 0.9], [60, -2.0, 2.0, 0.8]], 'dry': []})


def inside():
    K = Kit('kind_in', ground=(900, 600), ground_color=GRASS, seed=19); kt = s16.kit(K); B, L, wall_x, wall_z, sign, pic, pendant, tiles, win = kt; from house import lamp as tl; lp = lambda x, y, z, i=6, r=11: tl(K, B, L, x, y, z, (255, 214, 150), i=i, r=r, h=1.8); blooms = []
    # ---- REN'S ROOM: blue, a bed, a window on the night street
    ox, X, Z, H = 0.0, 7.0, 7.0, 10.4; wn = (ox - 2.4, ox + 3.6, 3.6, 8.6); W, WL = (150, 190, 222), (104, 146, 190)
    tiles(ox - X, ox + X, -Z, Z, 1.4, ((200, 160, 116), (186, 146, 104)), mat='Wood')
    for z, h in ((Z + 0.2, [wn]), (-Z - 0.2, [])): wall_x(ox - X, ox + X, 0, 3.2, z, 0.4, WL, 'SmoothPlastic', h, name='WallLow'); wall_x(ox - X, ox + X, 3.2, H, z, 0.4, W, 'SmoothPlastic', h, name='Wall')
    for s in (-1, 1): wall_z(-Z, Z, 0, 3.2, ox + s * (X + 0.2), 0.4, WL, name='WallLow'); wall_z(-Z, Z, 3.2, H, ox + s * (X + 0.2), 0.4, W, name='Wall')
    win(ox + 0.6, 6.1, Z + 0.2, 6.0, 5.0, 0, nx=2, ny=2); B((2 * X + 1, 0.4, 2 * Z + 1), (ox, H + 0.2, 0), (240, 246, 250), name='Ceiling'); [B((0.9, 6.0, 0.24), (ox + 0.6 + s * 3.7, 5.8, Z - 0.16), (236, 196, 80), 'Fabric', name='Curtain') for s in (-1, 1)]; K.add('Cylinder', (9.2, 0.16, 0.16), (ox + 0.6, 9.0, Z - 0.16), OAK, 'Wood', name='CurtainRod')
    bx = ox - 4.4; B((4.0, 0.6, 8.0), (bx, 1.0, -2.6), OAK, 'Wood', name='BedFrame'); B((3.8, 0.8, 7.7), (bx, 1.6, -2.6), WHITE, 'Fabric', name='Mattress'); K.add('Ball', (3.0, 0.9, 1.7), (bx, 2.3, -5.4), WHITE, 'Fabric', name='Pillow'); B((4.1, 3.6, 0.3), (bx, 2.0, -6.7), OAK, 'Wood', name='BedBoard'); B((4.1, 2.2, 0.3), (bx, 1.3, 1.5), OAK, 'Wood', name='BedBoard')
    for k in range(5): B((3.94, 0.42, 1.0), (bx, 2.06, -3.4 + 1.0 * k), [(70, 130, 200), (250, 206, 80)][k % 2], 'Fabric', name='Blanket')
    K.vcyl(ox + 1.2, F + 0.02, -0.8, 0.06, 6.4, (236, 196, 80), 'Fabric', name='Rug'); K.vcyl(ox + 1.2, F + 0.05, -0.8, 0.05, 4.8, (250, 240, 214), 'Fabric', name='RugIn'); B((2.0, 2.2, 1.8), (ox - 1.2, F + 1.1, -6.0), OAK, 'Wood', name='NightTable'); lp(ox - 1.2, 2.4, -6.0, 4, 9)
    B((4.6, 0.26, 2.2), (ox + 4.4, 3.2, -5.6), OAK, 'Wood', name='Desk'); [B((0.24, 2.9, 1.9), (ox + 4.4 + s * 2.1, 1.65, -5.6), OAK, 'Wood', name='DeskLeg') for s in (-1, 1)]; [B((0.3, 1.3 - 0.1 * (k % 3), 1.0), (ox + 3.0 + 0.34 * k, 3.98 - 0.05 * (k % 3), -5.9), c, name='Book') for k, c in enumerate(((206, 60, 60), (60, 120, 190), (250, 200, 70), (90, 170, 110), (150, 90, 170)))]
    L(ox + 6.0, 3.33, -5.5, 0.8, 1.0, [[0, -0.5], [0.46, -0.5], [0.5, 0.3], [0.4, 0.5], [0.36, 0.3], [0, -0.4]], (190, 220, 230), 'SmoothPlastic', name='Jar'); blooms.append([ox + 6.0, 3.4, -5.5, 20, 0.9, 'daisy', None]); B((2.6, 2.0, 0.1), (ox + X - 0.06, 6.4, 0.0), (250, 246, 234), rot=(0, 90, 0), name='Poster')
    K.hedge(ox, 20, 40, h=3.4, d=2.4); [K.tree(ox + x, z, s) for x, z, s in ((-12, 30, 1.3), (10, 28, 1.2), (24, 34, 1.5), (-26, 36, 1.5))]; K.lamp(ox + 6.5, 15, y=0.1, i=12, r=20)
    # ---- THE CLASSROOM
    ox, X, Z, H = 60.0, 11.0, 10.0, 11.6; W, WL = (250, 236, 200), (120, 180, 150); hol = [(-7.4, -2.4, 3.6, 9.4), (0.2, 5.2, 3.6, 9.4)]
    tiles(ox - X, ox + X, -Z, Z, 2.0, ((220, 196, 160), (206, 180, 142)), mat='Wood')
    for z in (-Z - 0.2, Z + 0.2): wall_x(ox - X, ox + X, 0, 3.0, z, 0.4, WL, name='WallLow'); wall_x(ox - X, ox + X, 3.0, 3.2, z, 0.5, WHITE, name='Rail'); wall_x(ox - X, ox + X, 3.2, H, z, 0.4, W, name='Wall')
    for s, hh in ((-1, hol), (1, [])): wall_z(-Z, Z, 0, 3.0, ox + s * (X + 0.2), 0.4, WL, name='WallLow'); wall_z(-Z, Z, 3.0, 3.2, ox + s * (X + 0.2), 0.5, WHITE, holes=hh, name='Rail'); wall_z(-Z, Z, 3.2, H, ox + s * (X + 0.2), 0.4, W, holes=hh, name='Wall')
    for z in (-4.9, 2.7): win(ox - X - 0.2, 6.5, z, 5.0, 5.8, 90, nx=2, ny=2)
    B((2 * X + 1, 0.4, 2 * Z + 1), (ox, H + 0.2, 0), (246, 246, 240), name='Ceiling'); [pendant(ox + x, 9.0, z, i=7, r=16, shade=(90, 160, 130), top=H) for x, z in ((-4.5, -3), (4.5, -3), (0, 5))]
    B((7.0, 4.6, 0.16), (ox + X - 0.1, 6.4, -2.0), (44, 92, 72), rot=(0, 90, 0), name='BlackBoard'); [B((w, h, 0.24), (ox + X - 0.12, 6.4 + dy, -2.0 + dz), OAK, 'Wood', rot=(0, 90, 0), name='BoardFrame') for w, h, dy, dz in ((7.4, 0.3, 2.4, 0), (7.4, 0.3, -2.4, 0), (0.3, 4.8, 0, 3.6), (0.3, 4.8, 0, -3.6))]; sign('BE KIND', ox + X - 0.2, 6.9, -2.0, 6.0, 2.2, 90, (250, 250, 240), (44, 92, 72), 210, d=0.02)
    for (x, z) in DESKS:                                                       # the children look to +Z, where the chart hangs
        B((3.2, 0.18, 2.0), (x, 2.7, z), (226, 176, 112), 'Wood', name='DeskTop'); [K.vcyl(x + a, F, z + b, 2.42, 0.16, STEEL, 'Metal', name='DeskLeg') for a in (-1.4, 1.4) for b in (-0.8, 0.8)]; B((1.9, 0.18, 1.7), (x, 1.75, z - 2.0), [(70, 140, 200), (230, 110, 90)][int(x) // 6 % 2], name='ChairSeat'); B((1.9, 1.5, 0.16), (x, 3.0, z - 2.86), [(70, 140, 200), (230, 110, 90)][int(x) // 6 % 2], name='ChairBack'); [K.vcyl(x + a, 1.7, z - 2.87, 1.9, 0.12, STEEL, 'Metal', name='ChairPost') for a in (-0.7, 0.7)]; [K.vcyl(x + a, F, z - 2.0 + b, 1.46, 0.13, STEEL, 'Metal', name='ChairLeg') for a in (-0.8, 0.8) for b in (-0.7, 0.7)]
    B((5.0, 0.24, 2.4), (ox + 6.6, 3.3, 7.0), OAK, 'Wood', name='TeacherDesk'); B((4.7, 3.0, 2.1), (ox + 6.6, 1.68, 7.0), (160, 110, 66), 'Wood', name='TeacherDeskBody'); K.add('Ball', (0.6, 0.56, 0.6), (ox + 5.0, 3.7, 7.0), (214, 40, 44), name='Apple'); [B((1.3, 0.24, 0.9), (ox + 7.8, 3.54 + 0.25 * k, 7.1), c, rot=(0, 8 * k, 0), name='Book') for k, c in enumerate(((60, 120, 190), (240, 190, 80), (200, 70, 80)))]
    for k in range(9): sign('ABCDEFGHI'[k], ox + 8.0 - 2.0 * k, 10.6, Z - 0.02, 1.4, 1.3, 0, (250, 250, 246), [(230, 90, 80), (250, 170, 60), (90, 170, 110), (70, 140, 210), (160, 110, 200)][k % 5], 260, d=0.05, res=200)
    K.tree(ox - 24, -6, 1.2); K.tree(ox - 27, 9, 1.3); K.hedge(ox - 18, 1, 30, h=2.4, d=1.6, along='z')
    # ---- MR MOSS'S ROOM: from outside a dark house; inside, every flower he could not bear to throw away
    ox, X, Z, H = 130.0, 9.0, 8.0, 10.2; dh = (ox - 5.9, ox - 2.1, 0.0, 8.0); W, WL = (196, 176, 146), (120, 88, 62); tiles(ox - X, ox + X, -Z, Z, 1.8, ((138, 96, 64), (124, 84, 56)), mat='Wood')
    for z, h in ((-Z - 0.2, [dh]), (Z + 0.2, [])): wall_x(ox - X, ox + X, 0, 2.6, z, 0.4, WL, 'Wood', h, name='WallLow'); wall_x(ox - X, ox + X, 2.6, H, z, 0.4, W, 'SmoothPlastic', h, name='Wall')
    for s in (-1, 1): wall_z(-Z, Z, 0, 2.6, ox + s * (X + 0.2), 0.4, WL, 'Wood', name='WallLow'); wall_z(-Z, Z, 2.6, H, ox + s * (X + 0.2), 0.4, W, name='Wall')
    [B((0.4, 8.2, 0.7), (x, 4.1, -Z - 0.15), (104, 76, 54), 'Wood', name='DoorFrame') for x in (ox - 6.1, ox - 1.9)]; B((4.6, 0.4, 0.7), (ox - 4.0, 8.2, -Z - 0.15), (104, 76, 54), 'Wood', name='DoorFrame'); B((2 * X + 1, 0.4, 2 * Z + 1), (ox, H + 0.2, 0), (176, 152, 120), 'Wood', name='Ceiling'); [B((0.6, 0.6, 2 * Z), (ox + x, H - 0.3, 0), (104, 76, 54), 'Wood', name='Beam') for x in (-5, 0, 5)]
    pendant(ox - 0.6, 7.3, -0.6, c=(255, 206, 136), i=11, r=18, shade=(96, 120, 90), top=H)
    R = random.Random(7); KD = ['daisy', 'tulip', 'rose', 'poppy', 'cosmos', 'lavender', 'forget', 'daisy', 'rose', 'tulip']
    for r, y in enumerate((2.2, 4.9, 7.4)):                                    # three long shelves, jam jars shoulder to shoulder
        B((15.4, 0.22, 1.5), (ox - 0.4, y, Z - 0.8), OAK, 'Wood', name='Shelf'); [B((0.16, 0.8, 1.2), (ox - 0.4 + x, y - 0.48, Z - 0.7), (104, 76, 54), 'Wood', name='ShelfBracket') for x in (-7, -2.4, 2.4, 7)]
        for k in range(13):
            x = ox - 7.3 + 1.15 * k; L(x, y + 0.11, Z - 0.9 + 0.1 * (k % 2), 0.84, 0.94, [[0, -0.5], [0.48, -0.5], [0.5, 0.2], [0.4, 0.42], [0.42, 0.5]], (196, 226, 232), 'SmoothPlastic', name='JamJar', transp=0.62, noShadow=True, double=True); K.add('Cylinder', (0.5, 0.66, 0.66), (x, y + 0.4, Z - 0.9 + 0.1 * (k % 2)), (140, 200, 224), rot=(0, 0, 90), name='JarWater', transp=0.55, noShadow=True)
            for j in range(2 if r < 2 else 1): kd = KD[(k * 3 + r * 4 + j) % 10]; blooms.append([x + (j - 0.5) * 0.3, y + 0.14, Z - 0.9 + 0.1 * (k % 2), R.uniform(-40, 40), {'forget': 1.5, 'tulip': 1.1, 'lavender': 1.25, 'daisy': 1.35}.get(kd, 1.05) * (0.92 if r == 2 else 1), kd, None])
    for k in range(5): blooms.append([ox - 7.8 + 0.5 * (k % 3), F + 0.9 if k < 3 else F + 0.7, 4.6 + 0.5 * (k // 2), 50 * k, 0.72, 'sunflower' if k % 2 else 'cosmos', None, None, None, 0, 0])
    L(ox - 7.4, F, 5.0, 2.2, 1.5, [[0, -0.5], [0.4, -0.5], [0.5, 0.4], [0.5, 0.5], [0.44, 0.5], [0.36, -0.3], [0, -0.36]], (150, 156, 160), 'Metal', name='MilkChurn'); K.vcyl(ox - 7.4, F + 1.0, 5.0, 0.1, 1.9, (80, 60, 46), 'Slate', name='Earth')
    cx = ox + 6.4                                                              # the cot under the map: patched blanket, thin pillow
    B((3.6, 0.5, 7.6), (cx, 1.1, 2.2), WAL, 'Wood', name='CotFrame'); [K.vcyl(cx + a, F, 2.2 + b, 1.0, 0.3, WAL, 'Wood', name='CotLeg') for a in (-1.6, 1.6) for b in (-3.5, 3.5)]; B((3.4, 0.6, 7.4), (cx, 1.62, 2.2), (236, 228, 206), 'Fabric', name='CotMattress'); K.add('Ball', (2.8, 0.8, 1.6), (cx, 2.2, 5.0), (236, 232, 220), 'Fabric', name='Pillow')
    PC = [(150, 70, 60), (196, 150, 80), (90, 120, 110), (80, 90, 120), (170, 130, 110)]; [B((1.16, 0.2, 1.1), (cx - 1.17 + 1.17 * i, 2.02, -0.9 + 1.12 * j), PC[(i * 2 + j) % 5], 'Fabric', name='Quilt') for i in range(3) for j in range(4)]; [B((0.14, 1.3, 1.1), (cx - 1.82, 1.5, -0.9 + 1.12 * j), PC[(j + 3) % 5], 'Fabric', name='QuiltSide') for j in range(4)]
    wx = ox + 4.4; B((8.0, 0.3, 2.4), (wx, 3.1, -6.6), OAK, 'Wood', name='WorkBench'); [B((0.4, 2.8, 2.0), (wx + s * 3.6, 1.6, -6.6), WAL, 'Wood', name='BenchLeg') for s in (-1, 1)]; [K.add('Torus', (2.6, 2.6, 1.0), (wx - 2.2 + 3.0 * k, 6.6, -Z + 0.14), (40, 40, 44), rot=(0, 0, 0), name='Tyre', tube=0.07) for k in range(2)]
    for k in range(2): [K.add('Cylinder', (2.4, 0.03, 0.03), (wx - 2.2 + 3.0 * k, 6.6, -Z + 0.14), STEEL, 'Metal', rot=(0, 0, 22.5 * j), name='Spoke', noShadow=True) for j in range(8)]; K.add('Cylinder', (0.24, 0.3, 0.3), (wx - 2.2 + 3.0 * k, 6.6, -Z + 0.14), STEEL, 'Metal', rot=(0, 90, 0), name='Hub')
    for k, c in enumerate(((206, 60, 50), (60, 120, 180), (230, 180, 60))): L(wx - 3.2 + 0.9 * k, 3.25, -7.1, 0.7, 0.8, [[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], c, 'Metal', name='OilTin')
    for k in range(4): B((0.16, 1.0, 0.1), (wx + 2.2 + 0.4 * k, 5.2, -Z + 0.08), STEEL, 'Metal', rot=(0, 0, 6 * k - 8), name='Spanner')
    sx, sz = ox - 7.2, -1.2; K.vcyl(sx, 0.9, sz, 3.0, 2.4, (52, 54, 58), 'Metal', name='Stove'); [K.vcyl(sx + a, F, sz + b, 0.72, 0.24, (52, 54, 58), 'Metal', name='StoveLeg') for a in (-0.8, 0.8) for b in (-0.8, 0.8)]; K.vcyl(sx, 3.9, sz, 0.2, 2.8, (66, 68, 74), 'Metal', name='StoveTop'); K.vcyl(sx - 0.5, 4.1, sz, 6.2, 0.6, (60, 62, 68), 'Metal', name='StovePipe'); B((0.16, 1.0, 1.2), (sx + 1.2, 2.2, sz), (255, 140, 50), 'Neon', name='StoveFire', light={'color': [255, 150, 70], 'i': 7, 'r': 12}); [B((0.2, 1.1, 0.1), (sx + 1.3, 2.2, sz + 0.3 * k), (40, 42, 46), 'Metal', name='StoveBar') for k in (-1, 0, 1)]
    L(sx + 0.4, 4.1, sz + 0.4, 1.3, 1.0, [[0, -0.5], [0.5, -0.5], [0.46, 0.1], [0.2, 0.42], [0.08, 0.5], [0, 0.5]], (90, 130, 150), 'Metal', name='Kettle'); K.vcyl(ox - 0.4, F + 0.02, 0.4, 0.05, 7.4, (120, 84, 70), 'Fabric', name='Rug'); K.vcyl(ox - 0.4, F + 0.05, 0.4, 0.04, 5.8, (170, 140, 100), 'Fabric', name='RugIn')
    # outside his open door: the path and the tall grass
    B((4.0, 0.2, 30), (ox - 4.0, 0.06, -23.6), (176, 168, 152), 'Cobblestone', name='Path', flat=True); B((5.4, 0.3, 2.6), (ox - 4.0, 0.03, -9.8), (150, 144, 136), 'Cobblestone', name='Step', flat=True); [K.tree(ox + x, z, s) for x, z, s in ((-20, -34, 1.3), (12, -32, 1.2), (-6, -52, 1.6), (22, -48, 1.5))]; K.lamp(ox + 1.0, -27, y=0.1, i=14, r=22); K.hedge(ox - 14, -40, 16, h=2.6, d=2.0); K.hedge(ox + 8, -40, 18, h=2.6, d=2.0)
    K.grass([ox - 34, ox + 32, -56, -8.8], density=2.2, h=0.8, wild=0.0); K.grass([-34, 34, 8, 40], density=1.8, h=0.5, wild=0.0); K.grass([24, 48.4, -20, 24], density=1.8, h=0.5, wild=0.0)
    finish(K, blooms=blooms)


if __name__ == '__main__':
    want = sys.argv[1:] or ['street', 'inside']; [dict(street=street, inside=inside)[w]() for w in want]
