"""Story 16 "Food Tastes Like the Cook's Feelings" cast -> cast_actors.json + the sheet item lists. Run from the repo root."""
import copy
import json
import os
import sys

sys.path.insert(0, 'tools')
from layers import *
from layers import _p, T

D = 'stories/16_feelings_soup'; IMG = f'/{D}/assets/'
ren = json.load(open('shared/characters.json'))['ren']
WHITE, CREAM, GOLD, SILVER = [250, 250, 248], [246, 236, 214], [236, 190, 72], [206, 210, 218]
sc = lambda ref, i, on, c, **kw: {'on': on, 'shape': 'mesh', 'ref': ref, 'refI': i, 'baked': True, 'size': [1, 1, 1], 'pos': [0, 0, 0], 'c': list(c), **kw}
tor = lambda on, size, pos, rot, c, tube=0.1, **kw: _p(on, size, pos, rot=rot, c=c, shape='torus', tube=tube, **kw)
decal = lambda on, img, w, h, pos, rot=None: _p(on, [w, h, 0.012], pos, rot=rot, c=WHITE, img=IMG + img, noShadow=True)
POLKA = lambda a, b: {'color': a, 'color2': b, 'pattern': 'polka'}
STRIPE = lambda a, b: {'color': a, 'color2': b, 'pattern': 'stripes'}


def shoes(c, sole, h=0.3, lace=None, legs=('rleg', 'lleg')):
    out = []
    for leg in legs:
        out += [ring(leg, c, -1 + h / 2 + 0.05, h=h, grow=0.03), ring(leg, sole, -0.965, h=0.09, grow=0.09), _p(leg, [1.1, h * 0.72, 0.2], [0, -1 + h * 0.36 + 0.09, -0.68], c=c), _p(leg, [1.16, 0.09, 0.22], [0, -0.965, -0.7], c=sole)]
        if lace:
            out += [_p(leg, [0.36, 0.045, 0.05], [0, -1 + h * 0.72 + 0.1 + 0.07 * k, -0.7 + 0.05 * k], rot=[0, 0, r], c=lace) for k, r in ((0, 7), (1, -7))]
    return out


def hoodie(c, dark, string=WHITE):
    return coat(c, length=1.96, open_w=0.04) + sleeves(c, 1.86, cuff=dark, cuff_h=0.18) + [_p('torso', [1.1, 0.6, 0.12], [0, -0.52, -0.64], c=dark), _p('torso', [1.5, 0.3, 1.2], [0, 1.02, 0.1], c=dark, shape='ball')] + [_p('torso', [0.05, 0.5, 0.05], [s * 0.2, 0.62, -0.66], c=string) for s in (-1, 1)]


def badge_circle(c, c2, x=-0.5, y=0.35, z=-0.6):
    return [_p('torso', [0.36, 0.36, 0.05], [x, y, z], c=c, shape='ball'), _p('torso', [0.2, 0.2, 0.05], [x, y, z - 0.02], c=c2, shape='ball')]


# ---- MISS ROSA: the lunch lady everybody loves. Pink dinner dress with puffed sleeves over a round belly, frilled apron with an embroidered tomato, hairnet, a pencil in her bun
PINK, PINK_D = [240, 136, 156], [206, 84, 112]
rw = lambda i, on, c=WHITE, **kw: sc('rosa_wear', i, on, c, **kw)
rosa = {"name": "Miss Rosa", "role": "the lunch lady; her soup is the happiest food in school; she has never cooked a single pot of it", "skin": [222, 160, 118], "faceStyle": "rosa16", "face": "happy", "hair": "rosa_net", "hairColor": [186, 78, 40],
        "shirt": {"style": "dress", "color": PINK}, "pants": {"style": "none"}, "num": None,
        "layers": round_skirt(PINK, length=1.34, top=0.03, waist=(2.24, 1.5), hem=(2.86, 2.0), hem_c=WHITE) + [_p('torso', [1.94, 1.4, 1.2], [0, -0.46, -0.26], c=PINK, shape='ball')] + [rw(2, a, PINK) for a in ('rarm', 'larm')] + [ring(a, WHITE, 0.16, h=0.1, grow=0.11) for a in ('rarm', 'larm')]
        + flat_collar(WHITE) + [rw(0, 'torso'), rw(1, 'hips'), rw(3, 'torso')] + [decal('torso', 'tomato.png', 0.62, 0.62, [0, 0.34, -0.755], [4, 0, 0])]
        + [_p('hips', [0.86, 0.5, 0.05], [0, -0.36, -1.235], rot=[13, 0, 0], c=[246, 226, 226]), _p('hips', [0.88, 0.07, 0.075], [0, -0.13, -1.2], rot=[13, 0, 0], c=PINK_D), _p('hips', [0.07, 0.62, 0.05], [0.22, -0.08, -1.22], rot=[13, 0, 10], c=[196, 146, 92])]             # the pocket, a wooden spoon in it
        + [_p('hips', [0.2, 0.26, 0.09], [0.275, 0.25, -1.14], rot=[13, 0, 10], c=[196, 146, 92], shape='ball')]
        + [_p('head', [0.12, 0.12, 0.12], [s * 0.6, -0.12, -0.12], c=[214, 50, 60], shape='ball', shiny=True) for s in (-1, 1)] + [ring(leg, WHITE, -0.3, h=0.5, grow=-0.1) for leg in ('rleg', 'lleg')] + shoes(WHITE, [214, 214, 220], h=0.34, lace=PINK),
        "armSpread": 0.16, "scale": 1.0}

# ---- MR COBB: the janitor nobody looks at. Navy coverall, sleeves rolled up, a ring with every key in school, a yellow duster in his pocket, work boots
NV, NV_D = [62, 92, 138], [44, 66, 104]
cw = lambda i, on, c, **kw: sc('cobb_wear', i, on, c, **kw)
cobb = {"name": "Mr Cobb", "role": "the janitor; stands by the door every day to watch them eat; he has cooked the soup for nineteen years", "skin": [240, 196, 168], "faceStyle": "cobb16", "face": "smile", "hair": "cobb_tufts", "hairColor": [246, 246, 248],
        "shirt": {"style": "long", "color": NV}, "pants": {"style": "pants", "color": NV}, "num": None,
        "layers": coat(NV, length=2.0, open_w=0.05) + [_p('torso', [0.06, 1.74, 0.03], [0, -0.1, -0.606], c=[208, 176, 92], shiny=True)] + sleeves(NV, 1.12) + [cw(0, 'torso', NV)] + [cw(1, a, NV_D) for a in ('rarm', 'larm')]
        + [_p(a, [1.03, 0.78, 1.03], [0, -0.55, 0], c=[240, 196, 168]) for a in ('rarm', 'larm')]
        + [decal('torso', 'patch_cobb.png', 0.74, 0.37, [-0.5, 0.4, -0.625])] + [_p('torso', [0.6, 0.5, 0.04], [0.5, 0.28, -0.605], c=NV_D), _p('torso', [0.62, 0.08, 0.05], [0.5, 0.55, -0.62], c=NV), _p('torso', [0.06, 0.4, 0.06], [0.36, 0.58, -0.63], c=[60, 120, 200]), _p('torso', [0.06, 0.36, 0.06], [0.48, 0.56, -0.63], c=[210, 60, 50])]
        + [ring('torso', [92, 64, 42], -0.86, h=0.2, grow=0.03, w=2.0, d=1.0), _p('torso', [0.34, 0.26, 0.06], [0, -0.86, -0.64], c=SILVER, shiny=True)]
        + [tor('hips', [0.46, 0.46, 0.5], [0.86, -0.16, -0.72], [0, 12, 0], SILVER, tube=0.06, shiny=True)] + [_p('hips', [0.085, 0.42, 0.035], [0.86 + 0.1 * k, -0.52 + 0.025 * abs(k), -0.73 - 0.012 * k], rot=[8, 0, 13 * k], c=c, shiny=True) for k, c in ((-2, [170, 110, 60]), (-1, GOLD), (0, SILVER), (1, GOLD), (2, [150, 154, 164]))]
        + [_p('hips', [0.5, 0.62, 0.1], [-0.72, -0.36, -0.6], rot=[6, 0, 6], c=[250, 214, 70]), _p('hips', [0.4, 0.5, 0.1], [-0.6, -0.42, -0.66], rot=[8, 0, -9], c=[244, 200, 50])]
        + [_p(leg, [0.62, 0.5, 0.04], [0, 0.02, -0.52], c=NV_D) for leg in ('rleg', 'lleg')] + [cw(2, leg, [172, 116, 64]) for leg in ('rleg', 'lleg')] + [cw(3, leg, [52, 42, 38]) for leg in ('rleg', 'lleg')] + [cw(4, 'head', [250, 250, 250])],
        "armSpread": 0.1, "scale": 0.98}
GOWN = POLKA([196, 222, 238], [120, 164, 200])
cobb_bed = {**cobb, "name": "Mr Cobb (in hospital)", "face": "sad", "shirt": {"style": "tee", **GOWN}, "pants": {"style": "none"},
            "layers": round_skirt(GOWN, length=1.1, top=0.02, waist=(2.3, 1.3), hem=(2.7, 1.8), hem_c=[120, 164, 200]) + coat(GOWN, length=2.0, open_w=0.0) + sleeves(GOWN, 1.0, cuff=[120, 164, 200], cuff_h=0.1) + [_p('torso', [0.9, 0.12, 0.06], [0, 0.95, -0.6], c=[120, 164, 200])]
            + [ring('larm', WHITE, -0.66, h=0.16, grow=-0.08), _p('larm', [0.3, 0.12, 0.05], [0, -0.66, -0.555], c=[240, 80, 80])] + [sc('cobb_cast', 0, 'rleg', [248, 246, 240]), sc('cobb_cast', 1, 'rleg', [240, 196, 168])] + [ring('lleg', [150, 190, 214], -0.72, h=0.5, grow=-0.02), _p('lleg', [1.06, 0.36, 0.3], [0, -0.79, -0.62], c=[150, 190, 214]), _p('lleg', [1.12, 0.08, 1.36], [0, -1.0, -0.12], c=[150, 190, 214])] + [cw(4, 'head', [250, 250, 250])]}

# ---- PRINCIPAL STONE: grey from head to toe, square everywhere, never smiles. He only hums
GR, GR_D = {'color': [104, 110, 122], 'color2': [92, 98, 110], 'pattern': 'stripes'}, [74, 78, 90]
stone = {"name": "Principal Stone", "role": "the headmaster nobody has ever seen smile; wants to replace Miss Rosa with a machine", "skin": [236, 202, 180], "faceStyle": "stone16", "face": "serious", "hair": "stone_flattop", "hairColor": [104, 108, 118],
         "shirt": {"style": "long", "color": WHITE}, "pants": {"style": "pants", "color": [92, 98, 110]}, "num": None,
         "layers": vest([82, 88, 102], v_depth=0.7, open_w=0.7) + tie([150, 40, 48], z=-0.62) + buttons(SILVER, 0.0, [-0.05, -0.35, -0.65], z=-0.605, size=0.1) + coat(GR, length=2.0, open_w=0.9, depth=2) + lapels(GR_D, 0.9, depth=2) + sleeves(GR, 1.8, cuff=WHITE, cuff_h=0.1) + [_p(a, [1.3, 0.16, 1.24], [0, 1.02, 0], c=GR_D) for a in ('rarm', 'larm')]
         + pocket_square([150, 40, 48], x=0.68, y=0.42, z=-0.72) + [_p('torso', [0.3, 0.3, 0.05], [-0.7, 0.42, -0.71], c=GOLD, shape='ball', shiny=True), _p('torso', [0.18, 0.18, 0.05], [-0.7, 0.42, -0.735], c=[40, 60, 120], shape='ball')]
         + [ring('torso', [40, 36, 38], -0.9, h=0.14, grow=-0.06, w=2.0, d=1.0)] + shoes([40, 38, 44], [24, 22, 26], h=0.26) + [_p('head', [0.05, 0.06, 0.6], [s * 0.6, 0.2, -0.28], rot=[0, s * 8, 0], c=[48, 50, 58]) for s in (-1, 1)],
         "armSpread": 0.08, "scale": 1.08}

# ---- COACH BRIGGS: the biggest man in school and the biggest cry-baby
RED = [214, 50, 46]
bw = lambda i, on, c, **kw: sc('briggs_wear', i, on, c, **kw)
briggs = {"name": "Coach Briggs", "role": "the PE teacher; big, loud, hugs the vending machine; writes a poem in the end", "skin": [236, 170, 136], "faceStyle": "briggs16", "face": "happy", "hair": "briggs_sweat", "hairColor": [206, 112, 48],
          "shirt": {"style": "long", "color": RED}, "pants": {"style": "pants", "color": [40, 44, 58]}, "num": None,
          "layers": [bw(0, 'torso', RED), bw(1, 'torso', WHITE), bw(2, 'head', [206, 112, 48])] + sleeves(RED, 1.86, cuff=WHITE, cuff_h=0.2) + sleeve_stripes(WHITE, 1.8) + [_p(a, [0.04, 1.66, 0.12], [s * 0.605, 0.12, z], c=WHITE) for a, s in (('rarm', 1), ('larm', -1)) for z in (-0.26, 0.26)]
          + [_p(leg, [0.05, 1.7, 0.2], [s * 0.52, 0.0, 0], c=WHITE) for leg, s in (('rleg', 1), ('lleg', -1))] + [decal('torso', 'coach.png', 0.72, 0.72, [0.52, 0.42, -0.73], [-14, 0, 0])]
          + [_p('torso', [0.045, 0.9, 0.05], [s * 0.2, 0.62, -0.7], rot=[-10, 0, s * 20], c=[250, 214, 60]) for s in (-1, 1)] + [_p('torso', [0.2, 0.2, 0.16], [0, 0.14, -0.94], c=SILVER, shape='ball', shiny=True), _p('torso', [0.18, 0.11, 0.12], [0.12, 0.2, -0.95], c=SILVER, shiny=True)]
          + shoes(WHITE, [60, 120, 210], h=0.34, lace=RED) + [ring('larm', [30, 30, 36], -0.62, h=0.14, grow=-0.02), _p('larm', [0.3, 0.26, 0.08], [0, -0.62, -0.62], c=[90, 220, 160], shiny=True)],
          "armSpread": 0.2, "scale": 1.16}

# ---- TYLER: sits next to Ren. Yellow and purple basketball jersey over a long sleeve
VI = [112, 70, 190]
tyler = {"name": "Tyler", "role": "Ren's classmate at the next seat; cries into his milk", "skin": [120, 78, 54], "faceStyle": "tyler16", "face": "happy", "hair": "tyler_curls", "hairColor": [34, 24, 22],
         "shirt": {"style": "long", "color": [246, 246, 246]}, "pants": {"style": "pants", "color": [58, 66, 92]}, "num": None,
         "layers": vest(VI, v_depth=0.34, open_w=0.7, length=1.98) + [ring('torso', [250, 206, 60], -0.94, h=0.1, grow=0.02, w=2.0, d=1.0)] + [_p('torso', [0.07, 1.9, 1.2], [s * 0.985, 0, 0], c=[250, 206, 60]) for s in (-1, 1)] + [decal('torso', 'num7.png', 0.86, 0.96, [0, -0.1, -0.592]), decal('torso', 'num7.png', 1.2, 1.3, [0, 0.0, 0.592], [0, 180, 0])]
         + sleeves([246, 246, 246], 1.84, cuff=VI, cuff_h=0.14) + [ring('rarm', [250, 206, 60], -0.62, h=0.24, grow=0.02)] + shoes(VI, WHITE, h=0.36, lace=WHITE), "armSpread": 0.08, "scale": 0.9}

# ---- the people of the first ten seconds
pizza = {"name": "The pizza guy", "role": "got dumped on a Friday; the whole town cried over his pepperoni", "skin": [246, 206, 176], "faceStyle": "pizza16", "face": "cry", "hair": "pizza_cap", "hairColor": [110, 70, 42],
         "shirt": {"style": "tee", "color": [214, 44, 40]}, "pants": {"style": "pants", "color": [48, 50, 62]}, "num": None,
         "layers": coat([214, 44, 40], length=1.96, open_w=0.0) + sleeves([214, 44, 40], 0.9, cuff=WHITE, cuff_h=0.12) + flat_collar(WHITE) + buttons(WHITE, 0.0, [0.55, 0.3], z=-0.61, size=0.1) + apron([250, 248, 240], [250, 248, 240]) + [decal('torso', 'pizza_logo.png', 0.9, 0.9, [0, -0.16, -0.625])]
         + [_p('torso', [0.3, 0.22, 0.02], [x, y, -0.6], rot=[0, 0, r], c=c, shape='ball') for x, y, r, c in ((-0.55, -0.6, 20, [206, 60, 40]), (0.6, -0.5, -30, [206, 60, 40]))] + shoes([40, 40, 46], WHITE, h=0.3, lace=WHITE) + [decal('head', 'pizza_logo.png', 0.5, 0.5, [0, 0.9, -0.62], [44, 0, 0])], "armSpread": 0.1, "scale": 1.0}
LIL = POLKA([250, 236, 250], [190, 120, 200])
gran = {"name": "Grandma", "role": "Ren's grandma; her cookies make you giggle for an hour", "skin": [246, 206, 184], "faceStyle": "gran16", "face": "laugh", "hair": "perm_daisy", "hairColor": [204, 178, 226],
        "shirt": {"style": "dress", **LIL}, "pants": {"style": "none"}, "num": None,
        "layers": round_skirt(LIL, length=1.5, top=0.02, waist=(2.3, 1.3), hem=(3.0, 2.0), hem_c=[190, 120, 200]) + coat({'color': [110, 190, 176], 'pattern': 'knitfine'}, length=1.7, open_w=0.9) + sleeves({'color': [110, 190, 176], 'pattern': 'knitfine'}, 1.7, cuff=[80, 160, 148], cuff_h=0.2) + buttons([250, 206, 80], 0.52, [0.3, -0.05, -0.4], z=-0.62, size=0.13)
        + necklace([250, 250, 246], n=13, r=0.44, z=-0.6, bead=0.12) + apron([255, 214, 120], [246, 150, 90], pocket=[246, 150, 90]) + shoes([190, 120, 200], WHITE, h=0.24) + [_p('head', [0.12, 0.14, 0.1], [s * 0.6, -0.14, -0.1], c=[224, 85, 154], shape='ball') for s in (-1, 1)], "armSpread": 0.14, "scale": 0.92}
SCR = [118, 178, 206]
mom = {"name": "Mom", "role": "works nights at the hospital, so Ren cooks his own dinner", "skin": [236, 186, 150], "faceStyle": "mom16", "face": "smile", "hair": "mom_braid", "hairColor": [74, 46, 34],
       "shirt": {"style": "tee", "color": SCR}, "pants": {"style": "pants", "color": SCR}, "num": None,
       "layers": coat(SCR, length=2.0, open_w=0.0) + sleeves(SCR, 0.86, cuff=[90, 150, 180], cuff_h=0.12) + [_p('torso', [0.14, 0.62, 0.05], [s * 0.17, 0.78, -0.61], rot=[0, 0, -s * 28], c=[90, 150, 180]) for s in (-1, 1)] + [_p('torso', [0.6, 0.56, 0.04], [0.48, -0.5, -0.605], c=[90, 150, 180])] + [_p('torso', [0.06, 0.4, 0.06], [0.4, -0.18, -0.63], c=[230, 70, 80])]
       + [_p('torso', [0.045, 0.72, 0.04], [s * 0.3, 0.62, -0.64], rot=[0, 0, s * 17], c=[60, 66, 84]) for s in (-1, 1)] + [_p('torso', [0.44, 0.58, 0.04], [-0.12, 0.05, -0.64], c=WHITE), _p('torso', [0.18, 0.2, 0.03], [-0.22, 0.12, -0.665], c=[236, 186, 150]), _p('torso', [0.38, 0.06, 0.03], [-0.12, -0.12, -0.665], c=[118, 178, 206])]
       + shoes(WHITE, [130, 214, 190], h=0.3, lace=[130, 214, 190]), "armSpread": 0.1, "scale": 1.0}
CL = POLKA([250, 210, 70], [226, 60, 70])
clown = {"name": "The clown", "role": "hired to cheer Miss Rosa up; it did not work", "skin": [252, 246, 240], "faceStyle": "clown16", "face": "happy", "hair": "clown_wig", "hairColor": [240, 90, 40],
         "shirt": {"style": "long", **CL}, "pants": {"style": "pants", "color": [70, 130, 220], "color2": [250, 250, 246], "pattern": "stripes"}, "num": None,
         "layers": coat(CL, length=2.0, open_w=0.0) + sleeves(CL, 1.84, cuff=WHITE, cuff_h=0.2) + [sc('clown_wear', 0, 'torso', WHITE)] + [_p('torso', [0.34, 0.34, 0.3], [0, y, -0.68], c=[70, 170, 90], shape='ball') for y in (0.42, -0.06, -0.54)] + [_p('hips', [2.5, 1.0, 1.6], [0, -0.3, 0], c=[70, 130, 220], shape='ball')]
         + [sc('clown_wear', 1, leg, c) for leg, c in (('rleg', [226, 54, 50]), ('lleg', [250, 200, 60]))] + [_p('head', [0.3, 0.3, 0.3], [0, 0.06, -0.68], c=[232, 40, 44], shape='ball', shiny=True)] + [_p(a, [1.1, 0.4, 1.1], [0, -0.82, 0], c=WHITE) for a in ('rarm', 'larm')], "armSpread": 0.2, "scale": 1.04}

# ---- classmates (background): everybody their own hair and colours
kid = lambda name, skin, style, hair, hc, layers, pants=(58, 66, 92), shirt=(250, 250, 248), scale=0.86, **kw: {"name": name, "role": "a classmate", "skin": skin, "faceStyle": style, "face": "happy", "hair": hair, "hairColor": hc, "shirt": {"style": "long", "color": list(shirt)}, "pants": {"style": "pants", "color": list(pants)}, "num": None, "layers": layers, "armSpread": 0.08, "scale": scale, **kw}
KIDS = {
    'bully1': kid('The big bully', [240, 196, 164], 'draven', 'spiky', [196, 150, 70], coat([40, 42, 50], length=1.9, open_w=0.8) + sleeves([40, 42, 50], 1.86, cuff=[80, 82, 92], cuff_h=0.14) + star_pin([220, 60, 60], -0.66, 0.4, z=-0.62) + shoes([40, 40, 46], WHITE), shirt=(200, 60, 60), pants=(60, 60, 70), scale=1.0),
    'bully2': kid('The other bully', [150, 100, 70], 'leo9', 'beanie', [40, 28, 24], hoodie([90, 110, 70], [70, 88, 54]) + shoes([206, 90, 50], WHITE), hatColor=[230, 120, 50], pants=(76, 70, 64), scale=0.94),
    'ida': kid('Ida', [250, 214, 190], 'bea9', 'pigtails', [226, 150, 60], vest([90, 170, 210]) + sleeves([255, 240, 200], 1.84, cuff=[90, 170, 210]) + shoes([240, 110, 140], WHITE), hatColor=[90, 170, 210], shirt=(255, 240, 200), pants=(90, 110, 160), scale=0.82),
    'omar': kid('Omar', [198, 144, 104], 'twinb12', 'curly', [48, 34, 28], hoodie([236, 130, 60], [206, 104, 44]) + shoes([60, 60, 70], WHITE), pants=(70, 90, 120)),
    'mei': kid('Mei', [246, 214, 184], 'mia', 'buns', [30, 26, 34], coat([230, 90, 110], length=1.8, open_w=0.7) + sleeves([230, 90, 110], 1.84, cuff=[250, 220, 226]) + shoes([250, 250, 250], [230, 90, 110]), hatColor=[250, 210, 80], pants=(66, 60, 90), scale=0.83),
    'jonah': kid('Jonah', [252, 220, 200], 'milo11', 'quiff', [170, 70, 40], vest([60, 130, 90]) + sleeves(WHITE, 1.84, cuff=[60, 130, 90]) + bowtie([200, 50, 50]) + shoes([120, 76, 46], [80, 50, 30]), pants=(120, 100, 76)),
    'zuri': kid('Zuri', [100, 64, 46], 'twing12', 'afro_puffs', [28, 20, 22], hoodie([250, 200, 70], [230, 170, 46]) + shoes([110, 70, 180], WHITE), hatColor=[110, 70, 190], pants=(80, 70, 130), scale=0.82),
    'finn': kid('Finn', [244, 200, 170], 'tooth15', 'bowl_cut', [214, 180, 110], [_p('torso', [2.02, 0.3, 1.14], [0, y, 0], c=c) for y, c in ((0.45, [90, 150, 210]), (-0.15, [90, 150, 210]), (-0.75, [90, 150, 210]))] + shoes([60, 110, 170], WHITE), pants=(86, 92, 110), scale=0.8),
}


def rain(spec, c, boots, dark=None):
    """the same person in a raincoat, hood up, rubber boots"""
    r = copy.deepcopy(spec); dark = dark or [round(v * 0.8) for v in c]; r['hair'] = 'bald'; big = spec.get('scale', 1)
    r['layers'] = [q for q in spec.get('layers', []) if q['on'] == 'head'] + [sc('rain_wear', 0, 'torso', c), sc('rain_wear', 1, 'torso', c), sc('rain_wear', 2, 'hips', c)] + sleeves(c, 1.9, cuff=dark, cuff_h=0.14) + [sc('rain_wear', 3, leg, boots) for leg in ('rleg', 'lleg')] + buttons(dark, 0.12, [0.6, 0.15, -0.3, -0.75], z=-0.84, size=0.15)
    return r


ren_rain = rain(ren, [226, 70, 60], [60, 130, 200])
ren_red = {**ren, "name": "Ren (with a crush on nobody)", "headColor": [246, 112, 78]}
ren_apron = {**ren, "layers": apron([250, 248, 242], [226, 90, 90], pocket=[250, 216, 216])}
tyler_red = {**tyler, "headColor": [170, 78, 58]}
RAIN = {'tyler_rain': rain(tyler, [120, 84, 200], [250, 200, 60]), 'ida_rain': rain(KIDS['ida'], [250, 206, 50], [236, 100, 130]), 'omar_rain': rain(KIDS['omar'], [70, 150, 90], [40, 44, 58]), 'mei_rain': rain(KIDS['mei'], [240, 130, 170], [250, 206, 60]), 'zuri_rain': rain(KIDS['zuri'], [60, 170, 190], [240, 120, 50]), 'finn_rain': rain(KIDS['finn'], [250, 206, 50], [60, 120, 190]), 'briggs_rain': rain(briggs, [250, 206, 50], [40, 44, 58])}
MAIN = {'ren': ren, 'rosa': rosa, 'cobb': cobb, 'stone': stone, 'briggs': briggs, 'tyler': tyler}
MORE = {'mom': mom, 'gran': gran, 'pizza': pizza, 'clown': clown, 'cobb_bed': cobb_bed}
A = {**MAIN, **MORE, **KIDS, 'ren_rain': ren_rain, 'ren_red': ren_red, 'ren_apron': ren_apron, 'tyler_red': tyler_red, **RAIN}
for spec in A.values():                                                            # trouser legs, socks and boots: never flush with the leg's top or with the other leg's
    spec['layers'] = copy.deepcopy(spec.get('layers', []))
    for q in spec['layers']:
        if q['on'] in ('rleg', 'lleg') and q.get('shape') == 'block':
            if abs(q['pos'][1] + q['size'][1] / 2 - 1) < 0.02:
                q['size'][1] -= 0.03; q['pos'][1] -= 0.015
            if q['on'] == 'lleg':
                low = q['pos'][1] - q['size'][1] / 2 < -0.985                            # a sole stays below the leg's own bottom
                q['pos'] = [q['pos'][0], q['pos'][1] + (-0.008 if low else 0.012), q['pos'][2] - 0.008]
        q['size'], q['pos'] = [round(v, 4) for v in q['size']], [round(v, 4) for v in q['pos']]
if __name__ == '__main__':
    json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
    os.makedirs(f'{D}/sheets', exist_ok=True); W4 = ["front", "3/4", "side", "back"]
    it = lambda k, views, lab=None, **kw: {"label": lab or A[k]['name'].upper(), "actor": A[k], "face": A[k].get('face', 'smile'), "views": views, **kw}
    J = lambda name, items: json.dump(items, open(f'{D}/sheets/{name}_items.json', 'w'))
    J('main', [it(k, ["front"], 'REN' if k == 'ren' else None, h=6.6 * max(0.95, v['scale'] if 'scale' in v else 1) + 0.5) for k, v in MAIN.items()])
    J('more', [it(k, ["front"], h=6.6 * max(0.95, v['scale']) + 0.5) for k, v in MORE.items()])
    J('body1', [it('rosa', W4, h=7.2), it('cobb', W4, h=6.8)]); J('body2', [it('stone', W4, h=7.4), it('briggs', W4, h=7.6)]); J('body3', [it('tyler', W4, h=6.4), it('clown', W4, h=7.4)])
    J('heads', [it(k, W4, h=3.3, y=3.744 * A[k]['scale'] - (0.2 if k != 'rosa' else -0.1)) for k in ('rosa', 'cobb', 'stone', 'briggs')]); J('heads2', [it(k, W4, h=3.3, y=3.744 * A[k]['scale'] - 0.2) for k in ('tyler', 'gran', 'pizza', 'mom')])
    J('kids', [it(k, ["front"], h=6.2) for k in KIDS]); J('rain', [it('ren_rain', ["front"], 'REN, WEDNESDAY', h=6.8)] + [it(k, ["front"], A[k]['name'].upper() + ', WEDNESDAY', h=6.8) for k in ('tyler_rain', 'zuri_rain', 'briggs_rain')])
    json.dump([[v['name'], v.get('faceStyle', 'classic'), v['skin']] for k, v in {**MAIN, **MORE}.items() if k != 'cobb_bed'], open(f'{D}/sheets/faces_rows.json', 'w'))
    print('cast:', ', '.join(f"{k} {len(v.get('layers', []))}" for k, v in A.items()))
