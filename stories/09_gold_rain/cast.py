"""Story 09 "Rain Is Gold" cast specs with 3D layered clothing -> cast_actors.json and the sheet item lists. Run from the repo root."""
import json, os, sys
sys.path.insert(0, 'tools')
from layers import *
from layers import _p, T

D = 'stories/09_gold_rain'
ren = json.load(open('shared/characters.json'))['ren']
GOLD = [236, 186, 48]

# Grandma: mustard knitted shawl with a fringe over a long green floral dress, big wooden beads, gold ball earrings, gold glasses (face)
SHAWL = {'color': [214, 160, 52], 'pattern': 'knitfine'}
fringe_ = [_p('torso', [0.06, 0.22, 0.04], [x, -0.18, -0.5 - T - 0.03], c=[190, 136, 40]) for x in (-0.92, -0.78, -0.64, -0.5, 0.5, 0.64, 0.78, 0.92)]
fringe_ += [_p('torso', [0.06, 0.22, 0.04], [x, -0.18, 0.5 + T + 0.03], c=[190, 136, 40]) for x in (-0.84, -0.56, -0.28, 0.0, 0.28, 0.56, 0.84)]
grandma = {"name": "Grandma", "role": "keeps the family in the basement when it rains gold; 'Nothing falls from the sky for free.'",
           "skin": [120, 80, 56], "faceStyle": "gran9", "face": "smile",
           "hair": "gran_bun", "hairColor": [214, 214, 218], "hatColor": [150, 52, 92], "hairColor2": [232, 150, 50],
           "shirt": {"style": "long", "color": [46, 118, 78], "color2": [250, 220, 120], "pattern": "floral"},
           "pants": {"style": "longskirt", "color": [46, 118, 78], "color2": [250, 220, 120], "pattern": "floral"}, "shoes": [120, 40, 50], "num": None,
           "layers": coat(SHAWL, length=1.2, open_w=0.78) + sleeves(SHAWL, 0.8) + fringe_
           + necklace([142, 92, 52], n=9, r=0.36, z=-0.57, bead=0.15)
           + [_p('head', [0.14, 0.14, 0.14], [s * 0.63, -0.22, -0.02], c=GOLD, shape='ball', shiny=True) for s in (-1, 1)]
           + skirt({'color': [46, 118, 78], 'color2': [250, 220, 120], 'pattern': 'floral'}, length=1.55, flare=6),
           "scale": 1.04}

# Bea: yellow raincoat (toggles, pockets, hood down at the back), pink polka-dot leggings, red rain boots; afro puffs
RAIN = [255, 206, 36]
bea = {"name": "Bea", "role": "Ren's little sister; 'Why can't we catch gold too?'", "skin": [168, 112, 78], "faceStyle": "bea9", "face": "smile",
       "hair": "afro_puffs", "hairColor": [66, 42, 30], "hatColor": [255, 206, 36], "hairColor2": [255, 92, 150],
       "shirt": {"style": "tee", "color": [255, 150, 190]},
       "pants": {"style": "pants", "color": [255, 160, 200], "color2": [255, 255, 255], "pattern": "polka"}, "shoes": [214, 40, 44], "num": None,
       "layers": coat(RAIN, length=1.96, open_w=0.24) + sleeves(RAIN, 1.7, cuff=[240, 180, 20], cuff_h=0.18)
       + [_p('torso', [0.12, 0.26, 0.08], [s * 0.2, y, -0.66], c=[150, 90, 40], shape='cyl', rot=[0, 0, 90]) for y in (0.5, 0.0, -0.5) for s in (-1, 1)]   # toggles
       + [_p('torso', [0.5, 0.42, 0.05], [s * 0.6, -0.52, -0.62], c=[240, 180, 20]) for s in (-1, 1)]                         # pockets
       + [_p('torso', [1.3, 0.52, 0.5], [0, 0.86, 0.76], c=RAIN, shape='ball')]                                             # hood down at the back
       + [ring(leg, [214, 40, 44], -0.615, h=0.83, grow=0.1) for leg in ('rleg', 'lleg')]                                   # rain boots (sole 0.03 past the leg end: no shared face)
       + [ring(leg, [255, 240, 240], -0.18, h=0.06, grow=0.14) for leg in ('rleg', 'lleg')],
       "scale": 0.78}

# Leo: white polo with a popped collar, gold chain, gold watch, gold backpack, navy chino shorts, white socks, gold sneakers; blond quiff + shades
pack = [_p('torso', [1.36, 1.46, 0.5], [0, -0.04, 0.5 + T + 0.27], c=GOLD, shiny=True),                         # the bag
        _p('torso', [1.0, 0.6, 0.18], [0, -0.38, 0.5 + T + 0.64], c=[214, 160, 34], shiny=True),                 # front pocket
        _p('torso', [1.02, 0.06, 0.2], [0, -0.06, 0.5 + T + 0.66], c=[150, 110, 20]),                           # its zip
        _p('torso', [0.5, 0.1, 0.1], [0, 0.74, 0.5 + T + 0.3], c=[150, 110, 20])]                              # top handle
pack += [_p('torso', [0.24, 2.02, T], [s * 0.5, 0.02, -0.5 - T / 2 - 0.02], c=[214, 160, 34]) for s in (-1, 1)]   # straps down the front
pack += [_p('torso', [0.24, T, 1.2], [s * 0.5, 1.0 + T / 2 + 0.01, 0.06], c=[214, 160, 34]) for s in (-1, 1)]     # over the shoulders
leo = {"name": "Leo", "role": "Ren's best friend; catches the most gold in town; 'You're just jealous, Basement Boy.'",
       "skin": [236, 200, 170], "faceStyle": "leo9", "face": "smile",
       "hair": "quiff", "hairColor": [236, 194, 88], "hatColor": [30, 30, 40], "hairColor2": GOLD,
       "shirt": {"style": "tee", "color": [252, 170, 196]},
       "pants": {"style": "shorts", "color": [36, 52, 104], "socks": [250, 250, 250], "socksHigh": False}, "shoes": GOLD, "num": None,
       "layers": [_p('torso', [0.5, 0.36, 0.06], [s * 0.26, 0.94, -0.56], rot=[-30, 0, s * 24], c=[252, 252, 252]) for s in (-1, 1)]   # popped collar
       + [_p('torso', [0.12, 0.12, 0.06], [0, y, -0.56], c=[252, 252, 252], shape='ball') for y in (0.72, 0.5)]
       + necklace(GOLD, n=11, r=0.34, z=-0.57, bead=0.09)
       + [ring('larm', GOLD, -0.62, h=0.16, grow=-0.1)]
       + [_p('torso', [0.3, 0.3, 0.05], [0.58, 0.4, -0.56], c=[36, 52, 104], shape='ball')]                     # a little crest on the polo
       + [_p('torso', [0.32, 0.2, 0.04], [s * 0.17, 0.3, -0.6], c=[24, 24, 30], shiny=True) for s in (-1, 1)]       # gold shades hooked on the polo
       + [_p('torso', [0.38, 0.26, 0.03], [s * 0.17, 0.3, -0.585], c=GOLD, shiny=True) for s in (-1, 1)]
       + [_p('torso', [0.08, 0.36, 0.03], [0, 0.42, -0.6], c=GOLD, shiny=True)]
       + pack,
       "scale": 1.0}

# Mr. Henderson: maroon satin robe with a belt over blue-and-white striped pyjamas, gold slippers; ginger comb-over + 3D walrus mustache
ROBE = {'color': [124, 30, 44]}
henderson = {"name": "Mr. Henderson", "role": "the neighbour the hook pulls up into the clouds, still hugging his sack of gold",
             "skin": [234, 178, 152], "faceStyle": "hend9", "face": "smile",
             "hair": "side_swoop", "hairColor": [196, 96, 40], "hatColor": [196, 96, 40],
             "shirt": {"style": "long", "color": [90, 130, 210], "color2": [245, 245, 250], "pattern": "stripes"},
             "pants": {"style": "pants", "color": [90, 130, 210], "color2": [245, 245, 250], "pattern": "stripes"}, "shoes": GOLD, "num": None,
             "layers": coat(ROBE, length=2.0, open_w=0.56) + lapels([96, 20, 34], 0.56) + sleeves(ROBE, 1.7, cuff=[96, 20, 34], cuff_h=0.24)
             + [ring('torso', [96, 20, 34], -0.5, h=0.18, grow=0.02, w=2.0, d=1.2),
                _p('torso', [0.28, 0.22, 0.16], [-0.38, -0.5, -0.72], c=[96, 20, 34], shape='ball'),
                _p('torso', [0.12, 0.6, 0.06], [-0.42, -0.84, -0.74], rot=[0, 0, -8], c=[96, 20, 34])]
             + walrus_mustache([196, 96, 40]),
             "scale": 1.08}

# The Mayor (as the statue is modelled): purple three-piece suit, gold sash, gold buttons, red tie, gold watch chain
SUIT = {'color': [92, 50, 140]}
sash = [_p('torso', [0.36, 2.62, 0.05], [0, 0, -0.5 - 2 * T - 0.04], rot=[0, 0, 38], c=GOLD, shiny=True),
        _p('torso', [0.36, 2.62, 0.05], [0, 0, 0.5 + T + 0.04], rot=[0, 0, -38], c=GOLD, shiny=True)]
mayor = {"name": "The Mayor", "role": "built a 20-foot solid gold statue of himself in the town square", "skin": [96, 60, 42], "faceStyle": "mayor9", "face": "smile",
         "hair": "slick_back", "hairColor": [46, 36, 32], "hatColor": [22, 20, 22], "hairColor2": [196, 196, 202],
         "shirt": {"style": "long", "color": [250, 248, 240]},
         "pants": {"style": "pants", "color": [92, 50, 140]}, "shoes": [24, 20, 24], "num": None,
         "layers": tie([200, 36, 44], z=-0.56) + coat(SUIT, length=2.0, open_w=0.5, depth=2) + lapels([70, 36, 110], 0.5, depth=2)
         + sleeves(SUIT, 1.84, cuff=[250, 248, 240], cuff_h=0.12) + buttons(GOLD, 0.34, [0.0, -0.4], z=-0.5 - 2 * T - 0.03)
         + watch_chain(GOLD, z=-0.5 - 2 * T - 0.03) + sash + leg_cuffs([70, 36, 110]),
         "scale": 1.1}
# ...and how he runs out at the end: purple silk pyjamas with gold stars, the sash still on, gold slippers
mayor_pj = dict(mayor, name="The Mayor (pyjamas)", role="runs out in his pyjamas, screaming, as the statue goes up",
                shirt={"style": "long", "color": [110, 64, 170], "color2": [250, 210, 80], "pattern": "stars"},
                pants={"style": "pants", "color": [110, 64, 170], "color2": [250, 210, 80], "pattern": "stars"}, shoes=GOLD,
                layers=flat_collar([140, 96, 200]) + buttons(GOLD, 0.0, [0.5, 0.0, -0.5], z=-0.58) + sash
                + [ring(a, [140, 96, 200], -0.9, h=0.16, grow=0.04) for a in ('rarm', 'larm')])

# The weather lady (on TV): teal blazer with dark lapels and a gold star pin, white blouse, black pencil skirt, red heels; big red curls
BLAZER = {'color': [24, 160, 168]}
wx = {"name": "The weather lady", "role": "the most famous person in town; 'Tomorrow, one hundred percent chance of gold!'",
      "skin": [210, 164, 124], "faceStyle": "wx9", "face": "smile",
      "hair": "glam_curls", "hairColor": [178, 50, 30], "hatColor": [178, 50, 30],
      "shirt": {"style": "long", "color": [250, 250, 250]},
      "pants": {"style": "longskirt", "color": [26, 26, 30]}, "shoes": [210, 30, 40], "num": None,
      "layers": coat(BLAZER, length=1.9, open_w=0.56) + lapels([16, 100, 108], 0.56) + sleeves(BLAZER, 1.8, cuff=[16, 100, 108])
      + buttons(GOLD, 0.0, [-0.5], z=-0.64) + star_pin(GOLD, -0.6, 0.42, z=-0.62)
      + skirt({'color': [26, 26, 30]}, length=1.4, flare=2),
      "scale": 1.06}

# Grandpa in the 1979 photo: brown leather jacket with wide lapels, orange shirt with a big collar, denim bell-bottoms; afro + pick, mustache
LEATHER = {'color': [110, 62, 34]}
grandpa = {"name": "Grandpa (1979)", "role": "in Grandma's photo next to a wheelbarrow full of gold; he 'didn't move to the city either'",
           "skin": [108, 70, 48], "faceStyle": "gpa9", "face": "happy",
           "hair": "afro_pick", "hairColor": [52, 36, 28], "hatColor": [226, 60, 50],
           "shirt": {"style": "long", "color": [240, 130, 40]},
           "pants": {"style": "jeans", "color": [70, 100, 160]}, "shoes": [80, 46, 26], "num": None,
           "layers": coat(LEATHER, length=1.9, open_w=0.66) + lapels([88, 48, 26], 0.66) + sleeves(LEATHER, 1.8, cuff=[88, 48, 26])
           + [_p('torso', [0.6, 0.42, 0.05], [s * 0.28, 0.82, -0.5 - T - 0.06], rot=[0, 0, s * 36], c=[240, 130, 40]) for s in (-1, 1)]   # the big 70s collar
           + [ring(leg, [70, 100, 160], -0.84, h=0.32, grow=0.16) for leg in ('rleg', 'lleg')],                                     # bell-bottoms
           "scale": 1.08}

for spec, spread in ((grandma, 0.16), (bea, 0.06), (leo, 0.1), (henderson, 0.08), (mayor, 0.08), (mayor_pj, 0.04), (wx, 0.12), (grandpa, 0.08)):
    spec['armSpread'] = spread
mayor_statue = dict(mayor, name="The Mayor's statue", role="20 feet of solid gold in the town square", statue=True, scale=3.4, face="smug")
A = {"ren": ren, "grandma": grandma, "bea": bea, "leo": leo, "henderson": henderson, "mayor": mayor, "mayor_pj": mayor_pj, "wx": wx, "grandpa": grandpa, "mayor_statue": mayor_statue}
json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
labels = {"ren": "REN", "grandma": "GRANDMA", "bea": "BEA", "leo": "LEO", "henderson": "MR. HENDERSON", "mayor": "THE MAYOR",
          "mayor_pj": "THE MAYOR (PYJAMAS)", "wx": "THE WEATHER LADY", "grandpa": "GRANDPA (1979)", "mayor_statue": "THE MAYOR'S STATUE"}
os.makedirs(f'{D}/sheets', exist_ok=True)
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front"]} for k, v in A.items()], open(f'{D}/sheets/lineup_items.json', 'w'))
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front", "3/4", "side", "back"]} for k, v in A.items()], open(f'{D}/sheets/cast_items.json', 'w'))
print('cast:', ', '.join(f"{k} {len(v.get('layers', []))} layers" for k, v in A.items()))
