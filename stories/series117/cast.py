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


def crest(path, x=-0.55, y=0.42, z=ZF, size=0.46):
    """the Path badge on the chest: enamel + gold medallion with the glowing Path symbol (shared/marks/badge_<path>.png)."""
    return [_p('torso', [size, size, 0.01], [x, y, z - 0.01], c=PATH.get(path, [200, 200, 200]), shape='decal',
               img=f'/shared/marks/badge_{path}.png', glow=0.35, shiny=True)]


def hand_mark(path, arm='rarm', size=0.82, glow=0.6, y=-0.45):
    """a Path mark on the front of the forearm/hand (the face the camera sees), big and glowing as if lit under the skin.
    (user: "make sure the mark on everyone is more noticeable")"""
    return [_p(arm, [size, size, 0.01], [0, y, -0.512], c=PATH[path], shape='decal', img=f'/shared/marks/mark_{path}.png', glow=glow)]

GOLD = [222, 180, 70]


def cape(outer, lining, gem, length=2.9, flare=6, z0=0.5 + 2 * T + 0.03, collar=True):
    """Academy cape: outer back panel (+ a lining panel just inside it, a hair wider so the Path colour shows at the edges),
    a fold over the shoulders, a standing collar and a gold clasp with a glowing gem at the front."""
    s_ = math.sin(math.radians(flare))
    y = 1.0 - length / 2
    out = [_p('torso', [2.1, length, T], [0, y, z0 + length / 2 * s_ + 0.04], rot=[-flare, 0, 0], **_mat(outer)),
           _p('torso', [2.16, length - 0.04, T], [0, y - 0.02, z0 + length / 2 * s_ - 0.04], rot=[-flare, 0, 0], c=lining),
           _p('torso', [2.14, 0.16, 1.36], [0, 1.06, 0.06], **_mat(outer))]          # 1.36 deep: clear of vest straps / lapels underneath
    if collar:
        out.append(_p('torso', [1.4, 0.5, T], [0, 1.32, 0.66], rot=[-18, 0, 0], c=lining))
    out += [_p('torso', [0.18, 0.18, 0.05], [x, 0.9, -0.5 - 2 * T - 0.05], c=GOLD, shape='cyl', rot=[90, 0, 0], shiny=True) for x in (-0.46, 0.46)]
    out += [_p('torso', [0.92, 0.04, 0.04], [0, 0.86, -0.5 - 2 * T - 0.06], rot=[0, 0, 0], c=GOLD, shiny=True),
            _p('torso', [0.16, 0.16, 0.1], [0, 0.86, -0.5 - 2 * T - 0.09], c=gem, shape='ball', glow=1.0)]
    return out


def back_emblem(path, y=0.2, cape_len=3.0, flare=6, z0=0.5 + 2 * T + 0.03, size=1.1):
    """a big Path badge on the back of a cape, lying on the tilted outer panel"""
    s_ = math.sin(math.radians(flare))
    yc, zc = 1.0 - cape_len / 2, z0 + cape_len / 2 * s_ + 0.04
    z = zc - (y - yc) * math.tan(math.radians(flare)) + T / 2 + 0.012
    return [_p('torso', [size, size, 0.01], [0, y, z], rot=[-flare, 180, 0], c=PATH.get(path, [200, 200, 200]), shape='decal',
               img=f'/shared/marks/badge_{path}.png', glow=0.3, shiny=True)]

def gold_trim(open_w, length=2.0, depth=1):
    """gold piping down both edges of an open blazer / robe front"""
    z = -0.5 - T * depth - 0.025
    return [_p('torso', [0.06, length, 0.03], [s * (open_w / 2 + 0.03), 1.0 - length / 2, z], c=GOLD) for s in (-1, 1)]


def cone(on, base, h, pos, rot, c):
    return _p(on, [base, h, base], pos, rot=rot, c=c, shape='cyl', taper=0.04)


# ---- Milo: the little kid Ren saves (Harmony). Floppy wizard hat over thick curls, navy/gold argyle sweater vest, gold bow tie,
#      shorts, striped knee socks. Kept OFF pink (user: his pink mark blended into a pink outfit); pink only on the cape lining.
PINK = PATH['harmony']
MGOLD = [244, 192, 58]
milo = {"name": "Milo", "role": "the little kid Ren saves; first to forget the monster", "skin": [176, 120, 84], "faceStyle": "milo", "face": "smile",
        "hair": "wizard_floppy", "hairColor": [54, 34, 24], "hatColor": [46, 54, 132], "hairColor2": MGOLD, "scale": 0.78,
        "shirt": {"style": "tee", "color": WHITE},
        "pants": {"style": "shorts", "color": NAVY, "socks": [250, 250, 250], "socksStripe": MGOLD, "socksHigh": True}, "shoes": [240, 240, 244], "num": None,
        "layers": vest({'color': NAVY, 'color2': MGOLD, 'color3': [250, 246, 230], 'pattern': 'argyle'}, v_depth=0.6, open_w=0.66)
        + bowtie(MGOLD, y=0.84, z=-0.6) + crest('harmony', x=-0.56, y=0.1)
        + cape({'color': NAVY}, PINK, PINK, length=2.6, collar=False) + back_emblem('harmony', y=0.1, cape_len=2.6, size=0.95) + hand_mark('harmony', 'rarm')
        + [ring(a, MGOLD, 0.24, h=0.1, grow=0.02) for a in ('rarm', 'larm')]                    # gold stripe on the short sleeves
        + [_p(leg, [0.64, 0.22, 0.4], [0, -0.92, -0.42], c=NAVY) for leg in ('rleg', 'lleg')]}  # sneaker toe caps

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
          "hair": "r_draven", "hairColor": [26, 22, 26], "hatColor": [20, 20, 22], "hairColor2": CRIM,
          "shirt": {"style": "tee", "color": [28, 28, 32]},
          "pants": {"style": "pants", "color": [36, 36, 40], "stripe": CRIM}, "shoes": [24, 22, 22], "num": None,
          "layers": tie(CRIM, z=-0.56)
          + coat({'color': NAVY}, length=2.0, open_w=0.86) + lapels(CRIM, 0.86)
          + sleeves({'color': NAVY}, 1.05, cuff=CRIM, cuff_h=0.2) + crest('destruction', x=-0.76, y=0.36, size=0.4) + gold_trim(0.86)
          + cape({'color': NAVY}, CRIM, CRIM, length=3.0) + back_emblem('destruction', y=0.2, cape_len=3.0) + hand_mark('destruction', 'larm')
          + [_p('larm', [1.3, 0.5, 1.3], [0, 0.86, 0], c=[64, 64, 72], shape='ball', shiny=True),              # spiked shoulder guard
             _p('larm', [1.36, 0.1, 1.36], [0, 0.72, 0], c=CRIM, shape='cyl')]
          + [cone('larm', 0.2, 0.36, [x, 1.16, z], [rx, 0, rz], [180, 180, 190]) for x, z, rx, rz in ((-0.3, 0, 0, 30), (0, -0.25, -25, 0), (0, 0.25, 25, 0))]
          + [_p('rarm', [1.24, 0.46, 1.24], [0, -0.74, 0], c=[64, 64, 72], shiny=True),                     # Destruction gauntlet
             _p('rarm', [0.18, 0.18, 0.1], [0, -0.74, -0.65], c=CRIM, shape='ball', glow=0.9)]
          + [ring('larm', CRIM, -0.9, h=0.16, grow=0.07)]
          + [_p('larm', [0.08, 0.08, 0.08], [s * 0.37, -0.9, z], c=SILVER, shape='ball', shiny=True) for s in (-1, 1) for z in (-0.2, 0.2)]
          + [_p(leg, [0.24, 0.3, 0.06], [0.52 if leg == 'rleg' else -0.52, -0.1, -0.1], rot=[0, 90, 0], c=[30, 30, 34]) for leg in ('rleg', 'lleg')]  # cargo pockets
          }   # (his crimson-tipped spikes are now locks in the r_draven hair)

# ---- Mr Sable: the headmaster hiding secrets. Long black academic robe with silver trim and wide sleeves, a plum waistcoat,
#      an old silver key on a long chain (the forgotten Path's secret), mortarboard, slicked silver hair and a 3D pointed goatee
ROBE = {'color': [36, 34, 62], 'color2': [200, 204, 226], 'pattern': 'stars'}
key = [_p('torso', [0.2, 0.2, 0.05], [0, -0.06, -0.7], c=SILVER, shape='cyl', rot=[90, 0, 0], shiny=True),
       _p('torso', [0.06, 0.34, 0.05], [0, -0.3, -0.7], c=SILVER, shiny=True),
       _p('torso', [0.12, 0.05, 0.05], [0.07, -0.42, -0.7], c=SILVER, shiny=True), _p('torso', [0.1, 0.05, 0.05], [0.06, -0.33, -0.7], c=SILVER, shiny=True),
       _p('torso', [0.09, 0.09, 0.03], [0, -0.06, -0.73], c=PATH['enigmata'], shape='ball', glow=0.6)]   # a violet stone in the bow
sable = {"name": "Mr Sable", "role": "the headmaster hiding secrets about the mark", "skin": [140, 94, 66], "faceStyle": "sable", "face": "neutral",
         "hair": "r_mortarboard", "hairColor": [200, 200, 206], "hatColor": [18, 18, 22], "hairColor2": [226, 180, 60], "scale": 1.06,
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
         + [_p('torso', [0.9, 0.9, T], [s_ * 0.7, 1.4, 0.2], rot=[-10, s_ * 25, s_ * -20], c=[30, 28, 52]) for s_ in (-1, 1)]       # tall stiff mage collar
         + [_p('torso', [0.86, 0.86, T], [s_ * 0.68, 1.4, 0.12], rot=[-10, s_ * 25, s_ * -20], c=PATH['enigmata']) for s_ in (-1, 1)]
         + [_p('head', [0.3, 0.42, 0.22], [0, -0.5, -0.5], c=[200, 200, 206], shape='ball'),          # goatee
            _p('head', [0.14, 0.24, 0.14], [0, -0.72, -0.48], c=[200, 200, 206], shape='ball'),
            _p('head', [0.3, 0.07, 0.06], [-0.15, -0.16, -0.615], rot=[0, 0, 12], c=[200, 200, 206]),  # thin mustache
            _p('head', [0.3, 0.07, 0.06], [0.15, -0.16, -0.615], rot=[0, 0, -12], c=[200, 200, 206])]}

# ---- the Preservation student who tanks the monster's first hit with her barrier (unnamed, Part 1)
GOLDP = PATH['preservation']
pres = {"name": "Preservation student", "role": "holds up the golden barrier; it shatters on the monster's first hit", "skin": [150, 100, 72],
        "faceStyle": "mia", "face": "angry", "hair": "r_bob", "hairColor": [40, 28, 24], "hatColor": GOLDP, "hairColor2": GOLDP,
        "shirt": {"style": "long", "color": WHITE},
        "pants": {"style": "skirt", "color": NAVY, "socks": [250, 250, 250], "socksHigh": True}, "shoes": [30, 28, 34], "num": None,
        "layers": tie(GOLDP, z=-0.56) + coat({'color': NAVY}, length=2.0, open_w=0.6) + lapels(GOLDP, 0.6) + gold_trim(0.6)
        + sleeves({'color': NAVY}, 1.0, cuff=GOLDP, cuff_h=0.18) + crest('preservation', x=-0.7, y=0.38, size=0.4)
        + cape({'color': NAVY}, GOLDP, GOLDP, length=2.8) + back_emblem('preservation', y=0.15, cape_len=2.8)
        + hand_mark('preservation', 'rarm', size=0.6, y=-0.62)
        + skirt({'color': NAVY}, length=1.0, flare=10, top=0.12)}

# ---- background students (consistent in every shot): the academy uniform in their Path's colour
def student(name, path, skin, face, hair, hair_c, girl=False, hat=None, scale=1.0):
    c = PATH[path]
    L = (tie(c, z=-0.56) + coat({'color': NAVY}, length=2.0, open_w=0.62) + lapels(c, 0.62) + gold_trim(0.62)
         + sleeves({'color': NAVY}, 1.0, cuff=c, cuff_h=0.16) + crest(path, x=-0.7, y=0.38, size=0.4)   # sleeves rolled up to the elbow: the forearm mark shows
         + cape({'color': NAVY}, c, c, length=2.6, collar=False) + back_emblem(path, y=0.1, cape_len=2.6, size=0.9)
         + hand_mark(path, 'rarm', size=0.6, y=-0.62))
    if girl:
        L += skirt({'color': NAVY}, length=1.0, flare=10, top=0.12)
    spec = {"name": name, "role": f"{path} student", "skin": skin, "faceStyle": face, "face": "smile", "hair": hair, "hairColor": hair_c,
            "shirt": {"style": "long", "color": WHITE},
            "pants": {"style": "skirt" if girl else "pants", "color": NAVY, "socks": [250, 250, 250] if girl else None, "socksHigh": girl},
            "shoes": [30, 28, 34], "num": None, "layers": L, "armSpread": 0.1 if girl else 0.06, "scale": scale}
    if hat:
        spec["hatColor"] = hat
    return spec


STUDENTS = {
    'archer': student('Hunt archer', 'hunt', [214, 168, 128], 'confident', 'r_cap', [60, 40, 26], hat=list(PATH['hunt'])),
    'reader': student('Erudition reader', 'erudition', [236, 204, 170], 'granny', 'r_short', [30, 26, 24]),
    'healer': student('Abundance healer', 'abundance', [120, 82, 60], 'lashes', 'r_pigtails', [24, 20, 18], girl=True),
    'smash1': student('Destruction kid', 'destruction', [190, 140, 100], 'smug', 'r_messy', [90, 50, 30]),
    'smash2': student('Destruction kid', 'destruction', [150, 104, 76], 'anime', 'r_spiky', [20, 18, 18]),
    's_hunt2': student('Hunt kid', 'hunt', [236, 196, 160], 'sparkle', 'r_ponytail', [200, 150, 60], girl=True),
    's_ero2': student('Erudition kid', 'erudition', [176, 120, 84], 'anime', 'r_curly', [30, 22, 18], girl=True),
    's_pres2': student('Preservation kid', 'preservation', [210, 160, 120], 'smug', 'r_beanie', [60, 40, 26], hat=list(PATH['preservation'])),
    's_abun2': student('Abundance kid', 'abundance', [240, 210, 186], 'sparkle', 'r_buns', [140, 80, 40], girl=True),
    's_harm2': student('Harmony kid', 'harmony', [160, 110, 80], 'lashes', 'r_long', [50, 30, 20], girl=True),
    's_dest3': student('Destruction kid', 'destruction', [230, 190, 156], 'confident', 'r_short', [130, 60, 30], girl=True),
    's_hunt3': student('Hunt kid', 'hunt', [110, 76, 56], 'smug', 'r_bucket', [20, 18, 18], hat=[70, 80, 60]),
}


def teacher(name, path, skin, face, hair, hair_c, hat=None):
    c = PATH[path]
    robe = {'color': [44, 40, 60]}
    L = (vest({'color': [70, 60, 80]}, v_depth=0.5, open_w=0.5) + coat(robe, length=2.0, open_w=0.66, depth=2) + gold_trim(0.66, depth=2)
         + [_p('torso', [0.3, 2.0, 0.04], [s_ * 0.5, 0.0, -0.5 - 2 * T - 0.06], c=c) for s_ in (-1, 1)]          # a stole in the Path colour
         + sleeves(robe, 1.86, cuff=c, cuff_h=0.18) + skirt(robe, length=1.7, flare=5, top=0.12)
         + crest(path, x=-0.62, y=0.4, size=0.36))
    spec = {"name": name, "role": f"teacher ({path})", "skin": skin, "faceStyle": face, "face": "neutral", "hair": hair, "hairColor": hair_c,
            "shirt": {"style": "long", "color": [90, 86, 100]}, "pants": {"style": "pants", "color": [40, 38, 46]}, "shoes": [20, 18, 22],
            "num": None, "layers": L, "armSpread": 0.16, "scale": 1.08}
    if hat:
        spec["hatColor"] = hat
    return spec


TEACHERS = {
    't_ero': teacher('Erudition teacher', 'erudition', [226, 196, 170], 'granny', 'r_granny_bun', [200, 200, 206]),
    't_hunt': teacher('Hunt teacher', 'hunt', [170, 120, 86], 'elder', 'r_swept', [150, 150, 156]),
    't_pres': teacher('Preservation teacher', 'preservation', [236, 210, 186], 'lady', 'r_bob', [140, 60, 40], hat=list(PATH['preservation'])),
}
sable_pale = dict(copy.deepcopy(sable), skin=[150, 118, 100], name='Mr Sable (pale)')   # the same man, the colour draining out of his face (user: not a different skin tone)   # "went pale"

for spec, spread in ((milo, 0.06), (draven, 0.08), (sable, 0.16), (pres, 0.12)):
    spec['armSpread'] = spread

# Ren after Part 1's ending: the Enigmata mark burning on the back of his right hand (glowing violet hooded eye)
VIO = PATH['enigmata']
ren_marked = copy.deepcopy(ren)
ren_marked['layers'] = hand_mark('enigmata', 'rarm', size=0.9, glow=0.45)
ren_marked['layers'][0]['emit'] = {'i': 2.6, 'r': 6, 'c': [150, 84, 246]}      # the mark lights his arm and his side   # lower glow keeps the violet strong on yellow skin; the burning shot adds fx   # glow is raised in the burning shot

# ---- Kai (Part 2): Ren's best friend, an Erudition student who notices everything. Copper hair, brass magnifier goggles pushed up
#      on it, a quill behind his ear, an oversized cream scarf, a cream knit vest, a satchel with a scroll and books.
#      Kept OFF blue (his Path): blue only on the cape lining, gem, badge and mark, so they pop.
ERU = PATH['erudition']
CREAM, BRASS, LEATHER, BROWN = [238, 226, 200], [206, 156, 62], [118, 72, 40], [84, 62, 50]
SCARF, STRIPE = [226, 202, 158], [122, 78, 52]


def tor(on, size, pos, rot, c, tube=0.1, **kw):
    return _p(on, size, pos, rot=rot, c=c, shape='torus', tube=tube, **kw)


def hair_radius(style, y_of, step=8):
    """how far the hair sticks out at each angle at height y_of(angle): straps follow the real hair, so they never float"""
    import base64
    import numpy as np
    h = json.load(open('shared/hair.json'))[style][0]
    v = np.frombuffer(base64.b64decode(h['v']), '<i2').reshape(-1, 3) / 8000
    a = np.degrees(np.arctan2(v[:, 0], -v[:, 2])); r = np.hypot(v[:, 0], v[:, 2])
    out = []
    for b in range(-180, 180, step):
        m = (np.abs((a - b + 180) % 360 - 180) < step * 0.75) & (np.abs(v[:, 1] - y_of(b) - 0.03) < 0.035)
        out.append((b, float(np.percentile(r[m], 85)) if m.any() else 0.66))
    r = np.array([q[1] for q in out]); r = (np.roll(r, 1) + np.roll(r, -1) + 2 * r) / 4
    return [(q[0], float(k)) for q, k in zip(out, r)]


def goggles():
    """brass magnifier goggles resting on the front of the hair, tipped back; a leather strap follows the hair all the way round"""
    out, yy = [], lambda a: 0.6 - 0.1 * abs(a) / 180
    P = [(math.sin(math.radians(b)) * (r + 0.015), yy(b), -math.cos(math.radians(b)) * (r + 0.015)) for b, r in hair_radius('kai_swept', yy)]
    for k, (x0, y0, z0) in enumerate(P):
        x1, y1, z1 = P[(k + 1) % len(P)]
        L = math.hypot(x1 - x0, z1 - z0)
        out.append(_p('head', [0.05, 0.13 + 0.004 * (k % 2), L + 0.035], [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2],
                      rot=[0, round(math.degrees(math.atan2(x1 - x0, z1 - z0)), 2), 0], c=LEATHER))
    for s_ in (-1, 1):
        c, r = [s_ * 0.27, 0.77, -0.68], [38, s_ * -10, 0]
        out += [_p('head', [0.46, 0.2, 0.46], [c[0], c[1] - 0.045, c[2] + 0.06], rot=[r[0] + 90, 0, s_ * 10], c=[92, 58, 34], shape='cyl'),      # leather eyecup
                tor('head', [0.44, 0.44, 0.6], c, r, BRASS, tube=0.13, shiny=True),
                _p('head', [0.38, 0.38, 0.1], c, rot=r, c=[170, 214, 238], shape='ball', shiny=True, glass=True)]                                 # the lens
    out += [_p('head', [0.2, 0.07, 0.07], [0, 0.78, -0.71], rot=[38, 0, 0], c=BRASS, shiny=True),                                             # the bridge
            _p('head', [0.1, 0.1, 0.12], [-0.27, 1.0, -0.54], rot=[38, 0, 0], c=BRASS, shape='ball', shiny=True)]                             # focus knob
    return out


def scarf():
    """an oversized knitted scarf: two rolls round the neck (low in front: the mouth stays clear), one end hanging down his right side, stripes and a fringe"""
    knit = {'color': SCARF, 'pattern': 'knitfine'}
    out = [_p('torso', [1.42, 1.34, 1.2], [0, 1.15, 0.02], rot=[77, 0, 3], fabric=knit, shape='torus', tube=0.14, rep=[8, 1]),
           _p('torso', [1.24, 1.16, 0.95], [0.0, 1.27, 0.06], rot=[72, 0, -3], fabric=knit, shape='torus', tube=0.12, rep=[8, 1]),
           _p('torso', [0.46, 0.38, 0.32], [0.42, 0.95, -0.74], c=SCARF, shape='ball')]                                                      # the knot
    x, z, rz = 0.52, -0.84, 3
    out.append(_p('torso', [0.46, 1.36, 0.09], [x, 0.3, z], rot=[0, 0, rz], fabric=knit))
    for y in (0.12, -0.06, -0.24):
        out.append(_p('torso', [0.475, 0.08, 0.11], [x + 0.052 * (0.3 - y), y, z], rot=[0, 0, rz], c=STRIPE))
    for k in range(6):                                                             # fringe
        out.append(_p('torso', [0.045, 0.2, 0.045], [x + 0.045 - 0.19 + 0.076 * k, -0.46 - 0.012 * (k % 2), z], rot=[0, 0, rz + (k - 2.5) * 2], c=SCARF if k % 2 else STRIPE))
    return out


def satchel():
    """a leather book satchel at thigh height on his left, a strap across the chest, a rolled scroll and two books poking out"""
    s_, zf, zb = -1, -0.5 - 2 * T - 0.075, 0.5 + 2 * T + 0.035
    X = s_ * 1.3
    out = [_p('torso', [0.15, 2.5, 0.05], [0.0, 0.0, zf], rot=[0, 0, -38], c=LEATHER),
           _p('torso', [0.2, 0.2, 0.05], [0.3, 0.385, zf - 0.03], rot=[0, 0, -38], c=BRASS, shiny=True),                                      # strap buckle
           _p('hips', [0.1, 0.62, 0.15], [s_ * 1.1, -0.2, -0.42], c=LEATHER)]
    out += [_p('hips', [0.4, 0.72, 1.0], [X, -0.86, 0], c=LEATHER),
            _p('hips', [0.44, 0.36, 1.04], [X - 0.012, -0.64, 0], c=[140, 88, 50]),                                                          # the flap
            _p('hips', [0.05, 0.3, 0.12], [X - 0.25, -0.8, -0.24], c=[90, 54, 32]), _p('hips', [0.05, 0.3, 0.12], [X - 0.25, -0.8, 0.24], c=[90, 54, 32]),
            _p('hips', [0.04, 0.09, 0.14], [X - 0.28, -0.88, -0.24], c=BRASS, shiny=True), _p('hips', [0.04, 0.09, 0.14], [X - 0.28, -0.88, 0.24], c=BRASS, shiny=True)]
    out += [_p('hips', [0.2, 0.8, 0.2], [X, -0.24, -0.33], rot=[-10, 0, 0], c=[244, 232, 200], shape='cyl'),                                   # scroll
            _p('hips', [0.215, 0.07, 0.215], [X, -0.1, -0.355], rot=[-10, 0, 0], c=STRIPE, shape='cyl'),
            _p('hips', [0.13, 0.6, 0.42], [X + 0.09, -0.36, 0.22], c=[58, 92, 86]), _p('hips', [0.14, 0.58, 0.38], [X - 0.08, -0.4, 0.2], c=[140, 52, 48])]
    return out


kai = {"name": "Kai", "role": "Ren's best friend, an Erudition student who notices everything; the first memory Ren erases", "skin": [240, 204, 172], "faceStyle": "kai", "face": "smile",
       "hair": "kai_swept", "hairColor": [178, 82, 34], "shirt": {"style": "tee", "color": WHITE},
       "pants": {"style": "pants", "color": BROWN}, "shoes": [70, 44, 30], "num": None,
       "layers": vest({'color': CREAM, 'pattern': 'knitfine'}, v_depth=0.5, open_w=0.6) + coat({'color': NAVY}, length=2.0, open_w=0.98, depth=2)
       + lapels([150, 104, 66], 0.98, depth=2) + gold_trim(0.98, depth=2)
       + sleeves({'color': NAVY}, 0.92, cuff=CREAM, cuff_h=0.2)
       + cape({'color': NAVY}, ERU, ERU, length=2.9, z0=0.5 + 3 * T + 0.05, collar=False) + back_emblem('erudition', y=0.0, cape_len=2.9, z0=0.5 + 3 * T + 0.05)
       + crest('erudition', x=-0.74, y=-0.1, size=0.44, z=-0.5 - 2 * T - 0.03) + hand_mark('erudition', 'rarm', size=0.84, y=-0.47, glow=0.42)
       + scarf() + satchel() + goggles()
       + [q for leg, d in (('rleg', 1), ('lleg', -1)) for q in (                                                                              # ankle boots: each clear of the other
           _p(leg, [1.03, 0.4 + 0.004 * d, 1.08], [d * 0.035, -0.79, 0], c=[96, 58, 36]), _p(leg, [0.98, 0.24 + 0.004 * d, 0.24], [d * 0.03, -0.87, -0.6], c=[96, 58, 36]),
           _p(leg, [1.05, 0.09, 1.12 + 0.004 * d], [d * 0.06, -0.6, 0], c=[150, 104, 66]), _p(leg, [1.05, 0.07, 1.36 + 0.004 * d], [d * 0.054, -0.965, -0.06], c=[44, 32, 28]))],
       "armSpread": 0.1}


# ---- Ren in Part 2: the mark hidden under a bandage wrapped round his right forearm and hand
def bandage(glow=0.0):
    """strips of gauze wound round the forearm at slightly different angles, a knot and a loose end; glow: the mark's violet light soaking through"""
    out = []
    G = ([244, 238, 224], [232, 224, 206], [239, 231, 214])
    for k in range(7):
        g = 0.05 + 0.03 * (k % 2) + 0.004 * k
        out.append(_p('rarm', [1.0 + g, 0.27, 1.0 + g], [0, -0.88 + 0.165 * k, 0], rot=[(-1) ** k * 2, 0, (-1) ** k * 3.4 + (k % 3) - 1], c=G[k % 3]))
    out.append(_p('rarm', [1.075, 0.16, 1.075], [0, -0.955, 0], c=G[1]))                                                                 # wrapped right over the knuckles
    out += [_p('rarm', [0.2, 0.16, 0.12], [0.24, 0.16, -0.57], rot=[0, 0, 18], c=G[0], shape='ball'),                                           # knot
            _p('rarm', [0.1, 0.36, 0.035], [0.34, -0.01, -0.605], rot=[-4, 0, 22], c=G[0]), _p('rarm', [0.09, 0.26, 0.035], [0.18, 0.03, -0.612], rot=[-4, 0, -14], c=G[1])]
    if glow:
        out += [_p('rarm', [1.06, 1.06, 0.01], [0, -0.44, -0.575], c=PATH['enigmata'], shape='decal', img='/shared/marks/mark_enigmata_soft.png', glow=glow)]
        out += [_p('rarm', [1.112, 0.022, 1.112], [0, -0.79 + 0.165 * k, 0], rot=[0, 0, (-1) ** k * 3.4], c=[160, 104, 250], glow=0.9) for k in range(4)]
    return out


ren_bandaged = copy.deepcopy(ren)
ren_bandaged['layers'] = bandage()
ren_glow = copy.deepcopy(ren)                                                      # "his hand glowed through the bandage"
ren_glow['layers'] = bandage(glow=0.8)
ren_glow['layers'][-5]['emit'] = {'i': 2.0, 'r': 5, 'c': [150, 84, 246]}

A = {"ren": ren, "milo": milo, "draven": draven, "sable": sable, "ren_marked": ren_marked, "pres": pres, "sable_pale": sable_pale, "kai": kai, "ren_bandaged": ren_bandaged, "ren_glow": ren_glow, **STUDENTS, **TEACHERS}
json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
labels = {"ren": "REN", "milo": "MILO", "draven": "DRAVEN", "sable": "MR SABLE", "ren_marked": "REN (MARKED)", "pres": "PRESERVATION STUDENT"}
os.makedirs(f'{D}/sheets', exist_ok=True)
main = ["ren", "milo", "draven", "sable"]
json.dump([{"label": labels[k], "actor": A[k], "face": A[k].get('face', 'smile'), "views": ["front"]} for k in main], open(f'{D}/sheets/lineup_items.json', 'w'))
json.dump([{"label": labels[k], "actor": A[k], "face": A[k].get('face', 'smile'), "views": ["front", "3/4", "side", "back"]} for k in labels], open(f'{D}/sheets/cast_items.json', 'w'))
json.dump([{"label": v["name"].upper(), "actor": v, "face": "smile", "views": ["front"]} for k, v in {**STUDENTS, **TEACHERS, "sable_pale": sable_pale}.items()], open(f'{D}/sheets/npc_items.json', 'w'))
W4 = ["front", "3/4", "side", "back"]
json.dump([{"label": "KAI", "actor": kai, "face": "smile", "views": W4}, {"label": "KAI: HEAD", "actor": kai, "face": "smile", "views": W4, "h": 2.8, "y": 3.744}], open(f'{D}/sheets/kai_items.json', 'w'))
json.dump([{"label": "REN", "actor": ren_bandaged, "face": "smile", "views": ["front"]}, {"label": "KAI", "actor": kai, "face": "smile", "views": ["front"]},
           {"label": "DRAVEN", "actor": draven, "face": "smug", "views": ["front"]}, {"label": "MR SABLE", "actor": sable, "face": "neutral", "views": ["front"]},
           {"label": "MILO", "actor": milo, "face": "smile", "views": ["front"]}], open(f'{D}/sheets/lineup2_items.json', 'w'))
json.dump([{"label": "REN, BANDAGED", "actor": ren_bandaged, "face": "smile", "views": W4}, {"label": "THE MARK GLOWS THROUGH", "actor": ren_glow, "face": "scared", "views": W4}], open(f'{D}/sheets/bandage_items.json', 'w'))
print('cast:', ', '.join(f"{k} {len(v.get('layers', []))} layers" for k, v in A.items()))
