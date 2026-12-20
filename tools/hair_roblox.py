"""Roblox-catalog-style hair (user: "make the hair better" - the old styles were a few smooth blobs that read as helmets).

Every style is sculpted from many tapered, curved LOCKS (engine shape 'lock': root wide, tip a point) on a skull cap, so it reads
as clumps of hair like Roblox catalog hair; the engine gives hair a combed-strand texture and a soft sheen.
Coordinates: studs from the head centre; the classic head is a cylinder r 0.6, y -0.6..0.6; the face is the -Z side.
The (bigger) face's brows sit at y ~0.33: fringe tips stay at y >= 0.4 over the eyes so the face is never covered.
Angles: a = 0 is the front (-Z), +90 the character's left side (+X), 180 the back.
usage: python3 tools/hair_roblox.py   (adds/updates the r_* styles in shared/hair.json)
"""
import json
import math
import os

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PATH = os.path.join(ROOT, 'shared', 'hair.json')


def _euler_xyz(m):
    """three.js Euler 'XYZ' (degrees) from a 3x3 rotation matrix"""
    m13 = max(-1.0, min(1.0, m[0, 2]))
    y = math.asin(m13)
    if abs(m13) < 0.9999999:
        x = math.atan2(-m[1, 2], m[2, 2])
        z = math.atan2(-m[0, 1], m[0, 0])
    else:
        x = math.atan2(m[2, 1], m[1, 1])
        z = 0.0
    return [round(math.degrees(v), 2) for v in (x, y, z)]


def lock(root, tip, w, c='hair', depth=None, bend=0.22, out=None):
    """a lock of hair from root (wide) to tip (point); it is flattened against the head and curls outward by 'bend'"""
    r, t = np.array(root, float), np.array(tip, float)
    d = t - r
    L = float(np.linalg.norm(d))
    d /= L
    mid = (r + t) / 2
    o = np.array(out if out is not None else [mid[0], 0.0, mid[2]], float)   # outward from the head's axis
    if np.linalg.norm(o) < 1e-6:
        o = np.array([0, 0, -1.0])
    o = o - o.dot(d) * d
    if np.linalg.norm(o) < 1e-6:
        o = np.cross(d, [1, 0, 0])
    o /= np.linalg.norm(o)
    x = np.cross(d, o)
    m = np.column_stack([x, d, o])
    global _TONE
    _TONE += 1
    tone = round(0.86 + 0.28 * ((math.sin(_TONE * 12.9898) * 43758.5453) % 1.0), 3)   # each strand a shade lighter or darker
    mid = mid + o * (0.0025 * (_TONE % 5))          # every lock a hair further out than its neighbours: no two locks share a plane (no flicker)
    return {'shape': 'lock', 'size': [round(w, 3), round(L, 3), round(depth or w * 0.45, 3)], 'pos': [round(v, 3) for v in mid],
            'rot': _euler_xyz(m), 'c': c, 'bend': bend, 'tone': tone}


_TONE = 0


def strands(root, tip, w, c='hair', bend=0.22, depth=None, n=2, spread=0.55, out=None):
    """a lock plus n thinner strands laid over it, each a little longer or shorter and fanned out: reads as real hair"""
    r, t = np.array(root, float), np.array(tip, float)
    res = [lock(root, tip, w, c, depth=depth, bend=bend, out=out)]
    d = t - r
    side = np.cross(d, [0, 1, 0]) if abs(d[1]) < 0.95 * np.linalg.norm(d) else np.cross(d, [1, 0, 0])
    side = side / (np.linalg.norm(side) + 1e-9)
    radial = np.array([(r[0] + t[0]) / 2, 0, (r[2] + t[2]) / 2]); radial = radial / (np.linalg.norm(radial) + 1e-9)
    for k in range(n):
        f = (k - (n - 1) / 2) / max(1, (n - 1) / 2) if n > 1 else 0
        ln = 1.0 + 0.16 * math.sin((_TONE + k) * 2.3)
        o = side * f * w * spread + radial * 0.035
        res.append(lock((r + o * 0.4).tolist(), (r + d * ln + o).tolist(), w * 0.48, c, depth=(depth or w * 0.62) * 0.6, bend=bend * 1.2, out=out))
    return res


def P(a, r, y):
    """point at angle a (deg, 0 = front), radius r, height y"""
    return [math.sin(math.radians(a)) * r, y, -math.cos(math.radians(a)) * r]


def ball(size, pos, c='hair', rot=None, **kw):
    d = {'shape': 'ball', 'size': [round(v, 3) for v in size], 'pos': [round(v, 3) for v in pos], 'c': c}
    if rot:
        d['rot'] = rot
    d.update(kw)
    return d


def cyl(size, pos, c, rot=None, **kw):
    d = {'shape': 'cyl', 'size': [round(v, 3) for v in size], 'pos': [round(v, 3) for v in pos], 'c': c}
    if rot:
        d['rot'] = rot
    d.update(kw)
    return d


def dome(c='hair', y=0.38, h=0.66, w=1.32, z=0.14):
    """the skull cap: covers the crown, its front edge stops at the hairline (y ~0.42 on the forehead); temple locks close the gap
    between the fringe and the sides (no scalp showing)"""
    return [ball([w, h, w], [0, y, z], c)] + [lock(P(s * 64, 0.5, 0.6), P(s * 70, 0.63, 0.3), 0.34, c, bend=0.1) for s in (-1, 1)]


def back_shell(c='hair', y=0.12, h=1.08, z=0.2, w=1.3, d=1.0):
    h, w, d = h * 0.9, w * 0.93, d * 0.9                                               # stays inside the locks (no seam showing)
    """fills the back of the head behind the ears (never reaches the face)"""
    return [ball([w, h, d], [0, y, z], c)]


def ring(a0, a1, n, y_root, y_tip, r_root=0.6, r_tip=0.655, w=0.42, sweep=0.0, c='hair', bend=0.22, jitter=0.0, depth=None):
    """a row of locks round the head from angle a0 to a1, hanging from y_root to y_tip; sweep turns the tips round the head"""
    out = []
    for k in range(n):
        u = k / (n - 1) if n > 1 else 0.5
        a = a0 + (a1 - a0) * u
        j = jitter * math.sin(k * 2.7 + 1.3)
        out += strands(P(a, r_root, y_root), P(a + sweep + j * 10, r_tip, y_tip + j * 0.08), w * 1.3, c, depth=depth, bend=bend)
    return out


def fringe(angles, y_root=0.68, y_tip=0.41, r_root=0.26, r_tip=0.665, w=0.4, sweep=0.0, c='hair', bend=0.3, lens=None):
    """bangs over the forehead: locks from the crown down to just above the brows"""
    out = []
    for k, a in enumerate(angles):
        yt = y_tip if lens is None else y_tip + lens[k % len(lens)]
        out += strands(P(a, r_root, y_root), P(a + sweep, r_tip, yt), w * 1.3, c, bend=bend)   # wide: neighbours overlap, no gaps
    return out


def crown_tufts(n=5, c='hair', y=0.66, h=0.3, r=0.25, w=0.34, seed=1):
    """little tufts sticking up/back on the crown (messy look)"""
    out = []
    for k in range(n):
        a = k * 360 / n + seed * 37
        root = P(a, r * 0.6, y - 0.05)
        tip = P(a + 20, r + 0.18, y + h * (0.7 + 0.3 * math.sin(k * 1.7 + seed)))
        out.append(lock(root, tip, w, c, bend=0.3, out=[tip[0] - root[0], 0.4, tip[2] - root[2]]))
    return out


H = {}
# ---- short, neat (boys): side part, fringe swept to one side, tidy back and sideburns
H['r_short'] = (dome() + back_shell(h=1.0, y=0.16)
                + ring(82, 278, 12, 0.5, -0.02, w=0.44, bend=0.14)                      # the back and sides, tapering at the nape
                + fringe([-50, -32, -14, 4, 22, 40], sweep=16, lens=[0.0, 0.02, -0.01, 0.03, 0.0, 0.04], w=0.42)
                + [lock(P(s * 72, 0.6, 0.5), P(s * 78, 0.625, 0.04), 0.22, depth=0.12, bend=0.05) for s in (-1, 1)])  # sideburns in front of the ears
# ---- messy (boys): uneven fringe, tufts sticking out on the crown and at the back
H['r_messy'] = (dome(h=0.72, y=0.38) + back_shell(h=1.04, y=0.16)
                + ring(82, 278, 13, 0.52, -0.04, w=0.44, sweep=8, jitter=1.0, bend=0.26)
                + fringe([-52, -36, -18, 0, 18, 36, 52], sweep=-10, lens=[0.02, -0.02, 0.04, 0.0, 0.05, -0.01, 0.03], w=0.4, bend=0.4)
                + crown_tufts(6, seed=2)
                + [lock(P(s * 74, 0.6, 0.5), P(s * 82, 0.63, 0.04), 0.24, depth=0.13, bend=0.1) for s in (-1, 1)])
# ---- spiky (anime spikes swept up and back)
H['r_spiky'] = (dome(h=0.6, y=0.34) + back_shell(h=0.96, y=0.18)
                + ring(80, 280, 11, 0.45, 0.02, w=0.42, bend=0.15)
                + [lock(P(a, 0.36, 0.55), P(a * 1.15, 0.78, 0.98 - abs(a) / 400), 0.46, bend=-0.2, out=[0, 1, 0])
                   for a in (-60, -30, 0, 30, 60)]                                           # front spikes, up and out
                + [lock(P(a, 0.2, 0.6), P(a, 0.95, 0.75), 0.5, bend=-0.15, out=[0, 1, 0]) for a in (110, 145, 180, 215, 250)]   # back spikes
                + [lock(P(a, 0.1, 0.66), P(a + 10, 0.6, 1.08), 0.46, bend=-0.2, out=[0, 1, 0]) for a in (40, 100, 160, 220, 280, 340)]
                + fringe([-24, 0, 24], y_tip=0.46, sweep=0, w=0.34, bend=0.35))
# ---- curly (a round cloud of curls)
curls = []
for row, (y, r, n, s) in enumerate(((0.72, 0.18, 4, 0.42), (0.62, 0.48, 9, 0.44), (0.42, 0.64, 13, 0.44), (0.16, 0.68, 11, 0.42), (-0.1, 0.64, 9, 0.38))):
    for k in range(n):
        a = k * 360 / n + row * 17
        if row >= 2 and (a % 360 < 58 or a % 360 > 302):                                  # keep the face clear
            continue
        curls.append(ball([s, s * 0.92, s], P(a, r, y)))
H['r_curly'] = dome(h=0.76, y=0.4, w=1.38) + back_shell(h=1.08, y=0.14, w=1.36) + curls + \
    [ball([0.32, 0.3, 0.3], P(a, 0.62, 0.53)) for a in (-40, -15, 12, 38)]                # a row of small curls on the hairline
# ---- long and straight with bangs (girls): falls past the shoulders behind, side locks frame the face
H['r_long'] = (dome(h=0.7, y=0.38) + back_shell(h=1.0, y=0.12, d=1.04)
               + ring(100, 260, 11, 0.5, -1.45, r_tip=0.74, w=0.5, bend=0.12)            # the long fall down the back
               + ring(62, 98, 3, 0.52, -1.05, r_tip=0.72, w=0.42, bend=0.1) + ring(-98, -62, 3, 0.52, -1.05, r_tip=0.72, w=0.42, bend=0.1)   # side curtains
               + fringe([-46, -30, -15, 0, 15, 30, 46], sweep=0, w=0.36, lens=[0.03, 0.0, 0.02, -0.01, 0.02, 0.0, 0.03], bend=0.25))
# ---- ponytail high at the back, swept bangs, a band in the Path colour (hair2)
tail = []
for k in range(5):
    u = k / 4
    tail.append(lock([0, 0.62 - u * 0.15, 0.62 + u * 0.12], [0, 0.4 - u * 1.25, 0.82 + 0.1 * math.sin(u * 3)], 0.5 - u * 0.05, bend=0.18, out=[0, 0, 1]))
H['r_ponytail'] = (dome(h=0.66, y=0.36) + back_shell(h=0.96, y=0.18)
                   + ring(70, 290, 12, 0.5, 0.18, w=0.4, sweep=0, bend=0.1)                # pulled back tight
                   + fringe([-48, -30, -12, 6, 24], sweep=-18, w=0.42, lens=[0.0, 0.02, 0.0, 0.03, 0.05])
                   + [ball([0.62, 0.62, 0.62], [0, 0.6, 0.66]),                             # the gathered hair
                      cyl([0.5, 0.16, 0.5], [0, 0.6, 0.86], 'hair2', rot=[90, 0, 0], plain=True)]   # band
                   + [lock([0, 0.6, 0.92], [s * 0.18, -0.85, 1.0], 0.46, bend=0.25, out=[s * 0.3, 0, 1]) for s in (-1, 0, 1)])
# ---- pigtails low at the sides, centre parting
H['r_pigtails'] = (dome(h=0.68, y=0.36) + back_shell(h=1.0, y=0.14)
                   + ring(80, 280, 11, 0.5, 0.02, w=0.42, bend=0.1)
                   + fringe([-40, -22, 22, 40], sweep=0, w=0.4, lens=[0.02, 0.0, 0.0, 0.02])
                   + [lock([0, 0.62, -0.42], P(s * 30, 0.66, 0.48), 0.42, bend=0.3) for s in (-1, 1)]   # parted at the centre
                   + sum(([ball([0.44, 0.44, 0.44], [s * 0.72, 0.0, 0.18]),
                           cyl([0.38, 0.14, 0.38], [s * 0.82, -0.05, 0.2], 'hair2', rot=[0, 0, 90], plain=True),
                           lock([s * 0.86, -0.08, 0.2], [s * 1.0, -1.0, 0.28], 0.44, bend=0.35, out=[s, 0, 0]),
                           lock([s * 0.86, -0.08, 0.2], [s * 0.82, -0.9, 0.42], 0.36, bend=0.3, out=[s, 0, 0.5])] for s in (-1, 1)), []))
# ---- two buns on top
H['r_buns'] = (dome(h=0.68, y=0.36) + back_shell(h=1.0, y=0.14)
               + ring(75, 285, 12, 0.5, 0.0, w=0.42, bend=0.12)
               + fringe([-44, -26, -8, 10, 28, 44], sweep=8, w=0.38, lens=[0.02, 0.0, 0.03, 0.0, 0.02, 0.04])
               + sum(([ball([0.62, 0.6, 0.62], [s * 0.42, 0.78, 0.12])]
                      + [lock([s * 0.42 + math.cos(k * 1.6) * 0.18, 0.92, 0.12 + math.sin(k * 1.6) * 0.18],
                              [s * 0.42 + math.cos(k * 1.6 + 1.4) * 0.3, 0.74, 0.12 + math.sin(k * 1.6 + 1.4) * 0.3], 0.22, bend=0.3,
                              out=[math.cos(k * 1.6 + 0.7), 0.3, math.sin(k * 1.6 + 0.7)]) for k in range(4)]   # the twist of the bun
                      for s in (-1, 1)), []))
# ---- a sporty cap (hat colour) with hair showing at the sides and back
H['r_cap'] = (back_shell(h=0.96, y=0.12) + ring(84, 276, 12, 0.46, -0.02, w=0.42, bend=0.16)
              + [ball([1.34, 0.66, 1.34], [0, 0.54, 0.04], 'hat'),
                 cyl([1.36, 0.1, 1.36], [0, 0.46, 0.04], 'hat'),
                 {'shape': 'block', 'size': [0.95, 0.07, 0.6], 'pos': [0, 0.47, -0.88], 'rot': [-10, 0, 0], 'c': 'hat', 'noShadow': True},   # the peak, above the brows
                 ball([0.14, 0.08, 0.14], [0, 0.88, 0.04], 'hat')]
              + [lock(P(s * 74, 0.6, 0.44), P(s * 78, 0.625, 0.04), 0.22, depth=0.12, bend=0.05) for s in (-1, 1)])
# ---- a knitted beanie (hat colour) folded at the brim, hair poking out
H['r_beanie'] = (back_shell(h=0.9, y=0.1) + ring(84, 276, 12, 0.44, -0.06, w=0.42, sweep=6, bend=0.22)
                 + [ball([1.36, 0.86, 1.38], [0, 0.56, 0.06], 'hat'),
                    cyl([1.42, 0.22, 1.44], [0, 0.48, 0.06], 'hat'),
                    ball([0.36, 0.34, 0.36], [0, 1.02, 0.08], 'hat')]
                 + [lock(P(s * 74, 0.6, 0.44), P(s * 80, 0.625, 0.04), 0.22, depth=0.12, bend=0.05) for s in (-1, 1)])
# ---- a bucket hat (hat colour) over short hair
H['r_bucket'] = (back_shell(h=0.9, y=0.1) + ring(84, 276, 12, 0.46, -0.04, w=0.42, bend=0.18)
                 + [cyl([1.3, 0.56, 1.3], [0, 0.76, 0.04], 'hat', taper=0.86),
                    cyl([1.86, 0.07, 1.86], [0, 0.5, 0.04], 'hat', noShadow=True)]
                 + [lock(P(s * 74, 0.6, 0.44), P(s * 80, 0.625, 0.04), 0.22, depth=0.12, bend=0.05) for s in (-1, 1)])
# ---- teachers: a neat grey bun with swept-back strands; a horseshoe of short hair round a bald crown
H['r_granny_bun'] = (dome(h=0.62, y=0.36) + back_shell(h=0.98, y=0.16)
                     + [lock(P(a, 0.5, 0.48), [math.sin(math.radians(a)) * 0.3, 0.66, 0.5], 0.36, bend=0.3, out=[0, 1, 0]) for a in (-60, -35, -12, 12, 35, 60)]   # combed back
                     + ring(80, 280, 11, 0.46, 0.0, w=0.4, bend=0.1)
                     + [ball([0.66, 0.6, 0.66], [0, 0.66, 0.6])]
                     + [lock([math.cos(k * 1.57) * 0.2, 0.8, 0.6 + math.sin(k * 1.57) * 0.2], [math.cos(k * 1.57 + 1.4) * 0.34, 0.62, 0.62 + math.sin(k * 1.57 + 1.4) * 0.3],
                             0.22, bend=0.3, out=[math.cos(k * 1.57 + 0.7), 0.2, math.sin(k * 1.57 + 0.7)]) for k in range(4)])
H['r_horseshoe'] = (ring(68, 292, 14, 0.36, -0.06, w=0.42, r_root=0.6, r_tip=0.66, bend=0.3)
                    + [ball([0.3, 0.42, 0.34], P(s * 88, 0.6, 0.14)) for s in (-1, 1)]
                    + [lock(P(s * 80, 0.6, 0.3), P(s * 112, 0.72, 0.3), 0.3, bend=0.3) for s in (-1, 1)])   # tufts over the ears

# ---- swept back (older man, full head of hair): combed from the hairline over the top to the back
sw = dome(h=0.7, y=0.38) + back_shell(h=1.0, y=0.14) + ring(84, 276, 12, 0.48, -0.02, w=0.42, bend=0.14)
for a in (-50, -30, -10, 10, 30, 50):
    sw += strands(P(a, 0.6, 0.5), [math.sin(math.radians(a)) * 0.42, 0.62, 0.48], 0.46, bend=0.28, out=[0, 1, 0])
sw += [lock(P(s * 76, 0.6, 0.46), P(s * 82, 0.625, 0.06), 0.22, depth=0.12, bend=0.05) for s in (-1, 1)]
H['r_swept'] = sw

# ---- Series 117 main cast
# Draven: black hair swept up into spikes with crimson tips, a black sweatband (hat colour) with a crimson stripe
dr = dome(h=0.62, y=0.36) + back_shell(h=0.96, y=0.18) + ring(84, 276, 12, 0.46, 0.0, w=0.42, bend=0.14)
for k, a in enumerate((-64, -40, -16, 8, 32, 56, 110, 150, 180, 210, 250)):
    back = abs(a) > 90
    root = P(a, 0.3 if not back else 0.45, 0.62 if not back else 0.5)
    mid = P(a * (1.05 if not back else 1.0), 0.62 if not back else 0.86, 1.0 - abs(a) / 500 if not back else 0.78)
    dr.append(lock(root, mid, 0.5, bend=-0.12, out=[0, 1, 0]))
    tip = [mid[0] + (mid[0] - root[0]) * 0.55, mid[1] + (mid[1] - root[1]) * 0.55, mid[2] + (mid[2] - root[2]) * 0.55]
    dr.append(lock([root[0] * 0.25 + mid[0] * 0.75, root[1] * 0.25 + mid[1] * 0.75, root[2] * 0.25 + mid[2] * 0.75], tip, 0.32, c='hair2', bend=-0.1, out=[0, 1, 0]))
dr += [cyl([1.33, 0.17, 1.33], [0, 0.47, 0.03], 'hat'), cyl([1.345, 0.05, 1.345], [0, 0.47, 0.03], 'hair2', plain=True)]
dr += [lock(P(s * 74, 0.6, 0.4), P(s * 80, 0.625, 0.04), 0.22, depth=0.12, bend=0.05) for s in (-1, 1)]
H['r_draven'] = dr
# Mr Sable: slicked-back silver hair under his mortarboard, neat at the temples and the nape
_old = json.load(open(PATH)).get('mortarboard', [])
H['r_mortarboard'] = (back_shell(h=0.94, y=0.14)
                      + [lock(P(a, 0.62, 0.42), [math.sin(math.radians(a)) * 0.56, 0.36, 0.62], 0.44, bend=0.12) for a in (-100, -78, 78, 100)]   # swept back at the sides
                      + ring(120, 240, 7, 0.4, -0.06, w=0.42, bend=0.12)
                      + [lock(P(s * 76, 0.6, 0.44), P(s * 80, 0.625, 0.08), 0.22, depth=0.12, bend=0.05) for s in (-1, 1)]
                      + [q for q in _old if q.get('c') != 'hair'])
# The Preservation girl: a sleek blunt bob to the jaw, straight bangs, a gold clip (hat colour)
H['r_bob'] = (dome(h=0.7, y=0.38) + back_shell(h=1.0, y=0.06, d=1.0)
              + ring(64, 296, 15, 0.5, -0.42, r_tip=0.68, w=0.44, bend=-0.16)               # the bob, ends curling under
              + fringe([-48, -32, -16, 0, 16, 32, 48], sweep=0, w=0.36, lens=[0.0, 0.01, 0.0, 0.01, 0.0, 0.01, 0.0], bend=0.2)
              + [{'shape': 'block', 'size': [0.34, 0.12, 0.1], 'pos': [0.4, 0.58, -0.67], 'rot': [0, 0, -20], 'c': 'hat'}])

if __name__ == '__main__':
    hair = json.load(open(PATH))
    hair.update(H)
    json.dump(hair, open(PATH, 'w'), indent=1)
    print('hair styles:', ', '.join(f'{k} ({len(v)} pieces)' for k, v in H.items()))
