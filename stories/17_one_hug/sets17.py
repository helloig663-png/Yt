"""Story 17 maps -> shared/maps/*.json.   usage (repo root): python3 stories/17_one_hug/sets17.py [street | inside | wild | school ...]     (actors: h 0 = feet at y 0.2)
  hug_street  the street runs along X, z -6 .. 6, snow everywhere (top y 0.2 on paths). REN'S HOUSE north, front z -31 looking to +Z, door prop at DOOR_R; MR FINCH'S south, front z 31 looking to -Z, door prop at DOOR_F, his porch chair, his fence z 15.
              A shovelled path (x -2 .. 2) runs from door to door. Neighbours at x +-34, +-68. Lamps, picket fences, snowbanks, icicles, pines
  hug_inside  REN'S HALL x 0: 12 x 14, front door in the -Z wall at x -2 .. 1.8 (prop door_ren at DOOR_H), the mitten board beside it at NAIL; REN'S ROOM x 60: bed, window, the hug counter; MR FINCH'S ROOM x 120: window WINF in the -Z wall (the garden with Ren outside
              it, z < -8), the golden frame on the +Z wall at FRAME_F, a cold fireplace, armchair, thermometer
  hug_wild    the frozen LAKE round (0, 0), hole in the ice at HOLE; the SLED HILL at x 70 (from (70, 14, 34) down to z -14); FORTY YEARS AGO: the forest clearing round (0, 300), a big old pine at OLDPINE
  hug_school  the school front: doors at z 14, steps, flag, the bus, children's snowman"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '16_feelings_soup'), os.path.join(HERE, '..', '15_missing_posters'), os.path.join(HERE, '..', '..', 'tools')]
import sets as s15  # noqa: E402
import sets16 as s16  # noqa: E402
from house import tools  # noqa: E402
from look_kit import PINE, Kit  # noqa: E402
from zfight_fix import fix_zfighting  # noqa: E402

A = '/stories/17_one_hug/assets/'; s16.A = A
sin, cos, rad = math.sin, math.cos, math.radians
SNOW, SNOW_S, ICE, WHITE, STEEL, GOLD, OAK, WAL = (244, 248, 254), (228, 236, 248), (190, 220, 244), (250, 250, 246), (206, 212, 222), (222, 176, 74), (176, 124, 76), (112, 72, 46)
F = 0.2
DOOR_R, DOOR_F = (1.9, 0.62, -30.45), (-1.9, 0.62, 30.45)                   # hinge of the front doors on the street (yaw 180 / 0: they look to the street)
DOOR_H, NAIL = (-2.0, F, -7.1), (4.1, 4.9, -6.97)                            # inside: hinge of Ren's door (yaw 0: its outside looks to -Z; 270 = open), the mitten board (yaw 180)
WINF, FRAME_F = (120.0, 5.0, -8.0), (120.0, 6.3, 7.92)
HOLE, OLDPINE = (0.0, -1.0), (3.4, 306.0)


def snowkit(name, seed, size=(700, 700)):
    K = Kit(name, ground=size, ground_color=SNOW, seed=seed); K.parts[0]['mat'] = 'Snow'; R = random.Random(seed)

    def heap(x, z, s=1.0, y=0.0, yaw=None, sy=None):
        K.parts.append({'shape': 'Sculpt', 'ref': 'drift17', 'refI': R.randrange(3), 'size': [round(s, 3), round((sy or s) * R.uniform(0.85, 1.15), 3), round(s, 3)], 'pos': [round(x, 3), round(y, 3), round(z, 3)], 'rot': [0, round(R.uniform(0, 360) if yaw is None else yaw, 1), 0], 'color': list(SNOW), 'mat': 'Snow', 'name': 'Drift'})

    def cap(x, y, z, s, sy=None):
        K.parts.append({'shape': 'Sculpt', 'ref': 'snowcap17', 'refI': 0, 'size': [round(s, 3), round(sy or s, 3), round(s, 3)], 'pos': [round(x, 3), round(y, 3), round(z, 3)], 'rot': [0, round(R.uniform(0, 360), 1), 0], 'color': list(SNOW), 'mat': 'Snow', 'name': 'SnowCap'})

    def ground(area, h=0.5, flat=(), lanes=(), y=0.02, seed_=1):
        K.terrain(area, h, y=y, color=SNOW, flat=flat, lanes=lanes, seed=seed_); K.parts[-1]['snow'] = True

    def pine(x, z, s=1.0, y=0.0):
        """a pine with snow on every tier"""
        K.pine(x, z, s, y); K.foliage[-1]['colors'] = [(52, 100, 74), (66, 118, 86), (226, 236, 248), (44, 90, 66), (240, 246, 255), (206, 222, 240)]
        for k in range(4):
            d = (8.4 - k * 1.9) * s; y0 = y + (3 + k * 3.2) * s
            for q in range(5 - k):
                a = q * math.tau / (5 - k) + k; K.add('Ball', (d * 0.42, 0.62 * s, d * 0.34), (x + d * 0.36 * cos(a), y0 + 1.5 * s, z + d * 0.36 * sin(a)), SNOW, 'Snow', rot=(0, -math.degrees(a), -16), name='PineSnow')
        cap(x, y + 16.4 * s, z, 0.7 * s)

    def oak(x, z, s=1.0, y=0.0):
        K.tree(x, z, s, 'dead', y=y); heap(x, z, 0.5 * s, y)
    return K, R, heap, cap, ground, pine, oak


def finish(K, wet=0.34, spots=(), dry=()):
    print('flush faces pushed apart:', fix_zfighting(K.parts, verbose=False)); K.save(displace=0.1, wet={'amount': wet, 'spots': [list(s) for s in spots], 'dry': [list(d) for d in dry]})


def fence(K, cap, x0, x1, z, c=(244, 240, 232)):
    n = int((x1 - x0) / 0.74)
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n; K.add('Block', (0.44, 2.8, 0.14), (x, 1.5, z), c, name='Picket'); K.add('Block', (0.3, 0.3, 0.13), (x, 2.9, z), c, rot=(0, 0, 45), name='PicketTip'); K.add('Ball', (0.5, 0.26, 0.34), (x, 3.06, z), SNOW, 'Snow', name='PicketSnow')
    for y in (1.1, 2.3): K.add('Block', (x1 - x0, 0.24, 0.14), ((x0 + x1) / 2, y, z + 0.13), [v * 0.95 for v in c], name='FenceRail'); K.add('Block', (x1 - x0 - 0.06, 0.1, 0.24), ((x0 + x1) / 2, y + 0.16, z + 0.17), SNOW, 'Snow', name='RailSnow')


def cottage(K, R, cap, heap, x, side, wall, roof, door, seed, open_door=False, glow=None):
    """a house of story 15 deep in snow; side -1 = north (looks to +Z), 1 = south. open_door: the door is a story prop, the hole is really there"""
    i0 = len(K.parts); f0 = len(K.foliage); s15.cottage(K, 0, wall, roof, door, seed); X, Z0, Z1, T = 11.0, -52.0, -31.0, 13.6; zc, run, rise = (Z0 + Z1) / 2, 12.0, 9.0; ang = math.degrees(math.atan2(rise, run)); Lr = math.hypot(run, rise)
    if open_door:
        K.parts[i0:] = [p for p in K.parts[i0:] if p['name'] not in ('CottageDoor', 'Knob', 'Pane')]
        K.add('Block', (4.2, 7.9, 0.2), (0, 4.55, Z1 + 0.12), (70, 50, 40), name='DoorWay'); K.add('Block', (3.8, 7.5, 0.06), (0, 4.4, Z1 + 0.24), (255, 206, 130), 'Neon', name='DoorGlow', noShadow=True)
        for s in (-1, 1): K.add('Block', (0.42, 8.2, 0.5), (s * 2.12, 4.6, Z1 + 0.3), WHITE, name='DoorFrame')
        K.add('Block', (4.7, 0.42, 0.5), (0, 8.66, Z1 + 0.3), WHITE, name='DoorFrame')
    for s in (-1, 1):                                                          # a thick blanket on both slopes, lumps along the eaves, icicles
        K.add('Block', (2 * X + 2.4, 0.62, Lr + 0.5), (0, T + 0.12 + rise / 2, zc + s * run / 2), SNOW, 'Snow', rot=(s * ang, 0, 0), name='RoofSnow')
        for k in range(13):
            K.add('Ball', (2.5, 0.95 + 0.3 * (k % 3), 1.7), (-X - 0.9 + k * (2 * X + 1.8) / 12, T - 0.12, zc + s * (run + 0.1)), SNOW, 'Snow', name='EaveSnow')
        for k in range(34):
            h = 0.4 + 1.1 * abs(sin(k * 1.9 + seed)); K.add('Cone', (h, 0.22, 0.22), (-X - 0.8 + k * (2 * X + 1.6) / 33, T - 0.5 - h / 2, zc + s * (run + 0.42)), ICE, 'ClearIce', rot=(0, 0, -90), name='Icicle', transp=0.5, noShadow=True)
    K.add('Cylinder', (2 * X + 2.6, 1.5, 1.5), (0, T + rise + 0.36, zc), SNOW, 'Snow', name='RidgeSnow')
    K.add('Block', (2.2, 5.6, 2.2), (6.4, T + rise + 0.4, zc - 3.2), (150, 90, 72), 'Brick', name='Chimney'); cap(6.4, T + rise + 3.3, zc - 3.2, 2.1, 1.2)
    for wx in (-6.4, 6.4):
        K.add('Block', (5.0, 0.3, 1.0), (wx, 3.55, Z1 + 0.7), WHITE, name='WindowBoard'); K.add('Ball', (5.2, 0.6, 1.1), (wx, 3.8, Z1 + 0.72), SNOW, 'Snow', name='SillSnow')
        K.add('Block', (4.3, 4.7, 0.05), (wx, 6.0, Z1 + 0.27), glow or (30, 38, 56), 'Neon' if glow else 'SmoothPlastic', name='WindowGlow', noShadow=True, **({'light': {'color': list(glow), 'i': 9, 'r': 15}} if glow else {}))
        for s in (-1, 1): K.add('Block', (1.0, 4.5, 0.08), (wx + s * 1.62, 6.0, Z1 + 0.36), (214, 96, 84) if glow else (70, 84, 84), 'Fabric', name='Curtain')
        K.add('Block', (4.3, 0.7, 0.1), (wx, 7.95, Z1 + 0.38), (230, 120, 100) if glow else (80, 94, 92), 'Fabric', name='Curtain'); K.add('Block', (4.3, 4.7, 0.06), (wx, 6.0, Z1 + 0.5), (224, 236, 246), 'FrostGlass', name='FrostPane', transp=0.85, noShadow=True)      # curtains behind a real, frosty pane
        for s in (-1, 1): K.add('Block', (0.3, 5.1, 0.34), (wx + s * 2.2, 6.0, Z1 + 0.42), WHITE, name='WindowFrame'); K.add('Block', (4.7, 0.3, 0.34), (wx, 6.0 + s * 2.4, Z1 + 0.42), WHITE, name='WindowFrame')
        K.add('Block', (0.16, 4.7, 0.16), (wx, 6.0, Z1 + 0.58), WHITE, name='WindowBar'); K.add('Block', (4.3, 0.16, 0.16), (wx, 6.1, Z1 + 0.59), WHITE, name='WindowBar')
    for q in range(9):
        a = -X + 1.5 + q * (2 * X - 3) / 8
        if abs(a) > 3.4: heap(a, Z1 + 1.5, 0.62, 0.0, 0, 0.9)
    for s in (-1, 1): [heap(s * (X + 1.2), Z0 + 4 + 5 * q, 0.7, 0.0, 90) for q in range(4)]
    for p in K.parts[i0:]:                                                     # to its place; south houses turned half round
        px, py, pz = p['pos']
        if side > 0: px, pz = -px, -pz; r = p.get('rot') or [0, 0, 0]; p['rot'] = [round(-r[0], 3), round(r[1] + 180, 3), r[2]]
        p['pos'] = [round(px + x, 3), py, round(pz, 3)]
    for f in K.foliage[f0:]: raise RuntimeError('no foliage in a cottage')


def street():
    K, R, heap, cap, ground, pine, oak = snowkit('hug_street', 17); B, L, wall_x, wall_z, siding, picture = tools(K)
    ground([-130, 130, -90, 90], 0.75, flat=[(0, -27, 3.4), (0, 27, 3.4)], lanes=[(-130, 0, 130, 0, 6.6), (0, -30, 0, 30, 2.3), (-130, 10.2, 130, 10.2, 2.4), (-130, -10.2, 130, -10.2, 2.4)], seed_=4)
    B((250, 0.12, 12.4), (0, 0.1, 0), (196, 206, 222), 'Snow', name='Road', flat=True)
    for z in (-3.2, -1.4, 1.4, 3.2): B((250, 0.03, 0.9), (0, 0.17, z), (150, 160, 180), 'Snow', name='TyreTrack', flat=True, noShadow=True)
    for s in (-1, 1):
        for i in range(50): B((4.94, 0.3, 4.4), (-122.5 + i * 5, 0.06 + 0.006 * (i % 3), s * 10.2), [v * (0.96 + 0.02 * (i % 3)) for v in (208, 214, 226)], 'Snow', name='Sidewalk', flat=True)
    B((3.9, 0.24, 14.0), (0, 0.09, 20.6), (190, 190, 200), 'Concrete', name='Path', flat=True); B((3.9, 0.24, 14.0), (0, 0.09, -20.6), (190, 190, 200), 'Concrete', name='Path', flat=True)
    cottage(K, R, cap, heap, 0, -1, (244, 226, 190), (104, 72, 66), (92, 140, 170), 3, True, (255, 206, 130)); cottage(K, R, cap, heap, 0, 1, (126, 150, 132), (72, 74, 84), (186, 150, 96), 5, True, None)
    for x, w, r, d, k in ((-34, (170, 196, 214), (84, 76, 84), (92, 60, 50), 7), (34, (226, 176, 150), (72, 66, 74), (70, 96, 104), 9), (-68, (236, 214, 160), (90, 70, 66), (120, 60, 60), 11), (68, (190, 204, 180), (84, 80, 92), (90, 70, 110), 13)):
        for s in (-1, 1): cottage(K, R, cap, heap, x + 3 * s, s, w if s < 0 else [v * 0.92 for v in reversed(w)], r, d, k + s, False, (255, 206, 130) if (k + s) % 4 else None)
    # snowbanks along the road, higher at Mr Finch's (he piles it neatly); lamps, mailboxes, fences, trees
    for s in (-1, 1):
        for i in range(44):
            x = -118 + i * 5.5
            if abs(x) > 3.6: heap(x, s * 7.2, 0.95 + 0.2 * (i % 3), 0.0, 0, 1.3)
            if abs(x) > 4.4 and i % 2: heap(x, s * 13.6, 1.1, 0.0, 0, 1.0)
        for x in (-46, -17, 17, 46, 76, -76): K.lamp(x, s * 8.6, y=0.2, i=17, r=26); cap(x, 9.78, s * 8.6, 1.5, 0.9)
        for a, b in ((-17, -3.0), (3.0, 17), (-52, -21), (21, 52)): fence(K, cap, a, b, s * 15.4, (244, 240, 232) if s < 0 else (150, 112, 82))
        for x in (3.6, -30.6, 37.6):
            K.vcyl(x, 0.2, s * 12.6, 3.0, 0.36, WAL, 'Wood', name='MailPost'); c = (200, 60, 54) if s < 0 else (70, 104, 86); B((1.0, 1.0, 1.8), (x, 3.6, s * 12.6), c, 'Metal', name='Mailbox'); K.add('Cylinder', (1.8, 1.0, 1.0), (x, 4.1, s * 12.6), c, 'Metal', rot=(0, 90, 0), name='MailboxTop'); K.add('Ball', (1.2, 0.5, 2.0), (x, 4.62, s * 12.6), SNOW, 'Snow', name='MailSnow')
    for x, z, s in ((-15, -23, 1.0), (15.5, -24, 1.15), (-16, 24, 1.1), (52, -24, 1.2), (-52, 23, 1.2), (17, -60, 1.6), (-18, -62, 1.7), (0, -66, 1.9), (18, 62, 1.7), (-20, 60, 1.6), (0, 66, 1.8), (50, 62, 1.8), (-50, -62, 1.8), (-86, 20, 1.6), (86, -18, 1.6), (90, 16, 1.7), (-90, -16, 1.8)): pine(x, z, s)
    for x, z, s in ((16.5, 23, 0.85), (-52, -22, 0.9), (53, 22, 0.95)): oak(x, z, s)
    for i in range(16): pine(-112 + i * 15, 84 * (1 if i % 2 else -1), 2.0 + 0.2 * (i % 3))
    for s in (-1, 1): [pine(s * (112 + 5 * (k % 2)), -30 + 15 * k, 2.0) for k in range(5)]
    # Mr Finch's porch: a chair and a little table, so he can eat his ice cream outside; a wood pile nobody needs
    fz = 25.6
    B((2.3, 0.24, 2.2), (-5.4, 1.75, fz), (150, 98, 60), 'Wood', name='ChairSeat')
    for sx in (-1, 1):
        for sz in (-1, 1): K.vcyl(-5.4 + sx * 0.95, 0.2, fz + sz * 0.9, 1.45, 0.2, (150, 98, 60), 'Wood', name='ChairLeg')
        K.vcyl(-5.4 + sx * 0.95, 1.8, fz + 0.95, 2.8, 0.2, (150, 98, 60), 'Wood', name='ChairPost'); B((0.24, 0.14, 2.0), (-5.4 + sx * 1.05, 3.0, fz), (150, 98, 60), 'Wood', name='ChairArm'); K.vcyl(-5.4 + sx * 1.05, 1.8, fz - 0.85, 1.2, 0.16, (150, 98, 60), 'Wood', name='ArmPost')
    for y in (2.6, 3.4, 4.2): B((1.8, 0.44, 0.12), (-5.4, y, fz + 0.95), (170, 114, 70), 'Wood', name='ChairSlat')
    K.vcyl(-8.4, 0.2, fz, 2.2, 0.3, WAL, 'Wood', name='SideTableLeg'); K.vcyl(-8.4, 2.4, fz, 0.16, 2.0, OAK, 'Wood', name='SideTable'); B((10.4, 0.34, 6.2), (-6.6, 0.1, fz + 1.4), (150, 118, 88), 'Wood', name='PorchDeck', flat=True)
    # children were here: a snowman, footprints
    x, z = 10.4, -20.0
    for y, r in ((1.4, 3.0), (3.5, 2.3), (5.2, 1.7)): K.add('Ball', (r, r * 0.92, r), (x, y, z), SNOW, 'Snow', name='Snowman')
    K.add('Cone', (1.0, 0.26, 0.26), (x, 5.2, z + 1.2), (240, 120, 40), rot=(0, -90, 0), name='Carrot'); [K.add('Ball', (0.2, 0.2, 0.12), (x + s * 0.32, 5.5, z + 0.76), (30, 30, 34), name='Coal') for s in (-1, 1)]; [K.add('Ball', (0.24, 0.24, 0.14), (x, y, z + 1.14), (30, 30, 34), name='Coal') for y in (3.2, 3.9)]
    [K.add('Cylinder', (2.4, 0.12, 0.12), (x + s * 1.9, 4.0, z), WAL, 'Wood', rot=(0, 0, s * 24), name='SnowmanArm') for s in (-1, 1)]; K.vcyl(x, 5.95, z, 0.14, 1.9, (60, 60, 70), name='HatBrim'); K.vcyl(x, 6.05, z, 1.1, 1.2, (60, 60, 70), name='Hat'); K.vcyl(x, 6.1, z, 0.26, 1.26, (206, 50, 56), name='HatBand')
    K.particles.append({'type': 'dust', 'at': [0, 6, 0], 'far': 400, 'field': [34, 16, 34], 'n': 150, 'vel': [0.25, -0.5, 0.1], 'size': [0.05, 0.05], 'cols': [[1, 1, 1], [0.9, 0.96, 1]], 'op': 0.7})      # glitter in the air
    finish(K)


def inside():
    K, R, heap, cap, ground, pine, oak = snowkit('hug_inside', 18, (900, 500)); kt = s16.kit(K); B, L, wall_x, wall_z, sign, pic, pendant, tiles, win = kt
    # ---- REN'S HALL
    X, Z, H = 6.0, 7.0, 10.4; hole = (-2.0, 1.8, 0.0, 8.0); W, WL = (250, 232, 196), (196, 120, 90)
    tiles(-X, X, -Z, Z, 1.5, ((176, 124, 80), (160, 110, 70)), mat='Wood')
    for z, h in ((-Z - 0.2, [hole]), (Z + 0.2, [])):
        wall_x(-X, X, 0, 3.3, z, 0.4, WL, 'SmoothPlastic', h, name='WallLow'); wall_x(-X, X, 3.3, 3.5, z, 0.5, WHITE, 'SmoothPlastic', h, name='Rail'); wall_x(-X, X, 3.5, H, z, 0.4, W, 'SmoothPlastic', h, name='Wall')
    for s in (-1, 1): wall_z(-Z, Z, 0, 3.3, s * (X + 0.2), 0.4, WL, name='WallLow'); wall_z(-Z, Z, 3.3, 3.5, s * (X + 0.2), 0.5, WHITE, name='Rail'); wall_z(-Z, Z, 3.5, H, s * (X + 0.2), 0.4, W, name='Wall')
    for x in (-2.2, 2.0): B((0.4, 8.2, 0.7), (x, 4.1, -Z - 0.15), WHITE, name='DoorFrame')
    B((4.6, 0.4, 0.7), (-0.1, 8.2, -Z - 0.15), WHITE, name='DoorFrame'); B((2 * X + 1, 0.4, 2 * Z + 1), (0, H + 0.2, 0), (250, 244, 230), name='Ceiling'); B((3.4, 0.08, 5.6), (-0.1, F + 0.03, -2.6), (190, 60, 60), 'Fabric', name='Rug', flat=True); [B((3.4, 0.09, 0.4), (-0.1, F + 0.035, z), (250, 230, 190), 'Fabric', name='RugStripe', flat=True) for z in (-4.9, -0.3)]
    pendant(-0.4, 7.8, -1.0, c=(255, 214, 150), i=12, r=17, shade=(226, 160, 70), top=H)
    B((2.6, 2.6, 1.3), (4.4, F + 1.3, -1.6), OAK, 'Wood', rot=(0, 90, 0), name='ShoeBench'); s15_lamp(K, 4.5, 2.9, -1.0); pic('drawing.png', X - 0.06, 6.4, -1.6, 2.0, 2.5, 90, (240, 240, 236)); pic('poster.png', -X + 0.06, 6.0, 0.6, 2.4, 3.0, 270, (240, 240, 236))
    for k, c in enumerate(((206, 60, 60), (60, 120, 190), (250, 200, 70))): K.add('Cylinder', (0.5, 0.14, 0.14), (-X + 0.3, 5.4, -4.6 + 1.1 * k), GOLD, 'Metal', name='Hook'); B((0.24, 1.7, 0.8), (-X + 0.36, 4.4, -4.6 + 1.1 * k), c, 'Fabric', name='SchoolThings')
    for i in range(6): B((3.6, 0.3, 1.1), (3.9, 0.35 + 1.05 * i, 1.0 + 1.0 * i), OAK, 'Wood', name='Stair'); B((3.6, 0.9, 0.12), (3.9, 0.82 + 1.05 * i, 1.55 + 1.0 * i), WHITE, name='Riser')
    for i in range(6): K.vcyl(2.2, 0.5 + 1.05 * i, 1.0 + 1.0 * i, 2.9, 0.16, WHITE, name='Baluster')
    K.add('Cylinder', (7.8, 0.26, 0.26), (2.2, 6.1, 3.5), WAL, 'Wood', rot=(-46.4, 90, 0), name='HandRail')
    # outside the open door: the porch, the storm
    ground([-40, 40, -60, -7.6], 0.7, lanes=[(-0.1, -40, -0.1, -8, 2.4)], seed_=6); B((5.4, 0.36, 3.0), (-0.1, 0.02, -8.9), (170, 164, 160), 'Concrete', name='Step', flat=True); [heap(x, z, s, 0, 0) for x, z, s in ((-6, -10, 1.2), (6.4, -10.4, 1.3), (-9, -17, 1.6), (9, -18, 1.6), (-5, -24, 1.4), (6, -27, 1.5))]
    for x, z, s in ((-11, -22, 1.1), (12, -26, 1.2), (-6, -38, 1.4), (7, -42, 1.5)): pine(x, z, s)
    K.lamp(-5.4, -15, y=0.1, i=16, r=22)
    # ---- REN'S ROOM
    ox = 60.0; X, Z = 7.0, 7.0; wn = (ox - 1.4, ox + 4.6, 3.8, 8.6); W, WL = (164, 200, 226), (120, 160, 196)
    tiles(ox - X, ox + X, -Z, Z, 1.4, ((206, 170, 128), (192, 156, 116)), mat='Wood')
    for z, h in ((Z + 0.2, [wn]), (-Z - 0.2, [])): wall_x(ox - X, ox + X, 0, 3.2, z, 0.4, WL, 'SmoothPlastic', h, name='WallLow'); wall_x(ox - X, ox + X, 3.2, H, z, 0.4, W, 'SmoothPlastic', h, name='Wall')
    for s in (-1, 1): wall_z(-Z, Z, 0, 3.2, ox + s * (X + 0.2), 0.4, WL, name='WallLow'); wall_z(-Z, Z, 3.2, H, ox + s * (X + 0.2), 0.4, W, name='Wall')
    win(ox + 1.6, 6.2, Z + 0.2, 6.0, 4.8, 0, nx=3, ny=2); B((2 * X + 1, 0.4, 2 * Z + 1), (ox, H + 0.2, 0), (240, 246, 250), name='Ceiling')
    for k in range(9): K.add('Cone', (0.5 + 0.5 * abs(sin(k * 2.1)), 0.16, 0.16), (ox - 1.0 + 0.62 * k, 8.4 - (0.5 + 0.5 * abs(sin(k * 2.1))) / 2, Z + 0.6), ICE, 'ClearIce', rot=(0, 0, -90), name='Icicle', transp=0.5, noShadow=True)
    bx = ox - 4.4                                                              # the bed along the -X wall, its foot to -Z
    B((4.0, 0.6, 8.0), (bx, 1.0, 2.6), (206, 70, 60), 'Wood', name='BedFrame'); B((3.8, 0.8, 7.7), (bx, 1.6, 2.6), WHITE, 'Fabric', name='Mattress'); B((3.9, 0.44, 4.9), (bx, 2.06, 1.2), (70, 120, 190), 'Fabric', name='Blanket'); [B((3.92, 0.46, 0.5), (bx, 2.06, z), (250, 206, 80), 'Fabric', name='BlanketStripe') for z in (-0.4, 1.4, 3.0)]; K.add('Ball', (3.0, 0.9, 1.7), (bx, 2.3, 5.4), WHITE, 'Fabric', name='Pillow')
    B((4.1, 3.6, 0.3), (bx, 2.0, 6.7), (206, 70, 60), 'Wood', name='BedBoard'); B((4.1, 2.2, 0.3), (bx, 1.3, -1.5), (206, 70, 60), 'Wood', name='BedBoard'); [K.add('Ball', (0.5, 0.5, 0.5), (bx + s * 1.9, y, z), GOLD, name='BedKnob') for s in (-1, 1) for y, z in ((3.9, 6.7), (2.5, -1.5))]
    B((3.4, 0.08, 4.6), (ox + 1.2, F + 0.03, 0.6), (250, 206, 80), 'Fabric', name='Rug', flat=True); B((4.6, 0.26, 2.2), (ox + 4.4, 3.2, -5.6), OAK, 'Wood', name='Desk'); [B((0.24, 2.9, 1.9), (ox + 4.4 + s * 2.1, 1.65, -5.6), OAK, 'Wood', name='DeskLeg') for s in (-1, 1)]; s15_lamp(K, ox + 6.0, 3.33, -5.8)
    for k, c in enumerate(((206, 60, 60), (60, 120, 190), (250, 200, 70), (90, 170, 110), (150, 90, 170))): B((0.3, 1.3 - 0.1 * (k % 3), 1.0), (ox + 2.6 + 0.34 * k, 3.98 - 0.05 * (k % 3), -5.8), c, name='Book')
    pic('poster.png', ox - X + 0.06, 6.6, -3.6, 2.4, 3.0, 270, (240, 240, 236)); pendant(ox + 0.6, 8.0, -0.6, c=(255, 226, 180), i=5, r=14, shade=(70, 120, 190), top=H)
    # ---- MR FINCH'S ROOM
    ox = 120.0; X, Z = 9.0, 8.0; wn = (ox - 4.0, ox + 4.0, 2.4, 7.6); W, WL = (176, 158, 132), (116, 84, 62)
    tiles(ox - X, ox + X, -Z, Z, 1.8, ((140, 96, 64), (126, 86, 56)), mat='Wood')
    for z, h in ((-Z - 0.2, [wn]), (Z + 0.2, [])): wall_x(ox - X, ox + X, 0, 2.4, z, 0.4, WL, 'Wood', h, name='WallLow'); wall_x(ox - X, ox + X, 2.4, H, z, 0.4, W, 'SmoothPlastic', h, name='Wall')
    for s in (-1, 1): wall_z(-Z, Z, 0, 2.4, ox + s * (X + 0.2), 0.4, WL, 'Wood', name='WallLow'); wall_z(-Z, Z, 2.4, H, ox + s * (X + 0.2), 0.4, W, name='Wall')
    win(ox, 5.0, -Z - 0.2, 8.0, 5.2, 0, nx=3, ny=2, frame=(150, 112, 82)); B((2 * X + 1, 0.4, 2 * Z + 1), (ox, H + 0.2, 0), (206, 190, 164), name='Ceiling')
    fx = ox + X - 0.9                                                          # the fireplace: cold, swept clean, a little snow has come down the chimney
    B((1.9, 6.0, 0.9), (fx, 3.2, -2.3), (150, 96, 78), 'Brick', name='Hearth'); B((1.9, 6.0, 0.9), (fx, 3.2, 2.3), (150, 96, 78), 'Brick', name='Hearth'); B((1.9, 2.2, 3.8), (fx, 5.1, 0), (150, 96, 78), 'Brick', name='Hearth'); B((2.4, 0.36, 6.0), (fx - 0.2, 6.3, 0), WAL, 'Wood', name='Mantel'); B((0.2, 3.8, 3.8), (fx + 0.7, 2.1, 0), (40, 36, 40), 'Brick', name='HearthBack'); B((3.0, 0.24, 5.4), (fx - 1.0, F + 0.1, 0), (120, 112, 108), 'Slate', name='HearthStone', flat=True); B((1.8, 3.8, 3.6), (fx, 8.4, 0), (150, 96, 78), 'Brick', name='Hearth')
    heap(fx - 0.1, 0, 0.42, F + 0.2, 90, 0.7); [K.add('Cylinder', (2.0, 0.36, 0.36), (fx - 0.2, 0.62 + 0.3 * (k == 2), -0.4 + 0.4 * (k % 2) + 0.2 * (k == 2)), WAL, 'Wood', rot=(0, 90, 0), name='Log') for k in range(3)]
    for z, h, c in ((-2.0, 1.0, (206, 170, 90)), (2.1, 0.8, (150, 170, 190))): L(fx - 0.2, 6.495, z, 0.7, h, [[0, -0.5], [0.4, -0.5], [0.5, 0], [0.2, 0.4], [0.3, 0.5], [0, 0.5]], c, 'Metal', name='Vase')
    ax, az = ox - 4.6, 2.4                                                     # his armchair, looking at the frame; a side table
    B((3.2, 1.3, 3.0), (ax, 1.15, az), (88, 116, 96), 'Fabric', name='Armchair'); B((3.2, 3.4, 0.9), (ax, 2.5, az - 1.4), (88, 116, 96), 'Fabric', name='ChairBack'); [B((0.8, 1.6, 3.0), (ax + s * 1.5, 2.0, az), (76, 102, 84), 'Fabric', name='ChairArm') for s in (-1, 1)]; K.add('Ball', (2.3, 0.6, 2.2), (ax, 1.9, az + 0.2), (106, 134, 112), 'Fabric', name='Cushion')
    K.vcyl(ax - 2.9, F, az, 2.4, 0.26, WAL, 'Wood', name='TableLeg'); K.vcyl(ax - 2.9, 2.6, az, 0.16, 1.9, OAK, 'Wood', name='SideTable'); K.vcyl(ox - 0.6, F + 0.02, 1.0, 0.05, 7.0, (150, 60, 56), 'Fabric', name='RoundRug'); K.vcyl(ox - 0.6, F + 0.05, 1.0, 0.04, 5.6, (214, 180, 120), 'Fabric', name='RoundRugIn')
    B((3.0, 7.0, 1.4), (ox - 7.0, F + 3.5, 7.1), WAL, 'Wood', name='BookCase')
    for r in range(4):
        B((2.7, 1.3, 0.3), (ox - 7.0, 1.2 + 1.6 * r, 6.44), (60, 40, 30), name='ShelfDark')
        for k in range(8): c = [(150, 60, 56), (70, 104, 140), (200, 160, 80), (90, 130, 96), (120, 80, 120)][(k * 3 + r) % 5]; h = 0.9 + 0.1 * ((k + r) % 4); B((0.28, h, 0.6), (ox - 8.1 + 0.32 * k, 0.62 + 1.6 * r + h / 2, 6.36), c, name='Book')
    # the garden outside his window: Ren stands in the snow. The wall is his green house, a thick lip of snow over the window
    for r in range(12):
        y = 0.45 + 0.9 * r
        for a, b in ([(ox - 12, ox - 4.3), (ox + 4.3, ox + 12)] if 2.1 < y < 7.9 else [(ox - 12, ox + 12)]): B((b - a + 0.03 * (r % 4), 0.98, 0.14), ((a + b) / 2, y, -Z - 0.52 + 0.03 * (r % 2)), [v * (0.95 + 0.03 * (r % 3)) for v in (112, 128, 100)], 'Wood', rot=(5, 0, 0), name='Siding')
    for k in range(11): K.add('Ball', (2.7, 1.0 + 0.3 * (k % 3), 2.2), (ox - 11.5 + 2.3 * k, 10.7, -Z - 1.0), SNOW, 'Snow', name='EaveSnow')
    for k in range(38): h = 0.4 + 0.9 * abs(sin(k * 1.9)); K.add('Cone', (h, 0.2, 0.2), (ox - 11.4 + 0.62 * k, 10.3 - h / 2, -Z - 1.5), ICE, 'ClearIce', rot=(0, 0, -90), name='Icicle', transp=0.5, noShadow=True)
    B((8.8, 0.3, 0.9), (ox, 2.25, -Z - 0.7), (150, 112, 82), 'Wood', name='WindowBoard'); K.add('Ball', (8.8, 0.5, 1.0), (ox, 2.44, -Z - 0.8), SNOW, 'Snow', name='SillSnow')
    ground([ox - 40, ox + 40, -60, -8.6], 0.5, flat=[(ox, -11, 4)], seed_=9); [heap(ox + x, z, s, 0, 0) for x, z, s in ((-7, -9.6, 1.0), (7.4, -9.8, 1.1), (-8, -16, 1.5), (9, -17, 1.4), (0, -20, 1.5))]; fence(K, cap, ox - 20, ox + 20, -16.6, (150, 112, 82))
    for x, z, s in ((-12, -22, 1.2), (13, -24, 1.3), (-2, -30, 1.5), (22, -32, 1.6), (-24, -34, 1.6)): pine(ox + x, z, s)
    for x, z, s in ((50, 20, 1.2), (62, 24, 1.4), (72, 20, 1.2), (57, 32, 1.6)): pine(x, z, s)
    ground([30, 92, 7.8, 60], 0.6, seed_=12)
    finish(K, 0.34, [(-0.1, -5.7, 2.5, 1.0), (0.4, -2.6, 1.7, 0.8), (61.6, 6.4, 1.5, 0.9), (127.6, 0.0, 1.9, 1.0), (121.0, -7.2, 1.3, 0.8)], [(-7, -7.6, 7, 7.6), (52.4, -7.6, 67.6, 7.6), (110.4, -8.5, 129.6, 8.6)])


def s15_lamp(K, x, y0, z, c=(255, 214, 150)):
    from house import lamp
    B, L, *_ = tools(K); lamp(K, B, L, x, y0, z, c, i=6, r=11, h=1.8)


def wild():
    K, R, heap, cap, ground, pine, oak = snowkit('hug_wild', 19, (900, 900)); B, L, wall_x, wall_z, siding, picture = tools(K)
    # ---- THE LAKE
    ground([-60, 34, -50, 50], 1.1, flat=[(0, 0, 23)], y=-0.3, seed_=3); hx, hz = HOLE; import numpy as np
    for ring_, (r0, r1) in enumerate(((3.4, 9.0), (9.0, 15.5), (15.5, 23.0))):                                                       # the ice is a ring of plates: the hole is really open
        n = 12 + 6 * ring_
        for k in range(n):
            a0 = k * math.tau / n; r = (r0 + r1) / 2; w = 2 * r1 * math.tan(math.pi / n) + 0.05; B((r1 - r0 + 0.06, 0.4, w), (hx + r * cos(a0), 0.0 + 0.005 * (k % 3) + 0.018 * ring_, hz + r * sin(a0)), [v * (0.97 + 0.015 * (k % 3)) for v in ICE], 'Ice', rot=(0, -math.degrees(a0), 0), name='LakeIce', flat=True)
    K.pool(hx, hz, 8.0, -0.06)
    for k in range(18): a = k * math.tau / 18; K.add('Ball', (1.5, 0.6 + 0.2 * (k % 3), 1.0), (hx + 3.7 * cos(a), 0.28, hz + 3.7 * sin(a)), SNOW, 'Snow', rot=(0, 90 - math.degrees(a), 0), name='HoleRim')
    for k in range(7): a = k * 0.9 + 0.4; B((1.5 + 0.4 * (k % 2), 0.22, 1.0), (hx + 1.9 * cos(a) * (0.6 + 0.4 * (k % 2)), 0.06, hz + 2.2 * sin(a)), ICE, 'ClearIce', rot=(3, 50 * k, 2), name='Floe', flat=True, transp=0.5) if k in (0, 3, 5) else None
    for s in (-1, 1): K.vcyl(hx + 3.9 + 0.0, 0.1, hz + s * 0.7, 3.4, 0.16, STEEL, 'Metal', name='Ladder')
    for y in (0.8, 1.7, 2.6): K.add('Cylinder', (1.4, 0.14, 0.14), (hx + 3.9, y, hz), STEEL, 'Metal', rot=(0, 90, 0), name='Rung')
    B((3.2, 2.2, 0.2), (hx - 6.4, 3.0, hz + 5.4), (214, 60, 56), 'Wood', rot=(0, 20, 0), name='SwimSign'); K.vcyl(hx - 6.4, 0.2, hz + 5.5, 2.4, 0.3, WAL, 'Wood', name='SignPost'); B((3.0, 2.0, 0.01), (hx - 6.4 + 0.115 * sin(rad(-20)), 3.0, hz + 5.4 - 0.115 * cos(rad(20))), (214, 60, 56), rot=(0, 20, 0), name='SignText', transp=1, noShadow=True, text={'text': 'SWIMMING\nJAN - DEC', 'color': [255, 250, 240], 'bg': None, 'size': 110, 'res': 512})
    for i in range(24): a = i * math.tau / 24; heap(25 * cos(a), 25 * sin(a), 1.5 + 0.3 * (i % 3), -0.2, -math.degrees(a) + 90, 1.8)
    for i in range(20): a = i * math.tau / 20 + 0.1; q = 33 + 5 * (i % 3); pine(q * cos(a) - 4, q * sin(a), 1.2 + 0.25 * (i % 4), 0.2) if q * cos(a) < 28 else None
    # ---- THE SLED HILL: steps of snow, smooth on top
    ox = 70.0
    for k in range(48):
        z = -14 + k; h = 14 * (0.5 - 0.5 * cos(math.pi * min(1, max(0, (z + 10) / 40)))); B((26, 0.9, 1.5), (ox, h - 0.41, z), SNOW, 'Snow', rot=(-math.degrees(math.atan(14 * math.pi / 80 * sin(math.pi * min(1, max(0, (z + 10) / 40))))), 0, 0), name='Hill', flat=True)
    ground([36, 104, -60, -10], 0.8, flat=[(70, -22, 9)], y=-0.1, seed_=5); B((26, 14, 14), (ox, 7 - 0.4, 40), SNOW, 'Snow', name='HillBack', flat=True)
    for s in (-1, 1):
        for k in range(9): z = -10 + 5.4 * k; h = 14 * (0.5 - 0.5 * cos(math.pi * min(1, max(0, (z + 10) / 40)))); heap(ox + s * 13, z, 1.7, h - 0.5, 90, 2.4); K.add('Ball', (12, h * 1.7 + 3, 8), (ox + s * 17, h * 0.3 - 0.6, z), SNOW, 'Snow', name='HillSide'); pine(ox + s * (19 + 3 * (k % 2)), z, 1.0 + 0.15 * (k % 3), h * 0.6)
    for x in range(-2, 3): pine(ox + x * 7, 47, 1.3, 13.4)
    # ---- FORTY YEARS AGO: a clearing in the forest, the biggest pine of all
    oz = 300.0; ground([-60, 60, oz - 60, oz + 60], 1.3, flat=[(0, oz, 4.5)], y=0.03, seed_=8); px, pz = OLDPINE; pine(px, pz, 2.6)
    for i in range(34):
        a = i * 2.399; q = 15 + 1.15 * i; x, z = q * cos(a), oz + q * sin(a)
        if abs(x) < 6 and z < oz: continue
        pine(x, z, 1.3 + 0.35 * (i % 4)) if i % 4 else oak(x, z, 1.1)
    for i in range(16): a = i * 0.393 + 0.2; heap(9.5 * cos(a), oz + 9.5 * sin(a), 1.3 + 0.3 * (i % 3), 0.0, None, 1.6) if not (abs(9.5 * cos(a)) < 5 and sin(a) < 0) else None
    K.add('Cylinder', (7.0, 1.5, 1.4), (-4.6, 0.7, oz + 3.4), (96, 70, 52), 'Wood', rot=(0, 24, 0), name='FallenLog'); K.add('Ball', (7.0, 0.7, 1.7), (-4.6, 1.5, oz + 3.4), SNOW, 'Snow', rot=(0, 24, 0), name='LogSnow')
    K.particles.append({'type': 'dust', 'at': [0, 6, 0], 'far': 400, 'field': [34, 16, 34], 'n': 130, 'vel': [0.25, -0.5, 0.1], 'size': [0.05, 0.05], 'cols': [[1, 1, 1], [0.9, 0.96, 1]], 'op': 0.6})
    finish(K)


def school():
    K, R, heap, cap, ground, pine, oak = snowkit('hug_school', 20); kt = s16.kit(K); B, L, wall_x, wall_z, sign, pic, pendant, tiles, win = kt
    ground([-90, 90, -70, 60], 0.8, flat=[(0, -4, 9)], lanes=[(-90, -20, 90, -20, 6), (0, -20, 0, 14, 4.6)], seed_=2); B((180, 0.12, 11), (0, 0.1, -20), (196, 206, 222), 'Snow', name='Road', flat=True); B((8.6, 0.24, 28), (0, 0.08, -0.6), (196, 200, 212), 'Concrete', name='Path', flat=True)
    BR, Z = (190, 104, 82), 16.0; wins = [(x - 2.4, x + 2.4, 3.4, 9.4) for x in (-30, -22, -14, 14, 22, 30)]; dr = (-4.0, 4.0, 0.0, 9.4)
    wall_x(-36, 36, 0, 15, Z, 0.8, BR, 'Brick', wins + [dr], name='SchoolWall'); wall_x(-36, 36, 0, 1.6, Z - 0.1, 0.9, (170, 164, 158), 'Concrete', [dr], name='SchoolBase'); B((73, 1.0, 1.6), (0, 15.3, Z), WHITE, name='Cornice'); B((74, 1.0, 2.6), (0, 16.2, Z), SNOW, 'Snow', name='CorniceSnow')
    for s in (-1, 1): wall_z(Z, Z + 26, 0, 15, s * 36, 0.8, BR, 'Brick', name='SchoolWall')
    B((72, 0.6, 26), (0, 14.8, Z + 13), SNOW, 'Snow', name='SchoolRoof')
    for a, b, p, q in wins: win((a + b) / 2, (p + q) / 2, Z, b - a, q - p, 0, nx=2, ny=3); B((b - a, q - p, 0.1), ((a + b) / 2, (p + q) / 2, Z + 0.7), (255, 224, 170), 'Neon', name='ClassLight', noShadow=True); K.add('Ball', (b - a + 1.0, 0.6, 1.2), ((a + b) / 2, p - 0.05, Z - 0.6), SNOW, 'Snow', name='SillSnow')
    for s in (-1, 1):
        B((3.8, 9.2, 0.24), (s * 2.0, 4.7, Z + 0.3), (54, 104, 150), name='SchoolDoor'); B((2.4, 4.0, 0.3), (s * 2.0, 6.4, Z + 0.28), (255, 226, 180), 'Neon', name='DoorPane', noShadow=True); B((2.4, 4.0, 0.06), (s * 2.0, 6.4, Z + 0.05), (224, 236, 246), 'FrostGlass', name='DoorGlass', transp=0.85, noShadow=True); K.vcyl(s * 0.5, 3.6, Z + 0.05, 1.4, 0.16, STEEL, 'Metal', name='PullBar'); K.vcyl(s * 5.6, 0.2, Z - 3.2, 10.6, 1.0, WHITE, name='Column'); cap(s * 5.6, 0.4, Z - 3.2, 1.0, 0.7)
    B((14.4, 1.0, 5.4), (0, 11.2, Z - 2.4), WHITE, name='Porch'); K.add('Ball', (15.4, 1.5, 6.5), (0, 11.75, Z - 2.4), SNOW, 'Snow', name='PorchSnow'); sign('SUNNY HILL SCHOOL', 0, 13.7, Z - 0.6, 13.0, 1.7, 0, (250, 246, 230), (54, 84, 120), 120, res=1024)
    for k in range(3): B((13 - 1.2 * k, 0.3, 5.4 - 1.1 * k), (0, 0.15 + 0.28 * k, Z - 2.3 + 0.5 * k), (190, 188, 190), 'Concrete', name='SchoolStep', flat=True)
    for k in range(30): h = 0.4 + 0.9 * abs(sin(k * 1.7)); K.add('Cone', (h, 0.2, 0.2), (-7 + k * 0.48, 10.7 - h / 2, Z - 5.0), ICE, 'ClearIce', rot=(0, 0, -90), name='Icicle', transp=0.5, noShadow=True)
    K.vcyl(-13, 0, 4, 17, 0.36, STEEL, 'Metal', name='FlagPole'); [B((1.6, 2.6, 0.1), (-11.9 + 1.5 * k, 15.0 - 0.1 * k, 4 + 0.24 * sin(k * 1.4)), (206, 50, 56) if k % 2 else (250, 246, 236), 'Fabric', rot=(0, 18 * cos(k * 1.4), 0), name='Flag') for k in range(3)]
    # the yellow bus
    bx, bz = 19.0, -19.6; Y = (250, 190, 50)
    B((20, 6.4, 7.0), (bx, 5.0, bz), Y, 'Metal', name='Bus'); B((5.0, 3.6, 6.6), (bx - 12.2, 3.6, bz), Y, 'Metal', name='BusHood'); B((20.3, 0.5, 7.2), (bx, 3.6, bz), (40, 40, 46), name='BusStripe'); B((20.6, 0.9, 7.4), (bx, 8.6, bz), SNOW, 'Snow', name='BusSnow'); B((3.4, 0.5, 6.4), (bx - 12.6, 5.6, bz), SNOW, 'Snow', name='BusSnow')
    for k in range(6): B((2.5, 2.1, 7.1), (bx - 7.6 + 3.1 * k, 6.4, bz), (90, 120, 150), 'SmoothPlastic', name='BusWindow')
    for x in (bx - 11.6, bx + 6.4):
        for s in (-1, 1): K.add('Cylinder', (0.9, 3.0, 3.0), (x, 1.5, bz + s * 3.3), (40, 40, 46), rot=(0, 90, 0), name='BusWheel'); K.add('Cylinder', (1.0, 1.3, 1.3), (x, 1.5, bz + s * 3.34), STEEL, 'Metal', rot=(0, 90, 0), name='Hub')
    sign('SCHOOL BUS', bx, 8.05, bz + 3.62, 8.0, 0.8, 180, (40, 40, 46), Y, 130, res=768)
    for x in range(-60, 61, 6):
        if abs(x) > 7: heap(x, -12.6, 1.1, 0, 0, 1.3)
        heap(x, -27.6, 1.2, 0, 0, 1.4)
        if abs(x) > 9: heap(x, Z - 1.6, 0.9, 0, 0, 1.1)
    for x, z, s in ((-24, 3, 1.2), (26, 2, 1.1), (-40, -6, 1.5), (42, -4, 1.5), (-30, -36, 1.6), (0, -40, 1.7), (30, -38, 1.6), (-14, -42, 1.8), (15, -44, 1.8), (56, 10, 1.6), (-56, 10, 1.6), (50, -36, 1.7), (-50, -36, 1.7)): pine(x, z, s)
    K.lamp(-9.4, -10.6, y=0.1, i=14, r=22); K.lamp(9.4, -10.6, y=0.1, i=14, r=22)
    K.particles.append({'type': 'dust', 'at': [0, 6, 0], 'far': 400, 'field': [34, 16, 34], 'n': 130, 'vel': [0.25, -0.5, 0.1], 'size': [0.05, 0.05], 'cols': [[1, 1, 1], [0.9, 0.96, 1]], 'op': 0.6}); finish(K)


ALL = {'street': street, 'inside': inside, 'wild': wild, 'school': school}
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
