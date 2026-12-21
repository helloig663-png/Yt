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
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_gold_rain'))
from models import axis_rot   # noqa: E402  (turns a part's +X axis, the axis of Cylinders and Cones, to a direction)

SNOW = [244, 247, 252]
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
    def lumpy(kind='smile'):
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
        d += stick_arm([1.12, 2.5, 0.04], [1, 0.42, 0.05], 1.7, 0.07, 'armR')
        d += stick_arm([-0.5, 2.6, 0.04], [-1, 0.1, 0.1], 1.4, 0.065, 'armL')   # shorter, more crooked: his worse arm
        return d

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
    def chef(kind='smile'):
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
        for s in (-1, 1):                                                       # fluffy slippers on the snow in front
            d.append(P('Ball', [0.6, 0.4, 0.9], [s * 0.6, 0.2, -1.5], PINK, 'Fabric'))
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
        nk = [0, 3.54 * k, 0]
        d.append(P('Torus', [1.5 * k, 1.5 * k, 1.3 * k], nk, [214, 40, 48], 'Fabric', rot=[90, 0, 0], tube=0.2))          # red scarf
        d.append(P('Block', [0.2, 0.62, 0.06], [0.16, 3.2 * k - 0.1, -0.74 * k], [214, 40, 48], 'Fabric', rot=[-12, 0, -8]))
        for j in range(4):
            d.append(P('Block', [0.035, 0.08, 0.03], [0.1 + j * 0.045, 3.2 * k - 0.45, -0.8 * k], [240, 220, 220], 'Fabric'))
        d += stick_arm([0.74 * k, 2.9 * k, 0.04], [0.6, -0.5, -0.4], 0.7, 0.035, 'armR')
        d += stick_arm([-0.74 * k, 2.9 * k, 0.04], [-1, 0.25, -0.1], 0.7, 0.035, 'armL')
        return d

    for f in FACES:
        M[f'lumpy_{f}'] = lumpy(f)
        M[f'police_{f}'] = police(f)
        M[f'chef_{f}'] = chef(f)
        M[f'robe_{f}'] = robe(f)
        M[f'barth_{f}'] = barth(f)
