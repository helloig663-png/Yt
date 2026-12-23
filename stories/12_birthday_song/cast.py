"""Story 12 "Birthday Song" cast specs with 3D layered clothing -> cast_actors.json and the sheet item lists. Run from the repo root."""
import copy
import json
import os
import sys

sys.path.insert(0, 'tools')
from layers import *
from layers import _p, T

D = 'stories/12_birthday_song'
ren = json.load(open('shared/characters.json'))['ren']
WHITE, CREAM = [250, 250, 248], [246, 236, 214]


def suspenders(c, clip=(212, 180, 80), z=0.5 + 0.03, x=0.52):
    """two straps front and back with metal clips"""
    out = []
    for s in (-1, 1):
        out += [_p('torso', [0.17, 1.98, 0.05], [s * x, 0.02, -z], c=c), _p('torso', [0.17, 1.98, 0.05], [s * x, 0.02, z], c=c),
                _p('torso', [0.17, 0.05, 1.12], [s * x, 1.036, 0], c=c),
                _p('torso', [0.2, 0.14, 0.06], [s * x, -0.86, -z - 0.012], c=list(clip), shiny=True)]
    return out


def bracelet(arm, c, y=-0.7, h=0.12):
    return ring(arm, c, y, h=h, grow=0.05)


def shoes(c, sole, h=0.3, toe=True, lace=None):
    """3D shoes: upper, sole and a rounded toe"""
    out = []
    for leg in ('rleg', 'lleg'):
        out += [ring(leg, c, -1 + h / 2 + 0.05, h=h, grow=0.03), ring(leg, sole, -0.965, h=0.09, grow=0.09)]
        if toe:
            out += [_p(leg, [1.1, h * 0.72, 0.2], [0, -1 + h * 0.36 + 0.09, -0.68], c=c), _p(leg, [1.16, 0.09, 0.22], [0, -0.965, -0.7], c=sole)]   # the toe cap
            if lace:
                out += [_p(leg, [0.46, 0.05, 0.05], [0, -1 + h * 0.72 + 0.16 + 0.08 * k, -0.62 + 0.0 * k], rot=[0, 0, r], c=lace) for k, r in ((0, 7), (1, -7))]
    return out


# Mom: hasn't had a birthday song since Ren stopped getting his, so she still looks like the 1950s: teal polka swing dress, petticoat, pearls
TEAL = {'color': [22, 128, 134], 'color2': [246, 246, 240], 'pattern': 'polka'}
mom = {"name": "Mom", "role": "Ren's mom; never gets a song either; 'Maybe next year, sweetie'; hands him the cough syrup",
       "skin": [222, 172, 132], "faceStyle": "mom12", "face": "smile",
       "hair": "victory_rolls", "hairColor": [92, 44, 26], "hatColor": [208, 30, 44],
       "shirt": {"style": "dress", **TEAL}, "pants": {"style": "none"}, "num": None,
       "layers": round_skirt(TEAL, length=1.3, top=0.02, petticoat=WHITE) + [ring('torso', [208, 30, 44], -0.88, h=0.2, grow=0.04, w=2.0, d=1.0)]          # white petticoat under the hem, red sash
       + flat_collar(WHITE) + necklace([252, 248, 236], n=13, r=0.42, z=-0.64, bead=0.1)
       + [ring(a, WHITE, 0.2, h=0.14, grow=0.05) for a in ('rarm', 'larm')]
       + [_p('torso', [0.34, 0.28, 0.12], [0, -0.9, 0.66], c=[208, 30, 44], shape='ball')]
       + [_p('torso', [0.13, 0.5, 0.05], [s * 0.15, -1.12, 0.84], rot=[-20, 0, s * 14], c=[208, 30, 44]) for s in (-1, 1)]          # the sash tied at the back
       + shoes([208, 30, 44], [150, 18, 30], h=0.22),
       "scale": 1.0}

# Otis, 82: the doctor who spent seventy years on a cure: white coat, mustard bow tie and red braces he's had since he was a boy, stethoscope
SKIN_O = [128, 84, 58]
MUST = [226, 168, 36]
steth = [_p('torso', [0.08, 0.08, 1.34], [s * 0.36, 1.12, 0], c=[40, 44, 52]) for s in (-1, 1)] \
    + [_p('torso', [0.08, 0.86, 0.07], [s * 0.3, 0.66, -0.72], rot=[0, 0, -s * 8], c=[40, 44, 52]) for s in (-1, 1)] \
    + [_p('torso', [0.08, 0.34, 0.07], [0.2, 0.1, -0.72], rot=[0, 0, -8], c=[40, 44, 52]), _p('torso', [0.24, 0.09, 0.24], [0.23, -0.12, -0.74], rot=[90, 0, 0], c=[196, 200, 208], shape='cyl', shiny=True)]
otis = {"name": "Otis (82)", "role": "Ren's best friend; made the whole street promise; became a doctor and spent seventy years making the cure",
        "skin": SKIN_O, "faceStyle": "otis12", "face": "smile", "hair": "coils", "hairColor": [244, 244, 246],
        "shirt": {"style": "long", "color": [196, 216, 236]},
        "pants": {"style": "pants", "color": [104, 74, 50], "color2": [84, 58, 40], "pattern": "plaid"}, "shoes": [60, 36, 22], "num": None,
        "layers": suspenders([200, 36, 40], x=0.3) + bowtie(MUST, y=0.86, z=-0.62)
        + coat(WHITE, length=2.0, open_w=0.86, depth=1) + sleeves(WHITE, 1.86, cuff=[232, 234, 238], cuff_h=0.16)
        + lapels([226, 229, 235], 0.86, depth=1)
        + [_p('hips', [0.57, 1.0, T], [s * 0.715, -0.48, -0.62], rot=[3, 0, 0], c=WHITE) for s in (-1, 1)]               # the coat's long skirts
        + [_p('hips', [2.0, 1.0, T], [0, -0.48, 0.62], rot=[-3, 0, 0], c=WHITE)]
        + [_p('hips', [T, 0.98, 1.2], [s * 1.06, -0.48, 0], c=WHITE) for s in (-1, 1)]
        + [_p('torso', [0.44, 0.4, 0.05], [0.7, 0.16, -0.61], c=[226, 229, 235]), _p('torso', [0.06, 0.28, 0.06], [0.6, 0.34, -0.64], c=[40, 90, 200]),
           _p('torso', [0.06, 0.26, 0.06], [0.76, 0.33, -0.64], c=[200, 36, 40])]                                       # pocket with two pens
        + steth + shoes([60, 36, 22], [34, 24, 18], h=0.26),
        "scale": 1.0}

# Otis at 11 / 12: same skin, gap and red braces; a mustard striped tee, short trousers, knee socks, a mustard bow tie for the party
otisboy = {"name": "Otis (as a kid)", "role": "sang so loud the windows shook; turned twelve without Ren; his name is first on the promise",
           "skin": SKIN_O, "faceStyle": "otisboy12", "face": "happy", "hair": "coils", "hairColor": [28, 22, 20],
           "shirt": {"style": "tee", "color": MUST, "color2": [250, 238, 206], "pattern": "stripes"},
           "pants": {"style": "none"}, "num": None,
           "layers": suspenders([200, 36, 40]) + [ring('torso', [250, 238, 206], 1.045, h=0.13, grow=-0.06)]
           + [_p(leg, [1.13, 0.86, 1.13], [0, 0.58, 0], c=[74, 92, 58]) for leg in ('rleg', 'lleg')] + [ring(leg, [58, 74, 46], 0.18, h=0.12, grow=0.04) for leg in ('rleg', 'lleg')]
           + [_p(leg, [1.1, 0.62, 1.1], [0, -0.52, 0], c=WHITE) for leg in ('rleg', 'lleg')] + [ring(leg, [200, 36, 40], -0.3, h=0.07, grow=0.0) for leg in ('rleg', 'lleg')]
           + shoes([200, 36, 40], WHITE, h=0.26),
           "scale": 0.82}

# Otis at 20: leaves for the city with a suitcase: brown suit, the same mustard tie and gap
otisman = {"name": "Otis (20)", "role": "packs a suitcase and leaves", "skin": SKIN_O, "faceStyle": "otisman12", "face": "sad", "hair": "coils", "hairColor": [28, 22, 20],
           "shirt": {"style": "long", "color": WHITE}, "pants": {"style": "pants", "color": [112, 78, 52]}, "shoes": [50, 32, 22], "num": None,
           "layers": tie(MUST, z=-0.56) + coat([112, 78, 52], length=2.0, open_w=0.7, depth=1) + lapels([92, 62, 42], 0.7, depth=1)
           + sleeves([112, 78, 52], 1.86) + buttons([60, 40, 28], 0.46, [-0.1, -0.45]) + shoes([50, 32, 22], [30, 22, 18], h=0.24),
           "scale": 1.0}

# Mrs. Duffy: the street's watchdog: floral house dress, green garden apron, yellow rubber gloves and boots
HIB = {'color': [236, 120, 150], 'color2': [255, 240, 214], 'color3': [120, 40, 110], 'pattern': 'floral'}
RUB = [252, 208, 30]
duffy = {"name": "Mrs. Duffy", "role": "neighbour who guards the promise; blasts the mailman with a garden hose; hides the paper behind her calendar",
         "skin": [246, 206, 188], "faceStyle": "duffy12", "face": "smile", "hair": "roller_set", "hairColor": [206, 92, 36],
         "shirt": {"style": "dress", **HIB}, "pants": {"style": "none"}, "num": None,
         "layers": round_skirt(HIB, length=1.24, top=0.02, hem=(3.0, 2.0))
         + [_p('torso', [1.5, 1.6, 0.06], [0, -0.16, -0.555], c=[92, 150, 66]), _p('hips', [1.3, 1.0, 0.06], [0, -0.44, -0.93], rot=[9, 0, 0], c=[92, 150, 66]),
            _p('hips', [0.96, 0.4, 0.06], [0, -0.42, -0.985], rot=[9, 0, 0], c=[74, 124, 52])]
         + [_p('torso', [0.14, 0.06, 1.16], [s * 0.5, 1.035, 0], c=[74, 124, 52]) for s in (-1, 1)] + [_p('torso', [0.14, 0.4, 0.055], [s * 0.5, 0.84, -0.565], c=[74, 124, 52]) for s in (-1, 1)]
         + [ring('torso', [74, 124, 52], -0.86, h=0.13, grow=0.06, w=2.0, d=1.0)] + [_p('torso', [0.3, 0.2, 0.12], [s * 0.17, -0.84, 0.66], rot=[0, 0, s * 14], c=[74, 124, 52], shape='ball') for s in (-1, 1)]
         + [_p('hips', [0.12, 0.5, 0.05], [s * 0.12, -0.2, 0.9], rot=[-12, 0, s * 9], c=[74, 124, 52]) for s in (-1, 1)]
         + [_p('hips', [0.09, 0.5, 0.06], [0.24, -0.2, -1.05], rot=[9, 0, -10], c=[150, 98, 54]), _p('hips', [0.16, 0.16, 0.07], [0.29, 0.08, -1.0], rot=[9, 0, -10], c=[176, 182, 190], shiny=True)]   # a trowel in the pocket
         + [ring(a, WHITE, 0.24, h=0.12, grow=0.05) for a in ('rarm', 'larm')]
         + [_p(a, [1.12, 0.72, 1.12], [0, -0.66, 0], c=RUB) for a in ('rarm', 'larm')] + [ring(a, [232, 184, 16], -0.28, h=0.12, grow=0.1) for a in ('rarm', 'larm')]
         + [_p(leg, [1.12, 0.9, 1.1], [0, -0.52, 0], c=RUB) for leg in ('rleg', 'lleg')] + [ring(leg, [232, 184, 16], -0.06, h=0.1, grow=0.06) for leg in ('rleg', 'lleg')]
         + [ring(leg, [120, 84, 20], -0.965, h=0.09, grow=0.1) for leg in ('rleg', 'lleg')] + [_p(leg, [0.98, 0.36, 0.5], [0, -0.8, -0.56], c=RUB, shape='ball') for leg in ('rleg', 'lleg')],
         "scale": 1.0}

# The mailman: light-blue postal shirt, navy shorts and tie, knee socks, a leather mail bag full of letters
SKY, NAVY = [148, 190, 228], [34, 46, 84]
LEATH = [150, 94, 48]
mailman = {"name": "The mailman", "role": "takes five dollars to sing; gets as far as 'Happy birth...'", "skin": [214, 160, 118], "faceStyle": "mail12", "face": "smile",
           "hair": "shag_postcap", "hairColor": [214, 168, 84], "hatColor": NAVY, "hairColor2": [22, 28, 52],
           "shirt": {"style": "tee", "color": SKY}, "pants": {"style": "none"}, "num": None,
           "layers": [_p('torso', [0.12, 1.96, 0.05], [0, 0.0, -0.525], c=[126, 168, 208])] + tie(NAVY, z=-0.6) + flat_collar([170, 206, 238])
           + [_p('torso', [0.5, 0.42, 0.05], [s * 0.6, 0.26, -0.525], c=[126, 168, 208]) for s in (-1, 1)] + [_p('torso', [0.3, 0.14, 0.05], [-0.6, 0.62, -0.53], c=[226, 186, 70], shiny=True)]
           + [_p(a, [1.13, 0.72, 1.13], [0, 0.68, 0], c=SKY) for a in ('rarm', 'larm')] + [ring(a, NAVY, 0.34, h=0.1, grow=0.05) for a in ('rarm', 'larm')]
           + [ring('torso', [26, 26, 32], -0.92, h=0.14, grow=0.02, w=2.0, d=1.0), _p('torso', [0.26, 0.18, 0.06], [0, -0.92, -0.62], c=[226, 186, 70], shiny=True)]
           + [_p(leg, [1.12, 0.96, 1.12], [0, 0.52, 0], c=NAVY) for leg in ('rleg', 'lleg')] + [_p(leg, [1.08, 0.66, 1.08], [0, -0.5, 0], c=WHITE) for leg in ('rleg', 'lleg')]
           + [ring(leg, NAVY, -0.26, h=0.08, grow=-0.02) for leg in ('rleg', 'lleg')]
           + [_p('torso', [0.15, 2.5, 0.05], [0, 0.04, -0.66], rot=[0, 0, 38], c=LEATH), _p('torso', [0.15, 2.5, 0.05], [0, 0.04, 0.6], rot=[0, 0, -38], c=LEATH), _p('torso', [0.15, 0.05, 1.3], [0.76, 1.05, 0], c=LEATH)]
           + shoes([40, 32, 30], [22, 20, 20], h=0.3)
           + [_p('hips', [0.42, 0.86, 1.1], [-1.32, -0.98, 0], c=LEATH), _p('hips', [0.44, 0.46, 1.14], [-1.36, -0.72, 0], c=[126, 76, 36]), _p('hips', [0.06, 0.16, 0.2], [-1.6, -0.96, 0], c=[226, 186, 70], shiny=True)]
           + [_p('hips', [0.08, 0.36, 0.62], [-1.26 + 0.1 * k, -0.42 + 0.05 * k, -0.12 + 0.2 * k], rot=[8 - 10 * k, 0, 0], c=c) for k, c in enumerate((WHITE, [240, 214, 150]))],
           "scale": 1.04}

# Miss Bell: twenty-nine since 1985: magenta power blazer with shoulder pads over a turquoise top, zig-zag skirt, leg warmers, hoop earrings
MAG = [226, 40, 140]
bell = {"name": "Miss Bell", "role": "Ren's teacher; plugs her ears every birthday; twenty-nine since 1985", "skin": [250, 220, 196], "faceStyle": "bell12", "face": "smile",
        "hair": "crimp_pony", "hairColor": [250, 208, 124], "hatColor": [60, 240, 150],
        "shirt": {"style": "long", "color": [40, 200, 206], "color2": [250, 236, 80], "pattern": "stripes"}, "pants": {"style": "pants", "color": [60, 40, 110]}, "num": None,
        "layers": coat(MAG, length=1.7, open_w=0.8) + sleeves(MAG, 1.3, cuff=[40, 200, 206], cuff_h=0.18) + lapels([190, 24, 114], 0.8) + buttons([250, 236, 80], 0.52, [-0.2, -0.5])
        + [_p('torso', [0.96, 0.34, 1.26], [s * 1.0, 1.02, 0], c=MAG, shape='ball') for s in (-1, 1)]                          # shoulder pads
        + [ring('torso', [250, 236, 80], -0.84, h=0.2, grow=0.06, w=2.0, d=1.0), _p('torso', [0.44, 0.34, 0.08], [0, -0.84, -0.66], c=[40, 40, 48])]
        + round_skirt([40, 200, 206], length=0.85, top=-0.02, hem=(2.8, 1.8), hem_c=[250, 236, 80])
        + [_p('head', [0.3, 0.05, 0.3], [s * 0.68, -0.4, -0.16], rot=[90, 0, 0], c=[250, 236, 80], shape='cyl', shiny=True) for s in (-1, 1)]
        + [bracelet('larm', c, y) for c, y in (([250, 236, 80], -0.52), (MAG, -0.68), ([60, 240, 150], -0.84))]
        + [_p(leg, [1.16, 0.18, 1.16], [0, -0.28 - 0.2 * k, 0], c=(MAG if k % 2 else [60, 240, 150])) for leg in ('rleg', 'lleg') for k in range(3)]
        + shoes(WHITE, [230, 230, 236], h=0.24),
        "scale": 1.0}

# The Miller twins: same denim dungarees, same rainbow tee; she got the song (nine, taller), he didn't (still eight, shorter)
DEN = {'color': [70, 116, 178], 'pattern': 'denim'}


def dungarees(patch):
    o = [_p('torso', [1.3, 1.1, 0.07], [0, -0.42, -0.545], fabric=DEN), _p('torso', [2.0, 0.7, 0.07], [0, -0.63, 0.545], fabric=DEN), _p('torso', [0.62, 0.42, 0.05], [0, -0.3, -0.6], c=[90, 138, 200])]
    for s in (-1, 1):
        o += [_p('torso', [0.2, 0.94, 0.06], [s * 0.5, 0.55, -0.525], c=[58, 98, 156]), _p('torso', [0.2, 1.34, 0.06], [s * 0.5, 0.36, 0.525], c=[58, 98, 156]), _p('torso', [0.2, 0.05, 1.12], [s * 0.5, 1.026, 0], c=[58, 98, 156]),
              _p('torso', [0.16, 0.16, 0.07], [s * 0.5, 0.04, -0.6], c=[240, 200, 80], shape='ball', shiny=True)]
    for leg in ('rleg', 'lleg'):
        o += [_p(leg, [1.1, 1.52, 1.1], [0, 0.25, 0], fabric=DEN), ring(leg, [150, 186, 226], -0.5, h=0.16, grow=0.02)]
    return o + patch


RB = {"style": "tee", "color": [236, 74, 66], "color2": [252, 214, 70], "pattern": "stripes"}
twing = {"name": "Miller twin (nine)", "role": "the twin who got a song", "skin": [240, 204, 164], "faceStyle": "twing12", "face": "happy", "hair": "twin_buns", "hairColor": [30, 24, 28], "hatColor": [236, 74, 66],
         "shirt": RB, "pants": {"style": "pants", "color": [70, 116, 178]}, "num": None, "layers": dungarees(star_pin([252, 214, 70], 0, -0.3, z=-0.65)) + shoes([236, 74, 66], WHITE, h=0.26), "scale": 0.8}
twinb = {"name": "Miller twin (eight)", "role": "the twin nobody sang to; still eight", "skin": [240, 204, 164], "faceStyle": "twinb12", "face": "smile", "hair": "bowl_cut", "hairColor": [30, 24, 28],
         "shirt": RB, "pants": {"style": "pants", "color": [70, 116, 178]}, "num": None, "layers": dungarees(heart([236, 74, 66], 0, -0.3, z=-0.65)) + shoes([252, 214, 70], WHITE, h=0.26), "scale": 0.68}

# The lady at the bus station: a kind stranger: long violet coat with big buttons, a yellow scarf, beret
VIO = [122, 84, 168]
lady = {"name": "The lady at the bus station", "role": "a kind stranger; starts to sing for Ren", "skin": [172, 118, 80], "faceStyle": "lady12", "face": "smile", "hair": "beret_plait", "hairColor": [34, 24, 26], "hatColor": [96, 58, 140],
        "shirt": {"style": "long", "color": VIO}, "pants": {"style": "pants", "color": [52, 48, 66]}, "num": None,
        "layers": coat(VIO, length=2.0, open_w=0.06) + sleeves(VIO, 1.84, cuff=[96, 62, 138], cuff_h=0.24) + round_skirt(VIO, length=1.2, top=0.04, hem=(2.96, 1.94), hem_c=[96, 62, 138]) + [ring('torso', [96, 62, 138], -0.85, h=0.2, grow=0.04, w=2.0, d=1.0)]
        + buttons([250, 224, 150], -0.24, [0.3, -0.1, -0.5], z=-0.62, size=0.17) + buttons([250, 224, 150], 0.24, [0.3, -0.1, -0.5], z=-0.62, size=0.17)
        + [_p('torso', [1.56, 0.3, 1.36], [0, 1.02, 0], c=[250, 204, 70], shape='ball'), _p('torso', [1.36, 0.24, 1.3], [0, 1.16, 0], c=[240, 188, 50], shape='ball'),
           _p('torso', [0.34, 0.3, 0.26], [-0.44, 0.98, -0.62], c=[240, 188, 50], shape='ball'),
           _p('torso', [0.3, 0.9, 0.07], [-0.5, 0.52, -0.67], rot=[0, 0, -4], c=[250, 204, 70]), _p('torso', [0.34, 0.1, 0.11], [-0.53, 0.1, -0.68], rot=[0, 0, -4], c=[226, 120, 60]),
           _p('torso', [0.28, 0.7, 0.07], [-0.36, 0.62, -0.63], rot=[0, 0, 7], c=[240, 188, 50])]
        + shoes([88, 40, 44], [48, 24, 26], h=0.36),
        "scale": 1.0}

CAST = [("ren", ren, "REN", 0), ("mom", mom, "MOM", 0.2), ("otis", otis, "OTIS (82)", 0.08), ("otisboy", otisboy, "OTIS (KID)", 0.08), ("duffy", duffy, "MRS. DUFFY", 0.14),
        ("mailman", mailman, "THE MAILMAN", 0.12), ("bell", bell, "MISS BELL", 0.16), ("twing", twing, "MILLER TWIN (9)", 0.08), ("twinb", twinb, "MILLER TWIN (8)", 0.08), ("lady", lady, "BUS STATION LADY", 0.1),
        ("otisman", otisman, "OTIS (20)", 0.08)]
for k, spec, _, spread in CAST:
    if spread:
        spec['armSpread'] = spread
for _, spec, _, _ in CAST:                                      # trouser legs, socks and boots: never flush with the leg's top or with the other leg's
    for q in spec.get('layers', []):
        if q['on'] in ('rleg', 'lleg') and q.get('shape') == 'block':
            if abs(q['pos'][1] + q['size'][1] / 2 - 1) < 0.02:
                q['size'][1] -= 0.03
                q['pos'][1] -= 0.015
            if q['on'] == 'lleg':
                q['pos'] = [q['pos'][0], q['pos'][1] + 0.012, q['pos'][2] - 0.008]
            q['size'], q['pos'] = [round(v, 4) for v in q['size']], [round(v, 4) for v in q['pos']]
A = {k: v for k, v, _, _ in CAST}
json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
os.makedirs(f'{D}/sheets', exist_ok=True)
item = lambda v, lab, views, **kw: {"label": lab, "actor": v, "face": v.get('face', 'smile'), "views": views, **kw}
W4 = ["front", "3/4", "side", "back"]
json.dump([item(v, l, ["front"]) for k, v, l, _ in CAST if k != 'otisman'], open(f'{D}/sheets/lineup_items.json', 'w'))
body = [c for c in CAST if c[0] != 'ren']
heads = [c for c in CAST if c[0] not in ('ren', 'otisboy', 'otisman')]
for part in (0, 1):
    json.dump([item(v, l, W4) for k, v, l, _ in body[part::2]], open(f'{D}/sheets/body{part + 1}_items.json', 'w'))
    json.dump([item(v, l, W4, h=2.8, y=3.744 * v.get('scale', 1)) for k, v, l, _ in heads[part::2]], open(f'{D}/sheets/heads{part + 1}_items.json', 'w'))
json.dump([[l.title(), v.get('faceStyle', 'classic'), v['skin']] for k, v, l, _ in CAST], open(f'{D}/sheets/faces_rows.json', 'w'))
print('cast:', ', '.join(f"{k} {len(v.get('layers', []))}" for k, v, _, _ in CAST))
