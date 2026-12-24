"""Story 11 "Call From Tomorrow" props (added to shared/models.json by tools/gen_models.py). y up, front = -Z, origin on the ground
unless noted. Pictures on screens come from stories/11_call_tomorrow/assets (make_assets.py).
  phone_<screen>   a smartphone, origin = its centre (hold it): lock, call, talk, ended, sent, text, mom, call_night, off. colors.main = the case
  tablet_<screen>  Milo's tablet on its stand: beep, walk, key, smile, off
  phone_cake       the birthday cake shaped like a phone, 12 candles      party_hat (origin = its rim centre)
  num_balloons, balloons, presents, banner (17 wide, origin = the middle of the string)
  lock_door        the front door from inside: limbs lock1..lock4, chain, handle; yaw/hinge like front_door (runs +X, outside -Z)
  house_door       the same door as one piece: limb 'door' swings it         house_key (origin = the bow), doorbell_cam
  pancakes, pancake_plate, syrup, juice      tuna (sandwich + open can)      popcorn, soda_can, controller
  kid_bike         limbs wheelF, wheelB, crank (rot [deg, 0, 0])     snapped_bike   city_bus   umbrella_open (origin = the grip)
"""
import math
import os
import random
import sys

from shapely.geometry import LineString, MultiLineString

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_gold_rain'))
from models import _euler, _n, _x, axis_rot   # noqa: E402

A = '/stories/11_call_tomorrow/assets/'
CH, DK, TY, BRASS, BRASS_D = [206, 210, 216], [30, 30, 34], [24, 24, 26], [214, 172, 76], [150, 112, 40]
BR = 'Gold'


def rrect(w, h, r, n=6):
    """rounded rectangle outline [[z, y], ...]"""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append([round(cx + math.cos(a) * r, 4), round(cy + math.sin(a) * r, 4)])
    return pts


def add_models(M, P):
    def seg(a, b, r, color, mat='SmoothPlastic', **kw):
        d = [b[i] - a[i] for i in range(3)]
        L = math.sqrt(sum(q * q for q in d))
        return P('Cylinder', [round(L, 4), r * 2, r * 2], [(a[i] + b[i]) / 2 for i in range(3)], color, mat, rot=axis_rot(d), **kw)

    def tube(pts, r, color, mat='SmoothPlastic', **kw):
        out = []
        for k in range(len(pts) - 1):
            out.append(seg(pts[k], pts[k + 1], r, color, mat, **kw))
            if k:
                out.append(P('Ball', [r * 2] * 3, pts[k], color, mat, **kw))
        return out

    def slab(w, h, t, r, pos, color, mat='SmoothPlastic', bevel=0.03, lay=False, **kw):
        """a rounded-corner slab, w wide (X), h tall (Y), t thick (Z) with soft edges; lay=True: lying flat (h along Z, t up)"""
        b = min(bevel, t / 2.2)
        return P('Extrude', [t, 1, 1], pos, color, mat, rot=[-90, 90, 0] if lay else [0, 90, 0], profile=rrect(w - 2 * b, h - 2 * b, max(0.01, r - b)), bevel=b, **kw)

    def lathe(d, h, pos, color, mat, prof, **kw):
        return P('Lathe', [d, h, d], pos, color, mat, profile=prof, **kw)

    DISC = [[0, -0.5], [0.46, -0.5], [0.5, -0.3], [0.5, 0.3], [0.46, 0.5], [0, 0.5]]

    # ------------------------------------------------------------------ phones
    def phone(screen):
        w, h = 0.78, 1.6
        d = [slab(w, h, 0.13, 0.13, [0, 0, 0.012], 'main', 'Shiny', 0.04), slab(w - 0.035, h - 0.035, 0.05, 0.12, [0, 0, -0.05], [10, 10, 12], 'Shiny', 0.018)]
        d.append(P('Block', [w - 0.12, h - 0.11, 0.012], [0, 0, -0.084], [8, 8, 10],
                   **({'text': {'text': '', 'bg': [8, 8, 10], 'image': A + f'ph_{screen}.png', 'screen': 0.8}} if screen != 'off' else {})))
        d += [P('Block', [0.03, 0.2, 0.05], [w / 2 + 0.003, 0.3, 0.01], CH, 'Metal'), P('Block', [0.03, 0.12, 0.05], [-w / 2 - 0.003, 0.42, 0.01], CH, 'Metal'), P('Block', [0.03, 0.12, 0.05], [-w / 2 - 0.003, 0.24, 0.01], CH, 'Metal')]
        d.append(slab(0.34, 0.36, 0.05, 0.08, [0.16, 0.56, 0.085], [40, 40, 46], 'Shiny', 0.018))                  # camera island on the back
        for x, y in ((0.09, 0.64), (0.23, 0.64), (0.09, 0.49)):
            d += [P('Cylinder', [0.04, 0.12, 0.12], [x, y, 0.115], CH, 'Metal', rot=[0, 90, 0]), P('Cylinder', [0.05, 0.085, 0.085], [x, y, 0.118], [14, 18, 34], 'Shiny', rot=[0, 90, 0])]
        d.append(P('Cylinder', [0.04, 0.05, 0.05], [0.23, 0.49, 0.112], [255, 246, 220], 'Neon', rot=[0, 90, 0]))
        return d

    for s in ('lock', 'call', 'talk', 'ended', 'sent', 'text', 'mom', 'call_night', 'off'):
        M['phone_' + s] = phone(s)

    def tablet(screen):
        """leaning back 14 degrees on a folding stand; origin on the table"""
        w, h, a = 3.0, 2.08, 14
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        at = lambda y, z: [0, 0.16 + y * ca - z * sa, 0.1 + y * sa + z * ca]
        rt = lambda p: dict(p, rot=[a, 90, 0]) if p['shape'] == 'Extrude' else dict(p, rot=[a, 0, 0])
        d = [rt(slab(w + 0.12, h + 0.12, 0.2, 0.2, at(h / 2, 0.03), [240, 120, 40], 'SmoothPlastic', 0.08)), rt(slab(w, h, 0.06, 0.12, at(h / 2, -0.085), [12, 12, 14], 'Shiny', 0.02)),
             rt(P('Block', [w - 0.12, h - 0.12, 0.014], at(h / 2, -0.115), [8, 8, 10], **({'text': {'text': '', 'bg': [8, 8, 10], 'image': A + f'tab_{screen}.png', 'screen': 0.8}} if screen != 'off' else {})))]
        d += [P('Block', [2.0, 0.08, 1.5], [0, 0.04, 0.7], [220, 100, 30]), P('Block', [2.0, 1.5, 0.08], [0, 0.72, 1.02], [220, 100, 30], rot=[-26, 0, 0]), P('Block', [2.2, 0.16, 0.12], [0, 0.1, -0.02], [220, 100, 30])]
        return d

    for s in ('beep', 'walk', 'key', 'smile', 'off'):
        M['tablet_' + s] = tablet(s)

    # ------------------------------------------------------------------ the birthday
    def candle(x, z, y, k, h=0.5):
        c = [[250, 90, 130], [90, 170, 250], [255, 206, 60], [120, 210, 120]][k % 4]
        d = [P('Cylinder', [h, 0.09, 0.09], [x, y + h / 2, z], [255, 252, 244], 'Shiny', rot=[0, 0, 90])]
        d += [P('Torus', [0.105, 0.105, 0.12], [x, y + 0.08 + j * 0.1, z], c, 'Shiny', rot=[78, 0, 0], tube=0.13, seg=14) for j in range(int(h / 0.1) - 1)]   # the spiral stripe
        d += [seg([x, y + h, z], [x, y + h + 0.07, z], 0.012, [40, 34, 30]), P('Flame', [0.13, 0.27, 0.13], [x, y + h + 0.18, z], [255, 176, 50], 'Neon', noShadow=True),
              P('Flame', [0.065, 0.14, 0.065], [x, y + h + 0.14, z - 0.045], [255, 246, 200], 'Neon', noShadow=True)]
        return d

    DOLLOP = [[0, -0.5], [0.5, -0.5], [0.47, -0.25], [0.36, -0.12], [0.4, 0.0], [0.26, 0.12], [0.28, 0.2], [0.12, 0.34], [0, 0.5]]

    def cake():
        W, L, H = 2.7, 4.9, 0.95
        d = [slab(W + 0.9, L + 0.9, 0.1, 0.4, [0, 0.05, 0], [226, 196, 110], BR, 0.03, lay=True),                    # gold cake board
             slab(W, L, H, 0.42, [0, 0.1 + H / 2, 0], [62, 126, 224], 'Shiny', 0.14, lay=True)]                      # blue fondant sides = the phone's case
        top = 0.1 + H
        d.append(slab(W - 0.34, L - 0.34, 0.07, 0.3, [0, top + 0.02, 0], [250, 250, 252], 'Shiny', 0.03, lay=True))   # white icing
        d.append(slab(W - 0.62, L - 0.62, 0.07, 0.24, [0, top + 0.065, 0], [34, 26, 62], 'Shiny', 0.03, lay=True))    # the "screen"
        sy = top + 0.1
        apps = [[90, 200, 110], [250, 90, 100], [255, 200, 60], [70, 170, 250], [190, 110, 240], [255, 140, 60], [240, 240, 246], [80, 210, 210]]
        glyph = {0: 'Ball', 1: 'Ball', 2: 'Torus', 3: 'Block', 4: 'Ball', 5: 'Block', 6: 'Torus', 7: 'Block'}
        for k, c in enumerate(apps):                                                                                # fondant app icons
            x, z = -0.69 + (k % 4) * 0.46, 0.15 + (k // 4) * 0.52
            d.append(slab(0.36, 0.36, 0.08, 0.1, [x, sy + 0.03, z], c, 'Shiny', 0.03, lay=True))
            g = [255, 255, 255] if k != 6 else [230, 60, 80]
            d.append({'Ball': P('Ball', [0.17, 0.05, 0.17], [x, sy + 0.075, z], g, 'Shiny'), 'Torus': P('Torus', [0.18, 0.18, 0.18], [x, sy + 0.08, z], g, 'Shiny', rot=[90, 0, 0], tube=0.16, seg=18),
                      'Block': P('Block', [0.17, 0.05, 0.06], [x, sy + 0.08, z], g, 'Shiny', rot=[0, 45, 0])}[glyph[k]])
        for x, c in ((-0.5, [52, 199, 89]), (0.5, [236, 60, 66])):                                                    # answer / decline buttons
            d.append(P('Cylinder', [0.09, 0.5, 0.5], [x, sy + 0.03, 1.55], c, 'Shiny', rot=[0, 0, 90]))
            d += [P('Ball', [0.13, 0.07, 0.13], [x + s * 0.11, sy + 0.09, 1.55], [255, 255, 255], 'Shiny') for s in (-1, 1)] + [P('Torus', [0.24, 0.24, 0.24], [x, sy + 0.09, 1.6], [255, 255, 255], 'Shiny', rot=[90, 0, 0], tube=0.14, arc=180, seg=14)]
        ice = lambda pts: tube([[-x, sy + 0.035, z] for x, z in pts], 0.055, [255, 120, 170], 'Shiny')                 # "12" piped in pink icing (read from the -Z... top) side
        d += ice([(0.62, -1.15), (0.44, -1.36), (0.44, -0.5)][::-1]) + ice([(0.62, -0.5), (0.26, -0.5)])
        d += ice([(0.02, -1.12), (-0.1, -1.32), (-0.34, -1.36), (-0.52, -1.18), (-0.46, -0.94), (0.02, -0.5), (-0.56, -0.5)])
        n_w, n_l = 8, 15                                                                                             # piped cream round the top edge and the foot
        ring = [(-W / 2 + 0.14 + 0.2 + k * (W - 0.68) / (n_w - 1), s * (L / 2 - 0.14)) for k in range(n_w) for s in (-1, 1)] + \
               [(s * (W / 2 - 0.14), -L / 2 + 0.34 + k * (L - 0.68) / (n_l - 1)) for k in range(n_l) for s in (-1, 1)]
        for k, (x, z) in enumerate(ring):
            d.append(lathe(0.26, 0.22, [x, top + 0.12, z], [255, 250, 244], 'Shiny', DOLLOP, seg=12))
            d.append(lathe(0.3, 0.22, [x * 1.13, 0.2, z * 1.075], [255, 160, 196], 'Shiny', DOLLOP, seg=12))
        spots = [(s * (W / 2 - 0.14), z) for s in (-1, 1) for z in (-1.95, -1.17, -0.39, 0.39, 1.17, 1.95)]               # twelve candles
        for k, (x, z) in enumerate(spots):
            d += candle(x, z, top + 0.14, k)
        return d

    M['phone_cake'] = cake()

    def hat():
        h, r, n = 1.35, 0.52, 8
        cols = [[250, 80, 120], [255, 214, 70], [70, 170, 250], [120, 214, 110]]
        d = [P('Lathe', [2 * r, h, 2 * r], [0, h / 2, 0], cols[k % 4], 'Shiny', profile=[[0.5, -0.5], [0.02, 0.5]], phi=[k * 360 / n, 360 / n], seg=5, double=True) for k in range(n)]
        d.append(P('Torus', [2 * r, 2 * r, 2 * r * 0.8], [0, 0.03, 0], [255, 214, 70], 'Shiny', rot=[90, 0, 0], tube=0.05))
        rnd = random.Random(5)
        for k in range(46):                                                                                         # tinsel pompom
            a, b = rnd.random() * 6.28, rnd.uniform(-0.6, 1.5)
            v = [math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]
            d.append(P('Cone', [0.3, 0.06, 0.06], [v[0] * 0.13, h + 0.05 + v[1] * 0.13, v[2] * 0.13], cols[k % 4], 'Shiny', rot=axis_rot(v), sides=5, top=0.2))
        for k in range(16):                                                                                         # dots, one per stripe
            a, y = (k + 0.5) * math.pi / 4, (0.2, 0.62, 0.42, 0.84)[k % 4] if k < 8 else (0.62, 0.2, 0.84, 0.42)[k % 4]
            rr = r * (1 - y / h) + 0.012
            d.append(P('Ball', [0.1, 0.1, 0.03], [math.sin(a) * rr, y, -math.cos(a) * rr], [255, 255, 255], 'Shiny', rot=[0, -math.degrees(a), 0]))
        return d

    M['party_hat'] = hat()

    def balloon(x, y, z, col, r=0.75, tail=None, seed=0):
        """a latex balloon: an egg narrow end down, a knot, a highlight and a wavy ribbon"""
        prof = [[0.0, -0.5]] + [[0.5 * math.sin(math.pi * u ** 1.18) ** 0.72, u - 0.5] for u in [k / 18 for k in range(1, 18)]] + [[0.0, 0.5]]
        prof = [[a_, b_] for a_, b_ in prof]
        d = [P('Lathe', [r * 2, r * 2.4, r * 2], [x, y, z], col, 'Shiny', profile=prof, seg=28), P('Cone', [0.16, 0.2, 0.2], [x, y - r * 1.2 - 0.05, z], col, 'Shiny', rot=[0, 0, 90], sides=12, top=0.2),
             P('Ball', [r * 0.34, r * 0.56, r * 0.1], [x - r * 0.46, y + r * 0.5, z - r * 0.74], [255, 255, 255], 'Shiny', rot=[24, 28, 20], transp=0.35, noShadow=True)]
        if tail:
            y0 = y - r * 1.2 - 0.12
            pts = [[x + (tail[0] - x) * u + math.sin(u * 9 + seed) * 0.09 * (1 - u), y0 + (tail[1] - y0) * u, z + (tail[2] - z) * u] for u in [k / 9 for k in range(10)]]
            d += tube(pts, 0.018, [250, 250, 250])
        return d

    def balloons():
        d = []
        for k, (x, y, z, c, r) in enumerate(((-0.9, 6.0, 0.1, [250, 80, 110], 0.8), (0.8, 6.3, 0.2, [70, 160, 250], 0.82), (0.0, 7.5, 0.0, [255, 210, 60], 0.84), (-0.1, 5.2, -0.8, [120, 214, 110], 0.74), (0.2, 6.5, 1.1, [190, 110, 240], 0.78))):
            d += balloon(x, y, z, c, r, (0, 0.5, 0), k)
        return d + [slab(0.7, 0.7, 0.5, 0.12, [0, 0.25, 0], [255, 214, 70], 'Shiny', 0.06, lay=True)]

    M['balloons'] = balloons()

    def glyph_poly(strokes, r):
        g = MultiLineString([LineString(s) for s in strokes]).buffer(r, quad_segs=5).simplify(0.01)
        return [[round(-x, 3), round(y, 3)] for x, y in list(g.exterior.coords)[:-1]]                                # mirrored: the slab is turned 90 degrees about Y

    def num_balloons():
        one, two = [[(-0.42, 0.62), (0, 1.0), (0, -1.0)]], [[(-0.55, 0.5), (-0.42, 0.88), (0, 1.02), (0.44, 0.86), (0.54, 0.42), (0.3, 0.0), (-0.5, -0.92), (0.6, -0.92)]]
        d = []
        for x, st in ((1.0, one), (-0.95, two)):                                                                     # seen from the front (-Z), screen left = +x
            pr = glyph_poly(st, 0.2)
            d.append(P('Extrude', [0.62, 1, 1], [x, 5.6, 0], [255, 120, 170] if x > 0 else [90, 170, 250], 'Shiny', rot=[0, 90, 0], profile=pr, bevel=0.2))
            d += tube([[x, 4.4, 0], [x * 0.9, 3.0, 0.05], [x * 0.6, 1.6, 0], [0, 0.5, 0]], 0.02, [250, 250, 250])
        return d + [slab(0.8, 0.8, 0.5, 0.12, [0, 0.25, 0], [255, 214, 70], 'Shiny', 0.06, lay=True)]

    M['num_balloons'] = num_balloons()

    def gift(x, z, w, h, l, col, rib, yaw=0, y=0.0):
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        at = lambda dx, yy, dz: [x + dx * c + dz * s, y + yy, z - dx * s + dz * c]
        d = [P('Block', [w, h, l], at(0, h / 2, 0), col, 'Shiny', rot=[0, yaw, 0]), P('Block', [w + 0.08, 0.26, l + 0.08], at(0, h - 0.11, 0), [min(255, q + 22) for q in col], 'Shiny', rot=[0, yaw, 0]),
             P('Block', [w + 0.12, h + 0.03, 0.22], at(0, h / 2, 0), rib, 'Shiny', rot=[0, yaw, 0]), P('Block', [0.22, h + 0.05, l + 0.12], at(0, h / 2, 0), rib, 'Shiny', rot=[0, yaw, 0])]
        for k in range(6):                                                                                          # a ribbon bow
            a = yaw + k * 60
            p = at(0, 0, 0)
            d.append(P('Torus', [0.5, 0.3, 0.7], [p[0] + math.cos(math.radians(a)) * 0.24, y + h + 0.2, p[2] - math.sin(math.radians(a)) * 0.24], rib, 'Shiny', rot=[0, a, 24], tube=0.13, seg=20))
        return d + [P('Ball', [0.24, 0.2, 0.24], at(0, h + 0.17, 0), rib, 'Shiny')]

    M['presents'] = gift(-0.9, 0.2, 1.7, 1.3, 1.5, [90, 60, 190], [255, 214, 70], 12) + gift(1.0, 0.3, 1.5, 0.9, 1.9, [240, 80, 110], [255, 255, 255], -16) + gift(-0.8, 0.3, 1.1, 0.8, 1.1, [60, 180, 130], [255, 250, 240], 34, 1.36) + gift(0.4, -1.3, 0.9, 0.7, 0.9, [255, 190, 60], [60, 120, 230], 24)

    def banner():
        txt, n, W = 'HAPPY 12 REN!', 13, 17.0
        cols = [[250, 80, 110], [255, 200, 50], [70, 160, 250], [110, 205, 110], [180, 110, 240]]
        sag = lambda x: -1.1 * (1 - (2 * x / W) ** 2)
        xs = [-W / 2 + k * W / 26 for k in range(27)]
        d = tube([[x, sag(x), 0] for x in xs], 0.03, [250, 248, 240])
        for k, ch in enumerate(txt):
            x = W / 2 - 0.9 - k * (W - 1.8) / (n - 1)                                                                # read from the front (-Z): first letter at +x
            y, sl = sag(x), math.degrees(math.atan(1.1 * 8 * x / W / W))
            c = cols[k % 5]
            if ch == ' ':
                star = [[math.cos(math.radians(90 + j * 36)) * (0.46 if j % 2 == 0 else 0.2), math.sin(math.radians(90 + j * 36)) * (0.46 if j % 2 == 0 else 0.2)] for j in range(10)]
                d.append(P('Extrude', [0.12, 1, 1], [x, y - 0.62, -0.02], [255, 224, 100], 'Shiny', rot=[0, 90, 0], profile=star, bevel=0.03))
                continue
            pr = [[-0.52, 0.0], [0.52, 0.0], [0.52, -1.5], [0.0, -1.18], [-0.52, -1.5]]
            d.append(P('Extrude', [0.07, 1, 1], [x, y, -0.03], c, 'Fabric', rot=[0, 90, 0], profile=pr, bevel=0.015))
            d.append(P('Block', [0.86, 0.9, 0.012], [x, y - 0.62, -0.075], c, 'SmoothPlastic', text={'text': ch, 'color': [255, 255, 255], 'bg': c, 'size': 520}))
            d.append(P('Block', [1.06, 0.12, 0.12], [x, y - 0.02, -0.03], [255, 255, 255], 'Fabric'))
        return d

    M['banner'] = banner()

    # ------------------------------------------------------------------ the front door and its locks (green, a little window on top)
    GRN, GRN_D, STEEL = [36, 92, 82], [26, 70, 62], [186, 190, 198]

    def door(one_piece):
        g = dict(tag='door', pivot=[0, 0, 0]) if one_piece else {}
        T = (lambda name, pv: g) if one_piece else (lambda name, pv: dict(tag=name, pivot=pv))
        d = [P('Block', [3.8, 7.4, 0.3], [1.9, 3.7, 0], GRN, 'SmoothPlastic', **g)]
        for s in (-1, 1):
            for x, y, w, h in ((1.02, 1.7, 1.24, 2.4), (2.78, 1.7, 1.24, 2.4), (1.02, 4.35, 1.24, 1.9), (2.62, 4.35, 0.92, 1.9)):   # raised panels
                d += [P('Block', [w, h, 0.05], [x, y, s * 0.165], GRN_D, 'SmoothPlastic', **g), P('Extrude', [0.08, 1, 1], [x, y, s * 0.19], GRN, 'SmoothPlastic', rot=[0, 90, 0], profile=rrect(w - 0.34, h - 0.34, 0.03, 2), bevel=0.035, **g)]
            d.append(P('Block', [3.0, 1.2, 0.05], [1.9, 6.3, s * 0.165], GRN_D, 'SmoothPlastic', **g))
            for k in range(3):                                                                                       # three little panes, warm light behind
                d.append(P('Block', [0.82, 0.94, 0.05], [0.98 + k * 0.92, 6.3, s * 0.195], [255, 214, 150] if s < 0 else [44, 58, 96], 'Neon' if s < 0 else 'Glass', **g))
        for y in (1.0, 3.7, 6.4):
            d.append(P('Block', [0.24, 0.6, 0.36], [0.1, y, 0], STEEL, 'Metal', **g))
        for s in (-1, 1):                                                                                           # handle plate + curved lever on both sides
            d += [P('Extrude', [0.06, 1, 1], [3.42, 3.35, s * 0.18], BRASS, BR, rot=[0, 90, 0], profile=rrect(0.32, 1.1, 0.14), bevel=0.02, **g)]
            pv = [3.42, 3.5, s * 0.3]
            kw = T('handle', pv)
            d += [P('Cylinder', [0.24, 0.17, 0.17], [3.42, 3.5, s * 0.3], BRASS, BR, rot=[0, 90, 0], **kw), seg([3.42, 3.5, s * 0.42], [2.82, 3.48, s * 0.44], 0.065, BRASS, BR, **kw),
                  P('Ball', [0.16, 0.16, 0.16], [2.8, 3.48, s * 0.44], BRASS, BR, **kw), P('Ball', [0.16, 0.16, 0.16], [3.42, 3.5, s * 0.42], BRASS, BR, **kw)]
        # outside: the keyhole and a lion-ring knocker
        d += [P('Cylinder', [0.08, 0.3, 0.3], [3.42, 3.03, -0.22], BRASS, BR, rot=[0, 90, 0], **g), P('Cylinder', [0.09, 0.09, 0.09], [3.42, 3.06, -0.225], [16, 12, 10], rot=[0, 90, 0], **g), P('Block', [0.045, 0.14, 0.09], [3.42, 2.99, -0.225], [16, 12, 10], **g)]
        d += [P('Ball', [0.36, 0.36, 0.2], [1.9, 5.45, -0.2], BRASS, BR, **g), P('Torus', [0.5, 0.5, 0.5], [1.9, 5.24, -0.3], BRASS, BR, tube=0.09, **g)]
        # inside: four locks, one above another, each with its own turning part
        for k, y in enumerate((4.1, 4.85, 5.6)):                                                                     # rim deadbolts with butterfly thumb-turns
            pv = [3.3, y, 0.42]
            kw = T(f'lock{k + 1}', pv)
            d += [slab(0.92, 0.6, 0.2, 0.1, [3.3, y, 0.25], [BRASS, STEEL, [176, 120, 72]][k], BR if k != 1 else 'Metal', 0.05, **g), P('Cylinder', [0.08, 0.4, 0.4], [3.3, y, 0.36], [BRASS_D, [130, 134, 142], [120, 76, 40]][k], 'Metal', rot=[0, 90, 0], **g),
                  P('Cylinder', [0.14, 0.18, 0.18], [3.3, y, 0.42], [BRASS, STEEL, [176, 120, 72]][k], BR if k != 1 else 'Metal', rot=[0, 90, 0], **kw), slab(0.5, 0.13, 0.12, 0.06, [3.3, y, 0.53], [BRASS, STEEL, [176, 120, 72]][k], BR if k != 1 else 'Metal', 0.03, **kw)]
            d += [P('Ball', [0.07, 0.07, 0.04], [3.3 + sx * 0.38, y + sy * 0.2, 0.36], [90, 90, 96], 'Metal', **g) for sx in (-1, 1) for sy in (-1, 1)]
            d.append(P('Block', [0.3, 0.24, 0.16], [3.92, y, 0.25], [150, 154, 162], 'Metal', **g))                      # the bolt, shot into the frame
        pv = [3.3, 6.35, 0.3]                                                                                       # a slide bolt you twist and push
        kw = T('lock4', pv)
        d += [slab(1.1, 0.36, 0.08, 0.05, [3.2, 6.35, 0.2], STEEL, 'Metal', 0.02, **g), seg([2.75, 6.35, 0.3], [3.95, 6.35, 0.3], 0.075, STEEL, 'Metal', **kw), seg([3.1, 6.35, 0.3], [3.1, 6.35, 0.62], 0.05, STEEL, 'Metal', **kw), P('Ball', [0.18, 0.18, 0.18], [3.1, 6.35, 0.64], [40, 40, 44], 'Shiny', **kw)]
        d += [P('Block', [0.12, 0.3, 0.24], [x, 6.35, 0.3], STEEL, 'Metal', **g) for x in (2.85, 3.5)]
        d.append(slab(0.8, 0.2, 0.08, 0.05, [3.15, 2.45, 0.2], BRASS, BR, 0.02, **g))                                     # the chain: a plate, hanging links
        for k in range(7):
            u = k / 6
            d.append(P('Torus', [0.2, 0.14, 0.2], [3.0 + u * 0.95, 2.45 - math.sin(u * math.pi) * 0.42, 0.28], BRASS, BR, rot=[90 * (k % 2), 0, math.degrees(math.atan(-math.cos(u * math.pi) * 1.3))], tube=0.13, seg=16, **g))
        return d

    M['lock_door'] = door(False)
    M['house_door'] = door(True)

    def key():
        """a brass house key on a ring with a little blue house tag; blade points -Z ... in the hand, bow at the origin"""
        ou = MultiLineString([LineString([(0, -0.04), (0, -0.95)]), LineString([(0, -0.62), (0.13, -0.62)]), LineString([(0, -0.76), (0.09, -0.76)]), LineString([(0, -0.9), (0.14, -0.9)])]).buffer(0.055, cap_style=2, join_style=2)
        d = [P('Extrude', [0.07, 1, 1], [0, 0, 0], BRASS, BR, rot=[0, 90, 0], profile=[[round(x, 3), round(y, 3)] for x, y in list(ou.exterior.coords)[:-1]], bevel=0.012),
             P('Torus', [0.46, 0.46, 0.4], [0, 0.18, 0], BRASS, BR, tube=0.15, seg=30)]
        d += [P('Torus', [0.5, 0.5, 0.5], [0, 0.52, 0], STEEL, 'Metal', rot=[0, 60, 0], tube=0.05, seg=30), slab(0.36, 0.3, 0.08, 0.05, [0.3, 0.52, 0.04], [60, 130, 230], 'Shiny', 0.025),
              P('Extrude', [0.08, 1, 1], [0.3, 0.68, 0.04], [230, 70, 70], 'Shiny', rot=[0, 90, 0], profile=[[-0.22, 0], [0.22, 0], [0, 0.2]], bevel=0.02), P('Block', [0.09, 0.15, 0.1], [0.3, 0.45, 0.04], [255, 255, 255])]
        return d

    M['house_key'] = key()

    M['doorbell_cam'] = [slab(0.5, 1.3, 0.2, 0.2, [0, 0, 0], [236, 238, 242], 'Shiny', 0.06), slab(0.4, 0.62, 0.08, 0.16, [0, 0.27, -0.09], [14, 14, 18], 'Shiny', 0.03), P('Torus', [0.26, 0.26, 0.2], [0, 0.32, -0.14], [70, 74, 84], 'Metal', tube=0.1),
                         P('Ball', [0.2, 0.2, 0.12], [0, 0.32, -0.12], [18, 30, 70], 'Shiny'), P('Ball', [0.05, 0.05, 0.03], [0.04, 0.36, -0.175], [200, 220, 255], 'Neon'), P('Ball', [0.05, 0.05, 0.03], [0, 0.06, -0.135], [255, 50, 50], 'Neon'),
                         P('Cylinder', [0.06, 0.28, 0.28], [0, -0.32, -0.11], [250, 250, 252], 'Shiny', rot=[0, 90, 0]), P('Torus', [0.34, 0.34, 0.34], [0, -0.32, -0.12], [60, 170, 255], 'Neon', tube=0.06)]

    # ------------------------------------------------------------------ dinner
    PLATE = [[0, -0.5], [0.3, -0.5], [0.34, -0.2], [0.48, 0.4], [0.5, 0.5], [0.47, 0.5], [0.32, 0.0], [0, -0.05]]

    def cakes(x, z, n, y0, r=0.62, seed=1):
        rnd = random.Random(seed)
        d = []
        for k in range(n):
            q = r * rnd.uniform(0.95, 1.05) * 2
            c = [x + rnd.uniform(-0.05, 0.05), y0 + 0.08 + k * 0.155, z + rnd.uniform(-0.05, 0.05)]
            d += [P('Lathe', [q, 0.16, q], c, [236, 190, 116], 'SmoothPlastic', profile=[[0, -0.5], [0.43, -0.5], [0.49, -0.2], [0.5, 0.05], [0.46, 0.4], [0.42, 0.5], [0, 0.5]]),
                  P('Lathe', [q * 0.9, 0.03, q * 0.9], [c[0], c[1] + 0.076, c[2]], [188, 112, 46], 'SmoothPlastic', profile=DISC), P('Lathe', [q * 0.86, 0.03, q * 0.86], [c[0], c[1] - 0.076, c[2]], [188, 112, 46], 'SmoothPlastic', profile=DISC)]
        top = y0 + 0.08 + (n - 1) * 0.155 + 0.092
        SY = [120, 52, 12]
        d.append(P('Block', [r * 1.5, 0.01, r * 1.5], [x, top - 0.004, z], [178, 100, 38], transp=1, noShadow=True)); d.pop()
        d.append(P('Ball', [r * 1.24, 0.09, r * 1.1], [x, top, z], SY, 'Shiny', transp=0.08))                             # syrup pooled on top, running down the sides
        for k in range(6):
            a = k * 1.05 + seed
            ln = 0.155 * n * rnd.uniform(0.45, 0.95)
            px, pz = x + math.cos(a) * r * 0.99, z + math.sin(a) * r * 0.99
            d += [P('Ball', [r * 0.95, 0.08, 0.2], [x + math.cos(a) * r * 0.62, top - 0.005, z + math.sin(a) * r * 0.62], SY, 'Shiny', rot=[0, -math.degrees(a), 0], transp=0.08),
                  seg([px, top - 0.02, pz], [px * 1.0, top - ln, pz], 0.055, SY, 'Shiny', transp=0.08), P('Ball', [0.125, 0.24, 0.125], [px, top - ln, pz], SY, 'Shiny', transp=0.08)]
        d.append(P('Extrude', [0.13, 1, 1], [x + 0.04, top + 0.1, z], [255, 226, 120], 'Shiny', rot=[-86, 90, 0], profile=rrect(0.26, 0.26, 0.03, 2), bevel=0.03))      # butter
        return d, top

    def cutlery(x, z, s=1.0):
        d = [seg([x - 1.0, 0.05, z + 0.5], [x - 1.0, 0.05, z - 0.1], 0.035, STEEL, 'Metal'), P('Block', [0.22, 0.04, 0.16], [x - 1.0, 0.05, z - 0.14], STEEL, 'Metal')]
        d += [P('Block', [0.035, 0.035, 0.26], [x - 1.0 + q * 0.062, 0.05, z - 0.34], STEEL, 'Metal') for q in (-1.4, -0.47, 0.47, 1.4)]
        return d + [seg([x + 1.0, 0.05, z + 0.5], [x + 1.0, 0.05, z + 0.05], 0.04, STEEL, 'Metal'), P('Block', [0.12, 0.03, 0.55], [x + 1.0, 0.05, z - 0.2], STEEL, 'Metal')]

    def berries(x, z, y):
        d = []
        for k in range(3):
            a = 0.5 + k * 0.6
            bx, bz = x + math.cos(a) * 0.72, z - math.sin(a) * 0.72
            d.append(P('Ball', [0.17, 0.17, 0.17], [bx, y + 0.08, bz], [52, 66, 150], 'Shiny') if k % 2 else lathe(0.24, 0.27, [bx, y + 0.13, bz], [226, 40, 52], 'Shiny', [[0, -0.5], [0.25, -0.36], [0.45, 0.05], [0.5, 0.3], [0.3, 0.5], [0, 0.5]], seg=14))
            if not k % 2:
                d.append(P('Cone', [0.06, 0.2, 0.2], [bx, y + 0.28, bz], [70, 150, 70], rot=[0, 0, 90], sides=5, top=0.2))
        return d

    M['pancake_plate'] = [lathe(1.75, 0.18, [0, 0.09, 0], [250, 250, 252], 'Shiny', PLATE), P('Torus', [1.68, 1.68, 1.2], [0, 0.17, 0], [80, 140, 220], 'Shiny', rot=[90, 0, 0], tube=0.012, seg=44)] + cakes(0, 0, 3, 0.09)[0] + berries(0, 0, 0.1) + cutlery(0, 0)
    M['pancakes'] = [lathe(2.6, 0.22, [0, 0.11, 0], [250, 250, 252], 'Shiny', PLATE), P('Torus', [2.5, 2.5, 1.6], [0, 0.21, 0], [80, 140, 220], 'Shiny', rot=[90, 0, 0], tube=0.012, seg=44)] + cakes(0, 0, 8, 0.11, 0.8, 4)[0]

    M['syrup'] = [lathe(0.62, 1.0, [0, 0.5, 0], [146, 66, 18], 'Glass', [[0, -0.5], [0.42, -0.5], [0.5, -0.4], [0.46, 0.0], [0.3, 0.24], [0.2, 0.36], [0.2, 0.5], [0, 0.5]], transp=0.12), lathe(0.3, 0.2, [0, 1.08, 0], [226, 60, 50], 'Shiny', DISC),
                  P('Torus', [0.42, 0.5, 0.42], [0.3, 0.62, 0], [146, 66, 18], 'Glass', tube=0.1, transp=0.1), lathe(0.612, 0.42, [0, 0.31, 0], [250, 236, 200], 'SmoothPlastic', [[0.47, -0.5], [0.5, -0.4], [0.485, 0.5], [0.46, 0.5]], seg=36)]
    M['juice'] = [lathe(0.52, 0.9, [0, 0.45, 0], [220, 234, 240], 'Glass', [[0, -0.5], [0.4, -0.5], [0.5, 0.5], [0.46, 0.5], [0.37, -0.42], [0, -0.42]], transp=0.7, double=True), lathe(0.46, 0.62, [0, 0.36, 0], [255, 138, 16], 'Shiny', [[0, -0.5], [0.41, -0.5], [0.48, 0.5], [0, 0.5]]),
                  seg([0.05, 0.12, 0], [0.24, 1.2, 0.06], 0.03, [240, 70, 90], 'Shiny')]

    def tuna():
        bread = [[-0.62, -0.5], [0.62, -0.5], [0.62, 0.22], [0.7, 0.4], [0.6, 0.62], [0.3, 0.7], [-0.3, 0.7], [-0.6, 0.62], [-0.7, 0.4], [-0.62, 0.22]]
        lay = lambda y, t, c, m='SmoothPlastic', k=1.0, b=0.05: P('Extrude', [t, 1, 1], [-0.75, y, 0], c, m, rot=[-90, 90, 0], profile=[[z * k, yy * k] for z, yy in bread], bevel=b)
        d = [lathe(2.3, 0.18, [-0.75, 0.09, 0], [250, 250, 252], 'Shiny', PLATE), lay(0.24, 0.2, [186, 122, 62]), lay(0.25, 0.21, [246, 224, 178], k=0.93, b=0.02)]
        rnd = random.Random(8)
        for k in range(18):                                                                                         # frilly lettuce
            a = k * math.pi / 9
            d.append(P('Ball', [0.42, 0.07, 0.34], [-0.75 + math.cos(a) * 0.64, 0.39 + rnd.uniform(-0.02, 0.03), math.sin(a) * 0.64], [112 + rnd.randint(-14, 14), 190, 76], rot=[rnd.uniform(-20, 20), math.degrees(-a), rnd.uniform(-16, 16)]))
        for k in range(44):                                                                                         # tuna and mayo
            a, q = rnd.random() * 6.28, rnd.random() ** 0.5 * 0.68
            d.append(P('Rock', [0.26, 0.17, 0.2], [-0.75 + math.cos(a) * q, 0.5 + rnd.uniform(-0.03, 0.08), math.sin(a) * q], [[226, 176, 148], [214, 160, 134], [246, 236, 214]][k % 3], seed=k + 1, rot=[0, rnd.uniform(0, 90), 0]))
        d += [lay(0.7, 0.2, [186, 122, 62]), lay(0.71, 0.2, [200, 138, 74], k=0.95, b=0.03)]
        cx, cz = 1.15, 0.1                                                                                          # the open can
        d += [P('Cylinder', [0.62, 1.1, 1.1], [cx, 0.31, cz], STEEL, 'Metal', rot=[0, 0, 90]), P('Torus', [1.12, 1.12, 1.1], [cx, 0.62, cz], [226, 230, 236], 'Metal', rot=[90, 0, 0], tube=0.03), P('Torus', [1.12, 1.12, 1.1], [cx, 0.02, cz], [226, 230, 236], 'Metal', rot=[90, 0, 0], tube=0.03),
              P('Cylinder', [0.02, 0.98, 0.98], [cx, 0.625, cz], [200, 150, 120], rot=[0, 0, 90]), P('Cylinder', [0.5, 1.12, 1.12], [cx, 0.31, cz], [28, 90, 180], 'Shiny', rot=[0, 0, 90])]
        d += [P('Rock', [0.26, 0.15, 0.2], [cx + math.cos(k * 1.7) * 0.28 * (k % 3) / 1.4, 0.67, cz + math.sin(k * 1.7) * 0.28 * (k % 3) / 1.4], [[226, 176, 148], [214, 160, 134]][k % 2], seed=k + 60) for k in range(12)]
        d.append(P('Block', [0.66, 0.3, 0.02], [cx, 0.32, cz - 0.555], [28, 90, 180], text={'text': 'TUNA', 'color': [255, 255, 255], 'bg': [28, 90, 180], 'size': 200}))
        d += [P('Cylinder', [0.03, 1.02, 1.02], [cx + 0.1, 1.05, cz + 0.6], [220, 224, 230], 'Metal', rot=[0, -90, 18]), P('Torus', [0.3, 0.3, 0.3], [cx + 0.1, 1.2, cz + 0.52], [180, 184, 192], 'Metal', rot=[14, 0, 0], tube=0.1)]   # the lid, peeled up
        return d

    M['tuna'] = tuna()

    # ------------------------------------------------------------------ Milo's snacks
    def popcorn():
        d = [P('Lathe', [1.9, 1.0, 1.9], [0, 0.5, 0], [226, 44, 52] if k % 2 else [252, 250, 246], 'Shiny', profile=[[0.0, -0.5], [0.34, -0.5], [0.5, 0.5], [0.47, 0.5], [0.32, -0.44], [0, -0.44]], phi=[k * 22.5, 22.5], seg=3, double=True) for k in range(16)]
        d.append(P('Torus', [1.9, 1.9, 1.6], [0, 1.0, 0], [252, 250, 246], 'Shiny', rot=[90, 0, 0], tube=0.03, seg=44))
        rnd = random.Random(3)
        d.append(P('Ball', [1.6, 0.8, 1.6], [0, 0.9, 0], [250, 232, 180]))
        for k in range(74):                                                                                         # popped kernels: 4-5 lumpy white lobes round a golden hull
            a, q = k * 2.4, math.sqrt(k / 74) * 0.8
            c = [math.cos(a) * q, 0.94 + 0.42 * math.sqrt(max(0, 1 - (q / 0.86) ** 2)) + rnd.uniform(-0.03, 0.09), math.sin(a) * q]
            d.append(P('Ball', [0.1, 0.1, 0.1], c, [236, 170, 60]))
            for j in range(5):
                b, e = j * 2.4 + rnd.random() * 2, rnd.uniform(-0.2, 1.3)
                s = rnd.uniform(0.1, 0.17)
                d.append(P('Rock', [s, s * 0.9, s], [c[0] + math.cos(b) * math.cos(e) * 0.08, c[1] + math.sin(e) * 0.08, c[2] + math.sin(b) * math.cos(e) * 0.08], [[255, 250, 234], [255, 244, 212], [255, 236, 180]][(k + j) % 3], seed=k * 5 + j))
        return d

    M['popcorn'] = popcorn()
    M['soda_can'] = [lathe(0.52, 0.95, [0, 0.475, 0], 'main', 'Shiny', [[0, -0.5], [0.4, -0.5], [0.5, -0.42], [0.5, 0.4], [0.42, 0.48], [0, 0.48]]), P('Torus', [0.44, 0.44, 0.4], [0, 0.94, 0], CH, 'Metal', rot=[90, 0, 0], tube=0.06), P('Cylinder', [0.02, 0.4, 0.4], [0, 0.945, 0], CH, 'Metal', rot=[0, 0, 90]),
                     P('Torus', [0.15, 0.2, 0.15], [0, 0.965, -0.06], STEEL, 'Metal', rot=[90, 0, 0], tube=0.14, seg=16), P('Lathe', [0.53, 0.3, 0.53], [0, 0.5, 0], [255, 255, 255], 'Shiny', profile=[[0.48, -0.5], [0.503, -0.45], [0.503, 0.45], [0.48, 0.5]], seg=36)]

    def controller():
        ou = MultiLineString([LineString([(-0.42, 0.1), (0.42, 0.1)]), LineString([(-0.46, 0.08), (-0.6, -0.34)]), LineString([(0.46, 0.08), (0.6, -0.34)])]).buffer(0.21, quad_segs=5).simplify(0.01)
        d = [P('Extrude', [0.26, 1, 1], [0, 0.16, 0], 'main', 'Shiny', rot=[-90, 90, 0], profile=[[round(x, 3), round(y, 3)] for x, y in list(ou.exterior.coords)[:-1]], bevel=0.09)]
        for x in (-0.2, 0.2):
            d += [P('Cylinder', [0.12, 0.13, 0.13], [x, 0.34, 0.06], DK, rot=[0, 0, 90]), P('Lathe', [0.24, 0.07, 0.24], [x, 0.42, 0.06], DK, profile=DISC, seg=24)]
        d += [P('Block', [0.3, 0.06, 0.09], [0.47, 0.31, -0.14], DK), P('Block', [0.09, 0.062, 0.3], [0.47, 0.31, -0.14], DK)]
        d += [P('Ball', [0.11, 0.08, 0.11], [-0.47 + dx, 0.31, -0.14 + dz], c, 'Shiny') for dx, dz, c in ((0, -0.11, [255, 206, 60]), (0, 0.11, [70, 200, 110]), (-0.11, 0, [240, 70, 80]), (0.11, 0, [70, 150, 250]))]
        return d + [P('Ball', [0.12, 0.05, 0.12], [0, 0.31, -0.16], [90, 200, 255], 'Neon')]

    M['controller'] = controller()

    # ------------------------------------------------------------------ bikes (front = -Z)
    PLATE_ = [[-0.02 + math.cos(math.radians(t)) * 0.0 + z, y] for t, z, y in ([(0, 0.09 + math.cos(math.radians(q)) * 0.05, math.sin(math.radians(q)) * 0.05) for q in range(-110, 111, 22)] + [(0, 0.02, 0.028)] +
              [(0, -0.05 + math.cos(math.radians(q)) * 0.05, math.sin(math.radians(q)) * 0.05) for q in range(70, 291, 22)] + [(0, 0.02, -0.028)])]   # a figure-of-eight side plate, 0.14 between the pins

    def chain(path, flat_from=None, pitch=0.14):
        """a roller chain along the path: wide and narrow side plates by turns, a roller on every pin; from path index flat_from it lies on its side"""
        lie0 = sum(math.dist(path[k], path[k + 1]) for k in range(flat_from)) if flat_from is not None else 1e9
        dense = []
        for k in range(len(path) - 1):                                                                              # even, close points first: long straights keep their ends
            m_ = max(1, math.ceil(math.dist(path[k], path[k + 1]) / 0.05))
            dense += [[path[k][q] + (path[k + 1][q] - path[k][q]) * j / m_ for q in range(3)] for j in range(m_)]
        path = dense + [path[-1]]
        L = [0.0]
        for k in range(len(path) - 1):
            L.append(L[-1] + math.dist(path[k], path[k + 1]))
        fine = []
        for k in range(len(path)):                                                                                  # smooth the corners a little
            a_, b_, c_ = path[max(0, k - 1)], path[k], path[min(len(path) - 1, k + 1)]
            fine.append([(a_[q] + 2 * b_[q] + c_[q]) / 4 if 0 < k < len(path) - 1 else b_[q] for q in range(3)])
        n = max(2, round(L[-1] / pitch))

        def at(u):
            k = max(i for i in range(len(L)) if L[i] <= u + 1e-9)
            k = min(k, len(L) - 2)
            f = (u - L[k]) / max(1e-9, L[k + 1] - L[k])
            return [fine[k][q] + (fine[k + 1][q] - fine[k][q]) * f for q in range(3)]
        pts = [at(L[-1] * k / n) for k in range(n + 1)]
        d = []
        lie = lie0
        for k in range(n):
            a_, b_ = pts[k], pts[k + 1]
            Z = _n([b_[q] - a_[q] for q in range(3)])
            t = min(1.0, max(0.0, (L[-1] * k / n - lie) / 0.5))
            X = [1 - t, t, 0.0]                                                                                     # the pins' direction: across the bike, then upright on the ground
            dt = sum(X[q] * Z[q] for q in range(3))
            X = _n([X[q] - dt * Z[q] for q in range(3)])
            Yv = _x(Z, X)
            rot, mid = _euler(X, Yv, Z), [(a_[q] + b_[q]) / 2 for q in range(3)]
            off = 0.052 if k % 2 else 0.032
            for s_ in (-1, 1):
                d.append(P('Extrude', [0.02, 1, 1], [mid[q] + X[q] * off * s_ for q in range(3)], [168, 172, 180] if k % 2 else [92, 94, 100], 'Metal', rot=rot, profile=PLATE_, bevel=0.005))
            d.append(seg([a_[q] - X[q] * 0.066 for q in range(3)], [a_[q] + X[q] * 0.066 for q in range(3)], 0.02, [206, 210, 216], 'Metal'))
            d.append(seg([a_[q] - X[q] * 0.022 for q in range(3)], [a_[q] + X[q] * 0.022 for q in range(3)], 0.04, [120, 122, 128], 'Metal'))
        return d

    def bike(snapped=False):
        R_, ZB, ZF, Y = 1.15, 1.75, -1.85, 1.15
        d = []
        for z, tag in ((ZF, 'wheelF'), (ZB, 'wheelB')):
            kw = dict(tag=tag, pivot=[0, Y, z])
            d += [P('Torus', [2 * R_ - 0.2] * 3, [0, Y, z], TY, rot=[0, 90, 0], tube=0.068, seg=44, **kw), P('Torus', [2 * R_ - 0.44] * 3, [0, Y, z], CH, 'Metal', rot=[0, 90, 0], tube=0.024, seg=44, **kw), P('Cylinder', [0.4, 0.2, 0.2], [0, Y, z], CH, 'Metal', **kw)]
            for k in range(36):                                                                                     # knobbly tread
                a = k * math.pi / 18
                d.append(P('Block', [0.16, 0.07, 0.08], [0, Y + math.cos(a) * (R_ + 0.03), z + math.sin(a) * (R_ + 0.03)], TY, rot=[math.degrees(a), 0, 0], **kw))
            for k in range(14):
                a = k * math.pi / 7
                s = 0.09 if k % 2 else -0.09
                d.append(seg([s, Y, z], [0, Y + math.sin(a) * (R_ - 0.2), z + math.cos(a) * (R_ - 0.2)], 0.012, [226, 228, 234], 'Metal', **kw))
            d.append(P('Block', [0.05, 0.12, 0.24], [0.05, Y + 0.62, z], [255, 140, 40], 'Neon', **kw))                       # spoke reflector: shows the wheel turning
        SE, HD, HD2, BB = [0, 2.75, 0.75], [0, 3.0, -1.12], [0, 2.45, -1.32], [0, 1.2, 0.25]                           # seat tube top, head tube, bottom bracket
        c, m = 'main', 'Shiny'
        d += tube([SE, HD], 0.095, c, m) + tube([HD2, BB], 0.115, c, m) + tube([BB, SE], 0.095, c, m) + [seg([0, 3.12, -1.08], [0, 2.32, -1.36], 0.13, c, m)]
        for s in (-1, 1):
            d += [seg([s * 0.15, 1.2, 0.3], [s * 0.2, Y, ZB], 0.05, c, m), seg([s * 0.1, 2.6, 0.72], [s * 0.2, Y, ZB], 0.045, c, m), seg([s * 0.17, 2.3, -1.38], [s * 0.18, Y, ZF], 0.06, [240, 242, 246], m)]
        d += [seg([0, 2.75, 0.75], [0, 3.2, 0.87], 0.06, CH, 'Metal'), P('Extrude', [0.18, 1, 1], [0, 3.27, 0.92], DK, 'SmoothPlastic', rot=[-90, 90, 0], profile=[[-0.34, -0.42], [0.34, -0.42], [0.36, -0.2], [0.12, 0.3], [0.08, 0.6], [-0.08, 0.6], [-0.12, 0.3], [-0.36, -0.2]], bevel=0.06)]
        d += [seg([0, 3.1, -1.08], [0, 3.42, -1.0], 0.07, DK, 'Metal')] + tube([[-1.0, 3.72, -0.72], [-0.62, 3.72, -0.86], [-0.3, 3.44, -1.0], [0.3, 3.44, -1.0], [0.62, 3.72, -0.86], [1.0, 3.72, -0.72]], 0.055, DK, 'Metal')
        for s in (-1, 1):
            d += [seg([s * 0.78, 3.72, -0.8], [s * 1.12, 3.72, -0.675], 0.085, 'accent'), seg([s * 0.72, 3.68, -0.92], [s * 1.02, 3.66, -0.86], 0.025, CH, 'Metal')]                        # grips, brake levers
        d += [P('Cylinder', [0.24, 0.3, 0.3], [0, 3.3, -1.3], DK, rot=[0, 90, 0]), P('Cylinder', [0.05, 0.25, 0.25], [0, 3.3, -1.43], [255, 250, 220], 'Neon', rot=[0, 90, 0]), P('Block', [0.2, 0.12, 0.05], [0, 2.9, 0.88], [255, 40, 40], 'Neon')]      # lights
        for z, a0, a1 in ((ZF, 35, 130), (ZB, -10, 110)):                                                             # mudguards
            n = 9
            for k in range(n):
                a = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
                d.append(P('Block', [0.34, 0.05, 0.34], [0, Y + math.sin(a) * (R_ + 0.16), z + math.cos(a) * (R_ + 0.16)], c, m, rot=[-math.degrees(a) + 90, 0, 0]))
        kw = dict(tag='crank', pivot=[0, 1.2, 0.25])
        d += [P('Torus', [0.66] * 3, [0.2, 1.2, 0.25], CH, 'Metal', rot=[0, 90, 0], tube=0.05, **kw), P('Cylinder', [0.05, 0.3, 0.3], [0.2, 1.2, 0.25], CH, 'Metal', **kw)]
        d += [seg([0.2, 1.2, 0.25], [0.2, 1.2 + math.sin(a) * 0.32, 0.25 + math.cos(a) * 0.32], 0.03, CH, 'Metal', **kw) for a in (0.3, 1.35, 2.4, 3.45, 4.5)]
        for s in (-1, 1):
            d += [seg([s * 0.3, 1.2, 0.25], [s * 0.3, 1.2, 0.25 - s * 0.55], 0.045, DK, 'Metal', **kw), P('Block', [0.36, 0.1, 0.28], [s * 0.52, 1.2, 0.25 - s * 0.55], DK, **kw)]
        # the drivetrain: toothed chainring and cog, a real roller chain (plates, pins, rollers)
        wk = dict(tag='wheelB', pivot=[0, Y, ZB])
        for n, r, cy, cz, k_ in ((26, 0.35, 1.2, 0.25, kw), (13, 0.175, Y, ZB, wk)):
            for k in range(n):
                a = 2 * math.pi * k / n
                d.append(P('Cone', [0.07, 0.07, 0.05], [0.2, cy + math.sin(a) * (r + 0.02), cz + math.cos(a) * (r + 0.02)], CH, 'Metal', rot=axis_rot([0, math.sin(a), math.cos(a)]), sides=6, top=0.45, **k_))
        d += [P('Torus', [0.32] * 3, [0.2, Y, ZB], CH, 'Metal', rot=[0, 90, 0], tube=0.1, seg=24, **wk), P('Cylinder', [0.1, 0.2, 0.2], [0.2, Y, ZB], [120, 124, 132], 'Metal', **wk)]
        arc = lambda cy, cz, r, a0, a1, n=14: [[0.2, cy + math.sin(math.radians(a0 + (a1 - a0) * k / n)) * r, cz + math.cos(math.radians(a0 + (a1 - a0) * k / n)) * r] for k in range(n + 1)]
        if not snapped:
            d += chain(arc(1.2, 0.25, 0.385, 97, 263) + arc(Y, ZB, 0.205, -83, 97) + [arc(1.2, 0.25, 0.385, 97, 98)[0]])
        else:                                                                                                       # snapped: a short end swings off the cog, the rest pours down and lies in loops on the ground
            hang = [[0.2, 0.52, 1.47], [0.2, 0.75, 1.5], [0.2, 0.98, 1.535]] + arc(Y, ZB, 0.205, 172, 8) + [[0.21, 0.95, 1.962], [0.23, 0.6, 1.975], [0.27, 0.28, 1.95], [0.36, 0.09, 1.86], [0.5, 0.05, 1.7]]
            floor = [[0.74, 0.05, 1.5], [0.86, 0.05, 1.2], [0.72, 0.05, 0.94], [0.44, 0.05, 0.92], [0.34, 0.05, 1.16], [0.52, 0.09, 1.36], [0.84, 0.13, 1.3], [1.06, 0.06, 1.0], [1.04, 0.05, 0.62], [0.84, 0.05, 0.34], [0.86, 0.05, 0.04], [1.08, 0.05, -0.16]]
            d += chain(hang + floor, flat_from=len(hang) - 3)
            for (x, z, yaw, dy) in ((1.2, -0.42, 30, 0.0), (0.72, -0.34, -50, 0.0)):                                       # the link that broke: plates bent open, a loose pin
                d.append(P('Extrude', [0.022, 1, 1], [x, 0.03, z], STEEL, 'Metal', rot=[0, yaw, 90], profile=PLATE_, bevel=0.005))
            d += [P('Extrude', [0.022, 1, 1], [1.21, 0.1, -0.4], STEEL, 'Metal', rot=[28, 62, 64], profile=PLATE_, bevel=0.005), seg([0.98, 0.03, -0.5], [1.08, 0.03, -0.44], 0.022, CH, 'Metal'), seg([0.55, 0.03, -0.1], [0.64, 0.03, -0.14], 0.022, CH, 'Metal')]
        d.append(seg([-0.15, 1.1, 0.7], [-0.75, 0.05, 0.95], 0.04, DK, 'Metal'))                                          # kickstand
        return d

    M['kid_bike'] = bike()
    M['snapped_bike'] = bike(True)

    # ------------------------------------------------------------------ the city bus (front = -Z, 24 long, 7 wide)
    def bus():
        W, L, TOP, C, C2, GL = 6.8, 24.0, 8.6, [38, 120, 190], [244, 246, 248], [40, 54, 70]
        arch = lambda cz: [[cz + 1.75 * math.cos(math.radians(a)), 1.5 + 1.75 * math.sin(math.radians(a))] for a in range(-14, 195, 16)]
        fz, bz = -7.4, 7.2
        low = [[-L / 2, 1.1], [-L / 2 - 0.15, 3.9], [L / 2, 3.9], [L / 2, 1.1]] + arch(bz) + arch(fz)
        up = [[-L / 2 - 0.13, 3.9], [-L / 2 + 0.25, TOP - 0.5], [-L / 2 + 0.7, TOP], [L / 2 - 0.4, TOP], [L / 2, TOP - 0.4], [L / 2, 3.9]]
        d = [P('Extrude', [W, 1, 1], [0, 0, 0], C, 'Shiny', profile=low, bevel=0.16), P('Extrude', [W + 0.03, 1, 1], [0, 0, 0.012], C2, 'Shiny', profile=up, bevel=0.2),
             P('Block', [W + 0.36, 0.4, L - 0.6], [0, 4.0, 0.1], [255, 200, 50], 'Shiny'), P('Block', [4.6, 0.9, 6.0], [0, TOP + 0.6, 4.0], [226, 230, 234])]
        for s in (-1, 1):
            x = s * (W / 2 + 0.17)
            zs = [-6.9 + k * 3.05 for k in range(6)] if s < 0 else [-3.9, -0.85, 5.25, 8.3]
            for z in zs:
                d += [P('Block', [0.12, 2.7, 2.7], [x, 6.1, z], [22, 24, 28]), P('Block', [0.16, 2.3, 2.4], [x, 6.05, z], GL, 'Glass'), P('Block', [0.18, 0.08, 2.4], [x, 6.8, z], [22, 24, 28])]
            if s > 0:                                                                                               # two folding doors on the kerb side
                for z in (-9.9, 2.2):
                    d += [P('Block', [0.14, 6.1, 2.6], [x, 4.6, z], [22, 24, 28])] + [P('Block', [0.18, 5.4, 1.06], [x, 4.7, z + q * 0.6], GL, 'Glass') for q in (-1, 1)] + [P('Block', [0.3, 1.6, 0.08], [x + 0.05, 4.4, z + q * 0.14], [255, 200, 50], 'Shiny') for q in (-1, 1)]
            else:
                d += [P('Block', [0.12, 2.7, 2.2], [x, 6.1, -10.0], [22, 24, 28]), P('Block', [0.16, 2.3, 1.9], [x, 6.05, -10.0], GL, 'Glass')]
            for z in (fz, bz):
                d += [P('Cylinder', [1.0, 2.9, 2.9], [s * (W / 2 - 0.4), 1.45, z], TY), P('Cylinder', [1.05, 1.75, 1.75], [s * (W / 2 - 0.4), 1.45, z], CH, 'Metal'), P('Cylinder', [1.12, 0.7, 0.7], [s * (W / 2 - 0.4), 1.45, z], [110, 114, 122], 'Metal')]
                d += [P('Cylinder', [1.1, 0.14, 0.14], [s * (W / 2 - 0.4), 1.45 + math.cos(k * 1.047) * 0.58, z + math.sin(k * 1.047) * 0.58], [90, 94, 102], 'Metal') for k in range(6)]
            d += [P('Cylinder', [0.12, 0.8, 0.8], [s * 2.5, 2.4, -L / 2 - 0.3], [255, 250, 225], 'Neon', rot=[0, 90, 0]), P('Block', [0.5, 0.36, 0.1], [s * 2.5, 3.2, -L / 2 - 0.3], [255, 160, 40], 'Neon'), P('Block', [0.7, 1.0, 0.1], [s * 2.6, 3.0, L / 2 + 0.18], [230, 40, 40], 'Neon')]
            d += tube([[s * 2.9, 7.6, -L / 2 + 0.2], [s * 3.7, 7.9, -L / 2 - 0.9], [s * 3.9, 7.4, -L / 2 - 1.0]], 0.07, [22, 24, 28]) + [slab(0.6, 1.3, 0.2, 0.12, [s * 3.95, 6.7, -L / 2 - 1.0], [22, 24, 28], 'SmoothPlastic', 0.06)]
        d += [P('Block', [W - 0.8, 2.9, 0.12], [0, 5.6, -L / 2 - 0.09], GL, 'Glass', rot=[5, 0, 0]), P('Block', [0.12, 2.9, 0.16], [0, 5.6, -L / 2 - 0.12], [22, 24, 28], rot=[5, 0, 0]),
              P('Block', [W - 0.6, 1.1, 0.3], [0, 7.72, -L / 2 + 0.02], [14, 14, 16]), P('Block', [W - 1.2, 0.86, 0.06], [0, 7.72, -L / 2 - 0.17], [14, 14, 16], text={'text': '12  MAPLE STREET', 'color': [255, 176, 40], 'bg': [14, 14, 16], 'size': 62, 'glow': 0.8}),
              P('Block', [W + 0.2, 0.7, 0.5], [0, 1.35, -L / 2 - 0.16], [40, 42, 48]), P('Block', [W + 0.2, 0.7, 0.5], [0, 1.35, L / 2 + 0.1], [40, 42, 48]), P('Block', [W - 1.4, 2.4, 0.12], [0, 6.3, L / 2 + 0.2], GL, 'Glass')]
        d += tube([[0.4, 4.2, -L / 2 - 0.34], [2.0, 5.3, -L / 2 - 0.3]], 0.05, [16, 16, 18]) + tube([[-2.4, 4.2, -L / 2 - 0.34], [-0.8, 5.3, -L / 2 - 0.3]], 0.05, [16, 16, 18])
        return d

    M['city_bus'] = bus()

    # ------------------------------------------------------------------ Milo's umbrella (origin = the grip in his hand, opens above)
    def umbrella():
        Rr, y0, y1, n = 2.5, 3.15, 4.45, 8
        prof = [[0.5, -0.5], [0.485, -0.3], [0.44, -0.04], [0.36, 0.2], [0.25, 0.37], [0.12, 0.47], [0.0, 0.5]]
        d = [P('Torus', [0.5, 0.5, 0.5], [0.25, -0.42, 0], [40, 40, 46], 'Shiny', rot=[180, 0, 0], tube=0.15, arc=190, seg=22), P('Cylinder', [0.85, 0.16, 0.16], [0, 0.0, 0], [40, 40, 46], 'Shiny', rot=[0, 0, 90]), seg([0, 0.4, 0], [0, y1 + 0.25, 0], 0.045, CH, 'Metal'), lathe(0.2, 0.3, [0, 2.7, 0], DK, 'SmoothPlastic', DISC)]
        for k in range(n):
            d.append(P('Lathe', [2 * Rr, y1 - y0, 2 * Rr], [0, (y0 + y1) / 2, 0], 'main' if k % 2 else 'accent', 'Fabric', profile=prof, phi=[k * 45, 45], seg=8, double=True))
            a = math.radians(k * 45)
            pts = [[math.sin(a) * r_ * 2 * Rr * 0.992, (y0 + y1) / 2 + q * (y1 - y0) - 0.03, math.cos(a) * r_ * 2 * Rr * 0.992] for r_, q in prof[:-1]]
            d += tube(pts, 0.022, CH, 'Metal') + [seg([0, 2.75, 0], [pts[2][0], pts[2][1], pts[2][2]], 0.018, CH, 'Metal'), P('Ball', [0.11, 0.11, 0.11], pts[0], [250, 250, 250], 'Shiny')]
        return d + [lathe(0.14, 0.4, [0, y1 + 0.18, 0], CH, 'Metal', [[0, -0.5], [0.5, -0.5], [0.3, 0.3], [0, 0.5]])]

    M['umbrella_open'] = umbrella()
