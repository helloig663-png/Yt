"""Map 'hush_town' (story 12, Birthday Song): Hush Lane in cherry-blossom season and five interiors.

usage: python3 tools/gen_map_hush.py [--draft]  ->  shared/maps/hush_town.json + stories/12_birthday_song/windows.json
  STREET   road along X at z 0, sidewalks z +-10.5. North fronts z -27 (porch deck y 0.8), south fronts z +27.
  REN      cx -12: coral house, door x -20.5 (map door), porch deck z -27..-20, steps down at x -20.5. Curtain-window props: windows.json
  DUFFY    cx 24: pistachio cottage, door x 19, garden + picket fence, hose reel spot (11.5, 0, -20)
  OTIS     cx -54: mustard Victorian, door x -45.5, porch like Ren's                 MILLERS cx 62: sky-blue colonial, door x 62
  Every quiet window is a story prop (hush_window*): windows.json lists {id, model, pos, yaw, scale, colors}.
  Interiors (floor y 0.2, z -D/2..D/2, all four walls):
  PARLOUR   X 500, W 28, D 22, H 12: party table spot (500, 0.2, 0), big window on the back wall (500, 6.4, 11), radio spot (490.2, 3.62, 9.6), door on the front wall x 508
  BEDROOM   X 560, W 24, D 20: bed head on the back wall, centre (554, z 5.6), mattress top y 2.55; nightstand (559.6, 8.4) top y 2.6; height chart on the right wall;
            perch spot (567.5, 0.2, -5.5); rug (561, -2)
  CLASS     X 620, W 32, D 24: board on the back wall, teacher's desk (620, 7.2) top y 3.0, pupils' desks z -1 and -6 (they face +Z: yaw 180)
  KITCHEN   X 680, W 24, D 20 (Mrs. Duffy): calendar nail on the left wall (668.15, 8.3, -2.5) yaw 270, table (681, -2), back door on the front wall x 688
  STATION   X 780, W 48, D 30, H 15: glass front on the back wall (z 15) with bays 1-4 and buses outside, board on the left wall, benches, ticket booth right
"""
import json
import math
import os
import random

here = os.path.dirname(os.path.abspath(__file__))
_c = open(os.path.join(here, 'gen_map_call.py')).read()
exec(_c[_c.index('here = os.path'):_c.index('# ================================================================ the neighbours')])
exec(_c[_c.index('def south('):_c.index('south(house, -127.0')])
OAK, OAKD = (176, 124, 78), (134, 90, 54)
exec(_c[_c.index('def nice_chair('):_c.index('for x, z, yaw in ((-5.0, -39.2')])
exec(_c[_c.index("A_ = '/stories"):_c.index("wall_photo(-19.62")])
A_ = '/stories/12_birthday_song/assets/'
_s09 = open(os.path.join(here, 'gen_map_gold.py')).read()
R2 = random.Random(1212)
GOLD = (214, 172, 76)
WINDOWS = []
FOLIAGE = []
LEAFY = ((92, 152, 70), (76, 134, 64), (112, 168, 80))
_fr = random.Random(77)


def bloom_col(c):
    """a flower colour close to c, never dead white or flat"""
    return [max(0, min(255, round(v + _fr.uniform(-9, 7)))) for v in c]


def flowers(x, y, z, cols, n=9, s=1.0, name='Flowers', kinds=('rose', 'daisy', 'cosmos'), h=0.95, spread=0.62, leaves=9, size=0.6):
    """a real bouquet standing in a vase / pot whose mouth is at (x, y, z): curved stems, petal-by-petal flowers, arching leaves"""
    st, bl, lv = [], [], []
    for k in range(n):
        a, u = k * 2.399963 + 0.6, math.sqrt((k + 0.35) / n)
        q = u * spread * s
        hy = (h - 0.42 * u * u + _fr.uniform(-0.05, 0.06)) * s
        hx, hz = x + math.cos(a) * q, z + math.sin(a) * q
        mx, mz, my = x + math.cos(a) * q * 0.42, z + math.sin(a) * q * 0.42, y + hy * 0.58
        r0 = 0.024 * s
        st += [[x + math.cos(a) * 0.05 * s, y - 0.12 * s, z + math.sin(a) * 0.05 * s, mx, my, mz, r0], [mx, my, mz, hx, y + hy, hz, r0]]
        kd = kinds[k % len(kinds)]
        bl.append([kd, hx, y + hy, hz, math.cos(a) * u * 0.8, 1.0, math.sin(a) * u * 0.8, size * s * (1.08 if kd == 'rose' else 1.0) * _fr.uniform(0.88, 1.1), bloom_col(cols[(k + k // len(cols)) % len(cols)])])
    for k in range(leaves):
        a = k * 2.399963
        ln = s * _fr.uniform(0.62, 0.95)
        lv.append([x + math.sin(a) * 0.08 * s, y - 0.06 * s, z + math.cos(a) * 0.08 * s, math.degrees(a), _fr.uniform(12, 38), ln, ln * 0.34, LEAFY[k % 3]])
    FOLIAGE.append({'kind': 'bouquet', 'stems': [[round(v, 3) for v in q] for q in st], 'blooms': [[b[0], *[round(v, 3) for v in b[1:8]], b[8]] for b in bl], 'leaves': [[*[round(v, 3) for v in q[:7]], q[7]] for q in lv]})

PINK, PINK2 = (250, 184, 206), (255, 212, 226)

# ================================================================ HUSH LANE: pastel houses, cherry trees
RENC, DUFC, OTIC, MILC = -12.0, 24.0, -54.0, 62.0


def quiet(name, x, y, z, s, model, curtain, trim, shutter, yaw=180):
    """a window whose curtains can close = a story prop"""
    WINDOWS.append({'id': name, 'model': model, 'pos': [round(x, 3), y, z], 'yaw': yaw, 'scale': s, 'colors': {'main': list(curtain), 'accent': list(trim), 'belly': list(shutter)}})


def strip_win(prefix):
    """drop a builder's own downstairs windows (the quiet ones go there)"""
    parts[:] = [p for p in parts if not p.get('name', '').startswith(prefix + 'WinD')]


CORAL, SLATE, FOREST = (248, 176, 152), (74, 88, 116), (44, 96, 84)
house(RENC, -20.5, CORAL, WHITE, SLATE, shutter=FOREST, door=FOREST, flowers=None, chimney=1, name='Ren')
strip_win('Ren')
quiet('w_ren1', -12.4, 5.7, F + 0.12, 0.86, 'hush_window', (226, 74, 84), WHITE, FOREST), quiet('w_ren2', -4.2, 5.7, F + 0.12, 0.86, 'hush_window2', (226, 74, 84), WHITE, FOREST)
house(OTIC, -45.5, (244, 200, 96), WHITE, (112, 66, 52), shutter=(150, 60, 50), door=(150, 60, 50), chimney=0, name='Otis')
strip_win('Otis')
parts[:] = [p for p in parts if not (p.get('name', '').startswith('OtisColumn') and abs(p['pos'][0] - OTIC) < 0.1)]   # nothing between the two rocking chairs and the street
TX_, TZ_ = OTIC - 11.0, F - 2.5
add('Cylinder', (24.0, 7.2, 7.2), (TX_, 12.8, TZ_), (234, 190, 88), 'WoodPlanks', rot=(0, 0, 90), name='OtisTurret'), add('Cylinder', (0.6, 8.2, 8.2), (TX_, 25.0, TZ_), WHITE, rot=(0, 0, 90), name='OtisTurretRim')
add('Cone', (9.0, 8.6, 8.6), (TX_, 29.8, TZ_), (112, 66, 52), 'RoofShingles', rot=(0, 0, 90), sides=16, top=0.0, name='OtisSpire')
for yy in (6.4, 15.0, 21.0):
    add('Block', (2.8, 4.2, 0.2), (TX_, yy, TZ_ + 3.55), WHITE, name='OtisTurretTrim'), add('Block', (2.2, 3.6, 0.3), (TX_, yy, TZ_ + 3.6), (56, 72, 96), 'Glass', name='OtisTurretWin')
quiet('w_otis1', -54.6, 5.7, F + 0.12, 0.86, 'hush_window3', (60, 110, 170), WHITE, (150, 60, 50))
cottage(DUFC, 19.0, (206, 230, 196), (96, 66, 46), (92, 60, 56), (226, 120, 60), name='Duffy')
strip_win('Duffy')
quiet('w_duf1', 25.6, 4.9, F + 0.12, 0.66, 'hush_window2', (250, 206, 80), WHITE, (226, 120, 60)), quiet('w_duf2', 31.6, 4.9, F + 0.12, 0.54, 'hush_window3', (250, 206, 80), WHITE, (226, 120, 60))
colonial(MILC, MILC, (170, 208, 232), 'WoodPlanks', WHITE, (66, 76, 104), (60, 90, 140), (236, 74, 66), name='Miller', W=30.0)
strip_win('Miller')
POR = 5.7                                                                                            # a porch wide enough for a whole family between its two columns (user: "all of them standing between the two pillars")
parts[:] = [p for p in parts if p.get('name') not in ('MillerColumn', 'MillerPorchRoof', 'MillerPediment', 'MillerStoop', 'MillerStep')]
for s_ in (-1, 1):
    add('Block', (0.7, 8.1, 0.7), (MILC + s_ * POR, 4.95, F + 3.2), WHITE, name='MillerColumn'), add('Block', (1.1, 0.5, 1.1), (MILC + s_ * POR, 1.06, F + 3.2), WHITE, name='MillerColBase'), add('Block', (1.1, 0.4, 1.1), (MILC + s_ * POR, 8.78, F + 3.2), WHITE, name='MillerColCap')
    add('Wedge', (0.4, 2.2, 6.7), (MILC + s_ * 3.35, 10.55, F + 3.6), WHITE, rot=(0, 90 if s_ < 0 else -90, 0), name='MillerPediment')
add('Block', (13.4, 0.5, 3.8), (MILC, 9.2, F + 1.8), WHITE, name='MillerPorchRoof'), add('Block', (13.0, 0.81, 3.6), (MILC, 0.406, F + 1.8), (206, 204, 198), 'Concrete', name='MillerStoop')
quiet('w_mil1', MILC - 8.6, 5.5, F + 0.12, 0.72, 'hush_window', (110, 190, 130), WHITE, (60, 90, 140)), quiet('w_mil2', MILC + 8.6, 5.5, F + 0.12, 0.72, 'hush_window3', (110, 190, 130), WHITE, (60, 90, 140))
bungalow(101.0, 97.0, (234, 212, 246), WHITE, (96, 74, 120), (120, 70, 150), name='NBun', garage=1)
cottage(-94.0, -94.0, (252, 236, 206), (120, 78, 52), (150, 82, 66), (60, 120, 150), name='NCot')
colonial(-134.0, -134.0, (246, 196, 208), 'WoodPlanks', WHITE, (92, 70, 84), (140, 60, 84), (140, 60, 84), name='NCol')
house(142.0, 138.64, (190, 226, 220), WHITE, (70, 90, 96), shutter=(60, 110, 110), door=(240, 130, 90), flowers=[(255, 255, 255), (250, 200, 60)], chimney=-1, name='NGab')
south(cottage, -116.0, -116.0, (224, 236, 214), (90, 60, 40), (90, 70, 60), (190, 80, 60), name='SCot')
south(bungalow, -70.0, -66.0, (252, 224, 178), WHITE, (120, 70, 56), (50, 120, 130), name='SBun', garage=0)
south(house, -30.0, -33.36, (200, 214, 244), WHITE, (70, 76, 110), shutter=(90, 70, 140), door=(90, 70, 140), flowers=[(240, 90, 120)], chimney=1, name='SGab')
south(colonial, 10.0, 10.0, (250, 222, 226), 'WoodPlanks', WHITE, (110, 74, 80), (170, 70, 90), (170, 70, 90), name='SCol')
south(victorian, 52.0, 55.36, (186, 222, 196), WHITE, (64, 84, 84), (50, 100, 80), turret=1, door=(230, 100, 80), chimney=1, name='SVic')
south(cottage, 90.0, 90.0, (254, 238, 200), (110, 70, 50), (96, 60, 66), (200, 70, 90), name='SCot2')
south(house, 130.0, 126.64, (244, 206, 180), WHITE, (90, 70, 70), shutter=(70, 110, 130), door=(70, 110, 130), flowers=None, chimney=-1, name='SGab2')
parts[:] = [p for p in parts if not p.get('name', '').endswith(('Icicle', 'HipSnow', 'SpireSnow', 'Track'))]
for p in parts:
    if p.get('name', '').endswith(('ColFascia', 'MillerFascia')):                               # the eave board belongs right under the roof's edge
        p['pos'][2] += -0.95 if p['pos'][2] < 0 and p['pos'][2] > F else (0.95 if p['pos'][2] < -F else 0)
MB = [(236, 90, 110), (80, 160, 200), (250, 190, 70), (120, 180, 120)]
for k, x in enumerate((RENC + 11.5, OTIC + 12.6, DUFC - 9.4, MILC + 7.0, 104.0, -86.0, -126.0, 146.0)):
    mailbox(x, -13.9, MB[k % 4])
for k, x in enumerate((-108.0, -62.0, -26.0, 17.0, 60.0, 97.0, 134.0)):
    mailbox(x, 13.9, MB[(k + 1) % 4])


def cherry(x, z, k=1.0, seed=0):
    """a cherry tree in blossom: a dark twisted trunk, forked limbs, clouds of pink, petals on the grass"""
    r = random.Random(seed + int(x * 7 + z))
    BARK = (96, 66, 62)
    add('Cylinder', (5.4 * k, 1.1 * k, 1.1 * k), (x, 2.7 * k, z), BARK, 'Wood', rot=(0, 0, 90), name='CTrunk'), add('Cone', (1.2 * k, 2.0 * k, 2.0 * k), (x, 0.6 * k, z), BARK, 'Wood', rot=(0, 0, 90), sides=12, top=0.55, name='CTrunk')
    for a, tilt, L in ((20, 40, 5.2), (140, 34, 5.6), (255, 44, 5.0), (320, 20, 5.6)):
        ca, sa, st, ct = math.cos(math.radians(a)), math.sin(math.radians(a)), math.sin(math.radians(tilt)), math.cos(math.radians(tilt))
        add('Cylinder', (L * k, 0.5 * k, 0.5 * k), (x + ca * st * L / 2 * k, (5.0 + ct * L / 2) * k, z - sa * st * L / 2 * k), BARK, 'Wood', rot=(0, a, 90 - tilt), name='CLimb')
    for j in range(9):                                                                # the heart of the crown, then many small tufts of blossom all over it
        a, u = j * 2.4, j / 8
        q = 2.6 * math.sqrt(max(0, 1 - (2 * u - 1) ** 2)) * k
        add('Ball', (3.6 * k, 2.8 * k, 3.6 * k), (x + math.cos(a) * q, (8.2 + u * 4.2) * k, z + math.sin(a) * q), (244, 164, 192), 'Grass', name='CBloom')
    lumps = [[*p['pos'], *[v / 2 for v in p['size']]] for p in parts[-9:]]
    for j in range(15):
        a, y = j * 2.399963, 1 - 1.62 * (j + 0.5) / 15
        q = math.sqrt(max(0, 1 - y * y))
        s = r.uniform(2.9, 4.2) * k
        add('Ball', (s, s * 0.8, s), (x + math.cos(a) * q * (3.9 + r.uniform(-0.5, 0.6)) * k, (10.2 + y * 3.1 + r.uniform(-0.4, 0.4)) * k, z + math.sin(a) * q * (3.9 + r.uniform(-0.5, 0.6)) * k), (232, 146, 178), 'Grass', name='CBloom')
        lumps.append([*parts[-1]['pos'], *[v / 2 for v in parts[-1]['size']]])
    FOLIAGE.append({'kind': 'crown', 'look': 'blossom', 'lumps': lumps, 'n': 1500 if k < 1.5 else 700, 'size': round((1.3 if k < 1.5 else 1.9) * min(k, 1.5), 2), 'colors': [PINK, PINK2, (255, 236, 243), (246, 170, 198)], 'seed': seed + 3})
    for p in parts[-24:]:                                                              # the balls shrink to the shaded inside of the crown
        p['size'], p['color'] = [round(v * 0.8, 3) for v in p['size']], [196, 104, 140]
    FOLIAGE.append({'kind': 'fallen', 'at': [x, z], 'r': round(6.4 * k, 2), 'n': 150, 'colors': [PINK, PINK2, (255, 236, 243)], 'y': 0.05, 'seed': seed + 5, 'auto': True})


for k, (x, z, s) in enumerate(((4.4, -19.0, 0.92), (-34.0, -20.5, 1.0), (44.0, -20.5, 1.0), (82.0, -20.0, 1.05), (-76.0, -20.0, 1.0), (-114.0, -20.0, 1.0), (121.0, -20.0, 1.0), (-92.0, 20.5, 1.0), (-50.0, 20.5, 1.0), (-9.0, 20.5, 1.0), (31.0, 20.5, 0.95), (73.0, 20.5, 1.0), (110.0, 20.5, 1.0), (-140.0, 20.5, 1.1), (160.0, -19.0, 1.1), (152.0, 20.5, 1.0), (-160.0, -20.0, 1.1))):
    cherry(x, z, s, k)
for x, z, k in ((-34, -44, 1.1), (6, -47, 1.2), (43, -46, 1.1), (-78, -46, 1.1), (82, -48, 1.2), (-10, 48, 1.2), (31, 47, 1.1), (-50, 47, 1.1), (73, 47, 1.1)):
    tree(x, z, k, (96, 150, 78))


def basket(x, z, side):
    """a flower basket hanging from a lamp post"""
    add('Block', (1.5, 0.12, 0.12), (x + side * 0.7, 7.3, z), (50, 52, 60), 'Metal', name='BasketArm')
    for q in (-0.35, 0.35):
        add('Block', (0.04, 0.9, 0.04), (x + side * 1.3 + q, 6.85, z), (50, 52, 60), 'Metal', name='BasketChain')
    add('Lathe', (1.3, 0.7, 1.3), (x + side * 1.3, 6.2, z), (120, 78, 48), 'Burlap', profile=[[0, -0.5], [0.26, -0.44], [0.44, -0.1], [0.5, 0.5], [0, 0.5]], name='Basket')
    flowers(x + side * 1.3, 6.5, z, [(250, 100, 140), (255, 216, 90), (255, 250, 250), (180, 120, 230)], 13, 0.95, 'BasketFl', h=0.6, spread=0.85, leaves=14)


for p in parts:                                                                                  # the lamp post in front of the Millers' door steps aside (it stood in the middle of their view)
    if abs(p['pos'][2]) < 15 and p['pos'][2] < -11 and abs(p['pos'][0] - 63.0) < 1.6 and p.get('name', '').startswith('Lamp'):
        p['pos'][0] += 10.0
LAMPS = sorted({(round(p['pos'][0], 2), round(p['pos'][2], 2)) for p in parts if p.get('name') == 'LampPole'})
for x, z in LAMPS:
    basket(x, z, 1)
# Ren's porch: a swing, a rag rug, potted flowers, a house number; a birthday balloon spot at the steps
for s_ in (-1, 1):
    add('Block', (0.08, 5.8, 0.08), (-9.0 + s_ * 1.7, 6.4, F + 3.2), (60, 60, 66), 'Metal', name='SwingChain')
add('Block', (3.8, 0.26, 1.5), (-9.0, 3.4, F + 3.2), (250, 246, 236), 'Wood', name='PorchSwing')
for k in range(3):
    add('Block', (3.8, 0.34, 0.14), (-9.0, 3.9 + k * 0.5, F + 2.44 - k * 0.05), (250, 246, 236), 'Wood', rot=(-6, 0, 0), name='PorchSwingBack')
for s_ in (-1, 1):
    add('Block', (0.16, 1.1, 1.5), (-9.0 + s_ * 1.86, 3.9, F + 3.2), (250, 246, 236), 'Wood', name='PorchSwingArm'), add('Block', (0.16, 1.9, 0.12), (-9.0 + s_ * 1.5, 4.3, F + 2.32), (250, 246, 236), 'Wood', rot=(-6, 0, 0), name='PorchSwingPost'), add('Ball', (1.2, 0.9, 0.44), (-9.0 + s_ * 1.0, 3.98, F + 2.84), (226, 74, 84) if s_ < 0 else (250, 206, 90), 'Fabric', rot=(-12, 0, s_ * 8), name='PorchCushion')
add('Block', (3.4, 0.05, 2.2), (-20.5, 0.84, F + 1.9), (226, 74, 84), 'Fabric', name='PorchMat'), add('Block', (2.8, 0.06, 1.6), (-20.5, 0.845, F + 1.9), (250, 236, 206), 'Fabric', name='PorchMat')
for x in (-23.6, -17.4):
    add('Lathe', (1.3, 1.2, 1.3), (x, 1.4, F + 1.5), (200, 104, 74), 'Concrete', profile=[[0, -0.5], [0.34, -0.5], [0.46, 0.3], [0.5, 0.32], [0.5, 0.5], [0, 0.5]], name='PorchPot')
    flowers(x, 1.95, F + 1.5, [(255, 250, 250), (250, 120, 150), (255, 206, 90)], 15, 1.35, 'PorchFl', leaves=16)
for cx, n in ((RENC + 3.4 - 12.0, '7'), (-45.5, '5')):
    x = -17.0 if n == '7' else -42.0
    add('Cylinder', (0.12, 1.5, 1.5), (x, 7.4, F + 0.2), GOLD, 'Gold', rot=(0, 90, 0), name='HouseNumber'), add('Block', (0.9, 1.0, 0.04), (x, 7.4, F + 0.29), GOLD, name='HouseNumberText', text={'text': n, 'color': [60, 34, 10], 'bg': list(GOLD), 'face': 'Back', 'size': 300})
# Otis's porch: two rocking chairs side by side (one for Ren)
for x in (-55.6, -51.4):
    z = F + 3.4
    add('Block', (2.0, 0.2, 1.9), (x, 2.0, z), (134, 84, 50), 'Wood', name='Rocker')
    for k in range(5):
        add('Block', (0.24, 2.7, 0.14), (x - 0.8 + k * 0.4, 3.5, z - 0.95), (134, 84, 50), 'Wood', rot=(-8, 0, 0), name='RockerSlat')
    add('Block', (2.1, 0.34, 0.2), (x, 4.85, z - 1.13), (134, 84, 50), 'Wood', rot=(-8, 0, 0), name='RockerTop')
    for s_ in (-1, 1):
        add('Block', (0.16, 0.16, 1.9), (x + s_ * 1.0, 3.0, z), (134, 84, 50), 'Wood', name='RockerArm'), add('Torus', (4.6, 4.6, 2.4), (x + s_ * 0.92, 3.22, z), (110, 66, 40), 'Wood', rot=(0, 90, 235), arc=70, tube=0.022, name='RockerRail')
        for q in (-0.75, 0.75):
            add('Block', (0.16, 1.9, 0.16), (x + s_ * 0.92, 1.95, z + q), (110, 66, 40), 'Wood', name='RockerLeg')
    add('Block', (1.8, 0.14, 1.6), (x, 2.16, z), (60, 110, 170), 'Fabric', name='RockerPad')
# Mrs. Duffy's garden: a picket fence, rows of tulips, sunflowers, gnomes, a birdbath, a wheelbarrow of flowers
fence(29.0, 38.0, -14.6), fence(10.6, 13.4, -14.6)
TUL = {'kind': 'bouquet', 'blooms': [], 'leaves': []}
FOLIAGE.append(TUL)
for x0, x1, z, cols in ((23.2, 34.6, -17.6, ((240, 80, 100), (255, 214, 80), (250, 250, 250))), (23.2, 34.6, -19.2, ((180, 110, 230), (255, 150, 60), (250, 120, 170)))):
    add('Block', (x1 - x0 + 0.8, 0.3, 1.2), ((x0 + x1) / 2, 0.12, z), (110, 76, 54), 'Sand', name='Bed')
    for k in range(15):
        x = x0 + 0.4 + k * (x1 - x0 - 0.8) / 14
        zz = z + (0.22 if k % 2 else -0.22)
        add('Cylinder', (1.0, 0.07, 0.07), (x, 0.74, zz), (84, 150, 70), rot=(0, 0, 90), name='TulipStem'), TUL['blooms'].append(['tulip', round(x, 3), 1.2, round(zz, 3), _fr.uniform(-0.16, 0.16), 1, _fr.uniform(-0.1, 0.2), round(_fr.uniform(0.74, 0.9), 3), bloom_col(cols[k % 3])])
        for s_ in (-1, 1):
            TUL['leaves'].append([round(x + s_ * 0.06, 3), 0.24, round(zz, 3), 90 * s_ + _fr.uniform(-50, 50), 6, round(_fr.uniform(0.85, 1.1), 3), 0.24, LEAFY[k % 3]])
for k in range(4):
    x, h = 35.6 + (k % 2) * 1.2, 4.4 + (k * 0.7) % 1.3
    z = -24.8 + k * 1.3
    add('Cylinder', (h, 0.16, 0.16), (x, h / 2, z), (84, 140, 64), rot=(0, 0, 90), name='SunStem'), add('Cylinder', (0.24, 0.9, 0.9), (x, h + 0.1, z + 0.12), (110, 70, 40), rot=(0, 90, 0), name='SunFace')
    for j in range(12):
        a = j * math.pi / 6
        add('Ball', (0.3, 0.7, 0.1), (x + math.cos(a) * 0.68, h + 0.1 + math.sin(a) * 0.68, z + 0.1), (255, 206, 50), rot=(0, 0, math.degrees(a) - 90), name='SunPetal')
    for s_ in (-1, 1):
        add('Ball', (1.0, 0.12, 0.5), (x + s_ * 0.5, h * 0.55 + s_ * 0.2, z), (84, 140, 64), rot=(0, 0, s_ * 24), name='SunLeaf')
for x, z, c in ((22.2, -18.4, (220, 50, 60)), (36.4, -17.2, (60, 120, 210))):                    # gnomes
    add('Lathe', (0.9, 1.0, 0.9), (x, 0.5, z), c, profile=[[0, -0.5], [0.5, -0.5], [0.44, 0.1], [0.3, 0.5], [0, 0.5]], name='Gnome'), add('Ball', (0.6, 0.56, 0.58), (x, 1.2, z), (244, 200, 170), name='Gnome'), add('Cone', (0.95, 0.66, 0.66), (x, 1.76, z), c, rot=(0, 0, 90), sides=16, top=0.02, name='GnomeHat')
    add('Lathe', (0.6, 0.6, 0.4), (x, 0.92, z + 0.14), (250, 250, 250), 'Fabric', profile=[[0, -0.5], [0.2, -0.3], [0.5, 0.3], [0.4, 0.5], [0, 0.5]], name='GnomeBeard'), add('Ball', (0.16, 0.16, 0.16), (x, 1.2, z + 0.32), (240, 160, 140), name='GnomeNose')
add('Lathe', (2.4, 2.6, 2.4), (15.0, 1.3, -17.6), (214, 210, 200), 'Concrete', profile=[[0, -0.5], [0.34, -0.5], [0.3, -0.42], [0.12, -0.34], [0.1, 0.2], [0.2, 0.3], [0.5, 0.42], [0.5, 0.5], [0.44, 0.5], [0, 0.4]], name='BirdBath'), add('Cylinder', (0.05, 2.1, 2.1), (15.0, 2.52, -17.6), (150, 206, 236), 'Glass', rot=(0, 0, 90), name='BirdBathWater')
# the street sign at Ren's corner
add('Cylinder', (9.0, 0.24, 0.24), (-27.4, 4.5, -13.2), (110, 114, 122), 'Metal', rot=(0, 0, 90), name='SignPole'), add('Block', (5.0, 1.36, 0.12), (-27.4, 8.6, -13.2), (30, 110, 80), 'Metal', name='SignPlate')
for s_, face in ((1, 180), (-1, 0)):
    add('Block', (4.9, 1.3, 0.03), (-27.4, 8.6, -13.2 + s_ * 0.085), (30, 110, 80), rot=(0, face, 0), name='SignText', text={'text': '', 'bg': [30, 110, 80], 'image': A_ + 'street_sign.png'})
fence(48, 56, -14.6), fence(68, 76, -14.6), fence(-24, -14, 14.6), fence(66, 74, 14.6)
for e in (-1, 1):                                                                               # both ends of the lane close in a hedge and a wood (it also hides the interior sets on the horizon)
    add('Block', (3.4, 7.0, 74.0), (e * 196.0, 3.5, 0), (74, 122, 62), 'Grass', name='EndHedge')
    for k in range(19):
        add('Ball', (4.6, 4.2, 5.0), (e * 196.0, 6.9 + 0.5 * (k % 2), -36 + k * 4.0), ((74, 122, 62), (88, 138, 72))[k % 2], 'Grass', name='EndHedgeTop')
    for k in range(7):
        (tree if k % 2 else cherry)(e * (204.0 + 5 * (k % 2)), -33 + k * 11.0, 1.9)
# ================================================================ instanced foliage (preview/foliage.js): leaves on every green ball, grass on the front lawns
_c, _bf = None, []
for p in parts:                                                                                 # the balls dotted over a bush become daisies facing out of it
    if p.get('name') == 'Bush':
        _c = p['pos']
    elif p.get('name') == 'BushFlower':
        d = [p['pos'][q] - _c[q] for q in range(3)]
        _bf.append([('daisy', 'cosmos')[len(_bf) % 2], *[round(_c[q] + d[q] * 1.02, 3) for q in range(3)], *[round(v, 3) for v in d], 0.5, bloom_col(p['color'])])
parts[:] = [p for p in parts if p.get('name') != 'BushFlower']
FOLIAGE.append({'kind': 'bouquet', 'blooms': _bf})
_i, GREEN = 0, ((86, 140, 66), (104, 160, 74), (72, 124, 60), (122, 172, 84))
while _i < len(parts):                                                                          # neighbouring balls of one bush / tree crown / hedge = one crown
    nm = parts[_i].get('name')
    if nm not in ('Bush', 'Leaf', 'EndHedgeTop'):
        _i += 1
        continue
    _j = _i
    while _j < len(parts) and parts[_j].get('name') == nm and _j - _i < {'Bush': 6, 'Leaf': 15, 'EndHedgeTop': 19}[nm]:
        _j += 1
    grp = parts[_i:_j]
    far = abs(grp[0]['pos'][0]) > 185
    size = {'Bush': 0.62, 'Leaf': 1.35, 'EndHedgeTop': 2.2}[nm] * (1.5 if far and nm == 'Leaf' else 1)
    FOLIAGE.append({'kind': 'crown', 'look': 'leaf', 'lumps': [[*p['pos'], *[v / 2 for v in p['size']]] for p in grp], 'n': {'Bush': 230, 'Leaf': 560 if far else 1000, 'EndHedgeTop': 420}[nm], 'size': size, 'colors': GREEN, 'seed': _i + 7, 'floor': 0.1})
    for p in grp:                                                                               # the ball becomes the dark inside
        p['size'], p['color'] = [round(v * (0.88 if nm == 'Bush' else 0.82), 3) for v in p['size']], [58, 98, 48]
    _i = _j


def footprint(p):
    """the ground a part covers, if it sits on the ground: [x0, x1, z0, z1]"""
    s, (rx, ry, rz) = p['size'], p.get('rot') or (0, 0, 0)
    if p['shape'] == 'Cylinder' and abs(abs(rz) - 90) < 1:
        ex, ey, ez = s[1] / 2, s[0] / 2, s[2] / 2
    else:
        c, q = abs(math.cos(math.radians(ry))), abs(math.sin(math.radians(ry)))
        ex, ey, ez = s[0] / 2 * c + s[2] / 2 * q, s[1] / 2, s[0] / 2 * q + s[2] / 2 * c
    if p['pos'][1] - ey > 0.5 or p['pos'][1] + ey < 0.04 or p.get('name', '').startswith(('Bush', 'Baseplate', 'CBloom', 'Leaf', 'Tulip', 'Picket', 'CTrunk')):
        return None
    return [round(p['pos'][0] - ex - 0.12, 2), round(p['pos'][0] + ex + 0.12, 2), round(p['pos'][2] - ez - 0.12, 2), round(p['pos'][2] + ez + 0.12, 2)]


_solid = [q for q in (footprint(p) for p in parts) if q]
for s_ in (-1, 1):                                                                              # the front lawns in 40-stud squares, clear of paths, porches, beds, drives
    for x0 in range(-180, 180, 40):
        a = [x0, x0 + 40, *sorted((s_ * 13.06, s_ * 34.0))]
        FOLIAGE.append({'kind': 'grass', 'area': a, 'holes': [h for h in _solid if h[0] < a[1] and h[1] > a[0] and h[2] < a[3] and h[3] > a[2]], 'density': 3.2, 'h': 0.5, 'y': 0.0, 'color': [112, 166, 58], 'seed': x0 + 400 + s_})
for f in FOLIAGE:
    if f.pop('auto', None):                                                                     # fallen petals also lie on the pavement, not inside walls
        (x, z), r = f['at'], f['r']
        f['holes'] = [h for h in _solid if h[0] < x + r and h[1] > x - r and h[2] < z + r and h[3] > z - r]
for k, p in enumerate(parts):
    if p.get('name') == 'Bush':                                                                 # no two leaves of a bush share a facet
        p['size'] = [round(v * (1 + 0.006 * (k % 9)), 3) for v in p['size']]
        p['rot'] = [0, (k * 37) % 90, 0]
    elif p.get('name', '').endswith('GableBeam') and not (p.get('rot') or [0, 0, 0])[2]:
        p['pos'][1] += 0.03
STREET_N = len(parts)


# ================================================================ interiors: shared builders
def shell(X, W, D, Hh, wall, floor, name, fmat='WoodPlanks', wmat='SmoothPlastic', ceil=(246, 242, 234), trim=(252, 250, 244), low=None, lowmat='WoodPlanks', rail=3.4):
    """four walls (wallpaper-ready), floor, ceiling, skirting, crown and an optional panelled lower half"""
    add('Block', (W + 1.2, 0.4, D + 1.2), (X, 0.0, 0), floor, fmat, name=name + 'Floor'), add('Block', (W + 1.2, 0.4, D + 1.2), (X, Hh + 0.4, 0), ceil, name=name + 'Ceiling')
    sides = [((W, 1, 0.6), (0, D / 2 + 0.3), 0), ((W, 1, 0.6), (0, -D / 2 - 0.3), 0), ((0.6, 1, D), (-W / 2 - 0.3, 0), 1), ((0.6, 1, D), (W / 2 + 0.3, 0), 1)]
    for (sx, _, sz), (px, pz), ax in sides:
        add('Block', (sx, Hh, sz), (X + px, 0.2 + Hh / 2, pz), wall, wmat, name=name + 'Wall')
        q = lambda off, h, t, y, c, m, nm: add('Block', (sx - 0.02, h, t) if ax == 0 else (t, h, sz - 0.02), (X + px - (math.copysign(0.3 + off, px) if ax else 0), y, pz - (math.copysign(0.3 + off, pz) if not ax else 0)), c, m, name=name + nm)
        if low:
            q(0.05, rail - 0.2, 0.1, 0.2 + (rail - 0.2) / 2, low, lowmat, 'Low'), q(0.1, 0.24, 0.2, rail, trim, 'SmoothPlastic', 'Rail')
        q(0.09, 0.6, 0.18, 0.5, trim, 'SmoothPlastic', 'Skirting'), q(0.16, 0.36, 0.32, Hh + 0.0, trim, 'SmoothPlastic', 'Crown')


class On:
    """draw on a wall: u runs along it to the viewer's right, y up, d out into the room. side: B back (+Z), F front (-Z), L left (-X), R right (+X)"""
    def __init__(s, X, W, D, side):
        s.X, s.W, s.D, s.side = X, W, D, side
        s.yaw = {'B': 0, 'F': 180, 'L': 270, 'R': 90}[side]

    def P(s, u, y, d):
        return {'B': (s.X - u, y, s.D / 2 - d), 'F': (s.X + u, y, -s.D / 2 + d), 'L': (s.X - s.W / 2 + d, y, -u), 'R': (s.X + s.W / 2 - d, y, u)}[s.side]

    def box(s, w, h, t, u, y, d, c, m='SmoothPlastic', name='W', rot=0, **kw):
        """w x h x t, its back face d from the wall; rot = tilt in the wall's plane"""
        return add('Block', (w, h, t), s.P(u, y, d + t / 2), c, m, rot=(0, s.yaw, rot), name=name, **kw)

    def pic(s, w, h, u, y, img, frame=(110, 74, 48), d=0.0, name='Pic', bg=(240, 234, 220), screen=None):
        if frame:
            s.box(w + 0.4, h + 0.4, 0.14, u, y, d, frame, 'Wood', name + 'Frame')
        s.box(w, h, 0.03, u, y, d + (0.15 if frame else 0.01), bg, name=name, text={'text': '', 'bg': list(bg), 'image': A_ + img, **({'screen': screen} if screen else {})})

    def window(s, w, h, u, y, curtain=None, trim=(252, 250, 244), name='DayWin', sky=(104, 170, 226), pattern=None):
        """a sunny window built on the wall: sky, clouds, a cherry branch, glass, frame, sill, gathered curtains on a rod"""
        s.box(w, h, 0.04, u, y, 0.02, sky, 'Neon', name + 'Sky')
        r = random.Random(int(u * 10 + w))
        s.box(w, h * 0.24, 0.02, u, y - h * 0.38, 0.065, (92, 150, 78), 'Neon', name + 'Lawn')
        for k in range(3):
            q = s.P(u - w * 0.3 + k * w * 0.3, y + h * (0.18 + 0.1 * (k % 2)), 0.07)
            for j in range(3):
                qq = s.P(u - w * 0.3 + k * w * 0.3 + (j - 1) * 0.5, y + h * (0.18 + 0.1 * (k % 2)) + (0.12 if j == 1 else 0), 0.07 + 0.004 * j)
                add('Ball', (1.0, 0.6, 0.02), qq, (214, 232, 246), 'Neon', rot=(0, s.yaw, 0), name=name + 'Cloud')
        for k in range(9):
            add('Ball', (0.8, 0.66, 0.02), s.P(u + w * 0.5 - 0.5 - (k % 5) * 0.42, y + h * 0.5 - 0.45 - (k // 3) * 0.36, 0.088 + 0.002 * k), ((226, 134, 166), (240, 168, 194))[k % 2], 'Neon', rot=(0, s.yaw, 0), name=name + 'Bloom')
        s.box(w, h, 0.03, u, y, 0.13, (200, 226, 244), 'Glass', name + 'Glass', transp=0.86)
        for uu, yy, ww, hh in ((u, y + h / 2 + 0.18, w + 0.72, 0.36), (u, y - h / 2 - 0.18, w + 0.72, 0.36), (u - w / 2 - 0.18, y, 0.36, h), (u + w / 2 + 0.18, y, 0.36, h)):
            s.box(ww, hh, 0.3, uu, yy, 0.0, trim, name=name + 'Frame')
        s.box(0.14, h, 0.1, u, y, 0.17, trim, name=name + 'Bar'), s.box(w, 0.14, 0.095, u, y + h * 0.08, 0.17, trim, name=name + 'Bar'), s.box(w + 1.2, 0.24, 0.9, u, y - h / 2 - 0.46, 0.0, trim, name=name + 'Sill')
        if curtain:
            add('Cylinder', (w + 3.4, 0.14, 0.14), s.P(u, y + h / 2 + 0.8, 0.72), GOLD, 'Gold', rot=(0, s.yaw, 0), name=name + 'Rod')
            for q in (-1, 1):
                add('Ball', (0.34, 0.34, 0.34), s.P(u + q * (w / 2 + 1.75), y + h / 2 + 0.8, 0.72), GOLD, 'Gold', name=name + 'RodEnd')
                for k in range(5):
                    add('Lathe', (0.44, h + 2.0, 0.44), s.P(u + q * (w / 2 + 1.317 - k * 0.3), y - 0.187 + 0.013 * k + (0.0065 if q > 0 else 0), 0.7), curtain if k % 2 or not pattern else pattern, 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.4, -0.05], [0.3, 0.0], [0.4, 0.06], [0.46, 0.5], [0, 0.5]], seg=10, name=name + 'Curtain')
        i = 14 if w > 5 else 9
        add('Block', (0.2, 0.2, 0.2), s.P(u, y, 3.2), (255, 246, 226), transp=1, name=name + 'Light', light={'color': [255, 240, 214], 'i': i, 'r': 24})

    def door(s, u, c, trim=(252, 250, 244), name='Door', glass=False, w=3.8, h=7.6):
        s.box(w, h, 0.22, u, 0.2 + h / 2, 0.03, c, 'Wood', name)
        dark = [max(0, q - 24) for q in c]
        for q in (-1, 1):
            s.box(w * 0.36, h * 0.34, 0.07, u + q * w * 0.23, 0.2 + h * 0.22, 0.25, dark, 'Wood', name + 'Panel')
            if not glass:
                s.box(w * 0.36, h * 0.4, 0.07, u + q * w * 0.23, 0.2 + h * 0.7, 0.25, dark, 'Wood', name + 'Panel')
            s.box(0.5, h + 0.5, 0.34, u + q * (w / 2 + 0.25), 0.2 + h / 2 + 0.25, 0.0, trim, name=name + 'Trim')
        if glass:
            s.box(w * 0.78, h * 0.42, 0.06, u, 0.2 + h * 0.7, 0.25, (186, 222, 246), 'Neon', name + 'Pane'), s.box(0.12, h * 0.42, 0.1, u, 0.2 + h * 0.7, 0.26, trim, name=name + 'PaneBar'), s.box(w * 0.78, 0.12, 0.095, u, 0.2 + h * 0.7, 0.26, trim, name=name + 'PaneBar')
        s.box(w + 1.4, 0.5, 0.4, u, 0.2 + h + 0.27, 0.0, trim, name=name + 'Trim')
        add('Ball', (0.38, 0.38, 0.38), s.P(u + w * 0.4, 3.8, 0.42), GOLD, 'Gold', name=name + 'Knob')

    def clock(s, u, y, r=1.0, c=(110, 74, 48), hh=4, mm=52, name='Clock'):
        yw = s.yaw
        add('Cylinder', (0.2, r * 2.3, r * 2.3), s.P(u, y, 0.1), c, 'Wood', rot=(0, yw + 90, 0), seg=40, name=name), add('Cylinder', (0.08, r * 1.96, r * 1.96), s.P(u, y, 0.22), (252, 250, 242), rot=(0, yw + 90, 0), seg=40, name=name + 'Face')
        for k in range(12):
            a = math.radians(k * 30)
            s.box(0.07 * r, 0.2 * r, 0.02, u + math.sin(a) * r * 0.82, y + math.cos(a) * r * 0.82, 0.265, (40, 40, 46), name=name + 'Tick', rot=k * 30)
        for ang, L, t, d in (((hh % 12) * 30 + mm / 2, 0.5, 0.1, 0.285), (mm * 6, 0.74, 0.07, 0.305)):
            a = math.radians(ang)
            s.box(t * r, L * r, 0.02, u + math.sin(a) * L * r / 2, y + math.cos(a) * L * r / 2, d, (30, 30, 36), name=name + 'Hand', rot=ang)
        add('Ball', (0.16 * r, 0.16 * r, 0.08), s.P(u, y, 0.32), (200, 50, 50), rot=(0, yw, 0), name=name + 'Pin')


def turned(x, y0, z, d, h, c, prof, mat='Shiny', name='Turned', **kw):
    return add('Lathe', (d, h, d), (x, y0 + h / 2, z), c, mat, profile=prof, name=name, **kw)


VASE = [[0, -0.5], [0.27, -0.5], [0.33, -0.47], [0.41, -0.38], [0.475, -0.27], [0.5, -0.15], [0.485, -0.02], [0.43, 0.1], [0.35, 0.2], [0.27, 0.28], [0.215, 0.35], [0.205, 0.4], [0.23, 0.45], [0.29, 0.495], [0.27, 0.5], [0.19, 0.43], [0, 0.4]]
POT = [[0, -0.5], [0.34, -0.5], [0.46, 0.3], [0.5, 0.32], [0.5, 0.5], [0, 0.4]]
CAN = [[0, -0.5], [0.48, -0.5], [0.5, -0.46], [0.5, 0.46], [0.48, 0.5], [0, 0.5]]


def plant(x, z, h=3.4, pot=(200, 104, 74), name='Plant', y0=0.2, s=1.0):
    turned(x, y0, z, 1.5 * s, 1.4 * s, pot, POT, 'Concrete', name + 'Pot')
    lv = []
    for k in range(17):                                                                         # long arching leaves, the young ones upright in the middle
        a, u = k * 2.399963, k / 16
        L = (h - 1.1 * s) * (1.12 - 0.42 * u) * _fr.uniform(0.92, 1.08)
        lv.append([round(x + math.sin(a) * 0.12 * s, 3), round(y0 + 1.22 * s, 3), round(z + math.cos(a) * 0.12 * s, 3), round(math.degrees(a), 1), round(2 + 44 * u, 1), round(L, 3), round(L * 0.24 + 0.1 * s, 3), ((70, 138, 72), (92, 160, 82), (58, 120, 66))[k % 3]])
    FOLIAGE.append({'kind': 'bouquet', 'leaves': lv})
    add('Cylinder', (0.1 * s, 1.28 * s, 1.28 * s), (x, y0 + 1.27 * s, z), (92, 64, 46), 'Sand', rot=(0, 0, 90), name=name + 'Soil')


def lamp2(x, y0, z, h=2.0, shade=(250, 236, 206), base=(80, 150, 160), i=9, r=15, name='Lamp', s=1.0):
    turned(x, y0, z, 0.9 * s, h * 0.62, base, [[0, -0.5], [0.44, -0.5], [0.3, -0.4], [0.5, -0.05], [0.2, 0.36], [0.12, 0.5], [0, 0.5]], 'Shiny', name + 'Base')
    add('Lathe', (1.7 * s, h * 0.46, 1.7 * s), (x, y0 + h * 0.8, z), shade, 'Neon', profile=[[0.5, -0.5], [0.3, 0.5], [0.28, 0.5], [0.47, -0.5]], dside=True, name=name + 'Shade'), add('Block', (0.2, 0.2, 0.2), (x, y0 + h * 0.8, z), (255, 226, 170), transp=1, name=name + 'Glow', light={'color': [255, 214, 150], 'i': i, 'r': r})


def books(x, y, z, n, name='Book', axis='x', h=1.1, d=0.8):
    q = 0.0
    for k in range(n):
        t, hh = R2.choice((0.18, 0.24, 0.3)), h * R2.uniform(0.76, 1.0)
        c = R2.choice([(196, 70, 66), (70, 120, 160), (240, 200, 90), (90, 140, 96), (150, 96, 160), (240, 232, 214)])
        add('Block', (t, hh, d) if axis == 'x' else (d, hh, t), (x + (q + t / 2 if axis == 'x' else 0), y + hh / 2, z + (q + t / 2 if axis == 'z' else 0)), c, name=name)
        q += t + 0.012


def soft_rug(x, z, w, d, cols, name='Rug', yaw=0):
    for k, c in enumerate(cols):
        add('Block', (w - k * 1.0, 0.03, d - k * 1.0), (x, 0.21 + k * 0.008, z), c, 'Fabric', rot=(0, yaw, 0) if yaw else None, name=name)
    n = int(d / 0.36)
    for s_ in (-1, 1):
        for k in range(n):
            add('Block', (0.4, 0.02, 0.12), (x + s_ * (w / 2 + 0.19), 0.209, z - d / 2 + 0.2 + k * (d - 0.4) / (n - 1)), CREAMY, 'Fabric', name=name + 'Fringe')


CREAMY = (250, 238, 210)


def sofa(x, z, w, c, yaw=0, name='Sofa', pillows=((226, 74, 84), (250, 206, 90))):
    """seat top y 1.9; yaw = the way a sitter faces; rounded arms, button back, turned feet"""
    a = math.radians(yaw)
    f, r_ = (-math.sin(a), -math.cos(a)), (math.cos(a), -math.sin(a))
    at = lambda dr, y, df: (x + r_[0] * dr + f[0] * df, y, z + r_[1] * dr + f[1] * df)
    dk = [max(0, q - 22) for q in c]
    add('Block', (w, 0.9, 3.0), at(0, 0.95, 0), dk, 'Fabric', rot=(0, yaw, 0), name=name)
    n = max(1, round(w / 3.4))
    for k in range(n):
        ww = (w - 1.4) / n
        add('Ball', (ww * 1.04, 1.0, 2.9), at(-w / 2 + 0.7 + ww * (k + 0.5), 1.46, 0.16), c, 'Fabric', rot=(0, yaw, 0), name=name + 'Seat')
    add('Block', (w - 0.3, 2.6, 0.7), at(0, 2.5, -1.3), c, 'Fabric', rot=(0, yaw, 0), name=name + 'Back'), add('Cylinder', (w - 0.3, 0.76, 0.76), at(0, 3.8, -1.3), c, 'Fabric', rot=(0, yaw, 0), name=name + 'Back')
    for k in range(int(w / 0.95)):
        add('Ball', (0.2, 0.2, 0.12), at(-w / 2 + 0.75 + k * 0.95, 2.9 + 0.5 * (k % 2), -0.94), dk, 'Fabric', rot=(0, yaw, 0), name=name + 'Button')
    for s_ in (-1, 1):
        add('Block', (0.7, 1.7, 3.0), at(s_ * (w / 2 - 0.1), 1.55, 0.03), c, 'Fabric', rot=(0, yaw, 0), name=name + 'Arm'), add('Cylinder', (3.04, 0.9, 0.9), at(s_ * (w / 2 - 0.1), 2.5, 0.03), c, 'Fabric', rot=(0, yaw + 90, 0), name=name + 'Arm')
        add('Cylinder', (3.08, 0.5, 0.5), at(s_ * (w / 2 - 0.1), 2.5, 0.03), dk, 'Fabric', rot=(0, yaw + 90, 0), name=name + 'ArmEnd')
        for df in (-1.2, 1.2):
            add('Cone', (0.5, 0.36, 0.36), at(s_ * (w / 2 - 0.4), 0.42, df), OAKD, 'Wood', rot=(0, 0, 90), sides=12, top=0.6, name=name + 'Foot')
        if pillows and w > 4:
            add('Ball', (1.5, 1.4, 0.6), at(s_ * (w / 2 - 1.3), 2.5, -0.55), pillows[(s_ + 1) // 2], 'Fabric', rot=(-14, yaw, s_ * 9), name=name + 'Pillow')


# ================================================================ THE PARLOUR (Ren's front room, party of 1955)
X1, W1, D1, H1 = 500.0, 28.0, 22.0, 12.0
shell(X1, W1, D1, H1, (206, 226, 206), (150, 98, 60), 'Par', wmat='Wallpaper', low=(250, 246, 236))
B, Fr, L, Rr = (On(X1, W1, D1, q) for q in 'BFLR')
B.window(8.4, 5.6, 0, 7.0, None, name='ParWin')                                                       # only the view and the sill: the frame, glass and curtains are the prop 'par_window' (it rattles)
parts[:] = [p for p in parts if p.get('name') not in ('ParWinFrame', 'ParWinBar', 'ParWinGlass')]
soft_rug(X1, -0.5, 13.0, 11.0, ((190, 62, 66), (250, 236, 206), (90, 140, 136), (250, 236, 206)))
fx = -W1 / 2                                                                                        # the fireplace, left wall
L.box(6.4, 5.2, 1.3, 0, 2.8, 0.0, (178, 92, 76), 'Brick', 'ParFire'), L.box(3.4, 3.0, 0.2, 0, 1.9, 1.24, (34, 28, 28), 'SmoothPlastic', 'ParHearthDark'), L.box(7.4, 0.4, 1.9, 0, 5.5, 0.0, WHITE, 'Wood', 'ParMantel'), L.box(7.0, 0.3, 2.6, 0, 0.34, 0.0, (150, 150, 146), 'Concrete', 'ParHearth')
for s_ in (-1, 1):
    L.box(0.9, 5.0, 1.6, s_ * 3.0, 2.8, 0.0, WHITE, 'Wood', 'ParFirePost')
for k in range(3):
    add('Cylinder', (2.4, 0.5, 0.5), L.P(0, 0.76 + (0.44 if k == 2 else 0), 1.9 - 0.3 * (k % 2) * 1 - (0.1 if k == 2 else 0)), (110, 74, 48), 'Wood', rot=(0, 90 + (k - 1) * 9, 0), name='ParLog')
for k in range(5):
    add('Flame', (0.7 - 0.08 * abs(k - 2), 1.5 - 0.3 * abs(k - 2), 0.4), L.P(-0.9 + k * 0.45, 1.75 - 0.12 * abs(k - 2), 1.75), ((255, 150, 40), (255, 206, 80))[k % 2], 'Neon', noShadow=True, name='ParFlame')
add('Block', (0.2, 0.2, 0.2), L.P(0, 2.0, 3.0), (255, 170, 90), transp=1, name='ParFireGlow', light={'color': [255, 160, 80], 'i': 7, 'r': 13})
L.clock(0, 8.6, 1.1, (150, 98, 56), 3, 0)
for u, c in ((-2.9, (90, 140, 136)), (2.9, (226, 74, 84))):
    q = L.P(u, 5.7, 0.95)
    turned(q[0], 5.7, q[2], 0.8, 1.2, c, VASE, name='ParVase'), flowers(q[0], 6.7, q[2], [(255, 250, 250), PINK, (250, 130, 160), (255, 214, 90)], 12, 0.95, 'ParVaseFl')
for u, w, h, im in ((-4.9, 1.7, 2.1, 'room2.png'), (4.9, 1.7, 2.1, 'calendar_pic.png')):
    L.pic(w, h, u, 7.2, im, GOLD, name='ParPic')
sofa(X1 + 9.6, -1.0, 8.0, (90, 140, 136), 90, 'ParSofa'), sofa(X1 - 9.4, -7.4, 3.6, (226, 150, 90), 225, 'ParChair', None)
for z, c in ((-6.6, (206, 90, 80)), (4.8, (240, 196, 90))):                                          # side tables and lamps by the sofa
    turned(X1 + 11.2, 0.2, z, 2.4, 2.4, OAK, [[0, -0.5], [0.36, -0.5], [0.3, -0.42], [0.08, -0.34], [0.07, 0.38], [0.5, 0.42], [0.5, 0.5], [0, 0.5]], 'Wood', 'ParSide'), lamp2(X1 + 11.2, 2.6, z, 2.3, base=c, name='ParLamp')
bz = D1 / 2 - 1.3                                                                                    # the sideboard under the back window's left: the radio stands here
add('Block', (5.6, 2.6, 1.9), (X1 - 9.8, 1.9, bz), OAK, 'Wood', name='ParBoard'), add('Block', (6.0, 0.22, 2.2), (X1 - 9.8, 3.31, bz), OAKD, 'Wood', name='ParBoardTop'), add('Block', (5.4, 0.5, 1.7), (X1 - 9.8, 0.42, bz), OAKD, 'Wood', name='ParBoardFoot')
for k in range(3):
    add('Block', (1.66, 2.0, 0.08), (X1 - 11.6 + k * 1.8, 1.95, bz - 0.98), (190, 138, 90), 'Wood', name='ParBoardDoor'), add('Ball', (0.18, 0.18, 0.18), (X1 - 11.6 + k * 1.8 + 0.6, 2.1, bz - 1.08), GOLD, 'Gold', name='ParBoardKnob')
B.pic(2.6, 2.0, 9.8, 7.8, 'room3.png', GOLD, name='ParPicB')
bx = X1 + 10.0                                                                                       # the bookcase, right of the window
for y in (0.4, 2.3, 4.2, 6.1, 8.0):
    add('Block', (5.4, 0.2, 1.4), (bx, y, D1 / 2 - 0.75), OAK, 'Wood', name='ParShelf')
for s_ in (-1, 1):
    add('Block', (0.24, 8.0, 1.44), (bx + s_ * 2.8, 4.2, D1 / 2 - 0.75), OAK, 'Wood', name='ParShelfSide')
add('Block', (5.5, 7.8, 0.1), (bx, 4.2, D1 / 2 - 0.09), OAKD, 'Wood', name='ParShelfBack')
for y in (0.5, 2.4, 4.3, 6.2):
    books(bx - 2.6, y, D1 / 2 - 0.8, 14 if y != 4.3 else 7, 'ParBook', h=1.5)
turned(bx + 1.4, 4.3, D1 / 2 - 0.8, 1.0, 1.3, (226, 74, 84), VASE, name='ParShelfVase'), turned(bx - 1.0, 8.1, D1 / 2 - 0.8, 1.2, 1.3, (240, 200, 90), VASE, name='ParShelfVase'), plant(bx + 1.4, D1 / 2 - 0.8, 1.9, name='ParShelfPlant', y0=8.1, s=0.6)
Fr.door(8.0, (250, 246, 236), name='ParDoor'), Fr.window(5.0, 5.0, -4.4, 6.6, (226, 74, 84), name='ParWinF', pattern=(240, 110, 112))
add('Block', (3.6, 1.9, 1.5), (X1 + 2.6, 1.35, -D1 / 2 + 1.0), OAK, 'Wood', name='ParConsole'), add('Block', (3.9, 0.2, 1.7), (X1 + 2.6, 2.4, -D1 / 2 + 1.0), OAKD, 'Wood', name='ParConsole')
turned(X1 + 1.6, 2.5, -D1 / 2 + 1.0, 0.8, 1.0, (120, 176, 190), VASE, name='ParConVase'), flowers(X1 + 1.6, 3.3, -D1 / 2 + 1.0, [(255, 214, 90), (250, 120, 150), (255, 250, 250)], 12, 0.95, 'ParConFl')
add('Block', (1.5, 0.5, 1.0), (X1 + 3.4, 2.75, -D1 / 2 + 1.0), (30, 30, 36), 'Shiny', name='ParPhone'), add('Cylinder', (1.7, 0.34, 0.34), (X1 + 3.4, 3.2, -D1 / 2 + 1.0), (30, 30, 36), 'Shiny', name='ParPhone'), add('Cylinder', (0.1, 0.7, 0.7), (X1 + 3.4, 2.86, -D1 / 2 + 1.5), CREAMY, 'Shiny', rot=(0, 90, 0), name='ParPhoneDial')
for k in range(6):                                                                                   # the chandelier
    a = k * math.pi / 3
    add('Cylinder', (1.7, 0.1, 0.1), (X1 + math.cos(a) * 0.85, 10.0, math.sin(a) * 0.85), GOLD, 'Gold', rot=(0, -math.degrees(a), 0), name='ParChand'), add('Lathe', (0.7, 0.6, 0.7), (X1 + math.cos(a) * 1.7, 10.3, math.sin(a) * 1.7), (255, 236, 190), 'Neon', profile=[[0, -0.5], [0.3, -0.4], [0.5, 0.2], [0.36, 0.5], [0, 0.5]], name='ParChandBulb', noShadow=True)
add('Cylinder', (2.4, 0.12, 0.12), (X1, 11.1, 0), GOLD, 'Gold', rot=(0, 0, 90), name='ParChand'), add('Ball', (0.6, 0.6, 0.6), (X1, 10.0, 0), GOLD, 'Gold', name='ParChand', light={'color': [255, 226, 176], 'i': 16, 'r': 26})
plant(X1 - 12.4, -2.0 - 8.0 + 14.6, 4.4, (90, 140, 136), 'ParPlant'), plant(X1 + 12.4, -9.4, 4.2, (226, 150, 90), 'ParPlant')

# ================================================================ REN'S BEDROOM
X2, W2, D2, H2 = 560.0, 24.0, 20.0, 11.0
shell(X2, W2, D2, H2, (176, 208, 232), (166, 116, 74), 'Bed', low=(250, 246, 236), rail=3.0)
B, Fr, L, Rr = (On(X2, W2, D2, q) for q in 'BFLR')
bx, bz = X2 - 6.0, 5.4
soft_rug(X2 + 1.0, -2.2, 9.0, 7.0, ((250, 206, 90), (90, 150, 200), (250, 238, 210), (226, 74, 84)), 'BedRug')
add('Block', (5.2, 0.7, 8.6), (bx, 1.2, bz), OAK, 'Wood', name='BedFrame'), add('Block', (5.0, 0.9, 8.4), (bx, 1.95, bz), (250, 250, 248), 'Fabric', name='BedMattress')
for z, h in ((bz + 4.3, 5.4), (bz - 4.3, 3.4)):                                                       # head and foot boards with posts
    add('Block', (5.2, h - 1.4, 0.3), (bx, 0.6 + (h - 1.4) / 2 + 0.4, z), OAK, 'Wood', name='BedBoard')
    for s_ in (-1, 1):
        add('Cylinder', (h, 0.46, 0.46), (bx + s_ * 2.7, 0.2 + h / 2, z), OAKD, 'Wood', rot=(0, 0, 90), name='BedPost'), add('Ball', (0.62, 0.62, 0.62), (bx + s_ * 2.7, h + 0.4, z), OAKD, 'Wood', name='BedPost')
QC = [(226, 74, 84), (250, 206, 90), (90, 150, 200), (250, 246, 236), (110, 170, 120), (240, 150, 90)]
for i in range(6):                                                                                   # a patchwork quilt hanging over both sides
    for j in range(5):
        add('Block', (1.06, 0.2, 1.1), (bx - 2.66 + i * 1.064, 2.47, bz - 3.6 + j * 1.1), QC[(i * 2 + j * 3) % 6], 'Fabric', name='BedQuilt')
for s_ in (-1, 1):
    for j in range(5):
        add('Block', (0.17, 1.2, 1.1), (bx + s_ * 3.27, 1.925, bz - 3.6 + j * 1.1), QC[(j * 2 + (s_ + 1) + 1) % 6], 'Fabric', name='BedQuiltSide')
add('Ball', (4.0, 1.1, 2.1), (bx, 2.85, bz + 3.0), (255, 255, 253), 'Fabric', name='BedPillow')
nx, nz = X2 - 0.5, 8.4                                                                               # nightstand: lamp, books, a glass
add('Block', (2.4, 2.2, 2.0), (nx, 1.4, nz), OAK, 'Wood', name='BedStand'), add('Block', (2.6, 0.18, 2.2), (nx, 2.55, nz), OAKD, 'Wood', name='BedStand')
for y in (1.0, 1.9):
    add('Block', (2.0, 0.76, 0.08), (nx, y, nz - 1.03), (190, 138, 90), 'Wood', name='BedStandDrawer'), add('Ball', (0.18, 0.18, 0.18), (nx, y, nz - 1.12), GOLD, 'Gold', name='BedStandKnob')
lamp2(nx + 0.6, 2.64, nz + 0.3, 2.0, base=(226, 74, 84), i=8, name='BedLamp', s=0.9)
B.window(5.0, 4.8, -4.6, 6.4, (90, 150, 200), name='BedWin', pattern=(120, 176, 216)), B.pic(2.6, 3.4, 6.0, 7.6, 'poster_moon.png', (250, 246, 236), name='BedPoster')
Rr.box(1.5, 6.24, 0.14, 4.6, 3.9, 0.12, (150, 104, 62), 'Wood', 'BedGrowBack'), Rr.box(1.38, 5.75, 0.03, 4.6, 3.95, 0.27, (232, 196, 138), name='BedGrow', text={'text': '', 'bg': [232, 196, 138], 'image': A_ + 'growth.png'})   # seventy years of "11"
Rr.box(5.2, 7.4, 2.2, -2.2, 3.9, 0.12, (250, 246, 236), 'Wood', 'BedRobe'), Rr.box(5.6, 0.3, 2.5, -2.2, 7.7, 0.12, OAK, 'Wood', 'BedRobeTop')
for s_ in (-1, 1):
    Rr.box(2.3, 6.4, 0.1, -2.2 + s_ * 1.25, 4.0, 2.32, (226, 236, 242), 'Wood', 'BedRobeDoor'), add('Ball', (0.24, 0.24, 0.24), Rr.P(-2.2 + s_ * 0.36, 4.0, 2.5), GOLD, 'Gold', name='BedRobeKnob')
q = Rr.P(-2.2, 7.85, 1.3)
add('Block', (2.0, 1.2, 1.6), (q[0], 8.45, q[2] - 0.9), (200, 150, 96), 'Wood', name='BedBox'), turned(q[0], 7.85, q[2] + 1.2, 1.3, 1.3, (226, 74, 84), CAN, name='BedDrum')
for s_ in (0.06, 1.24):
    add('Torus', (1.34, 1.34, 1.34), (q[0], 7.85 + s_, q[2] + 1.2), GOLD, 'Gold', rot=(90, 0, 0), tube=0.05, name='BedDrumRim')
add('Block', (1.6, 3.4, 7.0), (X2 - W2 / 2 + 0.95, 1.9, -4.4), OAK, 'Wood', name='BedToyShelf'), add('Block', (1.9, 0.2, 7.3), (X2 - W2 / 2 + 1.0, 3.7, -4.4), OAKD, 'Wood', name='BedToyShelf')
for i in range(2):
    for j in range(3):
        add('Block', (0.1, 1.36, 2.1), (X2 - W2 / 2 + 1.78, 1.1 + i * 1.6, -6.7 + j * 2.3), [(70, 50, 40), QC[(i + j) % 6]][(i + j) % 2], 'Fabric', name='BedToyBin')
tx = X2 - W2 / 2 + 1.0                                                                               # toys: blocks, a robot, a teddy, a ball
for k, (dy, dz, c) in enumerate(((0, 0, QC[0]), (0, 0.8, QC[2]), (0.7, 0.4, QC[1]))):
    add('Block', (0.7, 0.7, 0.7), (tx, 4.15 + dy, -7.2 + dz), c, 'Wood', name='BedBlock')
add('Block', (0.9, 1.1, 1.1), (tx, 4.65, -4.9), (150, 160, 172), 'Metal', name='BedRobot'), add('Block', (0.8, 0.7, 0.8), (tx, 5.55, -4.9), (176, 186, 198), 'Metal', name='BedRobot'), add('Cylinder', (0.5, 0.08, 0.08), (tx, 6.1, -4.9), GOLD, 'Gold', rot=(0, 0, 90), name='BedRobot'), add('Ball', (0.2, 0.2, 0.2), (tx, 6.4, -4.9), (226, 74, 84), name='BedRobot')
for s_ in (-1, 1):
    add('Ball', (0.1, 0.2, 0.2), (tx + 0.42, 5.6, -4.9 + s_ * 0.18), (255, 220, 90), 'Neon', name='BedRobotEye'), add('Block', (0.4, 0.36, 0.4), (tx, 3.98, -4.9 + s_ * 0.3), (110, 120, 132), 'Metal', name='BedRobot'), add('Block', (0.36, 0.9, 0.26), (tx, 4.7, -4.9 + s_ * 0.7), (176, 186, 198), 'Metal', name='BedRobot')
TED = (176, 122, 74)
add('Ball', (1.1, 1.3, 1.2), (tx, 4.4, -2.5), TED, 'Fabric', name='BedTeddy'), add('Ball', (1.0, 0.95, 1.05), (tx + 0.04, 5.4, -2.5), TED, 'Fabric', name='BedTeddy'), add('Ball', (0.4, 0.4, 0.5), (tx + 0.46, 5.26, -2.5), (226, 186, 136), 'Fabric', name='BedTeddy'), add('Ball', (0.14, 0.14, 0.18), (tx + 0.66, 5.34, -2.5), (40, 30, 28), 'Shiny', name='BedTeddy')
for s_ in (-1, 1):
    add('Ball', (0.36, 0.44, 0.44), (tx, 5.82, -2.5 + s_ * 0.42), TED, 'Fabric', name='BedTeddy'), add('Ball', (0.12, 0.14, 0.14), (tx + 0.48, 5.56, -2.5 + s_ * 0.2), (30, 24, 24), 'Shiny', name='BedTeddy'), add('Ball', (0.8, 0.44, 0.44), (tx + 0.4, 4.06, -2.5 + s_ * 0.44), TED, 'Fabric', name='BedTeddy'), add('Ball', (0.6, 0.4, 0.8), (tx + 0.24, 4.7, -2.5 + s_ * 0.6), TED, 'Fabric', rot=(s_ * 30, 0, 0), name='BedTeddy')
Fr.door(6.0, (250, 246, 236), name='BedDoor')
add('Block', (5.0, 0.24, 2.4), (X2 - 5.0, 3.1, -D2 / 2 + 1.4), OAK, 'Wood', name='BedDesk')
for x in (-7.2, -2.8):
    for z in (0.5, 2.3):
        add('Cylinder', (2.8, 0.24, 0.24), (X2 + x, 1.6, -D2 / 2 + z), OAKD, 'Wood', rot=(0, 0, 90), name='BedDeskLeg')
nice_chair(X2 - 5.0, -5.6, 0, (90, 150, 200), 'BedChair')
Fr.pic(2.8, 2.2, -5.0, 6.8, 'calendar_pic.png', (250, 246, 236), name='BedPicF')
books(X2 - 7.2, 3.22, -D2 / 2 + 1.0, 7, 'BedDeskBook'), turned(X2 - 3.4, 3.22, -D2 / 2 + 1.2, 0.7, 0.9, (240, 150, 90), CAN, name='BedPencils')
for k in range(5):
    add('Cylinder', (1.0, 0.09, 0.09), (X2 - 3.4 + math.cos(k * 1.3) * 0.16, 4.3, -D2 / 2 + 1.2 + math.sin(k * 1.3) * 0.16), QC[k], rot=(0, k * 70, 80), name='BedPencil')
add('Lathe', (2.4, 0.9, 2.4), (X2, H2 - 0.25, -1.0), (255, 244, 220), 'Neon', profile=[[0, -0.5], [0.3, -0.42], [0.46, -0.1], [0.5, 0.5], [0, 0.5]], name='BedCeilLamp', light={'color': [255, 236, 206], 'i': 16, 'r': 24})

# ================================================================ MISS BELL'S CLASSROOM
X3, W3, D3, H3 = 620.0, 32.0, 24.0, 12.0
shell(X3, W3, D3, H3, (252, 236, 206), (196, 154, 104), 'Cls', low=(96, 170, 170), rail=3.4)
B, Fr, L, Rr = (On(X3, W3, D3, q) for q in 'BFLR')
B.box(13.0, 5.6, 0.2, 0, 6.6, 0.0, (150, 98, 56), 'Wood', 'ClsBoardFrame'), B.box(12.4, 5.0, 0.06, 0, 6.6, 0.2, (36, 84, 66), name='ClsBoard'), B.box(12.36, 4.96, 0.02, 0, 6.6, 0.265, (36, 84, 66), name='ClsChalk', text={'text': '', 'bg': [36, 84, 66], 'image': A_ + 'chalk.png'}), B.box(12.6, 0.16, 0.5, 0, 3.86, 0.2, (150, 98, 56), 'Wood', 'ClsTray')
for k in range(5):
    B.box(0.5, 0.12, 0.12, -4.0 + k * 0.8, 4.0, 0.36, [(255, 255, 255), (255, 190, 205), (190, 226, 255), (255, 236, 150), (200, 240, 190)][k], name='ClsChalkStick')
for k, ch in enumerate('ABCDEFGHIJKLM'):
    B.box(1.1, 1.1, 0.05, -7.8 + k * 1.3, 10.6, 0.02, [(236, 90, 100), (250, 200, 80), (90, 170, 210), (110, 190, 130), (170, 120, 210)][k % 5], name='ClsLetter', text={'text': ch, 'color': [255, 255, 255], 'bg': [(236, 90, 100), (250, 200, 80), (90, 170, 210), (110, 190, 130), (170, 120, 210)][k % 5], 'size': 420})
B.clock(-11.4, 8.4, 1.0, (60, 62, 70), 9, 15), B.pic(2.8, 3.7, 11.4, 7.2, 'poster85.png', (40, 40, 60), name='ClsPoster')
add('Block', (7.0, 0.3, 3.0), (X3, 2.88, 7.2), OAK, 'Wood', name='ClsDesk'), add('Block', (6.6, 2.4, 0.2), (X3, 1.55, 5.9), OAKD, 'Wood', name='ClsDeskFront')
for s_ in (-1, 1):
    add('Block', (1.8, 2.5, 2.6), (X3 + s_ * 2.4, 1.46, 7.3), OAK, 'Wood', name='ClsDeskSide')
apple = [[0, -0.42], [0.2, -0.5], [0.42, -0.34], [0.5, 0.06], [0.4, 0.4], [0.18, 0.5], [0, 0.34]]
turned(X3 - 2.7, 3.03, 6.7, 0.6, 0.56, (214, 36, 46), apple, name='ClsApple'), add('Cylinder', (0.24, 0.05, 0.05), (X3 - 2.7, 3.64, 6.7), (90, 60, 40), rot=(0, 0, 80), name='ClsAppleStem')
BB = (36, 38, 48)                                                                                    # her boombox
add('Block', (3.0, 1.5, 0.8), (X3 + 1.9, 3.78, 7.7), BB, 'Shiny', name='ClsBoom'), add('Torus', (2.4, 1.0, 1.2), (X3 + 1.9, 4.5, 7.7), (200, 204, 212), 'Metal', arc=180, tube=0.04, name='ClsBoom')
for s_ in (-1, 1):
    add('Cylinder', (0.08, 1.1, 1.1), (X3 + 1.9 + s_ * 0.86, 3.7, 7.27), (200, 204, 212), 'Metal', rot=(0, 90, 0), name='ClsBoom'), add('Cylinder', (0.1, 0.86, 0.86), (X3 + 1.9 + s_ * 0.86, 3.7, 7.25), (24, 24, 28), rot=(0, 90, 0), name='ClsBoom'), add('Ball', (0.3, 0.3, 0.12), (X3 + 1.9 + s_ * 0.86, 3.7, 7.19), (240, 60, 150), name='ClsBoom')
add('Block', (0.5, 0.5, 0.06), (X3 + 1.9, 3.6, 7.27), (60, 230, 230), 'Neon', name='ClsBoom')
for k in range(7):
    add('Block', (0.3, 0.08, 0.05), (X3 + 1.0 + k * 0.3, 4.4, 7.27), [(110, 240, 120), (250, 220, 80), (250, 80, 90)][min(2, k // 3)], 'Neon', name='ClsBoom')
for z in (-1.0, -6.4):                                                                               # pupils' desks: lift-top desks, books, chairs (they face the board)
    for x in (-9.0, -3.0, 3.0, 9.0):
        c = QC[(int((x + 9) / 6) + (2 if z < -3 else 0)) % 6]
        add('Block', (3.4, 0.24, 2.2), (X3 + x, 2.72, z), (226, 180, 126), 'Wood', name='ClsPDesk'), add('Block', (3.2, 0.6, 2.0), (X3 + x, 2.3, z), c, name='ClsPDesk')
        for sx in (-1, 1):
            for sz in (-1, 1):
                add('Cylinder', (2.0, 0.18, 0.18), (X3 + x + sx * 1.4, 1.2, z + sz * 0.8), (120, 126, 136), 'Metal', rot=(0, 0, 90), name='ClsPLeg')
        add('Block', (1.1, 0.16, 0.8), (X3 + x + 0.8, 2.92, z + 0.2), QC[(int((x + 9) / 6) + 3) % 6], name='ClsPBook'), add('Block', (0.9, 0.03, 1.1), (X3 + x - 0.5, 2.855, z), (255, 253, 246), rot=(0, 12, 0), name='ClsPPaper'), add('Cylinder', (0.8, 0.07, 0.07), (X3 + x - 0.4, 2.91, z - 0.2), (250, 200, 60), rot=(0, 30, 0), name='ClsPPencil')
        nice_chair(X3 + x, z - 2.7, 180, c, 'ClsChair')
for u in (-6.0, 4.0):
    L.window(6.0, 5.2, u, 6.8, None, name='ClsWin')
Rr.box(12.0, 3.6, 1.5, -2.0, 2.0, 0.12, OAK, 'Wood', 'ClsCubby')
for i in range(2):
    for j in range(6):
        Rr.box(1.7, 1.46, 0.06, -7.0 + j * 1.98, 1.1 + i * 1.74, 1.62, (70, 50, 40), name='ClsCubbyDark'), Rr.box(1.2, 0.9 + 0.2 * (j % 2), 0.12, -7.0 + j * 1.98, 0.9 + i * 1.74, 1.66, QC[(i * 2 + j) % 6], 'Fabric', 'ClsBag')
q = Rr.P(-6.4, 3.8, 0.9)
add('Ball', (1.7, 1.7, 1.7), (q[0], 5.2, q[2]), (80, 156, 210), 'Shiny', name='ClsGlobe'), turned(q[0], 3.8, q[2], 1.1, 0.5, OAKD, [[0, -0.5], [0.5, -0.5], [0.4, -0.2], [0.1, 0.0], [0.1, 0.5], [0, 0.5]], 'Wood', 'ClsGlobeFoot'), add('Torus', (1.95, 1.95, 1.95), (q[0], 5.2, q[2]), GOLD, 'Gold', rot=(0, 0, 60), arc=200, tube=0.03, name='ClsGlobeRing')
for k in range(6):
    a, b = k * 2.1, math.sin(k * 1.9) * 0.6
    add('Ball', (0.8, 0.6, 0.8), (q[0] + math.cos(a) * math.cos(b) * 0.52, 5.2 + math.sin(b) * 0.52, q[2] + math.sin(a) * math.cos(b) * 0.52), (110, 180, 100), name='ClsGlobeLand')
books(Rr.P(0, 0, 0.9)[0], 3.8, -1.0, 12, 'ClsBook', axis='z', h=1.4), plant(Rr.P(3.2, 0, 0.9)[0], 3.2, 2.4, (236, 90, 100), 'ClsPlant', y0=3.8, s=0.8)
for k in range(6):                                                                                   # kids' drawings pegged on a string
    c = [(255, 246, 226), (226, 244, 255), (255, 232, 238)][k % 3]
    Rr.box(1.7, 1.3, 0.04, -7.0 + k * 2.3, 8.2 + 0.1 * (k % 2), 0.06, c, name='ClsArt', rot=(-4, 3, -2)[k % 3]), add('Ball', (0.6, 0.6, 0.04), Rr.P(-7.0 + k * 2.3 - 0.3, 8.3, 0.13), QC[k], rot=(0, 90, 0), name='ClsArtBlob'), Rr.box(0.7, 0.24, 0.03, -7.0 + k * 2.3 + 0.3, 7.95, 0.11, QC[(k + 2) % 6], name='ClsArtLine')
Rr.box(15.0, 0.05, 0.05, -1.2, 8.95, 0.05, (250, 250, 250), name='ClsString')
Fr.door(11.0, (96, 170, 170), name='ClsDoor', glass=True)
Fr.box(11.0, 4.4, 0.16, -3.0, 7.0, 0.0, (150, 98, 56), 'Wood', 'ClsPinFrame'), Fr.box(10.6, 4.0, 0.06, -3.0, 7.0, 0.16, (222, 180, 126), 'Burlap', 'ClsPin')
for k in range(9):
    Fr.box(1.5, 1.2, 0.03, -7.2 + (k % 5) * 2.1 + (k // 5) * 0.9, 7.9 - (k // 5) * 1.8, 0.225, [(255, 255, 250), (250, 220, 120), (170, 220, 240), (250, 180, 200)][k % 4], name='ClsNote', rot=(3, -4, 2, 5, -2)[k % 5])
for x in (-8.0, 8.0):
    add('Block', (6.0, 0.3, 1.4), (X3 + x, H3 - 0.2, -2.0), (250, 250, 250), name='ClsTube'), add('Block', (5.8, 0.1, 1.1), (X3 + x, H3 - 0.38, -2.0), (255, 252, 240), 'Neon', name='ClsTubeLit', light={'color': [255, 246, 226], 'i': 12, 'r': 24})
soft_rug(X3, 3.0, 9.0, 3.0, ((236, 90, 100), (250, 206, 90)), 'ClsRug')

# ================================================================ MRS. DUFFY'S KITCHEN
X4, W4, D4, H4 = 680.0, 24.0, 20.0, 11.0
shell(X4, W4, D4, H4, (255, 238, 178), (246, 244, 236), 'Duf', fmat='SmoothPlastic', low=(150, 206, 180), rail=3.4)
for i in range(12):
    for j in range(10):
        if (i + j) % 2:
            add('Block', (1.99, 0.04, 1.99), (X4 - 11 + i * 2, 0.21, -9 + j * 2), (110, 180, 160), 'Shiny', name='DufTile')
B, Fr, L, Rr = (On(X4, W4, D4, q) for q in 'BFLR')
MINT, MINTD, TOPC = (126, 200, 180), (96, 170, 152), (250, 246, 238)


def counter(x0, x1, z, drawers=()):
    n = max(1, round((x1 - x0) / 2.2))
    add('Block', (x1 - x0, 2.7, 2.1), ((x0 + x1) / 2, 1.75, z), MINT, 'Wood', name='DufCab'), add('Block', (x1 - x0 + 0.1, 0.26, 2.4), ((x0 + x1) / 2, 3.23, z - 0.1), TOPC, 'Shiny', name='DufTop'), add('Block', (x1 - x0, 0.3, 1.9), ((x0 + x1) / 2, 0.35, z + 0.05), (70, 90, 86), name='DufToe')
    w = (x1 - x0) / n
    for k in range(n):
        x = x0 + (k + 0.5) * w
        if k in drawers:
            for y in (0.95, 1.8, 2.62):
                add('Block', (w - 0.24, 0.7, 0.08), (x, y, z - 1.08), MINTD, 'Wood', name='DufDrawer'), add('Cylinder', (0.7, 0.1, 0.1), (x, y, z - 1.2), GOLD, 'Gold', name='DufPull')
        else:
            add('Block', (w - 0.24, 2.3, 0.08), (x, 1.78, z - 1.08), MINTD, 'Wood', name='DufCabDoor'), add('Cylinder', (0.7, 0.1, 0.1), (x + w * 0.34, 2.3, z - 1.2), GOLD, 'Gold', rot=(0, 0, 90), name='DufPull')


zb = D4 / 2 - 1.25
counter(X4 - 7.0, X4 + 4.4, zb, (0, 4))
B.window(5.2, 4.4, 1.4, 6.5, (250, 120, 130), name='DufWin', pattern=(255, 250, 246))
sx = X4 - 1.4                                                                                        # the sink under the window
add('Block', (2.8, 0.12, 1.5), (sx, 3.4, zb - 0.1), (226, 230, 236), 'Metal', name='DufSink'), add('Block', (2.4, 0.04, 1.1), (sx, 3.47, zb - 0.1), (120, 126, 136), 'Metal', name='DufSinkIn')
add('Cylinder', (1.1, 0.16, 0.16), (sx, 3.95, zb + 0.66), (206, 210, 218), 'Metal', rot=(0, 0, 90), name='DufTap'), add('Torus', (0.8, 0.8, 0.9), (sx, 4.48, zb + 0.26), (206, 210, 218), 'Metal', rot=(0, 90, 0), arc=180, tube=0.1, name='DufTap')
for k, (x, c) in enumerate(((-6.2, (226, 74, 84)), (-5.2, (250, 206, 90)), (-4.3, (90, 150, 200)))):      # canisters, a toaster, seedlings
    turned(X4 + x, 3.36, zb + 0.2, 0.96 - k * 0.12, 1.3 - k * 0.2, c, CAN, name='DufCanister'), turned(X4 + x, 4.66 - k * 0.2, zb + 0.2, 0.9 - k * 0.12, 0.26, OAK, CAN, 'Wood', 'DufCanLid')
for k in range(3):
    turned(X4 + 1.6 + k * 1.0, 3.36, zb + 0.3, 0.8, 0.7, (200, 104, 74), POT, 'Concrete', 'DufSeedPot')
    FOLIAGE.append({'kind': 'bouquet', 'leaves': [[round(X4 + 1.6 + k * 1.0, 3), 3.98, round(zb + 0.3, 3), j * 97 + k * 40, 10 + 14 * (j % 3), 0.62 - 0.05 * j, 0.24, LEAFY[j % 3]] for j in range(6)]})
ST = X4 - 9.0                                                                                        # the enamel range with a hood
add('Block', (3.8, 3.1, 2.3), (ST, 1.75, zb), (252, 252, 250), 'Shiny', name='DufStove'), add('Block', (3.8, 1.3, 0.3), (ST, 3.9, zb + 1.0), (252, 252, 250), 'Shiny', name='DufStoveBack'), add('Block', (3.0, 1.6, 0.1), (ST, 1.7, zb - 1.17), (70, 74, 84), 'Shiny', name='DufOven'), add('Cylinder', (2.8, 0.14, 0.14), (ST, 2.75, zb - 1.32), (206, 210, 218), 'Metal', name='DufOvenBar')
for i in (-1, 1):
    for j in (-1, 1):
        add('Cylinder', (0.08, 1.2, 1.2), (ST + i * 0.9, 3.34, zb + j * 0.52 - 0.1), (50, 52, 60), 'Metal', rot=(0, 0, 90), name='DufBurner')
    add('Cylinder', (0.12, 0.4, 0.4), (ST + i * 1.3, 3.0, zb - 1.2), (226, 74, 84), 'Shiny', rot=(0, 90, 0), name='DufKnob')
turned(ST - 0.9, 3.38, zb + 0.4, 1.4, 1.1, (226, 74, 84), [[0, -0.5], [0.44, -0.5], [0.5, -0.3], [0.44, 0.2], [0.2, 0.44], [0.08, 0.5], [0, 0.5]], name='DufKettle'), add('Torus', (1.0, 1.0, 1.2), (ST - 0.9, 4.4, zb + 0.4), (40, 40, 46), arc=180, tube=0.07, name='DufKettle'), add('Cone', (0.8, 0.3, 0.3), (ST - 0.15, 4.0, zb + 0.4), (226, 74, 84), 'Shiny', rot=(0, 0, 40), sides=12, top=0.5, name='DufKettle')
add('Lathe', (4.4, 1.7, 3.0), (ST, 8.3, zb), MINTD, profile=[[0.5, -0.5], [0.5, -0.36], [0.24, 0.5], [0, 0.5], [0, -0.42]], name='DufHood'), add('Block', (1.6, 2.2, 1.4), (ST, 10.1, zb + 0.3), MINTD, name='DufHood')
FR = X4 + 6.4                                                                                        # the round-shouldered fridge
add('Extrude', (3.4, 1, 1), (FR, 0.3, zb), (250, 120, 130), 'Shiny', rot=(0, 0, 0), profile=[[-1.1, 0], [1.1, 0], [1.1, 6.6], [0.8, 7.1], [-0.8, 7.1], [-1.1, 6.6]], bevel=0.2, name='DufFridge'), add('Block', (3.5, 0.06, 0.1), (FR, 5.1, zb - 1.28), (200, 80, 90), name='DufFridgeLine')
for y, h in ((5.9, 0.9), (3.6, 1.6)):
    add('Cylinder', (h, 0.16, 0.16), (FR - 1.3, y, zb - 1.36), (226, 230, 236), 'Metal', rot=(0, 0, 90), name='DufFridgePull')
for k in range(5):                                                                                   # seed packets held by magnets
    add('Block', (0.6, 0.8, 0.03), (FR - 0.7 + (k % 3) * 0.72, 4.3 - (k // 3) * 1.1, zb - 1.315), QC[k], rot=(0, 0, (k - 2) * 4), name='DufPacket'), add('Ball', (0.26, 0.26, 0.04), (FR - 0.7 + (k % 3) * 0.72, 4.3 - (k // 3) * 1.1, zb - 1.34), QC[(k + 2) % 6], name='DufPacketFl')
B.box(5.6, 3.0, 1.2, 6.8, 8.0, 0.0, MINT, 'Wood', 'DufWallCab') if False else None
add('Block', (3.3, 2.6, 1.3), (X4 + 10.0, 8.2, D4 / 2 - 0.7), MINT, 'Wood', name='DufWallCab'), counter(X4 + 8.2, X4 + 11.8, zb)
add('Block', (3.1, 2.4, 0.08), (X4 + 10.0, 8.2, D4 / 2 - 1.39), MINTD, 'Wood', name='DufWallCabDoor')
turned(X4 + 9.4, 3.36, zb, 1.2, 1.0, (250, 246, 238), [[0, -0.5], [0.3, -0.5], [0.5, 0.0], [0.36, 0.4], [0.2, 0.5], [0, 0.5]], name='DufCookie'), turned(X4 + 10.9, 3.36, zb + 0.1, 0.9, 1.4, (90, 150, 200), VASE, name='DufVase'), flowers(X4 + 10.9, 4.5, zb + 0.1, [(250, 206, 90), (255, 250, 250)], 12, 1.0, 'DufVaseFl')
turned(X4 + 1.0, 0.2, -2.0, 6.0, 2.9, TOPC, [[0, -0.5], [0.26, -0.5], [0.22, -0.42], [0.06, -0.34], [0.06, 0.4], [0.5, 0.42], [0.5, 0.5], [0, 0.5]], 'Shiny', 'DufTable'), add('Torus', (6.0, 6.0, 6.0), (X4 + 1.0, 2.98, -2.0), (206, 210, 218), 'Metal', rot=(90, 0, 0), tube=0.016, name='DufTableRim')
nice_chair(X4 + 1.0, 2.2, 0, (250, 120, 130), 'DufChair'), nice_chair(X4 + 1.0, -6.2, 180, (250, 120, 130), 'DufChair')
turned(X4 + 1.8, 3.1, -1.4, 1.3, 1.0, (250, 250, 246), [[0, -0.5], [0.4, -0.5], [0.5, -0.1], [0.4, 0.34], [0.14, 0.44], [0.08, 0.5], [0, 0.5]], name='DufTeapot'), add('Cone', (0.8, 0.3, 0.3), (X4 + 2.6, 3.7, -1.4), (250, 250, 246), 'Shiny', rot=(0, 0, 40), sides=12, top=0.5, name='DufTeapot'), add('Torus', (0.6, 0.7, 0.6), (X4 + 1.14, 3.6, -1.4), (250, 250, 246), 'Shiny', tube=0.12, name='DufTeapot')
for x, z in ((0.0, -3.2), (0.6, -0.4)):
    turned(X4 + x, 3.1, z, 1.1, 0.12, (250, 206, 90), CAN, name='DufSaucer'), turned(X4 + x, 3.2, z, 0.64, 0.5, (250, 250, 246), [[0, -0.5], [0.3, -0.5], [0.5, 0.5], [0.44, 0.5], [0.4, 0.3], [0, 0.3]], name='DufCup')
turned(X4 + 1.4, 3.1, -3.0, 0.7, 1.0, (120, 190, 220), VASE, name='DufTblVase'), flowers(X4 + 1.4, 3.9, -3.0, [(250, 120, 150), (255, 214, 90), (180, 120, 230)], 13, 0.95, 'DufTblFl')
# the left wall: the calendar's nail at (668.15, 8.3, -2.5); a shelf of pots, her garden tools on pegs
L.box(6.6, 0.24, 1.2, -5.0, 8.0, 0.0, OAK, 'Wood', 'DufShelf'), L.box(5.6, 0.3, 0.16, 7.0, 7.6, 0.0, OAK, 'Wood', 'DufPegRail')
for k in range(4):
    q = L.P(-7.4 + k * 1.6, 8.12, 0.6)
    turned(q[0], 8.12, q[2], 1.0, 0.9, [(200, 104, 74), (90, 150, 200), (250, 206, 90), (226, 74, 84)][k], POT, 'Concrete', 'DufShelfPot'), flowers(q[0], 8.7, q[2], [[(250, 120, 150), (196, 140, 240), (255, 206, 90), (240, 90, 100)][k], (255, 250, 250)], 10, 0.9, 'DufShelfFl')
for k in range(4):
    u = 5.0 + k * 1.35
    q = L.P(u, 7.5, 0.3)
    add('Cylinder', (0.4, 0.12, 0.12), (q[0], 7.6, q[2]), OAKD, 'Wood', name='DufPeg')
    if k == 1:
        add('Lathe', (2.0, 0.3, 2.0), (q[0] + 0.22, 6.9, q[2]), (240, 210, 140), 'Burlap', rot=(0, 0, -90), profile=[[0, -0.5], [0.5, -0.5], [0.5, -0.4], [0.28, -0.3], [0.26, 0.5], [0, 0.5]], name='DufHat')
    else:
        add('Cylinder', (1.0, 0.16, 0.16), (q[0] + 0.14, 7.06, q[2]), OAK, 'Wood', rot=(0, 0, 90), name='DufTool'), add('Block', (0.1, 1.1, 0.6), (q[0] + 0.14, 6.05, q[2]), (190, 194, 202), 'Metal', name='DufTool')
Rr.pic(3.0, 2.2, -3.0, 7.2, 'calendar_pic.png', GOLD, name='DufPicR'), Rr.clock(3.4, 7.8, 1.0, (226, 74, 84), 10, 10)
add('Block', (1.5, 5.4, 4.6), (X4 + W4 / 2 - 0.9, 2.9, 0.4), MINT, 'Wood', name='DufHutch') if False else None
Rr.box(5.4, 3.0, 1.6, 0.2, 1.8, 0.12, OAK, 'Wood', 'DufSide'), Rr.box(5.7, 0.2, 1.9, 0.2, 3.4, 0.12, OAKD, 'Wood', 'DufSide')
for s_ in (-1, 1):
    Rr.box(2.4, 2.4, 0.08, 0.2 + s_ * 1.3, 1.85, 1.72, (190, 138, 90), 'Wood', 'DufSideDoor'), add('Ball', (0.2, 0.2, 0.2), Rr.P(0.2 + s_ * 0.36, 2.1, 1.86), GOLD, 'Gold', name='DufSideKnob')
q = Rr.P(-1.2, 3.5, 1.0)
lamp2(q[0], 3.5, q[2], 1.9, base=(250, 206, 90), name='DufLamp', s=0.9), plant(Rr.P(1.6, 0, 1.0)[0], 1.6, 2.2, (226, 74, 84), 'DufPlant', y0=3.5, s=0.7)
Fr.door(8.0, (250, 120, 130), name='DufDoor', glass=True), Fr.window(4.6, 4.2, -2.0, 6.6, (250, 120, 130), name='DufWinF', pattern=(255, 250, 246))
soft_rug(X4 + 8.0, -7.4, 4.2, 2.6, ((250, 120, 130), (255, 246, 226)), 'DufMat')
for x in (-9.6, -8.6):                                                                               # rubber boots by the wall, a watering can
    add('Cylinder', (1.4, 0.66, 0.66), (X4 + x, 0.95, -8.8), (252, 208, 30), 'Shiny', rot=(0, 0, 90), name='DufBoot'), add('Ball', (0.66, 0.56, 1.1), (X4 + x, 0.46, -8.5), (252, 208, 30), 'Shiny', name='DufBoot')
turned(X4 - 5.6, 0.2, -8.6, 1.5, 1.6, (90, 160, 200), CAN, name='DufCan'), add('Cylinder', (1.7, 0.2, 0.2), (X4 - 4.4, 1.3, -8.6), (90, 160, 200), 'Shiny', rot=(0, 0, 36), name='DufCan'), add('Torus', (1.4, 1.4, 1.4), (X4 - 5.9, 1.8, -8.6), (90, 160, 200), 'Shiny', arc=200, tube=0.05, name='DufCan'), add('Cone', (0.4, 0.6, 0.6), (X4 - 3.66, 1.84, -8.6), (90, 160, 200), 'Shiny', rot=(0, 0, 216), sides=14, top=0.4, name='DufCan')
add('Cylinder', (1.5, 0.08, 0.08), (X4 + 1.0, H4 - 0.5, -2.0), (40, 40, 44), 'Metal', rot=(0, 0, 90), name='DufCord'), add('Lathe', (2.8, 1.2, 2.8), (X4 + 1.0, H4 - 1.8, -2.0), (250, 120, 130), 'Shiny', profile=[[0.1, 0.5], [0.2, 0.3], [0.44, -0.2], [0.5, -0.5], [0.47, -0.5], [0.4, -0.18], [0.16, 0.24], [0.06, 0.4]], dside=True, name='DufPendant'), add('Ball', (0.8, 0.8, 0.8), (X4 + 1.0, H4 - 2.0, -2.0), (255, 240, 200), 'Neon', noShadow=True, name='DufBulb', light={'color': [255, 230, 186], 'i': 16, 'r': 24})

# ================================================================ THE BUS STATION
X5, W5, D5, H5 = 780.0, 48.0, 30.0, 15.0
CR5, TL5, DK5 = (244, 236, 218), (52, 120, 130), (44, 50, 60)
add('Block', (W5 + 1.2, 0.4, D5 + 1.2), (X5, 0.0, 0), (232, 226, 212), 'Marble', name='BusFloor'), add('Block', (W5 + 1.2, 0.4, D5 + 1.2), (X5, H5 + 0.4, 0), (236, 230, 218), name='BusCeiling')
for z in (-7.5, 0.0, 7.5):
    add('Block', (W5 - 4, 0.03, 0.5), (X5, 0.21, z), TL5, 'Shiny', name='BusFloorBand')
add('Block', (W5, H5, 0.6), (X5, 0.2 + H5 / 2, -D5 / 2 - 0.3), CR5, name='BusWall')
for s_ in (-1, 1):
    add('Block', (0.6, H5, D5), (X5 + s_ * (W5 / 2 + 0.3), 0.2 + H5 / 2, 0), CR5, name='BusWall')
B, Fr, L, Rr = (On(X5, W5, D5, q) for q in 'BFLR')
for wl, w in ((Fr, W5), (L, D5), (Rr, D5)):
    wl.box(w - 0.02, 4.0, 0.14, 0, 2.2, 0.0, TL5, 'Shiny', 'BusLow'), wl.box(w - 0.02, 0.24, 0.24, 0, 4.3, 0.0, GOLD, 'Gold', 'BusRail'), wl.box(w - 0.02, 0.6, 0.4, 0, H5 - 0.1, 0.0, TL5, name='BusCrown')
    for k in range(int(w / 1.5)):
        wl.box(0.05, 3.9, 0.02, -w / 2 + 0.75 + k * 1.5, 2.2, 0.135, (40, 98, 108), name='BusTileLine')
# the back wall is glass: four bays with numbered doors, buses waiting outside under a canopy
z5 = D5 / 2 + 0.3
add('Block', (W5, 3.4, 0.6), (X5, H5 + 0.2 - 1.7, z5), CR5, name='BusHead'), add('Block', (W5, 0.5, 0.7), (X5, 8.4, z5), DK5, 'Metal', name='BusTransom')
for k in range(9):
    add('Block', (0.5, 11.8, 0.7), (X5 - 24 + k * 6.0, 5.9, z5), DK5, 'Metal', name='BusMullion')
for k in range(8):
    x = X5 - 21 + k * 6.0
    add('Block', (5.5, 8.0, 0.08), (x, 4.2, z5), (196, 226, 240), 'Glass', transp=0.84, name='BusGlass'), add('Block', (5.5, 3.2, 0.08), (x, 10.2, z5), (196, 226, 240), 'Glass', transp=0.84, name='BusGlass')
    if k % 2:
        n = (k // 2)
        num = 4 - n                                                                                  # read from inside (looking +Z, right = -X)
        add('Cylinder', (0.3, 2.2, 2.2), (x, 10.1, z5 - 0.55), GOLD, 'Gold', rot=(0, 90, 0), seg=36, name='BusBay'), add('Cylinder', (0.3, 1.9, 1.9), (x, 10.1, z5 - 0.6), TL5, 'Shiny', rot=(0, 90, 0), seg=36, name='BusBay'), add('Block', (1.2, 1.3, 0.03), (x, 10.1, z5 - 0.77), TL5, name='BusBayNo', text={'text': str(num), 'color': [255, 255, 255], 'bg': list(TL5), 'size': 330})
        for s_ in (-1, 1):
            add('Block', (0.16, 2.6, 0.2), (x + s_ * 0.34, 4.0, z5 - 0.2), GOLD, 'Gold', name='BusDoorBar')
        add('Block', (0.14, 7.9, 0.2), (x, 4.2, z5), DK5, 'Metal', name='BusDoorLine')
add('Block', (W5 + 60, 0.3, 40), (X5, -0.1, D5 / 2 + 21), (92, 94, 100), 'Asphalt', name='BusYard'), add('Block', (W5 + 8, 0.36, 5), (X5, 0.0, D5 / 2 + 3.2), (186, 182, 174), 'Concrete', name='BusKerb')
add('Block', (W5 + 60, 46, 0.5), (X5, 22, D5 / 2 + 41), (116, 178, 230), 'Neon', name='BusSky')
for k in range(9):
    h = 10 + (k * 7) % 13
    add('Block', (9, h, 1.5), (X5 - 44 + k * 11, h / 2, D5 / 2 + 39), [(186, 200, 214), (206, 190, 186), (196, 208, 196)][k % 3], name='BusCity')
    for j in range(int(h / 3)):
        for i in range(3):
            add('Block', (1.4, 1.4, 0.1), (X5 - 46.6 + k * 11 + i * 2.6, 2.2 + j * 2.8, D5 / 2 + 38.2), (240, 246, 250), name='BusCityWin')
for k in range(5):
    add('Block', (0.3, 0.05, 14), (X5 - 24 + k * 12, 0.08, D5 / 2 + 14), (250, 214, 80), name='BusBayLine')


def bench(x, z, yaw=0, n=4):
    """a row of moulded seats back to back with nothing; seat top y 1.9"""
    a = math.radians(yaw)
    f, r_ = (-math.sin(a), -math.cos(a)), (math.cos(a), -math.sin(a))
    at = lambda dr, y, df: (x + r_[0] * dr + f[0] * df, y, z + r_[1] * dr + f[1] * df)
    add('Block', (n * 2.5, 0.2, 0.3), at(0, 1.4, 0), DK5, 'Metal', rot=(0, yaw, 0), name='BusBench')
    for k in range(n):
        q = -n * 1.25 + 1.25 + k * 2.5
        c = (240, 130, 70) if k % 2 else (250, 176, 70)
        add('Extrude', (2.2, 1, 1), at(q, 0, 0), c, 'Shiny', rot=(0, yaw, 0), profile=[[-1.1, 1.78], [-1.0, 1.92], [0.6, 1.8], [0.86, 2.1], [1.16, 4.0], [1.3, 4.0], [1.08, 1.9], [0.8, 1.56], [-0.9, 1.6]], bevel=0.05, name='BusSeat')
    for s_ in (-1, 1):
        add('Block', (0.2, 1.3, 0.2), at(s_ * (n * 1.25 - 0.8), 0.8, 0), DK5, 'Metal', rot=(0, yaw, 0), name='BusBenchLeg'), add('Block', (0.24, 0.14, 1.9), at(s_ * (n * 1.25 - 0.8), 0.28, 0), DK5, 'Metal', rot=(0, yaw, 0), name='BusBenchLeg')


bench(X5 - 13.0, 3.4, 180), bench(X5 - 13.0, -4.0, 180), bench(X5 + 13.0, 6.6, 180, 3)
L.box(12.0, 5.2, 0.4, 1.0, 9.0, 0.0, DK5, 'Metal', 'BusBoardFrame'), L.box(11.6, 4.8, 0.03, 1.0, 9.0, 0.41, (18, 20, 26), name='BusBoard', text={'text': '', 'bg': [18, 20, 26], 'image': A_ + 'departures.png', 'screen': 0.8})
Fr.clock(0, 10.4, 1.8, GOLD, 4, 52, 'BusClock')
Fr.box(16.0, 1.7, 0.1, 0, 7.3, 0.0, TL5, 'Shiny', 'BusNameBand'), Fr.box(15.6, 1.4, 0.03, 0, 7.3, 0.11, TL5, name='BusName', text={'text': 'BUS STATION', 'color': [255, 244, 214], 'bg': list(TL5), 'size': 190})
tz, tx = -3.0, X5 + W5 / 2 - 2.4                                                                      # the ticket booth on the right wall
add('Block', (4.6, 3.6, 9.0), (tx, 2.0, tz), (150, 98, 60), 'Wood', name='BusBooth'), add('Block', (5.2, 0.3, 9.6), (tx - 0.2, 3.95, tz), (232, 226, 212), 'Marble', name='BusBoothTop'), add('Block', (4.8, 1.8, 9.4), (tx, 10.2, tz), (150, 98, 60), 'Wood', name='BusBoothHead')
for dz in (-4.4, 0.0, 4.4):
    add('Block', (0.4, 5.3, 0.4), (tx - 2.1, 6.7, tz + dz), (150, 98, 60), 'Wood', name='BusBoothPost')
for dz in (-2.2, 2.2):
    add('Block', (0.06, 5.2, 4.0), (tx - 2.1, 6.7, tz + dz), (196, 226, 240), 'Glass', transp=0.8, name='BusBoothGlass'), add('Block', (0.14, 0.8, 1.5), (tx - 2.14, 4.5, tz + dz), DK5, 'Metal', name='BusBoothSlot')
add('Block', (0.3, 5.3, 8.8), (tx + 2.0, 6.7, tz), (252, 230, 190), name='BusBoothBack'), add('Block', (0.03, 1.2, 6.0), (tx - 2.42, 10.2, tz), (150, 98, 60), rot=(0, 90, 0) if False else None, name='BusBoothSignPlate')
Rr.box(6.0, 1.2, 0.03, tz, 10.2, 4.83, (150, 98, 60), name='BusBoothSign', text={'text': 'TICKETS', 'color': [255, 226, 150], 'bg': [150, 98, 60], 'size': 210})
for k in range(4):
    add('Block', (3.4, 0.03, 0.4), (tx + 0.2, 3.98 + 0.14, tz - 2.4 + k * 1.6), QC[k], name='BusTicketRoll')
for x, c, g in ((X5 + 9.2, (206, 50, 60), 'SNACKS'), (X5 + 13.6, (50, 110, 190), 'DRINKS')):              # vending machines on the front wall
    z = -D5 / 2 + 1.5
    add('Block', (3.8, 7.6, 2.4), (x, 4.0, z), c, 'Shiny', name='BusVend'), add('Block', (2.5, 5.2, 0.1), (x - 0.45, 4.7, z + 1.21), (24, 28, 36), name='BusVendIn'), add('Block', (3.6, 0.8, 0.06), (x, 7.3, z + 1.225), (255, 250, 236), rot=(0, 180, 0), name='BusVendSign', text={'text': g, 'color': list(c), 'bg': [255, 250, 236], 'size': 220})
    for i in range(4):
        add('Block', (2.4, 0.08, 0.3), (x - 0.45, 2.5 + i * 1.25, z + 1.32), (206, 210, 218), 'Metal', name='BusVendShelf')
        for j in range(5):
            qx, cc = x - 1.45 + j * 0.5, QC[(i * 2 + j) % 6]
            add('Block', (0.4, 0.66, 0.2), (qx, 2.88 + i * 1.25, z + 1.34), cc, 'Shiny', name='BusSnack') if g == 'SNACKS' else add('Cylinder', (0.74, 0.34, 0.34), (qx, 2.92 + i * 1.25, z + 1.36), cc, 'Shiny', rot=(0, 0, 90), name='BusSnack')
    add('Block', (2.6, 5.3, 0.04), (x - 0.45, 4.7, z + 1.56), (200, 226, 240), 'Glass', transp=0.84, name='BusVendGlass'), add('Block', (0.7, 1.4, 0.1), (x + 1.3, 5.0, z + 1.22), (40, 44, 54), name='BusVendPad'), add('Block', (0.5, 0.4, 0.08), (x + 1.3, 5.3, z + 1.29), (110, 240, 130), 'Neon', name='BusVendPad'), add('Block', (2.6, 0.8, 0.1), (x - 0.4, 1.4, z + 1.21), (24, 28, 36), name='BusVendFlap')
for x in (X5 - 7.0, X5 + 7.0):                                                                        # round pillars with posters and a ring seat... plain bases
    add('Cylinder', (H5, 1.7, 1.7), (x, 0.2 + H5 / 2, 1.0), CR5, rot=(0, 0, 90), seg=36, name='BusPillar'), add('Cylinder', (4.0, 1.86, 1.86), (x, 2.2, 1.0), TL5, 'Shiny', rot=(0, 0, 90), seg=36, name='BusPillar'), add('Cylinder', (0.3, 2.0, 2.0), (x, 4.3, 1.0), GOLD, 'Gold', rot=(0, 0, 90), seg=36, name='BusPillar'), turned(x, H5 - 0.8, 1.0, 3.2, 1.0, CR5, [[0, -0.5], [0.28, -0.5], [0.34, 0.0], [0.5, 0.4], [0.5, 0.5], [0, 0.5]], 'SmoothPlastic', 'BusPillarCap')
LG = [(164, 104, 56), (70, 120, 160), (190, 70, 70), (90, 130, 90)]
lx, lz = X5 + 4.6, 9.6                                                                               # a luggage trolley
add('Block', (5.0, 0.24, 2.8), (lx, 1.1, lz), GOLD, 'Gold', name='BusTrolley')
for s_ in (-1, 1):
    for q in (-1, 1):
        add('Cylinder', (0.24, 0.8, 0.8), (lx + s_ * 1.9, 0.6, lz + q * 1.1), DK5, rot=(0, 90, 0), name='BusTrolleyWheel')
    add('Torus', (2.6, 2.6, 2.6), (lx + s_ * 2.4, 4.4, lz), GOLD, 'Gold', rot=(0, 90, 0), arc=180, tube=0.04, name='BusTrolleyBar')
    for q in (-1, 1):
        add('Cylinder', (3.2, 0.12, 0.12), (lx + s_ * 2.4, 2.8, lz + q * 1.3), GOLD, 'Gold', rot=(0, 0, 90), name='BusTrolleyBar')
for k, (x, y, w, h) in enumerate(((-0.9, 1.22, 2.4, 1.3), (1.2, 1.22, 1.6, 1.8), (-0.8, 2.52, 2.0, 1.1), (1.1, 3.02, 1.3, 0.9))):
    add('Block', (w, h - 0.02, 1.9), (lx + x, y + h / 2, lz), LG[k], 'Shiny', name='BusCase'), add('Torus', (0.7, 0.5, 0.8), (lx + x, y + h - 0.02 if k > 1 else y + h * 0.6, lz - (0 if k > 1 else 0.98)), DK5, rot=(0, 0, 0) if k > 1 else (-90, 0, 0), arc=180, tube=0.09, name='BusCaseGrip')
    for q in (-0.3, 0.3):
        add('Block', (0.18, h + 0.02, 1.96), (lx + x + q * w, y + h / 2 + 0.01, lz), [max(0, v - 50) for v in LG[k]], name='BusCaseStrap')
for x, z in ((X5 - 21.4, -12.4), (X5 + 21.4, 12.0), (X5 - 21.4, 12.0)):
    plant(x, z, 6.4, TL5, 'BusPlant', s=1.7)
turned(X5 - 4.4, 0.2, -12.6, 1.7, 2.8, DK5, [[0, -0.5], [0.42, -0.5], [0.46, 0.4], [0.5, 0.42], [0.5, 0.5], [0.4, 0.5], [0.36, -0.3], [0, -0.3]], 'Metal', 'BusBin')
nx5 = X5 - 16.0                                                                                      # the newsstand on the front wall
add('Block', (9.0, 3.4, 2.4), (nx5, 1.9, -D5 / 2 + 1.6), (226, 120, 60), 'Wood', name='BusNews'), add('Block', (9.4, 0.24, 2.7), (nx5, 3.72, -D5 / 2 + 1.6), (250, 236, 206), 'Wood', name='BusNews')
for s_ in (-1, 1):
    add('Block', (0.3, 4.4, 0.3), (nx5 + s_ * 4.3, 6.0, -D5 / 2 + 2.6), (226, 120, 60), 'Wood', name='BusNewsPost')
for k in range(10):
    add('Block', (0.92, 0.12, 3.4), (nx5 - 4.14 + k * 0.92, 8.3, -D5 / 2 + 2.0), (250, 250, 246) if k % 2 else (226, 120, 60), 'Fabric', rot=(16, 0, 0), name='BusAwning')
for k in range(8):
    add('Block', (0.9, 0.08 + 0.05 * (k % 3), 1.1), (nx5 - 3.8 + k * 1.08, 3.88 + 0.025 * (k % 3), -D5 / 2 + 2.0), QC[k % 6], name='BusPaper'), Fr.box(0.9, 1.2, 0.04, -20.0 + k * 1.1, 5.9, 0.02, QC[(k + 2) % 6], name='BusMag'), Fr.box(0.6, 0.3, 0.02, -20.0 + k * 1.1, 6.2, 0.065, (255, 255, 250), name='BusMagTitle')
for z in (-11.0, 0.0, 11.0):                                                                          # painted ceiling beams
    add('Block', (W5 - 0.1, 0.9, 0.9), (X5, H5 - 0.24, z), TL5, name='BusBeam'), add('Block', (W5 - 0.1, 0.14, 1.1), (X5, H5 - 0.74, z), GOLD, 'Gold', name='BusBeamTrim')
for x in (-16, 0, 16):                                                                                # globe lamps
    for z in (-7.0, 7.0):
        add('Cylinder', (2.4, 0.14, 0.14), (X5 + x, H5 - 1.0, z), GOLD, 'Gold', rot=(0, 0, 90), name='BusLampRod'), add('Ball', (2.0, 2.0, 2.0), (X5 + x, H5 - 3.0, z), (255, 244, 220), 'Neon', noShadow=True, name='BusLamp', **({'light': {'color': [255, 238, 206], 'i': 18, 'r': 30}} if (x == 0) != (z > 0) else {}))

# ================================================================ save
out = os.path.join(here, '..', 'shared', 'maps', 'hush_town.json')
import sys as _sys; _sys.path.insert(0, here)
from zfight_fix import fix_zfighting
_n = 0
if '--draft' not in _sys.argv:                                                                        # each place is far from the others: fix them side by side
    from concurrent.futures import ProcessPoolExecutor
    cuts = [470, 530, 590, 650, 710, 1e9]
    groups = [[] for _ in cuts]
    for p in parts:
        groups[next(i for i, c in enumerate(cuts) if p['pos'][0] < c)].append(p)
    def _fix(g):
        return fix_zfighting(g, verbose=False), g
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(_fix, groups))
    _n, parts = sum(r[0] for r in res), [p for r in res for p in r[1]]
json.dump({'name': 'hush_town', 'parts': parts, 'foliage': FOLIAGE}, open(out, 'w'))
json.dump(WINDOWS, open(os.path.join(here, '..', 'stories', '12_birthday_song', 'windows.json'), 'w'), indent=1)
print(f'hush_town: {len(parts)} parts, {len(FOLIAGE)} foliage groups, z-fight fix pushed {_n}, lights {sum(1 for p in parts if p.get("light"))}, quiet windows {len(WINDOWS)}, colours+textures {len({(tuple(p["color"]), p["mat"]) for p in parts})}')
