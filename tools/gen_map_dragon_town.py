"""Map 'dragon_town' = the suburb + Whisper Woods (behind the north houses) + town pool with a high dive + extras.

usage: python3 tools/gen_map_dragon_town.py  ->  shared/maps/dragon_town.json
Same part schema as gen_map_suburb.py. Extra optional part field:
  text  {"text": "...", "color": [r,g,b], "bg": [r,g,b], "face": "Front"}  -> a sign (SurfaceGui in Studio, a decal in the preview)
Key spots (story coordinates):
  Ren's house  : north house, front door (-15,-27), back door (-12,-45) ; backyard to z=-58
  Woods edge   : z = -58 (x -60..70) ; trail from (-12,-58) to the well clearing ; well at (8,-112)
  Pool         : deck (top y=1.0) around water x 197..231 z -49..-31 ; dive board top 12.33, tip at (202,-40): stand with h=12.13
  Mr. Hobbs    : south house door (14,27) ; stone egg prop goes at (17.5,0.2,24.5)
"""
import json
import math
import os
import random

random.seed(21)
here = os.path.dirname(__file__)
base = json.load(open(os.path.join(here, '..', 'shared', 'maps', 'suburb.json')))
parts = base['parts']


def add(shape, size, pos, color, mat='SmoothPlastic', rot=None, name='Part', **kw):
    p = {'shape': shape, 'size': [round(v, 3) for v in size], 'pos': [round(v, 3) for v in pos], 'color': color, 'mat': mat, 'name': name}
    if rot:
        p['rot'] = rot
    p.update(kw)
    parts.append(p)
    return p


# ---------------------------------------------------------------- Ren's back door + backyard
add('Block', [3.4, 7.0, 0.3], [-12, 3.7, -45.2], [236, 232, 222], 'WoodPlanks', name='BackDoor')
add('Block', [0.3, 0.3, 0.3], [-13.2, 3.6, -45.4], [200, 170, 60], 'Metal', name='BackKnob')
add('Block', [4.6, 0.4, 2.2], [-12, 0.2, -46.4], [170, 166, 158], 'Concrete', name='BackStep')

# ---------------------------------------------------------------- Whisper Woods (dark, dead, misty, watched)
# Tree positions/sizes use the main RNG exactly as before (cameras were checked against them); the spooky
# dressing uses its own RNG so it never shifts the trees.
S = random.Random(1313)
add('Block', [140, 0.06, 96], [5, 0.03, -106], [34, 40, 30], 'Grass', name='WoodsFloor')
trail = [(-12, -58), (-8, -68), (-14, -78), (-6, -90), (2, -100), (8, -112)]


def dist_seg(px, pz, a, b):
    ax, az = a
    bx, bz = b
    dx, dz = bx - ax, bz - az
    t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def near_trail(x, z):
    return min(dist_seg(x, z, trail[i], trail[i + 1]) for i in range(len(trail) - 1))


def nearest_trail_pt(x, z):
    best = None
    for i in range(len(trail) - 1):
        (ax, az), (bx, bz) = trail[i], trail[i + 1]
        dx, dz = bx - ax, bz - az
        t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
        q = (ax + t * dx, az + t * dz)
        d = math.hypot(x - q[0], z - q[1])
        if best is None or d < best[0]:
            best = (d, q)
    return best[1]


# dirt trail (worn, muddy)
for i in range(len(trail) - 1):
    (ax, az), (bx, bz) = trail[i], trail[i + 1]
    if i == 0:
        az = -60.0   # stop the path at the tree line, not in the backyard
    L = math.hypot(bx - ax, bz - az)
    add('Block', [2.4, 0.04, L + (1.0 if i == 0 else 2.0)], [(ax + bx) / 2, 0.07, (az + bz) / 2 - (0.5 if i == 0 else 0)], [54, 42, 32], 'Grass',
        rot=[0, math.degrees(math.atan2(bx - ax, bz - az)), 0], name='WoodsTrail')

trees = []
x = -64.0
while x < 74:
    z = -63.0
    while z > -152:
        tx, tz = x + random.uniform(-1.3, 1.3), z + random.uniform(-1.3, 1.3)
        if near_trail(tx, tz) > 3.2 and math.hypot(tx - 8, tz + 112) > 8.5:
            trees.append((tx, tz))
        z -= 4.2
    x += 4.2
trees += [(-31.7, -63.6), (-28.3, -63.6)]   # the gap where the mailman's dragon gets stuck
BARK = [[46, 38, 36], [40, 34, 34], [52, 44, 40], [36, 32, 34]]
LEAF = [[20, 34, 30], [16, 28, 28], [24, 38, 30], [14, 24, 26]]
DEAD = [56, 50, 50]


def bare_branch(tx, tz, y, yaw, up, L, w=0.34, col=DEAD):
    """a crooked bare branch from the trunk: one limb + a bent tip + a twig"""
    r = math.radians(yaw)
    dx, dz = math.cos(r), -math.sin(r)
    c = math.cos(math.radians(up))
    sx, sy, sz = tx + dx * L / 2 * c, y + math.sin(math.radians(up)) * L / 2, tz + dz * L / 2 * c
    add('Cylinder', [L, w, w], [sx, sy, sz], col, 'Wood', rot=[0, yaw, up], name='WoodsBranch')
    ex, ey, ez = tx + dx * L * c, y + math.sin(math.radians(up)) * L, tz + dz * L * c
    up2 = up + S.choice([-35, 30]); L2 = L * 0.55
    c2 = math.cos(math.radians(up2))
    add('Cylinder', [L2, w * 0.7, w * 0.7], [ex + dx * L2 / 2 * c2, ey + math.sin(math.radians(up2)) * L2 / 2, ez + dz * L2 / 2 * c2],
        col, 'Wood', rot=[0, yaw + S.uniform(-25, 25), up2], name='WoodsBranch')
    y3 = y + math.sin(math.radians(up)) * L * 0.5
    add('Cylinder', [L * 0.4, w * 0.5, w * 0.5], [tx + dx * L * 0.5 * c, y3 + L * 0.1, tz + dz * L * 0.5 * c],
        col, 'Wood', rot=[0, yaw + S.choice([-50, 50]), up + 40], name='WoodsTwig')


for i, (tx, tz) in enumerate(trees):
    h = random.uniform(10, 15)
    w = random.uniform(1.1, 1.6)
    random.randint(-8, 8)
    nt = near_trail(tx, tz)
    dead = S.random() < 0.28 and (tx, tz) not in [(-31.7, -63.6), (-28.3, -63.6)]
    bark = S.choice(BARK)
    add('Cylinder', [h, w, w], [tx, h / 2, tz], bark, 'Wood', rot=[0, 0, 90], name='WoodsTrunk')
    g = random.choice(LEAF)
    r = random.uniform(5.5, 7.5)
    lx, lz = tx + random.uniform(-0.5, 0.5), tz
    if not dead:
        add('Ball', [r, r * 0.9, r], [lx, h + 0.5, lz], g, 'Grass', name='WoodsLeaves')
    if i % 3 == 0:
        ox, oz = random.uniform(-1.5, 1.5), random.uniform(-1.5, 1.5)
        if not dead:
            add('Ball', [r * 0.7, r * 0.6, r * 0.7], [tx + ox, h - 2.0, tz + oz], g, 'Grass', name='WoodsLeaves')
    if i % 4 == 1:
        ry = random.uniform(0, 180)
    if dead:   # bare crown: crooked limbs reaching up and out
        for k in range(4):
            bare_branch(tx, tz, h - S.uniform(0.5, 3.0), S.uniform(0, 360), S.uniform(25, 55), S.uniform(2.6, 4.2), 0.42, bark)
    if nt < 9:
        # roots clawing at the ground
        for k in range(3):
            yaw = S.uniform(0, 360); rr = math.radians(yaw)
            add('Cylinder', [2.2, 0.5, 0.5], [tx + math.cos(rr) * 0.95, 0.25, tz - math.sin(rr) * 0.95], bark, 'Wood',
                rot=[0, yaw, -16], name='WoodsRoot')
        # a long bare branch reaching over the trail (above head height) -> "branches grabbed at my arms"
        if S.random() < 0.55:
            qx, qz = nearest_trail_pt(tx, tz)
            yaw = math.degrees(math.atan2(-(qz - tz), qx - tx))
            bare_branch(tx, tz, S.uniform(6.2, 7.6), yaw + S.uniform(-25, 25), S.uniform(-8, 6), min(nt - 0.6, S.uniform(2.8, 3.8)), 0.32, DEAD)
        # hanging moss under the canopy
        if not dead:
            for k in range(S.randint(2, 4)):
                a = S.uniform(0, 6.28); d = S.uniform(1.2, r * 0.42); L = S.uniform(1.4, 3.0)
                add('Block', [0.12, L, 0.5], [lx + math.cos(a) * d, h + 0.5 - r * 0.38 - L / 2, lz + math.sin(a) * d],
                    [58, 72, 54], 'Grass', rot=[0, S.uniform(0, 180), 0], transp=0.12, name='WoodsMoss')
for i in range(120):  # undergrowth (dark, thorny)
    bx, bz = random.uniform(-62, 72), random.uniform(-150, -62)
    if near_trail(bx, bz) > 2.6 and math.hypot(bx - 8, bz + 112) > 7:
        s_ = random.uniform(1.6, 3.0)
        add('Ball', [s_, s_ * 0.7, s_], [bx, s_ * 0.3, bz], [26, 40, 30], 'Grass', name='WoodsBush')
        for k in range(2):
            add('Cylinder', [s_ * 0.8, 0.08, 0.08], [bx, s_ * 0.55, bz], [50, 40, 36], 'Wood',
                rot=[0, S.uniform(0, 180), S.uniform(30, 70)], name='WoodsThorn')

# glowing mushrooms along the trail (the only light in there)
for k in range(70):
    seg = S.randrange(len(trail) - 1)
    (ax, az), (bx, bz) = trail[seg], trail[seg + 1]
    u = S.random(); px, pz = ax + (bx - ax) * u, az + (bz - az) * u
    nx, nz = -(bz - az), bx - ax; nl = math.hypot(nx, nz); nx, nz = nx / nl, nz / nl
    side = S.choice([-1, 1]) * S.uniform(1.9, 3.4)
    cx, cz = px + nx * side, pz + nz * side
    if cz > -62:
        continue
    col = S.choice([[90, 230, 255], [150, 110, 255], [110, 255, 190]])
    for m in range(S.randint(2, 4)):
        mx, mz = cx + S.uniform(-0.45, 0.45), cz + S.uniform(-0.45, 0.45)
        hh = S.uniform(0.25, 0.6); cs = S.uniform(0.3, 0.55)
        add('Cylinder', [hh, 0.1, 0.1], [mx, hh / 2, mz], [200, 205, 215], rot=[0, 0, 90], name='WoodsShroomStem')
        add('Ball', [cs, cs * 0.5, cs], [mx, hh, mz], col, 'Neon', name='WoodsShroom')

# eyes watching from the dark (pairs, facing the trail)
for k in range(34):
    while True:
        ex, ez = S.uniform(-58, 68), S.uniform(-148, -64)
        d = near_trail(ex, ez)
        if 9 < d < 30 and math.hypot(ex - 8, ez + 112) > 9:
            break
    qx, qz = nearest_trail_pt(ex, ez)
    fx_, fz_ = qx - ex, qz - ez; fl = math.hypot(fx_, fz_)
    px_, pz_ = -fz_ / fl, fx_ / fl
    ey = S.uniform(1.2, 5.5); gap = S.uniform(0.28, 0.42)
    col = S.choice([[255, 214, 60], [255, 214, 60], [255, 70, 50], [180, 255, 90]])
    for sgn in (-1, 1):
        add('Ball', [0.28, 0.16, 0.28], [ex + px_ * gap * sgn, ey, ez + pz_ * gap * sgn], col, 'Neon', name='WoodsEyes')

# fallen rotten logs + mossy rocks
for k in range(26):
    while True:
        lx2, lz2 = S.uniform(-56, 66), S.uniform(-146, -64)
        if 3.4 < near_trail(lx2, lz2) < 22 and math.hypot(lx2 - 8, lz2 + 112) > 8:
            break
    if k % 2:
        add('Cylinder', [S.uniform(4, 8), 0.9, 0.9], [lx2, 0.45, lz2], [44, 36, 32], 'Wood', rot=[0, S.uniform(0, 180), 0], name='WoodsLog')
    else:
        rs = S.uniform(1.0, 2.2)
        add('Ball', [rs * 1.3, rs * 0.8, rs], [lx2, rs * 0.25, lz2], [70, 74, 72], 'Slate', name='WoodsRock')
        add('Ball', [rs * 1.0, rs * 0.3, rs * 0.8], [lx2, rs * 0.55, lz2], [46, 62, 42], 'Grass', name='WoodsRockMoss')

# old broken fence along the edge + crooked warning signs
for k in range(-24, 32, 3):
    if abs(k + 12) < 4 or S.random() < 0.25:
        continue
    hh = S.uniform(1.6, 3.2)
    add('Block', [0.35, hh, 0.35], [k + S.uniform(-0.3, 0.3), hh / 2, -59.2], [70, 60, 54], 'WoodPlanks', rot=[S.uniform(-12, 12), 0, S.uniform(-14, 14)], name='WoodsFencePost')
    if S.random() < 0.5:
        add('Block', [3.0, 0.3, 0.15], [k + 1.5, hh * 0.6, -59.2], [70, 60, 54], 'WoodPlanks', rot=[0, 0, S.uniform(-18, 18)], name='WoodsFenceRail')
add('Cylinder', [4.0, 0.4, 0.4], [-17, 2.0, -57.6], [70, 56, 44], 'Wood', rot=[0, 0, 84], name='SignPost')
add('Block', [4.6, 2.2, 0.3], [-17.1, 4.2, -57.4], [92, 70, 52], 'WoodPlanks', rot=[0, 0, -7], name='WoodsSign',
    text={'text': 'WHISPER WOODS\nKEEP OUT', 'color': [226, 214, 196], 'bg': [76, 54, 40], 'face': 'Back'})
add('Block', [2.6, 1.2, 0.2], [-16.4, 5.2, -79.0], [86, 66, 50], 'WoodPlanks', rot=[0, -143, 9], name='WoodsSign2',
    text={'text': 'TURN BACK', 'color': [200, 40, 34], 'bg': [70, 52, 40], 'face': 'Front'})
add('Cylinder', [5.6, 0.3, 0.3], [-17.4, 2.8, -79.4], [60, 48, 40], 'Wood', rot=[0, 0, 88], name='SignPost')
# the old well: mossy stones, a broken roof, a frayed rope
for k in range(12):
    a = k / 12 * math.pi * 2
    hgt = 2.4 if k not in (3, 8) else 1.5
    add('Block', [1.3, hgt, 0.9], [8 + math.cos(a) * 2.3, hgt / 2, -112 + math.sin(a) * 2.3], [92, 96, 92], 'Slate', rot=[0, -math.degrees(a) + 90, 0], name='WellStone')
    if k % 2 == 0:
        add('Block', [1.32, 0.35, 0.94], [8 + math.cos(a) * 2.3, hgt - 0.1, -112 + math.sin(a) * 2.3], [52, 72, 46], 'Grass', rot=[0, -math.degrees(a) + 90, 0], name='WellMoss')
add('Cylinder', [0.2, 4.0, 4.0], [8, 2.0, -112], [4, 6, 10], 'SmoothPlastic', rot=[0, 0, 90], name='WellWater')
add('Block', [0.5, 5.4, 0.5], [8 - 2.4, 2.7, -112], [60, 46, 36], 'WoodPlanks', name='WellPost')
add('Block', [0.5, 5.4, 0.5], [8 + 2.4, 2.7, -112], [60, 46, 36], 'WoodPlanks', rot=[0, 0, -6], name='WellPost')
add('Wedge', [6.2, 1.3, 2.2], [8, 6.0, -111.0], [74, 44, 40], 'RoofShingles', name='WellRoof')
add('Wedge', [3.4, 1.1, 2.0], [6.4, 5.2, -113.4], [74, 44, 40], 'RoofShingles', rot=[18, 180, 14], name='WellRoof')   # half caved in
add('Cylinder', [4.6, 0.3, 0.3], [8, 4.6, -112], [56, 42, 32], 'Wood', name='WellCrank')
add('Cylinder', [1.6, 0.07, 0.07], [8.6, 3.8, -112], [150, 134, 100], 'Fabric', rot=[0, 0, 90], name='WellRope')
add('Cylinder', [0.8, 0.9, 0.9], [8.6, 2.9, -112], [70, 52, 36], 'WoodPlanks', rot=[0, 0, 90], name='WellBucket')
# a giant dead tree hanging over the well clearing
add('Cylinder', [16, 2.4, 2.4], [14.5, 8, -118.5], [40, 34, 34], 'Wood', rot=[0, 0, 86], name='WoodsTrunk')
for (yaw, up, L) in [(150, 22, 7.5), (200, 34, 6.0), (30, 40, 5.5), (110, 50, 5.0), (250, 18, 6.5)]:
    bare_branch(14.5, -118.5, S.uniform(10, 14), yaw, up, L, 0.6, [44, 38, 38])

# ---------------------------------------------------------------- town pool + high dive (north of the road, east end)
PX, PZ, PW, PD = 214, -40, 34, 18           # water centre and size
add('Block', [64, 1.0, 14], [210, 0.5, PZ - PD / 2 - 7], [214, 208, 196], 'Concrete', name='PoolDeck')
add('Block', [64, 1.0, 14], [210, 0.5, PZ + PD / 2 + 7], [214, 208, 196], 'Concrete', name='PoolDeck')
add('Block', [15, 1.0, PD], [PX - PW / 2 - 7.5, 0.5, PZ], [214, 208, 196], 'Concrete', name='PoolDeck')
add('Block', [15, 1.0, PD], [PX + PW / 2 + 7.5, 0.5, PZ], [214, 208, 196], 'Concrete', name='PoolDeck')
add('Block', [PW, 0.1, PD], [PX, 0.08, PZ], [120, 196, 226], 'SmoothPlastic', name='PoolFloor')
for (sx, sz, w, d) in [(PX, PZ - PD / 2 - 0.25, PW, 0.5), (PX, PZ + PD / 2 + 0.25, PW, 0.5), (PX - PW / 2 - 0.25, PZ, 0.5, PD), (PX + PW / 2 + 0.25, PZ, 0.5, PD)]:
    add('Block', [w, 1.0, d], [sx, 0.5, sz], [140, 210, 236], 'SmoothPlastic', name='PoolWall')
add('Block', [PW, 0.7, PD], [PX, 0.5, PZ], [52, 150, 212], 'Glass', transp=0.18, name='PoolWater')
for k in range(-2, 3):
    add('Block', [PW - 4, 0.05, 0.4], [PX, 0.14, PZ + k * 3.4], [30, 80, 140], 'SmoothPlastic', name='PoolLane')
# high-dive tower at the west end
TX = PX - PW / 2 - 4
for dx in (-1.6, 1.6):
    for dz in (-1.6, 1.6):
        add('Cylinder', [12, 0.4, 0.4], [TX + dx, 6.0, PZ + dz], [200, 200, 205], 'Metal', rot=[0, 0, 90], name='DiveLeg')
add('Block', [4.2, 0.5, 4.2], [TX, 12.0, PZ], [70, 140, 200], 'SmoothPlastic', name='DivePlatform')
add('Block', [9.5, 0.35, 2.0], [TX + 6.5, 12.15, PZ], [235, 235, 230], 'SmoothPlastic', name='DiveBoard')
for dz in (-2.2, 2.2):
    add('Block', [4.2, 0.15, 0.15], [TX, 13.4, PZ + dz], [200, 200, 205], 'Metal', name='DiveRail')
for dz in (-0.9, 0.9):
    add('Block', [0.2, 12.4, 0.2], [TX - 2.4, 6.2, PZ + dz], [200, 200, 205], 'Metal', name='LadderRail')
for k in range(12):
    add('Block', [0.15, 0.15, 1.8], [TX - 2.4, 0.8 + k, PZ], [200, 200, 205], 'Metal', name='LadderRung')
# fence + sign + chairs
for (sx, sz, w, d) in [(210, PZ - 24, 64, 0.2), (210, PZ + 24, 64, 0.2), (178, PZ, 0.2, 48), (242, PZ, 0.2, 48)]:
    add('Block', [w, 3.4, d], [sx, 1.7, sz], [240, 240, 240], 'Metal', transp=0.55, name='PoolFence')
add('Block', [7, 2.2, 0.3], [196, 4.5, PZ + 24.2], [40, 120, 190], 'SmoothPlastic', name='PoolSign',
    text={'text': 'TOWN POOL', 'color': [255, 255, 255], 'bg': [40, 120, 190], 'face': 'Back'})
for k in range(4):
    add('Block', [2.2, 0.5, 4.8], [222 + k * 4, 0.7, PZ + PD / 2 + 8], [250, 250, 250], 'SmoothPlastic', name='PoolChair')

base['parts'] = parts
base['name'] = 'dragon_town'
out = os.path.join(here, '..', 'shared', 'maps', 'dragon_town.json')
json.dump(base, open(out, 'w'))
print(f'dragon_town: {len(parts)} parts ({len(trees)} trees)')
