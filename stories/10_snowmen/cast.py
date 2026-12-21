"""Story 10 "Snowmen" cast specs with 3D layered clothing -> cast_actors.json and the sheet item lists. Run from the repo root."""
import json
import os
import sys

sys.path.insert(0, 'tools')
from layers import *
from layers import _p, T

D = 'stories/10_snowmen'
ren = json.load(open('shared/characters.json'))['ren']


def chevron_mustache(c):
    """a thick bristly chevron mustache: a wide bar over the lip, a little longer at the corners (3D, on the head)"""
    return [_p('head', [0.5, 0.16, 0.2], [0, -0.05, -0.6], c=c, shape='ball')] + \
        [_p('head', [0.2, 0.15, 0.16], [s * 0.24, -0.09, -0.58], rot=[0, 0, s * 24], c=c, shape='ball') for s in (-1, 1)]


def front_ridges(c, ys, depth=1, w=1.96):
    """puffer quilting: soft rolls across the front and back panels of a closed coat (never wider than the torso: no arm clipping)"""
    o = (depth - 1) * T
    out = []
    for y in ys:
        out.append(_p('torso', [w, 0.12, 0.08], [0, y, -0.5 - T - o - 0.03], c=c, shape='ball'))
        out.append(_p('torso', [w, 0.12, 0.08], [0, y, 0.5 + T + o + 0.03], c=c, shape='ball'))
    return out


# Mom: forest-green cable-knit long cardigan over a cream turtleneck, dark jeans, red slippers; ringlets + red knit headband
CARDI = {'color': [46, 104, 70], 'color2': [36, 86, 58], 'pattern': 'knit'}
mom = {"name": "Mom", "role": "'Don't get attached, Ren. Everything made of snow says goodbye.'",
       "skin": [198, 140, 104], "faceStyle": "mom10", "face": "smile",
       "hair": "waves_band", "hairColor": [96, 56, 34], "hatColor": [196, 44, 52],
       "shirt": {"style": "long", "color": [244, 236, 214], "pattern": "knitfine"},
       "pants": {"style": "jeans", "color": [44, 58, 96]}, "shoes": [190, 40, 48], "num": None,
       "layers": coat(CARDI, length=2.3, open_w=0.62) + sleeves(CARDI, 1.8, cuff=[36, 84, 56], cuff_h=0.2)
       + buttons([214, 190, 140], -0.4, [0.5, 0.0, -0.5], z=-0.5 - T - 0.03, size=0.13)
       + [_p('torso', [0.56, 0.46, 0.05], [s * 0.62, -0.62, -0.5 - T - 0.03], c=[36, 84, 56]) for s in (-1, 1)]     # patch pockets
       + [ring('torso', [244, 236, 214], 1.06, h=0.2, grow=-0.12)],                                                   # the turtleneck roll
       "scale": 1.02}

# Tess: purple puffer jacket (quilted rolls), a long mint scarf with a fringe, mint mittens, black leggings, white snow boots with fur cuffs
PUFF = [120, 70, 190]
MINT = [120, 220, 190]
tess = {"name": "Tess", "role": "Ren's best friend; builds a giant police-cap snowman; 'Ren, your snowman looks sick.'",
        "skin": [92, 58, 40], "faceStyle": "tess10", "face": "smile",
        "hair": "braids_muffs", "hairColor": [34, 24, 20], "hatColor": [255, 150, 200], "hairColor2": [236, 186, 60],
        "shirt": {"style": "long", "color": PUFF},
        "pants": {"style": "pants", "color": [30, 30, 36]}, "shoes": [244, 244, 248], "num": None,
        "layers": coat(PUFF, length=2.1, open_w=0.0) + zip_edges([230, 230, 236], 0.04, length=2.1)
        + front_ridges([104, 58, 170], (0.62, 0.22, -0.18, -0.58))
        + sleeves(PUFF, 1.7, cuff=MINT, cuff_h=0.3)
        + [ring(a, [104, 58, 170], y, h=0.1, grow=0.1) for a in ('rarm', 'larm') for y in (0.5, 0.0, -0.4)]
        + [ring('torso', MINT, 1.08, h=0.26, grow=0.06, w=1.6, d=0.9)]                                           # scarf round the neck
        + [_p('torso', [0.36, 1.3, 0.07], [0.42, 0.36, -0.5 - T - 0.07], rot=[0, 0, 6], c=MINT, fabric={'color': MINT, 'color2': [250, 250, 250], 'pattern': 'stripes'})]
        + [_p('torso', [0.06, 0.18, 0.04], [0.32 + k * 0.07, -0.36, -0.5 - T - 0.07], c=[250, 250, 250]) for k in range(5)]   # fringe
        + [ring(leg, [244, 244, 248], -0.6, h=0.84, grow=0.12) for leg in ('rleg', 'lleg')]                       # snow boots
        + [ring(leg, [236, 226, 210], -0.2, h=0.16, grow=0.22) for leg in ('rleg', 'lleg')],                      # fur cuffs
        "scale": 0.86}

# Mr. Patel: fluffy teal bathrobe (like his snowman's) over plaid flannel pyjamas, yellow rubber boots; trapper hat; chevron mustache
ROBE = {'color': [40, 150, 150], 'color2': [30, 128, 128], 'pattern': 'knitfine'}
patel = {"name": "Mr. Patel", "role": "neighbour; his snowman wears a bathrobe and just sleeps on the lawn",
         "skin": [150, 96, 64], "faceStyle": "patel10", "face": "smile",
         "hair": "ushanka", "hairColor": [150, 150, 154], "hatColor": [70, 44, 30], "hairColor2": [150, 112, 74],
         "shirt": {"style": "long", "color": [180, 50, 50], "color2": [40, 40, 60], "pattern": "plaid"},
         "pants": {"style": "pants", "color": [180, 50, 50], "color2": [40, 40, 60], "pattern": "plaid"}, "shoes": [250, 204, 40], "num": None,
         "layers": coat(ROBE, length=2.6, open_w=0.5) + lapels([30, 120, 120], 0.5) + sleeves(ROBE, 1.6, cuff=[30, 120, 120], cuff_h=0.26)
         + [_p('torso', [2.0, 0.18, 0.12], [0, -0.5, -0.5 - T - 0.05], c=[30, 120, 120]),                                 # belt, front only
            _p('torso', [0.26, 0.22, 0.16], [-0.42, -0.5, -0.66], c=[30, 120, 120], shape='ball'),
            _p('torso', [0.12, 0.6, 0.06], [-0.48, -0.86, -0.68], rot=[0, 0, -8], c=[30, 120, 120])]
         + [ring(leg, [250, 204, 40], -0.66, h=0.7, grow=0.14) for leg in ('rleg', 'lleg')]                            # rubber boots
         + chevron_mustache([44, 38, 36]),
         "scale": 1.06}

# Mrs. Holloway: FOUR sweaters (teal turtleneck, mustard, cranberry, a long grey cardigan), a long red-and-white striped scarf,
# a brown tweed skirt, fuzzy boots; white cloud bun with knitting needles, half-moon glasses, a red nose from the cold
TEAL, MUST, CRAN = [40, 140, 150], {'color': [222, 168, 50], 'color2': [196, 144, 40], 'pattern': 'knitfine'}, {'color': [160, 40, 64], 'color2': [130, 30, 50], 'pattern': 'knit'}
GREY = {'color': [150, 150, 156], 'color2': [124, 124, 130], 'pattern': 'knit'}
SCARF = {'color': [214, 40, 48], 'color2': [250, 250, 250], 'pattern': 'stripes'}
holloway = {"name": "Mrs. Holloway", "role": "never comes outside in winter; the kids say she's a witch who can't feel the cold",
            "skin": [242, 214, 196], "faceStyle": "holl10", "face": "smile",
            "hair": "cloud_bun_needles", "hairColor": [236, 236, 240], "hatColor": [220, 60, 120], "hairColor2": [70, 150, 220],
            "shirt": {"style": "long", "color": TEAL, "pattern": "knitfine"},
            "pants": {"style": "longskirt", "color": [120, 86, 60], "pattern": "plaid", "color2": [90, 62, 40]}, "shoes": [200, 170, 140], "num": None,
            "layers": coat(MUST, length=2.24, open_w=0.0, depth=1)                                    # sweater 2: the longest hem
            + coat(CRAN, length=2.0, open_w=0.0, depth=2)                                             # sweater 3
            + coat(GREY, length=2.7, open_w=0.9, depth=3) + buttons([90, 60, 40], -0.5, [0.5, 0.0, -0.5], z=-0.5 - 3 * T - 0.03, size=0.14)
            + [_p('torso', [0.5, 0.5, 0.05], [s * 0.72, -0.9, -0.5 - 3 * T - 0.03], c=[130, 130, 136]) for s in (-1, 1)]
            + sleeves(GREY, 1.62, cuff=CRAN['color'], cuff_h=0.12)
            + [ring(a, MUST['color'], -0.7, h=0.1, grow=0.1) for a in ('rarm', 'larm')]
            + [ring(a, TEAL, -0.8, h=0.1, grow=0.06) for a in ('rarm', 'larm')]
            + [ring('torso', TEAL, 1.12, h=0.26, grow=-0.1)]                                         # sweater 1: the turtleneck roll
            + [ring('torso', [214, 40, 48], 1.0, h=0.3, grow=0.3, w=1.5, d=0.8)]                    # the scarf wrapped round the neck
            + [_p('torso', [0.4, 1.7, 0.07], [x, 0.16, -0.5 - 3 * T - 0.08], rot=[0, 0, r], fabric=SCARF) for x, r in ((-0.36, -4), (0.36, 6))]
            + [_p('torso', [0.06, 0.2, 0.04], [x0 + k * 0.08, -0.78, -0.5 - 3 * T - 0.1], c=[250, 250, 250]) for x0 in (-0.6, 0.12) for k in range(5)]
            + skirt({'color': [120, 86, 60], 'pattern': 'plaid', 'color2': [90, 62, 40]}, length=1.55, flare=5)
            + [ring(leg, [222, 200, 176], -0.72, h=0.6, grow=0.24) for leg in ('rleg', 'lleg')],          # fuzzy boots
            "scale": 0.98}

# The weatherman (on TV): navy suit, white shirt, ice-blue tie with a snowflake pin, a pocket square
SUIT = {'color': [30, 44, 92]}
wx = {"name": "The weatherman", "role": "on TV: 'Big warm front coming. Melting Day is tomorrow.'",
      "skin": [222, 172, 130], "faceStyle": "wx10", "face": "smile",
      "hair": "anchor_wave", "hairColor": [92, 58, 34], "hairColor2": [176, 176, 182],
      "shirt": {"style": "long", "color": [250, 250, 252]},
      "pants": {"style": "pants", "color": [30, 44, 92]}, "shoes": [24, 20, 24], "num": None,
      "layers": tie([120, 200, 240], z=-0.56) + coat(SUIT, length=2.0, open_w=0.5, depth=2) + lapels([20, 30, 70], 0.5, depth=2)
      + sleeves(SUIT, 1.84, cuff=[250, 250, 252], cuff_h=0.12) + buttons([210, 210, 216], 0.0, [-0.36], z=-0.5 - 2 * T - 0.03)
      + star_pin([250, 250, 255], 0.0, 0.3, z=-0.64) + pocket_square([120, 200, 240], z=-0.5 - 2 * T - 0.04),
      "scale": 1.04}

for spec, spread in ((mom, 0.1), (tess, 0.1), (patel, 0.14), (holloway, 0.18), (wx, 0.08)):
    spec['armSpread'] = spread
A = {"ren": ren, "mom": mom, "tess": tess, "patel": patel, "holloway": holloway, "wx": wx}
json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
labels = {"ren": "REN", "mom": "MOM", "tess": "TESS", "patel": "MR. PATEL", "holloway": "MRS. HOLLOWAY", "wx": "THE WEATHERMAN"}
os.makedirs(f'{D}/sheets', exist_ok=True)
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front"]} for k, v in A.items()], open(f'{D}/sheets/lineup_items.json', 'w'))
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front", "3/4", "side", "back"]} for k, v in A.items()], open(f'{D}/sheets/cast_items.json', 'w'))
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "h": 2.8, "y": 3.744 * v.get('scale', 1),
            "views": ["front", "3/4", "side", "back"]} for k, v in A.items() if k != 'ren'], open(f'{D}/sheets/heads_items.json', 'w'))
print('cast:', ', '.join(f"{k} {len(v.get('layers', []))} layers" for k, v in A.items()))
