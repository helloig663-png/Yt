"""Map 'academy' (Series 117): the magic academy where every kid's Path is sorted.

usage: python3 tools/gen_map_academy.py  ->  shared/maps/academy.json
Floor tops are y = 0.2 everywhere (actors stand at y 0.2). Front of a set = -Z unless noted.
Key spots:
  COURTYARD  cobblestone plaza around (0, 30); fountain with a crystal at (0, 20); the castle facade at z = 72 (big doors at x 0),
             six Path banners on the facade, corner towers x +-48, the Erudition tower at (62, 128).
  ARENA      centre AC = (0, -130), sand floor r 30, inner wall r 31 (7 high). Gate at the north (toward the courtyard, z -99).
             The breakable wall section is the SOUTH gap (x -4.9..4.9, z about -161): story prop 'arena_wall' fills it,
             a dark tunnel runs under the stands behind it. Stands: 5 tiers from r 33 (top y 7.4 + 1.6 k).
             Teachers' box above the gate: platform top y 11.2 at z -96..-92, Mr Sable's chair at (0, 11.2, -94).
             Ren's lonely seat: tier 2, east side, at (37.4*sin(100deg), 10.6, AC + 37.4*cos(100deg)).
  RANGE      firing line at z RZ = 30 (lanes x RX + -16..16, RX = -150); targets at z RZ + 44, facing -Z toward the shooters.
  GREAT HALL X0 = 420: W 44, D 80, H 30. Entrance on the front wall z -40. Stage z 24..40, top y 2.6; the sorting pedestal top at
             (X0, 5.4, 30) (story prop 'sort_crystal' sits on it). Teachers' table z 36. Student tables along the aisle.
  TRAINING   X1 = 560: W 40, D 32, H 18, wooden floor. Ren sweeps near (X1 - 4, 0.2, 0). Dummies at the back, racks on the walls.
  (the Erudition tower outside stands at (82, 96), right of the castle)
  TOWER      X2 = 700: octagonal Erudition study, radius 15, H 24. Reading table at (X2, 0.2, 0) with a glowing orb.
  PRESERVATION bastion (170, 20): gold walls, ward circle, pylons, shield racks. Gate on the west wall.
  ABUNDANCE greenhouse (170, -80): glass house, the healing tree with glowing drops, flower beds, a cot.
  HARMONY pavilion (-150, -80): round marble pavilion, pink dome, three glowing rings, chimes, harp, drums.
  SKY        X3 = -700: a dark starry dome-room; camera near (X3, 8, 0) looking up/out sees the six Sovereigns' constellations
             (the Path symbols drawn in stars, each in its Path colour) around a circle r 110 at y 40..80.
"""
import json
import math
import os
import random
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from path_marks import symbol, COL as PATH_COL  # noqa: E402

R = random.Random(117)
parts = []
SPIN, AMBIENT = [], []          # map.spin (turning groups) and map.ambient (rising light motes), animated by the engine


def glow_book_parts():
    """a big open book made of light (Erudition): glass-blue covers and pages opened in a V, glowing lines of text, a bright
    spine; parts relative to the book's centre, the spine along Z"""
    BLUE, PAGE, INK = (90, 140, 255), (190, 220, 255), (240, 248, 255)
    out = []
    for s in (-1, 1):
        a = s * 22                                                             # each half tilted up 22 degrees from flat
        cx = s * 1.55 * math.cos(math.radians(22))
        cy = 1.55 * math.sin(math.radians(22))
        out.append({'shape': 'Block', 'size': [3.2, 0.12, 4.2], 'pos': [cx, cy - 0.08, 0], 'rot': [0, 0, a], 'color': list(BLUE), 'mat': 'Glass', 'transp': 0.45, 'name': 'BookCover'})
        out.append({'shape': 'Block', 'size': [3.0, 0.1, 3.9], 'pos': [cx, cy + 0.04, 0], 'rot': [0, 0, a], 'color': list(PAGE), 'mat': 'Neon', 'transp': 0.55, 'name': 'BookPage'})
        for k in range(7):                                                     # lines of glowing writing
            L = 2.4 - (k % 3) * 0.4
            out.append({'shape': 'Block', 'size': [L, 0.04, 0.12], 'pos': [cx + s * 0.05, cy + 0.13 + 0.0, -1.5 + k * 0.5], 'rot': [0, 0, a], 'color': list(INK), 'mat': 'Neon', 'name': 'BookText'})
    out.append({'shape': 'Block', 'size': [0.3, 0.3, 4.3], 'pos': [0, -0.05, 0], 'color': [220, 236, 255], 'mat': 'Neon', 'name': 'BookSpine'})
    out.append({'shape': 'Ball', 'size': [7.5, 4.5, 7.5], 'pos': [0, 0.4, 0], 'color': list(BLUE), 'mat': 'Neon', 'transp': 0.9, 'name': 'BookHalo'})   # a soft glow round it
    return out


def add(shape, size, pos, color, mat='SmoothPlastic', rot=None, name='Part', **kw):
    p = {'shape': shape, 'size': [round(v, 3) for v in size], 'pos': [round(v, 3) for v in pos], 'color': [int(c) for c in color], 'mat': mat, 'name': name}
    if rot:
        p['rot'] = [round(v, 3) for v in rot]
    p.update(kw)
    parts.append(p)
    return p


def vcyl(x, y0, z, h, d, color, mat='SmoothPlastic', name='Cyl', **kw):
    """vertical cylinder standing on y0"""
    return add('Cylinder', (h, d, d), (x, y0 + h / 2, z), color, mat, rot=(0, 0, 90), name=name, **kw)


def cone(x, y0, z, h, d, color, mat='RoofShingles', name='Cone', steps=8):
    for k in range(steps):
        u = k / steps
        vcyl(x, y0 + u * h, z, h / steps + 0.02, d * (1 - u) + 0.4, color, mat, name=name)


def ring_seg(cx, cz, r, a_deg, w, h, d, y0, color, mat='Cobblestone', name='Ring'):
    """one block of a ring: centred at angle a (x = sin a, z = cos a), its long side along the tangent"""
    a = math.radians(a_deg)
    return add('Block', (w, h, d), (cx + math.sin(a) * r, y0 + h / 2, cz + math.cos(a) * r), color, mat, rot=(0, a_deg, 0), name=name)


STONE, STONE_D, STONE_L = (206, 198, 184), (150, 142, 132), (226, 220, 206)
NAVY, GOLD, WOOD, WOOD_D = (40, 50, 110), (222, 180, 70), (140, 96, 58), (96, 64, 40)
PCOL = {k: v for k, v in PATH_COL.items()}
PATHS6 = ['destruction', 'hunt', 'erudition', 'preservation', 'abundance', 'harmony']


def dark(c, k=0.45):
    return tuple(int(v * k) for v in c)


def banner(x, y, z, w, h, path, yaw=0, name='Banner'):
    """a hanging Path banner: cloth in the Path's dark colour with the glowing mark kept SQUARE on its upper part (user: a mark
    stretched over a tall banner "looks squeezed"), a gold rod with knobs, a hem in the Path colour. Keep banners wide (h <= 1.5 w).
    yaw 0 = the picture faces -Z."""
    c = PCOL[path]
    a = math.radians(yaw)
    fx, fz = -math.sin(a), -math.cos(a)          # front direction
    add('Block', (w, h, 0.2), (x, y, z), dark(c, 0.5), 'Fabric', rot=(0, yaw, 0), name=name)
    m = w * 0.84
    my = y + h / 2 - w * 0.1 - m / 2
    add('Block', (m, m, 0.06), (x + fx * 0.12, my, z + fz * 0.12), dark(c, 0.5), rot=(0, yaw, 0), name=name + 'Mark', transp=1,
        text={'text': '', 'image': f'/shared/marks/mark_{path}.png', 'bg': None, 'glow': 0.6})
    for k in range(2):                                                         # gold trim lines under the mark
        add('Block', (w * 0.7, 0.14, 0.05), (x + fx * 0.12, my - m / 2 - 0.3 - k * 0.4, z + fz * 0.12), GOLD, 'Fabric', rot=(0, yaw, 0), name=name + 'Trim')
    add('Block', (w + 0.1, 0.5, 0.3), (x, y - h / 2 - 0.25, z), c, 'Fabric', rot=(0, yaw, 0), name=name + 'Hem')
    add('Cylinder', (w + 1.2, 0.3, 0.3), (x, y + h / 2 + 0.2, z), GOLD, 'Metal', rot=(0, yaw, 0), name=name + 'Rod')
    for s in (-1, 1):
        add('Ball', (0.5, 0.5, 0.5), (x + math.cos(a) * s * (w / 2 + 0.6), y + h / 2 + 0.2, z - math.sin(a) * s * (w / 2 + 0.6)), GOLD, 'Metal', name=name + 'Knob')


def arch_window(x, y, z, w, h, glass, frame=STONE_L, yaw=0, glow=False, name='Window'):
    """a tall arched window flat on a wall (faces -Z at yaw 0): stone frame, glass, round top"""
    add('Block', (w + 0.8, h + 0.8, 0.3), (x, y, z), frame, 'Cobblestone', rot=(0, yaw, 0), name=name + 'Frame')
    a = math.radians(yaw)
    off = (-math.sin(a) * 0.2, -math.cos(a) * 0.2)
    add('Block', (w, h, 0.2), (x + off[0], y, z + off[1]), glass, 'Neon' if glow else 'LeadGlass', rot=(0, yaw, 0), name=name)
    add('Cylinder', (0.3, w + 0.8, w + 0.8), (x, y + h / 2, z), frame, 'Cobblestone', rot=(0, yaw + 90, 0), name=name + 'ArchF')
    add('Cylinder', (0.2, w, w), (x + off[0], y + h / 2, z + off[1]), glass, 'Neon' if glow else 'LeadGlass', rot=(0, yaw + 90, 0), name=name + 'Arch')
    # lead / mullions
    add('Block', (0.12, h + w / 2, 0.1), (x + off[0] * 1.6, y + w / 4, z + off[1] * 1.6), (40, 36, 40), rot=(0, yaw, 0), name=name + 'Lead')
    add('Block', (w, 0.12, 0.1), (x + off[0] * 1.6, y + h * 0.15, z + off[1] * 1.6), (40, 36, 40), rot=(0, yaw, 0), name=name + 'Lead')


def hoop(cx, cy, cz, r, color, yaw=0, n=28, t=0.35, mat='Neon', name='Hoop'):
    """an upright ring (outline) made of short blocks, in the plane facing yaw (0 = facing -Z)"""
    a = math.radians(yaw)
    for k in range(n):
        th = 2 * math.pi * k / n
        u, v = math.cos(th) * r, math.sin(th) * r
        add('Block', (2 * math.pi * r / n + 0.06, t, t), (cx + math.cos(a) * u, cy + v, cz - math.sin(a) * u), color, mat,
            rot=(0, yaw, math.degrees(th) + 90), name=name)


def floor_mark(x, y, z, size, path, glow=0.5, name='FloorMark'):
    """a Path mark painted big on the floor (picture on the top face)"""
    add('Block', (size, 0.04, size), (x, y + 0.02, z), dark(PCOL[path], 0.4), name=name, transp=1,          # the block itself is invisible: only the mark shows
        text={'text': '', 'image': f'/shared/marks/mark_{path}.png', 'bg': None, 'face': 'Top', 'glow': glow})


def wall_mark(x, y, z, size, path, yaw=0, glow=0.6, name='WallMark'):
    """a Path mark on a wall / sign (picture facing yaw: 0 = -Z)"""
    add('Block', (size, size, 0.1), (x, y, z), dark(PCOL[path], 0.35), rot=(0, yaw, 0), name=name, transp=1,
        text={'text': '', 'image': f'/shared/marks/mark_{path}.png', 'bg': None, 'glow': glow})


def pine(x, z, s=1.0, name='Pine'):
    vcyl(x, 0.2, z, 4 * s, 1.0 * s, (96, 66, 42), 'Wood', name=name + 'Trunk')
    for k in range(4):
        vcyl(x, 3 * s + k * 3.2 * s, z, 3.6 * s, (8.4 - k * 1.9) * s, (40 + k * 6, 92 + k * 8, 56), 'Grass', name=name + 'Needles')


def torch(x, y, z, name='Torch', r=18, i=14):
    add('Cylinder', (1.4, 0.3, 0.3), (x, y - 0.7, z), (60, 50, 40), 'Metal', rot=(0, 0, 90), name=name + 'Stick')
    add('Cylinder', (0.5, 0.8, 0.8), (x, y, z), (70, 60, 50), 'Metal', rot=(0, 0, 90), name=name + 'Cup')
    add('Ball', (0.5, 0.3, 0.5), (x, y + 0.3, z), (255, 170, 60), 'Neon', name=name + 'Embers', light={'color': [255, 170, 90], 'i': i, 'r': r, 'flicker': True})
    AMBIENT.append({'kind': 'fire', 'center': [x, y + 0.3, z], 'radius': 0.25, 'height': 1.6, 'n': 18, 'size': 0.75, 'speed': 1.8})


def brazier(x, z, y0=0.2, name='Brazier'):
    vcyl(x, y0, z, 3.0, 0.6, (60, 54, 50), 'Metal', name=name + 'Leg')
    vcyl(x, y0 + 3.0, z, 0.9, 2.4, (70, 62, 56), 'Metal', name=name + 'Bowl')
    for k in range(5):                                                         # logs / coals in the bowl
        add('Cylinder', (1.8, 0.4, 0.4), (x, y0 + 4.05, z), (60, 36, 24), 'Wood', rot=(0, k * 36, 12), name=name + 'Log')
    add('Ball', (1.9, 0.5, 1.9), (x, y0 + 4.0, z), (255, 120, 30), 'Neon', name=name + 'Coals', light={'color': [255, 160, 80], 'i': 20, 'r': 26, 'flicker': True})
    AMBIENT.append({'kind': 'fire', 'center': [x, y0 + 4.1, z], 'radius': 0.7, 'height': 3.6, 'n': 40, 'size': 1.4, 'speed': 2.4})


def tree(x, z, s=1.0, name='Tree'):
    vcyl(x, 0.2, z, 7 * s, 1.4 * s, (110, 76, 48), 'Wood', name=name + 'Trunk')
    for dx, dy, dz, k in ((0, 9, 0, 1.0), (1.6, 7.6, 0.8, 0.75), (-1.5, 7.8, -0.6, 0.72), (0.4, 10.6, -0.4, 0.6)):
        add('Ball', (7 * s * k, 6 * s * k, 7 * s * k), (x + dx * s, dy * s, z + dz * s), (74, 138, 64), 'Grass', name=name + 'Leaves')


# ================================================================ ground + courtyard + castle
add('Block', (1600, 2, 900), (0, -1, 0), (96, 146, 64), 'Grass', name='Baseplate')
add('Block', (120, 0.4, 84), (0, 0.0, 30), (176, 170, 160), 'Cobblestone', name='Courtyard')
add('Block', (12, 0.4, 104), (0, 0.0, -38), (176, 170, 160), 'Cobblestone', name='PathToArena')
add('Block', (90, 0.4, 10), (-105, 0.0, 30), (176, 170, 160), 'Cobblestone', name='PathToRange')

# fountain with the floating crystal
vcyl(0, 0.2, 20, 1.6, 15, STONE_D, 'Cobblestone', name='FountainBasin')
vcyl(0, 0.2, 20, 1.75, 13.6, (70, 140, 200), 'Glass', name='FountainWater', transp=0.25)
vcyl(0, 0.2, 20, 5.0, 2.2, STONE_L, 'Marble', name='FountainPillar')
vcyl(0, 5.2, 20, 0.6, 3.4, GOLD, 'Metal', name='FountainCup')
add('Ball', (1.8, 3.4, 1.8), (0, 8.6, 20), (200, 220, 255), 'Neon', name='FountainCrystal', transp=0.1)

# castle facade (faces -Z at z = 72)
FZ = 72.0
add('Block', (90, 34, 24), (0, 17.2, FZ + 12), STONE, 'Cobblestone', name='CastleMain')
for k in range(23):                                                            # battlements
    add('Block', (2.4, 2.4, 2.4), (-44 + k * 4, 35.4, FZ + 1.2), STONE, 'Cobblestone', name='Merlon')
add('Block', (90.4, 1.2, 1.0), (0, 14.4, FZ - 0.4), STONE_L, 'Cobblestone', name='CastleBand')
# grand doors
add('Block', (12, 18, 1.2), (0, 9.2, FZ - 0.3), STONE_L, 'Cobblestone', name='DoorSurround')
add('Cylinder', (1.2, 12, 12), (0, 18.2, FZ - 0.3), STONE_L, 'Cobblestone', rot=(0, 90, 0), name='DoorSurroundArch')
for s in (-1, 1):
    add('Block', (4.8, 16, 0.4), (s * 2.45, 8.2, FZ - 1.05), (92, 56, 32), 'WoodPlanks', name='CastleDoor')
    for y in (3, 8, 13):
        add('Block', (4.6, 0.3, 0.2), (s * 2.45, y, FZ - 1.3), (60, 56, 52), 'Metal', name='DoorBand')
    add('Ball', (0.6, 0.6, 0.4), (s * 0.7, 8.2, FZ - 1.4), GOLD, 'Metal', name='DoorRing')
add('Cylinder', (0.4, 9.8, 9.8), (0, 16.2, FZ - 1.05), (92, 56, 32), 'WoodPlanks', rot=(0, 90, 0), name='CastleDoorTop')
for k in range(3):                                                             # steps
    add('Block', (16 - k * 2, 0.6, 3), (0, 0.5 + k * 0.6, FZ - 4.5 + k * 1.0), STONE_L, 'Cobblestone', name='CastleStep')
# two rows of windows (lit a little: the academy feels alive)
for row, y in enumerate((8.5, 24.5)):
    for k in range(8):
        x = -38 + k * 10.8 + (5.4 if k >= 4 else 0) - (0 if k < 4 else 0)
        if abs(x) < 9:
            continue
        arch_window(x, y, FZ - 0.3, 3.2, 6.0, (120, 150, 200), name='CastleWin')
# Path banners on the facade between the windows
for k, pth in enumerate(PATHS6):
    x = [-33, -22, -11, 11, 22, 33][k]
    banner(x + (0 if abs(x) > 20 else (-1.5 if x < 0 else 1.5)), 17.6, FZ - 0.6, 6.0, 8.0, pth, name='FacadeBanner')
# corner towers + roofs + flags
for s in (-1, 1):
    vcyl(s * 48, 0.2, FZ + 12, 46, 14, STONE, 'Cobblestone', name='CornerTower')
    vcyl(s * 48, 46.2, FZ + 12, 1.2, 15.4, STONE_L, 'Cobblestone', name='TowerRim')
    cone(s * 48, 47.4, FZ + 12, 20, 15, NAVY, name='TowerRoof')
    vcyl(s * 48, 67.4, FZ + 12, 6, 0.3, (60, 56, 52), 'Metal', name='FlagPole')
    add('Block', (4, 2.4, 0.15), (s * 48 + 2.1, 72.0, FZ + 12), GOLD, 'Fabric', name='Flag')
    for k in range(3):
        arch_window(s * 48, 14 + k * 11, FZ + 4.95, 2.2, 4.0, (120, 150, 200), name='TowerWin')
# central spire
add('Block', (16, 14, 12), (0, 41.2, FZ + 12), STONE, 'Cobblestone', name='Spire')
cone(0, 48.2, FZ + 12, 22, 14, NAVY, name='SpireRoof')
arch_window(0, 42, FZ + 5.9, 4, 6, (255, 226, 150), glow=True, name='SpireWin')
add('Cylinder', (0.4, 7, 7), (0, 42.5, FZ + 5.7), (250, 250, 250), rot=(0, 90, 0), name='Clock')
# the Erudition tower (behind, right): tall, blue-lit windows spiralling up, an open observatory at the top
TX, TZ = 82.0, 96.0                 # beside the castle's right corner tower, seen from the courtyard
vcyl(TX, 0.2, TZ, 92, 18, STONE_D, 'Cobblestone', name='EruditionTower')
for k in range(14):
    a = math.radians(k * 50 - 140)
    arch_window(TX + math.sin(a) * 9.05, 10 + k * 5.6, TZ + math.cos(a) * 9.05, 1.6, 3.0, (110, 160, 255), yaw=math.degrees(a) + 180, glow=True, name='EruWin')
ar = math.radians(-160)                                                       # ONE wide banner, facing the courtyard
banner(TX + math.sin(ar) * 9.5, 58, TZ + math.cos(ar) * 9.5, 7.0, 10.0, 'erudition', yaw=-160 + 180, name='EruBanner')
wall_mark(TX + math.sin(math.radians(-180)) * 9.4, 84, TZ - 9.4, 7.0, 'erudition', glow=1.0, name='EruTowerMark')
vcyl(TX, 92.2, TZ, 1.4, 22, STONE_L, 'Cobblestone', name='EruBalcony')
for k in range(10):
    a = math.radians(k * 36)
    vcyl(TX + math.sin(a) * 10, 93.6, TZ + math.cos(a) * 10, 6, 0.8, STONE_L, 'Marble', name='EruColumn')
vcyl(TX, 99.6, TZ, 1.0, 22, STONE_L, 'Cobblestone', name='EruRoofRing')
add('Ball', (18, 12, 18), (TX, 100.6, TZ), (150, 190, 255), 'Glass', name='EruDome', transp=0.35)
add('Ball', (4, 4, 4), (TX, 96.6, TZ), (120, 170, 255), 'Neon', name='EruOrb')
# lamp posts + trees + hedges around the courtyard
for x, z in ((-40, 4), (40, 4), (-40, 52), (40, 52), (-12, -6), (12, -6)):
    vcyl(x, 0.2, z, 9, 0.5, (40, 40, 46), 'Metal', name='LampPost')
    add('Ball', (1.4, 1.4, 1.4), (x, 9.8, z), (200, 220, 255), 'Neon', name='LampOrb')
for x, z in ((-56, -4), (56, -4), (-62, 40), (62, 40), (-30, -20), (30, -20), (-80, 70), (80, 70), (-90, 10), (90, 10)):
    tree(x, z, 1.1 + R.random() * 0.4)
for s in (-1, 1):
    add('Block', (30, 2.4, 2.4), (s * 32, 1.4, -8), (60, 120, 56), 'Grass', name='Hedge')

# ================================================================ ARENA (open air, south of the courtyard)
AX, AZ = 0.0, -130.0
add('Cylinder', (0.4, 62, 62), (AX, 0.0, AZ), (206, 168, 132), 'Sand', rot=(0, 0, 90), name='ArenaSand')      # reddish, scorched sand
floor_mark(AX, 0.2, AZ, 26, 'destruction', glow=0.35, name='ArenaFloorMark')       # THE DESTRUCTION GROUND: its mark burnt into the sand
for k in range(12):                                                            # a faint painted circle
    add('Block', (0.4, 0.05, 2.6), (AX + math.sin(math.radians(k * 30)) * 12, 0.215, AZ + math.cos(math.radians(k * 30)) * 12), (150, 70, 44),
        rot=(0, k * 30 + 90, 0), name='ArenaLine')
WALL_R, N = 31.0, 40
seg_w = 2 * WALL_R * math.sin(math.pi / N) + 0.12
for k in range(N):
    a = k * 360 / N + 4.5
    if a < 13.5 or a > 346.5:          # the gate (north)
        continue
    if 171 < a < 189:                   # the breakable wall (south): story prop 'arena_wall'
        continue
    ring_seg(AX, AZ, WALL_R, a, seg_w, 7.0, 1.6, 0.2, (128, 112, 104), name='ArenaWall')                 # dark, battle-worn stone
    ring_seg(AX, AZ, WALL_R - 0.1, a, seg_w, 0.6, 2.0, 7.2, (96, 86, 82), name='ArenaWallCap')
    ar_ = math.radians(a)
    for s_ in (-1, 1):                                                         # iron spikes on the wall top
        sx_, sz_ = AX + math.sin(ar_) * (WALL_R - 0.1) + math.cos(ar_) * s_ * 1.2, AZ + math.cos(ar_) * (WALL_R - 0.1) - math.sin(ar_) * s_ * 1.2
        for j in range(3):
            vcyl(sx_, 7.8 + j * 0.45, sz_, 0.46, 0.5 - j * 0.15, (54, 50, 52), 'Metal', name='WallSpike')
    if int(a) % 3 == 0:                                                        # glowing orange cracks on the inner face (smashed in training)
        cr = WALL_R - 0.82
        pts = [(-0.8, 6.4), (0.2, 4.9), (-0.5, 3.4), (0.6, 1.8), (0.1, 0.6)]
        for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
            um, vm = (u0 + u1) / 2, (v0 + v1) / 2
            L_ = math.hypot(u1 - u0, v1 - v0)
            add('Block', (L_ + 0.1, 0.18, 0.06), (AX + math.sin(ar_) * cr + math.cos(ar_) * um, 0.2 + vm, AZ + math.cos(ar_) * cr - math.sin(ar_) * um),
                (255, 120, 50), 'Neon', rot=(0, a, math.degrees(math.atan2(v1 - v0, u1 - u0))), name='WallCrack')
# gate posts and an arch above the gate
for s in (-1, 1):
    a = math.radians(s * 12.5)
    add('Block', (2.4, 11, 2.4), (AX + math.sin(a) * WALL_R, 5.7, AZ + math.cos(a) * WALL_R), STONE_L, 'Cobblestone', name='GatePost')
add('Block', (16, 2.0, 2.4), (AX, 10.2, AZ + WALL_R), STONE_L, 'Cobblestone', name='GateLintel')
wall_mark(AX, 13.6, AZ + WALL_R - 1.3, 5.0, 'destruction', glow=0.8, name='GateMark')            # the Destruction mark over the gate
# the tunnel behind the breakable wall: dark, under the stands
add('Block', (12, 7.2, 0.6), (AX, 3.8, AZ - 39.5), (24, 20, 22), 'Cobblestone', name='TunnelBack')
for s in (-1, 1):
    add('Block', (0.6, 7.2, 8.6), (AX + s * 5.6, 3.8, AZ - 35.4), (60, 54, 52), 'Cobblestone', name='TunnelSide')
add('Block', (12, 0.4, 9), (AX, 0.0, AZ - 35.4), (60, 52, 44), 'Cobblestone', name='TunnelFloor')
# stands: five tiers all round (raised over the tunnel, open at the gate)
for t in range(5):
    r = 33.3 + t * 2.6
    top = 7.4 + t * 1.6
    w = 2 * r * math.sin(math.pi / N) + 0.15
    for k in range(N):
        a = k * 360 / N + 4.5
        if a < 13.5 or a > 346.5:
            continue
        if 171 < a < 189:
            ring_seg(AX, AZ, r, a, w, top - 7.4 + 0.4, 2.62, 7.2, (168, 160, 148), name='Stand')      # over the tunnel
        else:
            ring_seg(AX, AZ, r, a, w, top, 2.62, 0.0, (168, 160, 148), name='Stand')
        ring_seg(AX, AZ, r - 0.5, a, w - 0.06, 0.3, 1.2, top, WOOD if (k + t) % 2 else WOOD_D, 'WoodPlanks', name='Bench')
# outer wall behind the stands + banners on poles
for k in range(N):
    a = k * 360 / N + 4.5
    if a < 13.5 or a > 346.5:
        continue
    ring_seg(AX, AZ, 47.0, a, 2 * 47 * math.sin(math.pi / N) + 0.15, 17.0, 1.4, 0.0, (128, 112, 104), name='ArenaOuter')
    ring_seg(AX, AZ, 46.2, a, 2 * 46.2 * math.sin(math.pi / N) + 0.12, 0.8, 0.2, 15.0, (206, 80, 50), 'Fabric', name='ArenaOuterBand')
for a in (60, 120, 180, 240, 300):                                            # five wide Destruction banners on poles
    ar = math.radians(a)
    x, z = AX + math.sin(ar) * 47.6, AZ + math.cos(ar) * 47.6
    vcyl(x, 17.0, z, 11, 0.5, (60, 56, 52), 'Metal', name='BannerPole')
    banner(x - math.sin(ar) * 0.4, 23.0, z - math.cos(ar) * 0.4, 5.0, 7.0, 'destruction', yaw=a, name='ArenaBanner')
# braziers on the arena floor edge
for k in range(8):
    a = math.radians(k * 45 + 22.5)
    brazier(AX + math.sin(a) * 28.0, AZ + math.cos(a) * 28.0)
# teachers' box above the gate
add('Block', (14, 0.6, 6), (AX, 10.9, AZ + 34.6), STONE_L, 'Cobblestone', name='TeachersBox')
add('Block', (14, 1.6, 0.5), (AX, 12.0, AZ + 31.9), (92, 34, 64), 'Fabric', name='TeachersRail')
for s in (-1, 1):
    vcyl(AX + s * 6.6, 11.2, AZ + 37.2, 7, 0.6, GOLD, 'Metal', name='CanopyPole')
add('Block', (14, 0.4, 6.4), (AX, 18.4, AZ + 34.6), (60, 40, 120), 'Fabric', name='Canopy')
add('Block', (2.6, 5.6, 0.6), (AX, 13.9, AZ + 37.0), (60, 30, 50), 'Wood', name='SableChairBack')
add('Block', (2.6, 0.6, 2.2), (AX, 12.5, AZ + 36.0), (92, 34, 64), 'Fabric', name='SableChairSeat')
for s in (-1, 1):
    add('Block', (2.0, 3.6, 0.5), (AX + s * 4.4, 12.9, AZ + 37.0), WOOD_D, 'Wood', name='TeacherChairBack')
    add('Block', (2.0, 0.5, 1.8), (AX + s * 4.4, 12.2, AZ + 36.2), WOOD, 'Wood', name='TeacherChairSeat')
# a Destruction training corner: stone blocks to smash, stacked
for k, (x, z) in enumerate(((-14, -8), (-17, -4), (-12, -2))):
    add('Block', (2.6, 2.6, 2.6), (AX + x, 1.5, AZ + z), (140, 134, 128), 'Cobblestone', rot=(0, k * 17, 0), name='TrainingBlock')
for k, a in enumerate((60, 120, 240, 300)):                                    # broken pillars, smashed in training
    ar = math.radians(a)
    x, z = AX + math.sin(ar) * 24.5, AZ + math.cos(ar) * 24.5
    h = (6.5, 4.0, 5.2, 3.2)[k]
    vcyl(x, 0.2, z, h, 2.6, (150, 136, 126), 'Cobblestone', name='BrokenPillar')
    vcyl(x, 0.2 + h, z, 0.3, 2.2, (110, 96, 88), 'Cobblestone', name='BrokenPillarTop')
    add('Block', (0.8, 0.18, 0.06), (x, h - 0.6, z - 1.32), (255, 120, 50), 'Neon', rot=(0, 0, 50), name='PillarCrack')
    add('Cylinder', (2.4, 2.4, 2.4), (x + 2.6, 1.4, z + 1.0), (150, 136, 126), 'Cobblestone', rot=(0, a + 30, 8), name='FallenDrum')
for k in range(10):                                                            # scorch marks in the sand
    a = math.radians(k * 37 + 11)
    r = 8 + (k * 5.3) % 14
    add('Cylinder', (0.04, 2.4 + (k % 3), 2.4 + (k % 3)), (AX + math.sin(a) * r, 0.215, AZ + math.cos(a) * r), (120, 84, 64), rot=(0, 0, 90), name='Scorch')

# ================================================================ RANGE (The Hunt)
RX, RZ = -150.0, 30.0
add('Block', (44, 0.6, 6), (RX, 0.3, RZ), WOOD, 'WoodPlanks', name='FiringLine')
for k in range(6):
    vcyl(RX - 20 + k * 8, 0.6, RZ - 2.6, 3.4, 0.4, WOOD_D, 'Wood', name='LanePost')
    add('Block', (0.15, 0.06, 40), (RX - 20 + k * 8, 0.23, RZ + 23), (240, 240, 230), name='LaneLine')
for k in range(5):
    x = RX - 16 + k * 8
    tz = RZ + 44
    for s in (-1, 1):
        add('Block', (0.4, 6.4, 0.4), (x + s * 1.6, 3.4, tz + 1.4), WOOD_D, 'Wood', rot=(-14, 0, 0), name='TargetLeg')
    for d, c in ((4.4, (250, 250, 244)), (3.5, PCOL['hunt']), (2.6, (250, 250, 244)), (1.7, PCOL['hunt']), (0.8, (250, 250, 244))):
        add('Cylinder', (0.25 + (4.4 - d) * 0.02, d, d), (x, 4.4, tz - (4.4 - d) * 0.03), c, rot=(0, 90, 0), name='TargetRing')
    add('Block', (4.6, 2.2, 2.2), (x, 1.3, tz + 4), (220, 196, 110), 'Fabric', name='HayBale')
for k in range(15):                                                            # the fence round the field
    for z in (RZ - 6, RZ + 52):
        add('Block', (0.4, 3.0, 0.4), (RX - 28 + k * 4, 1.7, z), WOOD_D, 'Wood', name='FencePost')
    add('Block', (4.0, 0.3, 0.2), (RX - 26 + k * 4, 2.6, RZ - 6), WOOD, 'Wood', name='FenceRail')
add('Block', (6, 4, 1.2), (RX + 24, 2.2, RZ - 2), WOOD_D, 'Wood', name='BowRack')
HUNT = PCOL['hunt']
for k in range(16):                                                            # a pine forest round the range (the hunter's woods)
    for side in (-1, 1):
        pine(RX + side * (34 + (k % 3) * 4), RZ - 4 + k * 4.2, 1.0 + (k % 4) * 0.15)
for k in range(12):
    pine(RX - 26 + k * 4.8, RZ + 60 + (k % 2) * 4, 1.1 + (k % 3) * 0.12)
for k in range(14):                                                            # teal pennant bunting along the front fence
    add('Wedge', (0.1, 1.2, 1.4), (RX - 27 + k * 4, 3.2, RZ - 6.1), HUNT if k % 2 else (250, 250, 244), 'Fabric', rot=(180, 90, 0), name='Pennant')
add('Block', (56, 0.06, 0.06), (RX, 3.85, RZ - 6.1), (60, 50, 40), name='PennantString')
for s in (-1, 1):                                                              # the entrance arch with the Hunt mark
    vcyl(RX + s * 4.5, 0.2, RZ - 8, 10, 1.0, WOOD_D, 'Wood', name='ArchPost')
add('Block', (11, 1.2, 1.2), (RX, 10.4, RZ - 8), WOOD_D, 'Wood', name='ArchBeam')
wall_mark(RX, 13.4, RZ - 8.0, 4.6, 'hunt', glow=0.8, name='ArchMark')
for k in range(3):                                                             # antler crest on the beam
    for s in (-1, 1):
        add('Cylinder', (1.4, 0.2, 0.2), (RX + s * (2.2 + k * 0.5), 11.6 + k * 0.4, RZ - 8), (236, 226, 200), rot=(0, 0, 90 - s * (30 + k * 20)), name='Antler')
add('Block', (6, 0.6, 6), (RX + 28, 9.0, RZ + 20), WOOD, 'WoodPlanks', name='Lookout')              # a lookout tower
for dx in (-2.6, 2.6):
    for dz in (-2.6, 2.6):
        vcyl(RX + 28 + dx, 0.2, RZ + 20 + dz, 8.8, 0.5, WOOD_D, 'Wood', name='LookoutLeg')
for dx in (-2.8, 2.8):
    add('Block', (0.2, 1.4, 6), (RX + 28 + dx, 10.0, RZ + 20), WOOD_D, 'Wood', name='LookoutRail')
vcyl(RX + 28, 9.3, RZ + 20, 7, 0.2, (60, 50, 40), 'Wood', name='LookoutPole')
add('Wedge', (0.1, 2.0, 3.0), (RX + 28, 15.6, RZ + 21.4), HUNT, 'Fabric', rot=(0, 90, 0), name='LookoutFlag')
for s in (-1, 1):                                                              # tall Hunt banners at the firing line
    vcyl(RX + s * 24, 0.2, RZ + 2, 13, 0.5, WOOD_D, 'Wood', name='HuntPole')
    banner(RX + s * 24, 9.0, RZ + 1.6, 4.6, 6.4, 'hunt', name='HuntBanner')
for k in range(4):                                                             # quivers full of teal-fletched arrows
    vcyl(RX - 22 + k * 1.2, 0.6, RZ + 1.2, 2.2, 0.8, (110, 70, 40), 'Fabric', name='Quiver')
    for j in range(3):
        add('Block', (0.06, 0.5, 0.2), (RX - 22.2 + k * 1.2 + j * 0.2, 3.0, RZ + 1.2), HUNT, name='Fletch')
floor_mark(RX, 0.6, RZ, 4.0, 'hunt', glow=0.5, name='FiringLineMark')
for k in range(4):
    add('Block', (0.2, 3.6, 0.3), (RX + 22 + k * 1.3, 2.4, RZ - 2.7), WOOD, 'Wood', rot=(0, 0, 8), name='RackBow')

# ================================================================ GREAT HALL (interior, X0)
X0, W0, D0, H0 = 420.0, 44.0, 80.0, 30.0
WALL0 = (150, 142, 132)
for i in range(11):                                                            # marble checker floor
    for j in range(20):
        add('Block', (4, 0.4, 4), (X0 - 20 + i * 4, 0.0, -38 + j * 4), (232, 228, 220) if (i + j) % 2 == 0 else (58, 56, 70), 'Marble', name='HallTile')
add('Block', (W0 + 1, 0.4, D0 + 1), (X0, H0 + 0.4, 0), (70, 48, 34), 'WoodPlanks', name='HallCeiling')
add('Block', (W0, H0, 0.8), (X0, 0.2 + H0 / 2, D0 / 2 + 0.4), WALL0, 'Cobblestone', name='HallWallB')
add('Block', (W0, H0, 0.8), (X0, 0.2 + H0 / 2, -D0 / 2 - 0.4), WALL0, 'Cobblestone', name='HallWallF')
for s in (-1, 1):
    add('Block', (0.8, H0, D0), (X0 + s * (W0 / 2 + 0.4), 0.2 + H0 / 2, 0), WALL0, 'Cobblestone', name='HallWallSide')
for k in range(9):                                                             # roof beams
    add('Block', (W0, 1.2, 1.2), (X0, H0 - 0.6, -36 + k * 9), WOOD_D, 'Wood', name='HallBeam')
# stained-glass windows along both side walls (glowing, Path colours split by lead)
for s in (-1, 1):
    for k in range(5):
        z = -30 + k * 13
        pth = PATHS6[(k + (0 if s < 0 else 3)) % 6]
        x = X0 + s * (W0 / 2 - 0.05)
        yaw = -90 * s
        add('Block', (6.6, 15.6, 0.3), (x, 13.0, z), STONE_L, 'Cobblestone', rot=(0, yaw, 0), name='StainedFrame')
        add('Cylinder', (0.3, 6.6, 6.6), (x, 20.8, z), STONE_L, 'Cobblestone', rot=(0, yaw + 90, 0), name='StainedFrameArch')
        c = PCOL[pth]
        for gy in range(4):
            for gz in range(2):
                tint = [min(255, int(v * (0.7 + 0.12 * ((gy + gz) % 3)) + 30)) for v in c]
                add('Block', (2.5, 3.3, 0.2), (x - s * 0.2, 7.6 + gy * 3.5, z - 1.35 + gz * 2.7), tint, 'Neon', rot=(0, yaw, 0), name='StainedGlass')
        add('Cylinder', (0.2, 5.4, 5.4), (x - s * 0.2, 20.8, z), (255, 236, 190), 'Neon', rot=(0, yaw + 90, 0), name='StainedGlassTop')
# Path banners above the student tables, three per side
for s in (-1, 1):
    for k in range(3):
        pth = PATHS6[k + (0 if s < 0 else 3)]
        banner(X0 + s * (W0 / 2 - 0.7), 19.0, -23.5 + k * 13, 5.6, 7.6, pth, yaw=90 * s, name='HallBanner')      # faces INTO the hall, between the windows
# student tables + benches along the aisle
for s in (-1, 1):
    for k in range(3):
        z = -24 + k * 20
        x = X0 + s * 11
        add('Block', (6, 0.5, 14), (x, 3.0, z), WOOD, 'WoodPlanks', name='HallTable')
        for dz in (-5.5, 5.5):
            add('Block', (5, 2.6, 0.8), (x, 1.5, z + dz), WOOD_D, 'Wood', name='HallTableLeg')
        for b in (-1, 1):
            add('Block', (1.6, 0.4, 13), (x + b * 4.6, 1.9, z), WOOD_D, 'WoodPlanks', name='HallBench')
            add('Block', (1.2, 1.6, 0.6), (x + b * 4.6, 0.9, z), WOOD_D, 'Wood', name='HallBenchLeg')
        for k2 in range(4):                                                    # candles + plates
            add('Cylinder', (0.1, 0.9, 0.9), (x - 1.4 + (k2 % 2) * 2.8, 3.3, z - 4.5 + k2 * 3), (240, 240, 236), rot=(0, 0, 90), name='Plate')
        vcyl(x, 3.25, z, 1.2, 0.3, (250, 246, 230), name='Candle')
        add('Ball', (0.3, 0.5, 0.3), (x, 4.7, z), (255, 200, 90), 'Neon', name='CandleFlame')
# stage + pedestal + teachers' table
add('Block', (W0, 2.4, 16), (X0, 1.4, 32), (110, 84, 64), 'WoodPlanks', name='Stage')
for k in range(3):
    add('Block', (12, 0.8, 1.2), (X0, 0.6 + k * 0.8, 22.9 + k * 1.2 - 1.2), (120, 92, 70), 'WoodPlanks', name='StageStep')
add('Block', (12, 0.15, 6), (X0, 2.68, 26), (130, 30, 50), 'Fabric', name='StageRunner')
vcyl(X0, 2.6, 30, 2.4, 3.2, (238, 234, 226), 'Marble', name='Pedestal')
vcyl(X0, 5.0, 30, 0.4, 3.8, GOLD, 'Metal', name='PedestalTop')
add('Block', (20, 0.5, 4), (X0, 5.2, 36), WOOD_D, 'WoodPlanks', name='TeachersTable')
add('Block', (20, 2.2, 0.4), (X0, 3.9, 34.2), (70, 40, 90), 'Fabric', name='TeachersTableCloth')
for k in range(5):
    x = X0 - 8 + k * 4
    tall = k == 2
    add('Block', (2.2, 7 if tall else 4.4, 0.5), (x, 2.6 + (3.5 if tall else 2.2) + 1.4, 38.6), (60, 30, 50) if tall else WOOD_D, 'Wood', name='HighChair')
    add('Block', (2.2, 0.5, 2.0), (x, 4.4, 37.6), (92, 34, 64) if tall else WOOD, 'Fabric' if tall else 'Wood', name='HighChairSeat')
# big hall banner behind the stage (all six marks round a golden circle)
add('Block', (18, 14, 0.3), (X0, 17, D0 / 2 - 0.2), (40, 34, 80), 'Fabric', name='HallTapestry')
for k, pth in enumerate(PATHS6):
    a = math.radians(k * 60)
    add('Block', (3.4, 3.4, 0.1), (X0 + math.sin(a) * 4.6, 17 + math.cos(a) * 4.6, D0 / 2 - 0.42), dark(PCOL[pth], 0.3), name='TapestryMark',
        text={'text': '', 'image': f'/shared/marks/mark_{pth}.png', 'bg': None, 'glow': 0.8})
add('Cylinder', (0.15, 2.4, 2.4), (X0, 17, D0 / 2 - 0.4), GOLD, 'Metal', rot=(0, 90, 0), name='TapestryCentre')
# chandeliers (candle rings) down the aisle
for z in (-22, 0, 22):
    add('Block', (0.15, 6, 0.15), (X0, H0 - 3, z), (40, 36, 34), 'Metal', name='ChandelierChain')
    add('Cylinder', (0.4, 7, 7), (X0, H0 - 6.2, z), (70, 56, 40), 'Metal', rot=(0, 0, 90), name='ChandelierRing',
        light={'color': [255, 210, 150], 'i': 40, 'r': 46})
    for k in range(10):
        a = math.radians(k * 36)
        add('Ball', (0.4, 0.7, 0.4), (X0 + math.sin(a) * 3.3, H0 - 5.4, z + math.cos(a) * 3.3), (255, 200, 90), 'Neon', name='ChandelierFlame')
for s in (-1, 1):                                                              # wall torches
    for z in (-34, -10, 14):
        torch(X0 + s * (W0 / 2 - 0.9), 9.5, z + 6.5, name='HallTorch', r=16, i=10)
# entrance doors (front wall, z -40) and a red carpet up the aisle
add('Block', (10, 15, 0.4), (X0, 7.7, -D0 / 2 + 0.05), (92, 56, 32), 'WoodPlanks', name='HallDoors')
add('Block', (0.3, 15, 0.5), (X0, 7.7, -D0 / 2 + 0.1), (60, 40, 26), 'Wood', name='HallDoorsSplit')
add('Block', (6, 0.1, 62), (X0, 0.25, -8), (150, 30, 44), 'Fabric', name='HallCarpet')
for s in (-1, 1):
    add('Block', (0.3, 0.12, 62), (X0 + s * 3.1, 0.26, -8), GOLD, 'Fabric', name='HallCarpetEdge')

# ================================================================ TRAINING HALL (interior, X1): where Ren sweeps
X1, W1, D1, H1 = 560.0, 40.0, 32.0, 18.0
add('Block', (W1 + 1, 0.4, D1 + 1), (X1, 0.0, 0), (176, 128, 84), 'WoodPlanks', name='TrainFloor')
add('Block', (W1 + 1, 0.4, D1 + 1), (X1, H1 + 0.4, 0), (90, 62, 40), 'WoodPlanks', name='TrainCeiling')
add('Block', (W1, H1, 0.8), (X1, 0.2 + H1 / 2, D1 / 2 + 0.4), STONE_D, 'Cobblestone', name='TrainWallB')
add('Block', (W1, H1, 0.8), (X1, 0.2 + H1 / 2, -D1 / 2 - 0.4), STONE_D, 'Cobblestone', name='TrainWallF')
for s in (-1, 1):
    add('Block', (0.8, H1, D1), (X1 + s * (W1 / 2 + 0.4), 0.2 + H1 / 2, 0), STONE_D, 'Cobblestone', name='TrainWallSide')
add('Block', (W1, 4, 0.2), (X1, 2.2, D1 / 2 - 0.05), (120, 84, 54), 'WoodPlanks', name='TrainWainscot')
for k in range(5):
    add('Block', (W1, 1.0, 1.0), (X1, H1 - 0.5, -12 + k * 6), WOOD_D, 'Wood', name='TrainBeam')
for k in range(4):                                                             # big windows on the back wall with sky
    x = X1 - 15 + k * 10
    add('Block', (5.4, 9.4, 0.3), (x, 9.2, D1 / 2 - 0.05), STONE_L, 'Cobblestone', name='TrainWinFrame')
    add('Block', (4.6, 8.6, 0.2), (x, 9.2, D1 / 2 - 0.25), (170, 210, 255), 'Neon', name='TrainWinSky')
    add('Block', (0.15, 8.6, 0.1), (x, 9.2, D1 / 2 - 0.38), (60, 50, 40), name='TrainWinLead')
    add('Block', (4.6, 0.15, 0.1), (x, 9.2, D1 / 2 - 0.38), (60, 50, 40), name='TrainWinLead')
for s in (-1, 1):                                                              # weapon racks with staves + wooden swords
    add('Block', (0.6, 7, 10), (X1 + s * (W1 / 2 - 0.4), 3.7, -4), WOOD_D, 'Wood', name='TrainRack')
    for k in range(6):
        add('Cylinder', (6.2, 0.3, 0.3), (X1 + s * (W1 / 2 - 1.0), 3.8, -8 + k * 1.6), (150, 110, 70), 'Wood', rot=(0, 0, 90 - s * 6), name='TrainStaff')
    banner(X1 + s * (W1 / 2 - 0.5), 11.5, 7, 5.0, 6.5, 'destruction' if s < 0 else 'preservation', yaw=90 * s, name='TrainBanner')
for k in range(4):                                                             # straw training dummies at the back
    x = X1 - 12 + k * 8
    vcyl(x, 0.2, 11, 6.4, 0.5, WOOD_D, 'Wood', name='DummyPost')
    add('Cylinder', (3.6, 0.3, 0.3), (x, 4.8, 11), WOOD_D, 'Wood', name='DummyArms')
    add('Cylinder', (2.4, 1.6, 1.6), (x, 4.0, 11), (214, 186, 110), 'Fabric', rot=(0, 0, 90), name='DummyBody')
    add('Ball', (1.4, 1.4, 1.4), (x, 6.0, 11), (214, 186, 110), 'Fabric', name='DummyHead')
    add('Block', (1.62, 0.2, 1.62), (x, 4.2, 11), (150, 40, 40), 'Fabric', rot=(0, 45, 0), name='DummyBelt')
for k in range(3):                                                             # blue mats
    add('Block', (8, 0.3, 6), (X1 - 9 + k * 9, 0.35, 3), (54, 90, 170), 'Fabric', name='TrainMat')
add('Cylinder', (1.4, 1.2, 1.2), (X1 + 16.5, 0.9, -12.5), (110, 110, 118), 'Metal', rot=(0, 0, 90), name='Bucket')
for k in range(3):                                                             # spare brooms against the wall
    add('Cylinder', (5.0, 0.22, 0.22), (X1 + 18.6 - k * 0.6, 2.8, -13.6), (170, 120, 70), 'Wood', rot=(0, 0, 80), name='SpareBroomStick')
    add('Block', (0.7, 1.2, 0.5), (X1 + 18.0 - k * 0.6, 0.8, -13.6), (210, 180, 100), 'Fabric', rot=(0, 0, -10), name='SpareBroomHead')
for x in (X1 - 10, X1 + 10):                                                   # hanging lanterns
    add('Block', (0.12, 3, 0.12), (x, H1 - 1.5, 0), (40, 36, 34), 'Metal', name='LanternChain')
    add('Block', (1.2, 1.6, 1.2), (x, H1 - 3.6, 0), (255, 214, 140), 'Neon', name='Lantern', light={'color': [255, 214, 150], 'i': 26, 'r': 34})

# ================================================================ ERUDITION TOWER STUDY (interior, X2): octagon
X2, RR2, H2 = 700.0, 15.0, 24.0
vcyl(X2, -0.2, 0, 0.4, 2 * RR2 + 2, (60, 64, 96), 'Marble', name='TowerFloor')
vcyl(X2, H2 + 0.2, 0, 0.4, 2 * RR2 + 2, (40, 44, 80), name='TowerCeiling')
for k in range(8):
    a = k * 45
    w = 2 * RR2 * math.tan(math.radians(22.5)) + 0.4
    ring_seg(X2, 0, RR2 + 0.4, a, w, H2, 0.8, 0.2, STONE_D, name='TowerWall')
    if k == 0:                          # the back wall (+Z): a big round window with the night sky
        add('Cylinder', (0.3, 10, 10), (X2, 12, RR2 - 0.05), STONE_L, 'Cobblestone', rot=(0, 90, 0), name='TowerWinFrame')
        add('Cylinder', (0.2, 9, 9), (X2, 12, RR2 - 0.25), (30, 40, 90), 'Neon', rot=(0, 90, 0), name='TowerWinSky')
        for j in range(14):
            add('Ball', (0.25, 0.25, 0.1), (X2 + R.uniform(-3.4, 3.4), 12 + R.uniform(-3.4, 3.4), RR2 - 0.4), (255, 255, 230), 'Neon', name='TowerWinStar')
        continue
    ar = math.radians(a)
    cxw, czw = X2 + math.sin(ar) * (RR2 - 0.4), math.cos(ar) * (RR2 - 0.4)
    add('Block', (w - 1.6, 16, 1.2), (cxw, 8.2, czw), WOOD_D, 'Wood', rot=(0, a, 0), name='Bookshelf')
    for sh in range(6):                                                        # rows of book spines
        y = 1.4 + sh * 2.6
        add('Block', (w - 1.8, 0.2, 1.3), (cxw, y - 0.9, czw), (80, 54, 34), 'Wood', rot=(0, a, 0), name='Shelf')
        nb = 9
        for b in range(nb):
            off = -((w - 2.4) / 2) + (b + 0.5) * (w - 2.4) / nb
            hb = 1.3 + R.random() * 0.6
            col = R.choice([(140, 40, 40), (40, 80, 150), (50, 110, 60), (160, 120, 40), (90, 50, 120), (60, 60, 70), (150, 90, 50)])
            add('Block', (0.6, hb, 1.0), (cxw + math.cos(ar) * off - math.sin(ar) * 0.25, y - 0.8 + hb / 2, czw - math.sin(ar) * off - math.cos(ar) * 0.25),
                col, rot=(0, a, 0), name='Book')
vcyl(X2, 0.2, 0, 3.0, 1.6, WOOD_D, 'Wood', name='ReadingTableLeg')
vcyl(X2, 3.2, 0, 0.5, 9, WOOD, 'WoodPlanks', name='ReadingTable')
# the heart of the study (user: not a crystal ball - "too wizardy"): a big see-through book of light floating over the table,
# turning slowly, glowing lines of writing on its pages, the Erudition mark glowing under it, light motes rising round it
add('Block', (0.1, 0.1, 0.1), (X2, 6.6, 0), (140, 180, 255), 'Neon', name='StudyBookLight', light={'color': [150, 190, 255], 'i': 30, 'r': 30}, transp=1)
SPIN.append({'center': [X2, 6.6, 0], 'axis': [0, 1, 0], 'rpm': 3, 'parts': glow_book_parts()})
SPIN.append({'center': [X2, 3.55, 0], 'axis': [0, 1, 0], 'rpm': -2, 'parts': [
    {'shape': 'Block', 'size': [4.6, 0.04, 4.6], 'pos': [0, 0.02, 0], 'color': [40, 60, 120], 'mat': 'SmoothPlastic', 'name': 'StudyMark', 'transp': 1,
     'text': {'text': '', 'image': '/shared/marks/mark_erudition.png', 'bg': None, 'face': 'Top', 'glow': 0.8}}]})
AMBIENT.append({'center': [X2, 3.8, 0], 'radius': 3.2, 'height': 6.5, 'n': 70, 'color': [170, 210, 255], 'size': 0.32, 'speed': 0.7, 'seed': 3})
AMBIENT.append({'center': [X2, 0.6, 0], 'radius': 13, 'height': 20, 'n': 110, 'color': [150, 190, 255], 'size': 0.26, 'speed': 0.35, 'seed': 9})
for k in range(4):                                                             # open books + candles on the table
    a = math.radians(k * 90 + 45)
    add('Block', (1.4, 0.15, 1.0), (X2 + math.sin(a) * 3, 3.55, math.cos(a) * 3), (245, 236, 210), rot=(0, k * 90 + 45, 0), name='OpenBook')
    vcyl(X2 + math.sin(a + 0.6) * 3.4, 3.45, math.cos(a + 0.6) * 3.4, 0.8, 0.25, (250, 246, 230), name='StudyCandle')
    add('Ball', (0.25, 0.4, 0.25), (X2 + math.sin(a + 0.6) * 3.4, 4.45, math.cos(a + 0.6) * 3.4), (255, 200, 90), 'Neon', name='StudyFlame')
for k in range(4):                                                             # stools
    a = math.radians(k * 90)
    vcyl(X2 + math.sin(a) * 6.4, 0.2, math.cos(a) * 6.4, 2.0, 1.6, WOOD_D, 'Wood', name='Stool')
add('Ball', (1.2, 0.8, 1.2), (X2, H2 - 1.2, 0), (140, 180, 255), 'Neon', name='TowerLamp', light={'color': [180, 200, 255], 'i': 24, 'r': 34})
floor_mark(X2, 0.2, 0, 13, 'erudition', glow=0.45, name='StudyFloorMark')                 # the open book and star under the table
for k in range(24):                                                            # a ring of glowing blue runes round the floor mark
    a = math.radians(k * 15)
    add('Block', (0.5, 0.05, 0.16 if k % 2 else 0.5), (X2 + math.sin(a) * 8.0, 0.23, math.cos(a) * 8.0), (110, 170, 255), 'Neon', rot=(0, k * 15, 0), name='Rune')
for k in range(70):                                                            # the ceiling is a star chart
    add('Ball', (0.25, 0.25, 0.25), (X2 + R.uniform(-12, 12), H2 - 0.1, R.uniform(-12, 12)), (200, 220, 255), 'Neon', name='CeilingStar')
add('Block', (10, 0.04, 10), (X2, H2 - 0.05, 0), (40, 44, 80), name='CeilingMark',
    text={'text': '', 'image': '/shared/marks/mark_erudition.png', 'bg': None, 'face': 'Top', 'glow': 0.4}, rot=(180, 0, 0))
for k in range(9):                                                             # books floating round the room, open, glowing
    a = math.radians(k * 40 + 10)
    r, y = 8.6 + (k % 3) * 1.4, 8 + (k * 1.7) % 9
    add('Block', (1.5, 0.12, 1.0), (X2 + math.sin(a) * r, y, math.cos(a) * r), (40, 70, 150), 'Fabric', rot=(10 * (k % 3), k * 40, 0), name='FloatBookCover')
    add('Block', (1.4, 0.1, 0.92), (X2 + math.sin(a) * r, y + 0.1, math.cos(a) * r), (220, 234, 255), 'Neon', rot=(10 * (k % 3), k * 40, 0), name='FloatBookPages')
add('Cylinder', (4.2, 0.7, 0.7), (X2 + 5.6, 5.0, RR2 - 4.2), (180, 150, 80), 'Metal', rot=(0, 60, 35), name='Telescope')   # by the window
for dx in (-0.6, 0.6):
    add('Block', (0.2, 3.4, 0.2), (X2 + 5.2 + dx, 1.9, RR2 - 4.4), (60, 50, 40), 'Wood', rot=(0, 0, dx * 18), name='TelescopeLeg')
ar = math.radians(300)                                                        # one wide Erudition banner hanging from the ceiling
banner(X2 + math.sin(ar) * 11.5, 15.5, math.cos(ar) * 11.5, 5.4, 7.0, 'erudition', yaw=300, name='StudyBanner')                 # faces the middle of the room

# ================================================================ PRESERVATION BASTION (outdoor, east): gold walls, shields, a ward circle
PX, PZ = 170.0, 20.0
SAND, GOLDP = (224, 206, 162), PCOL['preservation']
add('Block', (52, 0.4, 44), (PX, 0.0, PZ), (210, 196, 166), 'Cobblestone', name='BastionFloor')
for s in (-1, 1):
    add('Block', (52, 12, 3), (PX, 6.2, PZ + s * 22), SAND, 'Cobblestone', name='BastionWall')
    add('Block', (3, 12, 44), (PX + s * 26, 6.2, PZ), SAND, 'Cobblestone', name='BastionWall')
    for k in range(13):                                                        # gold-trimmed battlements
        add('Block', (2.2, 2.0, 3.2), (PX - 24 + k * 4, 13.2, PZ + s * 22), SAND, 'Cobblestone', name='BastionMerlon')
    add('Block', (52.2, 0.5, 3.3), (PX, 12.0, PZ + s * 22), GOLDP, 'Metal', name='BastionTrim')
for dx in (-26, 26):                                                           # corner towers with gold domes
    for dz in (-22, 22):
        vcyl(PX + dx, 0.2, PZ + dz, 18, 8, SAND, 'Cobblestone', name='BastionTower')
        add('Ball', (8, 6, 8), (PX + dx, 18.4, PZ + dz), GOLDP, 'Metal', name='BastionDome')
# the gate (west wall, toward the castle) with a giant shield
add('Block', (3.2, 9, 8), (PX - 26, 4.7, PZ), (70, 52, 34), 'WoodPlanks', name='BastionGate')
wall_mark(PX - 27.62, 9.4, PZ, 7.0, 'preservation', yaw=90, glow=0.9, name='BastionShieldMark')          # outside, over the gate (faces -X)
wall_mark(PX + 24.3, 7.0, PZ, 9.0, 'preservation', yaw=90, glow=0.9, name='BastionInnerMark')
floor_mark(PX, 0.2, PZ, 16, 'preservation', glow=0.45, name='WardCircleMark')                 # the ward circle in the middle
for k in range(36):
    a = math.radians(k * 10)
    add('Block', (0.9, 0.06, 0.3), (PX + math.sin(a) * 9.5, 0.23, PZ + math.cos(a) * 9.5), (255, 220, 120), 'Neon', rot=(0, k * 10, 0), name='WardRing')
for k in range(4):                                                             # four pylons with floating gold crystals
    a = math.radians(k * 90 + 45)
    x, z = PX + math.sin(a) * 12, PZ + math.cos(a) * 12
    vcyl(x, 0.2, z, 6, 1.6, (240, 232, 210), 'Marble', name='Pylon')
    add('Block', (1.4, 1.4, 1.4), (x, 7.8, z), GOLDP, 'Neon', rot=(35.26, 45, 0), name='PylonCrystal', light={'color': [255, 214, 120], 'i': 8, 'r': 14})
for s in (-1, 1):                                                              # racks of gold-rimmed round shields
    add('Block', (16, 5, 1), (PX + 4, 2.7, PZ + s * 19.6), (110, 80, 50), 'Wood', name='ShieldRack')
    for k in range(5):
        x = PX - 2 + k * 3.2
        add('Cylinder', (0.3, 2.6, 2.6), (x, 3.4, PZ + s * 19.0), GOLDP, 'Metal', rot=(0, 90, 0), name='ShieldRim')
        add('Cylinder', (0.32, 2.0, 2.0), (x, 3.4, PZ + s * 19.0), (70, 90, 150), rot=(0, 90, 0), name='ShieldFace')
        add('Ball', (0.5, 0.5, 0.3), (x, 3.4, PZ + s * 18.8), GOLDP, 'Metal', name='ShieldBoss')
banner(PX + 12, 7.6, PZ + 20.4, 6.0, 7.6, 'preservation', name='BastionBanner')                 # one wide banner per long wall
banner(PX + 12, 7.6, PZ - 20.4, 6.0, 7.6, 'preservation', yaw=180, name='BastionBanner')

# ================================================================ ABUNDANCE GREENHOUSE (outdoor, south-east): glass, flowers, a healing tree
GX, GZ = 170.0, -80.0
ABN = PCOL['abundance']
add('Block', (46, 0.4, 34), (GX, 0.0, GZ), (150, 120, 84), 'WoodPlanks', name='GreenhouseFloor')
for s in (-1, 1):                                                              # glass walls in white iron frames
    add('Block', (46, 16, 0.3), (GX, 8.2, GZ + s * 17), (200, 240, 220), 'Glass', name='GreenGlass', transp=0.7)
    add('Block', (0.3, 16, 34), (GX + s * 23, 8.2, GZ), (200, 240, 220), 'Glass', name='GreenGlass', transp=0.7)
for k in range(9):
    for s in (-1, 1):
        add('Block', (0.4, 16, 0.4), (GX - 23 + k * 5.75, 8.2, GZ + s * 17), (240, 244, 240), 'Metal', name='GreenFrame')
    add('Block', (0.4, 0.4, 34.4), (GX - 23 + k * 5.75, 16.2, GZ), (240, 244, 240), 'Metal', name='GreenRoofBeam')
for s in (-1, 1):                                                              # a pitched glass roof
    add('Block', (46.4, 0.3, 19.4), (GX, 20.2, GZ + s * 8.6), (200, 240, 220), 'Glass', rot=(s * -24, 0, 0), name='GreenRoof', transp=0.72)
add('Block', (46.4, 0.4, 0.4), (GX, 24.2, GZ), (240, 244, 240), 'Metal', name='GreenRidge')
# the healing tree in the middle: a twisted trunk, a wide canopy, glowing drops hanging from it
vcyl(GX, 0.2, GZ, 9, 2.4, (120, 84, 54), 'Wood', name='HealTreeTrunk')
for dx, dy, dz, k in ((0, 12, 0, 1.0), (3, 10.6, 1.4, 0.7), (-3, 10.8, -1, 0.7), (0.5, 14, -0.5, 0.6), (-1.5, 11, 2.6, 0.6)):
    add('Ball', (11 * k, 7 * k, 11 * k), (GX + dx, dy, GZ + dz), (80, 170, 80), 'Grass', name='HealTreeLeaves')
for k in range(14):
    a = math.radians(k * 26)
    r = 3 + (k % 3) * 1.4
    add('Block', (0.06, 1.2 + (k % 3) * 0.5, 0.06), (GX + math.sin(a) * r, 7.6 - (k % 3) * 0.25, GZ + math.cos(a) * r), (90, 150, 80), name='DropStem')
    add('Ball', (0.45, 0.6, 0.45), (GX + math.sin(a) * r, 6.8 - (k % 3) * 0.5, GZ + math.cos(a) * r), (190, 255, 190), 'Neon', name='HealDrop')
add('Ball', (1, 1, 1), (GX, 9, GZ), (190, 255, 190), 'Neon', name='HealTreeGlow', light={'color': [180, 255, 180], 'i': 16, 'r': 24})
floor_mark(GX, 0.2, GZ + 9, 7, 'abundance', glow=0.5, name='GreenFloorMark')
for k in range(6):                                                             # flower beds along both glass walls
    for s in (-1, 1):
        x, z = GX - 17 + k * 6.8, GZ + s * 13.5
        add('Block', (5.6, 1.2, 3.6), (x, 0.8, z), (120, 84, 54), 'WoodPlanks', name='FlowerBed')
        add('Block', (5.2, 0.2, 3.2), (x, 1.45, z), (80, 56, 40), name='Soil')
        for j in range(6):
            c = [(250, 110, 150), (255, 210, 60), (160, 110, 240), (250, 250, 250), (255, 140, 60), (120, 200, 255)][(k + j) % 6]
            add('Cylinder', (1.0, 0.12, 0.12), (x - 2 + j * 0.8, 2.0, z + (0.6 if j % 2 else -0.6)), (70, 150, 60), rot=(0, 0, 90), name='Stem')
            add('Ball', (0.7, 0.5, 0.7), (x - 2 + j * 0.8, 2.6, z + (0.6 if j % 2 else -0.6)), c, name='Bloom')
for k in range(8):                                                             # hanging vines from the roof beams
    add('Block', (0.3, 4 + (k % 3), 0.3), (GX - 20 + k * 5.75, 14 - (k % 3) * 0.5, GZ + (5 if k % 2 else -5)), (70, 150, 60), 'Grass', name='Vine')
add('Block', (2.2, 0.8, 6), (GX - 12, 1.0, GZ + 4), (240, 240, 236), 'Fabric', name='HealCot')        # a cot for the healing
add('Block', (2.0, 0.6, 1.4), (GX - 12, 1.6, GZ + 6.4), (250, 250, 250), 'Fabric', name='HealPillow')
banner(GX + 8, 10.0, GZ + 16.4, 6.0, 7.6, 'abundance', name='GreenBanner')

# ================================================================ HARMONY PAVILION (outdoor, south-west): a round music pavilion
HX, HZ = -150.0, -80.0
HAR = PCOL['harmony']
vcyl(HX, 0.2, HZ, 0.8, 30, (244, 236, 240), 'Marble', name='PavilionFloor')
for k in range(3):                                                             # steps all round
    vcyl(HX, 0.0, HZ, 0.4 + k * 0.0, 32 + (2 - k) * 2.0, (230, 220, 228), 'Marble', name='PavilionStep')
for k in range(10):                                                            # ten pink-veined white pillars
    a = math.radians(k * 36)
    x, z = HX + math.sin(a) * 13, HZ + math.cos(a) * 13
    vcyl(x, 1.0, z, 13, 1.4, (250, 240, 246), 'Marble', name='PavilionPillar')
    vcyl(x, 13.6, z, 0.8, 2.0, HAR, 'Marble', name='PillarCap')
    vcyl(x, 1.0, z, 0.8, 2.0, HAR, 'Marble', name='PillarBase')
    for j in range(2):                                                         # ribbons streaming from the pillar tops
        add('Block', (0.06, 4.5, 0.5), (x + math.sin(a + 0.3) * 0.9, 11.6 - j * 0.6, z + math.cos(a + 0.3) * 0.9), HAR if j == 0 else (255, 255, 255), 'Fabric', rot=(0, k * 36, 8 - j * 16), name='Ribbon')
vcyl(HX, 14.4, HZ, 1.2, 30, (250, 240, 246), 'Marble', name='PavilionRim')
add('Ball', (28, 10, 28), (HX, 19.55, HZ), (246, 170, 206), 'Marble', name='PavilionDome')       # sits ON the rim (its lower half is hidden inside the roof disc)
vcyl(HX, 24.4, HZ, 3, 0.4, GOLD, 'Metal', name='DomeSpire')
# three interlocking glowing rings in the middle (the Harmony mark, made real)
for cx, cy in ((0, 8.6), (-2.2, 5.6), (2.2, 5.6)):
    hoop(HX + cx, cy, HZ, 3.1, HAR, yaw=0, n=30, t=0.34, name='HarmonyHoop')
add('Ball', (1, 1, 1), (HX, 6.6, HZ), (255, 200, 230), 'Neon', name='HarmonyHeart', light={'color': [255, 170, 210], 'i': 16, 'r': 26})
floor_mark(HX, 1.0, HZ, 9, 'harmony', glow=0.5, name='PavilionFloorMark')
for k in range(8):                                                             # wind chimes hanging under the dome
    a = math.radians(k * 45 + 20)
    x, z = HX + math.sin(a) * 9, HZ + math.cos(a) * 9
    add('Block', (0.06, 2.0, 0.06), (x, 13.2, z), (200, 200, 210), name='ChimeString')
    for j in range(4):
        vcyl(x + (j - 1.5) * 0.25, 10.2 + (j % 2) * 0.4, z, 1.6 - (j % 2) * 0.4, 0.14, (230, 214, 150), 'Metal', name='Chime')
add('Block', (0.4, 5.0, 2.6), (HX + 7, 3.5, HZ + 4), GOLD, 'Metal', rot=(0, 30, 0), name='HarpFrame')            # a harp and drums
for j in range(6):
    add('Block', (0.04, 4.0 - j * 0.4, 0.04), (HX + 7.2, 3.2, HZ + 3.2 + j * 0.3), (250, 240, 220), name='HarpString')
for k, (dx, dz) in enumerate(((-7, 3), (-8.4, -1), (-6, -4))):
    vcyl(HX + dx, 1.0, HZ + dz, 1.8 - k * 0.3, 2.2 - k * 0.3, HAR if k % 2 else (250, 240, 246), 'Fabric', name='Drum')
for k in range(12):                                                            # floor cushions in a circle
    a = math.radians(k * 30 + 15)
    add('Block', (1.8, 0.5, 1.8), (HX + math.sin(a) * 10.6, 1.25, HZ + math.cos(a) * 10.6), HAR if k % 2 else (190, 150, 240), 'Fabric', rot=(0, k * 30, 0), name='Cushion')

# ================================================================ SKY of the Sovereigns (X3): a dark star room with six constellations
X3 = -700.0
SW, SH = 300.0, 170.0
NAVY_D = (3, 4, 12)
add('Block', (SW, 1, SW), (X3, -0.3, 0), NAVY_D, 'Neon', name='SkyFloor')                  # Neon = unlit: a true night void
add('Block', (SW, 1, SW), (X3, SH, 0), NAVY_D, 'Neon', name='SkyCeiling')
for s in (-1, 1):
    add('Block', (SW, SH, 1), (X3, SH / 2, s * SW / 2), NAVY_D, 'Neon', name='SkyWall')
    add('Block', (1, SH, SW), (X3 + s * SW / 2, SH / 2, 0), NAVY_D, 'Neon', name='SkyWall')
for k in range(700):                                                           # stars on the walls and ceiling
    side = R.randrange(5)
    u, v = R.uniform(-SW / 2 + 2, SW / 2 - 2), R.uniform(12, SH - 2)
    big = R.random() < 0.08
    sz = 0.9 if big else R.uniform(0.25, 0.55)
    col = R.choice([(255, 255, 255), (210, 225, 255), (255, 240, 210)])
    if side == 0:
        pos = (X3 + u, SH - 0.6, R.uniform(-SW / 2 + 2, SW / 2 - 2))
    elif side in (1, 2):
        pos = (X3 + u, v, (SW / 2 - 0.6) * (1 if side == 1 else -1))
    else:
        pos = (X3 + (SW / 2 - 0.6) * (1 if side == 3 else -1), v, u)
    add('Ball', (sz, sz, sz), pos, col, 'Neon', name='Star')


def constellation(path, cx, cy, cz, yaw, scale=30.0):
    """the Path symbol drawn as a constellation: bright stars at the corners, thin glowing lines between them"""
    c = PCOL[path]
    a = math.radians(yaw)

    def world(u, v):                    # symbol coords (y down) -> a vertical plane facing the room centre
        return (cx + math.cos(a) * u * scale, cy - v * scale, cz - math.sin(a) * u * scale)

    for kind, data, role, w in symbol(path):
        if kind == 'dot':
            x, y, r = data
            add('Ball', (2.2, 2.2, 2.2), world(x, y), (255, 255, 255), 'Neon', name='ConstStar')
            continue
        pts = list(data)
        if kind == 'fill':
            pts = pts + [pts[0]]
        # thin the polyline to the points where it turns (plus every ~3 studs)
        keep = [pts[0]]
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = keep[-1], pts[i], pts[i + 1]
            d = math.hypot(x1 - x0, y1 - y0) * scale
            turn = abs(math.atan2(y2 - y1, x2 - x1) - math.atan2(y1 - y0, x1 - x0))
            if d > 7 or (turn > 0.35 and d > 1.5):
                keep.append(pts[i])
        keep.append(pts[-1])
        for i, (x, y) in enumerate(keep):
            big = i in (0, len(keep) - 1) or i % 3 == 0
            add('Ball', (1.5 if big else 0.9,) * 3, world(x, y), (255, 255, 255) if big else c, 'Neon', name='ConstStar')
        for (x0, y0), (x1, y1) in zip(keep, keep[1:]):
            p0, p1 = world(x0, y0), world(x1, y1)
            L = math.dist(p0, p1)
            if L < 0.3:
                continue
            roll = math.degrees(math.atan2(-(y1 - y0), (x1 - x0)))
            add('Block', (L, 0.28, 0.28), ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2), c, 'Neon', rot=(0, yaw, roll), name='ConstLine')
        # a soft glow behind it: a big faint disc in the Path colour
    back = (cx - math.sin(a) * 1.5, cy, cz - math.cos(a) * 1.5)          # behind it, away from the viewer
    add('Cylinder', (0.2, scale * 2.3, scale * 2.3), back, c, 'Neon', rot=(0, yaw + 90, 0), name='ConstHalo', transp=0.9)        # a faint coloured nebula behind it


for k, pth in enumerate(PATHS6):
    ang = k * 60 + 30                                                          # round the camera, facing it
    ar = math.radians(ang)
    r = 112
    constellation(pth, X3 + math.sin(ar) * r, 62 + (k % 2) * 22, math.cos(ar) * r, yaw=ang + 180)

out = os.path.join(here, '..', 'shared', 'maps', 'academy.json')
from zfight_fix import fix_zfighting  # noqa: E402
fix_zfighting(parts)       # user rule: never any Z-fighting (flush faces of different parts flicker)
json.dump({'name': 'academy', 'parts': parts, 'spin': SPIN, 'ambient': AMBIENT}, open(out, 'w'), separators=(',', ':'))
print(f'wrote {len(parts)} parts -> {os.path.normpath(out)}')
