"""Series 117, Part 2 places, added to the 'academy' map by gen_map_academy.py: build(globals()).
Floor tops y 0.2 like everywhere else. Rooms with REAL window openings: use the light presets 'hallday' / 'hallmoon' (sun / moon from +X).

  HALLWAY    HW = -300: x -7.5..7.5, z -34..34, vault to y 17.4. Bays every 8.5 (centres z -29.75 .. 29.75). +X side: tall windows. -X side: classroom
             doors (bays 1, 3, 6), the notice board (bay 2), a suit of armour (bays 0, 7), and a dark side passage (bay 5, z 12.75: Kai watches from there).
  CLASSROOM  CX = -385: x -15..15, z -15..15, H 13. Blackboard on +Z. Desks x (-8.5, 0, 8.5), z (5, -1, -7); seats 2.4 behind (sit h = 0, yaw 180).
             Mr Sable's doorway: back wall, x = +7. Windows on +X.
  TOWER      TW = -470: round, r 18, H 34. Forbidden archive behind the gate on +Z (gate prop at z 17.9), book pedestal at (TW, 24.6), top y 3.6.
             Way out on -Z (door prop at z -17.6). Stone stairs up the -X side, angle 205..325 deg, r 13.9..17.8; step(a) = floor height there.
  ALTAR      AL = (-670, -14), inside the star sky: a ruined Destruction altar on a black cliff, top y 1.4 (h 1.2). Look +Z: its Sovereign fills the sky.
"""
import math
import random

HW, CX, TW, AL = -300.0, -385.0, -470.0, (-670.0, -14.0)
A = '/stories/13_series117_part2/assets/'


def stair_h(a):
    """top of the tower stairs at angle a (205..325 deg)"""
    return 0.2 + 0.42 * (int((a - 205) // 4.6) + 1)


def build(g):
    R = random.Random(2117)
    add, vcyl, banner, torch, candle, hoop, floor_mark, wall_mark, crystal = (g[k] for k in ('add', 'vcyl', 'banner', 'torch', 'candle', 'hoop', 'floor_mark', 'wall_mark', 'crystal'))
    AMBIENT, SPIN, PCOL = g['AMBIENT'], g['SPIN'], g['PCOL']
    STONE, STONE_D, STONE_L, GOLD, WOOD, WOOD_D = g['STONE'], g['STONE_D'], g['STONE_L'], g['GOLD'], g['WOOD'], g['WOOD_D']
    P6 = g['PATHS6']
    BRASS, IRON, STEEL = (196, 150, 70), (46, 44, 50), (176, 182, 194)
    sin, cos, rad = math.sin, math.cos, math.radians
    FOL = []

    def lathe(x, y0, z, d, h, prof, color, mat='SmoothPlastic', name='Turned', **kw):
        return add('Lathe', (d, h, d), (x, y0 + h / 2, z), color, mat, name=name, profile=prof, **kw)

    def plant(x, z, h=3.4, pot=(150, 92, 66), y0=0.2, s=1.0):
        lathe(x, y0, z, 1.5 * s, 1.4 * s, [[0, -0.5], [0.34, -0.5], [0.46, 0.3], [0.5, 0.32], [0.5, 0.5], [0, 0.4]], pot, 'Concrete', 'PlantPot')
        vcyl(x, y0 + 1.22 * s, z, 0.1 * s, 1.28 * s, (70, 48, 36), 'Sand', name='PlantSoil')
        lv = []
        for k in range(17):
            a, u = k * 2.399963, k / 16
            L = (h - 1.1 * s) * (1.12 - 0.42 * u) * R.uniform(0.92, 1.08)
            lv.append([round(x + sin(a) * 0.12 * s, 3), round(y0 + 1.22 * s, 3), round(z + cos(a) * 0.12 * s, 3), round(math.degrees(a), 1), round(2 + 44 * u, 1), round(L, 3), round(L * 0.24 + 0.1 * s, 3), [(70, 138, 72), (92, 160, 82), (58, 120, 66)][k % 3]])
        FOL.append({'kind': 'bouquet', 'leaves': lv})

    def books(x, y, z, yaw, L, hmax, pal, name='Book2', depth=1.0, gap=0.1):
        """a row of standing books along the local X of yaw, spines toward the local -Z; some lean, some gaps"""
        a, u = rad(yaw), -L / 2
        while u < L / 2 - 0.3:
            w, h = R.uniform(0.2, 0.52), hmax * R.uniform(0.62, 0.96)
            if R.random() < gap:
                u += R.uniform(0.3, 0.9); continue
            if u + w > L / 2:
                break
            c = R.choice(pal); d = depth * R.uniform(0.8, 1.0); lean = R.choice((0, 0, 0, 0, 0, 7, -6))
            px, off = u + w / 2, (depth - d) / 2
            p = (x + cos(a) * px + sin(a) * off, y + h / 2 + (0.03 if lean else 0), z - sin(a) * px + cos(a) * off)
            add('Block', (w - 0.02, h, d), p, c, 'Leather', rot=(0, yaw, lean), name=name)
            if R.random() < 0.6 and not lean:
                for q in (0.24, 0.74):
                    add('Block', (w + 0.012, 0.05, d + 0.05), (p[0], y + h * q, p[2]), GOLD, 'Metal', rot=(0, yaw, 0), name=name + 'Band')
            u += w + (0.16 if lean else 0.0)

    OLD = [(128, 66, 52), (92, 76, 110), (72, 96, 90), (150, 112, 64), (112, 50, 66), (84, 76, 72)]
    NEW = [(128, 40, 40), (44, 74, 138), (52, 104, 66), (150, 112, 44), (84, 52, 116), (62, 62, 74), (140, 84, 50), (206, 190, 154)]

    def lattice(cx, y0, cz, w, h, axis, top=True):
        """a tall leaded window set in a real opening: stone reveal outside this function; bars throw shadows, the glass doesn't. axis 'x' = the wall runs along Z"""
        S = (lambda a, b, c: (c, b, a)) if axis == 'x' else (lambda a, b, c: (a, b, c))       # (along the wall, up, through)
        at = (lambda u, v: (cx, y0 + v, cz + u)) if axis == 'x' else (lambda u, v: (cx + u, y0 + v, cz))
        FR = (62, 48, 38)
        for u in (-w / 2 + 0.12, 0, w / 2 - 0.12):
            add('Block', S(0.24 if u else 0.18, h, 0.26), at(u, h / 2), FR, 'Wood', name='WinPost')
        n = round(h / 1.5)
        for k in range(n + 1):
            add('Block', S(w - 0.3, 0.2 if k in (0, n) else 0.11, 0.22), at(0, 0.1 + (h - 0.2) * k / n), FR, 'Wood', name='WinBar')
        for u in (-w / 4, w / 4):
            add('Block', S(0.06, h - 0.3, 0.1), at(u, h / 2), IRON, 'Metal', name='WinLead')
        add('Block', S(w - 0.2, h - 0.2, 0.05), at(0, h / 2), (236, 244, 252), 'Glass', name='WinPane', transp=0.86, noShadow=True)

    def armour(x, z, yaw, spear=1):
        """a suit of armour standing guard on a plinth"""
        a = rad(yaw)
        W_ = lambda u, v, w: (x + cos(a) * u + sin(a) * w, v, z - sin(a) * u + cos(a) * w)              # local (right, up, back)
        add('Block', (3.0, 0.7, 2.6), (x, 0.55, z), STONE_L, 'Cobblestone', rot=(0, yaw, 0), name='ArmourPlinth')
        add('Block', (2.6, 0.2, 2.2), (x, 1.0, z), GOLD, 'Metal', rot=(0, yaw, 0), name='ArmourPlinthTop')
        for s in (-1, 1):
            add('Block', (0.7, 0.36, 1.2), W_(s * 0.45, 1.28, -0.15), STEEL, 'Metal', rot=(0, yaw, 0), name='ArmBoot')
            p = W_(s * 0.45, 0, 0)
            lathe(p[0], 1.4, p[2], 0.8, 1.9, [[0, -0.5], [0.36, -0.5], [0.5, -0.2], [0.4, 0.02], [0.52, 0.1], [0.42, 0.2], [0.5, 0.5], [0, 0.5]], STEEL, 'Metal', 'ArmLeg')
            p = W_(s * 1.05, 0, 0)
            add('Ball', (0.9, 0.75, 1.0), (p[0], 5.1, p[2]), STEEL, 'Metal', rot=(0, yaw, s * -14), name='ArmPauldron')
            lathe(p[0], 3.3, p[2], 0.6, 1.7, [[0, -0.5], [0.5, -0.5], [0.42, -0.1], [0.54, 0.0], [0.42, 0.1], [0.46, 0.5], [0, 0.5]], STEEL, 'Metal', 'ArmArm')
            add('Ball', (0.6, 0.6, 0.6), (p[0], 3.2, p[2]), (120, 126, 138), 'Metal', name='ArmGlove')
        lathe(x, 3.2, z, 1.9, 2.1, [[0, -0.5], [0.42, -0.5], [0.36, -0.3], [0.5, 0.12], [0.46, 0.36], [0.24, 0.5], [0, 0.5]], STEEL, 'Metal', 'ArmBreast')
        p = W_(0, 0, -0.93)
        add('Block', (0.12, 1.4, 0.12), (p[0], 4.4, p[2]), GOLD, 'Metal', rot=(8, yaw, 0), name='ArmRidge')
        lathe(x, 5.25, z, 1.15, 1.5, [[0, -0.5], [0.4, -0.5], [0.5, -0.3], [0.5, 0.1], [0.36, 0.38], [0.1, 0.5], [0, 0.5]], STEEL, 'Metal', 'ArmHelm')
        p = W_(0, 0, -0.55)
        add('Block', (0.9, 0.1, 0.16), (p[0], 6.12, p[2]), (16, 16, 20), rot=(0, yaw, 0), name='ArmVisor')
        for k in range(5):
            p = W_(0, 0, -0.2 + k * 0.2)
            add('Ball', (0.24, 0.7 - 0.07 * k, 0.36), (p[0], 6.95 - 0.09 * k * k, p[2]), (150, 34, 40), 'Fabric', rot=(0, yaw, 0), name='ArmPlume')
        p = W_(spear * 1.12, 0, -0.42)
        vcyl(p[0], 1.1, p[2], 7.0, 0.16, WOOD_D, 'Wood', name='ArmSpear')
        lathe(p[0], 8.05, p[2], 0.44, 1.2, [[0, -0.5], [0.2, -0.5], [0.5, -0.24], [0.0, 0.5]], STEEL, 'Metal', 'ArmSpearTip')

    PS = g['PARTICLES']
    ps = lambda type_, at, **kw: PS.append({'type': type_, 'at': [round(v, 3) for v in at], **kw})
    DUST = [[1, 0.88, 0.62], [1, 0.95, 0.8]]

    def shaft(x, y, z, w, h):
        """dust floating in the beam of sunlight that slants in from a window on +X (sun direction of 'hallday')"""
        d = [-0.78, -0.6, -0.18]; n_ = math.sqrt(sum(v * v for v in d)); d = [v / n_ for v in d]
        L = (y - 0.2) / -d[1] + h * 0.5
        ps('dust', (x + d[0] * L * 0.5, y + d[1] * L * 0.5, z + d[2] * L * 0.5), box=[3.4, 2.6, w * 0.45], n=46, size=[0.045, 0.045], cols=DUST, far=46)

    # =================================================================================================== HALLWAY
    ZL, BAY = 34.0, 8.5
    bays = [-29.75 + BAY * k for k in range(8)]
    for i in range(5):                                                           # flagstones, three warm greys, laid in a broken pattern
        for k in range(23):
            c = ((196, 184, 164), (178, 166, 148), (206, 196, 178))[(i * 2 + k * 3 + (i * k) % 2) % 3]
            add('Block', (2.98, 0.4, 2.94), (HW - 6 + i * 3, 0.0 + 0.004 * ((i + k) % 3), -ZL + 1.48 + k * 2.96), c, 'Marble', name='HallFlag')
    add('Block', (16.6, 0.3, 70), (HW, -0.12, 0), (92, 84, 76), 'Concrete', name='HallGrout')
    add('Block', (4.4, 0.08, 62), (HW, 0.24, 0), (54, 42, 104), 'Fabric', name='HallRunner')
    for s in (-1, 1):
        add('Block', (0.3, 0.1, 62), (HW + s * 1.95, 0.24, 0), GOLD, 'Fabric', name='HallRunnerEdge')
        add('Block', (4.6, 0.09, 0.4), (HW, 0.24, s * 30.7), GOLD, 'Fabric', name='HallRunnerEnd')
    WT = 1.4                                                                    # wall thickness (deep window reveals)
    XW = HW + 7.5 + WT / 2                                                       # the window wall
    add('Block', (WT, 2.6, 2 * ZL), (XW, 1.5, 0), STONE, 'Cobblestone', name='HallWall')
    add('Block', (WT, 5.2, 2 * ZL), (XW, 13.4, 0), STONE, 'Cobblestone', name='HallWall')
    for k in range(9):
        w = 4.2 if 0 < k < 8 else 2.1
        add('Block', (WT, 8.0, w), (XW, 6.8, max(-ZL + 1.05, min(ZL - 1.05, -ZL + BAY * k))), STONE, 'Cobblestone', name='HallWall')
    for z in bays:                                                               # the windows: 4.3 wide, sill y 2.8, top y 10.8
        lattice(HW + 7.5 + WT * 0.62, 2.8, z, 4.3, 8.0, 'x')
        shaft(HW + 7.6, 6.9, z, 4.0, 7.6)
        add('Block', (WT + 0.5, 0.3, 4.9), (XW - 0.3, 2.86, z), STONE_L, 'Marble', name='HallSill')
        for s in (-1, 1):                                                         # pale stone dressing round the opening, pointed at the top
            add('Block', (0.3, 8.2, 0.5), (HW + 7.42, 6.9, z + s * 2.4), STONE_L, 'Marble', name='HallReveal')
            add('Wedge', (0.5, 2.4, 2.2), (HW + 7.75, 9.62, z + s * 1.05), STONE_L, 'Marble', rot=(0, 0 if s > 0 else 180, 180), name='HallArch')
    for z in (-21.25, 4.25, 21.25):                                              # window seats with cushions
        add('Block', (1.7, 1.5, 5.6), (HW + 6.6, 0.95, z), WOOD_D, 'Wood', name='WindowSeat')
        add('Block', (1.8, 0.2, 5.8), (HW + 6.55, 1.8, z), WOOD, 'WoodPlanks', name='WindowSeatTop')
        for s in (-1, 1):
            add('Block', (1.5, 0.35, 2.5), (HW + 6.5, 2.07, z + s * 1.35), (90, 58, 130) if s > 0 else (60, 76, 140), 'Fabric', name='SeatCushion')
    XD = HW - 7.5 - 0.4                                                          # the door wall, with a real opening for the side passage in bay 5
    z0, z1 = 12.75 - 2.4, 12.75 + 2.4
    add('Block', (0.8, 15.8, z0 + ZL), (XD, 8.1, (z0 - ZL) / 2), STONE, 'Cobblestone', name='HallWallD')
    add('Block', (0.8, 15.8, ZL - z1), (XD, 8.1, (z1 + ZL) / 2), STONE, 'Cobblestone', name='HallWallD')
    add('Block', (0.8, 6.8, 4.8), (XD, 12.6, 12.75), STONE, 'Cobblestone', name='HallWallD')
    for s in (-1, 1):                                                             # the passage: 6 deep, dark, a barred window of dim light at its end
        add('Block', (0.5, 9.2, 0.7), (HW - 7.38, 4.8, 12.75 + s * 2.35), STONE_L, 'Marble', name='PassJamb')
        add('Block', (6.0, 9.2, 0.6), (XD - 3.4, 4.8, 12.75 + s * 2.7), STONE_D, 'Cobblestone', name='PassWall')
    add('Block', (0.5, 0.8, 5.4), (HW - 7.36, 9.5, 12.75), STONE_L, 'Marble', name='PassLintel')
    add('Block', (6.4, 0.6, 6.0), (XD - 3.4, 9.7, 12.75), STONE_D, 'Cobblestone', name='PassRoof', flat=True)
    add('Block', (7.2, 0.4, 5.6), (XD - 3.1, -0.012, 12.75), (120, 112, 104), 'Marble', name='PassFloor')
    add('Block', (0.6, 9.2, 6.0), (XD - 6.6, 4.8, 12.75), STONE_D, 'Cobblestone', name='PassBack')
    candle(XD - 5.6, 4.02, 12.75, h=0.7, d=0.26, name='PassCandle')
    add('Block', (1.2, 0.3, 1.6), (XD - 5.8, 3.87, 12.75), WOOD_D, 'Wood', name='PassLedge')
    for k, z in enumerate((bays[1], bays[3], bays[6])):                          # classroom doors: oak, iron straps, a ring, the Path's plaque over the arch
        pth = ('erudition', 'destruction', 'harmony')[k]
        x = HW - 7.5
        add('Block', (0.5, 8.0, 5.0), (x + 0.12, 4.2, z), STONE_L, 'Marble', name='DoorFrame')
        add('Cylinder', (0.5, 5.0, 5.0), (x + 0.12, 8.2, z), STONE_L, 'Marble', name='DoorFrameArch')
        add('Block', (0.3, 7.6, 4.0), (x + 0.34, 4.0, z), (104, 66, 40), 'WoodPlanks', rot=(0, 0, 0), name='HallDoor')
        add('Cylinder', (0.3, 4.0, 4.0), (x + 0.34, 7.8, z), (104, 66, 40), 'WoodPlanks', name='HallDoorArch')
        for y in (1.6, 4.4, 7.2):
            add('Block', (0.1, 0.36, 3.7), (x + 0.52, y, z), IRON, 'Metal', name='DoorStrap')
            for q in range(5):
                add('Ball', (0.16, 0.2, 0.2), (x + 0.58, y, z - 1.5 + q * 0.75), IRON, 'Metal', name='DoorStud')
        add('Torus', (0.62, 0.62, 0.5), (x + 0.6, 4.0, z + 1.35), BRASS, 'Metal', rot=(0, 90, 0), name='DoorRing', tube=0.12)
        add('Block', (0.3, 2.3, 2.3), (x + 0.2, 12.3, z), GOLD, 'Metal', name='DoorPlaque')
        wall_mark(x + 0.38, 12.3, z, 2.0, pth, yaw=270, glow=0.6, name='DoorPlaqueMark')
    z = bays[2]                                                                  # the notice board
    x = HW - 7.5
    add('Block', (0.24, 4.6, 6.0), (x + 0.12, 5.6, z), WOOD_D, 'Wood', name='NoticeFrame')
    add('Block', (0.1, 4.0, 5.4), (x + 0.28, 5.6, z), (176, 132, 84), 'Burlap', name='NoticeCork')
    for k, (u, v, s_, r_) in enumerate(((-1.75, 0.55, 1.5, 4), (0.05, 0.7, 1.45, -5), (1.75, 0.5, 1.4, 3), (0.3, -1.15, 1.2, 7))):
        add('Block', (s_, s_ * 1.28, 0.04), (x + 0.35 + 0.012 * k, 5.6 + v, z + u), (244, 234, 208), rot=(0, 270, r_), name='Notice', text={'text': '', 'bg': [244, 234, 208], 'image': f'{A}notice{k}.jpg'})
        add('Ball', (0.13, 0.13, 0.13), (x + 0.41 + 0.012 * k, 5.6 + v + s_ * 0.55, z + u), (206, 50, 50), 'SmoothPlastic', name='NoticePin')
    armour(HW - 5.7, bays[0], 270); armour(HW - 5.7, bays[7], 270, spear=-1)
    plant(HW - 6.2, bays[4] + 1.6, 4.6, s=1.15); plant(HW + 6.3, bays[0] + 2.6, 4.0); plant(HW + 6.3, bays[6] - 4.2, 4.2)
    ARC = [(7.5, 11.0), (7.25, 12.6), (6.5, 14.0), (5.2, 15.3), (3.2, 16.5), (0.0, 17.4)]     # the pointed vault: long panels between nine carved ribs
    for s in (-1, 1):
        for k, ((x0, y0), (x1, y1)) in enumerate(zip(ARC, ARC[1:])):
            L, an = math.hypot(x1 - x0, y1 - y0), math.degrees(math.atan2(y1 - y0, (x1 - x0) * s))
            nx, ny = (y1 - y0) / L, -(x1 - x0) / L                                # outward
            add('Block', (L + 0.5, 0.6, 2 * ZL + 1.4), (HW + s * ((x0 + x1) / 2 + nx * 0.5), (y0 + y1) / 2 + ny * 0.5 + 0.12, 0), (226, 216, 198), 'SmoothPlastic', rot=(0, 0, an), name='HallVault')
            for q in range(9):
                add('Block', (L + 0.35, 0.8, 0.9 + 0.012 * (k % 2)), (HW + s * ((x0 + x1) / 2 - nx * 0.18), (y0 + y1) / 2 - ny * 0.18, max(-ZL + 0.45, min(ZL - 0.45, -ZL + BAY * q))), STONE_L, 'Marble', rot=(0, 0, an), name='HallRib')
        for q in range(9):                                                       # half columns under the ribs, with bases and carved caps
            zq = max(-ZL + 0.7, min(ZL - 0.7, -ZL + BAY * q))
            xx = HW + s * 7.2
            vcyl(xx, 1.4, zq, 9.2, 1.1, STONE_L, 'Marble', name='HallColumn')
            lathe(xx, 0.2, zq, 1.9, 1.3, [[0, -0.5], [0.5, -0.5], [0.5, -0.2], [0.42, -0.1], [0.44, 0.1], [0.32, 0.3], [0.3, 0.5], [0, 0.5]], STONE_L, 'Marble', 'HallColBase')
            lathe(xx, 10.4, zq, 1.9, 1.2, [[0, -0.5], [0.3, -0.5], [0.3, -0.3], [0.42, 0.1], [0.5, 0.2], [0.5, 0.5], [0, 0.5]], GOLD if q % 2 else STONE_L, 'Metal' if q % 2 else 'Marble', 'HallColCap')
    for q in (1, 3, 5, 7):                                                       # iron lanterns on chains from the ribs
        zq = -ZL + BAY * q
        add('Block', (0.09, 4.0, 0.09), (HW, 15.0, zq), IRON, 'Metal', name='HallChain')
        lathe(HW, 12.55, zq, 1.3, 0.5, [[0, -0.5], [0.5, -0.5], [0.4, 0.0], [0.08, 0.5], [0, 0.5]], IRON, 'Metal', 'HallLanternTop')
        for c in range(6):
            a = rad(c * 60)
            add('Block', (0.08, 1.5, 0.08), (HW + sin(a) * 0.5, 11.85, zq + cos(a) * 0.5), IRON, 'Metal', name='HallLanternBar')
        vcyl(HW, 11.0, zq, 0.14, 1.2, IRON, 'Metal', name='HallLanternFoot')
        vcyl(HW, 11.14, zq, 0.2, 0.34, (244, 236, 212), 'Wax', name='HallLanternCandle')
        add('Flame', (0.42, 0.9, 0.42), (HW, 11.78, zq), (255, 178, 84), 'Neon', name='HallLanternFlame', light={'color': [255, 188, 116], 'i': 15, 'r': 19, 'flicker': True})
    for s in (-1, 1):                                                             # the end walls: double doors under a round window with the academy's six marks
        add('Block', (16.6, 18.6, 0.8), (HW, 9.0, s * (ZL + 0.4)), STONE, 'Cobblestone', name='HallEnd')
        for d in (-1, 1):
            add('Block', (2.6, 8.4, 0.3), (HW + d * 1.33, 4.4, s * (ZL - 0.16)), (92, 58, 36), 'WoodPlanks', name='EndDoor')
            for y in (1.8, 4.4, 7.0):
                add('Block', (2.3, 0.34, 0.1), (HW + d * 1.33, y, s * (ZL - 0.34)), BRASS, 'Metal', name='EndDoorBand')
            add('Block', (0.7, 9.4, 0.7), (HW + d * 3.1, 4.9, s * (ZL - 0.3)), STONE_L, 'Marble', name='EndJamb')
        add('Block', (7.4, 0.9, 0.9), (HW, 9.9, s * (ZL - 0.3)), STONE_L, 'Marble', name='EndLintel')
        add('Cylinder', (0.3, 5.0, 5.0), (HW, 13.4, s * (ZL - 0.1)), (32, 30, 58), 'SmoothPlastic', rot=(0, 90, 0), name='EndRose')
        add('Torus', (4.6, 4.6, 3.0), (HW, 13.4, s * (ZL - 0.3)), GOLD, 'Metal', name='EndRoseRing', tube=0.05)
        for k, pth in enumerate(P6):
            a = rad(k * 60)
            wall_mark(HW + sin(a) * 1.5, 13.4 + cos(a) * 1.5, s * (ZL - 0.32), 1.3, pth, yaw=0 if s > 0 else 180, glow=0.9, name='EndRoseMark')
    for k, z in enumerate((bays[4], bays[7] - 5.2, bays[0] + 5.0)):               # Path banners between the doors
        banner(HW - 7.32, 9.4, z if k == 0 else (bays[7] - 4.25 if k == 1 else bays[0] + 4.25), 2.7, 3.9, ('preservation', 'abundance', 'hunt')[k], yaw=270, name='HallBanner')
    for z in (-26, -8, 9, 27):                                                    # trees outside the windows
        g['tree'](HW + 27 + 4 * sin(z), z, 1.5)

    # =================================================================================================== CLASSROOM
    W, D, H = 15.0, 15.0, 13.0
    for i in range(12):
        add('Block', (2.5, 0.4, 2 * D), (CX - 13.75 + i * 2.5, 0.003 * (i % 2), 0), ((150, 104, 66), (138, 94, 60), (160, 112, 72))[i % 3], 'WoodPlanks', name='ClassFloor')
    add('Block', (2 * W + 2.4, 1.0, 2 * D + 2), (CX, H + 0.5, 0), (222, 212, 194), 'SmoothPlastic', name='ClassCeiling')
    for k in range(5):
        add('Block', (2 * W, 0.8, 0.8), (CX, H - 0.2, -12 + k * 6), WOOD_D, 'Wood', name='ClassBeam')
    add('Block', (2 * W + 1.6, H, 0.8), (CX, 0.2 + H / 2, D + 0.4), (216, 204, 182), 'SmoothPlastic', name='ClassWallF')
    add('Block', (0.8, H, 2 * D), (CX - W - 0.4, 0.2 + H / 2, 0), (216, 204, 182), 'SmoothPlastic', name='ClassWallL')
    DX = CX + 7.0                                                                 # the doorway Mr Sable watches from (opening 4.4 wide, 8.6 high)
    add('Block', (DX - 2.2 - (CX - W), H, 0.8), ((DX - 2.2 + CX - W) / 2, 0.2 + H / 2, -D - 0.4), (216, 204, 182), 'SmoothPlastic', name='ClassWallB')
    add('Block', (CX + W - DX - 2.2, H, 0.8), ((DX + 2.2 + CX + W) / 2, 0.2 + H / 2, -D - 0.4), (216, 204, 182), 'SmoothPlastic', name='ClassWallB')
    add('Block', (4.4, H - 8.6, 0.8), (DX, 0.2 + 8.6 + (H - 8.6) / 2, -D - 0.4), (216, 204, 182), 'SmoothPlastic', name='ClassWallB')
    for s in (-1, 1):
        add('Block', (0.6, 8.9, 1.2), (DX + s * 2.4, 4.6, -D - 0.36), WOOD_D, 'Wood', name='ClassDoorJamb')
        add('Block', (0.5, 9.6, 7.8), (DX + s * 3.6, 4.8, -D - 4.5), STONE_D, 'Cobblestone', name='ClassLobbySide', flat=True)
    add('Block', (5.4, 0.7, 1.2), (DX, 9.2, -D - 0.36), WOOD_D, 'Wood', name='ClassDoorHead')
    add('Block', (7.6, 0.4, 8.3), (DX, -0.012, -D - 4.05), (128, 118, 108), 'Marble', name='ClassLobbyFloor')
    add('Block', (7.6, 9.4, 0.5), (DX, 4.7, -D - 7.9), STONE_D, 'Cobblestone', name='ClassLobbyBack', flat=True)
    add('Block', (7.8, 0.7, 8.0), (DX, 9.65, -D - 4.5), STONE_D, 'Cobblestone', name='ClassLobbyRoof', flat=True)
    add('Block', (0.24, 8.4, 4.0), (DX + 2.6, 4.4, -D - 2.9), (104, 66, 40), 'WoodPlanks', name='ClassDoorLeaf')            # the door stands open into the lobby
    XC = CX + W + 0.5                                                             # window wall: three tall windows
    add('Block', (1.0, 3.0, 2 * D), (XC, 1.7, 0), (216, 204, 182), 'SmoothPlastic', name='ClassWallW')
    add('Block', (1.0, 2.2, 2 * D), (XC, 12.1, 0), (216, 204, 182), 'SmoothPlastic', name='ClassWallW')
    for z, w in ((-13.4, 3.2), (-4.9, 3.8), (4.9, 3.8), (13.4, 3.2)):
        add('Block', (1.0, 7.8, w), (XC, 7.1, z), (216, 204, 182), 'SmoothPlastic', name='ClassWallW')
    for z in (-9.4, 0.0, 9.4):
        lattice(XC, 3.2, z, 5.6 if z else 6.0, 7.8, 'x')
        shaft(XC - 0.4, 7.0, z, 5.2, 7.4)
        add('Block', (1.5, 0.24, 6.2), (XC - 0.3, 3.22, z), WOOD_D, 'Wood', name='ClassSill')
    for y, t in ((2.0, 3.6),):                                                    # panelling
        add('Block', (2 * W, t, 0.2), (CX, y, D - 0.1), (112, 74, 46), 'WoodPlanks', name='ClassPanel')
        add('Block', (0.2, t, 2 * D - 0.5), (CX - W + 0.1, y, 0), (112, 74, 46), 'WoodPlanks', name='ClassPanel')
        add('Block', (DX - 2.8 - (CX - W), t, 0.2), ((DX - 2.8 + CX - W) / 2, y, -D + 0.1), (112, 74, 46), 'WoodPlanks', name='ClassPanel')
        add('Block', (CX + W - DX - 2.8, t, 0.2), ((DX + 2.8 + CX + W) / 2, y, -D + 0.1), (112, 74, 46), 'WoodPlanks', name='ClassPanel')
    add('Block', (15.4, 6.6, 0.3), (CX, 7.6, D - 0.2), WOOD_D, 'Wood', name='BoardFrame')                                  # the blackboard: the six Paths in chalk
    add('Block', (14.6, 5.84, 0.12), (CX, 7.6, D - 0.38), (38, 62, 54), name='ClassBoard', text={'text': '', 'bg': [38, 62, 54], 'image': A + 'blackboard.jpg', 'res': 1400})
    add('Block', (14.6, 0.2, 0.7), (CX, 4.5, D - 0.6), WOOD, 'Wood', name='ChalkTray')
    for k in range(6):
        add('Cylinder', (0.5, 0.12, 0.12), (CX - 5 + k * 0.8, 4.66, D - 0.7), ((250, 250, 246), (250, 200, 90), (240, 130, 130))[k % 3], rot=(0, 20 * k, 0), name='Chalk')
    add('Block', (0.9, 0.3, 0.4), (CX + 5, 4.75, D - 0.66), (70, 50, 40), 'Fabric', name='Eraser')
    tx, tz = CX - 8.6, 10.6                                                       # the teacher's desk, a globe, a stack of marking
    add('Block', (6.2, 0.35, 2.8), (tx, 3.4, tz), (92, 56, 36), 'Wood', name='TeacherTop')
    for s in (-1, 1):
        add('Block', (1.5, 3.0, 2.4), (tx + s * 2.2, 1.72, tz), (104, 64, 42), 'Wood', name='TeacherBox')
        for k in range(3):
            add('Block', (1.2, 0.8, 0.1), (tx + s * 2.2, 0.8 + k * 0.92, tz - 1.23), (120, 76, 50), 'Wood', name='TeacherDrawer')
            add('Ball', (0.16, 0.16, 0.16), (tx + s * 2.2, 0.8 + k * 0.92, tz - 1.32), BRASS, 'Metal', name='TeacherKnob')
    lathe(tx - 2.2, 3.575, tz, 0.9, 0.5, [[0, -0.5], [0.5, -0.5], [0.4, -0.2], [0.1, 0.0], [0.08, 0.5], [0, 0.5]], BRASS, 'Metal', 'GlobeFoot')
    add('Ball', (1.5, 1.5, 1.5), (tx - 2.2, 4.8, tz), (64, 110, 160), 'SmoothPlastic', name='Globe')
    for k in range(5):
        a = k * 1.3
        add('Ball', (0.7, 0.5, 0.3), (tx - 2.2 + cos(a) * 0.62, 4.8 + 0.3 * sin(k * 2.0), tz + sin(a) * 0.62), (110, 150, 80), 'Concrete', rot=(0, -math.degrees(a) + 90, 0), name='GlobeLand')
    add('Torus', (1.72, 1.72, 1.0), (tx - 2.2, 4.8, tz), BRASS, 'Metal', rot=(0, 0, 20), name='GlobeRing', tube=0.035)
    for k in range(5):
        add('Block', (1.3 - 0.05 * k, 0.16, 1.0), (tx + 0.2, 3.66 + 0.165 * k, tz + 0.2), NEW[k], 'Leather', rot=(0, 7 * k, 0), name='DeskBook')
    candle(tx + 2.3, 3.575, tz + 0.4, h=0.7, d=0.24, lit=False, name='TeacherCandle')
    lx, lz = CX + 6.5, 10.0                                                       # a lectern
    lathe(lx, 0.2, lz, 1.8, 3.4, [[0, -0.5], [0.5, -0.5], [0.46, -0.42], [0.18, -0.34], [0.14, 0.3], [0.3, 0.46], [0.3, 0.5], [0, 0.5]], (104, 64, 42), 'Wood', 'LecternStem')
    add('Block', (2.2, 0.22, 1.7), (lx, 3.95, lz), (120, 76, 50), 'Wood', rot=(18, 0, 0), name='LecternTop')
    for i, x in enumerate((CX - 8.5, CX, CX + 8.5)):                              # nine desks with benches, each with its own clutter
        for j, z in enumerate((5.0, -1.0, -7.0)):
            add('Block', (4.4, 0.22, 1.9), (x, 3.12, z), (150, 100, 62), 'WoodPlanks', name='Desk')
            for s in (-1, 1):
                add('Block', (0.22, 2.8, 1.5), (x + s * 2.0, 1.6, z), (98, 62, 40), 'Wood', name='DeskLeg')
            add('Block', (3.8, 1.1, 0.14), (x, 2.44, z + 0.72), (98, 62, 40), 'Wood', name='DeskFront')
            zs = z - 2.5
            add('Block', (3.2, 0.24, 1.4), (x, 2.08, zs), (150, 100, 62), 'WoodPlanks', name='Seat')                          # seat top 2.2
            for s in (-1, 1):
                add('Block', (0.24, 1.76, 1.2), (x + s * 1.3, 1.08, zs), (98, 62, 40), 'Wood', name='SeatLeg')
                add('Block', (0.24, 2.5, 0.22), (x + s * 1.3, 3.44, zs - 0.78), (98, 62, 40), 'Wood', name='SeatPost')
            add('Block', (3.2, 0.9, 0.16), (x, 4.2, zs - 0.78), (150, 100, 62), 'WoodPlanks', name='SeatBack')
            q = i * 3 + j
            for s in (-1, 1):                                                    # an open book, an inkwell with a quill, a scroll or a candle
                if q != 3:                                                       # (Kai's desk, middle front, is clear: his own notebook lies there)
                    add('Block', (0.72, 0.1, 0.96), (x - 0.7 + s * 0.35, 3.31, z + 0.05), (244, 234, 208), 'Concrete', rot=(0, 0, s * 7), name='DeskOpenBook')
            if q != 3:
                add('Block', (1.56, 0.06, 1.04), (x - 0.7, 3.255, z + 0.05), NEW[q % 8], 'Leather', name='DeskBookCover')
            lathe(x + 1.5, 3.23, z + 0.45, 0.42, 0.36, [[0, -0.5], [0.5, -0.5], [0.5, 0.1], [0.28, 0.3], [0.3, 0.5], [0, 0.5]], (40, 44, 70), 'Shiny', 'Inkwell')
            add('Block', (0.05, 1.0, 0.16), (x + 1.58, 4.0, z + 0.48), (250, 250, 252) if q % 2 else (150, 190, 230), rot=(8, 20, -16), name='InkQuill')
            if q % 3 == 1:
                add('Cylinder', (1.0, 0.22, 0.22), (x + 0.7, 3.34, z - 0.4), (240, 228, 196), rot=(0, 24, 0), name='DeskScroll')
    for sh in range(4):                                                          # shelves on the left wall: books, potion flasks, a skull-less jar or two
        y = 5.0 + sh * 1.95
        add('Block', (1.5, 0.18, 12.0), (CX - W + 0.95, y, -3.0), WOOD_D, 'Wood', name='ClassShelf')
        for z in (-8.6, -3.0, 2.6):
            add('Block', (1.2, 0.4, 0.2), (CX - W + 0.8, y - 0.28, z), WOOD_D, 'Wood', name='ClassShelfBracket')
        if sh % 2 == 0:
            books(CX - W + 0.95, y + 0.09, -5.6, 270, 5.6, 1.5, NEW, 'ClassBook'); books(CX - W + 0.95, y + 0.09, 0.6, 270, 3.4, 1.5, NEW, 'ClassBook')
        else:
            for k in range(9):
                z = -8.2 + k * 1.3; c = ((90, 200, 170), (230, 120, 160), (120, 140, 240), (240, 190, 80), (150, 220, 110))[(k + sh) % 5]
                CLEAR = (232, 246, 246)
                if k % 3 == 2:                                                     # clear glass with a coloured potion inside, up to two thirds
                    lathe(CX - W + 0.95, y + 0.09, z, 0.7, 1.2, [[0, -0.5], [0.47, -0.5], [0.5, -0.46], [0.5, 0.2], [0.48, 0.27], [0.34, 0.35], [0.3, 0.4], [0.34, 0.47], [0.34, 0.5], [0, 0.5]], CLEAR, 'Glass', 'Jar', transp=0.3)
                    lathe(CX - W + 0.95, y + 0.14, z, 0.6, 0.7, [[0, -0.5], [0.47, -0.5], [0.5, -0.44], [0.5, 0.5], [0, 0.5]], c, 'Shiny', 'Potion')
                else:
                    FL = [[0, -0.5], [0.3, -0.5], [0.4, -0.46], [0.47, -0.38], [0.5, -0.27], [0.48, -0.15], [0.41, -0.03], [0.3, 0.07], [0.2, 0.14], [0.14, 0.2], [0.13, 0.4], [0.15, 0.44], [0.2, 0.46], [0.2, 0.5], [0, 0.5]]
                    lathe(CX - W + 0.95, y + 0.09, z, 0.86, 1.3, FL, CLEAR, 'Glass', 'Flask', transp=0.3)
                    lathe(CX - W + 0.95, y + 0.14, z, 0.76, 0.62, [[0, -0.5], [0.3, -0.5], [0.42, -0.4], [0.49, -0.2], [0.5, 0.05], [0.46, 0.3], [0.38, 0.5], [0, 0.5]], c, 'Shiny', 'Potion')
                    vcyl(CX - W + 0.95, y + 1.36, z, 0.16, 0.24, (150, 110, 70), 'Wood', name='FlaskCork')
    vcyl(CX, H - 2.7, 0, 2.5, 0.09, BRASS, 'Metal', name='OrreryRod')                                                    # an orrery hanging from a beam, turning
    orr = [{'shape': 'Ball', 'size': [1.3] * 3, 'pos': [0, 0, 0], 'color': [255, 206, 100], 'mat': 'Neon', 'name': 'OrrSun'}]
    for k, (r_, s_, c) in enumerate(((1.7, 0.4, PCOL['hunt']), (2.5, 0.6, PCOL['erudition']), (3.3, 0.5, PCOL['destruction']), (4.1, 0.8, PCOL['preservation']), (4.9, 0.55, PCOL['harmony']))):
        a = k * 2.1
        orr += [{'shape': 'Torus', 'size': [2 * r_, 2 * r_, 2 * r_], 'pos': [0, 0, 0], 'rot': [90, 0, 0], 'color': list(BRASS), 'mat': 'Metal', 'tube': 0.012, 'name': 'OrrRing'},
                {'shape': 'Cylinder', 'size': [r_, 0.07, 0.07], 'pos': [cos(a) * r_ / 2, 0, -sin(a) * r_ / 2], 'rot': [0, math.degrees(a), 0], 'color': list(BRASS), 'mat': 'Metal', 'name': 'OrrArm'},
                {'shape': 'Ball', 'size': [s_] * 3, 'pos': [cos(a) * r_, 0, -sin(a) * r_], 'color': [int(v) for v in c], 'mat': 'Shiny', 'name': 'OrrPlanet'}]
    SPIN.append({'center': [CX, H - 2.8, 0], 'axis': [0, 1, 0], 'rpm': 2.2, 'parts': orr})
    add('Block', (0.1, 0.1, 0.1), (CX, H - 3.6, 0), (255, 214, 150), 'Neon', name='OrreryLight', transp=1, light={'color': [255, 214, 160], 'i': 15, 'r': 24})
    plant(CX + 12.6, 12.4, 4.6, s=1.1); plant(CX - 12.8, -12.6, 3.8)
    banner(CX - 5.4, 8.6, -D + 0.16, 4.0, 5.4, 'erudition', yaw=180, name='ClassBanner')
    for z in (-14, 3, 17):
        g['tree'](CX + W + 17, z, 1.4)

    # =================================================================================================== THE TOWER: reading floor, stairs, forbidden archive
    RT, HT, NT = 18.0, 34.0, 16
    BLU = PCOL['erudition']
    seg_w = 2 * RT * math.tan(math.pi / NT) + 0.3
    vcyl(TW, -0.2, 0, 0.4, 2 * RT + 2.4, (58, 62, 92), 'Marble', name='Tower2Floor')
    for r_, c in ((15.2, (196, 184, 160)), (14.8, (58, 62, 92)), (9.6, GOLD), (9.3, (46, 52, 96))):                      # inlaid rings
        vcyl(TW, 0.2, 0, 0.012 + 0.006 * (16 - r_), 2 * r_, c, 'Marble' if c != GOLD else 'Metal', name='Tower2Inlay')
    floor_mark(TW, 0.27, 0, 13, 'erudition', glow=0.24, name='Tower2Mark')
    vcyl(TW, HT + 0.2, 0, 0.6, 2 * RT + 2.4, (34, 36, 62), name='Tower2Ceiling')
    wall = lambda a, y0, h, w=None, n='Tower2Wall', c=STONE_D: add('Block', (w or seg_w, h, 1.0), (TW + sin(rad(a)) * (RT + 0.5), y0 + h / 2, cos(rad(a)) * (RT + 0.5)), c, 'Cobblestone', rot=(0, a, 0), name=n)
    for k in range(NT):
        a = k * 360 / NT
        if k in (0, 8):                                                          # the archive arch (+Z) and the way out (-Z)
            top = 10.2 if k == 0 else 9.4
            wall(a, top, HT + 0.2 - top)
        elif k in (3, 4, 5):                                                    # three real windows over the bookshelves on the +X side
            wall(a, 0.2, 12.4); wall(a, 23.0, HT - 22.8)
            for s in (-1, 1):
                b = a + s * math.degrees(math.atan(2.75 / RT))
                add('Block', (1.75, 10.6, 1.0), (TW + sin(rad(a)) * (RT + 0.5) + cos(rad(a)) * s * 2.85, 17.8, cos(rad(a)) * (RT + 0.5) - sin(rad(a)) * s * 2.85), STONE_D, 'Cobblestone', rot=(0, a, 0), name='Tower2Wall')
            ar = rad(a)
            px, pz = TW + sin(ar) * (RT + 0.5), cos(ar) * (RT + 0.5)
            for u in (-1.8, 0, 1.8):
                add('Block', (0.22, 10.4, 0.3), (px + cos(ar) * u, 17.8, pz - sin(ar) * u), (62, 48, 38), 'Wood', rot=(0, a, 0), name='WinPost')
            for q in range(7):
                add('Block', (3.8, 0.14, 0.24), (px, 12.8 + q * 1.68, pz), (62, 48, 38), 'Wood', rot=(0, a, 0), name='WinBar')
            add('Block', (3.8, 10.4, 0.06), (px, 17.8, pz), (232, 242, 254), 'Glass', rot=(0, a, 0), name='WinPane', transp=0.86, noShadow=True)
        else:
            wall(a, 0.2, HT)
    for k in range(NT):                                                          # stone ribs up the corners, meeting a carved ring under the upper tier
        a = rad(k * 22.5 + 11.25)
        vcyl(TW + sin(a) * (RT + 0.05), 0.2, cos(a) * (RT + 0.05), HT - 0.4, 1.0, STONE_L, 'Marble', name='Tower2Rib')
        lathe(TW + sin(a) * (RT - 0.1), 17.2, cos(a) * (RT - 0.1), 1.7, 1.1, [[0, -0.5], [0.28, -0.5], [0.34, -0.1], [0.5, 0.2], [0.5, 0.5], [0, 0.5]], GOLD, 'Metal', 'Tower2RibCap')
    for a, y in ((236.25, 9.6), (281.25, 13.8)):                                 # blue-flame sconces above the stairs
        x, z = TW + sin(rad(a)) * (RT - 0.95), cos(rad(a)) * (RT - 0.95)
        add('Cylinder', (0.9, 0.16, 0.16), (TW + sin(rad(a)) * (RT - 0.6), y - 0.5, cos(rad(a)) * (RT - 0.6)), IRON, 'Metal', rot=(0, a + 90, 0), name='SconceArm')
        lathe(x, y - 0.75, z, 0.9, 0.7, [[0, -0.5], [0.16, -0.5], [0.5, 0.2], [0.5, 0.5], [0, 0.3]], IRON, 'Metal', 'SconceCup')
        add('Flame', (0.5, 1.2, 0.5), (x, y + 0.45, z), (130, 184, 255), 'Neon', name='SconceFlame', light={'color': [140, 188, 255], 'i': 11, 'r': 17, 'flicker': True})
    for k, w in ((11, 4.6), (13, 4.6)):
        a = k * 22.5
        banner(TW + sin(rad(a)) * (RT - 0.35), 14.9 if k == 11 else 16.0, cos(rad(a)) * (RT - 0.35), w, 6.2 if k == 11 else 4.2, 'erudition', yaw=a, name='Tower2Banner')
    # bookshelves: a tall ground tier round the +X side and beside the arches, a second tier high up all round
    def shelf(a, y0, rows, rr=RT - 0.8, w=5.6, pal=NEW, gap=0.12):
        ar = rad(a)
        cx, cz = TW + sin(ar) * rr, cos(ar) * rr
        H_ = rows * 2.1 + 0.5
        back = rr + 0.55
        add('Block', (w + 0.5, H_, 0.2), (TW + sin(ar) * back, y0 + H_ / 2, cos(ar) * back), (66, 44, 34), 'Wood', rot=(0, a, 0), name='Shelf2Back')
        for s in (-1, 1):
            add('Block', (0.32, H_, 1.5), (cx + cos(ar) * s * (w / 2 + 0.12), y0 + H_ / 2, cz - sin(ar) * s * (w / 2 + 0.12)), WOOD_D, 'Wood', rot=(0, a, 0), name='Shelf2Side')
        for r_ in range(rows + 1):
            add('Block', (w, 0.2, 1.36), (cx, y0 + 0.1 + r_ * 2.1, cz), WOOD_D, 'Wood', rot=(0, a, 0), name='Shelf2')
            if r_ < rows:
                books(cx - sin(ar) * 0.05, y0 + 0.2 + r_ * 2.1, cz - cos(ar) * 0.05, a, w - 0.3, 1.8, pal, 'Tower2Book', 1.05, gap)
        add('Block', (w + 0.9, 0.36, 1.7), (cx, y0 + H_ + 0.1, cz), WOOD, 'Wood', rot=(0, a, 0), name='Shelf2Crown')
    for k in (2, 3, 4, 5, 6):
        shelf(k * 22.5, 0.2, 5)
    for k in (1, 15):
        shelf(k * 22.5, 0.2, 5, w=5.2)
    for k in (2, 6, 7, 9, 10, 11, 12, 13, 14):
        shelf(k * 22.5, 20.0, 4, gap=0.05)
        ar = rad(k * 22.5)
        add('Block', (6.8, 0.4, 2.6), (TW + sin(ar) * (RT - 1.2), 19.8, cos(ar) * (RT - 1.2)), WOOD_D, 'Wood', rot=(0, k * 22.5, 0), name='Shelf2Ledge')       # the upper tier rests on a ledge with brackets
        for s in (-1, 1):
            add('Wedge', (0.4, 1.8, 2.0), (TW + sin(ar) * (RT - 1.0) + cos(ar) * s * 2.6, 18.7, cos(ar) * (RT - 1.0) - sin(ar) * s * 2.6), WOOD_D, 'Wood', rot=(180, k * 22.5 + 180, 0), name='Shelf2Bracket')
    a = rad(67.5)                                                                # a library ladder leaning on a shelf
    lx, lz = TW + sin(a) * 15.2, cos(a) * 15.2
    for s in (-1, 1):
        add('Block', (0.18, 11.4, 0.22), (lx + cos(a) * s * 0.8, 5.8, lz - sin(a) * s * 0.8), WOOD, 'Wood', rot=(-9 * 0 + 0, 67.5, 0), name='LadderRail')
    for q in range(10):
        add('Cylinder', (1.6, 0.16, 0.16), (lx, 1.1 + q * 1.1, lz), WOOD, 'Wood', rot=(0, 67.5, 0), name='LadderRung')
    # the stairs: solid stone up the -X side, a landing with a small door, an iron rail
    n = 26
    for k in range(n):
        a = 205 + 4.6 * (k + 0.5); ar = rad(a); h = 0.42 * (k + 1)
        add('Block', (1.52, h, 4.0), (TW + sin(ar) * 15.85, 0.2 + h / 2, cos(ar) * 15.85), (172, 164, 152), 'Cobblestone', rot=(0, a, 0), name='Stair', flat=True)
        add('Block', (1.56, 0.12, 4.1), (TW + sin(ar) * 15.83, 0.2 + h - 0.05, cos(ar) * 15.83), (206, 198, 182), 'Marble', rot=(0, a, 0), name='StairTread')
        if k % 2 == 0:
            vcyl(TW + sin(ar) * 14.1, 0.2 + h, cos(ar) * 14.1, 2.6, 0.14, IRON, 'Metal', name='StairPost')
            add('Ball', (0.26, 0.26, 0.26), (TW + sin(ar) * 14.1, h + 2.85, cos(ar) * 14.1), BRASS, 'Metal', name='StairKnob')
        if k % 2 == 0 and k < n - 1:
            a1 = rad(a + 9.2); h1 = h + 0.84
            p0, p1 = (TW + sin(ar) * 14.1, h + 2.74, cos(ar) * 14.1), (TW + sin(a1) * 14.1, h1 + 2.74, cos(a1) * 14.1)
            run = math.hypot(p1[0] - p0[0], p1[2] - p0[2]); L = math.hypot(run, 0.84)
            add('Block', (L, 0.14, 0.2), tuple((p0[q] + p1[q]) / 2 for q in range(3)), (96, 62, 40), 'Wood', rot=(0, math.degrees(math.atan2(-(p1[2] - p0[2]), p1[0] - p0[0])), math.degrees(math.atan2(0.84, run))), name='StairRail')
    for a in (327, 333.5):                                                        # the landing
        ar = rad(a)
        add('Block', (2.3, 10.92, 4.0), (TW + sin(ar) * 15.85, 5.66, cos(ar) * 15.85), (172, 164, 152), 'Cobblestone', rot=(0, a, 0), name='StairLanding', flat=True)
    # the great lamp, an armillary sphere on a plinth, a reading corner
    add('Block', (0.12, 12.6, 0.12), (TW, 28.0, 0), IRON, 'Metal', name='Tower2Chain')
    add('Torus', (7.0, 7.0, 7.0), (TW, 21.6, 0), BRASS, 'Metal', rot=(90, 0, 0), name='Tower2Ring', tube=0.022)
    for k in range(6):
        a = rad(k * 60)
        add('Cylinder', (3.5, 0.12, 0.12), (TW + cos(a) * 1.75, 21.6, -sin(a) * 1.75), BRASS, 'Metal', rot=(0, k * 60, 0), name='Tower2Spoke')
        add('Ball', (0.9, 1.1, 0.9), (TW + cos(a) * 3.5, 21.0, -sin(a) * 3.5), (170, 206, 255), 'Neon', name='Tower2Lamp')
    add('Block', (0.1, 0.1, 0.1), (TW, 20.4, 0), (190, 214, 255), 'Neon', name='Tower2Light', transp=1, light={'color': [190, 210, 255], 'i': 17, 'r': 38})
    px, pz = TW + 9.2, -9.4
    lathe(px, 0.2, pz, 3.0, 2.6, [[0, -0.5], [0.5, -0.5], [0.5, -0.38], [0.36, -0.3], [0.3, 0.3], [0.42, 0.4], [0.42, 0.5], [0, 0.5]], STONE_L, 'Marble', 'ArmillaryPlinth')
    vcyl(px, 2.8, pz, 1.0, 0.2, BRASS, 'Metal', name='ArmillaryStem')
    arm = [{'shape': 'Ball', 'size': [0.8] * 3, 'pos': [0, 0, 0], 'color': [255, 214, 120], 'mat': 'Neon', 'name': 'ArmCore'}, {'shape': 'Cylinder', 'size': [4.3, 0.08, 0.08], 'pos': [0, 0, 0], 'rot': [0, 0, 66], 'color': list(BRASS), 'mat': 'Metal', 'name': 'ArmAxis'}]
    for r_ in ((90, 0, 0), (90, 0, 24), (0, 0, 0), (0, 90, 0), (66, 40, 0)):
        arm.append({'shape': 'Torus', 'size': [4.0 - 0.18 * len(arm)] * 3, 'pos': [0, 0, 0], 'rot': list(r_), 'color': list(BRASS), 'mat': 'Metal', 'tube': 0.026, 'name': 'ArmRing'})
    SPIN.append({'center': [px, 5.7, pz], 'axis': [0, 1, 0], 'rpm': 3, 'parts': arm})
    rx, rz = TW + 9.6, 6.6
    vcyl(rx, 0.2, rz, 2.7, 0.9, WOOD_D, 'Wood', name='NookLeg'); vcyl(rx, 2.9, rz, 0.3, 5.0, WOOD, 'WoodPlanks', name='NookTable')
    candle(rx + 0.9, 3.2, rz + 0.8, h=0.8, name='NookCandle'); candle(rx + 1.4, 3.2, rz + 0.1, h=0.5, lit=False, name='NookCandle')
    for k in range(4):
        add('Block', (1.3, 0.22, 0.95), (rx - 0.9, 3.31 + 0.225 * k, rz + 0.5), NEW[k + 2], 'Leather', rot=(0, 9 * k, 0), name='NookBook')
    for a in (200, 330):
        lathe(rx + sin(rad(a)) * 3.9, 0.2, rz + cos(rad(a)) * 3.9, 1.7, 2.0, [[0, -0.5], [0.4, -0.5], [0.3, -0.3], [0.26, 0.3], [0.5, 0.4], [0.5, 0.5], [0, 0.5]], WOOD_D, 'Wood', 'NookStool')
    for s in (-1, 1):                                                             # the way out: stone jambs, a dark passage behind the door prop
        add('Block', (0.9, 9.4, 1.6), (TW + s * 3.35, 4.9, -RT - 0.3), STONE_L, 'Marble', name='OutJamb')
        add('Block', (0.6, 9.4, 8.0), (TW + s * 3.6, 4.9, -RT - 5.0), STONE_D, 'Cobblestone', name='OutSide', flat=True)
    add('Block', (8.0, 0.9, 1.6), (TW, 9.9, -RT - 0.3), STONE_L, 'Marble', name='OutLintel')
    add('Block', (7.8, 0.4, 9.0), (TW, 0.0, -RT - 5.0), (120, 112, 104), 'Marble', name='OutFloor')
    add('Block', (7.8, 0.6, 8.6), (TW, 9.8, -RT - 5.4), STONE_D, 'Cobblestone', name='OutRoof', flat=True)
    add('Block', (7.8, 9.8, 0.6), (TW, 5.0, -RT - 9.3), STONE_D, 'Cobblestone', name='OutBack', flat=True)
    torch(TW - 2.6, 6.4, -RT - 8.4, name='OutTorch', r=14, i=8)
    banner(TW + sin(rad(157.5)) * (RT - 0.3), 13.6, cos(rad(157.5)) * (RT - 0.3), 4.6, 6.4, 'erudition', yaw=157.5, name='Tower2Banner')
    ps('dust', (TW + 4, 7, 0), box=[9, 6, 9], n=110, cols=[[0.8, 0.88, 1], [1, 0.95, 0.85]], size=[0.05, 0.05])
    for a, y in ((236.25, 9.6), (281.25, 13.8)):
        ps('embers', (TW + sin(rad(a)) * (RT - 0.95), y + 0.9, cos(rad(a)) * (RT - 0.95)), box=[0.12, 0.05, 0.12], n=9, cols=[[0.5, 0.7, 1], [0.8, 0.9, 1]], size=[0.07, 0.02])
    # ---- the forbidden archive: behind the iron gate, a low black vault, crooked shelves of chained books, cobwebs, a pedestal in a pool of violet light
    DK, DK2 = (92, 86, 102), (74, 68, 84)
    ZA0, ZA1, WA = RT + 0.2, RT + 13.0, 6.4
    for s in (-1, 1):
        add('Block', (0.8, 10.4, 1.7), (TW + s * 3.75, 5.2, RT + 0.35), (126, 118, 134), 'Cobblestone', name='ArchJamb')
        add('Block', (WA - 3.3, 10.6, 0.8), (TW + s * (3.3 + (WA - 3.3) / 2 + 0.2), 5.5, RT + 1.5), DK, 'Cobblestone', name='ArchFront', flat=True)
        add('Block', (0.8, 10.6, ZA1 - ZA0), (TW + s * (WA + 0.4), 5.5, (ZA0 + ZA1) / 2 + 0.6), DK, 'Cobblestone', name='ArchSide')
    add('Block', (2 * WA + 1.6, 10.6, 0.8), (TW, 5.5, ZA1 + 0.4), DK, 'Cobblestone', name='ArchBack')
    add('Block', (2 * WA + 1.6, 0.8, ZA1 - ZA0 + 1), (TW, 11.0, (ZA0 + ZA1) / 2 + 0.6), DK2, 'Cobblestone', name='ArchRoof')
    add('Block', (2 * WA + 1.6, 0.4, ZA1 - ZA0 + 1), (TW, 0.0, (ZA0 + ZA1) / 2 + 0.4), (92, 86, 102), 'Slate', name='ArchFloor')
    add('Block', (8.4, 1.3, 1.9), (TW, 10.85, RT + 0.35), (126, 118, 134), 'Cobblestone', name='ArchLintel', flat=True)
    add('Block', (6.0, 1.76, 0.3), (TW, 12.6, RT - 0.12), (62, 58, 70), 'Slate', name='ForbiddenPlate')                               # the sign over the gate
    add('Block', (5.3, 1.53, 0.1), (TW, 12.6, RT - 0.3), (62, 58, 70), name='ForbiddenText', transp=1, text={'text': '', 'bg': None, 'image': A + 'forbidden.png', 'glow': 0.3, 'res': 900})
    for s in (-1, 1):
        for y in (11.95, 13.25):
            add('Ball', (0.24, 0.24, 0.2), (TW + s * 2.75, y, RT - 0.3), IRON, 'Metal', name='PlateBolt')
    vio = PCOL['enigmata'] if 'enigmata' in PCOL else (150, 104, 236)
    zc = 24.6
    for s in (-1, 1):                                                             # crooked shelves down both sides; the books are chained to iron rods
        for sh in range(4):
            y = 0.9 + sh * 2.3; tilt = (1.6, -1.2, 0.8, -1.8)[sh] * s
            add('Block', (1.5, 0.22, 10.2), (TW + s * (WA - 0.8), y, zc + 0.2), (58, 40, 34), 'Wood', rot=(tilt, 0, 0), name='ArchShelf')
            books(TW + s * (WA - 0.8), y + 0.13, zc + 0.2, 90 if s > 0 else 270, 9.6, 1.75, OLD, 'ArchBook', 1.15, 0.2)
            add('Cylinder', (10.0, 0.08, 0.08), (TW + s * (WA - 1.62), y + 0.85, zc + 0.2), IRON, 'Metal', rot=(0, 90, 0), name='ArchRod')
            for q in range(5):                                                   # chain links hanging from the rod
                zz = zc - 4 + q * 2.0 + 0.3 * sin(sh + q)
                for t in range(3):
                    add('Torus', (0.18, 0.24, 0.18), (TW + s * (WA - 1.62), y + 0.72 - 0.17 * t, zz), IRON, 'Metal', rot=(0, 90 * (t % 2), 0), name='ArchLink', tube=0.16)
        for zz in (zc - 4.9, zc + 5.3):
            add('Block', (1.5, 9.6, 0.26), (TW + s * (WA - 0.79), 5.0, zz), (50, 34, 30), 'Wood', name='ArchShelfEnd')
    lathe(TW, 0.2, zc, 4.4, 0.5, [[0, -0.5], [0.5, -0.5], [0.5, 0.2], [0.46, 0.5], [0, 0.5]], (110, 100, 122), 'Slate', 'PedStep')                          # the pedestal
    lathe(TW, 0.7, zc, 3.0, 2.6, [[0, -0.5], [0.5, -0.5], [0.46, -0.4], [0.26, -0.3], [0.22, 0.2], [0.34, 0.36], [0.4, 0.5], [0, 0.5]], (126, 116, 138), 'Slate', 'PedStem', seg=8)
    add('Block', (7.2, 0.3, 4.2), (TW, 3.45, zc), (140, 130, 152), 'Slate', name='PedTop')
    for s in (-1, 1):
        add('Block', (7.3, 0.12, 0.12), (TW, 3.45, zc + s * 2.11), GOLD, 'Metal', name='PedTrim')
    candle(TW - 3.0, 3.6, zc + 1.2, h=0.95, d=0.28, name='PedCandle'); candle(TW + 3.05, 3.6, zc + 1.3, h=0.6, d=0.28, name='PedCandle')
    for r_, t in ((3.4, 0.014), (2.95, 0.007)):                                    # a thin ring cut into the floor round it, still faintly violet
        add('Torus', (2 * r_, 2 * r_, 0.6), (TW, 0.2, zc), vio, 'Neon', rot=(90, 0, 0), name='ArchRing', tube=t, seg=72)
    for k in range(36):
        a = rad(k * 10); L = 0.34 if k % 3 == 0 else 0.16
        add('Block', (0.05, 0.03, L), (TW + sin(a) * (3.33 - L / 2), 0.21, zc + cos(a) * (3.33 - L / 2)), vio, 'Neon', rot=(0, k * 10, 0), name='ArchTick')
    add('Block', (0.1, 0.1, 0.1), (TW, 8.4, zc - 0.6), vio, 'Neon', name='ArchLight', transp=1, light={'color': [176, 140, 255], 'i': 17, 'r': 22})
    add('Block', (0.1, 0.1, 0.1), (TW, 1.3, zc), vio, 'Neon', name='ArchRingLight', transp=1, light={'color': [160, 104, 255], 'i': 9, 'r': 11})                       # the ring on the floor glows up at the pedestal
    for x, z, h in ((-3.9, zc - 3.4, 0.9), (3.9, zc - 2.9, 0.6), (-2.6, zc + 5.4, 0.7), (2.9, zc + 5.6, 1.0)):                                                                   # candle stubs on stacks of books
        for q in range(2):
            add('Block', (1.3, 0.34, 1.0), (TW + x, 0.37 + 0.35 * q, z), OLD[(q + int(x)) % 6], 'Leather', rot=(0, 14 * q + 10 * x, 0), name='ArchStack')
        candle(TW + x, 0.9, z, h=h, d=0.3, lit=z > zc, name='ArchCandle')
    WEB = (226, 228, 236)
    for sx, sz in ((-1, 1), (1, 1), (-1, -1), (1, -1)):                             # cobwebs in the corners
        cx_, cz_ = TW + sx * WA, (ZA1 if sz > 0 else ZA0 + 2.0)
        for k in range(5):
            b = rad(9 + k * 18)
            L = 2.8
            add('Cylinder', (L, 0.025, 0.025), (cx_ - sx * cos(b) * L / 2, 10.5 - 0.5 * k * 0.2 - 0.35, cz_ - sz * sin(b) * L / 2), WEB, name='Web', rot=(0, math.degrees(math.atan2(sz * sin(b), -sx * cos(b))), 6), transp=0.35, noShadow=True)
        for r_ in (0.8, 1.5, 2.2):
            for k in range(4):
                b0, b1 = rad(9 + k * 18), rad(27 + k * 18)
                x0, z0, x1, z1 = cx_ - sx * cos(b0) * r_, cz_ - sz * sin(b0) * r_, cx_ - sx * cos(b1) * r_, cz_ - sz * sin(b1) * r_
                add('Cylinder', (math.hypot(x1 - x0, z1 - z0), 0.02, 0.02), ((x0 + x1) / 2, 10.05 - 0.1 * k, (z0 + z1) / 2), WEB, name='Web', rot=(0, math.degrees(math.atan2(-(z1 - z0), x1 - x0)), 0), transp=0.4, noShadow=True)

    ps('motes', (TW, 1.0, zc), box=[5.2, 1.2, 4.6], n=80)                                                                       # violet motes rising, a low creeping mist, candle smoke
    ps('fog', (TW, 0.55, zc), box=[5.0, 0.2, 4.6], n=20, size=[2.4, 4.0], vel=[0.12, 0.01, 0.05], op=0.5, cols=[[0.34, 0.26, 0.5], [0.24, 0.2, 0.4]])
    ps('smoke', (TW - 3.0, 5.1, zc + 1.2)); ps('smoke', (TW + 3.05, 4.75, zc + 1.3))
    ps('dust', (TW, 5.0, zc), box=[5.4, 3.6, 5.0], n=50, cols=[[0.8, 0.7, 1]], size=[0.04, 0.04])
    for p in g['parts']:                                                         # the small lamps of the archive only burn while the camera is in there or looks in
        if p.get('light') and abs(p['pos'][0] - TW) < 7 and p['pos'][2] > RT and p['name'] != 'ArchLight':
            p['light']['zone'] = [TW - 8, TW + 8, 14.5, 34]
    for p in g['parts']:                                                         # the small lamps of the archive only burn while the camera is in there or looks in
        if p.get('light') and abs(p['pos'][0] - TW) < 7 and p['pos'][2] > RT and p['name'] != 'ArchLight':
            p['light']['zone'] = [TW - 8, TW + 8, 14.5, 34]
    # =================================================================================================== THE DESTRUCTION ALTAR, under the stars
    ax, az = AL
    DES = PCOL['destruction']
    BLK, BLK2 = (62, 54, 58), (84, 74, 76)
    vcyl(ax, 0.2, az, 1.2, 21, BLK2, 'Slate', name='AltarFloor', seg=12)
    vcyl(ax, 0.2, az, 0.7, 24, BLK, 'Slate', name='AltarStep', seg=12)
    floor_mark(ax, 1.4, az, 13, 'destruction', glow=0.42, name='AltarMark')
    for k in range(26):                                                          # the cliff: broken rock all round the edge
        a = rad(k * 360 / 26 + R.uniform(-4, 4)); r_ = R.uniform(12.6, 16.5); s_ = R.uniform(2.4, 5.2)
        if abs(((math.degrees(a) + 180) % 360) - 180) < 24:
            s_ *= 0.45
        add('Rock', (s_ * 1.3, s_, s_ * 1.2), (ax + sin(a) * r_, 0.2 + s_ * 0.22, az + cos(a) * r_), BLK if k % 2 else BLK2, 'Slate', rot=(0, R.uniform(0, 360), 0), name='AltarRock', seed=k + 3)
    for k, (a, h, lean) in enumerate(((40, 9.0, 5), (75, 5.2, -8), (112, 7.6, 6), (150, 3.2, 12), (210, 3.6, -9), (248, 8.4, -5), (285, 4.6, 9), (320, 9.6, -4))):                # broken pillars; the front (+Z) stays open to the sky
        ar = rad(a); x, z = ax + sin(ar) * 9.4, az + cos(ar) * 9.4
        add('Block', (2.0, 0.6, 2.0), (x, 1.7, z), BLK2, 'Slate', rot=(0, a, 0), name='AltarPillarFoot')
        add('Cylinder', (h, 1.4, 1.4), (x, 2.0 + h / 2 - 0.1, z), BLK, 'Slate', rot=(0, a, 90 + lean * 0.4), name='AltarPillar', disp=0.25)
        add('Rock', (1.6, 0.9, 1.6), (x + sin(rad(lean * 0.4)) * -h, 2.0 + h - 0.1, z), BLK2, 'Slate', name='AltarPillarTop', seed=k + 40)
        for q in range(2):                                                       # glowing cracks running up them
            y = 2.6 + (h - 1.4) * (0.2 + 0.5 * q)
            add('Block', (0.1, 1.3, 0.12), (x - sin(ar) * 0.68, y, z - cos(ar) * 0.68), (255, 120, 50), 'Neon', rot=(0, a, 18 - 36 * q), name='AltarCrack')
    for k in range(13):                                                          # cracks of fire running out from the mark: thin, jagged, dying away
        a = k * 360 / 13 + 12; r0, wd = 6.8, 0.13
        x0, z0 = ax + sin(rad(a)) * r0, az + cos(rad(a)) * r0
        for q in range(7):
            a += R.uniform(-4.6, 4.6) * (1 if q % 2 else -1); r0 += R.uniform(0.3, 0.62); wd *= 0.78
            x1, z1 = ax + sin(rad(a)) * r0, az + cos(rad(a)) * r0
            if r0 < 10.2:
                add('Block', (math.hypot(x1 - x0, z1 - z0) + wd * 0.6, 0.03, wd), ((x0 + x1) / 2, 1.405, (z0 + z1) / 2), (255, 116, 44), 'Neon', rot=(0, math.degrees(math.atan2(-(z1 - z0), x1 - x0)), 0), name='AltarFloorCrack')
            x0, z0 = x1, z1
    for s in (-1, 1):
        g['brazier'](ax + s * 5.6, az + 6.8, y0=1.4, name='AltarBrazier')
        for q, (dy, w) in enumerate(((0, 1.0), (1.1, 0.72), (2.0, 0.4))):         # iron horns either side of the steps
            add('Cone', (1.6, w, w), (ax + s * (4.4 + 0.3 * q), 1.9 + dy, az - 9.6), (54, 48, 52), 'Metal', rot=(0, 0, 90 + s * 10 * (q + 1)), name='AltarHorn', sides=6)
    HOT = [[1, 0.6, 0.2], [1, 0.38, 0.12], [1, 0.8, 0.45]]
    ps('embers', (ax, 1.5, az), box=[8.5, 0.1, 8.5], n=130, life=[2.2, 5.0], vel=[0.25, 1.5, 0.35], jit=0.5, turb=0.8, tf=1.3, size=[0.17, 0.05], cols=HOT)       # embers streaming up toward the god
    ps('fog', (ax, 0.3, az), box=[17, 0.2, 17], n=44, size=[4.0, 7.0], op=0.4, cols=[[0.2, 0.13, 0.13], [0.13, 0.1, 0.14]])
    for s in (-1, 1):
        ps('embers', (ax + s * 5.6, 6.0, az + 6.8), box=[0.7, 0.1, 0.7], n=34, life=[1.0, 2.6], vel=[0.2, 2.6, 0], jit=0.7, turb=0.6, size=[0.11, 0.02], cols=HOT)
        ps('smoke', (ax + s * 5.6, 8.0, az + 6.8), n=16, life=[2, 4], vel=[0.2, 1.8, 0], size=[0.8, 3.0], op=0.3, cols=[[0.16, 0.12, 0.12]])
    return FOL
