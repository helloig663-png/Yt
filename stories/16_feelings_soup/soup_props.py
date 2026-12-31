"""Story 16 "Food Tastes Like the Cook's Feelings" props (tools/gen_models.py adds them). y up, front = -Z, everything stands on y 0.
  soup_pot, soup_pot_happy | sad | plain | crush     the big silver pot (3.4 wide, 2.7 high, two handles); empty or full       pot_lid   its lid (origin = its rim)
  bowl_happy | sad | plain | machine | crush         a soup bowl, 1.1 wide, 0.5 high       tray_happy | sad | machine | crush | none   a lunch tray with that bowl, milk, a roll, a spoon (2.2 x 1.5)
  milk_carton, milk_empty    ladle (hangs down from its hook end, origin = the hand)       soup_spoon (origin = the hand)
  lunch_machine      the big gray machine Principal Stone rolls in (4.6 wide, 7.6 high, nozzle at (0, 3.35, -1.45))      vending   the vending machine Coach Briggs hugs (4 x 7.4)
  mop, mop_bucket, wet_sign, duster_cart     Mr Cobb's things      puppy_sit, bouquet, pizza16, pizza_slice, pizza_box16, cookies, dinner_plain (Ren's own dinner)
  board_veg (cutting board, carrots, onion, potatoes), pepper_mill, recipe, clock_5, poem, crutches, iv_stand, heart_monitor, get_well (cards on a string), banner_cobb, tear_fat, thermos"""
import math

A = '/stories/16_feelings_soup/assets/'
STEEL, STEEL_D, WHITE = [236, 240, 246], [178, 184, 194], [250, 250, 248]
sin, cos = math.sin, math.cos
SOUPS = {  # broth, light rim, bits
    'happy': ([250, 166, 52], [255, 206, 104]), 'sad': ([104, 132, 164], [142, 168, 194]), 'plain': ([226, 224, 206], [238, 236, 222]), 'machine': ([128, 130, 126], [150, 152, 146]), 'crush': ([248, 136, 164], [255, 184, 202])}
L = lambda P, d, h, y, prof, c, mat='SmoothPlastic', x=0, z=0, **kw: P('Lathe', [d, h, d], [x, y + h / 2, z], c, mat, profile=prof, seg=kw.pop('seg', 48), **kw)


def bits(P, kind, y, r, s=1.0, seed=0):
    """what swims in the soup: stars and carrot coins, drooping noodles, hearts, a bolt"""
    o = []
    for k in range(int(9 * (1 if s < 1.4 else 2.1))):
        a = k * 2.399 + seed; q = r * math.sqrt((k + 0.6) / (9 * (1 if s < 1.4 else 2.1))) * 0.86; x, z, w = q * sin(a), q * cos(a), 0.1 * s
        if kind == 'happy':
            if k % 3 == 0:
                o.append(P('Cylinder', [0.03 * s, 1.5 * w, 1.5 * w], [x, y + 0.012 * s, z], [240, 116, 36], rot=[0, 0, 90]))
            elif k % 3 == 1:
                o += [P('Block', [1.7 * w, 0.03 * s, 0.5 * w], [x, y + 0.012 * s + 0.001 * t, z], [255, 238, 170], rot=[0, 60 * t + 40 * k, 0]) for t in range(3)]
            else:
                o += [P('Ball', [0.6 * w, 0.03 * s, 0.35 * w], [x + 0.05 * s * t, y + 0.014 * s, z], [86, 152, 66], rot=[0, 50 * t + k * 30, 0]) for t in (-1, 1)]
        elif kind == 'crush':
            c = [226, 40, 74] if k % 2 else [255, 226, 234]
            o += [P('Ball', [w, 0.05 * s, w], [x + sg * 0.036 * s, y + 0.014 * s, z + 0.03 * s], c) for sg in (-1, 1)] + [P('Block', [w * 0.92, 0.045 * s, w * 0.92], [x, y + 0.012 * s, z - 0.012 * s], c, rot=[0, 45, 0])]
        elif kind == 'sad' and k < 5 * s:
            o.append(P('Torus', [2.4 * w, 2.4 * w, 0.5 * w], [x, y + 0.012 * s, z], [214, 216, 200], rot=[90, 0, 40 * k], tube=0.07, arc=170))
        elif kind == 'machine' and k < 3:
            o.append(P('Hex', [0.05 * s, 1.5 * w, 1.5 * w], [x, y + 0.02 * s, z], [96, 98, 104], 'Metal', rot=[0, 0, 90]))
    return o


def pot(P, kind=None):
    o = [L(P, 3.4, 2.7, 0, [[0, -0.5], [0.44, -0.5], [0.485, -0.46], [0.49, 0.42], [0.505, 0.45], [0.505, 0.5], [0.475, 0.5], [0.468, -0.43], [0, -0.44]], STEEL, 'Metal', seg=64)]
    o += [L(P, 3.42, 0.09, y, [[0.484, -0.5], [0.5, 0], [0.484, 0.5]], STEEL_D, 'Metal', seg=64) for y in (0.5, 2.05)]
    for s in (-1, 1):
        o += [P('Torus', [1.15, 0.8, 1.0], [s * 1.72, 1.95, 0], STEEL_D, 'Metal', rot=[90, 0, -90 * s], tube=0.1, arc=180)] + [P('Cylinder', [0.08, 0.34, 0.34], [s * 1.69, 1.95, z], STEEL_D, 'Metal') for z in (-0.55, 0.55)]
    if kind:
        c, rim = SOUPS[kind]; y = 2.2
        o += [P('Cylinder', [0.1, 3.2, 3.2], [0, y - 0.05, 0], c, 'WetGloss', rot=[0, 0, 90]), L(P, 3.2, 0.05, y - 0.02, [[0.44, -0.5], [0.5, -0.5], [0.5, 0.5], [0.45, 0.1]], rim)] + bits(P, kind, y, 1.45, 2.4)
    return o


def bowl(P, kind, y=0.0, x=0.0, z=0.0):
    c, rim = SOUPS[kind]
    o = [L(P, 1.1, 0.5, y, [[0, -0.5], [0.22, -0.5], [0.25, -0.42], [0.36, -0.2], [0.48, 0.38], [0.5, 0.5], [0.46, 0.5], [0.43, 0.3], [0.3, -0.25], [0, -0.32]], WHITE, 'Marble', x, z), L(P, 1.115, 0.05, y + 0.41, [[0.47, -0.5], [0.5, 0], [0.485, 0.5], [0.46, 0.5]], [70, 120, 200], 'SmoothPlastic', x, z)]
    o += [P('Cylinder', [0.04, 0.94, 0.94], [x, y + 0.36, z], c, 'WetGloss', rot=[0, 0, 90])]
    return o + [dict(q, pos=[q['pos'][0] + x, q['pos'][1], q['pos'][2] + z]) for q in bits(P, kind, y + 0.385, 0.4, 0.75 if kind != 'sad' else 0.85)]


def milk(P, x=0, y=0, z=0, r=0):
    q = [P('Block', [0.36, 0.5, 0.36], [0, 0.25, 0], [250, 250, 252]), P('Block', [0.366, 0.24, 0.366], [0, 0.17, 0], [80, 150, 224]), P('Extrude', [0.36, 1, 1], [0, 0.5, 0], [250, 250, 252], profile=[[-0.18, 0], [0, 0.17], [0.18, 0]], bevel=0.0), P('Block', [0.36, 0.1, 0.03], [0, 0.7, 0], [250, 250, 252]),
         P('Block', [0.34, 0.2, 0.01], [0, 0.38, -0.184], [250, 250, 252], transp=1, noShadow=True, text={'text': 'MILK', 'color': [60, 110, 200], 'bg': None, 'size': 150, 'res': 256})]
    return [dict(p, pos=[p['pos'][0] + x, p['pos'][1] + y, p['pos'][2] + z]) for p in q]


def spoon(P):
    return [P('Block', [0.09, 0.95, 0.035], [0, -0.1, 0], STEEL, 'Metal'), P('Ball', [0.26, 0.38, 0.09], [0, -0.7, -0.02], STEEL, 'Metal')]


def tray(P, kind):
    o = [P('Block', [2.2, 0.07, 1.5], [0, 0.06, 0], [226, 96, 74])] + [P('Block', a, b, [240, 120, 92]) for a, b in (([2.3, 0.13, 0.1], [0, 0.1, 0.74]), ([2.3, 0.13, 0.1], [0, 0.1, -0.74]), ([0.1, 0.128, 1.42], [1.1, 0.1, 0]), ([0.1, 0.128, 1.42], [-1.1, 0.1, 0]))]
    if kind:
        o += bowl(P, kind, 0.1, 0.32, 0.05)
    o += milk(P, -0.72, 0.1, 0.36) + [P('Sculpt', [1, 1, 1], [-0.6, 0.1, -0.28], [222, 160, 88], 'SmoothPlastic', rot=[0, 24, 0], ref='roll16', refI=0)]
    return o + [P('Block', [0.07, 0.025, 0.72], [-0.2, 0.115, 0.0], STEEL, 'Metal', rot=[0, 8, 0]), P('Ball', [0.2, 0.05, 0.28], [-0.25, 0.125, -0.42], STEEL, 'Metal', rot=[0, 8, 0])]


def machine(P):
    G, D, K = [150, 154, 160], [172, 176, 184], [44, 46, 52]
    o = [P('Block', [4.6, 5.2, 2.8], [0, 3.35, 0.2], G), P('Block', [4.72, 0.3, 2.92], [0, 0.72, 0.2], D, 'Metal'), P('Block', [4.72, 0.3, 2.92], [0, 5.9, 0.2], D, 'Metal')]
    o += [P('Lathe', [2.4, 1.3, 2.4], [-0.9, 6.7, 0.3], D, 'Metal', profile=[[0.2, -0.5], [0.24, -0.5], [0.5, 0.42], [0.5, 0.5], [0.46, 0.5], [0.18, -0.4]], seg=40, double=True)]                        # the hopper
    o += [P('Cylinder', [1.5, 0.44, 0.44], [1.3, 6.7, 0.7], D, 'Metal', rot=[0, 0, 90]), P('Torus', [0.9, 0.9, 0.9], [1.75, 7.4, 0.7], D, 'Metal', tube=0.24, arc=90), P('Cylinder', [0.5, 0.52, 0.52], [1.3, 6.2, 0.7], [90, 94, 102], 'Metal', rot=[0, 0, 90])]
    # the serving slot: a dark hole, a nozzle, a grille
    o += [P('Block', [2.6, 2.5, 0.2], [0, 2.75, -1.22], K), P('Block', [2.8, 0.18, 1.1], [0, 1.45, -1.6], D, 'Metal')] + [P('Block', [2.6, 0.05, 0.06], [0, 1.57, -1.24 - 0.17 * k], K) for k in range(6)]
    o += [P('Block', [0.24, 2.5, 0.5], [s * 1.36, 2.75, -1.34], D, 'Metal') for s in (-1, 1)] + [P('Block', [2.96, 0.3, 0.6], [0, 4.1, -1.36], D, 'Metal')]
    o += [P('Lathe', [0.8, 0.75, 0.8], [0, 3.62, -1.55], STEEL_D, 'Metal', profile=[[0.0, 0.5], [0.5, 0.5], [0.5, 0.1], [0.2, -0.3], [0.2, -0.5], [0.12, -0.5], [0.0, 0.0]], seg=32), P('Ball', [0.2, 0.3, 0.2], [0, 3.2, -1.55], [128, 130, 126], 'WetGloss')]
    # its face: a sign, a screen that never smiles, a red eye, dials, vents, rivets
    o += [P('Block', [3.7, 0.72, 0.1], [0, 5.28, -1.26], K), P('Block', [3.6, 0.62, 0.02], [0, 5.28, -1.325], K, text={'text': 'LUNCH-O-MATIC', 'color': [236, 238, 240], 'bg': [44, 46, 52], 'size': 120, 'res': 768}),
          P('Block', [1.5, 0.5, 0.08], [-0.85, 4.56, -1.24], [20, 26, 24]), P('Block', [1.44, 0.44, 0.02], [-0.85, 4.56, -1.29], [20, 26, 24], text={'text': 'FEELINGS: 0', 'color': [130, 255, 150], 'bg': [16, 24, 20], 'screen': 1.0, 'size': 86, 'res': 384}),
          P('Ball', [0.44, 0.44, 0.24], [1.5, 4.56, -1.26], [255, 50, 40], 'Neon', glowk=0.9), P('Torus', [0.62, 0.62, 0.5], [1.5, 4.56, -1.24], K, tube=0.1)]
    for k in range(2):
        o += [P('Cylinder', [0.1, 0.4, 0.4], [0.3 + 0.55 * k, 4.56, -1.24], [232, 232, 226], rot=[0, 90, 0]), P('Block', [0.04, 0.17, 0.03], [0.3 + 0.55 * k + 0.03, 4.6, -1.305], [200, 40, 40], rot=[0, 0, -40 + 70 * k])]
    for s in (-1, 1):
        o += [P('Block', [0.06, 0.16, 1.7], [s * 2.32, 4.7 - 0.36 * k, 0.2], K) for k in range(5)] + [P('Ball', [0.13, 0.13, 0.08], [s * 2.1, y, -1.21], STEEL, 'Metal') for y in (1.2, 2.2, 3.2, 4.2, 5.2)]
    for x in (-1.9, 1.9):
        for z in (-0.9, 1.3):
            o += [P('Cylinder', [0.24, 0.56, 0.56], [x, 0.28, z], K), P('Block', [0.36, 0.3, 0.34], [x, 0.5, z], D, 'Metal')]
    return o


def vending(P):
    R, D = [206, 44, 50], [150, 28, 36]
    o = [P('Block', [4.0, 7.2, 2.4], [0, 3.8, 0.1], R), P('Block', [4.06, 0.3, 2.46], [0, 0.2, 0.1], [40, 40, 46]), P('Block', [2.6, 4.6, 0.06], [-0.5, 4.25, -1.12], [250, 244, 226], 'Neon', glowk=0.45), P('Block', [2.9, 4.9, 0.1], [-0.5, 4.25, -1.1], [30, 30, 36]),
         P('Block', [3.7, 0.0 + 0.62, 0.05], [0, 7.05, -1.12], [255, 250, 240], 'Neon', glowk=0.6), P('Block', [3.6, 0.58, 0.02], [0, 7.05, -1.16], [255, 250, 240], transp=1, noShadow=True, text={'text': 'SNACK ATTACK', 'color': [206, 44, 50], 'bg': None, 'size': 130, 'res': 768})]
    C = [[240, 180, 60], [90, 170, 90], [70, 130, 210], [230, 110, 60], [190, 90, 180], [250, 220, 90]]
    for r in range(5):
        y = 2.15 + 0.88 * r; o.append(P('Block', [2.6, 0.07, 0.4], [-0.5, y, -1.28], STEEL, 'Metal'))
        for k in range(5):
            c = C[(r * 2 + k) % 6]; x = -1.48 + 0.49 * k
            o.append(P('Block', [0.36, 0.62, 0.16], [x, y + 0.35, -1.28], c, rot=[4, 0, 0]) if (r + k) % 3 else P('Cylinder', [0.56, 0.32, 0.32], [x, y + 0.32, -1.28], c, 'Metal', rot=[0, 0, 90])); o.append(P('Block', [0.24, 0.16, 0.02], [x, y + 0.38, -1.372 if (r + k) % 3 else -1.446], WHITE, rot=[4, 0, 0]) if (r + k) % 3 else P('Block', [0.2, 0.16, 0.02], [x, y + 0.34, -1.442], WHITE))
    o += [P('Block', [2.62, 4.6, 0.04], [-0.5, 4.25, -1.56], [214, 234, 246], 'SmoothPlastic', transp=0.88, noShadow=True)] + [P('Block', a, b, D) for a, b in (([2.96, 0.2, 0.5], [-0.5, 6.64, -1.36]), ([2.96, 0.2, 0.5], [-0.5, 1.9, -1.36]), ([0.17, 4.6, 0.5], [0.88, 4.27, -1.36]), ([0.17, 4.6, 0.5], [-1.88, 4.27, -1.36]))]
    o += [P('Block', [0.76, 1.3, 0.1], [1.42, 5.0, -1.14], [40, 40, 46]), P('Block', [0.6, 0.28, 0.02], [1.42, 5.42, -1.2], [20, 26, 24], text={'text': '1.00', 'color': [130, 255, 150], 'bg': [16, 24, 20], 'screen': 1.0, 'size': 170, 'res': 256})] + [P('Block', [0.14, 0.14, 0.05], [1.24 + 0.18 * (k % 3), 5.08 - 0.18 * (k // 3), -1.2], WHITE) for k in range(9)]
    return o + [P('Block', [0.5, 0.1, 0.05], [1.42, 4.1, -1.12], STEEL, 'Metal'), P('Block', [2.4, 0.9, 0.08], [-0.5, 1.15, -1.13], [40, 40, 46]), P('Block', [2.2, 0.7, 0.04], [-0.5, 1.15, -1.18], [70, 72, 80])]


def mop(P, x=0, z=0, y=0.0, rot=None):
    o = [P('Cylinder', [5.0, 0.15, 0.15], [0, 3.1, 0], [214, 168, 104], 'Wood', rot=[0, 0, 90]), P('Cylinder', [0.5, 0.36, 0.36], [0, 0.72, 0], [70, 130, 200], rot=[0, 0, 90])]
    for k in range(16):
        a, r = k * 2.4, 0.12 + 0.34 * math.sqrt(k / 16); o.append(P('Cylinder', [0.76, 0.13, 0.13], [r * 0.7 * sin(a), 0.36, r * 0.7 * cos(a)], [236, 232, 220] if k % 3 else [222, 216, 202], 'Fabric', rot=[-math.degrees(r * 0.9 * cos(a)) * 0.9, 0, 90 + math.degrees(r * 0.9 * sin(a)) * 0.9]))
    return o


def bucket(P):
    Y, D = [250, 204, 44], [214, 166, 24]
    o = [L(P, 1.9, 1.5, 0.3, [[0, -0.5], [0.4, -0.5], [0.42, -0.46], [0.49, 0.44], [0.5, 0.5], [0.47, 0.5], [0.4, -0.4], [0, -0.42]], Y), P('Cylinder', [0.05, 1.66, 1.66], [0, 1.45, 0], [120, 160, 180], 'WetGloss', rot=[0, 0, 90])]
    o += [P('Block', [1.3, 0.6, 0.9], [0, 1.95, 0.42], D), P('Block', [1.1, 0.5, 0.7], [0, 2.02, 0.42], [90, 70, 20]), P('Cylinder', [1.1, 0.14, 0.14], [0.62, 2.7, 0.42], [90, 92, 100], 'Metal', rot=[0, 0, 70]), P('Block', [0.94, 0.4, 0.02], [0, 1.0, -0.93], Y, transp=1, noShadow=True, text={'text': 'COBB', 'color': [60, 50, 30], 'bg': None, 'size': 150, 'res': 256})]
    for x in (-0.6, 0.6):
        for z in (-0.6, 0.6):
            o += [P('Ball', [0.26, 0.26, 0.26], [x, 0.13, z], [40, 40, 46]), P('Block', [0.2, 0.16, 0.2], [x * 0.94, 0.3, z * 0.94], D)]
    return o


def wet_sign(P):
    Y = [250, 204, 44]; o = []
    for s in (-1, 1):
        o += [P('Block', [1.3, 2.3, 0.07], [0, 1.12, s * 0.42], Y, rot=[s * 20, 0, 0])]
    return o + [P('Block', [1.2, 0.9, 0.01], [0, 1.36, -0.375], Y, rot=[-20, 0, 0], transp=1, noShadow=True, text={'text': 'WET\nFLOOR', 'color': [30, 26, 30], 'bg': None, 'size': 120, 'res': 384}), P('Block', [0.5, 0.12, 0.3], [0, 2.22, 0], [214, 166, 24])]


def pizza(P, slice_=False):
    n = 1 if slice_ else 8; o = []
    if not slice_:
        o += [L(P, 2.7, 0.16, 0, [[0, -0.5], [0.46, -0.5], [0.5, 0], [0.48, 0.5], [0.42, 0.3], [0, 0.3]], [214, 150, 80]), P('Cylinder', [0.05, 2.28, 2.28], [0, 0.14, 0], [214, 60, 40], rot=[0, 0, 90]), P('Cylinder', [0.05, 2.18, 2.18], [0, 0.165, 0], [252, 210, 100], 'WetGloss', rot=[0, 0, 90])]
        for k in range(11):
            a, r = k * 2.399, 0.96 * math.sqrt((k + 0.4) / 11); o.append(P('Cylinder', [0.05, 0.34, 0.34], [r * sin(a), 0.2, r * cos(a)], [196, 48, 36], rot=[0, 0, 90]))
        for k in range(4):
            o.append(P('Block', [0.03, 0.02, 2.2], [0, 0.193 + 0.0008 * k, 0], [180, 110, 50], rot=[0, 45 * k + 10, 0]))
        return o + [P('Ball', [0.2, 0.03, 0.12], [0.8 * sin(k * 1.9), 0.205, 0.8 * cos(k * 1.9)], [70, 140, 60], rot=[0, 60 * k, 0]) for k in range(6)]
    pr = lambda w, l, y, c, t, m='SmoothPlastic': P('Extrude', [t, 1, 1], [0, y, 0], c, m, rot=[0, 90, 90], profile=[[-w, l], [w, l], [0.0, 0.0]], bevel=0.0)
    return [pr(0.42, 1.05, 0.06, [214, 150, 80], 0.09), pr(0.38, 1.0, 0.125, [252, 210, 100], 0.05, 'WetGloss')] + [P('Cylinder', [0.94, 0.2, 0.2], [0, 0.11, -1.06], [206, 138, 70])] + [P('Cylinder', [0.05, 0.24, 0.24], [x, 0.165, z], [196, 48, 36], rot=[0, 0, 90]) for x, z in ((-0.12, -0.8), (0.14, -0.6), (0, -0.32))]


def pizza_box(P):
    C = [236, 214, 176]; o = [P('Block', [3.0, 0.08, 3.0], [0, 0.04, 0], C)] + [P('Block', a, b, C) for a, b in (([3.0, 0.4, 0.08], [0, 0.2, -1.46]), ([3.0, 0.4, 0.08], [0, 0.2, 1.46]), ([0.08, 0.4, 2.84], [1.46, 0.2, 0]), ([0.08, 0.4, 2.84], [-1.46, 0.2, 0]))]
    o += [P('Block', [3.0, 3.0, 0.08], [0, 1.6, 1.86], C, rot=[14, 0, 0]), P('Block', [2.4 / 0.96, 2.4 / 0.92, 0.01], [0, 1.6, 1.81], C, rot=[14, 0, 0], transp=1, noShadow=True, text={'text': '', 'image': A + 'pizza_logo.png', 'bg': None, 'res': 512})]
    return o + [dict(q, pos=[q['pos'][0], q['pos'][1] + 0.09, q['pos'][2]]) for q in pizza(P)]


def cookies(P):
    o = [L(P, 2.0, 0.22, 0, [[0, -0.5], [0.26, -0.5], [0.3, -0.3], [0.48, 0.3], [0.5, 0.5], [0.45, 0.4], [0.28, -0.1], [0, -0.1]], [240, 170, 200], 'Marble')]
    for k in range(10):
        a, r, y = k * 2.399, (0.5 if k < 6 else 0.26 if k < 9 else 0), (0.13 if k < 6 else 0.25 if k < 9 else 0.36); a = k * 1.047 if k < 6 else a
        o += [P('Sculpt', [1, 1, 1], [r * sin(a), y, r * cos(a)], c, m, rot=[6 * sin(k), 50 * k, 6 * cos(k)], ref='cookie16', refI=i) for i, c, m in ((0, [216, 160, 96], 'SmoothPlastic'), (1, [74, 42, 28], 'SmoothPlastic'))]
    return o


def bouquet(P):
    """flowers in paper, the blooms turned to whoever gets them (front -Z)"""
    o = [P('Cone', [1.7, 1.25, 1.25], [0, 0.75, 0], [250, 240, 250], 'Fabric', rot=[0, 0, -90]), P('Torus', [0.5, 0.5, 0.6], [0, 0.55, 0], [230, 90, 130], rot=[90, 0, 0], tube=0.14)]
    C = [[240, 80, 100], [250, 200, 60], [250, 250, 246], [230, 130, 200], [250, 150, 70]]
    o += [P('Ball', [0.62, 0.1, 0.3], [0.62 * sin(q), 1.5, 0.62 * cos(q)], [96, 160, 84], rot=[-24, math.degrees(q) + 90, 0]) for q in [k * 0.9 for k in range(7)]] + [P('Ball', [1.1, 0.6, 1.1], [0, 1.6, 0], [80, 140, 72])]
    for k in range(15):
        a, e = k * 2.399, 1.35 * math.sqrt((k + 0.3) / 15); n = [sin(e) * sin(a), cos(e), sin(e) * cos(a)]
        n = [n[0], n[1] * cos(0.6) + n[2] * sin(0.6), n[2] * cos(0.6) - n[1] * sin(0.6)]                               # the whole dome leans forward
        p = [0.62 * n[0], 1.66 + 0.5 * n[1], 0.62 * n[2]]; c = C[k % 5]
        u = [n[1], -n[0], 0]; lu = math.hypot(*u) or 1; u = [q / lu for q in u]; v = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]]
        o += [P('Ball', [0.22, 0.22, 0.22], [p[i] + 0.17 * (u[i] * cos(q * 1.047) + v[i] * sin(q * 1.047)) for i in range(3)], c) for q in range(6)] + [P('Ball', [0.15, 0.15, 0.15], [p[i] + 0.05 * n[i] for i in range(3)], [150, 90, 40] if k % 5 == 1 else [250, 196, 50])]
    return o


def veg(P):
    o = [P('Block', [2.6, 0.14, 1.6], [0, 0.07, 0], [206, 158, 100], 'Wood')]
    for k, (x, z, r) in enumerate(((-0.75, -0.35, 24), (-0.6, 0.0, 10), (-0.8, 0.4, -14))):
        o += [P('Cone', [1.1, 0.27, 0.27], [x, 0.27, z], [240, 120, 40], rot=[0, r, 0])] + [P('Ball', [0.36, 0.08, 0.1], [x - 0.68 * cos(math.radians(r)), 0.3 + 0.04 * q, z + 0.68 * sin(math.radians(r))], [90, 160, 70], rot=[0, r, 20 * q]) for q in (-1, 0, 1)]
    o += [P('Cylinder', [0.07, 0.26, 0.26], [0.15 + 0.12 * k, 0.2 + 0.02 * (k % 2), 0.45 + 0.05 * sin(k * 2)], [244, 132, 48], rot=[0, 10 * k, 60]) for k in range(5)]
    o += [L(P, 0.66, 0.6, 0.14, [[0, -0.5], [0.3, -0.44], [0.5, -0.06], [0.4, 0.28], [0.12, 0.42], [0.08, 0.5], [0, 0.5]], [222, 170, 100], x=0.85, z=-0.35)] + [P('Ball', [0.62, 0.46, 0.5], [0.95, 0.36, 0.3], [196, 156, 104], 'Sand', rot=[0, 30, 0]), P('Ball', [0.5, 0.42, 0.44], [0.4, 0.34, -0.45], [186, 146, 96], 'Sand', rot=[0, -20, 8])]
    return o + [P('Block', [0.9, 0.24, 0.03], [0.2, 0.18, 0.02], STEEL, 'Metal', rot=[80, 20, 0]), P('Block', [0.5, 0.12, 0.1], [0.84, 0.2, 0.25 - 0.5], [60, 44, 36], 'Wood', rot=[0, 20, 0])]


def clock5(P):
    o = [P('Cylinder', [0.24, 2.0, 2.0], [0, 0, 0.0], [40, 42, 50], rot=[0, 90, 0]), P('Cylinder', [0.05, 1.78, 1.78], [0, 0, -0.115], WHITE, rot=[0, 90, 0])]
    for k in range(12):
        a = k * math.pi / 6; big = k % 3 == 0; o.append(P('Block', [0.09 if big else 0.05, 0.22 if big else 0.13, 0.02], [-0.72 * sin(a), 0.72 * cos(a), -0.148], [30, 30, 36], rot=[0, 0, math.degrees(a)]))
    h = math.radians(150)
    return o + [P('Block', [0.09, 0.48, 0.025], [-0.22 * sin(h), 0.22 * cos(h), -0.16], [30, 30, 36], rot=[0, 0, 150]), P('Block', [0.06, 0.72, 0.025], [0, 0.32, -0.18], [30, 30, 36]), P('Cylinder', [0.08, 0.14, 0.14], [0, 0, -0.17], [206, 44, 50], rot=[0, 90, 0])]


def bed_things(P, M):
    M['crutches'] = sum([[P('Cylinder', [4.4, 0.13, 0.13], [x + s * 0.17, 2.3, 0], [214, 168, 104], 'Wood', rot=[0, 0, 90 + s * 1.6]) for s in (-1, 1)] + [P('Block', [0.72, 0.2, 0.26], [x, 4.6, 0], [90, 92, 100], 'Fabric'), P('Block', [0.5, 0.14, 0.14], [x, 2.7, 0], [90, 92, 100], 'Fabric'), P('Cylinder', [0.2, 0.24, 0.24], [x, 0.1, 0], [50, 50, 56], rot=[0, 0, 90])] for x in (-0.42, 0.42)], [])
    M['iv_stand'] = [P('Cylinder', [6.6, 0.12, 0.12], [0, 3.5, 0], STEEL, 'Metal', rot=[0, 0, 90]), P('Block', [1.1, 0.08, 0.08], [0, 6.75, 0], STEEL, 'Metal')] + [P('Block', [1.0, 0.1, 0.14], [0.45 * cos(a), 0.22, -0.45 * sin(a)], STEEL_D, 'Metal', rot=[0, math.degrees(a), 0]) for a in (0.5, 2.6, 4.7)] + [P('Ball', [0.2, 0.2, 0.2], [0.9 * cos(a), 0.1, -0.9 * sin(a)], [40, 40, 46]) for a in (0.5, 2.6, 4.7)] \
        + [P('Block', [0.62, 1.0, 0.2], [-0.42, 6.1, 0], [206, 232, 244], 'SmoothPlastic', transp=0.35), P('Block', [0.56, 0.6, 0.16], [-0.42, 5.94, 0], [176, 214, 236], 'WetGloss', transp=0.2), P('Block', [0.4, 0.3, 0.02], [-0.42, 6.2, -0.115], WHITE), P('Cylinder', [2.6, 0.04, 0.04], [-0.42, 4.3, 0], [226, 240, 248], rot=[0, 0, 90])]
    M['heart_monitor'] = [P('Block', [1.9, 1.5, 0.9], [0, 0.85, 0], [226, 230, 232]), P('Block', [1.5, 0.96, 0.05], [0, 0.98, -0.46], [16, 24, 24]), P('Block', [1.46 / 0.96, 0.92 / 0.92, 0.02], [0, 0.98, -0.5], [16, 24, 24], text={'text': '', 'image': A + 'monitor.png', 'bg': [12, 20, 20], 'screen': 1.0, 'res': 512})] \
        + [P('Cylinder', [0.06, 0.16, 0.16], [-0.6 + 0.3 * k, 0.32, -0.46], [[90, 170, 120], [240, 190, 60], [226, 70, 60]][k % 3], rot=[0, 90, 0]) for k in range(5)] + [P('Block', [1.7, 0.1, 0.8], [0, 0.05, 0], [150, 156, 160])]
    C = [([250, 220, 120], 'GET\nWELL'), ([246, 170, 190], ''), ([160, 210, 240], 'COME\nBACK'), ([180, 224, 170], ''), ([250, 190, 130], 'THANK\nYOU'), ([210, 184, 240], ''), ([255, 240, 200], 'WE\nMISS\nYOU')]
    M['get_well'] = []
    for k in range(10):
        u, v = k / 10, (k + 1) / 10; a, b = [(q - 0.5) * 7.4 for q in (u, v)], [-1.5 * q * (1 - q) for q in (u, v)]; M['get_well'].append(P('Cylinder', [math.hypot(a[1] - a[0], b[1] - b[0]) + 0.02, 0.045, 0.045], [sum(a) / 2, sum(b) / 2, 0], [240, 236, 226], rot=[0, 0, math.degrees(math.atan2(b[1] - b[0], a[1] - a[0]))]))
    for k, (c, t) in enumerate(C):
        u = (k + 0.8) / 7.6; x, y = (0.5 - u) * 7.4, -1.5 * u * (1 - u); r = 5 * sin(k * 2.3)
        M['get_well'] += [P('Block', [0.86, 1.06, 0.04], [x, y - 0.56, -0.03], c, rot=[0, 0, r]), P('Block', [0.1, 0.24, 0.1], [x, y - 0.02, -0.03], [206, 158, 100], 'Wood')]
        if t:
            M['get_well'].append(P('Block', [0.8, 0.9, 0.01], [x, y - 0.56, -0.058], c, rot=[0, 0, r], transp=1, noShadow=True, text={'text': t, 'color': [70, 60, 90], 'bg': None, 'size': 100, 'res': 256}))
        else:
            M['get_well'] += [P('Ball', [0.3, 0.3, 0.03], [x + s * 0.11, y - 0.5, -0.06], [226, 50, 70]) for s in (-1, 1)] + [P('Block', [0.27, 0.27, 0.025], [x, y - 0.62, -0.06], [226, 50, 70], rot=[0, 0, 45])]
    M['banner_cobb'] = [P('Block', [9.0, 1.5, 0.05], [0, 0, 0], [255, 250, 236], 'Fabric'), P('Block', [8.8, 1.36, 0.01], [0, 0, -0.035], [255, 250, 236], transp=1, noShadow=True, text={'text': 'THANK YOU, MR COBB!', 'color': [214, 60, 60], 'bg': None, 'size': 150, 'res': 1536})]


def add_models(M, P):
    M['soup_pot'] = pot(P)
    for k in ('happy', 'sad', 'plain', 'crush'):
        M['soup_pot_' + k] = pot(P, k)
    M['pot_lid'] = [L(P, 3.46, 0.5, 0, [[0.5, -0.5], [0.5, -0.36], [0.46, -0.2], [0.24, 0.3], [0, 0.42], [0, 0.34], [0.23, 0.22], [0.45, -0.28], [0.47, -0.5]], STEEL, 'Metal', seg=64), P('Cylinder', [0.24, 0.16, 0.16], [0, 0.56, 0], STEEL_D, 'Metal', rot=[0, 0, 90]), P('Ball', [0.5, 0.3, 0.5], [0, 0.76, 0], [40, 40, 46])]
    for k in SOUPS:
        M['bowl_' + k] = bowl(P, k)
    for k in ('happy', 'sad', 'machine', 'crush'):
        M['tray_' + k] = tray(P, k)
    M['tray_none'] = tray(P, None); M['milk_carton'] = milk(P); M['soup_spoon'] = spoon(P)
    M['ladle'] = [P('Cylinder', [2.3, 0.1, 0.1], [0, -0.75, 0], STEEL, 'Metal', rot=[0, 0, 90]), P('Torus', [0.34, 0.34, 0.34], [0, 0.5, 0], STEEL, 'Metal', rot=[0, 90, 0], tube=0.12), L(P, 0.8, 0.42, -2.12, [[0, -0.5], [0.24, -0.42], [0.44, 0.0], [0.5, 0.5], [0.46, 0.5], [0.4, 0.05], [0.2, -0.32], [0, -0.38]], STEEL, 'Metal', z=-0.34)]
    M['lunch_machine'] = machine(P); M['vending'] = vending(P); M['mop'] = mop(P); M['mop_bucket'] = bucket(P); M['wet_sign'] = wet_sign(P)
    M['puppy_sit'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], c, m, ref='puppy', refI=i) for i, c, m in ((0, [252, 246, 234], 'Fabric'), (1, [176, 112, 64], 'Fabric'), (2, [30, 24, 26], 'SmoothPlastic'))] + [P('Torus', [0.62, 0.62, 0.6], [0, 0.76, -0.08], [226, 60, 74], rot=[78, 0, 0], tube=0.11), P('Ball', [0.17, 0.17, 0.1], [0, 0.66, -0.42], [250, 206, 70], 'Metal')] \
        + [P('Ball', [0.3, 0.2, 0.12], [s * 0.17, 1.47, -0.06], [226, 60, 74], rot=[0, 0, s * 24]) for s in (-1, 1)] + [P('Ball', [0.13, 0.13, 0.13], [0, 1.46, -0.08], [200, 40, 56]), P('Block', [0.11, 0.13, 0.03], [0, 0.89, -0.585], [240, 120, 140])]
    M['bouquet'] = bouquet(P); M['pizza16'] = pizza(P); M['pizza_slice'] = pizza(P, True); M['pizza_box16'] = pizza_box(P); M['cookies'] = cookies(P)
    M['cookie_one'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], c, ref='cookie16', refI=i) for i, c in ((0, [216, 160, 96]), (1, [74, 42, 28]))]
    M['dinner_plain'] = [L(P, 2.0, 0.2, 0, [[0, -0.5], [0.28, -0.5], [0.32, -0.3], [0.48, 0.3], [0.5, 0.5], [0.45, 0.4], [0.3, -0.1], [0, -0.1]], [236, 238, 240], 'Marble')] + [P('Torus', [0.95 - 0.13 * (k % 4), 0.95 - 0.13 * (k % 4), 0.5], [0.12 * sin(k * 2.1), 0.16 + 0.05 * (k // 3), 0.12 * cos(k * 2.1)], [230, 226, 212], rot=[90 + 7 * sin(k), 0, 40 * k], tube=0.075) for k in range(12)]
    M['board_veg'] = veg(P); M['clock_5'] = clock5(P); M['tear_fat'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], [150, 210, 246], 'WetGloss', ref='tear_drop', refI=0, transp=0.15)]
    M['recipe'] = [P('Block', [1.3, 0.04, 1.7], [0, 0.02, 0], [255, 250, 232])] + [P('Block', [1.3 / 0.96, 0.01, 1.7 / 0.92], [0, 0.05, 0], [255, 250, 232], transp=1, noShadow=True, text={'text': '', 'image': A + 'recipe.png', 'bg': [255, 250, 232], 'res': 700, 'face': 'Top'})]
    M['recipe_up'] = [P('Block', [1.3, 1.7, 0.03], [0, 0, 0], [255, 250, 232]), P('Block', [1.3 / 0.96, 1.7 / 0.92, 0.01], [0, 0, -0.022], [255, 250, 232], transp=1, noShadow=True, text={'text': '', 'image': A + 'recipe.png', 'bg': [255, 250, 232], 'res': 900})]
    M['poem'] = [P('Block', [1.3, 1.7, 0.03], [0, 0, 0], [255, 250, 240]), P('Block', [1.3 / 0.96, 1.7 / 0.92, 0.01], [0, 0, -0.022], [255, 250, 240], transp=1, noShadow=True, text={'text': '', 'image': A + 'poem.png', 'bg': [255, 250, 240], 'res': 900})]
    bed_things(P, M)
    hp = [[0.0, -0.5]] + [[0.5 * (16 * sin(a) ** 3) / 16, 0.5 * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)) / 15] for a in [math.pi - k * math.pi / 14 for k in range(1, 28)]]
    heart = lambda pts, c, x=0, rz=0: P('Extrude', [0.22, 1, 1], [x, 0, 0], c, 'SmoothPlastic', rot=[0, 90, rz], profile=[[round(a, 4), round(b, 4)] for a, b in pts], bevel=0.05)
    M['heart_red'] = [heart(hp, [232, 44, 76])]; M['heart_pink'] = [heart(hp, [255, 130, 170])]
    zig = [[0.0, 0.09], [0.1, -0.03], [-0.09, -0.15], [0.09, -0.3]]                                              # the crack, from the notch to the tip
    M['heart_half_r'] = [heart(hp[:15] + zig, [214, 34, 62])]; M['heart_half_l'] = [heart([hp[0]] + zig[::-1] + hp[14:], [214, 34, 62])]
    M['heart_broken'] = [dict(q, pos=[0.09 * s, 0, 0]) for s, n in ((1, 'heart_half_r'), (-1, 'heart_half_l')) for q in M[n]]
    M['pizza_tray16'] = [q for q in M['pizza_box16'] if q['pos'][1] + q['size'][1] / 2 < 0.75 and q['size'][1] < 1.0]      # the box without its lid (carried in front of a chest)
    # cooking: knife (origin = the hand, blade ahead = -z, edge down), a carrot along x, its slices, the board
    M['knife16'] = [P('Block', [0.13, 0.2, 0.8], [0, 0, 0], [70, 46, 34], 'Wood'), P('Ball', [0.05, 0.05, 0.05], [0.068, 0.0, 0.2], [214, 220, 228], 'Metal'), P('Ball', [0.05, 0.05, 0.05], [0.068, 0.0, -0.2], [214, 220, 228], 'Metal'),
        P('Extrude', [0.045, 1, 1], [0, 0, 0], [226, 232, 240], 'Metal', profile=[[0.4, 0.13], [1.75, 0.1], [2.0, -0.06], [1.9, -0.2], [0.4, -0.2]], rot=[0, 180, 0], bevel=0.01)]
    M['carrot16'] = [P('Cylinder', [1.0, 0.3, 0.3], [-0.5, 0, 0], [244, 128, 44], 'SmoothPlastic'), P('Cylinder', [0.02, 0.26, 0.26], [0.005, 0, 0], [255, 170, 90], 'SmoothPlastic')] + [P('Ball', [0.5, 0.08, 0.11], [-1.2, 0.05 * k, 0.05 * (k % 2)], [90, 164, 70], 'SmoothPlastic', rot=[0, 14 * k, 16 * k]) for k in (-1, 0, 1)]
    M['carrot_coin'] = [P('Cylinder', [0.07, 0.3, 0.3], [0, 0, 0], [244, 128, 44], 'SmoothPlastic', rot=[0, 0, 90]), P('Cylinder', [0.076, 0.18, 0.18], [0, 0, 0], [255, 176, 96], 'SmoothPlastic', rot=[0, 0, 90])]
    M['cut_board'] = [P('Block', [3.0, 0.14, 1.5], [0, 0.07, 0], [206, 158, 100], 'Wood'), P('Block', [3.0, 0.02, 0.03], [0, 0.145, 0.62], [170, 120, 70], 'Wood')]
    M['milk_open'] = [P('Block', [0.36, 0.5, 0.36], [0, 0.25, 0], [250, 250, 252]), P('Block', [0.39, 0.24, 0.39], [0, 0.17, 0], [80, 150, 224])] + [P('Block', [0.36 if a else 0.02, 0.2, 0.02 if a else 0.36], [s * (0 if a else 0.2), 0.58, s * (0.2 if a else 0)], [250, 250, 252], rot=[s * 24 if a else 0, 0, 0 if a else -s * 24]) for a in (0, 1) for s in (-1, 1)] + [P('Block', [0.33, 0.01, 0.33], [0, 0.505, 0], [240, 246, 252], 'WetGloss')]
    M['note16'] = [P('Ball', [0.34, 0.26, 0.2], [0, 0, 0], [255, 214, 90], 'Neon', rot=[0, 0, 20], glowk=0.6), P('Block', [0.07, 0.8, 0.07], [-0.14, 0.4, 0], [255, 214, 90], 'Neon', glowk=0.6), P('Block', [0.3, 0.09, 0.07], [-0.28, 0.72, 0], [255, 214, 90], 'Neon', rot=[0, 0, 30], glowk=0.6)]
    M['hanky'] = [P('Ball', [0.7, 0.5, 0.3], [0, 0, 0], [250, 250, 252], 'Fabric'), P('Ball', [0.4, 0.6, 0.24], [0.2, -0.2, 0], [240, 244, 250], 'Fabric', rot=[0, 0, 24])]
    eb = lambda y, x=0, z=0: [L(P, 1.1, 0.5, y, [[0, -0.5], [0.22, -0.5], [0.25, -0.42], [0.36, -0.2], [0.48, 0.38], [0.5, 0.5], [0.46, 0.5], [0.43, 0.3], [0.3, -0.25], [0, -0.32]], WHITE, 'Marble', x, z), L(P, 1.115, 0.05, y + 0.41, [[0.47, -0.5], [0.5, 0], [0.485, 0.5], [0.46, 0.5]], [70, 120, 200], 'SmoothPlastic', x, z), P('Cylinder', [0.03, 0.5, 0.5], [x + 0.05, y + 0.1, z], [250, 150, 176], 'WetGloss', rot=[0, 0, 90])]
    M['bowls_three'] = eb(0) + eb(0.2, 0.02, 0.01) + eb(0.4, -0.02, 0.02); M['bowl_none'] = eb(0)
