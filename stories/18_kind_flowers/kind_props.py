"""Story 18 "Kind Flowers" props, registered by tools/gen_models.py (front = -Z)
  fl_<kind>          one picked flower for a hand (origin = where the fingers hold the stem; the flower stands up)     daisy tulip rose sunflower poppy cosmos forget lavender
  sack_shut          Mr Moss's big black sack, tied     sack_open  the same, open and full of flowers (sack_empty: without)     sack_slung  hangs from a hand over a shoulder (origin = the hand)
  map18              the map of the town with 63 red crosses (4.1 x 2.96, origin = middle of the back, four pins)        map_hand   the same as a sheet in two hands
  list18             MR MOSS MUST GO BY SUNDAY, on a clipboard with a pen     list_sheet   the sheet alone     list_l, list_r   torn in two
  chart18            FLOWER FRIDAY: the class counts its flowers     sign18   GET OFF MY GRASS, on a crooked post     mower18  the teacher's push mower, daisies in its box
  cat_sit, cat_grey, cat_eat, cat_curl    cats     cat_bowl   their supper     lantern18   Mr Moss's lantern     jar18_<k>   a flower in a jam jar     door_moss, door_ren18, door_bell   front doors (hinge at x 0)
  blanket18          folded, patchwork     wrench18, oilcan18   what he mends bikes with     bread18   Mrs Bell's basket     moss_band   fresh flowers for his hat (sits on the head)     petals18   a few fallen petals"""
import math
A = '/stories/18_kind_flowers/assets/'; sin, cos, rad = math.sin, math.cos, math.radians
WHITE, STEEL, STEEL_D, GOLD, OAK, WAL, BLACK, IRON = [250, 250, 248], [214, 220, 228], [150, 156, 168], [236, 186, 70], [176, 124, 76], [112, 72, 46], [44, 44, 50], [58, 60, 66]
L = lambda P, d, h, y, prof, c, mat='SmoothPlastic', x=0, z=0, **kw: P('Lathe', [d, h, d], [x, y + h / 2, z], c, mat, profile=prof, seg=kw.pop('seg', 40), **kw)
TOP = dict(daisy=(0.05, 1.12, -0.06), tulip=(0.04, 1.32, 0.03), rose=(-0.04, 1.5, 0.03), sunflower=(0.13, 3.5, -0.34), poppy=(0.0, 1.42, 0.01), cosmos=(-0.02, 1.55, -0.04), forget=(0.02, 0.72, 0.02), lavender=(0.0, 1.1, 0.0))
COL = dict(daisy=[255, 255, 252], tulip=[232, 46, 62], rose=[246, 128, 156], sunflower=[255, 205, 38], poppy=[238, 52, 34], cosmos=[240, 110, 176], forget=[96, 156, 250], lavender=[150, 110, 226])


def Rm(r):
    a, b, c = (rad(v) for v in r); X = [[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]]; Y = [[cos(b), 0, sin(b)], [0, 1, 0], [-sin(b), 0, cos(b)]]; Z = [[cos(c), -sin(c), 0], [sin(c), cos(c), 0], [0, 0, 1]]
    mul = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]; return mul(mul(X, Y), Z)


def bloom(P, kind, head, rot=(0, 0, 0), s=1.0, color=None, **kw):
    """one flower whose HEAD is at 'head', turned by rot (its stem goes down from there)"""
    M, t = Rm(rot), TOP[kind]; return P('Bloom', [0.02, 0.02, 0.02], [round(head[i] - s * sum(M[i][k] * t[k] for k in range(3)), 4) for i in range(3)], list(color or COL[kind]), 'Petal', rot=list(rot), kind=kind, s=s, **kw)


def sack_flowers(P, y, R, n, seed=0, s=0.8):
    K = ['rose', 'daisy', 'tulip', 'poppy', 'cosmos', 'lavender', 'daisy', 'forget', 'sunflower', 'rose', 'tulip']; C = {'tulip': [[232, 46, 62], [255, 190, 46], [150, 78, 200], [240, 96, 160]], 'rose': [[216, 20, 44], [246, 128, 156], [250, 178, 104], [255, 240, 226]]}; o = []
    for i in range(n):
        q = math.sqrt((i + 0.5) / n); a = i * 2.399963 + seed; k = K[(i * 7 + seed) % len(K)]; r = R * q; lean = 44 * q; c = C.get(k, [None])[i % len(C.get(k, [None]))]
        o.append(bloom(P, k, (r * sin(a), y + 0.34 * (1 - q * q) + 0.1 * ((i * 5) % 3 - 1), -r * cos(a)), (-lean * cos(a), (i * 67) % 90 - 45, -lean * sin(a)), s * (0.44 if k == 'sunflower' else 1.0), c))
    return o


def cat(P, i, c, eye=(110, 190, 90), patch=None):
    o = [P('Sculpt', [1, 1, 1], [0, 0, 0], list(c), 'SmoothPlastic', ref='cat18', refI=i)]; Y, Z = (1.4, -0.14) if i == 0 else (0.5, -0.64)
    if i == 0:
        o += [P('Ball', [0.16, 0.2, 0.06], [s * 0.15, Y + 0.03, Z - 0.275], list(eye), 'Shiny') for s in (-1, 1)] + [P('Ball', [0.06, 0.16, 0.03], [s * 0.15, Y + 0.03, Z - 0.305], [20, 22, 24]) for s in (-1, 1)] + [P('Ball', [0.08, 0.06, 0.05], [0, Y - 0.06, Z - 0.35], [236, 130, 140])] + [P('Cylinder', [0.34, 0.012, 0.012], [s * 0.26, Y - 0.1 + 0.03 * k, Z - 0.28], WHITE, rot=[0, s * 20, s * (k * 9 - 5)]) for s in (-1, 1) for k in (-1, 0, 1)] + [P('Ball', [0.09, 0.17, 0.03], [s * 0.24, Y + 0.31, Z - 0.085], [240, 170, 170], rot=[0, 0, -s * 8]) for s in (-1, 1)]
        if patch: o += [P('Ball', [0.46, 0.5, 0.14], [0, 0.88, -0.29], list(patch)), P('Ball', [0.24, 0.17, 0.1], [0, Y - 0.1, Z - 0.285], list(patch))] + [P('Ball', [0.22, 0.14, 0.24], [s * 0.14, 0.06, -0.4], list(patch)) for s in (-1, 1)]
    if i == 2:                                                                 # asleep: two closed eyes, a pink nose, ginger patches
        o += [P('Torus', [0.15, 0.13, 0.5], [-0.34 + s * 0.15, 0.36, -0.648 + 0.02], [70, 50, 44], tube=0.09, arc=180, rot=[16, 0, 180]) for s in (-1, 1)] + [P('Ball', [0.08, 0.06, 0.05], [-0.34, 0.265, -0.69], [236, 130, 140])] + [P('Cylinder', [0.3, 0.012, 0.012], [-0.34 + s * 0.27, 0.24 + 0.03 * k, -0.62], WHITE, rot=[0, s * 20, s * (k * 9 - 5)]) for s in (-1, 1) for k in (-1, 0, 1)] + [P('Ball', [0.6, 0.34, 0.5], [0.24, 0.44, 0.02], [226, 132, 52]), P('Ball', [0.36, 0.22, 0.3], [0.42, 0.3, -0.32], [70, 64, 66]), P('Ball', [0.26, 0.2, 0.24], [-0.18, 0.56, -0.32], [226, 132, 52])]
    return o


def door(P, c, dark, brass, kind):
    o = [P('Block', [3.8, 7.8, 0.26], [1.9, 3.9, 0], c, 'Wood' if kind == 'moss' else 'SmoothPlastic')]; rows = ((1.9, 2.9), (5.5, 3.1)) if kind != 'moss' else ()
    for y, h in rows:
        for x in (1.02, 2.78): o += [P('Block', [1.36, h, 0.06], [x, y, s * 0.14], dark) for s in (-1, 1)] + [P('Block', [1.1, h - 0.28, 0.05], [x, y, s * 0.17], c) for s in (-1, 1)]
    if kind == 'moss':                                                        # planks, iron straps, a peephole, peeling paint, a patch nailed on
        o += [P('Block', [0.06, 7.7, 0.03], [0.76 * k, 3.9, s * 0.135], dark) for k in range(1, 5) for s in (-1, 1)] + [P('Block', [3.1, 0.34, 0.06], [1.6, y, s * 0.16], IRON, 'Metal') for y in (1.2, 6.5) for s in (-1, 1)] + [P('Ball', [0.18, 0.18, 0.1], [x, y, s * 0.2], IRON, 'Metal') for y in (1.2, 6.5) for x in (0.4, 1.3, 2.2, 2.95) for s in (-1, 1)]
        o += [P('Cylinder', [0.3, 0.44, 0.44], [1.9, 5.3, 0], IRON, 'Metal', rot=[0, 90, 0]), P('Cylinder', [0.32, 0.26, 0.26], [1.9, 5.3, 0], [30, 30, 34], rot=[0, 90, 0]), P('Block', [1.5, 0.7, 0.08], [2.6, 3.0, -0.17], [122, 92, 66], 'Wood', rot=[0, 0, 7])] + [P('Ball', [0.1, 0.1, 0.06], [2.6 + sx * 0.6, 3.0 + sy * 0.22 + sx * 0.07, -0.22], STEEL_D, 'Metal') for sx in (-1, 1) for sy in (-1, 1)]
    for s in (-1, 1): o += [P('Ball', [0.42, 0.42, 0.42], [3.42, 3.7, s * 0.36], brass, 'Metal'), P('Cylinder', [0.24, 0.16, 0.16], [3.42, 3.7, s * 0.2], brass, 'Metal', rot=[0, 90, 0]), P('Block', [0.3, 0.6, 0.05], [3.42, 3.6, s * 0.155], brass, 'Metal')]
    for y in (1.0, 3.9, 6.8): o.append(P('Cylinder', [0.6, 0.2, 0.2], [0, y, -0.16], brass, 'Metal', rot=[0, 0, 90]))
    if kind == 'ren': o += [P('Block', [0.9, 0.9, 0.03], [1.9, 6.0, -0.19], GOLD, 'Metal', rot=[0, 0, 45]), P('Block', [0.8, 0.7, 0.01], [1.9, 6.0, -0.215], GOLD, transp=1, noShadow=True, text={'text': '1', 'color': [70, 50, 40], 'bg': None, 'size': 200, 'res': 256})]
    return o


def loaf(P, x, y, z, r):
    """a small crusty loaf with three flour-white cuts"""
    c, k = cos(rad(r)), sin(rad(r)); return [P('Ball', [1.1, 0.5, 0.56], [x, y, z], [190, 112, 50], 'Wood', rot=[0, r, 0])] + [P('Ball', [0.1, 0.08, 0.3], [x + u * c, y + 0.215 - 0.17 * u * u, z - u * k], [250, 226, 184], rot=[0, r + 28, 0]) for u in (-0.28, 0, 0.28)]


def add_models(M, P):
    for k in TOP:                                                              # cut flowers: hold them a little below the middle of the stem
        s, hold = (0.5, 1.9) if k == 'sunflower' else (1.0, {'forget': 0.3, 'daisy': 0.5, 'lavender': 0.5}.get(k, 0.62)); M['fl_' + k] = [bloom(P, k, (TOP[k][0] * s, TOP[k][1] * s - hold * s, TOP[k][2] * s), (0, 0, 0), s)]
    M['sack_shut'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], BLACK, 'SmoothPlastic', ref='sack18', refI=0), P('Torus', [0.72, 0.72, 0.9], [0, 2.3, 0], [170, 136, 90], 'Fabric', rot=[90, 0, 0], tube=0.1), P('Torus', [0.7, 0.7, 0.9], [0, 2.2, 0], [150, 118, 76], 'Fabric', rot=[86, 0, 0], tube=0.1), P('Cylinder', [0.8, 0.07, 0.07], [0.3, 1.9, -0.36], [170, 136, 90], 'Fabric', rot=[20, 0, 74]), P('Cylinder', [0.6, 0.07, 0.07], [0.12, 1.96, -0.4], [170, 136, 90], 'Fabric', rot=[14, 0, 100])]
    M['sack_empty'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], BLACK, 'SmoothPlastic', ref='sack18', refI=1)]; M['sack_open'] = M['sack_empty'] + sack_flowers(P, 2.06, 0.94, 30, 3, 0.92) + [bloom(P, 'daisy', (1.2, 0.1, -0.9), (-80, 30, 0), 0.8), bloom(P, 'tulip', (-1.0, 0.16, -1.25), (-84, -40, 0), 0.8, [255, 190, 46])]
    M['sack_slung'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], BLACK, 'SmoothPlastic', ref='sack18', refI=2)]
    pins = [P('Ball', [0.2, 0.2, 0.16], [sx * 1.94, sy * 1.37, -0.1], c, 'Shiny') for sx, sy, c in ((-1, 1, [214, 40, 50]), (1, 1, [60, 120, 200]), (-1, -1, [250, 190, 50]), (1, -1, [70, 160, 90]))]; sheet = lambda w, h, img, bg, t=0.03, z=0.0: P('Block', [w, h, t], [0, 0, z], bg, text={'text': '', 'image': A + img, 'bg': bg, 'res': 1536 if 'map' in img else 900})
    M['map18'] = [P('Block', [4.5, 3.36, 0.1], [0, 0, 0.06], [120, 84, 54], 'Wood'), sheet(4.1, 2.96, 'map.png', [238, 222, 186])] + pins; M['map_hand'] = [sheet(2.9, 2.1, 'map.png', [238, 222, 186])]
    M['list_sheet'] = [sheet(1.5, 2.13, 'list.png', [250, 246, 232])]; M['list18'] = [P('Block', [1.76, 2.5, 0.08], [0, 0, 0.06], [150, 98, 60], 'Wood'), sheet(1.5, 2.13, 'list.png', [250, 246, 232]), P('Block', [0.8, 0.2, 0.16], [0, 1.14, -0.03], STEEL, 'Metal'), P('Cylinder', [0.14, 0.3, 0.3], [0, 1.26, -0.02], STEEL, 'Metal', rot=[0, 90, 0]), P('Cylinder', [1.1, 0.11, 0.11], [0.98, -0.3, -0.02], [40, 80, 170], 'Shiny', rot=[0, 0, 90]), P('Cone', [0.16, 0.1, 0.1], [0.98, -0.93, -0.02], STEEL, 'Metal', rot=[0, 0, -90]), P('Cylinder', [0.5, 0.015, 0.015], [0.94, 0.5, 0.0], [200, 200, 206], rot=[0, 0, 70])]
    for n in 'lr': M['list_' + n] = [P('Block', [1.5, 2.13, 0.02], [0, 0, 0], [250, 246, 232], transp=1, noShadow=True, text={'text': '', 'image': A + f'list_{n}.png', 'bg': None, 'res': 900, 'both': True})]
    M['chart18'] = [P('Block', [5.5, 4.5, 0.14], [0, 0, 0.1], OAK, 'Wood'), sheet(5.1, 4.08, 'chart.png', [252, 248, 236], 0.04)] + [P('Ball', [0.2, 0.2, 0.14], [s * 2.4, 1.9, -0.05], [214, 40, 50], 'Shiny') for s in (-1, 1)]
    M['chart18b'] = [P('Block', [5.5, 4.5, 0.14], [0, 0, 0.1], OAK, 'Wood'), sheet(5.1, 4.08, 'chart2.png', [252, 248, 236], 0.04)] + [P('Ball', [0.2, 0.2, 0.14], [s * 2.4, 1.9, -0.05], [214, 40, 50], 'Shiny') for s in (-1, 1)]      # the last Friday: nobody can count Ren's
    M['sandwich18'] = [P('Block', [1.0, 0.16, 0.9], [0, y, 0], [240, 212, 160], 'SmoothPlastic') for y in (-0.2, 0.22)] + [P('Block', [1.07, 0.15, 0.97], [0, y, 0], [196, 132, 70], 'SmoothPlastic') for y in (-0.205, 0.215)] + [P('Block', [1.12, 0.05, 1.02], [0, -0.09, 0], [110, 180, 70], 'SmoothPlastic', rot=[0, 4, 3]), P('Block', [1.04, 0.07, 0.94], [0, -0.02, 0], [255, 200, 60], 'SmoothPlastic', rot=[0, -5, 0]), P('Block', [0.98, 0.1, 0.9], [0, 0.07, 0], [214, 60, 50], 'SmoothPlastic')]
    M['sign18'] = [P('Block', [0.34, 4.2, 0.3], [0, 2.0, 0.06], WAL, 'Wood', rot=[0, 0, 4]), P('Block', [3.3, 2.0, 0.2], [-0.2, 3.3, -0.2], [150, 112, 74], 'Wood', rot=[0, 0, -5], text={'text': '', 'image': A + 'sign.png', 'bg': [150, 112, 74], 'res': 900})] + [P('Ball', [0.14, 0.14, 0.08], [-0.2 + x, 3.3 + y, -0.32], STEEL_D, 'Metal') for x, y in ((-1.48, 0.9), (1.42, 0.7), (-1.5, -0.6), (1.34, -0.86))]
    # push mower: a reel of blades between two wheels, a box behind it for what it cuts, a long handle
    MW = [214, 60, 50]; o = [P('Cylinder', [2.0, 0.16, 0.16], [0, 0.62, -0.5], STEEL_D, 'Metal')] + [P('Block', [1.86, 0.06, 0.3], [0, 0.62 + 0.34 * cos(a), -0.5 + 0.34 * sin(a)], STEEL, 'Metal', rot=[math.degrees(a) + 24, 0, 0]) for a in [k * 1.2566 for k in range(5)]] + [P('Block', [1.94, 0.44, 0.1], [0, 0.34, -0.06], MW, 'Metal', rot=[28, 0, 0]), P('Block', [1.94, 0.12, 0.5], [0, 1.08, -0.5], MW, 'Metal')]
    for s in (-1, 1): o += [P('Torus', [1.24, 1.24, 1.3], [s * 1.1, 0.66, -0.5], [36, 36, 40], 'SmoothPlastic', rot=[0, 90, 0], tube=0.13), P('Cylinder', [0.1, 1.0, 1.0], [s * 1.1, 0.66, -0.5], MW, 'Metal'), P('Cylinder', [0.18, 0.3, 0.3], [s * 1.12, 0.66, -0.5], STEEL, 'Metal'), P('Cylinder', [4.0, 0.13, 0.13], [s * (0.44 + 0.0), 2.2, 1.0], STEEL, 'Metal', rot=[0, 52 + 0.0, 0]) if False else P('Block', [0.12, 3.9, 0.12], [s * 0.62, 2.16, 0.98], STEEL, 'Metal', rot=[46, 0, 0])]
    o += [P('Cylinder', [1.9, 0.2, 0.2], [0, 3.52, 2.38], [40, 40, 46], 'SmoothPlastic'), P('Cylinder', [1.24, 0.1, 0.1], [0, 2.3, 1.12], STEEL, 'Metal')] + [P('Block', [1.9, 0.95, 0.06], [0, 0.72, z], [120, 150, 96], 'Fabric', rot=[r, 0, 0]) for z, r in ((1.42, -10),)] + [P('Block', [0.06, 0.95, 1.3], [s * 0.94, 0.72, 0.8], [120, 150, 96], 'Fabric') for s in (-1, 1)] + [P('Block', [1.9, 0.06, 1.3], [0, 0.26, 0.8], [104, 132, 84], 'Fabric')]
    o += [bloom(P, ['daisy', 'cosmos', 'poppy', 'daisy', 'tulip'][k % 5], (-0.72 + 0.48 * (k % 4), 1.16 + 0.1 * (k % 3), 0.42 + 0.34 * (k // 4)), ((k * 37) % 50 - 25, k * 50, (k * 53) % 60 - 30), 0.62) for k in range(12)]; M['mower18'] = o
    M['cat_sit'] = cat(P, 0, (226, 132, 52), patch=(252, 236, 214)); M['cat_grey'] = cat(P, 0, (118, 124, 140), (236, 190, 60), (226, 230, 238)); M['cat_eat'] = cat(P, 1, (54, 52, 58)); M['cat_eat_o'] = cat(P, 1, (226, 132, 52)); M['cat_curl'] = cat(P, 2, (240, 226, 206))
    M['cat_bowl'] = [L(P, 1.0, 0.3, 0, [[0, -0.5], [0.44, -0.5], [0.5, 0.0], [0.42, 0.5], [0.36, 0.5], [0.3, -0.1], [0, -0.1]], [80, 140, 200], 'Shiny')] + [P('Ball', [0.17, 0.13, 0.17], [0.2 * cos(k * 2.4) * (k / 9) ** 0.5, 0.2 + 0.03 * (k % 3), 0.2 * sin(k * 2.4) * (k / 9) ** 0.5], [[150, 90, 54], [176, 110, 66], [128, 74, 46]][k % 3]) for k in range(14)]
    M['lantern18'] = [L(P, 0.8, 0.16, 0, [[0, -0.5], [0.5, -0.5], [0.44, 0.5], [0, 0.5]], IRON, 'Metal'), L(P, 0.8, 0.34, 0.96, [[0.5, -0.5], [0.3, 0.2], [0.12, 0.5], [0, 0.5]], IRON, 'Metal'), P('Cylinder', [0.8, 0.56, 0.56], [0, 0.56, 0], [255, 236, 190], 'Glass', transp=0.72, noShadow=True, rot=[0, 0, 90]), P('Ball', [0.2, 0.4, 0.2], [0, 0.46, 0], [255, 190, 90], 'Neon', glowk=1.0), P('Cylinder', [0.16, 0.14, 0.14], [0, 0.22, 0], [250, 240, 220], rot=[0, 0, 90]), P('Torus', [0.62, 0.62, 0.7], [0, 1.52, 0], IRON, 'Metal', tube=0.07)] + [P('Cylinder', [0.84, 0.05, 0.05], [0.33 * cos(a), 0.56, 0.33 * sin(a)], IRON, 'Metal', rot=[0, 0, 90]) for a in [k * 1.5708 + 0.785 for k in range(4)]]
    jar = [L(P, 0.84, 1.0, 0, [[0, -0.5], [0.46, -0.5], [0.5, -0.4], [0.5, 0.26], [0.4, 0.42], [0.4, 0.5], [0.36, 0.5], [0.36, 0.42], [0.46, 0.24], [0.46, -0.36], [0, -0.44]], [214, 236, 240], 'Glass', transp=0.72, noShadow=True), P('Cylinder', [0.5, 0.72, 0.72], [0, 0.32, 0], [150, 206, 230], 'SmoothPlastic', transp=0.66, noShadow=True, rot=[0, 0, 90])]
    for k, (kind, s) in enumerate((('tulip', 1.0), ('rose', 1.0), ('daisy', 1.1), ('poppy', 1.0))): M[f'jar18_{kind}'] = jar + [bloom(P, kind, (0.16, 0.12 + TOP[kind][1] * s * 0.98, -0.08), (-3, 20 * k, -6), s), bloom(P, ('daisy', 'forget', 'forget', 'daisy')[k], (-0.24, 1.25, -0.12), (-8, 40, 12), 0.95)]
    M['door_moss'] = door(P, [70, 76, 66], [46, 50, 44], IRON, 'moss'); M['door_ren18'] = door(P, [60, 120, 190], [44, 92, 150], GOLD, 'ren'); M['door_bell'] = door(P, [244, 150, 176], [222, 110, 142], GOLD, 'bell')
    PC = [[206, 70, 70], [240, 190, 90], [90, 140, 190], [110, 160, 110], [230, 150, 170], [250, 236, 210]]; M['blanket18'] = [P('Block', [0.62, 0.17, 0.62], [-0.93 + 0.62 * i, 0.1 + 0.19 * y, -0.62 + 0.62 * j], PC[(i * 2 + j + y * 3) % 6], 'Fabric') for y in range(3) for i in range(4) for j in range(3)] + [P('Cylinder', [1.86, 0.19, 0.19], [0, 0.1 + 0.19 * y, -0.93], PC[(y * 2 + 1) % 6], 'Fabric') for y in range(3)]
    M['wrench18'] = [P('Block', [0.2, 1.3, 0.1], [0, 0, 0], STEEL, 'Metal'), P('Torus', [0.46, 0.46, 0.8], [0, 0.78, 0], STEEL, 'Metal', tube=0.16, arc=270, rot=[0, 0, 135]), P('Torus', [0.42, 0.42, 0.8], [0, -0.76, 0], STEEL, 'Metal', tube=0.16)]
    M['oilcan18'] = [L(P, 0.8, 0.6, 0, [[0, -0.5], [0.5, -0.5], [0.5, 0.1], [0.2, 0.5], [0, 0.5]], [206, 60, 50], 'Metal'), P('Cylinder', [0.9, 0.08, 0.08], [0.26, 0.92, 0], STEEL, 'Metal', rot=[0, 0, 56]), P('Torus', [0.5, 0.5, 0.8], [-0.42, 0.34, 0], [206, 60, 50], 'Metal', tube=0.1)]
    M['bread18'] = [L(P, 2.0, 0.8, 0, [[0, -0.5], [0.4, -0.5], [0.5, 0.5], [0.46, 0.5], [0.37, -0.4], [0, -0.4]], [190, 136, 80], 'Wood'), P('Torus', [1.0, 1.0, 1.2], [0, 0.8, 0], [170, 116, 66], 'Wood', rot=[90, 0, 0], tube=0.06) if False else P('Torus', [1.96, 1.96, 1.2], [0, 0.8, 0], [170, 116, 66], 'Wood', rot=[90, 0, 0], tube=0.05), P('Ball', [1.66, 0.36, 1.66], [0, 0.66, 0], [250, 236, 240], 'Fabric')] + [q for x, y, z, r in ((-0.42, 1.02, -0.2, 20), (0.42, 1.0, -0.26, -24), (-0.3, 1.0, 0.42, -60), (0.4, 1.02, 0.4, 50), (0.02, 1.32, 0.02, 84)) for q in loaf(P, x, y, z, r)]
    M['moss_band'] = [bloom(P, k, (0.79 * sin(rad(a)), 0.77 + 0.136 * cos(rad(a)), -0.79 * cos(rad(a)) + 0.05), (-66 * cos(rad(a)), 0, -66 * sin(rad(a))), s) for k, a, s in (('daisy', 26, 0.44), ('poppy', 47, 0.44), ('forget', 9, 0.44), ('daisy', 68, 0.38), ('cosmos', 88, 0.38))]
    M['doorglow18'] = [P('Block', [3.7, 7.5, 0.05], [1.9, 3.85, 0], [255, 176, 92], 'Neon', glowk=0.32, noShadow=True)]      # the warm room behind an open door (placed like the door, a little behind it)
    M['petals18'] = [P('Ball', [0.2, 0.03, 0.14], [0.9 * cos(k * 2.4) * (k / 13) ** 0.5, 0.03, 0.9 * sin(k * 2.4) * (k / 13) ** 0.5], [[246, 128, 156], [255, 250, 246], [255, 205, 60], [232, 46, 62]][k % 4], rot=[0, k * 50, 8]) for k in range(14)]
