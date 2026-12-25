"""Series 117 Part 2 props (added to shared/models.json by tools/gen_models.py). y up, front = -Z, origin on the ground / table unless noted.
  oldbook_closed        the oldest Book of Paths: cracked leather, brass corners, six gems round an EMPTY seventh socket
  oldbook_0 / _1 / _2   open spreads: title | Destruction, Hunt | Erudition, Preservation | (the torn page) Abundance. limb 'page' = the loose leaf on the right:
                        rot [0, 0, 0] lying right -> [0, 0, -168] turned over to the left, then swap to the next model. Read from the -Z side.
  oldbook_torn          Preservation | the torn stub ('Enigmata') over Abundance
  forbidden_gate        two iron leaves, limbs gateL (viewer's right, +x) / gateR, open = [0, 78, 0] / [0, -78, 0]
  gate_chain            the chain and padlock that hold it shut (origin on the ground under the middle), padlock_open (lies on the floor)
  tower_door            the tower's double door, limbs doorL / doorR (+-85 = open away from the viewer)
  kai_lantern           brass lantern with a blue flame (origin = the ring you hold)
  kai_notebook          open notebook (origin = its centre; read from the -Z side)
  bandage_roll          a roll of gauze with a loose end      bandage_strip  the strip Draven rips off (origin = the end in his hand)
  bandage_heap          the same strip lying on the floor
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_gold_rain'))
from models import _n, axis_rot   # noqa: E402

A = '/stories/13_series117_part2/assets/'
BRASS, IRON, GAUZE, GAUZE2 = [196, 150, 70], [50, 48, 56], [244, 238, 224], [228, 219, 200]
PCOL = {'destruction': [255, 122, 60], 'hunt': [64, 206, 190], 'erudition': [96, 150, 255], 'preservation': [255, 196, 70], 'abundance': [92, 206, 92], 'harmony': [246, 120, 186]}
sin, cos, rad = math.sin, math.cos, math.radians


def add_models(M, P):
    rnd = random.Random(117)

    def seg(a, b, r, color, mat='SmoothPlastic', **kw):
        d = [b[i] - a[i] for i in range(3)]
        return P('Cylinder', [round(math.sqrt(sum(q * q for q in d)), 4), r * 2, r * 2], [round((a[i] + b[i]) / 2, 4) for i in range(3)], color, mat, rot=axis_rot(d), **kw)

    def tube(pts, r, color, mat='SmoothPlastic', **kw):
        out = []
        for k in range(len(pts) - 1):
            out.append(seg(pts[k], pts[k + 1], r, color, mat, **kw))
            if k:
                out.append(P('Ball', [r * 2] * 3, pts[k], color, mat, **kw))
        return out

    def slab(w, h, t, r, pos, color, mat, bevel=0.03, **kw):
        """a rounded slab lying flat: w (X) x h (Z) x t (Y)"""
        b, pts = min(bevel, t / 2.2), []
        ww, hh, rr = w - 2 * b, h - 2 * b, max(0.01, r - b)
        for cx, cy, a0 in ((ww / 2 - rr, hh / 2 - rr, 0), (-ww / 2 + rr, hh / 2 - rr, 90), (-ww / 2 + rr, -hh / 2 + rr, 180), (ww / 2 - rr, -hh / 2 + rr, 270)):
            pts += [[round(cx + cos(rad(a0 + 15 * k)) * rr, 4), round(cy + sin(rad(a0 + 15 * k)) * rr, 4)] for k in range(7)]
        return P('Extrude', [t, 1, 1], pos, color, mat, rot=[-90, 90, 0], profile=pts, bevel=b, **kw)

    def cloth(path, w, ups=None, color=GAUZE, mat='Fabric', **kw):
        return P('Ribbon', [1, 1, 1], [0, 0, 0], color, mat, path=[[round(v, 4) for v in q] for q in path], w=w, ups=[[round(v, 4) for v in q] for q in ups] if ups else [[0, 1, 0]], double=True, **kw)

    LEA, LEA2, PAPER = [92, 46, 36], [70, 34, 28], [222, 200, 154]
    CW, CD = 2.28, 3.3                                                           # one cover
    PW, PD, PH = 2.05, 3.0, 0.36                                                 # one page
    curve = lambda u: PH * (1 - math.exp(-7 * u)) * (1 - 0.5 * u)

    # ------------------------------------------------------------------------------------------------ the oldest Book of Paths
    def corner(x, z, sx, sz, y, big=0.62):
        """a pierced brass corner plate"""
        d = [P('Wedge', [0.05, big, big], [x - sx * big / 2, y, z - sz * big / 2], BRASS, 'Metal', rot=[0, 0, 90] if sx * sz > 0 else [180, 0, 90])]
        return [slab(big, 0.16, 0.06, 0.05, [x - sx * big / 2, y, z - sz * 0.08], BRASS, 'Metal', 0.02), slab(0.16, big, 0.046, 0.05, [x - sx * 0.08, y, z - sz * big / 2], BRASS, 'Metal', 0.02),
                P('Cylinder', [0.056, 0.34, 0.34], [x - sx * 0.26, y, z - sz * 0.26], BRASS, 'Metal', rot=[0, 0, 90]), P('Ball', [0.14, 0.1, 0.14], [x - sx * 0.26, y + 0.04, z - sz * 0.26], [230, 190, 110], 'Metal')]

    def closed():
        T = 0.86
        d = [slab(CW, CD, 0.13, 0.12, [0, 0.065, 0], LEA, 'Leather', 0.04), slab(CW, CD, 0.13, 0.12, [0, T - 0.065, 0], LEA, 'Leather', 0.04),
             P('Block', [PW, T - 0.26, PD], [0.04, T / 2, 0], PAPER, 'Concrete')]
        for k in range(9):                                                       # uneven page edges
            y = 0.17 + k * 0.066
            d.append(P('Block', [PW + 0.03 + 0.03 * (k % 3), 0.02, PD + 0.02 + 0.03 * ((k * 2) % 3)], [0.045, y, 0], [204, 178, 128] if k % 2 else [238, 220, 180], 'Concrete'))
        spine = [[0.0, -T / 2]] + [[-sin(rad(a)) * 0.24, -cos(rad(a)) * T / 2] for a in range(0, 181, 15)] + [[0.0, T / 2]]
        d.append(P('Extrude', [CD, 1, 1], [-CW / 2 + 0.05, T / 2, 0], LEA2, 'Leather', rot=[0, 90, 0], profile=[[round(x, 4), round(y, 4)] for x, y in spine], bevel=0.02))
        for z in (-1.15, -0.4, 0.4, 1.15):                                        # raised bands on the spine
            d.append(P('Torus', [0.92, 0.92, 0.9], [-CW / 2 + 0.12, T / 2, z], LEA2, 'Leather', tube=0.05, arc=360) if False else P('Block', [0.36, T + 0.05, 0.13], [-CW / 2 + 0.02, T / 2, z], LEA2, 'Leather'))
        for sx in (-1, 1):
            for sz in (-1, 1):
                d += corner(sx * CW / 2 + 0.01 * sx, sz * CD / 2 + 0.01 * sz, sx, sz, T + 0.012)
        y = T + 0.03                                                             # the medallion: six gems in the Path colours round an empty socket
        d += [P('Torus', [1.62, 1.62, 1.0], [0, y, 0], BRASS, 'Metal', rot=[90, 0, 0], tube=0.045), P('Torus', [0.74, 0.74, 0.9], [0, y, 0], BRASS, 'Metal', rot=[90, 0, 0], tube=0.075),
              P('Cylinder', [0.05, 0.62, 0.62], [0, T + 0.004, 0], [24, 14, 20], 'SmoothPlastic', rot=[0, 0, 90])]
        for k, c in enumerate(PCOL.values()):
            a = rad(k * 60)
            x, z = sin(a) * 0.62, cos(a) * 0.62
            d += [P('Cylinder', [0.07, 0.34, 0.34], [x, y, z], BRASS, 'Metal', rot=[0, 0, 90]), P('Ball', [0.25, 0.2, 0.25], [x, y + 0.05, z], c, 'Shiny'), P('Block', [0.05, 0.04, 0.3], [sin(a) * 0.43, y, cos(a) * 0.43], BRASS, 'Metal', rot=[0, math.degrees(a), 0])]
        for k in range(7):                                                       # cracks in the leather
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0.95, 1.3)
            d.append(P('Block', [rnd.uniform(0.25, 0.5), 0.012, 0.022], [cos(a) * r * 0.7, T + 0.002, sin(a) * r], [40, 18, 16], rot=[0, rnd.uniform(0, 180), 0]))
        for z in (-0.85, 0.85):                                                  # two clasps
            d += [P('Block', [0.5, 0.05, 0.36], [CW / 2 - 0.2, T + 0.02, z], LEA2, 'Leather'), P('Block', [0.07, T + 0.04, 0.345], [CW / 2 + 0.05, T / 2 + 0.02, z], LEA2, 'Leather'),
                  P('Block', [0.05, 0.3, 0.26], [CW / 2 + 0.11, T * 0.46, z], BRASS, 'Metal'), P('Ball', [0.1, 0.12, 0.12], [CW / 2 + 0.15, T * 0.46, z], [230, 190, 110], 'Metal')]
        return d

    def page_pic(side, img, dy=0.0, **kw):
        """a picture lying on the curved page: side +1 = the reader's left page (x > 0), -1 = the right one"""
        return P('Block', [PW, 0.01, PD], [side * PW / 2, 0.2 + dy, 0], [220, 200, 156], transp=1,
                 text={'text': '', 'bg': kw.pop('bg', [228, 206, 160]), 'image': A + img, 'face': 'Top', 'res': 1024, 'bend': {'h': PH, 's': side, **kw.pop('bend', {})}, **kw.pop('t', {})}, **kw)

    def opened(left, right, leaf=None, torn=False):
        d = []
        for s in (-1, 1):
            d.append(slab(CW, CD, 0.12, 0.12, [s * (CW / 2 + 0.06), 0.07, 0], LEA, 'Leather', 0.04))
            for sz in (-1, 1):
                x, z = s * (CW + 0.07), sz * (CD / 2 + 0.01)
                d += corner(x, z, s, sz, 0.115)
            n = 16                                                               # the block of pages under the top one: a curved body with ragged edges
            top = [[s * PW * k / n, round(0.195 + curve(k / n), 4)] for k in range(n + 1)]
            d.append(P('Extrude', [PD - 0.01, 1, 1], [0, 0, 0], PAPER, 'Concrete', rot=[0, 90, 0], profile=[[0, 0.13]] + top + [[s * PW, 0.13]], bevel=0))
            for k in range(5):
                q = 0.1 + 0.17 * k
                d.append(P('Block', [0.03, 0.014, PD - 0.02 - 0.03 * (k % 2)], [s * (PW + 0.012 * (k % 3)), 0.15 + (curve(1) + 0.03) * q, 0], [186, 158, 108] if k % 2 else [240, 224, 186], 'Concrete'))
        d.append(P('Block', [0.3, 0.08, CD - 0.02], [0, 0.07, 0], LEA2, 'Leather'))
        d += [page_pic(1, left), page_pic(-1, right)]
        if leaf:
            piv = [0, 0.205, 0]
            d += [page_pic(-1, leaf[0], 0.02, tag='page', pivot=piv),
                  P('Block', [PW, 0.01, PD], [-PW / 2, 0.217, 0], [220, 200, 156], transp=1, rot=[0, 0, 180], tag='page', pivot=piv,
                    text={'text': '', 'bg': [228, 206, 160], 'image': A + leaf[1], 'face': 'Top', 'res': 1024, 'bend': {'h': PH, 's': -1, 'inv': 1}})]
        if torn:
            bl = '_blank' if torn == 'blank' else ''
            d += [page_pic(-1, f'fragment{bl}.png', 0.022, t={'bg': None}), page_pic(-1, f'fragment_glow{bl}.png', 0.03, t={'bg': None, 'glow': 1.5})]
            for k in range(9):                                                   # burnt crumbs of the lost page along the gutter
                z = rnd.uniform(-1.2, 1.3)
                d.append(P('Block', [rnd.uniform(0.04, 0.1), 0.012, rnd.uniform(0.04, 0.09)], [-rnd.uniform(0.05, 0.5), 0.2 + curve(0.12) + 0.05, z], [48, 28, 20], rot=[0, rnd.uniform(0, 90), rnd.uniform(-20, 20)]))
        if not torn:                                                             # a faded silk bookmark lying in the gutter
            d.append(cloth([[0.02, 0.26, 1.5], [0.03, 0.3, 0.7], [-0.02, 0.3, -0.2], [0.02, 0.29, -1.1], [0.05, 0.24, -1.6], [0.12, 0.08, -1.82], [0.2, 0.03, -2.1]], 0.1, color=[124, 40, 58]))
        return d

    book = closed()                                                              # the reader stands at -Z: the spine belongs on their left (+x), so mirror the whole book
    for p in book:
        x, y, z = p['pos']; p['pos'] = [round(-x, 4), y, z]
        r = p.get('rot') or [0, 0, 0]
        if p['shape'] == 'Extrude' and r == [0, 90, 0]:
            p['profile'] = [[-a, b] for a, b in p['profile']]
        elif r[0] == 0 and r[2] == 0:
            p['rot'] = [0, -r[1], 0]
    M['oldbook_closed'] = book
    M['oldbook_0'] = opened('page_title.jpg', 'page_erudition.jpg', ('page_destruction.jpg', 'page_hunt.jpg'))
    M['oldbook_1'] = opened('page_hunt.jpg', 'page_abundance.jpg', ('page_erudition.jpg', 'page_preservation.jpg'))
    M['oldbook_2'] = opened('page_abundance.jpg', 'page_harmony.jpg')
    M['oldbook_7'] = opened('page_preservation.jpg', 'page_enigmata.jpg')                          # Part 3, long ago: the seventh page is still in the book
    for n in (1, 2, 3):                                                                          # Part 3 (user: burned, not torn): the seventh page burning away in the book, the next one showing underneath
        M[f'oldbook_burn{n}'] = opened('page_preservation.jpg', 'page_abundance.jpg') + [page_pic(-1, f'page_burn_{n}.png', 0.022, t={'bg': None}), page_pic(-1, f'page_burn_{n}_glow.png', 0.03, t={'bg': None, 'glow': 2.4})]
    M['oldbook_tornq'] = opened('page_preservation.jpg', 'page_abundance.jpg', torn='blank')     # before the word burns itself in
    M['oldbook_torn'] = opened('page_preservation.jpg', 'page_abundance.jpg', torn=True)

    # ------------------------------------------------------------------------------------------------ the forbidden gate
    def gate():
        d, W, H = [], 3.28, 9.6
        for s in (-1, 1):
            kw = dict(tag='gateL' if s > 0 else 'gateR', pivot=[s * W, 0, 0])
            for k in range(7):
                x = s * (0.1 + k * (W - 0.2) / 6)
                th = 0.13 if k in (0, 6) else 0.085
                d.append(P('Cylinder', [H - 0.9, th * 2, th * 2], [x, (H - 0.9) / 2 + 0.12, 0], IRON, 'Metal', rot=[0, 0, 90], **kw))
                d.append(P('Lathe', [0.34, 0.95, 0.2], [x, H - 0.34, 0], BRASS if k % 2 == 0 else IRON, 'Metal', profile=[[0, -0.5], [0.2, -0.5], [0.24, -0.4], [0.16, -0.32], [0.5, -0.1], [0.0, 0.5]], seg=12, **kw))
            for y in (0.7, 4.6, 7.9):
                d.append(P('Block', [W - 0.06, 0.26, 0.16], [s * W / 2, y, 0], IRON, 'Metal', **kw))
                for k in range(7):
                    d.append(P('Ball', [0.17, 0.17, 0.24], [s * (0.1 + k * (W - 0.2) / 6), y, 0], BRASS, 'Metal', **kw))
            for k in range(3):                                                   # scrollwork between the bars
                x = s * (0.1 + (2 * k + 1) * (W - 0.2) / 6)
                for y, r in ((6.2, 0.52), (2.7, 0.52)):
                    d += [P('Torus', [r * 1.62, r * 1.62, r], [x, y + 0.52, 0.02 * (k % 2)], IRON, 'Metal', tube=0.075, **kw), P('Torus', [r * 1.62, r * 1.62, r], [x, y - 0.52, 0.02 * (k % 2)], IRON, 'Metal', tube=0.075, **kw),
                          P('Ball', [0.22, 0.22, 0.22], [x, y, 0], BRASS, 'Metal', **kw)]
            for y in (1.2, 8.2):
                d.append(P('Cylinder', [0.6, 0.36, 0.36], [s * (W - 0.02), y, 0], [36, 34, 40], 'Metal', rot=[0, 0, 90], **kw))
        return d
    M['forbidden_gate'] = gate()

    def chain(path, size=0.3, wire=0.05, color=IRON):
        out, L = [], 0
        pts = [path[0]]
        for a, b in zip(path, path[1:]):                                         # evenly spaced links along the path
            n = max(1, round(math.dist(a, b) / (size * 0.72)))
            pts += [[a[q] + (b[q] - a[q]) * (k + 1) / n for q in range(3)] for k in range(n)]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            m, X = [(a[q] + b[q]) / 2 for q in range(3)], _n([b[q] - a[q] for q in range(3)])
            r = axis_rot(X, (0, 1, 0) if k % 2 else (0.2, 0.3, 1))
            out.append(P('Torus', [size * 1.16, size * 0.66, size], [round(v, 4) for v in m], color, 'Metal', rot=r, tube=wire / size))
        return out

    def padlock(x, y, z, open_=False, yaw=0):
        d = [P('Extrude', [0.42, 1, 1], [x, y, z], [150, 112, 60], 'Metal', rot=[0, 90, 0], profile=[[-0.42, -0.4], [0.42, -0.4], [0.5, 0.05], [0.42, 0.36], [-0.42, 0.36], [-0.5, 0.05]], bevel=0.06),
             P('Torus', [0.62, 0.86, 0.8], [x + (0.14 if open_ else 0), y + (0.62 if open_ else 0.38), z], [160, 164, 176], 'Metal', rot=[0, 0, -14 if open_ else 0], tube=0.1, arc=180)]
        d += [P('Cylinder', [0.06, 0.24, 0.24], [x, y + 0.02, z - 0.23], [30, 24, 22], rot=[0, 90, 0]), P('Block', [0.09, 0.26, 0.05], [x, y - 0.14, z - 0.235], [30, 24, 22])]
        return d + [P('Ball', [0.1, 0.1, 0.08], [x + a * 0.34, y + b, z - 0.21], [230, 190, 110], 'Metal') for a in (-1, 1) for b in (-0.27, 0.22)]
    M['gate_chain'] = chain([[-1.15, 5.0, -0.24], [-0.55, 4.72, -0.3], [0, 4.62, -0.32], [0.55, 4.72, -0.3], [1.15, 5.0, -0.24], [1.18, 4.9, 0.2], [0.5, 4.55, 0.26], [0, 4.45, 0.27], [-0.5, 4.55, 0.26], [-1.18, 4.9, 0.2], [-1.15, 5.0, -0.24]]) + \
        chain([[1.1, 5.3, -0.24], [0.5, 4.45, -0.36], [0.05, 4.12, -0.38]]) + chain([[-1.1, 5.3, -0.24], [-0.5, 4.45, -0.36], [-0.05, 4.12, -0.38]]) + padlock(0, 3.62, -0.42)
    lay = padlock(0, 0, 0, True)                                                 # lying on its back on the floor beside a coil of chain
    for p in lay:
        x, y, z = p['pos']
        p['pos'] = [x, round(0.24 - z, 4), round(y, 4)]
        r = p.get('rot') or [0, 0, 0]
        p['rot'] = {(0, 90, 0): [0, 90, 90] if p['shape'] == 'Extrude' else [0, 0, 90], (0, 0, 0): [90, 0, 0], (0, 0, -14): [90, 0, 14]}.get(tuple(r), r)
        if p['shape'] == 'Extrude':                                              # rebuilt upright-lying: the plate's face up
            p['rot'] = [-90, 90, 0]
    coil = [[0.9 + cos(rad(a)) * (0.62 - a / 2400), 0.09 + a / 9000, 0.1 + sin(rad(a)) * (0.5 - a / 3000)] for a in range(0, 760, 40)]
    M['padlock_open'] = lay + chain(coil, 0.28)

    # ------------------------------------------------------------------------------------------------ the tower's double door
    def door():
        d, W, H = [], 3.0, 9.2
        OAK, OAK2 = [98, 62, 40], [84, 52, 34]
        for s in (-1, 1):
            kw = dict(tag='doorL' if s > 0 else 'doorR', pivot=[s * W, 0, 0])
            for k in range(5):
                d.append(P('Block', [W / 5 - 0.02, H, 0.34 + 0.012 * (k % 2)], [s * (W / 10 + k * W / 5), H / 2 + 0.02, 0], OAK if k % 2 else OAK2, 'Wood', **kw))
            for y in (1.5, 4.6, 7.7):
                for zz in (-1, 1):
                    d.append(P('Block', [W - 0.3, 0.42, 0.07], [s * (W / 2 + 0.1), y, zz * 0.2], IRON, 'Metal', **kw))
                    d.append(P('Cone', [0.5, 0.42, 0.07], [s * 0.2, y, zz * 0.2], IRON, 'Metal', rot=[0, 0, 0 if s < 0 else 180], sides=4, **kw))
                    d += [P('Ball', [0.18, 0.18, 0.12], [s * (0.55 + k * 0.62), y, zz * 0.24], BRASS, 'Metal', **kw) for k in range(4)]
            for zz in (-1, 1):
                d += [P('Cylinder', [0.08, 0.42, 0.42], [s * 0.42, 4.0, zz * 0.21], BRASS, 'Metal', rot=[0, 90, 0], **kw), P('Torus', [0.56, 0.56, 0.6], [s * 0.42, 3.78, zz * 0.3], BRASS, 'Metal', tube=0.1, **kw)]
        return d
    M['tower_door'] = door()

    # ------------------------------------------------------------------------------------------------ Kai's lantern and notebook
    def lantern():
        T6 = lambda r, y, h, c, prof, mat='Metal', **kw: P('Lathe', [r * 2, h, r * 2], [0, y, 0], c, mat, profile=prof, **kw)
        d = [P('Torus', [0.46, 0.46, 0.5], [0, -0.05, 0], BRASS, 'Metal', tube=0.09), P('Cylinder', [0.16, 0.12, 0.12], [0, -0.34, 0], BRASS, 'Metal', rot=[0, 0, 90]),
             T6(0.52, -0.6, 0.42, BRASS, [[0, -0.5], [0.5, -0.5], [0.46, -0.3], [0.24, 0.1], [0.12, 0.5], [0, 0.5]], seg=6), T6(0.54, -1.82, 0.2, BRASS, [[0, -0.5], [0.5, -0.5], [0.5, 0.0], [0.42, 0.5], [0, 0.5]], seg=6)]
        for k in range(6):
            a = rad(k * 60)
            d.append(P('Cylinder', [1.0, 0.07, 0.07], [sin(a) * 0.4, -1.26, cos(a) * 0.4], BRASS, 'Metal', rot=[0, 0, 90]))
        d += [P('Hex', [0.94, 0.72, 0.72], [0, -1.26, 0], [190, 220, 255], 'Glass', rot=[0, 30, 90], transp=0.75, noShadow=True), P('Cylinder', [0.2, 0.3, 0.3], [0, -1.62, 0], [240, 236, 224], 'Wax', rot=[0, 0, 90], noShadow=True),
              P('Flame', [0.26, 0.66, 0.26], [0, -1.24, 0], [96, 160, 255], 'Neon', noShadow=True, transp=0.15), P('Flame', [0.12, 0.34, 0.12], [0, -1.34, 0], [236, 246, 255], 'Neon', noShadow=True)]
        return d
    M['kai_lantern'] = lantern()
    nb = [slab(2.02, 1.36, 0.05, 0.08, [0, 0.0, 0], [52, 74, 120], 'Leather', 0.015)]
    for s in (-1, 1):
        nb.append(P('Block', [0.94, 0.07, 1.27], [s * 0.485, 0.055, 0], [246, 236, 210], 'Concrete', rot=[0, 0, s * 2.5], text={'text': '', 'bg': [246, 236, 210], 'image': A + ('note_l.jpg' if s > 0 else 'note_r.jpg'), 'face': 'Top', 'res': 1024}))
    for k in range(9):                                                           # spiral binding + a pencil in the loop
        nb.append(P('Torus', [0.13, 0.13, 0.13], [0, 0.07, -0.54 + k * 0.135], [176, 180, 192], 'Metal', tube=0.13))
    nb += [P('Hex', [1.0, 0.075, 0.075], [-1.06, 0.03, 0.02], [240, 180, 60], 'Wood', rot=[0, 90, 0]), P('Cone', [0.13, 0.075, 0.075], [-1.06, 0.03, -0.545], [236, 208, 164], 'Wood', rot=[0, 90, 0], sides=6)]
    M['kai_notebook'] = nb

    M['chalk_dot'] = [P('Ball', [0.05, 0.05, 0.05], [0, 0, 0], [255, 255, 255], transp=1, noShadow=True)]      # carries an invisible light
    # ------------------------------------------------------------------------------------------------ bandages
    def frays(b, X, S, w, n=6):
        """loose threads at a torn end b, pointing along X, spread across S"""
        return [seg([b[q] + S[q] * w * (j / (n - 1) - 0.5) for q in range(3)], [b[q] + S[q] * w * (j / (n - 1) - 0.5) * 1.15 + X[q] * (0.12 + 0.07 * (j % 3)) + (0.03 * ((j * 7) % 3 - 1) if q == 1 else 0) for q in range(3)], 0.01, GAUZE2, 'Fabric') for j in range(n)]

    W = 0.52
    roll = [P('Cylinder', [W, 0.78, 0.78], [0, 0.39, 0], GAUZE, 'Fabric'), P('Cylinder', [W + 0.02, 0.2, 0.2], [0, 0.39, 0], [186, 172, 146], 'Fabric')]
    for s in (-1, 1):                                                            # the wound edge: rings of cloth on both ends
        for r in (0.72, 0.58, 0.44, 0.3):
            roll.append(P('Torus', [r, r, 0.3], [s * (W / 2 + 0.002), 0.39, 0], GAUZE2 if r in (0.72, 0.44) else [214, 204, 182], 'Fabric', rot=[0, 90, 0], tube=0.035))
    tail = [[0, 0.785, 0.02], [0, 0.72, -0.24], [0, 0.46, -0.42], [0, 0.18, -0.47], [0, 0.07, -0.66], [0, 0.06, -0.95], [0, 0.12, -1.25], [0, 0.06, -1.55], [0, 0.06, -1.9]]
    roll += [cloth(tail, W - 0.01, [[0, 1, 0], [0, 0.6, -0.8], [0, 0, -1], [0, 0.2, -1], [0, 1, 0]] + [[0, 1, 0]] * 4)] + frays(tail[-1], [0, 0, -1], [1, 0, 0], W - 0.04)
    M['bandage_roll'] = roll
    n = 15                                                                       # ripped away: it streams out from the fist in a loose twisting wave
    path = [[-3.4 * k / n, -0.95 * (k / n) ** 1.6 + 0.3 * sin(k * 1.05) * (0.25 + 0.75 * k / n), 0.34 * sin(k * 0.75) * (k / n)] for k in range(n + 1)]
    ups = [[0.1, cos(k * 0.42 + 0.3), sin(k * 0.42 + 0.3)] for k in range(n + 1)]
    M['bandage_strip'] = [cloth(path, 0.44, ups)] + frays(path[-1], _n([path[-1][q] - path[-2][q] for q in range(3)]), [0, sin(n * 0.42 + 0.3), -cos(n * 0.42 + 0.3)], 0.4)
    heap = [[1.75, 0.06, 0.5], [1.3, 0.07, 0.42], [0.85, 0.11, 0.1], [0.5, 0.07, -0.42], [-0.1, 0.07, -0.62], [-0.66, 0.08, -0.3], [-0.72, 0.1, 0.26], [-0.2, 0.12, 0.56], [0.4, 0.2, 0.42], [0.62, 0.17, -0.06],
            [0.3, 0.2, -0.4], [-0.26, 0.24, -0.3], [-0.42, 0.22, 0.1], [-0.05, 0.3, 0.3], [0.34, 0.34, 0.12], [0.2, 0.3, -0.2], [-0.35, 0.18, -0.55], [-0.9, 0.07, -0.75], [-1.35, 0.06, -0.62]]      # lying where it fell: a loose tangle with both ends trailing off
    hups = [[0.12 * sin(k * 1.7), 1, 0.35 * sin(k * 2.3) if 7 < k < 16 else 0.05] for k in range(len(heap))]
    M['bandage_heap'] = [cloth(heap, 0.42, hups)] + frays(heap[-1], [-1, 0, 0.2], [0, 0, 1], 0.36) + frays(heap[0], [1, 0, 0.1], [0, 0, 1], 0.36)
