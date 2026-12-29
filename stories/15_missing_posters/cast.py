"""Story 15 "Missing Posters" cast: 3D layered and sculpted clothing -> cast_actors.json + the sheet item lists. Run from the repo root."""
import json
import math
import os
import sys

sys.path.insert(0, 'tools')
from layers import *
from layers import _p, T

D = 'stories/15_missing_posters'
ren = json.load(open('shared/characters.json'))['ren']
WHITE, CREAM, PURPLE, PURPLE_D = [250, 250, 248], [246, 236, 214], [138, 74, 206], [112, 56, 178]
sc = lambda ref, i, on, c, **kw: {'on': on, 'shape': 'mesh', 'ref': ref, 'refI': i, 'baked': True, 'size': [1, 1, 1], 'pos': [0, 0, 0], 'c': list(c), **kw}
tor = lambda on, size, pos, rot, c, tube=0.1, **kw: _p(on, size, pos, rot=rot, c=c, shape='torus', tube=tube, **kw)


def shoes(c, sole, h=0.3, lace=None, legs=('rleg', 'lleg')):
    out = []
    for leg in legs:
        out += [ring(leg, c, -1 + h / 2 + 0.05, h=h, grow=0.03), ring(leg, sole, -0.965, h=0.09, grow=0.09), _p(leg, [1.1, h * 0.72, 0.2], [0, -1 + h * 0.36 + 0.09, -0.68], c=c), _p(leg, [1.16, 0.09, 0.22], [0, -0.965, -0.7], c=sole)]
        if lace:
            out += [_p(leg, [0.46, 0.05, 0.05], [0, -1 + h * 0.72 + 0.16 + 0.08 * k, -0.62], rot=[0, 0, r], c=lace) for k, r in ((0, 7), (1, -7))]
    return out


def tape(on, w, pos, rz=0, h=0.2, c=PURPLE, rx=0, ry=0):
    """one strip of purple tape, its torn ends a shade darker"""
    q = [_p(on, [w, h, 0.03], pos, rot=[rx, ry, rz], c=c, shiny=True)]
    return q


def robe(c, belt, length=1.5, cuff=None):
    """a towelling bathrobe: closed coat, shawl collar, belt with two hanging ends"""
    return coat(c, length=2.0, open_w=0.14) + sleeves(c, 1.86, cuff=cuff or belt, cuff_h=0.26) + round_skirt(c, length=length, top=0.06, hem=(3.0, 2.0), hem_c=cuff or belt) \
        + [_p('torso', [0.24, 1.0, 0.07], [s * 0.27, 0.53, -0.63], rot=[0, 0, -s * 20], c=cuff or belt) for s in (-1, 1)] \
        + [ring('torso', belt, -0.82, h=0.2, grow=0.07, w=2.0, d=1.0), _p('torso', [0.24, 0.2, 0.14], [0.12, -0.82, -0.7], c=belt, shape='ball')] \
        + [_p('hips', [0.13, 0.7, 0.05], [0.12 + s * 0.12, -0.24, -0.92], rot=[8, 0, s * 10], c=belt) for s in (-1, 1)]


def pyjamas(fab, trim, pocket=True):
    """a pyjama jacket: collar, piping, buttons, breast pocket"""
    return coat(fab, length=2.0, open_w=0.05) + sleeves(fab, 1.86, cuff=trim, cuff_h=0.12) + flat_collar(trim) + buttons(trim, 0.0, [0.35, 0.0, -0.35, -0.7], z=-0.64, size=0.13) \
        + ([_p('torso', [0.48, 0.44, 0.05], [0.55, 0.22, -0.61], fabric=fab), _p('torso', [0.5, 0.07, 0.07], [0.55, 0.45, -0.622], c=trim)] if pocket else []) + leg_cuffs(trim, y=-0.62, h=0.1)


# ---- SHERIFF BARLOW: the nicest man in town. Long brown duster, gold star, perfect hair. He always carries his big brown hat and never puts it on
KHAKI, BARK, HAIDE = [206, 176, 126], [74, 48, 32], [44, 26, 16]
bw = lambda i, on, c, **kw: sc('barlow_wear', i, on, c, **kw)
COAT = [74, 47, 30]
barlow = {"name": "Sheriff Barlow", "role": "the nicest man in town; guards your door all night, holding his big brown hat; he is what takes people: the hat has no bottom", "skin": [230, 180, 146], "faceStyle": "barlow15", "face": "smile",
          "hair": "sheriff_wave", "hairColor": [92, 60, 40], "hairColor2": [176, 164, 154],
          "shirt": {"style": "long", "color": KHAKI}, "pants": {"style": "pants", "color": [62, 50, 44]}, "num": None,
          "layers": [_p('torso', [0.12, 1.9, 0.04], [0, 0.0, -0.516], c=[186, 154, 104])] + buttons([240, 226, 190], 0.0, [0.55, 0.2, -0.15, -0.5], z=-0.55, size=0.09) + [q for q in flat_collar([220, 192, 142])]
          + [_p('torso', [0.2, 0.17, 0.09], [0, 0.84, -0.66], c=[40, 92, 96], shape='ball', shiny=True)] + [_p('torso', [0.045, 0.62, 0.04], [s * 0.075, 0.5, -0.61], rot=[0, 0, s * 6], c=[30, 24, 22]) for s in (-1, 1)] + [_p('torso', [0.07, 0.13, 0.06], [s * 0.115, 0.18, -0.61], rot=[0, 0, s * 6], c=[206, 210, 218], shiny=True) for s in (-1, 1)]     # bolo tie with a turquoise stone
          + [bw(0, 'torso', COAT), bw(1, 'torso', HAIDE), bw(3, 'hips', COAT), bw(5, 'torso', [236, 190, 72], shiny=True)] + sleeves(COAT, 1.86, cuff=HAIDE, cuff_h=0.3) + [bw(2, a, COAT) for a in ('rarm', 'larm')]
          + [ring('torso', [42, 26, 18], -0.88, h=0.2, grow=-0.06, w=2.0, d=1.0), _p('torso', [0.5, 0.3, 0.07], [0, -0.88, -0.585], c=[236, 190, 72], shape='ball', shiny=True), _p('torso', [0.3, 0.17, 0.05], [0, -0.88, -0.625], c=[176, 130, 44], shape='ball', shiny=True)]       # the belt and its big buckle
          + [bw(4, 'head', [150, 122, 98])] + [bw(k, leg, c, **kw) for leg in ('rleg', 'lleg') for k, c, kw in ((6, [124, 70, 36], {}), (7, [38, 24, 18], {}), (8, [206, 208, 214], {'shiny': True}))]
          + [_p('torso', [0.36, 0.5, 0.09], [0.6, 0.3, -0.7], c=[22, 20, 24]), _p('torso', [0.37, 0.05, 0.1], [0.6, 0.43, -0.7], c=[190, 40, 46]), _p('torso', [0.045, 0.42, 0.045], [0.82, 0.42, -0.71], c=[236, 190, 72], shiny=True)]      # the little black notebook and its pencil, out of the breast pocket
          + [tor('hips', [0.34, 0.34, 0.4], [-0.86, -0.12, -0.78], [0, 14, 0], [206, 210, 218], tube=0.05, shiny=True)] + [_p('hips', [0.075, 0.4, 0.03], [-0.86 + 0.09 * k, -0.44, -0.8 - 0.012 * k], rot=[8, 0, 14 * k], c=c, shiny=True) for k, c in ((-1, [214, 176, 84]), (0, [206, 210, 218]), (1, [170, 110, 60]))],      # everybody's keys
          "armSpread": 0.1, "scale": 1.14}
barlow_night = {**barlow, "name": "Sheriff Barlow (nine o'clock)", "faceStyle": "barlow15n"}

# ---- GOLDIE: two years in hiding: a mop of golden ringlets, glasses held together with purple tape, a teal denim jacket patched with it, odd boots, a tube full of posters
TEAL = {'color': [38, 128, 138], 'pattern': 'denim'}
SKIN_G = [244, 200, 164]


def glasses(taped=True, c=(48, 36, 40)):
    o = []
    for s in (-1, 1):
        o += [tor('head', [0.42, 0.42, 0.5], [s * 0.255, 0.165, -0.645], [0, s * -18, 0], c, tube=0.075, shiny=True),
              _p('head', [0.05, 0.06, 0.66], [s * 0.66, 0.2, -0.3], rot=[0, s * 9, 0], c=c)]
    o.append(_p('head', [0.12, 0.05, 0.05], [0, 0.2, -0.71], c=c))
    if taped:
        o += [_p('head', [0.13, 0.15, 0.1], [0, 0.2, -0.715], rot=[0, 0, 5], c=PURPLE, shiny=True), _p('head', [0.05, 0.17, 0.03], [0.05, 0.2, -0.765], rot=[0, 0, -12], c=PURPLE_D, shiny=True),
              _p('head', [0.1, 0.13, 0.17], [-0.62, 0.2, -0.46], rot=[0, -9, 6], c=PURPLE, shiny=True)]
    return o


def sun(x=0, y=0.12, z=-0.525):
    o = [_p('torso', [0.52, 0.52, 0.04], [x, y, z], c=[244, 130, 40], shape='ball')]
    return o + [_p('torso', [0.07, 0.17, 0.03], [x + 0.38 * math.sin(a), y + 0.38 * math.cos(a), z + 0.004], rot=[0, 0, -math.degrees(a)], c=[244, 130, 40]) for a in [k * math.pi / 4 for k in range(8)]]


gw = lambda i, on, c, **kw: sc('goldie_wear', i, on, c, **kw)
goldie = {"name": "Goldie", "role": "Ren's big sister; disappeared two years ago; the only one who ever climbed out of the hat; hangs the posters", "skin": SKIN_G, "faceStyle": "goldie15", "face": "neutral",
          "hair": "goldie_wild", "hairColor": [232, 158, 44],
          "shirt": {"style": "tee", "color": [255, 220, 96]}, "pants": {"style": "pants", "color": [58, 62, 88]}, "num": None,
          "layers": sun() + coat(TEAL, length=1.86, open_w=0.92) + sleeves(TEAL, 1.3, cuff=[150, 196, 200], cuff_h=0.24) + zip_edges([24, 92, 102], 0.92, length=1.86) + [gw(0, 'torso', [246, 232, 204])]
          + [_p('torso', [0.44, 0.1, 0.05], [s * 0.72, 0.4, -0.61], c=[24, 92, 102]) for s in (-1, 1)] + buttons([236, 200, 110], 0.72, [0.4], z=-0.64) + buttons([236, 200, 110], -0.72, [0.4], z=-0.64)
          + tape('torso', 0.42, [0.74, -0.18, -0.6], 38) + tape('torso', 0.42, [0.74, -0.18, -0.625], -44, c=PURPLE_D) + tape('torso', 0.5, [-0.72, -0.5, -0.6], 12) + tape('torso', 0.8, [0.3, -0.3, 0.6], -20) + tape('torso', 0.62, [-0.45, -0.62, 0.6], 26, c=PURPLE_D)          # rips in the jacket, taped
          + [ring('larm', PURPLE, 0.5, h=0.22, grow=0.07), ring('larm', PURPLE_D, 0.33, h=0.16, grow=0.08)]
          + [ring(a, [64, 58, 66], -0.72, h=0.4, grow=-0.02) for a in ('rarm', 'larm')]                                                          # fingerless gloves
          + [_p('hips', [0.86, 0.34, 0.86], [-0.78, -0.42, -0.74], rot=[90, 0, 0], c=PURPLE, shape='cyl', shiny=True), _p('hips', [0.52, 0.36, 0.52], [-0.78, -0.42, -0.74], rot=[90, 0, 0], c=[214, 190, 150], shape='cyl'), _p('hips', [0.44, 0.38, 0.44], [-0.78, -0.42, -0.74], rot=[90, 0, 0], c=[40, 34, 40], shape='cyl'),
             _p('hips', [0.08, 0.36, 0.05], [-0.78, -0.02, -0.76], c=[92, 58, 36])]                                                                 # the roll of purple tape hanging from her belt
          + [ring('torso', [92, 58, 36], -0.9, h=0.16, grow=0.03, w=2.0, d=1.0), _p('torso', [0.26, 0.2, 0.06], [0, -0.9, -0.61], c=[206, 210, 218], shiny=True)]
          + [ring('rleg', PURPLE, 0.06, h=0.36, grow=-0.06), ring('rleg', PURPLE_D, -0.12, h=0.1, grow=-0.04), _p('lleg', [0.5, 0.32, 0.03], [0.1, 0.3, -0.52], rot=[0, 0, -9], c=SKIN_G), _p('lleg', [0.62, 0.05, 0.03], [0.1, 0.46, -0.53], rot=[0, 0, -7], c=[210, 214, 226]), _p('lleg', [0.58, 0.05, 0.03], [0.1, 0.14, -0.53], rot=[0, 0, -11], c=[210, 214, 226])]
          + [ring('rleg', [206, 60, 52], -0.6, h=0.72, grow=0.0), ring('rleg', [240, 230, 214], -0.27, h=0.1, grow=0.06), ring('rleg', [240, 230, 214], -0.955, h=0.09, grow=0.09), _p('rleg', [1.08, 0.36, 0.3], [0, -0.77, -0.68], c=[206, 60, 52])]                  # one red rubber boot ...
          + [ring('lleg', [70, 150, 86], -0.62, h=0.66, grow=0.0), ring('lleg', [250, 214, 90], -0.32, h=0.1, grow=0.06), ring('lleg', [250, 214, 90], -0.955, h=0.09, grow=0.09), _p('lleg', [1.08, 0.36, 0.3], [0, -0.77, -0.68], c=[70, 150, 86]), _p('lleg', [1.12, 0.12, 0.33], [0, -0.69, -0.685], c=PURPLE, shiny=True)]    # ... and one green one, taped
          + [gw(1, 'torso', [190, 148, 102]), gw(2, 'torso', [246, 238, 216])] + [_p('torso', [0.17, 2.36, 0.05], [0.02, 0.02, -0.665], rot=[0, 0, 41], c=[92, 58, 36]), _p('torso', [0.17, 0.05, 1.42], [-0.78, 1.18, 0.02], c=[92, 58, 36])]
          + glasses(),
          "armSpread": 0.1, "scale": 0.98}
goldie_past = {"name": "Goldie (two years ago)", "role": "the girl on the first poster", "skin": SKIN_G, "faceStyle": "goldie15k", "face": "happy", "hair": "goldie_bunches", "hairColor": [232, 158, 44],
               "shirt": {"style": "tee", "color": [250, 250, 246], "color2": [246, 160, 70], "pattern": "stripes"}, "pants": {"style": "none"}, "num": None,
               "layers": round_skirt([246, 196, 70], length=1.0, top=0.05, hem=(3.0, 2.0), hem_c=WHITE) + [_p('torso', [1.2, 1.0, 0.06], [0, -0.4, -0.545], c=[246, 196, 70])] + [_p('torso', [0.2, 1.1, 0.06], [s * 0.45, 0.5, -0.525], c=[246, 196, 70]) for s in (-1, 1)] + [_p('torso', [0.2, 0.05, 1.12], [s * 0.45, 1.026, 0], c=[246, 196, 70]) for s in (-1, 1)] + [_p('torso', [0.2, 1.9, 0.06], [s * 0.45, 0.06, 0.525], c=[246, 196, 70]) for s in (-1, 1)]
               + buttons([246, 130, 60], 0.45, [0.0], z=-0.59, size=0.16) + buttons([246, 130, 60], -0.45, [0.0], z=-0.59, size=0.16) + [ring('torso', [246, 196, 70], -0.88, h=0.2, grow=0.05, w=2.0, d=1.0)]
               + [_p(leg, [1.1, 0.5, 1.1], [0, -0.5, 0], c=WHITE) for leg in ('rleg', 'lleg')] + shoes([226, 74, 62], WHITE, h=0.26, lace=WHITE) + glasses(),
               "armSpread": 0.12, "scale": 0.84}

# ---- MOM: waits by the window every night: messy bun with a grey streak, chunky rose cardigan over a flowered night dress, bunny slippers, a locket with Goldie's picture
FLO = {'color': [250, 244, 232], 'color2': [226, 120, 130], 'color3': [120, 160, 120], 'pattern': 'floral'}
ROSE = {'color': [178, 100, 112], 'pattern': 'knitfine'}
mom = {"name": "Mom", "role": "still waits by the window; \"You only hang a missing poster for someone you want back\"", "skin": [240, 194, 160], "faceStyle": "mom15", "face": "sad", "hair": "messy_bun", "hairColor": [148, 94, 52],
       "shirt": {"style": "dress", **FLO}, "pants": {"style": "none"}, "num": None,
       "layers": round_skirt(FLO, length=1.62, top=0.02, waist=(2.2, 1.24), hem=(2.62, 1.66), hem_c=[240, 206, 206]) + coat(ROSE, length=2.0, open_w=0.86, depth=2) + sleeves(ROSE, 1.62, cuff=[152, 78, 92], cuff_h=0.3)
       + [sc('mom_wear', 0, 'hips', [178, 100, 112]), sc('mom_wear', 2, 'torso', [178, 100, 112])] + [sc('mom_wear', 1, leg, [250, 246, 240]) for leg in ('rleg', 'lleg')]
       + [_p(leg, [0.09, 0.11, 0.05], [s * 0.18, -0.66, -1.03], c=[40, 30, 34], shape='ball') for leg in ('rleg', 'lleg') for s in (-1, 1)] + [_p(leg, [0.12, 0.09, 0.07], [0, -0.77, -1.06], c=[240, 140, 156], shape='ball') for leg in ('rleg', 'lleg')]
       + [_p('torso', [0.045, 0.045, 0.045], [0.31 * math.sin(a), 0.62 + 0.36 * math.cos(a), -0.565], c=[232, 190, 84], shape='ball', shiny=True) for a in [math.radians(v) for v in range(76, 285, 13)]] + [_p('torso', [0.25, 0.28, 0.08], [0, 0.17, -0.58], c=[232, 190, 84], shape='ball', shiny=True), _p('torso', [0.13, 0.15, 0.05], [0, 0.175, -0.61], c=[246, 190, 66], shape='ball')],
       "armSpread": 0.14, "scale": 1.0}

# ---- THE TEN who fell out of the hat: all taken from home at nine in the evening, so all of them in what they wore to bed
STRIPE = lambda a, b: {'color': a, 'color2': b, 'pattern': 'stripes'}
nana = {"name": "Nana in curlers", "skin": [226, 172, 138], "faceStyle": "granny", "face": "smile", "hair": "curlers_scarf", "hairColor": [214, 210, 214], "hatColor": [240, 130, 160], "shirt": {"style": "long", "color": [246, 170, 190]}, "pants": {"style": "none"}, "num": None,
        "layers": robe([246, 170, 190], [230, 110, 146], length=1.62) + shoes([230, 110, 146], WHITE, h=0.24), "armSpread": 0.14, "scale": 0.92}
gramps = {"name": "The man in the nightcap", "skin": [240, 204, 180], "faceStyle": "elder", "face": "shock", "hair": "nightcap", "hairColor": [226, 226, 230], "hatColor": [84, 120, 180], "shirt": {"style": "long", **STRIPE([240, 244, 250], [120, 156, 206])}, "pants": {"style": "none"}, "num": None,
          "layers": round_skirt(STRIPE([240, 244, 250], [120, 156, 206]), length=1.5, top=0.02, waist=(2.3, 1.3), hem=(2.8, 1.8)) + flat_collar(WHITE) + buttons([84, 120, 180], 0.0, [0.3, 0.0, -0.3], z=-0.54) + [ring(a, WHITE, -0.6, h=0.1, grow=-0.05) for a in ('rarm', 'larm')] + shoes([150, 96, 58], [96, 60, 36], h=0.2), "armSpread": 0.12, "scale": 0.96}
DINO = [94, 172, 88]
dino = {"name": "The boy in the dinosaur pajamas", "skin": [200, 146, 104], "faceStyle": "tooth15", "face": "shock", "hair": "bowl_cut", "hairColor": [44, 30, 24], "shirt": {"style": "long", "color": DINO}, "pants": {"style": "pants", "color": DINO}, "num": None,
        "layers": [_p('torso', [1.2, 1.5, 0.08], [0, -0.15, -0.54], c=[226, 240, 170], shape='ball'), _p('torso', [0.06, 1.9, 0.05], [0, 0.0, -0.585], c=[70, 134, 70])] + [sc('dino_hood', 0, 'torso', DINO), sc('dino_hood', 1, 'torso', [250, 190, 70]), sc('dino_hood', 2, 'hips', DINO)]
        + sleeves(DINO, 1.7, cuff=[70, 134, 70], cuff_h=0.12) + [_p(leg, [0.24, 0.2, 0.24], [x, -0.92, -0.58], c=[250, 246, 230], shape='ball') for leg in ('rleg', 'lleg') for x in (-0.3, 0, 0.3)], "armSpread": 0.1, "scale": 0.74}
STAR = {'color': [70, 60, 130], 'color2': [255, 224, 110], 'pattern': 'stars'}
star = {"name": "The girl in the star pajamas", "skin": [122, 78, 54], "faceStyle": "enilittle", "face": "happy", "hair": "afro_puffs", "hairColor": [30, 22, 22], "hatColor": [255, 214, 90], "shirt": {"style": "long", **STAR}, "pants": {"style": "pants", **STAR}, "num": None,
        "layers": pyjamas(STAR, [255, 224, 110], pocket=False) + shoes([255, 150, 170], WHITE, h=0.24), "armSpread": 0.08, "scale": 0.72}
star["faceStyle"] = "twing12"
bath = {"name": "The man from the shower", "skin": [206, 150, 112], "faceStyle": "confident", "face": "shock", "hair": "shower_cap", "hairColor": [70, 46, 30], "shirt": {"style": "long", "color": WHITE}, "pants": {"style": "none"}, "num": None,
        "layers": robe([244, 246, 248], [120, 190, 214], length=1.2) + shoes([120, 190, 214], WHITE, h=0.18), "armSpread": 0.14, "scale": 1.05}
mask = {"name": "The woman with the cucumbers", "skin": [250, 220, 200], "faceStyle": "lady", "face": "neutral", "hair": "towel_turban", "hairColor": [120, 60, 40], "shirt": {"style": "long", "color": [60, 168, 160]}, "pants": {"style": "none"}, "num": None,
        "layers": robe([60, 168, 160], [250, 214, 150], length=1.56) + shoes([250, 148, 160], WHITE, h=0.22) + [_p('head', [0.27, 0.05, 0.27], [s * 0.235, 0.16, -0.575], rot=[90, 0, s * 22], c=[60, 128, 56], shape='cyl') for s in (-1, 1)] + [_p('head', [0.235, 0.05, 0.235], [s * 0.237, 0.16, -0.585], rot=[90, 0, s * 22], c=[206, 236, 160], shape='cyl') for s in (-1, 1)], "armSpread": 0.14, "scale": 0.98}
PLD = {'color': [190, 50, 56], 'color2': [40, 60, 110], 'pattern': 'plaid'}
gamer = {"name": "The gamer", "skin": [104, 68, 48], "faceStyle": "leo9", "face": "neutral", "hair": "twists_phones", "hairColor": [28, 22, 22], "hatColor": [70, 210, 160], "shirt": {"style": "long", "color": [92, 96, 110]}, "pants": {"style": "pants", **PLD}, "num": None,
         "layers": coat([92, 96, 110], length=1.96, open_w=0.04) + sleeves([92, 96, 110], 1.86, cuff=[66, 70, 82], cuff_h=0.18) + [_p('torso', [1.1, 0.6, 0.12], [0, -0.52, -0.64], c=[80, 84, 98]), _p('torso', [1.5, 0.3, 1.2], [0, 1.02, 0.1], c=[80, 84, 98], shape='ball')] + [_p('torso', [0.05, 0.5, 0.05], [s * 0.2, 0.62, -0.66], c=WHITE) for s in (-1, 1)] + star_pin([70, 210, 160], 0, 0.12, z=-0.64) + shoes([240, 240, 244], [70, 210, 160], h=0.22), "armSpread": 0.08, "scale": 0.96}
BLUE = STRIPE([92, 130, 190], [236, 242, 250])
barber = {"name": "The barber", "skin": [224, 172, 134], "faceStyle": "gent15", "face": "neutral", "hair": "pompadour", "hairColor": [46, 32, 26], "shirt": {"style": "long", **BLUE}, "pants": {"style": "pants", **BLUE}, "num": None, "layers": pyjamas(BLUE, [40, 66, 120]) + pencil_mustache([46, 32, 26]) + shoes([120, 50, 46], [70, 30, 28], h=0.22), "armSpread": 0.1, "scale": 1.02}
MOON = {'color': [250, 210, 120], 'color2': [255, 250, 230], 'pattern': 'polka'}
teach = {"name": "The teacher", "skin": [176, 118, 82], "faceStyle": "lady12", "face": "shock", "hair": "sleepmask_pony", "hairColor": [60, 36, 28], "hatColor": [60, 60, 110], "shirt": {"style": "long", **MOON}, "pants": {"style": "pants", **MOON}, "num": None, "layers": pyjamas(MOON, [236, 130, 70]) + shoes([236, 130, 70], WHITE, h=0.22), "armSpread": 0.1, "scale": 0.98}
SKY, NAVY = [150, 190, 226], [36, 50, 88]
HEART = {'color': [250, 246, 246], 'color2': [226, 60, 80], 'pattern': 'polka'}
mail = {"name": "The mailman", "skin": [250, 214, 184], "faceStyle": "mail12", "face": "shock", "hair": "mail_cap", "hairColor": [196, 110, 50], "hatColor": NAVY, "shirt": {"style": "long", "color": SKY}, "pants": {"style": "none"}, "num": None,
        "layers": flat_collar([170, 206, 238]) + tie(NAVY, z=-0.6) + sleeves(SKY, 1.86, cuff=NAVY, cuff_h=0.1) + [_p(leg, [1.14, 0.9, 1.14], [0, 0.53, 0], fabric=HEART) for leg in ('rleg', 'lleg')] + [_p(leg, [1.08, 0.78, 1.08], [0, -0.59, 0], c=[50, 50, 58]) for leg in ('rleg', 'lleg')] + [ring(leg, [226, 60, 80], -0.18, h=0.07, grow=-0.02) for leg in ('rleg', 'lleg')], "armSpread": 0.08, "scale": 1.0}
TEN = {'nana': nana, 'gramps': gramps, 'dino': dino, 'star': star, 'bath': bath, 'mask': mask, 'gamer': gamer, 'barber': barber, 'teach': teach, 'mail': mail}
for v in TEN.values():
    v['role'] = 'one of the ten people who fall out of the hat'

# what they hold: [model, bone, offset, rot, scale] + the pose that goes with it
HOLD = {'barlow': {'pose': {'rSx': 0.62, 'rSz': -0.36, 'lSx': 0.62, 'lSz': 0.36}, 'attach': [{'model': 'big_hat', 'bone': 'torso', 'offset': [0, -1.5, -1.5], 'rot': [10, 0, 0], 'scale': 0.92}]},
        'dino': {'pose': {'lSx': 0.9, 'lSz': 0.25}, 'attach': [{'model': 'teddy', 'bone': 'lhand', 'offset': [0.1, -0.2, -0.42], 'rot': [-50, 0, 0], 'scale': 1.0}]},
        'bath': {'pose': {'rSx': 1.2}, 'attach': [{'model': 'rubber_duck', 'bone': 'rhand', 'offset': [0, -0.12, -0.5], 'rot': [-70, 0, 0], 'scale': 1.0}]},
        'gamer': {'pose': {'rSx': 1.1, 'rSz': -0.3, 'lSx': 1.1, 'lSz': 0.3}, 'attach': [{'model': 'controller', 'bone': 'torso', 'offset': [0, -0.1, -1.7], 'rot': [30, 0, 0], 'scale': 1.0}]},
        'barber': {'pose': {'rSx': 1.3}, 'attach': [{'model': 'comb', 'bone': 'rhand', 'offset': [0, -0.1, -0.56], 'rot': [-80, 0, 0], 'scale': 1.0}]},
        'star': {'pose': {'rSx': 1.35, 'rSz': -0.2}, 'attach': [{'model': 'toothbrush', 'bone': 'rhand', 'offset': [0, 0.1, -0.56], 'rot': [-80, 0, 0], 'scale': 1.0}]},
        'gramps': {'pose': {'lSx': 1.2}, 'attach': [{'model': 'night_candle', 'bone': 'lhand', 'offset': [0, -0.1, -0.55], 'rot': [-70, 0, 0], 'scale': 0.9}]}}
HOLD['barlow_night'] = HOLD['barlow']

mail_day = {**mail, "pants": {"style": "pants", "color": NAVY}, "layers": flat_collar([170, 206, 238]) + tie(NAVY, z=-0.6) + sleeves(SKY, 1.86, cuff=NAVY, cuff_h=0.1) + strap_bag([110, 70, 40], [150, 94, 48], [126, 76, 36]) + shoes([40, 32, 30], [22, 20, 20], h=0.28)}
barber_day = {**barber, "shirt": {"style": "long", "color": WHITE}, "pants": {"style": "pants", "color": [50, 54, 70]}, "layers": vest([150, 46, 50]) + bowtie([30, 40, 80]) + sleeves(WHITE, 1.86, cuff=[206, 212, 224], cuff_h=0.14) + pencil_mustache([46, 32, 26]) + shoes([60, 36, 26], [34, 22, 18], h=0.26)}
barlow_capped = {**barlow_night, "hair": "bald"}                                  # with the hat pulled down over his head
barlow_big = {**barlow_night, "scale": 9.0}                                        # his face, seen from the bottom of the hat
A = {'mail_day': mail_day, 'barber_day': barber_day, 'barlow_capped': barlow_capped, 'barlow_big': barlow_big, 'ren': ren, 'barlow': barlow, 'barlow_night': barlow_night, 'goldie': goldie, 'goldie_past': goldie_past, 'mom': mom, **TEN}
for spec in A.values():                                                            # trouser legs, socks and boots: never flush with the leg's top or with the other leg's; no odd rounding
    for q in spec.get('layers', []):
        if q['on'] in ('rleg', 'lleg') and q.get('shape') == 'block':
            if abs(q['pos'][1] + q['size'][1] / 2 - 1) < 0.02:
                q['size'][1] -= 0.03; q['pos'][1] -= 0.015
            if q['on'] == 'lleg':
                q['pos'] = [q['pos'][0], q['pos'][1] + 0.012, q['pos'][2] - 0.008]
        q['size'], q['pos'] = [round(v, 4) for v in q['size']], [round(v, 4) for v in q['pos']]
if __name__ == '__main__':
    json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
    os.makedirs(f'{D}/sheets', exist_ok=True)
    W4 = ["front", "3/4", "side", "back"]
    it = lambda k, lab, views, **kw: {"label": lab, "actor": A[k], "face": A[k].get('face', 'smile'), "views": views, **HOLD.get(k, {}), **kw}
    J = lambda name, items: json.dump(items, open(f'{D}/sheets/{name}_items.json', 'w'))
    J('lineup', [it('ren', 'REN', ["front"]), it('barlow', 'SHERIFF BARLOW', ["front"], h=7.2), it('goldie', 'GOLDIE', ["front"]), it('mom', 'MOM', ["front"]), it('goldie_past', 'GOLDIE, TWO YEARS AGO', ["front"])])
    J('body1', [it('barlow', 'SHERIFF BARLOW', W4, h=7.4), it('goldie', 'GOLDIE', W4, h=6.8)])
    J('body2', [it('mom', 'MOM', W4, h=6.8), it('goldie_past', 'GOLDIE, TWO YEARS AGO', W4, h=5.8)])
    J('heads', [it('barlow', 'SHERIFF BARLOW', W4, h=2.9, y=3.744 * 1.14), it('goldie', 'GOLDIE', W4, h=3.4, y=3.744 * 0.98 - 0.1), it('mom', 'MOM', W4, h=3.1, y=3.744)])
    J('ten', [it(k, v['name'].upper(), ["front"], h=6.6 * max(0.85, v['scale'])) for k, v in TEN.items()])
    json.dump([[v['name'], v.get('faceStyle', 'classic'), v['skin']] for k, v in A.items() if k not in TEN and not k.endswith(('_day', '_capped', '_big'))], open(f'{D}/sheets/faces_rows.json', 'w'))
    print('cast:', ', '.join(f"{k} {len(v.get('layers', []))}" for k, v in A.items()))
