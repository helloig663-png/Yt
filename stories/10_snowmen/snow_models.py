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
        """melting: everything sags (squashed toward the ground, spread out), the snow goes wet and glassy, drips hang off him,
        a puddle spreads round the base"""
        k = 1 - 0.1 * m
        out = []
        for q in d:
            q = dict(q)
            q['pos'] = [q['pos'][0] * (1 + 0.04 * m), q['pos'][1] * k, q['pos'][2] * (1 + 0.04 * m)]
            if 'pivot' in q:
                q['pivot'] = [q['pivot'][0] * (1 + 0.04 * m), q['pivot'][1] * k, q['pivot'][2] * (1 + 0.04 * m)]
            if q.get('mat') == 'Snow':
                q['size'] = [q['size'][0] * (1 + 0.05 * m), q['size'][1] * k, q['size'][2] * (1 + 0.05 * m)]
                q['color'] = [226, 236, 248]
            out.append(q)
        for j in range(5 + 4 * m):                                              # drips hanging off the balls
            a = j * 67.0
            y = 0.9 + (j % 4) * 0.7 * k
            r = 1.1 - 0.12 * (j % 4)
            out.append(P('Cone', [0.3 + 0.1 * m, 0.14, 0.14], [math.cos(math.radians(a)) * r, y, math.sin(math.radians(a)) * r], [200, 228, 250], 'Ice', rot=[0, 0, -90], sides=6))
        R0 = 1.4 + 0.5 * m                                                      # the puddle: overlapping wet patches, not one disc
        for j in range(6):
            a = j * 60 + 20
            rr = R0 * (0.7 + 0.25 * ((j * 7) % 3) / 2)
            out.append(P('Lathe', [rr * 1.6, 0.03, rr * 1.2], [math.cos(math.radians(a)) * R0 * 0.55, 0.015 + 0.002 * j, math.sin(math.radians(a)) * R0 * 0.5],
                         [120, 160, 205], 'WetGloss', rot=[0, a, 0], profile=[[0, -0.5], [0.5, -0.5], [0.44, 0.5], [0, 0.5]]))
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
        for s in (-1, 1):                                                       # fluffy slippers left on the snow in front (toes out)
            x, z = s * 0.62, -1.56
            d.append(P('Ball', [0.5, 0.12, 0.98], [x, 0.06, z], [200, 110, 140], 'Fabric', rot=[0, s * 12, 0]))      # sole
            d.append(P('Ball', [0.5, 0.36, 0.62], [x - s * 0.03, 0.18, z - 0.16], PINK, 'Fabric', rot=[0, s * 12, 0]))   # the toe cap
            d.append(P('Torus', [0.5, 0.42, 0.5], [x + s * 0.04, 0.24, z + 0.2], [252, 220, 232], 'Fabric', rot=[90, s * 12, 0], tube=0.16))   # fur trim round the opening
            d.append(P('Ball', [0.22, 0.2, 0.22], [x - s * 0.05, 0.38, z - 0.3], [252, 220, 232], 'Fabric'))   # pompom on the toe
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

    for f in ('sad', 'smile', 'neutral', 'shock'):
        M[f'lumpy_melt1_{f}'] = lumpy(f, 1)
        M[f'lumpy_melt2_{f}'] = lumpy(f, 2)
    M['stick_arm'] = [dict(q, tag=None) for q in stick_arm([0, 0.1, 0], [1, 0.02, 0.1], 1.7, 0.07, 'x')]   # Lumpy's arm, fallen on the snow
    for q in M['stick_arm']:
        q.pop('tag', None); q.pop('pivot', None)

    # ------------------------------------------------------------------ hand props and street props
    W, WD = [250, 250, 250], [150, 104, 62]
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
               P('Ball', [0.14, 0.14, 0.14], [x, 0.74, 0], [214, 40, 48], 'Shiny')]   # a cherry on top
    M['snow_cakes'] = sc
    M['spoon'] = [P('Cylinder', [1.4, 0.1, 0.1], [0, 0.7, 0], WD, 'Wood', rot=[0, 0, 90]), P('Ball', [0.34, 0.5, 0.14], [0, 1.5, 0], WD, 'Wood')]
    # sleds: a wooden sled with red runners and a rope, a blue plastic saucer
    sl = [P('Block', [1.6, 0.12, 3.4], [0, 0.6, 0], WD, 'WoodPlanks')]
    for x in (-0.6, 0.6):
        sl += [P('Block', [0.12, 0.1, 3.2], [x, 0.12, 0.1], [200, 30, 36], 'Metal'), P('Torus', [0.8, 0.8, 0.8], [x, 0.5, -1.55], [200, 30, 36], 'Metal', rot=[0, 90, 0], tube=0.07, arc=180),
               P('Block', [0.1, 0.5, 0.1], [x, 0.36, 0.9], [200, 30, 36], 'Metal'), P('Block', [0.1, 0.5, 0.1], [x, 0.36, -0.6], [200, 30, 36], 'Metal')]
    sl += [P('Torus', [1.2, 1.2, 1.2], [0, 0.62, -2.1], [214, 190, 140], 'Fabric', rot=[90, 0, 0], tube=0.04, arc=200)]
    M['sled'] = sl
    M['saucer'] = [P('Lathe', [2.6, 0.5, 2.6], [0, 0.25, 0], [60, 140, 230], 'Shiny', profile=[[0, -0.5], [0.4, -0.45], [0.5, 0.2], [0.48, 0.5], [0.4, 0.1], [0, 0.0]]),
                   P('Block', [0.5, 0.1, 0.2], [0.9, 0.5, 0], [30, 30, 34], rot=[0, 0, 20]), P('Block', [0.5, 0.1, 0.2], [-0.9, 0.5, 0], [30, 30, 34], rot=[0, 0, -20])]
    M['snowball'] = [P('Ball', [0.55, 0.52, 0.55], [0, 0, 0], SNOW, 'Snow')]
    M['snowball_pile'] = [P('Ball', [0.6, 0.56, 0.6], [math.cos(j * 2.4) * 0.4 * (j % 3), 0.28 + (0.42 if j > 5 else 0), math.sin(j * 2.4) * 0.4 * (j % 3)], SNOW, 'Snow') for j in range(8)]
    # Tess's red wagon: a steel bed, four wheels, a long handle (origin = the bed's middle on the ground, the handle points -Z)
    wg = [P('Block', [2.4, 0.9, 4.0], [0, 1.25, 0], [210, 36, 40], 'Shiny'), P('Block', [2.2, 0.7, 3.8], [0, 1.4, 0], [150, 24, 28])]
    for x in (-1.2, 1.2):
        for z in (-1.4, 1.4):
            wg += [P('Cylinder', [0.3, 1.1, 1.1], [x * 1.08, 0.55, z], [30, 30, 34], rot=[0, 0, 0]), P('Cylinder', [0.32, 0.5, 0.5], [x * 1.1, 0.55, z], [220, 220, 226], 'Metal')]
    wg += [P('Block', [0.12, 0.12, 2.6], [0, 1.0, -3.2], [60, 60, 66], 'Metal', rot=[-24, 0, 0]), P('Cylinder', [0.8, 0.16, 0.16], [0, 1.55, -4.4], [30, 30, 34])]
    wg += [P('Block', [2.3, 0.3, 0.06], [0, 1.25, -2.03], W, text={'text': 'RADIO FLYER', 'color': [250, 250, 250], 'bg': [210, 36, 40], 'size': 200})] if False else []
    M['wagon'] = wg
    # three freezers in boxes on a hand truck (the last shot): brown boxes with FREEZER on them and a snowflake
    fb = []
    for j, (x, z, h) in enumerate(((-2.6, 0, 4.4), (0.2, 0.3, 4.4), (3.0, -0.2, 4.4))):
        fb += [P('Block', [2.6, h, 2.4], [x, h / 2, z], [190, 150, 104], 'Cardboard', rot=[0, (j - 1) * 6, 0]),
               P('Block', [2.0, 0.7, 0.02], [x, h * 0.62, z - 1.22], [190, 150, 104], rot=[0, (j - 1) * 6, 0], text={'text': 'FREEZER', 'color': [30, 60, 140], 'bg': [190, 150, 104]}),
               P('Block', [2.62, 0.2, 2.42], [x, h * 0.9, z], [214, 180, 120], 'Cardboard', rot=[0, (j - 1) * 6, 0])]
    M['freezer_boxes'] = fb
    # playing cards: a fanned hand (held) and a little deck + a few cards on the table
    M['cards_hand'] = [P('Block', [0.36, 0.5, 0.01], [0.1 * (j - 2), 0.25, -0.01 * j], [250, 250, 250], rot=[0, 0, (j - 2) * 14],
                         text={'text': 'AKQJ9'[j], 'color': [200, 30, 30] if j % 2 else [20, 20, 24], 'bg': [250, 250, 250], 'size': 300}) for j in range(5)]
    M['cards_table'] = [P('Block', [0.5, 0.2, 0.7], [0, 0.1, 0], [40, 60, 160])] + [P('Block', [0.5, 0.01, 0.7], [0.7 * math.cos(j), 0.01, 0.7 * math.sin(j)], [250, 250, 250], rot=[0, j * 40, 0]) for j in range(4)]
    # Mom's cocoa mug (origin = the bottom), marshmallows on top
    M['mug'] = [P('Lathe', [0.7, 0.8, 0.7], [0, 0.4, 0], [200, 50, 60], 'Shiny', profile=[[0, -0.5], [0.46, -0.5], [0.5, 0.5], [0.44, 0.5], [0.4, -0.4], [0, -0.4]]),
                P('Torus', [0.4, 0.4, 0.4], [0.4, 0.42, 0], [200, 50, 60], 'Shiny', tube=0.14),
                P('Cylinder', [0.02, 0.6, 0.6], [0, 0.72, 0], [110, 64, 40], rot=[0, 0, 90])] + \
               [P('Block', [0.14, 0.12, 0.14], [0.12 * math.cos(j * 2.1), 0.76, 0.12 * math.sin(j * 2.1)], [250, 246, 240], rot=[0, j * 30, 0]) for j in range(4)]
    # a snow shovel leaning on things; the water trail Lumpy leaves across the street (pieces of wet track)
    M['shovel'] = [P('Cylinder', [4.0, 0.16, 0.16], [0, 2.4, 0], WD, 'Wood', rot=[0, 0, 90]), P('Block', [1.8, 1.4, 0.1], [0, 0.7, -0.05], [60, 120, 200], 'Shiny', rot=[-14, 0, 0]),
                   P('Block', [0.8, 0.14, 0.14], [0, 4.4, 0], [30, 30, 34])]
    M['water_trail'] = [P('Lathe', [1.6 + 0.4 * math.sin(j * 1.7), 0.03, 1.2], [0.25 * math.sin(j * 2.3), 0.015, -j * 1.5], [130, 170, 214], 'WetGloss',
                          profile=[[0, -0.5], [0.5, -0.5], [0.46, 0.5], [0, 0.5]]) for j in range(8)]

    for f in FACES:
        M[f'lumpy_{f}'] = lumpy(f)
        M[f'police_{f}'] = police(f)
        M[f'chef_{f}'] = chef(f)
        M[f'robe_{f}'] = robe(f)
        M[f'barth_{f}'] = barth(f)
