"""Story 18 "Kind Flowers" cast -> cast_actors.json + sheet item lists.   python3 stories/18_kind_flowers/cast.py
Everybody has day clothes and pajamas (the last morning: "the whole town was outside in pajamas"). Mr Moss: the dark coat is closed until we know him; its lining and his shirt are full of flowers."""
import copy
import json
import os
import sys

sys.path[:0] = ['tools', 'stories/16_feelings_soup', 'stories/17_one_hug']
from layers import *  # noqa: E402
from layers import _p  # noqa: E402
import cast as c16  # noqa: E402
from cast import POLKA, STRIPE, sc, shoes, tor  # noqa: E402

D = 'stories/18_kind_flowers'; ren = json.load(open('shared/characters.json'))['ren']; IMG = f'/{D}/assets/shirts/'
WHITE, SILVER, GOLD, DARK = [250, 250, 248], [206, 210, 218], [236, 190, 72], [40, 38, 40]
c17 = json.load(open('stories/17_one_hug/cast_actors.json'))


def printed(name, sleeve=None, l=0.8, cuff=None, neck=None, front=None):
    """a shirt with a picture all over it, printed sleeves"""
    c = cuff or WHITE; out = coat(neck or c, length=1.98, open_w=0.0) + [_p('torso', [2.03, 2.05, 1.186], [0, 0.074, 0], c=WHITE, img=IMG + name + '.png', solid=True), ring('torso', neck or c, 1.07, h=0.07, grow=-0.9, w=2.0, d=1.62)] + sleeves(c, l, cuff=c, cuff_h=0.12)
    return out + [_p(a, [1.216, l - 0.11, 1.216], [0, 1.048 - (l - 0.11) / 2, 0], c=WHITE, img=IMG + sleeve + '.png', solid=True) for a in ('rarm', 'larm') if sleeve]


def slippers(c, kind='fluff', c2=None):
    """warm things on bare morning feet. fluff | bunny | duck | bear"""
    out = []
    for leg in ('rleg', 'lleg'):
        out += [_p(leg, [1.24, 0.5, 1.5], [0, -0.78, -0.16], c=c, shape='ball'), _p(leg, [1.12, 0.12, 1.34], [0, -0.955, -0.14], c=c2 or [v * 0.8 for v in c])] + ([_p(leg, [0.34 - 0.05 * abs(k), 0.2, 0.24], [0.2 * k, -0.57 - 0.03 * abs(k), -0.44 + 0.05 * abs(k)], c=[min(255, v + 10) for v in c], shape='ball') for k in (-2, -1, 0, 1, 2)] if kind == 'fluff' else [])
        if kind in ('bunny', 'bear', 'duck'):
            out += [_p(leg, [0.1, 0.12, 0.08], [s * 0.2, -0.66, -0.84], c=DARK, shape='ball') for s in (-1, 1)]
        if kind == 'bunny':
            out += [_p(leg, [0.24, 0.66, 0.16], [s * 0.22, -0.34, -0.36], rot=[-24, 0, -s * 12], c=c, shape='ball') for s in (-1, 1)] + [_p(leg, [0.12, 0.44, 0.06], [s * 0.225, -0.36, -0.44], rot=[-24, 0, -s * 12], c=[250, 170, 186], shape='ball') for s in (-1, 1)] + [_p(leg, [0.13, 0.09, 0.08], [0, -0.74, -0.89], c=[240, 120, 146], shape='ball')]
        if kind == 'bear':
            out += [_p(leg, [0.28, 0.28, 0.16], [s * 0.32, -0.54, -0.42], c=c, shape='ball') for s in (-1, 1)] + [_p(leg, [0.4, 0.26, 0.16], [0, -0.78, -0.86], c=c2 or WHITE, shape='ball'), _p(leg, [0.13, 0.09, 0.07], [0, -0.73, -0.945], c=DARK, shape='ball')]
        if kind == 'duck':
            out += [_p(leg, [0.46, 0.14, 0.34], [0, -0.78, -0.95], c=[250, 140, 40], shape='ball'), _p(leg, [0.14, 0.24, 0.14], [0, -0.5, -0.5], rot=[20, 0, 0], c=c, shape='ball')]
    return out


def pj(name, trim, l=1.7, piping=None, collar=True, pocket=None):
    """pajamas: printed top with long sleeves, a turned-down collar, big buttons, printed trousers"""
    P = piping or [round(v * 0.72) for v in trim]
    return printed(name, name + '_sleeve', l, trim) + ([*flat_collar(trim)] if collar else []) + buttons(P, 0.0, [0.45, 0.02, -0.42], z=-0.62, size=0.14) + [_p('torso', [0.05, 1.9, 0.03], [0.14, -0.03, -0.606], c=P)] \
        + [_p(leg, [1.09, 1.58, 1.09], [0, 0.2, 0], c=WHITE, img=IMG + name + '_leg.png', solid=True) for leg in ('rleg', 'lleg')] + [ring(leg, trim, -0.6, h=0.12, grow=0.12) for leg in ('rleg', 'lleg')]


person = lambda name, role, skin, style, hair, hc, layers, face='smile', scale=1.0, spread=0.1, **kw: {"name": name, "role": role, "skin": list(skin), "faceStyle": style, "face": face, "hair": hair, "hairColor": list(hc), "shirt": {"style": "none"}, "pants": {"style": "none"}, "num": None, "layers": layers, "armSpread": spread, "scale": scale, **kw}
legs = lambda c: [ring(leg, c, 0.03, h=1.9, grow=0.06) for leg in ('rleg', 'lleg')]
boots = lambda c, sole, h=0.86: [ring(leg, c, -1 + h / 2 + 0.04, h=h, grow=0.14) for leg in ('rleg', 'lleg')] + [ring(leg, [min(255, v + 26) for v in c], -1 + h, h=0.12, grow=0.18) for leg in ('rleg', 'lleg')] + [_p(leg, [1.16, 0.44, 0.34], [0, -0.74, -0.66], c=c, shape='ball') for leg in ('rleg', 'lleg')] + [_p(leg, [1.2, 0.1, 1.44], [0, -0.965, -0.12], c=sole) for leg in ('rleg', 'lleg')]

# ---- MR MOSS: the man at the end of the street
CO, CO_D, CO_L, GUM = [54, 62, 54], [40, 46, 42], [78, 88, 74], [70, 84, 62]
hem = lambda c, op=0.1, img=None: [_p('hips', [0.94, 1.47, 0.1], [s * (0.57 + op), -0.73, -0.672], rot=[-4, s * -op * 40, s * 3], c=c) for s in (-1, 1)] + [_p('hips', [0.1, 1.5, 1.2], [s * 1.12, -0.72, 0], rot=[0, 0, s * 4], c=c) for s in (-1, 1)] + [_p('hips', [1.04, 1.5, 0.1], [s * 0.53, -0.72, 0.69], rot=[4, 0, s * 2], c=c) for s in (-1, 1)]


def moss(kind='day'):
    """day: buttoned up to the chin. sick: no coat, no hat, a flowered shirt, a red nose. well: coat open, the lining full of flowers"""
    skin = [226, 176, 146]; TR = [86, 76, 66]; MUD = [96, 70, 48]
    L = legs(TR) + boots(GUM, [52, 50, 44])
    if kind == 'day':
        L += coat(CO, length=2.0, open_w=0.0) + [_p('torso', [2.06, 2.0, 1.22], [0, 0.03, 0], c=CO)] + sleeves(CO, 1.74, cuff=CO_D, cuff_h=0.26) + hem(CO) + [_p('torso', [0.06, 1.9, 0.04], [0.3, 0.03, -0.625], c=CO_D)] + [_p('torso', [0.17, 0.17, 0.07], [x, y, -0.65], c=[150, 118, 70], shape='ball') for x in (0.12, 0.5) for y in (0.5, 0.0, -0.5)]
        L += [_p('torso', [0.9, 0.5, 0.12], [s * 0.42, 1.1, -0.5], rot=[-14, s * 24, s * -10], c=CO_D) for s in (-1, 1)] + [_p('torso', [1.7, 0.6, 0.12], [0, 1.16, 0.52], rot=[10, 0, 0], c=CO_D)] + [_p('torso', [0.12, 0.5, 0.94], [s * 0.885, 1.15, 0.01], rot=[0, 0, s * -8], c=CO_D) for s in (-1, 1)]      # the collar is up
        L += [_p('torso', [2.1, 0.22, 1.26], [0, -0.78, 0], c=[72, 52, 38]), _p('torso', [0.36, 0.32, 0.08], [0.1, -0.78, -0.66], c=[150, 140, 120], shiny=True)]
    elif kind == 'well':
        L += [q for q in printed('moss', None, 1.5, [244, 236, 214]) if q['on'] == 'torso'] + buttons([150, 90, 60], 0.0, [0.5, 0.1, -0.3], z=-0.62, size=0.12)
        L += [_p('torso', [0.62, 2.02, 0.09], [s * 0.74, 0.02, -0.68], rot=[0, s * 9, 0], c=CO) for s in (-1, 1)] + [_p('torso', [0.3, 1.96, 0.05], [s * 0.45, 0.02, -0.7], rot=[0, s * 26, 0], c=WHITE, img=IMG + 'moss_lining.png', solid=True) for s in (-1, 1)] + [_p('torso', [0.12, 2.04, 1.3], [s * 1.06, 0.02, 0], c=CO) for s in (-1, 1)] + [_p('torso', [2.2, 2.04, 0.1], [0, 0.02, 0.66], c=CO)] + sleeves(CO, 1.74, cuff=CO_D, cuff_h=0.26) + hem(CO, 0.24)
        L += [_p('torso', [0.44, 0.7, 0.07], [s * 0.62, 0.66, -0.75], rot=[0, s * 9, s * 12], c=CO_L) for s in (-1, 1)] + [_p('torso', [1.6, 0.4, 0.12], [0, 1.12, 0.5], rot=[10, 0, 0], c=CO_L)]
    else:
        L += printed('moss', 'moss_sleeve', 1.5, [244, 236, 214]) + flat_collar([244, 236, 214]) + buttons([150, 90, 60], 0.0, [0.5, 0.1, -0.3, -0.66], z=-0.62, size=0.12) + [_p('torso', [0.16, 1.9, 0.05], [s * 0.62, 0.02, -0.64], rot=[0, 0, s * -3], c=[120, 78, 50]) for s in (-1, 1)] + [_p('torso', [0.16, 1.9, 0.05], [s * 0.5, 0.02, 0.64], rot=[0, 0, s * 6], c=[120, 78, 50]) for s in (-1, 1)] + [_p('torso', [0.17, 0.06, 1.34], [s * 0.62, 1.09, 0], c=[120, 78, 50]) for s in (-1, 1)]
    if kind != 'sick':
        L += [_p('hips', [0.46, 0.44, 0.04], [0.56, -0.95, -0.73], rot=[-4, 0, 8], c=[104, 92, 66]), _p('larm', [0.5, 0.44, 0.04], [0.12, 0.1, -0.605], rot=[0, 0, -9], c=[112, 76, 52]), _p('rarm', [0.04, 0.4, 0.44], [0.61, 0.24, 0.05], rot=[8, 0, 0], c=[104, 92, 66])]      # patches: the coat is older than Ren
        L += [_p(a, [1.07, 0.34, 1.07], [0, -0.84, 0], c=[150, 122, 84]) for a in ('rarm', 'larm')] + [_p(a, [0.5, 0.26, 0.04], [0.1, -0.84, -0.55], c=MUD) for a in ('rarm', 'larm')]                                                                     # gardening gloves with earth on them: a clue
    L += [_p(leg, [0.3, 0.22, 0.05], [x, -0.42 + 0.1 * x, -0.66], c=MUD, shape='ball') for leg, x in (('rleg', -0.2), ('lleg', 0.24), ('lleg', -0.1))]
    return person('Mr Moss', "the man at the end of the street; nothing ever grows behind him", skin, 'moss18s' if kind == 'sick' else 'moss18', {'sick': 'moss_bare', 'well': 'moss_kind'}.get(kind, 'moss_hat'), [150, 148, 142], L, {'day': 'angry', 'sick': 'sad', 'well': 'happy'}[kind], 1.12, 0.12)


# ---- MRS BELL: the baker; a whole garden behind her, and she knows it
def bell(pajamas=False):
    sk = [250, 214, 192]; PK = [244, 120, 150]
    if pajamas: L = pj('bell_pj', [250, 236, 240], piping=PK) + slippers([250, 190, 210], 'fluff')
    else:
        L = round_skirt([250, 232, 214], length=1.3, top=0.03, waist=(2.24, 1.5), hem=(2.96, 2.1), hem_c=PK) + printed('bell', 'bell_sleeve', 0.66, PK) + [_p('torso', [1.5, 1.1, 0.05], [0, -0.26, -0.625], c=WHITE), _p('torso', [1.05, 1.05, 0.02], [0, -0.22, -0.662], c=WHITE, img=IMG + 'bell_apron.png', noShadow=True), _p('hips', [1.8, 1.16, 0.06], [0, -0.56, -0.86], rot=[13, 0, 0], c=WHITE)]
        L += [_p('hips', [0.28, 0.16, 0.08], [0.3 * k, -1.1, -1.02], rot=[13, 0, 0], c=PK, shape='ball') for k in (-3, -2, -1, 0, 1, 2, 3)] + [_p('torso', [0.14, 1.2, 0.05], [s * 0.6, 0.62, -0.64], rot=[0, 0, s * 6], c=WHITE) for s in (-1, 1)] + [_p('torso', [2.1, 0.16, 1.28], [0, -0.82, 0], c=PK), _p('torso', [0.5, 0.36, 0.12], [-0.28, -0.8, 0.68], c=PK, shape='ball'), _p('torso', [0.5, 0.36, 0.12], [0.28, -0.8, 0.68], c=PK, shape='ball')]
        L += [ring(leg, WHITE, -0.5, h=0.5, grow=0.0) for leg in ('rleg', 'lleg')] + shoes([206, 60, 90], WHITE, h=0.3)
    L += [_p('head', [0.12, 0.14, 0.12], [s * 0.64, -0.14, -0.08], c=[214, 34, 52], shape='ball', shiny=True) for s in (-1, 1)]
    return person('Mrs Bell', "the baker; she leaves a whole garden on her way to work", sk, 'bell18', 'bell_swirl', [238, 168, 96], L, 'happy', 1.0, 0.16)


def teach(pajamas=False):
    sk = [122, 80, 56]
    L = pj('teach_pj', [236, 242, 250], piping=[60, 100, 160]) + slippers([252, 222, 90], 'duck') if pajamas else legs([76, 92, 132]) + printed('teach', 'teach_sleeve', 1.7, [200, 70, 60]) + flat_collar([236, 242, 250]) + bowtie([60, 120, 190]) + shoes([110, 72, 46], [70, 46, 32], h=0.32, lace=[240, 220, 180])
    return person('The teacher', "needs a lawn mower to get home; counts the flowers every Friday", sk, 'teach18', 'teach_afro', [38, 28, 26], L, 'happy', 1.06, 0.1)


def tim(pajamas=False):
    sk = [252, 218, 194]
    L = pj('tim_pj', [90, 104, 170], piping=[250, 180, 90]) + slippers([244, 150, 60], 'bear') if pajamas else printed('tim', 'tim_sleeve', 0.8, [244, 150, 60]) + [ring(leg, [96, 86, 72], 0.5, h=0.98, grow=0.1) for leg in ('rleg', 'lleg')] + [_p(leg, [0.5, 0.46, 0.06], [s * 0.34, 0.42, -0.58], c=[80, 72, 60]) for leg, s in (('rleg', 1), ('lleg', -1))] + [ring(leg, WHITE, -0.44, h=0.3, grow=0.02) for leg in ('rleg', 'lleg')] + shoes([60, 130, 190], WHITE, h=0.34, lace=WHITE) + [_p('lleg', [0.36, 0.14, 0.03], [0, -0.14, -0.515], rot=[0, 0, 18], c=[236, 190, 150])]
    return person('Tim', "Ren's friend; he is sure Mr Moss steals cats", sk, 'tim18', 'tim_cap', [206, 84, 40], L, 'happy', 0.86, 0.1)


# ---- neighbours: a day look and a morning look each
def gran(p=False): return person('Mrs Plum', 'a neighbour', [214, 166, 132], 'gran18', 'curlers_scarf' if p else 'perm_daisy', [226, 224, 230], (pj('gran_pj', [236, 222, 246], piping=[150, 110, 190]) + slippers([196, 170, 226], 'bunny')) if p else round_skirt([72, 84, 116], length=1.2, top=0.03, waist=(2.2, 1.4), hem=(2.7, 1.9)) + printed('gran', 'gran_sleeve', 1.2, [250, 226, 200]) + necklace([250, 246, 236], n=11, r=0.42, z=-0.62, bead=0.12) + [ring(leg, [214, 186, 160], -0.5, h=0.5, grow=0.0) for leg in ('rleg', 'lleg')] + shoes([120, 60, 70], [60, 36, 40]), 'happy', 0.92, 0.14)
def mail(p=False): return person('The mailman', 'a neighbour', [196, 142, 104], 'mail18', 'mail_cap', [60, 40, 32], (pj('mail_pj', [250, 240, 214], piping=[200, 80, 60]) + slippers([90, 130, 190], 'fluff')) if p else legs([56, 72, 110]) + coat([92, 130, 186], length=1.98, open_w=0.0) + [_p('torso', [2.04, 2.0, 1.19], [0, 0.04, 0], c=[92, 130, 186])] + sleeves([92, 130, 186], 0.84, cuff=[56, 72, 110]) + flat_collar([120, 156, 206]) + buttons([240, 210, 120], 0.0, [0.45, 0.0, -0.45], z=-0.62, size=0.12) + strap_bag([120, 78, 50], [150, 98, 60], [130, 84, 52]) + shoes([46, 42, 48], [30, 28, 30]), 'smile', 1.02, 0.12, **({'hatColor': [56, 72, 110]}))
def big(p=False): return person('Big Joe', 'a neighbour', [246, 204, 178], 'big18', 'quiff_beard', [150, 82, 44], (pj('big_pj', [176, 116, 66], piping=[110, 66, 36]) + slippers([150, 98, 60], 'bear', [236, 200, 150])) if p else legs([64, 86, 128]) + printed('big', 'big_sleeve', 1.66, [160, 46, 44]) + [_p('torso', [0.24, 1.3, 0.06], [s * 0.6, 0.4, -0.64], c=[64, 86, 128]) for s in (-1, 1)] + [_p('torso', [1.5, 1.0, 0.06], [0, -0.5, -0.635], c=[64, 86, 128])] + shoes([150, 104, 60], [70, 50, 36], h=0.4, lace=[230, 200, 140]), 'smile', 1.16, 0.16)
def jog(p=False): return person('Nina', 'a neighbour', [150, 102, 72], 'jog18', 'sleepmask_pony' if p else 'crimp_pony', [40, 28, 34], (pj('jog_pj', [150, 130, 220], piping=[250, 214, 110]) + slippers([250, 250, 250], 'bunny')) if p else legs([40, 46, 62]) + [ring(leg, [250, 120, 110], 0.0, h=0.1, grow=0.09) for leg in ('rleg', 'lleg')] + printed('jog', 'jog_sleeve', 0.76, [250, 120, 110]) + shoes([250, 210, 90], WHITE, h=0.36, lace=[250, 120, 110]), 'happy', 0.97, 0.1, hatColor=[150, 130, 220])
def cap(p=True): return person('Mr Otto', 'a neighbour', [240, 198, 170], 'otto18', 'nightcap', [120, 110, 104], pj('cap_pj', [250, 250, 250], piping=[90, 136, 200]) + slippers([90, 136, 200], 'fluff'), 'smile', 1.0, 0.1, hatColor=[90, 136, 200])
def dino():
    G, L1 = [104, 184, 110], [206, 236, 160]
    L = coat(G, length=2.0, open_w=0.0) + [_p('torso', [2.06, 2.02, 1.22], [0, 0.03, 0], c=G), _p('torso', [1.2, 1.6, 0.05], [0, -0.12, -0.63], c=L1)] + [_p('torso', [1.1, 0.05, 0.03], [0, 0.4 - 0.3 * k, -0.665], c=[170, 206, 130]) for k in range(5)] + sleeves(G, 1.8, cuff=L1, cuff_h=0.14) + [ring(leg, G, 0.1, h=1.78, grow=0.1) for leg in ('rleg', 'lleg')] + slippers(G, 'plain') + [_p(leg, [0.18, 0.16, 0.22], [0.3 * k, -0.84, -0.86], c=WHITE, shape='ball') for leg in ('rleg', 'lleg') for k in (-1, 0, 1)]
    L += [_p('torso', [0.14, 0.44, 0.44], [0, 0.8 - 0.5 * k, 0.74], rot=[45, 0, 0], c=[240, 130, 60]) for k in range(4)] + [_p('hips', [0.9, 0.9, 1.3], [0, -0.3, 1.0], rot=[-24, 0, 0], c=G, shape='ball'), _p('hips', [0.56, 0.56, 1.1], [0, -0.5, 1.7], rot=[-10, 0, 0], c=G, shape='ball')] + [_p('head', [1.46, 1.2, 1.3], [0, 0.26, 0.2], c=G, shape='ball'), _p('head', [1.3, 0.34, 0.5], [0, 0.72, -0.46], c=G, shape='ball')] + [_p('head', [0.12, 0.34, 0.34], [0, 0.86 - 0.3 * k, 0.5 + 0.22 * k], rot=[45, 0, 0], c=[240, 130, 60]) for k in range(3)] + [_p('head', [0.3, 0.3, 0.2], [s * 0.34, 0.92, -0.5], c=WHITE, shape='ball') for s in (-1, 1)] + [_p('head', [0.14, 0.18, 0.08], [s * 0.34, 0.92, -0.6], c=DARK, shape='ball') for s in (-1, 1)]
    return person('The dino kid', 'a neighbour', [246, 206, 176], 'dino18', 'bald', [120, 80, 50], L, 'laugh', 0.66, 0.16)


ren_slip = copy.deepcopy(ren); ren_slip['layers'] = ren_slip.get('layers', []) + [{'on': leg, 'shape': 'mesh', 'ref': 'shark18' + leg[0], 'refI': k, 'size': [1, 1, 1], 'pos': [0, -0.012 if leg == 'rleg' else -0.019, 0], 'c': c, 'baked': 'cloth' if k not in (3, 4, 5, 7, 9) else None} for leg in ('rleg', 'lleg') for k, c in enumerate(([74, 128, 178], [240, 245, 250], [206, 62, 82], [255, 255, 250], [255, 255, 255], [22, 26, 34], [58, 104, 150], [255, 255, 255], [66, 104, 150], [250, 252, 255]))]      # sharks (shark_shoe.py); ren_slip['name'] = 'Ren in his slippers'
MAIN = {'ren': ren, 'ren_slip': ren_slip, 'moss': moss(), 'moss_night': {**moss(), 'hair': 'moss_kind', 'face': 'smile'}, 'moss_sick': moss('sick'), 'moss_well': moss('well')}
MORE = {'bell': bell(), 'bell_pj': bell(True), 'teach': teach(), 'teach_pj': teach(True), 'tim': tim(), 'tim_pj': tim(True)}
TOWN = {'gran': gran(), 'gran_pj': gran(True), 'mail': mail(), 'mail_pj': mail(True), 'big': big(), 'big_pj': big(True), 'jog': jog(), 'jog_pj': jog(True), 'otto_pj': cap(), 'dino_pj': dino()}
KID = {k: copy.deepcopy(c17[k]) for k in ('ida', 'omar', 'zuri', 'finn', 'mei', 'jonah')}      # the classmates of the other stories
A = {**MAIN, **MORE, **TOWN, **KID}
for spec in A.values():                                                            # never flush with the leg's top, the other leg, or the body's lower edge
    spec['layers'] = copy.deepcopy(spec.get('layers', []))
    for q in spec['layers']:
        if q['on'] in ('rleg', 'lleg') and q.get('shape') == 'block':
            if abs(q['pos'][1] + q['size'][1] / 2 - 1) < 0.02: q['size'][1] -= 0.03; q['pos'][1] -= 0.015
            if q['on'] == 'lleg': low = q['pos'][1] - q['size'][1] / 2 < -0.985; q['pos'] = [q['pos'][0], q['pos'][1] + (-0.008 if low else 0.012), q['pos'][2] - 0.008]
        if q['on'] == 'torso' and q.get('shape') == 'block' and 'rot' not in q and abs(q['pos'][1] - q['size'][1] / 2 + 1) < 0.004: q['size'][1] -= 0.02; q['pos'][1] += 0.01
        q['size'], q['pos'] = [round(v, 4) for v in q['size']], [round(v, 4) for v in q['pos']]
if __name__ == '__main__':
    json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1); W4 = ["front", "3/4", "side", "back"]
    LAB = {'ren': 'REN', 'moss': 'MR MOSS', 'moss_sick': 'MR MOSS, ILL AT HOME', 'moss_well': 'MR MOSS AT THE END', 'bell_pj': 'MRS BELL IN PAJAMAS', 'teach_pj': 'THE TEACHER IN PAJAMAS', 'tim_pj': 'TIM IN PAJAMAS', **{k: '' for k in TOWN}}
    it = lambda k, views=("front",), **kw: {"label": LAB.get(k) or A[k]['name'].upper(), "actor": A[k], "face": A[k].get('face', 'smile'), "views": list(views), **kw}; H = lambda k: 6.9 * max(0.95, A[k].get('scale', 1)) + 0.5; J = lambda name, items: json.dump(items, open(f'{D}/sheets/{name}_items.json', 'w'))
    J('main', [it(k, h=H(k)) for k in MAIN if k != 'moss_night']); J('more', [it(k, h=H(k)) for k in MORE]); J('town', [it(k, h=H(k)) for k in TOWN]); J('body1', [it('moss', W4, h=8.0), it('moss_well', W4, h=8.0)]); J('body2', [it('bell', W4, h=7.6), it('teach', W4, h=7.4), it('tim', W4, h=6.4)])
    J('heads', [it(k, W4, h=3.6, y=3.744 * A[k]['scale'] - 0.25) for k in ('moss', 'moss_sick', 'moss_well')])
    json.dump([[A[k]['name'], A[k].get('faceStyle', 'classic'), A[k].get('headColor') or A[k]['skin']] for k in ('ren', 'moss', 'moss_sick', 'bell', 'teach', 'tim', 'gran', 'mail', 'big', 'jog', 'otto_pj', 'dino_pj')], open(f'{D}/sheets/faces_rows.json', 'w')); print('cast:', ', '.join(f"{k} {len(v.get('layers', []))}" for k, v in A.items()))
