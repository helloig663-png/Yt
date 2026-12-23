"""Story 11 "Call From Tomorrow" cast specs with 3D layered clothing -> cast_actors.json and the sheet item lists. Run from the repo root."""
import copy
import json
import os
import sys

sys.path.insert(0, 'tools')
from layers import *
from layers import _p, T

D = 'stories/11_call_tomorrow'
ren = json.load(open('shared/characters.json'))['ren']


def chinstrap_beard(c):
    """a short boxed beard hugging the jaw and chin: thin pads on the head's surface, all below the mouth (lip sync still shows)"""
    import math as _m
    out = [_p('head', [0.56, 0.26, 0.14], [0, -0.5, -0.6], c=c, shape='ball')]                     # the chin
    for a in range(-100, 101, 20):                                                                 # along the jaw line
        if a == 0:
            continue
        y = -0.44 + 0.14 * (abs(a) / 100) ** 2
        out.append(_p('head', [0.3, 0.34, 0.12], [_m.sin(_m.radians(a)) * 0.6, y, -_m.cos(_m.radians(a)) * 0.6], rot=[0, -a, 0], c=c, shape='ball'))
    return out


def key_ring(c):
    """Dad's big ring of house keys clipped to his belt loop (he checks every lock)"""
    out = [_p('hips', [0.06, 0.3, 0.3], [0.86, -0.3, -0.5], c=c, shape='cyl', rot=[0, 0, 90])]
    for k, (dx, r) in enumerate(((-0.08, -14), (0.0, 0), (0.08, 16))):
        out += [_p('hips', [0.07, 0.34, 0.03], [0.86 + dx, -0.56, -0.54], rot=[0, 0, r], c=[196, 170, 90], shiny=True),
                _p('hips', [0.12, 0.12, 0.04], [0.86 + dx, -0.4, -0.54], c=[196, 170, 90], shiny=True)]
    return out


# Mom: lilac knit sweater, a mustard apron with white ties (she bakes), dark jeans, pink slippers; claw-clip twist
LILAC = {'color': [176, 150, 210], 'color2': [156, 130, 192], 'pattern': 'knitfine'}
mom = {"name": "Mom", "role": "Ren's mom; laughs off the call: 'future you is just being dramatic'; then lets the other Ren in",
       "skin": [236, 196, 166], "faceStyle": "mom11", "face": "smile",
       "hair": "claw_clip", "hairColor": [120, 72, 40], "hatColor": [150, 92, 40],
       "shirt": {"style": "long", "color": LILAC['color'], "color2": LILAC['color2'], "pattern": "knitfine"},
       "pants": {"style": "jeans", "color": [44, 58, 96]}, "shoes": [240, 160, 190], "num": None,
       "layers": apron([226, 172, 50], [250, 250, 246], pocket=[206, 150, 40])
       + [ring(a, LILAC['color2'], -0.78, h=0.18, grow=0.06) for a in ('rarm', 'larm')]                     # knit cuffs
       + [ring('torso', LILAC['color2'], 1.04, h=0.14, grow=-0.1)],                                       # knit collar
       "scale": 1.0}

# Dad: light-blue shirt under a navy argyle sweater vest, khakis, brown shoes; flat-top, black square glasses, a boxed beard,
# a big ring of house keys on his belt
VEST = {'color': [34, 46, 84], 'color2': [70, 90, 140], 'pattern': 'argyle'}
dad = {"name": "Dad", "role": "Ren's dad; wears the party hat; checks every lock twice",
       "skin": [176, 120, 86], "faceStyle": "dad11", "face": "smile",
       "hair": "flat_top", "hairColor": [36, 28, 24], "hairColor2": [150, 146, 142],
       "shirt": {"style": "long", "color": [170, 200, 230]},
       "pants": {"style": "pants", "color": [196, 172, 126]}, "shoes": [96, 60, 36], "num": None,
       "layers": vest(VEST, v_depth=0.6, open_w=0.66)
       + [_p('torso', [0.34, 0.24, 0.06], [s * 0.22, 0.9, -0.5 - T - 0.03], rot=[0, 0, s * 30], c=[170, 200, 230]) for s in (-1, 1)]   # collar points
       + [ring(a, [156, 186, 218], -0.3, h=0.3, grow=0.08) for a in ('rarm', 'larm')]                    # rolled-up sleeves
       + [ring('torso', [70, 50, 34], -0.92, h=0.14, grow=0.04, w=2.0, d=1.0)]                           # belt
       + key_ring([170, 170, 176]) + chinstrap_beard([40, 30, 26]),
       "scale": 1.06}

# Bea: little sister in pink star pyjamas, white bunny slippers with ears; high pigtails with big pink bows
PJ = {"style": "long", "color": [246, 170, 200], "color2": [255, 236, 120], "pattern": "stars"}
bea = {"name": "Bea", "role": "Ren's little sister; stays up for his call; ends up on the other Ren's lap",
       "skin": [226, 182, 150], "faceStyle": "bea11", "face": "smile",
       "hair": "bow_pigtails", "hairColor": [120, 72, 40], "hatColor": [240, 90, 150],
       "shirt": PJ, "pants": {"style": "pants", "color": [246, 170, 200], "color2": [255, 236, 120], "pattern": "stars"},
       "shoes": [250, 250, 250], "num": None,
       "layers": [ring('torso', [255, 255, 255], 1.04, h=0.14, grow=-0.06)]                                 # white piping at the neck
       + [ring(a, [255, 255, 255], -0.84, h=0.12, grow=0.06) for a in ('rarm', 'larm')]
       + [ring(leg, [250, 250, 250], -0.86, h=0.3, grow=0.2) for leg in ('rleg', 'lleg')]                 # fluffy bunny slippers
       + [_p(leg, [0.14, 0.42, 0.1], [s * 0.18, -0.64, -0.42], rot=[-30, 0, s * 10], c=[250, 250, 250], shape='ball')
          for leg in ('rleg', 'lleg') for s in (-1, 1)]                                                       # the bunny ears
       + [_p(leg, [0.1, 0.1, 0.06], [0, -0.86, -0.66], c=[240, 120, 160], shape='ball') for leg in ('rleg', 'lleg')],   # pink noses
       "scale": 0.72}

# Milo: orange zip hoodie (hood down, white drawstrings, pocket) over a green tee, grey joggers, red high-tops;
# hi-top fade with big red gaming headphones
HOOD = [236, 120, 40]
milo = {"name": "Milo", "role": "Ren's best friend; Ren sleeps over at his house; 'Dude... that's you.'",
        "skin": [98, 62, 42], "faceStyle": "milo11", "face": "smile",
        "hair": "hightop_phones", "hairColor": [26, 20, 18], "hatColor": [214, 40, 48], "hairColor2": [40, 40, 44],
        "shirt": {"style": "long", "color": [80, 170, 90]},
        "pants": {"style": "pants", "color": [128, 128, 134]}, "shoes": [214, 40, 48], "num": None,
        "layers": coat(HOOD, length=2.0, open_w=0.36) + zip_edges([240, 240, 240], 0.36)
        + sleeves(HOOD, 1.86, cuff=[210, 100, 30], cuff_h=0.2)
        + [_p('torso', [1.3, 0.5, 0.6], [0, 0.98, 0.56], c=[210, 100, 30], shape='ball')]                   # the hood lying on his back
        + [_p('torso', [0.05, 0.6, 0.05], [s * 0.26, 0.58, -0.5 - T - 0.05], c=[250, 250, 250]) for s in (-1, 1)]   # drawstrings
        + [_p('torso', [0.62, 0.42, 0.05], [s * 0.5, -0.56, -0.5 - T - 0.03], c=[210, 100, 30]) for s in (-1, 1)]   # pocket halves
        + [ring(leg, [214, 40, 48], -0.66, h=0.7, grow=0.1) for leg in ('rleg', 'lleg')]                   # red high-tops
        + [ring(leg, [250, 250, 250], -0.98, h=0.08, grow=0.12) for leg in ('rleg', 'lleg')],              # white soles
        "scale": 0.92}

# The other Ren: exactly Ren (same spec), but his own face style: Ren's eyes, and a smile that's far too wide
double = copy.deepcopy(ren)
double.update({"name": "The other Ren", "role": "walks into Ren's house with a key and takes his place; 'I told you not to come home.'",
               "faceStyle": "double11"})

for spec, spread in ((mom, 0.1), (dad, 0.14), (bea, 0.08), (milo, 0.12)):
    spec['armSpread'] = spread
A = {"ren": ren, "mom": mom, "dad": dad, "bea": bea, "milo": milo, "double": double}
json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
labels = {"ren": "REN", "mom": "MOM", "dad": "DAD", "bea": "BEA", "milo": "MILO", "double": "THE OTHER REN"}
os.makedirs(f'{D}/sheets', exist_ok=True)
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front"]} for k, v in A.items()], open(f'{D}/sheets/lineup_items.json', 'w'))
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front", "3/4", "side", "back"]} for k, v in A.items()], open(f'{D}/sheets/cast_items.json', 'w'))
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "h": 2.8, "y": 3.744 * v.get('scale', 1),
            "views": ["front", "3/4", "side", "back"]} for k, v in A.items() if k not in ('ren', 'double')], open(f'{D}/sheets/heads_items.json', 'w'))
print('cast:', ', '.join(f"{k} {len(v.get('layers', []))} layers" for k, v in A.items()))
