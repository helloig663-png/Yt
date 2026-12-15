"""Series 117 recurring cast with 3D layered clothing -> stories/series117/cast_actors.json (used by every part).
Run from the repo root. Each character keeps this exact look in every part.

Path colours (uniform trim, ties, crests, marks):
  Destruction crimson, The Hunt teal, Erudition blue, Preservation gold, Abundance green, Harmony pink, Enigmata violet.
Ren is Pathless: no uniform, the plain classic noob (shared/characters.json) - the contrast with the uniformed kids is the point.
"""
import copy, json, math, os, sys
sys.path.insert(0, 'tools')
from layers import *
from layers import _p, _mat, T

D = 'stories/series117'
ren = json.load(open('shared/characters.json'))['ren']

PATH = {'destruction': [206, 40, 44], 'hunt': [28, 168, 156], 'erudition': [58, 108, 222], 'preservation': [232, 172, 40],
        'abundance': [92, 190, 76], 'harmony': [238, 108, 170], 'enigmata': [150, 104, 236]}
NAVY, WHITE, SILVER = [34, 40, 74], [246, 246, 244], [206, 210, 220]
ZF = -0.5 - T - 0.035       # just in front of a coat / vest front panel


def crest(path, x=-0.55, y=0.42, z=ZF):
    """the Path crest: a shield patch in the Path colour with a white symbol (sits on a blazer / vest front)."""
    c, w = PATH[path], [250, 250, 250]
    out = [_p('torso', [0.46, 0.4, 0.04], [x, y + 0.04, z], c=c),
           _p('torso', [0.33, 0.33, 0.04], [x, y - 0.14, z], rot=[0, 0, 45], c=c)]
    zs = z - 0.03
    if path == 'destruction':      # a shattered burst
        out += [_p('torso', [0.3, 0.05, 0.03], [x, y, zs], rot=[0, 0, a], c=w) for a in (20, -40, 80)]
    elif path == 'harmony':        # three linked circles
        out += [_p('torso', [0.12, 0.12, 0.03], [x + dx, y + dy, zs], c=w, shape='ball') for dx, dy in ((-0.08, -0.04), (0.08, -0.04), (0, 0.09))]
    elif path == 'enigmata':       # the hooded eye
        out += [_p('torso', [0.3, 0.13, 0.03], [x, y - 0.02, zs], c=w, shape='ball'), _p('torso', [0.09, 0.09, 0.02], [x, y - 0.02, zs - 0.015], c=[20, 16, 30], shape='ball'),
                _p('torso', [0.34, 0.1, 0.03], [x, y + 0.1, zs], c=[196, 170, 246])]
    return out


GOLD = [222, 180, 70]


def cape(outer, lining, gem, length=2.9, flare=6, z0=0.5 + 2 * T + 0.03, collar=True):
    """Academy cape: outer back panel (+ a lining panel just inside it, a hair wider so the Path colour shows at the edges),
    a fold over the shoulders, a standing collar and a gold clasp with a glowing gem at the front."""
    s_ = math.sin(math.radians(flare))
    y = 1.0 - length / 2
    out = [_p('torso', [2.1, length, T], [0, y, z0 + length / 2 * s_ + 0.04], rot=[-flare, 0, 0], **_mat(outer)),
           _p('torso', [2.16, length - 0.04, T], [0, y - 0.02, z0 + length / 2 * s_ - 0.04], rot=[-flare, 0, 0], c=lining),
           _p('torso', [2.14, 0.16, 1.3], [0, 1.06, 0.06], **_mat(outer))]
    if collar:
        out.append(_p('torso', [1.4, 0.5, T], [0, 1.32, 0.66], rot=[-18, 0, 0], c=lining))
    out += [_p('torso', [0.18, 0.18, 0.05], [x, 0.9, -0.5 - 2 * T - 0.05], c=GOLD, shape='cyl', rot=[90, 0, 0], shiny=True) for x in (-0.46, 0.46)]
    out += [_p('torso', [0.92, 0.04, 0.04], [0, 0.86, -0.5 - 2 * T - 0.06], rot=[0, 0, 0], c=GOLD, shiny=True),
            _p('torso', [0.16, 0.16, 0.1], [0, 0.86, -0.5 - 2 * T - 0.09], c=gem, shape='ball', glow=1.0)]
    return out


def back_emblem(path, y=0.2, z=0.5 + 2 * T + 0.03 + 0.2, size=1.0, sym=None):
    """a big Path emblem on the back of a cape: a gold ring with the Path colour inside and a white symbol"""
    c, w = PATH.get(path, [60, 56, 100]), [250, 250, 250]
    zz = z + 0.06
    out = [_p('torso', [0.9 * size, 0.04, 0.9 * size], [0, y, zz], rot=[90, 0, 0], c=GOLD, shape='cyl'),
           _p('torso', [0.76 * size, 0.04, 0.76 * size], [0, y, zz + 0.02], rot=[90, 0, 0], c=c, shape='cyl')]
    z2 = zz + 0.05
    if path == 'destruction':
        out += [_p('torso', [0.6 * size, 0.08 * size, 0.03], [0, y, z2], rot=[0, 0, a], c=w) for a in (20, -40, 80)]
    elif path == 'harmony':
        out += [_p('torso', [0.2 * size, 0.2 * size, 0.03], [dx * size, y + dy * size, z2], c=w, shape='ball') for dx, dy in ((-0.13, -0.07), (0.13, -0.07), (0, 0.14))]
    else:  # a silver eight-point star (the academy itself)
        out += [_p('torso', [0.12 * size, 0.6 * size, 0.03], [0, y, z2], rot=[0, 0, a], c=w) for a in (0, 45, 90, 135)]
    return out


def gold_trim(open_w, length=2.0, depth=1):
    """gold piping down both edges of an open blazer / robe front"""
    z = -0.5 - T * depth - 0.025
    return [_p('torso', [0.06, length, 0.03], [s * (open_w / 2 + 0.03), 1.0 - length / 2, z], c=GOLD) for s in (-1, 1)]


def cone(on, base, h, pos, rot, c):
    return _p(on, [base, h, base], pos, rot=rot, c=c, shape='cyl', taper=0.04)


# ---- Milo: the little kid Ren saves (Harmony). Propeller beanie, pink-trimmed argyle sweater vest, bow tie, shorts, striped knee socks
PINK = PATH['harmony']
milo = {"name": "Milo", "role": "the little kid Ren saves; first to forget the monster", "skin": [176, 120, 84], "faceStyle": "milo", "face": "smile",
        "hair": "wizard_floppy", "hairColor": [54, 34, 24], "hatColor": [46, 54, 132], "hairColor2": PINK, "scale": 0.78,
        "shirt": {"style": "long", "color": WHITE},
        "pants": {"style": "shorts", "color": NAVY, "socks": [250, 250, 250], "socksStripe": PINK, "socksHigh": True}, "shoes": [240, 240, 244], "num": None,
        "layers": vest({'color': NAVY, 'color2': PINK, 'color3': [250, 250, 250], 'pattern': 'argyle'}, v_depth=0.6, open_w=0.66)
        + bowtie(PINK, y=0.84, z=-0.6) + crest('harmony', x=-0.56, y=0.1)
        + cape({'color': NAVY}, PINK, PINK, length=2.6, collar=False) + back_emblem('harmony', y=0.1, z=0.5 + 2 * T + 0.03 + 0.12, size=0.9)
        + [ring(a, PINK, 0.12, h=0.1, grow=0.02) for a in ('rarm', 'larm')]                     # pink stripe on the sleeves
        + [_p(leg, [0.64, 0.22, 0.4], [0, -0.92, -0.42], c=PINK) for leg in ('rleg', 'lleg')]}  # sneaker toe caps

# ---- Draven: the Destruction bully. Open navy blazer with crimson lapels, sleeves shoved up, loose crimson tie over a black tee,
#      fingerless gloves, a studded wristband, crimson-tipped spikes swept back, black cargo pants with a crimson stripe
CRIM = PATH['destruction']
spikes = []
for x, y, z, rx, rz, s in ((0, 0.72, -0.1, 38, 0, 1.0), (-0.32, 0.66, -0.02, 42, 22, 0.9), (0.32, 0.66, -0.02, 42, -22, 0.9),
                           (0, 0.66, 0.26, 62, 0, 0.95), (-0.36, 0.52, 0.3, 66, 30, 0.8), (0.36, 0.52, 0.3, 66, -30, 0.8),
                           (-0.2, 0.74, -0.32, 22, 14, 0.8), (0.2, 0.74, -0.32, 22, -14, 0.8)):
    s *= 1.3
    h = 0.78 * s
    ax = (math.sin(math.radians(-rz)) * math.cos(math.radians(rx)), math.cos(math.radians(rx)) * math.cos(math.radians(rz)), math.sin(math.radians(rx)))
    spikes.append(cone('head', 0.36 * s, h, [x, y, z], [rx, 0, rz], [26, 22, 26]))
    spikes.append(cone('head', 0.2 * s, h * 0.42, [x + ax[0] * h * 0.42, y + ax[1] * h * 0.42, z + ax[2] * h * 0.42], [rx, 0, rz], CRIM))
draven = {"name": "Draven", "role": "the strongest Destruction student; the bully who freezes", "skin": [198, 146, 104], "faceStyle": "draven", "face": "smug",
          "hair": "sweatband_spikes", "hairColor": [26, 22, 26], "hatColor": [20, 20, 22], "hairColor2": CRIM,
          "shirt": {"style": "tee", "color": [28, 28, 32]},
          "pants": {"style": "pants", "color": [36, 36, 40], "stripe": CRIM}, "shoes": [24, 22, 22], "num": None,
          "layers": tie(CRIM, z=-0.56)
          + coat({'color': NAVY}, length=2.0, open_w=0.86) + lapels(CRIM, 0.86)
          + sleeves({'color': NAVY}, 1.05, cuff=CRIM, cuff_h=0.2) + crest('destruction', x=-0.62, y=0.42) + gold_trim(0.86)
          + cape({'color': NAVY}, CRIM, CRIM, length=3.0) + back_emblem('destruction', y=0.2, z=0.5 + 2 * T + 0.03 + 0.12)
          + [_p('larm', [1.3, 0.5, 1.3], [0, 0.86, 0], c=[64, 64, 72], shape='ball', shiny=True),              # spiked shoulder guard
             _p('larm', [1.36, 0.1, 1.36], [0, 0.72, 0], c=CRIM, shape='cyl')]
          + [cone('larm', 0.2, 0.36, [x, 1.16, z], [rx, 0, rz], [180, 180, 190]) for x, z, rx, rz in ((-0.3, 0, 0, 30), (0, -0.25, -25, 0), (0, 0.25, 25, 0))]
          + [_p('rarm', [1.24, 0.46, 1.24], [0, -0.74, 0], c=[64, 64, 72], shiny=True),                     # Destruction gauntlet
             _p('rarm', [0.18, 0.18, 0.1], [0, -0.74, -0.65], c=CRIM, shape='ball', glow=0.9)]
          + [ring('larm', [20, 20, 22], -0.8, h=0.34, grow=0.02)]                                              # fingerless glove
          + [ring('larm', CRIM, -0.5, h=0.16, grow=0.07)]
          + [_p('larm', [0.08, 0.08, 0.08], [s * 0.37, -0.5, z], c=SILVER, shape='ball', shiny=True) for s in (-1, 1) for z in (-0.2, 0.2)]
          + [_p(leg, [0.24, 0.3, 0.06], [0.52 if leg == 'rleg' else -0.52, -0.1, -0.1], rot=[0, 90, 0], c=[30, 30, 34]) for leg in ('rleg', 'lleg')]  # cargo pockets
          + spikes}

# ---- Mr Sable: the headmaster hiding secrets. Long black academic robe with silver trim and wide sleeves, a plum waistcoat,
#      an old silver key on a long chain (the forgotten Path's secret), mortarboard, slicked silver hair and a 3D pointed goatee
ROBE = {'color': [36, 34, 62], 'color2': [200, 204, 226], 'pattern': 'stars'}
key = [_p('torso', [0.2, 0.2, 0.05], [0, -0.06, -0.7], c=SILVER, shape='cyl', rot=[90, 0, 0], shiny=True),
       _p('torso', [0.06, 0.34, 0.05], [0, -0.3, -0.7], c=SILVER, shiny=True),
       _p('torso', [0.12, 0.05, 0.05], [0.07, -0.42, -0.7], c=SILVER, shiny=True), _p('torso', [0.1, 0.05, 0.05], [0.06, -0.33, -0.7], c=SILVER, shiny=True),
       _p('torso', [0.09, 0.09, 0.03], [0, -0.06, -0.73], c=PATH['enigmata'], shape='ball', glow=0.6)]   # a violet stone in the bow
sable = {"name": "Mr Sable", "role": "the headmaster hiding secrets about the mark", "skin": [140, 94, 66], "faceStyle": "sable", "face": "neutral",
         "hair": "mortarboard", "hairColor": [200, 200, 206], "hatColor": [18, 18, 22], "hairColor2": [226, 180, 60], "scale": 1.06,
         "shirt": {"style": "long", "color": [70, 66, 78]},
         "pants": {"style": "pants", "color": [30, 30, 36]}, "shoes": [16, 16, 18], "num": None,
         "layers": vest({'color': [92, 34, 64]}, v_depth=0.5, open_w=0.5) + flat_collar(WHITE)
         + coat(ROBE, length=2.0, open_w=0.62, depth=2) + lapels(SILVER, 0.62, depth=2)
         + sleeves(ROBE, 1.86, cuff=SILVER, cuff_h=0.2) + skirt(ROBE, length=1.75, flare=5, top=0.12)
         + [_p('torso', [0.06, 2.0, 0.03], [s_ * 0.33, 0.02, -0.5 - 2 * T - 0.02], c=SILVER) for s_ in (-1, 1)]      # silver piping down the robe's opening
         + [_p('torso', [1.6, 0.1, 0.03], [0, 0.55, 0.5 + 2 * T + 0.02], c=SILVER), _p('torso', [0.1, 1.4, 0.03], [0, -0.1, 0.5 + 2 * T + 0.02], c=SILVER)]   # back yoke + seam
         + [_p('hips', [2.24, 0.1, 0.05], [0, -1.55, -0.56 - 0.83 * math.sin(math.radians(5)) - 0.05], rot=[5, 0, 0], c=SILVER)]   # hem band (front)
         + necklace(SILVER, n=13, r=0.36, z=-0.68, bead=0.06) + key
         + gold_trim(0.62, depth=2)
         + cape(ROBE, PATH['enigmata'], [230, 230, 250], length=3.4, flare=5, z0=0.5 + 3 * T + 0.05, collar=False)
         + back_emblem('academy', y=0.25, z=0.5 + 3 * T + 0.05 + 0.13, size=1.1)
         + [_p('torso', [0.9, 0.9, T], [s_ * 0.7, 1.4, 0.2], rot=[-10, s_ * 25, s_ * -20], c=[30, 28, 52]) for s_ in (-1, 1)]       # tall stiff mage collar
         + [_p('torso', [0.86, 0.86, T], [s_ * 0.68, 1.4, 0.12], rot=[-10, s_ * 25, s_ * -20], c=PATH['enigmata']) for s_ in (-1, 1)]
         + [_p('head', [0.3, 0.42, 0.22], [0, -0.5, -0.5], c=[200, 200, 206], shape='ball'),          # goatee
            _p('head', [0.14, 0.24, 0.14], [0, -0.72, -0.48], c=[200, 200, 206], shape='ball'),
            _p('head', [0.3, 0.07, 0.06], [-0.15, -0.16, -0.615], rot=[0, 0, 12], c=[200, 200, 206]),  # thin mustache
            _p('head', [0.3, 0.07, 0.06], [0.15, -0.16, -0.615], rot=[0, 0, -12], c=[200, 200, 206])]}

for spec, spread in ((milo, 0.06), (draven, 0.08), (sable, 0.16)):
    spec['armSpread'] = spread

# Ren after Part 1's ending: the Enigmata mark burning on the back of his right hand (glowing violet hooded eye)
VIO = PATH['enigmata']
ren_marked = copy.deepcopy(ren)
ren_marked['layers'] = [_p('rarm', [0.5, 0.04, 0.5], [0.52, -0.62, 0], rot=[0, 0, 90], c=[40, 24, 70], shape='cyl'),              # dark ring
                        _p('rarm', [0.42, 0.04, 0.42], [0.535, -0.62, 0], rot=[0, 0, 90], c=VIO, shape='cyl', glow=1.4),      # glowing violet
                        _p('rarm', [0.04, 0.16, 0.34], [0.55, -0.64, 0], c=[250, 246, 255], shape='ball', glow=0.6),        # the eye white
                        _p('rarm', [0.04, 0.12, 0.12], [0.56, -0.64, 0], c=[24, 14, 40], shape='ball'),                     # pupil
                        _p('rarm', [0.04, 0.05, 0.05], [0.57, -0.64, 0], rot=[45, 0, 0], c=[250, 246, 255], glow=1.0),       # the star in it
                        _p('rarm', [0.04, 0.1, 0.4], [0.55, -0.5, 0], c=[196, 170, 246], shape='ball', glow=0.8)]            # the hood over the eye

A = {"ren": ren, "milo": milo, "draven": draven, "sable": sable, "ren_marked": ren_marked}
json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
labels = {"ren": "REN", "milo": "MILO", "draven": "DRAVEN", "sable": "MR SABLE", "ren_marked": "REN (MARKED)"}
os.makedirs(f'{D}/sheets', exist_ok=True)
main = ["ren", "milo", "draven", "sable"]
json.dump([{"label": labels[k], "actor": A[k], "face": A[k].get('face', 'smile'), "views": ["front"]} for k in main], open(f'{D}/sheets/lineup_items.json', 'w'))
json.dump([{"label": labels[k], "actor": A[k], "face": A[k].get('face', 'smile'), "views": ["front", "3/4", "side", "back"]} for k in A], open(f'{D}/sheets/cast_items.json', 'w'))
print('cast:', ', '.join(f"{k} {len(v.get('layers', []))} layers" for k, v in A.items()))
