"""Map 'snow_town' (story 10, Snowmen Come Alive) = the suburb in deep winter + interior sets away from the street.

usage: python3 tools/gen_map_snow.py  ->  shared/maps/snow_town.json
Key spots (story coordinates; actors stand at y = 0.2 + h; on a porch y = 0.8 + h):
  STREET   the road runs along X at z 0 (sidewalks z +-10.5). North fronts at z -27 (porches to z -20), south fronts at z +27
           (porches to z +20). Snow on every lawn, roof, rail and mailbox; icicles on the eaves; snowbanks along both curbs;
           snow-dusted pines; wreaths on the doors; string lights on the porches.
  REN      north cx=-12 (door x -15.36): warm cream siding, a red door with a wreath. Front lawn (Lumpy's spot) x -12, z -15.
  HOLLOWAY south cx=-12, straight across the street (door x -8.64, front at z +27, faces -Z): grey-lilac siding, every curtain
           drawn, frost on the glass, no wreath, no lights, the only chimney that never smokes (cap at (-21.5, 32.7, 33.5)).
           The door is a story prop 'holloway_door' (hinge at (-6.74, 0.8, 26.75), yaw 0, runs toward -X).
  TESS     north cx=-58 (her giant police snowman on her lawn (-58, -16)).   PATEL north cx=34 (bathrobe snowman (34, -16)).
  CHEF     south cx=-39 (chef snowman on the lawn (-39, 16)).   South cx=15: another neighbour.
  Chimneys that smoke (story fx): Ren (-3.5+... see CHIMNEYS below), every custom house except Holloway's.
  INTERIOR SETS (floor top y = 0.2):
   HALL     X1=800: Mrs. Holloway's front hall, W 26, D 30, H 15. Front wall z=-15 with the door gap x X1-2..X1+2 (to y 7.8).
            Ice on the walls, icicles from the ceiling and the light, frosty stairs up the right wall, a coat rack heaped with
            sweaters, a thermostat at 10 degrees, photos of snowmen on the left wall, the BASEMENT DOOR on the back wall
            (story prop 'cellar_door' at (X1, 0.2, 14.6) yaw 180).
   LIVING   X2=960: Ren's living room (W 34, D 24, H 12): TV spot (prop tv_melt) at (X2, 0.2, 10.2) yaw 0. Couch at (X2, z -4)
            facing +Z. Window (snowy view) on the left wall. A Christmas tree, cocoa mugs.
   BASEMENT X3=1120: the freezer basement, W 70, D 56, H 16: an ice rink (x X3-30..X3+8, z -20..20, ice top y 0.5),
            stairs down from the hall door at the back-right (top at (X3+30, 15, 26)), chest freezers and walk-in freezers
            along the walls, hat racks with hats from fifty years, a card table (X3+20, z -6), Bartholomew's corner (X3+28, z -22),
            blue strip lights and frost everywhere.
   STUDIO   X4=1280: the WEATHER 5 studio (from story 09's set): the screen on the back wall (story image), the weatherman at
            (X4-5, z 2) facing -Z.
"""
import json
import math
import os
import random

here = os.path.dirname(__file__)
base = json.load(open(os.path.join(here, '..', 'shared', 'maps', 'suburb.json')))
R = random.Random(1010)
DROP = ('Truck', 'Windshield', 'Wheel', 'Ramp', 'Box', 'Tape', 'Leaves')
NORTH_CUSTOM = (-12.0,)
SOUTH_CUSTOM = (-39.0, -12.0, 15.0)
KEEP = ('Sidewalk', 'Curb', 'Joint', 'Baseplate', 'Road', 'EdgeLine', 'LaneDash', 'Lamp', 'Zebra')
SNOW, SNOW_D, ICE = [242, 246, 252], [226, 234, 246], [196, 224, 246]


def keep(p):
    n = p.get('name', '')
    if n.startswith(DROP):
        return False
    x, z = p['pos'][0], p['pos'][2]
    for cx in NORTH_CUSTOM:
        if abs(x - cx) <= 15.6 and z < -13.2 and not n.startswith(KEEP):
            return False
    if -54 <= x <= 30 and z > 13.2 and not n.startswith(KEEP):
        return False                      # the three custom south houses (the old ones at -35 and 11 go)
    return True


parts = [p for p in base['parts'] if keep(p)]

# ---- helpers shared with story 07's map (house builder, windows, doorways, interior helpers) and story 09's interior helpers
_src = open(os.path.join(here, 'gen_map_knock.py')).read()
exec(_src[_src.index('def add('):_src.index("house(-12.0, REN_DOOR")])
exec(_src[_src.index('# ---------------------------------------------------------------- interior helpers'):_src.index("# ---------------------------------------------------------------- REN's HOUSE (X0)")])
_gold = open(os.path.join(here, 'gen_map_gold.py')).read()
exec(_gold[_gold.index('def hanging_bulb('):_gold.index("# ---- REN's BASEMENT (X1)")])


def turn_south(i0, px):
    """turn the parts added since index i0 half round about the vertical line x = px, z = 0: a north house becomes a south house
    (its front faces -Z, toward the street). Euler XYZ: R' = Ry(180) R  ->  (-rx, ry + 180, rz)."""
    for p in parts[i0:]:
        p['pos'] = [2 * px - p['pos'][0], p['pos'][1], -p['pos'][2]]
        r = p.get('rot') or [0, 0, 0]
        p['rot'] = [-r[0], r[1] + 180, r[2]]


def south_house(cx, door_x, *a, **kw):
    i0 = len(parts)
    house(cx, door_x, *a, **kw)
    turn_south(i0, cx)
    return 2 * cx - door_x                # the door's x after the turn


# ---- the houses
REN_DOOR = -15.36
house(-12.0, REN_DOOR, (236, 222, 186), WHITE, (70, 58, 54), shutter=(60, 96, 70), door=(170, 40, 40), flowers=None,
      attic=(255, 206, 130), lit=(0, 2), chimney=1, name='Ren')
add('Block', (1.6, 0.9, 0.2), (-4.0, 8.2, F + 0.2), (214, 178, 84), 'Metal', name='HouseNumber12', text={'text': '12', 'color': [30, 20, 10], 'bg': [214, 178, 84], 'face': 'Back'})

HOLL = south_house(-12.0, REN_DOOR + 6.72, (150, 146, 168), (214, 210, 222), (52, 50, 64), shutter=(70, 64, 92), door=None,
                   lit=(), chimney=1, porch=(214, 210, 222), name='Holloway')
CHEF = south_house(-39.0, -42.36, (190, 120, 96), WHITE, (60, 60, 70), shutter=(40, 60, 90), door=(40, 70, 120), flowers=None,
                   lit=(0, 1, 3), chimney=-1, name='Chef')
south_house(15.0, 11.64, (170, 196, 176), WHITE, (90, 54, 50), shutter=(120, 50, 50), door=(120, 50, 50), flowers=None,
            lit=(1, 2), chimney=1, name='Green')

# Mrs. Holloway's: every curtain drawn (the panes show thick plum curtains in folds), frost creeping over the glass
for p in [q for q in parts if q.get('name', '').startswith('HollowayWin') and q.get('mat') == 'Glass']:
    p['color'], p['mat'] = [120, 54, 86], 'Fabric'
    x, y, z = p['pos']
    w = p['size'][0]
    for k in range(5):                                                 # fold lines
        add('Block', (0.1, p['size'][1] - 0.2, 0.04), (x - w / 2 + (k + 1) * w / 6, y, z - p['size'][2] / 2 - 0.03), (60, 30, 46), 'Fabric', name='HollowayCurtainFold')
    fz = z - p['size'][2] / 2 - 0.07                                  # frost: the lower part of every pane frosted over, a jagged top edge
    add('Block', (w - 0.1, p['size'][1] * 0.34, 0.03), (x, y - p['size'][1] * 0.33, fz), (236, 244, 252), 'Snow', transp=0.12, name='HollowayFrost')
    for k in range(7):
        add('Cone', (R.uniform(0.3, 0.8), 0.4, 0.03), (x - w / 2 + (k + 0.5) * w / 7, y - p['size'][1] * 0.16 + 0.15, fz), (236, 244, 252), 'Snow', rot=(0, 0, 90), sides=4, transp=0.12, name='HollowayFrost')
for p in parts:                                                         # no lights at all on her porch
    if p.get('name') in ('HollowayPorchLight', 'HollowayTransom'):
        p['color'], p['mat'] = [70, 74, 86], 'Glass'

# ---- winter: snow on the ground, roofs, rails, mailboxes; icicles on the eaves; banks along the curbs; pines; wreaths; lights
for p in parts:
    n = p.get('name', '')
    if n == 'Baseplate':
        p['color'], p['mat'] = list(SNOW), 'Snow'
    elif n == 'Sidewalk':
        p['color'] = [204, 200, 196]
    elif n == 'Road':
        p['color'] = [78, 80, 88]


def rmat(r):
    rx, ry, rz = (math.radians(v) for v in r)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    mm = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mm(mm(Rx, Ry), Rz)


def apply(M, v):
    return [sum(M[i][k] * v[k] for k in range(3)) for i in range(3)]


roofs = [p for p in parts if p.get('shape') == 'Block' and (p.get('name', '').endswith(('Roof', 'Ridge', 'ChimneyCap')) or p.get('name', '') in ('Roof', 'Ridge', 'GarageRoof', 'PorchRoof'))]
for p in roofs:
    M = rmat(p.get('rot') or [0, 0, 0])
    up = apply(M, [0, 1, 0])
    sgn = 1 if up[1] >= 0 else -1
    sx, sy, sz = p['size']
    t = 0.45 if 'Chimney' not in p['name'] else 0.3
    off = sgn * (sy / 2 + t / 2)
    c = [p['pos'][i] + up[i] * off for i in range(3)]
    add('Block', (sx + 0.2, t, sz + 0.2), c, SNOW, 'Snow', rot=p.get('rot'), name='RoofSnow')
    if 'Ridge' in p['name'] or 'Chimney' in p['name'] or not (-90 <= p['pos'][0] <= 70):
        continue
    # icicles along the lowest edge of the top face (the eave)
    corners = []
    for ex, ez in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        v = apply(M, [ex * sx / 2, sgn * sy / 2, ez * sz / 2])
        corners.append([p['pos'][i] + v[i] for i in range(3)])
    edges = [(corners[k], corners[(k + 1) % 4]) for k in range(4)]
    a, b = min(edges, key=lambda e: e[0][1] + e[1][1])
    L = math.dist(a, b)
    if abs(a[1] - b[1]) > 0.5 or L < 4:
        continue
    n = int(L / 1.1)
    for k in range(n):
        f = (k + 0.5 + R.uniform(-0.25, 0.25)) / n
        q = [a[i] + (b[i] - a[i]) * f for i in range(3)]
        ln = R.uniform(0.4, 1.7) * (1.6 if p['name'].startswith('Holloway') else 1.0)
        add('Cone', (ln, 0.22 + 0.1 * R.random(), 0.22 + 0.1 * R.random()), (q[0], q[1] - ln / 2 - 0.05, q[2]), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='Icicle')

for p in [q for q in parts if q.get('name') in ('Mailbox', 'Rail') or q.get('name', '').endswith(('Rail', 'Mailbox', 'Sill', 'Planter'))]:
    if p.get('rot') and any(abs(v) % 180 > 1 for v in p['rot'][:1]):
        continue
    sx, sy, sz = p['size']
    add('Block', (sx + 0.06, 0.24, sz + 0.06), (p['pos'][0], p['pos'][1] + sy / 2 + 0.12, p['pos'][2]), SNOW, 'Snow', name='CapSnow')

# pines: a snow-dusted evergreen on every old tree trunk + two by each custom house
trunks = [(p['pos'][0], p['pos'][2]) for p in parts if p.get('name') == 'Trunk']
for (x, z) in trunks + [(-30.0, -16.0), (6.0, -17.0), (-30.0, 17.0), (5.0, 16.5)]:
    if not any(abs(x - tx) < 0.1 and abs(z - tz) < 0.1 for tx, tz in trunks):
        add('Cylinder', (4.0, 1.0, 1.0), (x, 2.0, z), (96, 70, 50), 'Wood', rot=(0, 0, 90), name='Trunk')
    for k, (y0, h, r) in enumerate(((3.0, 6.0, 8.4), (6.4, 5.4, 6.6), (9.6, 4.8, 4.8), (12.4, 4.2, 3.0))):
        add('Cone', (h, r, r), (x, y0 + h / 2, z), (36, 80, 56), 'Grass', rot=(0, 0, 90), sides=10, top=0.0, name='Pine')
        add('Cone', (h * 0.45, r * 0.62, r * 0.62), (x + 0.1, y0 + h * 0.62, z - 0.1), SNOW, 'Snow', rot=(0, 0, 90), sides=10, top=0.0, name='PineSnow')

# snowbanks along both curbs (gaps at driveways and walkways): long overlapping mounds, and a grey slush strip in the gutter
gaps = [(p['pos'][0], p['size'][0] / 2 + 1.0) for p in parts if p.get('name', '').endswith(('Driveway', 'Walkway')) and abs(p['pos'][2]) < 30]
for side in (-1, 1):
    x = -150.0
    while x < 150:
        if not any(abs(x - gx) < gw for gx, gw in gaps):
            add('Ball', (R.uniform(5.0, 8.0), R.uniform(0.9, 1.8), R.uniform(2.0, 2.8)), (x, 0.2, side * (13.7 + R.uniform(-0.2, 0.2))), SNOW_D, 'Snow',
                rot=(0, R.uniform(-6, 6), 0), name='SnowBank')
        x += R.uniform(2.6, 3.6)
    add('Block', (700, 0.06, 1.0), (0, 0.13, side * 7.4), [200, 204, 212], 'Snow', name='Slush')
# wreaths on the doors (not Mrs. Holloway's), string lights along the porch fascias
for p in [q for q in parts if (q.get('name') == 'Door' or q.get('name', '').endswith('Door')) and q.get('shape') == 'Block' and q['size'][1] > 6]:
    if p['name'].startswith('Holloway'):
        continue
    x, y, z = p['pos']
    fz = -1 if z > 0 else 1                    # the side toward the street
    add('Torus', (1.6, 1.6, 1.6), (x, y + 1.6, z + fz * 0.3), (40, 100, 56), 'Grass', tube=0.22, name='Wreath')
    add('Ball', (0.5, 0.36, 0.2), (x, y + 0.86, z + fz * 0.42), (210, 30, 40), 'Fabric', name='WreathBow')
LIGHTS = [(255, 70, 70), (70, 200, 90), (80, 140, 255), (255, 200, 60)]
for p in [q for q in parts if q.get('name', '').endswith('PorchFascia') and not q['name'].startswith('Holloway')]:
    x, y, z = p['pos']
    L = p['size'][0]
    for k in range(int(L / 1.0)):
        add('Ball', (0.26, 0.36, 0.26), (x - L / 2 + 0.5 + k, y - 0.42 - 0.12 * math.sin(k * 0.9) ** 2, z), LIGHTS[k % 4], 'Neon', name='StringLight')

# Lumpy's lawn: a trampled patch where he was rolled, the trail of rolled snow; kids' footprints
add('Block', (6.0, 0.06, 4.0), (-12.0, 0.03, -15.0), SNOW_D, 'Snow', name='Trampled')

CHIMNEYS = [[round(p['pos'][0], 2), round(p['pos'][1] + p['size'][1] / 2 + 0.6, 2), round(p['pos'][2], 2)]
            for p in parts if p.get('name', '').endswith('ChimneyCap') and not p['name'].startswith('Holloway')]

# ======================================================================== interior sets
# ---- MRS. HOLLOWAY's FRONT HALL (X1): freezing. Ice on the walls, icicles, frost on the stairs, sweaters, snowman photos
X1, W1, D1, H1 = 800.0, 26.0, 30.0, 15.0
PAPER1 = (176, 196, 190)
room(X1, W1, D1, H1, PAPER1, (120, 96, 76), ceil=(226, 232, 238), name='Hall', wains=(150, 160, 170))
for p in parts:
    if p.get('name') in ('HallWallB', 'HallWallL', 'HallWallR'):
        p['mat'] = 'Wallpaper'
front_wall(X1, W1, H1, PAPER1, [(-2.0, 2.0, 0.2, 7.8)], name='Hall', z=-15.0)
doorway(X1, -15.3, w=4.0, h=7.6, y0=0.2, recess=False)
add('Block', (6.0, 7.6, 0.1), (X1, 4.0, -16.2), (200, 214, 232), 'Neon', name='HallOutside')          # the bright snowy day outside the door
for side in (-1, 1):                                                              # ice sheets over the wallpaper, jagged tops
    for k in range(6):
        z0 = -13 + k * 5.0
        h = R.uniform(5.0, 9.5)
        add('Block', (0.12, h, 4.6), (X1 + side * (W1 / 2 - 0.12), 0.2 + h / 2, z0), [210, 232, 248], 'Ice', name='HallIce')
        for j in range(3):
            add('Cone', (R.uniform(0.8, 1.6), 1.2, 0.12), (X1 + side * (W1 / 2 - 0.12), 0.2 + h + 0.4, z0 - 1.6 + j * 1.6), ICE, 'Ice', rot=(0, 0, 90), sides=4, name='HallIceTip')
for k in range(60):                                                               # icicles all over the ceiling
    x, z = X1 + R.uniform(-W1 / 2 + 1, W1 / 2 - 1), R.uniform(-13, 13)
    ln = R.uniform(0.6, 2.2)
    add('Cone', (ln, 0.3, 0.3), (x, 0.2 + H1 - ln / 2, z), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='HallIcicle')
add('Lathe', (2.6, 1.0, 2.6), (X1, H1 - 0.3, -2.0), (220, 236, 250), 'Neon', profile=[[0, -0.5], [0.3, -0.45], [0.5, 0.3], [0.5, 0.5], [0, 0.5]], name='HallLight',
    light={'color': [200, 224, 255], 'i': 14, 'r': 32})                           # a cold blue-white light
for k in range(10):
    a = k * 36
    add('Cone', (1.4, 0.24, 0.24), (X1 + math.cos(math.radians(a)) * 1.1, H1 - 1.4, -2.0 + math.sin(math.radians(a)) * 1.1), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='HallLightIcicle')
for side in (-1, 1):                                                              # frost creeping out from the walls over the floor
    add('Block', (2.4, 0.03, D1 - 1), (X1 + side * (W1 / 2 - 1.2), 0.215, 0), (226, 236, 248), 'Snow', name='HallFrost')
add('Block', (W1 - 1, 0.03, 2.0), (X1, 0.215, D1 / 2 - 1.0), (226, 236, 248), 'Snow', name='HallFrost')
add('Block', (5.0, 0.06, 22.0), (X1 - 1.0, 0.23, 0.0), (120, 40, 50), 'Fabric', name='HallRunner')
add('Block', (4.2, 0.065, 21.2), (X1 - 1.0, 0.235, 0.0), (176, 150, 96), 'Fabric', name='HallRunner')
# the stairs up the right wall, every tread frosted, a banister hung with icicles
SX = X1 + W1 / 2 - 2.4
for k in range(14):
    y = 0.2 + (k + 1) * 0.95
    z = -6.0 + k * 1.3
    add('Block', (4.6, 0.4, 1.4), (SX, y - 0.2, z), (110, 76, 50), 'WoodPlanks', name='HallStair')
    add('Block', (4.4, 0.08, 1.3), (SX, y + 0.04, z), (236, 244, 252), 'Snow', name='HallStairFrost')
    add('Block', (4.6, y - 0.4, 0.2), (SX, (y - 0.4) / 2 + 0.2, z + 0.6), (90, 64, 44), 'Wood', name='HallStairRiser')
    add('Block', (0.16, 2.8, 0.16), (SX - 2.2, y + 1.4, z), (230, 226, 220), name='HallBaluster')
    add('Cone', (R.uniform(0.6, 1.4), 0.2, 0.2), (SX - 2.2, y + 2.8 - 0.2, z + 0.5), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='HallBanisterIcicle')
add('Block', (0.3, 0.3, 18.6), (SX - 2.2, 0.2 + 7.1 + 2.8, 2.45), (120, 84, 56), 'Wood', rot=(-36.2, 0, 0), name='HallBanister')
# the coat rack by the door, heaped with sweaters and scarves; a boot tray of fuzzy boots
CR = (X1 - 8.0, -12.6)
add('Cylinder', (8.0, 0.4, 0.4), (CR[0], 4.2, CR[1]), (110, 76, 50), 'Wood', rot=(0, 0, 90), name='CoatRack')
for k in range(6):
    a = k * 60
    add('Cylinder', (0.8, 0.14, 0.14), (CR[0] + math.cos(math.radians(a)) * 0.4, 7.9, CR[1] + math.sin(math.radians(a)) * 0.4), (90, 62, 40), 'Wood', rot=(0, -a, 30), name='CoatRackHook')
add('Cylinder', (0.3, 2.4, 2.4), (CR[0], 0.35, CR[1]), (110, 76, 50), 'Wood', rot=(0, 0, 90), name='CoatRackFoot')
for k, c in enumerate([(222, 168, 50), (160, 40, 64), (40, 140, 150), (150, 150, 156), (214, 40, 48), (90, 120, 70)]):
    a = k * 60                                                               # sweaters hanging off the hooks: body + two dangling sleeves
    hx, hz = CR[0] + math.cos(math.radians(a)) * 0.55, CR[1] + math.sin(math.radians(a)) * 0.55
    yy = 7.6 - (k % 3) * 0.35
    add('Block', (1.5, 2.2, 0.3), (hx, yy - 1.1, hz), c, 'Fabric', rot=(0, -a + 90, 6 * (1 if k % 2 else -1)), name='CoatRackSweater')
    for s_ in (-1, 1):
        add('Block', (0.4, 1.9, 0.3), (hx + math.cos(math.radians(a + 90)) * s_ * 0.6, yy - 1.4, hz + math.sin(math.radians(a + 90)) * s_ * 0.6), c, 'Fabric', rot=(0, -a + 90, s_ * 8), name='CoatRackSleeve')
add('Block', (0.4, 3.6, 0.1), (CR[0] + 0.3, 6.2, CR[1] - 0.4), (214, 40, 48), 'Fabric', name='CoatRackScarf')
add('Block', (4.0, 0.2, 1.6), (X1 - 4.4, 0.3, -13.6), (60, 60, 66), name='BootTray')
for k in range(3):
    add('Ball', (0.9, 1.2, 1.4), (X1 - 5.6 + k * 1.2, 0.9, -13.6), (200, 170, 140), 'Fabric', name='FuzzyBoot')
# the thermostat at 10 degrees, a box fan and a portable air conditioner blowing cold
add('Block', (1.4, 1.8, 0.2), (X1 - 4.0, 5.8, -14.9), (236, 236, 230), name='Thermostat', text={'text': '10°', 'color': [30, 120, 200], 'bg': [236, 236, 230], 'face': 'Back'})
add('Block', (3.0, 3.6, 2.2), (X1 + 8.0, 2.0, -12.6), (236, 238, 240), name='AirCon')
add('Block', (2.6, 0.6, 0.1), (X1 + 8.0, 3.0, -13.75), (90, 140, 200), 'Neon', name='AirConVent')
add('Block', (2.6, 0.5, 0.1), (X1 + 8.0, 1.6, -13.75), (60, 64, 70), name='AirConPanel', text={'text': 'MAX COLD', 'color': [120, 200, 255], 'bg': [60, 64, 70], 'face': 'Front'})
# photos down the left wall: her with a snowman, every winter (story pictures in stories/10_snowmen/assets/)
for k in range(5):
    z = -10.0 + k * 4.6
    add('Block', (0.12, 2.6, 3.2), (X1 - W1 / 2 + 0.25, 7.6, z), (96, 64, 40), 'Wood', name='HallPhotoFrame')
    add('Block', (0.04, 2.2, 2.8), (X1 - W1 / 2 + 0.33, 7.6, z), (220, 210, 190), name='HallPhoto',
        text={'text': '', 'image': f'/stories/10_snowmen/assets/photo_{k}.jpg', 'bg': [220, 210, 190], 'face': 'Right'})
# a frozen houseplant, a side table with a cold cup of tea, a mirror white with frost
add('Cylinder', (1.4, 1.4, 1.4), (X1 - 10.5, 0.9, 12.5), (170, 90, 60), 'Concrete', rot=(0, 0, 90), name='HallPot')
for k in range(7):
    a = k * 51
    add('Cone', (2.4, 0.5, 0.2), (X1 - 10.5 + math.cos(math.radians(a)) * 0.4, 2.6, 12.5 + math.sin(math.radians(a)) * 0.4), (150, 200, 210), 'Ice', rot=(0, a, 70), sides=4, name='HallFrozenLeaf')
add('Block', (3.0, 0.3, 1.8), (X1 - 10.6, 3.0, 4.0), (110, 76, 50), 'Wood', name='HallTable')
for dx in (-1.2, 1.2):
    for dz in (-0.7, 0.7):
        add('Block', (0.2, 2.8, 0.2), (X1 - 10.6 + dx, 1.6, 4.0 + dz), (90, 62, 40), 'Wood', name='HallTableLeg')
add('Block', (0.12, 4.0, 3.0), (X1 - W1 / 2 + 0.25, 7.6, 4.0), (200, 214, 230), 'Glass', name='HallMirror')
add('Block', (0.06, 3.6, 2.6), (X1 - W1 / 2 + 0.33, 7.6, 4.0), (236, 244, 252), 'Snow', name='HallMirrorFrost', transp=0.35)
# the basement door's sign
add('Block', (3.0, 1.0, 0.1), (X1, 9.6, D1 / 2 - 0.1), (230, 236, 244), name='CellarSign', text={'text': 'KEEP COLD', 'color': [30, 90, 170], 'bg': [230, 236, 244], 'face': 'Front'})

# ---- REN's LIVING ROOM (X2): story 09's living room, in winter (snowy window, a Christmas tree, cocoa)
exec(_gold[_gold.index("# ---- the LIVING ROOM (X2)"):_gold.index("# ---- LEO's ROOM (X3)")])
for p in parts:
    n = p.get('name', '')
    if n == 'LivingWinSky':
        p['color'] = [200, 214, 232]
    elif n == 'LivingWinTree':
        p['color'], p['mat'] = list(SNOW), 'Snow'
    elif n == 'LivingWinHouse':
        p['color'] = [150, 146, 168]                      # Mrs. Holloway's house across the street
    elif n == 'LivingWinRoof':
        p['color'], p['mat'] = list(SNOW), 'Snow'
TX2, TZ2 = X2 + 13.0, 8.0                                                       # the Christmas tree in the back-right corner
add('Cylinder', (1.6, 1.4, 1.4), (TX2, 1.0, TZ2), (180, 40, 40), 'Fabric', rot=(0, 0, 90), name='XmasStand')
for k, (y0, h, r) in enumerate(((1.6, 3.4, 5.6), (3.8, 3.0, 4.4), (5.8, 2.8, 3.2), (7.6, 2.4, 2.0))):
    add('Cone', (h, r, r), (TX2, y0 + h / 2, TZ2), (36, 96, 56), 'Grass', rot=(0, 0, 90), sides=10, name='XmasTree')
for k in range(26):
    y = 2.2 + k * 0.28
    rr = 2.6 * (1 - (y - 1.6) / 8.6) + 0.1
    a = k * 137
    add('Ball', (0.36, 0.36, 0.36), (TX2 + math.cos(math.radians(a)) * rr, y, TZ2 + math.sin(math.radians(a)) * rr), LIGHTS[k % 4], 'Neon' if k % 3 == 0 else 'Shiny', name='XmasBauble')
add('Hex', (0.2, 1.0, 1.0), (TX2, 10.3, TZ2), (255, 214, 80), 'Neon', rot=(0, 90, 0), name='XmasStar', light={'color': [255, 220, 150], 'i': 6, 'r': 10})
for k, c in enumerate([(200, 40, 50), (40, 120, 200), (240, 200, 60)]):
    add('Block', (1.4, 1.0, 1.4), (TX2 - 2.0 + k * 1.6, 0.7, TZ2 - 3.0 + (k % 2) * 0.8), c, 'Fabric', rot=(0, k * 20, 0), name='XmasGift')

# ---- the FREEZER BASEMENT (X3)
X3, W3, D3, H3 = 1120.0, 70.0, 56.0, 16.0
room(X3, W3, D3, H3, (170, 190, 210), (120, 130, 140), ceil=(150, 164, 180), name='Cellar', fmat='Concrete')
front_wall(X3, W3, H3, (170, 190, 210), [], name='Cellar', z=-D3 / 2)
for p in parts:
    if p.get('name', '').startswith('Cellar') and p.get('name', '').startswith(('CellarWall',)):
        p['mat'] = 'Concrete'
# the rink: a raised ice sheet with boards round it
RX0, RX1, RZ0, RZ1 = X3 - 30.0, X3 + 8.0, -20.0, 20.0
add('Block', (RX1 - RX0, 0.3, RZ1 - RZ0), ((RX0 + RX1) / 2, 0.35, (RZ0 + RZ1) / 2), [214, 234, 248], 'Ice', name='Rink')
for k in range(6):                                                              # skate scratches
    add('Block', (R.uniform(6, 14), 0.02, 0.06), (R.uniform(RX0 + 6, RX1 - 6), 0.51, R.uniform(RZ0 + 3, RZ1 - 3)), (240, 248, 255), rot=(0, R.uniform(-60, 60), 0), name='RinkScratch')
add('Block', (0.2, 0.02, RZ1 - RZ0 - 0.4), ((RX0 + RX1) / 2, 0.51, 0), (200, 40, 50), name='RinkLine')
add('Torus', (6.0, 6.0, 6.0), ((RX0 + RX1) / 2, 0.52, 0), (60, 110, 200), rot=(90, 0, 0), tube=0.02, name='RinkCircle')
for (x0, x1, z0, z1) in ((RX0, RX1, RZ0, RZ0), (RX0, RX1, RZ1, RZ1), (RX0, RX0, RZ0, RZ1), (RX1, RX1, RZ0, RZ1)):
    L = max(abs(x1 - x0), abs(z1 - z0))
    sz = (L + 0.4, 1.6, 0.3) if z0 == z1 else (0.3, 1.6, L + 0.4)
    add('Block', sz, ((x0 + x1) / 2, 1.0, (z0 + z1) / 2), (240, 240, 244), name='RinkBoard')
    add('Block', (sz[0] + 0.1, 0.24, sz[2] + 0.1), ((x0 + x1) / 2, 1.9, (z0 + z1) / 2), (40, 90, 170), name='RinkBoardCap')
# freezers: a row of white chest freezers along the left wall, two walk-in freezer doors on the back wall, humming
for k in range(8):
    z = -24 + k * 6.2
    add('Block', (4.0, 3.4, 5.6), (X3 - W3 / 2 + 2.4, 1.9, z), (236, 238, 240), name='ChestFreezer')
    add('Block', (4.1, 0.3, 5.7), (X3 - W3 / 2 + 2.4, 3.7, z), (210, 214, 220), name='ChestFreezerLid')
    add('Block', (0.2, 0.3, 2.4), (X3 - W3 / 2 + 4.45, 3.0, z), (150, 150, 156), 'Metal', name='ChestFreezerHandle')
    add('Ball', (0.2, 0.2, 0.06), (X3 - W3 / 2 + 4.45, 2.2, z + 2.2), (60, 220, 90), 'Neon', name='FreezerLamp')
for x in (X3 - 14.0, X3 + 2.0):
    add('Block', (8.0, 11.0, 1.0), (x, 5.7, D3 / 2 - 0.6), (214, 220, 228), 'DiamondPlate', name='WalkIn')
    add('Block', (5.0, 8.4, 0.2), (x, 4.4, D3 / 2 - 1.2), (236, 240, 246), 'Metal', name='WalkInDoor')
    add('Block', (0.4, 2.6, 0.5), (x + 1.8, 4.4, D3 / 2 - 1.5), (150, 150, 156), 'Metal', name='WalkInHandle')
    add('Block', (3.0, 0.9, 0.1), (x, 9.6, D3 / 2 - 1.15), (30, 90, 170), name='WalkInSign', text={'text': '-20°', 'color': [255, 255, 255], 'bg': [30, 90, 170], 'face': 'Front'})
# the stairs down from the hall door (back right), frosted
for k in range(16):
    y = H3 - 0.2 - (k + 1) * 0.92
    add('Block', (5.0, 0.4, 1.5), (X3 + W3 / 2 - 3.0, y, D3 / 2 - 1.0 - k * 1.4), (110, 80, 56), 'WoodPlanks', name='CellarStair')
    add('Block', (4.8, 0.06, 1.4), (X3 + W3 / 2 - 3.0, y + 0.23, D3 / 2 - 1.0 - k * 1.4), (236, 244, 252), 'Snow', name='CellarStairFrost')
add('Block', (5.0, 0.4, 4.0), (X3 + W3 / 2 - 3.0, H3 - 0.4, D3 / 2 - 1.0 + 1.6), (110, 80, 56), 'WoodPlanks', name='CellarLanding')
add('Block', (4.4, 7.6, 0.2), (X3 + W3 / 2 - 3.0, H3 + 3.6, D3 / 2 + 0.05), (255, 230, 180), 'Neon', name='CellarDoorGlow')
# hat racks: hats from fifty years (top hats, bowlers, a cloche, a fedora, a coonskin, bobble hats)
HATS = [((30, 30, 34), 'top'), ((60, 46, 36), 'bowler'), ((140, 40, 60), 'cloche'), ((90, 80, 70), 'fedora'), ((200, 60, 60), 'bobble'),
        ((40, 90, 160), 'bobble'), ((110, 80, 40), 'fedora'), ((30, 30, 34), 'bowler')]
for r in range(2):
    zr = -10.0 + r * 16.0
    xr = X3 + W3 / 2 - 0.6
    add('Block', (0.3, 0.3, 12.0), (xr - 0.4, 6.0 + r * 0.0, zr), (110, 76, 50), 'Wood', name='HatShelf')
    for k, (c, kind) in enumerate(HATS):
        z = zr - 5.2 + k * 1.5
        y = 6.2
        if kind == 'top':
            add('Cylinder', (1.2, 0.9, 0.9), (xr - 0.9, y + 0.6, z), c, 'Fabric', rot=(0, 0, 90), name='Hat')
            add('Cylinder', (0.08, 1.4, 1.4), (xr - 0.9, y + 0.04, z), c, 'Fabric', rot=(0, 0, 90), name='Hat')
        elif kind == 'bowler':
            add('Ball', (1.0, 0.9, 1.0), (xr - 0.9, y + 0.2, z), c, 'Fabric', name='Hat')
            add('Cylinder', (0.08, 1.4, 1.4), (xr - 0.9, y + 0.04, z), c, 'Fabric', rot=(0, 0, 90), name='Hat')
        elif kind == 'cloche':
            add('Ball', (1.2, 1.0, 1.2), (xr - 0.9, y + 0.3, z), c, 'Fabric', name='Hat')
            add('Torus', (1.0, 1.0, 1.0), (xr - 0.9, y + 0.2, z), (220, 200, 120), 'Fabric', rot=(90, 0, 0), tube=0.05, name='Hat')
        elif kind == 'fedora':
            add('Cylinder', (0.8, 1.0, 1.0), (xr - 0.9, y + 0.44, z), c, 'Fabric', rot=(0, 0, 90), name='Hat')
            add('Cylinder', (0.08, 1.5, 1.5), (xr - 0.9, y + 0.04, z), c, 'Fabric', rot=(0, 0, 90), name='Hat')
            add('Cylinder', (0.16, 1.02, 1.02), (xr - 0.9, y + 0.2, z), (30, 30, 34), 'Fabric', rot=(0, 0, 90), name='Hat')
        else:
            add('Ball', (1.0, 1.1, 1.0), (xr - 0.9, y + 0.3, z), c, 'Fabric', name='Hat')
            add('Ball', (0.46, 0.46, 0.46), (xr - 0.9, y + 0.98, z), (250, 250, 250), 'Fabric', name='Hat')
# the card table where snowmen play (cards on story props), four stools
CT = (X3 + 20.0, -6.0)
add('Cylinder', (0.3, 5.0, 5.0), (CT[0], 2.6, CT[1]), (40, 110, 70), 'Fabric', rot=(0, 0, 90), name='CardTable')
add('Cylinder', (2.3, 0.6, 0.6), (CT[0], 1.3, CT[1]), (60, 50, 40), 'Wood', rot=(0, 0, 90), name='CardTableLeg')
for k in range(4):
    a = k * 90 + 45
    add('Cylinder', (0.3, 1.8, 1.8), (CT[0] + math.cos(math.radians(a)) * 3.6, 1.4, CT[1] + math.sin(math.radians(a)) * 3.6), (130, 90, 60), 'Wood', rot=(0, 0, 90), name='Stool')
# Bartholomew's corner: a little rug, a tiny armchair of packed snow, a lamp
BC = (X3 + 28.0, -22.0)
add('Lathe', (5.0, 0.06, 5.0), (BC[0], 0.23, BC[1]), (150, 40, 50), 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], name='BarthRug')
lamp(BC[0] + 3.0, 4.6, BC[1] - 1.6, col=(200, 220, 255), i=6, r=10, name='BarthLamp')
add('Cylinder', (4.2, 0.2, 0.2), (BC[0] + 3.0, 2.3, BC[1] - 1.6), (60, 60, 66), 'Metal', rot=(0, 0, 90), name='BarthLampPole')
# cold blue strip lights on the ceiling, frost on the walls, fog banks low on the floor
for k in range(5):
    add('Block', (W3 - 6, 0.3, 0.6), (X3, H3 - 0.1, -20 + k * 10), (200, 226, 255), 'Neon', name='CellarStrip', light={'color': [190, 214, 255], 'i': 12, 'r': 34})
for side in (-1, 1):
    for k in range(12):
        z = -D3 / 2 + 2.5 + k * 4.6
        h = R.uniform(2.5, 5.5)
        add('Block', (0.12, h, 4.4), (X3 + side * (W3 / 2 - 0.08), 0.2 + h / 2, z), [210, 232, 248], 'Ice', name='CellarIce')
for k in range(90):
    side = k % 4
    if side < 2:
        x, z = X3 + (-1 if side == 0 else 1) * (W3 / 2 - 0.6), R.uniform(-D3 / 2 + 1, D3 / 2 - 1)
    else:
        x, z = X3 + R.uniform(-W3 / 2 + 1, W3 / 2 - 1), (-1 if side == 2 else 1) * (D3 / 2 - 0.6)
    ln = R.uniform(0.8, 2.6)
    add('Cone', (ln, 0.4, 0.4), (x, 0.2 + H3 - ln / 2, z), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='CellarIcicle')

# ---- the WEATHER STUDIO (X4): story 09's set with its own screen
exec(_gold[_gold.index("# ---- the WEATHER 9 STUDIO (X4)"):_gold.index("# ---- the TOWN SQUARE (X5)")])
for p in parts:
    if p.get('name') == 'StudioScreen':
        p['text']['image'] = '/stories/10_snowmen/assets/forecast_melt.jpg'
        p['color'] = p['text']['bg'] = [220, 120, 40]
    if p.get('name') == 'StudioLogo':
        p['text']['text'] = 'WEATHER 5'

out = os.path.join(here, '..', 'shared', 'maps', 'snow_town.json')
import sys as _sys; _sys.path.insert(0, here)
from zfight_fix import fix_zfighting
_n = fix_zfighting(parts, verbose=False)
json.dump({'name': 'snow_town', 'parts': parts, 'chimneys': CHIMNEYS}, open(out, 'w'))
print(f'snow_town: {len(parts)} parts, z-fight fix pushed {_n}, chimneys {CHIMNEYS}, Holloway door x {HOLL:.2f}, chef door x {CHEF:.2f}')
