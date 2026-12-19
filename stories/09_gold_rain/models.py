"""Story 09 "Rain Is Gold" prop models (added to shared/models.json by tools/gen_models.py).

Model space: y up, front = -Z, origin on the ground (hand props: origin = the grip).
  hook            the giant golden fishing hook (~22 studs tall, origin = the bottom of the bend). Its line goes 160 studs up.
  hook_noline     the same without the line (close-ups from above the line)
  coin            one cookie-sized gold coin lying flat (0.8 across); coin_up: standing on its edge, facing -Z
  coin_pile       a heap of coins (~3.2 across)  |  coin_spill: a flat scatter (~6 x 6) for driveways and streets
  coin_sack       a bulging burlap sack of gold tied with rope, coins showing at the neck (origin = bottom)
  coin_sack_held  the same, origin = the knot (hand grip), hanging down
  for_sale        a FOR SALE sign on a post (origin = ground, faces -Z)
  umbrella_up     an umbrella held upside down to catch coins (origin = grip at the bottom of the handle); colors main / accent
  bucket          a sand bucket (colors main), bucket_gold: full of coins, bucket_candy: full of candy (origin = bottom)
  net             Leo's giant gold-catching net, as big as a car (origin = grip, handle up +Y, hoop at the top)
  wheelbarrow_gold  Grandpa's 1979 wheelbarrow full of gold (origin = ground under the wheel axle line)
  knob_plastic    close-up insert: Ren's door with a cheap plastic doorknob; knob_gold: a neighbour's gold doorknob
  candy           one wrapped candy (colors main); candy_pile: a scatter of candy
  statue_base     the plinth under the Mayor's 20-foot gold statue (the statue itself is the Mayor's actor with statue: true)
  tv_70, tv_100   a TV on a stand showing the forecast (70% / 100% chance of gold)
"""
import math
import random

GOLD, GOLD_D, GOLD_L = [244, 190, 58], [196, 140, 30], [255, 226, 120]


def add_models(M, P):
    def arc_tube(d, cx, cy, R, a0, a1, r, color, mat='Metal', n=16, z=0.0):
        """a tube bent along a circle in the XY plane (angles in degrees, 0 = +X, counter-clockwise), from short cylinders"""
        for k in range(n):
            t0, t1 = math.radians(a0 + (a1 - a0) * k / n), math.radians(a0 + (a1 - a0) * (k + 1) / n)
            x0, y0, x1, y1 = cx + R * math.cos(t0), cy + R * math.sin(t0), cx + R * math.cos(t1), cy + R * math.sin(t1)
            L = math.hypot(x1 - x0, y1 - y0) * 1.12
            ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
            d.append(P('Cylinder', [L, r * 2, r * 2], [(x0 + x1) / 2, (y0 + y1) / 2, z], color, mat, rot=[0, 0, ang]))
            d.append(P('Ball', [r * 2, r * 2, r * 2], [x1, y1, z], color, mat))          # smooth joint

    # ---- the giant golden fishing hook: shank, round eye, J bend, a sharp point with a barb, and the line going up
    def hook(line=True):
        d = []
        r, R, cy = 0.95, 4.2, 5.15                                        # tube radius, bend radius, bend centre height
        d.append(P('Cylinder', [15.5, r * 2, r * 2], [R, cy + 7.75, 0], GOLD, 'Metal', rot=[0, 0, 90]))   # the shank (right side)
        arc_tube(d, 0, cy, R, 0, -180, r, GOLD)                            # the bend, down round the bottom to the left
        d.append(P('Cylinder', [2.2, r * 2, r * 2], [-R, cy + 1.1, 0], GOLD, 'Metal', rot=[0, 0, 90]))   # up the left side
        d.append(P('Cone', [3.4, r * 2, r * 2], [-R, cy + 3.9, 0], GOLD_L, 'Metal', rot=[0, 0, 90], sides=16, top=0.02))   # the point
        d.append(P('Cone', [1.9, r * 1.3, r * 1.0], [-R + 0.75, cy + 3.3, 0], GOLD_L, 'Metal', rot=[0, 0, -62], sides=12, top=0.02))  # the barb, pointing back down inside
        ey = cy + 15.5 + 1.5
        arc_tube(d, R, ey, 1.5, -90, 270, 0.6, GOLD_D, n=20)              # the eye at the top of the shank
        for k in range(4):                                                 # worn bands round the shank
            d.append(P('Cylinder', [0.18, r * 2 + 0.06, r * 2 + 0.06], [R, cy + 9 + k * 1.6, 0], GOLD_D, 'Metal', rot=[0, 0, 90]))
        for (x, y) in ((R - 0.75, cy + 11), (-R + 0.6, cy + 1.5), (0.6, cy - R + 0.6)):   # bright glints
            d.append(P('Ball', [0.24, 0.5, 0.12], [x, y, -r * 0.92], [255, 252, 230], 'Neon'))
        if line:   # the line, as thick as a tree: a braided pale cord tied through the eye with a knot, going up into the clouds
            top = ey + 1.5
            d.append(P('Ball', [1.9, 1.6, 1.9], [R, top + 0.2, 0], [214, 210, 196], 'Fabric'))                  # the knot
            d.append(P('Cylinder', [160, 1.9, 1.9], [R, top + 80, 0], [222, 220, 208], 'Fabric', rot=[0, 0, 90]))
            for k in range(0, 60):                                         # braid bands spiralling up (shows it is a rope)
                d.append(P('Cylinder', [0.22, 1.96, 1.96], [R, top + 1.2 + k * 1.3, 0], [176, 170, 150], 'Fabric', rot=[8 * math.sin(k), 0, 90 + 6 * math.cos(k)]))
        return d

    M['hook'] = hook()
    M['hook_noline'] = hook(False)

    # ---- coins (cookie-sized: 0.8 studs across) with a raised rim and a cloud emblem
    def coin(x=0.0, y=0.0, z=0.0, tilt=(0, 0), s=1.0):
        t = [90 + tilt[0], 0, tilt[1]]
        return [P('Cylinder', [0.12 * s, 0.8 * s, 0.8 * s], [x, y + 0.06 * s, z], GOLD, 'Metal', rot=[0, 0, 90] if tilt == (0, 0) else [tilt[0], 0, 90 + tilt[1]]),
                P('Cylinder', [0.14 * s, 0.58 * s, 0.58 * s], [x, y + 0.065 * s, z], GOLD_L, 'Metal', rot=[0, 0, 90] if tilt == (0, 0) else [tilt[0], 0, 90 + tilt[1]])]

    M['coin'] = coin() + [P('Ball', [0.34, 0.06, 0.2], [-0.06, 0.138, 0.02], GOLD_D, 'Metal'), P('Ball', [0.22, 0.06, 0.16], [0.1, 0.138, 0.04], GOLD_D, 'Metal')]   # the cloud emblem
    M['coin_up'] = [P('Cylinder', [0.12, 0.8, 0.8], [0, 0.4, 0], GOLD, 'Metal', rot=[0, 90, 0]),
                    P('Cylinder', [0.14, 0.58, 0.58], [0, 0.4, 0], GOLD_L, 'Metal', rot=[0, 90, 0]),
                    P('Ball', [0.34, 0.2, 0.06], [-0.06, 0.4, -0.078], GOLD_D, 'Metal'), P('Ball', [0.22, 0.16, 0.06], [0.1, 0.43, -0.078], GOLD_D, 'Metal')]

    def coin_pile(w=3.2, h=1.1, n=46, seed=3):
        rnd = random.Random(seed)
        d = [P('Ball', [w, h * 2, w * 0.9], [0, 0, 0], GOLD_D, 'Metal')]   # the heap (its lower half is under the ground)
        for k in range(n):
            a, u = rnd.random() * 6.283, math.sqrt(rnd.random())
            x, z = math.cos(a) * u * w * 0.48, math.sin(a) * u * w * 0.43
            y = h * math.sqrt(max(0.0, 1 - u * u * 0.96))
            d += coin(x, y - 0.05, z, (rnd.uniform(-28, 28), rnd.uniform(-28, 28)))
        return d

    M['coin_pile'] = coin_pile()

    def coin_spill(w=6.0, n=60, seed=5):
        rnd = random.Random(seed)
        d = []
        for k in range(n):
            d += coin(rnd.uniform(-w / 2, w / 2), 0.0, rnd.uniform(-w / 2, w / 2), (rnd.uniform(-6, 6), rnd.uniform(-6, 6)))
        return d

    M['coin_spill'] = coin_spill()

    # ---- the sack of gold (burlap, rope tie, coins at the neck)
    def sack(held=False):
        BUR, BUR_D, ROPE = [176, 136, 86], [146, 108, 64], [220, 196, 140]
        oy = -3.0 if held else 0.0                                         # held: origin at the knot, the sack hangs below
        d = [P('Ball', [2.5, 2.3, 2.3], [0, oy + 1.15, 0], BUR, 'Fabric'),                  # the heavy round body
             P('Cone', [1.5, 2.1, 2.1], [0, oy + 2.2, 0], BUR, 'Fabric', rot=[0, 0, 90], sides=28, top=0.3),   # tapering smoothly up to the neck
             P('Cone', [0.5, 1.2, 1.2], [0, oy + 3.25, 0], BUR_D, 'Fabric', rot=[0, 0, -90], sides=18, top=0.45),  # the ruffle flaring out above the tie
             P('Cylinder', [0.6, 0.66, 0.66], [0, oy + 2.95, 0], BUR_D, 'Fabric', rot=[0, 0, 90]),   # the gathered neck
             P('Cylinder', [0.22, 0.76, 0.76], [0, oy + 2.9, 0], ROPE, 'Fabric', rot=[0, 0, 90]),   # rope tie
             P('Ball', [0.3, 0.24, 0.24], [0.3, oy + 2.88, -0.3], ROPE, 'Fabric'),
             P('Cylinder', [0.8, 0.1, 0.1], [0.42, oy + 2.5, -0.4], ROPE, 'Fabric', rot=[0, 0, -70]),
             ]
        d.append(P('Block', [0.8, 0.7, 0.04], [0, oy + 1.1, -1.16], [120, 86, 44], 'Fabric', text={'text': '$', 'color': [250, 214, 80], 'bg': [120, 86, 44]}))
        for k in range(7):                                                 # coins bursting out of the neck
            a = k * 0.9
            d += [P('Cylinder', [0.1, 0.62, 0.62], [math.cos(a) * 0.3, oy + 3.45 + (k % 3) * 0.08, math.sin(a) * 0.3], GOLD, 'Metal', rot=[0, math.degrees(a), 70 + 8 * k])]
        return d

    M['coin_sack'] = sack()
    M['coin_sack_held'] = sack(True)

    # ---- a FOR SALE sign hanging from a post (faces -Z)
    W, RED = [92, 64, 40], [204, 34, 40]
    M['for_sale'] = [P('Block', [0.36, 5.2, 0.36], [-1.6, 2.6, 0], [246, 246, 244], 'Wood'),            # white post
                     P('Block', [3.0, 0.3, 0.3], [-0.2, 4.9, 0], [246, 246, 244], 'Wood'),              # arm
                     P('Block', [0.5, 0.3, 0.5], [-1.6, 5.3, 0], [246, 246, 244], 'Wood'),
                     P('Block', [0.06, 0.6, 0.06], [-1.1, 4.45, 0], [60, 60, 66], 'Metal'), P('Block', [0.06, 0.6, 0.06], [0.9, 4.45, 0], [60, 60, 66], 'Metal'),   # chains
                     P('Block', [2.6, 1.6, 0.12], [-0.1, 3.4, 0], RED, text={'text': 'FOR\nSALE', 'color': [255, 255, 255], 'bg': RED}),
                     P('Block', [2.6, 1.6, 0.12], [-0.1, 3.4, 0], RED, text={'text': 'FOR\nSALE', 'color': [255, 255, 255], 'bg': RED, 'face': 'Back'}),
                     P('Block', [2.74, 1.74, 0.1], [-0.1, 3.4, 0.03], [250, 250, 250])]                     # white border behind

    # ---- an umbrella held upside down (canopy opening upward like a bowl, coins inside), origin = the grip at the bottom
    def umbrella_up():
        d = [P('Cylinder', [0.6, 0.26, 0.26], [0, 0.0, 0], [60, 40, 30], 'Wood', rot=[0, 0, 90]),          # grip
             P('Cylinder', [3.4, 0.12, 0.12], [0, 1.9, 0], [70, 70, 76], 'Metal', rot=[0, 0, 90])]          # shaft
        n = 8
        for k in range(n):                                                 # 8 panels in two colours, a shallow bowl
            a = (k + 0.5) * 360 / n
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.append(P('Block', [1.5, 0.08, 1.24], [ca * 0.95, 3.85 + 0.42, sa * 0.95], 'main' if k % 2 else 'accent',
                       rot=[0, -a, 30]))
        for k in range(n):                                                 # ribs + tips
            a = k * 360 / n
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.append(P('Cylinder', [1.9, 0.07, 0.07], [ca * 0.95, 4.27, sa * 0.95], [60, 60, 66], 'Metal', rot=[0, -a, 30]))
            d.append(P('Ball', [0.14, 0.14, 0.14], [ca * 1.78, 4.78, sa * 1.78], [60, 60, 66], 'Metal'))
        rnd = random.Random(2)
        for k in range(14):                                                # coins collected in the bowl
            u, a = 0.2 + rnd.random() * 0.9, rnd.random() * 6.28
            d += coin(math.cos(a) * u, 3.9 + u * 0.55, math.sin(a) * u, (rnd.uniform(-25, 25), rnd.uniform(-25, 25)), 0.8)
        return d

    M['umbrella_up'] = umbrella_up()

    # ---- buckets (Bea's pink sand bucket; full of coins / candy)
    def bucket(fill=None):
        d = [P('Cone', [1.3, 1.5, 1.5], [0, 0.65, 0], 'main', rot=[0, 0, -90], sides=28, top=0.76),          # tapered (wide at the top)
             P('Cylinder', [0.1, 1.56, 1.56], [0, 1.28, 0], 'accent', rot=[0, 0, 90]),                         # rolled rim
             P('Cylinder', [0.04, 1.34, 1.34], [0, 1.25, 0], [120, 50, 80], rot=[0, 0, 90])]                   # the dark inside
        d += [P('Block', [0.16, 0.3, 0.26], [s * 0.76, 1.12, 0], 'accent') for s in (-1, 1)]     # ears on the rim
        for k in range(12):                                                # the wire handle, hooked into the ears
            a0, a1 = math.radians(180 * k / 12), math.radians(180 * (k + 1) / 12)
            x0, y0, x1, y1 = math.cos(a0) * 0.84, 1.16 + math.sin(a0) * 0.8, math.cos(a1) * 0.84, 1.16 + math.sin(a1) * 0.8
            d.append(P('Cylinder', [math.hypot(x1 - x0, y1 - y0) * 1.15, 0.07, 0.07], [(x0 + x1) / 2, (y0 + y1) / 2, 0], [236, 236, 240], 'Metal',
                       rot=[0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
        if fill == 'gold':
            rnd = random.Random(4)
            d.append(P('Ball', [1.3, 0.5, 1.3], [0, 1.28, 0], GOLD_D, 'Metal'))
            for k in range(16):
                u, a = math.sqrt(rnd.random()) * 0.55, rnd.random() * 6.28
                d += coin(math.cos(a) * u, 1.35 + (0.55 - u) * 0.3, math.sin(a) * u, (rnd.uniform(-30, 30), rnd.uniform(-30, 30)), 0.75)
        if fill == 'candy':
            rnd = random.Random(6)
            d.append(P('Ball', [1.3, 0.5, 1.3], [0, 1.28, 0], [255, 120, 170]))
            for k in range(12):
                u, a = math.sqrt(rnd.random()) * 0.5, rnd.random() * 6.28
                d += candy_parts(math.cos(a) * u, 1.42 + (0.5 - u) * 0.3, math.sin(a) * u, CANDY[k % len(CANDY)], rnd.uniform(0, 180), 0.8)
        return d

    # ---- wrapped candy (a round sweet with twisted wrapper ends)
    CANDY = [[255, 70, 90], [70, 200, 255], [255, 210, 40], [140, 220, 80], [200, 110, 255], [255, 140, 40]]

    def candy_parts(x, y, z, c, yaw=0.0, s=1.0):
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        d = [P('Ball', [0.5 * s, 0.4 * s, 0.4 * s], [x, y + 0.2 * s, z], c, rot=[0, -yaw, 0]),
             P('Ball', [0.18 * s, 0.1 * s, 0.38 * s], [x, y + 0.36 * s, z], [255, 255, 255], transp=0.3, rot=[0, -yaw, 0])]   # shine stripe
        for sgn in (-1, 1):
            d.append(P('Cone', [0.34 * s, 0.4 * s, 0.4 * s], [x + sgn * ca * 0.36 * s, y + 0.2 * s, z + sgn * sa * 0.36 * s], c,
                       rot=[0, -yaw + (180 if sgn < 0 else 0), 0], sides=6, top=0.05))
            d.append(P('Cone', [0.2 * s, 0.34 * s, 0.34 * s], [x + sgn * ca * 0.56 * s, y + 0.2 * s, z + sgn * sa * 0.56 * s], c,
                       rot=[0, -yaw + (0 if sgn < 0 else 180), 0], sides=6, top=0.1))        # the frilly flared end
        return d

    M['bucket'] = bucket()
    M['bucket_gold'] = bucket('gold')
    M['bucket_candy'] = bucket('candy')
    M['candy'] = candy_parts(0, 0, 0, 'main')
    rnd = random.Random(8)
    cp = []
    for k in range(40):
        cp += candy_parts(rnd.uniform(-3, 3), 0, rnd.uniform(-3, 3), CANDY[k % len(CANDY)], rnd.uniform(0, 180))
    M['candy_pile'] = cp

    # ---- Leo's net "as big as a car": a long gold handle, a big gold hoop, a deep white mesh bag (origin = grip, handle up +Y)
    def net():
        d = [P('Cylinder', [6.0, 0.24, 0.24], [0, 2.6, 0], GOLD, 'Metal', rot=[0, 0, 90]),
             P('Cylinder', [0.9, 0.34, 0.34], [0, 0.0, 0], [30, 30, 34], 'SmoothPlastic', rot=[0, 0, 90])]   # rubber grip
        hy, HR = 5.6 + 2.4, 2.4
        for k in range(24):                                               # the hoop, in the XY plane above the handle
            a0, a1 = math.radians(k * 15 - 90), math.radians((k + 1) * 15 - 90)
            x0, y0, x1, y1 = HR * math.cos(a0), hy + HR * math.sin(a0), HR * math.cos(a1), hy + HR * math.sin(a1)
            d.append(P('Cylinder', [math.hypot(x1 - x0, y1 - y0) * 1.15, 0.24, 0.24], [(x0 + x1) / 2, (y0 + y1) / 2, 0], GOLD, 'Metal',
                       rot=[0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
        # the bag: a deep cone of mesh hanging back (+Z) from the hoop, drawn as see-through cloth + a grid of cords
        d.append(P('Cone', [3.6, HR * 2, HR * 2], [0, hy, 1.8], [250, 250, 250], 'Fabric', rot=[0, -90, 0], sides=24, top=0.12, transp=0.55))
        for k in range(12):                                               # cords running back to the bottom of the bag
            a = math.radians(k * 30)
            x0, y0 = HR * math.cos(a), hy + HR * math.sin(a)
            x1, y1 = HR * 0.12 * math.cos(a), hy + HR * 0.12 * math.sin(a)
            L = math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2 + 3.6 ** 2)
            yaw = math.degrees(math.atan2(-(3.6), x1 - x0)); pitch = math.degrees(math.asin((y1 - y0) / L))
            d.append(P('Cylinder', [L, 0.06, 0.06], [(x0 + x1) / 2, (y0 + y1) / 2, 1.8], [236, 236, 236], 'Fabric', rot=[0, yaw, pitch]))
        for j in range(1, 4):                                             # rings of cord across the bag
            rr, zz = HR * (1 - j * 0.22), j * 0.9
            for k in range(16):
                a0, a1 = math.radians(k * 22.5), math.radians((k + 1) * 22.5)
                x0, y0, x1, y1 = rr * math.cos(a0), hy + rr * math.sin(a0), rr * math.cos(a1), hy + rr * math.sin(a1)
                d.append(P('Cylinder', [math.hypot(x1 - x0, y1 - y0) * 1.1, 0.06, 0.06], [(x0 + x1) / 2, (y0 + y1) / 2, zz], [236, 236, 236], 'Fabric',
                           rot=[0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
        return d

    M['net'] = net()

    # ---- Grandpa's 1979 wheelbarrow, heaped with gold
    def wheelbarrow():
        RD, WD = [190, 50, 40], [70, 50, 34]
        d = [P('Block', [2.6, 0.12, 3.4], [0, 1.6, 0.2], RD, 'Metal'),                                # tray bottom
             P('Block', [2.6, 1.1, 0.12], [0, 2.1, -1.55], RD, 'Metal', rot=[-24, 0, 0]),             # front (sloped)
             P('Block', [2.6, 1.0, 0.12], [0, 2.1, 1.9], RD, 'Metal'),                                # back
             P('Block', [0.12, 1.0, 3.5], [-1.3, 2.1, 0.2], RD, 'Metal', rot=[0, 0, -12]),
             P('Block', [0.12, 1.0, 3.5], [1.3, 2.1, 0.2], RD, 'Metal', rot=[0, 0, 12]),
             P('Cylinder', [0.4, 1.4, 1.4], [0, 0.7, -2.4], [30, 30, 32], 'SmoothPlastic'),             # wheel
             P('Cylinder', [0.44, 0.5, 0.5], [0, 0.7, -2.4], [160, 160, 166], 'Metal')]               # hub
        for s in (-1, 1):
            d += [P('Block', [0.2, 0.2, 5.6], [s * 0.9, 1.4, 0.6], WD, 'Wood', rot=[-8, 0, 0]),        # handles
                  P('Cylinder', [0.6, 0.26, 0.26], [s * 0.9, 1.75, 3.5], [30, 30, 34], rot=[0, 90, 0]),   # grips
                  P('Block', [0.16, 1.4, 0.16], [s * 0.9, 0.75, 1.6], WD, 'Wood')]                    # legs
        pile = coin_pile(w=2.6, h=1.2, n=38, seed=11)
        for p in pile:
            q = dict(p); q['pos'] = [p['pos'][0], p['pos'][1] + 2.1, p['pos'][2] * 1.2 + 0.2]
            d.append(q)
        return d

    M['wheelbarrow_gold'] = wheelbarrow()

    # ---- door close-ups: Ren's cheap plastic doorknob vs a neighbour's gold one (a door section 3 wide, knob at the middle)
    def knob(gold):
        DOOR = [150, 120, 92] if not gold else [40, 60, 110]
        d = [P('Block', [3.0, 3.4, 0.3], [0, 1.7, 0.15], DOOR, 'Wood')]
        for (x, y) in ((-0.8, 2.6), (0.8, 2.6), (-0.8, 0.8), (0.8, 0.8)):
            d.append(P('Block', [1.1, 1.3, 0.06], [x - 0.3, y, -0.03], [d_ * 0.85 for d_ in DOOR], 'Wood'))   # panels
        if gold:
            d += [P('Block', [0.5, 1.4, 0.08], [0.9, 1.7, -0.04], GOLD_D, 'Metal'),                          # ornate backplate
                  P('Cylinder', [0.3, 0.3, 0.3], [0.9, 1.7, -0.22], GOLD, 'Metal', rot=[0, 90, 0]),
                  P('Ball', [0.72, 0.72, 0.6], [0.9, 1.7, -0.56], GOLD, 'Metal'),
                  P('Ball', [0.16, 0.3, 0.06], [0.76, 1.84, -0.84], [255, 250, 220], 'Neon'),                   # glint
                  P('Ball', [0.2, 0.2, 0.12], [0.9, 2.25, -0.1], GOLD_L, 'Metal'), P('Ball', [0.2, 0.2, 0.12], [0.9, 1.15, -0.1], GOLD_L, 'Metal')]
        else:
            d += [P('Cylinder', [0.08, 0.6, 0.6], [0.9, 1.7, -0.04], [238, 232, 216], rot=[0, 90, 0]),          # thin plastic rose
                  P('Cylinder', [0.28, 0.22, 0.22], [0.9, 1.7, -0.2], [238, 232, 216], rot=[0, 90, 0]),
                  P('Ball', [0.64, 0.64, 0.5], [0.9, 1.7, -0.5], [242, 236, 220]),                             # the knob: dull cream plastic
                  P('Cylinder', [0.02, 0.66, 0.52], [0.9, 1.7, -0.5], [205, 198, 180], rot=[0, 90, 0]),           # moulding seam
                  P('Block', [0.3, 0.04, 0.02], [0.9, 1.52, -0.76], [196, 188, 170]),                             # a scratch
                  P('Block', [0.22, 0.22, 0.02], [0.92, 1.36, -0.06], [60, 50, 40])]                               # keyhole
        return d

    M['knob_plastic'] = knob(False)
    M['knob_gold'] = knob(True)

    # ---- the plinth under the Mayor's gold statue (statue = his actor, statue: true, scale ~3.4, standing on top at h 3.0)
    ST, ST_D = [214, 208, 196], [176, 170, 160]
    M['statue_base'] = [P('Block', [9.0, 0.8, 9.0], [0, 0.4, 0], ST_D, 'Marble'),
                        P('Block', [7.6, 1.6, 7.6], [0, 1.6, 0], ST, 'Marble'),
                        P('Block', [8.2, 0.6, 8.2], [0, 2.7, 0], ST_D, 'Marble'),
                        P('Block', [4.6, 1.0, 0.1], [0, 1.6, -3.85], GOLD, 'Metal', text={'text': 'OUR MAYOR', 'color': [70, 46, 10], 'bg': GOLD}),
                        P('Block', [4.9, 1.3, 0.06], [0, 1.6, -3.82], GOLD_D, 'Metal')]

    # ---- the TV with the weather forecast (a set in the living room / the kitchen)
    def tv(pct):
        d = [P('Block', [5.2, 3.2, 0.3], [0, 3.6, 0], [24, 24, 28]),                                     # the TV
             P('Block', [4.8, 2.8, 0.04], [0, 3.6, -0.17], [40, 150, 230], 'Neon',
               text={'text': f'TOMORROW\n{pct}% GOLD', 'color': [255, 230, 80], 'bg': [30, 110, 210]}),
             P('Block', [0.4, 1.4, 0.3], [0, 1.4, 0.2], [40, 40, 44], 'Metal'),
             P('Block', [2.0, 0.12, 1.0], [0, 0.7, 0.2], [40, 40, 44], 'Metal'),
             P('Block', [4.0, 0.7, 1.4], [0, 0.35, 0.2], [96, 70, 50], 'Wood')]                         # TV cabinet
        for k in range(3):                                                 # coin icons raining on the forecast
            d += [P('Cylinder', [0.02, 0.4, 0.4], [-1.6 + k * 1.6, 2.65, -0.2], GOLD, 'Neon', rot=[0, 90, 0])]
        return d

    M['tv_70'] = tv(70)
    M['tv_100'] = tv(100)
