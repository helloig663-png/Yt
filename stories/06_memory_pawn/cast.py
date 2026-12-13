"""Story 06 cast specs with 3D layered clothing -> cast_actors.json and the sheet item lists. Run from the repo root."""
import json, os, sys
sys.path.insert(0, 'tools')
from layers import *
from layers import _p

D = 'stories/06_memory_pawn'
ren = json.load(open('shared/characters.json'))['ren']

MINT = {'color': [120, 196, 170], 'pattern': 'knitfine'}
PLAID = {'color': [176, 52, 58], 'color2': [40, 40, 70], 'color3': [250, 240, 230], 'pattern': 'plaid'}
mia = {"name": "Mia", "role": "Ren's forgotten best friend", "skin": [232, 188, 152], "faceStyle": "mia", "face": "smile",
       "hair": "bob_clip", "hairColor": [96, 54, 34], "hatColor": [255, 204, 40],
       "shirt": {"style": "tee", "color": [250, 250, 248]},
       "pants": {"style": "skirt", "color": [176, 52, 58], "color2": [40, 40, 70], "pattern": "plaid", "socks": [44, 48, 86], "socksHigh": True},
       "shoes": [40, 30, 30], "num": None,
       "layers": coat(MINT, length=1.96, open_w=0.5) + sleeves(MINT, 1.72, cuff=[96, 168, 144]) + flat_collar([252, 252, 250])
       + buttons([255, 240, 200], 0.33, [0.55, 0.15, -0.25, -0.65]) + heart([235, 90, 120], -0.55, 0.38, z=-0.61)
       + strap_bag([150, 92, 58], [170, 108, 66], [130, 78, 46], side=1) + skirt(PLAID, length=0.92)}

ARGYLE = {'color': [54, 82, 60], 'color2': [90, 120, 90], 'color3': [200, 170, 90], 'pattern': 'argyle'}
gus = {"name": "Old Gus", "role": "pawnbroker, keeps the memory jars", "skin": [206, 160, 122], "faceStyle": "gus", "face": "neutral",
       "hair": "visor_wild", "hairColor": [238, 238, 242], "hatColor": [40, 128, 84],
       "shirt": {"style": "long", "color": [236, 226, 200]},
       "pants": {"style": "pants", "color": [104, 78, 56]}, "shoes": [40, 28, 20], "num": None,
       "layers": vest(ARGYLE) + buttons([214, 178, 80], 0, [-0.05, -0.35, -0.65], z=-0.6, size=0.09)
       + chest_pocket([40, 62, 46], 0.55, 0.12, pen=[30, 60, 160]) + watch_chain([226, 186, 70])
       + bowtie([128, 30, 40]) + [ring(a, [128, 30, 40], 0.25, h=0.1, grow=0.03) for a in ('rarm', 'larm')]
       + leg_cuffs([124, 96, 70]) + walrus_mustache([226, 226, 230])}

vale = {"name": "Mr. Vale", "role": "richest man in town, collects gold jars", "skin": [238, 218, 202], "faceStyle": "vale", "face": "neutral",
        "hair": "tophat", "hairColor": [22, 20, 22], "hatColor": [24, 24, 28], "hairColor2": [150, 22, 32],
        "shirt": {"style": "long", "color": [248, 248, 248]},
        "pants": {"style": "pants", "color": [34, 34, 40], "stripe": [90, 90, 100]}, "shoes": [14, 14, 16], "num": None,
        # layered outward: waistcoat (z -0.54) < tie (-0.61) < jacket (-0.62) < lapels / pocket square / pin (-0.69..-0.72)
        "layers": vest([78, 78, 90], v_depth=0.62, open_w=0.56) + tie([160, 24, 36], z=-0.61)
        + coat([30, 30, 36], length=2.25, open_w=0.95, top=1.0, depth=2) + lapels([48, 48, 56], 0.95, depth=2)
        + sleeves([30, 30, 36], 1.85, cuff=[248, 248, 248], cuff_h=0.1) + pocket_square([200, 30, 44], z=-0.7)
        + star_pin([226, 186, 70], -0.62, 0.45, z=-0.71) + watch_chain([226, 186, 70], z=-0.6)
        + pencil_mustache([30, 26, 24])}

baker = {"name": "The baker", "role": "sold his wedding memory (opening example)", "skin": [122, 80, 54], "faceStyle": "baker", "face": "smile",
         "hair": "chef_hat", "hairColor": [30, 24, 22], "hatColor": [250, 250, 250],
         "shirt": {"style": "long", "color": [168, 200, 232]},
         "pants": {"style": "pants", "color": [40, 40, 44], "color2": [240, 240, 240], "pattern": "gingham"}, "shoes": [30, 30, 30], "num": None,
         "layers": apron([252, 252, 250], [232, 232, 228], pocket=[238, 238, 234])
         + neckerchief({'color': [200, 40, 40], 'color2': [250, 250, 250], 'pattern': 'polka'}, [170, 30, 30])
         + [ring(a, [150, 184, 220], -0.05, h=0.22, grow=0.06) for a in ('rarm', 'larm')]
         + handlebar_mustache([44, 28, 20])}

FLORAL = {'color': [240, 140, 170], 'color2': [255, 230, 236], 'pattern': 'floral'}
LEMON = {'color': [252, 214, 96], 'pattern': 'knitfine'}
wife = {"name": "The baker's wife", "role": "gets introduced to her husband every morning", "skin": [104, 66, 44], "faceStyle": "lady", "face": "smile",
        "hair": "curly", "hairColor": [26, 20, 18],
        "shirt": {"style": "dress", "color": [240, 140, 170], "color2": [255, 230, 236], "pattern": "floral"},
        "pants": {"style": "longskirt", "color": [240, 140, 170], "color2": [255, 230, 236], "pattern": "floral"}, "shoes": [200, 60, 90], "num": None,
        "layers": coat(LEMON, length=1.45, open_w=0.8) + sleeves(LEMON, 1.15, cuff=[236, 196, 80]) + buttons([255, 255, 255], 0.48, [0.6, 0.25, -0.1])
        + necklace([250, 250, 250]) + [ring('torso', [210, 70, 110], -0.88, h=0.12, grow=0.02, w=2.0, d=1.0)]
        + skirt(FLORAL, length=1.55, flare=8)}

TEAL = [36, 164, 170]
grandma = {"name": "Neighbour's grandma", "role": "sold the memory of her bad knee (still limps); sporty grandma", "skin": [242, 214, 196],
           "faceStyle": "granny", "face": "smile", "hair": "curlers_scarf", "hairColor": [196, 170, 226], "hatColor": [236, 72, 120], "hairColor2": [255, 170, 200],
           "shirt": {"style": "tee", "color": [250, 250, 250]},
           "pants": {"style": "pants", "color": TEAL, "stripe": [250, 250, 250]}, "shoes": [248, 248, 248], "num": None,
           "layers": coat(TEAL, length=1.9, open_w=0.42) + zip_edges([250, 250, 250], 0.42, length=1.9)
           + [_p('torso', [2.0, 0.22, 0.12], [0, 1.02, -0.5], c=TEAL)]
           + sleeves(TEAL, 1.82, cuff=[250, 250, 250]) + sleeve_stripes([250, 250, 250], 1.82) + heart([236, 72, 120], -0.55, 0.45, z=-0.61)
           + fanny_pack([236, 72, 120], [250, 210, 70]) + [ring('larm', [236, 72, 120], -0.62, h=0.16, grow=0.1)]
           + leg_cuffs(TEAL, y=-0.86, h=0.14)}

for spec, spread in ((mia, 0.16), (wife, 0.16), (grandma, 0.08), (gus, 0.06), (vale, 0.06), (baker, 0.06)):
    spec['armSpread'] = spread     # arms rest a little away from skirts and coats
A = {"ren": ren, "mia": mia, "gus": gus, "vale": vale, "baker": baker, "wife": wife, "grandma": grandma}
json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
labels = {"ren": "REN", "mia": "MIA", "gus": "OLD GUS", "vale": "MR. VALE", "baker": "THE BAKER", "wife": "BAKER'S WIFE", "grandma": "NEIGHBOUR'S GRANDMA"}
os.makedirs(f'{D}/sheets', exist_ok=True)
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front"]} for k, v in A.items()], open(f'{D}/sheets/lineup_items.json', 'w'))
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front", "3/4", "side", "back"]} for k, v in A.items()], open(f'{D}/sheets/cast_items.json', 'w'))
print('cast:', ', '.join(f"{k} {len(v.get('layers', []))} layers" for k, v in A.items()))
