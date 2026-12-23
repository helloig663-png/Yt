"""Story 11 "Call From Tomorrow" hair: sculpted one-piece meshes (tools/hair_sculpt.py) -> shared/hair.json. Run from the repo root."""
import math
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt, polar, save

want = sys.argv[1:]


def line(front, side, back, f=42, sb=70):
    """hairline height by angle: forehead | temple | nape"""
    return lambda a: float(np.interp(abs(a), [0, f, sb, 105, 140, 180], [front, front, side, side, back, back]))


def mom():
    """long chestnut waves, centre part, curtain bangs sweeping off the face, half pulled back into a claw clip"""
    S = Sculpt(seed=5)
    S.cap(line(0.45, -0.1, -0.5, f=40, sb=66), th=0.05)
    S.blob([0, -0.3, 0.5], [1.12, 1.5, 0.5])                                         # body of the hair behind the neck
    for s in (-1, 1):
        for k, (z, a2, y2) in enumerate(((-0.42, 112, 0.36), (-0.3, 128, 0.42), (-0.14, 146, 0.46), (0.06, 164, 0.5))):   # top, combed back to the clip
            S.clump([('xyz', s * 0.02, 0.62, z), (s * (58 + 14 * k), 0.58 - 0.02 * k), (s * a2, y2), (s * 172, 0.3)], 0.2, 0.08, (0.05, 0.12, 0.12, 0.08), root=0.5, tip=0.5, belly=0.5)
        for k, (a1, a2, y2, w) in enumerate(((78, 84, -0.52, 0.17), (92, 100, -0.6, 0.19), (108, 118, -0.7, 0.2))):         # sides over the ears
            S.clump([(s * (a1 - 6), 0.52), (s * a1, 0.1), (s * a2, y2)], w, 0.09, (0.05, 0.11, 0.1), tip=0.4, belly=0.5)
        # curtain bangs: up off the parting, round the cheekbone, ends flicking back out
        S.clump([('xyz', s * 0.03, 0.62, -0.38), (s * 26, 0.56, 0.06), (s * 50, 0.3, 0.08), (s * 60, -0.04, 0.08), (s * 72, -0.3, 0.16)], 0.17, 0.08, (0.06, 0.13, 0.12, 0.09, 0.17), root=0.5, tip=0.12, belly=0.42)
        S.clump([('xyz', s * 0.04, 0.62, -0.3), (s * 42, 0.56, 0.06), (s * 62, 0.28, 0.08), (s * 70, -0.12, 0.08), (s * 78, -0.42, 0.14)], 0.17, 0.08, (0.07, 0.13, 0.13, 0.1, 0.14), root=0.5, tip=0.12, belly=0.45)
        # long front lengths: over the shoulder and down the chest, in an S wave
        for k, (x, dz, y, w) in enumerate(((0.5, 0.0, -1.42, 0.17), (0.66, 0.03, -1.22, 0.15))):
            S.clump([(s * (76 + 8 * k), 0.2, 0.08), (s * (68 + 8 * k), -0.35, 0.12), ('xyz', s * (x + 0.1), -0.62, -0.62 - dz), ('xyz', s * (x - 0.05), -0.95, -0.74), ('xyz', s * (x + 0.06), y + 0.14, -0.72), ('xyz', s * (x - 0.08), y, -0.76)],
                    w, 0.09, hug=False, tip=0.1, belly=0.5, out=[s * 0.45, 0.0, -1])
    for k in range(11):                                                             # the long back, waves ending at different heights
        u = (k - 5) / 5
        y = -1.45 + 0.22 * abs(u) + 0.07 * math.sin(k * 2.4)
        x = u * 0.6
        S.clump([(180 - u * 78, 0.34, 0.06), (180 - u * 72, -0.2, 0.12), ('xyz', x * 1.05, -0.66, 0.74 - 0.08 * abs(u)), ('xyz', x + 0.05 * math.sin(k * 1.7), -1.05, 0.8 - 0.06 * abs(u)), ('xyz', x * 0.96, y, 0.72)],
                0.17, 0.1, hug=False, tip=0.12, belly=0.55, out=[u * 0.5, 0, 1])
    c = Sculpt(res=0.02, k=0.03)                                                     # the claw clip, biting into the back of the hair
    for s in (-1, 1):
        c.clump([('xyz', -0.3, 0.32 + s * 0.1, 0.66), ('xyz', 0, 0.32 + s * 0.13, 0.77), ('xyz', 0.3, 0.32 + s * 0.1, 0.66)], 0.055, 0.06, hug=False, root=0.8, tip=0.8, ridges=0, out=[0, 0, 1])
        for k in range(5):
            x = -0.22 + k * 0.11
            z = 0.75 - 0.9 * x * x
            c.clump([('xyz', x, 0.32 + s * 0.13, z), ('xyz', x, 0.32 + s * 0.02, z - 0.02)], 0.03, 0.035, hug=False, ridges=0, out=[0, 0, 1])
    c.clump([('xyz', -0.12, 0.32, 0.74), ('xyz', 0.12, 0.32, 0.74)], 0.05, 0.05, hug=False, root=0.9, tip=0.9, ridges=0, out=[0, 0, 1])   # the hinge
    return [S.piece('hair'), c.piece('hat')]


def dad():
    """a side-parted quiff: faded sides, thick chunks rising off the forehead and rolling back down onto the crown; a short full beard"""
    S = Sculpt(seed=8)
    S.cap(lambda a: float(np.interp(abs(a), [0, 40, 58, 70, 86, 96, 130, 180], [0.46, 0.46, 0.3, -0.12, -0.12, 0.12, -0.24, -0.3])), th=0.035)
    S.blob([0.02, 0.58, 0.1], [1.04, 0.54, 1.02])                                      # body under the top
    for row, (n, z0, up, w, zb, yb) in enumerate(((8, -0.5, 0.3, 0.13, 0.3, 0.76), (7, -0.3, 0.27, 0.14, 0.62, 0.5), (7, -0.04, 0.21, 0.15, 0.74, 0.26))):
        for k in range(n):
            u = -1 + 2 * k / (n - 1)
            x = u * (0.43 if row == 0 else 0.46)
            z = z0 + 0.12 * u * u
            up_ = (up + 0.03 * math.sin(k * 2.3 + row)) * (1 - 0.35 * u * u) + 0.03 * u
            zb_ = zb - 0.2 * u * u
            S.clump([('xyz', x, 0.54, z), ('xyz', x * 1.02 + 0.02, 0.64 + up_ * 0.75, z - 0.05 + 0.05 * row), ('xyz', x + 0.06, 0.62 + up_, z * 0.6 + zb_ * 0.4), ('xyz', x * 0.95 + 0.08, 0.58 + up_ * 0.72, z * 0.25 + zb_ * 0.75), ('xyz', x * 0.85 + 0.08, yb, zb_)],
                    w, 0.085, hug=False, root=0.75, tip=0.25, belly=0.4, out=[u * 0.4, 1, 0.0 if row else -0.5])
    for k in range(9):                                                               # the crown, combed down over the back
        u = -1 + k / 4
        S.clump([('xyz', u * 0.36, 0.84 - 0.1 * u * u, 0.2), ('xyz', u * 0.44, 0.74 - 0.08 * u * u, 0.52 - 0.12 * u * u), ('xyz', u * 0.5, 0.48, 0.7 - 0.22 * u * u), ('xyz', u * 0.5, 0.2 + 0.03 * math.sin(k * 2.2), 0.62 - 0.2 * u * u)],
                0.13, 0.08, hug=False, root=0.4, tip=0.2, belly=0.5, out=[u * 0.6, 0.5, 1])
    for s in (-1, 1):                                                                # the sides of the quiff, swept straight back: no hollow under the top
        for k, (x, y) in enumerate(((0.5, 0.78), (0.56, 0.66), (0.6, 0.54))):
            S.clump([('xyz', s * (x - 0.16), y - 0.08, -0.44), ('xyz', s * x, y + 0.02, -0.12), ('xyz', s * x, y, 0.2), ('xyz', s * (x - 0.12), y - 0.1, 0.52)], 0.13, 0.09, hug=False, root=0.25, tip=0.3, belly=0.5, out=[s, 0.25, 0])
    for s in (-1, 1):                                                                # blends the top into the faded sides
        for k in range(5):
            S.clump([(s * (46 + 18 * k), 0.58), (s * (58 + 19 * k), 0.42), (s * (72 + 19 * k), 0.24)], 0.12, 0.04, (0.05, 0.05, 0.02), tip=0.2)
    B = Sculpt(seed=2, k=0.035)                                                      # the beard: trimmed short, combed down the jaw
    top = lambda a: float(np.interp(abs(a), [0, 26, 42, 60, 78, 90], [-0.36, -0.36, -0.31, -0.2, -0.04, 0.0]))
    for k in range(19):
        a = -86 + k * 9.55
        y1 = -0.6 + 0.12 * (abs(a) / 86) ** 2
        B.clump([(a, top(a)), (a, (top(a) + y1) / 2), (a * 0.94, y1)], 0.085, 0.04, (0.0, 0.03, 0.03 + 0.03 * (abs(a) < 35)), root=0.75, tip=0.35, belly=0.5, ridges=1, low=-0.6)
    for k in range(5):                                                               # a slightly fuller chin
        a = -28 + k * 14
        B.clump([(a, -0.42), (a * 0.95, -0.54), (a * 0.75, -0.65)], 0.1, 0.05, (0.02, 0.06, 0.05), root=0.7, tip=0.3, ridges=1)
    return [S.piece('hair'), B.piece('hair')]


def bea():
    """bouncy high pigtails with curled ends, a centre part and wispy bangs, big ribbon bows"""
    S = Sculpt(seed=11)
    S.cap(line(0.45, 0.0, -0.36, f=40, sb=62), th=0.05)
    for s in (-1, 1):
        for k in range(6):                                                          # combed from the parting to the tie
            z = -0.4 + k * 0.17
            S.clump([('xyz', s * 0.015, 0.62, z), (s * (52 + 13 * k), 0.56), (s * 98, 0.42)], 0.16, 0.06, (0.05, 0.1, 0.1), root=0.6, tip=0.5, belly=0.5)
        for k in range(5):                                                          # the nape combed up to the tie
            S.clump([(s * (176 - 17 * k), -0.3 + 0.03 * k), (s * (150 - 12 * k), 0.1), (s * 102, 0.36)], 0.15, 0.055, (0.03, 0.08, 0.1), root=0.6, tip=0.5, belly=0.5)
        S.clump([(s * 58, 0.5), (s * 66, 0.2), (s * 63, -0.14, 0.02), (s * 54, -0.3, 0.08)], 0.085, 0.05, (0.06, 0.08, 0.06, 0.1), tip=0.08)   # a loose wisp by the cheek
        S.blob([s * 0.98, 0.2, 0.1], [0.44, 0.62, 0.5])
        for k in range(9):                                                          # the bunch: springs out of the tie, falls, curls up at the end
            b = math.radians(k * 40)
            ox, oz = math.cos(b), math.sin(b)
            y = -0.42 + 0.1 * math.sin(k * 2.1)
            S.clump([('xyz', s * 0.66, 0.42, 0.08), ('xyz', s * (0.92 + 0.12 * ox), 0.5 + 0.03 * ox, 0.1 + 0.16 * oz), ('xyz', s * (1.04 + 0.22 * ox), 0.12, 0.1 + 0.28 * oz),
                     ('xyz', s * (0.98 + 0.14 * ox), y + 0.12, 0.1 + 0.18 * oz), ('xyz', s * (1.1 + 0.1 * ox), y - 0.02, 0.06 + 0.16 * oz), ('xyz', s * (1.22 + 0.06 * ox), y + 0.1, 0.04 + 0.14 * oz)],
                    0.14, 0.09, hug=False, root=0.45, tip=0.1, belly=0.42, out=[s * ox + 0.001, 0.1, oz])
    for a, y, w, sw in ((-34, 0.38, 0.12, -10), (-17, 0.36, 0.13, -5), (0, 0.39, 0.11, 4), (16, 0.35, 0.13, 6), (33, 0.38, 0.12, 10)):   # bangs
        S.clump([('xyz', a * 0.006, 0.62, -0.26), (a * 0.9, 0.56), (a + sw, y)], w, 0.06, (0.08, 0.13, 0.08), root=0.6, tip=0.14, belly=0.5)
    W = Sculpt(res=0.02, k=0.03)                                                     # the bows, facing forward on the ties
    for s in (-1, 1):
        o = np.array([s * 0.74, 0.5, -0.14])
        q = lambda x, y, z=0.0: ('xyz', o[0] + x, o[1] + y, o[2] + z)
        for t in (-1, 1):
            W.clump([q(0, 0), q(t * 0.16, 0.1, -0.05), q(t * 0.32, 0.12, 0.0)], 0.15, 0.055, hug=False, root=0.3, tip=0.55, belly=0.75, ridges=1, groove=0.35, out=[0, 0, -1])
            W.clump([q(0, 0), q(t * 0.1, -0.16, -0.02), q(t * 0.17, -0.34, 0.0)], 0.075, 0.03, hug=False, root=0.5, tip=0.5, belly=0.8, ridges=1, groove=0.3, out=[0, 0, -1])
        W.blob(o + [0, 0.01, -0.03], [0.17, 0.17, 0.15])
    return [S.piece('hair'), W.piece('hat')]


def milo():
    """short thick twists falling from the crown over a clean fade, big red gaming headphones"""
    S = Sculpt(res=0.021, seed=4, k=0.014)
    S.cap(lambda a: float(np.interp(abs(a), [0, 44, 60, 72, 84, 96, 130, 180], [0.44, 0.44, 0.28, -0.04, -0.04, 0.16, -0.16, -0.2])), th=0.03)
    S.blob([0, 0.6, 0.04], [1.12, 0.66, 1.12])
    rows = ((17, 0.44, 0.35, 0.2, 0.0), (15, 0.34, 0.48, 0.26, 11.0), (12, 0.22, 0.62, 0.3, 4.0), (8, 0.1, 0.76, 0.33, 20.0), (3, 0.03, 0.86, 0.33, 50.0))   # count, root radius, tip height, lift, turn
    for n, r, yt, lift, turn in rows:
        for k in range(n):
            a = turn + k * 360 / n + 4 * math.sin(k * 2.7)
            side = abs(((a + 180) % 360) - 180)
            y = yt + 0.035 * math.sin(k * 1.9 + n) + (0.13 if side < 40 and yt < 0.45 else 0.03 if side < 40 else 0)      # off the eyes
            rt = (0.7 if r > 0.3 else 0.58 if r > 0.2 else 0.4 if r > 0.05 else 0.18) + 0.05 * math.sin(k * 3.1)
            sw = 10 * math.sin(k * 1.3 + n)
            p0, p1, p2, p3 = polar(a, 0.6, r), polar(a, 0.66 + lift * 0.8, r + 0.12), polar(a + sw * 0.6, 0.62 + lift * 0.5, rt - 0.02), polar(a + sw, y, rt + 0.04)
            S.clump([('xyz', *p) for p in (p0, p1, p2, p3)], 0.092, 0.088, hug=False, root=0.9, tip=0.6, belly=0.6, ridges=2, groove=0.16,
                    out=[math.sin(math.radians(a)), 0.7, -math.cos(math.radians(a))], twist=300)
    Q = Sculpt(res=0.022, k=0.03)                                                    # the headphones
    arc = [('xyz', math.cos(math.radians(t)) * 0.88, 0.1 + math.sin(math.radians(t)) * 1.02, 0.06) for t in range(0, 181, 15)]
    Q.clump(arc, 0.12, 0.05, hug=False, root=1, tip=1, belly=0.5, ridges=0, out=[0.0, 0.001, 1.0], twist=0)
    Q.items[-1]['S'], Q.items[-1]['N'] = Q.items[-1]['N'], Q.items[-1]['S']            # the band is wide front to back, thin up and down
    for s in (-1, 1):
        Q.clump([('xyz', s * 0.86, 0.18, 0.06), ('xyz', s * 0.86, -0.02, 0.06)], 0.13, 0.05, hug=False, root=1, tip=1, ridges=0, out=[s, 0, 0])
    pads = []
    for s in (-1, 1):
        for w, d, x, c in ((0.62, 0.16, 0.66, [34, 34, 38]), (0.66, 0.15, 0.79, 'hat'), (0.5, 0.05, 0.88, 'hat'), (0.3, 0.05, 0.895, [240, 240, 244])):
            pads.append({'shape': 'cyl', 'size': [w, d, w], 'pos': [round(s * x, 3), -0.04, 0.06], 'rot': [0, 0, 90], 'c': c, 'plain': True})
    return [S.piece('hair'), Q.piece('hat')] + pads


STYLES = {'curtain_waves': mom, 'quiff_beard': dad, 'bow_bunches': bea, 'twists_phones': milo,
          'quiff': lambda: dad()[:1], 'twists': lambda: milo()[:1]}                    # the extras: Dad's quiff without the beard, Milo's twists without the headphones


def _make(n):
    return STYLES[n]()


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = want or list(STYLES)
    with ProcessPoolExecutor(4) as ex:                                               # one style per core
        jobs = {n: ex.submit(_make, n) for n in names}
        save({n: j.result() for n, j in jobs.items()})
