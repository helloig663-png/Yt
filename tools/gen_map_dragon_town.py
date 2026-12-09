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

# ---------------------------------------------------------------- Whisper Woods
add('Block', [140, 0.06, 96], [5, 0.03, -106], [56, 80, 42], 'Grass', name='WoodsFloor')
trail = [(-12, -58), (-8, -68), (-14, -78), (-6, -90), (2, -100), (8, -112)]


def dist_seg(px, pz, a, b):
    ax, az = a
    bx, bz = b
    dx, dz = bx - ax, bz - az
    t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def near_trail(x, z):
    return min(dist_seg(x, z, trail[i], trail[i + 1]) for i in range(len(trail) - 1))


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
for i, (tx, tz) in enumerate(trees):
    h = random.uniform(10, 15)
    w = random.uniform(1.1, 1.6)
    add('Cylinder', [h, w, w], [tx, h / 2, tz], [72 + random.randint(-8, 8), 50, 34], 'Wood', rot=[0, 0, 90], name='WoodsTrunk')
    g = random.choice([[34, 66, 38], [30, 58, 34], [42, 74, 40], [26, 52, 32]])
    r = random.uniform(5.5, 7.5)
    add('Ball', [r, r * 0.9, r], [tx + random.uniform(-0.5, 0.5), h + 0.5, tz], g, 'Grass', name='WoodsLeaves')
    if i % 3 == 0:
        add('Ball', [r * 0.7, r * 0.6, r * 0.7], [tx + random.uniform(-1.5, 1.5), h - 2.0, tz + random.uniform(-1.5, 1.5)], g, 'Grass', name='WoodsLeaves')
    if i % 4 == 1:  # low branch that 'grabs'
        add('Cylinder', [3.0, 0.35, 0.35], [tx + 1.2, 4.5, tz], [70, 50, 34], 'Wood', rot=[0, random.uniform(0, 180), 25], name='WoodsBranch')
for i in range(120):  # undergrowth
    bx, bz = random.uniform(-62, 72), random.uniform(-150, -62)
    if near_trail(bx, bz) > 2.6 and math.hypot(bx - 8, bz + 112) > 7:
        s = random.uniform(1.6, 3.0)
        add('Ball', [s, s * 0.7, s], [bx, s * 0.3, bz], [40, 70, 38], 'Grass', name='WoodsBush')
# sign at the edge
add('Cylinder', [4.0, 0.4, 0.4], [-17, 2.0, -57.6], [96, 66, 40], 'Wood', rot=[0, 0, 90], name='SignPost')
add('Block', [4.6, 2.2, 0.3], [-17, 4.2, -57.4], [150, 110, 66], 'WoodPlanks', name='WoodsSign',
    text={'text': 'WHISPER WOODS\nKEEP OUT', 'color': [250, 240, 220], 'bg': [120, 80, 46], 'face': 'Back'})
# the old well
for k in range(12):
    a = k / 12 * math.pi * 2
    add('Block', [1.3, 2.4, 0.9], [8 + math.cos(a) * 2.3, 1.2, -112 + math.sin(a) * 2.3], [128, 124, 118], 'Slate', rot=[0, -math.degrees(a) + 90, 0], name='WellStone')
add('Cylinder', [0.2, 4.0, 4.0], [8, 2.0, -112], [10, 14, 20], 'SmoothPlastic', rot=[0, 0, 90], name='WellWater')
for s in (-1, 1):
    add('Block', [0.5, 5.4, 0.5], [8 + s * 2.4, 2.7, -112], [92, 64, 40], 'WoodPlanks', name='WellPost')
add('Wedge', [6.2, 1.3, 2.2], [8, 6.0, -111.0], [120, 60, 46], 'RoofShingles', name='WellRoof')
add('Wedge', [6.2, 1.3, 2.2], [8, 6.0, -113.0], [120, 60, 46], 'RoofShingles', rot=[0, 180, 0], name='WellRoof')
add('Cylinder', [4.6, 0.3, 0.3], [8, 4.6, -112], [80, 56, 36], 'Wood', name='WellCrank')
add('Cylinder', [0.8, 0.9, 0.9], [8.6, 3.2, -112], [110, 80, 50], 'WoodPlanks', rot=[0, 0, 90], name='WellBucket')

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
