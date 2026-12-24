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
  GREAT HALL X0 = 420: W 44, D 80, H 30. Entrance on the front wall z -40. Stage z 24..40, top y 2.6; the sorting dais: the crystal
             (story prop 'sort_crystal') stands in the gold cradle at (X0, 7.8, 30). Teachers' table z 36. Student tables along the aisle.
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
PARTICLES = []                  # map.particles: standing emitters of the particle system (preview/particles.js)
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


def hoop(cx, cy, cz, r, color, yaw=0, n=28, t=0.35, mat='Neon', name='Hoop', **kw):
    """an upright ring (outline) made of short blocks, in the plane facing yaw (0 = facing -Z)"""
    a = math.radians(yaw)
    for k in range(n):
        th = 2 * math.pi * k / n
        u, v = math.cos(th) * r, math.sin(th) * r
        add('Block', (2 * math.pi * r / n + 0.06, t, t), (cx + math.cos(a) * u, cy + v, cz - math.sin(a) * u), color, mat,
            rot=(0, yaw, math.degrees(th) + 90), name=name, **kw)


def ehoop(cx, cy, cz, rx, ry, color, yaw=0, n=40, t=0.2, mat='Neon', name='EHoop', **kw):
    """the upper half of an upright ellipse (a dome's meridian) made of short blocks, in the plane facing yaw"""
    a = math.radians(yaw)
    pts = [(math.cos(math.pi * k / n) * rx, math.sin(math.pi * k / n) * ry) for k in range(n + 1)]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        um, vm = (u0 + u1) / 2, (v0 + v1) / 2
        add('Block', (math.hypot(u1 - u0, v1 - v0) + 0.05, t, t), (cx + math.cos(a) * um, cy + vm, cz - math.sin(a) * um), color, mat,
            rot=(0, yaw, math.degrees(math.atan2(v1 - v0, u1 - u0))), name=name, **kw)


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


def candle(x, y0, z, h=0.8, d=0.26, lit=True, name='Candle'):
    """a real candle in a brass dish: wax with drips and a melted pool on top, a black wick, a teardrop flame with a white-hot
    core and a blue base, a soft halo, and (lit=True) a small flickering light"""
    gold = (196, 156, 70)
    vcyl(x, y0, z, 0.08, d * 2.6, gold, 'Metal', name=name + 'Dish')
    vcyl(x, y0 + 0.08, z, 0.05, d * 2.9, gold, 'Metal', name=name + 'DishRim', transp=0)
    top = y0 + 0.08 + h
    vcyl(x, y0 + 0.08, z, h, d, (246, 238, 214), name=name)
    vcyl(x, top - 0.03, z, 0.05, d * 0.78, (232, 222, 192), name=name + 'Pool')
    for k, a in enumerate((20, 140, 250)):                                     # wax drips running down the side
        ar = math.radians(a)
        L = 0.18 + 0.12 * k
        add('Ball', (0.07, L, 0.07), (x + math.sin(ar) * d / 2, top - L / 2 + 0.02, z + math.cos(ar) * d / 2), (248, 242, 222), name=name + 'Drip')
    add('Ball', (d * 1.3, 0.06, d * 1.3), (x + 0.08, y0 + 0.1, z - 0.05), (244, 236, 212), name=name + 'Puddle')
    add('Block', (0.025, 0.12, 0.025), (x, top + 0.06, z), (30, 24, 20), name=name + 'Wick')
    light = {'color': [255, 186, 110], 'i': 3.2, 'r': 9, 'flicker': True} if lit else None
    kw = {'light': light} if light else {}
    add('Flame', (0.17, 0.44, 0.17), (x, top + 0.31, z), (255, 168, 58), 'Neon', name=name + 'Flame', transp=0.2, **kw)
    add('Flame', (0.07, 0.22, 0.07), (x, top + 0.22, z), (255, 250, 226), 'Neon', name=name + 'FlameCore')
    add('Ball', (0.08, 0.05, 0.08), (x, top + 0.12, z), (110, 150, 255), 'Neon', name=name + 'FlameBase', transp=0.35)
    add('Ball', (0.7, 0.95, 0.7), (x, top + 0.32, z), (255, 180, 90), 'Neon', name=name + 'Halo', transp=0.9)


def crystal(x, y0, z, sc, color, name='Crystal', light=None):
    """a real six-sided quartz point standing on its lower tip at y0: a glass shell over a glowing heart"""
    R_, B, Tt, Bt = 0.62 * sc, 2.1 * sc, 1.05 * sc, 0.75 * sc
    add('Cone', (Bt, 2 * R_, 2 * R_), (x, y0 + Bt / 2, z), color, 'Glass', rot=(0, 0, -90), name=name, transp=0.45)
    add('Hex', (B, 2 * R_, 2 * R_), (x, y0 + Bt + B / 2, z), color, 'Glass', rot=(0, 0, 90), name=name, transp=0.45)
    add('Cone', (Tt, 2 * R_, 2 * R_), (x, y0 + Bt + B + Tt / 2, z), color, 'Glass', rot=(0, 0, 90), name=name, transp=0.45)
    kw = {'light': light} if light else {}
    add('Hex', (B * 0.9, 1.3 * R_, 1.3 * R_), (x, y0 + Bt + B / 2, z), color, 'Neon', rot=(0, 30, 90), name=name + 'Heart', transp=0.25, **kw)
    add('Cone', (Tt * 0.8, 1.3 * R_, 1.3 * R_), (x, y0 + Bt + B + Tt * 0.4 - 0.03, z), color, 'Neon', rot=(0, 30, 90), name=name + 'Heart', transp=0.25)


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
add('Lathe', (15.6, 0.9, 15.6), (0, 1.95, 20), STONE_L, 'Marble', name='FountainRim', profile=[[0.425, -0.5], [0.5, -0.5], [0.5, 0.32], [0.485, 0.5], [0.44, 0.5], [0.425, 0.32]], seg=64)   # a wide rim to sit on (top y 2.4)
vcyl(0, 0.2, 20, 1.62, 13.2, (54, 104, 116), 'Marble', name='FountainFloor')                                                   # blue-green tiles under the water
vcyl(0, 1.95, 20, 0.12, 13.3, (196, 232, 236), 'Water', name='FountainWater', noShadow=True, water={'c': [0, 20], 'ring': 3.3, 'rim': 6.62})
_FP = [[1.72, 5.86], [1.95, 5.84], [2.2, 5.7], [2.5, 5.35], [2.75, 4.8], [2.95, 4.1], [3.1, 3.3], [3.22, 2.6], [3.3, 2.05]]          # the sheet of water spilling over the cup and falling
add('Lathe', (6.6, 3.81, 6.6), (0, 3.955, 20), (190, 226, 240), 'WaterFall', name='FountainFall', noShadow=True, seg=72, profile=[[round(r / 6.6, 4), round((y - 3.955) / 3.81, 4)] for r, y in _FP], water={'c': [0, 20], 'y': [2.05, 5.86]})
vcyl(0, 5.72, 20, 0.12, 3.2, (196, 232, 236), 'Water', name='CupWater', noShadow=True, water={'c': [0, 20], 'ring': 0.6, 'rim': 1.6})
PARTICLES += [{'type': 'crowns', 'at': [0, 2.05, 20], 'ring': [3.3, 3.3], 'round': True, 'box': [0.25, 0.02, 0.25], 'n': 170, 'vel': [0, 2.1, 0], 'jit': 0.9, 'size': [0.08, 0.05], 'far': 60},      # drops jumping where it lands, a fine mist round it
              {'type': 'steam', 'at': [0, 2.2, 20], 'box': [3.6, 0.1, 3.6], 'n': 26, 'vel': [0.05, 0.35, 0], 'size': [0.7, 1.9], 'op': 0.13, 'add': 0.3, 'cols': [[0.86, 0.94, 1]], 'far': 60}]
vcyl(0, 0.2, 20, 5.0, 2.2, STONE_L, 'Marble', name='FountainPillar')
vcyl(0, 5.2, 20, 0.6, 3.4, GOLD, 'Metal', name='FountainCup')
crystal(0, 5.8, 20, 1.15, (200, 222, 255), name='FountainCrystal', light={'color': [200, 220, 255], 'i': 8, 'r': 18})   # standing on its point in the cup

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
add('Cylinder', (0.4, 7, 7), (0, 42.5, FZ + 5.7), (244, 236, 214), rot=(0, 90, 0), name='Clock')                   # the face (front at FZ + 5.5)
add('Cylinder', (0.5, 7.7, 7.7), (0, 42.5, FZ + 5.77), GOLD, 'Metal', rot=(0, 90, 0), name='ClockRim')
for k in range(12):                                                            # hour marks
    a = math.radians(k * 30)
    big = k % 3 == 0
    add('Block', (0.22 if big else 0.14, 0.7 if big else 0.42, 0.06), (math.sin(a) * 2.85, 42.5 + math.cos(a) * 2.85, FZ + 5.47), (40, 34, 30),
        rot=(0, 0, -k * 30), name='ClockMark')
for ang, L, w, zz in ((300, 1.7, 0.24, 5.43), (60, 2.6, 0.15, 5.39)):           # hour hand at ten, minute hand at ten past
    a = math.radians(ang)
    add('Block', (w, L, 0.05), (math.sin(a) * L / 2 * 0.85, 42.5 + math.cos(a) * L / 2 * 0.85, FZ + zz), (30, 26, 24), 'Metal', rot=(0, 0, -ang), name='ClockHand')
add('Cylinder', (0.14, 0.42, 0.42), (0, 42.5, FZ + 5.3), GOLD, 'Metal', rot=(0, 90, 0), name='ClockPin')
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
vcyl(TX, 93.6, TZ, 1.4, 1.6, STONE_L, 'Marble', name='EruOrbColumn')
add('Ball', (4, 4, 4), (TX, 96.8, TZ), (120, 170, 255), 'Neon', name='EruOrb')                                # on its column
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
    if 162 < a < 198:                   # the breach (south, 4 segments ~19 wide): story prop 'arena_wall' fills it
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
add('Block', (6.4, 6.0, 0.8), (AX, 14.2, AZ + WALL_R - 0.6), (110, 96, 88), 'Cobblestone', name='GatePlaque')       # a stone plaque standing on the lintel
wall_mark(AX, 14.2, AZ + WALL_R - 1.06, 5.0, 'destruction', glow=0.8, name='GateMark')
# the BEAST GATE behind the breach: no stands above it, two massive pillars, a lintel high above, and a deep dark tunnel the
# monster waits in (out of sight from inside the arena until the wall bursts)
BG = (44, 38, 40)
for s_ in (-1, 1):
    a = math.radians(180 + s_ * 20.5)
    for r_ in (33.6, 37.6, 41.6, 45.6):
        add('Block', (4.2, 19.0, 4.2), (AX + math.sin(a) * r_, 9.7, AZ + math.cos(a) * r_), (150, 136, 126), 'Cobblestone', rot=(0, math.degrees(a), 0), name='BeastGatePillar')
add('Block', (28, 4.0, 14), (AX, 21.2, AZ - 39.6), (140, 126, 116), 'Cobblestone', name='BeastGateLintel')
wall_mark(AX, 21.2, AZ - 32.52, 6.0, 'destruction', yaw=180, glow=0.6, name='BeastGateMark')        # faces into the arena
add('Block', (16, 0.4, 34), (AX, 0.0, AZ - 48), (52, 44, 40), 'Cobblestone', name='BeastTunnelFloor')
for s_ in (-1, 1):
    add('Block', (1.2, 19.0, 34), (AX + s_ * 8.6, 9.7, AZ - 48), BG, 'Cobblestone', name='BeastTunnelSide')
add('Block', (18.4, 1.2, 34), (AX, 19.8, AZ - 48), BG, 'Cobblestone', name='BeastTunnelRoof')
add('Block', (18.4, 19.0, 1.2), (AX, 9.7, AZ - 65.4), (20, 16, 18), 'Cobblestone', name='BeastTunnelBack')
for k in range(4):                                                             # chains and a raised portcullis inside
    add('Block', (16, 0.5, 0.5), (AX, 18.6, AZ - 36 - k * 0.0 - 0.6), (50, 48, 50), 'Metal', name='Portcullis')
for k in range(9):
    add('Block', (0.45, 3.4, 0.45), (AX - 7 + k * 1.75, 17.0, AZ - 36.6), (50, 48, 50), 'Metal', name='PortcullisBar')
# stands: five tiers all round (raised over the tunnel, open at the gate)
for t in range(5):
    r = 33.3 + t * 2.6
    top = 7.4 + t * 1.6
    w = 2 * r * math.sin(math.pi / N) + 0.15
    for k in range(N):
        a = k * 360 / N + 4.5
        if a < 13.5 or a > 346.5:
            continue
        if 158 < a < 202:                                                      # no stands over the beast gate
            continue
        ring_seg(AX, AZ, r, a, w, top, 2.62, 0.0, (168, 160, 148), name='Stand')
        ring_seg(AX, AZ, r - 0.5, a, w - 0.06, 0.3, 1.2, top + (k % 2) * 0.025, WOOD if (k + t) % 2 else WOOD_D, 'WoodPlanks', name='Bench')   # neighbours at different heights: their overlapping ends never share a plane
# outer wall behind the stands + banners on poles
for k in range(N):
    a = k * 360 / N + 4.5
    if a < 13.5 or a > 346.5 or 158 < a < 202:
        continue
    ring_seg(AX, AZ, 47.0, a, 2 * 47 * math.sin(math.pi / N) + 0.15, 17.0, 1.4, 0.0, (128, 112, 104), name='ArenaOuter')
    ring_seg(AX, AZ, 46.2, a, 2 * 46.2 * math.sin(math.pi / N) + 0.12, 0.8, 0.2, 15.0, (206, 80, 50), 'Fabric', name='ArenaOuterBand')
for a in (60, 120, 240, 300):                                                 # wide Destruction banners on poles (not over the beast gate)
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
    add('Rock', (3.0, 2.6, 2.8), (AX + x, 1.45, AZ + z), (140, 134, 128), 'Slate', rot=(0, k * 37, 0), name='TrainingBlock', seed=21 + k)   # rough stone to smash
for k, a in enumerate((60, 120, 240, 300)):                                    # broken pillars, smashed in training
    ar = math.radians(a)
    x, z = AX + math.sin(ar) * 24.5, AZ + math.cos(ar) * 24.5
    h = (6.5, 4.0, 5.2, 3.2)[k]
    vcyl(x, 0.2, z, h, 2.6, (150, 136, 126), 'Cobblestone', name='BrokenPillar')
    vcyl(x, 0.2 + h, z, 0.3, 2.2, (110, 96, 88), 'Cobblestone', name='BrokenPillarTop')
    add('Block', (0.8, 0.18, 0.06), (x, h - 0.6, z - 1.32), (255, 120, 50), 'Neon', rot=(0, 0, 50), name='PillarCrack')
    add('Cylinder', (2.4, 2.4, 2.4), (x + 2.6, 1.4, z + 1.0), (150, 136, 126), 'Cobblestone', rot=(0, a + 30, 8), name='FallenDrum')
for k in range(8):                                                             # glowing cracks radiating out from the burnt mark
    a0 = math.radians(k * 45 + 10)
    r0, pts = 13.5, []
    for j in range(6):
        r = r0 + j * 2.4
        da = math.radians(((k * 7 + j * 13) % 9 - 4) * 1.2)
        pts.append((AX + math.sin(a0 + da) * r, AZ + math.cos(a0 + da) * r))
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        add('Block', (0.3 - 0.03 * pts.index((x0, z0)), 0.04, L + 0.1), ((x0 + x1) / 2, 0.215, (z0 + z1) / 2), (255, 120, 50), 'Neon',
            rot=(0, math.degrees(math.atan2(x1 - x0, z1 - z0)), 0), name='SandCrack')
for s_ in (-1, 1):                                                             # two giant stone fists flanking the gate, cracked and glowing
    a = math.radians(s_ * 14)
    x, z = AX + math.sin(a) * 25.0, AZ + math.cos(a) * 25.0
    vcyl(x, 0.2, z, 1.6, 5.0, (110, 96, 88), 'Cobblestone', name='FistPlinth')
    add('Block', (2.6, 6.4, 2.6), (x, 5.0, z), (150, 136, 126), 'Slate', name='FistForearm')
    add('Block', (2.9, 0.6, 2.9), (x, 4.0, z), (60, 54, 52), 'Metal', name='FistBracer')
    add('Block', (3.8, 3.2, 3.4), (x, 9.8, z), (150, 136, 126), 'Slate', name='Fist')
    for j in range(4):
        add('Block', (0.86, 0.9, 0.5), (x - 1.35 + j * 0.9, 10.9, z - 1.9), (140, 126, 116), 'Slate', name='Knuckle')
    add('Block', (1.0, 1.6, 0.5), (x + s_ * 2.0, 9.6, z - 1.3), (140, 126, 116), 'Slate', rot=(0, s_ * 20, 0), name='Thumb')
    add('Block', (0.08, 2.4, 0.08), (x - 0.5, 9.8, z - 1.73), (255, 120, 50), 'Neon', rot=(0, 0, 25), name='FistCrack')
    add('Block', (0.08, 3.0, 0.08), (x + 0.4, 5.6, z - 1.32), (255, 120, 50), 'Neon', rot=(0, 0, -15), name='FistCrack')
for a in (95, 265):                                                            # war-hammer racks against the wall
    ar = math.radians(a)
    x, z = AX + math.sin(ar) * 29.6, AZ + math.cos(ar) * 29.6
    add('Block', (5.0, 0.5, 1.0), (x, 4.2, z), WOOD_D, 'Wood', rot=(0, a, 0), name='HammerRack')
    add('Block', (5.0, 0.5, 1.0), (x, 0.45, z), WOOD_D, 'Wood', rot=(0, a, 0), name='HammerRackFoot')
    for j in (-1.6, 0, 1.6):
        hx, hz = x + math.cos(ar) * j, z - math.sin(ar) * j
        vcyl(hx, 0.7, hz, 4.6, 0.3, (120, 84, 54), 'Wood', name='HammerHandle')
        add('Block', (1.6, 0.9, 0.9), (hx, 5.7, hz), (70, 66, 70), 'Metal', rot=(0, a, 0), name='HammerHead')
        add('Block', (1.62, 0.2, 0.92), (hx, 5.7, hz), (255, 104, 60), 'Metal', rot=(0, a, 0), name='HammerBand')
for a in (70, 150, 210, 290):                                                  # chains hanging down the inner wall from the top
    ar = math.radians(a)
    x, z = AX + math.sin(ar) * 30.1, AZ + math.cos(ar) * 30.1
    for j in range(9):
        add('Block', (0.18, 0.7, 0.4 if j % 2 else 0.12), (x, 7.0 - j * 0.62, z), (60, 58, 60), 'Metal', rot=(0, a + (90 if j % 2 else 0), 0), name='ChainLink')
for k, a in enumerate((70, 130, 230, 310)):                                    # rubble heaps by the broken pillars
    ar = math.radians(a)
    for j in range(5):
        add('Block', (1.0 + j * 0.2, 0.6 + (j % 2) * 0.3, 1.1), (AX + math.sin(ar) * (26.4 - j * 0.5) + (j % 3 - 1) * 0.8, 0.5, AZ + math.cos(ar) * (26.4 - j * 0.5) + (j % 2) * 0.6),
            (140, 126, 116), 'Cobblestone', rot=(j * 11, j * 37, j * 7), name='Rubble')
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
add('Block', (5.4, 5.0, 0.4), (RX, 13.5, RZ - 8.0), WOOD, 'WoodPlanks', name='ArchSign')                        # a sign board standing on the beam
wall_mark(RX, 13.5, RZ - 8.25, 4.4, 'hunt', glow=0.8, name='ArchMark')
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
# ---- the enchanted ceiling: deep night blue with stars (the hall is magical), between the old beams
add('Block', (W0 - 0.2, 0.1, D0 - 0.2), (X0, H0 + 0.15, 0), (16, 20, 46), 'Neon', name='HallSkyCeiling')
for k in range(160):
    add('Ball', (0.22, 0.1, 0.22) if k % 9 else (0.42, 0.14, 0.42), (X0 + R.uniform(-21, 21), H0 + 0.08, R.uniform(-39, 39)),
        R.choice([(255, 255, 255), (210, 225, 255), (255, 236, 200)]), 'Neon', name='HallCeilingStar')
# a glowing rune band round the walls (gold light set into the stone)
for s in (-1, 1):
    add('Block', (0.1, 0.5, D0 - 1), (X0 + s * (W0 / 2 - 0.05), 4.6, 0), (120, 90, 30), 'Metal', name='RuneBand')
    for k in range(34):
        z = -38.5 + k * 2.3
        add('Block', (0.06, 0.28, 0.5 if k % 3 else 0.2), (X0 + s * (W0 / 2 - 0.11), 4.6, z), (255, 214, 120), 'Neon', name='RuneGlyph')
# light shafts falling from the stained glass across the floor (soft, see-through)
for s in (-1, 1):
    for k in range(5):
        z = -30 + k * 13
        add('Block', (16, 4.6, 0.2), (X0 + s * (W0 / 2 - 7.6), 9.0, z), PCOL[PATHS6[(k + (0 if s < 0 else 3)) % 6]], 'Neon',
            rot=(0, 90, -s * 38), name='LightShaft', transp=0.93)
AMBIENT.append({'center': [X0, 0.4, 0], 'radius': 18, 'height': 22, 'n': 90, 'color': [255, 226, 160], 'size': 0.22, 'speed': 0.25, 'seed': 21})

# ---- Path banners, three per side, between the windows - and under each one, that Path's own table
for s in (-1, 1):
    for k in range(3):
        pth = PATHS6[k + (0 if s < 0 else 3)]
        banner(X0 + s * (W0 / 2 - 0.7), 19.0, -23.5 + k * 13, 5.6, 7.6, pth, yaw=90 * s, name='HallBanner')      # faces INTO the hall


def path_piece(pth, x, y, z, s):
    """the object that stands for each Path, in the middle of its table (y = the table top). s: -1 left side, 1 right side"""
    c = PCOL[pth]
    if pth == 'destruction':      # a cracked stone orb on an iron tripod, orange light leaking out of the cracks
        for a in (0, 120, 240):
            add('Block', (0.12, 1.0, 0.12), (x + math.sin(math.radians(a)) * 0.45, y + 0.5, z + math.cos(math.radians(a)) * 0.45), (54, 50, 52), 'Metal', rot=(math.cos(math.radians(a)) * 18, 0, -math.sin(math.radians(a)) * 18), name='TripodLeg')
        add('Ball', (1.5, 1.5, 1.5), (x, y + 1.6, z), (110, 100, 96), 'Slate', name='CrackedOrb')
        for k in range(5):
            a = math.radians(k * 72)
            add('Block', (0.06, 0.9, 0.08), (x + math.sin(a) * 0.74, y + 1.6, z + math.cos(a) * 0.74), (255, 120, 50), 'Neon', rot=(0, k * 72, 18 - k * 9), name='OrbCrack')
    elif pth == 'hunt':           # a magic bow laid on a stand + a quiver of light arrows
        for dz in (-1.2, 1.2):
            add('Block', (0.4, 1.0, 0.3), (x, y + 0.5, z + dz), WOOD_D, 'Wood', name='BowStandPost')
        add('Block', (0.3, 0.16, 3.4), (x, y + 1.08, z), (70, 76, 88), 'Metal', name='BowLimb')
        add('Block', (0.36, 0.08, 3.0), (x, y + 1.2, z), (40, 214, 196), 'Neon', name='BowGlow')
        add('Block', (0.06, 0.06, 3.3), (x - s * 0.5, y + 1.12, z), (235, 255, 252), 'Neon', name='BowString')
        vcyl(x + s * 1.2, y, z + 1.0, 1.4, 0.7, (110, 70, 40), 'Fabric', name='HuntQuiver')
        for j in range(3):
            add('Block', (0.1, 0.6, 0.1), (x + s * 1.2 + (j - 1) * 0.16, y + 1.7, z + 1.0), (40, 214, 196), 'Neon', name='QuiverArrow')
    elif pth == 'erudition':      # a lectern with a big open glowing book and a quill
        add('Block', (0.5, 1.2, 0.5), (x, y + 0.6, z), WOOD_D, 'Wood', name='LecternPost')
        add('Block', (1.6, 0.14, 2.2), (x, y + 1.3, z), WOOD, 'Wood', rot=(0, 0, -s * 18), name='LecternBoard')
        for d in (-0.5, 0.5):
            add('Block', (1.3, 0.08, 1.0), (x, y + 1.42, z + d), (232, 240, 255), 'Neon', rot=(0, 0, -s * 18), name='LecternPage')
        add('Block', (0.04, 0.9, 0.12), (x + s * 0.3, y + 1.9, z + 0.9), (250, 250, 255), rot=(20, 0, 0), name='Quill')
    elif pth == 'preservation':   # a golden round shield standing on its stand, the mark on its face
        add('Block', (0.8, 0.3, 1.6), (x, y + 0.15, z), WOOD_D, 'Wood', name='ShieldStand')
        add('Cylinder', (0.2, 2.6, 2.6), (x, y + 1.6, z), (230, 180, 64), 'Metal', name='HallShield')
        add('Cylinder', (0.24, 2.1, 2.1), (x, y + 1.6, z), (60, 80, 140), name='HallShieldFace')
        add('Block', (0.06, 1.7, 1.7), (x - s * 0.15, y + 1.6, z), (230, 180, 64), rot=(0, 90 * s, 0), name='HallShieldMark', transp=1,
            text={'text': '', 'image': '/shared/marks/mark_preservation.png', 'bg': None, 'glow': 0.7})
    elif pth == 'abundance':      # a small tree in a pot, a few pink blossoms
        vcyl(x, y, z, 0.9, 1.2, (190, 100, 60), 'Concrete', name='TreePot')
        vcyl(x, y + 0.9, z, 1.3, 0.22, (110, 76, 48), 'Wood', name='TinyTrunk')
        for dx, dy, dz, r in ((0, 2.5, 0, 1.4), (0.5, 2.2, 0.3, 0.9), (-0.5, 2.3, -0.2, 0.9)):
            add('Ball', (r, r * 0.85, r), (x + dx, y + dy, z + dz), (90, 180, 80), 'Grass', name='TinyLeaves')
        for k in range(5):
            a = k * 1.3
            add('Ball', (0.2, 0.2, 0.2), (x + math.cos(a) * 0.55, y + 2.6 + (k % 2) * 0.3, z + math.sin(a) * 0.55), (250, 150, 190), name='Blossom')
    elif pth == 'harmony':        # a golden lyre with strings of light
        add('Block', (0.8, 0.3, 1.4), (x, y + 0.15, z), WOOD_D, 'Wood', name='LyreBase')
        for d in (-1, 1):
            add('Block', (0.18, 1.8, 0.18), (x, y + 1.2, z + d * 0.55), (230, 180, 64), 'Metal', rot=(d * 12, 0, 0), name='LyreArm')
        add('Block', (0.2, 0.18, 1.5), (x, y + 2.1, z), (230, 180, 64), 'Metal', name='LyreBar')
        for j in range(5):
            add('Block', (0.03, 1.7, 0.03), (x, y + 1.2, z - 0.4 + j * 0.2), (255, 220, 240), 'Neon', name='LyreString')


for s in (-1, 1):
    for k in range(3):
        pth = PATHS6[k + (0 if s < 0 else 3)]
        c = PCOL[pth]
        z = -23.5 + k * 13
        x = X0 + s * 12.0
        TOP = 3.25                                                             # table top surface
        add('Block', (5.0, 0.4, 10.0), (x, TOP - 0.2, z), (92, 58, 36), 'WoodPlanks', name='PathTable')        # polished top
        add('Block', (5.2, 0.12, 10.2), (x, TOP - 0.46, z), GOLD, 'Metal', name='PathTableTrim')                  # gold edge
        add('Block', (4.4, 0.7, 9.4), (x, TOP - 0.85, z), (70, 44, 28), 'Wood', name='PathTableApron')
        for dx in (-1.9, 1.9):
            for dz in (-4.3, 4.3):
                vcyl(x + dx, 0.2, z + dz, TOP - 1.2, 0.5, (70, 44, 28), 'Wood', name='PathTableLeg')
                add('Ball', (0.7, 0.5, 0.7), (x + dx, 1.4, z + dz), (70, 44, 28), 'Wood', name='PathTableLegTurn')
        add('Block', (1.8, 0.05, 10.4), (x, TOP + 0.025, z), c, 'Fabric', name='PathRunner')                     # the Path's runner
        for d in (-1, 1):
            add('Block', (0.1, 0.06, 10.4), (x + d * 0.85, TOP + 0.03, z), GOLD, 'Fabric', name='PathRunnerEdge')
            add('Block', (1.8, 1.0, 0.05), (x, TOP - 0.5, z + d * 5.2), c, 'Fabric', name='PathRunnerDrop')
        path_piece(pth, x, TOP + 0.05, z, s)
        for dz in (-3.6, 3.6):                                                 # candelabras
            vcyl(x, TOP, z + dz, 1.3, 0.2, GOLD, 'Metal', name='CandelabraStem')
            add('Block', (0.12, 0.12, 1.2), (x, TOP + 1.3, z + dz), GOLD, 'Metal', name='CandelabraArm')
            for e in (-0.5, 0, 0.5):
                candle(x, TOP + 1.28, z + dz + e, h=0.62, d=0.16, lit=False, name='HallCandle')
        for k2 in range(2):                                                    # plates
            for dz in (-2.0, 2.0):
                add('Cylinder', (0.08, 0.9, 0.9), (x - s * 1.6, TOP + 0.04, z + dz + k2 * 0.0), (240, 240, 236), rot=(0, 0, 90), name='Plate')
        for dz in (-3.0, 0.0, 3.0):                                            # chairs ONLY behind the table (wall side), facing the aisle
            cx = x + s * 3.7
            add('Block', (1.8, 0.3, 1.8), (cx, 1.95, z + dz), (70, 44, 28), 'Wood', name='HallChairSeat')
            add('Block', (1.7, 0.16, 1.7), (cx, 2.18, z + dz), c, 'Fabric', name='HallChairCushion')
            add('Block', (0.3, 4.0, 1.8), (cx + s * 0.75, 4.1, z + dz), (70, 44, 28), 'Wood', name='HallChairBack')
            add('Block', (0.06, 2.6, 1.2), (cx + s * 0.58, 4.3, z + dz), c, 'Fabric', name='HallChairPanel')
            for ex in (-0.7, 0.7):
                for ez in (-0.7, 0.7):
                    add('Block', (0.24, 1.8, 0.24), (cx + ex, 1.0, z + dz + ez), (70, 44, 28), 'Wood', name='HallChairLeg')

# ---- stage, the sorting dais (the pedestal) and the teachers' table
add('Block', (W0, 2.4, 16), (X0, 1.4, 32), (110, 84, 64), 'WoodPlanks', name='Stage')
for k in range(3):
    add('Block', (12, 0.8, 1.2), (X0, 0.6 + k * 0.8, 22.9 + k * 1.2 - 1.2), (120, 92, 70), 'WoodPlanks', name='StageStep')
add('Block', (12, 0.15, 6), (X0, 2.68, 26), (130, 30, 50), 'Fabric', name='StageRunner')
PY = 2.6
for k, (d, h) in enumerate(((8.4, 0.5), (6.8, 0.5), (5.4, 0.5))):            # a three-tier marble dais with gold rims
    vcyl(X0, PY + k * 0.5, 30, h, d, (238, 234, 226), 'Marble', name='DaisTier')
    vcyl(X0, PY + k * 0.5 + h - 0.08, 30, 0.1, d + 0.1, GOLD, 'Metal', name='DaisRim')
for k, pth in enumerate(PATHS6):                                               # the six marks round the lowest tier, facing out
    a = math.radians(k * 60 + 30)
    add('Block', (1.0, 1.0, 0.06), (X0 + math.sin(a) * 4.27, PY + 0.25 + 0.0, 30 + math.cos(a) * 4.27), PCOL[pth], rot=(0, k * 60 + 30 + 180, 0),
        name='DaisMark', transp=1, text={'text': '', 'image': f'/shared/marks/mark_{pth}.png', 'bg': None, 'glow': 0.8})
CY0 = PY + 1.5
vcyl(X0, CY0, 30, 3.2, 2.2, (244, 240, 232), 'Marble', name='DaisColumn')
for k in range(10):                                                            # fluting on the column
    a = math.radians(k * 36)
    add('Block', (0.18, 3.0, 0.1), (X0 + math.sin(a) * 1.1, CY0 + 1.6, 30 + math.cos(a) * 1.1), (214, 208, 196), 'Marble', rot=(0, k * 36, 0), name='Flute')
vcyl(X0, CY0 + 3.2, 30, 0.5, 3.0, GOLD, 'Metal', name='DaisCapital')
CRADLE = CY0 + 3.7                                                             # the crystal ('sort_crystal' prop) stands here: (X0, CRADLE, 30)
for k in range(4):                                                             # gold prongs cupping the crystal's lower point
    a = math.radians(k * 90 + 45)
    add('Block', (0.18, 1.3, 0.18), (X0 + math.sin(a) * 0.62, CRADLE + 0.5, 30 + math.cos(a) * 0.62), GOLD, 'Metal',
        rot=(math.cos(a) * 28, 0, -math.sin(a) * 28), name='CradleProng')
for k in range(36):                                                            # a glowing rune ring on the stage round the dais
    a = math.radians(k * 10)
    add('Block', (0.6, 0.04, 0.2 if k % 2 else 0.5), (X0 + math.sin(a) * 5.4, 2.62, 30 + math.cos(a) * 5.4), (255, 220, 140), 'Neon', rot=(0, k * 10, 0), name='DaisRune')
add('Block', (20, 0.5, 4), (X0, 5.2, 36), WOOD_D, 'WoodPlanks', name='TeachersTable')
add('Block', (20, 2.2, 0.4), (X0, 3.9, 34.2), (70, 40, 90), 'Fabric', name='TeachersTableCloth')
add('Block', (20.2, 0.3, 0.45), (X0, 4.9, 34.15), GOLD, 'Fabric', name='TeachersClothTrim')
for k in range(5):
    x = X0 - 8 + k * 4
    tall = k == 2
    add('Block', (2.2, 7 if tall else 4.4, 0.5), (x, 2.6 + (3.5 if tall else 2.2) + 1.4, 38.6), (60, 30, 50) if tall else WOOD_D, 'Wood', name='HighChair')
    add('Block', (2.2, 0.5, 2.0), (x, 4.4, 37.6), (92, 34, 64) if tall else WOOD, 'Fabric' if tall else 'Wood', name='HighChairSeat')
    for ex in (-0.9, 0.9):
        for ez in (-0.8, 0.8):
            add('Block', (0.24, 1.6, 0.24), (x + ex, 3.4, 37.6 + ez), WOOD_D, 'Wood', name='HighChairLeg')

# ---- the great emblem behind the stage: a gold ring, the six marks round it, spokes to a glowing heart
add('Block', (19, 15, 0.3), (X0, 17, D0 / 2 - 0.2), (30, 26, 64), 'Fabric', name='HallTapestry')
for d in (-1, 1):
    add('Block', (19.2, 0.4, 0.34), (X0, 17 + d * 7.4, D0 / 2 - 0.22), GOLD, 'Fabric', name='TapestryBorder')
    add('Block', (0.4, 15, 0.34), (X0 + d * 9.4, 17, D0 / 2 - 0.22), GOLD, 'Fabric', name='TapestryBorder')
ZE = D0 / 2 - 0.45
for r in (5.9, 6.4):
    hoop(X0, 17, ZE, r, GOLD, yaw=180, n=48, t=0.22, mat='Metal', name='EmblemRing')
for k, pth in enumerate(PATHS6):
    a = math.radians(k * 60)
    mx, my = X0 + math.sin(a) * 6.15, 17 + math.cos(a) * 6.15
    add('Cylinder', (0.12, 3.4, 3.4), (mx, my, ZE - 0.02), (20, 18, 40), rot=(0, 90, 0), name='EmblemDisc')
    hoop(mx, my, ZE - 0.1, 1.72, GOLD, yaw=180, n=24, t=0.14, mat='Metal', name='EmblemDiscRim')
    add('Block', (3.0, 3.0, 0.06), (mx, my, ZE - 0.12), PCOL[pth], rot=(0, 0, 0), name='EmblemMark', transp=1,
        text={'text': '', 'image': f'/shared/marks/mark_{pth}.png', 'bg': None, 'glow': 1.0})
    L = 6.15 - 1.75 - 1.2
    add('Block', (0.16, L, 0.1), (X0 + math.sin(a) * (1.2 + L / 2), 17 + math.cos(a) * (1.2 + L / 2), ZE), GOLD, 'Metal', rot=(0, 0, -k * 60), name='EmblemSpoke')
add('Cylinder', (0.16, 2.4, 2.4), (X0, 17, ZE), GOLD, 'Metal', rot=(0, 90, 0), name='EmblemHeart')
add('Block', (1.0, 1.0, 1.0), (X0, 17, ZE - 0.35), (255, 250, 236), 'Neon', rot=(0, 0, 45), name='EmblemGem')

# ---- chandeliers (on chains from the beams), wall torches, the doors and the carpet
for z in (-22, 0, 22):
    add('Block', (0.15, 6, 0.15), (X0, H0 - 3, z), (40, 36, 34), 'Metal', name='ChandelierChain')
    add('Cylinder', (0.4, 7, 7), (X0, H0 - 6.2, z), (70, 56, 40), 'Metal', rot=(0, 0, 90), name='ChandelierRing',
        light={'color': [255, 210, 150], 'i': 40, 'r': 46})
    for k in range(10):
        a = math.radians(k * 36)
        vcyl(X0 + math.sin(a) * 3.3, H0 - 6.0, z + math.cos(a) * 3.3, 0.6, 0.24, (250, 246, 230), name='ChandelierCandle')
        add('Ball', (0.3, 0.55, 0.3), (X0 + math.sin(a) * 3.3, H0 - 5.1, z + math.cos(a) * 3.3), (255, 200, 90), 'Neon', name='ChandelierFlame')
for s in (-1, 1):
    for z in (-34, -10, 14):
        torch(X0 + s * (W0 / 2 - 0.9), 9.5, z + 6.5, name='HallTorch', r=16, i=10)
add('Block', (12, 16, 0.6), (X0, 8.2, -D0 / 2 + 0.2), STONE_L, 'Cobblestone', name='HallDoorFrame')
for s in (-1, 1):
    add('Block', (4.8, 14.6, 0.4), (X0 + s * 2.45, 7.5, -D0 / 2 + 0.6), (92, 56, 32), 'WoodPlanks', name='HallDoor')
    for y in (3, 8, 12.5):
        add('Block', (4.6, 0.3, 0.16), (X0 + s * 2.45, y, -D0 / 2 + 0.85), (60, 56, 52), 'Metal', name='HallDoorBand')
add('Block', (6, 0.1, 62), (X0, 0.25, -8), (150, 30, 44), 'Fabric', name='HallCarpet')
for s in (-1, 1):
    add('Block', (0.3, 0.12, 62), (X0 + s * 3.1, 0.26, -8), GOLD, 'Fabric', name='HallCarpetEdge')

# ================================================================ TRAINING HALL (interior, X1): where Ren sweeps
X1, W1, D1, H1 = 560.0, 40.0, 32.0, 18.0
for i in range(10):                                                            # plank floor in two tones
    add('Block', (4.1, 0.4, D1 + 1), (X1 - 18.45 + i * 4.1, 0.0, 0), (176, 128, 84) if i % 2 else (160, 114, 74), 'WoodPlanks', name='TrainFloor')
add('Block', (W1 + 1, 0.4, D1 + 1), (X1, H1 + 0.4, 0), (90, 62, 40), 'WoodPlanks', name='TrainCeiling')
add('Block', (W1, H1, 0.8), (X1, 0.2 + H1 / 2, D1 / 2 + 0.4), STONE_D, 'Cobblestone', name='TrainWallB')
add('Block', (W1, H1, 0.8), (X1, 0.2 + H1 / 2, -D1 / 2 - 0.4), STONE_D, 'Cobblestone', name='TrainWallF')
for s in (-1, 1):
    add('Block', (0.8, H1, D1), (X1 + s * (W1 / 2 + 0.4), 0.2 + H1 / 2, 0), STONE_D, 'Cobblestone', name='TrainWallSide')
add('Block', (W1, 3.6, 0.2), (X1, 2.0, D1 / 2 - 0.1), (120, 84, 54), 'WoodPlanks', name='TrainWainscot')   # wood panelling all round
add('Block', (W1, 3.6, 0.2), (X1, 2.0, -D1 / 2 + 0.1), (120, 84, 54), 'WoodPlanks', name='TrainWainscot')
for s in (-1, 1):
    add('Block', (0.2, 3.6, D1 - 0.6), (X1 + s * (W1 / 2 - 0.1), 2.0, 0), (120, 84, 54), 'WoodPlanks', name='TrainWainscot')   # stops short of the corners
    add('Block', (0.26, 0.24, D1 - 0.6), (X1 + s * (W1 / 2 - 0.13), 3.9, 0), WOOD_D, 'Wood', name='TrainWainscotCap')
for d in (-1, 1):
    add('Block', (W1, 0.24, 0.26), (X1, 3.9, d * (D1 / 2 - 0.13)), WOOD_D, 'Wood', name='TrainWainscotCap')
for k in range(5):                                                             # roof beams + wooden posts under them, on stone footings
    z = -12 + k * 6
    add('Block', (W1, 1.0, 1.0), (X1, H1 - 0.5, z), WOOD_D, 'Wood', name='TrainBeam')
for x in (X1 - 13, X1 + 13):
    for z in (-12, 12):
        add('Block', (1.6, 1.2, 1.6), (x, 0.8, z), STONE_L, 'Cobblestone', name='PostFooting')
        add('Block', (1.0, H1 - 2.4, 1.0), (x, 1.4 + (H1 - 2.4) / 2, z), WOOD_D, 'Wood', name='TrainPost')
        torch(x, 8.0, z - 0.7 if z < 0 else z + 0.7, name='TrainTorch', r=14, i=8)
for k in range(4):                                                             # arched leaded windows on the back wall
    arch_window(X1 - 15 + k * 10, 9.0, D1 / 2 - 0.2, 4.4, 7.0, (150, 190, 240), yaw=0, name='TrainWin')
# the sparring circle in the middle: a painted ring with the six marks round it
for k in range(48):
    a = math.radians(k * 7.5)
    add('Block', (0.9, 0.04, 0.24), (X1 + math.sin(a) * 7.5, 0.22, 1 + math.cos(a) * 7.5), (236, 226, 200), rot=(0, k * 7.5, 0), name='SparRing')
for k, pth in enumerate(PATHS6):
    a = math.radians(k * 60)
    floor_mark(X1 + math.sin(a) * 9.2, 0.2, 1 + math.cos(a) * 9.2, 2.2, pth, glow=0.5, name='SparMark')
# weapon racks: training staves with crystal tips in Path colours, wooden swords
for s in (-1, 1):
    add('Block', (0.6, 6.4, 9), (X1 + s * (W1 / 2 - 0.5), 3.4, -3), WOOD_D, 'Wood', name='TrainRack')
    add('Block', (1.4, 0.3, 9), (X1 + s * (W1 / 2 - 1.2), 0.5, -3), WOOD_D, 'Wood', name='TrainRackFoot')
    for k in range(5):
        pth = PATHS6[(k + (0 if s < 0 else 3)) % 6]
        z = -6.6 + k * 1.8
        add('Cylinder', (6.0, 0.28, 0.28), (X1 + s * (W1 / 2 - 1.2), 3.6, z), (150, 110, 70), 'Wood', rot=(0, 0, 90 - s * 7), name='TrainStaff')
        add('Block', (0.4, 0.4, 0.4), (X1 + s * (W1 / 2 - 1.2) - s * 0.36, 6.85, z), PCOL[pth], 'Neon', rot=(35.26, 45, 0), name='StaffCrystal')
    banner(X1 + s * (W1 / 2 - 0.5), 11.5, 7, 5.0, 6.5, 'destruction' if s < 0 else 'preservation', yaw=90 * s, name='TrainBanner')
# a shield wall on the front wall
for k in range(6):
    x = X1 - 12.5 + k * 5
    add('Cylinder', (0.25, 2.6, 2.6), (x, 7.5, -D1 / 2 + 0.33), PCOL[PATHS6[k]], rot=(0, 90, 0), name='WallShield')
    add('Cylinder', (0.3, 1.0, 1.0), (x, 7.5, -D1 / 2 + 0.4), (200, 200, 210), 'Metal', rot=(0, 90, 0), name='WallShieldBoss')
# straw dummies on bases at the back, each with a target on its chest and a coloured sash
for k in range(4):
    x = X1 - 12 + k * 8
    vcyl(x, 0.2, 11, 0.5, 2.4, WOOD_D, 'Wood', name='DummyBase')
    vcyl(x, 0.7, 11, 5.9, 0.5, WOOD_D, 'Wood', name='DummyPost')
    add('Cylinder', (3.6, 0.3, 0.3), (x, 4.8, 11), WOOD_D, 'Wood', name='DummyArms')
    add('Cylinder', (2.4, 1.6, 1.6), (x, 4.0, 11), (214, 186, 110), 'Fabric', rot=(0, 0, 90), name='DummyBody')
    add('Ball', (1.4, 1.4, 1.4), (x, 6.0, 11), (214, 186, 110), 'Fabric', name='DummyHead')
    add('Block', (1.62, 0.2, 1.62), (x, 4.2, 11), PCOL[PATHS6[k]], 'Fabric', rot=(0, 45, 0), name='DummySash')
    for d, c in ((1.1, (250, 250, 244)), (0.7, (200, 40, 40)), (0.3, (250, 250, 244))):
        add('Cylinder', (0.06 + (1.1 - d) * 0.05, d, d), (x, 4.0, 11 - 0.8 - (1.1 - d) * 0.03), c, rot=(0, 90, 0), name='DummyTarget')
# two punching bags hanging on chains from a beam
for x in (X1 + 13.5, X1 + 16.5):
    add('Block', (0.14, 4.2, 0.14), (x, H1 - 3.1, -12), (60, 58, 60), 'Metal', name='BagChain')
    add('Cylinder', (4.2, 1.8, 1.8), (x, H1 - 7.3, -12), (130, 40, 36), 'Fabric', rot=(0, 0, 90), name='PunchBag')
# benches along the front wall + a chalkboard
for x in (X1 - 8, X1 + 4):
    add('Block', (8, 0.4, 1.6), (X1 + (x - X1), 1.9, -D1 / 2 + 1.4), WOOD, 'WoodPlanks', name='TrainBench')
    for dx in (-3.4, 3.4):
        add('Block', (0.4, 1.7, 1.4), (x + dx, 0.95, -D1 / 2 + 1.4), WOOD_D, 'Wood', name='TrainBenchLeg')
add('Block', (8, 4.6, 0.3), (X1 - 2, 9.6, -D1 / 2 + 0.36), (40, 56, 46), name='Chalkboard', text={'text': 'TRAINING\nTODAY: SHIELDS', 'color': [236, 236, 226], 'bg': [40, 56, 46]})
add('Block', (8.4, 5.0, 0.2), (X1 - 2, 9.6, -D1 / 2 + 0.25), (110, 76, 48), 'Wood', name='ChalkboardFrame')
# Ren's corner: a bucket and spare brooms leaning on the wall
vcyl(X1 + 16.5, 0.2, -12.5, 1.4, 1.2, (110, 110, 118), 'Metal', name='Bucket')
for k in range(3):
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
    candle(X2 + math.sin(a + 0.6) * 3.4, 3.7, math.cos(a + 0.6) * 3.4, h=0.8 - (k % 2) * 0.25, d=0.26, name='StudyCandle')   # standing on the table top (3.7)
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
add('Cylinder', (4.2, 0.7, 0.7), (X2 + 5.6, 5.0, RR2 - 4.2), (180, 150, 80), 'Metal', rot=(0, 60, 35), name='Telescope')   # by the window
for dx in (-0.6, 0.6):
    add('Block', (0.2, 5.0, 0.2), (X2 + 5.6 + dx * 1.4, 2.65, RR2 - 4.2), (60, 50, 40), 'Wood', rot=(0, 0, dx * 16), name='TelescopeLeg')   # legs reach up to the tube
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
# the gatehouse (outer face of the west wall is x = PX - 27.5): two round towers with gold domes, an arched stone frame,
# heavy double doors with gold bands and studs, a gold shield plaque standing on the lintel, lanterns
GX0 = PX - 27.5
for s_ in (-1, 1):
    vcyl(GX0 - 1.0, 0.2, PZ + s_ * 7.2, 17, 5.0, SAND, 'Cobblestone', name='GateTower')
    add('Ball', (5.2, 4.0, 5.2), (GX0 - 1.0, 17.2, PZ + s_ * 7.2), GOLDP, 'Metal', name='GateTowerDome')
    vcyl(GX0 - 1.0, 19.0, PZ + s_ * 7.2, 2.0, 0.3, GOLD, 'Metal', name='GateTowerSpire')
    add('Block', (1.2, 11.6, 1.6), (GX0 - 0.6, 6.0, PZ + s_ * 4.6), (236, 222, 186), 'Cobblestone', name='GateJamb')
    torch(GX0 - 1.3, 7.5, PZ + s_ * 5.9, name='GateLantern', r=12, i=8)
add('Block', (1.2, 2.4, 10.8), (GX0 - 0.6, 12.6, PZ), (236, 222, 186), 'Cobblestone', name='GateLintel')
add('Cylinder', (0.8, 8.4, 8.4), (GX0 - 0.4, 8.8, PZ), (236, 222, 186), 'Cobblestone', name='GateArch')
for s_ in (-1, 1):
    add('Block', (0.4, 8.6, 3.8), (GX0 - 0.9, 4.5, PZ + s_ * 1.92), (88, 60, 36), 'WoodPlanks', name='GateDoor')
    for y in (1.6, 4.5, 7.4):
        add('Block', (0.12, 0.4, 3.7), (GX0 - 1.14, y, PZ + s_ * 1.92), GOLDP, 'Metal', name='GateBand')
        for k in range(4):
            add('Ball', (0.2, 0.2, 0.2), (GX0 - 1.22, y, PZ + s_ * (0.45 + k * 0.95)), (255, 230, 140), 'Metal', name='GateStud')
    vcyl(GX0 - 1.2, 4.2, PZ + s_ * 0.6, 0.1, 0.9, GOLDP, 'Metal', name='GateRing')
add('Cylinder', (0.4, 7.4, 7.4), (GX0 - 0.9, 8.8, PZ), (88, 60, 36), 'WoodPlanks', name='GateDoorTop')
add('Block', (0.6, 5.4, 5.0), (GX0 - 0.6, 16.5, PZ), GOLDP, 'Metal', name='GatePlaque')            # stands on the lintel
wall_mark(GX0 - 0.96, 16.5, PZ, 4.6, 'preservation', yaw=90, glow=0.9, name='BastionShieldMark')   # faces out (-X)
# Preservation's barrier: a huge see-through golden dome over the whole bastion, meridians of light, a glowing ring at its foot
add('Ball', (92, 78, 82), (PX, 0.2, PZ), GOLDP, 'ForceField', name='BarrierDome', transp=0.86, dside=True, noShadow=True)
for k in range(6):
    yw = math.radians(k * 30)
    ehoop(PX, 0.2, PZ, 1 / math.sqrt((math.cos(yw) / 46) ** 2 + (math.sin(yw) / 41) ** 2), 39, (255, 226, 140), yaw=k * 30, n=48, t=0.22, name='BarrierRib', transp=0.5)
for k in range(72):
    a = math.radians(k * 5)
    add('Block', (3.7, 0.12, 0.5), (PX + math.sin(a) * 45.6, 0.26, PZ + math.cos(a) * 40.6), (255, 220, 120), 'Neon', rot=(0, math.degrees(math.atan2(math.sin(a) * 41, math.cos(a) * 46)) + 90, 0), name='BarrierFoot')
wall_mark(PX + 24.3, 7.0, PZ, 9.0, 'preservation', yaw=90, glow=0.9, name='BastionInnerMark')
floor_mark(PX, 0.2, PZ, 16, 'preservation', glow=0.45, name='WardCircleMark')                 # the ward circle in the middle
for k in range(36):
    a = math.radians(k * 10)
    add('Block', (0.9, 0.06, 0.3), (PX + math.sin(a) * 9.5, 0.23, PZ + math.cos(a) * 9.5), (255, 220, 120), 'Neon', rot=(0, k * 10, 0), name='WardRing')
for k in range(4):                                                             # four pylons with floating gold crystals
    a = math.radians(k * 90 + 45)
    x, z = PX + math.sin(a) * 12, PZ + math.cos(a) * 12
    vcyl(x, 0.2, z, 6, 1.6, (240, 232, 210), 'Marble', name='Pylon')
    vcyl(x, 6.2, z, 0.3, 1.3, GOLD, 'Metal', name='PylonCup')
    add('Block', (1.4, 1.4, 1.4), (x, 7.55, z), GOLDP, 'Neon', rot=(35.26, 45, 0), name='PylonCrystal', light={'color': [255, 214, 120], 'i': 8, 'r': 14})   # standing in its cup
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
for cx, cy in ((0, 8.35), (-2.0, 5.55), (2.0, 5.55)):
    hoop(HX + cx, cy, HZ, 3.1, HAR, yaw=0, n=30, t=0.34, name='HarmonyHoop')
vcyl(HX, 1.0, HZ, 1.5, 6.0, (250, 240, 246), 'Marble', name='RingPlinth')                                 # the rings stand on a plinth
vcyl(HX, 2.42, HZ, 0.12, 6.2, HAR, 'Marble', name='RingPlinthTrim')
add('Block', (0.1, 0.1, 0.1), (HX, 6.6, HZ), (255, 200, 230), 'Neon', name='HarmonyLight', transp=1, light={'color': [255, 170, 210], 'i': 16, 'r': 26})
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
# flower garlands swinging between the pillars (beads of pink and white blossoms, hung from pillar to pillar)
for k in range(10):
    a0, a1 = math.radians(k * 36), math.radians((k + 1) * 36)
    x0, z0, x1, z1 = HX + math.sin(a0) * 13, HZ + math.cos(a0) * 13, HX + math.sin(a1) * 13, HZ + math.cos(a1) * 13
    for j in range(13):
        u = j / 12
        add('Ball', (0.5, 0.5, 0.5), (x0 + (x1 - x0) * u, 12.6 - 1.6 * math.sin(math.pi * u), z0 + (z1 - z0) * u),
            (250, 150, 190) if j % 2 else (255, 240, 246), name='Garland')
# paper lanterns hanging on cords under the rim, between the pillars
for k in range(10):
    a = math.radians(k * 36 + 18)
    x, z = HX + math.sin(a) * 12.2, HZ + math.cos(a) * 12.2
    add('Block', (0.05, 1.6, 0.05), (x, 13.6, z), (80, 70, 70), name='LanternCord')
    add('Ball', (1.1, 1.4, 1.1), (x, 12.2, z), (255, 170, 200) if k % 2 else (255, 220, 160), 'Neon', name='PaperLantern', transp=0.15)
# blossom trees round the pavilion, a reflecting pool with lily pads, a stepping-stone path, Harmony banners on poles
for k, a in enumerate((50, 110, 250, 310)):
    ar = math.radians(a)
    x, z = HX + math.sin(ar) * 24, HZ + math.cos(ar) * 24
    vcyl(x, 0.2, z, 6, 1.2, (100, 66, 56), 'Wood', name='BlossomTrunk')
    for dx, dy, dz, r in ((0, 8, 0, 6.5), (1.8, 7, 1.0, 4.2), (-1.6, 7.2, -0.8, 4.0), (0.4, 9.6, -0.2, 3.6)):
        add('Ball', (r, r * 0.8, r), (x + dx, dy, z + dz), (250, 186, 210) if (k + int(dy)) % 2 else (255, 214, 230), 'Grass', name='Blossom')
PX0, PZ0 = HX + 22, HZ - 6
add('Cylinder', (0.5, 10, 10), (PX0, 0.0, PZ0), (230, 220, 228), 'Marble', rot=(0, 0, 90), name='PoolRim')
add('Cylinder', (0.5, 9, 9), (PX0, 0.05, PZ0), (196, 232, 236), 'Water', rot=(0, 0, 90), name='PoolWater', noShadow=True, water={'c': [PX0, PZ0], 'rim': 4.45})
for k in range(5):
    a = k * 1.25
    add('Cylinder', (0.06, 1.2, 1.2), (PX0 + math.cos(a) * 2.6, 0.32, PZ0 + math.sin(a) * 2.6), (90, 170, 90), rot=(0, 0, 90), name='LilyPad')
    if k % 2 == 0:
        add('Ball', (0.4, 0.3, 0.4), (PX0 + math.cos(a) * 2.6, 0.5, PZ0 + math.sin(a) * 2.6), (255, 190, 220), name='LilyFlower')
for k in range(7):
    add('Cylinder', (0.3, 1.8, 1.8), (HX, 0.2, HZ - 17 - k * 2.6), (200, 196, 200), 'Marble', rot=(0, 0, 90), name='SteppingStone')
for s_ in (-1, 1):
    vcyl(HX + s_ * 6, 0.2, HZ - 34, 12, 0.4, GOLD, 'Metal', name='HarmonyPole')
    banner(HX + s_ * 6, 8.0, HZ - 34.3, 4.4, 6.0, 'harmony', name='HarmonyBanner')                      # at the start of the stepping stones
for k in range(3):                                                             # music stands by the instruments
    a = math.radians(-60 + k * 22)
    x, z = HX + math.sin(a) * 7, HZ + math.cos(a) * 7
    vcyl(x, 1.0, z, 2.6, 0.12, (60, 56, 60), 'Metal', name='MusicStand')
    add('Block', (1.2, 0.9, 0.06), (x, 3.9, z), (250, 246, 236), rot=(-20, k * 22 - 60, 0), name='SheetMusic')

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


# a more realistic night sky (user): thousands of faint stars of different sizes and colours, a Milky Way band of dense star
# dust and soft coloured nebula clouds across the ceiling and the back wall, and a faint glow low down near the horizon
def on_sky(u, v, surf):
    """a point on the sky box: surf 0 = ceiling (u, v = x, z), 1 = back wall +Z (u = x, v = y), 2/3 = side walls, 4 = front wall"""
    if surf == 0:
        return (X3 + u, SH - 0.7, v)
    if surf == 1:
        return (X3 + u, v, SW / 2 - 0.7)
    if surf == 4:
        return (X3 + u, v, -SW / 2 + 0.7)
    return (X3 + (SW / 2 - 0.7) * (1 if surf == 2 else -1), v, u)


for k in range(2600):                                                          # faint stars everywhere
    surf = R.choice((0, 0, 1, 1, 2, 3, 4))
    u = R.uniform(-SW / 2 + 1, SW / 2 - 1)
    v = R.uniform(-SW / 2 + 1, SW / 2 - 1) if surf == 0 else R.uniform(6, SH - 1)
    sz = R.uniform(0.12, 0.3)
    add('Ball', (sz, sz, sz), on_sky(u, v, surf), R.choice([(255, 255, 255), (200, 215, 255), (255, 236, 210), (180, 190, 230)]), 'Neon', name='FaintStar')
for k in range(1500):                                                          # the Milky Way: a diagonal band of star dust over the ceiling and back wall
    t = R.random()
    off = R.gauss(0, 9)
    if t < 0.6:
        u, v, surf = -SW / 2 + t / 0.6 * SW, (t / 0.6 - 0.5) * 120 + off, 0
    else:
        u, v, surf = SW / 2 - (t - 0.6) / 0.4 * SW * 0.7 + off * 0.5, SH - (t - 0.6) / 0.4 * 120 + off, 1
    if abs(v) > SW / 2 - 1 and surf == 0:
        continue
    sz = R.uniform(0.1, 0.24)
    add('Ball', (sz, sz, sz), on_sky(u, v, surf), R.choice([(255, 255, 255), (230, 220, 255), (255, 240, 220)]), 'Neon', name='MilkyWayStar')
for k in range(26):                                                            # soft nebula clouds along the band
    t = k / 26
    if t < 0.6:
        pos = on_sky(-SW / 2 + t / 0.6 * SW, (t / 0.6 - 0.5) * 120 + R.gauss(0, 6), 0)
        size = (R.uniform(26, 48), 2, R.uniform(16, 30))
    else:
        pos = on_sky(SW / 2 - (t - 0.6) / 0.4 * SW * 0.7, SH - (t - 0.6) / 0.4 * 120, 1)
        size = (R.uniform(26, 48), R.uniform(16, 30), 2)
    add('Ball', size, pos, R.choice([(90, 60, 150), (50, 70, 150), (130, 70, 140), (60, 90, 160)]), 'Neon', name='Nebula', transp=0.86)
for s_ in range(5):                                                            # a faint glow low over the horizon
    surf = s_
    if surf == 0:
        continue
    for k in range(3):
        y = 4 + k * 6
        if surf in (1, 4):
            pos, size = (X3, y, (SW / 2 - 1.2) * (1 if surf == 1 else -1)), (SW - 2, 6, 0.4)
        else:
            pos, size = (X3 + (SW / 2 - 1.2) * (1 if surf == 2 else -1), y, 0), (0.4, 6, SW - 2)
        add('Block', size, pos, (30, 40, 80), 'Neon', name='HorizonGlow', transp=0.6 + k * 0.12)


def sky_symbol(pth, cx, cy, cz, yaw=0, SC=10.0, motes=40):
    """a Sovereign shown by its Path's symbol (user: the others are just their symbol, enhanced): the symbol built in glowing 3D
    with a hot white core line, a soft glow behind it, a thin halo ring with small spikes, and light motes drifting round it."""
    c = PCOL[pth]
    a = math.radians(yaw)
    fx, fz = -math.sin(a), -math.cos(a)
    rx, rz = math.cos(a), -math.sin(a)
    hot = tuple(min(255, int(v * 0.35 + 170)) for v in c)
    for kind, data, role, w in symbol(pth):
        col = c if role == 'main' else hot
        if kind == 'dot':
            x, y, r_ = data
            add('Ball', (2 * r_ * SC + 0.5,) * 3, (cx - rx * x * SC, cy - y * SC, cz - rz * x * SC), hot, 'Neon', name='SkySymCore')
            continue
        pts = list(data) + ([data[0]] if kind == 'fill' else [])
        pts = pts[::4] + [pts[-1]] if len(pts) > 12 else pts
        thick = max(0.5, SC * 0.1 * w) if kind == 'line' else SC * 0.08
        for (x0, y0_), (x1, y1_) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1_ - y0_) * SC
            if L < 0.05:
                continue
            ang = math.degrees(math.atan2(-(y1_ - y0_), -(x1 - x0)))         # mirrored: drawn as the viewer sees it
            mx, my = -(x0 + x1) / 2 * SC, -(y0_ + y1_) / 2 * SC
            add('Block', (L + thick * 0.8, thick, thick * 0.9), (cx + rx * mx, cy + my, cz + rz * mx), col, 'Neon', rot=(0, yaw, ang), name='SkySym')
            add('Block', (L + thick * 0.8, thick * 0.4, thick * 0.95), (cx + rx * mx + fx * 0.05, cy + my, cz + rz * mx + fz * 0.05), hot, 'Neon', rot=(0, yaw, ang), name='SkySymHot')
        if kind == 'fill':
            gx = -sum(q[0] for q in data) / len(data) * SC; gy = -sum(q[1] for q in data) / len(data) * SC
            add('Ball', (SC * 0.14, SC * 0.14, SC * 0.1), (cx + rx * gx, cy + gy, cz + rz * gx), col, 'Neon', name='SkySymFill')
    add('Ball', (2.6 * SC, 2.6 * SC, SC * 0.5), (cx - fx * 1.5, cy, cz - fz * 1.5), c, 'Neon', name='SkySymGlow', transp=0.88)
    hoop(cx - fx * 0.8, cy, cz - fz * 0.8, SC * 1.15, c, yaw=yaw, n=56, t=SC * 0.05, name='SkySymRing')
    for k in range(12):                                                        # little spikes on the ring
        th = math.radians(k * 30 + 15)
        r_ = SC * 1.15 + SC * 0.12
        add('Block', (SC * 0.24, SC * 0.04, SC * 0.04), (cx + rx * math.cos(th) * r_ - fx * 0.8, cy + math.sin(th) * r_, cz + rz * math.cos(th) * r_ - fz * 0.8),
            c, 'Neon', rot=(0, yaw, math.degrees(th)), name='SkySymSpike')
    AMBIENT.append({'center': [cx, cy - SC * 1.2, cz], 'radius': SC * 1.3, 'height': SC * 2.4, 'n': motes, 'color': list(hot), 'size': SC * 0.06, 'speed': SC * 0.08, 'seed': int(abs(cx * 7 + cy))})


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


def sovereign(pth, cx, cz, yaw, y0=14.0, H=60.0, arms='open'):
    """the DESTRUCTION Sovereign (user's sketch, ref/sovereign_destruction.png): its head is the Path's symbol, a long bell-shaped
    dress full of stars, arms spread wide behind it as if for a hug (it isn't one) with long clawed fingers, glowing particles
    dripping from the hem. Tinted in the Path's colour. Faces the room centre (yaw). y0 = the hem, H = hem to the crown."""
    c = PCOL[pth]
    a = math.radians(yaw)
    fx, fz = -math.sin(a), -math.cos(a)                                        # toward the viewer
    rx, rz = math.cos(a), -math.sin(a)                                         # the figure's right (seen from the front: viewer's left)
    DRESS, GHOST = (10, 12, 30), tuple(int(v * 0.55 + 40) for v in c)
    dress_h = H * 0.68
    # the robe (user: shaped like the Enigmata Sovereign's cloak, edges NOT obvious - style ref ref/robe_style_reference.jpg, drapery
    # only): long faceted folds that gather at the shoulders and spread to the ground, catching light on some facets, full of
    # stars, melting into darkness at the hem (no outline, no rim)
    def euler_xyz(X, Y, Z):                                                    # local axes (world vectors) -> three.js 'XYZ' degrees
        m13, m23, m33, m12, m11 = Z[0], Z[1] * 0 + Y[2] * 0 + 0, 0, 0, 0
        R_ = [[X[0], Y[0], Z[0]], [X[1], Y[1], Z[1]], [X[2], Y[2], Z[2]]]
        ry = math.asin(max(-1, min(1, R_[0][2])))
        if abs(R_[0][2]) < 0.9999:
            rx_ = math.atan2(-R_[1][2], R_[2][2]); rz_ = math.atan2(-R_[0][1], R_[0][0])
        else:
            rx_ = math.atan2(R_[2][1], R_[1][1]); rz_ = 0
        return (math.degrees(rx_), math.degrees(ry), math.degrees(rz_))

    def norm(v):
        l = math.sqrt(sum(q * q for q in v)); return [q / l for q in v]

    def cross(a_, b_):
        return [a_[1] * b_[2] - a_[2] * b_[1], a_[2] * b_[0] - a_[0] * b_[2], a_[0] * b_[1] - a_[1] * b_[0]]

    top = y0 + dress_h
    # a dark core so the folds never show through to the stars behind
    for j in range(16):
        u = j / 16
        vcyl(cx, y0 + u * dress_h, cz, dress_h / 16 + 0.05, 6 + (1 - u) ** 1.4 * 12, DRESS, 'Neon', name='SovRobeCore', transp=0.0 if u > 0.2 else 0.3 + (0.2 - u) * 3)
    NF = 34
    for k in range(NF):                                                        # the folds: long shards from the shoulders to the ground
        ph = 2 * math.pi * (k + R.random() * 0.5) / NF
        rt, rb = 4.0 + R.random() * 1.2, 13.5 + R.random() * 4.5
        ex, ez = 1.0, 0.8                                                      # oval footprint: wider than deep (like a cloak)
        def wpt(r, y, ph_):
            lx, lz = math.cos(ph_) * r * ex, math.sin(ph_) * r * ez
            return [cx + rx * lx + fx * lz, y, cz + rz * lx + fz * lz]
        T = wpt(rt, top - R.random() * 3, ph)
        B = wpt(rb, y0 - 0.5, ph + (R.random() - 0.5) * 0.18)
        Y = norm([T[0] - B[0], T[1] - B[1], T[2] - B[2]])
        out = norm([B[0] - cx, 0, B[2] - cz])
        X = norm(cross(Y, out)); Z = cross(X, Y)
        rot = euler_xyz(X, Y, Z)
        Lt = math.dist(T, B)
        lit = R.random()
        base = (40, 42, 88) if lit < 0.4 else (64, 68, 128) if lit < 0.75 else (112, 120, 190) if lit < 0.93 else (176, 184, 236)   # some facets catch the light
        if R.random() < 0.18:
            base = (150, 70, 44) if pth == 'destruction' else tuple(int(v * 0.62) for v in c)   # folds lit in the Path's colour (embers for Destruction)
        segs = 6
        for g in range(segs):                                                  # top to bottom, fading out toward the hem
            f0, f1 = g / segs, (g + 1) / segs
            P0 = [T[q] + (B[q] - T[q]) * f0 for q in range(3)]
            P1 = [T[q] + (B[q] - T[q]) * f1 for q in range(3)]
            mid = [(P0[q] + P1[q]) / 2 for q in range(3)]
            wd = 2.6 + 3.6 * (f0 + f1) / 2                                     # wider toward the hem
            shade = 1.0 - 0.35 * (f0 + f1) / 2                                 # a little darker toward the hem
            col = tuple(int(v * shade) for v in base)
            add('Block', (wd + (g % 2) * 0.04, Lt / segs + 0.05, 0.3 + (g % 2) * 0.04), tuple(mid), col, 'Neon', rot=rot, name='SovFold',   # neighbours a hair different: their overlapping ends never share a plane
                transp=0 if g < 3 else (0.25, 0.55, 0.8)[g - 3])
    for j in range(260):                                                       # stars caught in the folds
        u = R.random() ** 0.9
        r_ = 4.5 + (1 - u) * 13
        ph_ = R.uniform(0, 2 * math.pi)
        lx, lz = math.cos(ph_) * r_ * 1.0, math.sin(ph_) * r_ * 0.68
        sz = 0.8 if R.random() < 0.1 else R.uniform(0.25, 0.5)
        add('Ball', (sz, sz, sz), (cx + rx * lx + fx * (lz + 0.3), y0 + u * dress_h, cz + rz * lx + fz * (lz + 0.3)),
            R.choice([(255, 255, 255), (220, 230, 255), (255, 200, 170)]), 'Neon', name='SovStar', transp=0 if u > 0.25 else 0.5)
    # the head IS the symbol (user): the Destruction mark built in glowing 3D - the broken ring, the lightning crack, the core,
    # the three flying shards - sitting on the shoulders, no ball behind it
    hy = y0 + dress_h + 9
    SC = 10.5
    for kind, data, role, w in symbol(pth):
        col = c if role == 'main' else (255, 214, 190)
        if kind == 'dot':
            x, y, r_ = data
            add('Ball', (2 * r_ * SC + 0.6,) * 3, (cx - rx * x * SC, hy - y * SC, cz - rz * x * SC), (255, 226, 200), 'Neon', name='SovSymCore')
            continue
        pts = list(data) + ([data[0]] if kind == 'fill' else [])
        pts = pts[::4] + [pts[-1]] if len(pts) > 12 else pts
        thick = 1.1 * w if kind == 'line' else 0.9
        for (x0, y0_), (x1, y1_) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1_ - y0_) * SC
            if L < 0.05:
                continue
            ang = math.degrees(math.atan2(-(y1_ - y0_), -(x1 - x0)))
            mx, my = -(x0 + x1) / 2 * SC, -(y0_ + y1_) / 2 * SC
            add('Block', (L + thick * 0.8, thick, thick * 0.9), (cx + rx * mx, hy + my, cz + rz * mx), col, 'Neon', rot=(0, yaw, ang), name='SovSym')
            add('Block', (L + thick * 0.8, thick * 0.4, thick * 0.95), (cx + rx * mx + fx * 0.05, hy + my, cz + rz * mx + fz * 0.05), (255, 214, 190), 'Neon', rot=(0, yaw, ang), name='SovSymHot')
        if kind == 'fill':
            gx = -sum(q[0] for q in data) / len(data) * SC; gy = -sum(q[1] for q in data) / len(data) * SC
            add('Ball', (1.3, 1.3, 0.9), (cx + rx * gx, hy + gy, cz + rz * gx), col, 'Neon', name='SovSymShard')
    add('Ball', (2 * SC + 3, 2 * SC + 3, 6), (cx, hy, cz), c, 'Neon', name='SovSymGlow', transp=0.9)
    vcyl(cx, y0 + dress_h - 0.5, cz, 3.4, 3.6, DRESS, 'Neon', name='SovNeck')
    hcx, hcz, hcy, HR = cx - fx * 5.0, cz - fz * 5.0, hy + 3.5, 12.5
    # the halo (improved): a soft glow band, a thick outer ring and a thin bright inner ring, and a sunburst of tapered spikes
    # (long and short in turn) radiating out from it
    P_ = lambda u, v, back=0.0: (hcx + rx * u - fx * back, hcy + v, hcz + rz * u - fz * back)
    hoop(hcx - fx * 0.4, hcy, hcz - fz * 0.4, HR + 0.4, c, yaw=yaw, n=64, t=3.2, name='SovHaloGlow', transp=0.82)
    hoop(hcx, hcy, hcz, HR, c, yaw=yaw, n=64, t=1.0, name='SovHalo')
    hoop(hcx + fx * 0.3, hcy, hcz + fz * 0.3, HR - 1.3, (255, 226, 170), yaw=yaw, n=64, t=0.35, name='SovHaloInner')
    for k in range(18):
        th = math.radians(k * 20 + 10)
        L = 5.0 if k % 2 == 0 else 2.8
        for seg, (w, l, off) in enumerate(((0.9, L * 0.55, 0.0), (0.55, L * 0.35, L * 0.55), (0.28, L * 0.2, L * 0.9))):   # a spike tapering to a point
            r_ = HR + 0.5 + off + l / 2
            add('Block', (l + 0.05, w, w), P_(math.cos(th) * r_, math.sin(th) * r_), c if seg < 2 else (255, 214, 160), 'Neon',
                rot=(0, yaw, math.degrees(th)), name='SovHaloRay')
    # arms (user's sketch ref/sovereign_destruction_arms.png): hanging down the sides from the shoulders in a soft curve, opening
    # out at the hips, hands turned out with the palms up and fingers spread - a natural, open gesture
    sy = y0 + dress_h - 1.0
    Q = lambda u, v, d=0.0: (cx + rx * u + fx * d, sy + v, cz + rz * u + fz * d)       # u: out to the figure's right, v: up, d: toward us
    ARM = GHOST
    if arms == 'open':                                                         # Destruction: arms out wide, open hands palms up
        for side in (-1, 1):
            curve = [(4.6, 0.0), (7.2, -2.6), (9.6, -5.8), (12.0, -9.0), (15.2, -10.6), (18.6, -11.6), (22.0, -12.2)]   # pose ref: out and down to the elbow, forearm reaching out almost level
            for k, ((u0, v0), (u1, v1)) in enumerate(zip(curve, curve[1:])):
                L = math.hypot(u1 - u0, v1 - v0)
                th_ = 3.0 - k * 0.24                                              # strong upper arm tapering toward the wrist
                ang = math.degrees(math.atan2(v1 - v0, (u1 - u0) * side))
                add('Block', (L + th_ * 0.5, th_, th_), Q(side * (u0 + u1) / 2, (v0 + v1) / 2), ARM, 'Neon', rot=(0, yaw, ang), name='SovArm')
                add('Ball', (th_ * 1.04,) * 3, Q(side * u1, v1), ARM, 'Neon', name='SovJoint')
            wu, wv = curve[-1]
            add('Block', (2.6, 0.8, 2.4), Q(side * (wu + 1.2), wv + 0.2), ARM, 'Neon', rot=(0, yaw, side * 12), name='SovPalm')   # palm, turned up
            for f_ in range(4):                                                    # four fingers spread outward, curling a little up
                d = -0.9 + f_ * 0.6
                u, v = wu + 2.4, wv + 0.45
                for l, up in ((1.4, 10), (1.1, 34)):
                    du, dv = math.cos(math.radians(up)) * l, math.sin(math.radians(up)) * l
                    add('Block', (l + 0.1, 0.5, 0.5), Q(side * (u + du / 2), v + dv / 2, d), ARM, 'Neon',
                        rot=(0, yaw, up if side > 0 else 180 - up), name='SovFinger')
                    u, v = u + du, v + dv
            add('Block', (1.3, 0.55, 0.55), Q(side * (wu + 1.0), wv + 0.9, 1.3), ARM, 'Neon', rot=(0, yaw, 50 if side > 0 else 130), name='SovThumb')
    else:                                                                      # Harmony (user, ref/sovereign_harmony_hands.jpg): hands clasped in front at the belly, fingers interlaced
        def limb(P0, P1, th_):
            Y = norm([P1[q] - P0[q] for q in range(3)])
            X = cross(Y, [fx, 0, fz]) if abs(Y[1]) < 0.99 else [rx, 0, rz]
            X = norm(X); Z = cross(X, Y)
            add('Block', (th_, math.dist(P0, P1) + th_ * 0.5, th_), tuple((P0[q] + P1[q]) / 2 for q in range(3)), ARM, 'Neon', rot=euler_xyz(X, Y, Z), name='SovArm')
            add('Ball', (th_ * 1.04,) * 3, tuple(P1), ARM, 'Neon', name='SovJoint')
        for side in (-1, 1):                                                   # shoulder -> elbow at the side -> wrist meeting in front of the belly
            pts = [Q(side * 4.8, 0.0, 0.0), Q(side * 7.6, -5.0, 1.2), Q(side * 8.4, -9.5, 3.2), Q(side * 5.2, -12.2, 6.4), Q(side * 1.6, -12.8, 8.0)]
            for k, (P0, P1) in enumerate(zip(pts, pts[1:])):
                limb(list(P0), list(P1), 3.0 - k * 0.3)
        # the clasped hands: two palms meeting, fingers laced across one another, thumbs crossed on top
        for side in (-1, 1):
            add('Block', (2.0, 2.4, 1.1), Q(side * 0.95, -12.9, 8.3), ARM, 'Neon', rot=(0, yaw, side * 8), name='SovPalm')
        for f_ in range(4):
            for side in (-1, 1):
                v = -13.9 + f_ * 0.62 + (0.31 if side > 0 else 0)
                add('Block', (2.6, 0.46, 0.5), Q(-side * 0.35, v, 8.95), ARM if f_ % 2 == 0 else tuple(min(255, int(q * 1.12)) for q in ARM), 'Neon',
                    rot=(0, yaw, side * 6), name='SovFinger')
        for side in (-1, 1):
            add('Block', (1.6, 0.5, 0.5), Q(side * 0.4, -11.4, 8.7), ARM, 'Neon', rot=(0, yaw, -side * 20), name='SovThumb')
    AMBIENT.append({'kind': 'drip', 'center': [cx, y0 + 0.4, cz], 'radius': 14.5, 'height': 30, 'n': 130, 'color': [int(v) for v in ((c[0], c[1] * 0.75, c[2] * 0.5) if pth == 'destruction' else c)], 'size': 2.4, 'speed': 9, 'opacity': 0.6})


# the sky layout (user's sketch ref/sky_layout.png): DESTRUCTION (left) and HARMONY (right) stand big in front, side by side -
# they matter most in the story - and the other four Sovereigns are small and far, high up behind them. All face the camera
# spot (X3, 8, 0) looking +Z. A Sovereign that isn't designed yet is shown as its constellation in its place.
sovereign('destruction', X3 + 30, 92, yaw=0, y0=26)                          # +X is the viewer's LEFT (camera looks +Z)
sovereign('harmony', X3 - 30, 92, yaw=0, y0=26, arms='clasped')             # same build as Destruction, hands clasped at the belly
for k, (pth, x, y) in enumerate((('hunt', 62, 140), ('erudition', 20, 154), ('preservation', -22, 152), ('abundance', -64, 138))):
    sky_symbol(pth, X3 + x, y, 140, yaw=0, SC=9, motes=30)

import academy_part2  # noqa: E402
FOL2 = academy_part2.build(globals())
for f in [q for q in AMBIENT if q.get('kind') == 'fire']:                       # every torch and brazier throws sparks
    big = f['radius'] > 0.5
    PARTICLES.append({'type': 'embers', 'at': [f['center'][0], round(f['center'][1] + (1.2 if big else 0.5), 3), f['center'][2]], 'box': [0.5, 0.1, 0.5] if big else [0.12, 0.05, 0.12], 'n': 18 if big else 7, 'life': [0.8, 2.0], 'vel': [0.1, 1.9 if big else 1.2, 0], 'size': [0.09, 0.02], 'far': 55})
PARTICLES += [{'type': 'dust', 'at': [X0, 8, 0], 'box': [18, 7, 34], 'n': 150, 'far': 80}, {'type': 'dust', 'at': [X1, 6, 0], 'box': [16, 5, 13], 'n': 80, 'far': 60}, {'type': 'dust', 'at': [X2, 7, 0], 'box': [11, 6, 11], 'n': 60, 'cols': [[0.7, 0.82, 1]], 'far': 60},
              {'type': 'motes', 'at': [GX, 2, GZ], 'box': [14, 2, 10], 'n': 90, 'cols': [[0.6, 1, 0.55], [0.85, 1, 0.7]]}, {'type': 'leaves', 'at': [HX, 9, HZ], 'box': [24, 5, 24], 'n': 60, 'cols': [[1, 0.76, 0.86], [1, 0.88, 0.94]], 'size': [0.26, 0.26], 'far': 90},
              {'type': 'motes', 'at': [0, 3, 20], 'box': [4, 1, 4], 'n': 24, 'cols': [[0.75, 0.88, 1]]}, {'type': 'embers', 'at': [0, 0.4, -130], 'box': [24, 0.1, 24], 'n': 60, 'life': [1.6, 3.6], 'vel': [0.3, 1.2, 0.1], 'turb': 0.6, 'far': 80}]
# Part 2: hallway, classroom, tower with the forbidden archive, the Destruction altar

for p in parts:                                                                # the star sky is fog-free (crisp stars, no grey horizon band)
    if p['pos'][0] < X3 + SW / 2 + 5:
        p['nofog'] = True
out = os.path.join(here, '..', 'shared', 'maps', 'academy.json')
from zfight_fix import fix_zfighting  # noqa: E402
from academy_foliage import build as _foliage  # noqa: E402
# ---- emissive lighting: every big glowing mark really lights what is around it (floor marks from below, wall marks into the room)
_em = []
for p in parts:
    im = (p.get('text') or {}).get('image') or ''
    if 'mark_' not in im or not p['text'].get('glow') or p['pos'][0] < -760 or p['name'].startswith('Sky'):
        continue
    pth = im.split('mark_')[1].split('.')[0]
    top = p['text'].get('face') == 'Top'
    sz = p['size'][0]
    if sz < (3.8 if top else 4.4) or p.get('rot', [0])[0] == 180:
        continue
    a = math.radians((p.get('rot') or [0, 0, 0])[1])
    x, y, z = p['pos']
    pos = (x, y + 1.0 + sz * 0.1 + 0.6, z) if top else (x - math.sin(a) * 1.8, y + 0.6, z - math.cos(a) * 1.8)
    k = max(p['text']['glow'], 0.75 if p['name'] == 'AltarMark' else 0.3) * min(sz, 16) * (0.6 if p['name'] == 'Tower2Mark' else 1)
    _em.append((pos, PCOL[pth], {'color': [int(v) for v in PCOL[pth]], 'i': round((2.6 if top else 1.7) * k, 2), 'r': round(sz * 1.5 + 5, 1)}))
for pos, c, l in _em:
    add('Block', (0.1, 0.1, 0.1), pos, c, 'Neon', name='EmitLight', transp=1, light=l)
print('emissive lights:', len(_em))
for p in parts:                                                                # carved pieces that other parts sit flush against stay flat; the beast's tunnel stays a black hole
    if p['name'] in ('GateLintel', 'GateJamb'):
        p['flat'] = True
    elif p['name'].startswith('BeastTunnel'):
        p['mat'], p['color'], p['flat'] = 'Slate', [13, 10, 12], True
FOLIAGE = FOL2 + _foliage(parts)     # instanced leaves, needles, flowers and grass (user, Part 2)
fix_zfighting(parts)       # user rule: never any Z-fighting (flush faces of different parts flicker)
json.dump({'name': 'academy', 'parts': parts, 'spin': SPIN, 'ambient': AMBIENT, 'foliage': FOLIAGE, 'displace': 0.2, 'chunk': 70, 'pbr': True, 'particles': PARTICLES}, open(out, 'w'), separators=(',', ':'))
print(f'wrote {len(parts)} parts -> {os.path.normpath(out)}')
