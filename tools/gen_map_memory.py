"""Map 'memory_town' (story 06, sell your memories) = the suburb + Old Gus's pawn shop on the street, Ren's lemonade corner,
the baker's truck, the treehouse + picnic table (flashbacks), and interior sets away from the street.

usage: python3 tools/gen_map_memory.py  ->  shared/maps/memory_town.json
Key spots (story coordinates; actors stand at y = 0.2 + h; yaw 180 faces +Z = toward the street/camera on the north side):
  PAWN SHOP (outside, north lot): facade z=-22 from x 66 to 96; display window x 68..82 (y 1.6..8.6), Ren's jar on the
     window stage at (75, 2.62, -23.3); door x 88 (opens at z -22); apron z -22..-13; $5 jar crate at (93.5, -19.5).
     Shop sign prop goes at (84, 12.2, -21.7) yaw 180.
  LEMONADE corner: stand prop at (-36, 0.2, -15) yaw 180; Ren behind it at (-36, -17.0); customers on the sidewalk z -10.5.
  BAKER's house: north cx=-104, front door (-107.4, -27); truck prop at (-84, 0.2, -20) yaw 180 (on the driveway).
  REN's house: north cx=-12 (front door (-15.4,-27)); neighbour (grandma) cx=34.
  TREEHOUSE: tree at (250, -40), platform top y 10.4 (x 244..256, z -46..-34), ladder on the trunk's +Z side.
  PICNIC TABLE: (236, -22), benches at z -24.2 / -19.8 (seat top y 1.85).
  INTERIOR SETS (floor top y = 0.2, h = 0; sit with h = 0.2 on chairs whose seat top is y 1.8):
   SHOP   X0=420: front wall z=-13 (street side, -Z), door x X0-9 (story prop 'door_in', hinge at x X0-11), window x X0+2..X0+14 with a display stage (top y 2.6,
          z -12.6..-10.2), Ren's jar spot (X0+8, 3.0, -11.4). Counter x X0-9..X0+9, z 2.8..5.2, top y 3.8. Gus stands at
          (X0, 7.2) yaw 0; customers stand at z ~0.6 facing +Z (yaw 180). Rule sign prop (X0, 11.2, 12.7) yaw 0; clock prop
          (X0+9.5, 12.2, 12.85) yaw 0; bell prop above the door inside (X0-9, 9.0, -12.6) yaw 180. Ceiling y 14.2.
   SCHOOL X1=560: classroom; chalkboard on the front wall z=-13; students face -Z (yaw 0). Mia's double desk centre (X1, -1),
          seats (X1-1.6, 1.0) Mia, (X1+1.6, 1.0) the saved seat; other desks at x X1±9, rows z -5 / -1 / 3.
   ROOM   X2=700: Ren's bedroom; desk (X2-6, 3), piggy bank on it at (X2-6, 3.3, 2.4); bed (X2+6, 5); window back wall.
   HOSPITAL X3=840: bed prop at (X3, 0.2, 4) yaw 180 (head end at +Z); chair (X3+5.5, 0); window on the back wall.
"""
import json
import math
import os
import random

here = os.path.dirname(__file__)
base = json.load(open(os.path.join(here, '..', 'shared', 'maps', 'suburb.json')))
R = random.Random(606)
DROP = ('Truck', 'Windshield', 'Wheel', 'Ramp', 'Box', 'Tape')
KEEP = ('Sidewalk', 'Curb', 'Joint', 'Baseplate', 'Road', 'EdgeLine', 'LaneDash', 'Lamp')


def keep(p):
    n = p.get('name', '')
    if n.startswith(DROP):
        return False
    x, z = p['pos'][0], p['pos'][2]
    if 61 <= x <= 104 and z < -13.2 and not n.startswith(KEEP):
        return False   # the north house at cx=80 makes room for the pawn shop
    return True


parts = [p for p in base['parts'] if keep(p)]


def add(shape, size, pos, color, mat='SmoothPlastic', rot=None, name='Part', **kw):
    p = {'shape': shape, 'size': [round(v, 3) for v in size], 'pos': [round(v, 3) for v in pos], 'color': list(color), 'mat': mat, 'name': name}
    if rot:
        p['rot'] = list(rot)
    p.update(kw)
    parts.append(p)
    return p


GLASS = (214, 232, 244)
MEM = {'gold': (255, 168, 0), 'blue': (20, 110, 255), 'red': (235, 20, 30)}
CREAM = (244, 234, 206)
WHITE = (245, 245, 240)


def jar(x, y, z, kind='gold', s=1.0, tag=None, name='Jar', face=0):
    """static memory jar (same look as the 'jar_*' models): light volume, hot core, glass, cork.
    face = which way its price tag looks: 0 = -Z (into the shop from the back wall), 180 = +Z, 90 = -X, -90 = +X"""
    H = 0.85 * s
    c = MEM[kind] if isinstance(kind, str) else kind
    lv = H * 0.74
    add('Cylinder', (lv, 0.6 * s, 0.6 * s), (x, y + 0.04 * s + lv / 2, z), c, 'Neon', rot=(0, 0, 90), name=name + 'Light', transp=0.3, noShadow=True)
    add('Ball', (0.36 * s, 0.42 * s, 0.36 * s), (x, y + lv * 0.55, z), (255, 250, 230), 'Neon', name=name + 'Core', noShadow=True)
    add('Cylinder', (H * 0.8, 0.72 * s, 0.72 * s), (x, y + H * 0.4, z), GLASS, 'Glass', rot=(0, 0, 90), name=name + 'Glass', transp=0.86)
    add('Cylinder', (0.2 * s, 0.4 * s, 0.4 * s), (x, y + H + 0.06 * s, z), (176, 130, 84), 'Wood', rot=(0, 0, 90), name=name + 'Cork')
    if tag:
        a = math.radians(face)
        ox, oz = 0.12 * s, -0.4 * s                       # tag offset in front of the jar, turned with it
        tx, tz = ox * math.cos(a) + oz * math.sin(a), -ox * math.sin(a) + oz * math.cos(a)
        add('Block', (0.4 * s, 0.26 * s, 0.03), (x + tx, y + H * 0.5, z + tz), CREAM, name=name + 'Tag', rot=(0, face, 0),
            text={'text': tag, 'color': [60, 30, 20], 'bg': list(CREAM), 'size': 60})


def jar_row(x0, x1, y, z, n, kinds=None, s=1.0, tags=False, along='x'):
    for k in range(n):
        u = (k + 0.5) / n
        kind = (kinds or R.choice)(k) if callable(kinds) else R.choice(['gold', 'gold', 'blue', 'red', 'blue', 'gold'])
        ss = s * R.uniform(0.85, 1.1)
        if along == 'x':
            jar(x0 + (x1 - x0) * u, y, z, kind, ss, tag=('$' + str(R.choice([5, 10, 20, 40, 75]))) if tags and R.random() < 0.35 else None)
        else:
            jar(x0, y, z + (x1 - z) * 0 + (z - z) + (x1 - x0) * 0, kind, ss)


# ================================================================ PAWN SHOP (outside)
BRICK = (124, 56, 46)
GREEN = (30, 70, 52)
SX0, SX1, SF, SD, SH = 66.0, 96.0, -22.0, 18.0, 14.0
SC = (SX0 + SX1) / 2
# the building: a solid block set back 3.4 studs, a facade wall at z = SF with holes for the window and door,
# and a dark display box between the two (so the jars behind the glass are really there)
BACK = SF - 3.4
add('Block', (SX1 - SX0, SH, SD - 3.4), (SC, 0.2 + SH / 2, BACK - (SD - 3.4) / 2), BRICK, 'Brick', name='ShopWalls')
add('Block', (SX1 - SX0 + 1.2, 1.0, SD + 1.2), (SC, SH + 0.7, SF - SD / 2 - 0.3), CREAM, 'Concrete', name='ShopCornice')
add('Block', (SX1 - SX0 + 0.6, 1.6, 0.6), (SC, SH + 2.0, SF - 0.4), BRICK, 'Brick', name='ShopParapet')
add('Block', (30, 0.4, 9), (SC, 0.0, -17.5), (186, 182, 174), 'Concrete', name='ShopApron')
FW = 0.5
holes = [(68.0, 82.0, 1.6, 8.6), (86.0, 90.0, 0.2, 8.4)]
xs = sorted({SX0, SX1} | {h[0] for h in holes} | {h[1] for h in holes})
for a, b in zip(xs, xs[1:]):
    mid, yb = (a + b) / 2, 0.2
    for h in [h for h in holes if h[0] <= mid <= h[1]]:
        if h[2] > yb:
            add('Block', (b - a, h[2] - yb, FW), (mid, yb + (h[2] - yb) / 2, SF - FW / 2), BRICK, 'Brick', name='Facade')
        yb = h[3]
    add('Block', (b - a, 0.2 + SH - yb, FW), (mid, yb + (0.2 + SH - yb) / 2, SF - FW / 2), BRICK, 'Brick', name='Facade')
for x in (SX0 + 0.25, SX1 - 0.25):
    add('Block', (0.5, SH, 3.4), (x, 0.2 + SH / 2, SF - 1.7), BRICK, 'Brick', name='FacadeSide')
add('Block', (SX1 - SX0 - 1, 0.4, 3.4), (SC, SH + 0.1, SF - 1.7), BRICK, 'Brick', name='FacadeTop')
# display box behind the window: back, sides, ceiling, stage, pedestal, a strip light, price-tagged jars
DB = (40, 26, 22)
add('Block', (14.4, 7.4, 0.3), (75, 5.0, BACK + 0.15), DB, 'Wood', name='DisplayBack')
for x in (67.85, 82.15):
    add('Block', (0.3, 7.4, 3.4), (x, 5.0, SF - 1.7), DB, 'Wood', name='DisplaySide')
add('Block', (14.4, 0.3, 3.4), (75, 8.75, SF - 1.7), DB, 'Wood', name='DisplayTop')
add('Block', (14.0, 1.2, 3.0), (75, 1.6, SF - 1.6), (150, 30, 40), 'Fabric', name='DisplayStage')
add('Block', (3.0, 0.5, 1.8), (75, 2.45, SF - 1.3), (120, 20, 30), 'Fabric', name='DisplayPedestal')


def cushion(x, y, z, name='Cushion'):
    """a red velvet cushion with gold tassels; y = the surface it sits on (its top is y + 0.34)"""
    add('Ball', (1.7, 0.42, 1.7), (x, y + 0.17, z), (176, 20, 36), 'Fabric', name=name)
    add('Ball', (1.1, 0.18, 1.1), (x, y + 0.3, z), (196, 34, 50), 'Fabric', name=name)
    for dx, dz in ((-0.72, -0.72), (0.72, -0.72), (-0.72, 0.72), (0.72, 0.72)):
        add('Ball', (0.18, 0.26, 0.18), (x + dx, y + 0.1, z + dz), (230, 186, 60), 'Fabric', name=name + 'Tassel')


cushion(75, 2.7, SF - 1.3)
add('Block', (12.8, 0.12, 0.12), (75, 8.5, SF - 0.6), (255, 236, 180), 'Neon', name='DisplayLight', light={'color': [255, 220, 160], 'i': 22, 'r': 10})
for x, k in ((69.6, 'blue'), (71.3, 'gold'), (78.7, 'red'), (80.4, 'gold')):
    jar(x, 2.2, SF - 1.6, k, 0.9, tag='$' + str(R.choice([20, 40, 60])), face=180)
for x, k in ((70.4, 'gold'), (79.6, 'blue')):
    add('Block', (1.8, 0.2, 1.2), (x, 4.6, BACK + 0.8), (120, 80, 50), 'Wood', name='DisplayShelf')
    jar(x, 4.7, BACK + 0.8, k, 0.8)
# window: glass + a frame made of bars (not a solid slab) + gold letters
FZ = SF + 0.02
for (w, h, x, y) in ((15.2, 0.6, 75, 1.4), (15.2, 0.6, 75, 8.8), (0.6, 8.0, 67.7, 5.1), (0.6, 8.0, 82.3, 5.1)):
    add('Block', (w, h, 0.5), (x, y, FZ - 0.05), GREEN, 'Wood', name='WindowFrame')
add('Block', (14.0, 7.0, 0.2), (75, 5.1, FZ + 0.1), GLASS, 'Glass', name='ShopWindow', transp=0.82)
add('Block', (15.6, 0.5, 1.0), (75, 1.0, FZ + 0.3), CREAM, 'Concrete', name='WindowSill')
add('Block', (12.0, 1.0, 0.06), (75, 7.9, FZ + 0.22), (250, 214, 110), name='WindowLetters',
    text={'text': 'MEMORIES', 'color': [250, 214, 110], 'bg': None, 'face': 'Back'})
# a dark little vestibule behind the door (the door swings into it); the door itself is the story prop 'door_out'
add('Block', (4.4, 8.6, 0.3), (88.0, 4.5, BACK + 0.15), (40, 28, 22), name='DoorRecess')
for x in (85.9, 90.1):
    add('Block', (0.3, 8.6, 3.4), (x, 4.5, SF - 1.7), (40, 28, 22), name='DoorRecessSide')
add('Block', (4.4, 0.3, 3.4), (88.0, 8.75, SF - 1.7), (40, 28, 22), name='DoorRecessTop')
add('Block', (4.0, 0.4, 3.4), (88.0, 0.0, SF - 1.7), (110, 80, 54), 'WoodPlanks', name='DoorRecessFloor')
# door
DX = 88.0
for x in (DX - 2.3, DX + 2.3):                       # door frame: two jambs + a lintel (an open doorway, not a slab)
    add('Block', (0.6, 8.8, 0.7), (x, 4.6, FZ - 0.1), CREAM, name='DoorFrame')
add('Block', (5.2, 0.6, 0.7), (DX, 8.7, FZ - 0.1), CREAM, name='DoorFrame')
add('Block', (6.4, 0.6, 2.6), (DX, 0.3, FZ + 1.3), (170, 166, 160), 'Concrete', name='ShopStep')
# striped awning over window + door
for k in range(13):
    x = 67.6 + k * 2.15
    add('Block', (2.15, 0.2, 3.6), (x, 9.7, FZ + 1.6), (30, 110, 70) if k % 2 == 0 else CREAM, 'Fabric', rot=(-20, 0, 0), name='Awning')
add('Block', (28.0, 0.7, 0.2), (81.0, 8.95, FZ + 3.3), (30, 110, 70), 'Fabric', name='AwningValance')
# wall lamps by the door
for x in (DX - 3.4, DX + 3.4):
    add('Block', (0.6, 1.0, 0.6), (x, 7.2, FZ + 0.4), (255, 230, 170), 'Neon', name='WallLamp', light={'color': [255, 220, 160], 'i': 8, 'r': 10})
# $5 BEACH JARS crate by the door
add('Block', (3.0, 1.8, 2.0), (93.5, 1.1, -19.5), (160, 112, 64), 'WoodPlanks', name='Crate')
add('Block', (2.6, 1.3, 0.1), (93.5, 3.2, -20.55), CREAM, name='CrateSign', rot=(0, 0, -4),
    text={'text': 'BEACH DAY\n$5', 'color': [20, 110, 200], 'bg': list(CREAM)})
add('Block', (0.12, 1.4, 0.12), (93.5, 2.3, -20.45), (120, 90, 60), 'Wood', name='CrateSignPost')
for (dx, dz, k) in ((-0.9, -0.4, 'blue'), (0.0, -0.5, 'blue'), (0.9, -0.3, 'gold'), (-0.5, 0.4, 'blue'), (0.5, 0.45, 'blue')):
    jar(93.5 + dx, 1.85, -19.5 + dz, k, 0.75)
# planters either side of the shop
for x in (66.8, 95.2):
    add('Block', (1.6, 1.4, 1.6), (x, 0.9, -20.5), (90, 90, 96), 'Concrete', name='Planter')
    add('Ball', (2.0, 1.8, 2.0), (x, 2.3, -20.5), (60, 130, 60), 'Grass', name='PlanterBush')

# ================================================================ the baker's porch light (so the couple's faces read)
add('Block', (0.7, 1.0, 0.6), (-110.4, 7.2, -26.6), (255, 232, 180), 'Neon', name='PorchLamp', light={'color': [255, 226, 180], 'i': 26, 'r': 16})
add('Block', (0.2, 0.2, 0.6), (-110.4, 7.9, -26.8), (40, 40, 44), 'Metal', name='PorchLampArm')

# ================================================================ lemonade corner: (prop) ; a little chalk arrow on the sidewalk
add('Block', (2.4, 0.05, 0.4), (-36, 0.43, -11.6), (250, 230, 120), name='ChalkArrow', rot=(0, 20, 0))

# ================================================================ treehouse + picnic table (flashbacks)
TX, TZ = 250.0, -40.0
add('Block', (60, 0.1, 40), (TX - 6, 0.05, TZ + 8), (96, 160, 66), 'Grass', name='BackLawn')
add('Cylinder', (24, 3.2, 3.2), (TX, 12.0, TZ), (110, 76, 50), 'Wood', rot=(0, 0, 90), name='BigTrunk')
for (dx, dy, dz, r) in ((0, 27, -1, 15), (6, 25, -2, 10), (-6, 25.5, -3, 10), (2, 30, -3, 9), (-4, 24.5, -1, 9), (5, 24.5, -7, 9)):
    add('Ball', (r, r * 0.8, r), (TX + dx, dy, TZ + dz), R.choice([(70, 140, 60), (82, 152, 66), (64, 128, 56)]), 'Grass', name='BigCanopy')
add('Block', (12, 0.5, 12), (TX, 10.15, TZ), (170, 120, 76), 'WoodPlanks', name='TreehouseFloor')
for (sx, sz, w, d) in ((0, -5.8, 12, 0.4), (-5.8, 0, 0.4, 12), (5.8, 0, 0.4, 12)):
    add('Block', (w, 3.4, d), (TX + sx, 12.1, TZ + sz), (190, 130, 80), 'WoodPlanks', name='TreehouseWall')
add('Block', (12, 1.2, 0.4), (TX, 11.0, TZ + 5.8), (190, 130, 80), 'WoodPlanks', name='TreehouseRail')
add('Block', (3.2, 2.4, 0.42), (TX + 2.0, 12.4, TZ - 5.8), (40, 30, 24), name='TreehouseWindow')
for s in (-1, 1):
    add('Block', (13.4, 0.4, 7.6), (TX, 18.6, TZ + s * 3.0), (200, 60, 50), 'WoodPlanks', rot=(s * 30, 0, 0), name='TreehouseRoof')
for k in range(4):
    add('Block', (0.4, 7.8, 0.4), (TX - 5.8 + k * 3.86, 14.3, TZ - 5.8), (150, 100, 60), 'Wood', name='TreehousePost')
add('Block', (0.08, 1.6, 0.08), (TX + 0.6, 16.9, TZ + 1.0), (40, 40, 44), 'Metal', name='LanternCord')
add('Block', (0.7, 0.9, 0.7), (TX + 0.6, 15.7, TZ + 1.0), (255, 214, 140), 'Neon', name='Lantern', light={'color': [255, 210, 150], 'i': 70, 'r': 22})
add('Block', (2.6, 0.9, 0.15), (TX - 3.0, 11.0, TZ + 6.08), CREAM, name='TreehouseSign', text={'text': 'R + M', 'color': [180, 40, 40], 'bg': list(CREAM), 'face': 'Back'})
for k in range(6):
    add('Block', (2.0, 0.3, 0.5), (TX, 1.4 + k * 1.6, TZ + 1.8), (150, 100, 60), 'Wood', name='LadderRung')
for s in (-1, 1):
    add('Block', (0.3, 10.2, 0.4), (TX + s * 0.9, 5.2, TZ + 1.9), (130, 86, 50), 'Wood', name='LadderRail')
# picnic table
PX, PZ = 236.0, -22.0
add('Block', (7.0, 0.35, 3.0), (PX, 3.05, PZ), (176, 120, 76), 'WoodPlanks', name='PicnicTop')
for s in (-1, 1):
    add('Block', (7.0, 0.3, 1.2), (PX, 1.7, PZ + s * 2.2), (160, 110, 68), 'WoodPlanks', name='PicnicBench')
    add('Block', (0.4, 3.0, 5.4), (PX + s * 2.8, 1.5, PZ), (140, 96, 60), 'Wood', name='PicnicLeg')

# ================================================================ INTERIOR SETS
def room(X, W, D, Hh, wall, floor, ceil=(60, 46, 40), name='Set', wains=None):
    add('Block', (W + 1, 0.4, D + 1), (X, 0.0, 0), floor, 'WoodPlanks', name=name + 'Floor')
    add('Block', (W + 1, 0.4, D + 1), (X, Hh + 0.4, 0), ceil, name=name + 'Ceiling')
    add('Block', (W, Hh, 0.6), (X, 0.2 + Hh / 2, D / 2 + 0.3), wall, name=name + 'WallB')
    add('Block', (0.6, Hh, D), (X - W / 2 - 0.3, 0.2 + Hh / 2, 0), wall, name=name + 'WallL')
    add('Block', (0.6, Hh, D), (X + W / 2 + 0.3, 0.2 + Hh / 2, 0), wall, name=name + 'WallR')
    if wains:
        add('Block', (W, 3.2, 0.2), (X, 1.8, D / 2 - 0.05), wains, 'WoodPlanks', name=name + 'Wainscot')
        add('Block', (0.2, 3.2, D), (X - W / 2 + 0.05, 1.8, 0), wains, 'WoodPlanks', name=name + 'Wainscot')
        add('Block', (0.2, 3.2, D), (X + W / 2 - 0.05, 1.8, 0), wains, 'WoodPlanks', name=name + 'Wainscot')


def front_wall(X, W, Hh, wall, gaps, name='Set', z=-13.0):
    """front wall at z with rectangular holes: gaps = [(x0, x1, y0, y1)] in local x"""
    xs = sorted({-W / 2, W / 2} | {g[0] for g in gaps} | {g[1] for g in gaps})
    for a, b in zip(xs, xs[1:]):
        mid = (a + b) / 2
        holes = [g for g in gaps if g[0] <= mid <= g[1]]
        yb = 0.2
        for g in sorted(holes, key=lambda g: g[2]):
            if g[2] > yb:
                add('Block', (b - a, g[2] - yb, 0.6), (X + mid, yb + (g[2] - yb) / 2, z - 0.3), wall, name=name + 'WallF')
            yb = g[3]
        if yb < 0.2 + Hh:
            add('Block', (b - a, 0.2 + Hh - yb, 0.6), (X + mid, yb + (0.2 + Hh - yb) / 2, z - 0.3), wall, name=name + 'WallF')


def pendant(x, y, z, i=40, r=24, name='Pendant'):
    add('Block', (0.1, 1.6, 0.1), (x, y + 0.9, z), (40, 40, 44), 'Metal', name=name + 'Cord')
    add('Ball', (1.4, 0.9, 1.4), (x, y, z), (40, 70, 52), 'Metal', name=name + 'Shade')
    add('Ball', (0.7, 0.5, 0.7), (x, y - 0.35, z), (255, 236, 190), 'Neon', name=name + 'Bulb', light={'color': [255, 214, 160], 'i': i, 'r': r})


def chair(x, z, yaw=0, col=(90, 120, 170), name='Chair'):
    f = (-math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)))
    add('Block', (2.2, 0.3, 2.2), (x, 1.65, z), col, name=name)
    add('Block', (2.2, 2.4, 0.3), (x - f[0] * 1.0, 3.0, z - f[1] * 1.0), col, rot=(0, yaw, 0), name=name + 'Back')
    for sx in (-1, 1):
        for sz in (-1, 1):
            add('Block', (0.22, 1.5, 0.22), (x + sx * 0.9, 0.95, z + sz * 0.9), (60, 60, 66), 'Metal', name=name + 'Leg')


# ---------------------------------------------------------------- SHOP interior (X0)
X0 = 420.0
SHW = (46, 78, 62)          # deep green walls
SHF = (112, 72, 44)         # floor
WOOD = (120, 80, 48)
room(X0, 32, 26, 14.0, SHW, SHF, name='Shop', wains=(96, 62, 38))
front_wall(X0, 32, 14.0, SHW, [(-11.2, -6.8, 0.2, 8.6), (2.0, 14.0, 1.6, 8.6)], name='Shop')
# door (open inward, swung against the wall), frame, the street outside
for x in (X0 - 11.3, X0 - 6.7):
    add('Block', (0.6, 8.8, 0.8), (x, 4.6, -13.3), CREAM, name='ShopDoorFrameIn')
add('Block', (5.2, 0.6, 0.8), (X0 - 9, 8.9, -13.3), CREAM, name='ShopDoorFrameIn')
# window + display stage inside it
add('Block', (12.4, 7.4, 0.3), (X0 + 8, 5.1, -13.3), GLASS, 'Glass', name='ShopWindowIn', transp=0.75)
add('Block', (0.25, 7.0, 0.4), (X0 + 8, 5.1, -13.3), GREEN, 'Wood', name='WindowMullionIn')
add('Block', (12.0, 0.6, 2.6), (X0 + 8, 2.3, -11.4), (150, 30, 40), 'Fabric', name='DisplayStageIn')
add('Block', (12.0, 2.0, 0.3), (X0 + 8, 1.0, -10.2), (96, 62, 38), 'WoodPlanks', name='DisplayFront')
add('Block', (2.4, 0.4, 1.6), (X0 + 8, 2.8, -11.4), (120, 20, 30), 'Fabric', name='DisplayPedestalIn')
cushion(X0 + 8, 3.0, -11.4, name='CushionIn')
for x, k in ((3.6, 'blue'), (5.2, 'gold'), (10.8, 'red'), (12.4, 'gold')):
    jar(X0 + x, 2.6, -11.6, k, 0.9, tag='$' + str(R.choice([20, 40, 60])), face=180)
# outside the window and door: sidewalk, road, houses across the street (backdrop, lit by the sun)
add('Block', (60, 0.4, 6), (X0, 0.0, -17.0), (186, 182, 174), 'Concrete', name='OutWalk')
add('Block', (60, 0.2, 14), (X0, -0.05, -27.0), (60, 60, 64), 'Asphalt', name='OutRoad')
add('Block', (60, 0.4, 6), (X0, 0.0, -37.0), (186, 182, 174), 'Concrete', name='OutWalk2')
for k, x in enumerate((-22, -2, 18)):
    add('Block', (16, 12, 2), (X0 + x, 6.2, -46), [(196, 132, 96), (176, 196, 210), (206, 150, 112)][k], 'Brick', name='OutHouse')
    add('Block', (4, 4, 0.3), (X0 + x - 3, 6.5, -44.9), GLASS, 'Glass', name='OutHouseWin')
add('Cylinder', (12, 0.5, 0.5), (X0 + 2, 6, -19.6), (54, 56, 60), 'Metal', rot=(0, 0, 90), name='OutLampPole')
# shelves full of jars: side walls (4 tiers) and the back wall either side of the rule sign (3 tiers)
for side in (-1, 1):
    xw = X0 + side * 15.2
    for ty in (2.6, 5.2, 7.8, 10.4):
        add('Block', (1.6, 0.3, 20), (xw, ty - 0.15, 0.5), WOOD, 'WoodPlanks', name='SideShelf')
        for k in range(11):
            jar(xw + side * 0.1, ty, -8.8 + k * 1.85, R.choice(['gold', 'gold', 'blue', 'red', 'blue']), R.uniform(0.85, 1.1),
                tag=('$' + str(R.choice([5, 10, 20, 40]))) if R.random() < 0.3 else None, face=-90 if side < 0 else 90)
    add('Block', (1.8, 11.0, 0.4), (xw, 5.6, -9.9), WOOD, 'Wood', name='ShelfEnd')
    add('Block', (1.8, 11.0, 0.4), (xw, 5.6, 10.9), WOOD, 'Wood', name='ShelfEnd')
for side in (-1, 1):
    for ty in (4.6, 7.0, 9.4):
        xc = X0 + side * 9.5
        add('Block', (9.0, 0.3, 1.5), (xc, ty - 0.15, 12.3), WOOD, 'WoodPlanks', name='BackShelf')
        for k in range(6):
            jar(xc - 3.6 + k * 1.45, ty, 12.3, R.choice(['gold', 'blue', 'red', 'gold']), R.uniform(0.85, 1.05))
# Mia's jar gets its own little stand on the back wall (beside the rule sign)
add('Block', (1.8, 0.3, 1.5), (X0 + 4.4, 9.25, 12.3), WOOD, 'WoodPlanks', name='NFSShelf')
add('Block', (0.3, 0.6, 0.3), (X0 + 4.4, 8.8, 12.9), WOOD, 'Wood', name='NFSBracket')
cushion(X0 + 4.4, 9.4, 12.3, name='NFSCushion')
# the counter: wood base, glass-topped case with jars inside, a cash register
add('Block', (18, 3.4, 2.4), (X0, 1.9, 4.0), (100, 64, 38), 'WoodPlanks', name='Counter')
add('Block', (18.4, 0.3, 2.8), (X0, 3.75, 4.0), (70, 44, 26), 'Wood', name='CounterTop')
add('Block', (12, 1.8, 0.2), (X0 - 1, 2.2, 2.75), GLASS, 'Glass', name='CounterGlass', transp=0.6)
for k in range(6):
    jar(X0 - 6 + k * 2.0, 1.3, 3.5, R.choice(['gold', 'blue', 'red']), 0.8)
add('Block', (2.4, 1.6, 1.8), (X0 + 8.0, 4.7, 4.4), (180, 150, 70), 'Metal', name='Register')
add('Block', (1.6, 0.6, 0.1), (X0 + 8.0, 5.6, 3.48), (20, 30, 20), 'Neon', name='RegisterScreen', text={'text': '$0.00', 'color': [90, 255, 120], 'bg': [20, 30, 20]})
# stool behind the counter, a rug, lamps
add('Cylinder', (2.6, 1.4, 1.4), (X0 + 4.5, 1.5, 8.8), (100, 64, 38), 'Wood', rot=(0, 0, 90), name='Stool')
add('Block', (14, 0.1, 8), (X0, 0.25, -4.0), (140, 40, 50), 'Fabric', name='ShopRug')
for (x, z) in ((-6, 0), (6, 0), (0, 6.5), (-8, -8), (8, -8)):
    pendant(X0 + x, 12.4, z, i=34, r=22)

# ---------------------------------------------------------------- SCHOOL classroom (X1)
X1 = 560.0
room(X1, 34, 26, 13.0, (226, 216, 180), (170, 130, 90), ceil=(236, 236, 230), name='Class')
front_wall(X1, 34, 13.0, (226, 216, 180), [], name='Class')
add('Block', (18, 6.4, 0.3), (X1, 7.0, -12.75), (40, 70, 50), name='Chalkboard',
    text={'text': 'MONDAY\nbe kind to everyone :)', 'color': [240, 240, 230], 'bg': [40, 70, 50], 'face': 'Back'})
add('Block', (18.8, 0.4, 0.6), (X1, 3.7, -12.6), (150, 110, 70), 'Wood', name='ChalkLedge')
add('Block', (6, 3.0, 3.0), (X1 - 11.5, 1.7, -10.4), (150, 110, 70), 'WoodPlanks', name='TeacherDesk')
add('Block', (1.0, 1.0, 1.0), (X1 - 10.0, 3.7, -10.4), (220, 50, 50), name='Apple')
for z in (-6, 0, 6):
    add('Block', (0.4, 5.0, 4.2), (X1 - 17.1, 6.8, z), (190, 220, 240), 'Glass', name='ClassWindow', transp=0.2)
    add('Block', (0.5, 5.6, 4.8), (X1 - 17.15, 6.8, z), WHITE, name='ClassWindowFrame')
for x in (-12, -6, 6, 12):
    add('Block', (2.0, 2.6, 0.1), (X1 + x, 9.5, 12.95), R.choice([(240, 120, 90), (110, 180, 240), (250, 210, 80)]), name='Poster')
add('Block', (1.6, 1.6, 0.2), (X1 + 14, 10.5, -12.85), WHITE, name='ClassClock')


def double_desk(x, z):
    add('Block', (8.6, 0.3, 2.4), (x, 3.0, z - 2.7), (210, 190, 150), 'WoodPlanks', name='Desk')
    for sx in (-1, 1):
        add('Block', (0.3, 2.8, 2.0), (x + sx * 4.1, 1.5, z - 2.7), (80, 80, 88), 'Metal', name='DeskLeg')
        chair(x + sx * 2.3, z, 0, name='ClassChair')


for row_z in (-4.0, 1.0, 6.0):
    for x in (-11.0, 0.0, 11.0):
        double_desk(X1 + x, row_z)
for (x, y, z) in ((-1.4, 3.2, -6.8), (9.0, 3.2, 3.3)):
    add('Block', (1.2, 0.2, 0.9), (X1 + x, y, z), (250, 250, 245), name='Notebook')
for (x, z) in ((-8, 0), (8, 0)):
    add('Block', (2.4, 0.5, 2.4), (X1 + x, 12.9, z), (255, 250, 230), 'Neon', name='ClassLight', light={'color': [255, 245, 225], 'i': 40, 'r': 30})

# ---------------------------------------------------------------- REN's room (X2)
X2 = 700.0
room(X2, 24, 20, 12.0, (150, 190, 230), (176, 124, 80), ceil=(240, 240, 236), name='Room')
front_wall(X2, 24, 12.0, (150, 190, 230), [], name='Room', z=-10.0)
add('Block', (6.4, 1.6, 7.0), (X2 + 6, 1.0, 5.0), (120, 84, 54), 'Wood', name='Bed')
add('Block', (6.0, 0.8, 6.6), (X2 + 6, 2.2, 5.0), (250, 250, 250), 'Fabric', name='Mattress')
add('Block', (6.1, 0.5, 4.6), (X2 + 6, 2.7, 4.0), (240, 200, 60), 'Fabric', name='Blanket')
add('Block', (3.4, 0.4, 2.6), (X2 - 6, 3.0, 3.0), (220, 220, 215), name='RoomDesk')
for sx in (-1, 1):
    for sz in (-1, 1):
        add('Block', (0.3, 2.8, 0.3), (X2 - 6 + sx * 1.4, 1.5, 3.0 + sz * 1.0), (60, 120, 200), name='RoomDeskLeg')
add('Block', (7.0, 5.0, 0.4), (X2, 7.0, 9.9), WHITE, name='RoomWindowFrame')
add('Block', (6.2, 4.2, 0.45), (X2, 7.0, 9.9), (170, 210, 240), 'Glass', name='RoomWindow')
add('Block', (3.0, 4.0, 0.1), (X2 - 9, 7.0, 9.65), (230, 80, 60), name='Poster', text={'text': 'ROBLOX\nOBBY\nCHAMP', 'color': [255, 255, 255], 'bg': [230, 80, 60]})
add('Block', (2.2, 0.5, 2.2), (X2, 11.9, 0), (255, 250, 230), 'Neon', name='RoomLight', light={'color': [255, 240, 220], 'i': 34, 'r': 26})

# ---------------------------------------------------------------- HOSPITAL room (X3)
X3 = 840.0
room(X3, 26, 22, 12.0, (196, 226, 210), (210, 210, 206), ceil=(240, 240, 236), name='Hosp')
front_wall(X3, 26, 12.0, (196, 226, 210), [], name='Hosp', z=-11.0)
add('Block', (8.0, 5.0, 0.4), (X3 - 4, 7.0, 10.9), WHITE, name='HospWindowFrame')
add('Block', (7.2, 4.2, 0.45), (X3 - 4, 7.0, 10.9), (200, 220, 240), 'Glass', name='HospWindow')
for k in range(7):
    add('Block', (7.2, 0.12, 0.2), (X3 - 4, 5.2 + k * 0.6, 10.6), (240, 240, 236), name='Blind')
add('Block', (0.2, 0.2, 14), (X3 - 5.0, 11.6, 0), (180, 180, 186), 'Metal', name='CurtainRail')
add('Block', (0.15, 9.5, 5.0), (X3 - 5.0, 6.6, -5.5), (150, 196, 220), 'Fabric', name='Curtain')
chair(X3 + 5.5, 0.0, 90, col=(120, 150, 180), name='HospChair')
add('Block', (2.0, 0.3, 2.0), (X3 + 5.5, 3.3, 5.5), (230, 230, 225), name='Side')
add('Ball', (0.6, 0.8, 0.6), (X3 + 5.5, 3.9, 5.5), (250, 120, 150), name='Flowers')
add('Block', (2.4, 0.5, 2.4), (X3, 11.9, 0), (255, 250, 240), 'Neon', name='HospLight', light={'color': [235, 245, 255], 'i': 30, 'r': 26})

out = os.path.join(here, '..', 'shared', 'maps', 'memory_town.json')
json.dump({'name': 'memory_town', 'parts': parts}, open(out, 'w'), separators=(',', ':'))
print(f'wrote {len(parts)} parts -> {os.path.normpath(out)}')
