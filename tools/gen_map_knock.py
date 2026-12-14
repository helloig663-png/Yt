"""Map 'knock_town' (story 07, the Night Visitor) = the suburb at midnight + interior sets away from the street.

usage: python3 tools/gen_map_knock.py  ->  shared/maps/knock_town.json
Key spots (story coordinates; actors stand at y = 0.2 + h, outside on a porch step y = 0.8 + h):
  REN's house   north cx=-12: front door centre x -15.36 at z -26.9 (the map door is gone: story prop 'front_door' yaw 180,
                hinge at (-13.46, 0.8, -26.75), it runs toward -X). Dark hallway recess behind it. Porch step top y 0.8, z -27..-23.8.
                Porch lamp left of the door. Doormat prop at (-15.36, 0.8, -25.2).
  MAILMAN       north cx=-58, door x -61.36.   KIDS (six kids) north cx=34, door x 30.64, toys on the lawn.
  MRS. PELL     north cx=126 (the end of the street): grey-lilac siding, purple door prop 'pell_door' yaw 180, hinge at (124.54, 0.8, -26.75);
                rocking chair, overgrown bushes, dead plants, a candle in the window.
  INTERIOR SETS (floor top y = 0.2):
   HOUSE X0=420 (Ren's ground floor, double height to 19): front wall z=-14 (porch/street side, -Z). Front door gap x X0-13.9..X0-10.1
         (prop 'front_door' yaw 0, hinge (X0-13.9, 0.2, -14.05), opens inward with rot [0,-90,0]). Porch outside z -14..-21, night backdrop.
         Stairs along the right wall x X0+13..X0+18, 12 steps from z -6 up to the landing (top y 9.2, z 8.4..14), dark upstairs hall
         door on the back wall above the landing. Hall: wall clock (X0-6, 10.5, -13.6) yaw 180, family photo, coat rack, shoe rack.
         Living: couch, rug, lamp. Kitchen back-left: counter, fridge spot (X0-3, 0.2, 12.2) yaw 0, table (X0-12, 5) with 3 chairs.
   ROOM  X1=560 (Ren's bedroom): front wall z=-10 with the doorway x X1-9.4..X1-5 (up to y 9.6). Bed head at the back right
         (X1+8.5, z 5), nightstand top (X1+4.4, 2.7, 8.2) for the alarm clock (yaw 0). Closet prop on the left wall at
         (X1-10.3, 0.2, 2.5) yaw -90 (doors open toward +X). Window with the moon on the back wall.
   PELL  X2=700 (Mrs. Pell's dining room): table prop at (X2, 0.2, 0); her chair z -2.9 (faces +Z), Harold's chair z +2.9 (faces -Z).
         Fireplace on the back wall, mantel top y 6.3 at z 8.7: photo prop at (X2, 6.3, 8.6) yaw 0. Grandfather clock, china cabinet.
   MAIL  X3=840 (the mailman's bedroom): bed (X3+3, z 3), door gap on the front wall x X3-7.5..X3-3.5.
   KIDS  X4=980 (the six kids' hallway): front wall z=-7 with door gap x X4-1.9..X4+1.9 (prop 'kids_door' yaw 0, hinge (X4-1.9, 0.2, -7.05)).
         The family lines up along x at z -3 facing -Z.
"""
import json
import math
import os
import random

here = os.path.dirname(__file__)
base = json.load(open(os.path.join(here, '..', 'shared', 'maps', 'suburb.json')))
R = random.Random(707)
DROP = ('Truck', 'Windshield', 'Wheel', 'Ramp', 'Box', 'Tape')
REN_DOOR, PELL_DOOR = -15.36, 122.64


CUSTOM = (-12.0, 34.0, 126.0)        # Ren's, the six kids', Mrs. Pell's houses are built from scratch below
KEEP = ('Sidewalk', 'Curb', 'Joint', 'Baseplate', 'Road', 'EdgeLine', 'LaneDash', 'Lamp', 'Picket', 'FenceRail', 'Zebra')


def keep(p):
    n = p.get('name', '')
    if n.startswith(DROP):
        return False
    x, z = p['pos'][0], p['pos'][2]
    for cx in CUSTOM:
        if abs(x - cx) <= 15.6 and z < -13.2 and not n.startswith(KEEP):
            return False
    return True


parts = [p for p in base['parts'] if keep(p)]
PALETTE = [((214, 196, 160), (120, 70, 50)), ((170, 190, 170), (70, 70, 80)), ((226, 226, 220), (60, 64, 80)),
           ((190, 150, 120), (90, 60, 50)), ((150, 170, 196), (60, 60, 70)), ((206, 170, 150), (80, 50, 44))]
_hc = {}
for p in parts:                              # every other house gets its own colours, so the street isn't one house copied
    x, z = p['pos'][0], p['pos'][2]
    if abs(z) > 26 and p.get('name') in ('Walls', 'Gable', 'Roof', 'Ridge', 'GarageRoof', 'Garage'):
        key = round(x / 23)
        sid, roof = PALETTE[_hc.setdefault(key, len(_hc) % len(PALETTE))]
        if p['name'] in ('Walls', 'Gable', 'Garage'):
            p['color'], p['mat'] = list(sid), ('WoodPlanks' if _hc[key] % 2 else p.get('mat', 'Brick'))
        else:
            p['color'] = list(roof)


def add(shape, size, pos, color, mat='SmoothPlastic', rot=None, name='Part', **kw):
    p = {'shape': shape, 'size': [round(v, 3) for v in size], 'pos': [round(v, 3) for v in pos], 'color': list(color), 'mat': mat, 'name': name}
    if rot:
        p['rot'] = list(rot)
    p.update(kw)
    parts.append(p)
    return p


WHITE, DARK, NAVY = (238, 236, 230), (26, 22, 20), (14, 18, 38)


def doorway(cx, z, w=4.2, h=7.4, y0=0.8, col=WHITE, name='Doorway', recess=True, face=1):
    """an open doorway: two jambs + a lintel, and (outside walls) a dark hallway recess behind the door"""
    for s in (-1, 1):
        add('Block', (0.4, h + 0.4, 0.5), (cx + s * (w / 2 + 0.2), y0 + h / 2 + 0.2, z), col, name=name + 'Jamb')
    add('Block', (w + 1.2, 0.5, 0.5), (cx, y0 + h + 0.45, z), col, name=name + 'Lintel')
    if recess:
        add('Block', (w, h, 0.2), (cx, y0 + h / 2, z - face * 0.35), DARK, name=name + 'Recess')


# ---------------------------------------------------------------- custom houses (two storeys, gable to the street)
F = -27.0                      # front wall plane (north side; the street is at +Z)


def win(x, y, w, h, trim, shutter=None, box=None, lit=None, tilt=0, name='Win'):
    """a window on the front wall: trim frame, glass (dark, or lit warm), muntins, sill, optional shutters + flower box"""
    add('Block', (w + 0.7, h + 0.7, 0.25), (x, y, F + 0.12), trim, name=name + 'Trim')
    if lit:
        add('Block', (w, h, 0.3), (x, y, F + 0.16), lit, 'Neon', name=name + 'Lit')
    else:
        add('Block', (w, h, 0.3), (x, y, F + 0.16), (56, 72, 96), 'Glass', name=name + 'Glass')
    add('Block', (0.16, h, 0.36), (x, y, F + 0.18), trim, name=name + 'Muntin')
    add('Block', (w, 0.16, 0.36), (x, y, F + 0.18), trim, name=name + 'Muntin')
    add('Block', (w + 1.0, 0.3, 0.8), (x, y - h / 2 - 0.4, F + 0.4), trim, name=name + 'Sill')
    if shutter:
        sw = w * 0.42
        for s_ in (-1, 1):
            sx = x + s_ * (w / 2 + 0.35 + sw / 2)
            add('Block', (sw, h + 0.4, 0.2), (sx, y, F + 0.12), shutter, rot=(0, 0, tilt * s_) if tilt else None, name=name + 'Shutter')
            for k in range(int(h / 0.5)):
                add('Block', (sw - 0.2, 0.08, 0.06), (sx, y - h / 2 + 0.35 + k * 0.5, F + 0.24), [max(0, c - 35) for c in shutter],
                    rot=(0, 0, tilt * s_) if tilt else None, name=name + 'Louvre')
    if box:
        add('Block', (w + 0.6, 0.8, 1.0), (x, y - h / 2 - 1.0, F + 0.7), (120, 80, 50), 'Wood', name=name + 'FlowerBox')
        for k in range(int(w / 0.6) + 1):
            add('Ball', (0.6, 0.6, 0.6), (x - w / 2 + k * 0.6, y - h / 2 - 0.45, F + 0.7), box[k % len(box)], name=name + 'Flower')


def house(cx, door_x, siding, trim, roof, shutter=None, door=None, lit=None, attic=None, porch=(255, 255, 255), flowers=None,
          tilt=0, chimney=1, name='House'):
    """custom two-storey house: W 26 wide, D 17 deep (front wall at F), siding with clapboard lines and corner boards,
    a floor band, gable roof facing the street with a round attic window, a full-width front porch with columns and a railing,
    windows with shutters (and flower boxes). door = a colour for a map door, or None (the story's door prop goes there)."""
    W, D, yT = 26.0, 17.0, 20.0
    zc = F - D / 2
    darker = [max(0, c - 22) for c in siding]
    add('Block', (W + 1, 0.8, D + 1), (cx, 0.4, zc), (150, 146, 140), 'Concrete', name=name + 'Foundation')
    if door:
        add('Block', (W, yT - 0.8, D), (cx, (yT + 0.8) / 2, zc), siding, 'WoodPlanks', name=name + 'Walls')
    else:            # walls with a hollow 4.6-wide, 4.6-deep dark hall behind the door (the door prop swings into it)
        VW, VD, VH = 4.6, 4.6, 8.2
        for (x0, x1) in ((cx - W / 2, door_x - VW / 2), (door_x + VW / 2, cx + W / 2)):
            add('Block', (x1 - x0, yT - 0.8, D), ((x0 + x1) / 2, (yT + 0.8) / 2, zc), siding, 'WoodPlanks', name=name + 'Walls')
        add('Block', (VW, yT - 0.8, D - VD), (door_x, (yT + 0.8) / 2, F - VD - (D - VD) / 2), siding, 'WoodPlanks', name=name + 'Walls')
        add('Block', (VW, yT - VH, VD), (door_x, (yT + VH) / 2, F - VD / 2), siding, 'WoodPlanks', name=name + 'Walls')
        add('Block', (VW, 0.1, VD), (door_x, 0.85, F - VD / 2), (90, 62, 40), 'WoodPlanks', name=name + 'HallFloor')
        for (sz, pos) in (((VW, VH, 0.1), (door_x, VH / 2 + 0.4, F - VD + 0.06)), ((0.1, VH, VD), (door_x - VW / 2 + 0.06, VH / 2 + 0.4, F - VD / 2)),
                          ((0.1, VH, VD), (door_x + VW / 2 - 0.06, VH / 2 + 0.4, F - VD / 2)), ((VW, 0.1, VD), (door_x, VH - 0.06, F - VD / 2))):
            add('Block', sz, pos, (34, 28, 26), name=name + 'HallDark')
    y = 1.7
    while y < yT:                                                                     # clapboard lines (front + sides)
        if y < 9.6:
            for (x0, x1) in ((cx - W / 2 + 0.03, door_x - 2.1), (door_x + 2.1, cx + W / 2 - 0.03)):   # ends short of the side walls (no Z-fighting)
                add('Block', (x1 - x0, 0.09, 0.05), ((x0 + x1) / 2, y, F + 0.02), darker, name=name + 'Clap')
        else:
            add('Block', (W - 0.06, 0.09, 0.05), (cx, y, F + 0.02), darker, name=name + 'Clap')
        for s_ in (-1, 1):
            add('Block', (0.05, 0.09, D - 0.06), (cx + s_ * (W / 2 + 0.02), y, zc), darker, name=name + 'Clap')
        y += 0.9
    for s_ in (-1, 1):                                                               # corner boards
        for zz in (F, F - D):
            add('Block', (0.6, yT - 0.8, 0.6), (cx + s_ * W / 2, (yT + 0.8) / 2, zz), trim, name=name + 'Corner')
    add('Block', (W + 0.4, 0.45, 0.35), (cx, 10.8, F + 0.1), trim, name=name + 'Band')
    for s_ in (-1, 1):
        add('Block', (0.35, 0.45, D + 0.4), (cx + s_ * (W / 2 + 0.1), 10.8, zc), trim, name=name + 'Band')
    # roof: gables (wedges), two slabs, ridge, trim along the rake
    rise, half = 9.0, W / 2
    ang = math.degrees(math.atan2(rise, half))
    for zz, face in ((F, 1), (F - D, -1)):
        add('Wedge', (0.4, rise, half), (cx - half / 2, yT + rise / 2, zz), siding, 'WoodPlanks', rot=(0, 90, 0), name=name + 'Gable')
        add('Wedge', (0.4, rise, half), (cx + half / 2, yT + rise / 2, zz), siding, 'WoodPlanks', rot=(0, -90, 0), name=name + 'Gable')
    L = math.hypot(half, rise) + 1.6
    for s_ in (-1, 1):
        mx, my = cx + s_ * half / 2, yT + rise / 2 + 0.35
        add('Block', (L, 0.6, D + 2.4), (mx, my, zc), roof, 'RoofShingles', rot=(0, 0, -s_ * ang), name=name + 'Roof')
        add('Block', (L, 0.5, 0.4), (mx, my - 0.25, F + 1.25), trim, rot=(0, 0, -s_ * ang), name=name + 'Rake')
    add('Block', (1.0, 0.6, D + 2.6), (cx, yT + rise + 0.55, zc), [max(0, c - 15) for c in roof], 'RoofShingles', name=name + 'Ridge')
    add('Cylinder', (0.4, 3.2, 3.2), (cx, yT + 3.4, F + 0.15), trim, rot=(0, 90, 0), name=name + 'AtticTrim')
    add('Cylinder', (0.45, 2.6, 2.6), (cx, yT + 3.4, F + 0.18), attic or (56, 72, 96), 'Neon' if attic else 'Glass', rot=(0, 90, 0), name=name + 'Attic')
    add('Block', (0.14, 2.6, 0.5), (cx, yT + 3.4, F + 0.2), trim, name=name + 'AtticBar')
    add('Block', (2.6, 0.14, 0.5), (cx, yT + 3.4, F + 0.2), trim, name=name + 'AtticBar')
    if chimney:
        chx = cx + chimney * (half - 3.5)
        add('Block', (2.6, 13.0, 2.6), (chx, yT + 6.0, zc + 2.5), (150, 70, 56), 'Brick', name=name + 'Chimney')
        add('Block', (3.0, 0.5, 3.0), (chx, yT + 12.7, zc + 2.5), (110, 106, 100), 'Concrete', name=name + 'ChimneyCap')
    # windows: two downstairs either side of the door, three upstairs
    lw = [lit and k in lit for k in range(5)]
    # downstairs windows only where the window + its shutters stay clear of the door frame (and the door's swing)
    dxs = [x for x in (cx - 8.0, cx + 6.0) if abs(x - door_x) > (2.3 + 0.35 + 4.6 * 0.42 + 2.6 if shutter else 5.0)] or [cx + 7.5]
    for k, x in enumerate(dxs):
        win(x, 5.6, 4.6, 4.4, trim, shutter, flowers, lit=(255, 214, 150) if lw[k] else None, tilt=tilt, name=name + 'WinD')
    for k, x in enumerate((cx - 8.0, cx, cx + 8.0)):
        win(x, 15.0, 3.8, 4.2, trim, shutter, None, lit=(255, 214, 150) if lw[2 + k] else None, tilt=tilt, name=name + 'WinU')
    # door: frame + transom window; a map door when a colour is given, else a dark recess for the story's door prop
    for s_ in (-1, 1):
        add('Block', (0.5, 8.2, 0.5), (door_x + s_ * 2.3, 4.9, F + 0.1), trim, name=name + 'DoorJamb')
    add('Block', (5.4, 0.6, 0.5), (door_x, 9.3, F + 0.1), trim, name=name + 'DoorHead')
    add('Block', (3.8, 0.9, 0.3), (door_x, 8.66, F + 0.12), (255, 214, 150) if lit else (56, 72, 96), 'Neon' if lit else 'Glass', name=name + 'Transom')   # clear of the door's back face
    if door:
        add('Block', (3.8, 7.3, 0.3), (door_x, 4.45, F + 0.15), door, 'Wood', name=name + 'Door')
        for (yy, hh) in ((2.2, 2.4), (5.9, 2.6)):
            for s_ in (-1, 1):
                add('Block', (1.3, hh, 0.08), (door_x + s_ * 0.85, yy, F + 0.33), [max(0, c - 25) for c in door], 'Wood', name=name + 'DoorPanel')
        add('Ball', (0.34, 0.34, 0.3), (door_x + 1.45, 4.3, F + 0.4), (214, 178, 84), 'Metal', name=name + 'Knob')
    else:
        pass   # the hollow dark hall behind the doorway is built with the walls
    # porch: deck, two steps, columns, railing, roof, ceiling lamp
    PW = W + 1.0
    add('Block', (PW, 0.8, 7.0), (cx, 0.4, F + 3.5), (130, 96, 64), 'WoodPlanks', name=name + 'Porch')
    for k, (dz, h) in enumerate(((7.6, 0.55), (8.5, 0.3))):
        add('Block', (5.0, h, 0.9), (door_x, h / 2, F + dz), (150, 146, 140), 'Concrete', name=name + 'Step')
    for x in [cx - PW / 2 + 0.5 + k * (PW - 1) / 4 for k in range(5)]:
        add('Block', (0.8, 8.8, 0.8), (x, 5.2, F + 6.6), porch, name=name + 'Column')
        add('Block', (1.1, 0.5, 1.1), (x, 1.05, F + 6.6), porch, name=name + 'ColumnBase')
    for k in range(int(PW / 0.9)):
        x = cx - PW / 2 + 0.45 + k * 0.9
        if abs(x - door_x) < 2.6:
            continue
        add('Block', (0.16, 2.2, 0.16), (x, 1.9, F + 6.6), porch, name=name + 'Baluster')
    for (x0, x1) in ((cx - PW / 2, door_x - 2.6), (door_x + 2.6, cx + PW / 2)):
        add('Block', (x1 - x0, 0.3, 0.4), ((x0 + x1) / 2, 3.1, F + 6.6), porch, name=name + 'Rail')
    add('Block', (PW + 0.8, 0.5, 8.0), (cx, 9.9, F + 3.6), roof, 'RoofShingles', rot=(-6, 0, 0), name=name + 'PorchRoof')
    add('Block', (PW + 0.8, 0.6, 0.4), (cx, 9.5, F + 7.5), trim, name=name + 'PorchFascia')
    add('Ball', (0.7, 0.45, 0.7), (door_x, 9.2, F + 2.0), (255, 226, 160), 'Neon', name=name + 'PorchLight')
    add('Block', (3.6, 0.4, 5.0), (door_x, 0.01, F + 11.4), (170, 166, 160), 'Concrete', name=name + 'Walkway')
    return zc


# Ren's house: sky-blue siding, white trim, slate roof, green shutters, red/yellow flower boxes, warm attic window
house(-12.0, REN_DOOR, (104, 148, 190), WHITE, (44, 52, 72), shutter=(40, 90, 64), flowers=[(230, 50, 60), (250, 200, 50)],
      attic=(255, 200, 120), lit=(4,), name='RenHouse')
add('Block', (3.4, 0.3, 1.3), (-6.0, 3.3, F + 3.0), (120, 84, 54), 'Wood', name='PorchSwing')        # porch swing on chains
add('Block', (3.4, 1.6, 0.25), (-6.0, 4.1, F + 2.4), (120, 84, 54), 'Wood', name='PorchSwingBack')
for s_ in (-1, 1):
    add('Block', (0.08, 6.0, 0.08), (-6.0 + s_ * 1.6, 6.4, F + 3.0), (60, 60, 66), 'Metal', name='SwingChain')
for x in (REN_DOOR - 3.4, REN_DOOR + 3.4):
    add('Cylinder', (1.1, 1.2, 1.2), (x, 1.35, F + 1.4), (200, 110, 70), 'Concrete', rot=(0, 0, 90), name='Planter')
    add('Ball', (1.6, 1.6, 1.6), (x, 2.5, F + 1.4), (70, 150, 70), 'Grass', name='PlanterBush')
add('Block', (1.6, 0.9, 0.2), (-4.0, 8.2, F + 0.2), (214, 178, 84), 'Metal', name='HouseNumber12', text={'text': '12', 'color': [30, 20, 10], 'bg': [214, 178, 84], 'face': 'Back'})

# the six kids' house: sunny yellow, red roof, blue shutters and a blue map door, bikes and toys, a tire swing
house(34.0, 30.64, (250, 206, 90), WHITE, (170, 60, 50), shutter=(60, 140, 230), door=(50, 110, 190), flowers=[(230, 60, 160), (255, 255, 255)],
      lit=(0, 2, 3, 4), chimney=-1, name='KidsHouse')
for k, c in enumerate([(230, 60, 60), (60, 140, 230), (250, 200, 50), (90, 190, 90), (200, 90, 220), (250, 140, 60)]):
    x, z = 38 + k * 1.7, -17.0 + (k % 2) * 1.2
    for dx in (-0.55, 0.55):
        add('Cylinder', (0.16, 1.0, 1.0), (x + dx, 0.5, z), (30, 30, 30), rot=(0, 90, 0), name='BikeWheel')
    add('Block', (1.2, 0.14, 0.14), (x, 0.85, z), c, 'Metal', rot=(0, 0, 10), name='BikeFrame')
add('Ball', (1.0, 1.0, 1.0), (24, 0.5, -16.5), (240, 70, 70), name='KidsBall')
add('Block', (1.6, 0.9, 0.2), (37.0, 8.2, F + 0.2), (214, 178, 84), 'Metal', name='HouseNumber14', text={'text': '14', 'color': [30, 20, 10], 'bg': [214, 178, 84], 'face': 'Back'})
add('Block', (0.3, 6.0, 0.3), (46.6, 9.0, -22.0), (60, 50, 40), name='SwingRope')
add('Cylinder', (0.9, 2.0, 2.0), (46.6, 5.6, -22.0), (24, 24, 26), rot=(0, 0, 90), name='TireSwing')
add('Block', (6.0, 0.08, 0.08), (34, 9.6, F + 7.3), (240, 60, 60), name='Bunting')

# Mrs. Pell's house: old lilac-grey, crooked shutters, dark roof, a turret with a stepped spire, a candle in the window,
# overgrown bushes, dead plants, a rocking chair on the porch
house(126.0, PELL_DOOR, (128, 118, 140), (200, 196, 206), (56, 48, 62), shutter=(70, 40, 70), tilt=5, porch=(200, 196, 206),
      lit=(), chimney=-1, name='PellHouse')
TX, TZ = 138.0, F - 2.5
add('Cylinder', (24.0, 8.0, 8.0), (TX, 12.8, TZ), (118, 108, 130), 'WoodPlanks', rot=(0, 0, 90), name='Turret')
for k, (h, d) in enumerate(((1.2, 9.0), (1.4, 7.4), (1.6, 5.8), (1.8, 4.2), (2.0, 2.6), (2.2, 1.2))):
    add('Cylinder', (h, d, d), (TX, 24.8 + sum(x[0] for x in ((1.2, 9.0), (1.4, 7.4), (1.6, 5.8), (1.8, 4.2), (2.0, 2.6), (2.2, 1.2))[:k]) + h / 2, TZ),
        (56, 48, 62), 'RoofShingles', rot=(0, 0, 90), name='TurretSpire')
add('Block', (0.2, 2.6, 0.2), (TX, 36.0, TZ), (40, 40, 44), 'Metal', name='TurretFinial')
for y in (6.0, 15.0):
    add('Block', (2.2, 3.6, 0.3), (TX, y, TZ + 4.0), (255, 190, 100) if y > 10 else (56, 72, 96), 'Neon' if y > 10 else 'Glass', name='TurretWindow')
    add('Block', (2.8, 4.2, 0.2), (TX, y, TZ + 3.9), (200, 196, 206), name='TurretWindowTrim')
add('Ball', (0.5, 0.6, 0.5), (PELL_DOOR + 3.0, 6.5, F + 0.4), (255, 200, 140), 'Neon', name='PellLamp')
RC = (110, 74, 48)
rx, rz = PELL_DOOR + 5.2, F + 3.2                                                        # rocking chair on the porch
add('Block', (1.8, 0.2, 1.8), (rx, 2.3, rz), RC, 'Wood', name='Rocker')
add('Block', (1.8, 2.4, 0.2), (rx, 3.6, rz - 0.9), RC, 'Wood', rot=(-8, 0, 0), name='Rocker')
for s_ in (-1, 1):
    add('Block', (0.16, 0.3, 2.6), (rx + s_ * 0.8, 1.0, rz), RC, 'Wood', name='RockerRail')
    add('Block', (0.16, 1.4, 0.16), (rx + s_ * 0.8, 1.6, rz + 0.7), RC, 'Wood', name='RockerLeg')
    add('Block', (0.16, 1.4, 0.16), (rx + s_ * 0.8, 1.6, rz - 0.7), RC, 'Wood', name='RockerLeg')
for k in range(10):                                                                      # overgrown bushes in front of the porch
    x = 113 + k * 2.9 + R.uniform(-0.6, 0.6)
    if abs(x - PELL_DOOR) < 3.4:
        continue
    s2 = R.uniform(2.6, 3.8)
    add('Ball', (s2, s2 * 0.9, s2), (x, s2 * 0.4, F + 8.6 + R.uniform(-0.4, 0.6)), (48 + R.randint(-8, 8), 70 + R.randint(-8, 8), 40), 'Grass', name='PellBush')
for x in (PELL_DOOR - 3.4, PELL_DOOR + 3.0):                                             # dead plants in clay pots on the porch
    add('Cylinder', (1.0, 1.0, 1.0), (x, 1.3, F + 1.6), (170, 90, 60), 'Concrete', rot=(0, 0, 90), name='Pot')
    for a_ in (-30, 0, 35):
        add('Block', (0.08, 1.0, 0.08), (x + math.sin(math.radians(a_)) * 0.3, 2.2, F + 1.6), (110, 90, 60), rot=(0, 0, a_), name='DeadStem')
add('Block', (0.25, 0.6, 0.25), (118.0, 3.45, F + 0.45), (250, 246, 230), name='WindowCandle')
add('Ball', (0.16, 0.26, 0.16), (118.0, 3.9, F + 0.5), (255, 190, 80), 'Neon', name='WindowFlame')
for k in range(4):                                                                       # cobwebs in the porch corners
    add('Block', (1.6, 0.04, 0.04), (113.2 + (k % 2) * 25.6 - (k % 2) * 0, 9.0 - (k // 2) * 0.3, F + 6.0), (230, 230, 236), rot=(0, 0, 45 if k % 2 else -45), transp=0.4, name='Cobweb')


# ---------------------------------------------------------------- interior helpers
def room(X, W, D, Hh, wall, floor, ceil=(60, 46, 40), name='Set', wains=None, fmat='WoodPlanks'):
    add('Block', (W + 1, 0.4, D + 1), (X, 0.0, 0), floor, fmat, name=name + 'Floor')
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


def chair(x, z, yaw=0, col=(120, 80, 50), name='Chair'):
    """seat top y 1.8; yaw 0 = the sitter faces -Z"""
    f = (-math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)))
    add('Block', (2.2, 0.3, 2.2), (x, 1.65, z), col, 'Wood', name=name)
    add('Block', (2.2, 2.6, 0.3), (x - f[0] * 1.0, 3.1, z - f[1] * 1.0), col, 'Wood', rot=(0, yaw, 0), name=name + 'Back')
    for sx in (-1, 1):
        for sz in (-1, 1):
            add('Block', (0.22, 1.5, 0.22), (x + sx * 0.9, 0.95, z + sz * 0.9), [max(0, c - 30) for c in col], 'Wood', name=name + 'Leg')


def frame_pic(x, y, z, w, h, figures, bg=(200, 220, 240), face=1, name='Photo'):
    """a framed picture on a wall (face=1: faces +Z, -1: faces -Z); figures = [(dx, color_top, color_bottom, head)] tiny people"""
    add('Block', (w + 0.3, h + 0.3, 0.12), (x, y, z), (70, 46, 30), 'Wood', name=name + 'Frame')
    add('Block', (w, h, 0.04), (x, y, z + face * 0.07), bg, name=name)
    for k, (dx, top, bot, head) in enumerate(figures):
        s = h / 4.2
        zo = 0.1 + (k % 2) * 0.04            # neighbours overlap at the shoulders: put every other figure a step forward
        add('Block', (s * 0.9, s, 0.03), (x + dx, y - h / 2 + s * 0.65, z + face * zo), bot, name=name + 'Fig')        # (no Z-fighting)
        add('Block', (s * 1.6, s * 1.1, 0.03), (x + dx, y - h / 2 + s * 1.65, z + face * (zo + 0.012)), top, name=name + 'Fig')
        add('Block', (s * 0.9, s * 0.9, 0.03), (x + dx, y - h / 2 + s * 2.7, z + face * (zo + 0.024)), head, name=name + 'Fig')


def window_light(x, y, z, w, h, axis='z', name='Window', moon=True, out=4.0, li=12):
    """a night window on a wall (the set walls are solid, so the view is built ON the wall): dark sky with stars and the moon,
    glass, a white frame with a cross bar, a sill, and a soft moonlight in the room. (x, y, z) = the wall's centre line;
    axis 'z' = back wall (room toward -Z), 'x' = side wall (out < 0: the outside is -X, the room is +X)."""
    if axis == 'z':
        inn = -1
        P = lambda dx, dy, d: (x + dx, y + dy, z - 0.3 + inn * d)
        S = lambda sx, sy, t: (sx, sy, t)
    else:
        inn = 1 if out < 0 else -1
        P = lambda dx, dy, d: (x - 0.3 * (-inn) + inn * d, y + dy, z + dx)
        S = lambda sx, sy, t: (t, sy, sx)
    add('Block', S(w, h, 0.05), P(0, 0, 0.03), NAVY, name=name + 'Sky')
    for k in range(7):
        add('Block', S(0.12, 0.12, 0.03), P(R.uniform(-w / 2 + 0.3, w / 2 - 0.3), R.uniform(-h / 2 + 0.3, h / 2 - 0.3), 0.06), (230, 236, 255), 'Neon', name=name + 'Star')
    if moon:
        add('Ball', S(1.6, 1.6, 0.06), P(w * 0.22, h * 0.18, 0.07), (236, 240, 255), 'Neon', name=name + 'Moon')
    add('Block', S(w, h, 0.04), P(0, 0, 0.12), (170, 200, 240), 'Glass', name=name + 'Glass', transp=0.82)
    for (dx, dy, sw, sh) in ((0, h / 2 + 0.15, w + 0.6, 0.3), (0, -h / 2 - 0.15, w + 0.6, 0.3), (-w / 2 - 0.15, 0, 0.3, h), (w / 2 + 0.15, 0, 0.3, h),
                             (0, 0, 0.16, h), (0, 0, w, 0.16)):
        add('Block', S(sw, sh, 0.22), P(dx, dy, 0.13), WHITE, name=name + 'Frame')
    add('Block', S(w + 1.0, 0.3, 0.7), P(0, -h / 2 - 0.4, 0.35), WHITE, name=name + 'Sill')
    add('Block', (0.2, 0.2, 0.2), P(0, 0, 3.0), (200, 210, 255), name=name + 'MoonLight', transp=1, light={'color': [150, 170, 255], 'i': li, 'r': 20})


def lamp(x, y, z, col=(255, 220, 160), i=14, r=16, shade=(236, 220, 190), name='Lamp'):
    """a table/floor lamp head at (x, y, z) with a warm light"""
    add('Cylinder', (0.9, 1.2, 1.2), (x, y, z), shade, 'Fabric', rot=(0, 0, 90), name=name + 'Shade')
    add('Ball', (0.4, 0.4, 0.4), (x, y - 0.3, z), (255, 240, 200), 'Neon', name=name + 'Bulb', light={'color': list(col), 'i': i, 'r': r})


def rug(x, z, w, d, c, c2, name='Rug'):
    add('Block', (w, 0.04, d), (x, 0.22, z), c, 'Fabric', name=name)
    add('Block', (w - 0.8, 0.045, d - 0.8), (x, 0.225, z), c2, 'Fabric', name=name)


# ---------------------------------------------------------------- REN's HOUSE (X0): hall, stairs, living, kitchen
X0, W0, D0, H0 = 420.0, 40.0, 28.0, 19.0
WALL0, FLOOR0 = (226, 214, 190), (150, 104, 66)
room(X0, W0, D0, H0, WALL0, FLOOR0, ceil=(236, 232, 224), name='House', wains=(170, 128, 90))
FZ0 = -14.0
front_wall(X0, W0, H0, WALL0, [(-13.9, -10.1, 0.2, 7.8), (0.0, 7.0, 3.6, 8.4)], name='House', z=FZ0)
doorway(X0 - 12.0, FZ0 - 0.3, w=3.8, h=7.6, y0=0.2, recess=False)
for (x0, x1) in ((-20.0, -14.3), (-9.7, 20.0)):          # front wainscot, with the doorway left open
    add('Block', (x1 - x0, 3.2, 0.2), (X0 + (x0 + x1) / 2, 1.8, FZ0 + 0.05), (170, 128, 90), 'WoodPlanks', name='HouseWainscotF')
# front window (looks out onto the dark porch)
add('Block', (7.6, 0.4, 0.8), (X0 + 3.5, 3.4, FZ0 + 0.2), WHITE, name='HouseSill')
add('Block', (7.0, 4.8, 0.3), (X0 + 3.5, 6.0, FZ0 - 0.3), (90, 110, 150), 'Glass', name='HouseFrontGlass', transp=0.55)
add('Block', (0.2, 4.8, 0.4), (X0 + 3.5, 6.0, FZ0 - 0.3), WHITE, name='HouseFrontBar')
# porch + night outside the front door; the outside of the front wall matches Ren's house on the street
SIDING = (104, 148, 190)                 # same blue clapboard as Ren's house on the street
for (x0, x1, y0, y1) in ((-20.0, -13.9, 0.2, 19.2), (-10.1, 0.0, 0.2, 19.2), (7.0, 20.0, 0.2, 19.2), (-13.9, -10.1, 7.8, 19.2),
                         (0.0, 7.0, 0.2, 3.6), (0.0, 7.0, 8.4, 19.2)):
    add('Block', (x1 - x0, y1 - y0, 0.2), (X0 + (x0 + x1) / 2, (y0 + y1) / 2, FZ0 - 0.7), SIDING, 'WoodPlanks', name='HouseFacade')
    yy = y0 + 0.9
    while yy < y1:
        add('Block', (x1 - x0, 0.09, 0.05), (X0 + (x0 + x1) / 2, yy, FZ0 - 0.83), (82, 126, 168), name='FacadeClap')
        yy += 0.9
for s_ in (-1, 1):
    add('Block', (0.5, 8.2, 0.5), (X0 - 12.0 + s_ * 2.3, 4.3, FZ0 - 0.9), WHITE, name='FacadeDoorJamb')
add('Block', (7.6, 0.5, 0.8), (X0 + 3.5, 3.4, FZ0 - 0.9), WHITE, name='FacadeSill')
add('Block', (16, 0.4, 8), (X0 - 10, 0.0, FZ0 - 4.0), (120, 116, 110), 'Concrete', name='Porch')
for x in (X0 - 17.5, X0 - 4.5):
    add('Block', (0.6, 9.0, 0.6), (x, 4.7, FZ0 - 7.4), WHITE, name='PorchPost')
add('Block', (16, 0.5, 7.5), (X0 - 10, 9.4, FZ0 - 4.55), (90, 86, 84), name='PorchRoof')   # stops at the facade (no poking into the hall)
add('Block', (12, 1.2, 0.3), (X0 - 11, 1.0, FZ0 - 7.6), WHITE, name='PorchRail')
add('Block', (0.5, 0.9, 0.4), (X0 - 15.0, 6.2, FZ0 - 0.7), (40, 40, 44), 'Metal', name='PorchLampBox')
add('Ball', (0.5, 0.6, 0.5), (X0 - 15.0, 6.2, FZ0 - 1.0), (255, 226, 160), 'Neon', name='PorchLamp')   # no light: map lights shine through walls
add('Block', (120, 60, 1), (X0, 20, FZ0 - 40), NAVY, name='NightBackdrop')
add('Block', (120, 0.4, 40), (X0, -0.1, FZ0 - 20), (30, 44, 30), 'Grass', name='NightLawn')
for k in range(26):                                                                     # stars
    add('Ball', (0.25, 0.25, 0.1), (X0 + R.uniform(-55, 55), R.uniform(16, 46), FZ0 - 39.4), (230, 236, 255), 'Neon', name='Star')
for k in range(5):                                                                      # houses across the street, a lit window or two
    hx = X0 - 46 + k * 22
    add('Block', (16, 10, 4), (hx, 5.0, FZ0 - 34), (34, 30, 40), name='FarHouse')
    add('Wedge', (16, 5, 4), (hx, 12.5, FZ0 - 34), (24, 22, 30), rot=(0, 180, 0), name='FarRoof')
    if k in (1, 3):
        add('Block', (2.2, 2.2, 0.2), (hx + 3, 6.0, FZ0 - 31.9), (255, 200, 120), 'Neon', name='FarWindow')
add('Block', (0.5, 12, 0.5), (X0 + 6, 6.0, FZ0 - 22), (60, 60, 66), 'Metal', name='StreetLampPole')
add('Block', (3.0, 0.5, 0.5), (X0 + 4.8, 12.0, FZ0 - 22), (60, 60, 66), 'Metal', name='StreetLampArm')
add('Block', (1.4, 0.4, 0.9), (X0 + 3.5, 11.7, FZ0 - 22), (255, 236, 190), 'Neon', name='StreetLampHead')   # no light: it would shine through the front wall
# stairs up the right wall to a landing at the back; dark upstairs hall door above the landing
SX = X0 + 15.5
for k in range(12):
    top = 0.2 + (k + 1) * 0.75
    add('Block', (5.0, top, 1.2), (SX, top / 2, -6 + k * 1.2 + 0.6), (128, 86, 54), 'WoodPlanks', name='Stair')
    add('Block', (5.0, 0.12, 1.3), (SX, top + 0.06, -6 + k * 1.2 + 0.6), (100, 66, 40), 'Wood', name='StairTread')
    add('Block', (4.0, 0.06, 1.3), (SX, top + 0.13, -6 + k * 1.2 + 0.6), (150, 40, 44), 'Fabric', name='StairRunner')
    add('Block', (0.16, 3.0, 0.16), (SX - 2.4, top + 1.5, -6 + k * 1.2 + 0.6), WHITE, name='Baluster')
add('Block', (10.4, 9.2, 5.6), (X0 + 14.8, 4.6, 11.2), (200, 186, 160), name='LandingBlock')
add('Block', (10.4, 0.14, 5.6), (X0 + 14.8, 9.27, 11.2), (100, 66, 40), 'Wood', name='LandingFloor')
L = math.hypot(14.4, 9.0)
add('Block', (0.3, 0.3, L), (SX - 2.4, 0.2 + 3.0 + 4.5 + 0.75, -6 + 7.2), (110, 70, 44), 'Wood', rot=(-32, 0, 0), name='Handrail')
add('Block', (0.5, 4.0, 0.5), (SX - 2.4, 2.2, -6.2), (110, 70, 44), 'Wood', name='NewelPost')
add('Block', (6.4, 0.3, 0.3), (X0 + 12.6, 12.4, 8.4), (110, 70, 44), 'Wood', name='LandingRail')
for k in range(7):
    add('Block', (0.16, 3.0, 0.16), (X0 + 9.8 + k * 0.9, 10.8, 8.4), WHITE, name='LandingBaluster')
add('Block', (4.6, 7.6, 0.2), (X0 + 15.5, 13.2, 13.65), DARK, name='UpstairsDoor')
for s in (-1, 1):
    add('Block', (0.4, 7.8, 0.4), (X0 + 15.5 + s * 2.5, 13.2, 13.6), WHITE, name='UpstairsJamb')
add('Block', (5.8, 0.5, 0.4), (X0 + 15.5, 17.2, 13.6), WHITE, name='UpstairsLintel')
add('Block', (0.4, 0.3, 0.3), (X0 + 13.2, 15.2, 13.5), (255, 230, 170), 'Neon', name='LandingNightLight', light={'color': [255, 200, 140], 'i': 6, 'r': 9})
# hall: family photo (Mom, Dad, me), coat rack, shoe rack (three pairs), little hall table with a lamp
frame_pic(X0 - 1.9, 9.4, FZ0 + 0.12, 3.0, 2.2, [(-0.85, (190, 164, 226), (150, 128, 210), (236, 196, 166)),
                                                 (0.0, (245, 205, 48), (164, 189, 71), (245, 205, 48)),
                                                 (0.85, (178, 34, 40), (128, 128, 136), (214, 168, 130))], name='FamilyPhoto')
add('Block', (0.3, 7.0, 0.3), (X0 - 17.6, 3.7, FZ0 + 1.2), (90, 60, 40), 'Wood', name='CoatRack')
for k, c in enumerate([(178, 34, 40), (190, 164, 226), (60, 120, 210)]):
    add('Block', (1.0, 2.6, 0.6), (X0 - 17.6 + (k - 1) * 0.7, 5.6, FZ0 + 1.6), c, 'Fabric', name='HangingCoat')
add('Block', (3.6, 0.8, 1.2), (X0 - 6.5, 0.6, FZ0 + 0.9), (120, 84, 54), 'Wood', name='ShoeRack')
for k, c in enumerate([(250, 250, 252), (110, 72, 44), (60, 160, 90)]):
    for s in (-0.25, 0.25):
        add('Block', (0.4, 0.3, 0.9), (X0 - 7.6 + k * 1.1 + s, 1.15, FZ0 + 0.9), c, name='Shoe')
add('Block', (3.0, 0.3, 1.4), (X0 - 1.5, 3.0, FZ0 + 1.0), (120, 84, 54), 'Wood', name='HallTable')
for s in (-1, 1):
    add('Block', (0.2, 2.8, 0.2), (X0 - 1.5 + s * 1.3, 1.5, FZ0 + 1.0), (100, 70, 44), 'Wood', name='HallTableLeg')
lamp(X0 - 1.2, 4.4, FZ0 + 1.0, i=5, r=12, name='HallLamp')
add('Block', (0.3, 1.4, 0.3), (X0 - 1.2, 3.8, FZ0 + 1.0), (60, 60, 66), 'Metal', name='HallLampStem')
# living room: rug, couch, coffee table, TV on the left wall, floor lamp
rug(X0 - 2, 2.0, 12, 8, (60, 90, 140), (90, 120, 170))
add('Block', (9.0, 1.8, 3.2), (X0 - 2, 1.1, 7.2), (90, 110, 80), 'Fabric', name='Couch')
add('Block', (9.0, 2.6, 0.9), (X0 - 2, 2.2, 8.4), (80, 100, 70), 'Fabric', name='CouchBack')
for s in (-1, 1):
    add('Block', (0.9, 2.4, 3.2), (X0 - 2 + s * 4.5, 1.4, 7.2), (80, 100, 70), 'Fabric', name='CouchArm')
add('Block', (4.0, 0.3, 2.0), (X0 - 2, 1.7, 2.6), (120, 84, 54), 'Wood', name='CoffeeTable')
add('Block', (3.8, 1.35, 1.8), (X0 - 2, 0.875, 2.6), (100, 70, 44), 'Wood', name='CoffeeTableBase')
add('Cylinder', (0.4, 1.4, 1.4), (X0 - 2.6, 2.05, 2.6), (90, 160, 210), rot=(0, 0, 90), name='FruitBowl')
for k, c in enumerate([(240, 60, 50), (250, 190, 40), (120, 190, 60), (240, 140, 40)]):
    add('Ball', (0.45, 0.45, 0.45), (X0 - 2.85 + (k % 2) * 0.5, 2.35 + (k // 2) * 0.22, 2.45 + (k % 2) * 0.3), c, name='Fruit')
add('Block', (0.4, 3.4, 6.0), (X0 - 19.6, 5.0, -2.0), (20, 20, 24), name='TV')
add('Block', (0.1, 3.0, 5.6), (X0 - 19.38, 5.0, -2.0), (30, 40, 60), 'Glass', name='TVScreen')
add('Block', (1.6, 2.4, 6.6), (X0 - 19.0, 1.4, -2.0), (120, 84, 54), 'Wood', name='TVStand')
add('Block', (0.3, 6.0, 0.3), (X0 + 4.5, 3.2, 8.4), (60, 60, 66), 'Metal', name='FloorLampStem')
lamp(X0 + 4.5, 6.6, 8.4, i=10, r=14, name='FloorLamp')
window_light(X0 - 20.3, 8.0, -8.6, 4.4, 4.4, axis='x', name='HouseSideWindow', out=-4.0, li=6)
# kitchen (back left): sage cabinets with handles, tiled backsplash, checkerboard floor, a window over the sink, range hood,
# countertop clutter, a spice shelf, the fridge spot (prop), a breakfast table with a checked cloth and three chairs
SAGE, SAGE_D, CT = (150, 186, 150), (120, 156, 120), (236, 232, 222)
for i in range(6):                                                                       # checkerboard floor
    for j in range(6):
        add('Block', (2.0, 0.02, 2.0), (X0 - 19.0 + i * 2.0, 0.21, 3.0 + j * 2.0), (240, 238, 230) if (i + j) % 2 else (60, 60, 70), name='KitchenTile')
add('Block', (14.0, 3.6, 2.6), (X0 - 13.0, 2.0, 12.7), SAGE, 'Wood', name='Counter')
add('Block', (3.0, 2.2, 0.08), (X0 - 9.0, 1.9, 11.38), (40, 40, 44), name='Oven')
add('Block', (2.4, 1.2, 0.05), (X0 - 9.0, 1.9, 11.33), (24, 20, 18), name='OvenWindow')
add('Block', (2.4, 0.14, 0.2), (X0 - 9.0, 3.1, 11.28), (190, 190, 196), 'Metal', name='OvenHandle')
for (x, w) in [(-20.0 + 2.375 * (k + 0.5), 2.2) for k in range(4)] + [(-6.75, 1.3)]:     # lower cabinet doors + handles
    add('Block', (w, 3.0, 0.06), (X0 + x, 2.0, 11.38), SAGE_D, 'Wood', name='CabinetDoor')
    add('Block', (0.14, 0.7, 0.14), (X0 + x + w / 2 - 0.35, 2.6, 11.28), (200, 200, 206), 'Metal', name='CabinetHandle')
add('Block', (14.2, 0.3, 2.8), (X0 - 13.0, 3.95, 12.7), (60, 60, 66), 'Slate', name='CounterTop')
for i in range(28):                                                                      # backsplash tiles
    for j in range(4):
        x = X0 - 19.75 + i * 0.5
        if X0 - 17.0 < x < X0 - 13.0 and j >= 2:
            continue
        add('Block', (0.46, 0.46, 0.04), (x, 4.4 + j * 0.5, 13.97), (250, 250, 250) if (i + j) % 2 else (140, 196, 220), name='Backsplash')
for (x0, x1) in ((-20.0, -17.0), (-13.0, -10.6), (-7.4, -6.0)):                         # upper cabinets around the window + hood
    add('Block', (x1 - x0, 3.2, 1.6), (X0 + (x0 + x1) / 2, 10.0, 13.2), SAGE, 'Wood', name='UpperCabinets')
    add('Block', (x1 - x0 - 0.3, 2.8, 0.06), (X0 + (x0 + x1) / 2, 10.0, 12.38), SAGE_D, 'Wood', name='UpperDoor')
    add('Block', (0.14, 0.6, 0.14), (X0 + (x0 + x1) / 2, 9.0, 12.3), (200, 200, 206), 'Metal', name='CabinetHandle')
add('Block', (3.4, 1.4, 1.8), (X0 - 9.0, 9.1, 13.1), (196, 198, 204), 'Metal', name='RangeHood')
add('Block', (1.4, 2.4, 1.0), (X0 - 9.0, 11.0, 13.5), (196, 198, 204), 'Metal', name='RangeHoodChimney')
window_light(X0 - 15.0, 7.0, 14.3, 3.6, 3.0, axis='z', name='KitchenWindow', moon=False, li=4)
for k in range(9):                                                                        # lowered blinds (works for breakfast and midnight)
    add('Block', (3.7, 0.26, 0.06), (X0 - 15.0, 8.35 - k * 0.33, 13.7), (236, 228, 206), name='KitchenBlind', rot=(18, 0, 0))
add('Block', (4.0, 0.3, 0.3), (X0 - 15.0, 8.65, 13.7), (220, 212, 190), name='KitchenBlindHead')
add('Block', (0.04, 1.4, 0.04), (X0 - 13.4, 7.6, 13.6), (200, 200, 200), name='BlindCord')
for s_ in (-1, 1):
    add('Block', (0.9, 3.0, 0.2), (X0 - 15.0 + s_ * 2.4, 6.85, 13.75), (220, 80, 80), 'Fabric', name='KitchenCurtain')
add('Cylinder', (0.6, 0.6, 0.6), (X0 - 16.2, 5.5, 13.6), (200, 110, 70), 'Concrete', rot=(0, 0, 90), name='SillPot')
add('Ball', (0.9, 0.9, 0.9), (X0 - 16.2, 6.1, 13.6), (70, 160, 70), 'Grass', name='SillPlant')
add('Block', (2.6, 0.3, 1.6), (X0 - 15.0, 4.0, 12.6), (180, 186, 196), 'Metal', name='Sink')
add('Block', (0.2, 0.9, 0.2), (X0 - 15.0, 4.55, 13.15), (190, 190, 196), 'Metal', name='Faucet')
add('Block', (0.2, 0.2, 0.7), (X0 - 15.0, 4.95, 12.75), (190, 190, 196), 'Metal', name='FaucetSpout')
add('Block', (3.0, 0.2, 2.2), (X0 - 9.0, 4.15, 12.6), (30, 30, 34), name='Stove')
for dx in (-0.7, 0.7):
    add('Cylinder', (0.06, 0.9, 0.9), (X0 - 9.0 + dx, 4.27, 12.6), (60, 60, 64), rot=(0, 0, 90), name='Burner')
add('Ball', (0.9, 0.8, 0.9), (X0 - 9.7, 4.7, 12.6), (200, 40, 40), name='Kettle')
add('Block', (0.12, 0.4, 0.12), (X0 - 9.2, 4.8, 12.6), (200, 40, 40), rot=(0, 0, -50), name='KettleSpout')
add('Cylinder', (0.8, 1.0, 1.0), (X0 - 8.3, 4.7, 12.6), (150, 150, 156), 'Metal', rot=(0, 0, 90), name='Pot')
# countertop clutter (left to right, nothing sharing space): cookie jar, microwave | sink | dish rack, knife block, toaster | stove | coffee
add('Cylinder', (0.9, 0.8, 0.8), (X0 - 19.4, 4.55, 12.1), (230, 200, 150), rot=(0, 0, 90), name='CookieJar')
add('Ball', (0.8, 0.4, 0.8), (X0 - 19.4, 5.05, 12.1), (200, 110, 70), name='CookieJarLid')
add('Block', (2.2, 1.3, 1.4), (X0 - 17.75, 4.75, 12.6), (40, 40, 44), name='Microwave')
add('Block', (1.3, 0.9, 0.06), (X0 - 18.05, 4.75, 11.87), (20, 30, 30), name='MicrowaveDoor')
add('Block', (0.36, 0.2, 0.06), (X0 - 16.95, 4.9, 11.86), (90, 255, 140), 'Neon', name='MicrowaveClock', text={'text': '12:00', 'color': [90, 255, 140], 'bg': [10, 20, 14]})
add('Block', (1.4, 0.7, 0.9), (X0 - 12.9, 4.45, 12.3), (200, 200, 206), 'Metal', name='DishRack')
for k in range(3):
    add('Cylinder', (0.08, 0.8, 0.8), (X0 - 13.3 + k * 0.35, 4.75, 12.3), (250, 250, 250), rot=(0, 90, 0), name='RackPlate')
add('Block', (0.5, 0.9, 0.7), (X0 - 11.6, 4.55, 13.4), (120, 84, 54), 'Wood', rot=(0, 0, -10), name='KnifeBlock')
for k in range(3):
    add('Block', (0.08, 0.4, 0.08), (X0 - 11.7 + k * 0.12, 5.1, 13.4), (30, 30, 34), name='KnifeHandle')
add('Block', (1.0, 0.8, 0.7), (X0 - 11.4, 4.5, 12.3), (190, 190, 196), 'Metal', name='Toaster')
add('Block', (0.8, 1.4, 0.8), (X0 - 6.8, 4.8, 13.2), (30, 30, 34), name='CoffeeMaker')
add('Cylinder', (0.5, 0.6, 0.6), (X0 - 6.8, 4.35, 12.5), (240, 240, 240), rot=(0, 0, 90), name='CoffeePot')
# spice shelf on the side wall, trash can at the end of the counter
add('Block', (1.0, 0.2, 4.0), (X0 - 19.5, 7.0, 6.0), (150, 104, 66), 'Wood', name='SpiceShelf')
for k in range(6):
    add('Cylinder', (0.7, 0.4, 0.4), (X0 - 19.5, 7.45, 4.4 + k * 0.6), [(200, 60, 40), (240, 200, 60), (120, 160, 60), (160, 100, 60), (240, 240, 230), (80, 60, 40)][k], rot=(0, 0, 90), name='SpiceJar')
add('Cylinder', (2.0, 1.2, 1.2), (X0 - 5.4, 1.2, 9.9), (180, 186, 192), 'Metal', rot=(0, 0, 90), name='TrashCan')
add('Cylinder', (0.12, 1.3, 1.3), (X0 - 5.4, 2.25, 9.9), (140, 146, 152), 'Metal', rot=(0, 0, 90), name='TrashLid')
# breakfast table: checked cloth, placemats, bowls, cereal, milk, juice; three chairs facing the table
add('Block', (6.0, 0.3, 3.4), (X0 - 13.5, 3.2, 5.0), (150, 104, 66), 'Wood', name='KitchenTable')
add('Block', (6.3, 0.06, 3.7), (X0 - 13.5, 3.38, 5.0), (250, 250, 250), 'Fabric', name='TableCloth')
for i in range(7):
    add('Block', (0.45, 0.07, 3.7), (X0 - 16.2 + i * 0.9, 3.39, 5.0), (220, 70, 70), 'Fabric', name='ClothCheck')
for sx in (-1, 1):
    for sz in (-1, 1):
        add('Block', (0.3, 3.0, 0.3), (X0 - 13.5 + sx * 2.6, 1.6, 5.0 + sz * 1.4), (120, 84, 54), 'Wood', name='KitchenTableLeg')
for (x, z) in ((X0 - 13.5, 6.1), (X0 - 15.8, 5.0), (X0 - 11.2, 5.0)):
    add('Block', (1.3, 0.04, 1.0), (x, 3.43, z), (90, 140, 200), 'Fabric', name='Placemat')
    add('Cylinder', (0.4, 0.8, 0.8), (x, 3.6, z), (250, 250, 250), rot=(0, 0, 90), name='Bowl')
    add('Cylinder', (0.1, 0.6, 0.6), (x, 3.78, z), (240, 200, 120), rot=(0, 0, 90), name='Cereal')
add('Block', (0.9, 1.5, 0.4), (X0 - 15.9, 4.2, 3.8), (240, 180, 40), name='CerealBox', text={'text': 'CRUNCH', 'color': [200, 30, 30], 'bg': [240, 180, 40], 'face': 'Back'})
add('Block', (0.9, 1.5, 0.4), (X0 - 15.9, 4.2, 3.8), (240, 180, 40), name='CerealBoxFront', text={'text': 'CRUNCH', 'color': [200, 30, 30], 'bg': [240, 180, 40]})
add('Block', (0.5, 1.0, 0.5), (X0 - 11.0, 3.95, 3.75), (250, 250, 250), name='MilkCarton')
add('Block', (0.5, 0.3, 0.5), (X0 - 11.0, 4.55, 3.75), (60, 120, 210), rot=(0, 0, 0), name='MilkCartonTop')
add('Cylinder', (0.9, 0.5, 0.5), (X0 - 10.9, 3.85, 4.6), (250, 160, 40), 'Glass', rot=(0, 0, 90), transp=0.15, name='Juice')
chair(X0 - 13.5, 8.1, yaw=0, name='KitchenChair')        # Ren, faces -Z
chair(X0 - 17.8, 5.0, yaw=-90, name='KitchenChair')      # Mom, faces +X (the table)
chair(X0 - 9.2, 5.0, yaw=90, name='KitchenChair')        # Dad, faces -X (the table)
add('Block', (0.1, 1.6, 0.1), (X0 - 13.5, 13.4, 5), (40, 40, 44), 'Metal', name='KitchenPendantCord')
add('Ball', (1.6, 0.9, 1.6), (X0 - 13.5, 12.6, 5), (250, 236, 200), name='KitchenPendant')
add('Ball', (0.6, 0.4, 0.6), (X0 - 13.5, 12.2, 5), (255, 240, 200), 'Neon', name='KitchenBulb', light={'color': [255, 226, 180], 'i': 14, 'r': 18})

# ---------------------------------------------------------------- REN's ROOM (X1)
X1, W1, D1, H1 = 560.0, 24.0, 20.0, 12.0
WALL1 = (140, 176, 220)
room(X1, W1, D1, H1, WALL1, (176, 124, 80), ceil=(240, 240, 236), name='Room')
front_wall(X1, W1, H1, WALL1, [(-9.4, -5.0, 0.2, 9.6)], name='Room', z=-10.0)
doorway(X1 - 7.2, -10.3, w=4.4, h=9.4, y0=0.2, recess=False)
add('Block', (4.4, 9.4, 0.2), (X1 - 7.2, 4.9, -13.0), DARK, name='RoomHallDark')            # the dark landing outside
# two-tone walls: darker blue below a white + yellow border stripe (back, left, right, front)
LOW1 = (84, 122, 186)
for (sz, pos) in (((W1, 4.0, 0.1), (X1, 2.2, 9.94)), ((0.1, 4.0, D1), (X1 - 11.94, 2.2, 0)), ((0.1, 4.0, D1), (X1 + 11.94, 2.2, 0))):
    add('Block', sz, pos, LOW1, name='RoomLowerWall')
    add('Block', (sz[0], 0.3, sz[2]), (pos[0], 4.35, pos[2]), (250, 250, 250), name='RoomBorder')
    add('Block', (sz[0] + (0.02 if sz[0] < 1 else 0), 0.14, sz[2] + (0.02 if sz[2] < 1 else 0)), (pos[0], 4.58, pos[2]), (250, 200, 50), name='RoomBorderStripe')
for (x0, x1) in ((-12.0, -9.4), (-5.0, 12.0)):
    add('Block', (x1 - x0, 4.0, 0.1), (X1 + (x0 + x1) / 2, 2.2, -9.94), LOW1, name='RoomLowerWall')
    add('Block', (x1 - x0, 0.3, 0.1), (X1 + (x0 + x1) / 2, 4.35, -9.92), (250, 250, 250), name='RoomBorder')
# round rug with rings
for k, (d, c) in enumerate(((8.4, (240, 120, 60)), (6.6, (250, 210, 80)), (4.6, (90, 170, 230)), (2.4, (250, 250, 250)))):
    add('Cylinder', (0.04, d, d), (X1 - 1.0, 0.22 + k * 0.01, 1.0), c, 'Fabric', rot=(0, 0, 90), name='RoomRug')
# bed: frame, mattress, patchwork quilt, two pillows, headboard with posts, a noob plush
add('Block', (5.0, 1.4, 8.4), (X1 + 8.5, 0.9, 5.4), (90, 60, 40), 'Wood', name='Bed')
add('Block', (4.7, 0.9, 8.0), (X1 + 8.5, 2.05, 5.4), (250, 250, 250), 'Fabric', name='Mattress')
QUILT = [(60, 110, 200), (240, 200, 60), (220, 70, 70), (90, 170, 90)]
for i in range(4):
    for j in range(5):
        add('Block', (1.23, 0.5, 1.13), (X1 + 6.65 + i * 1.23, 2.6, 1.75 + j * 1.13), QUILT[(i + j) % 4], 'Fabric', name='Quilt')
add('Block', (5.02, 0.3, 5.7), (X1 + 8.5, 2.5, 4.2), (60, 110, 200), 'Fabric', name='QuiltEdge')
for dx in (-1.1, 1.1):
    add('Block', (2.0, 0.6, 1.5), (X1 + 8.5 + dx, 2.8, 8.5), (255, 255, 255), 'Fabric', name='Pillow')
add('Block', (5.0, 4.0, 0.5), (X1 + 8.5, 2.2, 9.8), (90, 60, 40), 'Wood', name='Headboard')
for dx in (-2.5, 2.5):
    add('Block', (0.6, 5.0, 0.6), (X1 + 8.5 + dx, 2.7, 9.7), (110, 74, 48), 'Wood', name='BedPost')
    add('Ball', (0.8, 0.8, 0.8), (X1 + 8.5 + dx, 5.4, 9.7), (110, 74, 48), 'Wood', name='BedPostKnob')
px, pz = X1 + 9.6, 7.4                                                                       # noob plush leaning on the pillow
add('Block', (0.5, 0.5, 0.25), (px, 3.6, pz), (60, 110, 200), 'Fabric', name='Plush')
add('Block', (0.5, 0.5, 0.25), (px, 3.1, pz), (164, 189, 71), 'Fabric', name='Plush')
add('Block', (0.4, 0.4, 0.4), (px, 4.1, pz), (245, 205, 48), 'Fabric', name='Plush')
for s_ in (-1, 1):
    add('Block', (0.2, 0.5, 0.25), (px + s_ * 0.35, 3.6, pz), (245, 205, 48), 'Fabric', name='Plush')
add('Block', (2.0, 2.5, 2.0), (X1 + 4.4, 1.45, 8.2), (150, 104, 66), 'Wood', name='Nightstand')
add('Block', (0.8, 0.12, 0.12), (X1 + 4.4, 1.5, 7.18), (60, 40, 24), name='NightstandKnob')
add('Block', (0.3, 0.4, 0.2), (X1 + 3.2, 0.7, 9.84), (120, 220, 255), 'Neon', name='NightLight')
# window with curtains and a valance
window_light(X1 + 1.0, 7.0, 10.3, 6.0, 4.4, axis='z', name='RoomWindow')
for s_ in (-1, 1):
    add('Block', (1.4, 6.4, 0.25), (X1 + 1.0 + s_ * 3.9, 6.4, 9.75), (70, 90, 170), 'Fabric', name='Curtain')
add('Block', (8.8, 1.0, 0.4), (X1 + 1.0, 9.9, 9.7), (70, 90, 170), 'Fabric', name='Valance')
# shelves on the back wall with trophies, books, a noob figure and a toy car
for y in (6.2, 8.4):
    add('Block', (6.4, 0.25, 1.2), (X1 - 7.0, y, 9.4), (150, 104, 66), 'Wood', name='Shelf')
    for s_ in (-1, 1):
        add('Block', (0.2, 0.6, 0.96), (X1 - 7.0 + s_ * 2.8, y - 0.4, 9.48), (110, 74, 48), 'Wood', name='ShelfBracket')   # not flush with the shelf's back
for k, x in enumerate((-9.4, -8.6)):                                                         # trophies
    add('Block', (0.6, 0.3, 0.6), (X1 + x, 6.48, 9.4), (60, 40, 30), name='TrophyBase')
    add('Cylinder', (0.8, 0.22, 0.22), (X1 + x, 7.0, 9.4), (230, 180, 40), 'Metal', rot=(0, 0, 90), name='TrophyStem')
    add('Ball', (0.6, 0.6, 0.6), (X1 + x, 7.55, 9.4), (240, 190, 50), 'Metal', name='TrophyCup')
for k in range(7):                                                                            # books
    c = [(220, 60, 60), (60, 120, 220), (250, 200, 50), (90, 170, 90), (180, 90, 200), (250, 140, 60), (60, 60, 70)][k]
    add('Block', (0.32, 1.1 + (k % 3) * 0.15, 0.9), (X1 - 7.6 + k * 0.36, 6.9 + (k % 3) * 0.07, 9.4), c, name='Book')
fx = X1 - 4.9                                                                                 # tiny noob figure
add('Block', (0.4, 0.45, 0.2), (fx, 8.95, 9.4), (60, 110, 200), name='Figure')
add('Block', (0.4, 0.4, 0.2), (fx, 8.75 - 0.15, 9.4), (164, 189, 71), name='Figure')
add('Block', (0.3, 0.3, 0.3), (fx, 9.35, 9.4), (245, 205, 48), name='Figure')
add('Block', (1.2, 0.4, 0.6), (X1 - 7.6, 8.75, 9.3), (220, 40, 40), name='ToyCar')
for dx in (-0.4, 0.4):
    add('Cylinder', (0.62, 0.3, 0.3), (X1 - 7.6 + dx, 8.6, 9.3), (24, 24, 26), rot=(0, 90, 0), name='ToyCarWheel')
add('Block', (1.0, 0.6, 0.8), (X1 - 9.0, 8.85, 9.4), (60, 200, 220), name='ToyRobot')
add('Ball', (0.2, 0.2, 0.1), (X1 - 9.2, 9.0, 8.98), (255, 60, 60), 'Neon', name='ToyRobotEye')
add('Ball', (0.2, 0.2, 0.1), (X1 - 8.8, 9.0, 8.98), (255, 60, 60), 'Neon', name='ToyRobotEye')
# posters: OBBY CHAMP over the bed (right wall), a dino on the left wall, a space poster by the door
add('Block', (0.1, 3.4, 2.8), (X1 + 11.92, 7.6, 5.4), (230, 80, 60), name='Poster', text={'text': 'OBBY\nCHAMP', 'color': [255, 255, 255], 'bg': [230, 80, 60]}, rot=(0, 90, 0))
add('Block', (0.1, 3.0, 2.6), (X1 - 11.92, 7.0, 7.6), (90, 170, 90), name='Poster', text={'text': 'DINO\nRAWR', 'color': [255, 250, 220], 'bg': [70, 140, 70]}, rot=(0, -90, 0))
add('Block', (2.6, 3.0, 0.1), (X1 - 2.2, 7.4, -9.92), (20, 24, 60), name='Poster', text={'text': 'SPACE', 'color': [250, 210, 80], 'bg': [20, 24, 60]}, rot=(0, 180, 0))
add('Block', (2.4, 2.8, 0.1), (X1 + 11.94, 7.0, -3.0), (250, 250, 250), name='Calendar', rot=(0, 90, 0),
    text={'text': 'TUE\n13', 'color': [200, 30, 30], 'bg': [250, 250, 250]})
# gaming desk: monitor glowing with a game, keyboard, mouse, a gaming chair, desk lamp
add('Block', (5.4, 0.3, 2.6), (X1 + 8.0, 3.0, -7.6), (40, 40, 46), name='RoomDesk')
for sx in (-1, 1):
    add('Block', (0.3, 2.8, 2.4), (X1 + 8.0 + sx * 2.5, 1.5, -7.6), (40, 40, 46), name='RoomDeskSide')
add('Block', (3.2, 2.0, 0.2), (X1 + 8.0, 4.6, -8.5), (20, 20, 24), name='Monitor')
add('Block', (2.9, 1.7, 0.05), (X1 + 8.0, 4.6, -8.38), (60, 180, 90), 'Neon', name='MonitorScreen',
    text={'text': 'OBBY\nLVL 99', 'color': [255, 255, 255], 'bg': [60, 160, 90], 'face': 'Back'})
add('Block', (0.3, 0.8, 0.3), (X1 + 8.0, 3.5, -8.6), (20, 20, 24), name='MonitorStand')
add('Block', (2.4, 0.12, 0.8), (X1 + 8.0, 3.21, -7.0), (30, 30, 34), name='Keyboard')
add('Block', (0.4, 0.14, 0.6), (X1 + 9.7, 3.22, -7.0), (30, 30, 34), name='Mouse')
add('Block', (2.2, 0.4, 2.2), (X1 + 8.0, 1.8, -4.6), (200, 30, 40), 'Fabric', name='GamingChair')
add('Block', (2.2, 3.4, 0.5), (X1 + 8.0, 3.7, -3.5), (24, 24, 28), 'Fabric', name='GamingChairBack')
add('Block', (1.0, 2.4, 0.52), (X1 + 8.0, 3.9, -3.49), (200, 30, 40), 'Fabric', name='GamingChairStripe')
add('Block', (0.4, 1.4, 0.4), (X1 + 8.0, 0.9, -4.6), (60, 60, 66), 'Metal', name='GamingChairPost')
lamp(X1 + 10.0, 4.3, -8.0, i=6, r=10, name='DeskLamp')
add('Block', (0.2, 1.1, 0.2), (X1 + 10.0, 3.7, -8.0), (60, 60, 66), 'Metal', name='DeskLampStem')
# bean bag, toy chest at the foot of the bed, mini basketball hoop, backpack on a hook, laundry pile
add('Ball', (3.2, 2.2, 3.2), (X1 - 1.5, 1.2, -6.4), (250, 140, 40), 'Fabric', name='BeanBag')
add('Block', (3.0, 1.8, 1.7), (X1 + 8.5, 1.1, -0.2), (60, 120, 200), 'Wood', name='ToyChest')
add('Block', (3.1, 0.3, 1.8), (X1 + 8.5, 2.15, -0.5), (250, 200, 50), 'Wood', rot=(-25, 0, 0), name='ToyChestLid')
add('Ball', (0.9, 0.9, 0.9), (X1 + 7.8, 2.3, -0.1), (230, 70, 50), name='ToyBall')
add('Block', (0.2, 2.2, 0.2), (X1 + 9.3, 2.6, 0.1), (160, 160, 170), 'Metal', rot=(0, 0, 20), name='ToySword')
add('Block', (0.7, 0.16, 0.2), (X1 + 9.0, 1.9, 0.1), (110, 74, 48), rot=(0, 0, 20), name='ToySwordGuard')
add('Block', (3.0, 2.2, 0.2), (X1 + 2.4, 8.6, -9.88), (250, 250, 250), name='HoopBoard')
add('Block', (1.4, 1.0, 0.22), (X1 + 2.4, 8.3, -9.86), (230, 60, 40), name='HoopSquare')
add('Cylinder', (0.12, 1.5, 1.5), (X1 + 2.4, 7.5, -9.0), (240, 110, 30), 'Metal', rot=(0, 0, 90), name='HoopRing')
add('Ball', (1.0, 1.0, 1.0), (X1 + 3.8, 0.7, -8.6), (240, 120, 40), name='Basketball')
add('Block', (0.3, 0.3, 0.6), (X1 - 11.7, 6.0, -6.4), (90, 60, 40), 'Wood', name='BagHook')
add('Block', (0.7, 2.0, 1.6), (X1 - 11.45, 4.8, -6.4), (220, 50, 50), 'Fabric', name='HangingBackpack')
add('Block', (0.72, 0.8, 1.0), (X1 - 11.43, 4.2, -6.4), (60, 80, 160), 'Fabric', name='HangingBackpackPocket')
for k, (dx, dz, c) in enumerate(((-8.8, -2.4, (60, 120, 210)), (-8.2, -2.0, (250, 250, 250)), (-8.6, -1.6, (60, 160, 90)), (-7.9, -2.6, (220, 60, 60)))):
    add('Block', (1.4, 0.2, 1.0), (X1 + dx, 0.32 + k * 0.12, dz), c, 'Fabric', rot=(0, k * 37, 0), name='Laundry')
# string lights along the top of the back and right walls, glow-in-the-dark stars on the ceiling
for k in range(18):
    c = [(255, 80, 80), (255, 210, 80), (90, 220, 120), (90, 160, 255)][k % 4]
    add('Ball', (0.28, 0.36, 0.28), (X1 - 11.0 + k * 1.3, 11.2 - (k % 2) * 0.25, 9.6), c, 'Neon', name='StringLight')
for k in range(12):
    c = [(255, 80, 80), (255, 210, 80), (90, 220, 120), (90, 160, 255)][k % 4]
    add('Ball', (0.28, 0.36, 0.28), (X1 + 11.6, 11.2 - (k % 2) * 0.25, 9.0 - k * 1.5), c, 'Neon', name='StringLight')
add('Block', (0.2, 0.2, 0.2), (X1 + 2, 10.8, 7.5), (255, 220, 160), transp=1, name='StringGlow', light={'color': [255, 200, 150], 'i': 6, 'r': 14})
for k in range(14):
    sx_, sz_ = R.uniform(-10, 10), R.uniform(-8, 8)
    add('Block', (0.36, 0.04, 0.36), (X1 + sx_, 12.17, sz_), (200, 255, 170), 'Neon', rot=(0, 45 + k * 13, 0), name='CeilingStar')
    add('Block', (0.36, 0.04, 0.36), (X1 + sx_, 12.17, sz_), (200, 255, 170), 'Neon', rot=(0, k * 13, 0), name='CeilingStar')


# ---------------------------------------------------------------- MRS. PELL's DINING ROOM (X2)
X2, W2, D2, H2 = 700.0, 26.0, 20.0, 12.0
WALL2 = (190, 150, 160)
room(X2, W2, D2, H2, WALL2, (110, 72, 48), ceil=(226, 216, 206), name='Pell', wains=(90, 56, 40))
front_wall(X2, W2, H2, WALL2, [], name='Pell', z=-10.0)
for k in range(13):                                                                         # wallpaper stripes
    add('Block', (0.3, H2 - 3.4, 0.05), (X2 - 12 + k * 2.0, 3.4 + (H2 - 3.4) / 2, 9.97), (176, 132, 146), name='Wallpaper')
add('Block', (8.4, 5.7, 1.6), (X2, 3.05, 9.2), (150, 70, 56), 'Brick', name='Fireplace')
add('Block', (4.4, 3.4, 0.4), (X2, 2.1, 8.35), (20, 16, 14), name='Firebox')
add('Ball', (2.6, 0.7, 0.6), (X2, 1.0, 8.6), (255, 110, 30), 'Neon', name='Embers', light={'color': [255, 140, 70], 'i': 14, 'r': 14})
add('Block', (9.6, 0.4, 2.2), (X2, 6.1, 8.9), (90, 56, 40), 'Wood', name='Mantel')
for x in (X2 - 3.4, X2 + 3.4):
    add('Block', (0.3, 1.2, 0.3), (X2 + (x - X2), 6.9, 8.9), (250, 246, 230), name='MantelCandle')
    add('Ball', (0.18, 0.3, 0.18), (x, 7.65, 8.9), (255, 190, 80), 'Neon', name='MantelFlame', light={'color': [255, 180, 100], 'i': 5, 'r': 7})
add('Block', (2.6, 8.8, 1.6), (X2 + 10.4, 4.6, 8.6), (80, 48, 30), 'Wood', name='GrandfatherClock')
add('Cylinder', (0.1, 2.0, 2.0), (X2 + 10.4, 7.0, 7.82), (214, 178, 84), 'Metal', rot=(0, 90, 0), name='GrandfatherRim')
add('Block', (1.5, 1.5, 0.06), (X2 + 10.4, 7.0, 7.74), (240, 232, 210), name='GrandfatherFace', text={'text': 'XII', 'color': [30, 20, 10], 'bg': [240, 232, 210], 'size': 44})
add('Block', (0.08, 0.5, 0.03), (X2 + 10.4, 7.2, 7.69), (20, 16, 14), name='GrandfatherHand')     # both hands on 12: midnight
add('Block', (0.06, 0.62, 0.03), (X2 + 10.4, 7.26, 7.68), (20, 16, 14), name='GrandfatherHand')
add('Ball', (0.12, 0.12, 0.04), (X2 + 10.4, 7.0, 7.68), (20, 16, 14), name='GrandfatherPin')
add('Block', (1.2, 2.8, 0.1), (X2 + 10.4, 3.2, 7.78), (214, 178, 84), 'Metal', name='Pendulum')
add('Block', (2.8, 7.4, 1.8), (X2 + 11.4, 3.9, -6.0), (100, 62, 40), 'Wood', name='ChinaCabinet')
add('Block', (2.4, 3.6, 0.1), (X2 + 10.45, 5.2, -6.0), (200, 220, 236), 'Glass', name='ChinaGlass', rot=(0, 90, 0), transp=0.5)
for y in (4.0, 5.6):
    for k in range(3):
        add('Cylinder', (0.1, 0.8, 0.8), (X2 + 10.6, y, -6.6 + k * 0.6), (240, 240, 250), rot=(0, 90, 0), name='ChinaPlate')
window_light(X2 - 13.3, 6.6, -1.0, 5.4, 4.8, axis='x', name='PellWindow', out=-4.0)
for s in (-1, 1):                                                                           # lace curtains
    add('Block', (0.1, 6.2, 1.6), (X2 - 12.7, 6.4, -1.0 + s * 2.9), (250, 248, 240), 'Fabric', name='LaceCurtain', transp=0.25)
rug(X2, 0.0, 12, 10, (120, 40, 50), (160, 70, 70), name='PellRug')
chair(X2, -2.9, yaw=180, col=(90, 56, 40), name='PellChair')           # hers: she faces +Z
chair(X2, 2.9, yaw=0, col=(90, 56, 40), name='HaroldChair')           # Harold's: faces -Z
add('Block', (0.1, 1.6, 0.1), (X2, 11.4, 0), (40, 40, 44), 'Metal', name='ChandelierCord')
for a in range(0, 360, 60):
    add('Ball', (0.4, 0.5, 0.4), (X2 + math.cos(math.radians(a)) * 1.2, 10.4, math.sin(math.radians(a)) * 1.2), (255, 220, 150), 'Neon', name='ChandelierBulb')
add('Cylinder', (0.2, 2.6, 2.6), (X2, 10.2, 0), (214, 178, 84), 'Metal', rot=(0, 0, 90), name='ChandelierRing', light={'color': [255, 210, 150], 'i': 18, 'r': 20})

# ---------------------------------------------------------------- the MAILMAN's bedroom (X3)
X3, W3, D3, H3 = 840.0, 18.0, 16.0, 11.0
WALL3 = (170, 186, 196)
room(X3, W3, D3, H3, WALL3, (140, 100, 70), ceil=(236, 236, 232), name='Mail')
front_wall(X3, W3, H3, WALL3, [(-7.5, -3.5, 0.2, 7.8)], name='Mail', z=-8.0)
doorway(X3 - 5.5, -8.3, w=4.0, h=7.6, y0=0.2, recess=False)
add('Block', (4.0, 7.6, 0.2), (X3 - 5.5, 4.0, -10.5), DARK, name='MailHallDark')
add('Block', (5.0, 1.4, 8.0), (X3 + 3.0, 0.9, 3.6), (70, 70, 80), 'Wood', name='MailBed')
add('Block', (4.7, 0.9, 7.6), (X3 + 3.0, 2.05, 3.6), (250, 250, 250), 'Fabric', name='MailMattress')
add('Block', (4.9, 0.5, 5.2), (X3 + 3.0, 2.6, 2.4), (40, 60, 120), 'Fabric', name='MailBlanket')
add('Block', (3.2, 0.6, 1.4), (X3 + 3.0, 2.8, 6.4), (255, 255, 255), 'Fabric', name='MailPillow')
add('Block', (3.0, 4.0, 0.1), (X3 - 3.5, 6.0, 7.94), (36, 46, 88), name='MailPoster', text={'text': 'MAIL\nCARRIER\nOF THE\nMONTH', 'color': [255, 255, 255], 'bg': [36, 46, 88]})
add('Block', (0.6, 1.4, 1.4), (X3 + 8.6, 5.0, 2.6), (140, 92, 52), 'Fabric', name='HangingMailbag')
lamp(X3 - 1.0, 3.6, 6.4, i=10, r=12, name='MailLamp')
chair(X3 - 4.5, 2.0, yaw=90, col=(90, 70, 60), name='MailChair')
add('Block', (1.0, 2.2, 2.0), (X3 - 5.1, 3.4, 2.0), (160, 198, 232), 'Fabric', name='UniformShirt')
add('Block', (1.2, 0.5, 1.4), (X3 - 4.5, 2.1, 2.0), (36, 46, 88), 'Fabric', name='UniformShorts')
add('Block', (0.4, 5.6, 6.0), (X3 + 8.7, 3.0, -4.0), (150, 110, 74), 'Wood', name='SortingShelf')
for r_ in range(4):
    for c_ in range(5):
        add('Block', (0.5, 0.9, 1.0), (X3 + 8.3, 1.0 + r_ * 1.35, -6.4 + c_ * 1.2), (60, 40, 26), name='SortingSlot')
        if (r_ + c_) % 2 == 0:
            add('Block', (0.4, 0.5, 0.8), (X3 + 8.2, 1.0 + r_ * 1.35, -6.4 + c_ * 1.2), (250, 246, 232), name='Letters')
add('Block', (1.6, 2.4, 1.6), (X3 - 1.0, 1.4, 6.4), (120, 84, 54), 'Wood', name='MailNightstand')

# ---------------------------------------------------------------- the SIX KIDS' hallway (X4)
X4, W4, D4, H4 = 980.0, 28.0, 14.0, 12.0
WALL4 = (244, 216, 120)
room(X4, W4, D4, H4, WALL4, (160, 112, 72), ceil=(240, 240, 236), name='Kids')
front_wall(X4, W4, H4, WALL4, [(-1.9, 1.9, 0.2, 7.8)], name='Kids', z=-7.0)
doorway(X4, -7.3, w=3.8, h=7.6, y0=0.2, recess=False)
add('Block', (6, 8, 0.2), (X4, 4.0, -10.5), NAVY, name='KidsNight')
add('Block', (9.0, 0.95, 1.4), (X4 - 9.0, 0.675, -5.8), (120, 84, 54), 'Wood', name='KidsShoeRack')
for k in range(8):                                                                           # eight pairs of shoes
    c = [(230, 60, 60), (60, 140, 230), (250, 200, 50), (90, 190, 90), (200, 90, 220), (250, 140, 60), (40, 40, 40), (200, 60, 90)][k]
    for s in (-0.22, 0.22):
        add('Block', (0.36, 0.3, 0.8), (X4 - 12.6 + k * 1.05 + s, 1.3, -5.8), c, name='KidsShoe')
for k in range(8):
    add('Block', (0.2, 0.2, 0.5), (X4 + 4 + k * 1.2, 7.4, -6.7), (90, 60, 40), 'Wood', name='KidsHook')
    add('Block', (0.9, 1.8 if k < 2 else 1.3, 0.5), (X4 + 4 + k * 1.2, 6.3 if k < 2 else 6.6, -6.4), [(120, 80, 50), (178, 34, 40), (60, 140, 230), (250, 200, 50), (90, 190, 90), (200, 90, 220), (250, 140, 60), (230, 60, 60)][k], 'Fabric', name='KidsCoat')
for k in range(5):                                                                           # kids' drawings
    add('Block', (1.8, 1.4, 0.05), (X4 - 10 + k * 4.8, 8.6, 6.95), [(255, 255, 255)] [0], name='KidsDrawing',
        text={'text': ['MOM', 'DOG', 'SUN', 'HOUSE', '8 OF US'][k], 'color': [[220, 40, 40], [40, 120, 220], [240, 170, 0], [40, 160, 60], [160, 60, 200]][k], 'bg': [255, 255, 255]})
rug(X4, -1.0, 6, 10, (60, 120, 190), (240, 200, 80), name='KidsRunner')
frame_pic(X4 + 7.5, 8.6, 6.88, 5.6, 2.4, [(-2.3 + k * 0.66, c, (60, 60, 90), (214, 170, 130)) for k, c in enumerate(
    [(178, 34, 40), (190, 164, 226), (230, 60, 60), (60, 140, 230), (250, 200, 50), (90, 190, 90), (200, 90, 220), (250, 140, 60)])], face=-1, name='KidsFamilyPhoto')
add('Block', (5.0, 0.4, 1.6), (X4 + 9.5, 1.8, 5.6), (120, 84, 54), 'Wood', name='KidsBench')
add('Block', (5.0, 1.6, 1.4), (X4 + 9.5, 0.9, 5.6), (100, 70, 44), 'Wood', name='KidsBenchBase')
add('Cylinder', (1.4, 1.4, 1.4), (X4 - 12.4, 0.9, 5.4), (200, 110, 70), 'Concrete', rot=(0, 0, 90), name='KidsPot')
add('Ball', (2.4, 3.0, 2.4), (X4 - 12.4, 3.0, 5.4), (60, 140, 60), 'Grass', name='KidsPlant')
add('Ball', (1.0, 0.6, 1.0), (X4, 11.8, 0), (255, 240, 200), 'Neon', name='KidsLight', light={'color': [255, 230, 190], 'i': 16, 'r': 20})

out = os.path.join(here, '..', 'shared', 'maps', 'knock_town.json')
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zfight_fix import fix_zfighting
fix_zfighting(parts)       # user rule: never any Z-fighting (flush faces of different parts flicker)
json.dump({'name': 'knock_town', 'parts': parts}, open(out, 'w'), separators=(',', ':'))
print(f'wrote {len(parts)} parts -> {os.path.normpath(out)}')
