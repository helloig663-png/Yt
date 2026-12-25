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
           _p(leg, [1.05, 0.09, 1.12 + 0.004 * d], [d * 0.06, -0.6, 0], c=[150, 104, 66]), _p(leg, [1.05, 0.09, 1.36 + 0.004 * d], [d * 0.054, -0.955, -0.06], c=[44, 32, 28]))],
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

# ---- Part 3: THE HUNTERS the Destruction Sovereign calls. No Path badge, no skin showing: ragged moss-black cloaks, deep hoods, carved beast masks with ember
#      eyes behind the slits, leather harness, bracers and tall wrapped boots, a quiver of glowing arrows. Sculpted pieces: hunter_shapes.py. (Their leader Noct is designed by the user in Part 4.)
EMBER = [255, 92, 28]


def sculpted(on, i, c, ref='hunter_cloth', **kw):
    """a sculpted piece kept in shared/hair.json (many actors can share it), with its own painted shading"""
    return {'on': on, 'shape': 'mesh', 'ref': ref, 'refI': i, 'baked': True, 'size': [1, 1, 1], 'pos': [0, 0, 0], 'c': list(c), **kw}


def euler(M):
    """rotation matrix -> the engine's XYZ degrees"""
    y = math.asin(max(-1, min(1, M[0][2])))
    return [round(math.degrees(v), 2) for v in (math.atan2(-M[1][2], M[2][2]), y, math.atan2(-M[0][1], M[0][0]))]


def rotm(rx, ry, rz):
    import numpy as np
    a, b, c = map(math.radians, (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return X @ Y @ Z


def quiver(leather, dark):
    """a leather quiver across the back with five arrows: dark shafts, three glowing vanes each"""
    import numpy as np
    B, o = rotm(9, 0, 24), np.array([0.34, 0.5, 1.36])
    at = lambda v: [float(q) for q in o + B @ np.array(v, float)]
    e = euler(B)
    out = [_p('torso', [0.64, 1.8, 0.64], at((0, 0, 0)), rot=e, c=leather, shape='cyl', taper=1.08)]
    out += [_p('torso', [0.7 + 0.03 * k, 0.12, 0.7 + 0.03 * k], at((0, y, 0)), rot=e, c=dark, shape='cyl') for k, y in enumerate((-0.82, -0.1, 0.87))]
    out.append(_p('torso', [0.6, 0.04, 0.6], at((0, 0.93, 0)), rot=e, c=[12, 10, 10], shape='cyl'))
    for k, (x, z, h) in enumerate(((-0.16, -0.12, 0.0), (0.15, -0.13, 0.1), (0.0, 0.14, 0.05), (-0.19, 0.13, 0.13), (0.2, 0.1, -0.04))):
        out.append(_p('torso', [0.055, 1.0, 0.055], at((x, 1.2 + h, z)), rot=e, c=[66, 50, 38], shape='cyl'))
        for a in (0, 60, 120):
            out.append(_p('torso', [0.2, 0.34, 0.016], at((x, 1.5 + h, z)), rot=euler(B @ rotm(0, a + 17 * k, 0)), c=EMBER, glow=0.75))
    return out


BONE = [222, 212, 192]


def hunter(name, beast, cloth, mantle, eyes, scale, leather):
    """taller than everybody; a ragged cloak closing over the front, a mantle of the beast's own fur / feathers / leaves, black leather, bone thorns on the arms,
    ember eyes and carved lines that glow in the dark"""
    sh = lambda c, k: [round(v * k) for v in c]
    n = ('stag', 'wolf', 'raven').index(beast)
    D2, IRON = sh(leather, 0.62), [104, 98, 92]
    tunic = {'color': sh(cloth, 0.5), 'pattern': 'knitfine'}
    x, y, z, w, h, r = eyes
    out = [sculpted('head', 3, cloth), sculpted('torso', 0, cloth), sculpted('torso', 2, sh(cloth, 0.9)), sculpted('torso', 4, sh(cloth, 0.94)), sculpted('hips', 5, sh(cloth, 0.66)),
           sculpted('rarm', 1, sh(cloth, 0.92)), sculpted('larm', 1, sh(cloth, 0.92), rot=[0, 180, 0]),
           *[{**sculpted(on, i_, mantle, ref=beast + '_cloth', **kw), 'baked': 'hair' if beast == 'wolf' else True} for on, i_, kw in (('torso', 0, {}), ('rarm', 1, {}), ('larm', 1, {'rot': [0, 180, 0]}))]]
    out += [{'on': 'head', 'shape': 'mesh', 'ref': 'hunter_lines', 'refI': n, 'size': [1, 1, 1], 'pos': [0, 0, 0], 'c': EMBER, 'glow': 1.0, 'noShadow': True}]                 # the carved lines
    out += [_p('head', [w, h, 0.05], [s_ * x, y, z], rot=[0, 0, s_ * r], c=EMBER, shape='ball', glow=1.0) for s_ in (-1, 1)]                                             # eyes deep in the slits
    out += coat(tunic, length=2.0, open_w=0.02) + sleeves(tunic, 1.96)
    out += [_p('torso', [0.16, 1.5, 0.045], [0, -0.2, -0.5 - T - 0.028 - 0.012 * s_], rot=[0, 0, s_ * 42], c=leather if s_ > 0 else D2) for s_ in (-1, 1)]                   # straps crossing on the chest
    out += [_p('torso', [0.26, 0.26, 0.06], [0, -0.2, -0.5 - T - 0.075], c=IRON, shape='cyl', rot=[90, 0, 0], shiny=True), _p('torso', [0.13, 0.13, 0.05], [0, -0.2, -0.5 - T - 0.115], c=EMBER, shape='ball', glow=0.9),
            ring('torso', D2, -0.845, h=0.24, grow=0.05, w=2.0), _p('torso', [0.34, 0.26, 0.05], [0.0, -0.86, -0.64], c=IRON, shiny=True), _p('torso', [0.2, 0.13, 0.03], [0.0, -0.86, -0.67], c=D2)]                       # belt, an iron buckle
    for arm, ry in (('rarm', 0), ('larm', 180)):
        out += [sculpted(arm, 0, leather, ref='hunter_gear', **({'rot': [0, 180, 0]} if ry else {})), {**sculpted(arm, 1, BONE, ref='hunter_gear', **({'rot': [0, 180, 0]} if ry else {}))}, _p(arm, [1.05, 0.2, 1.05], [0, -0.915, 0], c=[30, 27, 27])]
    out += [sculpted('rleg', 2, leather, ref='hunter_gear'), {**sculpted('lleg', 2, leather, ref='hunter_gear'), 'pos': [0, 0.004, 0.006]}]
    out += quiver(leather, D2)
    return {"name": name, "role": "one of the hunters", "skin": [22, 20, 22], "faceStyle": "classic", "face": "neutral", "hair": 'hunter_' + beast, "hairColor": [40, 40, 44], "hatColor": list(cloth),
            "shirt": {"style": "long", "color": [30, 30, 32]}, "pants": {"style": "pants", "color": sh(cloth, 0.55)}, "shoes": [26, 22, 20], "num": None, "layers": out, "armSpread": 0.1, "scale": scale}


HUNTERS = {
    'hunter_stag': hunter('Hunter: the Stag', 'stag', [56, 64, 48], [74, 92, 46], (0.235, 0.085, -0.74, 0.17, 0.088, -20), 1.3, [62, 48, 36]),
    'hunter_wolf': hunter('Hunter: the Wolf', 'wolf', [50, 52, 60], [84, 84, 92], (0.24, 0.075, -0.76, 0.18, 0.078, -30), 1.22, [52, 46, 46]),
    'hunter_raven': hunter('Hunter: the Raven', 'raven', [46, 40, 46], [44, 42, 56], (0.24, 0.13, -0.74, 0.135, 0.135, 0), 1.18, [66, 38, 34]),
}

# ---- Part 3, long ago (the flashback): the three kids of the seventh Path (user: "enhance enigmata 3 child"), dressed after the user's Enigmata design: deep violet cloaks with
#      glowing edges, a cream panel with a pointed arch and a closed eye, the mask's diamond and tears painted on their faces. In a flashback only violet keeps its colour: they are the
#      only colour in the picture. Sculpted pieces: enigmata_kids.py; props eye_cards, eni_doll: 14_series117_part3/p3_models.py
E_CLOAK, E_LINE, E_ROBE, E_CREAM, E_GLOW, E_DARK = [74, 38, 142], [138, 100, 226], [104, 74, 184], [242, 234, 214], [122, 66, 255], [44, 22, 92]


def ew(i, on, c, **kw):
    return sculpted(on, i, c, ref='eni_wear', **kw)


def efl(i, on, c, **kw):
    return sculpted(on, i, c, ref='eni_float', **kw)


def glow_line(ref, i, on, g=0.9, c=None, **kw):
    return {'on': on, 'shape': 'mesh', 'ref': ref, 'refI': i, 'size': [1, 1, 1], 'pos': [0, 0, 0], 'c': c or E_GLOW, 'glow': g, 'noShadow': True, **kw}


def e_panel():
    """the cream front with the closed eye, running out to a point"""
    return [ew(9, 'torso', E_CREAM), glow_line('eni_wear', 10, 'torso', 0.7), ew(11, 'torso', E_DARK), efl(4, 'hips', E_CREAM), glow_line('eni_float', 5, 'hips', 0.7)]


def e_float():
    """user: "does[n't] have leg instead floats and with clouds of purple mist around their leg": the skirt is torn into tongues, a tail of cloth takes the place of the legs"""
    return [efl(0, 'hips', E_ROBE), glow_line('eni_float', 1, 'hips'), efl(2, 'hips', [66, 34, 132]), glow_line('eni_float', 3, 'hips', 1.0, [150, 104, 255])]


def e_cloak():
    return [efl(6, 'torso', E_CLOAK), efl(7, 'torso', E_LINE), glow_line('eni_float', 8, 'torso')]


# they hover, and violet mist rolls out from under them (engine: spec.legless, spec.float, spec.mist)
E_MIST = [{'type': 'wraith', 'at': {'y': 0.62, 'f': -0.1, 'r': 0}, 'n': 58, 'ring': None, 'box': [1.35, 0.25, 1.25], 'size': [1.3, 3.4], 'op': 0.8}, {'type': 'wraith', 'at': {'y': 1.45, 'f': -0.12, 'r': 0}, 'n': 26, 'ring': None, 'box': [0.75, 0.35, 0.7], 'size': [0.9, 2.0], 'op': 0.6},
          {'type': 'motes', 'at': {'y': 0.9, 'f': 0, 'r': 0}, 'n': 22, 'stick': True, 'box': [1.6, 0.5, 1.6], 'cols': [[0.62, 0.42, 1.0], [0.8, 0.66, 1.0]], 'size': [0.09, 0.03]}]
E_FLOAT = {'legless': True, 'float': {'h': 0.95, 'amp': 0.16, 'f': 1.6}, 'mist': E_MIST}


def e_sleeves():
    return [q for arm in ('rarm', 'larm') for q in (ew(16, arm, E_ROBE), ew(17, arm, E_LINE), glow_line('eni_wear', 18, arm))]


def e_clasp():
    return [_p('torso', [0.38, 0.07, 0.38], [0, 0.92, -0.78], rot=[90, 0, 0], c=SILVER, shape='cyl', shiny=True), _p('torso', [0.34, 0.34, 0.01], [0, 0.92, -0.822], c=PATH['enigmata'], shape='decal', img='/shared/marks/badge_enigmata.png', glow=0.5, shiny=True)]


def star(pos, size, rot=0):
    """a little four-pointed silver star: long points up and down, short ones to the sides"""
    out = [_p('head', [size * 0.3, size * 0.3, 0.05], pos, c=[232, 236, 246], shape='ball', shiny=True)]
    for a, l in ((0, 1.0), (180, 1.0), (90, 0.66), (270, 0.66)):
        r = math.radians(a + rot)
        L = size * 0.5 * l
        out.append(_p('head', [size * 0.2, L, 0.045], [pos[0] - math.sin(r) * L / 2, pos[1] + math.cos(r) * L / 2, pos[2]], rot=[0, 0, a + rot], c=[232, 236, 246], shape='cyl', taper=0.04, shiny=True))
    return out


def e_mark():
    q = hand_mark('enigmata', 'rarm', size=0.86, y=-0.47, glow=0.42)
    q[0]['emit'] = {'i': 0.9, 'r': 4, 'c': [150, 84, 246]}
    return q


def e_kid(name, role, skin, face, hair, hair_c, scale, layers, **kw):
    return {"name": name, "role": role, "skin": skin, "faceStyle": face, "face": "serious", "hair": hair, "hairColor": hair_c, "hatColor": [138, 92, 236], "shirt": {"style": "tee", "color": [226, 218, 240]},
            "pants": {"style": "pants", "color": [70, 60, 84]}, "shoes": [70, 50, 44], "num": None, "layers": layers + e_mark(), "armSpread": 0.12, "scale": scale, **E_FLOAT, **kw}


long_robe = lambda: coat(E_ROBE, length=2.0, open_w=0.02) + e_float() + e_panel()
the_key = [_p('torso', [0.24, 0.05, 0.24], [0, 0.56, -0.7], rot=[90, 0, 0], c=SILVER, shape='cyl', shiny=True), _p('torso', [0.075, 0.36, 0.05], [0, 0.31, -0.7], c=SILVER, shiny=True), _p('torso', [0.14, 0.055, 0.05], [0.08, 0.17, -0.7], c=SILVER, shiny=True),
           _p('torso', [0.11, 0.055, 0.05], [0.07, 0.27, -0.7], c=SILVER, shiny=True), _p('torso', [0.11, 0.11, 0.04], [0, 0.56, -0.735], c=PATH['enigmata'], shape='ball', glow=0.8)]                # the very key Mr Sable wears later: silver, a violet stone
eni_girl = e_kid('The last Enigmata kid', 'the last kid of the seventh Path; gives the silver key away', [132, 88, 62], 'enigirl', 'eni_last', [40, 32, 40], 0.98,
                 long_robe() + e_sleeves() + e_cloak() + [ew(3, 'torso', E_CLOAK), glow_line('eni_wear', 4, 'torso'), ew(19, 'torso', E_CLOAK), ew(20, 'torso', E_LINE)]
                 + e_clasp() + the_key + [_p('torso', [0.03, 0.2, 0.02], [s_ * 0.03, 0.72, -0.72], rot=[0, 0, s_ * -12], c=E_LINE) for s_ in (-1, 1)]
                 + [ring('torso', E_DARK, -0.84, h=0.26, grow=0.2, w=2.0), _p('torso', [0.3, 0.3, 0.08], [0, -0.84, -0.72], rot=[0, 0, 45], c=SILVER, shiny=True), _p('torso', [0.13, 0.13, 0.06], [0, -0.84, -0.77], c=E_GLOW, shape='ball', glow=0.9)]
                 + star([-0.74, -0.98, -1.03], 0.3, 8) + star([-0.73, -1.62, -1.0], 0.24, -10) + star([0.56, 0.5, -0.62], 0.24, 14))
_MR = rotm(0, 40, 0) @ rotm(-26, 0, 0) @ rotm(0, 0, -14)                                            # pushed up on the left of his head, still looking at us
_mp = {'pos': [-0.66, 0.72, -0.66], 'rot': euler(_MR), 'size': [0.84, 0.84, 0.84]}
eni_boy = e_kid('Enigmata boy', 'the card reader of the seventh Path: eye cards up his sleeve, the mask pushed to the side of his head', [234, 196, 160], 'eniboy', 'eni_trick', [206, 170, 104], 0.93,
                long_robe() + sleeves(E_ROBE, 0.98, cuff=E_DARK, cuff_h=0.16)
                + [ew(3, 'torso', E_CLOAK), glow_line('eni_wear', 4, 'torso'), ew(19, 'torso', E_CLOAK), ew(20, 'torso', E_LINE)] + e_clasp()
                + [ring('torso', [92, 62, 44], -0.84, h=0.24, grow=0.2, w=2.0), _p('torso', [0.34, 0.3, 0.06], [0, -0.84, -0.7], c=SILVER, shiny=True), _p('torso', [0.19, 0.15, 0.03], [0, -0.84, -0.735], c=[60, 40, 30])]
                + [_p('hips', [0.4, 0.46, 0.24], [0.86, -0.24, -0.84], rot=[10, 0, -4], c=[108, 74, 50]), _p('hips', [0.44, 0.25, 0.32], [0.86, -0.09, -0.872], rot=[10, 0, -4], c=[80, 54, 38])]                       # the card pouch, two cards sticking out
                + [_p('hips', [0.26, 0.34, 0.012], [0.8 + 0.1 * k, 0.1 + 0.03 * k, -0.8 - 0.02 * k], rot=[8, 0, 8 - 22 * k], c=[222, 208, 255], shape='decal', img='/shared/marks/eye_card.png') for k in range(2)]
                + [sculpted('head', 0, E_CREAM, ref='eni_mask', **_mp), {**sculpted('head', 1, E_DARK, ref='eni_mask', **_mp)}, glow_line('eni_mask', 2, 'head', 0.6, [138, 84, 240], **_mp)]                          # the cream mask, tied on with a ribbon
                )
eni_little = e_kid('Enigmata little one', 'the smallest of the seventh Path, hidden in a hood that is an eye, never without the rag doll', [200, 150, 112], 'enilittle', 'eni_tiny', [112, 58, 36], 0.76,
                   long_robe() + e_sleeves() + e_cloak() + [ew(3, 'torso', E_CLOAK), glow_line('eni_wear', 4, 'torso')]
                   + [sculpted('head', 0, E_CLOAK, ref='eye_hood'), glow_line('eye_hood', 1, 'head', 1.0), glow_line('eye_hood', 2, 'head', 0.9)]
                   + [ring('torso', E_DARK, -0.84, h=0.24, grow=0.2, w=2.0), _p('torso', [0.2, 0.2, 0.12], [0, -0.84, -0.72], c=E_GLOW, shape='ball')])
OLD = {'eni_girl': eni_girl, 'eni_boy': eni_boy, 'eni_little': eni_little}
# what they hold on the sheets (and most of the time)
E_HOLD = {'eni_girl': {'pose': {'rSx': 0.15, 'rSz': 0.18}},
          'eni_boy': {'pose': {'lSx': 1.75, 'lSz': 0.1, 'rSz': 0.16}, 'attach': [{'model': 'eye_cards', 'bone': 'lhand', 'offset': [0, -0.02, 0.12], 'rot': [-100, 0, 0], 'scale': 1.25}]},
          'eni_little': {'pose': {'lSx': 1.15, 'lSz': 0.42, 'rSz': 0.1}, 'attach': [{'model': 'eni_doll', 'bone': 'lhand', 'offset': [0.3, 0.1, -0.62], 'rot': [-66, 0, 0], 'scale': 1.25}]}}
# Mr Sable as a boy ("Because I was there"): the starry cloth, the round silver glasses and the low knot he still has; a robe a size too big, no mark to be seen
sable_boy = {"name": "Mr Sable as a boy", "role": "saw what happened to the seventh Path", "skin": [140, 94, 66], "faceStyle": "sableboy", "face": "neutral", "hair": "sable_boy", "hairColor": [38, 32, 36], "hatColor": SILVER,
             "shirt": {"style": "long", "color": [220, 218, 226]}, "pants": {"style": "pants", "color": [40, 38, 52]}, "shoes": [30, 26, 30], "num": None,
             "layers": coat(ROBE, length=2.0, open_w=0.5) + lapels([88, 92, 116], 0.5, depth=1.45) + flat_collar(WHITE) + sleeves(ROBE, 2.06, cuff=SILVER, cuff_h=0.26) + skirt(ROBE, length=1.72, flare=6, top=0.12)
             + [sculpted('torso', 0, [48, 46, 78], ref='old_hood'), sculpted('torso', 1, [150, 152, 170], ref='old_hood')]
             + [_p('torso', [0.1, 0.1, 0.05], [0, y, -0.5 - T - 0.02], c=SILVER, shape='ball', shiny=True) for y in (0.3, -0.05, -0.4)] + [ring('torso', [88, 92, 116], -0.84, h=0.22, grow=0.11, w=2.0)],
             "armSpread": 0.14, "scale": 0.78}

A = {**HUNTERS, **OLD, "sable_boy": sable_boy, "ren": ren, "milo": milo, "draven": draven, "sable": sable, "sable_nokey": {**sable, "layers": [l for l in sable["layers"] if l not in key]}, "ren_marked": ren_marked, "pres": pres, "sable_pale": sable_pale, "kai": kai, "ren_bandaged": ren_bandaged, "ren_glow": ren_glow, **STUDENTS, **TEACHERS}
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
json.dump([{"label": v['name'].upper(), "actor": v, "views": W4, "h": 8.6 if 'stag' in k else 7.4} for k, v in HUNTERS.items()], open(f'{D}/sheets/hunter_items.json', 'w'))
json.dump([{"label": v['name'].upper() + ': HEAD', "actor": v, "views": W4, "h": 4.4 if 'stag' in k else 3.7, "y": 4.3} for k, v in HUNTERS.items()], open(f'{D}/sheets/hunter_head_items.json', 'w'))
json.dump([{"label": v['name'].upper(), "actor": v, "face": v['face'], "views": W4, "h": 6.5 * v['scale'], **E_HOLD[k]} for k, v in OLD.items()], open(f'{D}/sheets/old_items.json', 'w'))
json.dump([{"label": v['name'].upper(), "actor": v, "face": v['face'], "views": W4, "h": 3.2 * v['scale'], "y": 3.5 * v['scale'], **E_HOLD[k]} for k, v in OLD.items()], open(f'{D}/sheets/old_head_items.json', 'w'))
json.dump([{"label": l, "actor": A[k], "face": f, "views": ["front"], "h": h, **E_HOLD.get(k, {})} for l, k, f, h in (("REN", "ren_bandaged", "scared", 6.2), ("MR SABLE", "sable", "neutral", 6.6), ("KAI", "kai", "neutral", 6.2), ("DRAVEN", "draven", "angry", 6.4),
           ("MILO (flashback)", "milo", "scared", 6.2), ("HUNTER: THE STAG", "hunter_stag", "neutral", 8.6), ("HUNTER: THE WOLF", "hunter_wolf", "neutral", 7.4), ("HUNTER: THE RAVEN", "hunter_raven", "neutral", 7.2),
           ("THE LAST ENIGMATA KID", "eni_girl", "serious", 6.5), ("ENIGMATA BOY", "eni_boy", "serious", 6.2), ("ENIGMATA LITTLE ONE", "eni_little", "serious", 5.4), ("MR SABLE AS A BOY", "sable_boy", "scared", 5.4))], open(f'{D}/sheets/lineup3_items.json', 'w'))
print('cast:', ', '.join(f"{k} {len(v.get('layers', []))} layers" for k, v in A.items()))
