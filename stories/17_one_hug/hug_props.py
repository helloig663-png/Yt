"""Story 17 "One Hug Keeps You Warm for a Year" props, registered by tools/gen_models.py (front = -Z)
  mitten, mitten_l          the red knitted mitten, right and left (1.0 high, origin = its tip side; the cuff is up)
  mitten_frame              Mr Finch's: in a golden frame with a little brass lamp (2.6 x 3.1, origin = middle of the back, hangs on a wall)
  mitten_nail               Mom's: on a nail in a wooden board by the front door (origin = middle of the back)      mitten_nail_empty   the same without it
  hug_full hug_low hug_out  the little heart on everybody's chest: how much hug is left (0.7 wide; full glows gold, low is a red ember, out is grey)
  shovel17, shovel17_full   snow shovel (origin = the upper hand, the blade hangs down 3.6) without / with snow
  ice_tub, ice_cone         ice cream        chilis, chili        hot peppers        tv_storm   an old TV: BLIZZARD TONIGHT       days_364   "DAYS SINCE MY LAST HUG"
  thermo17                  a big thermometer, far below zero       stopwatch17   eleven minutes       icicles17   a row of them (4 wide, origin = the gutter)       binos   binoculars
  door_ren, door_finch      front doors (hinge at x 0, 3.8 wide, 7.8 high, wreath / brass knocker)       mat17   door mat       sled17   wooden sled       snowheap 0..2, snowcap   snow"""
import math

A = '/stories/17_one_hug/assets/'
sin, cos = math.sin, math.cos
WHITE, SNOW, ICE, STEEL, STEEL_D, GOLD, OAK, WAL = [250, 250, 248], [246, 250, 255], [206, 232, 250], [214, 220, 228], [150, 156, 168], [236, 186, 70], [176, 124, 76], [112, 72, 46]
L = lambda P, d, h, y, prof, c, mat='SmoothPlastic', x=0, z=0, **kw: P('Lathe', [d, h, d], [x, y + h / 2, z], c, mat, profile=prof, seg=kw.pop('seg', 40), **kw)
HP = [[0.0, -0.5]] + [[0.5 * sin(a) ** 3, 0.5 * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)) / 15] for a in [math.pi - k * math.pi / 14 for k in range(1, 28)]]


def mitten(P, x=0, y=0, z=0, s=1.0, left=False, rot=None):
    m = -1 if left else 1
    return [P('Sculpt', [m * s, s, s], [x, y, z], c, 'Fabric', ref='mitten17', refI=i, **({'rot': rot} if rot else {})) for i, c in ((0, [206, 34, 44]), (1, [250, 248, 244]), (2, [252, 252, 252]))]


def heart(P, w, x, y, z, c, mat='SmoothPlastic', t=0.12, **kw):
    return P('Extrude', [t, 1, 1], [x, y, z], c, mat, rot=[0, 90, 0], profile=[[round(a * w, 4), round(b * w, 4)] for a, b in HP], bevel=0.03 * w, **kw)


def snow(P, x, y, z, w, h=0.3, d=None):
    return P('Ball', [w, h, d or w], [x, y, z], SNOW, 'Snow')


def door(P, c, dark, brass, wreath):
    o = [P('Block', [3.8, 7.8, 0.26], [1.9, 3.9, 0], c, 'SmoothPlastic')]
    for y, h in ((1.7, 2.4), (4.35, 2.1)):
        for x in (1.02, 2.78): o += [P('Block', [1.36, h, 0.06], [x, y, s * 0.14], dark) for s in (-1, 1)] + [P('Block', [1.1, h - 0.28, 0.05], [x, y, s * 0.17], c) for s in (-1, 1)]
    o += [P('Block', [2.66, 1.08, 0.27], [1.9, 6.6, 0], [255, 214, 150], 'Neon', glowk=0.3)] + [P('Block', [2.66, 1.08, 0.05], [1.9, 6.6, s * 0.2], [226, 238, 246], 'FrostGlass', transp=0.85, noShadow=True) for s in (-1, 1)] + [P('Block', [2.9, 0.14, 0.5], [1.9, 6.6 + s * 0.59, 0], dark) for s in (-1, 1)] + [P('Block', [0.14 if x in (0.51, 3.29) else 0.1, 1.3, 0.5], [x, 6.6, 0], dark) for x in (0.51, 1.05, 1.9, 2.75, 3.29)]   # a real frosty pane over the light
    for s in (-1, 1): o += [P('Ball', [0.42, 0.42, 0.42], [3.42, 3.7, s * 0.36], brass, 'Metal'), P('Cylinder', [0.24, 0.16, 0.16], [3.42, 3.7, s * 0.2], brass, 'Metal', rot=[0, 90, 0]), P('Block', [0.3, 0.6, 0.05], [3.42, 3.6, s * 0.155], brass, 'Metal')]
    for y in (1.0, 3.9, 6.8): o.append(P('Cylinder', [0.6, 0.2, 0.2], [0, y, -0.16], brass, 'Metal', rot=[0, 0, 90]))
    if wreath:
        for k in range(26):
            a = k * math.tau / 26; r = 0.72 + 0.06 * (k % 3); o.append(P('Ball', [0.46, 0.3, 0.3], [1.9 + r * cos(a), 4.9 + r * sin(a), -0.34], [[46, 104, 62], [58, 122, 70], [38, 88, 54]][k % 3], 'Grass', rot=[0, 0, math.degrees(a) + 60]))
        o += [P('Ball', [0.17, 0.17, 0.17], [1.9 + 0.76 * cos(a), 4.9 + 0.76 * sin(a), -0.52], [214, 40, 50], 'Shiny') for a in [k * 0.785 + 0.3 for k in range(8)]] + [P('Ball', [0.5, 0.3, 0.2], [1.9 + s * 0.26, 4.2, -0.52], [214, 40, 50], 'Fabric', rot=[0, 0, s * 24]) for s in (-1, 1)] + [P('Block', [0.16, 0.6, 0.06], [1.9 + s * 0.16, 3.86, -0.5], [214, 40, 50], 'Fabric', rot=[0, 0, s * 12]) for s in (-1, 1)]
    else: o += [P('Torus', [0.7, 0.7, 0.8], [1.9, 5.0, -0.24], brass, 'Metal', tube=0.1), P('Ball', [0.3, 0.3, 0.24], [1.9, 5.36, -0.22], brass, 'Metal')]
    return o


def add_models(M, P):
    M['mitten'] = mitten(P); M['mitten_l'] = mitten(P, left=True)
    # golden frame: corners with scrolls, velvet, a brass picture lamp
    f = [P('Block', [2.1, 2.6, 0.12], [0, 0, -0.06], [40, 52, 96], 'Fabric')]
    for s in (-1, 1): f += [P('Cylinder', [3.0, 0.42, 0.34], [s * 1.18, 0, -0.18], GOLD, 'Gold', rot=[0, 0, 90]), P('Cylinder', [2.76, 0.42, 0.34], [0, s * 1.38, -0.18], GOLD, 'Gold'), P('Cylinder', [2.5, 0.12, 0.12], [s * 0.95, 0, -0.32], [250, 214, 120], 'Gold', rot=[0, 0, 90]), P('Cylinder', [2.0, 0.12, 0.12], [0, s * 1.15, -0.32], [250, 214, 120], 'Gold')]
    for sx in (-1, 1):
        for sy in (-1, 1): f += [P('Ball', [0.62, 0.62, 0.42], [sx * 1.18, sy * 1.38, -0.2], GOLD, 'Gold'), P('Torus', [0.5, 0.5, 0.6], [sx * 1.18, sy * 1.38, -0.38], [250, 214, 120], 'Gold', tube=0.12)]
    f += [P('Ball', [0.5, 0.7, 0.4], [0, 1.6, -0.22], GOLD, 'Gold')] + [P('Ball', [0.6, 0.24, 0.3], [s * 0.42, 1.56, -0.22], GOLD, 'Gold', rot=[0, 0, -s * 18]) for s in (-1, 1)] + mitten(P, -0.06, -0.86, -0.3, 1.7)
    M['mitten_frame'] = f + [P('Block', [1.86, 2.28, 0.03], [0, 0, -0.62], [226, 238, 246], 'Glass', transp=0.9, noShadow=True), P('Cylinder', [1.5, 0.26, 0.26], [0, 2.3, -0.8], GOLD, 'Metal'), P('Cylinder', [1.3, 0.12, 0.12], [0, 2.2, -0.84], [255, 236, 190], 'Neon', light=None) if False else P('Cylinder', [1.3, 0.12, 0.12], [0, 2.19, -0.84], [255, 236, 190], 'Neon', glowk=0.8), P('Cylinder', [0.8, 0.07, 0.07], [0, 2.1, -0.4], GOLD, 'Metal', rot=[0, 90, 24])]
    board = [P('Block', [1.7, 2.3, 0.14], [0, 0, -0.07], OAK, 'Wood'), P('Block', [1.5, 2.1, 0.05], [0, 0, -0.16], [198, 146, 96], 'Wood'), P('Cylinder', [0.34, 0.09, 0.09], [0, 0.72, -0.32], STEEL_D, 'Metal', rot=[0, 90, 0]), P('Cylinder', [0.05, 0.2, 0.2], [0, 0.72, -0.5], STEEL, 'Metal', rot=[0, 90, 0])] + [P('Ball', [0.1, 0.1, 0.06], [s * 0.7, t * 1.0, -0.19], STEEL_D, 'Metal') for s in (-1, 1) for t in (-1, 1)]
    M['mitten_nail_empty'] = board; M['mitten_nail'] = board + mitten(P, 0.02, -0.72, -0.38, 1.42, left=True, rot=[-4, 0, 3]) + [P('Torus', [0.24, 0.3, 0.3], [0.02, 0.64, -0.38], [206, 34, 44], 'Fabric', tube=0.12)]
    ring_ = lambda c, mat='Metal', **k: heart(P, 0.78, 0, 0, 0.02, c, mat, 0.08, **k)
    M['hug_full'] = [ring_([250, 206, 110], 'Gold'), heart(P, 0.64, 0, 0, -0.03, [255, 176, 66], 'Neon', 0.12, glowk=0.9), P('Ball', [0.16, 0.1, 0.04], [-0.14, 0.12, -0.1], [255, 244, 214], 'Neon', rot=[0, 0, 30], glowk=0.6)]
    M['hug_low'] = [ring_([150, 120, 116]), heart(P, 0.64, 0, 0, -0.015, [74, 60, 70], 'SmoothPlastic', 0.09), P('Extrude', [0.12, 1, 1], [0, 0, -0.03], [240, 70, 40], 'Neon', rot=[0, 90, 0], profile=[[round(a * 0.62, 4), round(min(b, -0.26) * 0.62, 4)] for a, b in HP if b < -0.1], bevel=0.01, glowk=0.8)]
    M['hug_out'] = [ring_([150, 158, 170]), heart(P, 0.64, 0, 0, -0.03, [116, 128, 146], 'SmoothPlastic', 0.12)] + [P('Block', [0.03, 0.2, 0.03], [x, y, -0.1], [220, 236, 250], rot=[0, 0, r]) for x, y, r in ((0.0, 0.05, 24), (-0.05, -0.1, -30), (0.03, -0.22, 20))]
    # snow shovel
    sh = [P('Cylinder', [3.0, 0.17, 0.17], [0, -1.35, 0], [196, 146, 92], 'Wood', rot=[0, 0, 90]), P('Torus', [0.66, 0.5, 0.6], [0, 0.42, 0], [50, 60, 80], tube=0.13), P('Cylinder', [0.62, 0.2, 0.2], [0, 0.62, 0], [50, 60, 80]), P('Cylinder', [0.5, 0.24, 0.24], [0, -2.7, 0], [50, 60, 80], rot=[0, 0, 90])]
    sh += [P('Block', [2.0, 1.5, 0.08], [0, -3.5, -0.1], [50, 110, 200], rot=[-10, 0, 0])] + [P('Block', [0.08, 1.5, 0.4], [s * 0.98, -3.5, -0.26], [40, 92, 176], rot=[-10, 0, 0]) for s in (-1, 1)] + [P('Block', [2.0, 0.1, 0.34], [0, -2.78, 0.06 - 0.16], [40, 92, 176], rot=[-10, 0, 0]), P('Block', [2.04, 0.12, 0.12], [0, -4.24, 0.02], STEEL, 'Metal', rot=[-10, 0, 0])] + [P('Block', [0.07, 1.3, 0.06], [x, -3.5, -0.16], [70, 132, 220], rot=[-10, 0, 0]) for x in (-0.5, 0, 0.5)]
    M['shovel17'] = sh; M['shovel17_full'] = sh + [P('Ball', [1.9, 1.35, 0.9], [0, -3.45, -0.46], SNOW, 'Snow'), P('Ball', [1.2, 0.9, 0.9], [0.3, -3.2, -0.72], SNOW, 'Snow'), P('Ball', [0.9, 0.7, 0.7], [-0.45, -3.6, -0.78], SNOW, 'Snow')]
    scoop = lambda x, y, z, c, r=0.62: [P('Ball', [r, r * 0.92, r], [x, y, z], c, 'Cream')] + [P('Ball', [r * 0.34, r * 0.18, r * 0.34], [x + r * 0.44 * cos(a), y - r * 0.26, z + r * 0.44 * sin(a)], c, 'Cream') for a in [k * 0.9 for k in range(7)]]
    M['ice_tub'] = [L(P, 1.5, 0.8, 0, [[0, -0.5], [0.4, -0.5], [0.5, 0.5], [0.46, 0.5], [0.37, -0.42], [0, -0.42]], [250, 170, 190]), L(P, 1.52, 0.16, 0.36, [[0.46, -0.5], [0.485, 0.5], [0.45, 0.5]], WHITE)] + scoop(-0.3, 0.92, -0.12, [250, 236, 200]) + scoop(0.32, 0.92, -0.1, [246, 160, 180]) + scoop(0.0, 0.96, 0.3, [126, 80, 56]) + scoop(0.02, 1.3, -0.02, [180, 226, 200], 0.56) + [P('Ball', [0.2, 0.2, 0.2], [0.02, 1.66, -0.02], [220, 30, 50], 'Shiny'), P('Block', [0.07, 1.1, 0.03], [0.56, 1.3, 0.2], STEEL, 'Metal', rot=[0, 0, -24])] + [P('Block', [0.05, 0.12, 0.05], [0.24 * cos(k * 1.3), 1.42 - 0.03 * (k % 3), 0.24 * sin(k * 1.3)], c, rot=[40 * k, 20 * k, 0]) for k, c in enumerate(([240, 80, 90], [90, 160, 240], [250, 206, 60], [120, 200, 110], [240, 120, 200]))]
    M['ice_cone'] = [P('Cone', [1.1, 0.62, 0.62], [0, -0.2, 0], [222, 166, 98], 'Wood', rot=[0, 0, -90])] + scoop(0, 0.5, 0, [250, 236, 200], 0.72) + scoop(0, 0.98, 0, [246, 160, 180], 0.64)
    chili = lambda x, y, z, r, c=(214, 30, 34), s=1.0: [P('Ball', [0.24 * s, 0.7 * s, 0.24 * s], [x, y, z], list(c), 'Shiny', rot=[0, 0, r]), P('Ball', [0.13 * s, 0.4 * s, 0.13 * s], [x + 0.4 * s * sin(math.radians(r)), y - 0.38 * s * cos(math.radians(r)), z], list(c), 'Shiny', rot=[0, 0, r + 16]), P('Cylinder', [0.2 * s, 0.07 * s, 0.07 * s], [x - 0.4 * s * sin(math.radians(r)), y + 0.4 * s * cos(math.radians(r)), z], [70, 140, 60], rot=[0, 0, 90 + r]), P('Ball', [0.2 * s, 0.1 * s, 0.2 * s], [x - 0.32 * s * sin(math.radians(r)), y + 0.32 * s * cos(math.radians(r)), z], [80, 150, 66], rot=[0, 0, r])]
    M['chili'] = chili(0, 0, 0, 0, s=1.4); M['chilis'] = [L(P, 1.7, 0.66, 0, [[0, -0.5], [0.26, -0.5], [0.42, -0.1], [0.5, 0.5], [0.46, 0.5], [0.36, 0.0], [0, -0.38]], [70, 120, 200], 'Shiny')] + [q for k in range(9) for q in chili(0.32 * cos(k * 0.7), 0.8 + 0.07 * (k % 3), 0.32 * sin(k * 0.7), 24 * cos(k * 0.7) + 4, (226, 60, 30) if k % 3 else (240, 150, 30))]
    M['tv_storm'] = [P('Block', [4.6, 3.4, 1.9], [0, 2.5, 0.2], [150, 96, 62], 'Wood'), P('Block', [4.3, 3.1, 0.12], [0, 2.5, -0.78], [60, 50, 50]), P('Block', [3.5, 2.5, 0.1], [-0.3, 2.55, -0.85], [40, 70, 120], 'SmoothPlastic', text={'text': '', 'image': A + 'storm.png', 'bg': [28, 66, 120], 'res': 720, 'glow': 0.3})] + [P('Cylinder', [0.16, 0.42, 0.42], [1.78, y, -0.9], GOLD, 'Metal', rot=[0, 90, 0]) for y in (3.4, 2.8)] + [P('Block', [0.5, 0.05, 0.05], [1.78, 1.5 + 0.14 * k, -0.86], [120, 110, 100]) for k in range(6)] + [P('Cylinder', [1.0, 0.14, 0.14], [s * 1.7, 0.45, z], WAL, 'Wood', rot=[0, 0, 90 + s * 9]) for s in (-1, 1) for z in (-0.4, 0.8)] + [P('Cylinder', [1.9, 0.05, 0.05], [s * 0.5, 5.0, 0.3], STEEL, 'Metal', rot=[0, 0, 90 - s * 30]) for s in (-1, 1)] + [P('Ball', [0.14, 0.14, 0.14], [s * 0.98, 5.82, 0.3], STEEL, 'Metal') for s in (-1, 1)]
    M['days_364'] = [P('Block', [3.6, 2.6, 0.16], [0, 0, 0], [64, 100, 160], 'Wood'), P('Block', [3.4, 0.74, 0.02], [0, 0.84, -0.095], [64, 100, 160], transp=1, noShadow=True, text={'text': 'DAYS SINCE\nMY LAST HUG', 'color': [255, 250, 236], 'bg': None, 'size': 96, 'res': 512})] + [q for k, n in enumerate('364') for q in (P('Block', [0.94, 1.36, 0.12], [1.05 - 1.05 * k, -0.38, -0.12], WHITE), P('Block', [0.94, 0.03, 0.02], [1.05 - 1.05 * k, -0.38, -0.2], [160, 160, 170]), P('Block', [0.9, 1.3, 0.01], [1.05 - 1.05 * k, -0.38, -0.187], WHITE, transp=1, noShadow=True, text={'text': n, 'color': [206, 40, 50], 'bg': None, 'size': 300, 'res': 256}))] + [P('Cylinder', [0.9, 0.05, 0.05], [s * 0.38, 1.55, 0], [196, 160, 110], rot=[0, 0, -s * 38]) for s in (-1, 1)]
    M['thermo17'] = [P('Block', [1.1, 3.8, 0.16], [0, 0, 0], WHITE, 'Wood'), P('Block', [1.2, 0.2, 0.2], [0, 1.95, 0], [206, 60, 50]), P('Cylinder', [2.7, 0.24, 0.24], [0, 0.2, -0.14], [226, 234, 242], 'Glass', transp=0.6, noShadow=True, rot=[0, 0, 90]), P('Cylinder', [0.5, 0.18, 0.18], [0, -0.95, -0.14], [50, 110, 230], 'Neon', rot=[0, 0, 90], glowk=0.4), P('Ball', [0.44, 0.44, 0.4], [0, -1.35, -0.16], [50, 110, 230], 'Neon', glowk=0.4)] + [P('Block', [0.28 if k % 2 else 0.18, 0.03, 0.02], [0.28, -0.8 + 0.24 * k, -0.09], [60, 64, 80]) for k in range(11)] + [P('Block', [0.36, 0.3, 0.01], [-0.34, y, -0.09], WHITE, transp=1, noShadow=True, text={'text': t, 'color': c, 'bg': None, 'size': 130, 'res': 192}) for t, y, c in (('+30', 1.5, [206, 60, 50]), ('0', 0.4, [60, 64, 80]), ('-40', -0.8, [50, 110, 230]))] + [snow(P, 0, 2.12, 0, 1.3, 0.34, 0.5)]
    M['stopwatch17'] = [P('Cylinder', [0.4, 2.2, 2.2], [0, 0, 0], STEEL, 'Metal', rot=[0, 90, 0]), P('Cylinder', [0.02, 1.86, 1.86], [0, 0, -0.215], WHITE, rot=[0, 90, 0]), P('Block', [1.5, 0.8, 0.01], [0, -0.05, -0.24], WHITE, transp=1, noShadow=True, text={'text': '11:00', 'color': [30, 34, 50], 'bg': None, 'size': 190, 'res': 384}), P('Cylinder', [0.34, 0.3, 0.3], [0, 1.24, 0], STEEL, 'Metal', rot=[0, 0, 90]), P('Cylinder', [0.18, 0.46, 0.46], [0, 1.46, 0], [206, 50, 50], rot=[0, 0, 90]), P('Torus', [0.5, 0.5, 0.5], [0, 1.72, 0], STEEL, 'Metal', tube=0.1)] + [P('Block', [0.05, 0.16, 0.02], [0.8 * sin(k * 0.5236), 0.8 * cos(k * 0.5236), -0.235], [60, 64, 80], rot=[0, 0, -30 * k]) for k in range(12)]
    M['icicles17'] = [P('Cone', [0.5 + 0.62 * abs(sin(k * 2.3 + 0.4)), 0.2, 0.2], [-1.9 + 0.2 * k, -(0.5 + 0.62 * abs(sin(k * 2.3 + 0.4))) / 2, 0.03 * (k % 3)], ICE, 'ClearIce', transp=0.5, noShadow=True, rot=[0, 0, -90]) for k in range(20)] + [snow(P, 0, 0.02, 0, 4.2, 0.2, 0.36)]
    M['binos'] = [q for s in (-1, 1) for q in (P('Cylinder', [0.8, 0.42, 0.42], [s * 0.27, 0, -0.1], [40, 44, 52], rot=[0, 90, 0]), P('Cylinder', [0.24, 0.54, 0.54], [s * 0.27, 0, -0.56], [30, 32, 40], rot=[0, 90, 0]), P('Cylinder', [0.03, 0.42, 0.42], [s * 0.27, 0, -0.69], [120, 170, 220], 'Shiny', rot=[0, 90, 0]), P('Cylinder', [0.2, 0.34, 0.34], [s * 0.27, 0, 0.36], [30, 32, 40], rot=[0, 90, 0]))] + [P('Block', [0.3, 0.16, 0.4], [0, 0.04, -0.1], [60, 64, 74]), P('Cylinder', [0.3, 0.16, 0.16], [0, 0.14, 0.06], STEEL_D, 'Metal', rot=[0, 90, 0])]
    M['door_ren'] = door(P, [200, 48, 46], [166, 34, 36], GOLD, True); M['door_finch'] = door(P, [54, 92, 72], [40, 72, 56], STEEL, False)
    M['mat17'] = [P('Block', [3.2, 0.1, 1.7], [0, 0.05, 0], [150, 108, 66], 'Fabric'), P('Block', [2.9, 0.02, 1.4], [0, 0.11, 0], [150, 108, 66], transp=1, noShadow=True, text={'text': 'COME IN\nHUG', 'color': [60, 40, 30], 'bg': None, 'size': 150, 'res': 512}, rot=[90, 180, 0])]
    M['sled17'] = [P('Block', [0.34, 0.12, 3.4], [x, 0.72, 0], c, 'Wood') for x, c in ((-0.78, [206, 60, 50]), (-0.39, [226, 170, 104]), (0, [206, 60, 50]), (0.39, [226, 170, 104]), (0.78, [206, 60, 50]))] + [P('Block', [2.0, 0.14, 0.24], [0, 0.6, z], [150, 98, 60], 'Wood') for z in (-1.1, 0, 1.1)] + [q for s in (-1, 1) for q in (P('Cylinder', [3.2, 0.14, 0.14], [s * 0.7, 0.08, 0.2], STEEL, 'Metal', rot=[0, 90, 0]), P('Torus', [1.3, 1.3, 1.0], [s * 0.7, 0.66, -1.4], STEEL, 'Metal', rot=[0, 90, 180], tube=0.07, arc=120), P('Cylinder', [0.5, 0.12, 0.12], [s * 0.7, 0.34, -0.9], STEEL, 'Metal', rot=[0, 0, 90]), P('Cylinder', [0.5, 0.12, 0.12], [s * 0.7, 0.34, 1.0], STEEL, 'Metal', rot=[0, 0, 90]))]
    for k in range(3): M[f'snowheap{k}'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], SNOW, 'Snow', ref='drift17', refI=k)]
    M['snowcap'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], SNOW, 'Snow', ref='snowcap17', refI=0)]
