"""Map 'midnight_town' (story 05, drawings come alive at midnight) = the suburb + Ren's hedge, Paper Boxes on every porch,
a school at the west end, a little park at the east end, and an interior set (Ren and Leo's house) away from the street.

usage: python3 tools/gen_map_midnight.py  ->  shared/maps/midnight_town.json
Same part schema as gen_map_suburb.py, plus optional fields:
  text   {"text", "color", "bg", "face"}            a sign (SurfaceGui in Studio)
  light  {"color": [r,g,b], "i": intensity, "r": range}   an always-on PointLight at the part (Studio: PointLight)
Key spots (story coordinates; actors stand at y = 0.2 + h):
  Ren's house (outside): north house cx=-12, front door (-15.4,-27), walkway x=-15.4 from z=-29.8 to the sidewalk (z=-13);
                         hedge along z=-16.5 (x -28..-17.6 and -13.2..2), gap at the walkway; prop 'hedge_break' fills x 2..9.
  School      : front doors at (-212, -26.5) facing +Z ; flagpole (-196,-22)
  Park        : bench (214,-20), swings (226,-28), trees around x 200..240, z -40..-16
  INTERIOR SET: origin X0=420 (z 0). Ground floor: floor top y=0.2 (h=0); ceiling/upper floor top y=13.6 (h=13.4).
     front wall z=-13 with the front door at x=X0-8 (opens outward to a porch + lawn at z<-13)
     Mom's desk: against the left wall, top y=3.4, centre (X0-13.3, z=3); the eraser lies at (X0-13.2, 3.75, 3.4)
     dining table: centre (X0-1, z=6), top y=3.0, chairs at x X0-4.5 / X0+2.5 and z 3 / 9
     stairs: x X0+10..X0+15, bottom step z=-8 (h 0) up to the landing at z=+10 (h 13.4)
     Leo's room (upstairs): x X0-16..X0+8.5; desk against the left wall: top y=16.2, centre (X0-14.4, z=-1);
       Leo's chair (X0-11.6, z=-1); Paper Box (X0-5, z=-10.6); bed x X0-15..X0-9, z 6..12.6; clock on the front wall at
       (X0-9, 22.4, -12.75); window on the back wall; doorway to the landing in the wall x=X0+8.5, z 1..6.
"""
import json
import math
import os
import random

here = os.path.dirname(__file__)
base = json.load(open(os.path.join(here, '..', 'shared', 'maps', 'suburb.json')))
parts = base['parts']
R = random.Random(505)


def add(shape, size, pos, color, mat='SmoothPlastic', rot=None, name='Part', **kw):
    p = {'shape': shape, 'size': [round(v, 3) for v in size], 'pos': [round(v, 3) for v in pos], 'color': list(color), 'mat': mat, 'name': name}
    if rot:
        p['rot'] = list(rot)
    p.update(kw)
    parts.append(p)
    return p


WHITE = (245, 245, 240)
HEDGE = (52, 112, 52)
WOOD = (150, 98, 56)
DKW = (110, 70, 38)


def paper_box(x, z, yaw=0, y=0.2, name='PaperBox'):
    """a Paper Box on a porch (static set dressing; the hero box in Leo's room is a prop)"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    def P(size, local, col, mat='WoodPlanks', **kw):
        lx, ly, lz = local
        add('Block', size, (x + lx * c + lz * s, y + ly, z - lx * s + lz * c), col, mat, rot=(0, yaw, 0), name=name, **kw)
    P((3.0, 1.9, 2.0), (0, 0.95, 0), WOOD)
    P((3.1, 0.38, 2.1), (0, 2.09, 0), WOOD)
    P((3.14, 0.1, 2.14), (0, 2.3, 0), DKW, 'Wood')
    P((0.5, 0.45, 0.22), (0, 0.82, -1.1), (214, 176, 70), 'Metal')
    P((1.9, 0.5, 0.05), (0, 1.45, -1.03), (246, 232, 196), 'SmoothPlastic',
      text={'text': 'PAPER BOX', 'color': [170, 30, 30], 'bg': [246, 232, 196]})


# ---------------------------------------------------------------- Ren's house (north, cx=-12): hedge + porch box
for (x0, x1) in ((-28.0, -17.6), (-13.2, -6.5)):   # x -6.5..1.5 is the prop 'hedge' the giant crashes through
    add('Block', (x1 - x0, 3.2, 2.4), ((x0 + x1) / 2, 1.6, -16.5), HEDGE, 'Grass', name='Hedge')
    for k in range(int((x1 - x0) / 1.4)):
        add('Ball', (1.9, 1.3, 2.5), (x0 + 0.7 + k * 1.4, 3.15, -16.5 + R.uniform(-0.15, 0.15)), (58 + R.randint(-8, 8), 124, 56), 'Grass', name='HedgeTop')
paper_box(-20.5, -25.6, 180)
# every house has a Paper Box: one on each porch (north houses face +Z, south houses face -Z)
for i, cx in enumerate(range(-150, 151, 46)):
    if cx not in (-12, 34):   # cx=34 gets the hero prop box (story action: locked at eleven)
        paper_box(cx - 3.36 - 5.0, -25.6, 180)
    paper_box(cx + 23 + 3.36 + 5.0, 25.6, 0)

# ---------------------------------------------------------------- school (west end, north side)
SX, SZ = -212, -40
BR = (176, 82, 64)
add('Block', (46, 18, 24), (SX, 9.8, SZ - 2), BR, 'Brick', name='School')
add('Block', (47, 1.2, 25), (SX, 19.4, SZ - 2), (90, 90, 96), 'Concrete', name='SchoolRoof')
add('Block', (12, 4, 0.6), (SX, 15.6, SZ + 10.3), (250, 250, 245), text={'text': 'SCHOOL', 'color': [30, 60, 140], 'bg': [250, 250, 245], 'face': 'Back'}, name='SchoolSign')
add('Block', (8.4, 8.6, 0.4), (SX, 4.9, SZ + 10.1), WHITE, name='SchoolDoorFrame')
for s in (-1, 1):
    add('Block', (3.6, 7.6, 0.4), (SX + s * 1.95, 4.4, SZ + 10.2), (60, 110, 190), name='SchoolDoor')
    add('Block', (1.6, 2.4, 0.42), (SX + s * 1.95, 6.0, SZ + 10.25), (180, 220, 240), 'Glass', name='SchoolDoorGlass')
for k in range(-2, 3):
    if k == 0:
        continue
    for row in (0, 1):
        add('Block', (6.0, 4.0, 0.36), (SX + k * 9.5, 6.0 + row * 7, SZ + 10.15), WHITE, name='SchoolWinFrame')
        add('Block', (5.2, 3.3, 0.4), (SX + k * 9.5, 6.0 + row * 7, SZ + 10.2), (170, 210, 235), 'Glass', name='SchoolWindow')
add('Block', (14, 0.6, 6), (SX, 0.3, SZ + 13), (170, 166, 160), 'Concrete', name='SchoolSteps')
add('Block', (6, 0.4, 14.5), (SX, 0.2, SZ + 22.6), (184, 168, 142), 'Concrete', name='SchoolPath')
add('Cylinder', (16, 0.4, 0.4), (SX + 16, 8.2, -22), (200, 200, 205), 'Metal', rot=(0, 0, 90), name='Flagpole')
add('Block', (3.2, 2.0, 0.1), (SX + 17.7, 14.8, -22), (200, 40, 40), name='Flag')
add('Block', (4, 4, 0.3), (SX + 26, 6, -14.2), (250, 210, 60), rot=(0, 0, 45), name='SchoolZoneSign')
add('Cylinder', (6, 0.3, 0.3), (SX + 26, 3, -14.2), (120, 120, 126), 'Metal', rot=(0, 0, 90), name='SignPost')

# ---------------------------------------------------------------- park (east end, north side)
PX = 220
add('Block', (52, 0.1, 30), (PX, 0.05, -30), (96, 160, 66), 'Grass', name='ParkLawn')
add('Block', (5, 0.25, 1.6), (PX - 6, 1.8, -20), (150, 98, 56), 'WoodPlanks', name='Bench')
add('Block', (5, 1.4, 0.3), (PX - 6, 2.6, -19.3), (150, 98, 56), 'WoodPlanks', name='BenchBack')
for s in (-1, 1):
    add('Block', (0.3, 1.8, 1.4), (PX - 6 + s * 2.2, 0.9, -20), (50, 50, 54), 'Metal', name='BenchLeg')
add('Block', (12, 0.5, 0.5), (PX + 6, 9, -28), (220, 60, 60), 'Metal', name='SwingTop')
for s in (-1, 1):
    add('Block', (0.5, 9.4, 0.5), (PX + 6 + s * 6, 4.5, -29.5), (220, 60, 60), 'Metal', rot=(18, 0, 0), name='SwingLeg')
    add('Block', (0.5, 9.4, 0.5), (PX + 6 + s * 6, 4.5, -26.5), (220, 60, 60), 'Metal', rot=(-18, 0, 0), name='SwingLeg')
for k in (-1, 1):
    add('Block', (1.8, 0.2, 0.9), (PX + 6 + k * 2.5, 2.2, -28), (40, 40, 44), name='SwingSeat')
    for s in (-1, 1):
        add('Block', (0.08, 6.7, 0.08), (PX + 6 + k * 2.5 + s * 0.8, 5.6, -28), (160, 160, 166), 'Metal', name='SwingChain')
for (tx, tz, s_) in [(PX - 20, -38, 1.1), (PX + 18, -40, 1.0), (PX - 14, -42, 0.9), (PX + 22, -22, 1.2), (PX - 22, -24, 0.95)]:
    add('Cylinder', (6 * s_, 1.3 * s_, 1.3 * s_), (tx, 3 * s_, tz), (110, 76, 50), 'Wood', rot=(0, 0, 90), name='ParkTrunk')
    add('Ball', (8 * s_, 7 * s_, 8 * s_), (tx, 8 * s_, tz), (70, 140, 60), 'Grass', name='ParkCanopy')

# ================================================================ INTERIOR SET (Ren and Leo's house), origin X0
X0 = 420.0
FL = (176, 124, 80)          # floor planks
WALL1 = (236, 226, 204)      # downstairs wallpaper (cream)
WALL2 = (170, 204, 236)      # Leo's room (sky blue)
TRIM = (250, 250, 244)
H1 = 13.4                    # upstairs floor top
CEIL = 13.0                  # ground floor ceiling height (above the floor top 0.2 -> ceiling bottom at 13.2)


def ix(x):
    return X0 + x


def box(size, pos, col, mat='SmoothPlastic', name='Set', **kw):
    return add('Block', size, (ix(pos[0]), pos[1], pos[2]), col, mat, name=name, **kw)


# --- ground floor
box((34, 0.4, 28), (0, 0.0, 0), FL, 'WoodPlanks', name='Floor1')
# walls: front (z=-13) with a door gap at x -10..-6, back (z=+13), left (x=-16), right (x=+16)
box((6.0, 13.2, 0.6), (-13.0, 6.8, -13.3), WALL1, name='Wall1F')
box((22.0, 13.2, 0.6), (5.0, 6.8, -13.3), WALL1, name='Wall1F')
box((4.0, 5.4, 0.6), (-8.0, 10.7, -13.3), WALL1, name='Wall1F')
box((34, 13.2, 0.6), (0, 6.8, 13.3), WALL1, name='Wall1B')
box((0.6, 13.2, 28), (-16.3, 6.8, 0), WALL1, name='Wall1L')
box((0.6, 13.2, 28), (16.3, 6.8, 0), WALL1, name='Wall1R')
for z in (-12.95, 12.95):                 # skirting boards
    box((32.6, 0.7, 0.12), (0, 0.55, z), TRIM, name='Skirting')
# front door (open, swung in against the wall) + frame + porch light
for s in (-1, 1):
    box((0.4, 8.0, 0.8), (-8.0 + s * 2.2, 4.2, -13.3), TRIM, name='DoorPost')
box((4.8, 0.4, 0.8), (-8.0, 8.2, -13.3), TRIM, name='DoorLintel')
box((0.3, 7.6, 3.6), (-10.0, 4.0, -11.3), (140, 50, 46), 'WoodPlanks', name='FrontDoor')
box((0.3, 0.3, 0.3), (-9.8, 3.8, -9.9), (220, 190, 90), 'Metal', name='Knob')
# porch outside the door + a bit of lawn and hedge for shots looking out at night
box((10, 0.4, 5), (-8, 0.0, -16.0), (170, 166, 158), 'Concrete', name='Porch')
box((40, 0.2, 26), (-2, -0.05, -31), (70, 120, 52), 'Grass', name='SetLawn')
box((24, 3.2, 2.4), (-8, 1.6, -26), HEDGE, 'Grass', name='SetHedge')
# living room: sofa, rug, lamp, pictures, window on the left wall
box((10, 0.1, 7), (2.5, 0.25, -6), (180, 70, 70), 'Fabric', name='Rug')
box((9, 1.6, 3), (3, 1.0, -11.2), (80, 120, 160), 'Fabric', name='Sofa')
box((9, 2.4, 0.9), (3, 2.4, -12.6), (70, 108, 146), 'Fabric', name='SofaBack')
for s in (-1, 1):
    box((0.9, 2.2, 3), (3 + s * 4.5, 1.3, -11.2), (70, 108, 146), 'Fabric', name='SofaArm')
box((0.6, 4.4, 6), (-16.0, 6.6, -6), TRIM, name='WindowFrame')
box((0.62, 3.8, 5.4), (-16.0, 6.6, -6), (40, 60, 110), 'Glass', name='Window')
for (x, y, c) in [(8, 8, (220, 120, 60)), (12, 7.5, (90, 160, 90)), (-3, 8.5, (240, 200, 70))]:
    box((2.6, 2.0, 0.2), (x, y, 12.9), (120, 80, 50), name='PictureFrame')
    box((2.1, 1.5, 0.22), (x, y, 12.85), c, name='Picture')
# ceiling lamps (warm)
for (x, z) in ((-4, -4), (6, 4), (-10, 6)):
    box((1.6, 0.5, 1.6), (x, 12.9, z), (255, 236, 190), 'Neon', name='CeilingLamp', light={'color': [255, 214, 160], 'i': 60, 'r': 26})
# Mom's desk (left wall) with a desk lamp, papers and a pencil cup
DX, DZ = -13.3, 3.0
box((3.4, 0.4, 7), (DX, 3.2, DZ), (120, 84, 54), 'WoodPlanks', name='MomDesk')
for sx in (-1, 1):
    for sz in (-1, 1):
        box((0.4, 3.0, 0.4), (DX + sx * 1.4, 1.6, DZ + sz * 3.2), (100, 70, 44), 'Wood', name='DeskLeg')
box((2.2, 0.06, 1.6), (DX + 0.2, 3.43, DZ - 1.8), (250, 250, 245), name='DeskPapers')
box((0.6, 0.9, 0.6), (DX - 0.6, 3.85, DZ + 2.6), (60, 120, 200), name='PencilCup')
box((0.12, 0.5, 0.12), (DX - 0.6, 4.4, DZ + 2.6), (250, 200, 40), name='Pencil')
box((0.8, 0.2, 0.8), (DX - 0.8, 3.5, DZ - 2.8), (40, 40, 44), 'Metal', name='DeskLampBase')
box((0.15, 2.0, 0.15), (DX - 0.8, 4.5, DZ - 2.8), (40, 40, 44), 'Metal', name='DeskLampArm')
box((1.0, 0.5, 1.0), (DX - 0.4, 5.5, DZ - 2.6), (250, 220, 120), 'Neon', name='DeskLampHead', light={'color': [255, 220, 160], 'i': 30, 'r': 14})
box((2.2, 3.0, 0.3), (DX - 1.2, 6.8, DZ), (250, 250, 245), name='MomNote', text={'text': 'MOM\'S DESK\nkeep out!', 'color': [60, 60, 70], 'bg': [250, 250, 245]}, rot=(0, 90, 0))
# dining table
TX_, TZ_ = -1.0, 6.0
box((8, 0.4, 5), (TX_, 2.8, TZ_), (150, 100, 60), 'WoodPlanks', name='Table')
for sx in (-1, 1):
    for sz in (-1, 1):
        box((0.5, 2.6, 0.5), (TX_ + sx * 3.5, 1.4, TZ_ + sz * 2.0), (120, 80, 48), 'Wood', name='TableLeg')
for (x, z) in ((TX_ - 2, TZ_), (TX_ + 2, TZ_)):
    box((1.6, 0.2, 1.6), (x, 3.1, z), (250, 250, 250), name='Plate')
    box((1.0, 0.3, 1.0), (x, 3.3, z), (230, 160, 60), name='Food')
for (x, z, yaw) in ((TX_ - 2, TZ_ - 3.2, 0), (TX_ + 2, TZ_ - 3.2, 0)):
    box((2.2, 0.4, 2.2), (x, 1.9, z), (120, 80, 48), 'WoodPlanks', name='Chair')
    box((2.2, 3.0, 0.4), (x, 3.4, z - 1.0), (120, 80, 48), 'WoodPlanks', name='ChairBack')
# stairs (right side), x 10..15: bottom step at z=-8 up to the landing at z=+10, h 0 -> 13.4
N = 18
for k in range(N):
    y_top = 0.2 + (k + 1) * (H1 - 0.2) / N
    z = -8.0 + k * 1.0
    box((5.0, y_top, 1.0), (12.5, y_top / 2, z + 0.5), FL, 'WoodPlanks', name='Step')
box((0.3, 0.3, 19), (9.8, 3.4 + 6.7, 1.0), TRIM, rot=(-math.degrees(math.atan2(H1, 18)), 0, 0), name='Banister')
for k in range(0, N, 3):
    y_top = 0.2 + (k + 1) * (H1 - 0.2) / N
    box((0.2, 3.2, 0.2), (9.8, y_top + 1.6, -8.0 + k * 1.0 + 0.5), TRIM, name='Baluster')

# --- upstairs floor (ceiling of the ground floor), with a hole over the stairs (x 9.6..16, z -8.5..10)
box((25.6, 0.4, 28), (-3.2, H1 - 0.2, 0), FL, 'WoodPlanks', name='Floor2')
box((6.4, 0.4, 4.5), (12.8, H1 - 0.2, -11.0), FL, 'WoodPlanks', name='Floor2')
box((6.4, 0.4, 3.0), (12.8, H1 - 0.2, 11.5), FL, 'WoodPlanks', name='Floor2')   # landing
box((34, 0.4, 28), (0, H1 + 13.2, 0), (240, 240, 236), name='Ceiling2')
# upstairs walls
box((32.6, 13.2, 0.6), (0, H1 + 6.6, -13.3), WALL2, name='Wall2F')
box((32.6, 13.2, 0.6), (0, H1 + 6.6, 13.3), WALL2, name='Wall2B')
box((0.6, 13.2, 28), (-16.3, H1 + 6.6, 0), WALL2, name='Wall2L')
box((0.6, 13.2, 28), (16.3, H1 + 6.6, 0), WALL1, name='Wall2R')
# the wall between Leo's room and the landing (x=8.5) with a doorway z 1..6
box((0.5, 13.2, 14.0), (8.5, H1 + 6.6, -6.0), WALL2, name='Wall2Mid')
box((0.5, 13.2, 7.0), (8.5, H1 + 6.6, 9.5), WALL2, name='Wall2Mid')
box((0.5, 5.0, 5.0), (8.5, H1 + 10.7, 3.5), WALL2, name='Wall2Mid')
for z in (1.0, 6.0):
    box((0.7, 8.4, 0.4), (8.5, H1 + 4.2, z), TRIM, name='DoorPost2')
box((0.7, 0.4, 5.4), (8.5, H1 + 8.2, 3.5), TRIM, name='DoorLintel2')
# landing railing round the stair hole
box((0.25, 0.3, 18.5), (9.7, H1 + 3.0, 0.75), TRIM, name='Railing')
for k in range(10):
    box((0.2, 3.0, 0.2), (9.7, H1 + 1.5, -8.0 + k * 2.0), TRIM, name='Baluster2')
for z in (-12.95, 12.95):
    box((32.6, 0.7, 0.12), (0, H1 + 0.35, z), TRIM, name='Skirting2')
# Leo's room: rug, bed, desk, chair, lamp, window with the night sky, drawings everywhere
box((12, 0.1, 10), (-4, H1 + 0.05, 0), (250, 200, 80), 'Fabric', name='Rug2')
box((6.4, 1.6, 7.0), (-12.2, H1 + 0.8, 9.3), (120, 84, 54), 'Wood', name='BedFrame')
box((6.0, 0.8, 6.6), (-12.2, H1 + 2.0, 9.3), (250, 250, 250), 'Fabric', name='Mattress')
box((6.1, 0.5, 4.6), (-12.2, H1 + 2.5, 8.2), (70, 120, 200), 'Fabric', name='Blanket')
box((3.2, 0.7, 1.6), (-12.2, H1 + 2.7, 11.6), (250, 250, 245), 'Fabric', name='Pillow')
box((6.4, 4.0, 0.5), (-12.2, H1 + 2.0, 12.8), (120, 84, 54), 'Wood', name='Headboard')
LDX, LDZ = -14.4, -1.0
box((3.4, 0.4, 6.4), (LDX, H1 + 2.6, LDZ), (230, 230, 228), name='LeoDesk')
for sx in (-1, 1):
    for sz in (-1, 1):
        box((0.35, 2.6, 0.35), (LDX + sx * 1.4, H1 + 1.3, LDZ + sz * 2.9), (90, 140, 210), name='DeskLeg2')
box((0.8, 0.2, 0.8), (LDX - 0.9, H1 + 2.9, LDZ + 2.4), (230, 70, 70), 'Metal', name='LampBase2')
box((0.15, 1.8, 0.15), (LDX - 0.9, H1 + 3.8, LDZ + 2.4), (230, 70, 70), 'Metal', name='LampArm2')
box((0.9, 0.5, 0.9), (LDX - 0.5, H1 + 4.8, LDZ + 2.2), (255, 230, 150), 'Neon', name='LeoLamp', light={'color': [255, 210, 150], 'i': 26, 'r': 16})
box((1.0, 1.2, 0.8), (LDX - 0.8, H1 + 3.4, LDZ - 2.6), (250, 200, 40), name='CrayonCup')
CX_ = -11.6
box((2.2, 0.3, 2.2), (CX_, H1 + 1.65, LDZ), (230, 90, 70), name='LeoChair')
box((0.3, 1.7, 2.2), (CX_ + 1.0, H1 + 2.45, LDZ), (230, 90, 70), name='LeoChairBack')
for sx in (-1, 1):
    for sz in (-1, 1):
        box((0.25, 1.6, 0.25), (CX_ + sx * 0.9, H1 + 0.8, LDZ + sz * 0.9), (60, 60, 66), 'Metal', name='ChairLeg2')
# window on the back wall, night sky + moon behind it
box((7.0, 6.0, 0.7), (0, H1 + 7.0, 13.2), TRIM, name='WindowFrame2')
box((6.2, 5.2, 0.72), (0, H1 + 7.0, 13.2), (30, 40, 90), 'Glass', name='Window2')
box((0.16, 5.2, 0.8), (0, H1 + 7.0, 13.2), TRIM, name='Mullion2')
box((6.2, 0.16, 0.8), (0, H1 + 7.0, 13.2), TRIM, name='Mullion2')
add('Ball', (2.2, 2.2, 0.3), (ix(1.6), H1 + 8.4, 13.75), (250, 246, 210), 'Neon', name='Moon')
# drawings taped all over the walls (Leo draws everything)
COLS = [(240, 90, 80), (250, 200, 50), (90, 170, 90), (80, 140, 230), (170, 100, 210), (250, 140, 60)]
spots = [(-14, 21.8, 'F'), (-6, 22.5, 'F'), (-2, 20.0, 'F'), (3, 22.6, 'F'), (6.4, 19.6, 'F'), (-4, 24.0, 'F'),
         (-12, 22.0, 'B'), (-7, 20.6, 'B'), (5, 21.6, 'B'), (-8.5, 24.4, 'B'),
         (-8, 22.0, 'L'), (6, 20.8, 'L'), (9, 23.4, 'L'), (-5, 24.2, 'L')]
for (u, y, side) in spots:
    w, h = R.uniform(1.6, 2.2), R.uniform(2.0, 2.6)
    if side == 'F':
        pos, sz = (u, y, -12.9), (w, h, 0.06)
    elif side == 'B':
        pos, sz = (u, y, 12.9), (w, h, 0.06)
    else:
        pos, sz = (-15.9, y, u), (0.06, h, w)
    tilt = (0, 0, R.uniform(-8, 8)) if side != 'L' else (R.uniform(-8, 8), 0, 0)
    box(sz, pos, (252, 250, 240), name='Drawing', rot=tilt)
    for k in range(R.randint(2, 3)):     # crayon blobs on each drawing
        c = R.choice(COLS)
        ww, hh = w * R.uniform(0.25, 0.5), h * R.uniform(0.15, 0.35)
        du, dv = R.uniform(-w / 4, w / 4), R.uniform(-h / 4, h / 4)
        if side == 'F':
            box((ww, hh, 0.04), (u + du, y + dv, -12.85), c, name='DrawingInk', rot=tilt)
        elif side == 'B':
            box((ww, hh, 0.04), (u + du, y + dv, 12.85), c, name='DrawingInk', rot=tilt)
        else:
            box((0.04, hh, ww), (-15.85, y + dv, u + du), c, name='DrawingInk', rot=tilt)
# ceiling light upstairs (dim at night) + hallway light on the landing
box((1.8, 0.5, 1.8), (-4, H1 + 12.9, 0), (255, 236, 190), 'Neon', name='CeilingLamp2', light={'color': [255, 214, 160], 'i': 12, 'r': 26})
box((1.2, 0.4, 1.2), (12.8, H1 + 12.9, 6), (255, 236, 190), 'Neon', name='HallLamp', light={'color': [255, 214, 160], 'i': 30, 'r': 20})

out = os.path.join(here, '..', 'shared', 'maps', 'midnight_town.json')
# the street lamp by Ren's hedge is a story prop ('streetlight'): the giant knocks it down
parts = [q for q in parts if not (q.get('name', '').startswith('Lamp') and q['pos'][0] == -5 and q['pos'][2] < -10)]
json.dump({'name': 'midnight_town', 'parts': parts}, open(out, 'w'), separators=(',', ':'))
print(f'wrote {len(parts)} parts -> {os.path.normpath(out)}')
