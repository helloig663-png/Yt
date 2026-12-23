"""Map 'call_town' (story 11, Call From Tomorrow): Maple Street by day and night, Ren's hollow house, the school, Milo's room.

usage: python3 tools/gen_map_call.py  ->  shared/maps/call_town.json
Floors, porch and lawn all stand at y 0.2 (no steps): anyone can walk from the street through the door and into the kitchen.
  STREET   road along X at z 0, sidewalks z +-10.5. North fronts z -27, south fronts z +27.
  REN      x -32..8, z -53..-27, a REAL hollow ground floor (ceiling y 11.2):
     DOOR    gap x -28..-24, y to 7.8, in the front wall (z -27.3). Story props lock_door / house_door: pos (-24.1, 0.2, -27.3) yaw 180
             (runs toward -X, outside faces +Z). Doorbell camera prop (-22.7, 4.2, -26.85) yaw 180. Doormat (-26, 0.2, -25).
     HALL    x -32..-20, z -52.4..-27.6: stairs up the left wall, coats, console, mirror, photos.   An archway (z -46..-34) opens into the
     KITCHEN x -20..8: table centre (-3, -35.5), 9 x 4.6, top y 3.0; seats (top y 1.8): back (-5, -39.2) and (-1, -39.2) yaw 180, ends (-9, -35.5) yaw 270
             and (3, -35.5) yaw 90. Nothing on the window side: the WINDOW is x -9..3, y 3.2..9.2. Counters on the back wall, island (-3, -45).
     OUTSIDE THE WINDOW: stand at (-3, -20); flower bed z -26.3..-24.6.      Lawn, path x -26, driveway x -42..-35.
  MILO     north cx 126 (door x 122): green bungalow, orange door, a hoop on the garage.       SCHOOL  north cx -235, doors at (-235, z -27).
  BUS STOP south sidewalk x -88, z 13..16.
  MILO'S ROOM  X1=600, W 28, D 24, H 11 (x 586..614, z -12..12): beanbags (596.5, -1) and (603.5, -1), low table (600, 1.2) top y 1.5 for the tablet,
             desk on the back wall, loft bed on the right, umbrella shrine on the left wall, night window on the back wall.
"""
import json
import math
import os
import random

here = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(here, '..', 'shared', 'maps', 'suburb.json')))
R = random.Random(1111)
DROP = ('Truck', 'Windshield', 'Wheel', 'Ramp', 'Box', 'Tape', 'Leaves')
KEEP = ('Sidewalk', 'Curb', 'Joint', 'Baseplate', 'Road', 'EdgeLine', 'LaneDash', 'Lamp', 'Zebra')
parts = []
for p in base['parts']:
    n = p.get('name', '')
    if n.startswith(DROP) or not n.startswith(KEEP):
        continue
    if n.startswith('Lamp') and abs(p['pos'][0] + 5) < 1.5 and p['pos'][2] < 0:
        p['pos'][0] += 19.0                                                       # the lamp post that stood in front of the kitchen window
    parts.append(p)
PALETTE, _hc = [((200, 200, 200), (90, 90, 90))], {}
REN_DOOR = -26.0
_k = open(os.path.join(here, 'gen_map_knock.py')).read()
exec(_k[_k.index('def add('):_k.index("# Ren's house: sky-blue siding")])
exec(_k[_k.index('# ---------------------------------------------------------------- interior helpers'):_k.index("# ---------------------------------------------------------------- REN's HOUSE (X0)")])
_s = open(os.path.join(here, 'gen_map_snow.py')).read()
SNOW, SNOW_D, ICE = [242, 246, 252], [226, 234, 246], [196, 224, 246]
exec(_s[_s.index('def turn_south('):_s.index('# ---- the street: five designs')])


# ---- summer instead of snow: flower beds, green bushes, leafy trees
def tint(c):
    """one of three shades of a colour (every colour + textured material costs a texture: random tints ate gigabytes of memory)"""
    d = R.choice((-9, 0, 10))
    return [max(0, min(255, q + d)) for q in c]


def bush(x, z, s=2.4, c=(70, 122, 58), flowers=None):
    for k in range(5):
        a = k * 1.257
        add('Ball', (s * 0.72, s * 0.7, s * 0.72), (x + math.cos(a) * s * 0.26, s * 0.32, z + math.sin(a) * s * 0.26), tint(c), 'Grass', name='Bush')
    add('Ball', (s * 0.8, s * 0.7, s * 0.8), (x, s * 0.5, z), c, 'Grass', name='Bush')
    if flowers:
        for k in range(9):
            a, e = k * 2.4, R.uniform(0.2, 1.2)
            add('Ball', (0.3, 0.3, 0.3), (x + math.cos(a) * math.cos(e) * s * 0.52, s * 0.42 + math.sin(e) * s * 0.4, z + math.sin(a) * math.cos(e) * s * 0.52), flowers, name='BushFlower')


def drifts(cx, W, D, front=F, skip=()):
    x, k = cx - W / 2 + 1.4, 0
    cols = [(240, 90, 120), (255, 220, 90), (250, 250, 250), (170, 110, 220)]
    while x < cx + W / 2 - 1.0:
        if not any(a - 1 <= x <= b + 1 for a, b in skip):
            bush(x, front + 1.7, R.uniform(1.7, 2.3), (66, 118, 56), cols[(k + int(abs(cx))) % 4] if k % 2 else None)
        x += R.uniform(2.3, 3.0)
        k += 1


def tree(x, z, k=1.0, c=(84, 134, 62)):
    add('Cylinder', (9.0 * k, 1.3 * k, 1.3 * k), (x, 4.5 * k, z), (104, 78, 56), 'Wood', rot=(0, 0, 90), name='Trunk')
    for a, r, y, L in ((20, 34, 7.6, 4.4), (150, 40, 8.2, 4.0), (265, 32, 8.0, 4.2)):
        add('Cylinder', (L * k, 0.6 * k, 0.6 * k), (x + math.cos(math.radians(a)) * 1.3 * k, y * k, z - math.sin(math.radians(a)) * 1.3 * k), (104, 78, 56), 'Wood', rot=(0, a, 90 - r), name='Branch')
    for j in range(15):
        a, u = j * 2.4, j / 14
        q = (3.8 * math.sqrt(1 - (2 * u - 1) ** 2) + 0.4) * k
        s = R.uniform(4.2, 5.8) * k
        add('Ball', (s, s * 0.86, s), (x + math.cos(a) * q, (8.2 + u * 6.2) * k, z + math.sin(a) * q), tint(c), 'Grass', name='Leaf')


def fence(x0, x1, z, col=WHITE):
    for y in (1.0, 2.2):
        add('Block', (x1 - x0, 0.26, 0.16), ((x0 + x1) / 2, y, z), col, name='FenceRail')
    x = x0 + 0.3
    while x < x1:
        add('Block', (0.46, 2.7, 0.14), (x, 1.45, z + 0.16), col, name='Picket')
        add('Wedge', (0.14, 0.3, 0.23), (x - 0.115, 2.95, z + 0.16), col, rot=(0, 90, 0), name='PicketTip')
        add('Wedge', (0.14, 0.3, 0.23), (x + 0.115, 2.95, z + 0.16), col, rot=(0, -90, 0), name='PicketTip')
        x += 0.92


# ================================================================ the neighbours (every light off: only Ren's house glows)
cottage(-150.0, -150.0, (236, 226, 204), (70, 50, 36), (60, 56, 60), (60, 90, 60), name='NCot')
colonial(-104.0, -104.0, (170, 76, 60), 'Brick', WHITE, (50, 52, 60), (30, 50, 40), (30, 50, 40), name='NCol')
bungalow(-62.0, -58.0, (214, 170, 120), WHITE, (92, 66, 56), (60, 110, 160), name='NBun', garage=-1)
colonial(34.0, 34.0, (176, 200, 214), 'WoodPlanks', WHITE, (62, 66, 78), (40, 60, 96), (200, 70, 60), name='NCol2', W=28.0)
house(80.0, 76.64, (224, 150, 130), WHITE, (90, 60, 60), shutter=(110, 50, 60), door=(110, 50, 60), flowers=[(255, 255, 255), (250, 200, 60)], chimney=-1, name='NGab')
bungalow(126.0, 122.0, (126, 160, 118), WHITE, (62, 64, 70), (240, 130, 50), stone=(170, 160, 150), name='Milo', garage=1)
GX = 126 + 19.5                                                                                 # Milo's basketball hoop over the garage door
add('Block', (4.2, 2.8, 0.2), (GX, 9.4, F + 1.3), WHITE, name='HoopBoard')
add('Block', (1.5, 1.1, 0.06), (GX, 9.1, F + 1.43), (240, 90, 60), name='HoopSquare'), add('Block', (1.2, 0.8, 0.08), (GX, 9.1, F + 1.45), WHITE, name='HoopSquare')
add('Torus', (1.6, 1.6, 1.6), (GX, 8.4, F + 2.3), (240, 100, 40), 'Metal', rot=(90, 0, 0), tube=0.05, name='HoopRing')
for k in range(10):
    a = k * math.pi / 5
    add('Cylinder', (1.3, 0.05, 0.05), (GX + math.cos(a) * 0.65, 7.8, F + 2.3 + math.sin(a) * 0.65), (250, 250, 250), rot=(0, 0, 90), name='HoopNet')
add('Ball', (1.2, 1.2, 1.2), (GX - 6.5, 0.6, F + 7.0), (236, 126, 50), name='Basketball')


def south(fn, cx, *a, **kw):
    i0 = len(parts)
    fn(cx, *a, **kw)
    turn_south(i0, cx)


south(house, -127.0, -130.36, (176, 196, 210), WHITE, (60, 64, 76), shutter=(150, 50, 50), door=(150, 50, 50), flowers=[(240, 90, 90)], chimney=1, name='SGab')
south(bungalow, -45.0, -41.0, (220, 214, 200), WHITE, (90, 54, 50), (40, 70, 60), name='SBun', garage=0)
south(cottage, -12.0, -12.0, (240, 232, 214), (90, 60, 40), (90, 50, 44), (140, 40, 40), name='SCot')
south(victorian, 24.0, 27.36, (150, 170, 168), (236, 236, 230), (64, 58, 74), (50, 84, 92), turret=1, door=(120, 50, 60), chimney=1, name='SVic')
south(cottage, 62.0, 62.0, (214, 226, 232), (60, 70, 90), (70, 60, 90), (90, 40, 70), name='SCot2')
south(colonial, 103.0, 103.0, (200, 170, 130), 'Brick', WHITE, (60, 56, 52), (90, 40, 40), (90, 40, 40), name='SCol')
south(house, 149.0, 145.64, (200, 170, 200), WHITE, (70, 60, 80), shutter=(80, 60, 110), door=(80, 60, 110), flowers=None, chimney=-1, name='SGab2')
parts[:] = [p for p in parts if not p.get('name', '').endswith(('Icicle', 'HipSnow', 'SpireSnow', 'Track'))]
for p in parts:
    if p.get('name', '').endswith(('ColFascia', 'Col2Fascia')):                                    # the eave board belongs right under the roof's edge
        p['pos'][2] += -0.95 if p['pos'][2] < 0 and p['pos'][2] > F else (0.95 if p['pos'][2] < -F else 0)
for x in (-150, -104, -62, 34, 80, 126):
    mailbox(x + 9.0, -13.9, [(200, 50, 50), (60, 60, 70), (50, 90, 170)][int(abs(x)) % 3])
for x in (-127, -45, -12, 24, 62, 103, 149):
    mailbox(x - 7.5, 13.9, [(200, 50, 50), (60, 60, 70), (50, 90, 170)][int(abs(x)) % 3])
for x, z, k, c in ((-127, -20, 1.0, (84, 134, 62)), (-44, -40, 0.95, (110, 140, 60)), (14, -20.5, 0.9, (84, 134, 62)), (57, -19, 1.05, (96, 140, 58)), (103, -20, 1.0, (84, 134, 62)), (-104, 21, 1.05, (96, 140, 58)), (-73, 20, 0.95, (110, 140, 60)),
                   (43.5, 20, 0.9, (84, 134, 62)), (84, 20, 1.0, (84, 134, 62)), (126, 20, 1.0, (96, 140, 58)), (-172, -19, 1.1, (84, 134, 62)), (-160, 21, 1.1, (96, 140, 58)), (172, -20, 1.1, (96, 140, 58)), (176, 21, 1.0, (84, 134, 62))):
    tree(x, z, k, c)
fence(-119, -110, -14.6), fence(66, 74, -14.6), fence(-24, -14, 14.6), fence(94, 101, 14.6, (214, 200, 176))

# ================================================================ REN'S HOUSE: hollow ground floor
RL, RR, RB = -32.0, 8.0, -53.0                     # left, right, back
CW, SID, TRIM, ROOF = (244, 236, 214), (206, 210, 206), (244, 244, 240), (62, 66, 78)
HB, H1 = 0.2, 11.2                                  # floor, ceiling
WARM_LIT = (255, 214, 146)


def wall_z(z, x0, x1, y0, y1, holes, col, mat, t, name):
    """a wall in the plane z with rectangular holes [(x0, x1, y0, y1)]; one unbroken strip above the holes (no seams)"""
    if holes:
        yt = max(h[3] for h in holes)
        add('Block', (x1 - x0, y1 - yt, t), ((x0 + x1) / 2, (yt + y1) / 2, z), col, mat, name=name)
        y1 = yt
    xs = sorted({x0, x1} | {h[0] for h in holes} | {h[1] for h in holes})
    for a, b in zip(xs, xs[1:]):
        yb = y0
        for h in sorted([h for h in holes if h[0] <= (a + b) / 2 <= h[1]], key=lambda h: h[2]) + [(0, 0, y1, y1)]:
            if h[2] > yb + 0.01:
                add('Block', (b - a, h[2] - yb, t), ((a + b) / 2, (yb + h[2]) / 2, z), col, mat, name=name)
            yb = h[3]


def wall_x(x, z0, z1, y0, y1, holes, col, mat, t, name):
    if holes:
        yt = max(h[3] for h in holes)
        add('Block', (t, y1 - yt, z1 - z0), (x, (yt + y1) / 2, (z0 + z1) / 2), col, mat, name=name)
        y1 = yt
    zs = sorted({z0, z1} | {h[0] for h in holes} | {h[1] for h in holes})
    for a, b in zip(zs, zs[1:]):
        yb = y0
        for h in sorted([h for h in holes if h[0] <= (a + b) / 2 <= h[1]], key=lambda h: h[2]) + [(0, 0, y1, y1)]:
            if h[2] > yb + 0.01:
                add('Block', (t, h[2] - yb, b - a), (x, (yb + h[2]) / 2, (a + b) / 2), col, mat, name=name)
            yb = h[3]


DOOR_H, WIN_H = (-27.95, -24.05, 0.2, 7.66), (-9.0, 3.0, 3.2, 9.2)
SIDE_H = (-31.0, -29.6, 2.2, 7.2)                   # the narrow sidelight beside the door
HALLC, KITC = (214, 224, 220), (250, 226, 170)
# floor slab, outside skins, inside skins (hall sage, kitchen butter yellow)
add('Block', (40.0, 0.4, 26.0), (-12, 0.0, -40.0), (150, 146, 140), 'Concrete', name='RenSlab')
add('Block', (11.7, 0.1, 24.8), (-26, 0.16, -40.0), (146, 100, 62), 'WoodPlanks', name='HallFloor')
add('Block', (28.0, 0.1, 24.8), (-6, 0.165, -40.0), (178, 132, 86), 'WoodPlanks', name='KitFloor')
wall_z(-27.15, RL, RR, HB, 12.0, [DOOR_H, WIN_H, SIDE_H], SID, 'WoodPlanks', 0.3, 'RenSkinF')
wall_z(-27.45, RL + 0.3, -20.0, HB, H1, [DOOR_H, SIDE_H], HALLC, 'Wallpaper', 0.3, 'HallWallF')
wall_z(-27.45, -20.0, RR - 0.3, HB, H1, [WIN_H], KITC, 'SmoothPlastic', 0.3, 'KitWallF')
wall_z(RB + 0.15, RL, RR, HB, 12.0, [], SID, 'WoodPlanks', 0.3, 'RenSkinB')
wall_z(RB + 0.45, RL + 0.3, -20.0, HB, H1, [], HALLC, 'Wallpaper', 0.3, 'HallWallB')
wall_z(RB + 0.45, -20.0, RR - 0.3, HB, H1, [], KITC, 'SmoothPlastic', 0.3, 'KitWallB')
wall_x(RL + 0.15, RB + 0.3, -27.3, HB, 12.0, [], SID, 'WoodPlanks', 0.3, 'RenSkinL')
wall_x(RL + 0.45, RB + 0.6, -27.6, HB, H1, [], HALLC, 'Wallpaper', 0.3, 'HallWallL')
wall_x(RR - 0.15, RB + 0.3, -27.3, HB, 12.0, [], SID, 'WoodPlanks', 0.3, 'RenSkinR')
wall_x(RR - 0.45, RB + 0.6, -27.6, HB, H1, [], KITC, 'SmoothPlastic', 0.3, 'KitWallR')
ARCH = (-46.0, -34.0, 0.2, 8.6)
wall_x(-20.15, RB + 0.6, -27.6, HB, H1, [ARCH], HALLC, 'Wallpaper', 0.3, 'PartHall')
wall_x(-19.85, RB + 0.6, -27.6, HB, H1, [ARCH], KITC, 'SmoothPlastic', 0.3, 'PartKit')
for z in (ARCH[0] - 0.25, ARCH[1] + 0.25):          # arch trim
    add('Block', (0.9, 8.4, 0.5), (-20, 4.4, z), TRIM, name='ArchTrim')
add('Block', (0.94, 0.6, 13.2), (-20, 8.9, -40), TRIM, name='ArchTrim')
# ceilings: the hall has a stairwell hole at the back left
add('Block', (28.0, 0.4, 25.2), (-6, H1 + 0.2, -40.1), (252, 248, 238), name='KitCeil')
add('Block', (11.7, 0.4, 9.4), (-26, H1 + 0.2, -32.3), (250, 250, 246), name='HallCeil')
add('Block', (7.3, 0.4, 15.4), (-23.8, H1 + 0.2, -44.7), (250, 250, 246), name='HallCeil')
for k in range(4):
    add('Block', (27.4, 0.5, 0.7), (-6, H1 - 0.25, -48.5 + k * 5.7), (150, 104, 66), 'Wood', name='KitBeam')
# wainscot, skirting and crown
for x0, x1 in ((-19.7, -9.6), (3.6, 7.4)):
    add('Block', (x1 - x0, 3.0, 0.12), ((x0 + x1) / 2, 1.7, -27.66), TRIM, 'WoodPlanks', name='KitWainF')
add('Block', (13.2, 2.6, 0.12), (-3, 1.5, -27.66), TRIM, 'WoodPlanks', name='KitWainF')
add('Block', (0.12, 3.0, 24.7), (7.34, 1.7, -40.0), TRIM, 'WoodPlanks', name='KitWainR')
for z0, z1 in ((-52.4, -46.6), (-33.4, -27.7)):
    add('Block', (0.12, 3.0, z1 - z0), (-19.64, 1.7, (z0 + z1) / 2), TRIM, 'WoodPlanks', name='KitWainL')
    add('Block', (0.12, 3.0, z1 - z0), (-20.36, 1.7, (z0 + z1) / 2), TRIM, 'WoodPlanks', name='HallWainR')
add('Block', (0.12, 3.0, 8.0), (-31.34, 1.7, -31.7), TRIM, 'WoodPlanks', name='HallWainL')

# ---- the kitchen window: a white frame, slim bars, clear glass, gathered curtains, a sill inside and out
wx0, wx1, wy0, wy1 = WIN_H
wcx, wcy, ww, wh = (wx0 + wx1) / 2, (wy0 + wy1) / 2, wx1 - wx0, wy1 - wy0
for x in (wx0 - 0.3, wx1 + 0.3):
    add('Block', (0.6, wh + 1.2, 0.9), (x, wcy, -27.3), TRIM, name='KWinFrame')
for y in (wy0 - 0.3, wy1 + 0.3):
    add('Block', (ww, 0.6, 0.9), (wcx, y, -27.3), TRIM, name='KWinFrame')
for x in (wx0 + 3.0, wx1 - 3.0):
    add('Block', (0.26, wh, 0.3), (x, wcy, -27.3), TRIM, name='KWinBar')
for x in (wx0 + 1.5, wx1 - 1.5):
    add('Block', (2.74, 0.14, 0.2), (x, wcy + 0.6, -27.3), TRIM, name='KWinBar')
add('Block', (ww, wh, 0.06), (wcx, wcy, -27.3), (200, 220, 240), 'Glass', name='KWinGlass', transp=0.9)
add('Block', (ww + 2.2, 0.3, 1.0), (wcx, wy0 - 0.7, -26.7), TRIM, name='KWinSillOut')
add('Block', (ww + 1.6, 0.24, 0.9), (wcx, wy0 - 0.72, -28.0), TRIM, name='KWinSillIn')
add('Block', (ww + 2.4, 0.9, 0.3), (wcx, wy1 + 1.0, -26.86), TRIM, name='KWinHead')
add('Cylinder', (ww + 3.0, 0.16, 0.16), (wcx, wy1 + 0.75, -28.3), (150, 112, 40), 'Metal', name='KRod')
CUR = (226, 84, 74)
for s_ in (-1, 1):                                                                              # red gingham curtains, tied back
    for k in range(6):
        x = wcx + s_ * (ww / 2 + 0.95 - k * 0.36)
        add('Cylinder', (3.6, 0.42, 0.42), (x - s_ * 0.05, wy1 - 1.1, -28.3), CUR if k % 2 else (240, 130, 116), 'Fabric', rot=(0, 0, 90 + s_ * k * 1.6), name='KCurtain')
        add('Cylinder', (3.0, 0.4, 0.4), (wcx + s_ * (ww / 2 + 0.95 - k * 0.2), wy0 + 1.2, -28.3), CUR if k % 2 else (240, 130, 116), 'Fabric', rot=(0, 0, 90 - s_ * k * 1.2), name='KCurtain')
    add('Block', (1.5, 0.3, 0.56), (wcx + s_ * (ww / 2 + 0.45), wy0 + 2.75, -28.3), (255, 240, 220), 'Fabric', name='KTie')
for k in range(24):                                                                             # a frilled valance across the top
    add('Cylinder', (1.0, 0.56, 0.4), (wcx - ww / 2 - 0.9 + k * (ww + 1.8) / 23, wy1 + 0.2, -28.34), CUR if k % 2 else (240, 130, 116), 'Fabric', rot=(0, 0, 90), name='KValance')
for x, c in ((-7.6, (240, 90, 120)), (1.7, (255, 214, 90))):                                          # pots on the sill
    add('Lathe', (0.8, 0.8, 0.8), (x, 3.0, -28.1), (196, 108, 72), 'Concrete', profile=[[0, -0.5], [0.34, -0.5], [0.46, 0.3], [0.5, 0.3], [0.5, 0.5], [0, 0.5]], name='KPot')
    for k in range(6):
        a = k * 1.05
        add('Ball', (0.4, 0.4, 0.4), (x + math.cos(a) * 0.24, 3.6 + (k % 2) * 0.16, -28.1 + math.sin(a) * 0.22), (80, 140, 70) if k % 2 else c, name='KPlant')

# ---- the dining table (open on the window side), lamp, rug
TX, TZ = -3.0, -35.5
OAK, OAKD = (176, 122, 76), (140, 92, 54)
add('Block', (13.4, 0.05, 10.4), (TX, 0.24, TZ - 0.6), (74, 112, 150), 'Fabric', name='KRug'), add('Block', (12.4, 0.06, 9.4), (TX, 0.245, TZ - 0.6), (236, 228, 208), 'Fabric', name='KRug'), add('Block', (11.6, 0.07, 8.6), (TX, 0.25, TZ - 0.6), (74, 112, 150), 'Fabric', name='KRug')
add('Block', (9.0, 0.3, 4.6), (TX, 2.85, TZ), OAK, 'Wood', name='KTable'), add('Block', (8.2, 0.5, 3.8), (TX, 2.45, TZ), OAKD, 'Wood', name='KTableApron')
for sx in (-1, 1):
    for sz in (-1, 1):
        add('Lathe', (0.6, 2.4, 0.6), (TX + sx * 3.9, 1.4, TZ + sz * 1.8), OAKD, 'Wood', profile=[[0, -0.5], [0.25, -0.5], [0.3, -0.42], [0.22, -0.3], [0.42, -0.05], [0.46, 0.1], [0.26, 0.26], [0.5, 0.32], [0.5, 0.5], [0, 0.5]], name='KTableLeg')


def nice_chair(x, z, yaw, seat=(206, 74, 66), name='KChair'):
    """yaw = the way the sitter faces; seat top y 1.8; ladder back, turned legs, a cushion"""
    a = math.radians(yaw)
    f, r_ = (-math.sin(a), -math.cos(a)), (math.cos(a), -math.sin(a))
    at = lambda dr, df: (x + r_[0] * dr + f[0] * df, z + r_[1] * dr + f[1] * df)
    add('Block', (2.1, 0.2, 2.1), (x, 1.58, z), OAK, 'Wood', rot=(0, yaw, 0), name=name)
    add('Block', (1.9, 0.16, 1.9), (x, 1.73, z), seat, 'Fabric', rot=(0, yaw, 0), name=name + 'Cushion')
    for dr in (-0.9, 0.9):
        for df in (-0.9, 0.9):
            q = at(dr, df)
            add('Cylinder', (1.4, 0.2, 0.2), (q[0], 0.85, q[1]), OAKD, 'Wood', rot=(0, 0, 90), name=name + 'Leg')
        q = at(dr, -0.95)
        add('Cylinder', (3.2, 0.2, 0.2), (q[0], 3.2, q[1]), OAKD, 'Wood', rot=(0, 0, 90), name=name + 'Post'), add('Ball', (0.28, 0.28, 0.28), (q[0], 4.85, q[1]), OAKD, 'Wood', name=name + 'Post')
    for y in (2.6, 3.4, 4.2):
        q = at(0, -0.95)
        add('Block', (1.7, 0.42, 0.12), (q[0], y, q[1]), OAK, 'Wood', rot=(0, yaw, 0), name=name + 'Rail')


for x, z, yaw in ((-5.0, -39.2, 180), (-1.0, -39.2, 180), (-9.0, -35.5, 270), (3.0, -35.5, 90)):
    nice_chair(x, z, yaw)
add('Cylinder', (1.5, 0.08, 0.08), (TX, 10.4, TZ), (40, 40, 44), 'Metal', rot=(0, 0, 90), name='KPendantCord')                     # an enamel lamp hung over the table
add('Lathe', (3.0, 1.2, 3.0), (TX, 9.2, TZ), (36, 92, 82), 'Shiny', profile=[[0.1, 0.5], [0.2, 0.3], [0.44, -0.2], [0.5, -0.5], [0.47, -0.5], [0.4, -0.18], [0.16, 0.24], [0.06, 0.4]], dside=True, name='KPendant')
add('Ball', (0.9, 0.9, 0.9), (TX, 9.0, TZ), (255, 236, 186), 'Neon', name='KPendantBulb', noShadow=True, light={'color': [255, 210, 146], 'i': 18, 'r': 26})

# ---- back wall: cabinets, sink under a night window, range + hood, fridge, tiles, shelves
CAB, CABD, TOP = (92, 134, 142), (74, 110, 118), (240, 236, 228)
ZB = -52.1
add('Block', (22.0, 3.0, 0.1), (-4.0, 5.2, ZB + 0.06), (250, 250, 246), name='KTiles')
for k in range(23):
    add('Block', (0.05, 3.0, 0.03), (-14.8 + k * 0.98, 5.2, ZB + 0.12), (206, 214, 214), name='KTileGrout')
for k in range(4):
    add('Block', (21.9, 0.05, 0.03), (-4.0, 4.0 + k * 0.75, ZB + 0.125), (206, 214, 214), name='KTileGrout')


def cab(x, w, drawers=False):
    add('Block', (w, 3.0, 2.6), (x, 1.9, ZB + 1.3), CAB, 'Wood', name='KCab'), add('Block', (w, 0.4, 2.3), (x, 0.3, ZB + 1.2), (50, 60, 62), name='KKick')
    if drawers:
        for k, (y, h) in enumerate(((3.0, 0.6), (2.15, 0.8), (1.15, 0.9))):
            add('Block', (w - 0.24, h, 0.1), (x, y, ZB + 2.64), CABD, 'Wood', name='KDrawer'), add('Cylinder', (0.8, 0.12, 0.12), (x, y, ZB + 2.82), (214, 172, 76), 'Gold', name='KPull')
    else:
        for s_ in (-1, 1):
            add('Block', (w / 2 - 0.2, 2.5, 0.1), (x + s_ * w / 4, 1.95, ZB + 2.64), CABD, 'Wood', name='KCabDoor'), add('Block', (w / 2 - 0.7, 2.0, 0.06), (x + s_ * w / 4, 1.95, ZB + 2.7), CAB, 'Wood', name='KCabPanel')
            add('Cylinder', (0.6, 0.1, 0.1), (x + s_ * 0.24, 2.7, ZB + 2.82), (214, 172, 76), 'Gold', rot=(0, 0, 90), name='KPull')


for x, w, dr in ((-13.6, 2.8, True), (-6.4, 3.4, False), (-2.6, 4.2, False), (1.0, 3.0, True), (4.75, 4.5, False)):
    cab(x, w, dr)
add('Block', (4.2, 0.25, 2.9), (-14.1 + 0.0, 3.52, ZB + 1.45), TOP, 'Marble', name='KCounter'), add('Block', (15.6, 0.25, 2.9), (-0.4, 3.52, ZB + 1.45), TOP, 'Marble', name='KCounter')
rx = -10.1                                                                                       # the range
add('Block', (3.8, 3.4, 2.7), (rx, 1.9, ZB + 1.35), (232, 234, 238), 'Shiny', name='KRange'), add('Block', (2.9, 1.5, 0.1), (rx, 1.7, ZB + 2.75), (30, 34, 40), 'Glass', name='KOven')
add('Cylinder', (3.0, 0.16, 0.16), (rx, 2.7, ZB + 2.86), (190, 194, 200), 'Metal', name='KOvenBar'), add('Block', (3.8, 0.12, 2.6), (rx, 3.66, ZB + 1.35), (36, 38, 42), name='KHob')
for k in range(4):
    x_, z_ = rx - 0.9 + (k % 2) * 1.8, ZB + 0.7 + (k // 2) * 1.3
    add('Torus', (1.0, 1.0, 1.0), (x_, 3.76, z_), (90, 92, 98), 'Metal', rot=(90, 0, 0), tube=0.06, name='KBurner'), add('Cylinder', (0.14, 0.34, 0.34), (rx - 1.2 + k * 0.8, 3.25, ZB + 2.78), (60, 62, 68), rot=(0, 90, 0), name='KKnob')
add('Lathe', (1.6, 0.26, 1.6), (rx - 0.9, 3.95, ZB + 2.0), (44, 44, 48), 'Metal', profile=[[0, -0.5], [0.42, -0.5], [0.5, 0.5], [0.46, 0.5], [0.38, -0.2], [0, -0.2]], name='KPan'), add('Block', (0.24, 0.12, 1.4), (rx - 0.9, 4.05, ZB + 3.3), (30, 30, 34), name='KPanHandle')
add('Cylinder', (0.08, 1.1, 1.1), (rx - 0.9, 3.98, ZB + 2.0), (226, 170, 90), rot=(0, 0, 90), name='KPanCake')
add('Wedge', (3.8, 1.6, 1.3), (rx, 7.4, ZB + 1.3), (232, 234, 238), 'Shiny', rot=(0, 180, 0), name='KHood'), add('Block', (3.8, 0.5, 2.4), (rx, 6.5, ZB + 1.2), (232, 234, 238), 'Shiny', name='KHoodLip'), add('Block', (1.6, 4.2, 1.2), (rx, 9.1, ZB + 0.6), (220, 222, 226), 'Shiny', name='KFlue')
fx = -17.4                                                                                       # the fridge, covered in magnets and drawings
add('Block', (3.9, 8.0, 3.0), (fx, 4.2, ZB + 1.5), (226, 68, 62), 'Shiny', name='KFridge'), add('Block', (3.94, 0.1, 3.02), (fx, 5.7, ZB + 1.52), (150, 40, 38), name='KFridgeSeam')
for y, h in ((6.6, 1.0), (4.4, 1.8)):
    add('Cylinder', (h, 0.16, 0.16), (fx + 1.55, y, ZB + 3.07), (220, 222, 228), 'Metal', rot=(0, 0, 90), name='KFridgeBar')
R2 = random.Random(5)
for k, (dx, y, w, h, c) in enumerate(((-1.0, 7.2, 0.9, 1.1, (255, 250, 236)), (0.2, 7.3, 0.9, 0.7, (255, 236, 150)), (-0.9, 4.9, 1.1, 0.9, (220, 240, 255)), (0.4, 4.4, 0.9, 1.1, (255, 226, 236)), (-0.7, 3.4, 1.0, 1.2, (240, 255, 226)))):
    add('Block', (w, h, 0.03), (fx + dx, y, ZB + 3.03), c, rot=(0, 0, R2.uniform(-7, 7)), name='KNote'), add('Cylinder', (0.08, 0.2, 0.2), (fx + dx, y + h / 2 - 0.14, ZB + 3.08), [(60, 130, 230), (250, 190, 50), (70, 190, 110)][k % 3], 'Shiny', rot=(0, 90, 0), name='KMagnet')
    for j in range(3):
        add('Block', (w * (0.7 - 0.14 * j), 0.05, 0.02), (fx + dx - 0.04, y + 0.06 - j * 0.2, ZB + 3.055), [(230, 90, 90), (80, 130, 220), (90, 170, 90)][(j + k) % 3], name='KDoodle')
for x, w in ((-14.0, 2.6), (3.0, 3.0), (6.2, 2.6)):                                                  # wall cabinets
    add('Block', (w, 3.4, 1.5), (x, 8.6, ZB + 0.75), CAB, 'Wood', name='KWallCab')
    for s_ in (-1, 1):
        add('Block', (w / 2 - 0.16, 3.1, 0.08), (x + s_ * w / 4, 8.6, ZB + 1.54), CABD, 'Wood', name='KWallCabDoor'), add('Cylinder', (0.5, 0.09, 0.09), (x + s_ * 0.2, 7.5, ZB + 1.68), (214, 172, 76), 'Gold', rot=(0, 0, 90), name='KPull')
wz = ZB + 0.3
window_light(-3.0, 8.0, wz - 0.0, 5.2, 3.0, axis='z', name='KBackWin', moon=False, li=0)
_bw = [p for p in parts if p.get('name', '').startswith('KBackWin')]
for p in _bw:                                                                                    # built for a wall the room sees looking +Z: turn it to face +Z
    p['pos'] = [2 * -3.0 - p['pos'][0], p['pos'][1], 2 * wz - 0.6 - p['pos'][2] + 0.35]
    p.pop('light', None)
    if p['name'] == 'KBackWinStar':
        p['size'] = [0.05, 0.05, 0.03]
    if p['name'] == 'KBackWinSky':
        p['color'] = [6, 8, 20]
parts[:] = [p for p in parts if p.get('name') != 'KBackWinMoonLight']
add('Block', (2.6, 0.12, 1.7), (-3.0, 3.66, ZB + 1.4), (150, 156, 164), 'Metal', name='KSink'), add('Torus', (0.9, 1.4, 0.9), (-3.0, 4.2, ZB + 0.8), (206, 210, 216), 'Metal', rot=(0, 90, 0), tube=0.09, arc=180, name='KTap')
for k, (x, c) in enumerate(((0.4, (240, 236, 224)), (1.3, (226, 68, 62)), (2.1, (92, 134, 142)))):          # jars, toaster, knife block, cookie jar
    add('Lathe', (0.7, 1.0 - k * 0.14, 0.7), (x, 4.14 - k * 0.07, ZB + 1.0), c, 'Shiny', profile=[[0, -0.5], [0.46, -0.5], [0.5, -0.3], [0.5, 0.3], [0.4, 0.36], [0.42, 0.44], [0.1, 0.5], [0, 0.5]], name='KJar')
add('Block', (1.6, 1.0, 0.9), (4.8, 4.15, ZB + 1.1), (206, 210, 216), 'Shiny', name='KToaster'), add('Block', (1.0, 0.06, 0.12), (4.8, 4.67, ZB + 1.1), (30, 30, 34), name='KToasterSlot')
add('Block', (0.6, 1.1, 0.7), (6.6, 4.15, ZB + 1.1), (120, 80, 50), 'Wood', rot=(14, 0, 0), name='KKnives')
for k in range(3):
    add('Block', (0.1, 0.5, 0.12), (6.42 + k * 0.18, 4.85, ZB + 0.95), (30, 30, 34), rot=(14, 0, 0), name='KKnifeGrip')
# the island: butcher block, stools, fruit, mixing bowl, batter
add('Block', (8.6, 3.0, 2.8), (-3.0, 1.9, -45.6), (236, 228, 208), 'WoodPlanks', name='KIsland'), add('Block', (9.4, 0.3, 3.6), (-3.0, 3.55, -45.6), OAK, 'Wood', name='KIslandTop')
add('Lathe', (1.7, 0.8, 1.7), (-0.6, 4.1, -45.6), (92, 134, 142), 'Shiny', profile=[[0, -0.5], [0.24, -0.5], [0.5, 0.5], [0.46, 0.5], [0.2, -0.38], [0, -0.38]], name='KMixBowl'), add('Cylinder', (0.06, 1.3, 1.3), (-0.6, 4.3, -45.6), (246, 226, 170), rot=(0, 0, 90), name='KBatter')
add('Cylinder', (1.9, 0.12, 0.12), (-0.2, 4.7, -45.4), (150, 104, 66), 'Wood', rot=(0, 0, 58), name='KSpoon')
add('Lathe', (1.8, 0.6, 1.8), (-5.2, 4.0, -45.6), (250, 250, 246), 'Shiny', profile=[[0, -0.5], [0.28, -0.5], [0.5, 0.5], [0.46, 0.5], [0.24, -0.34], [0, -0.34]], name='KFruitBowl')
for k, c in enumerate(((220, 50, 50), (250, 160, 40), (120, 190, 70), (220, 50, 50), (250, 160, 40))):
    add('Ball', (0.62, 0.6, 0.62), (-5.2 + math.cos(k * 1.4) * 0.36 * (k > 0), 4.35 + (0.3 if k == 0 else 0), -45.6 + math.sin(k * 1.4) * 0.36 * (k > 0)), c, 'Shiny', name='KFruit')
add('Block', (1.3, 1.6, 0.9), (0.98, 4.5, -46.0), (240, 200, 90), 'Cardboard', name='KMixBox', text={'text': 'PANCAKE\nMIX', 'color': [160, 40, 30], 'bg': [240, 200, 90], 'face': 'Back', 'size': 120})
for x in (-5.4, -3.0, -0.6):
    add('Cylinder', (0.3, 1.5, 1.5), (x, 2.4, -43.0), (206, 74, 66), 'Fabric', rot=(0, 0, 90), name='KStool')
    for k in range(4):
        a = math.radians(45 + k * 90)
        add('Cylinder', (2.1, 0.14, 0.14), (x + math.cos(a) * 0.5, 1.2, -43.0 + math.sin(a) * 0.5), OAKD, 'Wood', rot=(0, 0, 90), name='KStoolLeg')
    add('Torus', (1.1, 1.1, 1.1), (x, 0.9, -43.0), (190, 194, 200), 'Metal', rot=(90, 0, 0), tube=0.05, name='KStoolRing')
add('Ball', (0.6, 0.6, 0.6), (-3.0, 10.2, -46.0), (255, 236, 186), 'Neon', name='KIslandBulb', light={'color': [255, 214, 156], 'i': 10, 'r': 20}), add('Lathe', (1.4, 0.8, 1.4), (-3.0, 10.5, -46.0), (250, 250, 246), 'Shiny', profile=[[0.1, 0.5], [0.5, -0.5], [0.45, -0.5], [0.06, 0.4]], dside=True, name='KIslandShade')
# right wall: a hutch full of plates, a clock, framed photos (story images), a corner plant
hx = 6.4
add('Block', (2.0, 3.2, 6.0), (hx, 1.8, -42.0), (150, 104, 66), 'Wood', name='KHutch'), add('Block', (0.3, 5.0, 6.0), (7.16, 5.9, -42.0), (120, 80, 50), 'Wood', name='KHutchBack')
for y in (4.9, 6.5, 8.1):
    add('Block', (1.3, 0.16, 6.0), (6.7, y, -42.0), (150, 104, 66), 'Wood', name='KHutchShelf')
for z in (-45.0, -39.0):
    add('Block', (1.3, 5.0, 0.2), (6.7, 5.9, z), (150, 104, 66), 'Wood', name='KHutchSide')
for i, y in enumerate((3.4, 4.98, 6.58)):
    for k in range(4):
        z = -44.1 + k * 1.4
        if (i + k) % 3:
            add('Cylinder', (0.1, 1.15, 1.15), (6.86, y + 0.62, z), (250, 250, 252), 'Shiny', rot=(0, 0, -10), name='KPlate'), add('Cylinder', (0.12, 0.7, 0.7), (6.83, y + 0.62, z), (80, 140, 220), 'Shiny', rot=(0, 0, -10), name='KPlate')
        else:
            add('Lathe', (0.6, 0.66, 0.6), (6.6, y + 0.35, z), [(206, 74, 66), (250, 200, 80), (92, 134, 142)][k % 3], 'Shiny', profile=[[0, -0.5], [0.42, -0.5], [0.5, 0.5], [0.42, 0.5], [0.36, -0.4], [0, -0.4]], name='KMug')
for k in range(3):
    add('Block', (0.1, 2.4, 1.7), (5.36, 1.8, -43.9 + k * 1.9), (120, 80, 50), 'Wood', name='KHutchDoor'), add('Ball', (0.18, 0.18, 0.18), (5.26, 2.2, -43.3 + k * 1.9), (214, 172, 76), 'Gold', name='KPull')
add('Cylinder', (0.3, 2.4, 2.4), (7.2, 8.4, -34.0), (36, 92, 82), 'Shiny', seg=64, name='KClockRim'), add('Cylinder', (0.34, 2.0, 2.0), (7.18, 8.4, -34.0), (255, 252, 244), seg=64, name='KClockFace')
for k in range(12):
    a = math.radians(k * 30)
    add('Block', (0.04, 0.22 if k % 3 else 0.32, 0.07), (6.99, 8.4 + math.cos(a) * 0.82, -34.0 + math.sin(a) * 0.82), (40, 40, 46), rot=(math.degrees(a), 0, 0), name='KClockTick')
add('Block', (0.05, 0.6, 0.09), (6.97, 8.7, -34.0), (30, 30, 34), name='KClockHand'), add('Block', (0.05, 0.8, 0.06), (6.95, 8.8, -34.0), (200, 50, 50), name='KClockHand')
add('Lathe', (1.7, 1.6, 1.7), (5.9, 1.0, -30.0), (236, 228, 208), 'Shiny', profile=[[0, -0.5], [0.34, -0.5], [0.5, 0.4], [0.5, 0.5], [0, 0.5]], name='KBigPot')
for k in range(12):
    a = k * 2.4
    add('Ball', (0.5, 2.6 + (k % 3) * 0.6, 0.12), (5.9 + math.cos(a) * 0.5, 3.0 + (k % 3) * 0.4, -30.0 + math.sin(a) * 0.5), (64, 128 + (k % 3) * 12, 68), rot=(math.sin(a) * 24, -math.degrees(a) + 90, -math.cos(a) * 24), name='KBigLeaf')
A_ = '/stories/11_call_tomorrow/assets/'


def wall_photo(x, y, z, w, h, img, face, name='Photo', frame=(110, 74, 48), bg=(230, 224, 210)):
    """a framed picture. face 'E' looks toward +X, 'W' toward -X, 'S' toward +Z, 'N' toward -Z"""
    yaw = {'N': 0, 'S': 180, 'E': 270, 'W': 90}[face]
    a = math.radians(yaw)
    f = (-math.sin(a), -math.cos(a))
    add('Block', (w + 0.4, h + 0.4, 0.14), (x, y, z), frame, 'Wood', rot=(0, yaw, 0), name=name + 'Frame')
    add('Block', (w + 0.14, h + 0.14, 0.05), (x + f[0] * 0.08, y, z + f[1] * 0.08), (250, 248, 240), rot=(0, yaw, 0), name=name + 'Mat')
    add('Block', (w, h, 0.03), (x + f[0] * 0.115, y, z + f[1] * 0.115), bg, rot=(0, yaw, 0), name=name, text={'text': '', 'bg': list(bg), 'image': A_ + img})


wall_photo(-19.62, 6.4, -30.6, 2.9, 3.6, 'photo_family.jpg', 'E', 'KPhoto')
wall_photo(-15.0, 6.6, -27.7, 2.2, 2.8, 'photo_ren.jpg', 'N', 'KPhotoR')
add('Block', (3.8, 3.0, 0.16), (-12.0 + 0.0, 6.9, -27.7), (150, 104, 66), 'Wood', name='KChalkFrame'), add('Block', (3.4, 2.6, 0.06), (-12.0, 6.9, -27.81), (36, 52, 46), name='KChalk', text={'text': 'REN\nIS 12!', 'color': [250, 250, 236], 'bg': [36, 52, 46], 'size': 120})

# ---- the hall: stairs up into the light, coats, console with a key bowl, mirror, runner, lantern
for k in range(13):
    top = 0.2 + (k + 1) * 0.86
    z = -39.2 - k * 1.0
    add('Block', (3.9, top - 0.2, 1.0), (-29.55, (top + 0.2) / 2, z), (240, 238, 230), 'Wood', name='HStair'), add('Block', (4.0, 0.14, 1.14), (-29.5, top + 0.03, z + 0.05), (146, 100, 62), 'Wood', name='HTread')
    add('Block', (2.6, 0.05, 1.12), (-29.5, top + 0.12, z + 0.05), (52, 92, 120), 'Fabric', name='HRunnerS'), add('Block', (0.16, 2.6, 0.16), (-27.6, top + 1.3, z), WHITE, name='HBaluster')
L_ = math.hypot(12.0, 12 * 0.86)
add('Block', (0.3, 0.26, L_ + 0.4), (-27.6, 0.2 + 7 * 0.86 + 2.7, -45.2), (120, 80, 50), 'Wood', rot=(math.degrees(math.atan2(0.86, 1.0)), 0, 0), name='HRail')
add('Block', (0.5, 3.8, 0.5), (-27.6, 2.1, -38.4), WHITE, name='HNewel'), add('Ball', (0.7, 0.7, 0.7), (-27.6, 4.2, -38.4), (120, 80, 50), 'Wood', name='HNewel')
for sz, pos in (((4.2, 9.0, 0.2), (-29.55, 15.9, -52.3)), ((0.2, 9.0, 15.2), (-31.5, 15.7, -44.7)), ((0.2, 9.0, 15.2), (-27.3, 15.9, -44.7)), ((4.2, 9.0, 0.2), (-29.55, 15.9, -37.2)), ((4.4, 0.2, 15.2), (-29.5, 20.3, -44.7))):
    add('Block', sz, pos, HALLC, 'Wallpaper', name='HShaft')
add('Ball', (0.8, 0.8, 0.8), (-29.5, 19.85, -46), (255, 236, 186), 'Neon', name='HShaftBulb', light={'color': [255, 214, 156], 'i': 6, 'r': 13})
add('Block', (4.6, 0.05, 8.6), (-24.6, 0.235, -34.0), (52, 92, 120), 'Fabric', name='HRunner'), add('Block', (3.8, 0.055, 8.0), (-24.6, 0.24, -34.0), (214, 190, 140), 'Fabric', name='HRunner'), add('Block', (3.4, 0.06, 7.6), (-24.6, 0.245, -34.0), (52, 92, 120), 'Fabric', name='HRunner')
add('Block', (0.2, 0.7, 5.0), (-20.44, 6.4, -30.6), (150, 104, 66), 'Wood', name='HCoatRail')
for k, c in enumerate(((60, 110, 190), (226, 180, 60), (196, 70, 90), (90, 110, 80))):                   # coats on hooks
    z = -32.5 + k * 1.25
    add('Block', (0.5, 0.1, 0.1), (-20.7, 6.3, z), (214, 172, 76), 'Gold', name='HHook')
    add('Lathe', (1.05, 3.0 - (k == 2) * 1.0, 0.95), (-20.86, 4.75 + (k == 2) * 0.5, z), c, 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.44, 0.0], [0.42, 0.3], [0.2, 0.46], [0, 0.5]], seg=12, name='HCoat')
add('Block', (1.5, 0.3, 5.0), (-21.2, 1.4, -30.6), (150, 104, 66), 'Wood', name='HBench')
for z in (-32.8, -28.4):
    add('Block', (1.4, 1.1, 0.24), (-21.2, 0.75, z), (120, 80, 50), 'Wood', name='HBenchLeg')
for k, c in enumerate(((40, 40, 46), (226, 68, 62), (240, 240, 236))):
    for dz in (0, 0.5):
        add('Ball', (1.0, 0.44, 0.4), (-21.3, 0.42, -32.0 + k * 1.3 + dz), c, name='HShoe')
add('Block', (1.3, 0.2, 4.2), (-21.0, 3.2, -48.9), (120, 80, 50), 'Wood', name='HConsole')
for dz in (-1.9, 1.9):
    add('Block', (1.1, 3.0, 0.2), (-21.0, 1.7, -48.9 + dz), (120, 80, 50), 'Wood', name='HConsoleLeg')
add('Cylinder', (0.2, 2.8, 2.8), (-20.5, 6.5, -48.9), (214, 172, 76), 'Gold', name='HMirror'), add('Cylinder', (0.24, 2.4, 2.4), (-20.5, 6.5, -48.9), (176, 196, 210), 'Glass', name='HMirror')
add('Lathe', (1.1, 0.4, 1.1), (-21.0, 3.5, -47.9), (92, 134, 142), 'Shiny', profile=[[0, -0.5], [0.24, -0.5], [0.5, 0.5], [0.45, 0.5], [0.2, -0.3], [0, -0.3]], name='HKeyBowl')
add('Lathe', (0.8, 1.2, 0.8), (-21.0, 3.9, -50.0), (240, 226, 200), 'Shiny', profile=[[0, -0.5], [0.4, -0.5], [0.5, -0.1], [0.2, 0.2], [0.14, 0.5], [0, 0.5]], name='HLampBase'), add('Lathe', (1.7, 1.1, 1.7), (-21.0, 5.0, -50.0), (255, 232, 190), 'Neon', profile=[[0.32, 0.5], [0.5, -0.5], [0.48, -0.5], [0.3, 0.5]], dside=True, name='HLampShade')
wall_photo(-31.26, 6.8, -30.2, 2.2, 2.8, 'photo_ren.jpg', 'E', 'HPhotoA'), wall_photo(-31.26, 6.6, -33.6, 2.9, 3.6, 'photo_family.jpg', 'E', 'HPhotoB')
wall_photo(-31.26, 7.4, -36.6, 1.6, 2.0, 'photo_bea.jpg', 'E', 'HPhotoC')
add('Cylinder', (1.2, 0.08, 0.08), (-25.2, 10.6, -33.0), (40, 40, 44), 'Metal', rot=(0, 0, 90), name='HLanternRod'), add('Lathe', (1.4, 1.8, 1.4), (-25.2, 9.2, -33.0), (40, 40, 44), 'Metal', profile=[[0.08, 0.5], [0.5, 0.3], [0.5, 0.24], [0, 0.24], [0, 0.5]], seg=6, name='HLanternTop')
add('Lathe', (1.1, 1.3, 1.1), (-25.2, 8.95, -33.0), (255, 226, 160), 'Neon', profile=[[0, -0.5], [0.34, -0.5], [0.5, 0.5], [0, 0.5]], seg=6, name='HLantern', light={'color': [255, 210, 150], 'i': 10, 'r': 18})

# round the front door, inside: casing, a sign, wainscot, an umbrella stand, a plant under the sidelight, a key rack
for x in (-28.2, -23.8):
    add('Block', (0.55, 7.9, 0.16), (x, 4.15, -27.68), TRIM, name='HDoorCase')
add('Block', (5.4, 0.7, 0.2), (-26, 8.02, -27.7), TRIM, name='HDoorCase'), add('Block', (5.8, 0.2, 0.36), (-26, 8.45, -27.76), TRIM, name='HDoorCase')
add('Block', (4.6, 1.1, 0.12), (-26, 9.4, -27.68), (120, 80, 50), 'Wood', name='HSign'), add('Block', (4.3, 0.86, 0.04), (-26, 9.4, -27.77), (246, 238, 220), name='HSignText', text={'text': 'HOME SWEET HOME', 'color': [150, 50, 44], 'bg': [246, 238, 220], 'size': 50})
add('Block', (3.4, 1.9, 0.12), (-21.85, 1.15, -27.66), TRIM, 'WoodPlanks', name='HallWainF'), add('Block', (3.4, 0.16, 0.2), (-21.85, 2.2, -27.7), TRIM, name='HallWainF')
add('Block', (0.12, 0.5, 24.6), (-31.34, 10.95, -40.0), TRIM, name='HCrown'), add('Block', (11.0, 0.5, 0.12), (-26, 10.95, -27.66), TRIM, name='HCrown'), add('Block', (0.12, 0.5, 24.6), (-20.36, 10.95, -40.0), TRIM, name='HCrown')
add('Block', (2.4, 0.9, 0.14), (-22.0, 6.2, -27.68), (120, 80, 50), 'Wood', name='HKeyRack')
for k in range(4):
    add('Cylinder', (0.3, 0.08, 0.08), (-22.8 + k * 0.54, 6.0, -27.85), (214, 172, 76), 'Gold', rot=(0, 90, 0), name='HKeyHook')
    if k != 1:                                                                                   # one hook is empty
        add('Torus', (0.34, 0.34, 0.3), (-22.8 + k * 0.54, 5.78, -27.93), (206, 210, 216), 'Metal', tube=0.1, name='HKeys'), add('Block', (0.12, 0.6, 0.05), (-22.8 + k * 0.54, 5.32, -27.93), (214, 172, 76), 'Gold', name='HKeys')
add('Lathe', (1.2, 2.0, 1.2), (-28.9, 1.2, -28.9), (92, 134, 142), 'Shiny', profile=[[0, -0.5], [0.4, -0.5], [0.44, 0.3], [0.5, 0.5], [0.43, 0.5], [0.38, -0.4], [0, -0.4]], name='HUmbStand')
for k, c in enumerate(((190, 50, 60), (40, 60, 110))):
    add('Cone', (2.6, 0.5, 0.5), (-28.8 - k * 0.3, 2.5, -28.9 + k * 0.2), c, 'Fabric', rot=(0, 0, 84 + k * 12), sides=10, top=0.3, name='HUmb'), add('Torus', (0.44, 0.44, 0.44), (-28.8 - k * 0.55 + 0.32, 4.0, -28.9 + k * 0.2), (110, 74, 48), 'Wood', tube=0.14, arc=200, name='HUmbHook')
# the back of the hall: the garden door with a night window, a round table, a wall lamp
add('Block', (3.8, 7.4, 0.2), (-23.6, 3.9, -52.3), (244, 244, 240), 'Wood', name='HBackDoor'), add('Block', (2.6, 3.0, 0.1), (-23.6, 5.7, -52.18), (10, 14, 30), 'Glass', name='HBackDoorGlass'), add('Block', (2.6, 2.0, 0.1), (-23.6, 2.2, -52.18), (226, 226, 220), 'Wood', name='HBackDoorPanel')
add('Block', (0.12, 3.0, 0.14), (-23.6, 5.7, -52.14), TRIM, name='HBackDoorBar'), add('Block', (2.6, 0.12, 0.14), (-23.6, 5.7, -52.14), TRIM, name='HBackDoorBar'), add('Ball', (0.34, 0.34, 0.34), (-25.0, 3.8, -52.05), (214, 172, 76), 'Gold', name='HBackKnob')
for x in (-25.75, -21.45):
    add('Block', (0.5, 8.0, 0.3), (x, 4.2, -52.25), TRIM, name='HBackCase')
add('Block', (5.2, 0.6, 0.34), (-23.6, 8.0, -52.25), TRIM, name='HBackCase')
wall_photo(-20.52, 6.6, -52.0 + 1.2, 1.6, 2.0, 'photo_bea.jpg', 'W', 'HPhotoD')

# ---- outside: door trim, sidelight, second floor, roof with a cross gable, porch, brick base, garden
for x in (-28.22, -23.78):
    add('Block', (0.6, 8.0, 0.7), (x, 4.2, -27.05), TRIM, name='RDoorJamb')
add('Block', (5.9, 0.9, 0.8), (-26, 8.06, -27.05), TRIM, name='RDoorHead')
add('Block', (1.4, 5.0, 0.1), (-30.3, 4.7, -27.3), WARM_LIT, 'Neon', name='RSidelight')
for y in (2.0, 3.8, 5.6, 7.4):
    add('Block', (1.9, 0.24, 0.8), (-30.3, y, -27.1), TRIM, name='RSidelightBar')
for x in (-31.13, -29.47):
    add('Block', (0.28, 5.6, 0.8), (x, 4.7, -27.1), TRIM, name='RSidelightBar')
for x0, x1 in ((-19.0, -9.7), (3.7, 8.2)):                                                          # brick skirt under the siding
    add('Block', (x1 - x0, 2.2, 0.3), ((x0 + x1) / 2, 1.3, -26.95), (176, 96, 74), 'Brick', name='RBrick')
add('Block', (13.4, 2.0, 0.3), (-3, 1.2, -26.95), (176, 96, 74), 'Brick', name='RBrick')
for x in (RL, RR):
    for z in (-27, RB):
        add('Block', (0.7, 20.6, 0.7), (x, 10.5, z), TRIM, name='RCorner')
add('Block', (40.8, 0.7, 0.6), (-12, 11.9, -26.9), TRIM, name='RBand')
add('Block', (39.6, 8.4, 0.4), (-12, 16.4, -27.2), SID, 'WoodPlanks', name='RUpF'), add('Block', (39.6, 8.4, 0.4), (-12, 16.4, RB + 0.2), SID, 'WoodPlanks', name='RUpB')
for x in (RL + 0.2, RR - 0.2):
    add('Block', (0.4, 8.4, 25.2), (x, 16.4, -40), SID, 'WoodPlanks', name='RUpS')
FF = F
for x, w in ((-26.0, 4.2), (-17.0, 3.4), (-6.4, 3.4), (0.4, 3.4)):                                   # every light in the house is on
    win(x, 16.2, w, 4.6, TRIM, (36, 92, 82), None, lit=WARM_LIT, name='RWinU')
    for s_ in (-1, 1):
        add('Block', (w * 0.2, 4.4, 0.03), (x + s_ * w * 0.39, 16.2, F + 0.33), (255, 240, 210), 'Fabric', name='RWinUCurtain')
rise, half = 9.0, 13.0
ang, LL = math.degrees(math.atan2(rise, half)), math.hypot(half, rise) + 1.8
for s_ in (1, -1):
    add('Block', (42.4, 0.7, LL), (-12, 20.6 + rise / 2 + 0.2, -40 + s_ * (half / 2 + 0.3)), ROOF, 'RoofShingles', rot=(s_ * ang, 0, 0), name='RRoof')
add('Block', (42.6, 0.6, 1.0), (-12, 20.6 + rise + 0.75, -40), (50, 54, 64), 'RoofShingles', name='RRidge')
for x in (RL, RR):
    add('Wedge', (0.4, rise, half), (x, 20.6 + rise / 2, -40 + half / 2), SID, 'WoodPlanks', rot=(0, 180, 0), name='RGable'), add('Wedge', (0.4, rise, half), (x, 20.6 + rise / 2, -40 - half / 2), SID, 'WoodPlanks', name='RGable')
gx, gh, gr = -3.0, 9.0, 8.0                                                                       # the cross gable over the kitchen
for s_ in (-1, 1):
    add('Wedge', (0.5, gr, gh), (gx + s_ * gh / 2, 20.6 + gr / 2, -26.9), SID, 'WoodPlanks', rot=(0, -s_ * 90, 0), name='RGableF')
    add('Block', (math.hypot(gh, gr) + 1.5, 0.6, 14.0), (gx + s_ * (gh / 2 + 0.2), 20.6 + gr / 2 + 0.2, -32.0), ROOF, 'RoofShingles', rot=(0, 0, -s_ * math.degrees(math.atan2(gr, gh))), name='RRoofF')
    add('Block', (math.hypot(gh, gr) + 1.5, 0.7, 0.4), (gx + s_ * (gh / 2 + 0.2), 20.6 + gr / 2 - 0.1, -24.95), TRIM, rot=(0, 0, -s_ * math.degrees(math.atan2(gr, gh))), name='RRake')
add('Block', (0.9, 0.6, 14.2), (gx, 20.6 + gr + 0.62, -32.0), (50, 54, 64), 'RoofShingles', name='RRidgeF')
add('Cylinder', (0.4, 3.6, 3.6), (gx, 23.9, -26.7), TRIM, rot=(0, 90, 0), name='RAttic'), add('Cylinder', (0.46, 3.0, 3.0), (gx, 23.9, -26.66), WARM_LIT, 'Neon', rot=(0, 90, 0), name='RAttic')
add('Block', (0.18, 3.0, 0.5), (gx, 23.9, -26.62), TRIM, name='RAtticBar'), add('Block', (3.0, 0.18, 0.5), (gx, 23.9, -26.62), TRIM, name='RAtticBar')
for x0, x1 in ((-33.2, -12.4), (6.4, 9.2)):
    add('Block', (x1 - x0, 0.7, 0.4), ((x0 + x1) / 2, 20.0, -25.4), TRIM, name='RFascia'), add('Cylinder', (x1 - x0, 0.5, 0.5), ((x0 + x1) / 2, 19.9, -25.0), (226, 228, 230), 'Metal', name='RGutter')
add('Block', (2.8, 13, 2.8), (-22, 27.5, -44), (176, 96, 74), 'Brick', name='RChimney'), add('Block', (3.3, 0.5, 3.3), (-22, 34.2, -44), (110, 106, 100), 'Concrete', name='RChimneyCap')
# the porch in front of the door
add('Block', (15.0, 0.44, 6.6), (-26, 0.0, -23.6), (176, 132, 92), 'WoodPlanks', name='RPorch')
for x in (-33.0, -29.4, -22.6, -19.0):
    add('Block', (0.7, 8.8, 0.7), (x, 4.6, -20.8), TRIM, name='RColumn'), add('Block', (1.0, 0.6, 1.0), (x, 0.5, -20.8), TRIM, name='RColumnBase'), add('Block', (1.0, 0.4, 1.0), (x, 8.9, -20.8), TRIM, name='RColumnCap')
for x0, x1 in ((-32.6, -29.8), (-22.2, -19.4)):
    add('Block', (x1 - x0, 0.22, 0.3), ((x0 + x1) / 2, 3.0, -20.8), TRIM, name='RPorchRail')
    for k in range(4):
        add('Block', (0.16, 2.5, 0.16), (x0 + 0.35 + k * 0.7, 1.6, -20.8), TRIM, name='RBaluster')
add('Block', (16.4, 0.5, 8.0), (-26, 9.9, -23.4), ROOF, 'RoofShingles', rot=(9, 0, 0), name='RPorchRoof'), add('Block', (15.4, 0.7, 0.5), (-26, 9.35, -20.8), TRIM, name='RPorchBeam'), add('Block', (14.8, 0.2, 6.2), (-26, 9.12, -23.9), (214, 226, 230), 'WoodPlanks', name='RPorchCeil')
add('Block', (0.4, 0.9, 0.3), (-23.0, 6.9, -26.75), (40, 40, 44), 'Metal', name='RLampArm'), add('Lathe', (0.8, 1.2, 0.8), (-23.0, 6.6, -26.2), (255, 226, 160), 'Neon', profile=[[0, -0.5], [0.34, -0.5], [0.5, 0.4], [0, 0.4]], seg=6, name='RLamp'), add('Lathe', (1.0, 0.4, 1.0), (-23.0, 7.25, -26.2), (40, 40, 44), 'Metal', profile=[[0, -0.5], [0.5, -0.5], [0, 0.5]], seg=6, name='RLampCap')
add('Block', (0.2, 0.2, 0.2), (-26, 8.9, -23.0), (255, 226, 160), transp=1, name='RPorchLight', light={'color': [255, 206, 140], 'i': 3.5, 'r': 12})
add('Block', (1.5, 1.0, 0.16), (-21.0, 7.0, -26.93), (40, 44, 52), 'Metal', name='RNumber', text={'text': '27', 'color': [255, 232, 180], 'bg': [40, 44, 52], 'face': 'Back', 'size': 300})
for x in (-30.4, -21.2):
    add('Lathe', (1.7, 1.5, 1.7), (x, 0.95, -25.6), (196, 108, 72), 'Concrete', profile=[[0, -0.5], [0.34, -0.5], [0.46, 0.3], [0.5, 0.3], [0.5, 0.5], [0, 0.5]], name='RPlanter')
    add('Ball', (1.9, 1.9, 1.9), (x, 2.5, -25.6), (70, 122, 58), 'Grass', name='RTopiary'), add('Ball', (1.3, 1.3, 1.3), (x, 3.8, -25.6), (76, 130, 62), 'Grass', name='RTopiary')
add('Block', (3.8, 0.4, 7.6), (-26, 0.0, -16.6), (184, 168, 142), 'Concrete', name='RPath')
add('Block', (7.0, 0.4, 14.4), (-38.5, 0.0, -20.2), (176, 170, 160), 'Concrete', name='RDrive')
add('Block', (12.6, 0.36, 1.9), (-3, 0.16, -25.6), (96, 66, 44), 'Concrete', name='RBed')               # tulips under the window (low: they never hide it)
for k in range(24):
    x, z = -8.8 + k * 0.505, -25.9 + (k % 3) * 0.34
    c = [(240, 80, 100), (255, 210, 80), (250, 250, 250), (180, 110, 230)][k % 4]
    add('Cylinder', (0.9, 0.07, 0.07), (x, 0.75, z), (80, 140, 70), rot=(0, 0, 90), name='RStem'), add('Ball', (0.36, 0.5, 0.36), (x, 1.35, z), c, name='RTulip'), add('Ball', (0.12, 0.8, 0.3), (x + 0.12, 0.7, z), (80, 140, 70), rot=(0, 0, -14), name='RTulipLeaf')
bush(-17.0, -25.4, 2.2, flowers=(255, 255, 255)), bush(-14.4, -25.5, 1.9), bush(-11.6, -25.4, 2.1, flowers=(240, 120, 150)), bush(5.6, -25.4, 2.2)
fence(-20.0, 8.4, -13.7), fence(-34.0, -29.0, -13.7)
mailbox(-31.5, -12.9 - 1.6, (36, 92, 82))
add('Cylinder', (4.4, 0.08, 0.08), (15.6, 6.0, -21.4), (150, 130, 100), rot=(0, 0, 90), name='RSwingRope'), add('Torus', (2.2, 2.2, 2.2), (15.6, 2.9, -21.4), (30, 30, 34), rot=(0, 20, 0), tube=0.16, name='RTireSwing')

# ================================================================ MAPLE STREET SCHOOL (north, x -270..-200)
SX, SW, SH = -235.0, 66.0, 19.0
BRK = (178, 92, 70)
add('Block', (SW, SH, 22), (SX, SH / 2 + 0.2, F - 11), BRK, 'Brick', name='SchWalls'), add('Block', (SW + 1.6, 1.0, 23.6), (SX, SH + 0.6, F - 11), (236, 230, 216), 'Concrete', name='SchCornice'), add('Block', (SW + 0.5, 1.6, 22.5), (SX, 0.9, F - 11), (190, 184, 172), 'Concrete', name='SchBase'), add('Block', (SW + 0.4, 0.6, 22.4), (SX, 10.6, F - 11), (236, 230, 216), 'Concrete', name='SchBand')
for k in range(12):
    x = SX - 29.5 + k * 5.363
    if abs(x - SX) < 8.5:
        continue
    for y in (5.9, 14.8):
        win(x, y, 3.4, 5.0, WHITE, None, None, name='SchWin')
add('Block', (15.0, 25.0, 3.0), (SX, 12.7, F + 0.6), BRK, 'Brick', name='SchTower')
for s_ in (-1, 1):
    add('Wedge', (3.0, 5.0, 8.4), (SX + s_ * 4.2, 27.7, F + 0.6), (70, 76, 90), 'RoofShingles', rot=(0, -s_ * 90, 0), name='SchPed'), add('Block', (1.0, 11.4, 1.0), (SX + s_ * 5.6, 5.9, F + 4.6), WHITE, 'Concrete', name='SchColumn'), add('Block', (1.2, 25, 3.3), (SX + s_ * 7.2, 12.7, F + 0.6), (236, 230, 216), 'Concrete', name='SchQuoin')
add('Block', (14.4, 1.2, 5.0), (SX, 12.2, F + 3.6), WHITE, 'Concrete', name='SchPortico')
add('Block', (13.6, 1.9, 0.4), (SX, 14.1, F + 2.25), (30, 60, 110), name='SchSign', text={'text': 'MAPLE STREET SCHOOL', 'color': [255, 255, 255], 'bg': [30, 60, 110], 'face': 'Back', 'size': 44})
add('Cylinder', (0.5, 5.4, 5.4), (SX, 19.6, F + 2.2), WHITE, rot=(0, 90, 0), name='SchClock'), add('Cylinder', (0.56, 4.7, 4.7), (SX, 19.6, F + 2.22), (255, 252, 240), rot=(0, 90, 0), name='SchClock')
for k in range(12):
    a = math.radians(k * 30)
    add('Block', (0.16, 0.6, 0.06), (SX + math.sin(a) * 1.9, 19.6 + math.cos(a) * 1.9, F + 2.54), (30, 30, 36), rot=(0, 0, -k * 30), name='SchTick')
add('Block', (0.2, 1.5, 0.06), (SX + 0.62, 19.45, F + 2.56), (30, 30, 36), rot=(0, 0, -105), name='SchHand'), add('Block', (0.14, 2.0, 0.06), (SX + 0.8, 19.6 - 0.1, F + 2.6), (30, 30, 36), rot=(0, 0, -96), name='SchHand')
for s_ in (-1, 1):                                                                                # double doors
    add('Block', (3.0, 8.0, 0.3), (SX + s_ * 1.58, 4.2, F + 2.2), (190, 50, 46), 'Wood', name='SchDoor'), add('Block', (2.0, 3.0, 0.36), (SX + s_ * 1.58, 5.9, F + 2.22), (56, 72, 96), 'Glass', name='SchDoorGlass'), add('Cylinder', (1.4, 0.16, 0.16), (SX + s_ * 0.45, 3.9, F + 2.5), (206, 210, 216), 'Metal', rot=(0, 0, 90), name='SchDoorBar')
add('Block', (7.2, 0.6, 0.5), (SX, 8.5, F + 2.25), WHITE, name='SchDoorHead')
add('Block', (15.4, 0.44, 8.0), (SX, 0.0, F + 5.6), (190, 184, 172), 'Concrete', name='SchLanding'), add('Block', (9.0, 0.42, 9.0), (SX, 0.0, F + 13.6), (184, 176, 160), 'Concrete', name='SchPath')
add('Cylinder', (24, 0.34, 0.34), (SX + 14, 12, F + 9), (206, 210, 216), 'Metal', rot=(0, 0, 90), name='SchPole'), add('Block', (5.0, 3.0, 0.08), (SX + 16.7, 21.8, F + 9), (60, 130, 200), 'Fabric', name='SchFlag'), add('Block', (5.0, 1.0, 0.1), (SX + 16.7, 21.8, F + 9), (255, 214, 80), 'Fabric', name='SchFlag')
for k in range(7):                                                                                # bike rack
    add('Torus', (1.9, 3.4, 1.9), (SX - 20 + k * 1.5, 0.3, F + 8.0), (206, 210, 216), 'Metal', rot=(0, 90, 0), tube=0.045, arc=180, name='SchRack')
add('Block', (10.6, 0.3, 0.3), (SX - 15.5, 0.3, F + 7.0), (206, 210, 216), 'Metal', name='SchRackBar'), add('Block', (10.6, 0.3, 0.3), (SX - 15.5, 0.3, F + 9.0), (206, 210, 216), 'Metal', name='SchRackBar')
for k in range(9):
    for s_ in (-1, 1):
        bush(SX + s_ * (11.0 + k * 2.6), F + 2.0, 2.0, flowers=(255, 214, 80) if k % 3 == 1 else None)
tree(SX - 28, F + 9, 1.1), tree(SX + 27, F + 9.4, 1.15, (96, 140, 58)), tree(SX + 38, F - 4, 1.2), tree(SX - 39, F - 4, 1.2, (110, 140, 60))
for k in range(4):                                                                                # a hazy row of trees across from the school
    tree(SX - 36 + k * 22, 24, 1.15, [(84, 134, 62), (96, 140, 58)][k % 2])

# ================================================================ the bus stop (south sidewalk)
BX = -88.0
add('Block', (12.0, 0.42, 5.4), (BX, 0.0, 15.7), (190, 184, 172), 'Concrete', name='BusPad')
for x in (BX - 5, BX + 5):
    for z in (13.6, 17.8):
        add('Cylinder', (8.4, 0.26, 0.26), (x, 4.4, z), (40, 46, 56), 'Metal', rot=(0, 0, 90), name='BusPost')
add('Block', (11.4, 0.36, 5.8), (BX, 8.7, 15.6), (40, 120, 190), 'Shiny', rot=(-4, 0, 0), name='BusRoof')
add('Block', (9.8, 6.0, 0.1), (BX, 4.6, 17.85), (170, 200, 220), 'Glass', transp=0.65, name='BusGlass')
for x in (BX - 5, BX + 5):
    add('Block', (0.1, 6.0, 3.9), (x, 4.6, 15.7), (170, 200, 220), 'Glass', transp=0.65, name='BusGlass')
add('Block', (7.4, 0.24, 1.5), (BX - 0.6, 1.8, 16.7), OAK, 'Wood', name='BusBench'), add('Block', (7.4, 2.0, 0.2), (BX - 0.6, 2.85, 17.45), OAK, 'Wood', rot=(-8, 0, 0), name='BusBench')
for x in (BX - 3.6, BX + 2.4):
    add('Block', (0.24, 1.5, 1.3), (x, 0.95, 16.7), (40, 46, 56), 'Metal', name='BusBenchLeg')
add('Cylinder', (9.4, 0.3, 0.3), (BX + 8.4, 4.9, 12.6), (206, 210, 216), 'Metal', rot=(0, 0, 90), name='BusSignPole')
add('Cylinder', (0.2, 2.8, 2.8), (BX + 8.4, 9.2, 12.35), (40, 120, 190), 'Shiny', rot=(0, 90, 0), name='BusSign'), add('Block', (1.9, 1.5, 0.04), (BX + 8.4, 9.2, 12.22), (40, 120, 190), name='BusSignText', text={'text': 'BUS\n12', 'color': [255, 255, 255], 'bg': [40, 120, 190], 'size': 190})
add('Block', (1.9, 1.5, 0.04), (BX + 8.4, 9.2, 12.48), (40, 120, 190), name='BusSignText', text={'text': 'BUS\n12', 'color': [255, 255, 255], 'bg': [40, 120, 190], 'size': 190, 'face': 'Back'})
add('Lathe', (1.7, 2.8, 1.7), (BX - 7.4, 1.6, 15.4), (60, 110, 80), 'Metal', profile=[[0, -0.5], [0.42, -0.5], [0.5, 0.4], [0.44, 0.44], [0.44, 0.5], [0, 0.5]], name='BusBin')

# ================================================================ MILO'S ROOM
X1, W1, D1, H11 = 600.0, 28.0, 24.0, 11.0
WALL, LOW = (74, 96, 150), (44, 58, 104)
i0 = len(parts)
room(X1, W1, D1, H11, WALL, (120, 88, 62), ceil=(214, 220, 236), name='Milo')
add('Block', (W1, H11, 0.6), (X1, 0.2 + H11 / 2, -D1 / 2 - 0.3), WALL, name='MiloWallF')
for sz, pos in (((W1, 3.4, 0.12), (X1, 1.9, D1 / 2 - 0.05)), ((W1, 3.4, 0.12), (X1, 1.9, -D1 / 2 + 0.05)), ((0.12, 3.4, D1), (X1 - W1 / 2 + 0.05, 1.9, 0)), ((0.12, 3.4, D1), (X1 + W1 / 2 - 0.05, 1.9, 0))):
    add('Block', sz, pos, LOW, name='MiloLow')
for sz, pos in (((W1, 0.3, 0.2), (X1, 3.7, D1 / 2 - 0.08)), ((W1, 0.3, 0.2), (X1, 3.7, -D1 / 2 + 0.08)), ((0.2, 0.3, D1), (X1 - W1 / 2 + 0.08, 3.7, 0)), ((0.2, 0.3, D1), (X1 + W1 / 2 - 0.08, 3.7, 0))):
    add('Block', sz, pos, (240, 130, 50), name='MiloStripe')
for sz, pos, c in (((W1 - 0.4, 0.18, 0.14), (X1, H11 - 0.1, D1 / 2 - 0.15), (120, 90, 255)), ((W1 - 0.4, 0.18, 0.14), (X1, H11 - 0.1, -D1 / 2 + 0.15), (120, 90, 255)), ((0.14, 0.18, D1 - 0.4), (X1 - W1 / 2 + 0.15, H11 - 0.1, 0), (60, 190, 255)), ((0.14, 0.18, D1 - 0.4), (X1 + W1 / 2 - 0.15, H11 - 0.1, 0), (60, 190, 255))):
    add('Block', sz, pos, c, 'Neon', name='MiloLED')
for r_, c in ((6.4, (240, 130, 50)), (5.6, (250, 240, 220)), (4.8, (50, 150, 170)), (2.4, (250, 240, 220)), (1.7, (240, 130, 50))):   # a round rug
    add('Cylinder', (0.05 + (7 - r_) * 0.008, r_ * 2, r_ * 2), (X1, 0.23, 0.0), c, 'Fabric', rot=(0, 0, 90), seg=72, name='MiloRug')
# low table, beanbags
add('Lathe', (4.6, 0.24, 4.6), (X1, 1.38, 1.6), (240, 236, 226), 'Shiny', profile=[[0, -0.5], [0.48, -0.5], [0.5, -0.2], [0.5, 0.2], [0.48, 0.5], [0, 0.5]], seg=64, name='MTable')
for k in range(3):
    a = math.radians(90 + k * 120)
    add('Cylinder', (1.25, 0.24, 0.24), (X1 + math.cos(a) * 1.6, 0.75, 1.6 + math.sin(a) * 1.6), OAK, 'Wood', rot=(0, 0, 90), name='MTableLeg')


def beanbag(x, z, c, yaw=0):
    a = math.radians(yaw)
    f = (-math.sin(a), -math.cos(a))
    add('Lathe', (4.4, 1.6, 4.4), (x, 1.0, z), c, 'Fabric', profile=[[0, -0.5], [0.4, -0.5], [0.5, -0.16], [0.46, 0.24], [0.34, 0.42], [0, 0.34]], name='MBean')
    add('Ball', (4.0, 3.4, 1.9), (x - f[0] * 1.35, 2.1, z - f[1] * 1.35), [min(255, q + 8) for q in c], 'Fabric', rot=(0, yaw, 0), name='MBean')
    add('Lathe', (0.5, 0.4, 0.5), (x - f[0] * 1.6, 3.85, z - f[1] * 1.6), [max(0, q - 30) for q in c], 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.2, 0.2], [0.34, 0.5], [0, 0.5]], name='MBeanKnot')


beanbag(X1 - 4.2, -1.6, (226, 84, 60), 200), beanbag(X1 + 4.2, -1.6, (70, 170, 120), 160)
# the desk: two monitors, keyboard, tower with a glowing fan, chair, lamp
dz = D1 / 2 - 1.7
add('Block', (10.0, 0.3, 3.0), (X1 - 6.0, 3.1, dz), OAK, 'Wood', name='MDesk')
for x in (X1 - 10.7, X1 - 1.3):
    add('Block', (0.3, 2.8, 2.8), (x, 1.6, dz), (50, 54, 64), 'Metal', name='MDeskLeg')
for x, yaw, w in ((X1 - 7.4, -8, 4.2), (X1 - 3.4, 14, 3.4)):
    a = math.radians(yaw)
    add('Block', (w + 0.24, 2.5, 0.2), (x, 5.1, dz + 0.6), (24, 24, 28), rot=(0, yaw, 0), name='MMonitor'), add('Block', (w, 2.26, 0.05), (x - math.sin(a) * 0.13, 5.1, dz + 0.6 - math.cos(a) * 0.13), (30, 120, 210), rot=(0, yaw, 0), name='MScreen', text={'text': '', 'bg': [30, 120, 210], 'image': A_ + 'monitor.png', 'screen': 0.85})
    add('Block', (0.3, 1.0, 0.2), (x, 3.7, dz + 0.75), (24, 24, 28), name='MMonStand'), add('Block', (1.5, 0.1, 1.0), (x, 3.3, dz + 0.6), (24, 24, 28), name='MMonStand')
add('Block', (3.0, 0.14, 0.9), (X1 - 6.8, 3.34, dz - 0.7), (30, 30, 36), name='MKeys')
for k in range(24):
    add('Block', (0.2, 0.06, 0.2), (X1 - 8.05 + (k % 12) * 0.228, 3.43, dz - 0.9 + (k // 12) * 0.32), [(255, 80, 120), (255, 190, 60), (90, 220, 140), (70, 170, 255), (170, 110, 255)][(k % 12) // 3], 'Neon', name='MKey')
add('Ball', (0.4, 0.2, 0.6), (X1 - 4.6, 3.36, dz - 0.7), (30, 30, 36), name='MMouse')
add('Block', (1.4, 2.6, 2.6), (X1 - 9.6, 4.55, dz), (28, 28, 34), name='MTower')
for y in (4.0, 5.2):
    add('Torus', (1.0, 1.0, 1.0), (X1 - 9.6, y, dz - 1.34), (90, 230, 255) if y < 5 else (255, 90, 200), 'Neon', tube=0.08, name='MFan')
cx_, cz_ = X1 - 6.4, dz - 4.0                                                                     # the gaming chair, swung round
add('Block', (2.4, 0.5, 2.2), (cx_, 2.0, cz_), (30, 30, 36), name='MChair'), add('Block', (2.2, 3.8, 0.5), (cx_, 4.0, cz_ - 1.0), (30, 30, 36), rot=(8, 0, 0), name='MChair'), add('Block', (0.6, 3.6, 0.56), (cx_, 4.0, cz_ - 1.0), (240, 130, 50), rot=(8, 0, 0), name='MChair'), add('Block', (1.5, 0.7, 0.6), (cx_, 5.5, cz_ - 1.0), (240, 130, 50), rot=(8, 0, 0), name='MChair')
add('Cylinder', (1.3, 0.3, 0.3), (cx_, 1.1, cz_), (90, 92, 98), 'Metal', rot=(0, 0, 90), name='MChairPole')
for k in range(5):
    a = k * 1.257
    add('Block', (1.3, 0.16, 0.2), (cx_ + math.cos(a) * 0.65, 0.46, cz_ + math.sin(a) * 0.65), (50, 52, 58), rot=(0, -math.degrees(a), 0), name='MChairFoot'), add('Ball', (0.3, 0.3, 0.3), (cx_ + math.cos(a) * 1.25, 0.35, cz_ + math.sin(a) * 1.25), (24, 24, 28), name='MCaster')
# the loft bed on the right wall: bed on top, bookshelf den under it, ladder, string lights
bx, bz = X1 + W1 / 2 - 2.9, 5.0
for x in (bx - 2.6, bx + 2.6):
    for z in (bz - 5.6, bz + 5.6):
        add('Block', (0.4, 8.0, 0.4), (x, 4.2, z), OAK, 'Wood', name='MLoftPost')
add('Block', (5.6, 0.4, 11.6), (bx, 6.0, bz), OAK, 'Wood', name='MLoft'), add('Block', (5.0, 0.8, 11.0), (bx, 6.6, bz), (246, 246, 250), 'Fabric', name='MMattress'), add('Block', (5.1, 0.4, 7.4), (bx, 7.0, bz - 1.7), (52, 92, 190), 'Fabric', name='MDuvet')
for k in range(5):
    add('Block', (5.14, 0.42, 0.4), (bx, 7.01, bz - 4.8 + k * 1.6), (250, 200, 70), 'Fabric', name='MDuvetStripe')
add('Ball', (3.6, 0.9, 1.9), (bx, 7.4, bz + 4.2), (250, 250, 252), 'Fabric', name='MPillow')
for y in (7.2, 8.0):
    add('Block', (0.2, 0.24, 11.2), (bx - 2.6, y, bz), OAK, 'Wood', name='MLoftRail')
for k in range(6):
    add('Cylinder', (1.7, 0.2, 0.2), (bx - 3.0 + 0.02, 1.0 + k * 0.95, bz - 4.4), OAK, 'Wood', rot=(0, 90, 0), name='MRung')
for z in (bz - 5.3, bz - 3.5):
    add('Block', (0.24, 6.6, 0.24), (bx - 3.0, 3.5, z), OAKD, 'Wood', name='MLadder')
for y in (0.5, 2.4, 4.3):
    add('Block', (1.3, 0.16, 9.0), (X1 + W1 / 2 - 0.8, y, bz + 0.6), (250, 250, 246), name='MShelf')
for k in range(52):                                                                              # books, figures, a globe
    i, j = divmod(k, 26)
    h = R2.uniform(1.0, 1.5)
    if (k * 7) % 11 < 9:
        add('Block', (0.9, h, 0.26), (X1 + W1 / 2 - 0.7, (0.58, 2.48)[i] + h / 2, bz - 3.6 + j * 0.33), R2.choice([(220, 70, 70), (250, 190, 60), (70, 160, 110), (70, 120, 210), (170, 100, 200), (240, 236, 226)]), name='MBook')
for k, c in enumerate(((250, 200, 60), (206, 210, 216), (200, 130, 70))):                              # trophies
    add('Lathe', (0.8, 1.3, 0.8), (X1 + W1 / 2 - 0.9, 5.03, bz - 2.6 + k * 1.5), c, 'Gold' if k != 1 else 'Metal', profile=[[0, -0.5], [0.4, -0.5], [0.4, -0.36], [0.1, -0.3], [0.1, -0.06], [0.42, 0.1], [0.5, 0.5], [0.42, 0.5], [0.3, 0.14], [0, 0.06]], name='MTrophy')
for k in range(12):
    z = bz - 5.4 + k * 0.98
    add('Ball', (0.24, 0.3, 0.24), (bx - 2.86, 5.68, z), [(255, 214, 120), (255, 150, 90)][k % 2], 'Neon', name='MStringLight')
# the umbrella shrine: the umbrella that kept him dry, in a glass case on the left wall with a gold plaque
ux = X1 - W1 / 2
add('Block', (0.2, 6.6, 3.0), (ux + 0.15, 6.6, -2.0), (120, 40, 50), 'Fabric', name='MCaseBack')
for sz, pos in (((1.3, 0.3, 3.4), (ux + 0.65, 3.4, -2.0)), ((1.3, 0.3, 3.4), (ux + 0.65, 9.9, -2.0)), ((1.3, 6.4, 0.24), (ux + 0.65, 6.65, -3.6)), ((1.3, 6.4, 0.24), (ux + 0.65, 6.65, -0.4))):
    add('Block', sz, pos, (150, 104, 66), 'Wood', name='MCase')
add('Block', (0.06, 6.2, 2.9), (ux + 1.24, 6.65, -2.0), (200, 226, 240), 'Glass', transp=0.86, name='MCaseGlass')
for k in range(8):                                                                               # the folded umbrella, blue and yellow
    add('Lathe', (1.05, 3.6, 1.05), (ux + 0.68, 7.4, -2.0), (250, 200, 50) if k % 2 else (40, 60, 130), 'Fabric', profile=[[0.14, 0.5], [0.3, 0.1], [0.5, -0.36], [0.4, -0.5], [0, -0.5]], phi=[k * 45, 45], seg=3, dside=True, name='MUmbrella')
add('Cylinder', (5.4, 0.12, 0.12), (ux + 0.68, 6.9, -2.0), (206, 210, 216), 'Metal', rot=(0, 0, 90), name='MUmbrellaRod'), add('Torus', (0.74, 0.74, 0.74), (ux + 0.68, 4.24, -1.63), (40, 40, 46), 'Shiny', rot=(180, 90, 0), tube=0.14, arc=200, name='MUmbrellaHook')
add('Block', (0.1, 0.9, 3.0), (ux + 1.36, 3.3, -2.0), (214, 172, 76), 'Gold', name='MPlaque')
add('Block', (2.9, 0.84, 0.05), (ux + 1.45, 3.3, -2.0), (214, 172, 76), rot=(0, 270, 0), name='MPlaqueText', text={'text': 'I STAYED DRY', 'color': [60, 34, 10], 'bg': [226, 186, 92], 'size': 78})
add('Block', (0.3, 0.3, 0.3), (ux + 0.9, 9.62, -2.0), (255, 236, 190), 'Neon', name='MCaseSpot')
# posters, window, door, beanie clutter
for (x, y, img, face, z) in ((ux + 0.12, 7.4, 'poster_game.png', 'E', 4.4), (ux + 0.12, 7.4, 'poster_race.png', 'E', 8.4), (X1 - 3.2, 7.4, 'poster_race.png', 'S', -D1 / 2 + 0.12)):
    wall_photo(x, y, z, 2.9, 4.0, img, face, 'MPoster', (30, 30, 36))
window_light(X1 + 4.6, 7.0, D1 / 2, 5.0, 4.4, axis='z', name='MWin', li=7)
for s_ in (-1, 1):
    for k in range(5):
        add('Cylinder', (6.0, 0.4, 0.4), (X1 + 4.6 + s_ * (3.4 - k * 0.32), 6.6, D1 / 2 - 0.9), (240, 130, 50) if k % 2 else (226, 110, 40), 'Fabric', rot=(0, 0, 90), name='MCurtain')
add('Cylinder', (8.4, 0.16, 0.16), (X1 + 4.6, 9.75, D1 / 2 - 0.9), (40, 40, 46), 'Metal', name='MCurtainRod')
dx_ = X1 + 6.6
add('Block', (4.0, 7.6, 0.24), (dx_, 4.0, -D1 / 2 + 0.16), (250, 250, 246), 'Wood', name='MDoor')
for y, h in ((2.2, 2.6), (5.7, 3.0)):
    for s_ in (-1, 1):
        add('Block', (1.4, h, 0.08), (dx_ + s_ * 0.9, y, -D1 / 2 + 0.31), (232, 232, 226), 'Wood', name='MDoorPanel')
add('Ball', (0.36, 0.36, 0.36), (dx_ - 1.6, 3.8, -D1 / 2 + 0.46), (214, 172, 76), 'Gold', name='MDoorKnob')
for x in (dx_ - 2.25, dx_ + 2.25):
    add('Block', (0.5, 8.2, 0.4), (x, 4.3, -D1 / 2 + 0.2), WHITE, name='MDoorTrim')
add('Block', (5.4, 0.5, 0.44), (dx_, 8.5, -D1 / 2 + 0.2), WHITE, name='MDoorTrim')
add('Block', (2.6, 1.7, 0.1), (dx_, 6.0, -D1 / 2 + 0.42), (30, 34, 50), name='MDoorSign', text={'text': "MILO'S\nBASE", 'color': [255, 200, 70], 'bg': [30, 34, 50], 'face': 'Back', 'size': 170})
# over the desk: a shelf of figures, pennants, a neon GG; on the front wall a dresser; glow stars everywhere
add('Block', (6.6, 0.2, 1.1), (X1 - 6.0, 7.5, D1 / 2 - 0.6), OAK, 'Wood', name='MWallShelf')
for k, (c, h2) in enumerate(((((250, 200, 60), (60, 120, 220)), 1.2), (((226, 84, 60), (40, 40, 50)), 1.0), (((120, 200, 120), (240, 240, 236)), 1.3), (((190, 120, 230), (60, 60, 80)), 1.0))):   # little block figures
    x = X1 - 8.4 + k * 1.5
    add('Block', (0.5, 0.45 * h2, 0.26), (x, 7.6 + 0.22 * h2, D1 / 2 - 0.7), c[1], name='MFig'), add('Block', (0.52, 0.5 * h2, 0.28), (x, 7.6 + 0.7 * h2, D1 / 2 - 0.7), c[0], name='MFig'), add('Cylinder', (0.34, 0.36, 0.36), (x, 7.6 + 0.95 * h2 + 0.18, D1 / 2 - 0.7), (246, 214, 90), rot=(0, 0, 90), name='MFig')
    for s_ in (-1, 1):
        add('Block', (0.24, 0.5 * h2, 0.26), (x + s_ * 0.39, 7.6 + 0.7 * h2, D1 / 2 - 0.7), c[0], name='MFig')
for k, c in enumerate(((240, 130, 50), (250, 200, 60), (50, 150, 170), (226, 84, 60), (120, 200, 120), (240, 130, 50), (250, 200, 60))):
    x = X1 - 10.4 + k * 1.45
    y = 10.15
    add('Extrude', (0.05, 1, 1), (x, y, D1 / 2 - 0.12), c, 'Fabric', rot=(0, 90, 0), profile=[[-0.55, 0], [0.55, 0], [0, -1.3]], bevel=0.01, name='MPennant')
add('Cylinder', (9.4, 0.04, 0.04), (X1 - 6.05, 10.17, D1 / 2 - 0.12), (250, 250, 250), name='MPennantString')
def neon(pts, c, x, y, z, k=1.0, m=-1):                                                            # m = 1 on a wall that faces +Z, -1 facing -Z
    for (a, b), (a2, b2) in zip(pts, pts[1:]):
        L2 = math.hypot(a2 - a, b2 - b) * k
        add('Cylinder', (L2 + 0.1, 0.13, 0.13), (x + m * (a + a2) / 2 * k, y + (b + b2) / 2 * k, z), c, 'Neon', rot=(0, 0, m * math.degrees(math.atan2(b2 - b, a2 - a))), name='MNeon')
Gp = [(0.9, 1.3), (0.6, 1.6), (0.3, 1.6), (0, 1.3), (0, 0.3), (0.3, 0), (0.7, 0), (0.95, 0.3), (0.95, 0.8), (0.55, 0.8)]
add('Block', (3.0, 2.3, 0.1), (X1 - 9.0, 8.2, -D1 / 2 + 0.1), (20, 22, 36), name='MNeonBack')
neon(Gp, (255, 90, 200), X1 - 10.15, 7.4, -D1 / 2 + 0.25, 1.0, 1), neon(Gp, (90, 230, 255), X1 - 8.8, 7.4, -D1 / 2 + 0.25, 1.0, 1)
add('Block', (5.4, 3.2, 2.0), (X1 - 9.0, 1.8, -D1 / 2 + 1.2), (240, 236, 226), 'Wood', name='MDresser'), add('Block', (5.7, 0.2, 2.2), (X1 - 9.0, 3.5, -D1 / 2 + 1.2), OAK, 'Wood', name='MDresser')
for i_ in range(3):
    for s_ in (-1, 1):
        add('Block', (2.4, 0.84, 0.08), (X1 - 9.0 + s_ * 1.32, 0.85 + i_ * 0.98, -D1 / 2 + 2.24), [(240, 130, 50), (50, 150, 170)][(i_ + (s_ > 0)) % 2], 'Wood', name='MDrawer'), add('Ball', (0.2, 0.2, 0.2), (X1 - 9.0 + s_ * 1.32, 0.85 + i_ * 0.98, -D1 / 2 + 2.34), (40, 40, 46), name='MDrawerKnob')
add('Lathe', (1.2, 1.6, 1.2), (X1 - 10.6, 4.4, -D1 / 2 + 1.2), (255, 120, 60), 'Neon', profile=[[0.2, -0.5], [0.5, -0.3], [0.32, 0.5], [0, 0.5], [0, -0.5]], name='MLava'), add('Ball', (1.5, 1.5, 1.5), (X1 - 7.6, 4.45, -D1 / 2 + 1.2), (70, 150, 210), 'Shiny', name='MGlobe'), add('Lathe', (0.9, 0.24, 0.9), (X1 - 7.6, 3.7, -D1 / 2 + 1.2), OAKD, 'Wood', profile=[[0, -0.5], [0.5, -0.5], [0.2, 0.5], [0, 0.5]], name='MGlobe')
for k in range(5):
    add('Ball', (0.7, 0.5, 0.7), (X1 - 7.6 + math.cos(k * 1.5) * 0.46, 4.45 + math.sin(k * 2.3) * 0.4, -D1 / 2 + 1.2 + math.sin(k * 1.5) * 0.46), (90, 170, 90), name='MGlobeLand')
for k in range(34):
    side = k % 4
    y, u, q = R2.uniform(6.0, 10.4), R2.uniform(-10, 10), 0.18 + (k % 3) * 0.07
    pos, rt = {0: ((X1 + u, y, D1 / 2 - 0.03), (0, 0, 45)), 1: ((X1 + u, y, -D1 / 2 + 0.03), (0, 0, 45)), 2: ((X1 - W1 / 2 + 0.03, y, u), (45, 0, 0)), 3: ((X1 + W1 / 2 - 0.03, y, u), (45, 0, 0))}[side]
    add('Block', (q, q, 0.05) if side < 2 else (0.05, q, q), pos, (226, 250, 170), 'Neon', rot=rt, name='MGlowStar')
wall_photo(X1 + 0.8, 7.4, -D1 / 2 + 0.12, 2.9, 4.0, 'poster_space.png', 'S', 'MPosterB', (30, 30, 36))
sbx = X1 - 9.6                                                                                   # Ren's sleeping bag and pillow, a skateboard, a ball, laundry
add('Lathe', (2.9, 7.6, 1.3), (sbx, 0.85, -5.6), (60, 130, 230), 'Fabric', rot=(90, 0, 0), profile=[[0, -0.5], [0.34, -0.48], [0.44, -0.3], [0.5, 0.2], [0.48, 0.46], [0, 0.5]], name='MSleepBag'), add('Ball', (2.6, 0.9, 1.6), (sbx, 0.95, -1.4), (250, 250, 252), 'Fabric', name='MSleepPillow')
add('Block', (0.1, 0.1, 5.6), (sbx + 0.7, 1.42, -5.4), (250, 210, 80), 'Metal', name='MZip')
add('Extrude', (0.9, 1, 1), (X1 + 11.0, 2.3, -11.25), (240, 90, 120), 'Shiny', rot=(-14, 0, 0), profile=[[0.0, -1.9], [0.12, -1.9], [0.12, 1.9], [0.0, 1.9]], bevel=0.05, name='MSkate')
for y in (1.1, 3.5):
    for s_ in (-1, 1):
        add('Cylinder', (0.24, 0.44, 0.44), (X1 + 11.0 + s_ * 0.3, y, -10.93 - (y - 2.3) * 0.25), (250, 240, 220), 'Shiny', name='MSkateWheel')
add('Ball', (1.3, 1.3, 1.3), (X1 - 12.4, 0.85, -10.4), (236, 126, 50), name='MBall')
add('Lathe', (2.2, 2.6, 2.2), (X1 + 2.6, 1.5, -10.4), (190, 150, 100), 'Burlap', profile=[[0, -0.5], [0.42, -0.5], [0.5, 0.5], [0.46, 0.5], [0.4, -0.4], [0, -0.4]], name='MHamper')
for k, c in enumerate(((226, 84, 60), (70, 170, 120), (250, 200, 60))):
    add('Ball', (1.3, 0.8, 1.2), (X1 + 2.6 + math.cos(k * 2.1) * 0.35, 2.9 + k * 0.12, -10.4 + math.sin(k * 2.1) * 0.35), c, 'Fabric', name='MLaundry')
add('Lathe', (2.6, 1.0, 2.6), (X1, H11 - 0.3, 0.0), (255, 244, 220), 'Neon', profile=[[0, -0.5], [0.3, -0.42], [0.46, -0.1], [0.5, 0.5], [0, 0.5]], name='MCeilLamp', light={'color': [255, 226, 186], 'i': 20, 'r': 30})
add('Block', (0.2, 0.2, 0.2), (X1 - 6.0, 6.4, 6.0), (140, 120, 255), transp=1, name='MGlow', light={'color': [130, 120, 255], 'i': 8, 'r': 16})

out = os.path.join(here, '..', 'shared', 'maps', 'call_town.json')
import sys as _sys; _sys.path.insert(0, here)
from zfight_fix import fix_zfighting
_n = 0 if '--draft' in _sys.argv else fix_zfighting([p for p in parts if p['pos'][0] > 500], verbose=False) + fix_zfighting([p for p in parts if p['pos'][0] <= 500], verbose=False)   # Milo's room is far away: its own (faster) pass; --draft skips both
json.dump({'name': 'call_town', 'parts': parts}, open(out, 'w'))
print(f'call_town: {len(parts)} parts, z-fight fix pushed {_n}, lights {sum(1 for p in parts if p.get("light"))}')
