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

    def crawler(jaw=0):
        d = []
        # ---- body: a hunched chest, a long armoured back, the belly low
        d += [P('Block', [7.2, 5.4, 6.4], [0, 6.6, -1.6], OBS, 'Slate'),
              P('Block', [6.4, 4.4, 7.6], [0, 6.0, 4.6], OBS, 'Slate', rot=[-8, 0, 0]),
              P('Block', [5.6, 2.2, 10.0], [0, 3.9, 1.8], OBS_D, 'Slate')]
        # back armour plates (overlapping, tipped back) with crystal spikes along the spine
        for k in range(6):
            z = -3.4 + k * 2.2
            y = 9.4 - abs(k - 1.5) * 0.35
            d.append(P('Block', [6.8 - k * 0.35, 0.8, 2.8], [0, y, z], OBS_L, 'Slate', rot=[-12, 0, 0]))
            h = 2.6 - abs(k - 1.5) * 0.3
            d.append(P('Wedge', [0.8, h, 1.6], [0, y + h / 2 + 0.3, z + 0.2], GLOW, 'Neon', rot=[0, 0, 0]))
            for s in (-1, 1):
                d.append(P('Wedge', [0.6, h * 0.6, 1.2], [s * 2.2, y + h * 0.3 + 0.2, z + 0.3], OBS_L, 'Slate', rot=[0, 0, s * 18]))
        # glowing cracks across the chest and flanks (it is made of something breaking)
        for x0, y0, x1, y1 in ((-2.6, 8.4, -0.6, 6.0), (-0.6, 6.0, -1.4, 4.6), (1.2, 8.8, 2.4, 6.6), (2.4, 6.6, 1.6, 5.0)):
            L = math.hypot(x1 - x0, y1 - y0)
            d.append(P('Block', [L, 0.18, 0.1], [(x0 + x1) / 2, (y0 + y1) / 2, -4.83], GLOW, 'Neon', rot=[0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
        for s in (-1, 1):
            for y0, z0, y1, z1 in ((8.2, 1.0, 6.4, 3.4), (6.4, 3.4, 7.0, 6.4)):
                L = math.hypot(y1 - y0, z1 - z0)
                d.append(P('Block', [0.1, 0.18, L], [s * 3.62, (y0 + y1) / 2, (z0 + z1) / 2], GLOW, 'Neon', rot=[-math.degrees(math.atan2(y1 - y0, z1 - z0)), 0, 0]))
        # ---- head: long skull low in front, six glowing eyes, horns swept back, a jaw full of teeth
        HZ = -6.6
        d += [P('Block', [4.2, 3.0, 4.6], [0, 6.2, HZ], OBS, 'Slate'),
              P('Block', [3.4, 1.4, 2.0], [0, 5.6, HZ - 3.0], OBS, 'Slate'),
              P('Block', [4.4, 0.7, 4.8], [0, 7.8, HZ + 0.2], OBS_L, 'Slate', rot=[6, 0, 0])]
        for s in (-1, 1):
            for k, (x, y) in enumerate(((1.0, 6.9), (1.65, 6.35), (1.2, 5.75))):
                d.append(P('Ball', [0.55 - k * 0.08] * 2 + [0.3], [s * x, y, HZ - 2.32], GLOW2, 'Neon'))
                d.append(P('Ball', [0.85 - k * 0.1] * 2 + [0.2], [s * x, y, HZ - 2.28], GLOW, 'Neon', transp=0.5))
            for k in range(4):   # horns: stacked, curving back and up
                d.append(P('Cylinder', [1.4, 0.9 - k * 0.18, 0.9 - k * 0.18], [s * (2.0 + k * 0.5), 7.8 + k * 0.7, HZ + 1.2 + k * 1.0], BONE,
                           rot=[0, 90 + s * 30, 35 + k * 12]))
        jp = [0, 5.0, HZ + 1.6]                                       # the jaw hinges at the back of the skull
        jr = [jaw, 0, 0]
        d.append(P('Block', [3.8, 0.9, 5.0], [0, 4.5, HZ - 1.0], OBS_D, 'Slate', tag='jaw', pivot=jp))
        for k in range(6):                                            # lower teeth
            for s in (-1, 1):
                d.append(P('Wedge', [0.35, 0.7, 0.4], [s * 1.55, 5.25, HZ - 3.2 + k * 0.75], BONE, tag='jaw', pivot=jp))
            d.append(P('Wedge', [0.35, 0.7, 0.4], [-1.2 + k * 0.48, 5.25, HZ - 3.35], BONE, tag='jaw', pivot=jp))
        for k in range(6):                                            # upper teeth (fixed)
            for s in (-1, 1):
                d.append(P('Wedge', [0.35, 0.7, 0.4], [s * 1.5, 4.6, HZ - 3.3 + k * 0.75], BONE, rot=[180, 0, 0]))
        d.append(P('Block', [3.0, 0.2, 4.0], [0, 5.0, HZ - 1.4], [120, 40, 70], tag='jaw', pivot=jp))   # tongue / mouth inside
        # ---- front arms: shoulder -> elbow (out) -> forearm down -> a hand with three long bone claws
        for s, tag in ((-1, 'armL'), (1, 'armR')):
            sp = [s * 3.9, 7.6, -2.6]
            d += [P('Ball', [2.6, 2.6, 2.6], sp, OBS_L, 'Slate', tag=tag, pivot=sp),
                  P('Block', [1.8, 4.2, 1.8], [s * 4.5, 5.6, -3.0], OBS, 'Slate', rot=[14, 0, s * -14], tag=tag, pivot=sp),
                  P('Block', [1.6, 4.0, 1.6], [s * 4.8, 2.2, -4.0], OBS, 'Slate', rot=[-12, 0, 0], tag=tag, pivot=sp),
                  P('Block', [2.0, 0.8, 2.0], [s * 4.8, 0.45, -4.6], OBS_D, 'Slate', tag=tag, pivot=sp)]
            for k in (-1, 0, 1):
                d.append(P('Wedge', [0.36, 0.5, 2.6], [s * 4.8 + k * 0.6, 0.35, -6.4], BONE, rot=[0, k * 10, 0], tag=tag, pivot=sp))
            d.append(P('Block', [0.08, 2.4, 0.12], [s * 4.8 + s * 0.82, 2.6, -4.0], GLOW, 'Neon', rot=[-12, 0, 0], tag=tag, pivot=sp))   # a crack down the arm
        # ---- back legs: thick, bent, clawed feet
        for s, tag in ((-1, 'legL'), (1, 'legR')):
            hp = [s * 3.2, 5.6, 6.2]
            d += [P('Block', [2.2, 4.0, 3.0], [s * 3.8, 4.6, 6.8], OBS, 'Slate', rot=[-20, 0, 0], tag=tag, pivot=hp),
                  P('Block', [1.6, 3.4, 1.6], [s * 3.9, 1.8, 7.8], OBS, 'Slate', rot=[16, 0, 0], tag=tag, pivot=hp),
                  P('Block', [2.0, 0.8, 2.6], [s * 3.9, 0.4, 7.2], OBS_D, 'Slate', tag=tag, pivot=hp)]
            for k in (-1, 0, 1):
                d.append(P('Wedge', [0.34, 0.45, 1.4], [s * 3.9 + k * 0.6, 0.3, 5.6], BONE, tag=tag, pivot=hp))
        # ---- tail: segments tapering back and down, a crystal at the tip
        tp = [0, 5.4, 9.6]
        for k in range(7):
            w = 2.8 - k * 0.34
            d.append(P('Block', [w, w * 0.8, 2.2], [0, 5.0 - k * 0.55, 10.4 + k * 1.9], OBS if k % 2 else OBS_L, 'Slate', rot=[14, 0, 0], tag='tail', pivot=tp))
        d.append(P('Wedge', [0.6, 1.6, 1.2], [0, 2.2, 23.8], GLOW, 'Neon', rot=[90, 0, 0], tag='tail', pivot=tp))
        return d

    M['crawler'] = crawler()

    # ---- the breakable wall section (fills the 2-segment gap at the south of the arena: 9.8 wide, 7 high, 1.6 deep)
    STONE = [176, 168, 156]

    def wall(cracked=False):
        d = []
        for row in range(5):                         # visible stone courses so it reads as the same wall
            for k in range(5 - (row % 2)):
                w = 1.96
                x = -4.9 + w / 2 + k * w + (w / 2 if row % 2 else 0)
                tint = [int(c * (0.9 + 0.1 * ((k + row) % 3) / 2)) for c in STONE]
                d.append(P('Block', [w - 0.06, 1.34, 1.6], [x, 0.7 + row * 1.4, 0], tint, 'Cobblestone'))
        d.append(P('Block', [9.9, 0.6, 2.0], [0, 7.3, 0], [196, 188, 176], 'Cobblestone'))
        if cracked:
            for x0, y0, x1, y1 in ((0, 6.8, -0.8, 5.2), (-0.8, 5.2, 0.6, 3.4), (0.6, 3.4, -0.3, 1.6), (-0.8, 5.2, -2.6, 4.4), (0.6, 3.4, 2.4, 2.6),
                                   (-2.6, 4.4, -3.8, 4.9), (2.4, 2.6, 3.6, 1.8), (-0.3, 1.6, 0.4, 0.2)):
                L = math.hypot(x1 - x0, y1 - y0)
                d.append(P('Block', [L, 0.22, 0.1], [(x0 + x1) / 2, (y0 + y1) / 2, -0.84], GLOW, 'Neon', rot=[0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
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

    # ---- Ren's broom (grip at the origin, held upright-ish)
    M['broom'] = [P('Cylinder', [5.2, 0.24, 0.24], [0, -1.4, 0], [176, 124, 72], 'Wood', rot=[0, 0, 90]),
                  P('Cylinder', [0.3, 0.34, 0.34], [0, -3.9, 0], [200, 60, 50], rot=[0, 0, 90]),
                  P('Block', [1.1, 0.5, 0.5], [0, -4.25, 0], [200, 60, 50]),
                  P('Wedge', [1.5, 1.4, 0.6], [0, -5.0, 0], [222, 190, 110], 'Fabric', rot=[0, 0, 180]),
                  P('Block', [1.3, 0.12, 0.62], [0, -4.6, 0], [150, 120, 70])]

    # ---- the Book of Paths (open, lying flat, origin at its spine on the table; pages face up)
    M['book_paths'] = [P('Block', [3.6, 0.2, 2.5], [0, 0.1, 0], [90, 40, 40], 'Fabric'),
                       P('Block', [1.7, 0.18, 2.3], [-0.88, 0.28, 0], [246, 236, 206], rot=[0, 0, 4],
                         text={'text': '', 'image': '/shared/marks/page_paths.png', 'bg': [246, 236, 206], 'face': 'Top'}),
                       P('Block', [1.7, 0.18, 2.3], [0.88, 0.28, 0], [246, 236, 206], rot=[0, 0, -4],
                         text={'text': '?', 'color': [110, 90, 70], 'bg': [246, 236, 206], 'face': 'Top', 'size': 160}),
                       P('Block', [0.12, 0.3, 2.4], [0, 0.32, 0], [70, 30, 30])]

    # ---- sorting crystal (colors: main = its glow; white until a hand touches it)
    M['sort_crystal'] = [P('Block', [1.9, 1.9, 1.9], [0, 2.2, 0], 'main', 'Neon', rot=[35.26, 45, 0], transp=0.1),
                         P('Block', [2.5, 2.5, 2.5], [0, 2.2, 0], 'main', 'Glass', rot=[35.26, 45, 0], transp=0.7),
                         P('Ball', [0.8, 0.8, 0.8], [0, 2.2, 0], [255, 255, 255], 'Neon')] + \
        [P('Block', [0.36, 0.36, 0.36], [math.sin(a) * 2.0, 1.4 + (k % 2) * 1.6, math.cos(a) * 2.0], 'main', 'Neon', rot=[35.26, 45 + k * 20, 0])
         for k, a in enumerate([j * math.pi / 3 for j in range(6)])]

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
        bow.append(P('Block', [0.2, L + 0.05, th], [0, c[0], c[1]], CORE, 'Metal', rot=[ang, 0, 0]))
        if abs(c[0]) > 0.5:                         # the glowing energy edge on the belly of each limb
            nz = -math.cos(math.radians(ang)); ny = math.sin(math.radians(ang))
            bow.append(P('Block', [0.24, L + 0.05, 0.1], [0, c[0] + ny * (th / 2 + 0.04), c[1] + nz * (th / 2 + 0.04)], HUNT, 'Neon', rot=[ang, 0, 0]))
            bow.append(P('Block', [0.34, L + 0.1, 0.24], [0, c[0] + ny * (th / 2 + 0.04), c[1] + nz * (th / 2 + 0.04)], HUNT, 'Neon', rot=[ang, 0, 0], transp=0.7))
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
    for k in range(5):                              # runes orbiting the bow
        a = k * 1.25
        bow.append(P('Block', [0.08, 0.2, 0.2], [math.cos(a) * 0.5, -1.8 + k * 0.9, -0.3 + math.sin(a) * 0.3], HUNT_L, 'Neon', rot=[45, 0, 0]))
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

    def barrier(cracked=False):
        d = []
        for row in range(-2, 3):
            for col in range(-2, 3):
                x = col * 1.4 + (0.7 if row % 2 else 0)
                y = 3.4 + row * 1.2
                if x * x / 9 + (y - 3.4) ** 2 / 9 > 1.0:
                    continue
                d.append(P('Cylinder', [0.08, 1.35, 1.35], [x, y, 0], GOLDG, 'Neon', rot=[0, 90, 0], transp=0.55))
                d.append(P('Cylinder', [0.1, 1.45, 1.45], [x, y, 0.04], [255, 240, 190], 'Neon', rot=[0, 90, 0], transp=0.82))
        if cracked:
            for x0, y0, x1, y1 in ((-0.4, 6.2, 0.3, 4.6), (0.3, 4.6, -0.6, 3.2), (-0.6, 3.2, 0.5, 1.4), (0.3, 4.6, 1.9, 4.0), (-0.6, 3.2, -2.1, 2.6)):
                L = math.hypot(x1 - x0, y1 - y0)
                d.append(P('Block', [L, 0.14, 0.12], [(x0 + x1) / 2, (y0 + y1) / 2, -0.1], [80, 50, 20], rot=[0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))]))
        return d

    M['barrier'] = barrier()
    M['barrier_cracked'] = barrier(True)

    # ---- Destruction training: a boulder and its two halves
    ROCK = [128, 122, 116]
    M['boulder'] = [P('Ball', [4.4, 3.8, 4.0], [0, 1.9, 0], ROCK, 'Slate'), P('Ball', [2.4, 2.0, 2.2], [1.4, 3.0, 0.6], [140, 134, 128], 'Slate')]
    M['boulder_split'] = [P('Ball', [2.2, 3.6, 4.0], [-1.7, 1.8, 0], ROCK, 'Slate', rot=[0, 0, 14]),
                          P('Ball', [2.2, 3.6, 4.0], [1.9, 1.7, 0.2], ROCK, 'Slate', rot=[0, 0, -18]),
                          P('Block', [0.5, 0.4, 0.5], [0.2, 0.2, -1.4], ROCK, 'Slate'), P('Block', [0.4, 0.3, 0.6], [-0.3, 0.15, 1.6], ROCK, 'Slate')]

    # ---- a teacher's scanning lens (grip at origin, lens up and to the front)
    lens = [P('Cylinder', [1.6, 0.22, 0.22], [0, 0.7, 0], [92, 60, 36], 'Wood', rot=[0, 0, 90]),
            P('Cylinder', [0.08, 1.0, 1.0], [0, 1.95, -0.2], [170, 230, 255], 'Glass', rot=[0, 90, 0], transp=0.45)]
    for k in range(16):
        a = k * math.pi / 8
        lens.append(P('Block', [0.24, 0.12, 0.18], [math.cos(a) * 0.56, 1.95 + math.sin(a) * 0.56, -0.2], [222, 180, 70], 'Metal', rot=[0, 0, math.degrees(a) + 90]))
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
