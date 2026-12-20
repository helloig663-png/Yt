"""Story 09 "Rain Is Gold" prop models (added to shared/models.json by tools/gen_models.py). Revamp 2: every prop rebuilt for detail.

Model space: y up, front = -Z, origin on the ground (hand props: origin = the grip). Materials: 'Gold' (polished, reflects a
soft sky), 'Burlap', 'Fabric', 'Shiny' (glossy plastic). Shapes 'Lathe' (turned profiles) and 'Torus' (rings) are engine shapes.
  hook / hook_noline   the giant golden fishing hook (~24 studs, origin = bottom of the bend) on its braided line (160 up)
  coin / coin_up       a hero coin: raised rim, reeded edge, sunken field, embossed cloud with rays and falling coins
  coin_pile            a heap of overlapping coins (two layers, some on edge, short stacks, strays around it)
  coin_spill           loose coins over ~6 x 6 (driveways, streets)
  coin_sack(_held)     a burlap money bag tied with rope, patched, '$' stencil, coins spilling from the neck
  for_sale             a realtor's FOR SALE sign on a white post with a bracket, hooks and a GOLDEN REALTY rider
  umbrella_up          an umbrella turned upside down to catch coins: the crook handle up (origin = grip), the canopy a bowl below
  bucket(_gold/_candy) a moulded sand bucket with a rolled rim, ridges, a starfish and a wire handle (colors main / accent)
  net                  Leo's car-sized net: telescopic gold pole, foam grip, yoke, wrapped hoop, deep diamond-mesh bag with coins
  wheelbarrow_gold     Grandpa's 1979 wheelbarrow (steel tub, rolled rim, tyre, spokes, frame, grips, rust) heaped with gold
  knob_plastic / knob_gold   door close-ups: Ren's cheap cream plastic knob vs a neighbour's ornate gold knob
  candy / candy_pile   wrapped sweets, peppermints, lollipops, toffees, gumdrops
  statue_base          the marble plinth under the Mayor's gold statue (his actor with statue: true, scale 3.4, at h 3.6)
  tv_70 / tv_100       a flat TV on a stand showing the forecast (pictures from make_assets.py)
"""
import math
import random

GOLD, GOLD_D, GOLD_L, GOLD_DD = [238, 168, 34], [196, 128, 22], [252, 206, 90], [140, 88, 14]


def _n(v):
    l = math.sqrt(sum(q * q for q in v)) or 1.0
    return [q / l for q in v]


def _x(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _euler(X, Y, Z):
    """three.js Euler 'XYZ' (degrees) for a part whose local axes map to world X, Y, Z"""
    R = [[X[0], Y[0], Z[0]], [X[1], Y[1], Z[1]], [X[2], Y[2], Z[2]]]
    ry = math.asin(max(-1.0, min(1.0, R[0][2])))
    if abs(R[0][2]) < 0.9999:
        rx, rz = math.atan2(-R[1][2], R[2][2]), math.atan2(-R[0][1], R[0][0])
    else:
        rx, rz = math.atan2(R[2][1], R[1][1]), 0.0
    return [round(math.degrees(rx), 2), round(math.degrees(ry), 2), round(math.degrees(rz), 2)]


def axis_rot(x_axis, up=(0, 1, 0)):
    """rotation that turns the part's +X axis to x_axis (Cylinders and Cones run along X)"""
    X = _n(x_axis)
    u = list(up) if abs(sum(a * b for a, b in zip(X, up))) < 0.95 else [1, 0, 0]
    Z = _n(_x(X, u))
    Y = _x(Z, X)
    return _euler(X, Y, Z)


def yaxis_rot(y_axis, fwd=(0, 0, -1)):
    """rotation that turns the part's +Y axis to y_axis (Lathe shapes and coins turn about Y)"""
    Y = _n(y_axis)
    f = list(fwd) if abs(sum(a * b for a, b in zip(Y, fwd))) < 0.95 else [1, 0, 0]
    X = _n(_x(Y, f))
    Z = _x(X, Y)
    return _euler(X, Y, Z)


def add_models(M, P):
    def seg(a, b, r, color, mat='SmoothPlastic', **kw):
        """a cylinder (rod, rope, cord) from point a to point b"""
        d = [b[i] - a[i] for i in range(3)]
        L = math.sqrt(sum(q * q for q in d))
        return P('Cylinder', [L, r * 2, r * 2], [(a[i] + b[i]) / 2 for i in range(3)], color, mat, rot=axis_rot(d), **kw)

    def poly(pts, r, color, mat='SmoothPlastic', joints=True, **kw):
        out = []
        for k in range(len(pts) - 1):
            out.append(seg(pts[k], pts[k + 1], r, color, mat, **kw))
            if joints and k:
                out.append(P('Ball', [r * 2] * 3, pts[k], color, mat, **kw))
        return out

    # ------------------------------------------------------------------ coins
    COIN_PROF = [[0, 0.28], [0.36, 0.28], [0.385, 0.36], [0.4, 0.5], [0.47, 0.5], [0.5, 0.4], [0.5, -0.4], [0.47, -0.5],
                 [0.4, -0.5], [0.385, -0.36], [0.36, -0.28], [0, -0.28]]      # raised rim, sunken field, bevelled edge

    def coin_parts(c=(0, 0, 0), up=(0, 1, 0), s=1.0, hero=False, spin=0.0):
        """a coin centred at c, its face normal = up. hero: reeded edge + full emblem; else a light version for piles"""
        D, T = 0.82 * s, 0.13 * s
        rot = yaxis_rot(up, fwd=(math.sin(spin), 0, -math.cos(spin)))
        out = [P('Lathe', [D, T, D], list(c), GOLD, 'Gold', rot=rot, profile=COIN_PROF, seg=36 if hero else 22)]
        U = _n(up)
        f = [math.sin(spin), 0, -math.cos(spin)]
        if abs(sum(a * b for a, b in zip(U, f))) > 0.95:
            f = [1, 0, 0]
        A = _n(_x(U, f))                                   # in-face axes
        B = _x(A, U)
        pt = lambda x, z, h: [c[i] + A[i] * x * s + B[i] * z * s + U[i] * h * s for i in range(3)]
        for side in ((1, -1) if hero else (1,)):           # the emblem, embossed on the field: a cloud raining coins
            h = side * 0.032
            out += [P('Ball', [0.2 * s, 0.05 * s, 0.13 * s], pt(-0.07, -0.05, h), GOLD_L, 'Gold', rot=rot),
                    P('Ball', [0.16 * s, 0.05 * s, 0.12 * s], pt(0.07, -0.07, h), GOLD_L, 'Gold', rot=rot),
                    P('Ball', [0.14 * s, 0.05 * s, 0.1 * s], pt(0.0, -0.12, h), GOLD_L, 'Gold', rot=rot)]
            if hero:
                for k in range(3):                         # three little coins falling from it
                    out.append(P('Lathe', [0.06 * s, 0.03 * s, 0.06 * s], pt(-0.09 + k * 0.09, 0.08 + (k % 2) * 0.05, h * 0.8), GOLD_L, 'Gold', rot=rot, profile=[[0, 0.5], [0.5, 0.3], [0.5, -0.3], [0, -0.5]], seg=12))
                for k in range(16):                        # a ring of dots inside the rim
                    a = k * math.pi / 8
                    out.append(P('Ball', [0.032 * s] * 3, pt(math.cos(a) * 0.31, math.sin(a) * 0.31, h * 0.75), GOLD_L, 'Gold'))
        if hero:
            for k in range(44):                            # the reeded edge
                a = k * 2 * math.pi / 44
                n_ = [A[i] * math.cos(a) + B[i] * math.sin(a) for i in range(3)]
                out.append(P('Block', [0.026 * s, 0.1 * s, 0.03 * s], [c[i] + n_[i] * 0.41 * s for i in range(3)], GOLD_D, 'Gold',
                             rot=_euler(_n(_x(U, n_)), U, n_)))
        return out

    M['coin'] = coin_parts((0, 0.065, 0), hero=True)
    M['coin_up'] = coin_parts((0, 0.41, 0), up=(0, 0, -1), hero=True)
    M['coin_rain'] = coin_parts((0, 0, 0))
    M['coin_rain_hero'] = coin_parts((0, 0, 0), hero=True)   # close-ups of the rain (reeded edge, full emblem)            # the falling coin (engine coinrain instances these parts): the same design as every coin prop

    def spaced(rnd, n, gen, gap, tries=60):
        """n points from gen() kept at least gap apart (coins that never cut into each other)"""
        pts = []
        for _ in range(n):
            for _ in range(tries):
                q = gen()
                if all((q[0] - a[0]) ** 2 + (q[1] - a[1]) ** 2 >= gap * gap for a in pts):
                    pts.append(q)
                    break
        return pts

    def coin_pile(w=3.4, h=1.15, n1=70, n2=28, seed=3, strays=10, stacks=3):
        rnd = random.Random(seed)
        prof = [[0, 0.5]] + [[0.5 * math.sin(math.radians(a)), 0.5 * math.cos(math.radians(a)) ** 1.3 - 0.5 + 0.5] for a in range(8, 91, 8)] + [[0.5, -0.5], [0, -0.5]]
        d = [P('Lathe', [w * 0.94, h, w * 0.86], [0, h / 2 - 0.05, 0], GOLD_DD, 'Gold', profile=[[0, 0.5], [0.22, 0.44], [0.36, 0.22], [0.45, -0.1], [0.5, -0.5], [0, -0.5]], seg=28)]
        surf = lambda u: h * max(0.0, 1 - u ** 1.7)       # u = 0 at the top .. 1 at the edge
        # three layers of coins over the mound: in a layer no two coins touch; each layer rides 0.15 above the one below
        # (more than a coin's thickness), so coins overlap like a real heap but never cut through each other
        for layer, n, rr in ((0, n1, 0.97), (1, n2 + n1 // 3, 0.85), (2, n2, 0.66)):
            def gen(rr=rr):
                a, u = rnd.random() * 2 * math.pi, math.sqrt(rnd.random()) * rr
                return (math.cos(a) * u * w / 2, math.sin(a) * u * w * 0.46, a, u)
            for x, z, a, u in spaced(rnd, n, gen, 0.84):
                y = surf(u) + 0.03 + layer * 0.15
                slope = 1.7 * h * u ** 0.7 / (w / 2)       # the coin lies on the slope, plus a little tumble
                nrm = _n([math.cos(a) * slope + rnd.uniform(-0.12, 0.12), 1.0, math.sin(a) * slope + rnd.uniform(-0.12, 0.12)])
                d += coin_parts((x, y, z), nrm, spin=rnd.random() * 6.28)
        for k in range(4):                                 # a few standing on edge, leaning into the heap
            a = rnd.random() * 6.28
            x, z = math.cos(a) * w * 0.33, math.sin(a) * w * 0.3
            d += coin_parts((x, surf(0.66) * 0.7 + 0.36, z), _n([math.cos(a), 0.35, math.sin(a)]), spin=a)
        for k in range(stacks):                            # short stacks at the foot of the heap
            a = rnd.random() * 6.28
            x, z = math.cos(a) * w * 0.6, math.sin(a) * w * 0.55
            for j in range(4 + rnd.randrange(5)):
                d += coin_parts((x + rnd.uniform(-0.03, 0.03), 0.066 + j * 0.134, z + rnd.uniform(-0.03, 0.03)), spin=rnd.random() * 6.28)
        for k in range(strays):                            # strays rolled away on the ground
            a = rnd.random() * 6.28
            r_ = w * (0.55 + rnd.random() * 0.4)
            d += coin_parts((math.cos(a) * r_, 0.065 + k * 0.006, math.sin(a) * r_ * 0.9), _n([rnd.uniform(-0.1, 0.1), 1, rnd.uniform(-0.1, 0.1)]), spin=rnd.random() * 6.28)
        return d

    M['coin_pile'] = coin_pile()

    def coin_spill(w=6.0, n=70, seed=5):
        """loose coins scattered over w x w: each lies flat in its own spot (none cut into another)"""
        rnd = random.Random(seed)
        d = []
        for x, z in spaced(rnd, n, lambda: (rnd.uniform(-w / 2, w / 2), rnd.uniform(-w / 2, w / 2)), 0.86):
            d += coin_parts((x, 0.065, z), spin=rnd.random() * 6.28)
        return d

    M['coin_spill'] = coin_spill()

    # ------------------------------------------------------------------ the giant golden fishing hook on its braided line
    def hook(line=True):
        d = []
        r, R = 0.95, 4.2
        cy = R + r                                                      # the bend's centre (its bottom touches y 0)
        d.append(P('Torus', [2 * R, 2 * R, 2 * R], [0, cy, 0], GOLD, 'Gold', rot=[0, 0, 180], tube=r / (2 * R), arc=180, seg=48))   # the bend
        d.append(P('Lathe', [2 * r, 16.0, 2 * r], [R, cy + 8.0, 0], GOLD, 'Gold', profile=[[0.5, -0.5], [0.47, 0.5], [0, 0.5], [0, -0.5]], seg=28))   # the shank, tapering a hair
        d.append(P('Lathe', [2 * r, 2.4, 2 * r], [-R, cy + 1.2, 0], GOLD, 'Gold', profile=[[0.5, -0.5], [0.46, 0.5], [0, 0.5], [0, -0.5]], seg=28))
        d.append(P('Lathe', [2 * r * 0.92, 3.6, 2 * r * 0.92], [-R, cy + 4.2, 0], GOLD_L, 'Gold', profile=[[0.5, -0.5], [0.36, -0.1], [0.16, 0.3], [0.0, 0.5], [0, -0.5]], seg=28))   # the point
        d.append(P('Cone', [2.0, r * 1.3, r * 0.9], [-R + 0.72, cy + 3.5, 0], GOLD_L, 'Gold', rot=[0, 0, -62], sides=14, top=0.02))   # the barb, pointing back inside
        ey = cy + 16.0 + 1.55
        d.append(P('Torus', [3.1, 3.1, 3.1], [R, ey, 0], GOLD_D, 'Gold', tube=0.62 / 3.1, seg=40))             # the eye
        d.append(P('Lathe', [2 * r * 1.08, 0.7, 2 * r * 1.08], [R, cy + 16.0, 0], GOLD_D, 'Gold', profile=[[0.5, -0.5], [0.44, 0.5], [0, 0.5], [0, -0.5]]))   # the collar under the eye
        for k in range(3):                                                # forged grooves round the shank
            d.append(P('Torus', [2 * r + 0.02, 2 * r + 0.02, 2 * r + 0.02], [R, cy + 12.5 + k * 0.9, 0], GOLD_D, 'Gold', rot=[90, 0, 0], tube=0.04, seg=28))
        if line:   # the line, as thick as a tree: three twisted plies, tied through the eye with a fat knot, going up into the clouds
            top = ey + 1.55
            d += [P('Ball', [2.2, 1.9, 2.2], [R, top + 0.25, 0], [226, 222, 208], 'Fabric'),
                  P('Torus', [1.6, 1.6, 1.6], [R, ey + 0.4, 0], [226, 222, 208], 'Fabric', rot=[0, 90, 0], tube=0.18, seg=24)]   # the loop through the eye
            for ply in range(3):                                          # three plies spiralling round each other
                pts = []
                for k in range(0, 121):
                    y = top + 0.6 + k * 1.3
                    a = ply * 2.094 + k * 0.55
                    pts.append([R + math.cos(a) * 0.42, y, math.sin(a) * 0.42])
                d += poly(pts, 0.6, [230 - ply * 12, 226 - ply * 12, 212 - ply * 14], 'Fabric', joints=False)
        return d

    M['hook'] = hook()
    M['hook_noline'] = hook(False)

    # ------------------------------------------------------------------ the money bag
    def sack(held=False):
        BUR, BUR_D, ROPE = [186, 146, 92], [150, 112, 66], [226, 204, 150]
        oy = -3.6 if held else 0.0
        prof = [[0, -0.5], [0.38, -0.5], [0.47, -0.4], [0.5, -0.22], [0.47, -0.02], [0.38, 0.13], [0.25, 0.24], [0.15, 0.31], [0.12, 0.37], [0.12, 0.42], [0, 0.42]]
        d = [P('Lathe', [2.7, 3.6, 2.5], [0, oy + 1.8, 0], BUR, 'Burlap', profile=prof, seg=36)]
        d.append(P('Lathe', [1.25, 0.9, 1.25], [0, oy + 3.55, 0], BUR, 'Burlap', profile=[[0.18, -0.5], [0.3, -0.1], [0.5, 0.35], [0.44, 0.5], [0.0, 0.3], [0, -0.5]], seg=12))   # ruffled mouth
        d += [P('Torus', [0.95, 0.95, 0.95], [0, oy + 3.17, 0], ROPE, 'Fabric', rot=[90, 0, 0], tube=0.1, seg=28),   # rope wound twice
              P('Torus', [0.95, 0.95, 0.95], [0, oy + 3.34, 0], ROPE, 'Fabric', rot=[90, 0, 0], tube=0.1, seg=28),
              P('Ball', [0.34, 0.3, 0.3], [0.3, oy + 3.25, -0.36], ROPE, 'Fabric')]
        d += poly([[0.36, oy + 3.2, -0.42], [0.5, oy + 2.8, -0.62], [0.56, oy + 2.45, -0.76]], 0.06, ROPE, 'Fabric')   # rope ends hanging
        d += poly([[0.24, oy + 3.2, -0.44], [0.2, oy + 2.75, -0.66], [0.26, oy + 2.5, -0.78]], 0.06, ROPE, 'Fabric')
        rnd = random.Random(7)
        for k in range(10):                                               # coins heaped in the open mouth, a few spilling over
            a, u = rnd.random() * 6.28, rnd.random() * 0.36
            d += coin_parts((math.cos(a) * u, oy + 3.85 + (0.36 - u) * 0.4, math.sin(a) * u), _n([math.cos(a) * 0.5, 1, math.sin(a) * 0.5]), spin=rnd.random() * 6)
        if not held:
            for k in range(5):
                a = rnd.uniform(-1.2, 1.2) - 1.57
                d += coin_parts((math.cos(a) * 1.7, 0.065 + k * 0.006, math.sin(a) * 1.5), spin=rnd.random() * 6)   # each a hair higher: never coplanar
        return d

    M['coin_sack'] = sack()
    M['coin_sack_held'] = sack(True)

    # ------------------------------------------------------------------ FOR SALE sign
    WH, RED, BLUE = [248, 248, 246], [206, 32, 40], [30, 60, 140]
    fs = [P('Block', [0.42, 5.6, 0.42], [-1.7, 2.8, 0], WH, 'Wood'),
          P('Lathe', [0.62, 0.62, 0.62], [-1.7, 5.85, 0], WH, 'Shiny', profile=[[0, -0.5], [0.36, -0.5], [0.24, -0.25], [0.5, 0.05], [0.0, 0.5]]),   # finial
          P('Block', [3.4, 0.34, 0.34], [-0.2, 5.2, 0], WH, 'Wood'),
          P('Block', [0.2, 1.5, 0.2], [-1.25, 4.62, 0], WH, 'Wood', rot=[0, 0, -45]),                      # brace
          P('Block', [0.1, 0.1, 1.0], [-0.2, 5.2, 0], WH)]
    for x in (-1.0, 0.8):                                                   # eye bolts + S-hooks
        fs += [P('Torus', [0.18, 0.18, 0.18], [x, 4.98, 0], [70, 70, 76], 'Metal', rot=[0, 90, 0], tube=0.18),
               P('Torus', [0.18, 0.18, 0.18], [x, 4.8, 0], [70, 70, 76], 'Metal', rot=[0, 0, 0], tube=0.18)]
    fs += [P('Block', [2.8, 1.8, 0.14], [-0.1, 3.82, 0], WH),
           P('Block', [2.62, 1.62, 0.15], [-0.1, 3.82, 0], RED, text={'text': 'FOR\nSALE', 'color': [255, 255, 255], 'bg': RED}),
           P('Block', [2.62, 1.62, 0.15], [-0.1, 3.82, 0], RED, text={'text': 'FOR\nSALE', 'color': [255, 255, 255], 'bg': RED, 'face': 'Back'}),
           P('Block', [2.4, 0.5, 0.1], [-0.1, 2.68, 0], BLUE, text={'text': 'GOLDEN REALTY', 'color': [255, 220, 90], 'bg': BLUE}),
           P('Block', [2.4, 0.5, 0.1], [-0.1, 2.68, 0], BLUE, text={'text': 'GOLDEN REALTY', 'color': [255, 220, 90], 'bg': BLUE, 'face': 'Back'})]
    fs += [P('Block', [0.06, 0.32, 0.06], [x, 2.98, 0], [70, 70, 76], 'Metal') for x in (-0.9, 0.7)]
    fs += [P('Ball', [0.9, 0.3, 0.8], [-1.7, 0.05, 0], [110, 84, 54], 'Grass')]   # turned earth at the foot of the post
    M['for_sale'] = fs

    # ------------------------------------------------------------------ an umbrella turned upside down: crook up, canopy a bowl below
    def umbrella_up():
        """held by the crook (origin = the grip in the hand), hanging straight down at the holder's side; the canopy opened
        the wrong way up into a wide shallow bowl (8 panels, ribs on the seams, tips) catching coins: like the user's sketch"""
        SH, RIB, WOOD = [60, 60, 66], [44, 44, 48], [92, 52, 30]
        d = [P('Torus', [0.56, 0.56, 0.56], [0.28, 0.38, 0], WOOD, 'Wood', tube=0.13, arc=200, seg=24),          # the crook, over the hand
             P('Lathe', [0.26, 0.7, 0.26], [0, 0.0, 0], WOOD, 'Wood', profile=[[0.5, -0.5], [0.5, 0.5], [0, 0.5], [0, -0.5]], seg=16),   # the grip
             seg([0, -0.3, 0], [0, -2.0, 0], 0.05, SH, 'Metal'),                                                  # the shaft down into the bowl
             P('Lathe', [0.2, 0.3, 0.2], [0, -0.75, 0], [30, 30, 34], profile=[[0.5, -0.5], [0.5, 0.5], [0.2, 0.5], [0.2, -0.5]])]   # the runner
        Rr, top_y, bot_y, n = 1.2, -1.1, -2.0, 8
        prof = [[0.0, -0.5], [0.14, -0.47], [0.26, -0.38], [0.36, -0.22], [0.43, -0.02], [0.48, 0.24], [0.5, 0.5]]   # a wide shallow bowl
        H = top_y - bot_y
        for k in range(n):
            d.append(P('Lathe', [2 * Rr, H, 2 * Rr], [0, (top_y + bot_y) / 2, 0], 'main' if k % 2 else 'accent', 'Fabric',
                       profile=prof, phi=[k * 45, 45], seg=8, double=True))
        for k in range(n):                                                        # ribs along the seams, tips, stretchers up to the runner
            a = math.radians(k * 45)
            ca, sa = math.cos(a), math.sin(a)
            pts = [[ca * r_ * 2 * Rr * 1.012, (top_y + bot_y) / 2 + y_ * H + 0.012, -sa * r_ * 2 * Rr * 1.012] for r_, y_ in prof[1:]]
            d += poly(pts, 0.026, RIB, 'Metal')
            d.append(P('Lathe', [0.09, 0.22, 0.09], [pts[-1][0], pts[-1][1] + 0.1, pts[-1][2]], [240, 240, 240], 'Shiny', profile=[[0.5, -0.5], [0.2, 0.5], [0, 0.5], [0, -0.5]]))
            d.append(seg([0, -0.75, 0], [pts[3][0] * 0.98, pts[3][1] + 0.04, pts[3][2] * 0.98], 0.018, RIB, 'Metal'))
        d.append(P('Lathe', [0.12, 0.32, 0.12], [0, bot_y - 0.14, 0], [240, 240, 240], 'Shiny', profile=[[0.5, 0.5], [0.4, -0.2], [0, -0.5], [0, 0.5]]))   # the ferrule, pointing down
        rnd = random.Random(2)
        pts_ = spaced(rnd, 14, lambda: (lambda a, u: (math.cos(a) * u, math.sin(a) * u))(rnd.random() * 6.28, 0.15 + rnd.random() * 0.65), 0.5)
        for x, z in pts_:                                                         # coins collected in the bowl
            r_ = math.hypot(x, z) / (2 * Rr)
            j = max(k for k in range(len(prof) - 1) if prof[k][0] <= r_)        # the bowl's surface height under the coin
            f_ = (r_ - prof[j][0]) / (prof[j + 1][0] - prof[j][0])
            y = (top_y + bot_y) / 2 + H * (prof[j][1] + f_ * (prof[j + 1][1] - prof[j][1])) + 0.09
            d += coin_parts((x, y, z), _n([-x * 0.5, 1, -z * 0.5]), s=0.58, spin=rnd.random() * 6)
        return d

    M['umbrella_up'] = umbrella_up()

    # ------------------------------------------------------------------ candy
    CANDY = [[255, 64, 90], [60, 190, 255], [255, 206, 40], [120, 214, 70], [190, 100, 255], [255, 140, 40]]

    def wrapped(c, color, axis, s=1.0):
        """a round sweet in a twist wrapper: glossy body, shine, pleated frilly ends"""
        X = _n(axis)
        out = [P('Ball', [0.6 * s, 0.46 * s, 0.46 * s], list(c), color, 'Shiny', rot=axis_rot(X))]
        for sg in (-1, 1):
            e = [c[i] + X[i] * sg * 0.32 * s for i in range(3)]
            f = [c[i] + X[i] * sg * 0.5 * s for i in range(3)]
            out.append(seg(e, [c[i] + X[i] * sg * 0.4 * s for i in range(3)], 0.07 * s, color, 'Shiny'))   # the twist
            out.append(P('Cone', [0.24 * s, 0.4 * s, 0.4 * s], f, color, 'Shiny', rot=axis_rot([-sg * q for q in X]), sides=9, top=0.1, transp=0.15))   # the frill
        return out

    def peppermint(c, s=1.0):
        out = [P('Lathe', [0.62 * s, 0.22 * s, 0.62 * s], list(c), [250, 250, 250], 'Shiny', profile=[[0, -0.5], [0.42, -0.45], [0.5, 0], [0.42, 0.45], [0, 0.5]], seg=28)]
        for k in range(6):                                                      # red swirl wedges on top
            a = k * math.pi / 3
            out.append(P('Block', [0.26 * s, 0.02 * s, 0.07 * s], [c[0] + math.cos(a) * 0.15 * s, c[1] + 0.105 * s, c[2] + math.sin(a) * 0.15 * s], [220, 30, 40], 'Shiny', rot=[0, -math.degrees(a) - 25, 0]))
        return out

    def lollipop(c, color, s=1.0):
        out = [P('Cylinder', [0.14 * s, 0.9 * s, 0.9 * s], [c[0], c[1] + 0.07 * s, c[2]], color, 'Shiny', rot=[0, 0, 90])]
        for j in range(3):                                                      # the white spiral
            out.append(P('Torus', [(0.25 + j * 0.2) * s] * 3, [c[0], c[1] + 0.15 * s, c[2]], [250, 250, 250], 'Shiny', rot=[90, 0, j * 60], tube=0.07, arc=300, seg=24))
        out.append(seg([c[0] + 0.42 * s, c[1] + 0.06 * s, c[2]], [c[0] + 1.3 * s, c[1] + 0.05 * s, c[2] + 0.2 * s], 0.05 * s, [248, 248, 248]))
        return out

    def gumdrop(c, color, s=1.0):
        return [P('Lathe', [0.44 * s, 0.4 * s, 0.44 * s], [c[0], c[1] + 0.2 * s, c[2]], color, 'Shiny', profile=[[0, -0.5], [0.5, -0.5], [0.42, 0.2], [0.2, 0.46], [0, 0.5]], seg=20)]

    def candy_at(kind, c, k, rnd, s=1.0):
        col = CANDY[k % len(CANDY)]
        if kind == 0:
            return wrapped((c[0], c[1] + 0.22 * s, c[2]), col, [math.cos(rnd.random() * 6.28), 0, math.sin(rnd.random() * 6.28)], s)
        if kind == 1:
            return peppermint((c[0], c[1] + 0.11 * s, c[2]), s)
        if kind == 2:
            return lollipop(c, col, s)
        return gumdrop(c, col, s)

    M['candy'] = wrapped((0, 0.22, 0), 'main', [1, 0, 0])
    rnd = random.Random(8)
    cp = []
    for k in range(44):
        cp += candy_at([0, 0, 1, 0, 3, 0, 2, 1][k % 8], (rnd.uniform(-3, 3), 0, rnd.uniform(-3, 3)), k, rnd)
    M['candy_pile'] = cp

    # ------------------------------------------------------------------ buckets
    def bucket(fill=None):
        prof = [[0, -0.5], [0.33, -0.5], [0.36, -0.47], [0.47, 0.38], [0.5, 0.4], [0.51, 0.47], [0.48, 0.5], [0.45, 0.47], [0.44, 0.42], [0.32, -0.42], [0, -0.42]]
        d = [P('Lathe', [1.6, 1.4, 1.6], [0, 0.7, 0], 'main', 'Shiny', profile=prof, seg=40)]
        for y, r in ((0.35, 0.62), (0.9, 0.70)):                               # moulded ridges, on the wall
            d.append(P('Torus', [2 * r, 2 * r, 2 * r], [0, y, 0], 'main', 'Shiny', rot=[90, 0, 0], tube=0.028 / (2 * r), seg=40))
        for k in range(5):                                                     # a starfish moulded on the side
            a = math.radians(k * 72 + 90)
            d.append(P('Ball', [0.1, 0.34, 0.06], [math.cos(a) * 0.12, 0.62 + math.sin(a) * 0.12, -0.72], 'accent', 'Shiny', rot=[0, 0, k * 72]))
        for s_ in (-1, 1):
            d.append(P('Block', [0.12, 0.26, 0.2], [s_ * 0.78, 1.25, 0], 'accent', 'Shiny'))                    # handle lugs
        d.append(P('Torus', [1.6, 1.4, 1.6], [0, 1.27, 0], [238, 238, 242], 'Metal', tube=0.022, arc=180, seg=32))   # wire handle (up over the top)
        if fill == 'gold':
            d.append(P('Lathe', [1.4, 0.5, 1.4], [0, 1.3, 0], GOLD_DD, 'Gold', profile=[[0, 0.5], [0.3, 0.42], [0.5, -0.1], [0.5, -0.5], [0, -0.5]]))
            rnd = random.Random(4)
            for k in range(22):
                a, u = rnd.random() * 6.28, math.sqrt(rnd.random()) * 0.58
                d += coin_parts((math.cos(a) * u, 1.42 + (0.58 - u) * 0.36, math.sin(a) * u), _n([math.cos(a) * u, 1, math.sin(a) * u]), s=0.8, spin=rnd.random() * 6)
        if fill == 'candy':
            d.append(P('Lathe', [1.4, 0.5, 1.4], [0, 1.3, 0], [255, 150, 190], 'Shiny', profile=[[0, 0.5], [0.3, 0.42], [0.5, -0.1], [0.5, -0.5], [0, -0.5]]))
            rnd = random.Random(6)
            for k in range(14):
                a, u = rnd.random() * 6.28, math.sqrt(rnd.random()) * 0.52
                d += candy_at([0, 1, 0, 3, 0, 2][k % 6], (math.cos(a) * u, 1.4 + (0.52 - u) * 0.3, math.sin(a) * u), k, rnd, 0.5)
        return d

    M['bucket'] = bucket()
    M['bucket_gold'] = bucket('gold')
    M['bucket_candy'] = bucket('candy')

    # ------------------------------------------------------------------ Leo's car-sized net
    def net():
        BLK, MESH = [28, 28, 32], [246, 246, 246]
        d = [P('Lathe', [0.36, 1.3, 0.36], [0, 0.0, 0], BLK, 'Fabric', profile=[[0.5, -0.5], [0.5, 0.5], [0, 0.5], [0, -0.5]], seg=20),   # foam grip
             P('Lathe', [0.4, 0.16, 0.4], [0, -0.7, 0], BLK, 'Shiny', profile=[[0.5, -0.5], [0.5, 0.3], [0.2, 0.5], [0, 0.5], [0, -0.5]])]   # end cap
        for k in range(6):
            d.append(P('Torus', [0.37, 0.37, 0.37], [0, -0.5 + k * 0.2, 0], BLK, 'Fabric', rot=[90, 0, 0], tube=0.08))   # grip ridges
        for k, (y0, y1, r) in enumerate(((0.65, 3.0, 0.15), (3.0, 5.2, 0.13), (5.2, 7.0, 0.11))):   # telescopic gold pole + collars
            d.append(seg([0, y0, 0], [0, y1, 0], r, GOLD, 'Gold'))
            d.append(P('Lathe', [r * 2 + 0.1, 0.24, r * 2 + 0.1], [0, y0 + 0.12, 0], BLK, 'Shiny', profile=[[0.5, -0.5], [0.5, 0.5], [0, 0.5], [0, -0.5]]))
        HR, hy = 2.45, 7.0 + 2.45 + 0.25
        d += poly([[0, 7.0, 0], [-0.35, 7.25, 0]], 0.1, GOLD_D, 'Gold') + poly([[0, 7.0, 0], [0.35, 7.25, 0]], 0.1, GOLD_D, 'Gold')   # the yoke
        d.append(P('Torus', [2 * HR, 2 * HR, 2 * HR], [0, hy, 0], GOLD, 'Gold', tube=0.07 / (2 * HR), seg=56))          # the hoop (XY plane)
        d.append(P('Torus', [2 * HR + 0.04, 2 * HR + 0.04, 2 * HR + 0.04], [0, hy, 0.05], MESH, 'Fabric', tube=0.06 / (2 * HR), seg=56))   # cord lashing round it
        DEP = 3.9
        def bag(t, th):                                                          # the deep rounded bag behind the hoop (+Z)
            rr = HR * math.sqrt(max(0.0, 1 - t ** 1.35)) * 0.98 + 0.08 * (1 - t)
            return [math.cos(th) * rr, hy + math.sin(th) * rr - 0.35 * t, DEP * t]
        NL, NS = 18, 9
        for sgn in (-1, 1):                                                      # diamond mesh: cords spiralling both ways
            for j in range(NL):
                pts = [bag(k / NS * 0.96, j * 2 * math.pi / NL + sgn * k / NS * 1.6) for k in range(NS + 1)]
                d += poly(pts, 0.022, MESH, 'Fabric', joints=False)
        d.append(P('Lathe', [2 * HR, DEP, 2 * HR], [0, hy - 0.18, DEP / 2], MESH, 'Fabric', rot=[90, 0, 0], transp=0.86, double=True,
                   profile=[[0.49, -0.5]] + [[0.49 * math.sqrt(max(0.0, 1 - (k / 8) ** 1.35)) + 0.01, -0.5 + k / 8] for k in range(1, 9)], seg=36))   # faint mesh sheen
        rnd = random.Random(12)
        for k in range(9):                                                       # a few coins caught at the bottom of the bag
            a, u = rnd.random() * 6.28, rnd.random() * 0.5
            p = bag(0.88, a)
            d += coin_parts((p[0] * 0.4 + math.cos(a) * u * 0.3, hy - 1.0 + rnd.random() * 0.3, DEP * 0.84 + rnd.uniform(-0.2, 0.2)), _n([rnd.uniform(-0.5, 0.5), 1, -0.6]), s=0.9, spin=rnd.random() * 6)
        return d

    M['net'] = net()

    # ------------------------------------------------------------------ Grandpa's 1979 wheelbarrow, heaped with gold
    def wheelbarrow():
        RD, RD_D, FR, RUST = [188, 44, 36], [150, 32, 28], [44, 44, 48], [120, 62, 30]
        d = []
        # the steel tub: one pressed shell (wall + rolled rim + inner wall + floor), oval, a little deeper at the front
        y0, y1 = 1.45, 2.65
        tub = [[0, -0.5], [0.34, -0.5], [0.4, -0.44], [0.47, 0.3], [0.5, 0.44], [0.5, 0.5], [0.47, 0.5], [0.45, 0.34], [0.38, -0.4], [0.32, -0.44], [0, -0.44]]
        d.append(P('Lathe', [3.0, y1 - y0, 3.9], [0, (y0 + y1) / 2, -0.25], RD, 'Metal', profile=tub, seg=40))
        d.append(P('Torus', [3.0, 3.9, 3.0], [0, y1 - 0.02, -0.25], RD_D, 'Metal', rot=[90, 0, 0], tube=0.05 / 3.0, seg=48))   # rolled rim
        # the wheel: a fat tyre with tread, a rim, spokes, a hub, an axle in fork brackets
        wz, wr = -2.55, 0.78
        d.append(P('Torus', [2 * wr - 0.2, 2 * wr - 0.2, 2 * wr - 0.2], [0, wr, wz], [30, 30, 32], 'SmoothPlastic', rot=[0, 90, 0], tube=0.2 / (2 * wr - 0.2), seg=36))
        for k in range(18):
            a = k * math.pi / 9
            d.append(P('Block', [0.34, 0.05, 0.1], [0, wr + math.sin(a) * (wr - 0.02), wz + math.cos(a) * (wr - 0.02)], [22, 22, 24], rot=[-math.degrees(a), 0, 0]))
        d.append(P('Cylinder', [0.26, 0.86, 0.86], [0, wr, wz], [200, 200, 206], 'Metal'))
        for k in range(6):
            a = k * math.pi / 3
            d.append(seg([0, wr, wz], [0, wr + math.sin(a) * 0.42, wz + math.cos(a) * 0.42], 0.04, [170, 170, 176], 'Metal'))
        d.append(P('Cylinder', [0.6, 0.3, 0.3], [0, wr, wz], [90, 90, 96], 'Metal'))
        for s_ in (-1, 1):
            d.append(seg([s_ * 0.3, wr, wz], [s_ * 0.55, y0 - 0.2, -0.8], 0.06, FR, 'Metal'))   # fork
            # handles: from the fork, under the tub, out the back to the grips
            d += poly([[s_ * 0.55, y0 - 0.2, -0.8], [s_ * 0.85, y0 - 0.25, 1.0], [s_ * 1.0, 1.75, 3.6]], 0.09, [96, 64, 40], 'Wood')
            d.append(P('Lathe', [0.26, 0.8, 0.26], [s_ * 1.02, 1.8, 3.95], FR, 'Fabric', rot=[90, 0, 0], profile=[[0.5, -0.5], [0.5, 0.5], [0.3, 0.5], [0, 0.5], [0, -0.5]]))   # grips
            d += poly([[s_ * 0.85, y0 - 0.25, 1.0], [s_ * 0.9, 0.05, 1.3]], 0.07, FR, 'Metal')                              # legs
            d.append(P('Block', [0.3, 0.08, 0.6], [s_ * 0.9, 0.04, 1.3], FR, 'Metal'))
        pile = coin_pile(w=2.25, h=1.0, n1=44, n2=14, seed=11, strays=0, stacks=0)
        for p in pile:
            q = dict(p); q['pos'] = [p['pos'][0] * 0.95, p['pos'][1] + y1 - 0.42, p['pos'][2] * 1.25 - 0.25]
            d.append(q)
        return d

    M['wheelbarrow_gold'] = wheelbarrow()

    # ------------------------------------------------------------------ doorknob close-ups
    def knob(gold):
        DOOR = [150, 116, 86] if not gold else [32, 52, 104]
        d = [P('Block', [3.0, 3.6, 0.3], [0, 1.8, 0.15], DOOR, 'Wood')]
        for (x, y) in ((-0.75, 2.7), (-0.75, 0.9)):                                    # raised panels with mouldings
            d.append(P('Block', [1.15, 1.35, 0.06], [x, y, -0.03], [v * 0.9 for v in DOOR], 'Wood'))
            d.append(P('Block', [0.95, 1.15, 0.05], [x, y, -0.07], [v * 1.04 for v in DOOR], 'Wood'))
        kx, ky = 0.85, 1.75
        if gold:
            d += [P('Block', [0.56, 1.6, 0.08], [kx, ky - 0.15, -0.04], GOLD_D, 'Gold'),
                  P('Block', [0.46, 1.5, 0.04], [kx, ky - 0.15, -0.09], GOLD, 'Gold'),
                  P('Lathe', [0.82, 0.62, 0.82], [kx, ky, -0.42], GOLD, 'Gold', rot=[-90, 0, 0],
                    profile=[[0.0, -0.5], [0.18, -0.5], [0.12, -0.2], [0.14, -0.05], [0.42, 0.1], [0.5, 0.28], [0.42, 0.46], [0.0, 0.5]], seg=40),
                  P('Torus', [0.62, 0.62, 0.62], [kx, ky, -0.48], GOLD_D, 'Gold', tube=0.04, seg=32),
                  P('Lathe', [0.24, 0.12, 0.24], [kx, ky - 0.55, -0.12], [40, 30, 20], rot=[-90, 0, 0], profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]])]   # keyhole
            for y_ in (ky + 0.5, ky - 0.85):
                d.append(P('Ball', [0.12, 0.12, 0.08], [kx, y_, -0.12], GOLD_L, 'Gold'))
        else:
            CR = [236, 228, 204]
            d += [P('Lathe', [0.66, 0.1, 0.66], [kx, ky, -0.05], CR, 'SmoothPlastic', rot=[-90, 0, 0], profile=[[0, -0.5], [0.5, -0.5], [0.46, 0.5], [0, 0.5]]),   # thin rose
                  P('Lathe', [0.62, 0.62, 0.62], [kx, ky, -0.4], CR, 'SmoothPlastic', rot=[-90, 0, 0],
                    profile=[[0.0, -0.5], [0.12, -0.5], [0.1, -0.2], [0.36, -0.05], [0.5, 0.18], [0.44, 0.44], [0.0, 0.5]], seg=24),
                  P('Torus', [0.6, 0.6, 0.6], [kx, ky, -0.4], [208, 198, 172], tube=0.012, seg=24),   # moulding seam
                  P('Block', [0.28, 0.025, 0.02], [kx - 0.06, ky - 0.12, -0.68], [196, 186, 160], rot=[0, 0, 24]),   # scuffs
                  P('Block', [0.18, 0.025, 0.02], [kx + 0.08, ky + 0.1, -0.7], [196, 186, 160], rot=[0, 0, -12]),
                  P('Block', [0.06, 0.16, 0.02], [kx, ky, -0.725], [140, 130, 110])]                                                 # push-button lock
        return d

    M['knob_plastic'] = knob(False)
    M['knob_gold'] = knob(True)

    # ------------------------------------------------------------------ the statue plinth
    ST, ST_D = [222, 216, 204], [184, 178, 166]
    sb = [P('Block', [10.4, 0.5, 10.4], [0, 0.25, 0], ST_D, 'Marble'),                                   # bottom step
          P('Block', [9.2, 0.5, 9.2], [0, 0.75, 0], ST, 'Marble'),
          P('Block', [7.6, 2.0, 7.6], [0, 2.0, 0], ST, 'Marble'),                                      # the die
          P('Block', [8.2, 0.3, 8.2], [0, 1.15, 0], ST_D, 'Marble'),                                   # base moulding
          P('Block', [8.2, 0.3, 8.2], [0, 3.15, 0], ST_D, 'Marble'),                                   # cornice
          P('Block', [7.8, 0.3, 7.8], [0, 3.45, 0], ST, 'Marble')]
    sb += [P('Block', [5.0, 1.3, 0.08], [0, 2.05, -3.84], GOLD_D, 'Gold'),
           P('Block', [4.7, 1.0, 0.06], [0, 2.05, -3.9], GOLD, 'Gold', text={'text': 'OUR MAYOR', 'color': [92, 60, 10], 'bg': GOLD})]
    for x in (-2.3, 2.3):
        sb.append(P('Ball', [0.16, 0.16, 0.08], [x, 2.55, -3.9], GOLD_L, 'Gold'))
    M['statue_base'] = sb

    # ------------------------------------------------------------------ the TV with the forecast
    def tv(pct):
        """a flat TV standing on its feet on a wooden media cabinet (doors, knobs, legs), a plant and a framed photo beside it.
        origin = the floor under the cabinet's middle, the screen faces -Z"""
        img = f'/stories/09_gold_rain/assets/forecast_{pct}.jpg'
        WD, WD_D, WD_L = [124, 84, 52], [96, 62, 38], [150, 108, 70]
        d = [P('Block', [7.0, 0.24, 2.2], [0, 2.02, 0.2], WD_L, 'Wood'),                                 # cabinet top
             P('Block', [6.8, 1.6, 2.0], [0, 1.1, 0.2], WD, 'Wood'),                                     # carcass
             P('Block', [6.9, 0.2, 2.1], [0, 0.32, 0.2], WD_D, 'Wood')]                                  # plinth
        for x in (-2.55, -0.85, 0.85, 2.55):                                                              # four doors with knobs
            d += [P('Block', [1.6, 1.3, 0.06], [x, 1.15, -0.83], WD_L, 'Wood'), P('Block', [1.3, 1.0, 0.04], [x, 1.15, -0.87], WD, 'Wood'),
                  P('Ball', [0.14, 0.14, 0.12], [x + (0.55 if x < 0 else -0.55), 1.15, -0.92], [214, 178, 84], 'Gold')]
        for sx in (-1, 1):
            for sz in (-1, 1):
                d.append(P('Lathe', [0.3, 0.24, 0.3], [sx * 3.2, 0.12, 0.2 + sz * 0.8], WD_D, 'Wood', profile=[[0, -0.5], [0.3, -0.5], [0.5, 0.5], [0, 0.5]]))   # little legs
        # the TV: thin bezel on two feet resting on the cabinet top
        ty = 2.14 + 0.25 + 1.65
        d += [P('Block', [5.6, 3.3, 0.22], [0, ty, 0.3], [18, 18, 22], 'Shiny'),
              P('Block', [5.36, 3.06, 0.02], [0, ty, 0.185], [30, 110, 210], 'Neon', text={'text': '', 'image': img, 'bg': [30, 110, 210]}),
              P('Block', [0.7, 0.05, 0.02], [0, ty - 1.56, 0.185], [200, 200, 206], 'Metal')]
        for sx in (-1, 1):
            d += [P('Block', [0.14, 0.4, 0.14], [sx * 2.1, 2.34, 0.3], [40, 40, 44], 'Metal', rot=[0, 0, -sx * 14]),   # feet
                  P('Block', [0.9, 0.06, 0.5], [sx * 2.2, 2.17, 0.3], [40, 40, 44], 'Metal')]
        # a plant and a framed photo on the cabinet
        d += [P('Lathe', [0.7, 0.7, 0.7], [-3.0, 2.5, -0.1], [200, 110, 70], 'Concrete', profile=[[0, -0.5], [0.36, -0.5], [0.5, 0.5], [0, 0.5]]),
              P('Ball', [1.0, 1.1, 1.0], [-3.0, 3.25, -0.1], [70, 140, 70], 'Grass'),
              P('Block', [0.8, 1.0, 0.1], [3.0, 2.64, 0.1], [90, 60, 40], 'Wood', rot=[-10, -12, 0]),
              P('Block', [0.62, 0.8, 0.02], [3.0, 2.64, 0.04], [200, 210, 230], rot=[-10, -12, 0])]
        return d

    M['tv_70'] = tv(70)
    M['tv_100'] = tv(100)

    # ------------------------------------------------------------------ a family car (and the same car dented by the gold), front = -Z
    def car(dented=False, col=(60, 120, 200)):
        """a family sedan (front = -Z), 11 long, 5.2 wide: a shaped body (hood, beltline, trunk, wheel arches), a glass greenhouse
        with pillars and a roof panel, bumpers, grille, lights, mirrors, door seams, tyres with rims. dented: the roof caved in
        under a coin, dimpled hood and trunk, the windscreen crazed white, a side window smashed, coins lying in the craters,
        the car sitting low on burst suspension"""
        C, GL, TY, CH, DK = list(col), [44, 58, 74], [24, 24, 26], [205, 208, 214], [30, 30, 34]
        W = 5.2
        y0 = -0.18 if dented else 0.0
        Y = lambda q: [[z, y + y0] for z, y in q]
        arch = lambda cz: [[cz + 1.4 * math.cos(math.radians(a_)), 1.1 + 1.4 * math.sin(math.radians(a_))] for a_ in range(0, 181, 15)]
        lower = [[-5.55, 0.95], [-5.68, 1.6], [-5.6, 2.25], [-5.25, 2.6], [-2.6, 2.98], [-2.3, 3.06], [3.7, 3.06], [4.0, 3.02], [5.2, 2.92],
                 [5.52, 2.62], [5.62, 1.6], [5.52, 0.95], [4.9, 0.95]] + arch(3.5) + [[2.1, 0.95], [-2.1, 0.95]] + arch(-3.5) + [[-4.9, 0.95]]
        dents = []
        if dented:                                                            # craters in the hood and trunk lid (local studs)
            dents = [[1.0, 2.85 + y0, -3.9, 1.4, 0.6], [-1.4, 2.8 + y0, -4.5, 0.9, 0.3], [-0.9, 3.0 + y0, 4.6, 0.95, 0.3], [1.5, 2.95 + y0, -2.0, 0.7, 0.18]]
        d = [P('Extrude', [W, 1, 1], [0, 0, 0], C, 'Shiny', profile=Y(lower), bevel=0.22, dents=dents)]
        # the greenhouse: glass all round, a roof panel on top (crushed into a V on the dented car), pillars
        glass = [[-2.32, 3.02], [-0.88, 4.28], [2.14, 4.28], [3.72, 3.02]]
        roof = [[-1.02, 4.22], [2.3, 4.22], [2.2, 4.5], [-0.8, 4.52]]
        crush = [[0.3, 4.5 + y0, 0.7, 2.3, 0.85], [-1.4, 4.5 + y0, 1.9, 1.0, 0.2]] if dented else None   # the roof caved in round the big coin
        d.append(P('Extrude', [W - 0.42, 1, 1], [0, 0, 0], GL, 'Glass', profile=Y(glass), bevel=0.04, dents=crush))
        d.append(P('Extrude', [W - 0.3, 1, 1], [0, 0, 0], C, 'Shiny', profile=Y(roof), bevel=0.1, dents=crush))
        top_f, top_r = [-0.88, 4.36], [2.14, 4.36]
        for sx_ in (-1, 1):
            x = sx_ * (W / 2 - 0.2)
            d += [seg([x, 3.06 + y0, -2.34], [x, top_f[1] + y0, top_f[0]], 0.14, C, 'Shiny'),               # A pillar
                  seg([x, 3.06 + y0, 3.74], [x, top_r[1] + y0, top_r[0]], 0.16, C, 'Shiny'),                # C pillar
                  P('Block', [0.3, (top_f[1] - 3.06) * (0.72 if dented else 1.0), 0.34], [x * 1.01, 3.06 + y0 + (top_f[1] - 3.06) * (0.36 if dented else 0.5), 0.75], C, 'Shiny'),   # B pillar (buckled)
                  P('Block', [0.1, 0.08, 4.9], [sx_ * (W / 2 + 0.06), 3.0 + y0, 0.6], CH, 'Metal'),                 # chrome window trim
                  P('Block', [0.06, 1.7, 0.06], [sx_ * (W / 2 + 0.03), 2.05 + y0, 0.75], DK),                          # door seams
                  P('Block', [0.06, 1.7, 0.06], [sx_ * (W / 2 + 0.03), 2.05 + y0, -2.0], DK),
                  P('Block', [0.06, 1.6, 0.06], [sx_ * (W / 2 + 0.03), 2.1 + y0, 2.9], DK),
                  P('Block', [0.12, 0.14, 0.6], [sx_ * (W / 2 + 0.07), 2.6 + y0, -0.9], CH, 'Metal'),                # door handles
                  P('Block', [0.12, 0.14, 0.6], [sx_ * (W / 2 + 0.07), 2.6 + y0, 1.9], CH, 'Metal'),
                  P('Block', [0.5, 0.42, 0.7], [sx_ * (W / 2 + 0.3), 3.22 + y0, -2.05], C, 'Shiny', rot=[0, sx_ * 10, 0]),   # mirrors
                  P('Block', [0.06, 0.34, 0.56], [sx_ * (W / 2 + 0.56), 3.22 + y0, -2.0], [150, 170, 190], 'Glass', rot=[0, sx_ * 10, 0])]
            for z in (-3.5, 3.5):                                                                              # wheels: tyre, rim, hub
                tilt = (sx_ * (9 if z < 0 else 6)) if dented else 0
                d += [P('Cylinder', [0.95, 2.3, 2.3], [sx_ * (W / 2 - 0.3), 1.15, z], TY, rot=[0, 0, tilt]),
                      P('Cylinder', [0.99, 1.5, 1.5], [sx_ * (W / 2 - 0.3), 1.15, z], CH, 'Metal', rot=[0, 0, tilt]),
                      P('Cylinder', [1.02, 0.5, 0.5], [sx_ * (W / 2 - 0.3), 1.15, z], [120, 122, 128], 'Metal', rot=[0, 0, tilt])]
                d += [P('Block', [1.0, 0.12, 1.1], [sx_ * (W / 2 - 0.3), 1.15, z], [150, 152, 158], 'Metal', rot=[k * 60, 0, tilt]) for k in range(3)]   # spokes
        # front: bumper, grille, headlights, plate; back: bumper, tail lights, plate
        d += [P('Block', [W + 0.1, 0.55, 0.5], [0, 1.3 + y0, -5.62], CH, 'Metal'), P('Block', [W + 0.1, 0.55, 0.5], [0, 1.3 + y0, 5.62], CH, 'Metal'),
              P('Block', [2.4, 0.6, 0.1], [0, 2.05 + y0, -5.66], DK), P('Block', [1.3, 0.5, 0.06], [0, 1.3 + y0, -5.9], [240, 240, 236]),
              P('Block', [1.3, 0.5, 0.06], [0, 1.6 + y0, 5.66], [240, 240, 236])]
        d += [P('Block', [2.2, 0.06, 0.06], [0, 1.88 + y0 + k * 0.17, -5.7], CH, 'Metal') for k in range(3)]
        for sx_ in (-1, 1):
            d += [P('Block', [1.1, 0.45, 0.1], [sx_ * 1.85, 2.15 + y0, -5.62], [255, 250, 225], 'Neon'),
                  P('Block', [1.0, 0.42, 0.1], [sx_ * 1.9, 2.2 + y0, 5.6], [220, 30, 30], 'Neon')]
        if dented:
            # the windscreen crazed white round the impact, cracks running out; the driver's window smashed (glass chips on the sill)
            cz, cy = -1.75, 3.55 + y0
            d.append(P('Ball', [0.32, 0.06, 0.32], [0.6, cy + 0.05, cz - 0.05], [236, 240, 244], 'Glass', rot=[-42, 0, 0]))
            for k in range(9):
                a_ = k * 40 + 10
                L = 0.6 + (k % 3) * 0.35
                d.append(P('Block', [0.04, L, 0.03], [0.6 + math.cos(math.radians(a_)) * L / 2, cy + math.sin(math.radians(a_)) * L / 2 * 0.74 + 0.05, cz - 0.06 - math.sin(math.radians(a_)) * L / 2 * 0.66],
                           [238, 242, 246], rot=[-42, 0, a_ - 90]))
            d.append(P('Block', [0.08, 0.9, 2.2], [-(W / 2 - 0.16), 3.5 + y0, -0.6], [30, 34, 40]))           # the hole where the window was
            rnd = random.Random(4)
            for k in range(10):
                d.append(P('Block', [0.16, 0.04, 0.12], [-(W / 2 - 0.1) + rnd.uniform(-0.1, 0.1), 3.08 + y0, rnd.uniform(-1.6, 0.4)], [200, 220, 230], 'Glass', rot=[0, rnd.uniform(0, 90), 0]))
            # the coins that did it, sitting in their craters
            d += coin_parts((0.3, 3.8 + y0, 0.7), _n([0.06, 1, 0.1]), s=1.6, hero=True, spin=0.4)
            d += coin_parts((1.0, 2.52 + y0, -3.9), _n([-0.05, 1, 0.04]), s=1.3, spin=1.2)
            d += coin_parts((-0.9, 2.76 + y0, 4.6), _n([0.1, 1, -0.1]), s=1.2, spin=2.0)
            d += coin_parts((3.6, 0.27, -1.0), s=1.2, spin=0.7) + coin_parts((-3.7, 0.27, 2.4), s=1.2, spin=2.4)
        return d

    M['car'] = car()
    M['car_dented'] = car(True, (200, 50, 50))
    M['car_red'] = car(False, (200, 50, 50))

    # ------------------------------------------------------------------ a shiny gold bike (front = -Z)
    def bike():
        d = []
        for z in (-1.9, 1.9):
            d += [P('Torus', [2.2, 2.2, 2.2], [0, 1.1, z], [30, 30, 34], rot=[0, 90, 0], tube=0.1, seg=36),
                  P('Torus', [2.0, 2.0, 2.0], [0, 1.1, z], GOLD, 'Gold', rot=[0, 90, 0], tube=0.03, seg=36),
                  P('Cylinder', [0.3, 0.3, 0.3], [0, 1.1, z], GOLD_D, 'Gold')]
            for k in range(6):
                a = k * math.pi / 3
                d.append(seg([0, 1.1, z], [0, 1.1 + math.sin(a) * 1.0, z + math.cos(a) * 1.0], 0.025, [220, 220, 226], 'Metal'))
        F = [[0, 1.1, 1.9], [0, 2.7, 0.3], [0, 1.3, 0.0], [0, 1.1, 1.9]]
        d += poly(F, 0.1, GOLD, 'Gold') + poly([[0, 2.7, 0.3], [0, 2.8, -1.4], [0, 1.1, -1.9]], 0.1, GOLD, 'Gold') + poly([[0, 1.3, 0.0], [0, 2.8, -1.4]], 0.1, GOLD, 'Gold')
        d += [seg([0, 2.7, 0.3], [0, 3.1, 0.5], 0.06, [60, 60, 64], 'Metal'), P('Block', [0.6, 0.2, 1.0], [0, 3.15, 0.5], [30, 30, 34], 'Shiny'),     # seat
              seg([0, 2.8, -1.4], [0, 3.4, -1.6], 0.07, [60, 60, 64], 'Metal'), seg([-1.0, 3.4, -1.6], [1.0, 3.4, -1.6], 0.07, [60, 60, 64], 'Metal')]   # bars
        d += [P('Cylinder', [0.4, 0.24, 0.24], [s * 1.1, 3.4, -1.6], [30, 30, 34]) for s in (-1, 1)]
        d += [P('Cylinder', [0.2, 0.5, 0.5], [0, 1.3, 0.0], GOLD_D, 'Gold')]
        return d

    M['bike_gold'] = bike()

    # ------------------------------------------------------------------ a hole torn in a roof (on Mr. Henderson's roof slope): jagged dark hole, broken shingles,
    # snapped rafters sticking up. Origin = the hole's centre on the roof surface, the hole faces +Y (pitch it to the slope in the story)
    def roof_hole():
        rnd = random.Random(21)
        d = [P('Lathe', [5.6, 0.2, 5.6], [0, -0.05, 0], [16, 12, 10], profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], seg=11)]
        for k in range(14):                                                    # broken shingles round the rim
            a = k * 2 * math.pi / 14 + rnd.uniform(-0.1, 0.1)
            r = 2.7 + rnd.uniform(0.0, 0.5)
            d.append(P('Block', [1.2, 0.18, 0.8], [math.cos(a) * r, 0.1 + rnd.uniform(0, 0.25), math.sin(a) * r], [60, 50, 50], 'RoofShingles', rot=[rnd.uniform(-25, 25), -math.degrees(a), rnd.uniform(-30, 30)]))
        for k in range(4):                                                     # snapped rafters
            x = -1.8 + k * 1.2
            d.append(P('Block', [0.35, 0.35, 2.4], [x, 0.4 + rnd.uniform(0, 0.4), rnd.uniform(-1.6, 1.6)], [120, 86, 56], 'Wood', rot=[rnd.uniform(-35, 35), 0, rnd.uniform(-20, 20)]))
        return d

    M['roof_hole'] = roof_hole()

    # ------------------------------------------------------------------ the hole in Leo's ceiling: the night sky through it, broken boards and plaster hanging down
    # origin = the centre of the hole on the ceiling's underside; hangs downward (-Y)
    def ceiling_hole():
        rnd = random.Random(31)
        d = [P('Lathe', [6.0, 0.3, 6.0], [0, 0.18, 0], [10, 14, 34], 'Neon', profile=[[0, -0.5], [0.5, -0.5], [0.5, 0.5], [0, 0.5]], seg=9)]
        for k in range(5):
            d.append(P('Ball', [0.12, 0.12, 0.12], [rnd.uniform(-2, 2), 0.02, rnd.uniform(-2, 2)], [240, 240, 255], 'Neon'))
        for k in range(12):                                                    # jagged plaster edge + broken boards hanging into the room
            a = k * 2 * math.pi / 12 + rnd.uniform(-0.15, 0.15)
            r = 3.0 + rnd.uniform(-0.2, 0.3)
            d.append(P('Block', [1.4, 0.3, 0.9], [math.cos(a) * r, -0.12 - rnd.uniform(0, 0.3), math.sin(a) * r], [228, 224, 212], 'Concrete', rot=[rnd.uniform(-35, 35), -math.degrees(a), rnd.uniform(-35, 35)]))
        for k in range(3):
            d.append(P('Block', [0.3, 0.2, 2.6], [-1.5 + k * 1.5, -0.8, rnd.uniform(-1.2, 1.2)], [130, 96, 64], 'Wood', rot=[rnd.uniform(30, 60), rnd.uniform(-30, 30), 0]))
        return d

    M['ceiling_hole'] = ceiling_hole()

    # ------------------------------------------------------------------ what you see out of Ren's basement window: the lawn at eye level, the sidewalk,
    # the street and the houses across it. Origin = the window's middle at the ground line outside; the view runs to -Z
    def basement_view():
        d = [P('Block', [60, 1.0, 10], [0, -0.5, -5], [96, 140, 56], 'Grass'),
             P('Block', [60, 0.4, 5], [0, -0.2, -12.5], [196, 178, 150], 'Concrete'),
             P('Block', [60, 0.2, 16], [0, -0.3, -23], [70, 72, 78], 'Asphalt'),
             P('Block', [60, 0.4, 5], [0, -0.2, -33.5], [196, 178, 150], 'Concrete'),
             P('Block', [60, 0.6, 20], [0, -0.4, -46], [96, 140, 56], 'Grass')]
        for k, x in enumerate((-22, 0, 22)):
            col = [(214, 196, 160), (170, 190, 170), (206, 170, 150)][k]
            d += [P('Block', [16, 10, 10], [x, 5, -58], col, 'WoodPlanks'), P('Wedge', [16, 5, 5], [x, 12.5, -55.5], [110, 60, 50], rot=[0, 180, 0]),
                  P('Wedge', [16, 5, 5], [x, 12.5, -60.5], [110, 60, 50]),
                  P('Block', [3, 6, 0.3], [x - 3, 3, -52.9], [90, 60, 40], 'Wood'), P('Block', [4, 3, 0.3], [x + 4, 5, -52.9], [56, 72, 96], 'Glass'),
                  P('Ball', [0.4, 0.4, 0.3], [x - 2, 3, -52.7], GOLD, 'Gold')]
        for x in (-11, 11):
            d += [P('Cylinder', [6, 1, 1], [x, 3, -40], [100, 70, 44], 'Wood', rot=[0, 0, 90]), P('Ball', [7, 6, 7], [x, 8, -40], [70, 140, 60], 'Grass')]
        d += [P('Cylinder', [9, 0.4, 0.4], [6, 4.5, -32], [40, 40, 44], 'Metal', rot=[0, 0, 90]), P('Ball', [1.2, 1.4, 1.2], [6, 9.2, -32], [255, 230, 180], 'Neon')]   # a street lamp
        return d

    M['basement_view'] = basement_view()

    # ------------------------------------------------------------------ Grandma's old photo: a 1979 snapshot (rendered from Grandpa's model) in a worn frame
    M['photo_1979'] = [P('Block', [2.0, 1.5, 0.06], [0, 0, 0], [236, 226, 200]),                               # the print's white border
                       P('Block', [1.76, 1.2, 0.02], [0, 0.04, -0.04], [200, 170, 120], text={'text': '', 'image': '/stories/09_gold_rain/assets/photo_1979.jpg', 'bg': [200, 170, 120]}),
                       P('Block', [1.0, 0.16, 0.02], [0, -0.64, -0.04], [236, 226, 200], text={'text': '1979', 'color': [90, 70, 50], 'bg': [236, 226, 200]})]

    # ------------------------------------------------------------------ drawn curtains (two red panels with folds meeting in the middle, a pelmet), front = -Z
    def curtains_shut(w=8.6, h=8.4, col=(150, 50, 60)):
        d = []
        n = 16
        for k in range(n):
            x = -w / 2 + (k + 0.5) * w / n
            d.append(P('Cylinder', [h, w / n * 1.5, 0.45], [x, h / 2, -0.12 * (k % 2)], [int(c * (0.9 + 0.1 * (k % 2))) for c in col], 'Fabric', rot=[0, 0, 90]))   # folds
        d += [P('Block', [w + 0.8, 1.2, 0.6], [0, h + 0.4, -0.2], col, 'Fabric'), P('Block', [0.1, h, 0.5], [0, h / 2, -0.3], [int(c * 0.7) for c in col])]
        return d

    M['curtains_shut'] = curtains_shut()
    M['coin_hand'] = coin_parts((0, 0, 0), up=(0, 0, -1), s=1.1)     # a coin held up between the fingers (attach to rhand)

    # ------------------------------------------------------------------ two stacked wooden crates (Ren stands on them to reach the basement window), 3.0 tall
    def crates():
        d = []
        for k, (y, w, yaw) in enumerate(((0.75, 2.4, 0), (2.25, 2.0, 12))):
            d.append(P('Block', [w, 1.5, w], [0, y, 0], [170, 128, 84], 'Wood', rot=[0, yaw, 0]))
            for j in range(3):
                d.append(P('Block', [w + 0.04, 0.14, w + 0.04], [0, y - 0.5 + j * 0.5, 0], [130, 94, 58], 'Wood', rot=[0, yaw, 0]))
        return d

    M['crates'] = crates()
