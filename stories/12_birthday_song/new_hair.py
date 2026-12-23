"""Story 12 "Birthday Song" hair: sculpted one-piece meshes (tools/hair_sculpt.py) -> shared/hair.json. Run from the repo root."""
import math
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt, polar, save

want = sys.argv[1:]
sin, cos, rad = math.sin, math.cos, math.radians


def line(front, side, back, f=42, sb=70):
    """hairline height by angle: forehead | temple | nape"""
    return lambda a: float(np.interp(abs(a), [0, f, sb, 105, 140, 180], [front, front, side, side, back, back]))


def bow(W, o, size=1.0, out=(0, 0, -1), tails=True):
    """a ribbon bow lying in the plane facing 'out'"""
    o, n = np.array(o, float), np.array(out, float)
    n /= np.linalg.norm(n)
    x = np.cross([0, 1, 0], n); x /= np.linalg.norm(x)
    y = np.cross(n, x)
    q = lambda a, b, c=0.0: ('xyz', *(o + x * a * size + y * b * size + n * c * size))
    for t in (-1, 1):
        W.clump([q(0, 0), q(t * 0.15, 0.08, 0.05), q(t * 0.32, 0.09, 0.0)], 0.14 * size, 0.055 * size, hug=False, root=0.3, tip=0.55, belly=0.75, ridges=1, groove=0.35, out=list(n))
        if tails:
            W.clump([q(0, 0), q(t * 0.09, -0.16, 0.02), q(t * 0.16, -0.34, 0.0)], 0.075 * size, 0.03 * size, hug=False, root=0.5, tip=0.6, belly=0.8, ridges=1, groove=0.3, out=list(n))
    W.blob(o + n * 0.03 * size, [0.16 * size] * 3)


def roll(S, pts, w, th):
    """a wide sheet curled up on itself: its width runs front to back (z) all the way"""
    S.clump(pts, w, th, hug=False, root=0.9, tip=0.85, belly=0.4, ridges=3, groove=0.2, out=[0.3, 1, 0.0])
    it = S.items[-1]
    it['S'] = np.tile([[0, 0, 1.0]], (len(it['c']), 1))
    it['N'] = np.cross(it['T'], it['S'])


def mom():
    """1950s victory rolls: two big rolls over the forehead, a red ribbon behind them, the lengths turned under in a pageboy"""
    S = Sculpt(seed=5)
    S.cap(line(0.45, -0.1, -0.5, f=40, sb=64), th=0.05)
    S.blob([0, -0.2, 0.36], [1.3, 1.1, 0.75])
    S.blob([0, 0.66, 0.05], [0.9, 0.5, 0.9])
    for s in (-1, 1):
        # the roll: a wide sheet of hair that leaves the parting, goes up and over and curls into itself (a tunnel seen from the front)
        c, r0 = np.array([s * 0.36, 0.74]), 0.27
        pts = [('xyz', s * 0.05, 0.56, -0.26)]
        for k in range(12):
            a = 205 - k * 45                                                       # degrees, unrolling outwards
            r = r0 * (1 - 0.06 * k)
            pts.append(('xyz', c[0] + s * r * cos(rad(a)), c[1] + r * sin(rad(a)), -0.28 + 0.012 * k))
        roll(S, pts, 0.31, 0.062)
        S.blob([c[0], c[1] - 0.06, 0.0], [0.5, 0.42, 0.5])                              # fills the tunnel behind
        for k in range(4):                                                         # hair combed up into the roll from the temple
            a = 48 + 13 * k
            S.clump([(s * a, 0.16 + 0.02 * k), (s * (a - 3), 0.42), (s * (a - 14), 0.6), ('xyz', s * 0.4, 0.68, -0.22 + 0.1 * k)], 0.14, 0.06, (0.04, 0.09, 0.09, 0.1), root=0.5, tip=0.5, belly=0.5)
        for k in range(4):                                                         # sides: down over the ear, turned under
            a = 84 + 15 * k
            S.clump([(s * (a - 6), 0.5), (s * a, 0.12), (s * a, -0.3, 0.12), ('xyz', *polar(s * a, -0.58, 0.84)), ('xyz', *polar(s * (a + 4), -0.76, 0.7)), ('xyz', *polar(s * (a + 6), -0.66, 0.54))],
                    0.17, 0.09, hug=False, root=0.5, tip=0.35, belly=0.6, out=[s * sin(rad(a)), 0.05, -cos(rad(a))])
    for k in range(5):                                                             # the crown, brushed back smooth
        x = (k - 2) * 0.2
        S.clump([('xyz', x * 0.9, 0.62, -0.06), ('xyz', x * 1.1, 0.72, 0.22), ('xyz', x * 1.35, 0.48, 0.62), ('xyz', x * 1.4, 0.05, 0.78), ('xyz', x * 1.4, -0.4, 0.84)], 0.17, 0.08, hug=False, root=0.6, tip=0.6, belly=0.5, out=[x, 0.7, 1])
    for k in range(9):                                                             # the back, one smooth roll under
        a = 180 - (k - 4) * 14
        S.clump([(a, 0.3, 0.05), ('xyz', *polar(a, -0.1, 0.8)), ('xyz', *polar(a, -0.5, 0.9)), ('xyz', *polar(a, -0.76, 0.84)), ('xyz', *polar(a, -0.82, 0.66)), ('xyz', *polar(a, -0.66, 0.52))],
                0.17, 0.1, hug=False, root=0.6, tip=0.4, belly=0.6, out=[sin(rad(a)), 0.05, -cos(rad(a))])
    W = Sculpt(res=0.02, k=0.03)
    arc = [('xyz', cos(rad(t)) * 0.76, 0.1 + sin(rad(t)) * 0.76, 0.2) for t in range(12, 169, 13)]
    W.clump(arc, 0.09, 0.035, hug=False, root=1, tip=1, ridges=1, groove=0.3, out=[0.0, 0.001, 1.0])
    W.items[-1]['S'], W.items[-1]['N'] = W.items[-1]['N'], W.items[-1]['S']
    bow(W, [0.0, 0.93, 0.1], 0.95, out=(0, 0.25, -1), tails=False)
    return [S.piece('hair'), W.piece('hat')]


def coils():
    """Otis: a neat rounded crop of small tight coils, a clean edge at the forehead, short sideburns (white when he's old, black as a boy)"""
    S = Sculpt(res=0.021, seed=4, k=0.03)
    S.cap(lambda a: float(np.interp(abs(a), [0, 40, 56, 70, 84, 96, 130, 180], [0.46, 0.46, 0.36, -0.1, -0.1, 0.12, -0.26, -0.32])), th=0.07)
    C, Rr = np.array([0, 0.42, 0.06]), np.array([0.74, 0.62, 0.74])
    S.blob([0, 0.66, 0.06], [1.34, 0.78, 1.34])
    S.blob([0, 0.36, 0.26], [1.3, 1.0, 0.94])
    def coil(p, d, i):
        u = np.cross(d, [0.3, 1, 0.2]); u /= np.linalg.norm(u)
        v = np.cross(d, u)
        q = lambda t, rr, h: ('xyz', *(p + (u * cos(t) + v * sin(t)) * rr + d * h))
        t0 = i * 1.7
        S.clump([q(t0, 0.055, -0.02), q(t0 + 1.6, 0.06, 0.03), q(t0 + 3.2, 0.05, 0.055), q(t0 + 4.8, 0.03, 0.05)], 0.044, 0.044, hug=False, root=0.9, tip=0.7, ridges=0, out=list(d))
    for i in range(150):                                                           # sides and nape: coils lying on the cropped layer
        a = 74 + (i * 77.3) % 212
        side = min(a, 360 - a)
        lo = np.interp(side, [70, 86, 98, 130, 180], [-0.08, -0.08, 0.14, -0.22, -0.28])
        y = 0.38 - ((i * 0.618034) % 1) * (0.38 - lo)
        d = polar(a, 0, 1)
        coil(polar(a, y, 0.665 + 0.05 * (y + 0.3)), d, i)
    n = 230
    for i in range(n):                                                             # coils spread evenly over the dome (golden angle)
        y = 1 - 1.55 * (i + 0.5) / n
        r, a = math.sqrt(max(0, 1 - y * y)), i * 2.399963
        d = np.array([r * sin(a), y, -r * cos(a)])
        p = C + d * Rr
        ang = abs(math.degrees(math.atan2(p[0], -p[2])))
        low = np.interp(ang, [0, 38, 55, 75, 100, 130, 180], [0.43, 0.43, 0.36, 0.1, 0.12, -0.12, -0.2])
        if p[1] < low:
            continue
        coil(p, d, i)
    return [S.piece('hair')]


def duffy():
    """a stiff salon set: rows of fat roller curls all over, higher at the crown, a daisy tucked over one ear"""
    S = Sculpt(seed=9, k=0.018)
    S.cap(line(0.45, -0.05, -0.42, f=40, sb=62), th=0.06)
    C, Rr = np.array([0, 0.36, 0.05]), np.array([0.78, 0.68, 0.78])
    S.blob([0, 0.7, 0.05], [1.4, 0.62, 1.4])
    S.blob([0, 0.2, 0.3], [1.36, 1.3, 1.0])
    rows = ((78, 3, 0), (52, 9, 10), (27, 13, 0), (8, 13, 14), (-18, 12, 0), (-42, 11, 14))
    for el, n, turn in rows:
        for k in range(n):
            a = turn + k * 360 / n
            side = abs(((a + 180) % 360) - 180)
            if (el < 0 and side < 56) or (el < -30 and side < 88):                   # the face stays clear
                continue
            d = np.array([cos(rad(el)) * sin(rad(a)), sin(rad(el)), -cos(rad(el)) * cos(rad(a))])
            p = C + d * Rr
            down = np.array([sin(rad(el)) * sin(rad(a)), -cos(rad(el)), -sin(rad(el)) * cos(rad(a))])     # along the scalp, away from the crown
            r = 0.13 + 0.015 * sin(k * 2.3 + el)
            o = p + d * 0.07
            pts = [('xyz', *(o + (-down * cos(rad(t)) + d * sin(rad(t))) * r * (1 - t / 1100))) for t in range(-50, 470, 40)]   # rolled round the curler
            S.clump(pts, 0.155 + 0.01 * sin(k), 0.036, hug=False, root=0.85, tip=0.7, belly=0.4, ridges=2, groove=0.22, out=list(d + down * 0.01))
    F = Sculpt(res=0.018, k=0.02)                                                    # the daisy
    o, n = np.array([0.74, 0.42, -0.5]), np.array([0.72, 0.16, -0.68])
    n /= np.linalg.norm(n)
    x = np.cross([0, 1, 0], n); x /= np.linalg.norm(x); y = np.cross(n, x)
    for k in range(9):
        e = x * cos(k * 2 * math.pi / 9) + y * sin(k * 2 * math.pi / 9)
        F.clump([('xyz', *(o + e * 0.04)), ('xyz', *(o + e * 0.13 + n * 0.025)), ('xyz', *(o + e * 0.21))], 0.05, 0.022, hug=False, root=0.5, tip=0.5, belly=0.6, ridges=1, out=list(n))
    G = Sculpt(res=0.018, k=0.02)
    G.blob(o + n * 0.03, [0.15, 0.15, 0.13])
    return [dict(S.piece('hair'), noShadow=True), F.piece([252, 252, 248]), G.piece([250, 200, 40])]


def mailman():
    """shaggy surfer hair falling out from under a peaked postman's cap"""
    S = Sculpt(seed=12)
    S.cap(line(0.42, -0.1, -0.5, f=40, sb=60), th=0.06)
    S.blob([0, -0.05, 0.3], [1.3, 1.0, 0.85])
    for k in range(15):                                                            # sides and back, flicking out at the ends
        a = 62 + k * (236 / 14)
        s = 1 if a < 180 else -1
        side = min(a, 360 - a)
        y1 = -0.5 - 0.22 * (side - 60) / 120 + 0.05 * sin(k * 2.2)
        S.clump([(a, 0.46, 0.1), (a, 0.1, 0.13), (a + s * 3, y1 + 0.16, 0.12), ('xyz', *polar(a + s * 5 + 4 * sin(k * 3), y1, 0.86 + 0.03 * sin(k * 1.9)))],
                0.145, 0.08, (0.08, 0.11, 0.1, 0.18), root=0.7, tip=0.1, belly=0.45, low=-0.8)
    for k in range(9):                                                             # a second, shorter layer
        a = 72 + k * 27
        S.clump([(a, 0.44, 0.14), (a, 0.12, 0.18), (a + 5 * sin(k * 2), -0.2 + 0.05 * sin(k * 3.1), 0.17)], 0.13, 0.065, (0.13, 0.18, 0.17), root=0.7, tip=0.1, belly=0.4)
    for a, y, sw in ((-44, 0.2, -16), (-26, 0.36, -8), (24, 0.37, 10), (42, 0.24, 16)):      # fringe poking out under the peak
        S.clump([(a * 0.8, 0.5, 0.05), (a, 0.44, 0.09), (a + sw, y, 0.05)], 0.1, 0.05, (0.05, 0.09, 0.05), root=0.7, tip=0.1, belly=0.4)
    cap = [{'shape': 'cyl', 'size': [1.44, 0.24, 1.44], 'pos': [0, 0.6, 0.03], 'c': 'hair2', 'plain': True},
           {'shape': 'cyl', 'size': [1.46, 0.035, 1.46], 'pos': [0, 0.71, 0.03], 'c': [226, 186, 70], 'shiny': True}]
    H = Sculpt(res=0.024, k=0.03)                                                    # soft crown, higher in front, plus the peak
    H.blob([0, 0.86, 0.05], [1.74, 0.42, 1.72])
    H.blob([0, 0.98, -0.32], [1.3, 0.36, 0.9])
    P = Sculpt(res=0.018, k=0.02)
    arc = [('xyz', sin(rad(t)) * 0.8, 0.5 - 0.1 * cos(rad(t)), -cos(rad(t)) * 0.92) for t in range(-52, 53, 13)]
    P.clump(arc, 0.19, 0.035, hug=False, root=0.55, tip=0.55, belly=0.5, ridges=0, out=[0, 1, -0.35])
    badge = [{'shape': 'ball', 'size': [0.28, 0.24, 0.08], 'pos': [0, 0.84, -0.8], 'c': [226, 186, 70], 'shiny': True}]
    return [S.piece('hair'), H.piece('hat'), dict(P.piece([24, 26, 34]), noShadow=True)] + cap + badge


def bell():
    """1985: teased bangs standing up in a wave, a huge crimped side ponytail in a neon scrunchie"""
    S = Sculpt(seed=7)
    S.cap(line(0.45, -0.05, -0.4, f=40, sb=62), th=0.05)
    tie = np.array([0.62, 0.6, 0.18])
    for k in range(10):                                                            # everything combed up to the tie, high on her left... viewer's side
        a = -70 - k * 22
        S.clump([(a, -0.1 - 0.2 * min(1, k / 4) if k < 8 else -0.1), (a + 4, 0.3), (a * 0.8 if k < 5 else a, 0.62), ('xyz', *tie)], 0.17, 0.06, (0.04, 0.08, 0.1, 0.1), root=0.6, tip=0.4, belly=0.45)
    for k in range(4):
        S.clump([(64 + 16 * k, 0.0 - 0.04 * k), (66 + 14 * k, 0.32), ('xyz', *tie)], 0.14, 0.055, (0.04, 0.08, 0.1), root=0.6, tip=0.5, belly=0.5)
    for k in range(5):
        S.clump([('xyz', -0.42 + 0.17 * k, 0.6, -0.12), ('xyz', -0.3 + 0.17 * k, 0.72, 0.06), ('xyz', *tie)], 0.16, 0.06, hug=False, root=0.7, tip=0.4, belly=0.4, out=[0, 1, 0.1])
    for row, (n, lift, z0) in enumerate(((5, 0.34, -0.46), (4, 0.46, -0.3))):         # the bangs: broad locks sprayed up into one tall wave, tips curling over
        for k in range(n):
            u = -1 + 2 * k / (n - 1)
            x = u * 0.42
            l = lift * (1 - 0.22 * u * u) + 0.03 * sin(k * 2.1 + row)
            S.clump([('xyz', x * 0.9, 0.52, z0 + 0.12), ('xyz', x * 1.02, 0.62 + l * 0.7, z0 + 0.02), ('xyz', x * 1.12 + 0.03, 0.62 + l, z0 - 0.13), ('xyz', x * 1.2 + 0.07, 0.6 + l * 0.72, z0 - 0.3), ('xyz', x * 1.24 + 0.1, 0.52 + l * 0.42 + 0.1 * row, z0 - 0.32)],
                    0.19, 0.075, hug=False, root=0.8, tip=0.22, belly=0.5, ridges=3, groove=0.2, out=[u * 0.3, 0.75, -0.8])
    S.blob([1.06, 0.2, 0.2], [0.62, 1.0, 0.7])
    S.blob([0, 0.68, -0.08], [1.0, 0.62, 0.9])                                       # body under the bangs: no hollow behind them
    for k in range(16):                                                            # the ponytail: a fountain of crimped locks
        b = k * 2.4
        ox, oz, m = cos(b), sin(b), 0.6 + 0.4 * ((k * 7) % 5) / 4
        y = -0.62 - 0.12 * sin(k * 1.9)
        pts = [('xyz', *tie), ('xyz', 0.86 + 0.14 * ox * m, 0.86 + 0.08 * ox, 0.18 + 0.16 * oz * m)]
        for j in range(6):
            f = (j + 1) / 6
            zz = 0.055 * (-1) ** j
            pts.append(('xyz', 1.06 + 0.32 * ox * m * (1 - 0.35 * f) + zz * abs(oz) + 0.05 * f, 0.72 + (y - 0.72) * f, 0.2 + 0.36 * oz * m * (1 - 0.35 * f) + zz * abs(ox)))
        S.clump(pts, 0.12, 0.07, hug=False, root=0.5, tip=0.12, belly=0.45, out=[ox + 0.3, 0.1, oz])
    for s, a in ((-1, -64), (1, 62)):                                               # a crimped wisp in front of each ear
        S.clump([(a, 0.46), (a * 1.05, 0.22, 0.06), (a * 0.96, 0.02, 0.06), (a * 1.06, -0.18, 0.08), (a, -0.36, 0.08)], 0.075, 0.045, (0.06, 0.09, 0.06, 0.1, 0.07), tip=0.1)
    W = Sculpt(res=0.02, k=0.03)                                                     # the scrunchie
    ax = np.array([0.72, 0.62, 0.0]); ax /= np.linalg.norm(ax)
    e1 = np.array([0, 0, 1.0]); e2 = np.cross(ax, e1)
    o = tie + ax * 0.12
    for k in range(12):
        d = e1 * cos(k * math.pi / 6) + e2 * sin(k * math.pi / 6)
        W.clump([('xyz', *(o + d * 0.12 - ax * 0.05)), ('xyz', *(o + d * 0.27)), ('xyz', *(o + d * 0.13 + ax * 0.07))], 0.085, 0.045, hug=False, root=0.8, tip=0.8, ridges=1, groove=0.3, out=list(d))
    return [S.piece('hair'), W.piece('hat')]


def twin_girl():
    """two round buns on top wound like rope, a straight fringe, a loose strand each side, ribbons round the buns"""
    S = Sculpt(seed=11)
    S.cap(line(0.45, 0.0, -0.36, f=40, sb=62), th=0.05)
    W = Sculpt(res=0.02, k=0.025)
    for s in (-1, 1):
        b = np.array([s * 0.5, 0.86, 0.1])
        for k in range(6):
            S.clump([('xyz', s * 0.015, 0.62, -0.4 + k * 0.17), ('xyz', s * 0.2, 0.68, -0.28 + 0.14 * k), ('xyz', b[0], 0.7, 0.1)], 0.13, 0.055, hug=False, root=0.6, tip=0.5, belly=0.5, out=[0, 1, 0.05])
        for k in range(8):
            a = 58 + 17 * k
            S.clump([(s * a, 0.06 - 0.045 * k), (s * (a - 2), 0.34), (s * (a * 0.9), 0.6), ('xyz', b[0], 0.7, 0.1)], 0.15, 0.055, (0.04, 0.08, 0.09, 0.1), root=0.6, tip=0.4, belly=0.5)
        S.blob(b + [0, 0.05, 0], [0.5, 0.46, 0.5])
        for j in range(7):                                                         # the bun: fat strands swirling from the tie up to the middle
            pts = []
            for i in range(7):
                f = i / 6
                t, el = rad(j * 360 / 7 + f * 150 * s), rad(-34 + 116 * f)
                pts.append(('xyz', b[0] + cos(el) * 0.27 * cos(t), b[1] + 0.05 + sin(el) * 0.25, b[2] + cos(el) * 0.27 * sin(t)))
            S.clump(pts, 0.12, 0.06, hug=False, root=0.8, tip=0.35, belly=0.4, ridges=2, groove=0.2, out=[0.01, 1, 0.02])
            it = S.items[-1]
            N = it['c'] - (b + [0, 0.05, 0]); it['N'] = N / np.linalg.norm(N, axis=1, keepdims=True); it['S'] = np.cross(it['T'], it['N'])
        S.clump([(s * 56, 0.48), (s * 64, 0.16), (s * 62, -0.16, 0.02), (s * 57, -0.4, 0.06)], 0.08, 0.05, (0.06, 0.08, 0.06, 0.08), tip=0.1)
        ringp = [('xyz', b[0] + cos(rad(t)) * 0.27, 0.72, b[2] + sin(rad(t)) * 0.27) for t in range(0, 361, 24)]
        W.clump(ringp, 0.045, 0.045, hug=False, root=1, tip=1, ridges=0, out=[0.01, 1, 0])
        bow(W, [b[0] + s * 0.02, 0.74, b[2] - 0.31], 0.62, out=(s * 0.1, 0.1, -1))
    for k, a in enumerate((-40, -27, -13, 0, 13, 27, 40)):                             # the straight fringe
        S.clump([('xyz', a * 0.007, 0.62, -0.26), (a, 0.57), (a, 0.37 + 0.012 * (k % 2))], 0.1, 0.055, (0.07, 0.12, 0.07), root=0.7, tip=0.5, belly=0.55)
    return [S.piece('hair'), W.piece('hat')]


def twin_boy():
    """a bowl cut: thick straight chunks from the crown to one even edge, with a cowlick that won't lie down"""
    S = Sculpt(seed=6)
    S.cap(line(0.45, 0.02, -0.3, f=44, sb=60), th=0.05)
    S.blob([0, 0.36, 0.05], [1.4, 0.98, 1.4])
    edge = lambda a: float(np.interp(abs(((a + 180) % 360) - 180), [0, 42, 62, 100, 180], [0.37, 0.36, 0.08, 0.0, -0.1]))
    for k in range(24):
        a = k * 15
        y = edge(a) + 0.012 * sin(k * 2.4)
        S.clump([('xyz', *polar(a, 0.86, 0.12)), ('xyz', *polar(a, 0.82, 0.42)), ('xyz', *polar(a, 0.6, 0.71)), ('xyz', *polar(a, max(y + 0.1, 0.42), 0.78)), ('xyz', *polar(a, y, 0.72))],
                0.135, 0.07, hug=False, root=0.35, tip=0.6, belly=0.6, ridges=2, out=[sin(rad(a)), 0.5, -cos(rad(a))])
    for k, (x, z, h) in enumerate(((0.05, 0.12, 0.3), (-0.05, 0.16, 0.24), (0.0, 0.05, 0.2))):
        S.clump([('xyz', 0, 0.8, 0.12), ('xyz', x, 0.86 + h * 0.6, z), ('xyz', x * 3.4, 0.86 + h, z + 0.12)], 0.07, 0.05, hug=False, root=0.9, tip=0.1, belly=0.3, out=[0.3, 0.2, -1])
    return [S.piece('hair')]


def lady():
    """a long thick plait over one shoulder and a soft violet beret worn to the side"""
    S = Sculpt(seed=3)
    S.cap(line(0.45, -0.1, -0.48, f=38, sb=62), th=0.05)
    S.blob([0.1, -0.1, 0.34], [1.24, 1.0, 0.74])
    for s in (-1, 1):                                                              # swept off the forehead, over the ears
        for k in range(4):
            a = 24 + 20 * k
            S.clump([('xyz', -0.12 + s * 0.03, 0.62, -0.42 + 0.12 * k), (s * a, 0.52), (s * (a + 22), 0.28 - 0.06 * k), (s * (a + 34), -0.04 - 0.1 * k)], 0.16, 0.065, (0.06, 0.12, 0.11, 0.08), root=0.5, tip=0.35, belly=0.5)
    for k in range(9):                                                             # the back, gathered round to her left shoulder (+x)
        a = 250 - k * 17
        S.clump([(a, 0.4, 0.06), (a - 4, 0.0, 0.1), (a - 18, -0.34, 0.12), ('xyz', 0.62, -0.62, 0.05)], 0.16, 0.075, (0.06, 0.11, 0.12, 0.12), root=0.6, tip=0.45, belly=0.5)
    track = [(0, .6, -.3, .1), (.14, .64, -.4, -.25), (.3, .66, -.52, -.62), (.42, .66, -.74, -.8), (1, .58, -1.8, -.78)]
    path = lambda f: np.array([np.interp(f, [q[0] for q in track], [q[j] for q in track]) for j in (1, 2, 3)])           # over the shoulder, down the chest
    n = 13
    for k in range(n):                                                             # the plait: fat strands crossing left and right
        s = 1 if k % 2 else -1
        f0, f1 = k / n, min(1, (k + 1.9) / n)
        p0, p1 = path(f0), path(f1)
        w = 0.15 * (1 - 0.35 * k / n)
        S.clump([('xyz', *(p0 + [s * w * 0.95, 0.03, 0.02])), ('xyz', *((p0 + p1) / 2 + [s * w * 0.55, 0, -0.06])), ('xyz', *(p1 + [-s * w * 0.35, 0, 0.0]))], w * 0.72, 0.09, hug=False, root=0.6, tip=0.4, belly=0.45, ridges=2, groove=0.18, out=[0, 0.1, -1])
    e = path(1.0)
    for k in range(5):
        S.clump([('xyz', *e), ('xyz', *(e + [(k - 2) * 0.035, -0.12, -0.03])), ('xyz', *(e + [(k - 2) * 0.05, -0.27, 0.0]))], 0.05, 0.05, hug=False, root=0.6, tip=0.1, belly=0.4, ridges=1, out=[0, 0, -1])
    H = Sculpt(res=0.024, k=0.05)
    H.blob([-0.14, 0.82, 0.1], [1.66, 0.42, 1.6])
    H.blob([-0.42, 0.76, 0.12], [1.0, 0.42, 1.2])
    H.clump([('xyz', -0.12, 1.0, 0.1), ('xyz', -0.1, 1.13, 0.1), ('xyz', -0.05, 1.17, 0.1)], 0.035, 0.035, hug=False, root=1, tip=0.8, ridges=0, out=[0, 0, -1])
    B = [{'shape': 'cyl', 'size': [1.36, 0.14, 1.36], 'pos': [0, 0.66, 0.03], 'c': 'hat', 'rot': [0, 0, 5]}]
    T = Sculpt(res=0.018, k=0.02)
    T.blob(e + [0, 0.0, 0], [0.2, 0.12, 0.2])
    return [S.piece('hair'), H.piece('hat'), T.piece('hat')] + B


STYLES = {'victory_rolls': mom, 'coils': coils, 'roller_set': duffy, 'shag_postcap': mailman, 'crimp_pony': bell, 'twin_buns': twin_girl, 'bowl_cut': twin_boy, 'beret_plait': lady}


def _make(n):
    return STYLES[n]()


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = want or list(STYLES)
    with ProcessPoolExecutor(4) as ex:
        jobs = {n: ex.submit(_make, n) for n in names}
        save({n: j.result() for n, j in jobs.items()})
