"""Series 117 Part 3, behind the castle: Mr Sable's office in its own tower, the back wall of the academy, the lawn, the old wall and the forest.
Everything is really there: Ren jumps out of the real window onto the real lawn and runs into the real forest.

  OFFICE   OX = -16, floor top F = 6.2 (actors: h = 6.0). Inside x OX-12.5 .. OX+12.5, z 104.8 .. 128.8.
           DOOR on -Z (story prop 'office_door' at (OX, F, 104.1)); behind it a dark passage z 96.2 .. 103.4 where the light comes from.
           WINDOW on +Z (story prop 'office_window' at (OX, F + 2.2, 129.5)), 6.4 wide, sill F + 2.2, top F + 10.9. Look through it: lawn, wall, forest, sky.
           +X wall: bookcases, in the middle one the things he kept (mask, doll, eye card). -X wall: fireplace, the covered painting above it (prop), clock, portraits.
           Desk at (OX + 6.4, 119.6) facing the door; chair behind it. Free floor: the rug, middle (OX, 114.6), r 6.2. Telescope (OX + 8.8, 126).
  LAWN     z 131 .. 200, the path runs at x = OX. Under the window: a hedge gap at (OX, 134).
  OLD WALL z = 200, gap x OX +- 4 with two lantern posts, the sign at (OX + 8.6, 199).
  FOREST   the trail goes on at x = OX; the clearing (forest.py) has its middle at (OX, CZ = 262).
"""
import math
import random

from academy_kit import kit

OX, F, CZ = -16.0, 6.2, 262.0
ZC0, ZD0, ZD1, ZW0, ZW1 = 96.1, 103.4, 104.8, 128.8, 130.2
XI, XO, HI = 12.5, 13.9, 14.0
A = '/stories/14_series117_part3/assets/'
sin, cos, rad = math.sin, math.cos, math.radians
WALNUT, WALNUT_L, WALNUT_D, OAK = (84, 54, 36), (112, 74, 48), (52, 33, 24), (128, 88, 56)
GOLD, BRASS, IRON, SILVER = (222, 180, 70), (196, 150, 70), (46, 44, 50), (196, 200, 212)
VELVET, NIGHT = (78, 34, 92), (34, 38, 78)


def office(K):
    E = kit(K.add); E['AMBIENT'] = K.ambient
    R = random.Random(911)
    add, vcyl = K.add, K.vcyl
    STONE, STONE_D, STONE_L = E['STONE'], E['STONE_D'], E['STONE_L']
    B = lambda size, pos, c, mat='Wood', rot=None, name='Office', **kw: add('Block', size, pos, c, mat, rot=rot, name=name, **kw)

    def lathe(x, y0, z, d, h, prof, c, mat='SmoothPlastic', name='Turned', **kw):
        return add('Lathe', (d, h, d), (x, y0 + h / 2, z), c, mat, name=name, profile=prof, **kw)

    def rod(p0, p1, d, c, mat='Wood', name='Rod'):
        dx, dy, dz = (p1[k] - p0[k] for k in range(3)); h = math.hypot(dx, dz)
        add('Cylinder', (math.hypot(h, dy), d, d), tuple((p0[k] + p1[k]) / 2 for k in range(3)), c, mat, rot=(0, -math.degrees(math.atan2(dz, dx)), math.degrees(math.atan2(dy, h))), name=name)

    def arch_wall(z0, z1, half, top, w, spring, c, mat, name, base=0.0, y0=F, flat=True):
        """a wall in the XY plane with an arched opening w wide: straight sides up to 'spring', then a round arch"""
        r, n = w / 2, 18
        out = [(-half, base), (-half, top), (half, top), (half, base), (r, base), (r, spring)] + [(r * cos(math.pi * k / n), spring + r * sin(math.pi * k / n)) for k in range(1, n)] + [(-r, spring), (-r, base)]
        add('Extrude', (z1 - z0, 1, 1), (OX, y0, (z0 + z1) / 2), c, mat, rot=(0, 90, 0), name=name, profile=[[round(-x, 3), round(y, 3)] for x, y in out], bevel=0, flat=flat)

    def arch_ring(z, w, spring, t, d, c, mat, name, y0=F, sides=True, n=15, key=True):
        """the stone surround of an arch: jambs, voussoirs, a keystone"""
        r = w / 2 + t / 2 - 0.045                                                              # (a finger inside the opening: no two stones in one plane)
        for k in range(n):
            a = math.pi * (k + 0.5) / n
            big = key and k == n // 2
            B((math.pi * (r + t / 2) / n - 0.05, t + (0.35 if big else 0.0), d + (0.12 if big else (k % 2) * 0.04)), (OX + cos(a) * (r + (0.12 if big else 0)), y0 + spring + sin(a) * (r + (0.12 if big else 0)), z), c, mat, rot=(0, 0, math.degrees(a) - 90), name=name, flat=True)
        if sides:
            m = max(3, round(spring / 1.35))
            for s in (-1, 1):
                for k in range(m):
                    B((t + (0.16 if k % 2 else 0), spring / m - 0.04, d + (k % 2) * 0.05), (OX + s * (r + (0.08 if k % 2 else 0)), y0 + spring * (k + 0.5) / m, z), c, mat, name=name, flat=True)

    # ================================================================ the shell
    B((2 * XO, F - 0.4, ZW1 - ZC0), (OX, (F - 0.4) / 2, (ZC0 + ZW1) / 2), STONE, 'Cobblestone', name='TowerBase', dmap=0.17, dstep=0.2)
    B((2 * XI + 0.3, 0.4, ZW0 - ZD0 + 0.2), (OX, F - 0.2, (ZD0 + ZW0) / 2), (104, 70, 46), 'WoodPlanks', name='OfficeFloor', flat=True)
    for s in (-1, 1):                                                                        # the two long walls
        B((XO - XI, HI + 6.0, ZW1 - ZC0), (OX + s * (XI + XO) / 2, F - 0.4 + (HI + 6.0) / 2, (ZC0 + ZW1) / 2), STONE, 'Cobblestone', name='TowerWall', dmap=0.16, dstep=0.28)
    arch_wall(ZD0, ZD1, XI, HI, 5.6, 6.6, STONE, 'Cobblestone', 'DoorWall')
    arch_wall(ZW0, ZW1, XI, HI + 5.6, 6.4, 7.7, STONE, 'Cobblestone', 'WindowWall', base=2.2)
    B((2 * XI, 2.2, ZW1 - ZW0), (OX, F + 1.1, (ZW0 + ZW1) / 2), STONE, 'Cobblestone', name='WindowWallLow')
    B((2 * XI + 0.12, 0.6, ZW1 - ZC0), (OX, F + HI + 0.3, (ZC0 + ZW1) / 2), WALNUT_D, 'WoodPlanks', name='OfficeCeiling', flat=True)
    # the passage behind the door
    B((9.4, 0.4, ZD0 - ZC0), (OX, F - 0.2, (ZC0 + ZD0) / 2), STONE_D, 'Cobblestone', name='PassageFloor', flat=True)
    for s in (-1, 1):
        B((0.8, 11.0, ZD0 - ZC0), (OX + s * 4.7, F + 5.5, (ZC0 + ZD0) / 2), STONE_D, 'Cobblestone', name='PassageWall')
    B((9.4, 0.6, ZD0 - ZC0), (OX, F + 11.3, (ZC0 + ZD0) / 2), STONE_D, 'Cobblestone', name='PassageTop', flat=True)
    B((8.6, 11.0, 0.3), (OX, F + 5.5, ZC0 + 0.2), (26, 18, 20), 'Cobblestone', name='PassageEnd', flat=True)

    # ================================================================ wall dressing: walnut panels below, star paper above
    def panels(x0, x1, z, face, axis='x'):
        """wainscot from x0 to x1 along one wall: frames, sunk panels, a rail. face = +1 / -1: the side it looks to"""
        L = x1 - x0; n = max(1, round(L / 2.7)); w = L / n
        P = (lambda u, y, o: (u, y, z + face * o)) if axis == 'x' else (lambda u, y, o: (z + face * o, y, u))
        S = (lambda a, b, d: (a, b, d)) if axis == 'x' else (lambda a, b, d: (d, b, a))
        L2 = L - 0.05
        B(S(L2, 4.34, 0.2), P((x0 + x1) / 2, F + 2.13, 0.06), WALNUT, name='Wainscot')
        B(S(L - 0.09, 0.47, 0.36), P((x0 + x1) / 2, F + 0.185, 0.16), WALNUT_D, name='Skirting')
        B(S(L - 0.13, 0.2, 0.43), P((x0 + x1) / 2, F + 4.4, 0.185), WALNUT_L, name='DadoRail'); B(S(L - 0.17, 0.16, 0.31), P((x0 + x1) / 2, F + 4.18, 0.125), WALNUT_D, name='DadoRailLow')
        for k in range(n):
            u = x0 + w * (k + 0.5)
            for (a, b, du, dy) in ((w * 0.72, 0.14, 0, 1.42), (w * 0.72, 0.14, 0, -1.42), (0.14, 2.98, w * 0.36, 0), (0.14, 2.98, -w * 0.36, 0)):
                B(S(a, b, 0.12), P(u + du, F + 2.25 + dy, 0.21), WALNUT_L, name='PanelFrame')
            B(S(w * 0.6, 2.4, 0.07), P(u, F + 2.25, 0.185), (94, 61, 40), name='PanelField')

    def paper(x0, x1, z, face, axis='x', y0=4.5, y1=HI - 0.03):
        """star wallpaper: square pieces of the picture, so the stars keep their shape"""
        L, H0 = x1 - x0, y1 - y0
        S0 = min(6.5, H0) if H0 < 9 else H0 / 2
        nx, ny = max(1, round(L / S0)), max(1, round(H0 / S0))
        P = (lambda u, y, o: (u, y, z + face * o)) if axis == 'x' else (lambda u, y, o: (z + face * o, y, u))
        yaw = (0 if face < 0 else 180) if axis == 'x' else (90 if face < 0 else 270)
        for i in range(nx):
            for j in range(ny):
                w, h = L / nx, H0 / ny
                B((w / 0.96, h / 0.92, 0.04), P(x0 + w * (i + 0.5), F + y0 + h * (j + 0.5), 0.02), NIGHT, 'Fabric', rot=(0, yaw, 0), name='StarPaper', transp=1, text={'text': '', 'image': A + 'wall_stars.png', 'bg': None, 'res': 512})
        B((L, H0, 0.03) if axis == 'x' else (0.03, H0, L), P((x0 + x1) / 2, F + (y0 + y1) / 2, 0.0), NIGHT, 'Fabric', name='PaperBack')

    zf = 116.8                                                                               # the fireplace's middle on the -X wall
    for z0, z1 in ((ZD1, zf - 4.2), (zf + 4.2, ZW0)):
        panels(z0, z1, OX - XI, +1, 'z'); paper(z0, z1, OX - XI, +1, 'z')
    for x0, x1 in ((OX - XI, OX - 3.7), (OX + 3.7, OX + XI)):
        panels(x0, x1, ZD1, +1); paper(x0, x1, ZD1, +1)
        panels(x0 - (0 if x0 < OX else -0.6), x1 - (0.6 if x0 < OX else 0), ZW0, -1); paper(x0 - (0 if x0 < OX else -0.6), x1 - (0.6 if x0 < OX else 0), ZW0, -1)
    paper(OX - 3.7, OX + 3.7, ZD1, +1, y0=10.3); paper(OX - 4.3, OX + 4.3, ZW0, -1, y0=12.0)
    paper(ZD1, ZW0, OX + XI, -1, 'z', y0=11.6)
    for x, z in ((-1, 1), (1, 1), (-1, -1), (1, -1)):                                        # stone corner shafts carrying the ceiling
        cx, cz = OX + x * (XI - 0.45), (ZW0 - 0.45 if z > 0 else ZD1 + 0.45)
        vcyl(cx, F - 0.2, cz, HI - 0.4, 0.9, STONE_L, 'Marble', name='CornerShaft'); vcyl(cx, F - 0.12, cz, 0.82, 1.24, STONE_L, 'Marble', name='ShaftFoot'); vcyl(cx, F + HI - 1.5, cz, 0.9, 1.3, GOLD, 'Metal', name='ShaftCap')
    # ceiling: heavy beams, the painted sky between them
    for x in (-8.6, 8.6):
        B((0.9, 1.1, ZW0 - ZD1), (OX + x, F + HI - 0.5, (ZD1 + ZW0) / 2), WALNUT, name='BeamLong')
    for k in range(5):
        z = ZD1 + 0.6 + k * (ZW0 - ZD1 - 1.2) / 4
        if k in (1, 2, 3):                                                                   # (the middle is open: the painted sky)
            for s in (-1, 1):
                B((3.6, 0.9, 0.7), (OX + s * 10.75, F + HI - 0.45, z), WALNUT, name='BeamShort')
        else:
            B((2 * XI, 0.9, 0.7), (OX, F + HI - 0.37, z), WALNUT, name='BeamCross')
    B((16.2 / 0.96, 0.06, 16.2 / 0.92), (OX, F + HI - 0.06, 116.8), (14, 16, 40), rot=(180, 0, 0), name='CeilingSky', transp=1, text={'text': '', 'image': A + 'ceiling.png', 'bg': None, 'face': 'Top', 'res': 1400, 'glow': 0.32})
    for s in (-1, 1):
        B((0.36, 0.3, 17.0), (OX + s * 8.0, F + HI - 0.2, 116.8), GOLD, 'Metal', name='SkyFrame'); B((16.4, 0.3, 0.36), (OX, F + HI - 0.21, 116.8 + s * 8.3), GOLD, 'Metal', name='SkyFrame')
    # the door and the window in stone
    arch_ring(ZD1 + 0.12, 5.6, 6.6, 0.75, 0.5, STONE_L, 'Marble', 'DoorStone')
    arch_ring(ZW0 - 0.12, 6.4, 7.7, 0.8, 0.5, STONE_L, 'Marble', 'WindowStone')
    B((8.4, 0.3, 1.0), (OX, F + 2.12, ZW0 - 0.3), STONE_L, 'Marble', name='WindowSill', flat=True)
    # curtains: heavy violet velvet, tied back
    for s in (-1, 1):
        for k in range(6):
            x = OX + s * (4.35 + k * 0.3)
            add('Cylinder', (4.6, 0.42 + 0.1 * (k % 2), 0.5), (x, F + 8.7, ZW0 - 0.75 - 0.08 * (k % 2)), VELVET if k % 2 else (92, 42, 108), 'Fabric', rot=(0, 0, 90 + s * (7 - k * 1.6)), name='Curtain')
            add('Cylinder', (6.0, 0.4 + 0.1 * (k % 2), 0.5), (OX + s * (4.95 + k * 0.2), F + 3.35, ZW0 - 0.76 - 0.08 * (k % 2)), VELVET if k % 2 else (92, 42, 108), 'Fabric', rot=(0, 0, 90 - s * (3 - k * 1.1)), name='Curtain')
        B((2.0, 0.34, 0.72), (OX + s * 5.35, F + 6.3, ZW0 - 0.78), GOLD, 'Fabric', rot=(0, 0, s * 8), name='CurtainTie')
    add('Cylinder', (13.6, 0.26, 0.26), (OX, F + 11.55, ZW0 - 0.8), BRASS, 'Metal', name='CurtainRod')
    for s in (-1, 1):
        add('Ball', (0.6, 0.6, 0.6), (OX + s * 6.95, F + 11.55, ZW0 - 0.8), BRASS, 'Metal', name='CurtainKnob')

    # ================================================================ the floor: his rug
    vcyl(OX, F, 114.6, 0.07, 12.8, (44, 28, 74), 'Fabric', name='Rug')
    B((12.8 / 0.96, 0.02, 12.8 / 0.92), (OX, F + 0.08, 114.6), (44, 28, 74), name='RugPicture', transp=1, text={'text': '', 'image': A + 'rug.png', 'bg': None, 'face': 'Top', 'res': 1024})

    # ================================================================ +X wall: bookcases
    PAL = [(128, 40, 40), (44, 74, 138), (52, 104, 66), (150, 112, 44), (84, 52, 116), (62, 62, 74), (140, 84, 50), (206, 190, 154), (92, 34, 58), (40, 92, 98)]

    nb = [0]

    def books(x, y, z0, z1, hmax, depth=1.05, gap=0.08):
        """a row of books on the +X wall, spines toward -X"""
        u = z0
        while u < z1 - 0.3:
            w, h = R.uniform(0.2, 0.5), hmax * R.uniform(0.62, 0.95)
            if R.random() < gap:
                u += R.uniform(0.3, 0.8); continue
            if u + w > z1:
                break
            c, d, lean = R.choice(PAL), depth * R.uniform(0.8, 1.0), R.choice((0,) * 7 + (6, -6)); nb[0] += 1; d = round(d / 0.06) * 0.06 + (0.03 if nb[0] % 2 else 0)      # neighbours never end in the same plane
            p = (x + (depth - d) / 2, y + h / 2 + (0.03 if lean else 0), u + w / 2)
            B((d, h, w - 0.02), p, c, 'Leather', rot=(lean, 0, 0), name='OfficeBook')
            if not lean and R.random() < 0.65:
                for q in (0.2, 0.76):
                    B((0.03, 0.06, w - 0.015), (p[0] - d / 2 - 0.012, y + h * q, p[2]), GOLD, 'Metal', name='BookBand')
            u += w + (0.27 if lean else 0.004)
    X1, SH = OX + XI, [0.55, 2.55, 4.45, 6.35, 8.25, 10.15]
    bays = [(ZD1 + 1.1, 112.0), (112.0, 119.0), (119.0, ZW0 - 1.1)]
    B((0.16, 11.2, bays[-1][1] - bays[0][0]), (X1 - 0.1, F + 5.6, (bays[0][0] + bays[-1][1]) / 2), WALNUT_D, 'WoodPlanks', name='CaseBack')
    for z in [b[0] for b in bays] + [bays[-1][1]]:
        B((1.7, 11.3, 0.34), (X1 - 0.95, F + 5.65, z), WALNUT, name='CasePost'); B((0.14, 10.2, 0.2), (X1 - 1.86, F + 5.7, z), GOLD, 'Metal', name='CaseTrim')
    B((1.95, 0.5, bays[-1][1] - bays[0][0] + 0.8), (X1 - 0.98, F + 11.5, (bays[0][0] + bays[-1][1]) / 2), WALNUT_L, name='CaseCrown')
    B((1.9, 0.5, bays[-1][1] - bays[0][0] + 0.7), (X1 - 0.96, F + 0.25, (bays[0][0] + bays[-1][1]) / 2), WALNUT_D, name='CaseFoot')
    for i, (z0, z1) in enumerate(bays):
        for j, y in enumerate(SH):
            niche = i == 1 and j == 2                                                        # the things he kept: a taller, lit compartment
            if i == 1 and j == 3:
                continue
            B((1.6, 0.14, z1 - z0 - 0.34), (X1 - 0.95, F + y, (z0 + z1) / 2), WALNUT_L, name='CaseShelf')
            if niche or j == len(SH) - 1:
                continue
            books(X1 - 0.86, F + y + 0.07, z0 + 0.24, z1 - 0.24, 1.72)
        for k in range(3):                                                                   # rolls, boxes and jars on the top board
            z = z0 + 1.2 + k * 2.1
            if (i + k) % 3 == 0:
                add('Cylinder', (1.7, 0.34, 0.34), (X1 - 0.95, F + SH[-1] + 0.24, z), (226, 210, 172), rot=(0, 90, 0), name='Scroll')
            elif (i + k) % 3 == 1:
                lathe(X1 - 0.95, F + SH[-1] + 0.07, z, 0.7, 0.95, [[0, -0.5], [0.42, -0.5], [0.5, -0.1], [0.34, 0.3], [0.22, 0.36], [0.24, 0.5], [0, 0.5]], (70, 96, 120), 'Marble', 'Jar')
            else:
                B((0.9, 0.6, 1.2), (X1 - 0.95, F + SH[-1] + 0.37, z), (120, 40, 46), 'Leather', name='KeepBox')
    # the lit compartment (z 112 .. 119, shelf y 4.52, 3.6 high): violet velvet, the boy's mask under glass, the little one's doll, an eye card
    zm, ys = 115.5, F + SH[2] + 0.07
    B((0.05, 3.56, 6.6), (X1 - 0.21, ys + 1.8, zm), VELVET, 'Fabric', name='NicheVelvet')
    lathe(X1 - 0.98, ys, zm, 1.5, 0.22, [[0, -0.5], [0.5, -0.5], [0.5, 0.2], [0.42, 0.5], [0, 0.5]], WALNUT_D, 'Wood', 'DomeFoot')
    add('Lathe', (1.36, 2.1, 1.36), (X1 - 0.98, ys + 0.22 + 1.05, zm), (226, 220, 246), 'Glass', name='GlassDome', transp=0.88, profile=[[0.5, -0.5], [0.5, 0.05], [0.46, 0.24], [0.34, 0.4], [0.16, 0.48], [0.0, 0.5], [0.0, 0.47], [0.15, 0.45], [0.32, 0.37], [0.44, 0.22], [0.475, 0.04], [0.475, -0.5]])
    vcyl(X1 - 0.98, ys + 0.2, zm, 0.72, 0.07, BRASS, 'Metal', name='MaskStand')
    for i, c, mat in ((0, (242, 234, 214), 'SmoothPlastic'), (1, (44, 22, 92), 'SmoothPlastic'), (2, (150, 100, 246), 'SmoothPlastic')):
        add('Sculpt', (0.86, 0.86, 0.86), (X1 - 1.02, ys + 1.2, zm), c, mat, rot=(0, 90, 0), name='KeptMask', ref='eni_mask', refI=i)
    for i, c in ((0, (104, 62, 190)), (1, (244, 238, 222)), (2, (38, 22, 74)), (3, (196, 164, 255))):
        add('Sculpt', (1.5, 1.5, 1.5), (X1 - 1.0, ys + 0.78, zm + 2.1), c, rot=(0, 80, 0), name='KeptDoll', ref='eni_doll', refI=i)
    B((0.08, 1.5, 1.2), (X1 - 0.66, ys + 0.74, zm - 2.05), GOLD, 'Metal', rot=(0, 0, -12), name='CardFrame')
    B((1.0, 1.28, 0.03), (X1 - 0.72, ys + 0.75, zm - 2.05), (222, 208, 255), rot=(0, 90, 0), name='KeptCard', transp=1, text={'text': '', 'image': '/shared/marks/eye_card.png', 'bg': None, 'res': 300})
    vcyl(X1 - 1.3, ys + 3.5, zm, 0.12, 0.34, BRASS, 'Metal', name='NicheLamp'); vcyl(X1 - 1.3, ys + 3.31, zm, 0.22, 0.07, BRASS, 'Metal', name='NicheLamp')                                     # a little brass lamp under the shelf
    add('Ball', (0.2, 0.2, 0.2), (X1 - 1.3, ys + 3.27, zm), (170, 120, 255), 'Neon', name='NicheGlow', transp=0.3, light={'color': [160, 104, 255], 'i': 2.4, 'r': 7})
    for z in (zm - 1.0, zm + 1.0):
        E['candle'](X1 - 1.35, ys, z, h=0.55, d=0.2, lit=False)
    # the ladder on its rail
    add('Cylinder', (bays[-1][1] - bays[0][0], 0.16, 0.16), (X1 - 2.02, F + 10.4, (bays[0][0] + bays[-1][1]) / 2), BRASS, 'Metal', rot=(0, 90, 0), name='LadderRail')
    for dz in (-0.7, 0.7):
        B((0.16, 10.9, 0.2), (X1 - 2.72, F + 5.3, 122.6 + dz), OAK, rot=(0, 0, -7.4), name='LadderSide')
    for k in range(9):
        y = 0.9 + k * 1.12
        add('Cylinder', (1.36, 0.14, 0.14), (X1 - 2.72 + (y - 5.3) * math.tan(rad(7.4)), F + y, 122.6), OAK, 'Wood', rot=(0, 90, 0), name='LadderRung')

    # ================================================================ -X wall: the fireplace
    X0 = OX - XI
    B((1.6, 6.0, 1.5), (X0 + 0.8, F + 3.0, zf - 3.35), STONE_L, 'Marble', name='HearthPier'); B((1.6, 6.0, 1.5), (X0 + 0.8, F + 3.0, zf + 3.35), STONE_L, 'Marble', name='HearthPier')
    B((1.7, 1.3, 8.4), (X0 + 0.85, F + 5.6, zf), STONE_L, 'Marble', name='HearthLintel', flat=True)
    B((2.2, 0.36, 9.0), (X0 + 1.1, F + 6.42, zf), WALNUT, name='Mantel')
    B((0.3, 5.0, 5.2), (X0 + 0.16, F + 2.5, zf), (34, 28, 28), 'Brick', name='HearthBack', flat=True)
    B((3.5, 0.24, 8.6), (X0 + 1.66, F + 0.12, zf), STONE_D, 'Slate', name='HearthStone', flat=True)
    B((1.1, HI - 6.6, 7.4), (X0 + 0.55, F + 6.6 + (HI - 6.6) / 2, zf), STONE, 'Cobblestone', name='ChimneyBreast', dmap=0.16, dstep=0.16)
    for s in (-1, 1):                                                                        # carved shields on the piers: a star each
        B((0.05, 1.0, 1.0), (X0 + 1.63, F + 4.0, zf + s * 3.35), GOLD, 'Metal', rot=(45, 0, 0), name='HearthStar'); B((0.07, 0.42, 0.42), (X0 + 1.64, F + 4.0, zf + s * 3.35), VELVET, 'Metal', rot=(45, 0, 0), name='HearthStarIn')
        add('Cylinder', (1.5, 0.16, 0.16), (X0 + 1.3, F + 0.75, zf + s * 1.6), IRON, 'Metal', name='FireDog'); B((0.16, 1.2, 0.16), (X0 + 2.0, F + 0.8, zf + s * 1.6), IRON, 'Metal', name='FireDogPost'); add('Ball', (0.34, 0.34, 0.34), (X0 + 2.0, F + 1.5, zf + s * 1.6), BRASS, 'Metal', name='FireDogKnob')
    for k, (dz, yy, rr) in enumerate(((-0.2, 0.92, 6), (0.35, 0.98, -8), (0.0, 1.34, 14))):
        add('Cylinder', (3.6 - k * 0.5, 0.5, 0.5), (X0 + 0.95 + 0.25 * (k % 2), F + yy, zf + dz), (54, 34, 26), 'Wood', rot=(0, 90 + rr, 0), name='FireLog')
    add('Ball', (0.9, 0.34, 2.4), (X0 + 1.05, F + 0.55, zf), (255, 104, 30), 'Neon', name='FireCoals', light={'color': [255, 140, 70], 'i': 13, 'r': 19, 'flicker': True})
    K.ambient.append({'kind': 'fire', 'center': [X0 + 1.05, F + 0.8, zf], 'radius': 0.75, 'height': 2.1, 'n': 26, 'size': 1.0, 'speed': 1.9})
    K.emit('embers', [X0 + 1.1, F + 1.2, zf], 50, box=[0.3, 0.1, 0.8], n=9)
    for dz, h in ((-3.7, 0.7), (-3.2, 1.0), (3.6, 0.85)):
        E['candle'](X0 + 1.3, F + 6.6, zf + dz, h=h, d=0.24, lit=False)
    lathe(X0 + 1.2, F + 6.6, zf + 2.6, 0.8, 1.2, [[0, -0.5], [0.4, -0.5], [0.14, -0.3], [0.5, 0.05], [0.48, 0.35], [0.3, 0.5], [0, 0.5]], SILVER, 'Metal', 'SilverUrn')

    # ================================================================ the desk
    DX, DZ = OX + 6.4, 119.6
    B((7.0, 0.32, 3.5), (DX, F + 2.86, DZ), WALNUT_L, name='DeskTop'); B((6.4, 0.05, 2.9), (DX, F + 3.035, DZ), (58, 32, 74), 'Leather', name='DeskLeather')
    B((6.6, 0.14, 3.1), (DX, F + 2.64, DZ), GOLD, 'Metal', name='DeskTrim')
    for s in (-1, 1):
        B((1.9, 2.5, 3.0), (DX + s * 2.35, F + 1.32, DZ), WALNUT, name='DeskPedestal'); B((2.1, 0.24, 3.2), (DX + s * 2.35, F + 0.12, DZ), WALNUT_D, name='DeskFoot')
        B((1.3, 1.7, 0.08), (DX + s * 2.35, F + 1.4, DZ - 1.53), WALNUT_L, name='DeskPanel'); B((0.62, 0.62, 0.06), (DX + s * 2.35, F + 1.4, DZ - 1.59), GOLD, 'Metal', rot=(0, 0, 45), name='DeskStar')
        for k in range(3):
            B((1.5, 0.62, 0.08), (DX + s * 2.35, F + 0.62 + k * 0.76, DZ + 1.53), WALNUT_L, name='DeskDrawer'); add('Ball', (0.16, 0.16, 0.16), (DX + s * 2.35, F + 0.62 + k * 0.76, DZ + 1.62), BRASS, 'Metal', name='DeskKnob')
    B((2.9, 2.0, 0.14), (DX, F + 1.6, DZ - 1.3), WALNUT, name='DeskModesty')
    top = F + 3.06
    B((1.5, 0.1, 1.1), (DX - 0.35, top + 0.05, DZ + 0.35), (238, 228, 200), name='Ledger', rot=(0, 4, 0)); B((1.62, 0.07, 1.2), (DX - 0.35, top + 0.005, DZ + 0.35), (92, 34, 58), 'Leather', rot=(0, 4, 0), name='LedgerCover')
    for k in range(5):
        B((1.1 - 0.12 * (k % 3), 0.012, 0.03), (DX - 0.35, top + 0.108, DZ + 0.02 + k * 0.17), (60, 50, 70), rot=(0, 4, 0), name='LedgerLine')
    lathe(DX + 0.95, top, DZ + 0.2, 0.42, 0.4, [[0, -0.5], [0.5, -0.5], [0.42, 0.1], [0.22, 0.3], [0.28, 0.5], [0, 0.5]], (40, 36, 60), 'Glass', 'Inkwell', transp=0.35)
    add('Ribbon', (1, 1, 1), (DX + 0.95, top + 0.35, DZ + 0.2), (240, 236, 226), 'Fabric', name='Quill', path=[[0, 0, 0], [0.12, 0.5, 0.05], [0.42, 1.1, 0.12], [0.86, 1.42, 0.1]], ups=[[1, 0, 0], [0.8, 0.4, 0], [0.4, 1, 0], [0.2, 1, 0]], w=0.26, dside=True)
    for k in range(4):                                                                       # letters, some still sealed
        B((0.9, 0.04, 0.62), (DX - 2.35 + 0.05 * k, top + 0.022 + k * 0.045, DZ - 0.5 + 0.04 * k), (236, 226, 200), rot=(0, 12 - 9 * k, 0), name='Letter')
    vcyl(DX - 2.2, top + 0.2, DZ - 0.38, 0.05, 0.22, (150, 30, 40), name='LetterSeal')
    for k, (h, c) in enumerate(((0.34, (62, 62, 74)), (0.3, (44, 74, 138)), (0.36, (120, 40, 46)))):
        B((1.25 - 0.1 * k, h - 0.02, 1.7 - 0.12 * k), (DX + 2.5, top + (0.17, 0.49, 0.82)[k], DZ - 0.5), c, 'Leather', rot=(0, (8, -12, 5)[k], 0), name='DeskBook'); B((1.2 - 0.1 * k, h - 0.12, 1.62 - 0.12 * k), (DX + 2.45, top + (0.17, 0.49, 0.82)[k], DZ - 0.5), (232, 220, 190), rot=(0, (8, -12, 5)[k], 0), name='DeskBookPages')
    # the three-armed candlestick
    cx, cz = DX - 2.7, DZ + 0.8
    lathe(cx, top, cz, 0.9, 1.5, [[0, -0.5], [0.5, -0.5], [0.42, -0.4], [0.12, -0.32], [0.09, 0.1], [0.16, 0.2], [0.08, 0.3], [0.1, 0.5], [0, 0.5]], SILVER, 'Metal', 'Candlestick')
    for s in (-1, 1):
        add('Torus', (0.95, 0.95, 0.5), (cx + s * 0.45, top + 1.45, cz), SILVER, 'Metal', rot=(0, 0, 180), name='CandleArm', tube=0.05, arc=180)
        E['candle'](cx + s * 0.92, top + 1.4, cz, h=0.6, d=0.2, lit=False)
    E['candle'](cx, top + 1.5, cz, h=0.7, d=0.2, lit=False)
    lamp = lambda x, y, z, i, r: add('Ball', (0.1, 0.1, 0.1), (x, y, z), (255, 186, 110), 'Neon', name='CandleGlow', transp=1, light={'color': [255, 186, 110], 'i': i, 'r': r, 'flicker': True})
    lamp(cx, top + 3.4, cz, 8, 13)
    # a crystal ball on claw feet: a little grey mist inside
    lathe(DX + 1.9, top, DZ + 0.95, 0.7, 0.3, [[0, -0.5], [0.5, -0.5], [0.3, 0.1], [0.42, 0.5], [0, 0.4]], BRASS, 'Metal', 'BallFoot')
    add('Ball', (0.95, 0.95, 0.95), (DX + 1.9, top + 0.72, DZ + 0.95), (214, 204, 255), 'Glass', name='CrystalBall', transp=0.55); add('Ball', (0.5, 0.42, 0.5), (DX + 1.9, top + 0.7, DZ + 0.95), (176, 140, 255), 'Neon', name='CrystalMist', transp=0.72)
    # his chair, half turned as if he had just stood up
    ch = lambda dx, y, dz: (DX + 0.4 + cos(rad(24)) * dx + sin(rad(24)) * dz, F + y, DZ + 3.9 - sin(rad(24)) * dx + cos(rad(24)) * dz)
    for dx in (-0.95, 0.95):
        for dz in (-0.85, 0.85):
            B((0.26, 1.7 if dz < 0 else 5.9, 0.26), ch(dx, 0.85 if dz < 0 else 2.95, dz), WALNUT_D, rot=(0, 24, 0), name='ChairLeg')
        B((0.24, 0.2, 1.9), ch(dx, 2.95, 0.0), WALNUT_L, rot=(0, 24, 0), name='ChairArm'); B((0.2, 1.0, 0.2), ch(dx, 2.4, -0.72), WALNUT_D, rot=(0, 24, 0), name='ChairArmPost')
    B((2.1, 0.3, 1.9), ch(0, 1.72, 0), WALNUT, rot=(0, 24, 0), name='ChairSeat'); B((1.8, 0.24, 1.6), ch(0, 1.95, -0.02), VELVET, 'Fabric', rot=(0, 24, 0), name='ChairCushion')
    B((1.7, 3.5, 0.2), ch(0, 3.95, 0.86), VELVET, 'Fabric', rot=(0, 24, 0), name='ChairBack'); B((2.2, 0.36, 0.32), ch(0, 5.85, 0.86), GOLD, 'Metal', rot=(0, 24, 0), name='ChairCrest')
    for dx in (-0.95, 0.95):
        add('Ball', (0.38, 0.38, 0.38), ch(dx, 6.1, 0.86), GOLD, 'Metal', name='ChairKnob')

    # ================================================================ by the window: telescope and star globe
    tx, tz = OX + 8.8, 126.2                                                                 # (left of the window it stuck out of Ren's head in the key shot)
    for k in range(3):
        a = rad(k * 120 + 20); rod((tx + sin(a) * 1.5, F, tz + cos(a) * 1.5), (tx + sin(a) * 0.12, F + 4.1, tz + cos(a) * 0.12), 0.17, OAK, name='TripodLeg')
    add('Ball', (0.5, 0.5, 0.5), (tx, F + 4.1, tz), BRASS, 'Metal', name='TripodHead')
    aim = (0, -112, 24)                                                                        # points up and out of the window
    for L0, d, off, c in ((2.2, 0.62, -0.9, BRASS), (1.8, 0.5, 0.95, (120, 84, 50)), (1.0, 0.4, 2.2, BRASS)):
        a, e = rad(aim[1]), rad(aim[2])
        ux, uy, uz = cos(e) * cos(a), sin(e), -cos(e) * sin(a)
        add('Cylinder', (L0, d, d), (tx - ux * off, F + 4.55 - uy * off, tz - uz * off), c, 'Metal' if c is BRASS else 'Leather', rot=aim, name='Telescope')
    gx, gz = OX - 9.4, 107.6                                                                   # the globe of stars, near the door
    lathe(gx, F, gz, 1.8, 1.9, [[0, -0.5], [0.5, -0.5], [0.4, -0.4], [0.12, -0.25], [0.1, 0.3], [0.3, 0.5], [0, 0.5]], WALNUT, 'Wood', 'GlobeFoot')
    add('Ball', (2.3, 2.3, 2.3), (gx, F + 3.2, gz), (30, 36, 84), 'SmoothPlastic', name='StarGlobe'); add('Torus', (2.8, 2.8, 2.8), (gx, F + 3.2, gz), BRASS, 'Metal', rot=(0, 30, 23), name='GlobeRing', tube=0.022); add('Torus', (2.86, 2.86, 2.86), (gx, F + 3.2, gz), BRASS, 'Metal', rot=(90, 0, 0), name='GlobeRing', tube=0.03)
    for k in range(40):
        a, u = R.uniform(0, 6.28), R.uniform(-0.9, 0.9); q = math.sqrt(1 - u * u) * 1.15; s = R.uniform(0.04, 0.09)
        add('Ball', (s, s, s), (gx + cos(a) * q, F + 3.2 + u * 1.15, gz + sin(a) * q), (255, 226, 150), 'Neon', name='GlobeStar')
    # the tall clock: moon face, stopped at five to twelve
    kx, kz = OX - XI + 1.0, 122.9
    B((1.4, 9.0, 2.0), (kx - 0.1, F + 4.5, kz), WALNUT, name='ClockCase'); B((1.6, 0.5, 2.3), (kx - 0.05, F + 0.25, kz), WALNUT_D, name='ClockFoot'); B((1.6, 0.4, 2.3), (kx - 0.05, F + 9.1, kz), WALNUT_L, name='ClockTop')
    add('Cylinder', (0.1, 1.6, 1.6), (kx + 0.63, F + 7.7, kz), (240, 230, 206), name='ClockFace'); add('Torus', (1.75, 1.75, 1.0), (kx + 0.66, F + 7.7, kz), GOLD, 'Metal', rot=(0, 90, 0), name='ClockRim', tube=0.05)
    B((0.03, 0.62, 0.07), (kx + 0.71, F + 7.99, kz + 0.02), (30, 26, 30), rot=(-5, 0, 0), name='ClockHand'); B((0.03, 0.44, 0.09), (kx + 0.73, F + 7.9, kz + 0.06), (30, 26, 30), rot=(-16, 0, 0), name='ClockHand')
    B((0.06, 4.4, 1.1), (kx + 0.62, F + 3.9, kz), (60, 42, 60), 'Glass', name='ClockGlass', transp=0.55); B((0.04, 3.2, 0.06), (kx + 0.5, F + 4.4, kz), BRASS, 'Metal', name='ClockRodA'); add('Cylinder', (0.08, 0.7, 0.7), (kx + 0.52, F + 2.8, kz), BRASS, 'Metal', name='ClockBob')
    # a floor candelabra by the door, a stand with his travelling cloak on the other side
    fx, fz = OX - 5.2, 106.6
    lathe(fx, F, fz, 1.5, 5.6, [[0, -0.5], [0.5, -0.5], [0.4, -0.465], [0.08, -0.44], [0.06, 0.0], [0.12, 0.03], [0.06, 0.06], [0.06, 0.46], [0.14, 0.5], [0, 0.5]], IRON, 'Metal', 'FloorCandle')
    add('Torus', (2.0, 2.0, 2.0), (fx, F + 5.3, fz), IRON, 'Metal', rot=(90, 0, 0), name='CandleHoop', tube=0.03)
    for k in range(5):
        a = rad(k * 72); E['candle'](fx + sin(a) * 1.0, F + 5.35, fz + cos(a) * 1.0, h=0.5 + 0.12 * (k % 3), d=0.2, lit=False)
        rod((fx, F + 5.3, fz), (fx + sin(a), F + 5.3, fz + cos(a)), 0.07, IRON, 'Metal', 'CandleSpoke')
    lamp(fx, F + 7.4, fz, 9, 14); lamp(X1 - 1.6, ys + 1.9, zm, 3.0, 7)
    # smoke curling up from every group of candles, violet sparks round the things he kept
    for q in ((fx, F + 6.6, fz), (cx, top + 2.7, cz), (X0 + 1.3, F + 7.9, zf - 3.4), (X1 - 1.35, ys + 1.3, zm - 1.0)):
        K.emit('smoke', list(q), 45, box=[0.45, 0.05, 0.45], n=9, size=[0.06, 0.55], vel=[0.05, 0.75, 0.02], op=0.17)
    K.emit('motes', [X1 - 1.4, ys + 1.6, zm], 40, box=[0.5, 1.2, 2.9], n=34, vel=[0, 0.18, 0], size=[0.05, 0.02], cols=[[0.66, 0.44, 1], [0.84, 0.7, 1]])
    K.dust([OX, F + 6, 117], [10, 5, 10], 170)


def tower(K):
    """the outside: tower, back wall of the castle, lawn, path, old wall, forest"""
    office(K)
    E = kit(K.add); E['AMBIENT'] = K.ambient
    R = random.Random(512)
    add, vcyl = K.add, K.vcyl
    STONE, STONE_D, STONE_L, NAVY = E['STONE'], E['STONE_D'], E['STONE_L'], E['NAVY']
    B = lambda size, pos, c, mat='Cobblestone', rot=None, name='Tower', **kw: add('Block', size, pos, c, mat, rot=rot, name=name, **kw)
    top = F + HI + 5.6                                                                        # 25.8: where the roof starts
    zm = (ZC0 + ZW1) / 2
    B((2 * XO + 1.0, 1.4, ZW1 - ZC0 + 0.5), (OX, 0.7, zm + 0.25), STONE_D, name='TowerPlinth', dmap=0.16, dstep=0.22)
    for y, w in ((F - 0.5, 0.5), (top - 0.6, 0.9)):                                            # string course at the floor, cornice under the roof
        B((2 * XO + w, 0.7, 0.6), (OX, y, ZW1 + 0.16 * w), STONE_L, name='TowerBand')
        for s in (-1, 1):
            B((0.6, 0.7, ZW1 - ZC0), (OX + s * (XO + 0.16 * w), y, zm), STONE_L, name='TowerBand')
    for s in (-1, 1):                                                                         # light corner stones, long and short in turn
        for k in range(16):
            y = 1.9 + k * 1.52
            if y > top - 1.2:
                break
            long_ = k % 2 == 0
            B((1.9 if long_ else 1.2, 1.4, 1.2 if long_ else 1.9), (OX + s * (XO - (0.85 if long_ else 0.5)), y, ZW1 - (0.48 if long_ else 0.83)), STONE_L, name='CornerStone', flat=True)
    # the window from outside: a deep stone frame, a hood, a sill on brackets
    ring = 15
    for k in range(ring):
        a = math.pi * (k + 0.5) / ring; r = 3.65
        big = k == ring // 2
        B((math.pi * 4.1 / ring - 0.05, 0.95 + (0.4 if big else 0), 0.6 + (0.14 if big else 0.05 * (k % 2))), (OX + cos(a) * (r + (0.16 if big else 0)), F + 7.7 + sin(a) * (r + (0.16 if big else 0)), ZW1 + 0.14), STONE_L, rot=(0, 0, math.degrees(a) - 90), name='WindowOut', flat=True)
    for s in (-1, 1):
        for k in range(4):
            B((0.95 + 0.18 * (k % 2), 5.5 / 4 - 0.04, 0.6 + 0.05 * (k % 2)), (OX + s * (3.68 + 0.09 * (k % 2)), F + 2.2 + 5.5 * (k + 0.5) / 4, ZW1 + 0.14), STONE_L, name='WindowOut', flat=True)
        B((0.8, 1.1, 0.7), (OX + s * 2.9, F + 1.35, ZW1 + 0.3), STONE_L, name='SillBracket')
    B((9.0, 0.5, 1.5), (OX, F + 2.15, ZW1 + 0.4), STONE_L, 'Marble', name='SillOut', flat=True)
    # slim leaded windows on the two sides, a round one high above
    for s in (-1, 1):
        for z in (110.5, 121.5):
            E['arch_window'](OX + s * (XO + 0.1), F + 6.4, z, 1.9, 5.0, (96, 104, 150), yaw=270 if s > 0 else 90, name='TowerSide')
    for s in (-1, 1):                                                                         # two iron lanterns beside the window
        lx, ly, lz = OX + s * 6.6, F + 8.2, ZW1 + 1.15
        B((0.16, 0.16, 1.2), (lx, ly + 1.0, ZW1 + 0.6), IRON, 'Metal', name='WallLampArm'); add('Hex', (1.0, 0.85, 0.85), (lx, ly, lz), (255, 226, 190), 'Glass', rot=(0, 0, 90), name='WallLampGlass', transp=0.6)
        add('Cone', (0.6, 1.2, 1.2), (lx, ly + 0.8, lz), IRON, 'Metal', rot=(0, 0, 90), name='WallLampRoof'); vcyl(lx, ly - 0.62, lz, 0.14, 0.9, IRON, 'Metal', name='WallLampFoot')
        add('Flame', (0.24, 0.55, 0.24), (lx, ly - 0.1, lz), (255, 170, 70), 'Neon', name='WallLampFlame', transp=0.15)
    # the roof: a wizard's hat of blue shingles, a crescent moon on the tip
    zr, w, d, h = (100.0 + ZW1) / 2, 2 * XO + 3.0, ZW1 - 100.0 + 3.0, 20.0
    add('Sculpt', (w / 2, h / 2, d / 2), (OX, top + h / 2, zr), NAVY, 'SmoothPlastic', name='TowerRoofB', ref='p3_roof', refI=0)
    B((w - 0.2, 0.5, d - 0.2), (OX, top - 0.02, zr), WALNUT_D, 'Wood', name='RoofEave')

    def moon(x, y, z, s):
        vcyl(x, y - 1.6 * s, z, 2.0 * s, 0.2 * s, IRON, 'Metal', name='MoonRod'); add('Ball', (0.62 * s, 0.62 * s, 0.62 * s), (x, y - 0.1 * s, z), GOLD, 'Metal', name='MoonBall')
        n = 13
        for k in range(n):                                                                    # a crescent: thick in the middle, running out to two points
            a = rad(130 + 280 * (k + 0.5) / n - 90 + 50); u = abs(2 * (k + 0.5) / n - 1); t_ = 0.52 * (1 - u ** 1.6) + 0.07
            B((math.pi * 2 * 0.95 * s * 280 / 360 / n + 0.03, t_ * s, 0.2 * s), (x + cos(a) * 0.95 * s, y + 1.25 * s + sin(a) * 0.95 * s, z), SILVER, 'Metal', rot=(0, 0, math.degrees(a) + 90), name='MoonVane')
    moon(OX, top + h + 0.4, zr, 1.25)
    # a round turret hanging on the corner beside the window, its own little hat; warm light inside: his bedroom
    qx, qz, qr = OX + XO + 0.4, ZW1 - 0.2, 3.7
    for k in range(5):                                                                        # the corbel it stands on
        vcyl(qx, 8.6 + k * 0.95, qz, 0.97, 2 * qr * (0.3 + 0.155 * k), STONE_L if k % 2 else STONE_D, 'Cobblestone', name='TurretCorbel')
    vcyl(qx, 13.3, qz, 17.0, 2 * qr, STONE, 'Cobblestone', name='Turret'); vcyl(qx, 29.7, qz, 0.8, 2 * qr + 0.7, STONE_L, 'Cobblestone', name='TurretRim'); vcyl(qx, 20.6, qz, 0.6, 2 * qr + 0.3, STONE_L, 'Cobblestone', name='TurretBand')
    add('Sculpt', (qr + 0.75, 7.0, qr + 0.75), (qx, 37.4, qz), NAVY, 'SmoothPlastic', name='TurretHat', ref='p3_hat', refI=0); moon(qx + 0.42, 44.7, qz, 0.62)
    for a in (180, 118, 242):
        E['arch_window'](qx - sin(rad(a)) * (qr + 0.02), 24.4, qz - cos(rad(a)) * (qr + 0.02), 1.5, 3.1, (255, 196, 110), yaw=a, glow=True, name='TurretWin')
    # the chimney over his fireplace, a little crooked, smoking
    hx, hz = OX - XI + 0.9, 116.8
    B((3.0, 17.0, 3.6), (hx, top + 7.4, hz), STONE_D, rot=(0, 0, 1.6), name='Chimney'); B((3.8, 0.9, 4.4), (hx - 0.24, top + 15.9, hz), STONE_L, rot=(0, 0, 1.6), name='ChimneyCap')
    for dz in (-0.9, 0.9):
        vcyl(hx - 0.3, top + 16.2, hz + dz, 1.7, 1.2, (150, 92, 66), 'Concrete', name='ChimneyPot')
        K.emit('smoke', [hx - 0.3, top + 18.2, hz + dz], 160, box=[0.3, 0.1, 0.3], n=16, size=[0.9, 4.2], vel=[0.7, 1.7, 0.2], life=[3, 6], op=0.34, cols=[[0.22, 0.16, 0.17]])
    # a small dormer in the roof, lit
    B((3.0, 3.4, 4.0), (OX, top + 4.0, ZW1 - 2.4), STONE, name='Dormer'); add('Extrude', (4.6, 1, 1), (OX, top + 5.7, ZW1 - 2.3), NAVY, 'RoofShingles', rot=(0, 90, 0), name='DormerRoof', profile=[[-2.1, 0], [0, 2.6], [2.1, 0]], bevel=0)
    E['arch_window'](OX, top + 3.8, ZW1 - 0.38, 1.3, 1.9, (255, 196, 110), yaw=180, glow=True, name='DormerWin')

    # ================================================================ the back of the castle
    ZB = 96.0
    for x in (-42, -34.5, 2.5, 13, 24, 35, 42.5):                                              # buttresses
        for k, (hh, dd) in enumerate(((14, 3.2), (24, 2.2), (31, 1.3))):
            B((2.4 - 0.2 * k, hh, dd), (x, hh / 2 + 0.05, ZB + dd / 2), STONE if k else STONE_D, name='Buttress')
    for y in (8.0, 22.5):
        for x in (-38.2, 7.8, 18.5, 29.5, 38.8):
            E['arch_window'](x, y, ZB + 0.12, 2.9, 5.6, (104, 116, 160), yaw=180, name='BackWin')
    B((90.3, 1.1, 0.7), (0, 15.0, ZB + 0.3), STONE_L, name='BackBand'); B((90.3, 1.2, 0.9), (0, 33.2, ZB + 0.4), STONE_L, name='BackCornice')
    for k in range(23):
        if abs(-44 + 4 * k - 0) > 7.5:
            B((2.4, 2.4, 2.4), (-44 + 4 * k, 35.4, ZB - 1.2), STONE, name='BackMerlon')
    # ivy: climbing from the ground beside the window and up the old wall
    K.ivy(OX - 8.6, 0.0, ZW1 + 0.02, 180, 7.5, 23, seed=3); K.ivy(OX + 8.4, 0.0, ZW1 + 0.02, 180, 5.0, 12, seed=4); K.ivy(OX - XO - 0.02, 0.0, 122, 90, 8.0, 18, seed=5)
    for x, h, w, s in ((-40, 20, 8, 6), (6.5, 26, 9, 7), (20.5, 15, 7, 8), (32, 28, 10, 9), (40, 18, 6, 10)):
        K.ivy(x, 0.0, ZB + 0.02, 180, w, h, seed=s)
    # bushes along the foot of the walls, broken in front of the window
    for x, z, w in ((OX - 10, 132.2, 7), (OX + 10, 132.2, 7), (-38, 99.4, 9), (12, 99.4, 14), (32, 99.4, 13)):
        K.hedge(x, z, w, 2.2, 2.0)

    # ================================================================ lawn, path, the old wall
    n = 0
    z = 134.5
    while z < 207:                                                                            # worn stepping stones, no two alike
        w = R.uniform(2.6, 3.6)
        x = OX + 0.5 * sin(z / 7.5) + R.uniform(-0.25, 0.25) + (2.6 * sin((z - CZ) / 9.0) * min(1, max(0, (z - 205) / 14)))
        add('Rock', (w, 0.5, R.uniform(1.7, 2.3)), (x, 0.02, z), R.choice([(150, 144, 136), (164, 158, 148), (138, 134, 130)]), 'Slate', rot=(0, R.uniform(-20, 20), 0), name='PathStone', seed=n % 7 + 1)
        z += R.uniform(2.3, 2.9); n += 1
    ZL = 200.0
    x = -66.0
    while x < 40:                                                                             # dry-stone wall, crumbling toward the gap
        gap = abs(x + 1.6 - OX)
        if gap < 4.4:
            x += 1.0; continue
        L = R.uniform(2.2, 3.6)
        for j in range(4):
            if j == 3 and (R.random() < 0.45 or gap < 7):
                continue
            add('Rock', (L * R.uniform(0.86, 1.08), 1.05, 1.9 - 0.14 * j), (x + L / 2 + R.uniform(-0.3, 0.3), 0.45 + j * 0.82, ZL + R.uniform(-0.12, 0.12)), R.choice([(132, 128, 122), (118, 116, 112), (146, 140, 130)]), 'Slate', rot=(0, R.uniform(-6, 6), R.uniform(-3, 3)), name='OldWall', seed=(int(x * 3) + j) % 9 + 1)
        x += L * 0.94
    for k in range(7):                                                                        # fallen stones
        add('Rock', (R.uniform(0.8, 1.5), R.uniform(0.6, 1.0), R.uniform(0.8, 1.3)), (OX + R.choice((-1, 1)) * R.uniform(5, 13), 0.28, ZL + R.choice((-1, 1)) * R.uniform(1.8, 3.2)), (126, 122, 118), 'Slate', rot=(0, R.uniform(0, 90), 0), name='FallenStone', seed=k + 2)
    for s in (-1, 1):                                                                         # two gate posts with lanterns
        px = OX + s * 5.0
        B((1.9, 6.4, 1.9), (px, 3.2, ZL), STONE_D, name='GatePost'); B((2.4, 0.5, 2.4), (px, 6.6, ZL), STONE_L, name='GatePostCap', flat=True)
        vcyl(px, 6.85, ZL, 0.2, 1.1, IRON, 'Metal', name='PostLampFoot')
        add('Hex', (1.3, 1.1, 1.1), (px, 7.7, ZL), (255, 226, 190), 'Glass', rot=(0, 0, 90), name='PostLampGlass', transp=0.6)
        add('Cone', (0.8, 1.6, 1.6), (px, 8.75, ZL), IRON, 'Metal', rot=(0, 0, 90), name='PostLampRoof')
        for k in range(6):
            a = rad(60 * k + 30); vcyl(px + sin(a) * 0.55, 7.05, ZL + cos(a) * 0.55, 1.3, 0.07, IRON, 'Metal', name='PostLampBar')
        add('Flame', (0.3, 0.7, 0.3), (px, 7.6, ZL), (255, 170, 70), 'Neon', name='PostLampFlame', transp=0.15, light={'color': [255, 170, 90], 'i': 7, 'r': 15, 'flicker': True})
    # one leaf of the iron gate still hangs, half open; the other lies in the grass
    gx, gz, ga = OX - 3.95, ZL + 0.2, 62
    for k in range(6):
        u = 0.25 + k * 0.62; px, pz = gx + cos(rad(ga)) * u, gz + sin(rad(ga)) * u
        vcyl(px, 0.5, pz, 4.4 + 0.5 * sin(k / 5 * math.pi), 0.13, IRON, 'Metal', name='IronGate'); add('Cone', (0.4, 0.26, 0.26), (px, 5.08 + 0.5 * sin(k / 5 * math.pi), pz), IRON, 'Metal', rot=(0, 0, 90), name='IronGateTip', sides=4)
    for y in (1.1, 4.1):
        B((3.5, 0.16, 0.12), (gx + cos(rad(ga)) * 1.78, y, gz + sin(rad(ga)) * 1.78), IRON, 'Metal', rot=(0, -ga, 0), name='IronGateBar')
    sx, sz = OX + 9.0, ZL - 2.6                                                                # the board
    for dx in (-1.9, 1.9):
        B((0.34, 4.6, 0.34), (sx + dx, 2.3, sz), (92, 66, 46), 'Wood', rot=(0, 0, 2 if dx > 0 else -3), name='SignPost')
    for k in range(3):
        B((5.0 - 0.15 * k, 0.78, 0.2), (sx + 0.05 * (k - 1), 2.55 + k * 0.82, sz - 0.24), ((108, 78, 54), (98, 70, 48), (116, 84, 58))[k], 'Wood', rot=(0, 0, (1.2, -0.8, 0.5)[k]), name='SignBoard')
    B((4.9, 2.4, 0.05), (sx, 3.37, sz - 0.37), (108, 78, 54), name='SignText', transp=1, text={'text': '', 'image': A + 'sign.png', 'bg': None, 'res': 900})
    # trees on the lawn, pines closing the view to the left and right of the old forest
    K.tree(OX - 24, 168, 1.35); K.tree(OX + 27, 160, 1.2); K.tree(OX + 36, 183, 1.4); K.tree(OX - 37, 187, 1.3)
    for k in range(26):
        s = -1 if k % 2 else 1
        K.pine(OX + s * (48 + (k // 2) * 5.6 + R.uniform(-2, 2)), 208 + R.uniform(0, 34), R.uniform(1.25, 1.8))
    for k in range(9):
        K.pine(OX - 44 + k * 11 + R.uniform(-3, 3), CZ + 52 + R.uniform(0, 10), R.uniform(1.4, 1.9))
    for k in range(15):                                                                       # the wood comes up to the lawn on both sides
        z = 104 + k * 6.6 + R.uniform(-1.5, 1.5)
        K.pine(-72 - R.uniform(0, 9), z, R.uniform(1.3, 1.8)); K.pine(50 + R.uniform(0, 9), z, R.uniform(1.3, 1.8))
        if k % 2:
            K.pine(-88 - R.uniform(0, 6), z, R.uniform(1.6, 2.1)); K.pine(66 + R.uniform(0, 6), z, R.uniform(1.6, 2.1))
    K.flowers([OX - 12, OX - 4, 136, 144], 16); K.flowers([OX + 5, OX + 13, 137, 146], 16); K.flowers([OX - 26, OX - 18, 160, 176], 14)

    # the air: ash and cinders over the lawn on the red morning, sparks from the lanterns, leaves that let go, fireflies at night
    lawn = [OX - 70, 130.5, OX + 70, 236]                                                                       # behind the castle: from the office window to the first trees
    K.emit('ash', [OX, 13, 166], 170, field=[26, 18, 26], area=lawn, n=1300, size=[0.2, 0.2], vel=[0.9, -0.95, 0.35], when='red'); K.emit('cinders', [OX, 12, 166], 170, field=[24, 16, 24], area=lawn, n=640, size=[0.15, 0.05], vel=[1.2, -0.7, 0.4], when='red')
    for s in (-1, 1):
        K.emit('embers', [OX + s * 5.0, 7.8, ZL], 90, box=[0.2, 0.1, 0.2], n=10)
    K.emit('leaves', [OX + 8, 11, 168], 120, box=[26, 5, 24], n=34, vel=[1.6, -0.9, 0.5], cols=[[0.34, 0.5, 0.2], [0.5, 0.46, 0.18], [0.44, 0.3, 0.14]])
    from forest import forest
    forest(K, OX, CZ, flip=True)
    K.grass([-84, 58, 96, 208], density=2.5, h=0.62, color=(88, 140, 56), wild=0.4)


if __name__ == '__main__':
    print(__doc__)
