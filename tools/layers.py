"""3D layered clothing builders (Roblox layered-clothing / welded-accessory style).

Each builder returns a list of pieces for an actor's spec["layers"]:
  {on: torso|rarm|larm|rleg|lleg|head|hips, shape: block|ball|cyl|wedge, size, pos, rot, c | fabric, noShadow}
Coordinates are studs from the centre of the body part (torso 2x2x1, limbs 1x2x1, head = r 0.6 cylinder 1.2 tall,
hips = the bottom of the torso). Front = -Z. The right arm/leg is +X.
The engine (preview/engine.js buildActor) and Studio (roblox/src/ActorBuilder.lua) both read these.
"""
import math

T = 0.08  # cloth thickness


def _p(on, size, pos, rot=None, c=None, fabric=None, shape='block', **kw):
    d = {'on': on, 'shape': shape, 'size': [round(v, 3) for v in size], 'pos': [round(v, 3) for v in pos]}
    if rot:
        d['rot'] = rot
    if fabric:
        d['fabric'] = fabric
    else:
        d['c'] = c
    d.update(kw)
    return d


def _mat(m):
    """m is either an [r,g,b] colour or a fabric dict"""
    return {'fabric': m} if isinstance(m, dict) else {'c': m}


def coat(m, length=2.0, open_w=0.5, top=1.0, depth=1):
    """Jacket / cardigan / track top body: back, two front panels (gap open_w in the middle), shoulders.
    depth = which layer it is (1 = on the shirt, 2 = over a waistcoat): each layer sits one cloth thickness further out,
    so stacked garments never share a plane (no flicker)."""
    o = (depth - 1) * T
    length = length + o          # an outer layer reaches up to its own (raised) shoulder piece: no gap under the shoulders
    y = top + o - length / 2 + 0.02     # panel tops tucked 0.02 up into the shoulder piece: never level with the arm tops
    # the R6 arms cover the torso's sides, so a coat is front + back + shoulders, exactly 2 wide (nothing pokes into the arms)
    out = [_p('torso', [2.0, length, T], [0, y, 0.5 + T / 2 + o], **_mat(m)),
           _p('torso', [2.012, T, 1 + 2 * T + 2 * o + 0.012], [0, top + T / 2 - 0.001 + o, 0], **_mat(m))]   # 0.006 wider than the panels each side
    w = (2.0 - open_w) / 2
    for s in (-1, 1):
        out.append(_p('torso', [w, length, T], [s * (open_w / 2 + w / 2), y, -0.5 - T / 2 - o], **_mat(m)))
    return out


def vest(m, v_depth=0.55, open_w=0.6, length=1.92):
    """Waistcoat: closed below a V opening at the neck (open_w wide, v_depth deep)."""
    top, y = 1.0, 1.0 - length / 2 + 0.02
    out = [_p('torso', [2.0, length, T], [0, y, 0.5 + T / 2], **_mat(m))]
    low = length - v_depth
    out.append(_p('torso', [2.0, low, T], [0, top - v_depth - low / 2, -0.5 - T / 2], **_mat(m)))
    w = (2.0 - open_w) / 2
    for s in (-1, 1):
        out.append(_p('torso', [w, v_depth, T], [s * (open_w / 2 + w / 2), top - v_depth / 2, -0.5 - T / 2], **_mat(m)))
        out.append(_p('torso', [w + 0.012, T, 1 + 2 * T + 0.012], [s * (open_w / 2 + w / 2), top + T / 2 - 0.001, 0], **_mat(m)))   # shoulder straps
    return out


def sleeves(m, length=1.8, cuff=None, cuff_h=0.14):
    out = []
    for arm in ('rarm', 'larm'):
        # the sleeve's top sits 0.04 above the arm's top and the cuff's bottom 0.012 below the sleeve's: never flush (Z-fighting)
        out.append(_p(arm, [1 + 2 * T + 0.04, length, 1 + 2 * T + 0.04], [0, 1 - length / 2 + 0.04, 0], **_mat(m)))   # 0.02 proud of the torso panels' faces
        if cuff:
            out.append(_p(arm, [1 + 2 * T + 0.08, cuff_h, 1 + 2 * T + 0.08], [0, 1 - length + 0.04 + cuff_h / 2 - 0.012, 0], c=cuff))
    return out


def ring(on, c, y, h=0.12, grow=0.06, w=1.0, d=1.0):
    return _p(on, [w + 2 * T + grow, h, d + 2 * T + grow], [0, y, 0], c=c)


def skirt(m, length=0.95, flare=11, top=0.18, waist=None):
    """Flared skirt on the hips: four panels tilted out at the bottom + a waistband."""
    s = math.sin(math.radians(flare))
    y = top - length / 2
    out = [_p('hips', [2.22, length, T], [0, y, -0.56 - length / 2 * s], rot=[flare, 0, 0], **_mat(m)),
           _p('hips', [2.22, length, T], [0, y, 0.56 + length / 2 * s], rot=[-flare, 0, 0], **_mat(m)),
           _p('hips', [T, length, 1.24], [1.06 + length / 2 * s, y, 0], rot=[0, 0, flare], **_mat(m)),
           _p('hips', [T, length, 1.24], [-1.06 - length / 2 * s, y, 0], rot=[0, 0, -flare], **_mat(m))]
    out.append(_p('hips', [2.2, 0.16, 1.2], [0, top - 0.06, 0], c=waist or (m['color'] if isinstance(m, dict) else m)))
    return out


def round_skirt(m, length=1.3, top=0.0, waist=(2.62, 1.56), hem=(3.2, 2.2), hem_c=None, petticoat=None):
    """a full swing skirt: one smooth cone from the waist to the hem (starts at the hips' centre so it stays clear of the arms)"""
    tp = waist[0] / hem[0]
    f = {'rep': [4, length / 1.6], **_mat(m)} if isinstance(m, dict) else _mat(m)
    out = [_p('hips', [hem[0], length, hem[1]], [0, top - length / 2, 0], shape='cyl', taper=tp, **f)]
    if hem_c:
        out.append(_p('hips', [hem[0] + 0.05, 0.09, hem[1] + 0.05], [0, top - length + 0.06, 0], shape='cyl', c=hem_c))
    if petticoat:
        out.append(_p('hips', [hem[0] - 0.1, length, hem[1] - 0.1], [0, top - length / 2 - 0.12, 0], shape='cyl', taper=tp, c=petticoat))
    return out


def buttons(c, x, ys, z=-0.5 - T - 0.02, size=0.11):
    return [_p('torso', [size, size, 0.06], [x, y, z], c=c, shape='ball') for y in ys]


def lapels(c, open_w, depth=1):
    z = -0.5 - T * depth - 0.03
    return [_p('torso', [0.26, 0.8, 0.05], [s * (open_w / 2 + 0.12), 0.56, z], rot=[0, 0, -s * 16], c=c) for s in (-1, 1)]


def flat_collar(c):
    return [_p('torso', [0.46, 0.3, 0.05], [s * 0.22, 0.86, -0.5 - T - 0.03], rot=[0, 0, s * 32], c=c) for s in (-1, 1)]


def bowtie(c, y=0.86, z=-0.62):
    return [_p('torso', [0.3, 0.22, 0.1], [s * 0.15, y, z], rot=[0, 0, s * 10], c=c, shape='ball') for s in (-1, 1)] + \
           [_p('torso', [0.12, 0.12, 0.12], [0, y, z - 0.02], c=c, shape='ball')]


def tie(c, z=-0.56):
    return [_p('torso', [0.2, 0.16, 0.08], [0, 0.88, z], c=c), _p('torso', [0.18, 1.0, 0.05], [0, 0.3, z + 0.01], c=c),
            _p('torso', [0.13, 0.13, 0.05], [0, -0.2, z + 0.01], rot=[0, 0, 45], c=c)]


def neckerchief(m, knot):
    return [_p('torso', [0.62, 0.62, 0.06], [0, 0.72, -0.62], rot=[0, 0, 45], **_mat(m)),   # in front of an apron bib
            _p('torso', [1.16, 0.14, 1.1], [0, 0.97, 0], **_mat(m)),
            _p('torso', [0.18, 0.16, 0.14], [0, 0.93, -0.64], c=knot, shape='ball')]


def necklace(c, n=11, r=0.38, z=-0.56, bead=0.085):
    out = []
    for k in range(n):
        a = math.pi * (0.12 + 0.76 * k / (n - 1))
        out.append(_p('torso', [bead, bead, bead], [math.cos(a) * r, 1.0 - math.sin(a) * 0.28, z], c=c, shape='ball'))
    return out


def watch_chain(c, z=-0.6):
    pts = [(-0.55, -0.15), (-0.45, -0.24), (-0.32, -0.29), (-0.18, -0.29), (-0.06, -0.24), (0.0, -0.17)]
    return [_p('torso', [0.06, 0.06, 0.06], [x, y, z], c=c, shape='ball') for x, y in pts] + \
           [_p('torso', [0.16, 0.16, 0.06], [-0.58, -0.08, z], c=c, shape='cyl', rot=[90, 0, 0], shiny=True)]


def chest_pocket(c, x=0.58, y=0.35, z=-0.6, pen=None):
    out = [_p('torso', [0.42, 0.36, 0.05], [x, y, z], c=c)]
    if pen:
        out.append(_p('torso', [0.06, 0.26, 0.06], [x + 0.1, y + 0.2, z + 0.01], c=pen))
    return out


def strap_bag(strap, bag, flap, side=-1):
    """Crossbody satchel: strap over one shoulder, bag on the opposite hip."""
    out = [_p('torso', [0.14, 2.55, 0.05], [0, 0.02, -0.62], rot=[0, 0, side * 38], c=strap),
           _p('torso', [0.14, 2.55, 0.05], [0, 0.02, 0.62], rot=[0, 0, -side * 38], c=strap),
           _p('torso', [0.14, 0.05, 1.24], [side * 0.62, 1.03, 0], c=strap),
           _p('hips', [0.07, 0.62, 0.12], [-side * 1.18, -0.2, 0], c=strap),
           _p('hips', [0.34, 0.6, 0.86], [-side * 1.24, -0.78, 0], c=bag),
           _p('hips', [0.36, 0.3, 0.88], [-side * 1.26, -0.58, 0], c=flap),
           _p('hips', [0.37, 0.1, 0.14], [-side * 1.27, -0.7, -0.22], c=[220, 190, 90], shiny=True)]
    return out


def apron(c, ties, pocket=None):
    out = [_p('torso', [1.6, 1.5, 0.05], [0, -0.22, -0.56], c=c),
           _p('hips', [1.6, 1.0, 0.05], [0, -0.45, -0.62], rot=[4, 0, 0], c=c),
           _p('torso', [1.1, 0.5, 0.05], [0, 0.72, -0.56], c=c)]
    for s in (-1, 1):
        out.append(_p('torso', [0.1, 0.5, 1.12], [s * 1.04, -0.75, 0], c=ties))  # waist ties round the sides
        out.append(_p('torso', [0.12, 0.08, 1.12], [s * 0.5, 1.03, 0], c=ties))   # neck strap over the shoulders
    out.append(_p('torso', [0.36, 0.3, 0.12], [0, -0.75, 0.58], c=ties, shape='ball'))  # bow at the back
    if pocket:
        out.append(_p('hips', [0.7, 0.36, 0.05], [0, -0.3, -0.68], rot=[4, 0, 0], c=pocket))
    return out


def fanny_pack(c, zip_c):
    return [ring('torso', c, -0.86, h=0.12, grow=0.04, w=2.0, d=1.0),
            _p('torso', [0.8, 0.42, 0.32], [0, -0.76, -0.7], c=c, shape='block'),
            _p('torso', [0.7, 0.04, 0.05], [0, -0.66, -0.87], c=zip_c)]


def sleeve_stripes(c, length=1.8):
    out = []
    for arm, s in (('rarm', 1), ('larm', -1)):
        out.append(_p(arm, [0.04, length - 0.05, 0.16], [s * (0.5 + T + 0.02), 1 - length / 2, 0], c=c))
    return out


def zip_edges(c, open_w, length=2.0, top=1.0):
    return [_p('torso', [0.06, length, 0.04], [s * (open_w / 2 + 0.03), top - length / 2, -0.5 - T - 0.02], c=c) for s in (-1, 1)]


def heart(c, x, y, z=-0.6):
    return [_p('torso', [0.16, 0.16, 0.05], [x - 0.055, y + 0.03, z], c=c, shape='ball'),
            _p('torso', [0.16, 0.16, 0.05], [x + 0.055, y + 0.03, z], c=c, shape='ball'),
            _p('torso', [0.16, 0.16, 0.05], [x, y - 0.04, z], rot=[0, 0, 45], c=c)]


def star_pin(c, x, y, z=-0.6):
    return [_p('torso', [0.2, 0.07, 0.04], [x, y, z], rot=[0, 0, a], c=c, shiny=True) for a in (0, 60, 120)]


def pocket_square(c, x=0.62, y=0.52, z=-0.64):
    return [_p('torso', [0.3, 0.12, 0.05], [x, y, z], c=[30, 30, 36]),
            _p('torso', [0.13, 0.13, 0.04], [x - 0.06, y + 0.07, z - 0.01], rot=[0, 0, 45], c=c),
            _p('torso', [0.13, 0.13, 0.04], [x + 0.06, y + 0.07, z - 0.01], rot=[0, 0, 45], c=c)]


def leg_cuffs(c, y=-0.9, h=0.16):
    return [ring(leg, c, y, h=h, grow=0.0) for leg in ('rleg', 'lleg')]


# ---- 3D facial hair (head pieces; the face decal keeps the mouth below them)
def walrus_mustache(c):
    return [_p('head', [0.46, 0.15, 0.2], [s * 0.18, -0.055, -0.6], rot=[0, 0, -s * 14], c=c, shape='ball') for s in (-1, 1)] + \
           [_p('head', [0.22, 0.12, 0.18], [0, -0.035, -0.62], c=c, shape='ball')]


def handlebar_mustache(c):
    out = []
    for s in (-1, 1):
        out.append(_p('head', [0.3, 0.13, 0.15], [s * 0.13, -0.06, -0.6], rot=[0, 0, -s * 8], c=c, shape='ball'))
        out.append(_p('head', [0.12, 0.16, 0.1], [s * 0.3, -0.0, -0.56], rot=[0, 0, -s * 30], c=c, shape='ball'))
    return out


def pencil_mustache(c):
    return [_p('head', [0.22, 0.035, 0.04], [s * 0.12, -0.05, -0.6], rot=[0, 0, -s * 8], c=c) for s in (-1, 1)]
