"""Story 12 "Birthday Song" props (added to shared/models.json by tools/gen_models.py). y up, front = -Z, origin on the ground unless noted.
Pictures come from stories/12_birthday_song/assets (make_assets.py).
  hush_window     a lit window with curtains on a rod (origin = the middle of the glass, on the wall). limbs curtL / curtR stretch from the
                  outer edge: scale [0.3,1,1] = open, [1,1,1] = shut. colors main = curtains, accent = trim, belly = shutters
  radio_on/_off   a 1950s bakelite radio, limb 'knob'          drippy_truck   the ice cream truck (faces -X... drives toward -Z), 15 long
  cake_11 / _11_lit / _12 / _12_lit   Ren's birthday cake       twin_cake (a lit 9)      cupcake (no candle)
  syrup_bottle, syrup_spoon (origin = the handle)       bill5 (origin = centre, lies flat)      suitcase
  hose_reel, hose_gun (origin = the grip, sprays toward -Z), water_jet (origin = the nozzle, toward -Z, 9 long; limb 'jet' stretches it)
  parrot / parrot_open (beak open) + _santa: origin = the feet; limbs head, wingL, wingR      perch (the bar is at y 4.2)
  duffy_calendar  origin = the nail at the top; limb 'page' swings it aside       promise (origin = centre), promise_small (in the hand), clipboard
  walking_cane (origin = the grip)      doctor_bag / doctor_bag_open (origin = its foot)     blue_bottle, blue_bottle_open, blue_bottle_empty, cork12
  hairbrush (origin = the handle)       note1, note2 (floating music notes)       birthday_table (round, cloth), party_plate, bunting12
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_gold_rain'))
from models import _n, axis_rot   # noqa: E402

A = '/stories/12_birthday_song/assets/'
BRASS, STEEL, WHITE = [214, 172, 76], [196, 200, 208], [250, 250, 248]


def rrect(w, h, r, n=6):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append([round(cx + math.cos(a) * r, 4), round(cy + math.sin(a) * r, 4)])
    return pts


def add_models(M, P):
    rnd = random.Random(12)

    def seg(a, b, r, color, mat='SmoothPlastic', **kw):
        d = [b[i] - a[i] for i in range(3)]
        return P('Cylinder', [round(math.sqrt(sum(q * q for q in d)), 4), r * 2, r * 2], [(a[i] + b[i]) / 2 for i in range(3)], color, mat, rot=axis_rot(d), **kw)

    def tube(pts, r, color, mat='SmoothPlastic', **kw):
        out = []
        for k in range(len(pts) - 1):
            out.append(seg(pts[k], pts[k + 1], r, color, mat, **kw))
            if k:
                out.append(P('Ball', [r * 2] * 3, pts[k], color, mat, **kw))
        return out

    def slab(w, h, t, r, pos, color, mat='SmoothPlastic', bevel=0.03, lay=False, **kw):
        """a rounded-corner slab w (X) x h (Y) x t (Z); lay=True: lying flat"""
        b = min(bevel, t / 2.2)
        return P('Extrude', [t, 1, 1], pos, color, mat, rot=[-90, 90, 0] if lay else [0, 90, 0], profile=rrect(w - 2 * b, h - 2 * b, max(0.01, r - b)), bevel=b, **kw)

    def lathe(d, h, pos, color, mat, prof, **kw):
        return P('Lathe', [d, h, d], pos, color, mat, profile=prof, **kw)

    def disc(x, y, z, d, t, color, mat='SmoothPlastic', axis='y', **kw):
        return P('Cylinder', [t, d, d], [x, y, z], color, mat, rot={'y': [0, 0, 90], 'z': [0, 90, 0], 'x': [0, 0, 0]}[axis], **kw)

    def pic(w, h, pos, img, bg=(250, 246, 236), t=0.02, **kw):
        return P('Block', [w, h, t], pos, list(bg), text={'text': '', 'bg': list(bg), 'image': A + img}, **kw)

    # ------------------------------------------------------------------ a window that can go quiet
    def window(room):
        w, h = 4.4, 4.6
        d = [P('Block', [w + 0.9, h + 0.9, 0.24], [0, 0, 0.02], 'accent'),
             P('Block', [w, h, 0.03], [0, 0, -0.12], [250, 214, 150], text={'text': '', 'bg': [250, 214, 150], 'image': A + room, 'screen': 0.75})]
        for s in (-1, 1):                                                                                    # curtain halves: soft round pleats hanging from rings
            tag = 'curtL' if s < 0 else 'curtR'
            n, half = 9, w / 2 + 0.02
            for k in range(n):
                x = s * (half - (k + 0.5) * half / n)
                zz = -0.21 - 0.05 * (k % 2)
                d.append(P('Lathe', [half / n * 1.5, h - 0.12, 0.13], [x, -0.01 + 0.021 * (k % 3) + (0.01 if s > 0 else 0), zz], 'main', 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.46, 0.0], [0.4, 0.42], [0.46, 0.5], [0, 0.5]], seg=10, tag=tag, pivot=[s * half, 0, 0]))
            d.append(P('Block', [half, 0.16, 0.24], [s * half / 2, -h / 2 + 0.095 + 0.007 * s, -0.24 - 0.002 * s], [250, 244, 230], 'Fabric', tag=tag, pivot=[s * half, 0, 0]))
        for y, hh in ((h / 2 + 0.16, 0.34), (-h / 2 - 0.16, 0.34)):
            d.append(P('Block', [w + 0.72, hh, 0.52], [0, y, -0.2], 'accent'))
        for x in (-w / 2 - 0.18, w / 2 + 0.18):
            d.append(P('Block', [0.36, h, 0.5], [x, 0, -0.2], 'accent'))
        d += [P('Block', [0.14, h, 0.08], [0, 0, -0.4], 'accent'), P('Block', [w, 0.14, 0.075], [0, 0.1, -0.4], 'accent'),
              P('Block', [w, h, 0.02], [0, 0, -0.385], [190, 220, 240], 'Glass', transp=0.86, noShadow=True),
              P('Block', [w + 1.2, 0.26, 0.86], [0, -h / 2 - 0.42, -0.32], 'accent')]
        for s in (-1, 1):                                                                                    # shutters with louvres and a heart cut-out
            x = s * (w / 2 + 0.42 + 0.95)
            d.append(P('Block', [1.8, h + 0.7, 0.2], [x, 0, -0.06], 'belly'))
            for k in range(11):
                d.append(P('Block', [1.4, 0.24, 0.1], [x, -h / 2 + 0.22 + k * 0.34, -0.19], 'belly', rot=[24, 0, 0]))
            d += [P('Ball', [0.34, 0.34, 0.08], [x + q * 0.12, h / 2 - 0.42, -0.19], 'accent') for q in (-1, 1)] + [P('Block', [0.26, 0.26, 0.07], [x, h / 2 - 0.53, -0.19], 'accent', rot=[0, 0, 45])]
        return d
    for k in (1, 2, 3):
        M['hush_window' + ('' if k == 1 else str(k))] = window(f'room{k}.png')

    # ------------------------------------------------------------------ the parlour's big window (origin = the middle of the glass; faces -Z)
    def par_window():
        """limbs: sashL / sashR = two casements on their hinges, cuL / cuR = the curtains hanging from the rod. The view outside stays in the map."""
        w, h, WT = 8.4, 5.6, [252, 250, 244]
        d = [P('Block', [ww, hh, 0.3], [x, y, 0], WT) for x, y, ww, hh in ((0, h / 2 + 0.18, w + 0.72, 0.36), (0, -h / 2 - 0.18, w + 0.72, 0.36), (-w / 2 - 0.18, 0, 0.36, h), (w / 2 + 0.18, 0, 0.36, h))]
        for s in (-1, 1):
            q = dict(tag='sashL' if s < 0 else 'sashR', pivot=[s * (w / 2 - 0.02), 0, -0.05])
            c, sw = s * w / 4, w / 2 - 0.05
            for x, y, ww, hh in ((c, h / 2 - 0.13, sw, 0.22), (c, -h / 2 + 0.13, sw, 0.22), (c - sw / 2 + 0.11, 0, 0.22, h - 0.48), (c + sw / 2 - 0.11, 0, 0.22, h - 0.48), (c, 0.45, sw - 0.44, 0.13), (c, -1.1, sw - 0.44, 0.13), (c, 0, 0.12, h - 0.5)):
                d.append(P('Block', [ww, hh, 0.16 if ww != 0.12 and hh != 0.13 else 0.12], [x, y, -0.05], [168, 112, 66], 'Wood', **q))
            d.append(P('Block', [sw - 0.4, h - 0.4, 0.03], [c, 0, -0.04], [200, 226, 244], 'Glass', transp=0.86, noShadow=True, **q))
            d.append(P('Block', [0.1, 0.5, 0.16], [s * 0.14, -0.3, -0.18], GOLD_, 'Gold', **q))
            for k in range(5):
                x = s * (w / 2 + 1.317 - k * 0.3)
                d.append(P('Lathe', [0.44, h + 2.0, 0.44], [x, -0.187 + 0.013 * k + (0.0065 if s > 0 else 0), -0.55], [226, 74, 84] if k % 2 else [240, 110, 112], 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.4, -0.05], [0.3, 0.0], [0.4, 0.06], [0.46, 0.5], [0, 0.5]], seg=10,
                           tag='cuL' if s < 0 else 'cuR', pivot=[s * (w / 2 + 0.7), h / 2 + 0.8, -0.55]))
            d.append(P('Ball', [0.34] * 3, [s * (w / 2 + 1.75), h / 2 + 0.8, -0.57], GOLD_, 'Gold'))
        d.append(P('Cylinder', [w + 3.4, 0.14, 0.14], [0, h / 2 + 0.8, -0.57], GOLD_, 'Gold'))
        return d
    GOLD_ = [214, 172, 76]
    M['par_window'] = par_window()

    # ------------------------------------------------------------------ the radio
    def radio(on):
        W, H, D = 3.0, 2.0, 1.2
        arch = [[-W / 2, 0], [W / 2, 0]] + [[math.cos(math.radians(a)) * W / 2, 1.15 + math.sin(math.radians(a)) * (H - 1.15)] for a in range(0, 181, 12)]
        WOOD, CR = [120, 56, 34], [246, 232, 200]
        d = [P('Extrude', [D, 1, 1], [0, 0.12, 0], WOOD, 'Shiny', rot=[0, 90, 0], profile=arch, bevel=0.1),
             P('Extrude', [0.12, 1, 1], [0, 0.3, -D / 2 - 0.02], [92, 40, 26], 'Shiny', rot=[0, 90, 0], profile=[[x * 0.86, y * 0.86] for x, y in arch], bevel=0.04)]
        d.append(slab(1.24, 1.2, 0.06, 0.2, [0.62, 0.98, -D / 2 - 0.09], [206, 178, 128], 'Burlap', 0.02))      # speaker cloth + brass bars
        d += [P('Block', [0.06, 1.16, 0.07], [0.62 + (k - 2) * 0.24, 0.98, -D / 2 - 0.12], BRASS, 'Gold') for k in range(5)]
        dial = [255, 222, 150] if on else [120, 104, 78]
        d += [disc(-0.62, 1.1, -D / 2 - 0.1, 1.06, 0.08, BRASS, 'Gold', 'z'), disc(-0.62, 1.1, -D / 2 - 0.13, 0.92, 0.07, dial, 'Neon' if on else 'SmoothPlastic', 'z')]
        for k in range(9):
            a = math.radians(-120 + k * 30)
            d.append(P('Block', [0.035, 0.12, 0.02], [-0.62 + math.sin(a) * 0.37, 1.1 + math.cos(a) * 0.37, -D / 2 - 0.17], [70, 40, 26], rot=[0, 0, -math.degrees(a)]))
        d += [P('Block', [0.04, 0.42, 0.03], [-0.72, 1.24, -D / 2 - 0.18], [206, 40, 40], rot=[0, 0, 34]), P('Ball', [0.1, 0.1, 0.06], [-0.62, 1.1, -D / 2 - 0.18], [70, 40, 26])]
        for x, t in ((-1.0, 'knob'), (-0.24, None)):
            kw = dict(tag=t, pivot=[x, 0.42, -D / 2]) if t else {}
            d += [disc(x, 0.42, -D / 2 - 0.16, 0.36, 0.24, CR, 'Shiny', 'z', **kw), disc(x, 0.42, -D / 2 - 0.09, 0.46, 0.06, BRASS, 'Gold', 'z'), P('Block', [0.05, 0.16, 0.03], [x, 0.5, -D / 2 - 0.29], [120, 56, 34], **kw)]
        d += [P('Block', [0.5, 0.14, 1.0], [x, 0.07, 0], [60, 30, 22], 'Shiny') for x in (-1.05, 1.05)]
        return d
    M['radio_on'], M['radio_off'] = radio(True), radio(False)

    # ------------------------------------------------------------------ the ice cream truck (drives toward -Z, serving window on its +X side)
    def truck():
        PK, CRM, TQ = [255, 168, 196], [255, 248, 236], [70, 190, 200]
        W, L = 6.4, 14.6
        d = [slab(L, 6.6, W, 0.9, [0, 5.3, 1.6], CRM, 'Shiny', 0.3)]
        d[0]['rot'] = [0, 0, 0]
        d[0]['profile'] = [[z, y] for z, y in rrect(L - 3.8, 6.6, 0.9)]
        box = d[0]
        hood = [[-7.3, 1.2], [-7.4, 3.0], [-6.9, 3.9], [-5.6, 4.3], [-4.6, 7.2], [-3.4, 7.9], [-3.4, 1.2]]
        d.append(P('Extrude', [W - 0.3, 1, 1], [0, 0, 0], PK, 'Shiny', profile=hood, bevel=0.22))
        d += [P('Block', [W + 0.06, 1.5, L - 3.9], [0, 2.75, 1.6], PK, 'Shiny'), P('Block', [W + 0.1, 0.22, L - 3.9], [0, 3.6, 1.6], TQ, 'Shiny'), P('Block', [W + 0.02, 0.7, L - 0.6], [0, 1.5, 0.2], [60, 62, 70], 'Metal')]
        d += [P('Block', [W - 1.1, 2.6, 0.1], [0, 5.72, -5.17], [46, 66, 88], 'Shiny', rot=[19, 0, 0])]                               # windscreen, side windows, lights, bumper
        for s in (-1, 1):
            d.append(P('Extrude', [0.08, 1, 1], [s * (W / 2 - 0.13), 0, 0], [46, 66, 88], 'Shiny', profile=[[-5.1, 4.6], [-4.3, 6.8], [-3.5, 7.0], [-3.5, 4.6]], bevel=0.02))
            d += [disc(s * 2.2, 3.0, -7.42, 0.95, 0.24, STEEL, 'Metal', 'z'), disc(s * 2.2, 3.0, -7.52, 0.76, 0.2, [255, 246, 210], 'Neon', 'z'), disc(s * 2.2, 2.0, -7.4, 0.4, 0.2, [255, 170, 60], 'Neon', 'z'), disc(s * 2.6, 3.0, 7.0, 0.7, 0.2, [226, 40, 50], 'Neon', 'z')]
        d += [slab(W + 0.3, 0.7, 0.5, 0.2, [0, 1.3, -7.5], STEEL, 'Metal', 0.12), slab(W + 0.3, 0.7, 0.5, 0.2, [0, 1.3, 7.1], STEEL, 'Metal', 0.12)] + [P('Block', [2.4, 0.09, 0.1], [0, 2.4 + k * 0.24, -7.48], STEEL, 'Metal') for k in range(4)]
        for z in (-5.2, 4.8):
            for s in (-1, 1):
                x = s * (W / 2 - 0.35)
                d += [disc(x + s * 0.12, 1.25, z, 3.0, 0.7, [60, 62, 70], 'SmoothPlastic', 'x'), disc(x + s * 0.3, 1.15, z, 2.3, 0.8, [30, 30, 34], 'SmoothPlastic', 'x'), disc(x + s * 0.68, 1.15, z, 1.35, 0.1, STEEL, 'Metal', 'x'), disc(x + s * 0.74, 1.15, z, 0.6, 0.08, PK, 'Shiny', 'x')]
        for s in (-1, 1):                                                                                                      # both sides alike: hatch, counter, awning, name, menu
            X = s * (W / 2)
            ry = 90 if s < 0 else -90
            d += [P('Block', [0.1, 2.5, 5.0], [X + s * 0.01, 5.9, 0.4], [120, 70, 60]), P('Block', [0.12, 2.1, 4.6], [X + s * 0.02, 5.9, 0.4], [255, 226, 170], 'Neon'), P('Block', [1.1, 0.2, 5.4], [X + s * 0.5, 4.5, 0.4], STEEL, 'Metal')]
            d += [P('Block', [0.2, 0.24, 5.4], [X + s * 0.03, y, 0.4], TQ, 'Shiny') for y in (4.72, 7.1)] + [P('Block', [0.2, 2.6, 0.24], [X + s * 0.03, 5.9, 0.4 + q * 2.6], TQ, 'Shiny') for q in (-1, 1)]
            for k in range(9):                                                                                                 # scalloped awning
                c = PK if k % 2 else WHITE
                z = 0.4 - 2.6 + k * 0.65
                d += [P('Block', [2.0, 0.12, 0.65], [X + s * 0.93, 7.0, z], c, 'Fabric', rot=[0, 0, -s * 24]), disc(X + s * 1.86, 6.5, z, 0.65, 0.1, c, 'Fabric', 'x')]
            for k, c in enumerate(([255, 150, 180], [250, 236, 200], [120, 76, 50])):                                             # little cones on the counter
                z = -1.0 + k * 0.7
                d += [P('Cone', [0.6, 0.36, 0.36], [X + s * 0.55, 4.94, z], [222, 166, 92], 'SmoothPlastic', rot=[0, 0, -90], sides=14, top=0.1), P('Ball', [0.46, 0.44, 0.46], [X + s * 0.55, 5.34, z], c, 'Shiny')]
            d += [pic(4.4, 1.42, [X + s * 0.04, 2.76, 0.6], 'truck.png', rot=[0, ry, 0]), pic(1.7, 2.6, [X + s * 0.05, 5.9, 5.2], 'menu.png', rot=[0, ry, 0])]
        d.append(P('Block', [W - 0.5, 0.3, L - 4.6], [0, 8.65, 1.6], PK, 'Shiny'))
        d += [P('Cone', [3.0, 2.2, 2.2], [0, 10.2, 2.6], [222, 166, 92], 'SmoothPlastic', rot=[0, 0, -90], sides=20, top=0.24)]                                      # the giant cone
        for k in range(5):
            y, r = 9.2 + k * 0.52, 0.42 + k * 0.17
            d.append(P('Torus', [r * 2.05, r * 2.05, r * 2], [0, y, 2.6], [190, 130, 64], rot=[90, 0, 0], tube=0.03))
        for k in range(4):
            r = [1.35, 1.08, 0.76, 0.42][k]
            d.append(P('Torus', [r * 2, r * 2, r * 2.5], [0, 11.8 + k * 0.55, 2.6], [255, 150, 186], 'Shiny', rot=[90 + (4 if k % 2 else -4), 0, 0], tube=0.3 if k < 3 else 0.4))
            d.append(P('Ball', [r * 1.7, 0.9, r * 1.7], [0, 11.8 + k * 0.55, 2.6], [255, 150, 186], 'Shiny'))
        d += [P('Cone', [0.7, 0.7, 0.7], [0, 14.0, 2.6], [255, 150, 186], 'Shiny', rot=[0, 0, 90], sides=18, top=0.05), P('Ball', [0.7, 0.7, 0.7], [0.5, 13.5, 2.3], [214, 26, 50], 'Shiny')]
        for k in range(22):
            a, u = k * 2.4, (k % 7) / 7
            r = 1.36 - 0.7 * u
            d.append(P('Block', [0.3, 0.1, 0.1], [math.cos(a) * r * 1.2, 11.9 + u * 1.5, 2.6 + math.sin(a) * r * 1.2], [[90, 180, 250], [255, 206, 60], [120, 210, 130], [250, 80, 110]][k % 4], 'Shiny', rot=[k * 40, k * 70, k * 30]))
        d += [P('Lathe', [1.5, 1.4, 1.5], [0, 9.4, -2.9], BRASS, 'Gold', rot=[-90, 0, 0], profile=[[0.08, -0.5], [0.12, -0.1], [0.24, 0.24], [0.5, 0.5], [0.46, 0.5], [0.2, 0.22], [0.0, -0.1], [0, -0.5]], double=True), P('Block', [0.4, 0.8, 0.5], [0, 8.95, -2.2], [70, 72, 80], 'Metal')]   # the music horn
        return d
    M['drippy_truck'] = truck()

    # ------------------------------------------------------------------ cakes
    def candle(x, z, y, k, h=0.55, lit=False, s=1.0):
        """a slim wax candle: a coloured stripe wound round it, a softened top, a run of melted wax, a bent black wick, a flame"""
        c = [[238, 128, 150], [126, 178, 226], [244, 204, 110], [150, 204, 150]][k % 4]
        a = k * 2.3
        d = [P('Cylinder', [h, 0.09 * s, 0.09 * s], [x, y + h / 2, z], [252, 246, 234], 'Wax', rot=[0, 0, 90]), P('Ball', [0.094 * s, 0.05, 0.094 * s], [x, y + h, z], [252, 246, 234], 'Wax'),
             P('Helix', [0.088 * s, h - 0.05, 0.1], [x, y + h / 2 - 0.01, z], c, 'Wax', turns=4, tube=0.015 * s, phase=a)]
        d += [seg([x, y + h, z], [x + 0.008, y + h + 0.05, z], 0.011, [46, 38, 34]), seg([x + 0.008, y + h + 0.05, z], [x + 0.026, y + h + 0.085, z], 0.01, [30, 26, 24])]
        if lit:
            d += [P('Ball', [0.042, 0.12, 0.042], [x + math.cos(a) * 0.046, y + h - 0.05, z + math.sin(a) * 0.046], [252, 246, 234], 'Wax'),
                  P('Flame', [0.13 * s, 0.32 * s, 0.13 * s], [x + 0.01, y + h + 0.2, z], [255, 168, 46], 'Neon', noShadow=True), P('Flame', [0.075 * s, 0.19 * s, 0.075 * s], [x + 0.01, y + h + 0.165, z - 0.035], [255, 244, 196], 'Neon', noShadow=True)]
        return d

    # ---- pastry pieces (engine shapes Swirl, Frost, Glaze, Berry, Seeds): y = where the piece sits
    IVORY, CHOC, STRAW = [252, 242, 224], [70, 36, 22], [206, 28, 36]

    def kiss(x, y, z, w=0.34, h=0.3, c=IVORY, k=0):
        return P('Swirl', [w, h, w], [x, y + h / 2 - 0.01, z], c, 'Cream', ribs=8, twist=0.22, rot=[0, k * 37, 0])

    def swirl(x, y, z, w=0.42, h=0.42, c=IVORY, k=0):
        return P('Swirl', [w, h, w], [x, y + h / 2 - 0.01, z], c, 'Cream', ribs=9, twist=0.5, coils=2.6, depth=0.09, rot=[0, k * 53, 0])

    def berry(x, y, z, w=0.36, h=0.42, k=0, tilt=(0, 0)):
        q = dict(rot=[tilt[0], k * 71, tilt[1]], seed=k)
        return [P('Berry', [w, h, w], [x, y + h / 2 - 0.02, z], STRAW, 'Berry', **q), P('Seeds', [w, h, w], [x, y + h / 2 - 0.02, z], [240, 196, 104], 'SmoothPlastic', noShadow=True, **q)]

    def blueberry(x, y, z, w=0.2, k=0):
        return [P('Ball', [w, w * 0.9, w], [x, y + w * 0.43, z], [58, 72, 128], 'Cream'), P('Torus', [w * 0.42, w * 0.42, w * 0.5], [x, y + w * 0.86, z], [38, 46, 88], 'Cream', rot=[90, 0, 0], tube=0.16, seg=12)]

    DOLLOP = [[0, -0.5], [0.5, -0.5], [0.47, -0.25], [0.36, -0.12], [0.4, 0.0], [0.26, 0.12], [0.28, 0.2], [0.12, 0.34], [0, 0.5]]
    PLATE = [[0, -0.5], [0.3, -0.5], [0.34, -0.2], [0.48, 0.4], [0.5, 0.5], [0.47, 0.5], [0.32, 0.0], [0, -0.05]]
    TIER = [[0, -0.5], [0.49, -0.5], [0.5, -0.46], [0.5, 0.4], [0.48, 0.47], [0.44, 0.5], [0, 0.5]]

    def drips(r, y, n, c, seed):
        rr = random.Random(seed)
        out = []
        for k in range(n):
            a = k * 2 * math.pi / n
            ln = rr.uniform(0.16, 0.42)
            x, z = math.cos(a) * (r + 0.01), math.sin(a) * (r + 0.01)
            out += [seg([x, y, z], [x, y - ln, z], 0.07, c, 'Shiny'), P('Ball', [0.17, 0.2, 0.17], [x, y - ln, z], c, 'Shiny')]
        return out

    def cake(n, lit):
        """a hand-made two-tier cake: combed ivory buttercream under running chocolate, strawberries and cream on the ledge, a blue tier with REN piped on it"""
        BL = [150, 200, 232]
        d = [lathe(1.5, 0.9, [0, 0.45, 0], WHITE, 'Shiny', [[0, -0.5], [0.5, -0.5], [0.44, -0.36], [0.12, -0.2], [0.1, 0.2], [0.3, 0.5], [0, 0.5]]), lathe(4.3, 0.24, [0, 0.98, 0], WHITE, 'Shiny', PLATE)]     # a porcelain stand
        d += [P('Frost', [3.3, 1.15, 3.3], [0, 1.6, 0], IVORY, 'Cream', seed=2, comb=0.011), P('Frost', [2.2, 0.93, 2.2], [0, 2.62, 0], BL, 'Cream', seed=5, comb=0.007)]
        d.append(P('Glaze', [3.32, 0.62, 3.32], [0, 2.17, 0], CHOC, 'Ganache', drips=17, seed=4))
        for k in range(28):                                                                                                    # a piped border round the foot
            a = k * math.pi / 14
            d.append(kiss(math.cos(a) * 1.74, 1.05, math.sin(a) * 1.74, 0.38, 0.3, k=k))
        for k in range(16):                                                                                                    # the ledge: strawberries, cream, blueberries (low ones in front, under the name)
            a = k * math.pi / 8 + math.pi / 16
            x, z = math.cos(a) * 1.38, math.sin(a) * 1.38
            front = math.sin(a) < -0.62
            d += blueberry(x, 2.21, z, 0.2, k) if front and k % 2 else [kiss(x, 2.21, z, 0.26, 0.17, k=k)] if front else berry(x, 2.21, z, 0.38, 0.42, k, (6 * math.sin(k), 6 * math.cos(k))) if k % 2 else [swirl(x, 2.21, z, 0.44, 0.38, k=k)]
        for k in range(20):                                                                                                    # the foot and the rim of the blue tier
            a = k * math.pi / 10
            d.append(P('Ball', [0.13, 0.12, 0.13], [math.cos(a) * 1.12, 2.26, math.sin(a) * 1.12], IVORY, 'Cream'))
        for k in range(14):
            a = k * math.pi / 7
            d.append(swirl(math.cos(a) * 0.9, 3.07, math.sin(a) * 0.9, 0.36, 0.3, k=k))
        for k in range(3):
            a = k * 2 * math.pi / 3 + 0.5
            d += berry(math.cos(a) * 0.2, 3.08, math.sin(a) * 0.2, 0.34, 0.4, k + 20, (10 * math.sin(a), -10 * math.cos(a)))
        for k in range(5):
            a = k * 2 * math.pi / 5
            d += blueberry(math.cos(a) * 0.38, 3.08, math.sin(a) * 0.38, 0.17, k)
        for k in range(44):                                                                                                    # sugar pearls pressed into the buttercream
            a, y = k * 2.4, 1.36 + (k * 0.37) % 0.34
            w = 0.045 + 0.02 * (k % 3)
            d.append(P('Ball', [w, w, w], [math.cos(a) * 1.655, y, math.sin(a) * 1.655], [[255, 252, 244], [232, 196, 120], [240, 170, 186]][k % 3], 'Shiny'))
        x0 = 0.62                                                                                                              # "REN" piped in raspberry icing on the front of the top tier
        zf = lambda x: -math.sqrt(1.135 ** 2 - x * x)
        for ch, st in (('R', [[(0, 0), (0, .5), (.14, .5), (.23, .46), (.27, .38), (.23, .3), (.14, .26), (0, .26)], [(.1, .26), (.27, 0)]]), ('E', [[(.24, .5), (0, .5), (0, 0), (.24, 0)], [(0, .26), (.2, .26)]]), ('N', [[(0, 0), (0, .5), (.27, 0), (.27, .5)]])):
            for s in st:
                pts = [[x0 - x, 2.45 + y, zf(x0 - x)] for x, y in s]
                d += tube(pts, 0.046, [186, 24, 62], 'Cream') + [P('Ball', [0.092] * 3, q, [186, 24, 62], 'Cream') for q in (pts[0], pts[-1])]
            x0 -= 0.46
        for k in range(n):
            a = -math.pi / 2 + (k + 0.5) * 2 * math.pi / n
            d += candle(math.cos(a) * 0.62, math.sin(a) * 0.62, 3.09, k, lit=lit)
        return d
    for n in (11, 12):
        M[f'cake_{n}'], M[f'cake_{n}_lit'] = cake(n, False), cake(n, True)

    def twin_cake():
        PK, YL = [236, 112, 134], [252, 230, 158]                                                                          # lemon buttercream under strawberry glaze
        d = [lathe(3.0, 0.2, [0, 0.1, 0], WHITE, 'Shiny', PLATE), P('Frost', [2.3, 1.1, 2.3], [0, 0.72, 0], YL, 'Cream', seed=3, comb=0.008), P('Glaze', [2.31, 0.6, 2.31], [0, 1.265, 0], PK, 'Ganache', drips=13, seed=9)]
        d += [kiss(math.cos(k * math.pi / 11) * 1.22, 0.16, math.sin(k * math.pi / 11) * 1.22, 0.33, 0.27, k=k) for k in range(22)]
        for k in range(12):
            a = k * math.pi / 6
            d += berry(math.cos(a) * 0.88, 1.31, math.sin(a) * 0.88, 0.33, 0.38, k, (5 * math.sin(k), 5 * math.cos(k))) if k % 2 else [swirl(math.cos(a) * 0.88, 1.31, math.sin(a) * 0.88, 0.42, 0.38, k=k)]
        for k in range(26):                                                                                                    # sprinkles on the glaze
            a, r = k * 2.4, 0.18 + 0.09 * (k % 6)
            d.append(P('Cylinder', [0.1, 0.03, 0.03], [math.cos(a) * r, 1.33, math.sin(a) * r], [[255, 250, 240], [250, 206, 90], [130, 190, 235], [150, 210, 150]][k % 4], 'Shiny', rot=[0, k * 50, 0]))
        nine = [(math.cos(math.radians(t)) * 0.3, 0.72 + math.sin(math.radians(t)) * 0.28) for t in range(0, 361, 24)] + [(0.31, 0.55), (0.27, 0.35), (0.18, 0.17), (0.04, 0.02)]      # a big "9" candle
        d += tube([[-x, 1.42 + y, 0] for x, y in nine], 0.1, [112, 172, 226], 'Wax') + [seg([0, 2.4, 0], [0, 2.56, 0], 0.02, [40, 34, 30]), P('Flame', [0.24, 0.46, 0.24], [0, 2.76, 0], [255, 176, 50], 'Neon', noShadow=True), P('Flame', [0.12, 0.24, 0.12], [0, 2.7, -0.08], [255, 246, 200], 'Neon', noShadow=True)]
        return d
    M['twin_cake'] = twin_cake()
    M['cupcake'] = [P('Lathe', [0.9, 0.5, 0.9], [0, 0.25, 0], [90, 170, 230] if k % 2 else [240, 246, 250], 'Shiny', profile=[[0.0, -0.5], [0.34, -0.5], [0.5, 0.5], [0, 0.5]], phi=[k * 20, 20], seg=2, double=True) for k in range(18)] + \
        [P('Swirl', [1.06, 0.86, 1.06], [0, 0.93, 0], IVORY, 'Cream', ribs=9, twist=0.6, coils=3.2, depth=0.08)] + \
        [P('Cylinder', [0.09, 0.028, 0.028], [math.cos(k * 2.4) * (0.5 - 0.026 * k), 0.66 + 0.036 * k, math.sin(k * 2.4) * (0.5 - 0.026 * k)], [[236, 112, 134], [250, 206, 90], [130, 190, 235]][k % 3], 'Shiny', rot=[k * 40, k * 70, 30]) for k in range(14)]

    # ------------------------------------------------------------------ medicine
    def syrup():
        AM = [122, 48, 14]
        d = [lathe(1.3, 2.2, [0, 1.1, 0], AM, 'Shiny', [[0, -0.5], [0.46, -0.5], [0.5, -0.46], [0.5, 0.16], [0.44, 0.26], [0.2, 0.36], [0.2, 0.5], [0, 0.5]], transp=0.06),
             lathe(0.62, 0.42, [0, 2.36, 0], WHITE, 'Shiny', TIER)] + [P('Block', [0.04, 0.36, 0.05], [math.cos(k * math.pi / 8) * 0.31, 2.35, math.sin(k * math.pi / 8) * 0.31], [226, 226, 230], rot=[0, -math.degrees(k * math.pi / 8), 0]) for k in range(16)]
        d.append(slab(1.12, 1.2, 0.06, 0.08, [0, 0.82, -0.655], [252, 244, 224], 'SmoothPlastic', 0.02))
        d.append(pic(1.04, 1.13, [0, 0.82, -0.692], 'syrup.png', (252, 244, 224)))
        d += [P('Ball', [0.2, 0.24, 0.06], [0.34, 1.5, -0.6], [160, 70, 24], 'Shiny')]
        return d
    M['syrup_bottle'] = syrup()
    M['syrup_spoon'] = [seg([0, 0, 0.5], [0, 0.06, -0.5], 0.05, STEEL, 'Metal'), P('Ball', [0.18, 0.08, 0.3], [0, 0, 0.6], STEEL, 'Metal'),
                        P('Lathe', [0.62, 0.2, 0.84], [0, 0.04, -0.86], STEEL, 'Metal', profile=[[0, -0.5], [0.3, -0.4], [0.46, 0.0], [0.5, 0.5], [0.45, 0.5], [0.3, -0.1], [0, -0.26]], double=True), P('Ball', [0.54, 0.14, 0.74], [0, 0.11, -0.86], [170, 24, 44], 'Shiny')]
    M['bill5'] = [P('Block', [1.5, 0.02, 0.65], [0, 0, 0], [196, 216, 178]), P('Block', [1.5, 0.65, 0.012], [0, 0.014, 0], [196, 216, 178], rot=[90, 0, 0], text={'text': '', 'bg': [196, 216, 178], 'image': A + 'bill5.png'}), P('Block', [1.5, 0.65, 0.012], [0, -0.014, 0], [196, 216, 178], rot=[-90, 0, 0], text={'text': '', 'bg': [196, 216, 178], 'image': A + 'bill5.png'})]

    # ------------------------------------------------------------------ a leather suitcase with straps, corners and stickers
    def suitcase():
        LE, DKL = [164, 104, 56], [104, 60, 32]
        d = [slab(3.4, 2.3, 1.0, 0.3, [0, 1.25, 0], LE, 'Shiny', 0.12), slab(3.44, 2.34, 0.08, 0.3, [0, 1.25, 0], DKL, 'Shiny', 0.02)]
        for x in (-0.95, 0.95):
            d += [slab(0.3, 2.4, 1.1, 0.06, [x, 1.25, 0], DKL, 'Shiny', 0.04), P('Block', [0.42, 0.36, 0.1], [x, 1.9, -0.56], BRASS, 'Gold'), P('Block', [0.24, 0.18, 0.12], [x, 1.9, -0.57], DKL)]
        for sx in (-1, 1):
            for sy in (-1, 1):
                d.append(P('Ball', [0.62, 0.62, 1.14], [sx * 1.48, 1.25 + sy * 0.93, 0], DKL, 'Shiny'))
        d += [P('Torus', [1.1, 0.8, 1.0], [0, 2.36, 0], DKL, 'Shiny', tube=0.09, arc=180), P('Block', [0.2, 0.18, 0.3], [-0.5, 2.44, 0], BRASS, 'Gold'), P('Block', [0.2, 0.18, 0.3], [0.5, 2.44, 0], BRASS, 'Gold')]
        d += [disc(0.0, 1.5, -0.51, 0.8, 0.04, [70, 160, 200], axis='z'), disc(0.0, 1.5, -0.53, 0.56, 0.05, [250, 240, 210], axis='z'), P('Block', [0.7, 0.44, 0.03], [0.1, 0.72, -0.51], [220, 70, 60], rot=[0, 0, 12]), P('Block', [0.56, 0.3, 0.035], [0.1, 0.72, -0.515], [250, 226, 120], rot=[0, 0, 12])]
        return d
    M['suitcase'] = suitcase()

    # ------------------------------------------------------------------ the garden hose
    GRN = [52, 160, 84]

    def reel():
        d = [P('Block', [0.3, 3.2, 0.3], [x, 1.6, 0.0], [120, 84, 56], 'Wood') for x in (-1.0, 1.0)] + [P('Block', [2.4, 0.2, 1.4], [0, 0.1, 0], [120, 84, 56], 'Wood')]
        d += [disc(x, 2.0, 0, 2.7, 0.12, [226, 74, 66], 'Shiny', 'x') for x in (-0.72, 0.72)] + [disc(0, 2.0, 0, 1.2, 1.4, [226, 74, 66], 'Shiny', 'x')]
        for ly in range(3):
            for k in range(6 - ly):
                r = 0.72 + ly * 0.17
                d.append(P('Torus', [r * 2, r * 2, r * 2.0], [-0.52 + k * 0.2 + ly * 0.1, 2.0, 0], GRN, 'Shiny', rot=[0, 90, 0], tube=0.1 / r / 1.0 * 0.5, seg=36))
        d += [seg([0.72, 2.0, 0], [1.4, 2.0, 0], 0.07, STEEL, 'Metal'), seg([1.4, 2.0, 0], [1.4, 1.4, 0], 0.07, STEEL, 'Metal'), seg([1.4, 1.4, 0], [1.8, 1.4, 0], 0.11, [40, 40, 46])]
        pts = [[0.5, 1.0, -0.62], [0.5, 0.5, -0.95], [0.4, 0.12, -1.4], [0.0, 0.12, -2.0], [-0.8, 0.12, -2.3], [-1.6, 0.12, -2.0]]
        return d + tube(pts, 0.1, GRN, 'Shiny')
    M['hose_reel'] = reel()

    def gun():
        d = [seg([0, 0.12, 0.1], [0, 0.34, -0.9], 0.15, [250, 190, 40], 'Shiny'), seg([0, 0.12, 0.12], [0, -0.7, 0.36], 0.14, [250, 190, 40], 'Shiny'), P('Lathe', [0.5, 0.5, 0.5], [0, 0.39, -1.12], [40, 42, 50], 'Shiny', rot=[-78, 0, 0], profile=[[0, -0.5], [0.34, -0.5], [0.36, 0.0], [0.5, 0.3], [0.5, 0.5], [0.42, 0.5], [0, 0.4]]),
             seg([0, -0.05, -0.26], [0, -0.52, 0.02], 0.05, [226, 60, 60], 'Shiny'), seg([0, -0.7, 0.36], [0, -0.92, 0.42], 0.18, BRASS, 'Gold')]
        return d + tube([[0, -0.9, 0.42], [0, -1.6, 0.5], [0.1, -2.3, 0.9], [0.3, -2.7, 1.6]], 0.1, GRN, 'Shiny')
    M['hose_gun'] = gun()

    def jet():
        """a thick jet of water: a glassy arcing core, a frayed sheath and flying drops, white where it breaks up"""
        L, kw = 9.0, dict(tag='jet', pivot=[0, 0, 0])
        y = lambda u: 0.9 * u - 1.5 * u * u
        d = []
        for q, (r0, r1, c, t) in enumerate(((0.07, 0.26, [196, 230, 250], 0.12), (0.12, 0.44, [150, 206, 240], 0.55))):
            for k in range(14):
                u, v = k / 14, (k + 1) / 14
                d.append(seg([0, y(u) * 1.4, -u * L], [0, y(v) * 1.4, -v * L], r0 + (r1 - r0) * u, c, 'Glass', transp=t, noShadow=True, **kw))
        rr = random.Random(4)
        for k in range(90):
            u = rr.random() ** 0.7
            s = rr.uniform(0.07, 0.2) * (0.6 + u)
            sp = 0.1 + 0.85 * u * u
            a = rr.random() * 6.28
            d.append(P('Ball', [s, s, s * 2.0], [math.cos(a) * sp * rr.random(), y(u) * 1.4 + math.sin(a) * sp * rr.random(), -u * L], [236, 248, 255], 'Shiny', transp=0.1, noShadow=True, **kw))
        return d
    M['water_jet'] = jet()

    # ------------------------------------------------------------------ the parrot (scarlet macaw)
    def parrot(open_, santa=False):
        RED, YEL, BLU, FACE, BK = [222, 40, 40], [250, 200, 50], [34, 98, 206], [250, 240, 230], [34, 32, 38]
        hp = [0, 1.62, 0]
        H, WL, WR = dict(tag='head', pivot=hp), dict(tag='wingL', pivot=[-0.36, 1.46, 0]), dict(tag='wingR', pivot=[0.36, 1.46, 0])
        d = [P('Lathe', [1.0, 1.7, 0.98], [0, 0.98, 0.04], RED, 'SmoothPlastic', rot=[12, 0, 0], profile=[[0, -0.5], [0.2, -0.46], [0.4, -0.24], [0.5, 0.08], [0.46, 0.26], [0.36, 0.4], [0.2, 0.49], [0, 0.5]]), P('Ball', [0.72, 0.8, 0.76], [0, 1.62, 0.04], RED)]
        for k in range(26):                                                                                                    # breast feathers in rows
            r, c = divmod(k, 5)
            x = (c - 2 + (r % 2) * 0.5) * 0.17
            d.append(P('Ball', [0.24, 0.3, 0.07], [x, 0.62 + r * 0.19, -0.35 - 0.1 * math.cos(x * 2.4) + (r - 2.5) ** 2 * 0.014], [232, 58, 50] if k % 2 else [212, 34, 38], rot=[14, 0, 0]))
        for s, kw in ((-1, WL), (1, WR)):                                                                                      # folded wings: red shoulder, yellow band, blue flight feathers
            d.append(P('Ball', [0.24, 0.7, 0.74], [s * 0.46, 1.26, 0.1], RED, rot=[14, 0, 0], **kw))
            for j, (c, n, y0, ln) in enumerate(((YEL, 4, 1.06, 0.5), (BLU, 5, 0.86, 1.0))):
                for k in range(n):
                    d.append(P('Ball', [0.13, ln, 0.2], [s * (0.47 + 0.02 * j), y0 - ln * 0.3 - 0.02 * k, -0.12 + k * 0.13 + 0.1 * j], c if (k + j) % 2 else [min(255, q + 24) for q in c], rot=[20 + k * 3, 0, 0], **kw))
        for k, (x, c, ln) in enumerate(((-0.14, RED, 1.9), (0.14, RED, 1.9), (0, BLU, 2.3), (-0.07, [240, 90, 50], 1.6), (0.07, [240, 90, 50], 1.6))):
            d.append(P('Ball', [0.17, ln, 0.07], [x, 0.42 - ln * 0.36, 0.42 + ln * 0.16 + k * 0.012], c, rot=[-18, 0, 0]))
        d += [P('Ball', [0.86, 0.84, 0.88], [0, 1.95, -0.05], RED, **H)] + [P('Ball', [0.2, 0.42, 0.44], [s * 0.36, 1.95, -0.2], FACE, **H) for s in (-1, 1)]
        for s in (-1, 1):
            d += [P('Ball', [0.1, 0.2, 0.2], [s * 0.45, 2.02, -0.24], [255, 214, 70], 'Shiny', **H), P('Ball', [0.08, 0.13, 0.13], [s * 0.475, 2.02, -0.255], BK, 'Shiny', **H), P('Ball', [0.04, 0.05, 0.05], [s * 0.5, 2.06, -0.29], WHITE, 'Neon', **H)]
            d += [P('Block', [0.03, 0.02, 0.2], [s * 0.452, 1.86 - q * 0.06, -0.24], [200, 60, 60], **H) for q in range(3)]
        up = -14 if open_ else 0
        beak = [[0.0, 0.17], [-0.12, 0.17], [-0.24, 0.1], [-0.33, -0.03], [-0.36, -0.2], [-0.33, -0.36], [-0.27, -0.24], [-0.18, -0.13], [0.0, -0.1]]
        d.append(P('Extrude', [0.27, 1, 1], [0, 1.93, -0.4], [244, 226, 196], 'Shiny', profile=beak, bevel=0.07, rot=[-up, 0, 0], **H))
        low = [[0.0, -0.04], [-0.14, -0.05], [-0.22, -0.11], [-0.12, -0.2], [0.0, -0.18]]
        d.append(P('Extrude', [0.22, 1, 1], [0, 1.86 - (0.1 if open_ else 0), -0.4], BK, 'Shiny', profile=low, bevel=0.05, rot=[-24 if open_ else 0, 0, 0], **H))
        if open_:
            d.append(P('Ball', [0.15, 0.08, 0.3], [0, 1.82, -0.5], [230, 110, 120], 'Shiny', rot=[-20, 0, 0], **H))
        for k, (a, ln) in enumerate(((-16, 0.42), (6, 0.5), (28, 0.44))):                                                       # crest
            if not santa:
                d.append(P('Ball', [0.14, ln, 0.12], [(k - 1) * 0.08, 2.38, 0.06 + k * 0.1], RED if k != 1 else [240, 90, 50], rot=[a, 0, (k - 1) * 10], **H))
        for s in (-1, 1):
            d += [seg([s * 0.18, 0.34, -0.02], [s * 0.18, 0.08, -0.06], 0.05, [70, 66, 72])] + [P('Ball', [0.09, 0.12, 0.3], [s * 0.18 + q * 0.08, 0.04, -0.12], [70, 66, 72], 'Shiny', rot=[18, -q * 14, 0]) for q in (-1, 0, 1)]
        if santa:
            d += [P('Torus', [0.8, 0.8, 0.9], [0, 2.26, 0.02], [250, 250, 252], 'Snow', rot=[96, 0, 0], tube=0.12, **H), P('Lathe', [0.76, 0.6, 0.76], [0, 2.52, 0.05], [206, 26, 38], 'Fabric', rot=[8, 0, 0], profile=[[0, -0.5], [0.5, -0.5], [0.36, 0.1], [0.2, 0.5], [0, 0.5]], **H)]
            d += tube([[0, 2.78, 0.1], [0.12, 2.94, 0.18], [0.32, 2.92, 0.22], [0.46, 2.74, 0.2]], 0.1, [206, 26, 38], 'Fabric', **H) + [P('Ball', [0.27, 0.27, 0.27], [0.5, 2.64, 0.2], [250, 250, 252], 'Snow', **H)]
        return d
    for s in ('', '_santa'):
        M['parrot' + s], M['parrot_open' + s] = parrot(False, bool(s)), parrot(True, bool(s))
    M['perch'] = [lathe(2.2, 0.4, [0, 0.2, 0], [150, 98, 56], 'Wood', [[0, -0.5], [0.5, -0.5], [0.5, -0.2], [0.36, 0.2], [0.12, 0.5], [0, 0.5]]), seg([0, 0.3, 0], [0, 4.2, 0], 0.11, [172, 116, 68], 'Wood'), seg([-1.4, 4.1, 0], [1.4, 4.1, 0], 0.11, [172, 116, 68], 'Wood')] + \
        [P('Ball', [0.34] * 3, [x, 4.1, 0], BRASS, 'Gold') for x in (-1.45, 1.45)] + [lathe(0.62, 0.4, [x, 4.42, 0], STEEL, 'Metal', [[0, -0.5], [0.36, -0.5], [0.5, 0.5], [0.45, 0.5], [0.32, -0.36], [0, -0.36]], double=True) for x in (-1.1, 1.1)] + \
        [P('Ball', [0.12, 0.08, 0.16], [1.1 + math.cos(k * 2.4) * 0.15 * (k % 3) / 1.4, 4.6, math.sin(k * 2.4) * 0.15 * (k % 3) / 1.4], [[230, 190, 110], [90, 70, 50], [240, 226, 190]][k % 3], rot=[0, k * 40, 0]) for k in range(14)] + [P('Ball', [0.46, 0.05, 0.46], [-1.1, 4.56, 0], [150, 210, 240], 'Shiny')] + \
        [P('Torus', [0.24, 0.24, 0.24], [0.62, 3.9 - k * 0.2, 0], BRASS, 'Gold', rot=[0, 90 * (k % 2), 0], tube=0.12, seg=16) for k in range(3)] + [lathe(0.4, 0.4, [0.62, 3.2, 0], [250, 200, 50], 'Shiny', [[0, 0.5], [0.16, 0.44], [0.3, 0.2], [0.36, -0.2], [0.5, -0.5], [0, -0.5]])]

    # ------------------------------------------------------------------ Mrs. Duffy's calendar and the promise behind it
    def cal():
        kw = dict(tag='page', pivot=[0, 0, 0])
        d = [disc(0, 0, -0.1, 0.09, 0.26, STEEL, 'Metal', 'z'), disc(0, 0, -0.23, 0.2, 0.05, STEEL, 'Metal', 'z')]
        d += [P('Torus', [0.3, 0.3, 0.3], [0, -0.13, -0.12], STEEL, 'Metal', tube=0.1, **kw), P('Block', [2.9, 4.72, 0.05], [0, -2.66, -0.1], [236, 230, 216], **kw), P('Block', [2.94, 2.72, 0.05], [0, -3.7, -0.13], [252, 250, 244], **kw)]
        d += [pic(2.84, 1.92, [0, -1.3, -0.135], 'calendar_pic.png', **kw), pic(2.7, 2.7, [0, -3.68, -0.165], 'calendar.png', (252, 250, 244), **kw)]
        d += [P('Torus', [0.15, 0.24, 0.15], [-1.3 + k * 0.1625, -2.3, -0.14], [40, 40, 46], 'Shiny', rot=[0, 90, 0], tube=0.13, seg=14, **kw) for k in range(17)]
        return d
    M['duffy_calendar'] = cal()

    def note(w, h, img, tape):
        """one sheet of old paper: gently curled corners, fold shadows, yellowed tape"""
        prof = [[0.05, h / 2], [0.0, h / 2 - 0.3], [-0.02, h / 6], [0.015, h / 6 - 0.04], [-0.01, 0], [0.015, -h / 6], [-0.015, -h / 6 - 0.04], [0.0, -h / 2 + 0.34], [0.07, -h / 2]]
        d = [P('Block', [w, h, 0.02], [0, 0, 0], [226, 196, 122]), pic(w, h, [0, 0, -0.018], img, (240, 214, 142))]
        d += [P('Block', [0.22, 0.24, 0.05], [s * (w / 2 - 0.04), q * (h / 2 - 0.04), -0.02], [214, 178, 104], rot=[q * 24, s * -26, 0]) for s, q in ((1, -1), (-1, 1))]
        if tape:
            d += [P('Block', [0.62, 0.26, 0.012], [s * (w / 2 - 0.12), h / 2 - 0.1, -0.036], [236, 222, 160], rot=[0, 0, -s * 40], transp=0.25) for s in (-1, 1)]
        return d
    M['promise'], M['promise_small'] = note(2.4, 3.12, 'promise.png', True), note(1.3, 1.69, 'promise.png', False)
    M['clipboard'] = [slab(1.5, 2.1, 0.09, 0.1, [0, 0, 0.05], [150, 98, 56], 'Wood', 0.03), pic(1.3, 1.69, [0, -0.08, -0.012], 'promise_blank.png', (240, 214, 142)), slab(0.7, 0.26, 0.12, 0.08, [0, 0.92, -0.03], STEEL, 'Metal', 0.04), seg([-0.18, 0.98, -0.1], [0.18, 0.98, -0.1], 0.05, STEEL, 'Metal'),
                      seg([0.46, -0.78, -0.06], [-0.24, -0.6, -0.06], 0.045, [250, 200, 50], 'Shiny'), P('Cone', [0.14, 0.09, 0.09], [0.53, -0.798, -0.06], [236, 206, 160], rot=axis_rot([0.7, -0.18, 0]), sides=8, top=0.15)]

    # ------------------------------------------------------------------ Otis's things
    M['walking_cane'] = [seg([0, 0, 0], [0, -2.75, 0], 0.085, [92, 48, 26], 'Shiny'), seg([0, -0.2, 0], [0, -0.42, 0], 0.115, BRASS, 'Gold'), seg([0, -2.6, 0], [0, -2.86, 0], 0.11, [40, 38, 40])] + \
        tube([[0, 0, 0.0], [0, 0.12, -0.05], [0, 0.2, -0.2], [0, 0.22, -0.42], [0, 0.16, -0.62], [0, 0.06, -0.72]], 0.1, [116, 62, 32], 'Shiny') + [P('Ball', [0.24, 0.24, 0.2], [0, 0.04, -0.74], BRASS, 'Gold')]

    def bag(open_):
        LE, DKL = [84, 48, 32], [54, 30, 22]
        body = [[-0.85, 0], [0.85, 0], [0.95, 0.25], [0.86, 1.1], [0.4, 1.62], [-0.4, 1.62], [-0.86, 1.1], [-0.95, 0.25]]
        d = [P('Extrude', [2.9, 1, 1], [0, 0.1, 0], LE, 'Shiny', profile=body if not open_ else [[z, min(y, 1.34)] for z, y in body], bevel=0.12), P('Block', [2.7, 0.1, 1.6], [0, 0.07, 0], DKL)]
        for x in (-1.0, 1.0):
            d.append(P('Extrude', [0.24, 1, 1], [x, 0.1, 0], DKL, 'Shiny', profile=[[z * 1.03, min(y, 1.62 if not open_ else 1.34) * 1.015] for z, y in body], bevel=0.05))
        if open_:
            d += [P('Block', [2.5, 0.08, 1.15], [0, 1.55, 0], [150, 40, 46], 'Fabric')]
            for s in (-1, 1):                                                                                                  # the brass-framed jaws, swung wide
                d += [P('Block', [2.8, 0.7, 0.12], [0, 1.72, s * 0.78], LE, 'Shiny', rot=[s * 34, 0, 0]), P('Block', [2.9, 0.13, 0.16], [0, 2.02, s * 0.98], BRASS, 'Gold')]
            for k, (x, c, h) in enumerate(((-0.8, [122, 48, 14], 0.7), (-0.4, [90, 150, 110], 0.6), (0.9, WHITE, 0.6))):          # what a doctor carries: bottles, a roll of bandage
                d += [lathe(0.34, h, [x, 1.6 + h / 2 - 0.1, 0.2], c, 'Shiny', TIER), lathe(0.18, 0.16, [x, 1.62 + h, 0.2], [60, 60, 66], 'Shiny', TIER)]
        else:
            d += [P('Block', [2.94, 0.16, 0.36], [0, 1.78, 0], BRASS, 'Gold'), slab(0.42, 0.34, 0.5, 0.08, [0, 1.66, 0], BRASS, 'Gold', 0.04)]
        d += [P('Torus', [1.3, 1.0, 1.1], [0, (1.8 if not open_ else 1.96), z], DKL, 'Shiny', rot=[0 if not open_ else (-50 if z < 0 else 50), 0, 0], tube=0.075, arc=180) for z in ((0,) if not open_ else (-1.02, 1.02))]
        d += [P('Block', [1.24, 0.82, 0.05], [0, 0.76, -1.085], [246, 240, 226], rot=[6, 0, 0], text={'text': '', 'bg': [246, 240, 226], 'image': A + 'doctor.png'}), P('Block', [1.34, 0.92, 0.04], [0, 0.76, -1.062], BRASS, 'Gold', rot=[6, 0, 0])]
        return d
    M['doctor_bag'], M['doctor_bag_open'] = bag(False), bag(True)

    def bottle(kind):
        """the cure: a tiny round flask, glowing blue liquid with bubbles, a cork, a paper tag with a heart"""
        G = [[0, -0.5], [0.3, -0.5], [0.44, -0.4], [0.5, -0.22], [0.44, -0.02], [0.24, 0.12], [0.15, 0.2], [0.15, 0.42], [0.2, 0.46], [0.2, 0.5], [0.12, 0.5], [0.12, 0.2], [0, 0.2]]
        d = [lathe(0.9, 1.3, [0, 0.65, 0], [206, 232, 250], 'Glass', G, transp=0.62, noShadow=True)]
        if kind != 'empty':
            d += [lathe(0.8, 0.62, [0, 0.37, 0], [40, 130, 255], 'Neon', [[0, -0.5], [0.32, -0.5], [0.46, -0.24], [0.5, 0.1], [0.44, 0.5], [0, 0.5]]), P('Ball', [0.68, 0.06, 0.68], [0, 0.68, 0], [150, 214, 255], 'Neon')]
            d += [P('Ball', [q, q, q], [math.cos(k * 2.4) * 0.3, 0.16 + k * 0.06, math.sin(k * 2.4) * 0.3 - 0.06], [226, 246, 255], 'Neon') for k, q in enumerate((0.1, 0.07, 0.12, 0.06, 0.09, 0.07, 0.1, 0.06))]
        if kind == 'shut':
            d += [lathe(0.27, 0.32, [0, 1.36, 0], [196, 148, 96], 'Burlap', [[0, -0.5], [0.4, -0.5], [0.5, 0.4], [0.46, 0.5], [0, 0.5]])]
        d += [P('Torus', [0.34, 0.34, 0.34], [0, 0.98, 0], [230, 190, 110], 'Fabric', rot=[90, 0, 0], tube=0.1, seg=24), seg([0.1, 0.96, -0.16], [0.26, 0.78, -0.4], 0.018, [230, 190, 110]),
              slab(0.36, 0.44, 0.03, 0.05, [0.28, 0.56, -0.46], [250, 240, 214], 'SmoothPlastic', 0.01), P('Ball', [0.1, 0.1, 0.03], [0.25, 0.6, -0.48], [220, 40, 60]), P('Ball', [0.1, 0.1, 0.03], [0.32, 0.6, -0.48], [220, 40, 60]), P('Block', [0.09, 0.09, 0.026], [0.285, 0.555, -0.48], [220, 40, 60], rot=[0, 0, 45])]
        return d
    M['blue_bottle'], M['blue_bottle_open'], M['blue_bottle_empty'] = bottle('shut'), bottle('open'), bottle('empty')
    M['cork12'] = [lathe(0.27, 0.32, [0, 0.16, 0], [196, 148, 96], 'Burlap', [[0, -0.5], [0.4, -0.5], [0.5, 0.4], [0.46, 0.5], [0, 0.5]])]

    # ------------------------------------------------------------------ singing to yourself: a hairbrush microphone, and notes in the air
    M['hairbrush'] = tube([[0, -0.6, 0], [0, 0.0, 0], [0, 0.45, 0]], 0.1, [226, 74, 120], 'Shiny') + [P('Ball', [0.24, 0.28, 0.24], [0, -0.66, 0], [226, 74, 120], 'Shiny'), slab(0.78, 1.1, 0.2, 0.34, [0, 1.0, 0.02], [226, 74, 120], 'Shiny', 0.08), slab(0.6, 0.92, 0.1, 0.27, [0, 1.0, -0.12], [40, 40, 46], 'SmoothPlastic', 0.04)] + \
        [P('Cylinder', [0.2, 0.03, 0.03], [(c - 2) * 0.11 + (r % 2) * 0.05, 0.66 + r * 0.11, -0.25], [250, 240, 214], rot=[0, 90, 0]) for r in range(7) for c in range(5) if abs((c - 2) * 0.11 + (r % 2) * 0.05) < 0.25 - abs(r - 3) * 0.018]

    def mnote(two):
        kw = dict(noShadow=True)
        c, m = 'main', 'Neon'
        if not two:
            return [P('Ball', [0.62, 0.46, 0.24], [0, 0.24, 0], c, m, rot=[0, 0, -22], **kw), P('Block', [0.1, 1.5, 0.12], [-0.25, 1.0, 0], c, m, **kw), P('Block', [0.52, 0.16, 0.12], [-0.02, 1.6, 0], c, m, rot=[0, 0, -38], **kw), P('Block', [0.14, 0.5, 0.12], [0.2, 1.28, 0], c, m, rot=[0, 0, 12], **kw)]
        return [P('Ball', [0.56, 0.42, 0.24], [s * 0.45, 0.22 + 0.06 * s, 0], c, m, rot=[0, 0, -22], **kw) for s in (-1, 1)] + [P('Block', [0.1, 1.3, 0.12], [s * 0.45 - 0.22, 0.86 + 0.06 * s, 0], c, m, **kw) for s in (-1, 1)] + [P('Block', [1.02, 0.24, 0.12], [-0.22, 1.5, 0], c, m, rot=[0, 0, 7.6], **kw)]
    M['note1'], M['note2'] = mnote(False), mnote(True)

    # ------------------------------------------------------------------ party table
    def table():
        d = [disc(0, 2.9, 0, 5.4, 0.2, WHITE, 'Fabric', seg=64)]
        n = 60                                                                                                                 # a cloth that falls in soft folds all the way round
        for k in range(n):
            a = k * 2 * math.pi / n
            d.append(P('Lathe', [0.42, 1.96, 0.42], [math.cos(a) * 2.58, 1.9 + 0.022 * (k % 5), math.sin(a) * 2.58], [250, 250, 248] if k % 4 < 2 else [244, 120, 150], 'Fabric', profile=[[0, -0.5], [0.5, -0.5], [0.42, 0.0], [0.3, 0.5], [0, 0.5]], seg=10))
        d += [seg([0, 0.1, 0], [0, 2.85, 0], 0.26, [150, 98, 56], 'Wood'), lathe(2.6, 0.24, [0, 0.12, 0], [150, 98, 56], 'Wood', TIER)]
        return d
    M['birthday_table'] = table()

    def bunting():
        W, n = 16.0, 17
        cols = [[250, 90, 130], [255, 206, 60], [90, 180, 250], [120, 210, 130], [180, 120, 240]]
        sag = lambda x: -1.5 * (1 - (2 * x / W) ** 2)
        d = tube([[-W / 2 + k * W / 24, sag(-W / 2 + k * W / 24), 0] for k in range(25)], 0.03, [250, 248, 240])
        return d + [P('Extrude', [0.05, 1, 1], [x, sag(x) - 0.02, -0.03], cols[k % 5], 'Fabric', rot=[0, 90, 0], profile=[[-0.4, 0], [0.4, 0], [0, -1.05]], bevel=0.012) for k, x in enumerate([-W / 2 + (j + 0.5) * W / n for j in range(n)])]
    M['bunting12'] = bunting()

    def lights():
        W = 27.0
        sag = lambda x: -2.4 * (1 - (2 * x / W) ** 2)
        d = tube([[-W / 2 + k * W / 26, sag(-W / 2 + k * W / 26), 0] for k in range(27)], 0.035, [40, 40, 46])
        for k in range(18):
            x = -W / 2 + (k + 0.5) * W / 18
            d += [P('Cylinder', [0.2, 0.18, 0.18], [x, sag(x) - 0.1, 0], [40, 40, 46], rot=[0, 0, 90]), P('Lathe', [0.44, 0.56, 0.44], [x, sag(x) - 0.44, 0], [[255, 214, 120], [255, 150, 170], [150, 220, 255], [255, 236, 170]][k % 4], 'Neon', profile=[[0, -0.5], [0.36, -0.4], [0.5, -0.12], [0.34, 0.3], [0.2, 0.5], [0, 0.5]], noShadow=True)]
        return d
    M['party_lights'] = lights()        # 27 long, across the street
