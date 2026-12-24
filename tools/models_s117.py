"""Series 117 prop models (added to shared/models.json by tools/gen_models.py).

Model space: y up, front = -Z, origin on the ground (hand props: origin = the grip). Limb tags + pivots animate.
  crawler        the arena monster (Part 1). ~9 studs at the shoulder, ~20 long. Limbs: armL armR (front arms, shoulder pivots),
                 legL legR (back legs), jaw (opens), tail. Claw raise = limb armR [110, 0, 0]. Crawl = move with stomp.
  arena_wall     the breakable south wall section (fills the map gap, origin at its base centre, faces -Z = into the arena when yaw 180)
  arena_wall_c1  the same with glowing cracks (it's about to burst)
  rubble         broken wall chunks scattered over ~12 x 10 studs
  broom          Ren's broom (origin = grip, the handle runs down -Y and the brush is at the bottom)
  book_paths     the Book of Paths, open: the left page shows the six known marks, the right page is blank but for '?'
  sort_crystal   the sorting crystal (colors main = glow colour) floating over the pedestal
  bow, arrow     The Hunt's bow (grip origin) and an arrow (tip at -Z)
  barrier        Preservation's shield: a glowing gold hex barrier ~6 wide; barrier_cracked: the same, cracked through
  boulder        a training boulder; boulder_split: the two halves after a Destruction punch
  lens           a teacher's scanning crystal on a handle (origin = grip)
  glow_book      an open floating book that glows (Erudition)
  flower_wilt, flower_bloom   a pot plant before / after an Abundance heal
"""
import math


def add_models(M, P):
    OBS, OBS_L, OBS_D = [56, 50, 70], [92, 86, 112], [36, 32, 46]
    BONE, GLOW, GLOW2 = [236, 230, 214], [168, 118, 255], [244, 236, 255]   # violet glow: a quiet hint of the forgotten Path

    def _euler(X, Y, Z):                                                       # local axes (world) -> three.js 'XYZ' degrees
        R_ = [[X[0], Y[0], Z[0]], [X[1], Y[1], Z[1]], [X[2], Y[2], Z[2]]]
        ry = math.asin(max(-1, min(1, R_[0][2])))
        if abs(R_[0][2]) < 0.9999:
            rx_, rz_ = math.atan2(-R_[1][2], R_[2][2]), math.atan2(-R_[0][1], R_[0][0])
        else:
            rx_, rz_ = math.atan2(R_[2][1], R_[1][1]), 0
        return [round(math.degrees(rx_), 2), round(math.degrees(ry), 2), round(math.degrees(rz_), 2)]

    def _n(v):
        l = math.sqrt(sum(q * q for q in v)); return [q / l for q in v]

    def _x(a, b):
        return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

    def seg(A, B, w, d, col, mat='Slate', shape='Block', **kw):
        """a limb piece from point A to point B (its length along local Y), w wide, d deep"""
        Y = _n([B[q] - A[q] for q in range(3)])
        X = _n(_x(Y, [0, 0, 1])) if abs(Y[2]) < 0.95 else _n(_x(Y, [1, 0, 0]))
        Z = _x(X, Y)
        return P(shape, [w, math.dist(A, B) + min(w, d) * 0.4, d], [(A[q] + B[q]) / 2 for q in range(3)], col, mat, rot=_euler(X, Y, Z), **kw)

    def crawler(jaw=0):
        """the arena monster (improved): a hunched brute that crawls on long front arms. Dark armoured hide with lighter bevelled
        plates, a bone-white skull mask with a heavy brow and six eyes burning violet in their sockets, three-part curved horns,
        bone ribs along the flanks, violet crystal clusters down the spine, hooked claws, a long spiked tail, glowing cracks.
        Limbs: armL/armR (shoulders), legL/legR (hips), jaw, tail. Claw raise = armR [110,0,0]. Front = -Z."""
        HIDE, PLATE, DEEP = [58, 50, 72], [96, 88, 116], [34, 30, 44]
        BONE, BONE_D, GLOW, EYE = [232, 226, 210], [188, 180, 160], [176, 120, 255], [246, 236, 255]
        d = []
        # ---- body: thorax under a big shoulder hump, abdomen, hips, a dark belly
        d += [P('Block', [8.4, 6.0, 7.0], [0, 7.8, -2.0], HIDE, 'Slate'),
              P('Ball', [10.0, 5.6, 7.6], [0, 10.6, -1.2], HIDE, 'Slate'),
              P('Block', [6.8, 4.8, 8.6], [0, 6.8, 5.2], HIDE, 'Slate', rot=[-10, 0, 0]),
              P('Block', [6.2, 4.2, 4.2], [0, 6.4, 9.2], HIDE, 'Slate'),
              P('Block', [5.6, 1.8, 13.0], [0, 4.4, 2.6], DEEP, 'Slate')]
        for k, y in enumerate((9.6, 7.9, 6.2)):                                # layered chest plates, each with a bevelled lighter edge
            d.append(P('Block', [6.6 - k * 0.6, 1.7, 0.7], [0, y, -5.62 - k * 0.06], PLATE, 'Slate', rot=[10, 0, 0]))
            d.append(P('Block', [6.7 - k * 0.6, 0.18, 0.76], [0, y + 0.8, -5.66 - k * 0.06], BONE_D, 'Slate', rot=[10, 0, 0]))
        for s in (-1, 1):                                                      # bone ribs curving round the flanks
            for k in range(5):
                d.append(P('Block', [0.5, 3.4 - k * 0.2, 0.7], [s * 3.78, 6.8, -2.6 + k * 1.75], BONE_D, 'Slate', rot=[0, 0, s * 14]))
        for k in range(7):                                                     # armour plates down the back + violet crystal clusters
            z = -3.0 + k * 2.1
            y = 12.6 - k * 0.75 if k < 2 else 11.4 - (k - 2) * 0.55
            w = 7.4 - k * 0.55
            d.append(P('Block', [w, 0.9, 2.9], [0, y, z], PLATE, 'Slate', rot=[-12, 0, 0]))
            d.append(P('Block', [w + 0.1, 0.2, 0.3], [0, y + 0.2, z - 1.4], BONE_D, 'Slate', rot=[-12, 0, 0]))
            h = 3.4 - k * 0.35
            d.append(P('Wedge', [0.9, h, 1.7], [0, y + h / 2 + 0.4, z + 0.2], GLOW, 'Neon'))
            for s in (-1, 1):
                d.append(P('Wedge', [0.6, h * 0.65, 1.2], [s * 0.9, y + h * 0.3 + 0.3, z + 0.4], GLOW, 'Neon', rot=[0, 0, s * 24]))
                d.append(P('Wedge', [0.5, h * 0.5, 1.0], [s * (w / 2 - 0.4), y + h * 0.2 + 0.1, z + 0.4], PLATE, 'Slate', rot=[0, 0, s * 30]))
        for path in (((-3.0, 9.6), (-1.2, 7.6), (-2.0, 5.6)), ((2.6, 9.4), (1.4, 7.4), (2.4, 5.4))):   # cracks across the chest
            for (x0, y0), (x1, y1) in zip(path, path[1:]):
                d.append(P('Block', [math.hypot(x1 - x0, y1 - y0) + 0.1, 0.2, 0.1], [(x0 + x1) / 2, (y0 + y1) / 2, -5.98], GLOW, 'Neon',
                           rot=[10, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
        for s in (-1, 1):                                                      # cracks along the flanks
            for (z0, y0), (z1, y1) in (((0.5, 8.8), (2.6, 7.2)), ((2.6, 7.2), (5.0, 8.0)), ((5.0, 8.0), (7.6, 6.6))):
                d.append(P('Block', [0.1, 0.2, math.hypot(z1 - z0, y1 - y0) + 0.1], [s * 4.24, (y0 + y1) / 2, (z0 + z1) / 2], GLOW, 'Neon',
                           rot=[-math.degrees(math.atan2(y1 - y0, z1 - z0)), 0, 0]))
        # ---- head: a neck, the skull under a bone-white mask, a heavy brow, six eyes in sockets, curved horns
        d += [P('Block', [3.8, 3.2, 3.8], [0, 7.6, -6.4], HIDE, 'Slate', rot=[18, 0, 0]),
              P('Block', [4.8, 3.4, 5.4], [0, 7.0, -9.4], HIDE, 'Slate'),
              P('Block', [4.3, 0.7, 5.8], [0, 8.85, -9.8], BONE, 'Slate', rot=[8, 0, 0]),             # skull mask over the top
              P('Block', [5.2, 0.9, 1.2], [0, 9.05, -12.0], BONE, 'Slate', rot=[-8, 0, 0]),           # heavy brow over the eyes
              P('Block', [3.8, 1.6, 3.0], [0, 6.75, -13.2], HIDE, 'Slate'),                           # snout (below the eyes)
              P('Block', [3.6, 1.4, 0.4], [0, 6.8, -14.72], BONE, 'Slate'),                           # bone plate on the snout
              P('Ball', [0.5, 0.3, 0.3], [-0.7, 6.95, -14.95], DEEP), P('Ball', [0.5, 0.3, 0.3], [0.7, 6.95, -14.95], DEEP)]   # nostrils
        for s in (-1, 1):
            for k, (x, y, r) in enumerate(((0.95, 8.3, 0.62), (1.85, 8.15, 0.52), (1.45, 7.7, 0.42))):   # above the snout, under the brow
                d.append(P('Ball', [r * 1.5, r * 1.3, 0.3], [s * x, y, -12.18], DEEP))                 # socket
                d.append(P('Ball', [r, r * 0.85, 0.3], [s * x, y, -12.3], EYE, 'Neon'))                # burning eye
                d.append(P('Ball', [r * 1.6, r * 1.4, 0.2], [s * x, y, -12.34], GLOW, 'Neon', transp=0.55))
            hp = [s * 2.0, 8.6, -8.2]                                          # three-part horns curving back and up
            prev = hp
            for k, (dx, dy, dz) in enumerate(((0.9, 1.2, 1.4), (0.6, 1.4, 1.6), (0.2, 1.5, 1.2))):
                nxt = [prev[0] + s * dx, prev[1] + dy, prev[2] + dz]
                d.append(seg(prev, nxt, 1.0 - k * 0.25, 1.0 - k * 0.25, BONE if k else BONE_D))
                prev = nxt
        # ---- the mouth: upper teeth hang from the snout/skull bottom (y 5.95), the jaw closes under them, lower teeth outside the upper row
        jp = [0, 5.6, -7.8]
        d.append(P('Block', [4.1, 1.1, 6.2], [0, 5.0, -10.7], DEEP, 'Slate', tag='jaw', pivot=jp))
        d.append(P('Block', [4.2, 0.3, 6.3], [0, 4.4, -10.7], BONE_D, 'Slate', tag='jaw', pivot=jp))          # jaw bone edge
        d.append(P('Block', [2.95, 0.06, 4.8], [0, 5.58, -10.9], [130, 40, 70], tag='jaw', pivot=jp))          # tongue
        for k in range(7):
            z = -13.9 + k * 0.82
            for s in (-1, 1):
                d.append(P('Wedge', [0.34, 0.62, 0.44], [s * 1.62, 5.6, z], BONE, tag='jaw', pivot=jp))          # lower teeth (up)
                d.append(P('Wedge', [0.36, 0.62, 0.44], [s * 1.32, 5.63, z + 0.2], BONE, rot=[180, 0, 0]))     # upper teeth (down)
        for k in range(5):
            d.append(P('Wedge', [0.36, 0.7, 0.4], [-1.0 + k * 0.5, 5.6, -14.35], BONE, tag='jaw', pivot=jp))   # front lower fangs
        # ---- front arms (long, powerful): shoulder pad, upper arm, forearm, a hand with three hooked claws
        for s, tag in ((-1, 'armL'), (1, 'armR')):
            sp = [s * 4.8, 9.2, -2.6]
            el, wr = [s * 6.7, 4.8, -3.8], [s * 6.3, 1.1, -5.6]
            d += [P('Ball', [3.8, 3.6, 3.8], sp, PLATE, 'Slate', tag=tag, pivot=sp),
                  P('Block', [3.9, 0.3, 3.9], [sp[0], sp[1] + 1.4, sp[2]], BONE_D, 'Slate', tag=tag, pivot=sp),
                  seg(sp, el, 2.6, 2.6, HIDE, tag=tag, pivot=sp),
                  P('Ball', [2.4, 2.4, 2.4], el, HIDE, 'Slate', tag=tag, pivot=sp),
                  seg(el, wr, 2.2, 2.2, HIDE, tag=tag, pivot=sp),
                  P('Block', [2.8, 1.1, 2.8], [wr[0], 0.65, wr[2] - 0.3], DEEP, 'Slate', tag=tag, pivot=sp)]
            d.append(seg([el[0] + s * 1.0, el[1] - 0.2, el[2]], [wr[0] + s * 0.95, wr[1] + 0.6, wr[2]], 0.14, 0.14, GLOW, 'Neon', tag=tag, pivot=sp))   # a glowing vein
            for k in (-1, 0, 1):                                               # hooked claws: forward, then curling down
                x0 = wr[0] + k * 0.85
                p0, p1, p2, p3 = [x0, 0.9, wr[2] - 1.4], [x0, 1.1, wr[2] - 2.6], [x0, 0.8, wr[2] - 3.6], [x0, 0.2, wr[2] - 4.1]
                for (A, B), w in zip(((p0, p1), (p1, p2), (p2, p3)), (0.5, 0.38, 0.24)):
                    d.append(seg(A, B, w, w, BONE, 'Slate', tag=tag, pivot=sp))
        # ---- back legs: thigh, a reversed shin, a clawed foot
        for s, tag in ((-1, 'legL'), (1, 'legR')):
            hp_ = [s * 3.4, 6.6, 8.8]
            kn, an = [s * 4.4, 3.8, 6.6], [s * 4.3, 1.2, 9.6]
            d += [P('Ball', [3.2, 3.2, 3.6], hp_, HIDE, 'Slate', tag=tag, pivot=hp_),
                  seg(hp_, kn, 2.4, 2.8, HIDE, tag=tag, pivot=hp_), P('Ball', [2.1, 2.1, 2.1], kn, HIDE, 'Slate', tag=tag, pivot=hp_),
                  seg(kn, an, 1.7, 1.7, HIDE, tag=tag, pivot=hp_),
                  P('Block', [2.2, 0.9, 3.0], [an[0], 0.55, an[2] - 0.8], DEEP, 'Slate', tag=tag, pivot=hp_)]
            for k in (-1, 0, 1):
                x0 = an[0] + k * 0.7
                d.append(seg([x0, 0.7, an[2] - 2.1], [x0, 0.6, an[2] - 3.3], 0.36, 0.36, BONE, tag=tag, pivot=hp_))
                d.append(seg([x0, 0.6, an[2] - 3.3], [x0, 0.15, an[2] - 3.8], 0.24, 0.24, BONE, tag=tag, pivot=hp_))
        # ---- the tail: long, dipping low then rising, spiked, a crystal at its tip
        tp = [0, 6.4, 11.0]
        pts = [[0, 6.2, 11.0]]
        for k in range(10):
            pts.append([0, 6.2 - 0.55 * k + 0.05 * k * k, 11.0 + (k + 1) * 1.7])
        for k, (A, B) in enumerate(zip(pts, pts[1:])):
            w = 2.8 - k * 0.24
            d.append(seg(A, B, w, w * 0.85, HIDE if k % 2 else PLATE, tag='tail', pivot=tp))
            if k % 2 == 0:
                d.append(P('Wedge', [0.4, 0.9 - k * 0.05, 0.8], [0, (A[1] + B[1]) / 2 + w * 0.42 + 0.3, (A[2] + B[2]) / 2], GLOW, 'Neon', tag='tail', pivot=tp))
        tip = pts[-1]
        d.append(P('Block', [1.1, 1.1, 1.1], [tip[0], tip[1] + 0.4, tip[2] + 0.6], GLOW, 'Neon', rot=[35.26, 45, 0], tag='tail', pivot=tp))
        return d

    M['crawler'] = crawler()

    # ---- the breakable wall section (fills the 2-segment gap at the south of the arena: 9.8 wide, 7 high, 1.6 deep)
    STONE = [176, 168, 156]

    def wall(cracked=False):
        """the breach wall: 4 curved segments of the arena ring (r 31, angles 166.5..193.5). ORIGIN = THE ARENA CENTRE (place the
        prop at the arena centre, yaw 0). Stone courses like the map wall; cracked: glowing violet cracks spreading over it."""
        d = []
        R0 = 31.0
        for a in (166.5, 175.5, 184.5, 193.5):
            ar = math.radians(a)
            cx, cz = math.sin(ar) * R0, math.cos(ar) * R0
            tx, tz = math.cos(ar), -math.sin(ar)                           # along the ring
            for row in range(14):                                          # bricked up to the lintel: the whole beast gate is sealed
                for k in range(2):
                    off = -1.22 + k * 2.44 + (0.6 if row % 2 else 0) - (1.22 if row % 2 and k == 1 else 0)
                    w = 2.4 if not (row % 2 and k == 1) else 1.2
                    tint = [int(c * (0.86 + 0.07 * ((k + row + int(a)) % 3))) for c in [128, 112, 104]]
                    d.append(P('Block', [w - 0.05, 1.36, 1.6], [cx + tx * off, 0.7 + row * 1.4, cz + tz * off], tint, 'Cobblestone', rot=[0, a, 0]))
            d.append(P('Block', [4.95 + 0.02 * (int(a) % 3), 19.5, 0.7], [math.sin(ar) * (R0 + 0.15), 9.8, math.cos(ar) * (R0 + 0.15)], [92, 80, 74], 'Cobblestone', rot=[0, a, 0]))     # behind the courses: no holes to look through
            if cracked:
                inner = R0 - 0.83
                ix, iz = math.sin(ar) * inner, math.cos(ar) * inner
                for (u0, v0), (u1, v1) in (((-1.6, 6.6), (-0.4, 5.0)), ((-0.4, 5.0), (0.8, 3.4)), ((0.8, 3.4), (-0.2, 1.6)), ((-0.4, 5.0), (-2.2, 4.0)), ((0.8, 3.4), (2.3, 2.6)), ((-0.2, 1.6), (0.5, 0.3)),
                                           ((-1.6, 6.6), (-0.8, 9.6)), ((-0.8, 9.6), (0.9, 12.2)), ((0.9, 12.2), (0.2, 15.4)), ((-0.8, 9.6), (-2.3, 11.0))):
                    L = math.hypot(u1 - u0, v1 - v0)
                    d.append(P('Block', [L + 0.1, 0.22, 0.1], [ix + tx * (u0 + u1) / 2, (v0 + v1) / 2, iz + tz * (u0 + u1) / 2], GLOW, 'Neon',
                               rot=[0, a, math.degrees(math.atan2(v1 - v0, u1 - u0))]))
        return d

    M['arena_wall'] = wall()
    M['arena_wall_c1'] = wall(True)
    rub = []
    for k in range(16):
        a = k * 2.399
        r = 1.2 + (k * 0.71) % 5.5
        s = 0.7 + (k * 0.37) % 1.3
        rub.append(P('Block', [s * 1.4, s * 0.9, s * 1.1], [math.cos(a) * r, s * 0.4, math.sin(a) * r * 0.8], [int(c * (0.85 + (k % 3) * 0.06)) for c in STONE],
                     'Cobblestone', rot=[(k * 23) % 40 - 20, (k * 47) % 180, (k * 31) % 30 - 15]))
    M['rubble'] = rub
    # loose chunks of the burst wall (thrown with tools/physics_fx.tumble), three sizes
    for nm, sz in (('debris_l', [2.2, 1.3, 1.5]), ('debris_m', [1.4, 0.9, 1.1]), ('debris_s', [0.8, 0.6, 0.7])):
        M[nm] = [P('Block', sz, [0, 0, 0], [120, 106, 98], 'Cobblestone'), P('Block', [sz[0] * 0.7, sz[1] * 0.6, sz[2] * 1.02], [sz[0] * 0.1, sz[1] * 0.12, 0], [140, 126, 116], 'Cobblestone')]

    # ---- Ren's broom (grip at the origin, held upright-ish)
    # ---- Ren's broom (grip at the origin, the head 5.75 below it): a real corn broom - a turned wooden handle with a hang-cap,
    #      a metal collar, the straw head bound and stitched with red twine, and dozens of straw bristles fanning out to the floor
    import random as _r
    rb = _r.Random(3)
    broom = [P('Cylinder', [5.0, 0.2, 0.2], [0, -1.3, 0], [150, 104, 62], 'Wood', rot=[0, 0, 90]),
             P('Cylinder', [0.08, 0.26, 0.26], [0, 1.22, 0], [120, 80, 46], 'Wood', rot=[0, 0, 90]),
             P('Cylinder', [0.3, 0.27, 0.27], [0, -3.77, 0], [150, 150, 158], 'Metal', rot=[0, 0, 90]),
             P('Block', [0.9, 0.62, 0.36], [0, -4.25, 0], [206, 172, 104], 'Fabric'),                      # the bound top of the head
             P('Wedge', [0.9, 0.3, 0.36], [0, -3.79, 0], [206, 172, 104], 'Fabric', rot=[0, 0, 0])]
    for y in (-4.08, -4.36):                                                                            # stitched twine bands
        broom.append(P('Block', [0.94, 0.07, 0.4], [0, y, 0], [170, 40, 36], 'Fabric'))
    n = 44
    for k in range(n):                                                                                  # the straw, fanned out
        u = (k % 22) / 21 - 0.5
        zl = -0.09 if k < 22 else 0.09
        L = 1.35 + rb.uniform(-0.08, 0.08)
        ang = -u * 26 + rb.uniform(-3, 3)
        x0 = u * 0.8
        cx = x0 + math.sin(math.radians(-ang)) * L / 2
        c = rb.choice([[214, 180, 110], [198, 162, 92], [226, 198, 130], [188, 150, 84]])
        broom.append(P('Block', [0.055 + (k % 3) * 0.005, L, 0.06 + (k % 2) * 0.006], [cx, -4.56 - math.cos(math.radians(ang)) * L / 2, zl + rb.uniform(-0.03, 0.03)], c,
                       rot=[rb.uniform(-4, 4), 0, ang]))
    M['broom'] = broom

    # ---- the Book of Paths (open, lying flat, origin at its spine on the table; pages face up)
    M['book_paths'] = [P('Block', [3.6, 0.2, 2.5], [0, 0.1, 0], [90, 40, 40], 'Fabric'),
                       P('Block', [1.7, 0.18, 2.3], [-0.88, 0.28, 0], [246, 236, 206], rot=[0, 0, 4],
                         text={'text': '', 'image': '/shared/marks/page_paths.png', 'bg': [246, 236, 206], 'face': 'Top'}),
                       P('Block', [1.7, 0.18, 2.3], [0.88, 0.28, 0], [246, 236, 206], rot=[0, 0, -4],
                         text={'text': '?', 'color': [110, 90, 70], 'bg': [246, 236, 206], 'face': 'Top', 'size': 160}),
                       P('Block', [0.12, 0.3, 2.4], [0, 0.32, 0], [70, 30, 30])]

    # ---- sorting crystal (colors: main = its glow; white until a hand touches it)
    # the sorting crystal stands on its lowest point (origin = that point) in the gold cradle on the dais - nothing floats
    CH = 1.9 * math.sqrt(3) / 2
    # the sorting crystal: a real six-sided quartz point - a glass shell over a glowing core, pointed at both ends, standing on its
    # lower point (origin) in the gold cradle; colours: main = its glow (white until a hand touches it)
    def crystal(sc=1.0):
        R_, B, Tt, Bt = 0.62 * sc, 2.1 * sc, 1.05 * sc, 0.75 * sc
        return [P('Cone', [Bt, 2 * R_, 2 * R_], [0, Bt / 2, 0], 'main', 'Glass', rot=[0, 0, -90], transp=0.45),           # lower point
                P('Hex', [B, 2 * R_, 2 * R_], [0, Bt + B / 2, 0], 'main', 'Glass', rot=[0, 0, 90], transp=0.45),          # the body
                P('Cone', [Tt, 2 * R_, 2 * R_], [0, Bt + B + Tt / 2, 0], 'main', 'Glass', rot=[0, 0, 90], transp=0.45),   # upper point
                P('Hex', [B * 0.9, 1.3 * R_, 1.3 * R_], [0, Bt + B / 2, 0], 'main', 'Neon', rot=[0, 30, 90], transp=0.25),   # the glowing heart
                P('Cone', [Tt * 0.8, 1.3 * R_, 1.3 * R_], [0, Bt + B + Tt * 0.4 - 0.03, 0], 'main', 'Neon', rot=[0, 30, 90], transp=0.25),
                P('Ball', [0.5 * sc, 0.9 * sc, 0.5 * sc], [0, Bt + B * 0.55, 0], [255, 255, 255], 'Neon', transp=0.2)]
    M['sort_crystal'] = crystal()

    # ---- The Hunt: bow (grip at origin, string toward +Z) and arrow (tip at -Z)
    # a magic recurve bow (user: "make it look like a bow made from magic"): a dark silver core with glowing teal energy
    # edges, recurved tips that flare forward into glowing crescents, a teal crystal above the grip, a string of light,
    # little runes orbiting it. Grip at the origin, the string toward +Z.
    HUNT, HUNT_L, CORE = [40, 214, 196], [190, 255, 246], [70, 76, 88]

    def limb_z(t):                                  # t -1..1 along the bow: drawn back toward the string, tips recurve forward
        a = abs(t)
        return 0.78 * a ** 2 - (max(0.0, a - 0.78) / 0.22) ** 2 * 0.42

    bow = []
    n = 22
    pts = [(2.7 * (2 * k / n - 1), limb_z(2 * k / n - 1)) for k in range(n + 1)]
    for k, ((y0, z0), (y1, z1)) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(y1 - y0, z1 - z0)
        mid = abs((k + 0.5) / n * 2 - 1)            # 0 at the grip .. 1 at the tips
        th = 0.34 - 0.18 * mid                      # limbs taper toward the tips
        ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
        c = [(y0 + y1) / 2, (z0 + z1) / 2]
        bow.append(P('Block', [0.2 + (k % 2) * 0.016, L + 0.05, th + (k % 2) * 0.016], [0, c[0], c[1]], CORE, 'Metal', rot=[ang, 0, 0]))   # neighbours a hair different: overlapping ends never share a plane
        if abs(c[0]) > 0.5:                         # the glowing energy edge on the belly of each limb
            nz = -math.cos(math.radians(ang)); ny = math.sin(math.radians(ang))
            bow.append(P('Block', [0.24, L + 0.05, 0.1], [0, c[0] + ny * (th / 2 + 0.06), c[1] + nz * (th / 2 + 0.06)], HUNT, 'Neon', rot=[ang, 0, 0]))
            bow.append(P('Block', [0.34, L + 0.1, 0.24], [0, c[0] + ny * (th / 2 + 0.07), c[1] + nz * (th / 2 + 0.07)], HUNT, 'Neon', rot=[ang, 0, 0], transp=0.7))
    ty, tz = pts[-1]
    for s_ in (-1, 1):                              # glowing crescent blades at the tips + the string's anchor
        bow.append(P('Wedge', [0.14, 0.9, 0.5], [0, s_ * (ty + 0.25), tz - 0.15], HUNT_L, 'Neon', rot=[0 if s_ > 0 else 180, 0, 0]))
        bow.append(P('Ball', [0.22, 0.22, 0.22], [0, s_ * ty, tz + 0.05], HUNT_L, 'Neon'))
    bow.append(P('Block', [0.05, 2 * ty, 0.05], [0, 0, tz + 0.05], [235, 255, 252], 'Neon'))                  # the string of light
    bow.append(P('Block', [0.14, 2 * ty, 0.14], [0, 0, tz + 0.05], HUNT, 'Neon', transp=0.75))
    bow += [P('Block', [0.32, 0.9, 0.42], [0, 0, 0.02], [24, 60, 64], 'Fabric'),                                # wrapped grip
            P('Block', [0.36, 0.08, 0.46], [0, 0.46, 0.02], [200, 170, 90], 'Metal'), P('Block', [0.36, 0.08, 0.46], [0, -0.46, 0.02], [200, 170, 90], 'Metal'),
            P('Block', [0.34, 0.34, 0.34], [0, 0.8, -0.12], HUNT, 'Neon', rot=[35.26, 45, 0]),                     # the crystal above the grip
            P('Block', [0.5, 0.5, 0.5], [0, 0.8, -0.12], HUNT, 'Glass', rot=[35.26, 45, 0], transp=0.6)]
    M['bow'] = bow
    # a magic arrow (user: "enhance the magic arrow"): a white-hot core in a teal glow, an energy spiral wound round the shaft,
    # a faceted crystal head with a bright point, three glowing fins, and a fading trail of light behind it (tip at -Z)
    arrow = [P('Block', [0.07, 0.07, 3.0], [0, 0, 0], [235, 255, 252], 'Neon'),
             P('Block', [0.2, 0.2, 3.0], [0, 0, 0], HUNT, 'Neon', transp=0.6),
             P('Block', [0.36, 0.36, 2.6], [0, 0, 0.1], HUNT, 'Neon', transp=0.85),
             P('Block', [0.34, 0.34, 0.34], [0, 0, -1.72], HUNT_L, 'Neon', rot=[45, 0, 45]),                   # crystal head: two facet cubes
             P('Block', [0.46, 0.46, 0.46], [0, 0, -1.72], HUNT, 'Glass', rot=[45, 45, 0], transp=0.45),
             P('Wedge', [0.14, 0.22, 0.5], [0, 0, -2.08], [255, 255, 255], 'Neon', rot=[-90, 0, 0])]            # the bright point
    for k in range(18):                                                         # the energy spiral
        a = k * 0.9
        arrow.append(P('Block', [0.06, 0.06, 0.22], [math.cos(a) * 0.2, math.sin(a) * 0.2, -1.2 + k * 0.14], HUNT_L, 'Neon', rot=[0, 0, math.degrees(a)]))
    for k in range(3):                                                          # three fins, 120 degrees apart
        a = k * 120
        arrow.append(P('Wedge', [0.04, 0.42, 0.8], [math.sin(math.radians(a)) * 0.2, math.cos(math.radians(a)) * 0.2, 1.25], HUNT, 'Neon', rot=[0, 0, -a]))
    for k in range(4):                                                          # a trail of light fading behind it
        arrow.append(P('Block', [0.3 - k * 0.05, 0.3 - k * 0.05, 0.9], [0, 0, 2.0 + k * 0.85], HUNT, 'Neon', transp=0.6 + k * 0.1))
    M['arrow'] = arrow

    # ---- Preservation: a glowing gold hex barrier (faces -Z), and the same cracked through
    GOLDG = [255, 214, 110]

    def barrier_cells(R=3.3, r=0.6):
        """centres of the flat-top hex cells filling a big flat-top hexagon of radius R (the shield's face, centre at y 3.4)"""
        out = []
        dx, dy = 1.5 * r, math.sqrt(3) * r
        for col in range(-6, 7):
            for row in range(-6, 7):
                x, y = col * dx, row * dy + (dy / 2 if col % 2 else 0)
                # inside a flat-top hexagon of radius R (cells must fit: shrink by one cell radius)
                ax, ay = abs(x), abs(y)
                Rin = R - r * 0.45
                if ay <= math.sqrt(3) / 2 * Rin and ax * math.sqrt(3) / 2 + ay * 0.5 <= math.sqrt(3) / 2 * Rin:
                    out.append((x, 3.4 + y))
        return out

    def barrier(cracked=False):
        """Preservation's shield (user: hexagon): a big flat-top hexagon of glowing gold honeycomb cells, each cell with a bright
        edge, a thick glowing gold rim round the whole hexagon, the Preservation mark in the middle. Faces -Z, centre at y 3.4."""
        d = []
        r = 0.6
        for (x, y) in barrier_cells():
            d.append(P('Hex', [0.09, 2 * r * 0.9, 2 * r * 0.9], [x, y, 0], GOLDG, 'Neon', rot=[0, 90, 0], transp=0.62))
            d.append(P('Hex', [0.05, 2 * r * 1.0, 2 * r * 1.0], [x, y, 0.06], [255, 244, 200], 'Neon', rot=[0, 90, 0], transp=0.3))
        R = 3.45
        # one glowing hexagonal panel behind the honeycomb, right out to the rim: cells, panel and rim are one connected shield
        d.append(P('Hex', [0.06, 2 * R, 2 * R], [0, 3.4, 0.12], GOLDG, 'Neon', rot=[0, 90, 0], transp=0.72))
        for k in range(6):                                                  # the rim: six glowing bars round the big hexagon
            a0, a1 = math.radians(k * 60), math.radians(k * 60 + 60)
            x0, y0, x1, y1 = math.cos(a0) * R, math.sin(a0) * R, math.cos(a1) * R, math.sin(a1) * R
            d.append(P('Block', [R + 0.2, 0.32, 0.2], [(x0 + x1) / 2, 3.4 + (y0 + y1) / 2, -0.04], [255, 226, 130], 'Neon',
                       rot=[0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
            d.append(P('Block', [R + 0.4, 0.7, 0.12], [(x0 + x1) / 2, 3.4 + (y0 + y1) / 2, 0.02], GOLDG, 'Neon', transp=0.6,
                       rot=[0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
        d.append(P('Block', [2.0, 2.0, 0.04], [0, 3.4, -0.12], GOLDG, transp=1,
                   text={'text': '', 'image': '/shared/marks/mark_preservation.png', 'bg': None, 'glow': 1.2}))
        if cracked:
            for x0, y0, x1, y1 in ((-0.3, 6.2, 0.3, 4.7), (0.3, 4.7, -0.5, 3.3), (-0.5, 3.3, 0.5, 1.5), (0.3, 4.7, 2.2, 4.0), (-0.5, 3.3, -2.3, 2.6),
                                   (2.2, 4.0, 2.9, 5.0), (-2.3, 2.6, -2.9, 1.6)):
                L = math.hypot(x1 - x0, y1 - y0)
                d.append(P('Block', [L, 0.14, 0.12], [(x0 + x1) / 2, (y0 + y1) / 2, -0.16], [255, 255, 255], 'Neon', rot=[0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
        return d

    M['barrier'] = barrier()
    # one hex piece of the barrier (for the shatter): the same glowing gold disc, origin at its centre, facing -Z
    M['barrier_shard'] = [P('Hex', [0.09, 1.08, 1.08], [0, 0, 0], GOLDG, 'Neon', rot=[0, 90, 0], transp=0.5),
                          P('Hex', [0.05, 1.2, 1.2], [0, 0, 0.06], [255, 244, 200], 'Neon', rot=[0, 90, 0], transp=0.25)]
    M['_barrier_cells'] = [P('Block', [0.01, 0.01, 0.01], [x, y, 0], [0, 0, 0], transp=1) for x, y in barrier_cells()]   # cell centres for the shatter (not a prop)
    M['barrier_cracked'] = barrier(True)

    # ---- Destruction training: a boulder and its two halves
    ROCK = [128, 122, 116]
    # a real boulder: lumpy faceted stone (engine 'Rock'), a second lump fused on, pebbles at its foot; split: two halves fall apart
    M['boulder'] = [P('Rock', [4.4, 3.6, 4.0], [0, 1.7, 0], ROCK, 'Slate', seed=3),
                    P('Rock', [2.6, 2.2, 2.4], [1.1, 2.9, 0.5], [138, 132, 124], 'Slate', seed=7),
                    P('Rock', [0.7, 0.45, 0.6], [2.1, 0.2, -1.2], [120, 114, 108], 'Slate', seed=11),
                    P('Rock', [0.5, 0.35, 0.5], [-2.0, 0.15, 0.9], [132, 126, 118], 'Slate', seed=13)]
    M['boulder_split'] = [P('Rock', [2.3, 3.4, 4.0], [-1.6, 1.6, 0], ROCK, 'Slate', rot=[0, 0, 16], seed=3),
                          P('Rock', [2.3, 3.2, 3.8], [1.8, 1.5, 0.2], [138, 132, 124], 'Slate', rot=[0, 0, -20], seed=5),
                          P('Rock', [1.0, 0.7, 0.9], [0.1, 0.35, -1.5], [150, 144, 136], 'Slate', rot=[0, 30, 0], seed=9),
                          P('Rock', [0.8, 0.5, 0.7], [-0.4, 0.25, 1.7], [146, 140, 132], 'Slate', seed=12),
                          P('Rock', [0.6, 0.4, 0.5], [2.9, 0.2, -1.0], [140, 134, 126], 'Slate', seed=15)]

    # ---- a teacher's scanning lens (grip at origin, lens up and to the front)
    lens = [P('Cylinder', [1.6, 0.22, 0.22], [0, 0.7, 0], [92, 60, 36], 'Wood', rot=[0, 0, 90]),
            P('Cylinder', [0.08, 1.0, 1.0], [0, 1.95, -0.2], [170, 230, 255], 'Glass', rot=[0, 90, 0], transp=0.45)]
    for k in range(16):
        a = k * math.pi / 8
        lens.append(P('Block', [0.24, 0.12 + (k % 2) * 0.02, 0.18 + (k % 2) * 0.02], [math.cos(a) * 0.56, 1.95 + math.sin(a) * 0.56, -0.2], [222, 180, 70], 'Metal', rot=[0, 0, math.degrees(a) + 90]))
    M['lens'] = lens

    # ---- Erudition: a floating open book, glowing (origin under its middle)
    M['glow_book'] = [P('Block', [1.6, 0.12, 1.1], [0, 0, 0], [40, 70, 150], 'Fabric'),
                      P('Block', [0.76, 0.1, 1.0], [-0.4, 0.1, 0], [230, 240, 255], 'Neon', rot=[0, 0, 8]),
                      P('Block', [0.76, 0.1, 1.0], [0.4, 0.1, 0], [230, 240, 255], 'Neon', rot=[0, 0, -8])] + \
        [P('Ball', [0.12, 0.12, 0.12], [math.cos(a) * 0.5, 0.5 + (k % 3) * 0.2, math.sin(a) * 0.4], [150, 200, 255], 'Neon') for k, a in enumerate([j * 1.3 for j in range(6)])]

    # ---- Abundance: a pot plant, wilted and then blooming
    def flower(bloom):
        d = [P('Cylinder', [1.1, 1.3, 1.3], [0, 0.55, 0], [190, 100, 60], 'Concrete', rot=[0, 0, 90]),
             P('Cylinder', [0.1, 1.2, 1.2], [0, 1.1, 0], [90, 60, 40], rot=[0, 0, 90])]
        if bloom:
            d += [P('Cylinder', [1.6, 0.14, 0.14], [0, 1.9, 0], [70, 160, 60], rot=[0, 0, 90])]
            for k in range(6):
                a = k * math.pi / 3
                d.append(P('Ball', [0.5, 0.2, 0.36], [math.cos(a) * 0.36, 2.75, math.sin(a) * 0.36], [250, 120, 170], rot=[0, -math.degrees(a), 0]))
            d += [P('Ball', [0.36, 0.3, 0.36], [0, 2.8, 0], [255, 210, 60]),
                  P('Ball', [0.6, 0.14, 0.3], [0.32, 1.7, 0], [80, 180, 70], rot=[0, 0, 30]), P('Ball', [0.6, 0.14, 0.3], [-0.32, 1.9, 0], [80, 180, 70], rot=[0, 0, -30])]
        else:
            d += [P('Cylinder', [1.0, 0.12, 0.12], [0.2, 1.55, 0], [120, 110, 60], rot=[0, 0, 70]),
                  P('Cylinder', [0.8, 0.12, 0.12], [0.75, 1.75, 0], [120, 110, 60], rot=[0, 0, -20]),
                  P('Ball', [0.4, 0.3, 0.3], [1.1, 1.55, 0], [150, 110, 90]),
                  P('Ball', [0.5, 0.1, 0.26], [-0.1, 1.3, 0], [130, 120, 60], rot=[0, 0, -50])]
        return d

    M['flower_wilt'] = flower(False)
    M['flower_bloom'] = flower(True)
