"""Map 'gold_town' (story 09, Rain Is Gold) = the suburb where it rains gold + interior sets away from the street.

usage: python3 tools/gen_map_gold.py  ->  shared/maps/gold_town.json
Key spots (story coordinates; actors stand at y = 0.2 + h; on a porch y = 0.8 + h):
  STREET   the road runs along X at z 0 (sidewalks z +-10.5). North houses' fronts at z -27 (F), porches to z -20.
  REN      north cx=-12: the only plain house in town. Faded blue-grey siding, peeling white trim, a cream PLASTIC knob,
           a dented tin mailbox. Front door x -15.36 (map door). Basement window well on the street-side foundation at x -4.5.
  HENDERSON north cx=34: a rich house: cream siding, gold trim, gold knob, gold mailbox. Door x 30.64. (The hook comes
           through his roof at (34, 29, -35): story prop.)
  LEO      north cx=80: the mansion: white siding, gold trim, gold door, gold gate + fence, gold lions on the steps.
           His room window on the east wall, upstairs: (93.2, 15, -33). The POOL in the side yard: x 97..110, z -22..-41,
           water top y 0.0 (the deck is at 0.6); a gold flamingo float, loungers, a diving board.
  BAKER    the south house at x 11: her driveway (x 14, z 13..32) is paved in gold coins.
  Every other house: gold knobs, gold house numbers, some gold mailboxes and gold picket fences.
  INTERIOR SETS (floor top y = 0.2):
   BASEMENT X1=800 (Ren's): W 30, D 22, H 10. Front wall z=-11 with the little high window (x X1+4.5, y 7.4..9.8, 5 wide)
            -> a story prop 'view_*' goes outside it at z -11.6. Stairs up the left wall to a door. Old couch at (X1-2, z 6) facing -Z,
            Grandma's armchair (X1+7, z 4). Hanging bulb over the middle. Shelves, washer, boiler, boxes, Bea's toys.
   LIVING   X2=960: W 34, D 24, H 12. TV spot (prop tv_70/tv_100) at (X2, 0.2, 10.4) yaw 180 (screen faces -Z, into the room).
            Couch at (X2, z -4) facing +Z. Grandma's rocking chair (X2-9, z 2). Window on the left wall. Basement door on the right wall.
   LEO'S ROOM X3=1120: W 32, D 24, H 12. Desk (counting coins) at (X3+8, z 8), chair z 5.6 facing +Z. Gold bed back-left.
            Window on the right wall (+X) looking out at the night. Ceiling at y 12.4 (story prop 'roof_hole' for the hook).
   STUDIO   X4=1280: WEATHER 9 set. The big screen (forecast) on the back wall at z 9, centre (X4+3, 7). The weather lady stands at
            (X4-5, z 2) facing -Z (the camera side). Studio lights, a camera on a tripod at (X4, z -10).
   SQUARE   X5=1500 (outdoor): cobbled plaza r 34. Statue plinth spot (X5, 0.2, 0) (props statue_base + the statue actor at h 3.6).
            Bakery facade north-west, Town Hall with a clock north, Gold Bank north-east, shops, lamps, benches, flower beds, trees.
   SCHOOL   X6=1720: a school hallway along Z: lockers both walls (x X6+-6), floor tiles, banners, a trophy case, ceiling lights.
"""
import json
import math
import os
import random

here = os.path.dirname(__file__)
base = json.load(open(os.path.join(here, '..', 'shared', 'maps', 'suburb.json')))
R = random.Random(909)
DROP = ('Truck', 'Windshield', 'Wheel', 'Ramp', 'Box', 'Tape')
CUSTOM = (-12.0, 34.0, 80.0)
KEEP = ('Sidewalk', 'Curb', 'Joint', 'Baseplate', 'Road', 'EdgeLine', 'LaneDash', 'Lamp', 'Picket', 'FenceRail', 'Zebra')
GOLDC, GOLD_D = [238, 168, 34], [196, 128, 22]


def keep(p):
    n = p.get('name', '')
    if n.startswith(DROP):
        return False
    x, z = p['pos'][0], p['pos'][2]
    for cx in CUSTOM:
        if abs(x - cx) <= 15.6 and z < -13.2 and not n.startswith(KEEP):
            return False
    if x < -214 and abs(p['size'][0]) < 300:
        return False                      # the west end is the town square
    if 96 <= x <= 111 and -42 <= z <= -20 and not n.startswith(('Baseplate', 'Road', 'Sidewalk', 'Curb', 'Joint')):
        return False                      # Leo's pool goes here
    return True


parts = [p for p in base['parts'] if keep(p)]

# ---- helpers shared with story 07's map (house builder, windows, doorways, interior helpers)
_src = open(os.path.join(here, 'gen_map_knock.py')).read()
exec(_src[_src.index('def add('):_src.index("house(-12.0, REN_DOOR")])
exec(_src[_src.index('# ---------------------------------------------------------------- interior helpers'):_src.index("# ---------------------------------------------------------------- REN's HOUSE (X0)")])

# ---- the rich street: gold knobs, gold numbers, gold mailboxes, gold fences, the palette from story 07
PALETTE = [((214, 196, 160), (120, 70, 50)), ((170, 190, 170), (70, 70, 80)), ((226, 226, 220), (60, 64, 80)),
           ((190, 150, 120), (90, 60, 50)), ((150, 170, 196), (60, 60, 70)), ((206, 170, 150), (80, 50, 44))]
_hc = {}
for p in parts:
    x, z = p['pos'][0], p['pos'][2]
    n = p.get('name', '')
    if abs(z) > 26 and n in ('Walls', 'Gable', 'Roof', 'Ridge', 'GarageRoof', 'Garage'):
        key = round(x / 23)
        sid, roof = PALETTE[_hc.setdefault(key, len(_hc) % len(PALETTE))]
        if n in ('Walls', 'Gable', 'Garage'):
            p['color'], p['mat'] = list(sid), ('WoodPlanks' if _hc[key] % 2 else p.get('mat', 'Brick'))
        else:
            p['color'] = list(roof)
    if n == 'Knob' or n == 'HouseNumber':
        p['color'], p['mat'] = list(GOLDC), 'Gold'
    if n in ('Mailbox', 'MailPost') and round(x / 23) % 2 == 0:
        p['color'], p['mat'] = list(GOLDC), 'Gold'
    if n in ('Picket', 'FenceRail') and round(x / 23) % 3 == 1:
        p['color'], p['mat'] = list(GOLDC), 'Gold'
    if n == 'GarageDoor' and round(x / 23) % 3 == 2:
        p['color'], p['mat'] = list(GOLD_D), 'Gold'


COIN_PROF = [[0, 0.28], [0.36, 0.28], [0.385, 0.36], [0.4, 0.5], [0.47, 0.5], [0.5, 0.4], [0.5, -0.4], [0.47, -0.5],
             [0.4, -0.5], [0.385, -0.36], [0.36, -0.28], [0, -0.28]]      # the same coin as models.coin_parts (rim, sunken field, emblem)
GOLD_L = [252, 206, 90]


def coin(x, y, z, tilt=0.0, yaw=0.0, s=1.0):
    """a coin lying flat (tilt is ignored: flat coins never cut into their neighbours), bottom at y"""
    D, T = 0.82 * s, 0.13 * s
    add('Lathe', (D, T, D), (x, y + T / 2, z), GOLDC, 'Gold', name='Coin', profile=COIN_PROF, seg=22)
    a = math.radians(yaw)
    for ex, ez, sx, sz in ((-0.07, -0.05, 0.2, 0.13), (0.07, -0.07, 0.16, 0.12), (0.0, -0.12, 0.14, 0.1)):   # the cloud emblem
        rx, rz = ex * math.cos(a) - ez * math.sin(a), ex * math.sin(a) + ez * math.cos(a)
        add('Ball', (sx * s, 0.05 * s, sz * s), (x + rx * s, y + T / 2 + 0.032 * s, z + rz * s), GOLD_L, 'Gold', rot=(0, -yaw, 0), name='Coin')


# ---- REN's house: the plain one (faded siding, peeling trim, a cream plastic knob, a dented tin mailbox, a basement window well)
REN_DOOR = -15.36
FADED, PEEL = (150, 160, 170), (214, 210, 198)
house(-12.0, REN_DOOR, FADED, PEEL, (88, 88, 92), shutter=(110, 116, 120), door=(138, 112, 88), flowers=None, chimney=-1, name='Ren')
for p in parts:                                                       # the plain cream plastic knob, not brass
    if p.get('name') == 'RenKnob':
        p['color'], p['mat'] = [236, 228, 204], 'SmoothPlastic'
for k in range(9):                                                    # peeling paint flakes on the trim and siding
    add('Block', (R.uniform(0.3, 0.8), R.uniform(0.15, 0.4), 0.04), (R.uniform(-24, 0), R.uniform(2, 18), F + 0.07), (120, 126, 132), name='RenPeel')
add('Block', (1.6, 0.9, 0.2), (-4.0, 8.2, F + 0.2), (200, 200, 196), 'Metal', name='RenNumber', text={'text': '12', 'color': [60, 60, 66], 'bg': [200, 200, 196], 'face': 'Back'})
add('Block', (0.4, 3.2, 0.4), (-16.4, 1.6, 13.8), (120, 110, 96), 'Wood', name='RenMailPost')        # a dented tin mailbox
add('Block', (1.2, 1.1, 1.8), (-16.4, 3.6, 13.8), (176, 180, 184), 'Metal', name='RenMailbox', rot=(0, 0, 6))
add('Ball', (0.5, 0.4, 0.2), (-16.0, 3.7, 12.95), (150, 154, 158), 'Metal', name='RenMailDent')
BWX, BWZ = -12.0 - 13.0, F - 4.0                                         # the basement window: low on the side wall, in a window well
add('Block', (2.6, 0.5, 6.0), (BWX - 1.3, 0.05, BWZ), (130, 126, 120), 'Concrete', name='RenWell')
add('Block', (0.3, 1.0, 6.0), (BWX - 2.6, 0.5, BWZ), (130, 126, 120), 'Concrete', name='RenWellWall')
add('Block', (0.2, 1.4, 4.6), (BWX - 0.1, 1.2, BWZ), (40, 44, 52), 'Glass', name='RenBasementWin')
for (sz, pos) in (((0.3, 0.25, 5.0), (BWX - 0.15, 2.0, BWZ)), ((0.3, 0.25, 5.0), (BWX - 0.15, 0.45, BWZ)), ((0.3, 1.8, 0.25), (BWX - 0.15, 1.2, BWZ - 2.4)),
                  ((0.3, 1.8, 0.25), (BWX - 0.15, 1.2, BWZ + 2.4)), ((0.24, 1.4, 0.16), (BWX - 0.15, 1.2, BWZ))):
    add('Block', sz, pos, PEEL, name='RenBasementWinTrim')
for x in (-19.0, -5.0):                                                # weeds, a cracked path, no flowers
    add('Ball', (1.0, 0.7, 1.0), (x, 0.3, F + 9.6), (96, 120, 52), 'Grass', name='RenWeed')
for k in range(3):
    add('Block', (R.uniform(0.8, 1.6), 0.05, 0.08), (REN_DOOR + R.uniform(-1.2, 1.2), 0.23, F + 10 + k * 1.3), (90, 88, 84), rot=(0, R.uniform(-40, 40), 0), name='RenPathCrack')

# ---- MR. HENDERSON's house (rich): cream siding, gold trim, a gold door knob, a gold mailbox, gold flower boxes
house(34.0, 30.64, (236, 226, 200), GOLD_D, (110, 50, 40), shutter=(120, 40, 40), door=(110, 40, 40), flowers=[(230, 60, 60), (255, 220, 80)], chimney=1, name='Henderson')
for p in parts:
    if p.get('name', '').startswith('Henderson') and p['name'] in ('HendersonKnob', 'HendersonCorner', 'HendersonBand', 'HendersonRake', 'HendersonPorchFascia'):
        p['color'], p['mat'] = list(GOLDC), 'Gold'
add('Block', (0.4, 3.2, 0.4), (38.4, 1.6, 13.8), GOLD_D, 'Gold', name='HendersonMailPost')
add('Block', (1.3, 1.2, 1.9), (38.4, 3.6, 13.8), GOLDC, 'Gold', name='HendersonMailbox')
add('Block', (1.6, 0.9, 0.2), (42.0, 8.2, F + 0.2), GOLDC, 'Gold', name='HendersonNumber', text={'text': '14', 'color': [80, 50, 10], 'bg': GOLDC, 'face': 'Back'})

# ---- LEO's mansion: white with gold trim, a gold door, gold columns, gold lions, a gold gate; the pool in the side yard
house(80.0, 76.64, (246, 244, 238), GOLDC, (40, 44, 60), shutter=(30, 40, 70), door=GOLDC, flowers=[(255, 220, 80), (255, 255, 255)], chimney=-1, porch=GOLDC, name='Leo')
for p in parts:
    if p.get('name') in ('LeoDoor', 'LeoKnob', 'LeoColumn', 'LeoColumnBase', 'LeoBaluster', 'LeoRail', 'LeoCorner', 'LeoBand', 'LeoRake', 'LeoPorchFascia', 'LeoDoorPanel', 'LeoDoorJamb', 'LeoDoorHead'):
        p['color'], p['mat'] = list(GOLDC if p['name'] != 'LeoDoorPanel' else GOLD_D), 'Gold'
for s_ in (-1, 1):                                                     # gold lions either side of the steps
    lx = 76.64 + s_ * 3.6
    add('Block', (1.6, 1.2, 1.6), (lx, 0.6, F + 9.0), (236, 232, 222), 'Marble', name='LeoLionBase')
    add('Ball', (1.2, 1.1, 1.6), (lx, 1.75, F + 9.1), GOLDC, 'Gold', name='LeoLion')
    add('Ball', (1.0, 1.0, 1.0), (lx, 2.6, F + 8.5), GOLDC, 'Gold', name='LeoLionHead')
    add('Ball', (1.3, 1.3, 0.6), (lx, 2.65, F + 8.75), GOLD_D, 'Gold', name='LeoLionMane')
for k in range(23):                                                    # gold fence along the front of the lot, a gate in the middle
    x = 68.0 + k * 1.1
    if abs(x - 76.64) < 2.6:
        continue
    add('Block', (0.14, 3.2, 0.14), (x, 1.6, -13.4), GOLDC, 'Gold', name='LeoFence')
    add('Cone', (0.4, 0.26, 0.26), (x, 3.35, -13.4), GOLDC, 'Gold', rot=(0, 0, 90), sides=6, top=0.05, name='LeoFenceTip')
for x0, x1 in ((66.8, 74.0), (79.3, 92.8)):
    for y in (0.8, 2.6):
        add('Block', (x1 - x0, 0.14, 0.14), ((x0 + x1) / 2, y, -13.4), GOLDC, 'Gold', name='LeoFenceRail')
for s_ in (-1, 1):
    add('Block', (0.7, 4.4, 0.7), (76.64 + s_ * 2.6, 2.2, -13.4), (236, 232, 222), 'Marble', name='LeoGatePier')
    add('Ball', (0.8, 0.8, 0.8), (76.64 + s_ * 2.6, 4.8, -13.4), GOLDC, 'Gold', name='LeoGateBall')
add('Block', (4.4, 0.8, 0.2), (76.64, 5.6, -13.4), GOLDC, 'Gold', name='LeoGateSign', text={'text': 'LEO', 'color': [80, 50, 10], 'bg': GOLDC})
add('Block', (0.2, 4.2, 4.0), (93.15, 15.0, -33.0), (56, 72, 96), 'Glass', name='LeoSideWindow')      # Leo's room window, upstairs, facing the pool
add('Block', (0.3, 4.9, 4.7), (93.1, 15.0, -33.0), GOLDC, 'Gold', name='LeoSideWindowTrim')
# the pool: a raised deck (top y 1.4) round a tiled basin (floor y 0.2, water surface y 1.2), a diving board, loungers, a gold flamingo float
PX0, PX1, PZ0, PZ1 = 97.0, 110.0, -41.0, -22.0
DY = 1.4
for (x0, x1, z0, z1) in ((PX0 - 2.4, PX0, PZ0 - 2.4, PZ1 + 2.4), (PX1, PX1 + 2.4, PZ0 - 2.4, PZ1 + 2.4), (PX0, PX1, PZ0 - 2.4, PZ0), (PX0, PX1, PZ1, PZ1 + 2.4)):
    add('Block', (x1 - x0, DY, z1 - z0), ((x0 + x1) / 2, DY / 2, (z0 + z1) / 2), (236, 228, 210), 'Concrete', name='PoolDeck')
for (x0, x1, z0, z1) in ((PX0 - 0.3, PX0, PZ0, PZ1), (PX1, PX1 + 0.3, PZ0, PZ1), (PX0, PX1, PZ0 - 0.3, PZ0), (PX0, PX1, PZ1, PZ1 + 0.3)):
    add('Block', (x1 - x0, 0.25, z1 - z0), ((x0 + x1) / 2, DY + 0.12, (z0 + z1) / 2), (250, 248, 240), 'Marble', name='PoolCoping')
add('Block', (PX1 - PX0, 0.2, PZ1 - PZ0), ((PX0 + PX1) / 2, 0.1, (PZ0 + PZ1) / 2), (80, 170, 220), name='PoolFloor')
for (sz, pos) in (((0.06, DY - 0.26, PZ1 - PZ0), (PX0 + 0.03, 0.2 + (DY - 0.26) / 2, (PZ0 + PZ1) / 2)), ((0.06, DY - 0.26, PZ1 - PZ0), (PX1 - 0.03, 0.2 + (DY - 0.26) / 2, (PZ0 + PZ1) / 2)),
                  ((PX1 - PX0, DY - 0.26, 0.06), ((PX0 + PX1) / 2, 0.2 + (DY - 0.26) / 2, PZ0 + 0.03)), ((PX1 - PX0, DY - 0.26, 0.06), ((PX0 + PX1) / 2, 0.2 + (DY - 0.26) / 2, PZ1 - 0.03))):
    add('Block', sz, pos, (110, 196, 230), name='PoolTileWall')
for k in range(int((PX1 - PX0) / 1.0)):                                  # lane line on the floor
    pass
add('Block', (0.8, 0.02, PZ1 - PZ0 - 3), ((PX0 + PX1) / 2, 0.21, (PZ0 + PZ1) / 2), (30, 80, 170), name='PoolLane')
add('Block', (PX1 - PX0, 0.06, PZ1 - PZ0), ((PX0 + PX1) / 2, 1.2, (PZ0 + PZ1) / 2), (60, 170, 225), 'Glass', transp=0.4, name='PoolWater')
add('Block', (2.0, 0.3, 5.0), ((PX0 + PX1) / 2, DY + 0.75, PZ0 + 0.6), (240, 240, 244), 'Shiny', name='DivingBoard', rot=(-3, 0, 0))
add('Block', (1.8, 0.6, 1.2), ((PX0 + PX1) / 2, DY + 0.3, PZ0 - 1.6), (200, 200, 206), 'Metal', name='DivingBoardBase')
add('Lathe', (3.2, 0.7, 3.2), (PX0 + 4.5, 1.35, PZ1 - 5.0), GOLDC, 'Gold', profile=[[0.3, -0.5], [0.5, -0.2], [0.5, 0.2], [0.3, 0.5], [0.2, 0.2], [0.2, -0.2]], name='FloatRing')
add('Ball', (0.9, 2.2, 0.9), (PX0 + 4.5, 2.4, PZ1 - 6.3), GOLDC, 'Gold', name='FlamingoNeck', rot=(-20, 0, 0))
add('Ball', (1.0, 0.8, 1.2), (PX0 + 4.5, 3.4, PZ1 - 6.8), GOLDC, 'Gold', name='FlamingoHead')
add('Cone', (0.6, 0.35, 0.35), (PX0 + 4.5, 3.3, PZ1 - 7.5), (40, 40, 44), rot=(0, 90, 0), sides=8, top=0.1, name='FlamingoBeak')
for k in range(2):                                                     # loungers on the deck (east side)
    add('Block', (2.2, 0.6, 5.2), (PX1 + 1.2, DY + 0.3, PZ0 + 5 + k * 8), GOLD_D, 'Gold', name='LoungerFrame')
    add('Block', (2.0, 0.3, 5.0), (PX1 + 1.2, DY + 0.75, PZ0 + 5 + k * 8), (250, 250, 250), 'Fabric', name='Lounger')
    add('Block', (2.0, 2.4, 0.3), (PX1 + 1.2, DY + 1.6, PZ0 + 2.7 + k * 8), (250, 250, 250), 'Fabric', rot=(-30, 0, 0), name='LoungerBack')
for k in range(3):                                                     # steps up to the deck from the lawn
    add('Block', (4.0, 0.45 * (k + 1), 1.0), ((PX0 + PX1) / 2, 0.225 * (k + 1), PZ1 + 2.4 + (2 - k) * 1.0 + 0.5), (236, 228, 210), 'Concrete', name='PoolStep')

# ---- the BAKER's driveway, paved in gold coins (south house at x 11)
add('Block', (10.0, 0.42, 19.0), (14.0, 0.01, 22.5), GOLD_D, 'Gold', name='CoinDriveway')
for i in range(25):                                                   # hex-packed: neighbours 0.86 apart, never overlapping
    for j in range(11):
        coin(14.0 - 4.3 + j * 0.86 + (i % 2) * 0.43, 0.21, 13.4 + i * 0.745, yaw=R.uniform(0, 360))

# ======================================================================== interior sets
NIGHTSKY = NAVY


def hanging_bulb(x, y, z, name='Bulb', i=16, r=22):
    add('Block', (0.06, 1.6, 0.06), (x, y + 1.0, z), (40, 40, 40), name=name + 'Cord')
    add('Lathe', (0.5, 0.5, 0.5), (x, y + 0.1, z), (60, 60, 64), 'Metal', profile=[[0.1, 0.5], [0.5, -0.3], [0.45, -0.5], [0.05, 0.4]], name=name + 'Shade')
    add('Ball', (0.36, 0.44, 0.36), (x, y - 0.12, z), (255, 236, 190), 'Neon', name=name, light={'color': [255, 214, 150], 'i': i, 'r': r})


def shelf_unit(x, z, w, h, face, col=(110, 80, 54), items=True, name='Shelf'):
    """a free-standing shelf against a wall: face = +1 opens toward +Z, -1 toward -Z"""
    add('Block', (w, h, 0.2), (x, 0.2 + h / 2, z - face * 0.8), col, 'Wood', name=name + 'Back')
    for s_ in (-1, 1):
        add('Block', (0.2, h, 1.8), (x + s_ * w / 2, 0.2 + h / 2, z), col, 'Wood', name=name + 'Side')
    n = int(h / 2.0)
    for k in range(n + 1):
        y = 0.4 + k * (h - 0.4) / n
        add('Block', (w, 0.16, 1.8), (x, y, z), col, 'Wood', name=name + 'Board')
        if items and k < n:
            for j in range(int(w / 1.1)):
                if R.random() < 0.75:
                    kind = R.random()
                    xx = x - w / 2 + 0.7 + j * 1.1
                    if kind < 0.4:                  # jars
                        add('Lathe', (0.6, 0.9, 0.6), (xx, y + 0.53, z + face * 0.1), R.choice([(200, 140, 60), (180, 60, 50), (120, 160, 80)]), 'Glass', transp=0.25,
                            profile=[[0, -0.5], [0.45, -0.5], [0.5, 0.25], [0.35, 0.4], [0.35, 0.5], [0, 0.5]], name=name + 'Jar')
                    elif kind < 0.7:                # paint cans
                        add('Cylinder', (0.8, 0.7, 0.7), (xx, y + 0.48, z), R.choice([(200, 60, 50), (60, 110, 200), (230, 210, 80)]), 'Metal', rot=(0, 0, 90), name=name + 'Can')
                    else:                           # boxes
                        add('Block', (0.9, 0.8, 1.2), (xx, y + 0.48, z), (180, 140, 96), 'Cardboard', name=name + 'Box')


# ---- REN's BASEMENT (X1)
X1, W1, D1, H1 = 800.0, 30.0, 22.0, 10.0
CON, CON_D = (176, 172, 164), (150, 146, 140)
room(X1, W1, D1, H1, CON, (132, 128, 122), ceil=(110, 84, 60), name='Basement', fmat='Concrete')
for p in parts:
    if p.get('name', '').startswith('Basement') and 'Wall' in p['name']:
        p['mat'] = 'Concrete'
front_wall(X1, W1, H1, CON, [(2.0, 7.0, 7.4, 9.8)], name='Basement', z=-D1 / 2)
for p in parts:
    if p.get('name') == 'BasementWallF':
        p['mat'] = 'Concrete'
for k in range(9):                                                          # exposed ceiling joists
    add('Block', (0.5, 0.7, D1), (X1 - W1 / 2 + 1.5 + k * 3.4, H1 - 0.15, 0), (120, 90, 60), 'Wood', name='BasementJoist')
add('Cylinder', (W1, 0.5, 0.5), (X1, H1 - 0.9, 4.0), (170, 120, 70), 'Metal', name='BasementPipe')
# the little high window (the outside is a story prop 'view_*' behind it)
wx = X1 + 4.5
add('Block', (5.4, 0.3, 0.3), (wx, 9.95, -D1 / 2 + 0.1), (210, 206, 196), name='BasementWinFrame')
add('Block', (5.4, 0.3, 0.3), (wx, 7.25, -D1 / 2 + 0.1), (210, 206, 196), name='BasementWinFrame')
for x in (wx - 2.55, wx, wx + 2.55):
    add('Block', (0.3, 2.6, 0.3), (x, 8.6, -D1 / 2 + 0.1), (210, 206, 196), name='BasementWinFrame')
add('Block', (5.0, 2.4, 0.05), (wx, 8.6, -D1 / 2 - 0.05), (180, 210, 230), 'Glass', transp=0.8, name='BasementWinGlass')
add('Block', (5.8, 0.3, 1.0), (wx, 7.0, -D1 / 2 + 0.5), (160, 156, 148), 'Concrete', name='BasementWinSill')
# stairs up the left wall to a door
for k in range(11):
    add('Block', (3.6, 0.3, 1.4), (X1 - W1 / 2 + 1.9, 0.5 + k * 0.84, D1 / 2 - 1.4 - k * 1.3), (130, 96, 64), 'WoodPlanks', name='BasementStep')
    add('Block', (3.6, 0.84, 0.2), (X1 - W1 / 2 + 1.9, 0.2 + k * 0.84 + 0.42, D1 / 2 - 0.8 - k * 1.3), (110, 80, 54), 'Wood', name='BasementRiser')
rise, run = 0.84 * 10, 1.3 * 10
ang = math.degrees(math.atan2(rise, run))
for sx in (X1 - W1 / 2 + 0.25, X1 - W1 / 2 + 3.55):                            # stringers carrying the treads (wall side + open side)
    add('Block', (0.3, 1.0, math.hypot(rise, run) + 1.6), (sx, 0.2 + rise / 2 - 0.1, D1 / 2 - 1.4 - run / 2), (100, 72, 46), 'Wood', rot=(ang, 0, 0), name='BasementStringer')
add('Block', (0.4, rise + 0.3, 0.4), (X1 - W1 / 2 + 3.7, 0.2 + (rise + 0.3) / 2, D1 / 2 - 1.4 - run), (100, 72, 46), 'Wood', name='BasementStairPost')
for k in range(6):
    add('Block', (0.16, 3.0, 0.16), (X1 - W1 / 2 + 3.7, 0.5 + k * 1.68 + 0.3 + 1.5, D1 / 2 - 1.4 - k * 2.6), (90, 64, 40), 'Wood', name='BasementBaluster')
add('Block', (0.24, 0.24, math.hypot(rise, run) + 0.6), (X1 - W1 / 2 + 3.7, 0.5 + rise / 2 + 3.3, D1 / 2 - 1.4 - run / 2), (90, 64, 40), 'Wood', name='BasementRail', rot=(ang, 0, 0))
add('Block', (3.8, 6.2, 0.3), (X1 - W1 / 2 + 1.9, 12.0, -D1 / 2 + 0.8), (120, 90, 64), 'Wood', name='BasementUpDoor')
# furniture: an old couch with a knitted blanket, Grandma's armchair, a rug, a crate table with the flashlight, a lamp
add('Block', (8.0, 1.6, 3.0), (X1 - 2, 1.0, 6.6), (120, 80, 60), 'Fabric', name='BasementCouch')
add('Block', (8.0, 3.0, 1.0), (X1 - 2, 2.4, 7.9), (112, 74, 56), 'Fabric', name='BasementCouchBack')
for s_ in (-1, 1):
    add('Block', (1.0, 2.4, 3.0), (X1 - 2 + s_ * 4.3, 1.4, 6.6), (112, 74, 56), 'Fabric', name='BasementCouchArm')
add('Block', (3.4, 0.2, 2.6), (X1 - 3.6, 1.9, 6.4), (200, 90, 70), 'Fabric', name='BasementBlanket', rot=(0, 8, 0))
add('Block', (3.42, 0.2, 0.5), (X1 - 3.6, 1.93, 6.4), (240, 200, 90), 'Fabric', name='BasementBlanketStripe', rot=(0, 8, 0))
add('Block', (3.6, 1.6, 3.4), (X1 + 7.0, 1.0, 4.0), (90, 110, 80), 'Fabric', name='GrandmaChair')
add('Block', (3.6, 3.4, 0.9), (X1 + 7.0, 2.7, 5.4), (84, 100, 74), 'Fabric', name='GrandmaChairBack')
for s_ in (-1, 1):
    add('Block', (0.8, 2.4, 3.4), (X1 + 7.0 + s_ * 1.9, 1.4, 4.0), (84, 100, 74), 'Fabric', name='GrandmaChairArm')
rug(X1 + 1, 2.5, 12, 8, (150, 60, 50), (200, 150, 80), name='BasementRug')
add('Block', (2.0, 1.6, 1.6), (X1 + 2.6, 1.0, 1.6), (170, 130, 86), 'Wood', name='BasementCrate')
for k in range(4):
    add('Block', (2.04, 0.12, 1.64), (X1 + 2.6, 0.4 + k * 0.4, 1.6), (130, 96, 60), 'Wood', name='BasementCrateSlat')
add('Cylinder', (1.0, 0.36, 0.36), (X1 + 2.6, 2.0, 1.6), (40, 40, 44), 'Metal', name='BasementFlashlight', rot=(0, 30, 0))
hanging_bulb(X1 + 1.0, H1 - 2.6, 1.0, name='BasementBulb')
add('Block', (0.2, 0.2, 0.2), (X1 - 8, 6, 0), (255, 220, 160), transp=1, light={'color': [255, 210, 150], 'i': 6, 'r': 20}, name='BasementFill')
# washer, dryer, a boiler, shelves with jars and paint, boxes, Bea's toys
for k, x in enumerate((X1 + 10.0, X1 + 13.0)):
    add('Block', (2.8, 3.4, 2.8), (x, 1.9, D1 / 2 - 1.8), (236, 236, 236), 'Shiny', name='BasementWasher')
    add('Cylinder', (0.2, 1.8, 1.8), (x, 2.0, D1 / 2 - 3.25), (60, 70, 80) if k == 0 else (200, 200, 206), 'Glass' if k == 0 else 'Metal', rot=(0, 90, 0), name='BasementWasherDoor')
add('Cylinder', (6.0, 2.6, 2.6), (X1 + 13.0, 3.2, -6.0), (150, 150, 156), 'Metal', rot=(0, 0, 90), name='BasementBoiler')
shelf_unit(X1 - 8.0, D1 / 2 - 1.0, 6.0, 6.0, -1, name='BasementShelf')
shelf_unit(X1 + 13.6, -1.0, 4.0, 5.0, 1, name='BasementShelf2')
for (x, z, w, h) in ((X1 - 12.0, -8.0, 2.6, 2.0), (X1 - 11.6, -8.2, 2.0, 1.6), (X1 - 9.6, -8.8, 2.2, 1.8)):
    add('Block', (w, h, w), (x, 0.2 + h / 2 + (1.9 if x == X1 - 11.6 else 0), z), (180, 140, 96), 'Cardboard', name='BasementBox')
add('Ball', (1.0, 1.0, 1.0), (X1 - 6.5, 0.7, -3.0), (230, 70, 80), name='BeaBall')
add('Block', (1.4, 1.0, 1.0), (X1 - 5.0, 0.7, -5.0), (80, 160, 230), name='BeaToyBlock', rot=(0, 20, 0))
add('Block', (1.0, 1.0, 1.0), (X1 - 5.4, 1.7, -5.0), (250, 200, 60), name='BeaToyBlock', rot=(0, -10, 0))

# ---- the LIVING ROOM (X2): Grandma's homely, lived-in room (story TV prop at (X2, 0.2, 10.2) yaw 0)
X2, W2, D2, H2 = 960.0, 34.0, 24.0, 12.0
PAPER, WOOD, WOOD_D, TRIMW = (226, 206, 176), (140, 98, 62), (108, 72, 44), (246, 240, 228)
room(X2, W2, D2, H2, PAPER, (128, 88, 56), ceil=(240, 236, 228), name='Living', wains=(150, 108, 70))
for p in parts:
    if p.get('name') in ('LivingWallB', 'LivingWallL', 'LivingWallR'):
        p['mat'] = 'Wallpaper'
for (sz, pos) in (((W2, 0.3, 0.3), (X2, 3.55, D2 / 2 - 0.2)), ((0.3, 0.3, D2), (X2 - W2 / 2 + 0.2, 3.55, 0)), ((0.3, 0.3, D2), (X2 + W2 / 2 - 0.2, 3.55, 0))):
    add('Block', sz, pos, TRIMW, name='LivingChairRail')                         # chair rail on top of the panelling
for (sz, pos) in (((W2, 0.6, 0.6), (X2, H2 - 0.1, D2 / 2 - 0.3)), ((0.6, 0.6, D2), (X2 - W2 / 2 + 0.3, H2 - 0.1, 0)), ((0.6, 0.6, D2), (X2 + W2 / 2 - 0.3, H2 - 0.1, 0))):
    add('Block', sz, pos, TRIMW, name='LivingCrown')                             # crown moulding
for (sz, pos) in (((W2, 0.5, 0.3), (X2, 0.45, D2 / 2 - 0.3)), ((0.3, 0.5, D2), (X2 - W2 / 2 + 0.3, 0.45, 0)), ((0.3, 0.5, D2), (X2 + W2 / 2 - 0.3, 0.45, 0))):
    add('Block', sz, pos, TRIMW, name='LivingBaseboard')
# ceiling light: a frosted dome
add('Lathe', (2.4, 0.8, 2.4), (X2, H2 - 0.2, 0), (255, 246, 226), 'Neon', profile=[[0, -0.5], [0.3, -0.45], [0.5, 0.3], [0.5, 0.5], [0, 0.5]], name='LivingLight',
    light={'color': [255, 232, 196], 'i': 14, 'r': 28})
# an oriental rug with a border and fringe
add('Block', (17.0, 0.04, 11.0), (X2, 0.22, 0.5), (130, 40, 40), 'Fabric', name='LivingRug')
add('Block', (15.6, 0.045, 9.6), (X2, 0.225, 0.5), (190, 150, 90), 'Fabric', name='LivingRugBand')
add('Block', (14.4, 0.05, 8.4), (X2, 0.23, 0.5), (110, 36, 40), 'Fabric', name='LivingRugField')
add('Lathe', (5.0, 0.03, 3.4), (X2, 0.245, 0.5), (200, 170, 100), 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], seg=8, name='LivingRugMedallion')
for k in range(34):
    for zz in (-5.0, 6.0):
        add('Block', (0.12, 0.03, 0.6), (X2 - 8.25 + k * 0.5, 0.22, zz + (0.3 if zz > 0 else -0.3)), (240, 226, 196), name='LivingRugFringe')
# the couch (dusty rose, faces +Z toward the TV): frame, seat + back cushions, rolled arms, feet, throw pillows, a knitted throw
CU, CU_D = (176, 120, 120), (150, 98, 100)
cz = -5.0
add('Block', (10.4, 1.2, 3.6), (X2, 1.0, cz), CU_D, 'Fabric', name='CouchBase')
add('Block', (10.4, 3.4, 1.0), (X2, 2.6, cz - 1.4), CU_D, 'Fabric', name='CouchBack')
for k in range(3):
    add('Block', (3.1, 0.7, 2.8), (X2 - 3.3 + k * 3.3, 1.95, cz + 0.25), CU, 'Fabric', name='CouchSeat')
    add('Block', (3.1, 2.2, 0.8), (X2 - 3.3 + k * 3.3, 3.1, cz - 0.7), CU, 'Fabric', name='CouchCushion', rot=(-8, 0, 0))
for s_ in (-1, 1):
    add('Block', (1.0, 1.8, 3.6), (X2 + s_ * 5.6, 1.5, cz), CU_D, 'Fabric', name='CouchArm')
    add('Cylinder', (3.6, 1.3, 1.3), (X2 + s_ * 5.6, 2.5, cz), CU_D, 'Fabric', rot=(0, 90, 0), name='CouchArmRoll')
    for zz in (cz - 1.5, cz + 1.5):
        add('Lathe', (0.4, 0.4, 0.4), (X2 + s_ * 5.6, 0.2, zz), WOOD_D, 'Wood', profile=[[0, -0.5], [0.3, -0.5], [0.5, 0.5], [0, 0.5]], name='CouchFoot')
add('Ball', (1.8, 1.6, 0.7), (X2 - 3.8, 3.1, cz - 0.1), (230, 196, 90), 'Fabric', name='ThrowPillow', rot=(-10, 0, 18))
add('Ball', (1.8, 1.6, 0.7), (X2 + 3.8, 3.1, cz - 0.1), (90, 130, 110), 'Fabric', name='ThrowPillow', rot=(-10, 0, -15))
add('Block', (3.0, 0.18, 1.8), (X2 + 2.6, 4.32, cz - 1.15), (240, 220, 170), 'Fabric', name='KnitThrow', rot=(-14, 0, 0))     # draped over the top of the back
add('Block', (3.0, 2.2, 0.18), (X2 + 2.6, 3.1, cz - 0.28), (240, 220, 170), 'Fabric', name='KnitThrow', rot=(-8, 0, 0))       # hanging down the front of the cushion
for k in range(3):
    add('Block', (3.02, 0.24, 0.2), (X2 + 2.6, 2.4 + k * 0.6, cz - 0.27), [(200, 80, 70), (90, 140, 200), (120, 170, 90)][k], 'Fabric', name='KnitThrowStripe', rot=(-8, 0, 0))
# the coffee table: turned legs, a lace doily, a teapot and two cups, magazines, the TV remote, a fruit bowl
add('Block', (5.4, 0.3, 2.8), (X2, 1.75, 1.2), WOOD, 'Wood', name='CoffeeTable')
add('Block', (5.0, 0.2, 2.4), (X2, 0.6, 1.2), WOOD_D, 'Wood', name='CoffeeTableShelf')
for sx in (-1, 1):
    for sz in (-1, 1):
        add('Lathe', (0.4, 1.4, 0.4), (X2 + sx * 2.4, 0.9, 1.2 + sz * 1.1), WOOD_D, 'Wood', profile=[[0, -0.5], [0.4, -0.5], [0.28, -0.2], [0.5, 0.1], [0.3, 0.3], [0.45, 0.5], [0, 0.5]], name='CoffeeTableLeg')
add('Lathe', (2.0, 0.02, 2.0), (X2 - 0.6, 1.91, 1.2), (250, 250, 246), 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], seg=16, name='Doily')
add('Lathe', (0.9, 0.8, 0.9), (X2 - 0.6, 2.32, 1.2), (250, 250, 250), 'Shiny', profile=[[0, -0.5], [0.34, -0.5], [0.5, -0.1], [0.42, 0.3], [0.2, 0.42], [0.22, 0.5], [0, 0.5]], name='Teapot')
add('Torus', (0.5, 0.5, 0.5), (X2 - 0.15, 2.35, 1.2), (250, 250, 250), 'Shiny', tube=0.12, name='TeapotHandle')
add('Cone', (0.6, 0.2, 0.2), (X2 - 1.15, 2.45, 1.2), (250, 250, 250), 'Shiny', rot=(0, 180, 35), sides=10, top=0.5, name='TeapotSpout')
add('Ball', (0.4, 0.2, 0.4), (X2 - 0.6, 2.78, 1.2), (90, 140, 200), 'Shiny', name='TeapotLid')
for (x, z) in ((X2 + 0.8, 0.6), (X2 + 1.6, 1.6)):
    add('Lathe', (0.7, 0.05, 0.7), (x, 1.93, z), (250, 250, 250), 'Shiny', profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], name='Saucer')
    add('Lathe', (0.45, 0.35, 0.45), (x, 2.12, z), (250, 250, 250), 'Shiny', profile=[[0, -0.5], [0.3, -0.5], [0.5, 0.5], [0.42, 0.5], [0.25, -0.35], [0, -0.35]], name='Teacup')
for k in range(3):
    add('Block', (1.4, 0.06, 1.0), (X2 + 2.0, 0.74 + k * 0.07, 1.0), [(200, 60, 60), (60, 120, 200), (240, 200, 60)][k], name='Magazine', rot=(0, k * 12, 0))
add('Block', (0.4, 0.1, 1.0), (X2 + 2.0, 1.94, 1.8), (30, 30, 34), 'Shiny', name='TVRemote', rot=(0, 20, 0))
add('Lathe', (1.2, 0.4, 1.2), (X2 - 2.0, 2.1, 0.7), (190, 140, 90), 'Wood', profile=[[0, -0.5], [0.3, -0.5], [0.5, 0.5], [0.45, 0.5], [0.25, -0.35], [0, -0.35]], name='FruitBowl')
for (dx, dz, c) in ((-0.2, 0.0, (220, 40, 40)), (0.2, 0.1, (250, 200, 50)), (0.0, -0.2, (110, 180, 60))):
    add('Ball', (0.4, 0.4, 0.4), (X2 - 2.0 + dx, 2.36, 0.7 + dz), c, 'Shiny', name='Fruit')
# a side table with a lamp next to the couch, an armchair, Grandma's rocking chair with a knitting basket, a floor lamp
add('Lathe', (1.8, 2.6, 1.8), (X2 + 7.6, 1.5, cz + 0.4), WOOD, 'Wood', profile=[[0, -0.5], [0.4, -0.5], [0.15, -0.3], [0.15, 0.4], [0.5, 0.42], [0.5, 0.5], [0, 0.5]], name='SideTable')
add('Lathe', (0.9, 1.4, 0.9), (X2 + 7.6, 3.5, cz + 0.4), (200, 150, 120), 'Shiny', profile=[[0, -0.5], [0.4, -0.5], [0.5, -0.1], [0.3, 0.3], [0.12, 0.5], [0, 0.5]], name='TableLampBase')
add('Lathe', (2.0, 1.4, 2.0), (X2 + 7.6, 4.9, cz + 0.4), (246, 230, 200), 'Fabric', profile=[[0.5, -0.5], [0.3, 0.5], [0.28, 0.5], [0.48, -0.5]], double=True, name='TableLampShade')
add('Ball', (0.4, 0.5, 0.4), (X2 + 7.6, 4.7, cz + 0.4), (255, 240, 200), 'Neon', light={'color': [255, 214, 150], 'i': 6, 'r': 14}, name='TableLampBulb')
AC = (110, 130, 100)
add('Block', (4.0, 1.4, 3.6), (X2 + 11.6, 1.2, cz + 0.6), AC, 'Fabric', name='Armchair')
add('Block', (4.0, 3.6, 1.0), (X2 + 11.6, 2.6, cz - 1.0), AC, 'Fabric', name='ArmchairBack')
add('Block', (3.0, 0.6, 2.8), (X2 + 11.6, 2.1, cz + 0.8), (126, 148, 114), 'Fabric', name='ArmchairCushion')
for s_ in (-1, 1):
    add('Cylinder', (3.6, 1.1, 1.1), (X2 + 11.6 + s_ * 1.8, 2.4, cz + 0.6), AC, 'Fabric', rot=(0, 90, 0), name='ArmchairArm')
RX, RZ = X2 - 10.5, 0.5
add('Block', (3.0, 0.3, 3.2), (RX, 1.7, RZ), WOOD, 'Wood', name='RockingChairSeat')
add('Block', (2.6, 0.4, 2.8), (RX, 2.0, RZ), (200, 80, 80), 'Fabric', name='RockingCushion')
for k in range(5):
    add('Block', (0.24, 3.4, 0.2), (RX - 1.2 + k * 0.6, 3.6, RZ - 1.55), WOOD, 'Wood', name='RockingChairSpindle', rot=(-8, 0, 0))
add('Block', (3.2, 0.5, 0.3), (RX, 5.3, RZ - 1.8), WOOD, 'Wood', name='RockingChairTop', rot=(-8, 0, 0))
for s_ in (-1, 1):
    add('Torus', (6.0, 6.0, 6.0), (RX + s_ * 1.3, 3.05, RZ), WOOD_D, 'Wood', rot=(0, 90, 0), tube=0.03, arc=56, seg=16, name='RockingChairRocker')
    add('Block', (0.24, 1.6, 0.24), (RX + s_ * 1.3, 0.95, RZ - 1.2), WOOD, 'Wood', name='RockingChairLeg')
    add('Block', (0.24, 1.6, 0.24), (RX + s_ * 1.3, 0.95, RZ + 1.2), WOOD, 'Wood', name='RockingChairLeg')
for p in parts[-4 * 2 - 2:]:
    if p['name'] == 'RockingChairRocker':
        p['rot'] = [0, 90, 242]
add('Lathe', (2.0, 1.2, 2.0), (RX + 2.6, 0.8, RZ + 2.2), (180, 140, 90), 'Burlap', profile=[[0, -0.5], [0.42, -0.5], [0.5, 0.5], [0.46, 0.5], [0.38, -0.42], [0, -0.42]], name='KnitBasket')
for (dx, dz, c) in ((-0.3, 0.1, (200, 60, 70)), (0.3, -0.1, (90, 140, 210)), (0.0, 0.35, (240, 200, 70))):
    add('Ball', (0.7, 0.7, 0.7), (RX + 2.6 + dx, 1.45, RZ + 2.2 + dz), c, 'Fabric', name='YarnBall')
for s_ in (-1, 1):
    add('Cylinder', (1.6, 0.06, 0.06), (RX + 2.6 + s_ * 0.15, 1.9, RZ + 2.2), (200, 200, 206), 'Metal', rot=(0, 30 * s_, 60), name='KnitNeedle')
add('Lathe', (1.4, 0.2, 1.4), (X2 - 14.0, 0.3, -6.5), (60, 50, 40), 'Metal', profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], name='FloorLampBase')
add('Cylinder', (7.0, 0.14, 0.14), (X2 - 14.0, 3.9, -6.5), (60, 50, 40), 'Metal', rot=(0, 0, 90), name='FloorLampPole')
add('Lathe', (2.2, 1.6, 2.2), (X2 - 14.0, 8.0, -6.5), (246, 228, 196), 'Fabric', profile=[[0.5, -0.5], [0.32, 0.5], [0.3, 0.5], [0.48, -0.5]], double=True, name='FloorLampShade')
add('Ball', (0.5, 0.6, 0.5), (X2 - 14.0, 7.8, -6.5), (255, 240, 200), 'Neon', light={'color': [255, 214, 150], 'i': 6, 'r': 16}, name='FloorLampBulb')
# the bookshelf: rows of books in colours, knick-knacks, a little globe
BX, BZ = X2 - 11.0, D2 / 2 - 1.0
add('Block', (6.0, 9.0, 0.2), (BX, 4.7, BZ + 0.8), WOOD_D, 'Wood', name='BookcaseBack')
for s_ in (-1, 1):
    add('Block', (0.3, 9.0, 1.8), (BX + s_ * 3.0, 4.7, BZ), WOOD, 'Wood', name='BookcaseSide')
for k in range(5):
    y = 0.4 + k * 2.1
    add('Block', (6.0, 0.24, 1.8), (BX, y, BZ), WOOD, 'Wood', name='BookcaseShelf')
    if k == 4:
        continue
    x = BX - 2.7
    while x < BX + 2.5:
        bw, bh = R.uniform(0.22, 0.42), R.uniform(1.2, 1.75)
        if R.random() < 0.12:                  # a knick-knack instead of books
            add('Ball', (0.6, 0.6, 0.6), (x + 0.3, y + 0.42, BZ), R.choice([(70, 130, 200), (230, 200, 90), (200, 90, 80)]), 'Shiny', name='Knick')
            x += 0.8
            continue
        add('Block', (bw, bh, 1.3), (x + bw / 2, y + 0.12 + bh / 2, BZ + 0.1), R.choice([(150, 40, 40), (40, 70, 130), (40, 100, 60), (180, 140, 60), (90, 50, 90), (200, 180, 150), (60, 60, 64)]), name='Book',
            rot=(0, 0, R.choice([0, 0, 0, 6])))
        x += bw + 0.03
add('Lathe', (1.0, 1.0, 1.0), (BX + 1.5, 9.4, BZ), (60, 120, 200), 'Shiny', profile=[[0, -0.5], [0.3, -0.45], [0.5, 0.0], [0.3, 0.45], [0, 0.5]], name='Globe')
add('Lathe', (0.8, 0.3, 0.8), (BX + 1.5, 8.85, BZ), (200, 170, 90), 'Gold', profile=[[0, -0.5], [0.5, -0.5], [0.2, 0.5], [0, 0.5]], name='GlobeStand')
# family photos, a wall clock and a mirror over the TV; a landscape over the couch side
for (x, w, h, figs) in ((X2 - 5.2, 2.6, 2.0, [(-0.7, (190, 90, 70), (60, 60, 90), (120, 80, 56)), (0.0, (245, 205, 50), (13, 105, 172), (245, 205, 50)), (0.7, (255, 206, 36), (255, 160, 200), (168, 112, 78))]),
                        (X2 + 5.2, 2.2, 2.6, [(0.0, (110, 62, 34), (70, 100, 160), (108, 70, 48))]),
                        (X2 + 8.4, 1.6, 1.6, [(0.0, (245, 205, 50), (13, 105, 172), (245, 205, 50))])):
    frame_pic(x, 8.2, D2 / 2 - 0.1, w, h, figs, face=-1, name='LivingPhoto')
add('Lathe', (2.0, 0.2, 2.0), (X2, 9.6, D2 / 2 - 0.2), (250, 246, 236), 'Shiny', rot=(90, 0, 0), profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], name='WallClock')
add('Torus', (2.1, 2.1, 2.1), (X2, 9.6, D2 / 2 - 0.25), (120, 84, 50), 'Wood', tube=0.06, name='WallClockRim')
add('Block', (0.1, 0.7, 0.04), (X2, 9.85, D2 / 2 - 0.34), (30, 30, 34), name='WallClockHand')
add('Block', (0.5, 0.1, 0.04), (X2 + 0.2, 9.6, D2 / 2 - 0.34), (30, 30, 34), name='WallClockHand')
# the window on the left wall: a sunny day view built on the wall (sky, a tree, the house across), frame, sill, plants, curtains, radiator
WXp, WZ, WY = X2 - W2 / 2 + 0.06, -1.0, 6.6
add('Block', (0.05, 5.0, 8.0), (WXp, WY, WZ), (140, 190, 240), 'Neon', name='LivingWinSky')
add('Ball', (0.06, 3.6, 3.6), (WXp + 0.03, WY - 0.6, WZ - 2.4), (90, 150, 70), 'Grass', name='LivingWinTree')
add('Block', (0.06, 2.4, 3.6), (WXp + 0.03, WY - 1.3, WZ + 2.2), (214, 196, 160), name='LivingWinHouse')
add('Wedge', (0.06, 1.0, 1.8), (WXp + 0.03, WY - 0.1, WZ + 1.3), (120, 70, 50), rot=(0, 90, 0), name='LivingWinRoof')
add('Wedge', (0.06, 1.0, 1.8), (WXp + 0.03, WY - 0.1, WZ + 3.1), (120, 70, 50), rot=(0, -90, 0), name='LivingWinRoof')
add('Block', (0.08, 5.0, 8.0), (WXp + 0.12, WY, WZ), (190, 220, 245), 'Glass', transp=0.85, name='LivingWinGlass')
for (sz, pos) in (((0.3, 0.3, 8.6), (WXp + 0.2, WY + 2.65, WZ)), ((0.3, 0.3, 8.6), (WXp + 0.2, WY - 2.65, WZ)), ((0.3, 5.3, 0.3), (WXp + 0.2, WY, WZ - 4.15)),
                  ((0.3, 5.3, 0.3), (WXp + 0.2, WY, WZ + 4.15)), ((0.22, 5.0, 0.2), (WXp + 0.2, WY, WZ)), ((0.22, 0.2, 8.0), (WXp + 0.2, WY, WZ))):
    add('Block', sz, pos, TRIMW, name='LivingWinFrame')
add('Block', (1.0, 0.3, 9.2), (WXp + 0.5, WY - 2.9, WZ), TRIMW, name='LivingWinSill')
for dz in (-2.6, 2.4):
    add('Lathe', (0.8, 0.7, 0.8), (WXp + 0.55, WY - 2.4, WZ + dz), (200, 110, 70), 'Concrete', profile=[[0, -0.5], [0.36, -0.5], [0.5, 0.5], [0, 0.5]], name='SillPot')
    add('Ball', (1.0, 0.9, 1.0), (WXp + 0.55, WY - 1.8, WZ + dz), (220, 70, 100) if dz < 0 else (80, 150, 70), 'Grass', name='SillPlant')
for dz in (-5.0, 3.0):
    add('Block', (0.5, 8.6, 2.0), (WXp + 0.55, 5.0 + 0.0, WZ + dz), (150, 50, 60), 'Fabric', name='LivingCurtain')
    add('Torus', (1.0, 1.0, 1.0), (WXp + 0.6, 4.0, WZ + dz), (220, 180, 90), 'Fabric', rot=(0, 90, 0), tube=0.08, name='CurtainTie')
add('Block', (0.8, 1.2, 10.4), (WXp + 0.45, 9.8, WZ), (150, 50, 60), 'Fabric', name='LivingValance')
add('Cylinder', (11.0, 0.14, 0.14), (WXp + 0.6, 10.5, WZ), (200, 170, 90), 'Gold', rot=(0, 90, 0), name='CurtainRod')
for k in range(10):
    add('Block', (0.6, 2.2, 0.2), (WXp + 0.6, 1.5, WZ - 2.7 + k * 0.6), (236, 236, 236), 'Metal', name='Radiator')
# a big potted plant in the corner, the basement door (cream plastic knob) and a hall doorway on the right wall
add('Lathe', (2.0, 2.0, 2.0), (X2 + 14.6, 1.2, 9.8), (190, 100, 70), 'Concrete', profile=[[0, -0.5], [0.4, -0.5], [0.5, 0.5], [0, 0.5]], name='CornerPot')
for k in range(7):
    a = k * 0.9
    add('Ball', (1.6, 2.4, 0.5), (X2 + 14.6 + math.cos(a) * 0.6, 3.4 + (k % 3) * 0.6, 9.8 + math.sin(a) * 0.6), (60, 130, 60), 'Grass', rot=(0, math.degrees(a), 25), name='CornerPlantLeaf')
DXr = X2 + W2 / 2 - 0.1
add('Block', (0.3, 7.8, 4.2), (DXr, 4.1, -6.0), (130, 100, 74), 'Wood', name='BasementDoor')
for dy in (2.4, 6.0):
    add('Block', (0.1, 2.6, 3.2), (DXr - 0.18, dy, -6.0), (116, 88, 64), 'Wood', name='BasementDoorPanel')
add('Ball', (0.4, 0.4, 0.34), (DXr - 0.4, 4.0, -4.4), (236, 228, 204), name='BasementDoorKnob')
for dz in (-8.2, -3.8):
    add('Block', (0.4, 8.4, 0.4), (DXr - 0.1, 4.4, dz), TRIMW, name='BasementDoorTrim')
add('Block', (0.4, 0.4, 4.8), (DXr - 0.1, 8.4, -6.0), TRIMW, name='BasementDoorTrim')
add('Block', (0.2, 8.0, 5.0), (DXr + 0.02, 4.2, 6.0), (60, 44, 34), name='HallDoorway')
for dz in (3.3, 8.7):
    add('Block', (0.4, 8.6, 0.4), (DXr - 0.1, 4.5, dz), TRIMW, name='HallDoorTrim')
add('Block', (0.4, 0.4, 5.8), (DXr - 0.1, 8.6, 6.0), TRIMW, name='HallDoorTrim')
add('Block', (0.2, 0.2, 0.2), (X2, 7, -9), (255, 230, 190), transp=1, light={'color': [255, 236, 210], 'i': 6, 'r': 26}, name='LivingFill')
front_wall(X2, W2, H2, PAPER, [], name='LivingFront', z=-D2 / 2)                 # the wall behind the couch (seen from the TV side)
for p in parts:
    if p.get('name') == 'LivingFrontWallF':
        p['mat'] = 'Wallpaper'
add('Block', (W2, 0.6, 0.6), (X2, H2 - 0.1, -D2 / 2 + 0.3), TRIMW, name='LivingCrown')
add('Block', (W2, 0.5, 0.3), (X2, 0.45, -D2 / 2 + 0.3), TRIMW, name='LivingBaseboard')
add('Block', (W2, 3.2, 0.2), (X2, 1.8, -D2 / 2 + 0.05), (150, 108, 70), 'WoodPlanks', name='LivingWainscotF')
add('Block', (W2, 0.3, 0.3), (X2, 3.55, -D2 / 2 + 0.2), TRIMW, name='LivingChairRail')
frame_pic(X2, 7.8, -D2 / 2 + 0.1, 7.0, 3.6, [(-2.2, (120, 160, 90), (90, 120, 70), (120, 160, 90)), (0.0, (140, 190, 240), (90, 130, 80), (240, 220, 120)), (2.2, (120, 160, 90), (90, 120, 70), (120, 160, 90))],
          bg=(160, 200, 236), face=1, name='LivingLandscape')
add('Lathe', (2.2, 0.24, 2.2), (X2 + 9.0, 7.6, -D2 / 2 + 0.15), (200, 180, 120), 'Gold', rot=(90, 0, 0), profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], name='LivingMirrorFrame')
add('Lathe', (1.8, 0.1, 1.8), (X2 + 9.0, 7.6, -D2 / 2 + 0.3), (200, 220, 236), 'Glass', rot=(90, 0, 0), profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], name='LivingMirror')

# ---- LEO's ROOM (X3): rich kid, gold everything
X3, W3, D3, H3 = 1120.0, 32.0, 24.0, 12.0
room(X3, W3, D3, H3, (40, 50, 90), (60, 40, 30), ceil=(230, 226, 214), name='LeoRoom', wains=GOLD_D)
for p in parts:
    if p.get('name') == 'LeoRoomWainscot':
        p['mat'] = 'Gold'
for k in range(int(W3 / 2.0)):                                               # gold pinstripes on navy walls
    add('Block', (0.12, H3 - 3.4, 0.04), (X3 - W3 / 2 + 1 + k * 2.0, 3.4 + (H3 - 3.4) / 2 + 0.2, D3 / 2 - 0.02), GOLD_D, 'Gold', name='LeoRoomStripe')
rug(X3, 0, 14, 10, (120, 20, 30), GOLD_D, name='LeoRug')
add('Block', (4.0, 0.06, 4.0), (X3, 0.24, 0), GOLDC, 'Gold', name='LeoRugDollar', text={'text': '$', 'color': [255, 220, 90], 'bg': [120, 20, 30], 'face': 'Top'})
# gold bed with a canopy, back-left
add('Block', (7.0, 1.6, 10.0), (X3 - 10.0, 1.2, 5.6), GOLDC, 'Gold', name='LeoBedFrame')
add('Block', (6.6, 1.0, 9.6), (X3 - 10.0, 2.4, 5.6), (250, 250, 250), 'Fabric', name='LeoMattress')
add('Block', (6.8, 0.4, 6.6), (X3 - 10.0, 3.0, 4.0), (200, 30, 40), 'Fabric', name='LeoDuvet')
add('Block', (7.0, 4.0, 0.6), (X3 - 10.0, 3.2, 10.6), GOLDC, 'Gold', name='LeoHeadboard')
add('Ball', (2.4, 1.2, 1.4), (X3 - 11.6, 3.4, 9.2), (250, 250, 250), 'Fabric', name='LeoPillow')
add('Ball', (2.4, 1.2, 1.4), (X3 - 8.4, 3.4, 9.2), (250, 250, 250), 'Fabric', name='LeoPillow')
for sx in (-1, 1):
    for sz in (0.8, 10.4):
        add('Block', (0.4, 9.0, 0.4), (X3 - 10.0 + sx * 3.4, 4.7, sz), GOLDC, 'Gold', name='LeoBedPost')
add('Block', (7.4, 0.3, 10.2), (X3 - 10.0, 9.3, 5.6), (200, 30, 40), 'Fabric', name='LeoCanopy')
# the desk where Leo counts his coins (props on top), a gold gaming chair, a big monitor
add('Block', (7.0, 0.4, 3.2), (X3 + 8.0, 3.4, 8.6), (30, 30, 34), 'Shiny', name='LeoDesk')
for sx in (-1, 1):
    add('Block', (0.4, 3.2, 3.0), (X3 + 8.0 + sx * 3.2, 1.8, 8.6), GOLDC, 'Gold', name='LeoDeskLeg')
add('Block', (5.0, 2.8, 0.2), (X3 + 8.0, 6.1, 10.0), (20, 20, 24), 'Shiny', name='LeoMonitor')
add('Block', (4.7, 2.5, 0.05), (X3 + 8.0, 6.1, 9.88), (40, 120, 200), 'Neon', name='LeoMonitorScreen', text={'text': 'COINS: 1000', 'color': [255, 220, 80], 'bg': [20, 40, 90]})
add('Block', (0.4, 1.0, 0.4), (X3 + 8.0, 4.1, 10.0), (40, 40, 44), name='LeoMonitorStand')
add('Block', (2.6, 0.5, 2.6), (X3 + 8.0, 1.7, 5.4), GOLDC, 'Gold', name='LeoChairSeat')
add('Block', (2.6, 3.6, 0.5), (X3 + 8.0, 3.7, 4.0), (200, 30, 40), 'Fabric', name='LeoChairBack')
add('Block', (0.3, 1.4, 0.3), (X3 + 8.0, 0.9, 5.4), (40, 40, 44), 'Metal', name='LeoChairPole')
# a trophy shelf, a gold piggy bank, posters
add('Block', (10.0, 0.3, 1.4), (X3 + 2.0, 8.0, D3 / 2 - 0.8), GOLD_D, 'Gold', name='LeoTrophyShelf')
for k in range(6):
    tx = X3 - 2.0 + k * 1.6
    add('Lathe', (1.0, 1.4, 1.0), (tx, 8.85, D3 / 2 - 0.8), GOLDC, 'Gold', profile=[[0, -0.5], [0.4, -0.5], [0.15, -0.3], [0.12, 0.0], [0.5, 0.3], [0.5, 0.5], [0.0, 0.2]], name='LeoTrophy')
add('Ball', (2.0, 1.6, 2.6), (X3 + 13.0, 1.0, -8.0), GOLDC, 'Gold', name='LeoPiggy')
add('Ball', (0.8, 0.7, 0.6), (X3 + 13.0, 1.2, -9.3), GOLD_D, 'Gold', name='LeoPiggySnout')
for x, t in ((X3 - 5.0, 'RICH\nKID'), (X3 + 13.0, '$$$')):
    add('Block', (3.4, 4.4, 0.08), (x, 7.6, D3 / 2 - 0.1), (20, 20, 30), name='LeoPoster', text={'text': t, 'color': [255, 210, 70], 'bg': [20, 20, 30], 'face': 'Front'})
# the window on the right wall (night outside), gold curtains
add('Block', (0.2, 5.0, 6.0), (X3 + W3 / 2 - 0.05, 6.6, -2.0), NIGHTSKY, 'Neon', name='LeoWinSky')
for k in range(6):
    add('Block', (0.05, 0.12, 0.12), (X3 + W3 / 2 - 0.2, R.uniform(4.6, 8.6), R.uniform(-4.6, 0.6)), (230, 236, 255), 'Neon', name='LeoWinStar')
for (sz, pos) in (((0.3, 0.3, 6.6), (X3 + W3 / 2 - 0.15, 9.25, -2.0)), ((0.3, 0.3, 6.6), (X3 + W3 / 2 - 0.15, 3.95, -2.0)), ((0.3, 5.6, 0.3), (X3 + W3 / 2 - 0.15, 6.6, -5.15)),
                  ((0.3, 5.6, 0.3), (X3 + W3 / 2 - 0.15, 6.6, 1.15)), ((0.2, 5.0, 0.16), (X3 + W3 / 2 - 0.15, 6.6, -2.0))):
    add('Block', sz, pos, GOLDC, 'Gold', name='LeoWinFrame')
add('Block', (0.12, 5.0, 6.0), (X3 + W3 / 2 - 0.3, 6.6, -2.0), (170, 200, 240), 'Glass', transp=0.85, name='LeoWinGlass')
for z in (-5.8, 1.8):
    add('Block', (0.4, 8.0, 1.6), (X3 + W3 / 2 - 0.5, 6.0, z), (200, 30, 40), 'Fabric', name='LeoCurtain')
add('Ball', (1.0, 0.6, 1.0), (X3, H3 - 0.05, 0), (255, 240, 200), 'Neon', name='LeoRoomLight', light={'color': [255, 226, 170], 'i': 14, 'r': 26})
lamp(X3 + 11.0, 4.6, 9.6, name='LeoDeskLamp', i=8)

# ---- the WEATHER 9 STUDIO (X4)
X4, W4, D4, H4 = 1280.0, 30.0, 22.0, 13.0
room(X4, W4, D4, H4, (20, 40, 90), (40, 40, 48), ceil=(20, 20, 24), name='Studio', fmat='Concrete')
add('Block', (16.0, 9.0, 0.3), (X4 + 3.0, 6.8, D4 / 2 - 1.0), (20, 20, 24), 'Shiny', name='StudioScreenBezel')
add('Block', (15.4, 8.6, 0.05), (X4 + 3.0, 6.8, D4 / 2 - 1.17), (30, 110, 210), 'Neon', name='StudioScreen',
    text={'text': '', 'image': '/stories/09_gold_rain/assets/forecast_70.jpg', 'bg': [30, 110, 210]})
add('Block', (8.0, 1.6, 0.1), (X4 - 9.0, 10.6, D4 / 2 - 0.05), (14, 36, 96), name='StudioLogo', text={'text': 'WEATHER 9', 'color': [255, 255, 255], 'bg': [14, 36, 96]})
for k in range(12):                                                         # glowing panel lines on the walls
    add('Block', (0.15, 8.0, 0.05), (X4 - W4 / 2 + 1 + k * 1.3, 5.0, D4 / 2 - 0.05), (60, 120, 230), 'Neon', name='StudioLine')
add('Lathe', (12.0, 0.2, 12.0), (X4 - 2.0, 0.3, 2.0), (30, 60, 140), 'Shiny', profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], name='StudioDais')
for (x, z) in ((X4 - 12.0, -4.0), (X4 + 12.0, -4.0)):                       # softbox lights on stands
    add('Block', (0.2, 7.0, 0.2), (x, 3.7, z), (40, 40, 44), 'Metal', name='StudioStand')
    add('Block', (3.0, 2.2, 1.0), (x, 7.6, z), (240, 240, 240), 'Neon', name='StudioSoftbox', light={'color': [255, 246, 230], 'i': 18, 'r': 30}, rot=(0, 35 if x < X4 else -35, 0))
add('Block', (0.3, 4.0, 0.3), (X4, 2.2, -9.0), (40, 40, 44), 'Metal', name='StudioTripod')
add('Block', (1.4, 1.2, 2.4), (X4, 4.8, -9.0), (30, 30, 34), 'Shiny', name='StudioCamera')
add('Cylinder', (1.0, 0.9, 0.9), (X4, 4.9, -7.4), (20, 20, 24), 'Shiny', rot=(0, 90, 0), name='StudioLens')
add('Ball', (0.3, 0.3, 0.3), (X4 + 0.5, 5.6, -8.0), (255, 40, 40), 'Neon', name='StudioTally')

# ---- the TOWN SQUARE (X5): an outdoor plaza
X5 = -275.0                     # inside the sky dome (r 900 round the origin): at the west end of the street
add('Block', (110, 0.4, 110), (X5, 0.04, 0), (176, 168, 156), 'Cobblestone', name='SquarePlaza')   # 0.04 above the street's sidewalks (no flicker)
add('Lathe', (20.0, 0.3, 20.0), (X5, 0.25, 0), (206, 196, 180), 'Marble', profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], name='SquareCircle')
add('Torus', (23.6, 23.6, 23.6), (X5, 0.3, 0), (96, 70, 44), 'Grass', rot=(90, 0, 0), tube=0.06, seg=64, name='SquareFlowerBed')   # a ring of soil
for k in range(18):                                                         # bushes with little flowers round the circle
    a = k * math.pi / 9
    bx, bz = X5 + math.cos(a) * 11.8, math.sin(a) * 11.8
    add('Ball', (1.8, 1.3, 1.8), (bx, 0.9, bz), (64, 128, 56), 'Grass', name='SquareBush')
    fc = [(230, 60, 80), (255, 210, 60), (250, 250, 250), (200, 90, 220)][k % 4]
    for j in range(5):
        b = j * 1.256 + k
        add('Ball', (0.34, 0.2, 0.34), (bx + math.cos(b) * 0.55, 1.5 - (j % 2) * 0.15, bz + math.sin(b) * 0.55), fc, name='SquareFlower')
        add('Ball', (0.12, 0.08, 0.12), (bx + math.cos(b) * 0.55, 1.58 - (j % 2) * 0.15, bz + math.sin(b) * 0.55), (255, 220, 80), name='SquareFlowerEye')


def facade(cx, cz, w, h, col, face, sign=None, sign_col=(30, 30, 34), awning=None, door=(90, 60, 40), win_col=(56, 72, 96), roof=(90, 60, 50), name='Shop', gold=False):
    """a shop / civic front facing the plaza (face: +1 = its front faces +Z, -1 faces -Z)"""
    add('Block', (w, h, 10.0), (cx, h / 2 + 0.2, cz - face * 5.0), col, 'Brick' if not gold else 'Marble', name=name + 'Body')
    add('Block', (w + 1.0, 1.0, 11.0), (cx, h + 0.7, cz - face * 5.0), roof, name=name + 'Cornice')
    fz = cz + face * 0.05
    add('Block', (4.0, 7.0, 0.3), (cx, 3.7, fz), door, 'Wood', name=name + 'Door')
    for s_ in (-1, 1):
        add('Block', (w / 2 - 4.0, 5.6, 0.3), (cx + s_ * (w / 4 + 1.0), 4.4, fz), win_col, 'Glass', name=name + 'Window')
        add('Block', (w / 2 - 3.4, 0.4, 0.6), (cx + s_ * (w / 4 + 1.0), 1.4, fz + face * 0.2), (240, 236, 228), name=name + 'Sill')
    for k in range(int(w / 6)):
        add('Block', (2.6, 3.2, 0.3), (cx - w / 2 + 3 + k * 6, h - 3.8, fz), win_col, 'Glass', name=name + 'UpWindow')
    if sign:
        add('Block', (min(w - 2, 14), 1.8, 0.3), (cx, 9.0, fz + face * 0.1), sign_col, name=name + 'Sign',
            text={'text': sign, 'color': [255, 255, 255] if not gold else [80, 50, 10], 'bg': list(sign_col), 'face': 'Front' if face < 0 else 'Back'})
    if awning:
        for k in range(int(w / 1.6)):
            add('Block', (1.6, 0.2, 3.0), (cx - w / 2 + 0.8 + k * 1.6, 8.0, fz + face * 1.5), awning[k % 2], 'Fabric', rot=(face * -18, 0, 0), name=name + 'Awning')


facade(X5 - 26, 30, 22, 14, (196, 120, 90), -1, 'BAKERY', (170, 60, 50), awning=[(230, 80, 80), (250, 250, 250)], name='Bakery')
facade(X5, 34, 30, 22, (226, 220, 206), -1, 'TOWN HALL', (60, 70, 90), name='TownHall')
facade(X5 + 28, 30, 22, 16, (236, 230, 210), -1, 'GOLD BANK', GOLDC, name='Bank', gold=True)
facade(X5 - 20, -34, 22, 12, (150, 170, 196), 1, 'TOYS', (60, 110, 200), awning=[(60, 110, 200), (250, 250, 250)], name='ToyShop')
facade(X5 + 20, -34, 22, 12, (190, 170, 140), 1, 'GOLD BIKES', (40, 40, 44), awning=[(240, 180, 40), (40, 40, 44)], name='BikeShop')
add('Cylinder', (0.4, 5.0, 5.0), (X5, 17.0, 34 - 0.3), (250, 250, 250), 'SmoothPlastic', rot=(0, 90, 0), name='TownHallClockFace')
add('Torus', (5.3, 5.3, 5.3), (X5, 17.0, 34 - 0.45), GOLD_D, 'Gold', tube=0.05, name='TownHallClockRim')
add('Block', (0.3, 1.8, 0.1), (X5, 17.7, 33.3), (30, 30, 34), name='TownHallClockHand')
add('Block', (1.4, 0.3, 0.1), (X5 + 0.5, 17.0, 33.3), (30, 30, 34), name='TownHallClockHand')
for k in range(5):                                                           # town hall steps
    add('Block', (16.0 - k * 1.0, 0.4, 1.2), (X5, 0.4 + k * 0.4, 28.6 + k * 1.0), (220, 216, 206), 'Marble', name='TownHallStep')
for k in range(4):                                                           # lamp posts round the circle (gold)
    a = math.pi / 4 + k * math.pi / 2
    lx, lz = X5 + math.cos(a) * 16, math.sin(a) * 16
    add('Cylinder', (9.0, 0.4, 0.4), (lx, 4.7, lz), GOLD_D, 'Gold', rot=(0, 0, 90), name='SquareLampPole')
    add('Ball', (1.4, 1.8, 1.4), (lx, 9.6, lz), (255, 240, 200), 'Neon', name='SquareLampHead', light={'color': [255, 220, 160], 'i': 6, 'r': 18})
for k in range(4):                                                           # benches
    a = k * math.pi / 2
    bx, bz = X5 + math.cos(a) * 13, math.sin(a) * 13
    add('Block', (5.0, 0.3, 1.6), (bx, 1.7, bz), (130, 90, 56), 'Wood', name='SquareBench', rot=(0, -math.degrees(a) + 90, 0))
    add('Block', (5.0, 1.6, 0.3), (bx + math.cos(a) * 0.8, 2.6, bz + math.sin(a) * 0.8), (130, 90, 56), 'Wood', name='SquareBenchBack', rot=(0, -math.degrees(a) + 90, 0))
for (tx, tz) in ((X5 - 40, 24), (X5 + 40, 24), (X5 - 40, -28), (X5 + 40, -28), (X5 - 14, -40), (X5 + 14, -40)):   # trees
    add('Cylinder', (8.0, 1.4, 1.4), (tx, 4.2, tz), (100, 70, 44), 'Wood', rot=(0, 0, 90), name='SquareTrunk')
    add('Ball', (9.0, 8.0, 9.0), (tx, 10.0, tz), (70, 140, 60), 'Grass', name='SquareLeaves')

# ---- the SCHOOL HALLWAY (X6)
X6, W6, D6, H6 = 1720.0, 14.0, 60.0, 11.0
room(X6, W6, D6, H6, (226, 222, 210), (200, 196, 186), ceil=(236, 234, 228), name='School', fmat='Marble')
for k in range(int(D6 / 1.6)):
    z = -D6 / 2 + 1 + k * 1.6
    for s_ in (-1, 1):
        col = [(60, 110, 200), (200, 70, 60), (240, 180, 40)][(k // 6) % 3]
        add('Block', (1.4, 7.0, 1.5), (X6 + s_ * (W6 / 2 - 0.8), 3.7, z), col, 'Metal', name='Locker')
        add('Block', (0.06, 0.6, 1.2), (X6 + s_ * (W6 / 2 - 1.52), 6.4, z), [max(0, c - 40) for c in col], name='LockerVent')
        add('Block', (0.1, 0.6, 0.16), (X6 + s_ * (W6 / 2 - 1.55), 3.8, z + 0.45), (200, 200, 206), 'Metal', name='LockerHandle')
for k in range(5):
    add('Block', (4.0, 0.3, 1.4), (X6, H6 + 0.05, -D6 / 2 + 6 + k * 12), (255, 252, 240), 'Neon', name='SchoolLight', light={'color': [255, 252, 240], 'i': 10, 'r': 22})
add('Block', (10.0, 1.6, 0.2), (X6, 9.0, D6 / 2 - 0.12), (40, 90, 180), name='SchoolBanner', text={'text': 'GOLDEN HILLS SCHOOL', 'color': [255, 220, 80], 'bg': [40, 90, 180], 'face': 'Front'})
for k in range(int(D6 / 2)):                                                 # checker floor tiles
    add('Block', (W6 - 3.2, 0.02, 1.0), (X6, 0.21, -D6 / 2 + 1 + k * 2), (170, 166, 156), name='SchoolTile')

out = os.path.join(here, '..', 'shared', 'maps', 'gold_town.json')
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zfight_fix import fix_zfighting
fix_zfighting(parts)
json.dump({'name': 'gold_town', 'parts': parts}, open(out, 'w'), separators=(',', ':'))
print(f'wrote {len(parts)} parts -> {os.path.normpath(out)}')
