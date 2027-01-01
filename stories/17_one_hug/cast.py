"""Story 17 "One Hug Keeps You Warm for a Year" cast -> cast_actors.json + sheet item lists.   python3 stories/17_one_hug/cast.py
Nobody owns a coat: T-shirts, tank tops, shorts in deep snow. Red things that matter: the mitten (Mom's, the girl's, Mr Finch's)."""
import copy
import json
import os
import sys

sys.path[:0] = ['tools', 'stories/16_feelings_soup']
from layers import *  # noqa: E402
from layers import _p  # noqa: E402
import cast as c16  # noqa: E402
from cast import KIDS, POLKA, STRIPE, sc, shoes, tor  # noqa: E402

D = 'stories/17_one_hug'
ren = json.load(open('shared/characters.json'))['ren']
WHITE, SILVER, GOLD = [250, 250, 248], [206, 210, 218], [236, 190, 72]
tee = lambda c, trim=None, l=0.86: coat(c, length=1.98, open_w=0.0) + sleeves(c, l, cuff=trim or c, cuff_h=0.12) + [ring('torso', trim or c, 1.05, h=0.07, grow=-0.92, w=2.0, d=1.6)]
boot = lambda c, sole=(150, 108, 70): [_p(leg, [1.0, 0.05, 1.0], [0, -1.012, 0], c=[176, 130, 86]) for leg in ('rleg', 'lleg')] + [sc('cobb_wear', 2, leg, c) for leg in ('rleg', 'lleg')] + [sc('cobb_wear', 3, leg, list(sole)) for leg in ('rleg', 'lleg')]
IMG = '/stories/17_one_hug/assets/shirts/'                                       # the prints: shirts.py
def printed(name, sleeve=None, l=0.8, cuff=None, neck=None, back=None):
    """a T-shirt with a picture all over it (front and back) and printed sleeves"""
    c = cuff or [250, 250, 248]; out = coat(neck or c, length=1.98, open_w=0.0) + [_p('torso', [2.03, 2.036, 1.186], [0, 0.066, 0], c=WHITE, img=IMG + name + '.png', solid=True), ring('torso', neck or c, 1.07, h=0.07, grow=-0.9, w=2.0, d=1.62)] + sleeves(c, l, cuff=c, cuff_h=0.12)
    return out + [_p(a, [1.216, l - 0.11, 1.216], [0, 1.048 - (l - 0.11) / 2, 0], c=WHITE, img=IMG + sleeve + '.png', solid=True) for a in ('rarm', 'larm') if sleeve]


shorts = lambda c, h=0.95, trim=None: [ring(leg, c, 1 - h / 2, h=h, grow=0.1) for leg in ('rleg', 'lleg')] + ([ring(leg, trim, 1 - h + 0.035, h=0.1, grow=0.13) for leg in ('rleg', 'lleg')] if trim else [])


def finch(young=False):
    skin, hc = ([236, 190, 160], [104, 68, 42]) if young else ([232, 180, 150], [168, 170, 178]); JE = [70, 92, 128]
    L = [sc('muscle17', 0, 'torso', WHITE)] + [ring('torso', [96, 62, 40], -0.9, h=0.2, grow=0.05, w=2.0, d=1.0), _p('torso', [0.36, 0.28, 0.06], [0, -0.9, -0.62], c=GOLD, shiny=True)] + boot([150, 100, 58]) + [ring(leg, [214, 190, 150], -0.12, h=0.14, grow=0.08) for leg in ('rleg', 'lleg')]
    if young:
        RED = {'color': [186, 52, 48], 'color2': [60, 34, 40], 'pattern': 'plaid'}
        L += [_p('hips', [2.2, 0.34, 1.24], [0, 0.0, 0], fabric=RED), _p('hips', [0.42, 0.5, 0.3], [0.12, -0.06, -0.72], rot=[0, 0, 8], fabric=RED), _p('hips', [0.34, 1.0, 0.1], [-0.2, -0.56, -0.74], rot=[4, 0, -7], fabric=RED), _p('hips', [0.34, 0.9, 0.1], [0.36, -0.52, -0.73], rot=[4, 0, 9], fabric=RED)]      # his checked shirt tied round the hips
    else:
        for s in (-1, 1):                                                                                                          # suspenders
            L += [_p('torso', [0.2, 1.9, 0.05], [s * 0.6, 0.02, -0.73], rot=[0, 0, s * -4], c=[70, 104, 74]), _p('torso', [0.2, 2.0, 0.05], [s * 0.5, 0.04, 0.6], rot=[0, 0, s * 7], c=[70, 104, 74]), _p('torso', [0.21, 0.06, 1.38], [s * 0.6, 1.06, -0.06], c=[70, 104, 74]), _p('torso', [0.24, 0.16, 0.05], [s * 0.66, -0.74, -0.76], c=GOLD, shiny=True)]
        L += [_p('larm', [0.02, 0.34, 0.34], [-0.505, 0.28, 0], rot=[45, 0, 0], c=[60, 100, 150]), _p('larm', [0.03, 0.1, 0.5], [-0.505, 0.28, 0], c=[60, 100, 150])]                       # an old faded tattoo
    return {"name": "The stranger" if young else "Mr Finch", "role": "found a lost little girl in a blizzard and held her until sunrise" if young else "the old man across the street; nobody has hugged him in forty years, and he never shivers", "skin": skin, "faceStyle": "fyoung17" if young else "finch17",
            "face": "smile", "hair": "finch_mane", "hairColor": hc, "shirt": {"style": "none"}, "pants": {"style": "pants", "color": JE}, "num": None, "layers": L, "armSpread": 0.12, "scale": 1.1, "warm": 5.2}   # warm: the snow melts round him (wet map)


RED = [206, 40, 48]
mom = {"name": "Mom", "role": "Ren's mom; keeps one red mitten on a nail by the front door", "skin": [226, 172, 136], "faceStyle": "mom17", "face": "smile", "hair": "mom_star", "hairColor": [58, 40, 46], "shirt": {"style": "tee", "color": [250, 196, 90]}, "pants": {"style": "pants", "color": [82, 104, 146]}, "num": None,
       "layers": printed('mom', 'mom_sleeve', 0.8, [236, 122, 34]) + [_p('hips', [2.08, 0.2, 1.12], [0, 0.03, 0], c=[120, 74, 48]), _p('hips', [0.3, 0.26, 0.06], [0, 0.03, -0.58], c=SILVER, shiny=True)]
       + [ring(leg, [130, 152, 190], -0.44, h=0.16, grow=0.07) for leg in ('rleg', 'lleg')] + shoes(WHITE, [214, 60, 60], h=0.32, lace=[214, 60, 60]) + [_p('head', [0.1, 0.1, 0.1], [s * 0.62, -0.18, -0.12], c=GOLD, shape='ball', shiny=True) for s in (-1, 1)] + [ring('larm', [200, 60, 80], -0.62, h=0.08, grow=0.03), ring('larm', [90, 170, 190], -0.74, h=0.08, grow=0.03)], "armSpread": 0.1, "scale": 1.0}
DR = POLKA([116, 170, 214], [250, 250, 250])
girl = {"name": "A little girl, forty years ago", "role": "Ren's mom at six; lost in the worst blizzard ever", "skin": [232, 180, 146], "faceStyle": "girl17", "face": "smile", "hair": "girl_star", "hairColor": [58, 40, 46], "shirt": {"style": "dress", **DR}, "pants": {"style": "none"}, "num": None,
        "layers": round_skirt(DR, length=1.0, top=0.02, waist=(2.2, 1.24), hem=(2.9, 1.9), hem_c=[250, 250, 250]) + coat(DR, length=1.98, open_w=0.0) + sleeves(DR, 0.7, cuff=WHITE, cuff_h=0.1) + [_p('torso', [1.7, 1.7, 0.014], [0, 0.02, -0.592], c=WHITE, img=IMG + 'girl_bib.png', noShadow=True)] + flat_collar(WHITE) + buttons([214, 50, 56], 0.0, [0.4, 0.05, -0.3], z=-0.61, size=0.11)
        + [ring(leg, WHITE, -0.5, h=0.5, grow=-0.0) for leg in ('rleg', 'lleg')] + shoes([206, 50, 56], [120, 30, 36], h=0.3), "armSpread": 0.12, "scale": 0.72}
SW = STRIPE([40, 60, 110], [250, 246, 236])
teach = {"name": "The teacher", "role": "swims in January, because her husband hugs like a bear", "skin": [246, 206, 184], "faceStyle": "teach17", "face": "happy", "hair": "swim_cap", "hairColor": [170, 90, 50], "shirt": {"style": "tee", **SW}, "pants": {"style": "none"}, "num": None,
         "layers": printed('teach', None, 0.8, [230, 70, 70], [230, 70, 70])[:-4] + sleeves(SW, 0.8, cuff=[230, 70, 70], cuff_h=0.12) + [ring(leg, c, y, h=h, grow=g) for leg in ('rleg', 'lleg') for c, y, h, g in (([40, 60, 110], 0.5, 0.96, 0.09), ([250, 246, 236], 0.62, 0.14, 0.11), ([250, 246, 236], 0.28, 0.14, 0.11), ([230, 70, 70], 0.0, 0.1, 0.13))] + [_p('torso', [0.5, 0.26, 0.1], [0, 0.72, -0.64], c=[230, 70, 70], shape='ball'), _p('torso', [0.2, 0.2, 0.14], [0, 0.72, -0.68], c=[250, 246, 236], shape='ball')], "armSpread": 0.1, "scale": 0.98, "wet": 0.9}
bear = {"name": "Her husband", "role": "hugs like a bear; looks a bit like one", "skin": [216, 160, 126], "faceStyle": "bear17", "face": "happy", "hair": "bear_hair", "hairColor": [112, 72, 44], "shirt": {"style": "tee", "color": [90, 150, 90]}, "pants": {"style": "pants", "color": [96, 78, 62]}, "num": None,
        "layers": [sc('bear17', 0, 'torso', [226, 122, 62])] + sleeves([226, 122, 62], 0.9, cuff=[250, 214, 160], cuff_h=0.14) + [_p('torso', [1.5, 1.36, 1.2], [0, -0.33, -0.8], c=WHITE, shape='drape', over={'ref': 'bear17', 'refI': 0}, img=IMG + 'bear_print.png')] + [_p(a, [1.236, 0.76, 1.236], [0, 1.05 - 0.38, 0], c=WHITE, img=IMG + 'bear_sleeve.png', solid=True) for a in ('rarm', 'larm')]
        + [_p(a, [0.94, 0.1, 0.94], [0, -0.3 - 0.22 * k, 0], c=[150, 100, 66]) for a in ('rarm', 'larm') for k in (0,)] + shorts([84, 96, 72], 1.1, [60, 70, 52]) + boot([120, 84, 60]), "armSpread": 0.24, "scale": 1.24}
gent = {"name": "Handshake man", "role": "made it to about Tuesday", "skin": [236, 190, 160], "faceStyle": "gent17", "face": "smile", "hair": "quiff", "hairColor": [120, 84, 54], "shirt": {"style": "tee", "color": WHITE}, "pants": {"style": "pants", "color": [70, 74, 92]}, "num": None,
        "layers": printed('gent', 'gent_sleeve', 0.8, [60, 92, 142]) + flat_collar(WHITE) + tie([190, 60, 70], z=-0.64) + shoes([60, 44, 40], [40, 30, 28]), "armSpread": 0.08, "scale": 1.02}
lady = {"name": "Handshake lady", "role": "made it to about Tuesday too", "skin": [150, 100, 72], "faceStyle": "lady17", "face": "smile", "hair": "waves_band", "hairColor": [60, 38, 34], "hatColor": [240, 120, 150], "shirt": {"style": "tee", "color": [150, 90, 170]}, "pants": {"style": "pants", "color": [214, 200, 180]}, "num": None,
        "layers": printed('lady', 'lady_sleeve', 0.8, [250, 146, 70]) + necklace([250, 240, 220], n=9, r=0.4, z=-0.62, bead=0.12) + shoes([240, 120, 150], WHITE), "armSpread": 0.08, "scale": 0.96}


def summer(k, c, trim, pants, sh, collar=None, **kw):
    """a classmate in a T-shirt and shorts, in the snow"""
    q = copy.deepcopy(KIDS[k]); q['layers'] = printed(k, k + '_sleeve', 0.8, trim) + (flat_collar(collar) if collar else []) + shorts(pants, 0.9, trim) + shoes(sh, WHITE); q['shirt'] = {'style': 'tee', 'color': c}; q['pants'] = {'style': 'none'}; q.update(kw); return q


KID = {'ida': summer('ida', [250, 140, 160], WHITE, [90, 110, 160], [250, 250, 250], collar=WHITE), 'omar': summer('omar', [70, 170, 190], [250, 210, 80], [60, 70, 100], [230, 90, 60]), 'zuri': summer('zuri', [130, 90, 200], [250, 210, 80], [240, 200, 80], [250, 250, 250]),
       'finn': summer('finn', [250, 206, 70], [230, 90, 60], [70, 130, 170], [60, 80, 120]), 'mei': summer('mei', [120, 200, 130], WHITE, [230, 90, 110], [250, 250, 250]), 'jonah': summer('jonah', [226, 90, 60], WHITE, [120, 100, 76], [120, 76, 46])}
FROST, SNOW = [206, 232, 250], [246, 250, 255]


def icy(spec, k):
    """Ren when his hug runs out. k 1: frost on the toes; 2: frost creeping up, snow on his shoulders; 3: frozen stiff, icicles on his chin and arms"""
    r = copy.deepcopy(spec); r['layers'] = r.get('layers', [])
    mix = lambda c, q: [round(a + (b - a) * q) for a, b in zip(c, (176, 214, 236))]
    r['layers'] += [_p(leg, [1.06, 0.2 + 0.24 * (k - 1), 1.06], [0, -0.92 + 0.12 * (k - 1), 0], c=FROST) for leg in ('rleg', 'lleg')] + [_p(leg, [0.24, 0.3, 0.05], [x, -0.7 + 0.24 * (k - 1), -0.53], rot=[0, 0, 45], c=FROST) for leg in ('rleg', 'lleg') for x in (-0.3, 0.04, 0.34)]
    if k > 1:
        r['layers'] += [sc('snowcap17w', 0, 'head', SNOW)] if False else [_p('head', [1.0, 0.34, 1.0], [0, 0.62, 0], c=SNOW, shape='ball'), _p('head', [0.5, 0.26, 0.5], [0.22, 0.74, -0.1], c=SNOW, shape='ball')] + [_p('torso', [0.9, 0.24, 0.8], [s * 1.1, 1.06, 0], c=SNOW, shape='ball') for s in (-1, 1)]
        r['layers'] += [_p(a, [1.05, 0.34 + 0.3 * (k - 2), 1.05], [0, -0.84 + 0.14 * (k - 2), 0], c=FROST) for a in ('rarm', 'larm')]
    if k > 2:
        r['headColor'] = mix([245, 205, 48], 0.42); r['skin'] = mix(r['skin'], 0.3)
        for part, xs, y, z in (('head', (-0.26, -0.1, 0.06, 0.24), -0.66, -0.4), ('rarm', (-0.3, 0.0, 0.3), -1.12, -0.36), ('larm', (-0.3, 0.0, 0.3), -1.12, -0.36)):
            r['layers'] += [_p(part, [0.1, 0.3 + 0.12 * (j % 2), 0.1], [x, y - 0.06 * (j % 2), z], c=[196, 228, 250], shape='ball', glass=True) for j, x in enumerate(xs)]
    r['wet'] = 0.1 + 0.15 * k
    return r


ren_toes, ren_cold, ren_frozen = [{**icy(ren, k), 'name': n} for k, n in ((1, 'Ren: cold toes'), (2, 'Ren: the hug runs out'), (3, 'Ren: ten steps from the door'))]
f_old = finch(); robot = copy.deepcopy(f_old); robot.update(name='Mr Finch, the robot? (Ren imagines it)', skin=[176, 186, 198], hairColor=[150, 160, 172], face='neutral')
robot['layers'] += [_p('head', [0.08, 0.5, 0.08], [s * 0.4, 1.12, 0.0], rot=[0, 0, -s * 14], c=SILVER, shiny=True) for s in (-1, 1)] + [_p('head', [0.2, 0.2, 0.2], [s * 0.46, 1.4, 0.0], c=[255, 70, 60], shape='ball', glow=0.9) for s in (-1, 1)] + [_p('head', [0.3, 0.3, 0.3], [s * 0.72, 0.0, 0.0], c=[120, 128, 140], shape='ball', shiny=True) for s in (-1, 1)] + [_p('torso', [0.9, 0.6, 0.08], [0, 0.2, -0.76], c=[70, 78, 92], shiny=True)] + [_p('torso', [0.16, 0.16, 0.06], [x, 0.3, -0.81], c=c, shape='ball', glow=0.8) for x, c in ((-0.26, [255, 80, 70]), (0, [255, 210, 70]), (0.26, [90, 230, 130]))] + [_p('torso', [0.6, 0.12, 0.04], [0, 0.06, -0.81], c=[90, 220, 240], glow=0.7)] + [ring(a, [120, 128, 140], y, h=0.12, grow=0.04) for a in ('rarm', 'larm') for y in (0.1, -0.5)]
MAIN = {'ren': ren, 'finch': f_old, 'mom': mom, 'girl': girl, 'fyoung': finch(True)}
MORE = {'teach': teach, 'bear': bear, 'gent': gent, 'lady': lady, 'finch_robot': robot}
COLD = {'ren_toes': ren_toes, 'ren_cold': ren_cold, 'ren_frozen': ren_frozen}
A = {**MAIN, **MORE, **KID, **COLD}
for spec in A.values():                                                            # never flush with the leg's top, the other leg, or the body's lower edge
    spec['layers'] = copy.deepcopy(spec.get('layers', []))
    for q in spec['layers']:
        if q['on'] in ('rleg', 'lleg') and q.get('shape') == 'block':
            if abs(q['pos'][1] + q['size'][1] / 2 - 1) < 0.02: q['size'][1] -= 0.03; q['pos'][1] -= 0.015
            if q['on'] == 'lleg':
                low = q['pos'][1] - q['size'][1] / 2 < -0.985; q['pos'] = [q['pos'][0], q['pos'][1] + (-0.008 if low else 0.012), q['pos'][2] - 0.008]
        if q['on'] == 'torso' and q.get('shape') == 'block' and 'rot' not in q and abs(q['pos'][1] - q['size'][1] / 2 + 1) < 0.004: q['size'][1] -= 0.02; q['pos'][1] += 0.01
        q['size'], q['pos'] = [round(v, 4) for v in q['size']], [round(v, 4) for v in q['pos']]
if __name__ == '__main__':
    json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1); W4 = ["front", "3/4", "side", "back"]; NM = {'ren': 'REN'}
    it = lambda k, views=("front",), lab=None, **kw: {"label": lab or NM.get(k) or A[k]['name'].upper(), "actor": A[k], "face": A[k].get('face', 'smile'), "views": list(views), **kw}
    J = lambda name, items: json.dump(items, open(f'{D}/sheets/{name}_items.json', 'w')); H = lambda k: 6.6 * max(0.95, A[k].get('scale', 1)) + 0.5
    J('main', [it(k, h=H(k)) for k in MAIN]); J('more', [it(k, h=H(k)) for k in MORE]); J('cold', [it(k, h=6.8, face='scared') for k in COLD]); J('kids', [it(k, h=6.2) for k in KID])
    J('body1', [it('finch', W4, h=7.6), it('mom', W4, h=6.8)]); J('body2', [it('girl', W4, h=5.6), it('fyoung', W4, h=7.6)]); J('body3', [it('teach', W4, h=6.8), it('bear', W4, h=8.2)])
    J('heads', [it(k, W4, h=3.4, y=3.744 * A[k]['scale'] - 0.25) for k in ('finch', 'mom', 'girl', 'bear')])
    json.dump([[A[k]['name'].split(',')[0], A[k].get('faceStyle', 'classic'), A[k].get('headColor') or A[k]['skin']] for k in ('ren', 'finch', 'mom', 'girl', 'fyoung', 'teach', 'bear', 'gent', 'lady')], open(f'{D}/sheets/faces_rows.json', 'w'))
    print('cast:', ', '.join(f"{k} {len(v.get('layers', []))}" for k, v in A.items()))
