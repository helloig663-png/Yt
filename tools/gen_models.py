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


# ================================================================ story 05: drawings that come alive
import random as _random
INK = [24, 22, 28]


def outlined(d, size, pos, color, e=0.26, tag=None, pivot=None, mat='SmoothPlastic', strokes=None, seed=1, faces='FBLR', name=None):
    """A block with crayon-black bars on all 12 edges (a drawing come alive) and optional crayon strokes on its faces."""
    kw = {'tag': tag, 'pivot': pivot} if tag else {}
    if name:
        kw['name'] = name
    sx, sy, sz = size
    x, y, z = pos
    d.append(P('Block', size, pos, color, mat, **kw))
    for a in (-1, 1):
        for b in (-1, 1):
            d.append(P('Block', [sx + e, e, e], [x, y + a * sy / 2, z + b * sz / 2], INK, **kw))
            d.append(P('Block', [e, sy + e, e], [x + a * sx / 2, y, z + b * sz / 2], INK, **kw))
            d.append(P('Block', [e, e, sz + e], [x + a * sx / 2, y + b * sy / 2, z], INK, **kw))
    if strokes:
        R = _random.Random(seed)
        col = strokes
        for f in faces:
            n = max(2, int((sx if f in 'FB' else sz) * sy / 9))
            for _ in range(n):
                w = sx if f in 'FB' else sz
                ln = min(w * 0.7, 1.2 + R.random() * 2.2)
                u = (R.random() - 0.5) * (w - ln * 0.9 - 0.6)
                v = (R.random() - 0.5) * (sy - 1.4)
                ang = 25 + R.random() * 14
                if f == 'F':
                    d.append(P('Block', [ln, 0.16, 0.05], [x + u, y + v, z - sz / 2 - 0.03], col, rot=[0, 0, ang], noShadow=True, **kw))
                elif f == 'B':
                    d.append(P('Block', [ln, 0.16, 0.05], [x + u, y + v, z + sz / 2 + 0.03], col, rot=[0, 0, ang], noShadow=True, **kw))
                elif f == 'L':
                    d.append(P('Block', [0.05, 0.16, ln], [x - sx / 2 - 0.03, y + v, z + u], col, rot=[ang, 0, 0], noShadow=True, **kw))
                else:
                    d.append(P('Block', [0.05, 0.16, ln], [x + sx / 2 + 0.03, y + v, z + u], col, rot=[ang, 0, 0], noShadow=True, **kw))


def tri(d, cx, cy, z, w, h, color, down=False, thick=0.06, **kw):
    """an isosceles triangle facing -Z (apex up, or down), built from two mirrored wedges"""
    for side in (-1, 1):
        rot = [180 if down else 0, 90 if side < 0 else -90, 0]
        d.append(P('Wedge', [thick, h, w / 2], [cx + side * w / 4, cy, z], color, rot=rot, **kw))


def giant(face='grin', arm='full', pose='stand'):
    """The crayon Giant ("FOR REN"): ~22 studs to the spike tips. Brick-built, crayon purple, black crayon outline, scribble strokes.
    face: grin | roar | sad | happy | soft.  arm (its right arm, +X): full | fingers (erased to grey dust) | gone.
    pose: stand | kneel (one knee down; arms still swing from the shoulders).  Limb tags: armL armR legL legR (pivots)."""
    PU, DK, LT = [124, 78, 178], [86, 50, 132], [150, 104, 206]
    TOOTH, MOUTH, GREY = [250, 250, 244], [92, 18, 36], [150, 150, 150]
    d = []
    drop = 2.6 if pose == 'kneel' else 0.0
    # legs (stubby)
    if pose == 'stand':
        for s, tag in ((-1, 'legL'), (1, 'legR')):
            outlined(d, [3.2, 6.0, 3.2], [s * 2.3, 3.0, 0], PU, tag=tag, pivot=[s * 2.3, 6.0, 0], strokes=DK, seed=3 + s)
            d.append(P('Block', [3.4, 0.6, 3.9], [s * 2.3, 0.3, -0.3], DK, tag=tag, pivot=[s * 2.3, 6.0, 0]))   # big flat feet
    else:
        # both knees on the ground: short upright thighs, shins lying flat behind, toes up
        for sgn in (-1, 1):
            outlined(d, [3.2, 4.4, 3.2], [sgn * 2.3, 3.6, 0.0], PU, strokes=DK, seed=7 + sgn)
            outlined(d, [3.2, 1.6, 4.6], [sgn * 2.3, 0.8, 2.6], PU, strokes=DK, seed=9 + sgn, faces='LR')
            d.append(P('Block', [3.4, 1.8, 0.7], [sgn * 2.3, 1.1, 5.0], DK))
    by = 10.0 - drop                    # body centre
    outlined(d, [9.0, 8.0, 5.0], [0, by, 0], PU, strokes=DK, seed=11)
    hy = by + 4.0 + 3.25                # head centre
    outlined(d, [8.0, 6.5, 6.0], [0, hy, -0.2], PU, strokes=DK, seed=12, faces='BLR')
    for k in range(5):                  # zig-zag crayon spikes
        tri(d, -3.2 + k * 1.6, hy + 3.25 + 1.0, -0.2, 1.6, 2.0, DK, thick=2.2)
    fz = -0.2 - 3.0 - 0.06               # front of the head
    # a few crayon strokes on the face (kept clear of the eyes and mouth)
    for (u, v, ang) in [(-3.0, 2.6, 28), (2.9, 2.5, 32), (-3.2, -2.6, 30), (3.1, -2.7, 26)]:
        d.append(P('Block', [1.4, 0.16, 0.05], [u, hy + v, fz - 0.02], DK, rot=[0, 0, ang], noShadow=True))
    ey = hy + 1.0
    for s in (-1, 1):
        ex = s * 1.7
        if face == 'happy':        # ^ ^ eyes
            d.append(P('Block', [0.95, 0.3, 0.08], [ex - 0.32, ey + 0.1, fz - 0.04], INK, rot=[0, 0, 35]))
            d.append(P('Block', [0.95, 0.3, 0.08], [ex + 0.32, ey + 0.1, fz - 0.04], INK, rot=[0, 0, -35]))
        else:
            big = 1.25 if face == 'roar' else 1.0
            d.append(P('Ball', [0.95 * big, 1.25 * big, 0.12], [ex, ey, fz - 0.04], INK))
            d.append(P('Ball', [0.3, 0.3, 0.06], [ex - 0.17, ey + 0.28, fz - 0.11], [255, 255, 255]))   # glint
        if face == 'roar':         # angry brows: inner end low
            d.append(P('Block', [1.5, 0.34, 0.1], [ex, ey + 1.15, fz - 0.05], INK, rot=[0, 0, s * 22]))
        elif face == 'sad':        # worried brows: inner end high
            d.append(P('Block', [1.4, 0.3, 0.1], [ex, ey + 1.05, fz - 0.05], INK, rot=[0, 0, -s * 18]))
    if face == 'sad':
        d.append(P('Ball', [0.42, 0.75, 0.1], [2.15, ey - 1.15, fz - 0.06], [90, 180, 255]))         # tear
        for k in range(7):         # frown
            u = -1.5 + k * 0.5
            d.append(P('Block', [0.56, 0.28, 0.08], [u, hy - 1.55 + 0.11 * (9 - (u * u) * 4) / 9 * 3 - 0.3, fz - 0.04], INK, rot=[0, 0, -u * 14]))
    else:
        open_ = {'grin': 1.25, 'roar': 2.1, 'happy': 1.0, 'soft': 0.0}[face]
        if open_ > 0:
            mw = 5.2 if face != 'happy' else 4.4
            my = hy - 1.55
            d.append(P('Block', [mw, open_, 0.1], [0, my, fz - 0.03], MOUTH))
            n = 9 if face != 'happy' else 8
            tw = mw / n
            for k in range(n):     # jagged white teeth, top and bottom
                x = -mw / 2 + tw * (k + 0.5)
                th_ = min(0.75, open_ * 0.45)
                tri(d, x, my + open_ / 2 - th_ / 2, fz - 0.1, tw * 0.98, th_, TOOTH, down=True)
                tri(d, x, my - open_ / 2 + th_ / 2, fz - 0.1, tw * 0.98, th_, TOOTH)
            for k in (-1, 1):
                d.append(P('Block', [mw + 0.3, 0.24, 0.12], [0, my + k * (open_ / 2 + 0.08), fz - 0.05], INK))
        else:                      # soft: a gentle closed smile
            for k in range(7):
                u = -1.5 + k * 0.5
                d.append(P('Block', [0.56, 0.28, 0.08], [u, hy - 1.6 + 0.12 * u * u, fz - 0.04], INK, rot=[0, 0, u * 14]))
    # long scratchy arms reaching the knees, claws at the ends
    sy_ = by + 3.4                      # shoulder height
    for s, tag in ((-1, 'armL'), (1, 'armR')):
        piv = [s * 5.9, sy_, 0]
        if s == 1 and arm == 'gone':
            d.append(P('Block', [1.9, 2.0, 2.4], [5.3, sy_ - 0.6, 0], [120, 116, 124], 'Slate'))   # a grey, crumbling stump
            for k in range(4):
                d.append(P('Block', [0.5, 0.5, 0.5], [5.0 + k * 0.35, sy_ - 2.0 - k * 0.55, (k % 2 - 0.5) * 0.8], [150, 148, 154], 'Slate', transp=0.2 + k * 0.15))
            continue
        ln = 10.5
        top = sy_ + 0.6
        for seg, sl in (('up', 5.0), ('fore', 3.8), ('hand', 1.7)):   # upper arm, forearm, hand (named armR_up ... for erasing)
            outlined(d, [2.6, sl, 2.6], [s * 5.9, top - sl / 2, 0], PU, tag=tag, pivot=piv, strokes=DK, seed=20 + s + len(seg), name=f'{tag}_{seg}')
            top -= sl
        hand_y = sy_ - ln + 0.6
        if s == 1 and arm == 'fingers':
            # erased fingers: the hand end goes grey and dusty, the claws are gone
            d.append(P('Block', [2.66, 2.4, 2.66], [s * 5.9, hand_y + 1.1, 0], GREY, 'Slate', tag=tag, pivot=piv, transp=0.15))
            for k in range(5):
                d.append(P('Block', [0.4, 0.4, 0.4], [s * 5.9 + (k - 2) * 0.5, hand_y - 0.4 - (k % 2) * 0.5, (k % 3 - 1) * 0.5], [185, 185, 185], 'Slate', tag=tag, pivot=piv, transp=0.4))
        else:
            for k in (-1, 0, 1):
                d.append(P('Wedge', [0.6, 1.3, 0.6], [s * 5.9 + k * 0.85, hand_y - 0.65, -0.4], TOOTH, rot=[180, 0, 0], tag=tag, pivot=piv, name=f'{tag}_hand_claw'))
    return d


for f in ('grin', 'roar', 'sad', 'happy', 'soft'):
    M['giant_' + f] = giant(f)
M['giant_roar_fingers'] = giant('roar', 'fingers')
M['giant_roar_gone'] = giant('roar', 'gone')
M['giant_sad_gone'] = giant('sad', 'gone')
M['giant_sad_kneel'] = giant('sad', 'gone', 'kneel')
M['giant_soft_kneel'] = giant('soft', 'gone', 'kneel')
M['giant_happy_gone'] = giant('happy', 'gone')
M['giant_happy_kneel'] = giant('happy', 'gone', 'kneel')


def scribbles(face='smile'):
    """Scribbles, a kid's stick-figure drawing come alive. Model is 7 studs tall: use scale 0.1 (palm-sized, ~0.7 studs).
    Flat (paper-thin) like a cut-out: white round head with a thick black crayon ring, black stick body.
    Limb tags armL/armR (pivot at the shoulder) and legL/legR (pivot at the hip)."""
    WHITE = [250, 248, 238]
    d = []
    hy = 5.2
    d.append(P('Cylinder', [0.3, 3.0, 3.0], [0, hy, 0], INK, rot=[0, 90, 0]))               # crayon ring
    d.append(P('Cylinder', [0.36, 2.45, 2.45], [0, hy, 0], WHITE, rot=[0, 90, 0]))          # paper face
    for (x, ang, h) in [(-0.55, 22, 1.2), (0.0, 0, 1.35), (0.55, -22, 1.2)]:                   # three crayon hair sprouts
        d.append(P('Block', [0.28, h, 0.26], [x + ang * -0.012, hy + 1.45 + h / 2 - 0.1, 0], INK, rot=[0, 0, ang]))
    d.append(P('Block', [0.3, 2.3, 0.26], [0, 2.55, 0], INK))                                 # body
    for s, tag in ((-1, 'armL'), (1, 'armR')):
        d.append(P('Block', [1.7, 0.28, 0.26], [s * 0.85, 3.45, 0], INK, rot=[0, 0, s * 28], tag=tag, pivot=[0, 3.6, 0]))
    for s, tag in ((-1, 'legL'), (1, 'legR')):
        d.append(P('Block', [0.3, 2.0, 0.26], [s * 0.42, 0.95, 0], INK, rot=[0, 0, s * 22], tag=tag, pivot=[0, 1.45, 0]))
    fz = -0.2
    ey = hy + 0.25
    for s in (-1, 1):
        ex = s * 0.48
        if face in ('happy', 'laugh'):
            d.append(P('Block', [0.38, 0.12, 0.05], [ex - 0.13, ey, fz], INK, rot=[0, 0, 35]))
            d.append(P('Block', [0.38, 0.12, 0.05], [ex + 0.13, ey, fz], INK, rot=[0, 0, -35]))
        else:
            big = 1.45 if face in ('scared', 'shock') else 1.0
            d.append(P('Ball', [0.32 * big, 0.48 * big, 0.06], [ex, ey, fz], INK))
            if big > 1:
                d.append(P('Ball', [0.12, 0.12, 0.04], [ex - 0.05, ey + 0.1, fz - 0.03], [255, 255, 255]))
        if face == 'scared':
            d.append(P('Block', [0.45, 0.1, 0.05], [ex, ey + 0.55, fz], INK, rot=[0, 0, -s * 16]))
    my = hy - 0.55
    if face == 'smile':     # huge wobbly crayon smile
        for k in range(9):
            u = -0.8 + k * 0.2
            d.append(P('Block', [0.26, 0.12, 0.05], [u, my + 0.4 * u * u + 0.03 * (k % 2), fz], INK, rot=[0, 0, u * 40]))
    elif face in ('happy', 'laugh'):
        h = 0.7 if face == 'laugh' else 0.5
        d.append(P('Ball', [1.5, h, 0.05], [0, my - 0.05, fz], [92, 22, 36]))
        d.append(P('Block', [1.4, 0.12, 0.06], [0, my + h / 2 - 0.12, fz - 0.01], INK))
        d.append(P('Ball', [0.6, 0.22, 0.04], [0, my - h / 2 + 0.12, fz - 0.02], [235, 110, 130]))
    elif face == 'shock':
        d.append(P('Ball', [0.42, 0.55, 0.05], [0, my - 0.05, fz], [92, 22, 36]))
    elif face == 'scared':
        for k in range(6):
            d.append(P('Block', [0.22, 0.1, 0.05], [-0.55 + k * 0.22, my + (0.06 if k % 2 else -0.06), fz], INK, rot=[0, 0, 35 if k % 2 else -35]))
    return d


for f in ('smile', 'happy', 'laugh', 'shock', 'scared'):
    M['scribbles_' + f] = scribbles(f)


# ---------------------------------------------------------------- papers and drawings (lie flat; origin at the paper's centre)
PAPER = [252, 250, 240]


def paper(drawing='blank', w=1.7, h=2.3):
    """A sheet of drawing paper lying flat (front edge toward -Z). drawing: blank | scribbles | outline | giant | ripped."""
    d = [P('Block', [w, 0.03, h], [0, 0.015, 0], PAPER)]
    for k in range(7):         # faint ruled lines
        d.append(P('Block', [w * 0.94, 0.005, 0.02], [0, 0.032, -h / 2 + 0.25 + k * (h - 0.4) / 6], [190, 205, 230], noShadow=True))
    G = lambda size, pos, c, **kw: d.append(P('Block', size, [pos[0], 0.04 + pos[1], pos[2]], c, noShadow=True, **kw))
    if drawing in ('scribbles', 'outline'):
        ink = INK if drawing == 'scribbles' else [200, 200, 200]
        d.append(P('Cylinder', [0.02, 0.62, 0.62], [0, 0.045, -0.55], ink, rot=[0, 0, 90]))
        d.append(P('Cylinder', [0.022, 0.5, 0.5], [0, 0.05, -0.55], PAPER, rot=[0, 0, 90]))
        G([0.07, 0.01, 0.6], [0, 0, -0.03], ink)
        for s in (-1, 1):
            G([0.42, 0.01, 0.06], [s * 0.2, 0, -0.12], ink, rot=[0, s * 25, 0])
            G([0.07, 0.01, 0.5], [s * 0.12, 0, 0.47], ink, rot=[0, s * 22, 0])
        if drawing == 'scribbles':
            for s in (-1, 1):
                G([0.07, 0.01, 0.1], [s * 0.1, 0.03, -0.6], ink)
                G([0.05, 0.01, 0.25], [s * 0.14, 0.0, -0.98], ink, rot=[0, s * 25, 0])
            G([0.05, 0.01, 0.25], [0, 0.0, -1.0], ink)
            for k in range(5):
                u = -0.16 + k * 0.08
                G([0.08, 0.01, 0.035], [u, 0.03, -0.45 - 0.9 * u * u], ink)
    if False:
        PU, DK = [124, 78, 178], [86, 50, 132]
        for half in ((-1, 1) if drawing == 'ripped' else (0,)):
            off = half * 0.22
            G([0.62, 0.012, 0.52], [off, 0, -0.62], PU); G([0.6, 0.012, 0.12], [off, 0.002, -0.55], [92, 18, 36])
            for k in range(6):
                G([0.07, 0.014, 0.08], [off - 0.25 + k * 0.1, 0.004, -0.55], [250, 250, 244])
            for s in (-1, 1):
                G([0.1, 0.014, 0.1], [off + s * 0.15, 0.004, -0.72], INK)
            G([0.7, 0.012, 0.6], [off, 0, -0.05], PU)
            for s in (-1, 1):
                G([0.15, 0.012, 0.75], [off + s * 0.44, 0, 0.05], PU)
                G([0.2, 0.012, 0.35], [off + s * 0.17, 0, 0.42], PU)
            for k in range(5):
                d.append(P('Wedge', [0.1, 0.012, 0.14], [off - 0.24 + k * 0.12, 0.05, -0.93], DK, rot=[90, 0, 0], noShadow=True))
        if False:
            G([0.34, 0.012, 0.28], [0.66, 0, 0.42], [214, 80, 60])                   # a little house (shorter than the giant)
            for k, w in enumerate((0.46, 0.32, 0.18)):                               # stepped crayon roof
                G([w, 0.012, 0.07], [0.66, 0, 0.245 - k * 0.07], [120, 70, 50])
            G([0.09, 0.014, 0.13], [0.66, 0.002, 0.5], [120, 80, 40])
    if drawing in ('giant', 'ripped'):
        d.append(P('Block', [1.3, 0.02, 0.36], [0, 0.04, 0.85], PAPER, text={'text': 'FOR REN', 'color': [214, 40, 40], 'bg': None, 'face': 'Top', 'font': '900 {fs}px "Fredoka One", "Source Sans 3", sans-serif'}))
    for q in d[8:]:   # flip the picture so its top is at +Z (away from someone sitting at the -Z edge)
        q['pos'] = [q['pos'][0], q['pos'][1], -q['pos'][2]]
        if q.get('rot'):
            q['rot'] = [-q['rot'][0], -q['rot'][1], q['rot'][2]]
    if drawing in ('giant', 'ripped'):
        GX, FEET = -0.24, -0.55                       # the giant stands left of centre, the house on the right (no overlap)
        pic = giant_picture(0.064, GX, FEET)
        if drawing == 'ripped':                      # it climbed out: only a faint grey ghost of it is left on the page
            pic = [dict(q, color=[214, 214, 214]) for q in pic if q['color'] == INK]
        d += pic + house_picture(0.62, FEET)
    if drawing == 'ripped':     # torn open down the middle of where the giant was: two halves pulled apart, glowing gap
        cut = -0.24
        out = []
        for p in d:
            if p['pos'][0] == 0 and p['size'][0] >= w * 0.9:          # the sheet and its ruled lines: split in two
                for side in (-1, 1):
                    lo, hi = (-p['size'][0] / 2, cut) if side < 0 else (cut, p['size'][0] / 2)
                    out.append(dict(p, size=[hi - lo, p['size'][1], p['size'][2]], pos=[(lo + hi) / 2 + side * 0.45, p['pos'][1], p['pos'][2]]))
            else:
                out.append(dict(p, pos=[p['pos'][0] + (0.45 if p['pos'][0] > cut else -0.45), p['pos'][1], p['pos'][2]]))
        d = out + [P('Block', [0.5, 0.02, h], [cut, 0.02, 0], [255, 236, 140], 'Neon', transp=0.2)]
    return d


def giant_picture(s, dx, feet):
    """the 3D giant flattened into a crayon picture on the page (picture up = +Z, already in final page coordinates)"""
    parts = [p for p in giant('grin') if p['pos'][2] <= 0.2 or p['shape'] == 'Wedge']   # what you see from the front
    parts.sort(key=lambda p: -p['pos'][2])                                                # back first, front on top
    out = []
    for i, p in enumerate(parts):
        x, y = p['pos'][0] * s + dx, p['pos'][1] * s + feet
        lift = 0.042 + i * 0.00012
        q = {k: v for k, v in p.items() if k not in ('tag', 'pivot', 'rot', 'name')}
        q['noShadow'] = True
        if p['shape'] == 'Wedge':                     # each triangle (two mirrored wedges) -> one crayon diamond point
            if (p.get('rot') or [0, 0, 0])[1] != 90:
                continue
            wt, ht = p['size'][2] * 2, p['size'][1]
            a = max(0.02, min(ht, wt) * s * 0.74)
            q.update(shape='Block', size=[a, 0.006, a], pos=[x + p['size'][2] / 2 * s, lift, y], rot=[0, 45, 0])
        elif p['shape'] in ('Ball', 'Cylinder'):
            q.update(shape='Ball', size=[p['size'][0] * s, 0.006, p['size'][1] * s], pos=[x, lift, y])
        else:
            rz = (p.get('rot') or [0, 0, 0])[2]
            q.update(shape='Block', size=[max(0.008, p['size'][0] * s), 0.006, max(0.008, p['size'][1] * s)], pos=[x, lift, y], rot=[0, -rz, 0])
        out.append(q)
    return out


def house_picture(cx, feet):
    """a little crayon house beside the giant (much shorter than it)"""
    G = lambda size, pos, c: P('Block', [size[0], 0.006, size[1]], [pos[0], 0.044, pos[1]], c, noShadow=True)
    out = [G([0.28, 0.24], [cx, feet + 0.12], [214, 80, 60])]
    for k, w_ in enumerate((0.36, 0.26, 0.15)):        # stepped crayon roof
        out.append(G([w_, 0.065], [cx, feet + 0.27 + k * 0.065], [120, 70, 50]))
    out.append(G([0.07, 0.12], [cx, feet + 0.06], [120, 80, 40]))
    out.append(G([0.07, 0.06], [cx + 0.08, feet + 0.16], [250, 230, 120]))
    return out


M['paper_blank'] = paper('blank')
M['paper_scribbles'] = paper('scribbles')
M['paper_outline'] = paper('outline')
M['paper_giant'] = paper('giant')
M['paper_ripped'] = paper('ripped')


def paper_box():
    """The Paper Box: a wooden chest with a hinged lid (tag 'lid', pivot at the back top edge), brass padlock and a label.
    Open it with prop action {a:'limb', limb:'lid', rot:[105,0,0]}."""
    WOOD, DKW, BR = [150, 98, 56], [110, 70, 38], [214, 176, 70]
    d = [P('Block', [3.0, 1.9, 2.0], [0, 0.95, 0], WOOD, 'WoodPlanks')]
    for y in (0.5, 1.15):
        d.append(P('Block', [3.04, 0.06, 2.04], [0, y, 0], DKW, 'WoodPlanks'))
    for s in (-1, 1):
        d.append(P('Block', [0.14, 1.94, 2.06], [s * 1.46, 0.95, 0], DKW, 'Wood'))
    d.append(P('Block', [3.12, 0.2, 2.12], [0, 0.1, 0], DKW, 'Wood'))
    d.append(P('Block', [2.9, 0.06, 1.9], [0, 1.88, 0], [60, 40, 26]))                   # dark inside
    lid = dict(tag='lid', pivot=[0, 1.9, 1.0])
    d.append(P('Block', [3.1, 0.38, 2.1], [0, 2.09, 0], WOOD, 'WoodPlanks', **lid))
    d.append(P('Block', [3.14, 0.1, 2.14], [0, 2.3, 0], DKW, 'Wood', **lid))
    d.append(P('Block', [0.46, 0.5, 0.06], [0, 1.98, -1.08], BR, 'Metal', **lid))         # hasp plate on the lid, over the staple
    d.append(P('Block', [0.3, 0.16, 0.12], [0, 1.74, -1.06], [150, 150, 156], 'Metal'))     # staple on the box
    d.append(P('Block', [1.9, 0.46, 0.05], [0, 0.82, -1.03], [246, 232, 196], text={'text': 'PAPER BOX', 'color': [170, 30, 30], 'bg': [246, 232, 196]}))
    d.append(P('Block', [0.42, 0.38, 0.16], [0, 1.4, -1.09], BR, 'Metal'))                 # padlock body, flush against the front
    d.append(P('Block', [0.07, 0.2, 0.07], [-0.12, 1.66, -1.09], [150, 150, 156], 'Metal'))  # shackle through the staple
    d.append(P('Block', [0.07, 0.2, 0.07], [0.12, 1.66, -1.09], [150, 150, 156], 'Metal'))
    d.append(P('Block', [0.31, 0.07, 0.07], [0, 1.77, -1.09], [150, 150, 156], 'Metal'))
    d.append(P('Block', [0.06, 0.12, 0.02], [0, 1.38, -1.18], [60, 50, 30], 'Metal'))      # keyhole
    return d


M['paper_box'] = paper_box()


def streetlight(broken=False):
    """the street lamp by Ren's hedge (same as the map's), origin at the foot of the pole; the head points to -Z... arm toward +Z"""
    d = [P('Cylinder', [12, 0.5, 0.5], [0, 6, 0], [54, 56, 60], 'Metal', rot=[0, 0, 90]),
         P('Block', [0.4, 0.4, 2.4], [0, 11.8, 1.0], [54, 56, 60], 'Metal')]
    if broken:
        d.append(P('Block', [1.3, 0.5, 1.3], [0, 11.5, 2.0], [70, 72, 78], 'Metal', rot=[0, 0, 14]))
        d.append(P('Block', [0.9, 0.08, 0.9], [0.1, 11.2, 2.0], [140, 160, 180], 'Glass', transp=0.4, rot=[12, 0, 20]))
    else:
        d.append(P('Block', [1.3, 0.5, 1.3], [0, 11.5, 2.0], [255, 244, 214], 'Neon'))
    return d


M['streetlight'] = streetlight()
M['streetlight_broken'] = streetlight(True)


def eraser():
    """Mom's huge eraser (2.2 studs long): pink rubber with a blue sleeve that says ERASE. Held by the middle (origin)."""
    return [P('Block', [2.2, 0.75, 1.05], [0, 0, 0], [246, 160, 176]),
            P('Wedge', [1.05, 0.2, 0.2], [-1.0, 0.28, 0], [246, 160, 176], rot=[0, 90, 0]),
            P('Block', [0.9, 0.79, 1.09], [0.25, 0, 0], [60, 110, 210], text={'text': 'ERASE', 'color': [255, 255, 255], 'bg': [60, 110, 210]}),
            P('Block', [0.9, 0.79, 1.09], [0.25, 0, 0], [60, 110, 210], text={'text': 'ERASE', 'color': [255, 255, 255], 'bg': [60, 110, 210], 'face': 'Back'}),
            P('Block', [0.3, 0.6, 0.9], [-1.08, -0.05, 0], [200, 200, 200], transp=0.3)]        # grey eraser dust worn edge


M['eraser'] = eraser()


def crayon(color, L=0.6):
    return [P('Cylinder', [L, 0.13, 0.13], [0, L / 2, 0], color, rot=[0, 0, 90]),
            P('Cylinder', [L * 0.5, 0.14, 0.14], [0, L * 0.45, 0], [250, 250, 240], rot=[0, 0, 90]),
            P('Cylinder', [L * 0.44, 0.145, 0.145], [0, L * 0.45, 0], color, rot=[0, 0, 90], transp=0.0),
            P('Ball', [0.1, 0.2, 0.1], [0, L + 0.06, 0], color)]


YEL, BLU, GRN = [245, 205, 48], [13, 105, 172], [164, 189, 71]
M['crayon_yellow'] = crayon(YEL)


def crayon_box():
    """Leo's crayon box: only yellow, blue and green left (Ren's colours)."""
    d = [P('Block', [1.0, 0.75, 0.42], [0, 0.375, 0], [240, 200, 40], text={'text': 'CRAYONS', 'color': [30, 120, 50], 'bg': [240, 200, 40], 'size': 60})]
    for s in (-1, 1):
        d.append(P('Wedge', [0.44, 0.28, 0.5], [s * 0.25, 0.89, -0.0], [40, 140, 60], rot=[0, 90 * s, 0]))
    for k, c in enumerate((YEL, BLU, GRN)):
        for p in crayon(c, 0.7):
            d.append(dict(p, pos=[p['pos'][0] + (k - 1) * 0.28, p['pos'][1] + 0.45, p['pos'][2]]))
    return d


M['crayon_box'] = crayon_box()


def wall_clock():
    """Round wall clock facing -Z, centre at the origin. Hands are tags 'hour'/'min' (pivot at the centre, pointing up = 12):
    set the time with {a:'limb', limb:'min', rot:[0,0,deg]} (deg = 6 per minute, clockwise is positive)."""
    d = [P('Cylinder', [0.25, 2.2, 2.2], [0, 0, 0], [40, 40, 46], rot=[0, 90, 0]),
         P('Cylinder', [0.28, 1.95, 1.95], [0, 0, -0.02], [250, 250, 245], rot=[0, 90, 0])]
    for k in range(12):
        a = math.radians(k * 30)
        L = 0.24 if k % 3 == 0 else 0.13
        d.append(P('Block', [0.07, L, 0.03], [0.82 * math.sin(a), 0.82 * math.cos(a), -0.17], [30, 30, 34], rot=[0, 0, -k * 30]))
    d.append(P('Block', [0.11, 0.55, 0.03], [0, 0.24, -0.2], [30, 30, 34], tag='hour', pivot=[0, 0, -0.2]))
    d.append(P('Block', [0.07, 0.8, 0.03], [0, 0.36, -0.23], [200, 30, 30], tag='min', pivot=[0, 0, -0.23]))
    d.append(P('Cylinder', [0.05, 0.14, 0.14], [0, 0, -0.26], [30, 30, 34], rot=[0, 90, 0]))
    return d


M['wall_clock'] = wall_clock()


def school_bag(mud=True):
    """Ren's school bag (approved redesign): red, a top handle sewn into tabs, a zip arc round the top, a navy front pocket
    with its own zip and a smiley patch, side pockets with a water bottle, creek mud on the bottom. Origin = attach point
    (bone 'back' + [0,0,0.45]); -Z faces the wearer's back. Straps go over the shoulders."""
    RED, DARK, NAVY, ZIP, BLK, MUD = [204, 48, 48], [150, 32, 36], [38, 52, 96], [245, 200, 60], [28, 28, 32], [98, 74, 44]
    b = [P('Block', [1.5, 1.6, 0.82], [0, 0.0, 0], RED, 'Fabric'),
         P('Cylinder', [1.5, 0.82, 0.82], [0, 0.8, 0], RED, 'Fabric'),                 # rounded top
         P('Block', [1.5, 0.3, 0.82], [0, -0.85, 0], RED, 'Fabric')]
    for k in range(9):                                                                  # zip arc over the top
        a = math.radians(-80 + k * 20)
        b.append(P('Block', [0.08, 0.1, 0.06], [-0.6 + k * 0.15, 0.8 + 0.42 * math.cos(a) * 0.9, 0.42], ZIP, 'Metal', rot=[0, 0, -(-80 + k * 20) * 0.6]))
    b.append(P('Block', [0.08, 0.22, 0.04], [0.55, 0.62, 0.45], ZIP, 'Metal'))          # zip pull
    # top handle sewn into two tabs that overlap the bag
    for x in (-0.32, 0.32):
        b.append(P('Block', [0.22, 0.24, 0.3], [x, 1.25, 0], BLK, 'Fabric'))
    b.append(P('Block', [0.22, 0.32, 0.12], [-0.32, 1.47, 0], BLK, 'Fabric'))
    b.append(P('Block', [0.22, 0.32, 0.12], [0.32, 1.47, 0], BLK, 'Fabric'))
    b.append(P('Block', [0.86, 0.14, 0.12], [0, 1.62, 0], BLK, 'Fabric'))
    b += [P('Block', [1.16, 0.85, 0.26], [0, -0.42, 0.52], NAVY, 'Fabric'),             # front pocket
          P('Block', [1.04, 0.05, 0.05], [0, -0.02, 0.66], ZIP, 'Metal'),
          P('Block', [0.07, 0.2, 0.03], [0.42, -0.12, 0.67], ZIP, 'Metal'),
          P('Ball', [0.36, 0.36, 0.06], [-0.28, -0.45, 0.66], [250, 206, 58]),
          P('Ball', [0.05, 0.08, 0.02], [-0.34, -0.42, 0.69], BLK), P('Ball', [0.05, 0.08, 0.02], [-0.22, -0.42, 0.69], BLK)]
    for k in range(5):                                                                  # the patch's smile
        u = -0.12 + k * 0.06
        b.append(P('Block', [0.07, 0.03, 0.02], [-0.28 + u, -0.55 + 1.6 * u * u, 0.7], BLK, rot=[0, 0, u * 300]))
    b += [P('Block', [0.18, 0.6, 0.62], [-0.84, -0.45, 0], NAVY, 'Fabric'),           # side pockets
          P('Block', [0.18, 0.6, 0.62], [0.84, -0.45, 0], NAVY, 'Fabric'),
          P('Cylinder', [0.72, 0.3, 0.3], [0.86, -0.18, 0], [70, 196, 206], rot=[0, 0, 90]),
          P('Cylinder', [0.14, 0.22, 0.22], [0.86, 0.24, 0], [40, 140, 60], rot=[0, 0, 90])]
    if mud:   # dried creek mud on the bottom
        for (x, z, w) in [(-0.5, 0.2, 0.5), (0.1, 0.3, 0.6), (0.55, 0.0, 0.4), (-0.1, -0.25, 0.7), (0.4, 0.66, 0.35)]:
            b.append(P('Block', [w, 0.18, 0.3], [x, -0.92, z], MUD, 'Slate'))
        for x in (-0.45, 0.05, 0.5):
            b.append(P('Block', [0.12, 0.32, 0.04], [x, -0.72, 0.67], MUD, 'Slate'))
    for x in (-0.6, 0.6):                                                              # shoulder straps
        b += [P('Block', [0.28, 0.3, 0.1], [x, 0.95, -0.44], BLK, 'Fabric'),
              P('Block', [0.28, 0.1, 1.12], [x, 1.07, -0.96], BLK, 'Fabric'),
              P('Block', [0.28, 1.25, 0.08], [x, 0.42, -1.5], BLK, 'Fabric'),
              P('Block', [0.2, 0.16, 0.1], [x, 0.0, -1.54], [90, 90, 96], 'Metal')]
    return b


M['school_bag'] = school_bag()
M['school_bag_noStraps'] = [p for p in school_bag() if p['pos'][2] > -0.5]

# Ren's hand fading: worn over his right hand (bone rhand). grey = erased (dusty grey), crayon = coloured back in
M['hand_grey'] = [P('Block', [1.04, 0.75, 1.04], [0, 0.15, 0], [132, 132, 138], 'Slate'),
                  P('Block', [1.06, 0.12, 1.06], [0, 0.55, 0], [205, 190, 120], 'Slate', transp=0.3)]
M['hand_crayon'] = [P('Block', [1.03, 0.75, 1.03], [0, 0.15, 0], [245, 205, 48])] + \
    [P('Block', [1.06, 0.07, 0.07], [0, -0.15 + k * 0.14, -0.52], [214, 168, 20], rot=[0, 0, 18], noShadow=True) for k in range(5)] + \
    [P('Block', [0.07, 0.07, 1.06], [0.52, -0.15 + k * 0.14, 0], [214, 168, 20], rot=[18, 0, 0], noShadow=True) for k in range(5)]



# ---------------------------------------------------------------- crayon critters (drawings come alive): flat cut-outs, side profile faces -Z
def critter(kind):
    d = []
    T = 0.3                                   # paper-thin
    if kind == 'puppy':                       # facing -X (walks toward -X), ~1.7 long
        O = [236, 150, 60]; DKO = [190, 100, 34]
        outlined(d, [1.5, 0.75, T], [0.1, 1.0, 0], O, e=0.1)
        for k in range(3):
            d.append(P('Block', [0.35, 0.07, T + 0.04], [-0.3 + k * 0.4, 1.05 + (k % 2) * 0.12, 0], DKO, rot=[0, 0, 30]))
        outlined(d, [0.8, 0.75, T], [-0.85, 1.55, 0], O, e=0.1)
        d.append(P('Block', [0.32, 0.5, T + 0.04], [-0.6, 1.85, 0], DKO, rot=[0, 0, -20]))      # ear
        d.append(P('Ball', [0.14, 0.18, T + 0.06], [-1.05, 1.65, 0], INK))                   # eye
        d.append(P('Ball', [0.16, 0.12, T + 0.06], [-1.28, 1.45, 0], INK))                   # nose
        d.append(P('Block', [0.3, 0.06, T + 0.06], [-1.05, 1.32, 0], INK, rot=[0, 0, -15]))   # smile
        d.append(P('Block', [0.2, 0.08, T + 0.05], [-0.98, 1.27, 0], [235, 110, 130]))       # tongue
        for k, x in enumerate((-0.45, -0.15, 0.35, 0.65)):
            d.append(P('Block', [0.16, 0.7, T], [x, 0.38, 0], O, tag=('legL' if k % 2 else 'legR'), pivot=[x, 0.7, 0]))
            d.append(P('Block', [0.2, 0.1, T + 0.02], [x - 0.03, 0.05, 0], INK, tag=('legL' if k % 2 else 'legR'), pivot=[x, 0.7, 0]))
        d.append(P('Block', [0.5, 0.14, T], [0.95, 1.45, 0], O, rot=[0, 0, 40], tag='tail', pivot=[0.8, 1.3, 0]))
    elif kind == 'bird':                      # round little bird, wings flap in the picture plane
        B = [80, 160, 235]; DKB = [40, 100, 190]
        d.append(P('Cylinder', [T, 1.0, 1.0], [0, 0, 0], INK, rot=[0, 90, 0]))
        d.append(P('Cylinder', [T + 0.04, 0.86, 0.86], [0, 0, 0], B, rot=[0, 90, 0]))
        d.append(P('Ball', [0.14, 0.18, T + 0.1], [-0.2, 0.12, 0], INK))
        d.append(P('Block', [0.3, 0.14, T + 0.08], [-0.52, -0.02, 0], [250, 190, 40]))       # beak
        for s, tag in ((-1, 'wingL'), (1, 'wingR')):
            d.append(P('Block', [0.7, 0.3, T * 0.6], [0.05, 0.3, -0.24 - 0.02 * s], DKB, rot=[0, 0, 25 * s], tag=tag, pivot=[0.05, 0.25, 0]))
        d.append(P('Block', [0.36, 0.14, T], [0.55, -0.05, 0], DKB, rot=[0, 0, -20]))          # tail
        for x in (-0.12, 0.12):
            d.append(P('Block', [0.05, 0.3, T], [x, -0.58, 0], [250, 160, 40]))
    elif kind == 'sandwich':                  # a sandwich with a face, on little stick legs (front view)
        BR = [222, 178, 110]
        layers = [(0.0, 0.32, BR), (0.3, 0.14, [240, 210, 60]), (0.44, 0.12, [220, 60, 50]), (0.56, 0.14, [100, 190, 70]), (0.74, 0.34, BR)]
        for (y, h, c) in layers:
            outlined(d, [1.4, h, T], [0, 0.95 + y + h / 2, 0], c, e=0.07)
        d.append(P('Ball', [0.16, 0.2, T + 0.08], [-0.28, 2.0, 0], INK)); d.append(P('Ball', [0.16, 0.2, T + 0.08], [0.28, 2.0, 0], INK))
        d.append(P('Ball', [0.4, 0.18, T + 0.08], [0, 1.18, 0], [92, 22, 36]))
        for s, tag in ((-1, 'legL'), (1, 'legR')):
            d.append(P('Block', [0.08, 0.95, T], [s * 0.3, 0.48, 0], INK, tag=tag, pivot=[s * 0.3, 0.95, 0]))
            d.append(P('Block', [0.08, 0.6, T], [s * 0.85, 1.3, 0], INK, rot=[0, 0, s * 40], tag=('armL' if s < 0 else 'armR'), pivot=[s * 0.7, 1.45, 0]))
    return d


M['crayon_puppy'] = critter('puppy')
M['crayon_bird'] = critter('bird')
M['crayon_sandwich'] = critter('sandwich')


def flatten(parts, s, dx=0.0, dz=0.0, lift=0.045):
    """lay a picture-plane model flat on a sheet of paper (picture up = +Z), scaled by s"""
    out = []
    for p in parts:
        if p['shape'] == 'Wedge':
            continue
        rz = (p.get('rot') or [0, 0, 0])[2]
        q = dict(p)
        q.pop('tag', None); q.pop('pivot', None)
        q['pos'] = [round(dx + p['pos'][0] * s, 3), lift + 0.001 * len(out) % 0.01, round(dz + p['pos'][1] * s, 3)]
        if p['shape'] == 'Cylinder':
            q['shape'] = 'Cylinder'; q['size'] = [0.01, p['size'][1] * s, p['size'][2] * s]; q['rot'] = [0, 0, 90]
        else:
            q['shape'] = 'Block' if p['shape'] != 'Ball' else 'Ball'
            q['size'] = [round(p['size'][0] * s, 3), 0.01, round(p['size'][1] * s, 3)]
            q['rot'] = [0, -rz, 0]
        q['noShadow'] = True
        out.append(q)
    return out


M['paper_puppy'] = paper('blank') + flatten(critter('puppy'), 0.42, dz=-0.55)
M['paper_puppy_gone'] = paper('blank') + [dict(q, color=[205, 205, 205]) for q in flatten(critter('puppy'), 0.42, dz=-0.55) if q['color'] in ([24, 22, 28],)]


def ren_drawing():
    """Leo's crayon drawing of a big brother (yellow, blue, green: the only three crayons left), picture-plane parts"""
    d = []
    outlined(d, [1.0, 1.0, 0.3], [0, 4.6, 0], YEL, e=0.1)
    outlined(d, [2.0, 2.0, 0.3], [0, 3.0, 0], BLU, e=0.1, strokes=[10, 80, 140], seed=4, faces='F')
    for s in (-1, 1):
        outlined(d, [1.0, 2.0, 0.3], [s * 1.5, 3.0, 0], YEL, e=0.1)
        outlined(d, [1.0, 2.0, 0.3], [s * 0.5, 1.0, 0], GRN, e=0.1)
    d += [P('Ball', [0.16, 0.24, 0.34], [-0.22, 4.7, 0], INK), P('Ball', [0.16, 0.24, 0.34], [0.22, 4.7, 0], INK)]
    for k in range(5):
        u = -0.3 + k * 0.15
        d.append(P('Block', [0.17, 0.07, 0.34], [u, 4.35 + 0.8 * u * u, 0], INK, rot=[0, 0, u * 60]))
    return d


M['paper_ren'] = paper('blank') + flatten(ren_drawing(), 0.2, dz=-0.55)
M['pencil'] = [P('Cylinder', [1.1, 0.16, 0.16], [0, 0, 0], [250, 200, 40], rot=[0, 90, 0]),
               P('Cylinder', [0.18, 0.17, 0.17], [0, 0, 0.6], [200, 200, 205], 'Metal', rot=[0, 90, 0]),
               P('Cylinder', [0.16, 0.16, 0.16], [0, 0, 0.75], [245, 150, 170], rot=[0, 90, 0]),
               P('Ball', [0.15, 0.15, 0.3], [0, 0, -0.62], [230, 200, 160]), P('Ball', [0.05, 0.05, 0.12], [0, 0, -0.76], [40, 40, 44])]


def hedge(broken=False):
    """the hedge in front of Ren's house, x -4..4 around the origin (8 long). broken = smashed through: stumps + clumps"""
    G = [52, 112, 52]
    if not broken:
        d = [P('Block', [8.0, 3.2, 2.4], [0, 1.6, 0], G, 'Grass')]
        for k in range(5):
            d.append(P('Ball', [1.9, 1.3, 2.5], [-3.3 + k * 1.4 + 0.25, 3.15, 0], [58, 124, 56], 'Grass'))
        return d
    d = [P('Block', [1.6, 3.0, 2.4], [-3.2, 1.5, 0], G, 'Grass'), P('Block', [1.4, 2.6, 2.4], [3.3, 1.3, 0], G, 'Grass', rot=[0, 0, -12]),
         P('Block', [4.8, 0.5, 2.2], [0, 0.25, 0], [90, 70, 40], 'Grass')]
    R = _random.Random(9)
    for k in range(9):
        d.append(P('Ball', [1.2 + R.random(), 0.8 + R.random() * 0.5, 1.3 + R.random()], [R.uniform(-5, 5), 0.4, R.uniform(-4, 3)], [58 + R.randint(-10, 10), 124, 56], 'Grass'))
    for k in range(6):
        d.append(P('Block', [0.15, 1.4, 0.15], [R.uniform(-2.5, 2.5), 0.7, R.uniform(-1, 1)], [100, 70, 40], 'Wood', rot=[R.uniform(-60, 60), 0, R.uniform(-60, 60)]))
    return d


M['hedge'] = hedge()
M['hedge_broken'] = hedge(True)


# ================================================================ story 06: the memory pawn shop
GLASS = [214, 232, 244]
CORK = [176, 130, 84]
MEM = {'gold': [255, 168, 0], 'blue': [20, 110, 255], 'red': [235, 20, 30], 'white': [255, 226, 130]}


def jar(kind='gold', H=0.85, tag=None, tag_size=(0.42, 0.28), fill=1.0, seed=3, bright=1.0):
    """A memory jar: a glass jar full of glowing light (a Neon light volume that fills from the bottom: fill 0..1),
    a hot core, a swirl of sparkles, cork lid, twine and an optional paper tag hanging from the neck on a string.
    Origin = the bottom centre."""
    col = MEM.get(kind, kind)
    hot = [min(255, int(c + (255 - c) * min(1.0, 0.55 * bright))) for c in col]
    d = []
    if fill > 0:
        lv = H * 0.74 * fill
        d.append(P('Cylinder', [lv, 0.6, 0.6], [0, 0.04 + lv / 2, 0], col, 'Neon', rot=[0, 0, 90], transp=0.3, noShadow=True))
        if fill > 0.5:
            d.append(P('Ball', [0.6, 0.26, 0.6], [0, 0.04 + lv, 0], col, 'Neon', transp=0.3, noShadow=True))   # rounded top of the light
        k = min(1.0, fill * 1.3)
        d.append(P('Ball', [0.36 * k, 0.42 * k, 0.36 * k], [0, 0.04 + lv * 0.55, 0], [255, 250, 230], 'Neon', noShadow=True))
        d.append(P('Ball', [0.5 * k, 0.56 * k, 0.5 * k], [0, 0.04 + lv * 0.55, 0], hot, 'Neon', transp=0.35, noShadow=True))
        n = int(12 * fill)
        for i in range(n):   # swirl of sparkles spiralling up inside
            a = i * 1.05 + seed
            y = 0.1 + (lv - 0.05) * i / max(1, n - 1)
            r = 0.2 + 0.05 * math.sin(i * 1.7)
            d.append(P('Ball', [0.08, 0.08, 0.08], [math.cos(a) * (r + 0.1), y, math.sin(a) * (r + 0.1)], [255, 255, 255], 'Neon', noShadow=True))
    d += [P('Cylinder', [H * 0.8, 0.72, 0.72], [0, H * 0.4, 0], GLASS, 'Glass', rot=[0, 0, 90], transp=0.86),
          P('Ball', [0.72, 0.3, 0.72], [0, H * 0.8, 0], GLASS, 'Glass', transp=0.86),
          P('Cylinder', [0.12, 0.44, 0.44], [0, H * 0.93, 0], GLASS, 'Glass', rot=[0, 0, 90], transp=0.55),
          P('Cylinder', [0.05, 0.47, 0.47], [0, H * 0.91, 0], [206, 176, 120], 'Fabric', rot=[0, 0, 90]),       # twine
          P('Cylinder', [0.2, 0.4, 0.4], [0, H + 0.06, 0], CORK, 'Wood', rot=[0, 0, 90]),                      # cork
          P('Block', [0.05, H * 0.5, 0.02], [-0.2, H * 0.42, -0.36], [255, 255, 255], transp=0.4, noShadow=True)]  # glass glint
    if tag:
        w, h = tag_size
        ty = H * 0.62                                   # tag top, hanging in front of the jar from the twine
        d.append(P('Block', [0.02, H * 0.91 - ty + 0.02, 0.02], [0.1, (H * 0.91 + ty) / 2, -0.25], [206, 176, 120]))   # string
        d.append(P('Block', [w, h, 0.02], [0.1, ty - h / 2, -0.4], [246, 236, 206], rot=[0, 0, 4],
                   text={'text': tag, 'color': [60, 30, 20], 'bg': [246, 236, 206], 'size': 60}))
        d.append(P('Ball', [0.05, 0.05, 0.03], [0.1, ty - 0.04, -0.42], [120, 90, 60]))                 # punched hole
    return d


for k in ('gold', 'blue', 'red'):
    M[f'jar_{k}'] = jar(k, seed={'gold': 3, 'blue': 4, 'red': 5}[k])
    M[f'jar_{k}_5'] = jar(k, tag='$5', seed={'gold': 6, 'blue': 7, 'red': 8}[k])
M['jar_ren'] = jar('gold', H=1.05, tag='REN\nBEST MEMORY\n$500', tag_size=(0.78, 0.56), seed=11, bright=1.4)
M['jar_mia'] = jar('white', H=1.05, seed=12, bright=2.0)
M['jar_empty'] = jar('gold', H=1.05, fill=0)
M['jar_ren_open'] = [q for q in jar('gold', H=1.05, tag='REN\nBEST MEMORY\n$500', tag_size=(0.78, 0.56), seed=11, bright=1.4) if q.get('mat') != 'Wood']
M['jar_mia_nfs'] = jar('white', H=1.05, tag='NOT\nFOR SALE', tag_size=(0.7, 0.46), seed=12, bright=2.0)
M['fund_jar'] = jar('gold', H=1.0, fill=0, tag="MIA'S JAR\nFUND", tag_size=(0.72, 0.46)) + \
    [P('Cylinder', [0.05, 0.26, 0.26], [dx, 0.06 + k * 0.05, dz], [232, 190, 70], 'Metal', rot=[0, 0, 90]) for k, (dx, dz) in enumerate(((0, 0), (0.1, 0.08), (-0.1, 0.05), (0.05, -0.1), (-0.06, -0.06), (0.02, 0.1)))]
M['coin'] = [P('Cylinder', [0.05, 0.26, 0.26], [0, 0, 0], [232, 190, 70], 'Metal', rot=[0, 0, 90])]
M['broom'] = [P('Cylinder', [4.2, 0.16, 0.16], [0, 0, 0], [170, 120, 70], 'Wood', rot=[0, 0, 90]), P('Block', [1.2, 0.8, 0.3], [0, -2.4, 0], [220, 190, 100], 'Fabric'),
              P('Block', [1.24, 0.2, 0.34], [0, -1.95, 0], [180, 40, 40])]
def shop_door(sign=True):
    """Gus's shop door: green planks, a glass panel, brass knob, OPEN sign. Origin = the bottom of the hinge edge; the door
    runs along +X (4 wide) and faces -Z. Swing it with limb 'door' (rot [0, deg, 0]) about the hinge."""
    G = [30, 70, 52]
    h = dict(tag='door', pivot=[0, 0, 0])
    d = [P('Block', [4.0, 8.2, 0.36], [2.0, 4.1, 0], G, 'WoodPlanks', **h),
         P('Block', [2.6, 3.4, 0.4], [2.0, 5.9, 0], [214, 232, 244], 'Glass', transp=0.5, **h),
         P('Block', [3.6, 0.16, 0.42], [2.0, 4.1, 0], [24, 56, 42], 'Wood', **h),
         P('Ball', [0.3, 0.3, 0.3], [3.45, 3.9, -0.3], [220, 190, 90], 'Metal', **h),
         P('Ball', [0.3, 0.3, 0.3], [3.45, 3.9, 0.3], [220, 190, 90], 'Metal', **h)]
    for y in (1.2, 7.2):
        d.append(P('Block', [0.3, 0.6, 0.44], [0.12, y, 0], [150, 150, 156], 'Metal', **h))       # hinges
    if sign:
        d.append(P('Block', [2.0, 0.55, 0.05], [2.0, 5.9, -0.24], [250, 250, 240], text={'text': 'OPEN', 'color': [200, 40, 40], 'bg': [250, 250, 240]}, **h))
    return d


M['shop_door'] = shop_door()
M['cork'] = [P('Cylinder', [0.2, 0.4, 0.4], [0, 0, 0], CORK, 'Wood', rot=[0, 0, 90])]
M['hammer'] = [P('Block', [0.16, 1.1, 0.16], [0, -0.1, 0], [150, 100, 60], 'Wood'), P('Block', [0.7, 0.26, 0.26], [0, 0.5, 0], [120, 120, 126], 'Metal')]
M['plank'] = [P('Block', [3.2, 0.2, 0.7], [0, 0, 0], [196, 140, 90], 'WoodPlanks')]
M['school_bag_m'] = [P('Block', [1.3, 1.5, 0.7], [0, 0.75, 0], [150, 92, 58], 'Fabric'), P('Block', [1.32, 0.5, 0.72], [0, 1.3, 0], [130, 78, 46], 'Fabric'),
                     P('Block', [0.3, 0.12, 0.1], [0, 1.1, -0.37], [220, 190, 90], 'Metal')]
M['jar_fill1'] = jar('white', H=1.05, fill=0.35, seed=12)
M['jar_fill2'] = jar('white', H=1.05, fill=0.7, seed=12)


def jar_shards():
    """a memory jar that broke the rule: glass shards, the cork, a last wisp of light"""
    import random
    R = random.Random(21)
    d = [P('Cylinder', [0.2, 0.4, 0.4], [0.5, 0.2, 0.3], CORK, 'Wood', rot=[70, 0, 20])]
    for i in range(12):
        sz = R.uniform(0.12, 0.3)
        d.append(P('Wedge', [sz, R.uniform(0.03, 0.06), sz * 1.4], [R.uniform(-0.8, 0.8), 0.03, R.uniform(-0.7, 0.7)], GLASS, 'Glass',
                   rot=[R.uniform(-15, 15), R.uniform(0, 360), R.uniform(-15, 15)], transp=0.45))
    d.append(P('Ball', [0.3, 0.12, 0.3], [0, 0.06, 0], [255, 220, 120], 'Neon', transp=0.5))
    return d


M['jar_shards'] = jar_shards()


def plank_sign(text, w, h, bg, fg, frame=None, size=90):
    d = [P('Block', [w, h, 0.18], [0, 0, 0], bg, 'Wood', text={'text': text, 'color': fg, 'bg': bg, 'size': size})]
    if frame:
        for sx, sy, px, py in ((w + 0.16, 0.14, 0, h / 2), (w + 0.16, 0.14, 0, -h / 2), (0.14, h, w / 2, 0), (0.14, h, -w / 2, 0)):
            d.append(P('Block', [sx, sy, 0.24], [px, py, 0], frame, 'Metal'))
    return d


# the only rule, painted on a board above Gus's counter (centre origin, faces -Z)
M['rule_sign'] = plank_sign('THE ONLY RULE\nNEVER TELL ANYONE ABOUT\nA MEMORY THEY SOLD', 7.0, 2.0, [64, 38, 26], [250, 226, 168], frame=[200, 160, 70], size=70)


def shop_sign():
    """Old Gus's sign over the shop door + the pawnbroker's three gold balls on a bracket (centre origin, faces -Z)"""
    return plank_sign("OLD GUS'S PAWN\nMEMORIES BOUGHT & SOLD", 9.0, 2.2, [30, 70, 52], [250, 214, 110], frame=[200, 160, 70], size=80)


M['shop_sign'] = shop_sign()


def door_bell():
    """brass shop bell hanging from a curled wall bracket (origin at the wall mount, faces -Z).
    Swing it with limb 'bell' (pivot where it hangs)."""
    BR, DK = [214, 176, 70], [60, 50, 40]
    sw = dict(tag='bell', pivot=[0, -0.1, -0.62])
    d = [P('Block', [0.3, 0.3, 0.06], [0, 0, 0], DK, 'Metal'), P('Block', [0.08, 0.08, 0.66], [0, 0, -0.33], DK, 'Metal'),
         P('Ball', [0.16, 0.16, 0.16], [0, -0.02, -0.66], DK, 'Metal'),
         P('Block', [0.03, 0.16, 0.03], [0, -0.16, -0.62], DK, 'Metal', **sw),
         P('Ball', [0.3, 0.24, 0.3], [0, -0.28, -0.62], BR, 'Metal', **sw)]                 # crown
    for k, (h, w) in enumerate(((0.12, 0.32), (0.12, 0.38), (0.1, 0.44), (0.08, 0.52))):   # flaring body
        d.append(P('Cylinder', [h, w, w], [0, -0.38 - k * 0.1, -0.62], BR, 'Metal', rot=[0, 0, 90], **sw))
    d.append(P('Cylinder', [0.05, 0.58, 0.58], [0, -0.7, -0.62], [236, 200, 96], 'Metal', rot=[0, 0, 90], **sw))   # lip
    d.append(P('Ball', [0.12, 0.12, 0.12], [0, -0.76, -0.62], [120, 96, 40], 'Metal', **sw))                       # clapper
    return d


M['door_bell'] = door_bell()


def piggy_bank(broken=False):
    """pink piggy bank (origin on the ground, snout to -Z). broken = smashed: pink shards, coins and a few bills."""
    PK, DK = [246, 150, 176], [220, 110, 140]
    import random
    R = random.Random(31)
    coins = [P('Cylinder', [0.05, 0.26, 0.26], [R.uniform(-1.1, 1.1), 0.03, R.uniform(-0.9, 0.9)], [232, 190, 70], 'Metal', rot=[0, 0, 90]) for _ in range(14)]
    if broken:
        d = []
        for i in range(10):
            sz = R.uniform(0.25, 0.55)
            d.append(P('Wedge', [sz, R.uniform(0.08, 0.16), sz], [R.uniform(-1.2, 1.2), 0.06, R.uniform(-1.0, 1.0)], PK,
                       rot=[R.uniform(-20, 20), R.uniform(0, 360), R.uniform(-20, 20)]))
        d.append(P('Cylinder', [0.18, 0.4, 0.4], [0.3, 0.2, -0.6], DK, rot=[0, 60, 90]))      # snout piece
        d.append(P('Ball', [0.16, 0.16, 0.08], [0.25, 0.32, -0.75], [20, 20, 24]))
        for i in range(3):
            pass
        return d
    d = [P('Ball', [1.05, 0.9, 1.35], [0, 0.62, 0], PK),
         P('Cylinder', [0.24, 0.46, 0.46], [0, 0.62, -0.7], DK, rot=[0, 90, 0]),
         P('Block', [0.36, 0.05, 0.06], [0, 1.07, 0.05], [40, 20, 28])]                   # coin slot
    for s in (-1, 1):
        d += [P('Ball', [0.08, 0.12, 0.05], [s * 0.09, 0.62, -0.83], [120, 50, 70]),     # nostrils
              P('Ball', [0.12, 0.14, 0.06], [s * 0.26, 0.86, -0.56], [20, 20, 24]),      # eyes
              P('Wedge', [0.24, 0.26, 0.14], [s * 0.3, 1.1, -0.3], PK, rot=[-20, 0, s * 20]),  # ears
              P('Cylinder', [0.3, 0.22, 0.22], [s * 0.3, 0.15, -0.35], PK, rot=[0, 0, 90]),
              P('Cylinder', [0.3, 0.22, 0.22], [s * 0.3, 0.15, 0.35], PK, rot=[0, 0, 90])]
    d.append(P('Ball', [0.14, 0.14, 0.14], [0, 0.75, 0.7], DK))                             # curly tail
    return d


M['piggy_bank'] = piggy_bank()
M['piggy_broken'] = piggy_bank(True)


def cash_stack():
    """Mr. Vale's fat stack of cash (origin bottom centre): banded green bills"""
    G = [118, 170, 100]
    d = [P('Block', [1.1, 0.5, 0.55], [0, 0.25, 0], G)]
    for k in range(5):
        d.append(P('Block', [1.12, 0.012, 0.57], [0, 0.06 + k * 0.09, 0], [90, 140, 80]))
    d.append(P('Block', [0.3, 0.52, 0.58], [0, 0.25, 0], [250, 246, 230], text={'text': '$', 'color': [40, 100, 50], 'bg': [250, 246, 230], 'size': 90}))
    return d


M['cash_stack'] = cash_stack()
def bills_37():
    """exactly $37, laid out flat and apart: $20 + $10 + $5 + $1 + $1 (origin = the middle of the spread)"""
    G, INK = [118, 170, 100], [40, 90, 40]
    d = []
    for k, (v, x, z, yaw) in enumerate((('$20', -0.9, 0.0, -8), ('$10', 0.0, 0.05, 6), ('$5', 0.9, -0.02, -4), ('$1', -0.45, 0.62, 12), ('$1', 0.5, 0.64, -10))):
        d.append(P('Block', [0.78, 0.02, 0.4], [x, 0.01 + k * 0.004, z], G, rot=[0, yaw, 0], text={'text': v, 'color': INK, 'bg': G, 'face': 'Top', 'size': 70}))
    return d


M['bills_37'] = bills_37()


def cane():
    """Mr. Vale's cane: glossy black shaft, gold knob and tip. Origin = the grip (attach to rhand); the shaft hangs down."""
    return [P('Ball', [0.3, 0.3, 0.3], [0, 0.12, 0], [226, 186, 70], 'Metal'),
            P('Cylinder', [0.12, 0.2, 0.2], [0, -0.06, 0], [226, 186, 70], 'Metal', rot=[0, 0, 90]),
            P('Cylinder', [1.9, 0.13, 0.13], [0, -1.05, 0], [20, 20, 24], rot=[0, 0, 90]),
            P('Cylinder', [0.12, 0.15, 0.15], [0, -2.0, 0], [226, 186, 70], 'Metal', rot=[0, 0, 90])]


M['cane'] = cane()


def lemonade_stand():
    """Ren's lemonade stand on the corner (origin ground centre, faces -Z): table, painted front, striped canopy,
    pitcher, cups and a money jar."""
    W, Y, WH = [196, 150, 100], [250, 214, 70], [252, 250, 240]
    d = [P('Block', [4.2, 0.2, 1.8], [0, 2.4, 0], W, 'WoodPlanks'),
         P('Block', [4.2, 1.9, 0.14], [0, 1.4, -0.86], Y, 'WoodPlanks', text={'text': 'LEMONADE\n25¢', 'color': [220, 60, 50], 'bg': Y, 'size': 90})]
    for x in (-1.95, 1.95):
        d += [P('Block', [0.2, 2.4, 0.2], [x, 1.2, 0.8], W, 'Wood'), P('Block', [0.2, 4.6, 0.2], [x, 2.3, -0.8], W, 'Wood'),
              P('Block', [0.14, 1.9, 1.6], [x + (0.07 if x > 0 else -0.07), 1.4, 0], Y, 'WoodPlanks')]
    for k in range(7):
        d.append(P('Block', [0.62, 0.12, 2.0], [-1.86 + k * 0.62, 4.7, -0.3], [230, 60, 60] if k % 2 else WH, 'Fabric', rot=[14, 0, 0]))
    d += [P('Cylinder', [0.8, 0.55, 0.55], [-0.8, 2.9, 0.1], GLASS, 'Glass', rot=[0, 0, 90], transp=0.5),
          P('Cylinder', [0.6, 0.5, 0.5], [-0.8, 2.82, 0.1], [250, 226, 90], rot=[0, 0, 90]),
          P('Block', [0.08, 0.4, 0.22], [-0.48, 2.95, 0.1], GLASS, 'Glass', transp=0.4)]
    for k, x in enumerate((0.0, 0.45, 0.9)):
        d.append(P('Cylinder', [0.34, 0.26, 0.26], [x, 2.67, -0.2], [230, 60, 60] if k % 2 else WH, rot=[0, 0, 90]))
    d += [P('Cylinder', [0.5, 0.42, 0.42], [1.5, 2.75, 0.2], GLASS, 'Glass', rot=[0, 0, 90], transp=0.55)] + \
         [P('Cylinder', [0.04, 0.2, 0.2], [1.5 + dx, 2.55 + k * 0.05, 0.2], [232, 190, 70], 'Metal', rot=[0, 0, 90]) for k, dx in enumerate((-0.05, 0.05, 0.0))]
    return d


M['lemonade_stand'] = lemonade_stand()


def hospital_bed():
    """flashback: Mia's hospital bed (origin ground centre, head end at +Z), IV stand and a heart monitor"""
    MT, BL = [200, 204, 212], [150, 196, 230]
    d = [P('Block', [3.4, 0.4, 7.0], [0, 1.6, 0], MT, 'Metal'), P('Block', [3.2, 0.5, 6.8], [0, 2.05, 0], [246, 246, 250], 'Fabric'),
         P('Block', [3.3, 0.18, 4.6], [0, 2.38, -1.1], BL, 'Fabric'), P('Block', [2.4, 0.5, 1.2], [0, 2.5, 2.7], [252, 252, 255], 'Fabric'),
         P('Block', [3.4, 2.4, 0.2], [0, 2.2, 3.5], MT, 'Metal'), P('Block', [3.4, 1.4, 0.2], [0, 1.7, -3.5], MT, 'Metal')]
    for x in (-1.6, 1.6):
        for z in (-3.2, 3.2):
            d += [P('Block', [0.2, 1.4, 0.2], [x, 0.7, z], MT, 'Metal'), P('Ball', [0.3, 0.3, 0.3], [x, 0.15, z], [40, 40, 44])]
        d.append(P('Block', [0.1, 0.5, 3.0], [x * 1.04, 2.6, 1.2], MT, 'Metal'))
    d += [P('Cylinder', [5.6, 0.12, 0.12], [-2.6, 2.8, 2.6], MT, 'Metal', rot=[0, 0, 90]), P('Block', [1.2, 0.08, 0.08], [-2.6, 5.6, 2.6], MT, 'Metal'),
          P('Block', [0.5, 0.8, 0.2], [-2.3, 5.1, 2.6], [220, 240, 255], 'Glass', transp=0.35),
          P('Block', [1.6, 1.2, 0.9], [2.7, 4.2, 3.0], [70, 74, 82], 'Metal'), P('Block', [1.6, 3.2, 0.2], [2.7, 1.6, 3.2], MT, 'Metal'),
          P('Block', [1.4, 1.0, 0.05], [2.7, 4.2, 2.53], [20, 30, 28], 'Neon', text={'text': '♥ 72', 'color': [80, 255, 120], 'bg': [16, 30, 22], 'size': 80})]
    return d


M['hospital_bed'] = hospital_bed()


def lunchbox(color, sandwich=True):
    d = [P('Block', [1.0, 0.7, 0.45], [0, 0.35, 0], color, text={'text': '★', 'color': [255, 255, 255], 'bg': color, 'size': 70}),
         P('Block', [0.5, 0.08, 0.08], [0, 0.88, 0], [60, 60, 66]), P('Block', [0.08, 0.2, 0.08], [-0.24, 0.78, 0], [60, 60, 66]),
         P('Block', [0.08, 0.2, 0.08], [0.24, 0.78, 0], [60, 60, 66])]
    if sandwich:
        d += [P('Block', [0.6, 0.08, 0.6], [1.0, 0.04, 0], [236, 200, 140]), P('Block', [0.64, 0.05, 0.62], [1.0, 0.1, 0], [110, 190, 80]),
              P('Block', [0.6, 0.06, 0.58], [1.0, 0.15, 0], [250, 210, 80]), P('Block', [0.6, 0.08, 0.6], [1.0, 0.22, 0], [236, 200, 140])]
    return d


M['lunchbox_red'] = lunchbox([220, 60, 60])
M['lunchbox_blue'] = lunchbox([60, 120, 220])


def truck(color=(210, 50, 50)):
    """the baker's pickup truck (origin ground centre, front to -Z), freshly fixed and shiny"""
    C = list(color)
    d = [P('Block', [5.2, 1.6, 11.0], [0, 1.9, 0], C), P('Block', [5.0, 2.2, 4.0], [0, 3.8, -1.2], C),
         P('Block', [4.6, 1.4, 0.1], [0, 4.0, -3.22], [150, 190, 220], 'Glass', transp=0.3),
         P('Block', [5.24, 0.9, 5.4], [0, 2.9, 2.8], C), P('Block', [4.6, 0.1, 5.2], [0, 2.5, 2.8], [60, 60, 64], 'Metal'),
         P('Block', [5.3, 0.5, 0.4], [0, 1.2, -5.6], [190, 190, 196], 'Metal'), P('Block', [5.3, 0.5, 0.4], [0, 1.2, 5.6], [190, 190, 196], 'Metal'),
         P('Block', [2.4, 0.8, 0.1], [0, 2.1, -5.52], [40, 40, 44], 'Metal')]
    for s in (-1, 1):
        d += [P('Block', [0.1, 1.2, 1.8], [s * 2.52, 4.0, -1.3], [150, 190, 220], 'Glass', transp=0.3),
              P('Block', [0.8, 0.5, 0.1], [s * 1.95, 2.3, -5.58], [255, 250, 220], 'Neon')]
        for z in (-3.4, 3.4):
            d += [P('Cylinder', [0.9, 2.2, 2.2], [s * 2.3, 1.1, z], [28, 28, 30], rot=[0, 0, 0]),
                  P('Cylinder', [0.94, 1.1, 1.1], [s * 2.32, 1.1, z], [190, 190, 196], 'Metal')]
    return d


M['truck'] = truck()


# ---------------------------------------------------------------- story 07: the Visitor (~8.4 studs: has to duck under a 7.4-stud door)
def visitor(hand='open'):
    """Tall, gaunt figure in a long dripping grey trench coat, collar up, pale hands with very long fingers,
    a smooth white oval mask with a keyhole where the mouth should be, wet black strands down the back of the head.
    Limb tags: armL armR (shoulder pivots, y 6.05), legL legR (hip pivots, y 3.7), head (neck pivot: nods / tilts).
    hand: open (fingers hanging) | point (right index straight, others curled) | grab (both hands hooked)."""
    COAT, COAT_D, PANTS, SHOE = [86, 92, 98], [64, 70, 76], [40, 42, 48], [22, 22, 24]
    SKIN, MASK, KEY, HAIR = [214, 214, 208], [242, 242, 236], [12, 12, 14], [16, 16, 20]
    DRIP = [150, 178, 200]
    d = []
    for s, tag in ((-1, 'legL'), (1, 'legR')):
        piv = [s * 0.45, 3.7, 0]
        d.append(P('Block', [0.56, 3.4, 0.6], [s * 0.45, 2.0, 0], PANTS, tag=tag, pivot=piv))
        d.append(P('Block', [0.62, 0.34, 1.05], [s * 0.45, 0.17, -0.12], SHOE, tag=tag, pivot=piv))
    # body: coat (torso) + belt + flared skirt to the shins, split at the front like a trench coat
    d.append(P('Block', [2.2, 2.5, 1.1], [0, 4.95, 0], COAT))
    d.append(P('Block', [2.26, 0.24, 1.16], [0, 3.86, 0], COAT_D))
    d.append(P('Block', [0.36, 0.3, 0.06], [0, 3.86, -0.6], [120, 110, 90], 'Metal'))    # buckle
    fl = math.radians(9)
    L = 2.4
    for sx in (-1, 1):   # two front flaps with a slit between them
        d.append(P('Block', [1.05, L, 0.1], [sx * 0.57, 3.75 - L / 2, -0.56 - L / 2 * math.sin(fl)], COAT, rot=[9, 0, 0]))
    d.append(P('Block', [2.2, L, 0.1], [0, 3.75 - L / 2, 0.56 + L / 2 * math.sin(fl)], COAT, rot=[-9, 0, 0]))
    fs = math.radians(3)   # the sides flare only a little, so the long hands hang clear of the coat
    for sx in (-1, 1):
        d.append(P('Block', [0.1, L, 1.2], [sx * (1.06 + L / 2 * math.sin(fs)), 3.75 - L / 2, 0], COAT, rot=[0, 0, sx * 3]))
    for k, (x, z) in enumerate([(-0.9, -0.8), (-0.3, -0.85), (0.4, -0.82), (1.0, -0.6), (-1.2, 0.3), (0.2, 0.85), (1.25, -0.1)]):   # drips off the hem
        d.append(P('Ball', [0.09, 0.2, 0.09], [x, 1.25 - (k % 3) * 0.12, z], DRIP, 'Glass', transp=0.25, name='drip'))
    # double-breasted buttons, lapels, the collar turned up round the neck
    for x in (-0.42, 0.42):
        for y in (4.3, 4.85, 5.4):
            d.append(P('Ball', [0.16, 0.16, 0.08], [x, y, -0.57], COAT_D))
    for sx in (-1, 1):
        d.append(P('Block', [0.36, 1.1, 0.06], [sx * 0.42, 5.6, -0.58], COAT_D, rot=[0, 0, -sx * 18]))
        d.append(P('Block', [0.12, 0.85, 0.95], [sx * 0.62, 6.48, 0.05], COAT, rot=[0, 0, sx * 8]))
    d.append(P('Block', [1.35, 0.85, 0.12], [0, 6.48, 0.5], COAT))
    d.append(P('Block', [2.0, 0.12, 1.12], [0, 6.24, 0], COAT))                               # shoulders
    # ---- coat details (user: "add some details ... especially behind")
    COAT_L, STAIN, PATCH, THREAD, BRASS = [104, 110, 116], [74, 80, 86], [84, 74, 64], [170, 166, 150], [150, 126, 70]
    sn = math.sin(math.radians(9))
    zb = lambda y, off=0.07: 0.56 + (3.75 - y) * sn + off          # on the flared back skirt panel
    zf = lambda y, off=0.07: -(0.56 + (3.75 - y) * sn + off)       # on the flared front flaps
    # back yoke (storm flap) across the shoulder blades, with piping
    d.append(P('Block', [2.24, 0.95, 0.08], [0, 5.76, 0.6], COAT_L))
    d.append(P('Block', [2.26, 0.07, 0.1], [0, 5.27, 0.61], COAT_D))
    # centre back seam down to the belt, and two side seams
    d.append(P('Block', [0.05, 1.3, 0.06], [0, 4.6, 0.58], COAT_D))
    for x in (-0.7, 0.7):
        d.append(P('Block', [0.03, 1.3, 0.06], [x, 4.6, 0.58], COAT_D))
    # half-belt across the back with two big buttons
    d.append(P('Block', [1.3, 0.3, 0.08], [0, 3.86, 0.63], COAT))
    for x in (-0.5, 0.5):
        d.append(P('Ball', [0.18, 0.18, 0.08], [x, 3.86, 0.68], COAT_D))
    # deep back vent: a dark slit, an overlapping flap and two buttons at its top
    d.append(P('Block', [0.07, 1.6, 0.05], [0, 2.15, zb(2.15, 0.04)], [20, 22, 26], rot=[-9, 0, 0]))
    d.append(P('Block', [0.42, 1.6, 0.05], [0.24, 2.15, zb(2.15, 0.06)], COAT_L, rot=[-9, 0, 0]))
    for y in (3.25, 3.05):
        d.append(P('Ball', [0.13, 0.13, 0.06], [0.36, y, zb(y, 0.1)], COAT_D))
    # a mended patch with cross stitches, off to one side
    d.append(P('Block', [0.56, 0.5, 0.05], [-0.55, 4.55, 0.6], PATCH))
    for (x, y) in [(-0.8, 4.77), (-0.3, 4.77), (-0.8, 4.33), (-0.3, 4.33), (-0.55, 4.79), (-0.55, 4.31)]:
        for r in (45, -45):
            d.append(P('Block', [0.12, 0.025, 0.03], [x, y, 0.635], THREAD, rot=[0, 0, r]))
    # water stains running down (back and front), darker where it's wet
    for (x, y, L) in [(0.45, 4.6, 0.9)]:
        d.append(P('Block', [0.16, L, 0.04], [x, y, 0.575], STAIN))
    for (x, y, L) in [(-0.6, 2.6, 1.5), (0.72, 2.3, 1.1)]:
        d.append(P('Block', [0.18, L, 0.04], [x, y, zb(y, 0.035)], STAIN, rot=[-9, 0, 0]))
    for (x, y, L) in [(-0.85, 4.5, 0.8), (0.95, 2.4, 1.1)]:
        z = -0.575 if y > 3.75 else zf(y, 0.035)
        d.append(P('Block', [0.14, L, 0.04], [x, y, z], STAIN, rot=None if y > 3.75 else [9, 0, 0]))
    # ragged, torn hem: uneven strips hanging off the back and sides
    for (x, L, r) in [(-0.9, 0.42, 6), (-0.45, 0.25, -4), (0.15, 0.5, 3), (0.62, 0.3, -7), (0.95, 0.45, 5)]:
        d.append(P('Block', [0.22, L, 0.05], [x, 1.35 - L / 2 + 0.05, zb(1.35 - L / 2, 0.02)], COAT, rot=[-9, 0, r]))
    for sx in (-1, 1):
        d.append(P('Block', [0.05, 0.35, 0.22], [sx * (1.06 + 2.4 * math.sin(math.radians(3))), 1.22, 0.25], COAT))
    # front: flapped hip pockets and an old pocket-watch chain (it keeps time)
    for x in (-0.6, 0.6):
        d.append(P('Block', [0.62, 0.22, 0.05], [x, 3.25, zf(3.25, 0.05)], COAT_D, rot=[9, 0, 0]))
        d.append(P('Ball', [0.1, 0.1, 0.05], [x, 3.2, zf(3.2, 0.09)], COAT_D))
    for k in range(8):
        t = k / 7
        d.append(P('Ball', [0.06, 0.06, 0.06], [0.42 + 0.45 * t, 4.85 - 0.5 * math.sin(t * math.pi) * 0.7 - 0.35 * t, -0.6], BRASS, shiny=True))
    # epaulettes with a button on each shoulder
    for sx in (-1, 1):
        d.append(P('Block', [0.62, 0.07, 0.46], [sx * 0.72, 6.335, 0], COAT_D))
        d.append(P('Ball', [0.12, 0.08, 0.12], [sx * 0.46, 6.38, 0], COAT_L))
    # arms: long sleeves, cuffs, pale hands with very long fingers (palms face in, fingers in a row front-to-back)
    for s, tag in ((-1, 'armL'), (1, 'armR')):
        piv = [s * 1.42, 6.05, 0]
        ax = s * 1.42
        d.append(P('Block', [0.62, 3.95, 0.66], [ax, 4.33, 0], COAT, tag=tag, pivot=piv))   # LONG arms (user): the sleeve hangs to the knees
        d.append(P('Block', [0.7, 0.26, 0.74], [ax, 2.45, 0], COAT_D, tag=tag, pivot=piv))
        d.append(P('Block', [0.68, 0.12, 0.72], [ax, 2.8, 0], COAT_D, tag=tag, pivot=piv))                 # sleeve strap
        d.append(P('Block', [0.06, 0.18, 0.22], [ax + s * 0.35, 2.8, 0], [150, 126, 70], 'Metal', tag=tag, pivot=piv))   # buckle
        d.append(P('Block', [0.05, 1.3, 0.04], [ax, 4.9, 0.34], COAT_D, tag=tag, pivot=piv))               # back sleeve seam
        d.append(P('Ball', [0.08, 0.18, 0.08], [ax + s * 0.1, 2.22, -0.2], DRIP, 'Glass', transp=0.25, tag=tag, pivot=piv, name='drip'))
        H0 = 1.72                                        # where the fingers start (bottom of the palm), below the coat hem
        d.append(P('Block', [0.38, 0.62, 0.54], [ax, H0 + 0.31, 0], SKIN, tag=tag, pivot=piv))            # palm
        for z in (-0.12, 0.0, 0.12):                     # bony tendons on the back of the hand
            d.append(P('Block', [0.04, 0.52, 0.05], [ax + s * 0.2, H0 + 0.31, z], [200, 198, 192], tag=tag, pivot=piv))
        d.append(P('Block', [0.11, 0.6, 0.11], [ax - s * 0.1, H0 + 0.08, -0.36], SKIN, tag=tag, pivot=piv, rot=[-22, 0, 0]))   # thumb
        for k, z in enumerate((-0.18, -0.06, 0.06, 0.18)):
            Lf = 1.3 - abs(k - 1.5) * 0.12
            if hand == 'point' and s == 1 and k != 0:        # curled fingers
                d.append(P('Block', [0.11, 0.5, 0.11], [ax, H0 - 0.18, z], SKIN, tag=tag, pivot=piv, rot=[40, 0, 0]))
                continue
            if hand == 'grab':                               # hooked: straight down, then the tips bent in
                d.append(P('Block', [0.11, Lf * 0.68, 0.11], [ax, H0 - Lf * 0.34, z], SKIN, tag=tag, pivot=piv))
                d.append(P('Block', [0.1, Lf * 0.36, 0.1], [ax - s * 0.14, H0 - Lf * 0.78, z], SKIN, tag=tag, pivot=piv, rot=[0, 0, s * 40]))
                d.append(P('Ball', [0.14, 0.14, 0.14], [ax, H0 - Lf * 0.68, z], [200, 198, 192], tag=tag, pivot=piv))
                continue
            fa = math.radians((20, 7, -7, -20)[k])      # fanned out
            L1, L2 = Lf * 0.58, Lf * 0.46
            kx, ky, kz = ax, H0 - math.cos(fa) * L1, z - math.sin(fa) * L1
            d.append(P('Block', [0.13, L1, 0.12], [ax, H0 - math.cos(fa) * L1 / 2, z - math.sin(fa) * L1 / 2], SKIN, tag=tag, pivot=piv, rot=[math.degrees(fa), 0, 0]))
            fb = fa * 1.4                                # the tips curl a little further out, like claws
            d.append(P('Block', [0.11, L2, 0.1], [kx - s * 0.04, ky - math.cos(fb) * L2 / 2, kz - math.sin(fb) * L2 / 2], SKIN, tag=tag, pivot=piv, rot=[math.degrees(fb), 0, s * 8]))
            d.append(P('Ball', [0.15, 0.15, 0.15], [kx, ky, kz], [200, 198, 192], tag=tag, pivot=piv))   # knuckle
            d.append(P('Ball', [0.1, 0.14, 0.1], [kx - s * 0.04, ky - math.cos(fb) * L2, kz - math.sin(fb) * L2], [70, 66, 62], tag=tag, pivot=piv))   # dark fingertip
    # head (user's sketch, then "make the hourglass 3D"): the whole head IS a 3D hourglass - bone-white caps and four posts,
    # see-through glass bulbs, glowing gold sand heaped in the bottom bulb, a little left in the top one, a thin stream between -
    # with the wide-brimmed hat sitting on the top cap
    hp = [0, 6.5, 0]
    DARK, BONE, GLASS, SAND = [26, 26, 30], [236, 230, 214], [190, 220, 240], [255, 168, 36]
    V = lambda shape, size, pos, color, mat='SmoothPlastic', **kw: d.append(P(shape, size, pos, color, mat, tag='head', pivot=hp, **kw))
    up = [0, 0, 90]                                      # Cylinder axis is X: this stands it upright
    V('Block', [0.5, 0.3, 0.5], [0, 6.5, 0.05], DARK)    # neck
    yb, yt = 6.72, 8.4                                   # bottom / top cap centres
    for y in (yb, yt):
        V('Cylinder', [0.16, 1.76, 1.76], [0, y, 0], BONE, rot=up, name='hourglass')
        V('Cylinder', [0.06, 1.86, 1.86], [0, y + (0.1 if y == yt else -0.1), 0], BONE, rot=up, name='hourglass')   # lip
    for k in range(4):                                   # posts
        a_ = math.radians(45 + k * 90)
        V('Cylinder', [yt - yb, 0.12, 0.12], [math.sin(a_) * 0.76, (yb + yt) / 2, -math.cos(a_) * 0.76], BONE, rot=up, name='hourglass')
        for y in (yb + 0.16, yt - 0.16):
            V('Ball', [0.18, 0.14, 0.18], [math.sin(a_) * 0.76, y, -math.cos(a_) * 0.76], BONE, name='hourglass')
    ym = (yb + yt) / 2                                   # the neck of the glass
    rb = (ym - yb - 0.08) / 2                            # bulb half-height
    cb, ct = yb + 0.08 + rb, ym + rb
    for c in (cb, ct):
        V('Ball', [1.32, rb * 2, 1.32], [0, c, 0], GLASS, 'Glass', transp=0.6, name='glass')
    V('Cylinder', [0.16, 0.16, 0.16], [0, ym, 0], GLASS, 'Glass', transp=0.5, rot=up, name='glass')
    # sand: a mound in the bottom bulb (ellipsoid + stepped heap), a little in the top bulb, the stream through the neck
    V('Ball', [1.1, rb * 1.2, 1.1], [0, cb - rb * 0.38, 0], SAND, 'Neon', name='sand')
    for k, (w, h) in enumerate([(0.86, 0.1), (0.6, 0.1), (0.34, 0.1)]):
        V('Cylinder', [h, w, w], [0, cb - rb * 0.1 + k * 0.09, 0], SAND, 'Neon', rot=up, name='sand')
    V('Ball', [0.66, rb * 0.7, 0.66], [0, ct - rb * 0.55, 0], SAND, 'Neon', name='sand')
    V('Cylinder', [ym - cb + 0.1, 0.06, 0.06], [0, (ym + cb) / 2 + 0.05, 0], SAND, 'Neon', rot=up, name='sand')
    # hat: wide brim + tall round-topped crown + band, resting on the top cap
    hb = yt + 0.16
    V('Cylinder', [0.16, 2.9, 2.9], [0, hb, 0], DARK, rot=up, name='hat')
    V('Cylinder', [0.9, 1.12, 1.12], [0, hb + 0.5, 0.02], DARK, rot=up, name='hat')
    V('Ball', [1.12, 0.66, 1.06], [0, hb + 0.94, 0.02], DARK, name='hat')
    V('Cylinder', [0.16, 1.16, 1.16], [0, hb + 0.17, 0.02], [60, 64, 70], rot=up, name='hat')
    # ---- soaking wet (user: "make the Visitor's coat dripping wet like the script describes")
    for k in range(10):                                  # drops hanging off the hat brim
        a_ = math.radians(k * 36 + 10)
        V('Ball', [0.1, 0.24 if k % 2 else 0.17, 0.1], [math.sin(a_) * 1.4, hb - 0.16 - (0.04 if k % 2 else 0), -math.cos(a_) * 1.4], DRIP, 'Glass', transp=0.2, name='drip')
    WATER = [40, 47, 55]      # real wet tracks on cloth read DARK and glossy, not light
    # glossy rivulets running down the coat: front flaps, back panel, sides and sleeves
    for (x, y, L) in [(-0.3, 2.6, 1.9), (0.75, 2.9, 1.4), (-0.95, 2.3, 1.0), (0.25, 2.2, 1.2)]:
        d.append(P('Block', [0.07, L, 0.03], [x, y, zf(y, 0.06)], WATER, 'WetGloss', rot=[9, 0, 0], name='drip'))
    for (x, y, L) in [(-0.2, 2.4, 1.8), (0.85, 2.7, 1.3), (-0.75, 3.0, 1.0)]:
        d.append(P('Block', [0.07, L, 0.03], [x, y, zb(y, 0.06)], WATER, 'WetGloss', rot=[-9, 0, 0], name='drip'))
    for (x, y, L) in [(-0.7, 5.0, 1.1), (0.15, 4.7, 1.6), (0.6, 5.3, 0.8)]:
        d.append(P('Block', [0.07, L, 0.03], [x, y, -0.585], WATER, 'WetGloss', name='drip'))
        d.append(P('Block', [0.07, L * 0.8, 0.03], [-x, y - 0.2, 0.62], WATER, 'WetGloss', name='drip'))
    for s_, tag in ((-1, 'armL'), (1, 'armR')):
        piv = [s_ * 1.42, 6.05, 0]
        for (z, y, L) in [(-0.34, 4.0, 1.8), (0.34, 4.6, 1.2)]:
            d.append(P('Block', [0.06, L, 0.03], [s_ * 1.42 + s_ * 0.12, y, z], WATER, 'WetGloss', tag=tag, pivot=piv, name='drip'))
        for k in range(3):                               # drops gathering at the cuff
            d.append(P('Ball', [0.09, 0.2, 0.09], [s_ * 1.42 + (k - 1) * 0.2, 2.28, (k - 1) * 0.22], DRIP, 'Glass', transp=0.2, tag=tag, pivot=piv, name='drip'))
    for (x, z) in [(-0.6, -0.95), (0.05, -0.9), (0.7, -0.75), (-1.05, -0.2), (1.15, 0.4), (-0.5, 0.95), (0.6, 0.9), (-1.15, 0.6)]:   # more off the hem
        d.append(P('Ball', [0.1, 0.26, 0.1], [x, 1.18, z], DRIP, 'Glass', transp=0.2, name='drip'))
    # the cloth itself soaked: darker and glossy
    for q in d:
        if q.get('color') in (COAT, COAT_D, COAT_L, STAIN, PANTS, PATCH, DARK) and q.get('mat', 'SmoothPlastic') == 'SmoothPlastic':
            q['mat'] = 'Wet'
            q['color'] = [max(0, int(v * 0.95)) for v in q['color']]   # soaked = a touch darker, still the grey of the script
    return d


M['visitor'] = visitor()
# the puddle it leaves: an uneven, dark, mirror-wet spill (a few overlapping thin discs), origin on the floor
M['puddle'] = [P('Cylinder', [0.03, w, d_], [x, 0.015 + k * 0.002, z], [58, 64, 72], 'WetGloss', rot=[0, r, 90], transp=0.3)
               for k, (w, d_, x, z, r) in enumerate([(4.2, 3.0, 0, 0, 0), (2.6, 2.2, 1.6, 0.9, 30), (2.2, 1.8, -1.5, -0.8, -20),
                                                    (1.6, 1.2, 0.6, -1.6, 10), (1.0, 0.8, -2.4, 0.6, 0), (0.7, 0.6, 2.9, -0.7, 0)])]
M['visitor_point'] = visitor('point')
M['visitor_grab'] = visitor('grab')


# ---------------------------------------------------------------- story 07 props (Night Knocks)
RED_DOOR, RED_PANEL, BRASS7 = [150, 30, 36], [128, 24, 30], [214, 178, 84]


def front_door(number='12', col=None, panel=None):
    """Ren's front door: red six-panel door, brass knob + keyhole, peephole, mail slot, number plate. Origin = bottom of the
    hinge edge; the door runs along +X (3.8 wide, 7.4 tall) and its outside faces -Z. Swing it with limb 'door' (rot [0, deg, 0])."""
    h = dict(tag='door', pivot=[0, 0, 0])
    RED_DOOR, RED_PANEL = col or globals()['RED_DOOR'], panel or globals()['RED_PANEL']
    d = [P('Block', [3.8, 7.4, 0.3], [1.9, 3.7, 0], RED_DOOR, 'Wood', **h)]
    for (y, ph) in ((1.35, 1.7), (3.55, 2.0), (5.95, 2.2)):
        for x in (1.05, 2.75):
            for z in (-0.17, 0.17):
                d.append(P('Block', [1.3, ph, 0.06], [x, y, z], RED_PANEL, 'Wood', **h))
                d.append(P('Block', [1.0, ph - 0.3, 0.06], [x, y, z * 1.2], RED_DOOR, 'Wood', **h))   # raised centre
    for z in (-1, 1):
        d.append(P('Ball', [0.34, 0.34, 0.3], [3.35, 3.55, z * 0.32], BRASS7, 'Metal', **h))             # knob
        d.append(P('Cylinder', [0.06, 0.5, 0.5], [3.35, 3.55, z * 0.17], BRASS7, 'Metal', rot=[0, 90, 0], **h))   # rose
        d.append(P('Block', [0.2, 0.36, 0.05], [3.35, 3.05, z * 0.18], BRASS7, 'Metal', **h))             # key plate
        d.append(P('Block', [0.05, 0.14, 0.06], [3.35, 3.03, z * 0.2], [20, 16, 14], **h))
    d.append(P('Cylinder', [0.1, 0.2, 0.2], [1.9, 4.75, -0.19], BRASS7, 'Metal', rot=[0, 90, 0], **h))       # peephole
    d.append(P('Block', [1.2, 0.28, 0.06], [1.9, 2.38, -0.19], BRASS7, 'Metal', **h))                        # mail slot
    d.append(P('Block', [1.0, 0.06, 0.07], [1.9, 2.38, -0.21], [40, 30, 20], **h))
    d.append(P('Block', [0.8, 0.6, 0.05], [1.9, 6.35, -0.24], BRASS7, 'Metal', text={'text': number, 'color': [30, 20, 10], 'bg': list(BRASS7), 'size': 400}, **h))
    for y in (1.0, 3.7, 6.4):
        d.append(P('Block', [0.24, 0.6, 0.38], [0.1, y, 0], [150, 150, 156], 'Metal', **h))   # hinges
    return d


def knob_insert():
    """close-up insert: a piece of the red door with the knob, which turns by itself (limb 'knob', rot [0, 0, deg] about its
    axis; the embossed bar across its face shows the turn). Origin = the knob's centre; faces -Z."""
    k = dict(tag='knob', pivot=[0, 0, -0.32])
    d = [P('Block', [2.6, 2.4, 0.3], [-0.4, 0, 0.0], RED_DOOR, 'Wood'),
         P('Block', [1.0, 1.6, 0.06], [-1.15, 0.2, -0.17], RED_PANEL, 'Wood'),
         P('Cylinder', [0.06, 0.5, 0.5], [0, 0, -0.17], BRASS7, 'Metal', rot=[0, 90, 0]),
         P('Block', [0.2, 0.36, 0.05], [0, -0.5, -0.18], BRASS7, 'Metal'), P('Block', [0.05, 0.14, 0.06], [0, -0.52, -0.2], [20, 16, 14]),
         P('Ball', [0.38, 0.38, 0.32], [0, 0, -0.34], BRASS7, 'Metal', **k),
         P('Block', [0.3, 0.05, 0.04], [0, 0, -0.5], [150, 116, 40], 'Metal', **k),           # embossed bar: shows it turning
         P('Ball', [0.08, 0.08, 0.03], [0.09, 0.09, -0.5], [255, 240, 200], 'Metal', **k)]
    return d


def handprint():
    """the Visitor's wet handprint: a big dark glossy palm, four very long fingers with round tips, a thumb, drips running down.
    Flat, faces -Z (put it just in front of the door's raised panels). Origin = the palm's centre."""
    W, HL = [22, 28, 36], [150, 180, 205]
    w = dict(transp=0.08)
    d = [P('Block', [0.86, 0.8, 0.02], [0, 0.05, 0], W, **w),
         P('Ball', [0.86, 0.5, 0.02], [0, -0.32, 0], W, **w)]
    for k, (x, L, a) in enumerate([(-0.3, 1.0, 9), (-0.1, 1.25, 3), (0.1, 1.2, -3), (0.3, 0.95, -9)]):
        ex, ey = x - math.sin(math.radians(a)) * L, 0.4 + math.cos(math.radians(a)) * L
        d.append(P('Block', [0.17, L, 0.02], [(x + ex) / 2, (0.4 + ey) / 2, 0], W, rot=[0, 0, a], **w))
        d.append(P('Ball', [0.19, 0.22, 0.02], [ex, ey, 0], W, **w))
    d.append(P('Block', [0.17, 0.75, 0.02], [-0.6, -0.05, 0], W, rot=[0, 0, 50], **w))      # thumb
    d.append(P('Ball', [0.2, 0.2, 0.02], [-0.88, 0.2, 0], W, **w))
    for (x, L) in ((-0.25, 0.8), (0.02, 1.3), (0.28, 0.6)):                                     # drips
        d.append(P('Block', [0.07, L, 0.02], [x, -0.5 - L / 2, 0], W, **w))
        d.append(P('Ball', [0.12, 0.16, 0.025], [x, -0.5 - L, 0], W, **w))
    for (x, y, sx, sy) in ((-0.15, 0.2, 0.12, 0.2), (0.12, 1.1, 0.05, 0.3), (-0.12, 0.95, 0.05, 0.25), (0.25, -0.1, 0.08, 0.1)):   # wet shine
        d.append(P('Ball', [sx, sy, 0.03], [x, y, -0.012], HL, transp=0.25))
    return d


def doormat():
    d = [P('Block', [3.2, 0.1, 1.9], [0, 0.05, 0], [124, 86, 52], 'Fabric'),
         P('Block', [2.9, 0.02, 1.6], [0, 0.11, 0], [150, 108, 66], 'Fabric', text={'text': 'WELCOME', 'color': [60, 34, 18], 'bg': [150, 108, 66], 'face': 'Top'})]
    return d


def alarm_clock(t='12:00'):
    """Ren's digital alarm clock on the nightstand (front -Z, origin bottom centre): red digits."""
    return [P('Block', [1.2, 0.62, 0.5], [0, 0.36, 0], [24, 24, 28]),
            P('Block', [1.0, 0.42, 0.04], [0, 0.38, -0.26], [10, 10, 12], text={'text': t, 'color': [255, 40, 40], 'bg': [10, 10, 12], 'font': '700 {fs}px "DSEG7 Classic", "Courier New", monospace'}),
            P('Block', [0.3, 0.06, 0.2], [0.35, 0.69, 0], [60, 60, 66]),
            P('Block', [0.2, 0.06, 0.4], [-0.4, 0.03, 0], [40, 40, 44]), P('Block', [0.2, 0.06, 0.4], [0.4, 0.03, 0], [40, 40, 44])]


def closet(parted=False):
    """Ren's closet: a tall two-door wardrobe (5.2 wide, 7.6 tall, 3 deep), origin ground centre, front -Z.
    Doors: limbs 'doorL' (hinge at x -2.6) and 'doorR' (hinge at x +2.6): open them outward with rot [0, 100, 0] / [0, -100, 0].
    Inside: dark back, a rail with shirts and a hoodie on hangers (hanging down to y 3.4), a shelf with boxes, shoes on the floor;
    room on the floor for someone to sit hidden behind the clothes."""
    WD, WD2, IN = [214, 190, 156], [190, 164, 128], [64, 52, 42]
    d = [P('Block', [5.2, 7.6, 0.2], [0, 3.8, 1.4], IN, 'Wood'),
         P('Block', [0.2, 7.6, 3.0], [-2.5, 3.8, 0], WD, 'Wood'), P('Block', [0.2, 7.6, 3.0], [2.5, 3.8, 0], WD, 'Wood'),
         P('Block', [5.2, 0.24, 3.0], [0, 7.5, 0], WD, 'Wood'), P('Block', [5.2, 0.3, 3.0], [0, 0.15, 0], WD, 'Wood'),
         P('Block', [4.8, 0.12, 1.6], [0, 6.5, 0.6], WD2, 'Wood'),
         P('Cylinder', [4.8, 0.1, 0.1], [0, 6.1, 0.1], [170, 170, 176], 'Metal')]
    clothes = [(-1.9, [220, 60, 60], 'tee'), (-1.45, [60, 120, 210], 'tee'), (-1.0, [240, 200, 60], 'long'), (-0.55, [90, 170, 90], 'tee'),
               (-0.1, [250, 250, 250], 'tee'), (0.35, [150, 90, 200], 'long'), (0.85, [70, 70, 80], 'hoodie'), (1.45, [200, 120, 60], 'long'),
               (1.9, [60, 160, 170], 'tee')]
    if parted:     # shoved to both ends of the rail (the Visitor's reveal): a gap in the middle
        neg = [c for c in clothes if c[0] < 0.1]; pos = [c for c in clothes if c[0] >= 0.1]
        clothes = [(-2.25 + k * 0.24, c, kd) for k, (_, c, kd) in enumerate(neg)] + [(2.2 - (len(pos) - 1 - k) * 0.28, c, kd) for k, (_, c, kd) in enumerate(pos)]
    for (x, c, kind) in clothes:
        d.append(P('Block', [0.04, 0.24, 0.04], [x, 6.17, 0.1], [160, 160, 166], 'Metal'))                       # hook
        d.append(P('Block', [0.05, 0.08, 1.2], [x, 5.98, 0.1], [170, 130, 90], 'Wood'))                        # hanger bar
        L = 2.1 if kind != 'hoodie' else 2.5
        d.append(P('Block', [0.22, L, 1.2], [x, 5.95 - L / 2, 0.1], c, 'Fabric'))                              # body (seen edge-on)
        sl = 0.6 if kind == 'tee' else 1.7
        for zz in (-0.75, 0.95):                                                                                 # sleeves hanging at the shoulders
            d.append(P('Block', [0.2, sl, 0.34], [x, 5.9 - sl / 2, zz], [max(0, v - 25) for v in c], 'Fabric'))
        if kind == 'hoodie':
            d.append(P('Ball', [0.3, 0.6, 0.7], [x, 5.55, 0.75], [max(0, v - 15) for v in c], 'Fabric'))
        if kind == 'tee' and c == [250, 250, 250]:
            for k in range(4):
                d.append(P('Block', [0.23, 0.12, 1.21], [x, 5.5 - k * 0.45, 0.1], [220, 60, 60], 'Fabric'))
    for k, x in enumerate((-1.6, -0.4, 0.9)):
        d.append(P('Block', [1.0, 0.7, 1.1], [x, 7.0, 0.7], [[200, 170, 120], [150, 190, 220], [210, 120, 120]][k], 'Cardboard' if False else 'SmoothPlastic'))
    for x in (1.6, 2.0):
        d.append(P('Block', [0.36, 0.3, 0.8], [x, 0.45, 0.6], [240, 240, 240]))
    for s, tag in ((-1, 'doorL'), (1, 'doorR')):
        piv = [s * 2.6, 0, -1.5]
        cx = s * 1.3
        d.append(P('Block', [2.6, 7.3, 0.18], [cx, 3.8, -1.55], WD, 'Wood', tag=tag, pivot=piv))
        for y in (2.0, 5.4):
            d.append(P('Block', [2.0, 2.6, 0.06], [cx, y, -1.67], WD2, 'Wood', tag=tag, pivot=piv))
            for k in range(6):                                               # louvre slats on the panels
                d.append(P('Block', [1.8, 0.08, 0.06], [cx, y - 1.0 + k * 0.4, -1.71], [176, 150, 116], 'Wood', tag=tag, pivot=piv))
        d.append(P('Ball', [0.22, 0.22, 0.22], [s * 0.25, 3.8, -1.72], [170, 170, 176], 'Metal', tag=tag, pivot=piv))
    return d


def fridge(full=True):
    """kitchen fridge: 3.2 wide, 6.8 tall, 2.6 deep, front -Z, origin ground centre. Door: limb 'door' hinged at x +1.6
    (open with rot [0, 110, 0]). Inside: white shelves (story prop glow for the inner light); full = leftovers in tubs and foil plates, empty =
    lids off, crumbs, one sad pickle jar. A note on the door: 'LEFTOVERS - DO NOT EAT'."""
    WH, IN = [240, 242, 246], [214, 226, 236]
    d = [P('Block', [3.2, 6.8, 0.2], [0, 3.4, 1.2], WH), P('Block', [0.2, 6.8, 2.6], [-1.5, 3.4, 0], WH), P('Block', [0.2, 6.8, 2.6], [1.5, 3.4, 0], WH),
         P('Block', [3.2, 0.2, 2.6], [0, 6.7, 0], WH), P('Block', [3.2, 0.4, 2.6], [0, 0.2, 0], WH),
         P('Block', [2.8, 6.0, 0.05], [0, 3.5, 1.08], IN),
         P('Block', [0.8, 0.1, 0.4], [0, 6.5, 0.6], [255, 250, 220], 'Neon')]   # inner light: give the story prop a 'glow' (no spotlight)
    for y in (1.6, 3.2, 4.8):
        d.append(P('Block', [2.8, 0.06, 2.2], [0, y, 0.0], [200, 226, 240], 'Glass', transp=0.3))
    if full:
        tubs = [(-0.8, 1.6, [240, 120, 60]), (0.1, 1.6, [120, 190, 90]), (0.9, 1.6, [230, 210, 120]),
                (-0.7, 3.2, [200, 90, 60]), (0.6, 3.2, [250, 230, 200]), (-0.3, 4.8, [180, 120, 80])]
        for (x, y, c) in tubs:
            d.append(P('Block', [0.7, 0.4, 0.7], [x, y + 0.23, 0], c))
            d.append(P('Block', [0.74, 0.08, 0.74], [x, y + 0.47, 0], [60, 120, 200]))     # blue lid
        d.append(P('Cylinder', [0.08, 1.1, 1.1], [0.7, 4.9, 0.1], [200, 200, 206], 'Metal', rot=[0, 0, 90]))   # foil plate
        d.append(P('Ball', [0.7, 0.4, 0.6], [0.7, 5.05, 0.1], [196, 200, 206], 'Metal'))
    else:
        for (x, y) in ((-0.8, 1.6), (0.1, 1.6), (-0.7, 3.2), (0.6, 3.2)):
            d.append(P('Block', [0.7, 0.4, 0.7], [x, y + 0.23, 0], [236, 236, 240], 'Glass', transp=0.4))   # empty tubs
        for (x, z) in ((-0.3, -0.3), (0.2, 0.2), (0.5, -0.4), (-0.6, 0.4)):
            d.append(P('Block', [0.08, 0.04, 0.06], [x, 1.66, z], [190, 140, 80]))                      # crumbs
        d.append(P('Block', [0.74, 0.08, 0.74], [-0.2, 4.86, 0.3], [60, 120, 200], rot=[0, 20, 0]))
        d.append(P('Cylinder', [0.6, 0.4, 0.4], [0.9, 5.1, 0.2], [120, 170, 90], 'Glass', rot=[0, 0, 90], transp=0.2))
    h = dict(tag='door', pivot=[1.6, 0, -1.3])
    d += [P('Block', [3.2, 6.6, 0.3], [0, 3.45, -1.45], WH, **h),
          P('Block', [0.16, 2.4, 0.2], [-1.25, 4.2, -1.72], [190, 190, 196], 'Metal', **h),
          P('Block', [2.6, 0.08, 0.6], [0, 2.4, -1.0], WH, **h), P('Block', [2.6, 0.5, 0.06], [0, 2.65, -0.72], WH, **h),
          P('Cylinder', [0.7, 0.3, 0.3], [-0.6, 2.8, -1.0], [250, 250, 250], rot=[0, 0, 90], **h),   # milk
          P('Cylinder', [0.8, 0.26, 0.26], [0.4, 2.85, -1.0], [230, 80, 60], 'Glass', rot=[0, 0, 90], transp=0.2, **h),
          P('Block', [1.3, 0.9, 0.03], [0.3, 4.9, -1.62], [255, 250, 160], text={'text': 'LEFTOVERS\nDO NOT EAT', 'color': [40, 40, 40], 'bg': [255, 250, 160]}, **h),
          P('Ball', [0.16, 0.16, 0.08], [0.3, 5.3, -1.64], [220, 40, 40], **h)]
    return d


def takeout():
    """an opened Chinese takeout box with noodles spilling, and its wire handle (origin bottom centre)."""
    return [P('Block', [0.7, 0.8, 0.7], [0, 0.4, 0], [248, 248, 244]), P('Block', [0.72, 0.18, 0.72], [0, 0.4, 0], [200, 40, 40]),
            P('Block', [0.7, 0.4, 0.05], [0, 0.95, -0.42], [248, 248, 244], rot=[-35, 0, 0]),
            P('Block', [0.7, 0.4, 0.05], [0, 0.95, 0.42], [248, 248, 244], rot=[35, 0, 0]),
            P('Ball', [0.6, 0.3, 0.6], [0, 0.82, 0], [240, 210, 130]),
            P('Block', [0.05, 0.5, 0.05], [0.15, 1.0, -0.1], [240, 210, 130], rot=[0, 0, 30]), P('Block', [0.05, 0.45, 0.05], [-0.1, 1.0, 0.1], [240, 210, 130], rot=[0, 0, -25]),
            P('Block', [0.04, 0.6, 0.04], [0.2, 1.1, 0.1], [200, 160, 100], 'Wood', rot=[10, 0, -20]), P('Block', [0.04, 0.6, 0.04], [0.28, 1.1, 0.12], [200, 160, 100], 'Wood', rot=[10, 0, -28])]


def drumstick():
    """a chicken drumstick (hand prop, origin = where it's held, the meat end up)."""
    return [P('Cylinder', [0.5, 0.1, 0.1], [0, 0.0, 0], [244, 236, 220], rot=[0, 0, 90]),
            P('Ball', [0.18, 0.14, 0.14], [0, -0.27, 0], [244, 236, 220]),
            P('Ball', [0.38, 0.55, 0.38], [0, 0.4, 0], [196, 120, 50]), P('Ball', [0.2, 0.2, 0.1], [0.08, 0.5, -0.17], [226, 160, 80])]


def plate(food=True):
    """dinner plate (origin bottom centre): food = meatloaf, mashed potato, peas, fork + knife; else just the clean plate + napkin."""
    d = [P('Cylinder', [0.08, 1.4, 1.4], [0, 0.04, 0], [250, 250, 248], rot=[0, 0, 90]),
         P('Cylinder', [0.04, 1.0, 1.0], [0, 0.09, 0], [236, 236, 232], rot=[0, 0, 90]),
         P('Block', [0.08, 0.02, 1.0], [-0.85, 0.032, 0], [190, 190, 196], 'Metal'), P('Block', [0.08, 0.02, 1.0], [0.85, 0.032, 0], [190, 190, 196], 'Metal'),
         P('Block', [0.4, 0.02, 0.4], [-0.85, 0.012, 0.6], [200, 60, 60], 'Fabric')]          # fork lies ON the napkin (no Z-fighting)
    if food:
        d += [P('Block', [0.45, 0.22, 0.3], [-0.15, 0.2, 0.15], [120, 70, 44]), P('Block', [0.36, 0.03, 0.2], [-0.15, 0.32, 0.15], [170, 50, 36]),
              P('Ball', [0.4, 0.26, 0.4], [0.22, 0.2, -0.05], [248, 236, 200])]
        for k in range(7):
            d.append(P('Ball', [0.08, 0.08, 0.08], [-0.2 + (k % 4) * 0.1, 0.13, -0.25 - (k // 4) * 0.1], [90, 170, 60]))
    return d


def pell_table(two=True):
    """Mrs. Pell's antique round dining table (origin ground centre): dark carved wood top with a moulded edge, a turned
    pedestal and four curved claw feet; lace doilies under the plates and the brass candlestick. Her plate at -Z and,
    when two, Harold's place at +Z (plate with food, a glass)."""
    WD, WD2, WDL, LACE = [74, 40, 26], [58, 30, 20], [96, 56, 36], [250, 246, 236]
    up = [0, 0, 90]
    d = [P('Cylinder', [0.22, 3.9, 3.9], [0, 2.56, 0], WD, 'Wood', rot=up),               # top
         P('Cylinder', [0.18, 4.04, 4.04], [0, 2.44, 0], WDL, 'Wood', rot=up),            # moulded edge
         P('Cylinder', [0.4, 3.4, 3.4], [0, 2.24, 0], WD2, 'Wood', rot=up),               # apron
         P('Cylinder', [1.5, 0.7, 0.7], [0, 1.35, 0], WD, 'Wood', rot=up),                # turned pedestal
         P('Ball', [1.0, 0.7, 1.0], [0, 1.95, 0], WDL, 'Wood'),
         P('Ball', [1.1, 0.8, 1.1], [0, 0.75, 0], WDL, 'Wood'),
         P('Cylinder', [0.3, 1.2, 1.2], [0, 0.45, 0], WD2, 'Wood', rot=up)]
    for k in range(4):                                                                     # curved feet with claws
        a_ = math.radians(45 + k * 90)
        sx, sz = math.sin(a_), math.cos(a_)
        d.append(P('Block', [0.34, 0.3, 1.3], [sx * 0.75, 0.3, sz * 0.75], WD, 'Wood', rot=[0, math.degrees(a_), 0]))
        d.append(P('Ball', [0.42, 0.34, 0.42], [sx * 1.4, 0.17, sz * 1.4], WDL, 'Wood'))
    d.append(P('Cylinder', [0.02, 1.3, 1.3], [0, 2.68, 0], LACE, 'Fabric', rot=up))         # doily under the candle
    for k in range(12):
        a_ = math.radians(k * 30)
        d.append(P('Ball', [0.22, 0.02, 0.22], [math.sin(a_) * 0.68, 2.68, math.cos(a_) * 0.68], LACE, 'Fabric'))
    d += [P('Cylinder', [0.12, 0.45, 0.45], [0, 2.74, 0], [214, 178, 84], 'Metal', rot=up),
          P('Cylinder', [0.45, 0.18, 0.18], [0, 2.98, 0], [214, 178, 84], 'Metal', rot=up),
          P('Cylinder', [0.7, 0.22, 0.22], [0, 3.5, 0], [250, 246, 230], rot=up),
          P('Ball', [0.12, 0.22, 0.12], [0, 3.95, 0], [255, 190, 80], 'Neon')]
    sets = [(-1.15, True)] + ([(1.15, True)] if two else [])
    for (z, food) in sets:
        d.append(P('Cylinder', [0.02, 1.8, 1.8], [0, 2.68, z], LACE, 'Fabric', rot=up))      # lace doily place mat
        for q in plate(food):
            q = dict(q); q['pos'] = [q['pos'][0], q['pos'][1] + 2.69, q['pos'][2] + z]; d.append(q)
        d.append(P('Cylinder', [0.5, 0.22, 0.22], [0.75, 2.94, z - 0.35 * (1 if z < 0 else -1)], [214, 232, 244], 'Glass', rot=up, transp=0.4))
    return d


def photo_frame():
    """Harold's photo in a dark wooden frame with a brass plate 'HAROLD 1921-1985'
    (stands on a mantel; origin bottom centre, faces -Z). The photo shows him in 1985 with normal skin: same cap, same cardigan."""
    FR, SEP = [60, 38, 24], [214, 194, 150]
    d = [P('Block', [1.5, 1.95, 0.12], [0, 1.15, 0], FR, 'Wood'), P('Block', [1.5, 0.3, 0.2], [0, 0.32, -0.02], FR, 'Wood'),
         P('Block', [1.2, 1.5, 0.03], [0, 1.2, -0.07], SEP),
         P('Block', [0.12, 1.3, 0.12], [0, 0.62, 0.36], FR, 'Wood', rot=[25, 0, 0]),       # stand (leans back, behind the frame)
         P('Block', [0.9, 0.3, 0.06], [0, 0.32, -0.12], [214, 178, 84], 'Metal', text={'text': 'HAROLD\n1921-1985', 'color': [30, 20, 10], 'bg': [214, 178, 84]}),
         # the photo itself: a faded 1985 snapshot rendered from his own model (normal skin, kind eyes), framed under glass
         P('Block', [1.2, 1.5, 0.03], [0, 1.2, -0.08], SEP, text={'text': '', 'image': '/stories/07_night_knocks/assets/harold_1985.jpg', 'bg': list(SEP)}),
         P('Block', [1.22, 1.52, 0.01], [0, 1.2, -0.105], [230, 240, 250], 'Glass', transp=0.85)]
    return d


M['front_door'] = front_door()
M['pell_door'] = front_door('27', [96, 54, 110], [80, 42, 94])
M['kids_door'] = front_door('14', [50, 110, 190], [40, 92, 166])
M['knob_insert'] = knob_insert()
M['handprint'] = handprint()
M['doormat'] = doormat()
M['alarm_1200'] = alarm_clock('12:00')
M['alarm_1159'] = alarm_clock('11:59')
M['closet'] = closet()
M['closet_parted'] = closet(parted=True)
M['fridge'] = fridge(True)
M['fridge_empty'] = fridge(False)
M['takeout'] = takeout()
M['drumstick'] = drumstick()
M['plate_food'] = plate(True)
M['plate_empty'] = plate(False)
M['pell_table'] = pell_table(True)
M['pell_table_one'] = pell_table(False)
M['photo_harold'] = photo_frame()

import sys as _s117; _s117.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models_s117 import add_models as _add_s117
_add_s117(M, P)        # Series 117 (magic academy) props + the arena crawler
_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '09_gold_rain'))
from models import add_models as _add_s09
_add_s09(M, P)         # story 09 Rain Is Gold: the hook, coins, sacks, signs, umbrellas, buckets, net, wheelbarrow, knobs, candy, statue plinth, TVs
_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '10_snowmen'))
from snow_models import add_models as _add_s10
_add_s10(M, P)         # story 10 Snowmen: Lumpy, the police / chef / bathrobe snowmen and Bartholomew (one model per face)
_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '11_call_tomorrow'))
from call_models import add_models as _add_s11
_add_s11(M, P)         # story 11 Call From Tomorrow: phones, tablet, phone cake, party things, the lock door, pancakes, bikes, bus (needs: pip install shapely)

_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '12_birthday_song'))
from bday_models import add_models as _add_s12
_add_s12(M, P)         # story 12 Birthday Song: curtain windows, radio, ice cream truck, cakes, syrup, hose, parrot, calendar + promise, doctor's bag, the cure

_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '13_series117_part2'))
from p2_models import add_models as _add_s13
_add_s13(M, P)         # Series 117 Part 2: the oldest Book of Paths, the forbidden gate, Kai's lantern and notebook, the bandages
_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '14_series117_part3'))
from p3_models import add_models as _add_s14
_add_s14(M, P)         # Series 117 Part 3: the hunters' bow and arrow

_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '15_missing_posters'))
from mp_props import add_models as _add_s15
_add_s15(M, P)         # story 15 Missing Posters: the hat, the posters, purple tape, the bedroom window and door

_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '16_feelings_soup'))
from soup_props import add_models as _add_s16
_add_s16(M, P)         # story 16 Food Tastes Like the Cook's Feelings: the silver pot, five soups, trays, the gray machine, the vending machine, mop and bucket, the puppy, hospital things
_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '17_one_hug'))
from hug_props import add_models as _add_s17  # noqa: E402
_add_s17(M, P)         # story 17 One Hug: the red mittens, golden frame, nail board, chest hearts, shovel, ice cream, blizzard TV, front doors, snow heaps

_s117.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stories', '18_kind_flowers'))
from kind_props import add_models as _add_s18  # noqa: E402
_add_s18(M, P)         # story 18 Kind Flowers: picked flowers (bloom.js), the black sack, the map with 63 crosses, the list, the chart, the mower, cats, doors

out = os.path.join(os.path.dirname(__file__), '..', 'shared', 'models.json')
import sys as _sys; _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zfight_fix import fix_zfighting
_n = sum(fix_zfighting(parts, verbose=False, floor=False) for parts in M.values())   # props can stand on shelves: check undersides too   # user rule: never any Z-fighting
print(f'z-fighting fix (models): pushed out {_n} faces', file=_sys.stderr)
json.dump(M, open(out, 'w'), indent=0)
print('models:', ', '.join(f'{k}({len(v)})' for k, v in M.items()))
