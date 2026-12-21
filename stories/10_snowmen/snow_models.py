"""Story 10 "Snowmen" prop models (added to shared/models.json by tools/gen_models.py).

Model space: y up, front = -Z, origin on the ground. Snow is the engine material 'Snow' (packed snow + soft bump), old ice 'Ice'.
Every snowman is three packed balls, coal eyes / mouth / buttons (faceted 'Rock' chips), a carrot nose and stick arms, with limbs:
  'head' (pivot at the neck: turn it with rot [0, deg, 0], nod [deg, 0, 0]), 'armR' / 'armL' (pivot at the shoulder).
  Point straight ahead with armR rot [0, -60, -40]; wave with armL swinging rot [0, 0, +-25].
Faces (one model per face, swap the model): smile, happy, laugh, neutral, sad, shock, sleep.
  lumpy_<face>       Ren's snowman: lopsided and leaning, an upside-down tin pail for a hat, one of Ren's striped socks as a scarf,
                     a crooked carrot, one button missing (~4.6 tall, Ren's height)
  police_<face>      Tess's giant snowman in a police cap with a gold badge (~10 tall)
  chef_<face>        the chef snowman: tall chef hat, red neckerchief, a twig mustache (~6.4 tall)
  robe_<face>        Mr. Patel's snowman: a fluffy pink bathrobe with a belt, a sleep mask, slippers (~6 tall)
  barth_<face>       Bartholomew: a tiny 63-year-old snowman of old grey snow with ice in it, a red knitted scarf,
                     round wire glasses and a tweed flat cap (~2.2 tall)
"""
import math
import random
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_gold_rain'))
from models import axis_rot   # noqa: E402  (turns a part's +X axis, the axis of Cylinders and Cones, to a direction)

SNOW = [244, 247, 252]
SNOW_D = [230, 237, 247]
OLD_SNOW = [208, 216, 230]
COAL = [28, 28, 32]
CARROT = [240, 120, 30]
STICK = [92, 62, 38]
FACES = ('smile', 'happy', 'laugh', 'neutral', 'sad', 'shock', 'sleep')


def add_models(M, P):
    def on_sphere(c, r, yaw, pitch, out=1.0):
        a, b = math.radians(yaw), math.radians(pitch)
        return [c[0] + math.sin(a) * math.cos(b) * r * out, c[1] + math.sin(b) * r * out, c[2] - math.cos(a) * math.cos(b) * r * out]

    def seg(a, b, r, color, mat='SmoothPlastic', **kw):
        d = [b[i] - a[i] for i in range(3)]
        L = math.sqrt(sum(q * q for q in d))
        return P('Cylinder', [L, r * 2, r * 2], [(a[i] + b[i]) / 2 for i in range(3)], color, mat, rot=axis_rot(d), **kw)

    def coal(pos, s, seed, **kw):
        return P('Rock', [s, s * 0.9, s * 0.8], pos, COAL, 'SmoothPlastic', seed=seed, **kw)

    def face(hc, hr, kind, yaw0=0.0, coal_s=None, tag=None, nose_tilt=(0, 0), nose_len=0.9):
        """coal eyes + mouth and a carrot nose on a head ball (centre hc, radius hr)"""
        cs = coal_s or hr * 0.27
        kw = tag or {}
        d = []
        for s in (-1, 1):                                                       # eyes
            p = on_sphere(hc, hr, yaw0 + s * 20, 16, 0.98)
            if kind in ('happy', 'laugh'):                                      # squinting: a little upturned arc of chips
                for k in (-1, 0, 1):
                    d.append(coal(on_sphere(hc, hr, yaw0 + s * 20 + k * 6, 16 + (4 if k == 0 else 0), 0.99), cs * 0.55, 3 + k, **kw))
            elif kind == 'sleep':                                               # closed: a flat line of chips
                for k in (-1, 0, 1):
                    d.append(coal(on_sphere(hc, hr, yaw0 + s * 20 + k * 6, 13 - (1.5 if k == 0 else 0), 0.99), cs * 0.5, 7 + k, **kw))
            elif kind == 'shock':
                d.append(coal(p, cs * 1.25, 11 + s, **kw))
            elif kind == 'sad':
                d.append(coal(p, cs, 13 + s, **kw))
                d.append(coal(on_sphere(hc, hr, yaw0 + s * 26, 27, 0.99), cs * 0.45, 15 + s, **kw))     # brows tilted up in the middle
                d.append(coal(on_sphere(hc, hr, yaw0 + s * 15, 30, 0.99), cs * 0.45, 17 + s, **kw))
            else:
                d.append(coal(p, cs, 19 + s, **kw))
        if kind == 'shock':                                                     # mouth: an O
            for k in range(8):
                a = k * 45
                d.append(coal(on_sphere(hc, hr, yaw0 + math.cos(math.radians(a)) * 9, -26 + math.sin(math.radians(a)) * 8, 0.99), cs * 0.5, 30 + k, **kw))
        else:
            n = 7 if kind in ('laugh', 'happy') else 5
            wid = 30 if kind in ('laugh', 'happy') else 24
            for k in range(n):
                u = (k / (n - 1)) * 2 - 1
                curve = {'smile': 8, 'happy': 11, 'laugh': 13, 'neutral': 0, 'sad': -8, 'sleep': 3}[kind]
                pitch = -24 + curve * u * u - (4 if kind == 'laugh' else 0)
                d.append(coal(on_sphere(hc, hr, yaw0 + u * wid, pitch, 0.99), cs * (0.55 if n == 7 else 0.6), 40 + k, **kw))
            if kind == 'laugh':                                                 # open laughing mouth: a dark gap under the smile
                d.append(P('Ball', [hr * 0.62, hr * 0.26, hr * 0.2], on_sphere(hc, hr, yaw0, -31, 0.9), [40, 20, 26], **kw))
        # the carrot: base on the face, pointing out (nose_tilt: crooked yaw / pitch in degrees)
        base = on_sphere(hc, hr, yaw0, 2, 0.88)
        a, b = math.radians(yaw0 + nose_tilt[0]), math.radians(nose_tilt[1])
        dirn = [math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b)]
        L = hr * nose_len
        tipc = [base[i] + dirn[i] * L / 2 for i in range(3)]
        d.append(P('Cone', [L, hr * 0.3, hr * 0.3], tipc, CARROT, 'SmoothPlastic', rot=axis_rot(dirn), sides=12, top=0.05, **kw))
        for f in (0.3, 0.55):                                                   # the carrot's growth rings
            pc = [base[i] + dirn[i] * L * f for i in range(3)]
            d.append(P('Cylinder', [0.03, hr * 0.3 * (1 - f) + 0.02, hr * 0.3 * (1 - f) + 0.02], pc, [200, 90, 20], rot=axis_rot(dirn), **kw))
        return d

    def stick_arm(sh, dirn, L, r, tag):
        """a branch from the shoulder point along dirn, with a forked twig hand"""
        kw = dict(tag=tag, pivot=sh)
        dn = [q / math.sqrt(sum(v * v for v in dirn)) for q in dirn]
        end = [sh[i] + dn[i] * L for i in range(3)]
        mid = [sh[i] + dn[i] * L * 0.62 for i in range(3)]
        out = [seg([sh[i] - dn[i] * r * 2 for i in range(3)], end, r, STICK, 'Wood', **kw)]
        side = [-dn[1], dn[0], 0.0] if abs(dn[2]) < 0.9 else [0, 1, 0]
        for s, ln in ((1, 0.32), (-1, 0.26)):                                   # a twig off the branch and two finger twigs at the end
            t = [mid[i] + (dn[i] * 0.6 + side[i] * s * 0.8) * L * ln for i in range(3)]
            out.append(seg(mid, t, r * 0.6, STICK, 'Wood', **kw))
        for s in (-1, 0, 1):
            t = [end[i] + (dn[i] * 0.8 + side[i] * s * 0.6 + (0, 0, -0.1)[i]) * L * 0.18 for i in range(3)]
            out.append(seg(end, t, r * 0.5, STICK, 'Wood', **kw))
        return out

    def body(balls, col=SNOW, mat='Snow'):
        """balls: [(diameters [x,y,z], centre)] bottom to top; the last one is the head (tagged later)"""
        return [P('Ball', size, c, col, mat) for size, c in balls[:-1]]

    def buttons(c, r, pitches, yaw0=0.0, s=None, skip=()):
        return [coal(on_sphere(c, r, yaw0, p, 0.98), s or r * 0.18, 60 + k) for k, p in enumerate(pitches) if k not in skip]

    # ------------------------------------------------------------------ Lumpy: Ren's lopsided snowman
    def lumpy(kind='smile', melt=0):
        b0, b1, hd = ([2.6, 1.8, 2.2], [0, 0.86, 0]), ([1.8, 1.5, 1.66], [0.3, 2.36, 0.04]), ([1.36, 1.14, 1.24], [0.56, 3.44, 0.0])
        hc, hr = hd[1], 0.62
        H = dict(tag='head', pivot=[0.5, 2.9, 0.02])
        d = [P('Ball', b0[0], b0[1], SNOW, 'Snow', rot=[0, 0, 6]), P('Ball', b1[0], b1[1], SNOW, 'Snow', rot=[4, 0, -16])]
        for k, (sz, c) in enumerate((([1.3, 1.0, 1.1], [0.84, 1.1, -0.42]), ([1.1, 0.9, 1.0], [-0.9, 0.62, 0.3]), ([1.0, 0.8, 0.9], [-0.5, 1.3, -0.6]),
                                     ([0.9, 0.8, 0.9], [-0.16, 2.5, -0.5]), ([0.8, 0.7, 0.8], [0.84, 2.1, 0.3]), ([0.7, 0.6, 0.6], [0.3, 3.0, 0.5]))):
            d.append(P('Ball', sz, c, SNOW, 'Snow', rot=[k * 23, k * 41, k * 17]))   # lumps packed onto the balls
        d.append(P('Ball', hd[0], hc, SNOW, 'Snow', rot=[0, 0, -12], **H))
        d.append(P('Ball', [0.7, 0.56, 0.7], [0.1, 3.62, 0.24], SNOW, 'Snow', rot=[10, 0, 20], **H))   # a lump on the side of his head
        d += buttons(b1[1], 0.8, (8, -14, -36), yaw0=4, skip=(1,))                # one button missing
        d += face(hc, hr, kind, yaw0=4, tag=H, nose_tilt=(16, -14))
        # the hat: an old tin pail upside down, tipped over one eye, with its wire handle hanging
        pail = [[0.36, 0.5], [0.5, -0.5], [0.47, -0.5], [0.34, 0.44], [0.0, 0.44], [0.0, 0.5]]
        d.append(P('Lathe', [1.12, 0.86, 1.12], [0.62, 4.2, 0.02], [150, 156, 164], 'Metal', rot=[0, 0, -14], profile=pail, **H))
        d.append(P('Torus', [1.2, 1.2, 1.2], [0.56, 3.86, 0.04], [168, 172, 178], 'Metal', rot=[90, 0, -14], tube=0.06, **H))   # rolled rim
        d.append(P('Torus', [1.1, 1.0, 1.1], [0.56, 3.83, 0.04], [120, 120, 126], 'Metal', rot=[0, 90, -104], tube=0.02, arc=180, **H))   # handle
        # the sock: wound round the neck, the foot hanging down the front (yellow and green stripes, red heel and toe)
        nk = [0.44, 2.9, 0.02]
        d.append(P('Torus', [1.54, 1.54, 1.2], nk, [240, 200, 60], 'Fabric', rot=[90, 0, -8], tube=0.17))
        for k in range(5):
            a = math.radians(k * 72 + 20)
            d.append(P('Ball', [0.36, 0.3, 0.36], [nk[0] + math.cos(a) * 0.74, nk[1] - 0.02, nk[2] + math.sin(a) * 0.62], [70, 160, 80], 'Fabric'))
        top, bot = [0.86, 2.84, -0.62], [1.0, 1.9, -0.9]
        d.append(seg(top, bot, 0.2, [240, 200, 60], 'Fabric'))
        for f in (0.25, 0.6):
            pc = [top[i] + (bot[i] - top[i]) * f for i in range(3)]
            d.append(P('Cylinder', [0.16, 0.44, 0.44], pc, [70, 160, 80], 'Fabric', rot=axis_rot([bot[i] - top[i] for i in range(3)])))
        d.append(P('Ball', [0.46, 0.44, 0.62], [1.02, 1.8, -1.02], [210, 50, 50], 'Fabric'))       # the toe
        d.append(P('Ball', [0.42, 0.42, 0.42], [0.92, 2.14, -0.78], [210, 50, 50], 'Fabric'))         # the heel
        if melt < 2:
            d += stick_arm([1.12, 2.5, 0.04], [1, 0.42, 0.05], 1.7, 0.07, 'armR')
        d += stick_arm([-0.5, 2.6, 0.04], [-1, 0.1, 0.1], 1.4, 0.065, 'armL')   # shorter, more crooked: his worse arm
        if melt:
            d = melted(d, melt, top=4.9)
        return d

    def melted(d, m, top):
        """melting: everything slumps (squashed down, spread out, the top sliding forward), the snow turns wet and glassy, water
        runs down in shiny streaks and hangs in drops off every ball, and a puddle with a slushy rim spreads round the base"""
        k = 1 - 0.14 * m
        sp = 1 + 0.07 * m
        out = []
        for q in d:
            q = dict(q)
            y = q['pos'][1]
            lean = 0.06 * m * y                                                 # the higher, the further it slides forward
            q['pos'] = [q['pos'][0] * sp, y * k, q['pos'][2] * sp - lean]
            if 'pivot' in q:
                q['pivot'] = [q['pivot'][0] * sp, q['pivot'][1] * k, q['pivot'][2] * sp - 0.06 * m * q['pivot'][1]]
            if q.get('mat') == 'Snow':
                q['size'] = [q['size'][0] * (1 + 0.07 * m), q['size'][1] * k * 0.96, q['size'][2] * (1 + 0.07 * m)]
                q['mat'], q['color'] = 'WetSnow', [228, 236, 246]
            out.append(q)
        balls = [(q['pos'], q['size']) for q in out if q.get('shape') == 'Ball' and q.get('mat') == 'WetSnow' and q['size'][0] > 1.0]
        n = 0
        for (c, sz) in balls:                                                   # small drops hanging off the upper balls only
            if c[1] < 1.4:
                continue
            for j in range(2 + m):
                a = math.radians(j * 360 / (3 + 2 * m) + n * 23)
                rx, rz = sz[0] / 2 * 0.86, sz[2] / 2 * 0.86
                p0 = [c[0] + math.cos(a) * rx, c[1] - sz[1] * 0.2, c[2] + math.sin(a) * rz]
                out.append(P('Flame', [0.1, 0.22 + 0.05 * m, 0.1], [p0[0], p0[1] - 0.12, p0[2]], [200, 226, 248], 'Ice', rot=[180, 0, 0]))
                n += 1
        out += puddle(0.1, -0.2, 1.4 + 0.6 * m, seed=m)
        return out

    # ------------------------------------------------------------------ Tess's giant police snowman
    def police(kind='smile'):
        b0, b1, hd = ([4.2, 3.9, 4.2], [0, 1.9, 0]), ([3.2, 3.0, 3.2], [0, 5.1, 0]), ([2.3, 2.2, 2.3], [0, 7.5, 0])
        hc, hr = hd[1], 1.15
        H = dict(tag='head', pivot=[0, 6.45, 0])
        d = body([b0, b1, hd])
        d.append(P('Ball', hd[0], hc, SNOW, 'Snow', **H))
        d += buttons(b1[1], 1.6, (12, -10, -32))
        d += face(hc, hr, kind, tag=H)
        NAVY = [28, 36, 80]
        d.append(P('Cylinder', [0.6, 2.06, 2.06], [0, 8.48, 0], NAVY, 'Fabric', rot=[0, 0, 90], **H))       # the cap's band
        d.append(P('Cylinder', [0.08, 2.1, 2.1], [0, 8.36, 0], [20, 20, 24], rot=[0, 0, 90], **H))           # black hat band
        d.append(P('Cylinder', [0.34, 2.7, 2.7], [0, 8.88, -0.12], NAVY, 'Fabric', rot=[-6, 0, 90], **H))   # the wide crown
        d.append(P('Ball', [1.9, 0.12, 1.1], [0, 8.3, -0.96], [16, 16, 20], 'Shiny', rot=[-14, 0, 0], **H))  # the shiny visor
        d.append(P('Hex', [0.08, 0.46, 0.46], [0, 8.52, -1.06], [236, 186, 48], 'Gold', rot=[0, 90, 0], **H))   # gold badge
        d.append(P('Cylinder', [0.04, 2.1, 2.1], [0, 8.7, 0], [236, 186, 48], 'Gold', rot=[0, 0, 90], **H))       # gold cord
        d += stick_arm([1.5, 5.6, 0], [1, 0.38, -0.1], 2.8, 0.12, 'armR')
        d += stick_arm([-1.5, 5.6, 0], [-1, 0.38, -0.1], 2.8, 0.12, 'armL')
        return d

    # ------------------------------------------------------------------ the chef snowman
    def chef(kind='smile', hat=True):
        b0, b1, hd = ([2.7, 2.5, 2.7], [0, 1.2, 0]), ([2.0, 1.9, 2.0], [0, 3.2, 0]), ([1.5, 1.44, 1.5], [0, 4.72, 0])
        hc, hr = hd[1], 0.75
        H = dict(tag='head', pivot=[0, 4.04, 0])
        d = body([b0, b1, hd])
        d.append(P('Ball', hd[0], hc, SNOW, 'Snow', **H))
        d += buttons(b1[1], 1.0, (10, -14))
        d += face(hc, hr, kind, tag=H)
        for s in (-1, 1):                                                       # twig mustache, curled up at the ends
            a = on_sphere(hc, hr, s * 4, -8, 1.02)
            b = on_sphere(hc, hr, s * 30, -6, 1.0)
            c = [b[0] + s * 0.08, b[1] + 0.14, b[2] + 0.02]
            d += [seg(a, b, 0.045, STICK, 'Wood', **H), seg(b, c, 0.04, STICK, 'Wood', **H)]
        if hat:
            d.append(P('Cylinder', [1.0, 1.34, 1.34], [0, 5.68, 0.04], [250, 250, 250], 'Fabric', rot=[0, 0, 90], **H))   # the chef hat
            d.append(P('Ball', [1.9, 1.1, 1.9], [0, 6.36, 0.04], [250, 250, 250], 'Fabric', **H))
        d.append(P('Torus', [1.5, 1.5, 1.3], [0, 4.06, 0], [210, 40, 40], 'Fabric', rot=[90, 0, 0], tube=0.15))   # red neckerchief
        d.append(P('Wedge', [0.5, 0.56, 0.22], [0, 3.74, -0.86], [210, 40, 40], 'Fabric', rot=[0, 0, 180]))
        d += stick_arm([1.0, 3.4, 0], [1, 0.3, -0.2], 1.8, 0.08, 'armR')
        d += stick_arm([-1.0, 3.4, 0], [-1, 0.3, -0.2], 1.8, 0.08, 'armL')
        return d

    # ------------------------------------------------------------------ Mr. Patel's bathrobe snowman (always sleeping)
    def robe(kind='sleep'):
        b0, b1, hd = ([2.6, 2.4, 2.6], [0, 1.16, 0]), ([2.0, 1.9, 2.0], [0, 3.1, 0]), ([1.5, 1.44, 1.5], [0.12, 4.6, 0.04])
        hc, hr = hd[1], 0.75
        H = dict(tag='head', pivot=[0.06, 3.96, 0.02])
        d = body([b0, b1, hd])
        d.append(P('Ball', hd[0], hc, SNOW, 'Snow', **H))
        d += face(hc, hr, kind, tag=H)
        PINK = [244, 160, 190]
        prof = [[0.6, 0.5], [0.8, 0.36], [0.9, 0.1], [0.84, -0.1], [0.92, -0.4], [0.98, -0.5], [0.96, -0.5], [0.0, -0.5], [0.0, 0.5]]
        d.append(P('Lathe', [3.04, 2.9, 3.04], [0, 2.6, 0], PINK, 'Fabric', profile=[[r * 0.5, y] for r, y in prof], phi=[205, 310]))   # open at the front
        d.append(P('Torus', [1.66, 1.66, 1.66], [0, 3.9, 0.04], [230, 130, 168], 'Fabric', rot=[96, 0, 0], tube=0.1, seg=40))   # thick shawl collar
        for s in (-1, 1):                                                       # the collar runs down the front edges to the belt
            d.append(seg([s * 0.42, 3.62, -0.82], [s * 0.36, 2.5, -1.22], 0.11, [230, 130, 168], 'Fabric'))
            d.append(P('Cone', [0.9, 0.7, 0.7], [s * 1.36, 3.44, 0], PINK, 'Fabric', rot=axis_rot([s * 1, -0.5, 0]), sides=14, top=0.6))   # wide sleeve openings round the arms
        d.append(P('Torus', [2.34, 2.34, 2.1], [0, 2.4, 0], [214, 110, 150], 'Fabric', rot=[90, 0, 0], tube=0.07))   # the belt
        d.append(P('Ball', [0.36, 0.26, 0.2], [-0.5, 2.4, -1.12], [214, 110, 150], 'Fabric'))                  # its knot
        d += [seg([-0.5, 2.36, -1.12], [-0.62, 1.7, -1.24], 0.06, [214, 110, 150], 'Fabric'), seg([-0.46, 2.36, -1.12], [-0.3, 1.74, -1.26], 0.06, [214, 110, 150], 'Fabric')]
        mask = on_sphere(hc, hr, 0, 16, 0.96)                                   # a sleep mask pushed up on the forehead
        d.append(P('Torus', [1.44, 1.44, 1.44], [hc[0], hc[1] + 0.26, hc[2]], [90, 60, 140], 'Fabric', rot=[90, 0, 0], tube=0.04, **H))
        d.append(P('Ball', [0.98, 0.36, 0.3], [mask[0], mask[1] + 0.3, mask[2] - 0.02], [110, 80, 170], 'Fabric', rot=[-30, 0, 0], **H))
        d += stick_arm([0.98, 3.0, 0], [0.7, -0.6, -0.2], 1.6, 0.08, 'armR')    # arms hanging down, asleep
        d += stick_arm([-0.98, 3.0, 0], [-0.7, -0.6, -0.2], 1.6, 0.08, 'armL')
        return d

    # ------------------------------------------------------------------ Bartholomew: tiny, old, grey snow with ice in it
    def barth(kind='smile'):
        k = 0.42
        b0, b1, hd = ([2.4 * k, 2.2 * k, 2.4 * k], [0, 1.0 * k, 0]), ([1.8 * k, 1.7 * k, 1.8 * k], [0, 2.8 * k, 0.04]), ([1.4 * k, 1.34 * k, 1.4 * k], [0, 4.1 * k, -0.16])
        hc, hr = hd[1], 0.7 * k
        H = dict(tag='head', pivot=[0, 3.56 * k, -0.02])
        d = body([b0, b1, hd], col=OLD_SNOW)  # (the head leans forward a little: old)
        d.append(P('Ball', hd[0], hc, OLD_SNOW, 'Snow', **H))
        d += buttons(b1[1], 0.9 * k, (14, -16), s=0.07)
        d += face(hc, hr, kind, tag=H, coal_s=0.075, nose_tilt=(0, -24), nose_len=0.7)
        for s in (-1, 1):                                                       # bushy frosted twig eyebrows
            d.append(seg(on_sphere(hc, hr, s * 10, 30, 1.0), on_sphere(hc, hr, s * 32, 26, 1.0), 0.025, [236, 240, 246], 'Snow', **H))
        gl = [on_sphere(hc, hr, s * 20, 15, 1.08) for s in (-1, 1)]               # small round wire glasses
        for g in gl:
            d.append(P('Torus', [0.15, 0.15, 0.15], g, [190, 160, 70], 'Metal', tube=0.06, **H))
        hand = [0.79, 0.82, -0.28]                                             # a walking stick in his right hand (part of the arm)
        CK = dict(tag='armR', pivot=[0.74 * k, 2.9 * k, 0.04])
        d += [seg([hand[0], hand[1] + 0.06, hand[2]], [hand[0] + 0.06, 0.02, hand[2] - 0.05], 0.03, [110, 70, 40], 'Wood', **CK),
              P('Torus', [0.2, 0.2, 0.2], [hand[0] + 0.1, hand[1] + 0.06, hand[2]], [110, 70, 40], 'Wood', rot=[0, 0, 0], tube=0.15, arc=180, **CK)]
        d.append(seg(on_sphere(hc, hr, -12, 18, 1.1), on_sphere(hc, hr, 12, 18, 1.1), 0.012, [190, 160, 70], 'Metal', **H))   # bridge between the lenses
        d.append(P('Ball', [1.5 * k, 0.5 * k, 1.56 * k], [0, hc[1] + 0.26, hc[2] + 0.02], [130, 110, 84], 'Fabric', **H))   # tweed flat cap
        d.append(P('Ball', [1.0 * k, 0.16 * k, 0.7 * k], [0, hc[1] + 0.2, hc[2] - 0.34], [110, 92, 70], 'Fabric', rot=[-10, 0, 0], **H))
        nk = [0, 1.5, -0.06]                                                   # red knitted scarf: sits on the neck, clear of both balls
        d.append(P('Torus', [0.74, 0.74, 0.74], nk, [214, 40, 48], 'Fabric', rot=[90, 0, 0], tube=0.14))
        d.append(P('Ball', [0.2, 0.16, 0.14], [0.1, 1.44, -0.47], [200, 34, 42], 'Fabric'))            # the knot
        d.append(P('Block', [0.17, 0.55, 0.05], [0.12, 1.15, -0.45], [214, 40, 48], 'Fabric', rot=[0, 0, 5]))   # the end, hanging free
        for j in range(4):
            d.append(P('Block', [0.03, 0.08, 0.03], [0.07 + j * 0.035, 0.85, -0.45], [240, 220, 220], 'Fabric'))
        d += stick_arm([0.74 * k, 2.9 * k, 0.04], [0.6, -0.5, -0.4], 0.7, 0.035, 'armR')
        d += stick_arm([-0.74 * k, 2.9 * k, 0.04], [-1, 0.25, -0.1], 0.7, 0.035, 'armL')
        return d

    # ------------------------------------------------------------------ the TV showing the Melting Day forecast (story 09's TV, new picture)
    import copy
    tvm = copy.deepcopy(M['tv_70'])
    for q in tvm:
        if q.get('text', {}).get('image'):
            q['text']['image'] = '/stories/10_snowmen/assets/forecast_melt.jpg'
            q['color'] = q['text']['bg'] = [220, 120, 40]
    M['tv_melt'] = tvm

    # ------------------------------------------------------------------ Mrs. Holloway's front door: Ren's door model, plum and peeling, frosted,
    # an iron knocker, icicles on the top rail. Origin = bottom of the hinge edge, runs +X, outside faces -Z; limb 'door' (rot [0, deg, 0])
    def recolor(parts, main, panel, number):
        out = copy.deepcopy(parts)
        for q in out:
            if q.get('color') == [150, 30, 36]:
                q['color'] = list(main)
            elif q.get('color') == [128, 24, 30]:
                q['color'] = list(panel)
            if q.get('text', {}).get('text') == '12':
                q['text']['text'] = number
        return out
    H = dict(tag='door', pivot=[0, 0, 0])
    hd = recolor(M['front_door'], [92, 52, 84], [74, 40, 68], '13')
    for (sx, sy, x, y) in ((3.8, 0.9, 1.9, 0.45), (0.3, 7.4, 0.15, 3.7), (0.3, 7.4, 3.65, 3.7)):   # frost along the bottom and the edges
        hd.append(P('Block', [sx, sy, 0.04], [x, y, -0.33], [234, 242, 250], 'Snow', **H))
    hd += [P('Torus', [0.7, 0.7, 0.7], [1.9, 5.2, -0.32], [50, 50, 56], 'Metal', tube=0.1, **H),       # iron ring knocker
           P('Ball', [0.32, 0.32, 0.16], [1.9, 5.55, -0.3], [50, 50, 56], 'Metal', **H)]
    for k in range(7):
        ln = 0.3 + 0.25 * ((k * 7) % 5)
        hd.append(P('Cone', [ln, 0.14, 0.14], [0.3 + k * 0.53, 7.4 - ln / 2, -0.2], [196, 224, 246], 'Ice', rot=[0, 0, -90], sides=6, **H))
    M['holloway_door'] = hd
    cd = recolor(M['front_door'], [226, 232, 240], [204, 212, 224], '')
    for (sx, sy, x, y) in ((3.8, 1.2, 1.9, 0.6), (0.4, 7.4, 0.2, 3.7), (0.4, 7.4, 3.6, 3.7), (3.8, 0.4, 1.9, 7.2)):   # a frosted rim
        cd.append(P('Block', [sx, sy, 0.04], [x, y, -0.33], [240, 246, 252], 'Snow', **H))
    M['cellar_door'] = cd

    M['stick_arm'] = [dict(q, tag=None) for q in stick_arm([0, 0.1, 0], [1, 0.02, 0.1], 1.7, 0.07, 'x')]   # Lumpy's arm, fallen on the snow
    for q in M['stick_arm']:
        q.pop('tag', None); q.pop('pivot', None)

    # ------------------------------------------------------------------ hand props and street props
    W, WD, WDD = [250, 250, 250], [150, 104, 62], [110, 74, 42]
    STEEL, RUB = [176, 180, 188], [28, 28, 32]

    def puddle(cx, cz, r, seed=0, ripples=True):
        """melt water as real geometry: a shallow uneven pool of clear glassy water (several low overlapping domes that
        reflect the sky) sitting in a dip of soaked grey-blue slush, with a lumpy slush rim and a few floating slush bits"""
        rnd = random.Random(seed * 97 + 13)
        out = []
        n = 10
        for j in range(n):                                                      # the soaked slush rim
            a = 2 * math.pi * j / n + rnd.uniform(-0.2, 0.2)
            rr = r * rnd.uniform(0.92, 1.08)
            out.append(P('Ball', [r * rnd.uniform(0.35, 0.5), rnd.uniform(0.07, 0.11), r * rnd.uniform(0.25, 0.35)],
                         [cx + math.cos(a) * rr * 1.02, 0.0, cz + math.sin(a) * rr * 0.8], [178, 192, 208], 'WetSnow', rot=[0, -math.degrees(a), 0]))
        out.append(P('Ball', [r * 2.15, 0.06, r * 1.65], [cx, 0.0, cz], [150, 166, 184], 'WetSnow'))   # soaked grey slush the pool sits in   # the dark wet bed under the water
        for j in range(5):                                                      # the water: uneven overlapping pools
            a = rnd.uniform(0, 2 * math.pi); d_ = 0 if j == 0 else r * rnd.uniform(0.3, 0.5)
            w = r * (1.9 if j == 0 else rnd.uniform(0.8, 1.2))
            out.append(P('Ball', [w, 0.1, w * rnd.uniform(0.7, 0.85)], [cx + math.cos(a) * d_, 0.012 + 0.004 * j, cz + math.sin(a) * d_ * 0.8],
                         [58, 78, 104], 'MeltWater', rot=[0, rnd.uniform(0, 180), 0]))
        for j in range(3 if ripples else 1):                                    # floating slush bits
            a = rnd.uniform(0, 2 * math.pi); d_ = r * rnd.uniform(0.2, 0.6)
            out.append(P('Ball', [r * 0.12, 0.06, r * 0.09], [cx + math.cos(a) * d_, 0.05, cz + math.sin(a) * d_ * 0.8], [220, 230, 242], 'WetSnow'))
        return out
    M['puddle'] = puddle(0, 0, 1.8)
    # a wet track between the trail puddles: a long, narrow, uneven run of shallow water (origin = its middle, runs along Z)
    M['wet_streak'] = [P('Ball', [0.7 + 0.25 * math.sin(k * 1.7), 0.06, 1.3], [0.12 * math.sin(k * 2.1), 0.008, -1.0 + k * 0.5], [58, 78, 104], 'MeltWater') for k in range(5)]
    M['water_trail'] = sum((puddle(0.3 * math.sin(j * 2.3), -j * 1.7, 0.7 + 0.15 * math.sin(j * 1.3), seed=j, ripples=(j % 3 == 0)) for j in range(8)), [])

    # the police snowman's ticket book (origin = the grip, held in the twig hand) and a single ticket
    M['ticket_pad'] = [P('Block', [0.9, 1.3, 0.12], [0, 0.4, 0], [40, 60, 120]), P('Block', [0.84, 1.2, 0.08], [0, 0.42, -0.06], [255, 246, 214],
                       text={'text': 'TICKET', 'color': [200, 30, 30], 'bg': [255, 246, 214], 'size': 300}),
                       P('Cylinder', [0.7, 0.06, 0.06], [0.2, 0.9, -0.14], [240, 200, 40], rot=[0, 0, 60])]
    M['ticket'] = [P('Block', [1.2, 1.6, 0.02], [0, 0.8, 0], [255, 246, 214]),
                   P('Block', [1.0, 0.36, 0.01], [0, 1.36, -0.015], [255, 246, 214], text={'text': 'TICKET', 'color': [200, 30, 30], 'bg': [255, 246, 214]}),
                   P('Block', [1.0, 0.3, 0.01], [0, 0.9, -0.015], [255, 246, 214], text={'text': 'SLEEPING', 'color': [30, 30, 40], 'bg': [255, 246, 214]}),
                   P('Block', [1.0, 0.3, 0.01], [0, 0.56, -0.015], [255, 246, 214], text={'text': 'ON LAWN', 'color': [30, 30, 40], 'bg': [255, 246, 214]}),
                   P('Block', [0.8, 0.04, 0.01], [0, 0.3, -0.015], [60, 60, 70])]
    # the chef's snow cakes: a baking tray with three iced snow cakes and a wooden spoon (origin = the tray's middle bottom)
    sc = [P('Block', [2.6, 0.12, 1.4], [0, 0.06, 0], [150, 150, 156], 'Metal'), P('Block', [2.7, 0.18, 0.06], [0, 0.15, -0.72], [130, 130, 136], 'Metal'),
          P('Block', [2.7, 0.18, 0.06], [0, 0.15, 0.72], [130, 130, 136], 'Metal')]
    for j, x in enumerate((-0.8, 0.0, 0.8)):
        sc += [P('Lathe', [0.7, 0.5, 0.7], [x, 0.37, 0], SNOW, 'Snow', profile=[[0, -0.5], [0.46, -0.5], [0.5, 0.3], [0.38, 0.5], [0, 0.5]]),
               P('Ball', [0.62, 0.2, 0.62], [x, 0.62, 0], [250, 250, 255], 'Snow'),
               P('Ball', [0.14, 0.14, 0.14], [x, 0.74, 0], [214, 40, 48], 'Shiny')]
    M['snow_cakes'] = sc
    M['spoon'] = [P('Cylinder', [1.4, 0.1, 0.1], [0, 0.7, 0], WD, 'Wood', rot=[0, 0, 90]), P('Ball', [0.34, 0.5, 0.14], [0, 1.5, 0], WD, 'Wood')]

    # sled: five ash slats with gaps on two side rails, steel runners curling up at the front into a steering bar, braces, a tow rope
    sl = []
    for j in range(5):
        sl.append(P('Block', [0.3, 0.1, 3.6], [-0.66 + j * 0.33, 0.86, 0.1], [196, 150, 96] if j % 2 else [184, 138, 86], 'WoodPlanks'))
    for x in (-0.78, 0.78):
        sl.append(P('Block', [0.12, 0.2, 3.7], [x, 0.74, 0.1], WDD, 'Wood'))
    for z in (-1.2, 0.0, 1.3):
        sl.append(P('Block', [1.8, 0.14, 0.24], [0, 0.66, z], WDD, 'Wood'))
    for x in (-0.66, 0.66):
        sl.append(P('Block', [0.1, 0.08, 3.4], [x, 0.06, 0.4], [196, 36, 40], 'Metal'))                       # the runner on the snow
        sl.append(P('Torus', [1.0, 1.0, 1.0], [x, 0.56, -1.3], [196, 36, 40], 'Metal', rot=[0, 90, -90], tube=0.05, arc=180))   # curling up at the front
        for z in (-0.6, 0.4, 1.4):
            sl.append(P('Block', [0.08, 0.56, 0.08], [x, 0.36, z], [196, 36, 40], 'Metal', rot=[0, 0, 0]))
        sl.append(P('Ball', [0.12, 0.12, 0.12], [x, 0.92, -0.5], STEEL, 'Metal'))
    sl += [P('Cylinder', [1.5, 0.1, 0.1], [0, 1.06, -1.3], [196, 36, 40], 'Metal'),                            # steering bar
           P('Torus', [1.6, 0.9, 1.0], [0, 1.0, -2.1], [214, 190, 140], 'Fabric', rot=[90, 0, 0], tube=0.03, arc=200, seg=24)]   # rope loop
    M['sled'] = sl
    M['saucer'] = [P('Lathe', [2.6, 0.5, 2.6], [0, 0.25, 0], [60, 140, 230], 'Shiny', profile=[[0, -0.5], [0.4, -0.45], [0.5, 0.2], [0.48, 0.5], [0.4, 0.1], [0, 0.0]]),
                   P('Block', [0.5, 0.1, 0.2], [0.9, 0.5, 0], [30, 30, 34], rot=[0, 0, 20]), P('Block', [0.5, 0.1, 0.2], [-0.9, 0.5, 0], [30, 30, 34], rot=[0, 0, -20])]

    # snowballs: a hand-packed ball, not perfect: flattened where the palms pressed, chunks packed on, crumbs
    def snowball(cx, cy, cz, s=1.0, seed=0):
        out = [P('Ball', [0.56 * s, 0.5 * s, 0.53 * s], [cx, cy, cz], SNOW, 'Snow', rot=[seed * 37 % 90, seed * 53 % 180, 0])]
        for j in range(3):
            a, b = math.radians(j * 120 + seed * 29), math.radians((j % 3 - 1) * 35)
            out.append(P('Ball', [0.16 * s, 0.12 * s, 0.15 * s], [cx + math.cos(a) * math.cos(b) * 0.2 * s, cy + math.sin(b) * 0.18 * s, cz + math.sin(a) * math.cos(b) * 0.2 * s],
                         SNOW_D, 'Snow', rot=[j * 30, j * 50, 0]))
        return out
    M['snowball'] = snowball(0, 0, 0)
    sp = []
    for j, (x, y, z) in enumerate(((-0.3, 0.26, -0.25), (0.3, 0.26, -0.2), (0.0, 0.26, 0.3), (-0.45, 0.26, 0.35), (0.45, 0.26, 0.4), (0.0, 0.7, 0.0), (-0.2, 0.68, 0.35), (0.2, 0.68, 0.32))):
        sp += snowball(x * 1.3, y, z * 1.3, 1.0, j)
    for j in range(10):
        sp.append(P('Ball', [0.08, 0.06, 0.08], [math.cos(j * 2.4) * 1.2, 0.03, math.sin(j * 2.4) * 1.1], SNOW, 'Snow'))
    M['snowball_pile'] = sp

    # Tess's red wagon: a steel bed with a rolled lip, wooden stake rails, four wheels that spin (limbs wFL wFR wBL wBR, rot [deg, 0, 0]),
    # axles, a hinged handle with a T grip (origin = the bed's middle on the ground, the handle points -Z)
    RED, RED_D = [210, 36, 40], [160, 24, 28]
    wg = [P('Block', [2.4, 0.9, 4.0], [0, 1.3, 0], RED, 'Shiny'), P('Block', [2.2, 0.1, 3.8], [0, 1.72, 0], RED_D)]
    for (sz, pos) in (((2.56, 0.16, 0.16), (0, 1.78, -2.0)), ((2.56, 0.16, 0.16), (0, 1.78, 2.0)), ((0.16, 0.16, 4.16), (-1.2, 1.78, 0)), ((0.16, 0.16, 4.16), (1.2, 1.78, 0))):
        wg.append(P('Block', sz, pos, RED, 'Shiny'))                                         # rolled lip
    for x in (-1.24, 1.24):                                                                  # stake rails
        for z in (-1.7, 0.0, 1.7):
            wg.append(P('Block', [0.14, 1.6, 0.24], [x, 2.5, z], [196, 150, 96], 'Wood'))
        for y in (2.2, 3.0):
            wg.append(P('Block', [0.1, 0.36, 4.0], [x * 1.04, y, 0], [214, 170, 112], 'WoodPlanks'))
    for z in (-2.08, 2.08):
        for y in (2.2, 3.0):
            wg.append(P('Block', [2.4, 0.36, 0.1], [0, y, z * 1.02], [214, 170, 112], 'WoodPlanks'))
    wg.append(P('Block', [2.4, 0.5, 0.02], [1.22, 1.3, 0], RED, rot=[0, -90, 0], text={'text': 'TESS', 'color': [250, 250, 250], 'bg': RED}))
    for z, tag in ((-1.4, 'F'), (1.4, 'B')):
        wg.append(P('Cylinder', [2.9, 0.16, 0.16], [0, 0.55, z], STEEL, 'Metal'))               # axle
        wg.append(P('Block', [1.6, 0.5, 0.2], [0, 0.82, z], [40, 40, 44], 'Metal'))
        for sx, side in ((-1, 'L'), (1, 'R')):
            L = dict(tag=f'w{tag}{side}', pivot=[sx * 1.3, 0.55, z])
            wg += [P('Torus', [1.0, 1.0, 1.0], [sx * 1.3, 0.55, z], RUB, rot=[0, 90, 0], tube=0.22, **L),               # tyre
                   P('Cylinder', [0.22, 0.64, 0.64], [sx * 1.3, 0.55, z], [240, 240, 244], 'Shiny', **L),               # white rim
                   P('Cylinder', [0.28, 0.26, 0.26], [sx * 1.32, 0.55, z], RED, 'Shiny', **L)]                          # hub cap
            for k in range(4):                                                               # spokes (show the spin)
                a = k * 45
                wg.append(P('Block', [0.24, 0.06, 0.56], [sx * 1.3, 0.55, z], RED_D, rot=[a, 0, 0], **L))
    wg += [P('Cylinder', [0.4, 0.18, 0.18], [0, 0.9, -2.2], [40, 40, 44], 'Metal'),
           P('Block', [0.14, 0.14, 3.0], [0, 1.2, -3.6], RED, 'Shiny', rot=[-14, 0, 0]),
           P('Cylinder', [1.0, 0.22, 0.22], [0, 1.6, -5.1], RUB, 'SmoothPlastic'),
           P('Ball', [0.24, 0.24, 0.24], [0.52, 1.6, -5.1], RUB), P('Ball', [0.24, 0.24, 0.24], [-0.52, 1.6, -5.1], RUB)]
    M['wagon'] = wg

    # three more freezers: big boxes with the printed freezer picture, tape, corner guards, on a pallet with a hand truck
    fb = [P('Block', [6.8, 0.5, 3.4], [0, 0.25, 0], [176, 140, 96], 'WoodPlanks')]
    for x in (-2.9, 0.0, 2.9):
        fb.append(P('Block', [0.8, 0.5, 3.5], [x, 0.25, 0], [150, 116, 76], 'Wood'))
    h = 3.6
    for j, (x, y0, yaw) in enumerate(((-1.55, 0.5, -3), (1.55, 0.5, 3), (0.1, 0.5 + h + 0.02, -5))):    # two on the pallet, the third on top
        fb += [P('Block', [2.9, h, 2.8], [x, y0 + h / 2, 0], [196, 160, 112], 'Cardboard', rot=[0, yaw, 0]),
               P('Block', [2.5, 2.6, 0.02], [x, y0 + h * 0.52, -1.41], [196, 160, 112], rot=[0, yaw, 0],
                 text={'text': '', 'image': '/stories/10_snowmen/assets/freezer_box.jpg', 'bg': [196, 160, 112]}),
               P('Block', [2.94, 0.12, 0.5], [x, y0 + h + 0.01, 0], [214, 190, 150], 'Shiny', rot=[0, yaw, 0]),          # tape across the top
               P('Block', [0.5, 0.12, 2.84], [x, y0 + h + 0.015, 0], [214, 190, 150], 'Shiny', rot=[0, yaw, 0])]
    M['freezer_boxes'] = fb

    # playing cards: printed faces and a red patterned back (images), fanned in a hand; a deck and a few cards on the table
    def card(face, pos, rot):
        return [P('Block', [0.42, 0.6, 0.008], pos, [250, 250, 250], rot=rot, text={'text': '', 'image': f'/stories/10_snowmen/assets/card_{face}.jpg', 'bg': [250, 250, 250], 'face': 'Front'}),
                P('Block', [0.42, 0.6, 0.008], [pos[0], pos[1], pos[2] + 0.009], [190, 30, 40], rot=rot, text={'text': '', 'image': '/stories/10_snowmen/assets/card_back.jpg', 'bg': [190, 30, 40], 'face': 'Back'})]
    ch = []
    for j, f in enumerate(('AH', 'KS', 'QD', 'JC', '10H')):
        a = (j - 2) * 14
        ch += card(f, [math.sin(math.radians(a)) * 0.3, 0.3 + math.cos(math.radians(a)) * 0.3 - 0.3, -0.02 * j], [0, 0, -a])
    M['cards_hand'] = ch
    ct = [P('Block', [0.44, 0.24, 0.62], [0, 0.12, 0], [190, 30, 40], text={'text': '', 'image': '/stories/10_snowmen/assets/card_back.jpg', 'bg': [190, 30, 40], 'face': 'Top'})]
    for j, f in enumerate(('7D', 'AS', '9C', 'KH')):
        ct.append(P('Block', [0.42, 0.008, 0.6], [0.8 * math.cos(j * 1.3 + 0.4), 0.005 + 0.002 * j, 0.7 * math.sin(j * 1.3 + 0.4)], [250, 250, 250], rot=[0, j * 37, 0],
                    text={'text': '', 'image': f'/stories/10_snowmen/assets/card_{f}.jpg', 'bg': [250, 250, 250], 'face': 'Top'}))
    M['cards_table'] = ct

    # Mom's cocoa mug: a thick glazed mug with a snowflake, a curled handle, cocoa, whipped cream and mini marshmallows
    MUG = [196, 40, 52]
    mg = [P('Lathe', [0.8, 0.9, 0.8], [0, 0.45, 0], MUG, 'Shiny', profile=[[0, -0.5], [0.42, -0.5], [0.46, -0.46], [0.48, 0.42], [0.5, 0.5], [0.44, 0.5], [0.42, -0.36], [0, -0.36]]),
          P('Torus', [0.5, 0.56, 0.5], [0.42, 0.46, 0], MUG, 'Shiny', tube=0.15, arc=220, rot=[0, 0, -110]),
          P('Cylinder', [0.02, 0.68, 0.68], [0, 0.78, 0], [96, 54, 34], rot=[0, 0, 90])]
    for j, (r, y) in enumerate(((0.3, 0.84), (0.22, 0.94), (0.14, 1.02))):                     # a swirl of whipped cream
        mg.append(P('Torus', [r * 2, r * 2, r * 2], [0.02 * j, y, 0], [252, 248, 240], 'Shiny', rot=[90, j * 40, 0], tube=0.22))
    mg.append(P('Cone', [0.18, 0.12, 0.12], [0.04, 1.12, 0], [252, 248, 240], 'Shiny', rot=[0, 0, 90], sides=10))
    for j in range(7):
        a = j * 51
        mg.append(P('Cylinder', [0.08, 0.09, 0.09], [math.cos(math.radians(a)) * 0.3, 0.82, math.sin(math.radians(a)) * 0.28], [255, 236, 244] if j % 2 else W, rot=[j * 20, 0, 90]))
    mg.append(P('Hex', [0.02, 0.3, 0.3], [0, 0.48, -0.47], W, rot=[0, 90, 0]))                  # a white snowflake on the mug
    for j in range(3):
        mg.append(P('Block', [0.36, 0.03, 0.02], [0, 0.48, -0.49], W, rot=[0, 0, j * 60]))
    M['mug'] = mg

    # the snow shovel: a wide curved scoop (back wall, raised sides, a steel wear strip), a wooden shaft with a black grip, a D handle
    BL = [40, 110, 200]
    sh = []
    for j in range(7):                                                                           # the curved scoop, in strips
        a = math.radians(-30 + j * 10)
        sh.append(P('Block', [1.9, 0.08, 0.26], [0, 0.18 + (1 - math.cos(a)) * 0.9 - 0.02, -0.55 + math.sin(a) * 0.9 + 0.45], BL, 'Shiny', rot=[math.degrees(a), 0, 0]))
    sh += [P('Block', [1.9, 0.7, 0.08], [0, 0.55, 0.66], BL, 'Shiny', rot=[12, 0, 0]),             # back wall
           P('Wedge', [0.08, 0.5, 1.2], [0.95, 0.4, 0.1], BL, 'Shiny'), P('Wedge', [0.08, 0.5, 1.2], [-0.95, 0.4, 0.1], BL, 'Shiny'),
           P('Block', [1.94, 0.1, 0.1], [0, 0.06, -0.62], STEEL, 'Metal')]                         # wear strip
    for x in (-0.6, 0.0, 0.6):
        sh.append(P('Ball', [0.06, 0.06, 0.04], [x, 0.1, -0.66], STEEL, 'Metal'))
    sh += [P('Cylinder', [4.2, 0.16, 0.16], [0, 2.4, 0.72], WD, 'Wood', rot=[0, 0, 90]),
           P('Cylinder', [0.7, 0.2, 0.2], [0, 3.9, 0.72], RUB, rot=[0, 0, 90]),
           P('Torus', [0.8, 0.8, 0.8], [0, 4.7, 0.72], RUB, tube=0.1, rot=[0, 0, 0]),
           P('Cylinder', [0.6, 0.18, 0.18], [0, 4.98, 0.72], RUB)]
    M['shovel'] = sh

    # ------------------------------------------------------------------ plain snowmen for the crowds (the street, the basement), in old hats
    def hat(kind, top, r, H):
        """a hat sitting on a head ball whose top is at y top (radius r), tagged to the head"""
        c = {'top': [30, 30, 34], 'bowler': [60, 46, 36], 'cloche': [140, 40, 60], 'fedora': [96, 84, 70], 'bobble': [200, 60, 60], 'derby': [40, 60, 110]}[kind]
        d = []
        if kind == 'top':
            d += [P('Cylinder', [r * 1.3, r * 1.1, r * 1.1], [0, top + r * 0.55, 0], c, 'Fabric', rot=[0, 0, 90], **H),
                  P('Cylinder', [0.06, r * 1.8, r * 1.8], [0, top - 0.02, 0], c, 'Fabric', rot=[0, 0, 90], **H),
                  P('Cylinder', [r * 0.2, r * 1.12, r * 1.12], [0, top + r * 0.12, 0], [150, 30, 40], 'Fabric', rot=[0, 0, 90], **H)]
        elif kind in ('bowler', 'derby'):
            d += [P('Ball', [r * 1.2, r * 1.0, r * 1.2], [0, top + r * 0.2, 0], c, 'Fabric', **H),
                  P('Cylinder', [0.06, r * 1.7, r * 1.7], [0, top - 0.04, 0], c, 'Fabric', rot=[0, 0, 90], **H)]
        elif kind == 'cloche':
            d += [P('Ball', [r * 1.5, r * 1.1, r * 1.5], [0, top - r * 0.05, 0], c, 'Fabric', **H),
                  P('Torus', [r * 1.4, r * 1.4, r * 1.4], [0, top - r * 0.2, 0], [220, 200, 120], 'Fabric', rot=[90, 0, 0], tube=0.05, **H)]
        elif kind == 'fedora':
            d += [P('Cylinder', [r * 0.7, r * 1.0, r * 1.0], [0, top + r * 0.32, 0], c, 'Fabric', rot=[0, 0, 90], **H),
                  P('Cylinder', [0.06, r * 1.9, r * 1.9], [0, top - 0.02, 0], c, 'Fabric', rot=[0, 0, 90], **H),
                  P('Cylinder', [r * 0.18, r * 1.02, r * 1.02], [0, top + r * 0.08, 0], [30, 30, 34], 'Fabric', rot=[0, 0, 90], **H)]
        else:
            d += [P('Ball', [r * 1.6, r * 1.1, r * 1.6], [0, top - r * 0.1, 0], c, 'Fabric', **H),
                  P('Ball', [r * 0.6, r * 0.6, r * 0.6], [0, top + r * 0.6, 0], [250, 250, 250], 'Fabric', **H),
                  P('Torus', [r * 1.7, r * 1.7, r * 1.7], [0, top - r * 0.5, 0], [250, 250, 250], 'Fabric', rot=[90, 0, 0], tube=0.1, **H)]
        return d

    def plain(kind='happy', hatk=None, scarf=None):
        b0, b1, hd = ([2.6, 2.4, 2.6], [0, 1.16, 0]), ([1.9, 1.8, 1.9], [0, 3.06, 0]), ([1.44, 1.38, 1.44], [0, 4.5, 0])
        hc, hr = hd[1], 0.72
        H = dict(tag='head', pivot=[0, 3.84, 0])
        d = body([b0, b1, hd])
        d.append(P('Ball', hd[0], hc, SNOW, 'Snow', **H))
        d += buttons(b1[1], 0.95, (10, -14))
        d += face(hc, hr, kind, tag=H)
        if hatk:
            d += hat(hatk, hc[1] + hr * 0.92, hr, H)
        if scarf:
            d.append(P('Torus', [1.5, 1.5, 1.3], [0, 3.92, 0], scarf, 'Fabric', rot=[90, 0, 0], tube=0.15))
            d.append(P('Block', [0.36, 1.0, 0.08], [0.3, 3.4, -0.98], scarf, 'Fabric', rot=[-10, 0, -6]))
        d += stick_arm([0.95, 3.3, 0], [1, 0.4, -0.1], 1.8, 0.08, 'armR')
        d += stick_arm([-0.95, 3.3, 0], [-1, 0.4, -0.1], 1.8, 0.08, 'armL')
        return d
    for hk, sc_ in (('top', None), ('bowler', [40, 120, 200]), ('cloche', None), ('fedora', [230, 180, 40]), ('bobble', None), ('derby', [60, 160, 90]), (None, [200, 60, 60])):
        for f in ('happy', 'laugh', 'neutral'):
            M[f'plain_{hk or "none"}_{f}'] = plain(f, hk, sc_)

    # melting versions of Tess's police snowman and the chef (Melting Day)
    for f in ('sad', 'neutral', 'shock'):
        M[f'police_melt1_{f}'] = melted(police(f), 1, 10)
        M[f'chef_melt1_{f}'] = melted(chef(f), 1, 6)
        M[f'chef_melt2_{f}'] = melted(chef(f), 2, 6)

    # a chef hat to carry (origin = the grip at its band); the letter Z for sleeping snowmen; the sun (scale it up a lot, far away)
    M['hat_chef'] = [P('Cylinder', [1.0, 1.34, 1.34], [0, 0.5, 0], [250, 250, 250], 'Fabric', rot=[0, 0, 90]), P('Ball', [1.9, 1.1, 1.9], [0, 1.18, 0], [250, 250, 250], 'Fabric')]
    M['letter_z'] = [P('Block', [0.6, 0.12, 0.08], [0, 0.29, 0], [220, 236, 255], 'Neon'), P('Block', [0.6, 0.12, 0.08], [0, -0.29, 0], [220, 236, 255], 'Neon'),
                     P('Block', [0.76, 0.12, 0.08], [0, 0, 0], [220, 236, 255], 'Neon', rot=[0, 0, 44])]
    M['sun'] = [P('Ball', [1.0, 1.0, 1.0], [0, 0, 0], [255, 246, 200], 'Neon'), P('Ball', [1.5, 1.5, 1.5], [0, 0, 0], [255, 220, 120], 'Neon', transp=0.6),
                P('Ball', [2.4, 2.4, 2.4], [0, 0, 0], [255, 200, 100], 'Neon', transp=0.82), P('Ball', [4.0, 4.0, 4.0], [0, 0, 0], [255, 200, 120], 'Neon', transp=0.92)]

    # the kitchen calendar: January, every day crossed off up to TODAY, a sticky note: MELTING DAY = MARCH 20 (origin = its bottom middle)
    M['calendar'] = [P('Block', [3.0, 4.0, 0.06], [0, 2.0, 0], [250, 250, 248], text={'text': '', 'image': '/stories/10_snowmen/assets/calendar.jpg', 'bg': [250, 250, 248]}),
                     P('Cylinder', [0.2, 0.2, 0.2], [0, 4.1, 0.02], [150, 150, 156], 'Metal', rot=[0, 90, 0])]

    for f in ('sad', 'smile', 'neutral', 'shock'):
        M[f'lumpy_melt1_{f}'] = lumpy(f, 1)
        M[f'lumpy_melt2_{f}'] = lumpy(f, 2)
    for f in FACES:
        M[f'lumpy_{f}'] = lumpy(f)
        M[f'police_{f}'] = police(f)
        M[f'chef_{f}'] = chef(f)
        M[f'chefbare_{f}'] = chef(f, hat=False)
        M[f'robe_{f}'] = robe(f)
        M[f'barth_{f}'] = barth(f)
