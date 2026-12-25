"""Series 117 Part 3 props (added to shared/models.json by tools/gen_models.py). y up, front = -Z.
  hunter_bow     black twisted wood with horn tips and ember cracks (grip at the origin, string toward +Z); BOW_GRIP like Part 1's bow
  hunter_bow_drawn  the same with the string pulled back to z 2.35 and an arrow on it
  eye_card / eye_cards   a lavender card with an eye (Enigmata design) / a fan of four (origin = where the hand holds it)      eni_doll   a rag doll in the eye hood
  sky_sovereign   the Destruction Sovereign of Parts 1-2 as a prop (hem at y 0, 60 tall, faces -Z, no fog)
  hunter_arrow   dark shaft, a barbed head with a burning edge, glowing vanes (tip at -Z)"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

EMBER, BLACKWOOD, HORN = [255, 92, 28], [58, 46, 42], [206, 192, 164]


def add_models(M, P):
    S = lambda ref, i, c, mat='SmoothPlastic', **kw: P('Sculpt', [1, 1, 1], [0, 0, 0], c, mat, ref=ref, refI=i, **kw)

    def rod(a, b, w, c, mat='SmoothPlastic', **kw):
        """a thin straight piece from a to b in the YZ plane"""
        dy, dz = b[1] - a[1], b[2] - a[2]
        return P('Block', [w, math.hypot(dy, dz), w], [a[0], (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], c, mat, rot=[math.degrees(math.atan2(dz, dy)), 0, 0], **kw)

    def arrow(z):
        """an arrow lying along Z with its tip at z - 3.3"""
        out = [P('Block', [0.06, 0.06, 2.9], [0, 0, z - 1.45], [46, 36, 32], 'Wood'),
               P('Wedge', [0.05, 0.16, 0.5], [0, 0.08, z - 3.05], [34, 32, 34], 'Metal'), P('Wedge', [0.05, 0.16, 0.5], [0, -0.08, z - 3.05], [34, 32, 34], 'Metal', rot=[0, 0, 180]),
               P('Block', [0.022, 0.05, 0.54], [0, 0.115, z - 3.05], EMBER, 'Neon', rot=[-17.7, 0, 0]), P('Block', [0.022, 0.05, 0.54], [0, -0.115, z - 3.05], EMBER, 'Neon', rot=[17.7, 0, 0]),
               P('Block', [0.09, 0.09, 0.12], [0, 0, z - 2.74], [120, 112, 104], 'Metal')]
        for k in range(3):
            a = math.radians(120 * k + 90)
            out.append(P('Block', [0.02, 0.24, 0.5], [math.cos(a) * 0.12, math.sin(a) * 0.12, z - 0.36], EMBER, 'Neon', rot=[0, 0, 120 * k]))
        return out
    wood = [S('hunter_bow', 0, BLACKWOOD), S('hunter_bow', 1, HORN), S('hunter_bow', 2, EMBER, 'Neon')]
    M['hunter_bow'] = wood + [rod((0, -2.66, 0.66), (0, 2.66, 0.66), 0.03, [255, 170, 110], 'Neon')]
    nock = (0, 0, 2.35)
    M['hunter_bow_drawn'] = wood + [rod((0, 2.66, 0.66), nock, 0.03, [255, 170, 110], 'Neon'), rod((0, -2.66, 0.66), nock, 0.03, [255, 170, 110], 'Neon')] + arrow(2.35)
    M['hunter_arrow'] = arrow(1.6)

    # ---- long ago: the trickster's eye cards and the little one's rag doll
    def card(pos, rot, k=0):
        A = '/shared/marks/'
        return [P('Block', [0.5, 0.667, 0.016 + 0.001 * k], pos, [30, 18, 60], rot=rot, text={'text': '', 'image': A + 'eye_card.png', 'bg': None, 'res': 300}),
                P('Block', [0.499, 0.666, 0.015 + 0.001 * k], pos, [30, 18, 60], rot=rot, text={'text': '', 'image': A + 'eye_card_back.png', 'bg': None, 'res': 300, 'face': 'Back'})]
    M['eye_card'] = card([0, 0, 0], [0, 0, 0])                                    # its middle at the origin, the eye faces -Z
    fan = []
    for k, a in enumerate((-36, -12, 12, 36)):                                    # held at the bottom (origin), spread like a fan
        r = math.radians(a)
        fan += card([-math.sin(r) * 0.52, math.cos(r) * 0.52, -0.026 * k], [0, 0, a], k)
    M['eye_cards'] = fan
    D = lambda i, c, mat='Fabric': P('Sculpt', [1, 1, 1], [0, 0, 0], c, mat, ref='eni_doll', refI=i)
    M['eni_doll'] = [D(0, [104, 62, 190], 'SmoothPlastic'), D(1, [244, 238, 222], 'SmoothPlastic'), D(2, [38, 22, 74], 'SmoothPlastic'), D(3, [196, 164, 255], 'SmoothPlastic')]      # about 1.1 tall, its middle at the origin

    # ---- the Destruction Sovereign, looking down out of the red sky (the same figure as in the star sky of Parts 1-2)
    from academy_kit import sky_sovereign
    M['sky_sovereign'] = sky_sovereign()

    # ---- long ago: the seventh stone in its three states (front -Z, foot at the origin, 8 studs tall), a mark seen from far away, a god's beam
    def big(ref, pos=(0, 0, 0), rot=None, **kw):
        return P('Sculpt', [2.0, 2.0, 2.0], list(pos), [182, 174, 164], 'Slate', ref=ref, refI=0, tile=1, **({'rot': list(rot)} if rot else {}), **kw)
    eye = lambda g: P('Block', [3.0 / 0.96, 3.0 / 0.92, 0.04], [0, 5.1, -0.875], [40, 30, 60], transp=1, text={'text': '', 'image': '/shared/marks/mark_enigmata.png', 'bg': None, 'glow': g, 'res': 512})
    M['stone7'] = [big('stone7'), eye(0.75)]
    M['stone7_dead'] = [big('stone7_dead')]
    M['stone7_broken'] = [big('stone7_low'), big('stone7_top', (2.7, 0.92, -2.3), (-86, 0, 24))] + [P('Rock', [s, s * 0.7, s * 0.9], [x, s * 0.25, z], [172, 164, 154], 'Slate', seed=k + 2, rot=[0, 40 * k, 0]) for k, (x, z, s) in enumerate(((-1.6, -1.5, 0.8), (-0.7, -2.3, 0.55), (2.6, -1.0, 0.7), (0.2, -3.9, 0.6), (3.1, -3.0, 0.9), (-2.3, -0.6, 0.5)))]
    M['mark_light'] = [P('Ball', [0.46, 0.46, 0.46], [0, 0, 0], [140, 78, 255], 'Neon', nofog=True)]                 # story prop: glow {color: [84, 20, 255], i: 0, halo: 3.6}
    M['sov_beam'] = [P('Cone', [90, 11, 11], [0, 45, 0], [255, 214, 170], 'Neon', rot=[0, 0, 90], sides=24, top=0.12, transp=0.86, nofog=True), P('Cone', [90, 5.5, 5.5], [0, 45, 0], [255, 232, 200], 'Neon', rot=[0, 0, 90], sides=20, top=0.12, transp=0.80, nofog=True)]

    for path_ in ('destruction', 'hunt', 'erudition', 'preservation', 'abundance', 'harmony', 'enigmata'):      # the seven signs shining in the sky of long ago (origin = the middle, 16 across, front -Z)
        M['sky_sign_' + path_] = [P('Block', [27 / 0.96, 27 / 0.92, 0.1], [0, 0, 0.6], [20, 20, 30], transp=1, nofog=True, noShadow=True, text={'text': '', 'image': '/stories/14_series117_part3/assets/sign_shade.png', 'bg': None, 'res': 256}),       # its own patch of night, so it reads against white clouds
                                   P('Block', [16 / 0.96, 16 / 0.92, 0.1], [0, 0, 0], [20, 20, 30], transp=1, nofog=True, noShadow=True, text={'text': '', 'image': f'/shared/marks/mark_{path_}.png', 'bg': None, 'glow': 1.2, 'res': 512})]


    from p3_props import add_props
    add_props(M, P)
