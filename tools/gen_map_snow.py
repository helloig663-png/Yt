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
    if abs(x) < 176 and abs(z) > 13.2 and not n.startswith(KEEP):
        return False                      # every old house in sight is rebuilt below in one of five designs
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


def drifts(cx, W, D, front=F, skip=()):
    """snow drifted against the walls (front and both sides) and a few snowy bushes; skip = x ranges kept clear (doors, steps)"""
    x = cx - W / 2 + 1.2
    while x < cx + W / 2 - 1.0:
        if not any(a <= x <= b for a, b in skip):
            add('Ball', (R.uniform(2.6, 4.2), R.uniform(1.0, 1.8), R.uniform(1.6, 2.4)), (x, 0.25, front + 0.9), SNOW_D, 'Snow', name='Drift')
        x += R.uniform(1.8, 2.6)
    for s_ in (-1, 1):
        z = front - 1.0
        while z > front - D + 1.0:
            add('Ball', (R.uniform(1.6, 2.4), R.uniform(1.0, 1.8), R.uniform(2.6, 4.2)), (cx + s_ * (W / 2 + 0.9), 0.25, z), SNOW_D, 'Snow', name='Drift')
            z -= R.uniform(1.8, 2.6)


def bush(x, z, s=2.4):
    add('Ball', (s, s * 0.8, s), (x, s * 0.36, z), (40, 86, 56), 'Grass', name='Bush')
    add('Ball', (s * 0.86, s * 0.42, s * 0.86), (x, s * 0.62, z), SNOW, 'Snow', name='BushSnow')


def pine(x, z, k=1.0):
    add('Cylinder', (3.0 * k, 0.9 * k, 0.9 * k), (x, 1.5 * k, z), (96, 70, 50), 'Wood', rot=(0, 0, 90), name='Trunk')
    for j, (y0, h, r) in enumerate(((2.4, 6.0, 8.4), (5.8, 5.4, 6.6), (9.0, 4.8, 4.8), (11.8, 4.2, 3.0))):
        add('Cone', (h * k, r * k, r * k), (x, (y0 + h / 2) * k, z), (36, 80, 56), 'Grass', rot=(0, 0, 90), sides=10, top=0.0, name='Pine')
        add('Cone', (h * 0.5 * k, r * 0.66 * k, r * 0.66 * k), (x + 0.1, (y0 + h * 0.6) * k, z - 0.1), SNOW, 'Snow', rot=(0, 0, 90), sides=10, top=0.0, name='PineSnow')


def mailbox(x, z, col):
    add('Block', (0.4, 3.2, 0.4), (x, 1.6, z), (110, 80, 54), 'Wood', name='MailPost')
    add('Block', (1.2, 1.1, 1.8), (x, 3.6, z), col, 'Metal', name='Mailbox')
    add('Cylinder', (1.8, 1.2, 1.2), (x, 4.15, z), col, 'Metal', rot=(0, 90, 0), name='MailboxTop')


def walls(cx, W, D, yT, col, mat, name):
    zc = F - D / 2
    add('Block', (W + 1, 0.8, D + 1), (cx, 0.4, zc), (150, 146, 140), 'Concrete', name=name + 'Foundation')
    add('Block', (W, yT - 0.8, D), (cx, (yT + 0.8) / 2, zc), col, mat, name=name + 'Walls')
    return zc


def door_block(dx, col, trim, y0=0.8, arch=False, name='D'):
    for s_ in (-1, 1):
        add('Block', (0.5, 8.0, 0.5), (dx + s_ * 2.2, y0 + 4.0, F + 0.1), trim, name=name + 'DoorJamb')
    add('Block', (3.8, 7.3, 0.3), (dx, y0 + 3.65, F + 0.15), col, 'Wood', name=name + 'Door')
    for (yy, hh) in ((y0 + 1.4, 2.4), (y0 + 5.1, 2.6)):
        for s_ in (-1, 1):
            add('Block', (1.3, hh, 0.08), (dx + s_ * 0.85, yy, F + 0.33), [max(0, c - 25) for c in col], 'Wood', name=name + 'DoorPanel')
    add('Ball', (0.34, 0.34, 0.3), (dx + 1.45, y0 + 3.5, F + 0.4), (214, 178, 84), 'Metal', name=name + 'Knob')
    if arch:
        add('Cylinder', (0.5, 4.6, 4.6), (dx, y0 + 7.6, F + 0.1), trim, rot=(0, 90, 0), name=name + 'DoorArch')
        add('Cylinder', (0.55, 3.8, 3.8), (dx, y0 + 7.4, F + 0.16), col, 'Wood', rot=(0, 90, 0), name=name + 'DoorArchFill')
    else:
        add('Block', (5.2, 0.6, 0.5), (dx, y0 + 8.2, F + 0.1), trim, name=name + 'DoorHead')
    add('Block', (5.0, 0.55, 1.6), (dx, 0.28, F + 0.9), (150, 146, 140), 'Concrete', name=name + 'Step')
    add('Block', (3.6, 0.4, 11.0), (dx, 0.01, F + 7.0), (170, 166, 160), 'Concrete', name=name + 'Walkway')


def colonial(cx, door_x, col, mat, trim, roof, shutter, door, lit=(), name='Colonial', W=30.0, D=16.0):
    """two storeys, side-gabled (the ridge runs along the street), a door under a pediment portico, five windows up, four down,
    a chimney at each end"""
    yT, rise = 18.0, 7.0
    zc = walls(cx, W, D, yT, col, mat, name)
    add('Block', (W + 0.4, 0.5, 0.35), (cx, 10.0, F + 0.1), trim, name=name + 'Band')
    for s_ in (-1, 1):
        for zz in (F, F - D):
            add('Block', (0.6, yT - 0.8, 0.6), (cx + s_ * W / 2, (yT + 0.8) / 2, zz), trim, name=name + 'Corner')
    ang = math.degrees(math.atan2(rise, D / 2))
    L = math.hypot(D / 2, rise) + 1.4
    for s_ in (1, -1):                                              # front slab (s=1) slopes down toward +Z, back slab toward -Z
        add('Block', (W + 2.0, 0.6, L), (cx, yT + rise / 2 + 0.3, zc + s_ * D / 4), roof, 'RoofShingles', rot=(s_ * ang, 0, 0), name=name + 'Roof')
    add('Block', (W + 2.2, 0.6, 1.0), (cx, yT + rise + 0.5, zc), [max(0, c - 15) for c in roof], 'RoofShingles', name=name + 'Ridge')
    for s_ in (-1, 1):                                              # gable ends
        add('Wedge', (0.4, rise, D / 2), (cx + s_ * W / 2, yT + rise / 2, zc + D / 4), col, mat, rot=(0, 180, 0), name=name + 'Gable')
        add('Wedge', (0.4, rise, D / 2), (cx + s_ * W / 2, yT + rise / 2, zc - D / 4), col, mat, rot=(0, 0, 0), name=name + 'Gable')
        chx = cx + s_ * (W / 2 - 1.6)
        add('Block', (2.6, 12.0, 2.6), (chx, yT + 5.0, zc), (150, 70, 56), 'Brick', name=name + 'Chimney')
        add('Block', (3.0, 0.5, 3.0), (chx, yT + 11.2, zc), (110, 106, 100), 'Concrete', name=name + 'ChimneyCap')
    add('Block', (W + 2.0, 0.6, 0.4), (cx, yT - 0.1, F + 1.6), trim, name=name + 'Fascia')
    lw = [k in lit for k in range(9)]
    for k, x in enumerate((cx - 11, cx - 5.5, cx + 5.5, cx + 11)):
        if abs(x - door_x) > 4.5:
            win(x, 5.4, 3.6, 4.6, trim, shutter, None, lit=(255, 214, 150) if lw[k] else None, name=name + 'WinD')
    for k, x in enumerate((cx - 11, cx - 5.5, cx, cx + 5.5, cx + 11)):
        win(x, 14.0, 3.4, 4.2, trim, shutter, None, lit=(255, 214, 150) if lw[4 + k] else None, name=name + 'WinU')
    door_block(door_x, door, trim, y0=0.8, name=name)
    for s_ in (-1, 1):                                              # the portico: two columns and a pediment
        add('Block', (0.7, 8.6, 0.7), (door_x + s_ * 2.8, 4.7, F + 3.2), trim, name=name + 'Column')
    add('Block', (7.2, 0.5, 3.8), (door_x, 9.2, F + 1.8), trim, name=name + 'PorchRoof')
    add('Wedge', (3.6, 1.6, 0.4), (door_x - 1.8, 10.2, F + 3.6), trim, rot=(0, 90, 0), name=name + 'Pediment')
    add('Wedge', (3.6, 1.6, 0.4), (door_x + 1.8, 10.2, F + 3.6), trim, rot=(0, -90, 0), name=name + 'Pediment')
    add('Block', (6.0, 0.8, 3.6), (door_x, 0.4, F + 1.8), (150, 146, 140), 'Concrete', name=name + 'Stoop')
    drifts(cx, W, D, skip=[(door_x - 3.6, door_x + 3.6)])
    for x in (cx - 8.5, cx + 8.5):
        bush(x if abs(x - door_x) > 4 else x + 3, F + 2.6)
    return zc


def bungalow(cx, door_x, col, trim, roof, door, stone=(150, 140, 130), lit=(), name='Bungalow', W=26.0, D=18.0, garage=1):
    """one storey: a stone base and siding, a big picture window, a hipped roof (a four-sided pyramid), a little gabled porch,
    an attached garage on one side"""
    yT = 10.0
    zc = walls(cx, W, D, yT, col, 'WoodPlanks', name)
    add('Block', (W + 0.3, 3.0, D + 0.3), (cx, 2.1, zc), stone, 'Cobblestone', name=name + 'Stone')
    add('Block', (W + 0.6, 0.4, D + 0.6), (cx, 3.7, zc), trim, name=name + 'StoneCap')
    hs = 1 / math.sqrt(2)
    add('Lathe', ((W + 3.0) / hs, 6.5, (D + 3.0) / hs), (cx, yT + 3.25, zc), roof, 'RoofShingles', profile=[[0, -0.5], [0.5, -0.5], [0, 0.5]], seg=4, phi=[45, 360],
        name=name + 'HipRoof')
    add('Lathe', ((W + 3.3) / hs, 6.5, (D + 3.3) / hs), (cx, yT + 3.6, zc), SNOW, 'Snow', profile=[[0, -0.5], [0.5, -0.5], [0, 0.5]], seg=4, phi=[45, 360],
        name=name + 'HipSnow')
    chx = cx + W / 4                                                # a brick chimney up through the hip roof
    add('Block', (2.4, 12.0, 2.4), (chx, yT + 5.0, zc - 2.0), (150, 70, 56), 'Brick', name=name + 'Chimney')
    add('Block', (2.8, 0.5, 2.8), (chx, yT + 11.2, zc - 2.0), (110, 106, 100), 'Concrete', name=name + 'ChimneyCap')
    add('Block', (W + 3.0, 0.5, 0.4), (cx, yT - 0.1, F + 1.5), trim, name=name + 'Fascia')
    for k in range(int((W + 2) / 1.1)):                             # icicles along the front eave
        ln = R.uniform(0.4, 1.6)
        add('Cone', (ln, 0.26, 0.26), (cx - W / 2 - 1 + 0.55 + k * 1.1, yT - 0.4 - ln / 2, F + 1.5), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='Icicle')
    px = cx - 6.0 if door_x > cx else cx + 6.0                     # the picture window: three panes
    for k, dx in enumerate((-3.2, 0.0, 3.2)):
        win(px + dx, 6.0, 2.8, 4.4 if k != 1 else 4.8, trim, None, None, lit=(255, 214, 150) if 0 in lit else None, name=name + 'WinD')
    win(door_x + (4.6 if door_x > cx else -4.6), 6.0, 2.4, 3.6, trim, None, None, lit=(255, 214, 150) if 1 in lit else None, name=name + 'WinD')
    door_block(door_x, door, trim, y0=0.8, name=name)
    for s_ in (-1, 1):                                              # the little porch: posts, a gabled roof
        add('Block', (0.6, 8.8, 0.6), (door_x + s_ * 3.0, 4.8, F + 4.6), trim, name=name + 'Column')
    rise = 2.4
    for s_ in (-1, 1):
        add('Block', (4.4, 0.4, 5.6), (door_x + s_ * 1.8, 9.8 + rise / 2, F + 2.6), roof, 'RoofShingles', rot=(0, 0, -s_ * math.degrees(math.atan2(rise, 3.4))), name=name + 'PorchRoof')
    add('Block', (7.0, 0.8, 5.0), (door_x, 0.4, F + 2.6), (150, 146, 140), 'Concrete', name=name + 'Stoop')
    if garage:
        gx = cx + garage * (W / 2 + 6.5)
        add('Block', (13.0, 9.0, 14.0), (gx, 4.5, F - 7.0), col, 'WoodPlanks', name=name + 'Garage')
        add('Block', (14.0, 0.6, 15.4), (gx, 9.3, F - 6.6), roof, 'RoofShingles', rot=(-4, 0, 0), name=name + 'GarageRoof')
        add('Block', (10.0, 7.0, 0.2), (gx, 3.7, F + 0.05), (236, 236, 230), name=name + 'GarageDoor')
        for k in range(5):
            add('Block', (9.8, 0.1, 0.1), (gx, 1.0 + k * 1.4, F + 0.18), (200, 200, 196), name=name + 'GarageLine')
        add('Block', (10.0, 0.4, 13.0), (gx, 0.01, F + 6.5), (176, 170, 160), 'Concrete', name=name + 'Driveway')
        for s_ in (-1, 1):                                          # tyre tracks in the snow on the driveway
            add('Block', (1.0, 0.05, 13.0), (gx + s_ * 2.6, 0.23, F + 6.5), (130, 130, 136), 'Concrete', name=name + 'Track')
    drifts(cx, W, D, skip=[(door_x - 3.8, door_x + 3.8)])
    bush(px - 6.0, F + 2.2), bush(px + 6.0, F + 2.2)
    return zc


def cottage(cx, door_x, col, beam, roof, door, stone=(140, 130, 120), lit=(), name='Cottage', W=22.0, D=16.0):
    """a storybook Tudor cottage: cream stucco with dark timber beams, a steep front gable with deep eaves, a stone chimney on the
    front corner, a round-topped door, small windows with snowy flower boxes"""
    yT, rise = 12.0, 11.0
    zc = walls(cx, W, D, yT, col, 'Concrete', name)
    for x in (cx - W / 2 + 0.3, cx - W / 4, cx + W / 4, cx + W / 2 - 0.3):   # timber posts and a mid rail
        add('Block', (0.5, yT - 0.8, 0.2), (x, (yT + 0.8) / 2, F + 0.08), beam, 'Wood', name=name + 'Beam')
    add('Block', (W, 0.5, 0.2), (cx, 6.2, F + 0.08), beam, 'Wood', name=name + 'Beam')
    half = W / 2
    ang = math.degrees(math.atan2(rise, half))
    for zz in (F, F - D):
        add('Wedge', (0.4, rise, half), (cx - half / 2, yT + rise / 2, zz), col, 'Concrete', rot=(0, 90, 0), name=name + 'Gable')
        add('Wedge', (0.4, rise, half), (cx + half / 2, yT + rise / 2, zz), col, 'Concrete', rot=(0, -90, 0), name=name + 'Gable')
    for k in range(5):                                              # half-timbering on the front gable
        x = cx - half + (k + 0.5) * W / 5
        hgt = rise * (1 - abs(x - cx) / half) - 0.6
        if hgt > 0.8:
            add('Block', (0.4, hgt, 0.2), (x, yT + hgt / 2, F + 0.24), beam, 'Wood', name=name + 'GableBeam')
    for s_ in (-1, 1):
        add('Block', (math.hypot(half, rise) - 1.0, 0.4, 0.2), (cx + s_ * half / 2, yT + rise / 2 - 0.3, F + 0.26), beam, 'Wood', rot=(0, 0, -s_ * ang), name=name + 'GableBeam')
    L = math.hypot(half, rise) + 2.2
    for s_ in (-1, 1):
        add('Block', (L, 0.7, D + 3.4), (cx + s_ * half / 2, yT + rise / 2 + 0.4, zc), roof, 'RoofShingles', rot=(0, 0, -s_ * ang), name=name + 'Roof')
    add('Block', (1.0, 0.7, D + 3.6), (cx, yT + rise + 0.7, zc), [max(0, c - 15) for c in roof], 'RoofShingles', name=name + 'Ridge')
    chx = cx + W / 2 + 1.0                                          # the stone chimney up the front corner
    add('Block', (2.8, yT + rise + 3.0, 2.8), (chx, (yT + rise + 3.0) / 2, F - 4.0), stone, 'Cobblestone', name=name + 'Chimney')
    add('Block', (3.2, 0.5, 3.2), (chx, yT + rise + 3.2, F - 4.0), (110, 106, 100), 'Concrete', name=name + 'ChimneyCap')
    for k, x in enumerate((door_x - 5.0 if door_x > cx else door_x + 5.0, door_x + 9.0 if door_x < cx else door_x - 9.0)):
        win(x, 4.6, 2.8, 3.2, beam, None, [(230, 60, 60)], lit=(255, 214, 150) if k in lit else None, name=name + 'WinD')
    win(cx, yT + 3.6, 2.6, 3.0, beam, None, None, lit=(255, 214, 150) if 2 in lit else None, name=name + 'WinU')
    door_block(door_x, door, beam, y0=0.8, arch=True, name=name)
    drifts(cx, W, D, skip=[(door_x - 3.2, door_x + 3.2)])
    bush(cx - W / 2 + 2.0, F + 2.4)
    return zc


def victorian(cx, door_x, col, trim, roof, shutter, name='Victorian', turret=-1, **kw):
    """the gable house with a round turret and a stepped spire on one corner, crooked shutters, a widow's walk rail"""
    house(cx, door_x, col, trim, roof, shutter=shutter, tilt=5, porch=trim, name=name, **kw)
    TX, TZ = cx + turret * 11.0, F - 2.5
    add('Cylinder', (24.0, 7.2, 7.2), (TX, 12.8, TZ), [max(0, c - 10) for c in col], 'WoodPlanks', rot=(0, 0, 90), name=name + 'Turret')
    add('Cylinder', (0.6, 8.2, 8.2), (TX, 25.0, TZ), trim, rot=(0, 0, 90), name=name + 'TurretRim')
    add('Cone', (9.0, 8.6, 8.6), (TX, 25.3 + 4.5, TZ), roof, 'RoofShingles', rot=(0, 0, 90), sides=16, top=0.0, name=name + 'TurretSpire')
    add('Cone', (7.4, 7.3, 7.3), (TX, 30.75, TZ), SNOW, 'Snow', rot=(0, 0, 90), sides=16, top=0.0, name=name + 'SpireSnow')
    y = 34.3
    for yy in (6.0, 15.0):
        add('Block', (2.2, 3.6, 0.3), (TX, yy, TZ + 3.6), (56, 72, 96), 'Glass', name=name + 'TurretWin')
        add('Block', (2.8, 4.2, 0.2), (TX, yy, TZ + 3.5), trim, name=name + 'TurretWinTrim')
    drifts(cx, 26.0, 17.0, front=F + 7.0, skip=[(door_x - 3.2, door_x + 3.2)])


# ---- the street: five designs, never the same twice in a row
REN_DOOR = -15.36
WARM = (255, 214, 150)
# north side (fronts at z -27)
cottage(-150.0, -150.0, (236, 226, 204), (70, 50, 36), (60, 56, 60), (60, 90, 60), lit=(0, 2), name='NCot')
colonial(-104.0, -104.0, (170, 76, 60), 'Brick', WHITE, (50, 52, 60), (30, 50, 40), (30, 50, 40), lit=(0, 3, 6), name='NCol')
bungalow(-58.0, -54.0, (150, 186, 214), WHITE, (70, 70, 80), (200, 60, 60), lit=(0,), name='Tess', garage=-1)
house(-12.0, REN_DOOR, (236, 222, 186), WHITE, (70, 58, 54), shutter=(60, 96, 70), door=(170, 40, 40), flowers=None,
      attic=(255, 206, 130), lit=(0, 2), chimney=1, name='Ren')
add('Block', (1.6, 0.9, 0.2), (-4.0, 8.2, F + 0.2), (214, 178, 84), 'Metal', name='HouseNumber12', text={'text': '12', 'color': [30, 20, 10], 'bg': [214, 178, 84], 'face': 'Back'})
drifts(-12.0, 26.0, 17.0, front=F + 7.0, skip=[(REN_DOOR - 3.2, REN_DOOR + 3.2)])
colonial(34.0, 34.0, (242, 240, 234), 'WoodPlanks', WHITE, (40, 44, 52), (20, 24, 30), (20, 24, 30), lit=(1, 5), name='Patel')
house(80.0, 76.64, (250, 214, 110), WHITE, (150, 60, 50), shutter=(60, 120, 200), door=(50, 110, 190), flowers=None, lit=(2, 3), chimney=-1, name='NYel')
bungalow(126.0, 122.0, (120, 150, 110), WHITE, (60, 60, 64), (230, 200, 60), stone=(170, 160, 150), lit=(0, 1), name='NBun', garage=1)
for x in (-150, -104, -58, 34, 80, 126):
    mailbox(x + 9.0, -13.9, [(200, 50, 50), (60, 60, 70), (50, 90, 170)][int(abs(x)) % 3])
mailbox(-20.4, -13.9, (176, 180, 184))
# south side (built facing north, then turned: fronts at z +27)
def south(fn, cx, *a, **kw):
    i0 = len(parts)
    fn(cx, *a, **kw)
    turn_south(i0, cx)


south(house, -127.0, -130.36, (176, 196, 210), WHITE, (60, 64, 76), shutter=(150, 50, 50), door=(150, 50, 50), flowers=None, lit=(0, 3), chimney=1, name='SGab')
south(cottage, -81.0, -81.0, (240, 232, 214), (90, 60, 40), (90, 50, 44), (140, 40, 40), lit=(1,), name='SCot')
south(cottage, -39.0, -39.0, (236, 222, 196), (60, 44, 34), (50, 60, 56), (40, 70, 120), lit=(0, 1, 2), name='Chef')
HOLL_DOOR = -15.36
south(victorian, -12.0, 2 * -12.0 - HOLL_DOOR, (150, 146, 168), (214, 210, 222), (52, 50, 64), (70, 64, 92), turret=1, door=None, lit=(), chimney=1)
for p in parts:
    if p.get('name', '').startswith('Victorian'):
        p['name'] = 'Holloway' + p['name'][len('Victorian'):]
south(bungalow, 15.0, 19.0, (214, 150, 110), WHITE, (90, 54, 50), (40, 70, 60), lit=(0,), name='SBun', garage=0)
south(cottage, 57.0, 57.0, (214, 226, 232), (60, 70, 90), (70, 60, 90), (90, 40, 70), lit=(0, 2), name='SCot2')
south(colonial, 103.0, 103.0, (200, 170, 130), 'Brick', WHITE, (60, 56, 52), (90, 40, 40), (90, 40, 40), lit=(2, 4, 7), name='SCol')
south(house, 149.0, 145.64, (200, 170, 200), WHITE, (70, 60, 80), shutter=(80, 60, 110), door=(80, 60, 110), flowers=None, lit=(1,), chimney=-1, name='SGab2')
for x in (-127, -81, -39, 57, 103, 149):
    mailbox(x - 9.0, 13.9, [(200, 50, 50), (60, 60, 70), (50, 90, 170)][int(abs(x)) % 3])
# pines in the side yards (clear of houses and garages)
for (x, z, k) in ((-127.0, -18.0, 1.0), (-81.0, -19.0, 0.9), (-35.0, -18.0, 1.0), (11.0, -18.5, 0.9), (57.0, -18.0, 1.0), (103.0, -19.0, 0.9), (149.0, -18.0, 1.0),
                  (-104.0, 18.5, 0.9), (-58.0, 18.0, 1.0), (36.0, 18.5, 0.9), (80.0, 18.0, 1.0), (126.0, 18.5, 0.9)):
    pine(x, z, k)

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
for k in range(6):                                                      # dead, snow-buried bushes and a bare dead tree in her yard
    add('Ball', (2.6, 1.6, 2.4), (-22.0 + k * 3.4, 0.5, 35.6), (90, 80, 70), 'Grass', name='HollowayDeadBush')
add('Cylinder', (10.0, 1.0, 1.0), (-1.0, 5.0, 17.0), (70, 56, 46), 'Wood', rot=(0, 0, 90), name='HollowayDeadTree')
for k in range(6):
    a = k * 60
    add('Cylinder', (4.0, 0.36, 0.36), (-1.0 + math.cos(math.radians(a)) * 1.4, 10.0 + (k % 2), 17.0 + math.sin(math.radians(a)) * 1.4), (70, 56, 46), 'Wood',
        rot=(0, -a, 40 + 10 * (k % 3)), name='HollowayDeadBranch')
    add('Cylinder', (3.6, 0.5, 0.5), (-1.0 + math.cos(math.radians(a)) * 1.5, 10.4 + (k % 2), 17.0 + math.sin(math.radians(a)) * 1.5), SNOW, 'Snow',
        rot=(0, -a, 40 + 10 * (k % 3)), name='HollowayBranchSnow')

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
    t = 0.8 if 'Chimney' not in p['name'] else 0.4
    off = sgn * (sy / 2 + t / 2)
    c = [p['pos'][i] + up[i] * off for i in range(3)]
    add('Block', (sx + 0.2, t, sz + 0.2), c, SNOW, 'Snow', rot=p.get('rot'), name='RoofSnow')
    if 'Ridge' in p['name'] or 'Chimney' in p['name']:
        continue
    # the eave: a soft rounded lip of snow curling over the edge, then icicles under it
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
    mid = [(a[i] + b[i]) / 2 + up[i] * sgn * t * 0.55 for i in range(3)]
    add('Cylinder', (L + 0.1, t * 1.3, t * 1.3), mid, SNOW, 'Snow', rot=(0, -math.degrees(math.atan2(b[2] - a[2], b[0] - a[0])), 0), name='RoofSnowLip')
    if not (-130 <= p['pos'][0] <= 130):
        continue
    n = int(L / 1.1)
    for k in range(n):
        f = (k + 0.5 + R.uniform(-0.25, 0.25)) / n
        q = [a[i] + (b[i] - a[i]) * f for i in range(3)]
        ln = R.uniform(0.4, 1.7) * (1.6 if p['name'].startswith('Holloway') else 1.0)
        add('Cone', (ln, 0.22 + 0.1 * R.random(), 0.22 + 0.1 * R.random()), (q[0], q[1] - ln / 2 - 0.05, q[2]), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='Icicle')

for p in [q for q in parts if q.get('name') in ('Mailbox', 'Rail') or q.get('name', '').endswith(('Rail', 'Mailbox', 'Sill', 'Planter', 'FlowerBox', 'StoneCap'))]:
    if p.get('rot') and any(abs(v) % 180 > 1 for v in p['rot'][:1]):
        continue
    sx, sy, sz = p['size']
    add('Block', (sx + 0.06, 0.24, sz + 0.06), (p['pos'][0], p['pos'][1] + sy / 2 + 0.12, p['pos'][2]), SNOW, 'Snow', name='CapSnow')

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
        h = R.uniform(3.0, 5.4)
        add('Block', (0.12, h, 4.6), (X1 + side * (W1 / 2 - 0.12), 0.2 + h / 2, z0), [210, 232, 248], 'Ice', name='HallIce')
        for j in range(3):
            add('Cone', (R.uniform(0.6, 1.2), 0.5, 0.5), (X1 + side * (W1 / 2 - 0.3), 0.2 + h + 0.3, z0 - 1.6 + j * 1.6), ICE, 'Ice', rot=(0, 0, 90), sides=4, name='HallIceTip')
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
    add('Block', (2.8, 2.2, 0.04), (X1 - W1 / 2 + 0.33, 7.6, z), (220, 210, 190), rot=(0, -90, 0), name='HallPhoto',
        text={'text': '', 'image': f'/stories/10_snowmen/assets/photo_{k}.jpg', 'bg': [220, 210, 190]})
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
add('Block', (3.8, 7.4, 0.04), (X1, 3.9, D1 / 2 - 0.03), (170, 210, 255), 'Neon', name='CellarGlow')   # blue light from below, seen when the cellar door opens
# the basement door's sign
add('Block', (3.0, 1.0, 0.1), (X1, 9.6, D1 / 2 - 0.1), (230, 236, 244), name='CellarSign', text={'text': 'KEEP COLD', 'color': [30, 90, 170], 'bg': [230, 236, 244], 'face': 'Front'})

# ---- the hall, lived in: crown moulding, a chandelier dripping icicles, a frozen grandfather clock, her knitting chair, a console
# table, an umbrella stand, a gilt mirror, a painting of a snowman, a frosted side window, an iced-up radiator, drifts in the corners
for (sz, pos) in (((W1, 0.6, 0.6), (X1, H1 - 0.1, D1 / 2 - 0.3)), ((0.6, 0.6, D1), (X1 - W1 / 2 + 0.3, H1 - 0.1, 0)), ((0.6, 0.6, D1), (X1 + W1 / 2 - 0.3, H1 - 0.1, 0))):
    add('Block', sz, pos, (236, 240, 244), name='HallCrown')
for (sz, pos) in (((W1, 0.3, 0.3), (X1, 3.55, D1 / 2 - 0.2)), ((0.3, 0.3, D1), (X1 - W1 / 2 + 0.2, 3.55, 0)), ((0.3, 0.3, D1), (X1 + W1 / 2 - 0.2, 3.55, 0))):
    add('Block', sz, pos, (236, 240, 244), name='HallChairRail')
CH = (X1, H1 - 2.4, 4.0)                                                          # the chandelier
add('Cylinder', (2.2, 0.12, 0.12), (CH[0], H1 - 1.1, CH[2]), (190, 160, 80), 'Gold', rot=(0, 0, 90), name='ChandelierChain')
add('Torus', (3.6, 3.6, 3.6), CH, (200, 170, 90), 'Gold', rot=(90, 0, 0), tube=0.06, name='ChandelierRing')
for k in range(8):
    a = math.radians(k * 45)
    x, z = CH[0] + math.cos(a) * 1.8, CH[2] + math.sin(a) * 1.8
    add('Cylinder', (0.5, 0.3, 0.3), (x, CH[1] + 0.3, z), (246, 240, 226), rot=(0, 0, 90), name='ChandelierCandle')
    add('Flame', (0.2, 0.36, 0.2), (x, CH[1] + 0.72, z), (210, 230, 255), 'Neon', name='ChandelierBulb')
    for j in range(2):
        ln = R.uniform(0.8, 1.8)
        add('Cone', (ln, 0.22, 0.22), (x + 0.15 * j, CH[1] - ln / 2 - 0.05, z), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='ChandelierIcicle')
add('Ball', (0.3, 0.3, 0.3), (CH[0], CH[1] + 0.5, CH[2]), (220, 236, 255), 'Neon', name='ChandelierLight', light={'color': [205, 225, 255], 'i': 12, 'r': 24})
GX, GZ = X1 - W1 / 2 + 1.4, 10.0                                                  # grandfather clock, frozen at 3:00, an icicle off its hood
add('Block', (2.2, 9.2, 1.6), (GX, 4.8, GZ), (96, 56, 34), 'Wood', name='Clock')
add('Block', (2.6, 0.5, 2.0), (GX, 9.6, GZ), (80, 46, 28), 'Wood', name='ClockHood')
add('Cylinder', (0.1, 1.7, 1.7), (GX + 1.12, 7.8, GZ), (240, 232, 210), rot=(0, 0, 0), name='ClockFace')
add('Block', (0.04, 0.7, 0.08), (GX + 1.18, 8.05, GZ), (20, 20, 24), name='ClockHand')
add('Block', (0.04, 0.08, 0.55), (GX + 1.18, 7.8, GZ - 0.25), (20, 20, 24), name='ClockHand')
add('Block', (0.06, 3.6, 0.9), (GX + 1.12, 3.6, GZ), (190, 214, 240), 'Glass', transp=0.4, name='ClockGlass')
add('Cylinder', (0.1, 0.8, 0.8), (GX + 1.0, 2.4, GZ), (214, 178, 84), 'Gold', rot=(0, 0, 0), name='ClockPendulum')
add('Block', (2.3, 0.3, 1.7), (GX, 9.9, GZ), SNOW, 'Snow', name='ClockSnow')
for j in range(4):
    add('Cone', (0.6 + 0.3 * j, 0.2, 0.2), (GX + 1.25, 9.3 - (0.3 + 0.15 * j), GZ - 0.6 + 0.4 * j), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='ClockIcicle')
RX_, RZ_ = X1 - 7.0, 9.0                                                          # her rocking chair, a knitting basket, yarn, a half-knitted scarf
RC2 = (110, 74, 48)
add('Block', (2.4, 0.3, 2.4), (RX_, 2.0, RZ_), RC2, 'Wood', name='Rocker')
add('Block', (2.4, 3.4, 0.25), (RX_, 3.9, RZ_ + 1.2), RC2, 'Wood', rot=(10, 0, 0), name='RockerBack')
add('Block', (2.0, 1.6, 0.5), (RX_, 2.9, RZ_ + 0.8), (150, 40, 64), 'Fabric', rot=(10, 0, 0), name='RockerCushion')
for s_ in (-1, 1):
    add('Block', (0.18, 0.3, 3.2), (RX_ + s_ * 1.05, 0.5, RZ_), RC2, 'Wood', name='RockerRail')
    for dz in (-0.9, 0.9):
        add('Block', (0.18, 1.5, 0.18), (RX_ + s_ * 1.05, 1.25, RZ_ + dz), RC2, 'Wood', name='RockerLeg')
add('Block', (2.6, 0.12, 1.2), (RX_ + 0.2, 2.2, RZ_ - 0.4), (214, 40, 48), 'Fabric', rot=(0, 10, 0), name='HalfScarf')
add('Cylinder', (1.6, 0.06, 0.06), (RX_ + 0.6, 2.34, RZ_ - 0.4), (70, 150, 220), rot=(0, 20, 0), name='KnitNeedle')
BK = (RX_ + 2.6, 0.2, RZ_ - 1.2)
add('Lathe', (2.0, 1.4, 2.0), (BK[0], 0.9, BK[2]), (170, 130, 80), 'Burlap', profile=[[0, -0.5], [0.42, -0.5], [0.5, 0.5], [0.47, 0.5], [0.4, -0.4], [0, -0.4]], name='KnitBasket')
for j, c in enumerate([(214, 40, 48), (240, 200, 60), (60, 140, 220), (90, 170, 90), (236, 236, 240)]):
    a = j * 72
    add('Ball', (0.8, 0.8, 0.8), (BK[0] + math.cos(math.radians(a)) * 0.4, 1.6 + (j % 2) * 0.3, BK[2] + math.sin(math.radians(a)) * 0.4), c, 'Fabric', name='YarnBall')
add('Ball', (0.7, 0.7, 0.7), (BK[0] + 1.6, 0.55, BK[2] - 0.8), (240, 200, 60), 'Fabric', name='YarnBall')
add('Cylinder', (2.0, 0.05, 0.05), (BK[0] + 0.8, 0.25, BK[2] - 0.4), (240, 200, 60), rot=(0, 30, 0), name='YarnThread')
CT1 = (X1 - W1 / 2 + 1.0, -4.0)                                                   # the console table with a lamp, a doily, a teacup frozen solid
add('Block', (1.6, 0.3, 4.4), (CT1[0], 3.3, CT1[1]), (96, 60, 36), 'Wood', name='Console')
for dz in (-1.9, 1.9):
    add('Block', (0.2, 3.1, 0.2), (CT1[0] + 0.5, 1.75, CT1[1] + dz), (80, 50, 30), 'Wood', name='ConsoleLeg')
add('Lathe', (1.4, 0.02, 1.4), (CT1[0], 3.46, CT1[1]), (250, 250, 250), 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], name='Doily')
add('Lathe', (0.6, 0.5, 0.6), (CT1[0], 3.72, CT1[1]), (250, 246, 240), 'Shiny', profile=[[0, -0.5], [0.3, -0.5], [0.5, 0.5], [0.45, 0.5], [0.25, -0.35], [0, -0.35]], name='Teacup')
add('Cylinder', (0.04, 0.56, 0.56), (CT1[0], 3.9, CT1[1]), (190, 220, 245), 'Ice', rot=(0, 0, 90), name='FrozenTea')
add('Cylinder', (2.0, 0.24, 0.24), (CT1[0], 4.5, CT1[1] + 1.4), (190, 160, 80), 'Gold', rot=(0, 0, 90), name='ConsoleLampStem')
add('Cylinder', (0.9, 1.3, 1.3), (CT1[0], 5.8, CT1[1] + 1.4), (230, 240, 248), 'Fabric', rot=(0, 0, 90), name='ConsoleLampShade', light={'color': [200, 224, 255], 'i': 5, 'r': 10})
add('Block', (0.3, 5.0, 3.6), (X1 - W1 / 2 + 0.3, 7.6, CT1[1]), (190, 150, 60), 'Gold', name='MirrorFrame')     # the gilt frame round the frosted mirror
add('Block', (0.34, 4.4, 3.0), (X1 - W1 / 2 + 0.31, 7.6, CT1[1]), (200, 214, 230), 'Glass', name='HallMirrorGlass')
add('Block', (0.36, 4.4, 3.0), (X1 - W1 / 2 + 0.33, 7.6, CT1[1]), (236, 244, 252), 'Snow', transp=0.4, name='HallMirrorFrost2')
add('Lathe', (1.4, 2.6, 1.4), (X1 + 2.8, 1.5, -13.4), (60, 80, 70), 'Metal', profile=[[0, -0.5], [0.44, -0.5], [0.5, 0.5], [0.46, 0.5], [0.4, -0.4], [0, -0.4]], name='UmbrellaStand')
for j, c in enumerate([(30, 30, 36), (150, 40, 60)]):
    add('Cylinder', (3.6, 0.1, 0.1), (X1 + 2.7 + j * 0.3, 3.3, -13.4), c, rot=(0, 0, 84 + j * 6), name='Umbrella')
    add('Torus', (0.5, 0.5, 0.5), (X1 + 2.6 + j * 0.3, 5.2, -13.2), c, tube=0.12, arc=180, name='UmbrellaHook')
PX = X1 + W1 / 2 - 0.3                                                            # a painting of a snowman (right wall, above the stairs' start)
add('Block', (0.3, 4.6, 4.0), (PX, 9.0, -9.0), (170, 130, 60), 'Gold', name='PaintingFrame')
add('Block', (3.4, 4.0, 0.1), (PX - 0.2, 9.0, -9.0), (200, 214, 230), rot=(0, 90, 0), name='Painting', text={'text': '', 'image': '/stories/10_snowmen/assets/painting.jpg', 'bg': [200, 214, 230]})
WX1 = X1 + W1 / 2 - 0.08                                                          # a tall side window: grey winter light through thick frost
add('Block', (0.06, 6.0, 4.0), (WX1, 7.0, -13.0 + 4.6 * 5), (220, 232, 246), 'Neon', name='HallWinLight') if False else None
add('Block', (0.12, 0.6, 18.0), (X1, 0.5, D1 / 2 - 0.3), (236, 240, 244), name='HallBaseboard')
for j in range(10):                                                               # the radiator, iced solid, under the mirror
    add('Block', (0.7, 2.4, 0.22), (X1 - W1 / 2 + 0.7, 1.6, 7.0 + j * 0.5 - 2.5), (200, 214, 226), 'Metal', name='HallRadiator')
add('Block', (0.9, 0.4, 5.4), (X1 - W1 / 2 + 0.7, 3.0, 4.7), SNOW, 'Snow', name='RadiatorSnow')
for j in range(5):
    add('Cone', (1.0, 0.2, 0.2), (X1 - W1 / 2 + 1.1, 2.3, 2.6 + j * 1.0), ICE, 'Ice', rot=(0, 0, -90), sides=6, name='RadiatorIcicle')
for (x, z) in ((X1 - W1 / 2 + 1.4, -13.6), (X1 + W1 / 2 - 5.4, -13.6), (X1 - W1 / 2 + 1.4, D1 / 2 - 1.4), (X1 + 4.0, D1 / 2 - 1.2)):   # snow drifted in the corners
    add('Ball', (3.0, 1.4, 2.6), (x, 0.3, z), SNOW_D, 'Snow', name='HallDrift')
for k in range(5):                                                                # snowflakes stuck to the wallpaper
    pass
add('Block', (3.6, 0.06, 2.4), (X1, 0.23, -12.6), (120, 60, 50), 'Fabric', name='HallMat', text={'text': 'WELCOME', 'color': [236, 220, 180], 'bg': [120, 60, 50], 'face': 'Top'})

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
RX0, RX1, RZ0, RZ1 = X3 - 26.0, X3 + 8.0, -20.0, 20.0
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
for k in range(8):                                                              # chest freezers: rounded lid, gasket, handle,
    z = -24 + k * 6.2                                                            # a control panel with a dial and lamps, a badge, frost on top
    FX = X3 - W3 / 2 + 2.4
    add('Block', (4.0, 3.2, 5.6), (FX, 1.9, z), (240, 242, 246), 'Shiny', name='ChestFreezer')
    add('Block', (4.04, 0.5, 5.64), (FX, 0.55, z), (150, 156, 166), name='ChestFreezerKick')
    add('Block', (4.1, 0.08, 5.7), (FX, 3.52, z), (90, 96, 106), name='ChestFreezerGasket')
    add('Block', (4.1, 0.4, 5.7), (FX, 3.76, z), (232, 236, 242), 'Shiny', name='ChestFreezerLid')
    add('Cylinder', (5.7, 0.4, 0.4), (FX + 2.05, 3.76, z), (232, 236, 242), 'Shiny', rot=(0, 90, 0), name='ChestFreezerLidEdge')
    add('Block', (0.2, 0.24, 2.6), (FX + 2.3, 3.3, z), (170, 176, 186), 'Metal', name='ChestFreezerHandle')
    add('Block', (0.06, 0.8, 1.2), (FX + 2.03, 2.6, z - 1.9), (60, 66, 76), name='FreezerPanel')
    add('Cylinder', (0.08, 0.36, 0.36), (FX + 2.08, 2.7, z - 2.1), (220, 224, 230), 'Metal', rot=(0, 0, 0), name='FreezerDial')
    add('Ball', (0.14, 0.14, 0.06), (FX + 2.08, 2.45, z - 1.7), (60, 220, 90), 'Neon', name='FreezerLamp')
    add('Ball', (0.14, 0.14, 0.06), (FX + 2.08, 2.75, z - 1.7), (255, 190, 40), 'Neon', name='FreezerLamp')
    add('Block', (1.8, 0.4, 0.04), (FX + 2.03, 1.4, z + 1.2), (20, 70, 150), rot=(0, -90, 0), name='FreezerBadge', text={'text': 'ARCTIC KING', 'color': [255, 255, 255], 'bg': [20, 70, 150]})
    add('Block', (3.6, 0.16, 5.0), (FX, 4.04, z), (236, 244, 252), 'Snow', name='FreezerFrost')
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
print(f'snow_town: {len(parts)} parts, z-fight fix pushed {_n}, chimneys {CHIMNEYS}, Holloway door x {HOLL_DOOR:.2f}')
