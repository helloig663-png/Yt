"""Generate shared/models.json: small Roblox-style part models used as story props (dragons, eggs, backpack...).

Each model is a list of parts in MODEL space (studs): y up, the model's front is -Z (same as actors), origin on the ground
(or at the attach point for hand/back props). Part schema = map parts (shape/size/pos/rot/color/mat) plus:
  c      instead of color: 'main' | 'accent' | 'belly' -> taken from the prop's colors (one model, many colourings)
  tag    'wingL' | 'wingR' (flap around `pivot`), 'light' (spotlight pointing -Z), 'beam' (soft light cone)
  pivot  [x,y,z] rotation centre for tagged parts
Both the preview (preview/engine.js) and Studio (StoryDirector) build props from this file.
usage: python3 tools/gen_models.py
"""
import json
import math
import os

M = {}


def P(shape, size, pos, color=None, mat='SmoothPlastic', rot=None, **kw):
    p = {'shape': shape, 'size': size, 'pos': pos, 'mat': mat}
    if isinstance(color, str):
        p['c'] = color
    else:
        p['color'] = color or [200, 200, 200]
    if rot:
        p['rot'] = rot
    p.update(kw)
    return p


# ---------------------------------------------------------------- dragon (scale 1 = about pony size; bus-size ~ scale 2.6)
def dragon(face='normal'):
    """Brick-built, chibi Roblox-style dragon: blocks + wedges, big head, big eyes. face='laugh': eyes squeezed shut, jaw open."""
    d = []
    B = lambda size, pos, c, **kw: d.append(P('Block', size, pos, c, **kw))
    Wg = lambda size, pos, c, **kw: d.append(P('Wedge', size, pos, c, **kw))
    B([2.6, 2.3, 3.6], [0, 2.45, 0.3], 'main')                       # body
    B([2.1, 0.14, 3.0], [0, 1.25, 0.3], 'belly')                     # belly underside
    B([2.0, 1.5, 0.14], [0, 2.4, -1.52], 'belly')                    # chest plate
    for k in range(3):
        B([2.04, 0.08, 0.16], [0, 1.85 + k * 0.45, -1.6], [0, 0, 0], transp=0.82)  # belly plate lines
    B([1.5, 1.7, 1.5], [0, 3.9, -1.25], 'main', rot=[-12, 0, 0])     # neck
    B([2.5, 2.1, 2.4], [0, 5.15, -1.85], 'main')                     # head
    B([1.9, 1.1, 1.3], [0, 4.65, -3.55], 'main')                     # snout
    if face == 'laugh':
        B([1.8, 0.35, 1.25], [0, 3.85, -3.3], 'belly', rot=[-22, 0, 0])  # lower jaw dropped open
        B([1.5, 0.62, 0.9], [0, 4.12, -3.45], [70, 16, 22])              # open mouth (dark red inside)
        B([1.0, 0.16, 0.75], [0, 3.95, -3.6], [240, 110, 130], rot=[-18, 0, 0])   # big tongue
    else:
        B([1.8, 0.35, 1.25], [0, 4.2, -3.5], 'belly')                    # lower jaw
        B([0.5, 0.08, 0.06], [0, 4.42, -4.22], [40, 20, 20])             # smile line
    for s in (-1, 1):
        B([0.26, 0.2, 0.06], [s * 0.42, 4.95, -4.22], [30, 18, 18])          # nostril
        if face == 'laugh':   # ^ ^ eyes squeezed shut + happy tears + blush
            # ^ eyes (two strokes meeting at the top)
            B([0.58, 0.18, 0.08], [s * 0.62 - 0.19, 5.62, -3.07], [22, 22, 28], rot=[0, 0, 38])
            B([0.58, 0.18, 0.08], [s * 0.62 + 0.19, 5.62, -3.07], [22, 22, 28], rot=[0, 0, -38])
            B([0.14, 0.26, 0.05], [s * 1.05, 5.15, -3.08], [140, 210, 255])       # tear of laughter
            B([0.4, 0.2, 0.04], [s * 0.85, 4.95, -3.1], [255, 140, 150], transp=0.3)  # blush
            B([0.5, 0.12, 0.06], [s * 0.62, 6.08, -3.08], 'accent', rot=[0, 0, s * -12])  # brows relaxed, raised
        else:
            B([0.78, 0.9, 0.08], [s * 0.62, 5.45, -3.06], [255, 255, 255])       # eye white
            B([0.46, 0.64, 0.06], [s * 0.66, 5.4, -3.12], [22, 22, 28])          # pupil
            B([0.18, 0.18, 0.04], [s * 0.56, 5.6, -3.16], [255, 255, 255])       # glint
            B([0.5, 0.12, 0.06], [s * 0.62, 6.0, -3.08], 'accent', rot=[0, 0, s * -12])  # brow
        Wg([0.4, 1.1, 0.8], [s * 0.75, 6.65, -1.35], 'accent', rot=[-15, 0, 0])     # horn
        Wg([0.16, 0.8, 1.0], [s * 1.38, 5.35, -1.5], 'accent', rot=[0, 0, s * -70])  # ear fin
        for z in (-0.95, 1.45):                                              # legs + feet + claws
            B([0.95, 1.35, 0.95], [s * 0.85, 0.68, z], 'main')
            B([1.05, 0.38, 1.3], [s * 0.85, 0.19, z - 0.2], 'main')
            for c in (-0.3, 0.0, 0.3):
                B([0.18, 0.18, 0.2], [s * 0.85 + c, 0.12, z - 0.9], [245, 240, 225])
        tag = 'wingR' if s > 0 else 'wingL'
        piv = [s * 1.2, 3.4, 0.0]
        B([2.6, 0.32, 0.32], [s * 2.1, 4.75, -0.35], 'main', rot=[0, 0, s * 52], tag=tag, pivot=piv)          # wing arm
        B([2.5, 0.12, 2.3], [s * 2.05, 4.68, 0.85], 'accent', rot=[0, 0, s * 52], tag=tag, pivot=piv)       # membrane (in the arm's plane)
        Wg([0.12, 1.3, 1.6], [s * 2.55, 5.25, 2.6], 'accent', rot=[0, 90 * s, s * 52], tag=tag, pivot=piv)  # trailing tip
        B([1.6, 0.2, 0.2], [s * 2.8, 5.35, 0.55], 'main', rot=[0, -s * 35, s * 52], tag=tag, pivot=piv)    # finger bone
    for k, (z, y, w, h) in enumerate([(2.55, 2.15, 1.35, 1.15), (3.75, 1.85, 1.0, 0.85), (4.85, 1.6, 0.7, 0.6)]):
        B([w, h, 1.3], [0, y, z], 'main', rot=[8 + k * 4, 0, 0])      # tail
    Wg([0.2, 1.0, 1.0], [0, 1.65, 5.75], 'accent', rot=[90, 0, 0])   # tail spade
    Wg([0.2, 1.0, 1.0], [0, 1.45, 5.75], 'accent', rot=[-90, 0, 0])
    for (z, y) in [(-0.6, 3.75), (0.5, 3.75), (1.6, 3.65), (2.6, 2.85), (3.7, 2.4), (-1.85, 6.3)]:
        Wg([0.2, 0.6, 0.75], [0, y, z], 'accent')                    # back spikes
    return d


M['dragon'] = dragon()
M['dragon_laugh'] = dragon('laugh')

# ---------------------------------------------------------------- eggs
def egg_r(u):
    """egg radius (0..0.5) at height u in 0..1; same profile as EGG_R in preview/engine.js"""
    u = min(1.0, max(0.0, u))
    return math.sqrt(u * (1 - u)) * (1.07 - 0.14 * u)


def _euler_xyz(m):
    """3x3 rotation matrix -> (rx, ry, rz) degrees with M = Rx*Ry*Rz (CFrame.Angles / three.js 'XYZ')"""
    y = math.asin(max(-1, min(1, m[0][2])))
    if abs(m[0][2]) < 0.9999:
        x = math.atan2(-m[1][2], m[2][2]); z = math.atan2(-m[0][1], m[0][0])
    else:
        x = math.atan2(m[2][1], m[1][1]); z = 0
    return [round(math.degrees(x), 2), round(math.degrees(y), 2), round(math.degrees(z), 2)]


def _ry(a):
    c, s_ = math.cos(a), math.sin(a)
    return [[c, 0, s_], [0, 1, 0], [-s_, 0, c]]


def _rx(a):
    c, s_ = math.cos(a), math.sin(a)
    return [[1, 0, 0], [0, c, -s_], [0, s_, c]]


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def egg_parts(mat='SmoothPlastic', H=1.3, Wd=1.0, part='all', seed=5, stone=False):
    """Dragon egg like a fantasy prop: overlapping scales (top 2/3, dark 'main' at the top -> 'accent'),
    rough pitted 'belly' base with dark 'pit' dimples. part: 'all' | 'bottom' | 'top' (hatched halves)."""
    import random as _r
    R = _r.Random(seed)
    cut = 0.56                                   # where the shell breaks when it hatches
    keep = (lambda u: True) if part == 'all' else (lambda u: u < cut) if part == 'bottom' else (lambda u: u >= cut)
    e = []
    shell_mat = 'Slate' if not stone else 'Slate'
    if part == 'all':
        e.append(P('Egg', [Wd, H, Wd], [0, H / 2, 0], 'belly', mat=shell_mat))
    elif part == 'bottom':   # a cup: squashed egg + hollow dark inside
        e.append(P('Egg', [Wd, H * 1.0, Wd], [0, H * 0.5, 0], 'belly', mat=shell_mat, clipTop=cut))
        e.append(P('Cylinder', [0.04, Wd * 0.86, Wd * 0.86], [0, H * cut - 0.02, 0], [40, 24, 20], rot=[0, 0, 90]))
    else:                    # the cap that flies off
        e.append(P('Egg', [Wd, H, Wd], [0, H / 2, 0], 'belly', mat=shell_mat, clipBottom=cut))
    # scales: rows of thin overlapping plates, tilted like shingles
    rows = 11
    for ri in range(rows):
        u = 0.34 + (0.97 - 0.34) * ri / (rows - 1)
        if not keep(u):
            continue
        rad = egg_r(u) * Wd
        drdu = (egg_r(u + 0.01) - egg_r(u - 0.01)) / 0.02 * Wd / H
        n = max(5, round(2 * math.pi * rad / 0.16))
        key = 'main' if u > 0.72 else 'accent'
        w = min(0.24, 2 * math.pi * rad / n * 1.25)
        for k in range(n):
            th = 2 * math.pi * (k + 0.5 * (ri % 2)) / n
            nx, nz, ny = math.cos(th), math.sin(th), -drdu
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            nx, ny, nz = nx / ln, ny / ln, nz / ln
            x, y, z = rad * math.cos(th), u * H, rad * math.sin(th)
            yaw = math.atan2(math.cos(th), math.sin(th))
            pitch = -math.asin(ny) - math.radians(14)            # bottom edge lifts out = shingle overlap
            rot = _euler_xyz(_mm(_ry(yaw), _rx(pitch)))
            off = 0.018
            e.append(P('Ball', [w, 0.2, 0.05], [x + nx * off, y + ny * off - 0.015, z + nz * off], key, mat=mat, rot=rot))
    # pits in the rough base
    for k in range(40):
        u = R.uniform(0.08, 0.36)
        if not keep(u):
            continue
        th = R.uniform(0, 2 * math.pi)
        rad = egg_r(u) * Wd
        x, y, z = rad * math.cos(th), u * H, rad * math.sin(th)
        r = R.uniform(0.03, 0.06)
        f = (rad - (r - 0.006)) / rad                     # sunk: only a thin dark cap shows = a dimple
        e.append(P('Ball', [r * 2] * 3, [x * f, y, z * f], 'pit', mat=shell_mat))
    if part != 'bottom':
        e.append(P('Ball', [0.22, 0.08, 0.22], [0, H - 0.02, 0], 'main', mat=mat))   # top scale cap
    return e


def _surf(u, th, H, Wd, out):
    """point and outward normal on the egg surface (+out studs above it) at height u (0..1), angle th; th = -90 deg faces -Z (front)"""
    rad = egg_r(u) * Wd
    drdu = (egg_r(u + 0.01) - egg_r(u - 0.01)) / 0.02 * Wd / H
    nx, nz, ny = math.cos(th), math.sin(th), -drdu
    ln = math.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln
    return [rad * math.cos(th) + nx * out, u * H + ny * out, rad * math.sin(th) + nz * out], [nx, ny, nz]


def crack_path(pts, H=1.3, Wd=1.0, color=(24, 14, 10), w=0.045, out=0.075, mat='SmoothPlastic'):
    """a crack drawn on the shell: thin plates through (u, th_degrees) points, lying on the surface over the scales"""
    e = []
    for (u1, t1), (u2, t2) in zip(pts, pts[1:]):
        a, na = _surf(u1, math.radians(t1), H, Wd, out)
        b, nb = _surf(u2, math.radians(t2), H, Wd, out)
        d = [b[i] - a[i] for i in range(3)]
        L = math.sqrt(sum(v * v for v in d))
        X = [v / L for v in d]
        nm = [(na[i] + nb[i]) / 2 for i in range(3)]
        k = sum(nm[i] * X[i] for i in range(3))
        Z = [nm[i] - k * X[i] for i in range(3)]
        zl = math.sqrt(sum(v * v for v in Z)); Z = [v / zl for v in Z]
        Y = [Z[1] * X[2] - Z[2] * X[1], Z[2] * X[0] - Z[0] * X[2], Z[0] * X[1] - Z[1] * X[0]]
        m = [[X[0], Y[0], Z[0]], [X[1], Y[1], Z[1]], [X[2], Y[2], Z[2]]]
        e.append(P('Block', [L + w * 0.6, w, 0.03], [(a[i] + b[i]) / 2 for i in range(3)], list(color), mat=mat, rot=_euler_xyz(m)))
    return e


# crack stages for a realistic hatch: one crack on the front -> cracks running all the way round the break line,
# branches, glowing light inside and chipped holes -> the top breaks off (egg_top) at u = 0.56
C1 = [(0.80, -96), (0.74, -88), (0.69, -97), (0.63, -86), (0.58, -95), (0.53, -89)]
C1b = [(0.69, -97), (0.66, -108), (0.62, -114)]
RING = [(0.56 + (0.035 if k % 2 else -0.03), -95 + k * 18) for k in range(21)]
BR = [[(0.56, -59), (0.63, -52), (0.70, -60), (0.75, -51)], [(0.56, 31), (0.64, 38), (0.71, 30)],
      [(0.56, 121), (0.62, 128), (0.69, 119), (0.74, 127)], [(0.56, -149), (0.50, -142), (0.45, -150)],
      [(0.56, 211), (0.62, 218), (0.67, 210)]]
GLOW = [255, 196, 90]


def egg_cracked(stage, H=1.3, Wd=1.0):
    e = egg_parts(H=H, Wd=Wd)
    e += crack_path(C1, H, Wd) + crack_path(C1b, H, Wd, w=0.035)
    if stage >= 2:
        e += crack_path(RING, H, Wd)
        for b in BR:
            e += crack_path(b, H, Wd, w=0.035)
        # light leaking out of the cracks (thin glowing line inside the dark one)
        e += crack_path(C1, H, Wd, color=GLOW, w=0.018, out=0.082, mat='Neon') + crack_path(RING, H, Wd, color=GLOW, w=0.018, out=0.082, mat='Neon')
        for (u, th) in [(0.57, -40), (0.55, 70), (0.58, 160)]:   # chipped-out holes on the break line
            c, nrm = _surf(u, math.radians(th), H, Wd, 0.05)
            e.append(P('Ball', [0.16, 0.12, 0.16], c, [255, 170, 70], 'Neon'))
    return e


egg = egg_parts()
M['egg_c1'] = egg_cracked(1)
M['egg_c2'] = egg_cracked(2)
M['egg_bottom'] = egg_parts(part='bottom')
M['egg_top'] = egg_parts(part='top')
M['egg'] = egg
M['egg_stone'] = [dict(p, c=None, color={'main': [112, 112, 116], 'accent': [128, 128, 132], 'belly': [138, 136, 132], 'pit': [92, 92, 96]}[p['c']], mat='Slate') if p.get('c') else p for p in egg_parts(stone=True, seed=9)] + \
    [P('Cylinder', [0.6, 1.6, 1.6], [0, -0.3, 0], [150, 146, 140], 'Concrete', rot=[0, 0, 90])]  # little pedestal
M['egg_shell'] = [P('Ball', [1.0, 0.5, 1.0], [0, 0.25, 0], 'main'),
                  P('Wedge', [0.3, 0.35, 0.3], [-0.25, 0.6, 0], 'main'), P('Wedge', [0.3, 0.3, 0.3], [0.22, 0.58, 0.1], 'main', rot=[0, 90, 0])]

# ---------------------------------------------------------------- carried props (origin = attach point)
def backpack():
    """School backpack, open at the top so the egg peeks out. Origin = attach point (bone 'back' + [0,0,0.45]);
    -Z faces Ren's back, +Z faces away. Straps go over the shoulders (torso top = y 1) down the chest."""
    RED, DARK, NAVY, ZIP, BLK = [204, 48, 48], [150, 32, 36], [38, 52, 96], [222, 222, 228], [28, 28, 32]
    b = [P('Block', [1.5, 1.3, 0.82], [0, -0.1, 0], RED, 'Fabric'),                     # body
         P('Cylinder', [1.5, 0.82, 0.82], [0, -0.75, 0], RED, 'Fabric'),                # rounded bottom
         P('Block', [1.3, 0.04, 0.62], [0, 0.57, 0], [34, 14, 16])]                    # dark inside
    for (sz, pos) in [([1.5, 0.26, 0.1], [0, 0.68, 0.36]), ([1.5, 0.26, 0.1], [0, 0.68, -0.36]),
                      ([0.1, 0.26, 0.82], [-0.7, 0.68, 0]), ([0.1, 0.26, 0.82], [0.7, 0.68, 0])]:
        b.append(P('Block', sz, pos, DARK, 'Fabric'))                                  # open rim
    for (sz, pos) in [([1.52, 0.05, 0.06], [0, 0.83, 0.36]), ([1.52, 0.05, 0.06], [0, 0.83, -0.36]),
                      ([0.06, 0.05, 0.82], [-0.7, 0.83, 0]), ([0.06, 0.05, 0.82], [0.7, 0.83, 0])]:
        b.append(P('Block', sz, pos, ZIP, 'Metal'))                                    # unzipped zipper
    b += [P('Block', [0.08, 0.24, 0.04], [0.55, 0.68, 0.43], ZIP, 'Metal'), P('Block', [0.08, 0.24, 0.04], [-0.35, 0.68, 0.43], ZIP, 'Metal'),
          P('Block', [1.16, 0.78, 0.24], [0, -0.42, 0.51], NAVY, 'Fabric'),             # front pocket
          P('Block', [1.18, 0.12, 0.26], [0, -0.03, 0.52], DARK, 'Fabric'),
          P('Block', [1.06, 0.04, 0.04], [0, -0.1, 0.64], ZIP, 'Metal'),
          P('Block', [0.07, 0.2, 0.03], [0.42, -0.22, 0.65], ZIP, 'Metal'),
          P('Ball', [0.34, 0.34, 0.06], [-0.3, -0.48, 0.64], [250, 206, 58]),          # yellow patch
          P('Ball', [0.05, 0.08, 0.02], [-0.36, -0.45, 0.67], BLK), P('Ball', [0.05, 0.08, 0.02], [-0.24, -0.45, 0.67], BLK),
          P('Block', [0.18, 0.56, 0.6], [-0.84, -0.5, 0], NAVY, 'Fabric'),           # side pockets
          P('Block', [0.18, 0.56, 0.6], [0.84, -0.5, 0], NAVY, 'Fabric'),
          P('Cylinder', [0.72, 0.3, 0.3], [0.86, -0.22, 0], [70, 196, 206], rot=[0, 0, 90]),   # water bottle
          P('Cylinder', [0.14, 0.22, 0.22], [0.86, 0.2, 0], [245, 245, 245], rot=[0, 0, 90])]
    for x in (-0.6, 0.6):                                                              # shoulder straps
        b += [P('Block', [0.28, 0.3, 0.1], [x, 0.95, -0.44], BLK, 'Fabric'),
              P('Block', [0.28, 0.1, 1.12], [x, 1.07, -0.96], BLK, 'Fabric'),
              P('Block', [0.28, 1.25, 0.08], [x, 0.42, -1.5], BLK, 'Fabric'),
              P('Block', [0.2, 0.16, 0.1], [x, 0.0, -1.54], [90, 90, 96], 'Metal')]
    return b


M['backpack'] = backpack()
M['flashlight'] = [P('Cylinder', [1.0, 0.32, 0.32], [0, 0, -0.3], [40, 40, 44], 'Metal', rot=[0, 90, 0]),
                   P('Cylinder', [0.25, 0.46, 0.46], [0, 0, -0.85], [60, 60, 64], 'Metal', rot=[0, 90, 0]),
                   P('Cylinder', [0.05, 0.38, 0.38], [0, 0, -0.98], [255, 246, 200], 'Neon', rot=[0, 90, 0], tag='light')]
M['owl'] = [P('Ball', [0.7, 0.85, 0.7], [0, 0.42, 0], [140, 100, 60]),
            P('Ball', [0.55, 0.5, 0.2], [0, 0.6, -0.28], [236, 224, 200]),
            P('Ball', [0.18, 0.18, 0.1], [-0.13, 0.64, -0.37], [20, 20, 20]), P('Ball', [0.18, 0.18, 0.1], [0.13, 0.64, -0.37], [20, 20, 20]),
            P('Wedge', [0.12, 0.14, 0.14], [0, 0.5, -0.4], [230, 170, 40], rot=[180, 0, 0]),
            P('Wedge', [0.16, 0.25, 0.16], [-0.2, 0.9, 0], [140, 100, 60]), P('Wedge', [0.16, 0.25, 0.16], [0.2, 0.9, 0], [140, 100, 60])]
M['letter'] = [P('Block', [0.9, 0.05, 0.6], [0, 0, 0], [250, 248, 240]), P('Block', [0.25, 0.06, 0.2], [0, 0.01, 0], [200, 40, 40])]
M['eyes'] = [P('Ball', [0.35, 0.22, 0.1], [-0.35, 0, 0], [255, 220, 60], 'Neon'), P('Ball', [0.35, 0.22, 0.1], [0.35, 0, 0], [255, 220, 60], 'Neon')]
M['shoes'] = [P('Block', [0.55, 0.3, 0.9], [-0.35, 0.15, 0], [250, 140, 180]), P('Block', [0.55, 0.3, 0.9], [0.4, 0.15, 0.15], [250, 140, 180], rot=[0, 14, 0])]


def footprints(n=14, step=1.6):
    f = []
    for i in range(n):
        s = -1 if i % 2 else 1
        f.append(P('Block', [0.35, 0.04, 0.6], [s * 0.3, 0.02, -i * step], [60, 46, 34], noShadow=True))
    return f


M['footprints'] = footprints()

# ---------------------------------------------------------------- dog (standing / sleeping)
def dog(sleep=False):
    c, dk = [150, 96, 52], [110, 68, 36]
    y = 0.55 if sleep else 1.0
    d = [P('Block', [1.4, 1.1, 2.6], [0, y + 0.3, 0], c),
         P('Block', [1.2, 1.1, 1.1], [0, y + (0.6 if sleep else 1.2), -1.6], c),
         P('Block', [0.7, 0.5, 0.6], [0, y + (0.4 if sleep else 1.0), -2.3], [200, 160, 120]),
         P('Block', [0.3, 0.25, 0.2], [0, y + (0.55 if sleep else 1.15), -2.62], [20, 20, 20]),
         P('Block', [0.3, 0.6, 0.15], [-0.5, y + (1.0 if sleep else 1.6), -1.4], dk, rot=[0, 0, 20]),
         P('Block', [0.3, 0.6, 0.15], [0.5, y + (1.0 if sleep else 1.6), -1.4], dk, rot=[0, 0, -20]),
         P('Block', [0.25, 0.25, 0.9], [0, y + 0.7, 1.6], c, rot=[-35 if not sleep else 0, 0, 0])]
    eye = [0.22, 0.06, 0.05] if sleep else [0.2, 0.22, 0.05]
    d += [P('Block', eye, [-0.3, y + (0.75 if sleep else 1.4), -2.16], [20, 20, 20]), P('Block', eye, [0.3, y + (0.75 if sleep else 1.4), -2.16], [20, 20, 20])]
    if not sleep:
        for x in (-0.45, 0.45):
            for z in (-0.9, 0.9):
                d.append(P('Block', [0.35, 1.0, 0.35], [x, 0.5, z], c))
    return d


M['dog'] = dog()
M['dog_sleep'] = dog(True)

out = os.path.join(os.path.dirname(__file__), '..', 'shared', 'models.json')
json.dump(M, open(out, 'w'), indent=0)
print('models:', ', '.join(f'{k}({len(v)})' for k, v in M.items()))
