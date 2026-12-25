"""Series 117 Part 3, long ago (always with the flashback look, grade 'longago'): two sets.

  STONES  middle (SX, SZ) = (0, -335). The hill of the seven Paths: three grass terraces, a stair up the middle, a standing stone for every Path, the SEVENTH on top.
          Look from +Z: camera about (0, 5, SZ + 31), look (0, 6, SZ - 6), fov 76 = all seven in the picture. Actors: ground h = -0.2 (y 0).
          Tops: TOP = (0, 1.8, 3.6, 5.4). Stones: STONES[path] = (x, y, z, yaw). The seventh is the story prop 'stone7' (also stone7_dead, stone7_broken) at SEVENTH.
          The stone table with the books stands at TABLE (story props 'book_seventh' on it).
  VALLEY  middle (VX, 40) = in the star sky of Parts 1-2, under the feet of the six Sovereigns: dark hills with tiny houses; the marks of the seventh Path are little violet
          lights (story props 'mark_light' at LIGHTS), going out one by one under the beams ('sov_beam'). Camera about (VX, 17, -34), look (VX, 24, 60)."""
import math
import random

from academy_kit import kit

SX, SZ = 0.0, -335.0
TOP = (0.0, 1.8, 3.6, 5.4)
VX = -700.0
sin, cos, rad = math.sin, math.cos, math.radians
W = lambda x, z: (SX + x, SZ + z)
#            path          x      y       z     yaw (the front looks at +Z)  shape  height
_ROW = (('hunt', -4.5, TOP[2], -5.2, 172, 0, 1.0), ('erudition', 4.5, TOP[2], -5.2, 188, 1, 1.0), ('preservation', -7.3, TOP[1], -1.9, 166, 2, 1.0), ('abundance', 7.3, TOP[1], -1.9, 194, 0, 0.97),
        ('destruction', -9.5, TOP[0], 2.7, 162, 1, 1.04), ('harmony', 9.5, TOP[0], 2.7, 198, 2, 1.0))
STONES = {p: (*W(x, z)[:1], y, W(x, z)[1], yaw) for p, x, y, z, yaw, i, k in _ROW}
SEVENTH = (SX, TOP[3], SZ - 9.6)
TABLE = (SX, 0.0, SZ + 11.6)
# the violet lights in the valley: (x, y, z), the last one is the one that is left at the end
_r = random.Random(47)
LIGHTS = []


def valley_y(x, z):
    """height of the dark hills (the same curve the ground is built from)"""
    u = (z - 10) / 60
    return 1.2 + 7.5 * max(0, u) ** 1.2 + 2.2 * sin(x * 0.11 + 1.3) * cos(z * 0.09) + 1.4 * sin(x * 0.05 - z * 0.07)


def stones(K):
    E = kit(K.add); E['AMBIENT'] = K.ambient
    R = random.Random(808)
    add, vcyl = K.add, K.vcyl
    STONE = (168, 164, 154)
    # ---- the hill: three terraces, each held by a low wall of rough stones
    for (r, cz, top), lo in zip(((11.6, -6.0, TOP[1]), (7.7, -7.2, TOP[2]), (4.1, -8.8, TOP[3])), TOP):
        x, z = W(0, cz)
        vcyl(x, lo - 0.1, z, top - lo + 0.08, 2 * r, (84, 122, 58), 'Grass', name='Terrace', flat=True)
        n = round(2 * math.pi * r / 1.75)
        for k in range(n):
            a = 2 * math.pi * k / n
            if abs(sin(a) * r) < 2.3 and cos(a) > 0:                                    # (the stair)
                continue
            for j in range(2):
                add('Rock', (R.uniform(1.75, 2.3), R.uniform(1.0, 1.2), R.uniform(0.9, 1.3)), (x + sin(a + 0.09 * j) * (r + 0.02), lo + 0.42 + 0.82 * j, z + cos(a + 0.09 * j) * (r + 0.02)), R.choice([(150, 146, 138), (136, 134, 128), (162, 156, 146)]), 'Slate', rot=(0, math.degrees(a) + R.uniform(-9, 9), R.uniform(-4, 4)), name='TerraceStone', seed=(k * 3 + j) % 9 + 1)
        # the stair up to it
        edge = cz + math.sqrt(r * r - 1.7 ** 2)
        for q in range(4):
            y = lo + (top - lo) * (q + 1) / 4
            add('Block', (3.7 - 0.06 * q, (top - lo) / 4 + 0.12, 1.0), (*W(R.uniform(-0.05, 0.05), 0)[:1], y - (top - lo) / 8 - 0.05, W(0, edge + 0.35 + 0.72 * (3 - q))[1]), (174, 168, 156), 'Cobblestone', rot=(0, R.uniform(-1.5, 1.5), 0), name='HillStep', flat=True)
        K.grass([x - r, x + r, z - r, z + r], density=2.6, h=0.42, y=round(top, 3), color=(92, 138, 60), wild=0.55, round_=[x, z, r - 0.35], soil=False)
    # ---- six stones with their signs, glowing
    for p, x, y, z, yaw, i, k in _ROW:
        X, Z = W(x, z)
        add('Sculpt', (2.0, 2.0 * k, 2.0), (X, y, Z), (178, 172, 160), 'Slate', rot=(0, yaw, 0), name='PathStone', ref='path_stone', refI=i, tile=1)
        a = rad(yaw); fx, fz = -sin(a), -cos(a)
        add('Block', (2.62 / 0.96, 2.62 / 0.92, 0.04), (X + fx * 0.845, y + 4.7 * k, Z + fz * 0.845), (60, 56, 52), rot=(0, yaw, 0), name='StoneSign', transp=1, text={'text': '', 'image': f'/shared/marks/mark_{p}.png', 'bg': None, 'glow': 1.0, 'res': 512})
        c = [int(v) for v in E['PCOL'][p]]
        add('Block', (0.1, 0.1, 0.1), (X + fx * 2.3, y + 4.6 * k, Z + fz * 2.3), c, 'Neon', name='StoneLight', transp=1, light={'color': c, 'i': 3.2, 'r': 8})
        for q in range(3):                                                              # small stones at its foot
            b = R.uniform(0, 6.28)
            add('Rock', (R.uniform(0.5, 0.9), R.uniform(0.35, 0.6), R.uniform(0.5, 0.8)), (X + sin(b) * 1.9, y + 0.12, Z + cos(b) * 1.5), STONE, 'Slate', rot=(0, R.uniform(0, 90), 0), name='FootStone', seed=q + 2)
    # ---- the old table for the books
    add('Sculpt', (2.35, 2.2, 1.9), TABLE, (170, 164, 152), 'Slate', name='StoneTable', ref='stone_table', refI=0, tile=1)
    # ---- the path of flat stones up to the stair, big old trees, boulders, hills closing the view
    z = 27.0
    k = 0
    while z > 9.4:
        if abs(z - 11.6) > 2.0:
            X, Z = W(0.4 * sin(z), z); add('Rock', (R.uniform(2.6, 3.4), 0.42, R.uniform(1.5, 1.9)), (X, 0.02, Z), (156, 150, 140), 'Slate', rot=(0, R.uniform(-14, 14), 0), name='HillPath', seed=k % 7 + 1)
        z -= 2.35; k += 1
    for x, z, s, kd in ((-17.5, -9, 1.75, 'green'), (18.5, -10.5, 1.65, 'green'), (-21, 7, 1.35, 'green'), (22, 5.5, 1.4, 'blossom'), (-8.5, -22, 1.5, 'green'), (10.5, -23, 1.6, 'green'), (0.5, -27, 1.8, 'green'), (-30, -14, 1.6, 'green'), (31, -16, 1.6, 'green'), (-30, 19, 1.3, 'blossom'), (32, 20, 1.35, 'green')):
        K.tree(*W(x, z), s, kd)
    for x, z, s, yaw, i in ((-15.4, 6.4, 1.5, 30, 0), (15.6, 8.0, 1.3, 200, 1), (-13.0, 13.5, 0.9, 80, 1), (14.0, 16.5, 1.0, 140, 0), (-24, -3, 2.2, 10, 0), (26, -4, 2.0, 100, 1)):
        add('Sculpt', (s, s, s), (*W(x, z)[:1], 0, W(x, z)[1]), (150, 148, 140), 'Slate', rot=(0, yaw, 0), name='Boulder', ref='mossy_rock', refI=i, tile=1)
    K.flowers([SX - 14, SX - 5, SZ + 8, SZ + 17], 26); K.flowers([SX + 5, SX + 14, SZ + 8, SZ + 17], 26); K.flowers([SX - 6, SX + 6, SZ + 17, SZ + 24], 14)
    for k in range(18):                                                                 # hills all round
        a = 2 * math.pi * k / 18; r = 78 + 10 * sin(k * 2.3); X, Z = W(sin(a) * r, cos(a) * r)
        if Z < -442 or Z > -215:
            continue
        add('Ball', (58 + 14 * sin(k * 1.7), 24 + 9 * sin(k * 3.1), 44), (X, -3, Z), (74, 108, 56), 'Grass', name='Hill')
        for q in range(3):
            K.pine(X + R.uniform(-15, 15) * cos(a) - sin(a) * 13, Z - R.uniform(-15, 15) * sin(a) - cos(a) * 13, R.uniform(1.2, 1.9), y=2.0)
    K.grass([SX - 42, SX + 42, SZ - 34, SZ + 40], density=2.5, h=0.6, color=(92, 140, 60), wild=0.6)
    # pollen in the sun, petals and leaves on the wind, a little of every Path's colour rising round its stone
    K.emit('motes', [SX, 5, SZ + 2], 90, box=[17, 6, 18], n=130, size=[0.09, 0.04], cols=[[1, 0.94, 0.78], [1, 1, 0.92]])
    K.emit('leaves', [SX + 4, 9, SZ + 4], 100, box=[20, 5, 18], n=60, vel=[1.1, -0.7, 0.3], size=[0.24, 0.24], cols=[[1, 0.82, 0.9], [1, 0.95, 0.97], [0.86, 0.72, 1], [0.6, 0.76, 0.4]])
    for p, x, y, z, yaw, i, k in _ROW:
        c = [round(v / 255, 2) for v in E['PCOL'][p]]; X, Z = W(x, z); a = rad(yaw)
        K.emit('motes', [X - sin(a) * 1.2, y + 3.2, Z - cos(a) * 1.2], 80, box=[1.3, 2.4, 0.6], n=26, vel=[0, 0.8, 0], size=[0.11, 0.03], cols=[c, [min(1, v + 0.3) for v in c]])
    K.emit('motes', [SX, TOP[3] + 4, SZ - 8.2], 80, box=[1.8, 3.4, 0.7], n=46, vel=[0, 0.9, 0], size=[0.13, 0.03], cols=[[0.62, 0.4, 1], [0.8, 0.64, 1]])


def valley(K):
    """dark hills under the gods, tiny houses, tiny trees. The lights are story props"""
    R = random.Random(4417)
    add, vcyl = K.add, K.vcyl
    GROUND = (44, 40, 66)
    # the hills: a fine sheet of ground (displaced)
    add('Terrain', (124, 1, 96), (VX, 0.0, 28), GROUND, 'Ground', name='Terrain', valley=1, plain=1, step=0.8, seed=3)
    for k in range(34):                                                                 # houses in little groups, all dark
        g = k % 6
        cx, cz = ((-22, 28), (4, 22), (24, 33), (-8, 44), (15, 51), (-30, 50))[g]
        x, z = cx + R.uniform(-7, 7), cz + R.uniform(-5, 5); y = valley_y(x, z); yaw = R.uniform(0, 180); s = R.uniform(0.85, 1.2); c = R.choice([(66, 56, 62), (58, 52, 64), (74, 62, 62)])
        add('Block', (1.7 * s, 1.2 * s, 1.3 * s), (VX + x, y + 0.45 * s, z), c, 'Concrete', rot=(0, yaw, 0), name='TinyHouse')
        add('Extrude', (1.95 * s, 1, 1), (VX + x, y + 1.02 * s, z), (44, 36, 50), 'RoofShingles', rot=(0, yaw, 0), name='TinyRoof', profile=[[-0.86 * s, 0], [0, 0.95 * s], [0.86 * s, 0]], bevel=0)
        add('Block', (0.24 * s, 0.75 * s, 0.24 * s), (VX + x + cos(rad(yaw)) * 0.5 * s, y + 1.65 * s, z - sin(rad(yaw)) * 0.5 * s), (52, 44, 52), 'Brick', rot=(0, yaw, 0), name='TinyChimney')
    for k in range(120):
        x, z = R.uniform(-48, 48), R.uniform(-8, 72); y = valley_y(x, z); s = R.uniform(0.8, 1.7)
        add('Cone', (2.4 * s, 1.1 * s, 1.1 * s), (VX + x, y + 1.35 * s, z), (24, 34, 40), 'Grass', rot=(0, 0, 90), name='TinyPine', sides=7); vcyl(VX + x, y - 0.3, z, 0.6, 0.18 * s, (40, 32, 34), 'Wood', name='TinyTrunk')
    K.emit('motes', [VX, 22, 40], 200, box=[34, 16, 20], n=120, vel=[0, -1.1, 0], size=[0.3, 0.1], life=[6, 11], cols=[[1, 0.8, 0.6], [1, 0.9, 0.8], [0.8, 0.8, 1]])
    K.emit('fog', [VX, 5, 34], 160, box=[42, 1.4, 20], n=34, size=[9, 17], op=0.30, cols=[[0.16, 0.13, 0.28], [0.10, 0.08, 0.2]])


for _k in range(46):
    _x, _z = _r.uniform(-27, 27), _r.uniform(15, 62)
    LIGHTS.append((round(VX + _x * (0.72 + 0.28 * (_z - 15) / 47), 2), round(valley_y(_x * (0.72 + 0.28 * (_z - 15) / 47), _z) + 0.75, 2), round(_z, 2)))
LIGHTS.sort(key=lambda q: _r.random())
LIGHTS.append((VX + 0.6, round(valley_y(0.6, 20) + 0.8, 2), 20.0))
