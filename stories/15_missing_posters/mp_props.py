"""Story 15 "Missing Posters" props (tools/gen_models.py adds them). y up, front = -Z.
  poster_<who>       a missing poster, 2 wide, its bottom torn off, purple tape on all four corners: ren goldie_past nana gramps dino star bath mask gamer barber teach mail.   Origin = the middle of the sheet, the wall is at +Z
  poster_ren_whole, poster_barlow_whole     whole ones (3.12 high)      poster_ren_bare / poster_ren_whole_bare   without the tape (in a hand)      poster_strip   the piece with the missing line, torn off
  street_posters_town, street_posters_ren   every poster of the street in one prop, at (0, 0, 0) yaw 0 (where they hang: sets.SPOTS): the others, or Ren's face everywhere
  tape_roll          the roll of purple tape, a loose end hanging down (origin = its middle, axis Z)       tape_strip   one strip
  big_hat            Sheriff Barlow's hat, opening at y 0 looking down, crown up, front -Z      big_hat_void   the same, but the inside is bottomless (turn it over: pitch 180 / 90)
  big_hat_boots      it lies upside down and his boots are just going in (origin on the floor)
  ren_window         Ren's bedroom window with star curtains, origin = the middle of the opening (5 x 5.6), the room is at -Z.   limbs curtL / curtR (scale [0.32, 1, 1] = pulled open)
  ren_window_broken  the same after Goldie came through it       glass_shard_0 .. N   the pieces; win_shards() says where each one sits
  ren_door           his bedroom door, origin = the middle of the threshold, 4.4 x 7.8, the hallway is at -Z.   limb 'door' (rot [0, 80, 0] = open into the room; hide the bolt's own limb by turning it with the door only when open), 'knob', 'bolt' (rot z 90 = unlocked)
  clock_859, clock_900   his alarm clock          notebook, notebook_open   the sheriff's little black notebook      goldie_frame   the picture Mom keeps by the window
  teddy, rubber_duck, toothbrush, comb, night_candle   what people were holding when they were taken"""
import math

A = '/stories/15_missing_posters/assets/'
GOLD, SILVER, PURPLE = [226, 180, 72], [206, 210, 218], [138, 74, 206]
sin, cos = math.sin, math.cos
WHO = ('ren', 'goldie_past', 'nana', 'gramps', 'dino', 'star', 'bath', 'mask', 'gamer', 'barber', 'teach', 'mail')
PW, PH, WH = 2.0, 2.0 * 1288 / 1000, 2.0 * 1.56                                          # a poster: width, height when torn, height when whole
WINW, WINH = 5.0, 5.6                                                             # the bedroom window's opening
NAVY, CURT, WOOD, WOODW = [34, 44, 88], [58, 76, 150], [120, 82, 52], [244, 240, 230]


def sheet(P, img, h, back='poster_back.png', res=900):
    """a sheet of paper you can see from both sides"""
    o = [P('Block', [PW / 0.96, h / 0.92, 0.004], [0, 0, -0.012], [240, 232, 212], transp=1, noShadow=True, text={'text': '', 'image': A + img, 'bg': None, 'res': res})]
    if back:
        o.append(P('Block', [PW / 0.96, h / 0.92, 0.004], [0, 0, 0.004], [232, 222, 200], transp=1, noShadow=True, text={'text': '', 'image': A + back, 'bg': None, 'res': 400, 'face': 'Back'}))
    return o


def tapes(P, h, seed=0, s=1.0, low=True):
    """purple tape over the corners (a torn sheet: only the upper two hold it, the lower ones sit on its sides)"""
    o = []
    for k, (x, y, r) in enumerate(((-1, 1, 45), (1, 1, -45), (-1, -1, -40), (1, -1, 40))):
        if y < 0 and not low:
            continue
        j = ((k * 7 + seed * 3) % 5 - 2) * 3.0
        o.append(P('Sculpt', [s, s, s], [x * (PW / 2 - 0.07), y * (h / 2 - 0.08) + (0.24 if y < 0 and h < 2.9 else 0), -0.034 - 0.002 * k], PURPLE, 'SmoothPlastic', rot=[0, 0, r + j], ref='tape_strip', refI=0, noShadow=True))
    return o


def poly(P, pts, t, z, c, mat='Glass', **kw):
    """a flat plate with outline pts [(x, y)...], t thick, round z"""
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return P('Extrude', [t, 1, 1], [cx, cy, z], c, mat, rot=[0, 90, 0], profile=[[-(x - cx), y - cy] for x, y in pts], bevel=0.0, **kw)


def shatter():
    """the lower pane broken from where she hit it: -> (shards [(outline, centre)], the jagged rest still in the frame)"""
    import random
    r = random.Random(9); n = 11; c = (0.25, -1.05); X, Y0, Y1 = WINW / 2 - 0.16, -WINH / 2 + 0.16, 0.72

    def edge(a):
        dx, dy = cos(a), sin(a); t = min(((X if dx > 0 else -X) - c[0]) / dx if abs(dx) > 1e-6 else 99, ((Y1 if dy > 0 else Y0) - c[1]) / dy if abs(dy) > 1e-6 else 99); return t
    A_ = sorted([2 * math.pi * (k + r.uniform(-0.28, 0.28)) / n for k in range(n)] + [math.atan2(y - c[1], x - c[0]) % (2 * math.pi) for x, y in ((X, Y1), (-X, Y1), (-X, Y0), (X, Y0))])
    ring = [[0.0] * len(A_), [r.uniform(0.3, 0.42) * edge(a) for a in A_], [r.uniform(0.62, 0.9) * edge(a) for a in A_], [edge(a) for a in A_]]
    pt = lambda k, j: (c[0] + cos(A_[k % len(A_)]) * ring[j][k % len(A_)], c[1] + sin(A_[k % len(A_)]) * ring[j][k % len(A_)])
    sh, rest = [], []
    for k in range(len(A_)):
        sh.append([c, pt(k, 1), pt(k + 1, 1)]); sh.append([pt(k, 1), pt(k, 2), pt(k + 1, 2), pt(k + 1, 1)]); rest.append([pt(k, 2), pt(k, 3), pt(k + 1, 3), pt(k + 1, 2)])
    return sh, rest


def win_shards():
    """[(model, (x, y, z)), ...] in the window's own coordinates"""
    return [(f'glass_shard_{k}', (round(sum(p[0] for p in q) / len(q), 3), round(sum(p[1] for p in q) / len(q), 3), 0.12)) for k, q in enumerate(shatter()[0])]


def window(P, broken=False):
    w, h, F = WINW, WINH, [246, 243, 234]
    GL = dict(transp=0.72, noShadow=True)
    o = [P('Block', [w + 1.1, 0.42, 0.62], [0, h / 2 + 0.2, -0.05], F, 'SmoothPlastic'), P('Block', [w + 1.5, 0.24, 1.15], [0, -h / 2 - 0.1, -0.2], F, 'SmoothPlastic'), P('Block', [w + 1.06, 0.4, 0.4], [0, -h / 2 - 0.42, -0.02], F, 'SmoothPlastic')]
    o += [P('Block', [0.46, h - 0.03, 0.56], [s * (w / 2 + 0.2), 0.01, -0.05], F, 'SmoothPlastic') for s in (-1, 1)]
    for z, y0, y1 in ((0.12, -h / 2, 0.8), (0.24, 0.74, h / 2)):                                   # two sashes, the lower one nearer to the room
        o += [P('Block', [w - 0.06, 0.18, 0.13], [0, y, z], F, 'SmoothPlastic') for y in (y0 + 0.08, y1 - 0.07)] + [P('Block', [0.17, y1 - y0 - 0.1, 0.125], [s * (w / 2 - 0.09), (y0 + y1) / 2, z], F, 'SmoothPlastic') for s in (-1, 1)]
    o += [P('Block', [0.09, 1.92, 0.1], [x, 1.77, 0.24], F, 'SmoothPlastic') for x in (-0.82, 0.82)] + [P('Block', [w - 0.3, 1.86, 0.03], [0, 1.77, 0.24], [206, 228, 240], 'Glass', **GL)]
    if broken:
        o += [poly(P, q, 0.05, 0.12, [214, 234, 246], 'SmoothPlastic', transp=0.45, noShadow=True) for q in shatter()[1]]
    else:
        o.append(P('Block', [w - 0.3, 3.3, 0.03], [0, -1.0, 0.12], [196, 222, 240], 'SmoothPlastic', transp=0.9, noShadow=True))      # clear: what is taped to it must be read sharply (the refracting Glass blurs)
    o += [P('Block', [0.5, 0.12, 0.16], [0, 0.88, 0.05], GOLD, 'Metal'), P('Cylinder', [w + 3.0, 0.16, 0.16], [0, h / 2 + 0.86, -0.72], [96, 64, 42], 'Wood')] + [P('Ball', [0.36, 0.36, 0.36], [s * (w / 2 + 1.55), h / 2 + 0.86, -0.72], [96, 64, 42], 'Wood') for s in (-1, 1)]
    o += [P('Block', [0.12, 0.5, 0.62], [s * (w / 2 + 1.1), h / 2 + 0.78, -0.42], [96, 64, 42], 'Wood') for s in (-1, 1)]
    for s in (-1, 1):                                                                             # curtains: midnight blue with stars, soft pleats, a hem
        tag, n, half = ('curtL' if s < 0 else 'curtR'), 9, w / 2 + 0.95
        for k in range(n):
            x = s * (half - (k + 0.5) * half / n); zz = -0.72 - 0.09 * (k % 2)
            o.append(P('Lathe', [half / n * 1.6, h + 1.7, 0.24], [x, -0.12 + 0.02 * (k % 3) + (0.011 if s > 0 else 0), zz], CURT if k % 2 else [50, 66, 134], 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.47, -0.1], [0.4, 0.3], [0.34, 0.44], [0.42, 0.5], [0, 0.5]], tag=tag, pivot=[s * half, 0, 0]))
            o.append(P('Torus', [0.3, 0.3, 0.3], [x, h / 2 + 0.86, -0.72], GOLD, 'Metal', rot=[0, 90, 0], tube=0.1, tag=tag, pivot=[s * half, 0, 0]))
            for q in range(4):                                                                     # a star on every pleat
                y = -h / 2 + 0.3 + q * 1.62 + (0.8 if k % 2 else 0)
                for r in (0, 60, 120):
                    o.append(P('Block', [0.21, 0.055, 0.02], [x, y, zz - 0.128 - 0.002 * (r // 60)], [250, 214, 110], rot=[0, 0, r], tag=tag, pivot=[s * half, 0, 0]))
    return o


def door(P):
    W, H, C, CD = 4.4, 7.8, [240, 236, 224], [220, 214, 198]
    g = dict(tag='door', pivot=[-W / 2 + 0.06, 0, 0])
    o = [P('Block', [W - 0.08, H - 0.06, 0.26], [0, H / 2 + 0.02, 0], C, 'SmoothPlastic', **g)]
    for s in (-1, 1):
        for x, y, w, h in ((-0.98, 1.95, 1.5, 2.7), (0.98, 1.95, 1.5, 2.7), (-0.98, 5.6, 1.5, 3.2), (0.98, 5.6, 1.5, 3.2)):
            o += [P('Block', [w, h, 0.03], [x, y, s * 0.137], CD, 'SmoothPlastic', **g), P('Block', [w - 0.34, h - 0.34, 0.04], [x, y, s * 0.166], C, 'SmoothPlastic', **g)]
        kn = dict(tag='knob', pivot=[1.86, 3.7, s * 0.3])
        o += [P('Cylinder', [0.05, 0.62, 0.62], [1.86, 3.7, s * 0.155], GOLD, 'Metal', rot=[0, 90, 0], **g), P('Cylinder', [0.3, 0.16, 0.16], [1.86, 3.7, s * 0.29], GOLD, 'Metal', rot=[0, 90, 0], **kn), P('Ball', [0.48, 0.48, 0.42], [1.86, 3.7, s * 0.52], GOLD, 'Metal', **kn)]
    o += [P('Cylinder', [0.05, 0.4, 0.4], [1.86, 4.6, 0.16], GOLD, 'Metal', rot=[0, 90, 0], **g), P('Block', [0.09, 0.34, 0.14], [1.86, 4.6, 0.25], GOLD, 'Metal', tag='bolt', pivot=[1.86, 4.6, 0.25]), P('Cylinder', [0.05, 0.34, 0.34], [1.86, 4.6, -0.16], GOLD, 'Metal', rot=[0, 90, 0], **g), P('Block', [0.05, 0.2, 0.03], [1.86, 4.6, -0.2], [30, 24, 20], **g)]      # the bolt he turns, the keyhole outside
    # hallway side: a wooden sunburst with his name, held up with tape
    for r in range(5):
        o.append(P('Block', [1.7, 1.7, 0.08], [0, 5.75, -0.235 - 0.003 * r], [250, 206, 70], 'Wood', rot=[0, 0, 18 * r], **g))
    o += [P('Block', [2.7, 0.96, 0.1], [0, 5.72, -0.3], [66, 120, 196], 'Wood', **g), P('Block', [2.66, 0.94, 0.01], [0, 5.72, -0.36], [66, 120, 196], transp=1, text={'text': "REN'S ROOM", 'color': [255, 250, 236], 'bg': None, 'size': 150}, noShadow=True, **g)]
    o += [P('Sculpt', [1.1, 1.1, 1.1], [s * 1.36, 6.12, -0.37], PURPLE, 'SmoothPlastic', rot=[0, 0, -s * 50], ref='tape_strip', refI=0, noShadow=True, **g) for s in (-1, 1)]
    # room side: hooks, a cap and a school bag strap would hide the bolt: only a calendar of rockets
    o += [P('Block', [1.3, 1.7, 0.03], [-0.6, 5.6, 0.205], [250, 246, 236], **g), P('Block', [1.26, 0.8, 0.02], [-0.6, 6.0, 0.225], [40, 50, 110], **g), P('Ball', [0.22, 0.52, 0.05], [-0.6, 6.02, 0.235], [240, 240, 244], **g), P('Ball', [0.12, 0.12, 0.05], [-0.6, 6.08, 0.26], [70, 150, 220], **g), P('Ball', [0.16, 0.2, 0.05], [-0.6, 5.74, 0.232], [250, 150, 50], 'Neon', **g)]
    return o + [P('Block', [0.15, 0.15, 0.015], [-1.05 + 0.18 * (k % 6), 5.4 - 0.18 * (k // 6), 0.222], [214, 60, 60] if k == 17 else [206, 200, 190], **g) for k in range(18)]


def clock(P, t):
    """a chunky red alarm clock: big glowing digits, a snooze button, two feet"""
    o = [P('Extrude', [1.7, 1, 1], [0, 0.6, 0], [196, 44, 48], 'SmoothPlastic', profile=[[-0.42, -0.42], [-0.34, 0.42], [0.34, 0.42], [0.46, -0.42]], bevel=0.12), P('Block', [1.44, 0.62, 0.05], [0, 0.61, -0.51], [14, 12, 16], rot=[6, 0, 0]),
         P('Block', [1.4, 0.6, 0.02], [0, 0.61, -0.535], [14, 12, 16], rot=[6, 0, 0], text={'text': t, 'color': [255, 74, 40], 'bg': [14, 12, 16], 'screen': 1.0, 'res': 512, 'size': 230, 'font': '700 {fs}px "DSEG7 Classic", "Courier New", monospace'}), P('Block', [0.7, 0.1, 0.34], [0, 1.17, 0], [250, 240, 222])]
    return o + [P('Cylinder', [0.1, 0.24, 0.24], [s * 0.6, 0.05, 0], [30, 26, 30], rot=[0, 0, 90]) for s in (-1, 1)]


def hat(P, void=False):
    o = [P('Sculpt', [1, 1, 1], [0, 0, 0], [112, 70, 40], 'Fabric', ref='big_hat', refI=0), P('Sculpt', [1, 1, 1], [0, 0, 0], [58, 34, 22], 'Leather', ref='big_hat', refI=1), P('Sculpt', [1, 1, 1], [0, 0, 0], [16, 10, 9], 'Fabric', ref='big_hat', refI=2)]
    for k in range(9):                                                             # silver conchos round the band, a little star in front
        a = math.radians(40 + k * 35)
        x, z = 0.915 * sin(a), -1.035 * cos(a)
        o.append(P('Cylinder', [0.05, 0.15, 0.15], [x, 0.15 + 0.02 * z, z], SILVER, 'Metal', rot=[0, 90 - math.degrees(math.atan2(x / 0.84, -z / 1.07)), 0]))
    for r in (0, 60, 120):
        o.append(P('Block', [0.24, 0.075, 0.05], [0, 0.13, -1.05 - 0.002 * (r // 60)], GOLD, 'Metal', rot=[0, 0, r]))
    return o


def add_models(M, P):
    M['big_hat'] = hat(P)
    glow = [P('Block', [1.5 / 0.96, 0.02, 1.7 / 0.92], [0, 0.42, 0], [20, 12, 10], transp=1, noShadow=True, rot=[180, 0, 0], text={'text': '', 'image': A + 'void.png', 'bg': None, 'res': 900, 'face': 'Top', 'glow': 0.3})]
    M['big_hat_void'] = hat(P) + glow
    up = []
    for q in hat(P):                                                              # upside down on the floor, a little tipped
        e = dict(q); e['pos'] = [q['pos'][0], 1.42 - q['pos'][1], -q['pos'][2]]; r = q.get('rot', [0, 0, 0]); e['rot'] = [r[0] + 180, -r[1], -r[2]] if q['shape'] != 'Sculpt' else [180, 0, 0]; up.append(e)
    legs = []
    for s in (-1, 1):
        k = 0.74; x, y, tilt = s * 0.4, 1.95 + 0.16 * s, [168 - 9 * s, 0, s * 5]
        legs += [P('Sculpt', [k, k, k], [x, y, 0], c, m, rot=tilt, ref='barlow_wear', refI=i) for i, c, m in ((6, [124, 70, 36], 'SmoothPlastic'), (7, [38, 24, 18], 'SmoothPlastic'), (8, SILVER, 'Metal'))] + [P('Block', [k * 0.98, 1.0, k * 0.98], [x, y - 0.62, 0.02], [62, 50, 44], 'SmoothPlastic', rot=tilt)]
    M['big_hat_boots'] = [q for k, q in enumerate(up)] + legs
    for k, w in enumerate(WHO):
        M['poster_' + w] = sheet(P, f'poster_{w}.png', PH) + tapes(P, PH, k)
    for w in ('ren', 'barlow'):
        M[f'poster_{w}_whole'] = [P('Block', [PW, WH, 0.014], [0, 0, 0.0], [236, 226, 204]), P('Block', [PW / 0.96, WH / 0.92, 0.004], [0, 0, -0.002], [246, 238, 218], transp=1, noShadow=True, text={'text': '', 'image': A + f'poster_{w}_whole.png', 'bg': [246, 238, 218], 'res': 1000})] + tapes(P, WH, 2)      # an opaque picture: a see-through one vanishes behind window glass
    M['poster_dino_open'] = [q for q in M['poster_dino'] if q.get('ref') != 'tape_strip' or not (q['pos'][0] > 0 and q['pos'][1] > 0)]          # one corner still without tape
    M['poster_ren_whole_bare'] = [q for q in M['poster_ren_whole'] if q.get('ref') != 'tape_strip']; M['poster_ren_bare'] = [q for q in M['poster_ren'] if q.get('ref') != 'tape_strip']
    from sets import REN_SPOTS, SPOTS
    for name, who in (('town', [w for w in WHO if w != 'ren']), ('ren', ['ren'])):
        o = []
        for k, (x, y, z, yaw, roll, s) in enumerate(REN_SPOTS if name == 'ren' else SPOTS):
            a, c = math.radians(yaw), math.radians(roll); w, h = PW * s, PH * s
            at = lambda u, v, d: [round(x + cos(a) * (u * cos(c) - v * sin(c)) - sin(a) * d, 3), round(y + u * sin(c) + v * cos(c), 3), round(z - sin(a) * (u * cos(c) - v * sin(c)) - cos(a) * d, 3)]
            o.append(P('Block', [w / 0.96, h / 0.92, 0.004], at(0, 0, 0.012), [240, 232, 212], transp=1, noShadow=True, rot=[0, yaw, roll], text={'text': '', 'image': A + f'poster_{who[(k * 5) % len(who)]}_s.png', 'bg': None, 'res': 460}))
            for i, (u, v, r) in enumerate(((-1, 1, 45), (1, 1, -45), (-1, -1, -40), (1, -1, 40))):
                o.append(P('Block', [0.72 * s, 0.21 * s, 0.014], at(u * (w / 2 - 0.05), v * (h / 2 - 0.07) + (0.2 * s if v < 0 else 0), 0.05 + 0.004 * i), [118, 54, 190], 'SmoothPlastic', noShadow=True, rot=[0, yaw, roll + r + (k * 3 + i * 5) % 9 - 4]))
        M['street_posters_' + name] = o
    sh = 2.0 * 322 / 1000
    M['poster_strip'] = [P('Block', [PW / 0.96, sh / 0.92, 0.004], [0, 0, -0.01], [240, 232, 212], transp=1, noShadow=True, text={'text': '', 'image': A + 'strip_ren.png', 'bg': None, 'res': 900}), P('Block', [PW - 0.04, sh * 0.8, 0.006], [0, -0.055, 0.006], [232, 222, 200])]
    M['tape_strip'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], PURPLE, 'SmoothPlastic', ref='tape_strip', refI=0, noShadow=True)]
    tube = [[0.33, -0.5], [0.5, -0.5], [0.5, 0.5], [0.33, 0.5]]
    M['tape_roll'] = [P('Lathe', [1.3, 0.46, 1.3], [0, 0, 0], PURPLE, 'SmoothPlastic', rot=[90, 0, 0], profile=[[0.35, -0.5], [0.492, -0.5], [0.5, -0.4], [0.5, 0.4], [0.492, 0.5], [0.35, 0.5]], seg=64), P('Lathe', [0.92, 0.475, 0.92], [0, 0, 0], [206, 176, 130], 'Cardboard', rot=[90, 0, 0], profile=[[0.41, -0.5], [0.5, -0.5], [0.5, 0.5], [0.41, 0.5]], seg=48)] \
        + [P('Torus', [d, d, 0.5], [0, 0, s * 0.231], [112, 50, 180], tube=0.012) for d in (1.02, 1.14, 1.24) for s in (-1, 1)] \
        + [P('Ribbon', [1, 1, 1], [0, 0, 0], PURPLE, 'SmoothPlastic', path=[[0.0, 0.655, 0], [0.42, 0.54, 0], [0.66, 0.2, 0], [0.7, -0.3, 0.02], [0.62, -0.9, 0.06], [0.74, -1.3, 0.02]], ups=[[0, 1, 0], [0.6, 0.8, 0], [1, 0.2, 0], [1, 0, 0], [1, -0.1, 0.1], [1, 0.3, 0]], w=0.44, double=True)]
    M['ren_window'], M['ren_window_broken'] = window(P), window(P, True)
    for (n, c), q in zip(win_shards(), shatter()[0]):
        M[n] = [poly(P, [(x - c[0], y - c[1]) for x, y in q], 0.05, 0, [214, 234, 246], 'SmoothPlastic', transp=0.4)]
    M['ren_door'] = door(P)
    M['clock_859'], M['clock_900'] = clock(P, '8:59'), clock(P, '9:00')
    BK, LEA = [26, 23, 28], 'Fabric'
    M['notebook'] = [P('Block', [1.0, 1.4, 0.05], [0, 0, z], BK, LEA) for z in (-0.13, 0.13)] + [P('Block', [0.92, 1.32, 0.215], [0.015, 0, 0], [240, 234, 214]), P('Block', [0.06, 1.38, 0.29], [-0.49, 0, 0], BK, LEA), P('Block', [0.08, 1.42, 0.33], [0.32, 0, 0], [190, 40, 46], 'Fabric')] + [P('Block', [0.15, 0.045, 0.02], [-0.06, 0.12, -0.16 - 0.002 * k], GOLD, 'Metal', rot=[0, 0, r]) for k, r in enumerate((0, 60, 120))]
    M['notebook_open'] = [P('Block', [1.06, 1.5, 0.06], [s * 0.53, 0, 0.05], BK, LEA, rot=[0, s * 7, 0]) for s in (-1, 1)] + [P('Block', [1.0, 1.42, 0.09], [s * 0.51, 0, -0.02], [240, 234, 214], rot=[0, s * 7, 0]) for s in (-1, 1)] \
        + [P('Block', [1.0 / 0.96, 1.34 / 0.92, 0.01], [-0.505, 0, -0.075], [240, 232, 208], transp=1, noShadow=True, rot=[0, -7, 0], text={'text': '', 'image': A + 'notebook.jpg', 'bg': [240, 232, 208], 'res': 800})] + [P('Ribbon', [1, 1, 1], [0, 0, 0], [190, 40, 46], 'Fabric', path=[[0.04, 0.72, -0.05], [0.08, 0.1, -0.1], [0.05, -0.6, -0.09], [0.12, -0.98, 0.0]], ups=[[0, 0, -1]], w=0.09, double=True)]
    M['goldie_frame'] = [P('Block', [1.5, 2.0, 0.12], [0, 1.02, 0], [214, 170, 80], 'Metal', rot=[-9, 0, 0]), P('Block', [1.2 / 0.96, 1.62 / 0.92, 0.02], [0, 1.02, -0.075], [250, 246, 236], transp=1, noShadow=True, rot=[-9, 0, 0], text={'text': '', 'image': A + 'photo_goldie.jpg', 'bg': [250, 246, 236], 'res': 700}), P('Block', [0.5, 1.2, 0.06], [0, 0.62, 0.32], [120, 82, 52], 'Wood', rot=[22, 0, 0])]
    M['teddy'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], [176, 120, 72], 'Fabric', ref='teddy', refI=0), P('Sculpt', [1, 1, 1], [0, 0, 0], [236, 206, 164], 'Fabric', ref='teddy', refI=1), P('Ball', [0.09, 0.07, 0.05], [0, 1.02, -0.42], [40, 26, 20])] \
        + [P('Ball', [0.075, 0.09, 0.05], [s * 0.13, 1.14, -0.32], [24, 18, 16]) for s in (-1, 1)] + [P('Ball', [0.2, 0.15, 0.08], [s * 0.11, 0.76, -0.3], [206, 52, 60], 'Fabric', rot=[0, 0, s * 18]) for s in (-1, 1)] + [P('Ball', [0.1, 0.1, 0.09], [0, 0.76, -0.33], [170, 36, 46], 'Fabric')]
    M['rubber_duck'] = [P('Sculpt', [1, 1, 1], [0, 0, 0], [255, 208, 40], 'SmoothPlastic', ref='duck', refI=0), P('Sculpt', [1, 1, 1], [0, 0, 0], [246, 130, 34], 'SmoothPlastic', ref='duck', refI=1)] + [P('Ball', [0.05, 0.08, 0.05], [s * 0.12, 0.66, -0.28], [20, 18, 18]) for s in (-1, 1)]
    M['toothbrush'] = [P('Block', [0.09, 1.1, 0.07], [0, 0, 0], [70, 180, 220]), P('Block', [0.12, 0.34, 0.05], [0, 0.6, -0.012], [70, 180, 220]), P('Block', [0.1, 0.28, 0.12], [0, 0.61, -0.095], [250, 252, 255]),
                       P('Ball', [0.12, 0.2, 0.09], [0, 0.63, -0.17], [150, 226, 236])]
    M['comb'] = [P('Block', [0.95, 0.12, 0.05], [0, 0.12, 0], [40, 34, 40])] + [P('Block', [0.026, 0.24, 0.04], [-0.44 + 0.055 * k, -0.03, 0], [40, 34, 40]) for k in range(17)]
    M['night_candle'] = [P('Cylinder', [0.07, 0.8, 0.8], [0, 0.04, 0], GOLD, 'Metal', rot=[0, 0, 90]), P('Torus', [0.8, 0.8, 0.8], [0, 0.07, 0], GOLD, 'Metal', rot=[90, 0, 0], tube=0.035), P('Torus', [0.3, 0.3, 0.4], [0.5, 0.12, 0], GOLD, 'Metal', tube=0.09),
                         P('Cylinder', [0.62, 0.22, 0.22], [0, 0.38, 0], [250, 242, 222], 'Wax', rot=[0, 0, 90]), P('Cylinder', [0.1, 0.02, 0.02], [0, 0.73, 0], [40, 30, 30], rot=[0, 0, 90]), P('Ball', [0.11, 0.24, 0.11], [0, 0.86, 0], [255, 206, 110], 'Neon')]
