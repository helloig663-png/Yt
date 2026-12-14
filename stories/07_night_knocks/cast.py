"""Story 07 cast specs with 3D layered clothing -> cast_actors.json and the sheet item lists. Run from the repo root."""
import json, os, sys
sys.path.insert(0, 'tools')
from layers import *
from layers import _p, T

D = 'stories/07_night_knocks'
ren = json.load(open('shared/characters.json'))['ren']

# Mom: lavender fluffy bathrobe (shawl collar, belt with a knot, wide cuffs) over star pajamas, bunny slippers
ROBE = {'color': [190, 164, 226], 'pattern': 'knitfine'}
ROBE_L = [226, 212, 246]
bunny = []
W, PK = [250, 250, 252], [250, 170, 190]
for leg in ('rleg', 'lleg'):
    bunny += [ring(leg, W, -0.86, h=0.24, grow=0.14),
              _p(leg, [0.9, 0.36, 0.5], [0, -0.84, -0.6], c=W, shape='ball'),                          # fluffy toe
              _p(leg, [0.12, 0.08, 0.06], [0, -0.78, -0.86], c=PK, shape='ball'),                        # nose
              _p(leg, [0.18, 0.46, 0.12], [-0.17, -0.5, -0.62], rot=[-12, 0, 12], c=W, shape='ball'),   # ears
              _p(leg, [0.18, 0.46, 0.12], [0.17, -0.5, -0.62], rot=[-12, 0, -12], c=W, shape='ball'),
              _p(leg, [0.09, 0.3, 0.05], [-0.17, -0.5, -0.69], rot=[-12, 0, 12], c=PK, shape='ball'),
              _p(leg, [0.09, 0.3, 0.05], [0.17, -0.5, -0.69], rot=[-12, 0, -12], c=PK, shape='ball')]
mom = {"name": "Mom", "role": "Ren's mom; 'It's counting to keep us safe'", "skin": [236, 196, 166], "faceStyle": "mom7", "face": "smile",
       "hair": "sleepmask_pony", "hairColor": [150, 62, 36], "hatColor": [240, 150, 184], "hairColor2": [255, 210, 80],
       "shirt": {"style": "tee", "color": [250, 196, 214], "color2": [255, 255, 255], "pattern": "stars"},
       "pants": {"style": "pants", "color": [150, 128, 210], "color2": [255, 240, 160], "pattern": "stars"}, "shoes": [250, 250, 252], "num": None,
       "layers": coat(ROBE, length=2.0, open_w=0.62) + lapels(ROBE_L, 0.62) + sleeves(ROBE, 1.8, cuff=ROBE_L, cuff_h=0.26)
       + [ring('torso', [160, 132, 204], -0.62, h=0.16, grow=-0.06, w=2.0, d=1.2),
          _p('torso', [0.3, 0.24, 0.16], [0.42, -0.62, -0.7], c=[160, 132, 204], shape='ball'),
          _p('torso', [0.1, 0.62, 0.06], [0.36, -0.98, -0.72], rot=[0, 0, 10], c=[160, 132, 204]),
          _p('torso', [0.1, 0.56, 0.06], [0.5, -0.96, -0.72], rot=[0, 0, -12], c=[160, 132, 204])]
       + skirt(ROBE, length=1.15, flare=5, top=0.12) + bunny}

# Dad: open red buffalo-flannel shirt (sleeves rolled) over a white tee, grey joggers, wristwatch, striped nightcap
FLANNEL = {'color': [178, 34, 40], 'color2': [24, 20, 24], 'color3': [24, 20, 24], 'pattern': 'plaid'}
dad = {"name": "Dad", "role": "Ren's dad; 'It miscounted, buddy'", "skin": [214, 168, 130], "faceStyle": "dad7", "face": "smile",
       "hair": "nightcap", "hairColor": [84, 56, 36], "hatColor": [52, 84, 170], "hairColor2": [245, 245, 250],
       "shirt": {"style": "tee", "color": [246, 246, 244]},
       "pants": {"style": "pants", "color": [128, 128, 136]}, "shoes": [110, 72, 44], "num": None,
       "layers": coat(FLANNEL, length=2.0, open_w=0.74) + sleeves(FLANNEL, 1.0, cuff=[150, 28, 34], cuff_h=0.22)
       + [_p('torso', [0.4, 0.3, 0.05], [s * 0.24, 0.86, -0.5 - T - 0.03], rot=[0, 0, s * 30], c=[150, 28, 34]) for s in (-1, 1)]
       + chest_pocket([150, 28, 34], 0.66, 0.38, z=-0.61) + buttons([240, 236, 226], -0.47, [0.55, 0.15, -0.25, -0.65], z=-0.62, size=0.09)
       + [ring('larm', [30, 30, 34], -0.62, h=0.14, grow=-0.12), _p('larm', [0.24, 0.24, 0.05], [0, -0.62, -0.535], c=[220, 220, 226], shape='cyl', rot=[90, 0, 0], shiny=True)]
       + leg_cuffs([100, 100, 108], y=-0.86, h=0.2)}

# Mrs. Pell: plum cardigan, cream high-collared blouse with a cameo brooch, long grey skirt; cat-eye glasses on a chain (face)
PLUM = {'color': [104, 44, 92], 'pattern': 'knitfine'}
pell = {"name": "Mrs. Pell", "role": "lives alone at the end of the street; still sets a plate for Harold", "skin": [244, 220, 206], "faceStyle": "pell", "face": "smile",
        "hair": "beehive_pin", "hairColor": [208, 208, 216], "hatColor": [250, 246, 236], "hairColor2": [168, 56, 136],
        "shirt": {"style": "long", "color": [244, 236, 220]},
        "pants": {"style": "longskirt", "color": [112, 112, 120]}, "shoes": [24, 22, 24], "num": None,
        "layers": coat(PLUM, length=1.9, open_w=0.44) + sleeves(PLUM, 1.8, cuff=[80, 30, 70])
        + buttons([250, 246, 236], 0.3, [0.5, 0.1, -0.3, -0.7], z=-0.62)
        + [ring('torso', [244, 236, 220], 1.07, h=0.18, grow=0, w=1.2, d=1.12)]
        + flat_collar([250, 246, 236])
        + [_p('torso', [0.24, 0.3, 0.05], [0, 0.56, -0.56], c=[226, 186, 70], shape='ball', shiny=True),
           _p('torso', [0.19, 0.25, 0.05], [0, 0.56, -0.58], c=[232, 120, 104], shape='ball'),
           _p('torso', [0.1, 0.14, 0.04], [0, 0.57, -0.61], c=[252, 244, 232], shape='ball')]
        + skirt({'color': [112, 112, 120]}, length=1.6, flare=6)}

# Harold (the Lodger): grey skin, brown cardigan with suede elbow patches, mustard shirt, green knit tie, grey slacks, maroon slippers
BROWN = {'color': [122, 82, 52], 'pattern': 'knitfine'}
harold = {"name": "Harold", "role": "the old man living in Ren's closet; 'Can I stay?'", "skin": [150, 158, 154], "faceStyle": "harold", "face": "smile",
          "hair": "flatcap_wisps", "hairColor": [206, 206, 210], "hatColor": [108, 92, 72],
          "shirt": {"style": "long", "color": [214, 180, 90]},
          "pants": {"style": "pants", "color": [96, 96, 104]}, "shoes": [112, 36, 40], "num": None,
          "layers": tie([52, 86, 62], z=-0.56) + coat(BROWN, length=1.95, open_w=0.52, depth=2) + sleeves(BROWN, 1.82, cuff=[96, 62, 38])
          + buttons([70, 46, 28], 0.33, [0.45, 0.05, -0.35, -0.75], z=-0.68)
          + [_p(a, [0.56, 0.46, 0.05], [0, -0.1, 0.5 + T + 0.03], c=[92, 60, 36]) for a in ('rarm', 'larm')]
          + leg_cuffs([80, 80, 88])}

# the mailman (opening example): postal cap, light-blue shirt with navy pocket and collar, mail satchel, navy shorts, socks
mailman = {"name": "The mailman", "role": "lives alone: one knock", "skin": [152, 102, 70], "faceStyle": "confident", "face": "smile",
           "hair": "mail_cap", "hairColor": [24, 20, 20], "hatColor": [32, 42, 84], "hairColor2": [16, 16, 18],
           "shirt": {"style": "tee", "color": [160, 198, 232]},
           "pants": {"style": "shorts", "color": [36, 46, 88], "socks": [240, 240, 244], "socksHigh": True}, "shoes": [20, 20, 22], "num": None,
           "layers": flat_collar([130, 170, 214]) + chest_pocket([36, 46, 88], 0.55, 0.35, z=-0.56) + heart([200, 40, 50], 0.55, 0.62, z=-0.6)
           + strap_bag([36, 46, 88], [140, 92, 52], [120, 76, 40], side=1)
           + [ring(a, [36, 46, 88], 0.6, h=0.12, grow=0.04) for a in ('rarm', 'larm')]}

for spec, spread in ((mom, 0.14), (pell, 0.16), (dad, 0.06), (harold, 0.06), (mailman, 0.06)):
    spec['armSpread'] = spread
A = {"ren": ren, "mom": mom, "dad": dad, "pell": pell, "harold": harold, "mailman": mailman}
json.dump(A, open(f'{D}/cast_actors.json', 'w'), indent=1)
labels = {"ren": "REN", "mom": "MOM", "dad": "DAD", "pell": "MRS. PELL", "harold": "HAROLD", "mailman": "THE MAILMAN"}
os.makedirs(f'{D}/sheets', exist_ok=True)
vis = {"label": "THE VISITOR", "prop": {"model": "visitor", "scale": 1}, "h": 9.4, "views": ["front", "3/4", "side", "back"]}
lineup = [{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front"]} for k, v in A.items()]
json.dump(lineup + [dict(vis, views=["front"], extra=[{"actor": "ren", "dx": 3.2}], h=9.4)], open(f'{D}/sheets/lineup_items.json', 'w'))
json.dump([{"label": labels[k], "actor": v, "face": v.get('face', 'smile'), "views": ["front", "3/4", "side", "back"]} for k, v in A.items()], open(f'{D}/sheets/cast_items.json', 'w'))
json.dump([vis, dict(vis, label="THE VISITOR (pointing)", prop={"model": "visitor_point"}, limbs={"armR": [-95, 0, 0]}),
           dict(vis, label="THE VISITOR (grab) + REN for size", prop={"model": "visitor_grab"}, extra=[{"actor": "ren", "dx": 3.4}], views=["front", "3/4"])],
          open(f'{D}/sheets/visitor_items.json', 'w'))
print('cast:', ', '.join(f"{k} {len(v.get('layers', []))} layers" for k, v in A.items()))
