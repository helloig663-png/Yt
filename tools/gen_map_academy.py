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
    """a hanging Path banner: cloth in the Path's dark colour, the glowing mark on it, gold rod and fringe.
    yaw 0 = the picture faces -Z."""
    c = PCOL[path]
    a = math.radians(yaw)
    fx, fz = -math.sin(a), -math.cos(a)          # front direction
    add('Block', (w, h, 0.2), (x, y, z), dark(c, 0.5), 'Fabric', rot=(0, yaw, 0), name=name,
        text={'text': '', 'image': f'/shared/marks/mark_{path}.png', 'bg': list(dark(c, 0.5)), 'glow': 0.6})
    add('Block', (w + 0.1, 0.5, 0.3), (x, y - h / 2 - 0.25, z), c, 'Fabric', rot=(0, yaw, 0), name=name + 'Hem')
    add('Cylinder', (w + 1.2, 0.3, 0.3), (x - fx * 0.0, y + h / 2 + 0.2, z), GOLD, 'Metal', rot=(0, yaw, 0), name=name + 'Rod')
    for s in (-1, 1):
        add('Ball', (0.5, 0.5, 0.5), (x + math.cos(a) * s * (w / 2 + 0.6), y + h / 2 + 0.2, z - math.sin(a) * s * (w / 2 + 0.6)), GOLD, 'Metal', name=name + 'Knob')


def arch_window(x, y, z, w, h, glass, frame=STONE_L, yaw=0, glow=False, name='Window'):
    """a tall arched window flat on a wall (faces -Z at yaw 0): stone frame, glass, round top"""
    add('Block', (w + 0.8, h + 0.8, 0.3), (x, y, z), frame, 'Cobblestone', rot=(0, yaw, 0), name=name + 'Frame')
    a = math.radians(yaw)
    off = (-math.sin(a) * 0.2, -math.cos(a) * 0.2)
    add('Block', (w, h, 0.2), (x + off[0], y, z + off[1]), glass, 'Neon' if glow else 'Glass', rot=(0, yaw, 0), name=name)
    add('Cylinder', (0.3, w + 0.8, w + 0.8), (x, y + h / 2, z), frame, 'Cobblestone', rot=(0, yaw + 90, 0), name=name + 'ArchF')
    add('Cylinder', (0.2, w, w), (x + off[0], y + h / 2, z + off[1]), glass, 'Neon' if glow else 'Glass', rot=(0, yaw + 90, 0), name=name + 'Arch')
    # lead / mullions
    add('Block', (0.12, h + w / 2, 0.1), (x + off[0] * 1.6, y + w / 4, z + off[1] * 1.6), (40, 36, 40), rot=(0, yaw, 0), name=name + 'Lead')
    add('Block', (w, 0.12, 0.1), (x + off[0] * 1.6, y + h * 0.15, z + off[1] * 1.6), (40, 36, 40), rot=(0, yaw, 0), name=name + 'Lead')


def torch(x, y, z, name='Torch', r=18, i=14):
    add('Cylinder', (1.4, 0.3, 0.3), (x, y - 0.7, z), (60, 50, 40), 'Metal', rot=(0, 0, 90), name=name + 'Stick')
    add('Cylinder', (0.5, 0.8, 0.8), (x, y, z), (70, 60, 50), 'Metal', rot=(0, 0, 90), name=name + 'Cup')
    add('Ball', (0.7, 1.1, 0.7), (x, y + 0.7, z), (255, 150, 40), 'Neon', name=name + 'Flame', light={'color': [255, 170, 90], 'i': i, 'r': r})
    add('Ball', (0.4, 0.7, 0.4), (x, y + 0.8, z), (255, 230, 150), 'Neon', name=name + 'Core')


def brazier(x, z, y0=0.2, name='Brazier'):
    vcyl(x, y0, z, 3.0, 0.6, (60, 54, 50), 'Metal', name=name + 'Leg')
    vcyl(x, y0 + 3.0, z, 0.9, 2.4, (70, 62, 56), 'Metal', name=name + 'Bowl')
    add('Ball', (1.8, 1.6, 1.8), (x, y0 + 4.5, z), (255, 140, 40), 'Neon', name=name + 'Fire', light={'color': [255, 160, 80], 'i': 20, 'r': 26})
    add('Ball', (1.0, 1.4, 1.0), (x, y0 + 4.9, z), (255, 220, 130), 'Neon', name=name + 'Core')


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
    banner(x + (0 if abs(x) > 20 else (-1.5 if x < 0 else 1.5)) , 19.0, FZ - 0.6, 4.0, 9.0, pth, name='FacadeBanner')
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
add('Cylinder', (0.4, 62, 62), (AX, 0.0, AZ), (220, 196, 150), 'Sand', rot=(0, 0, 90), name='ArenaSand')
for k in range(12):                                                            # a faint painted circle
    add('Block', (0.4, 0.05, 2.6), (AX + math.sin(math.radians(k * 30)) * 12, 0.215, AZ + math.cos(math.radians(k * 30)) * 12), (200, 176, 130),
        rot=(0, k * 30 + 90, 0), name='ArenaLine')
WALL_R, N = 31.0, 40
seg_w = 2 * WALL_R * math.sin(math.pi / N) + 0.12
for k in range(N):
    a = k * 360 / N + 4.5
    if a < 13.5 or a > 346.5:          # the gate (north)
        continue
    if 171 < a < 189:                   # the breakable wall (south): story prop 'arena_wall'
        continue
    ring_seg(AX, AZ, WALL_R, a, seg_w, 7.0, 1.6, 0.2, (176, 168, 156), name='ArenaWall')
    ring_seg(AX, AZ, WALL_R - 0.1, a, seg_w, 0.6, 2.0, 7.2, (196, 188, 176), name='ArenaWallCap')
# gate posts and an arch above the gate
for s in (-1, 1):
    a = math.radians(s * 12.5)
    add('Block', (2.4, 11, 2.4), (AX + math.sin(a) * WALL_R, 5.7, AZ + math.cos(a) * WALL_R), STONE_L, 'Cobblestone', name='GatePost')
add('Block', (16, 2.0, 2.4), (AX, 10.2, AZ + WALL_R), STONE_L, 'Cobblestone', name='GateLintel')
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
    ring_seg(AX, AZ, 47.0, a, 2 * 47 * math.sin(math.pi / N) + 0.15, 17.0, 1.4, 0.0, (176, 168, 156), name='ArenaOuter')
for k in range(12):
    a = k * 30 + 15
    if a in (345, 15):
        continue
    ar = math.radians(a)
    x, z = AX + math.sin(ar) * 47.6, AZ + math.cos(ar) * 47.6
    vcyl(x, 17.0, z, 10, 0.5, (60, 56, 52), 'Metal', name='BannerPole')
    banner(x - math.sin(ar) * 0.4, 22.0, z - math.cos(ar) * 0.4, 3.2, 6.0, PATHS6[k % 6], yaw=a, name='ArenaBanner')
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
        banner(X0 + s * (W0 / 2 - 0.7), 22.0, -22 + k * 20, 4.6, 10.0, pth, yaw=-90 * s, name='HallBanner')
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
    banner(X1 + s * (W1 / 2 - 0.5), 11.5, 7, 3.4, 6.5, 'destruction' if s < 0 else 'preservation', yaw=-90 * s, name='TrainBanner')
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
add('Ball', (2.0, 2.0, 2.0), (X2, 4.9, 0), (130, 180, 255), 'Neon', name='StudyOrb', light={'color': [140, 180, 255], 'i': 30, 'r': 30})
vcyl(X2, 3.7, 0, 0.3, 1.4, GOLD, 'Metal', name='OrbStand')
for k in range(4):                                                             # open books + candles on the table
    a = math.radians(k * 90 + 45)
    add('Block', (1.4, 0.15, 1.0), (X2 + math.sin(a) * 3, 3.55, math.cos(a) * 3), (245, 236, 210), rot=(0, k * 90 + 45, 0), name='OpenBook')
    vcyl(X2 + math.sin(a + 0.6) * 3.4, 3.45, math.cos(a + 0.6) * 3.4, 0.8, 0.25, (250, 246, 230), name='StudyCandle')
    add('Ball', (0.25, 0.4, 0.25), (X2 + math.sin(a + 0.6) * 3.4, 4.45, math.cos(a + 0.6) * 3.4), (255, 200, 90), 'Neon', name='StudyFlame')
for k in range(4):                                                             # stools
    a = math.radians(k * 90)
    vcyl(X2 + math.sin(a) * 6.4, 0.2, math.cos(a) * 6.4, 2.0, 1.6, WOOD_D, 'Wood', name='Stool')
add('Ball', (1.2, 0.8, 1.2), (X2, H2 - 1.2, 0), (140, 180, 255), 'Neon', name='TowerLamp', light={'color': [180, 200, 255], 'i': 24, 'r': 34})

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
json.dump({'name': 'academy', 'parts': parts}, open(out, 'w'), separators=(',', ':'))
print(f'wrote {len(parts)} parts -> {os.path.normpath(out)}')
