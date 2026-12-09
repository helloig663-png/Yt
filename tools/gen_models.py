"""Generate shared/models.json: small Roblox-style part models used as story props (dragons, eggs, backpack...).

Each model is a list of parts in MODEL space (studs): y up, the model's front is -Z (same as actors), origin on the ground
(or at the attach point for hand/back props). Part schema = map parts (shape/size/pos/rot/color/mat) plus:
  c      instead of color: 'main' | 'accent' | 'belly' -> taken from the prop's colors (one model, many colourings)
  tag    'wingL' | 'wingR' (flap around `pivot`), 'light' (spotlight pointing -Z), 'beam' (soft light cone)
  pivot  [x,y,z] rotation centre for tagged parts
Both the preview (preview/engine.js) and Studio (StoryDirector) build props from this file.
usage: python3 tools/gen_models.py
"""
import json
import os

M = {}


def P(shape, size, pos, color=None, mat='SmoothPlastic', rot=None, **kw):
    p = {'shape': shape, 'size': size, 'pos': pos, 'mat': mat}
    if isinstance(color, str):
        p['c'] = color
    else:
        p['color'] = color or [200, 200, 200]
    if rot:
        p['rot'] = rot
    p.update(kw)
    return p


# ---------------------------------------------------------------- dragon (scale 1 = about pony size; bus-size ~ scale 2.6)
def dragon():
    d = []
    d.append(P('Ball', [3.0, 2.6, 5.6], [0, 3.2, 0.3], 'main', rot=[-8, 0, 0]))            # body
    d.append(P('Ball', [2.7, 2.7, 2.6], [0, 3.7, -1.8], 'main'))                            # chest
    d.append(P('Ball', [2.0, 1.8, 4.8], [0, 2.75, -0.3], 'belly'))                          # belly plates
    d.append(P('Ball', [1.5, 1.6, 1.5], [0, 4.8, -2.7], 'main'))                            # neck
    d.append(P('Ball', [1.3, 1.4, 1.3], [0, 5.7, -3.1], 'main'))
    d.append(P('Ball', [2.0, 1.7, 2.0], [0, 6.6, -3.4], 'main'))                            # head
    d.append(P('Ball', [1.4, 1.0, 1.9], [0, 6.3, -4.6], 'main'))                            # snout
    d.append(P('Ball', [1.2, 0.55, 1.6], [0, 5.85, -4.4], 'belly'))                         # jaw
    for s in (-1, 1):
        d.append(P('Ball', [0.6, 0.66, 0.3], [s * 0.55, 6.9, -4.25], [255, 255, 255]))    # eye white
        d.append(P('Ball', [0.32, 0.46, 0.2], [s * 0.56, 6.88, -4.38], [20, 20, 24]))     # pupil
        d.append(P('Ball', [0.12, 0.12, 0.08], [s * 0.5, 7.02, -4.47], [255, 255, 255]))  # glint
        d.append(P('Ball', [0.2, 0.12, 0.1], [s * 0.32, 6.45, -5.5], [40, 20, 20]))       # nostril
        d.append(P('Wedge', [0.3, 1.1, 0.7], [s * 0.55, 7.55, -2.9], 'accent', rot=[-55, 0, 0]))  # horn
        d.append(P('Wedge', [0.12, 0.7, 0.8], [s * 1.0, 6.9, -3.0], 'accent', rot=[0, s * 30, s * 35]))  # ear frill
        # legs: thigh + shin + foot
        d.append(P('Ball', [0.95, 1.5, 1.0], [s * 0.95, 2.4, -1.6], 'main'))
        d.append(P('Ball', [0.7, 1.2, 0.7], [s * 1.0, 1.1, -1.75], 'main'))
        d.append(P('Ball', [0.95, 0.5, 1.3], [s * 1.0, 0.28, -2.0], 'main'))
        d.append(P('Ball', [1.3, 2.0, 1.6], [s * 1.15, 2.6, 1.5], 'main'))
        d.append(P('Ball', [0.85, 1.4, 0.9], [s * 1.2, 1.1, 2.0], 'main'))
        d.append(P('Ball', [1.05, 0.5, 1.5], [s * 1.2, 0.28, 1.7], 'main'))
        # wing: bony arm + triangular membrane, pivoting at the shoulder
        tag = 'wingR' if s > 0 else 'wingL'
        piv = [s * 1.0, 4.6, -0.6]
        d.append(P('Block', [3.4, 0.22, 0.3], [s * 2.6, 4.95, -0.95], 'main', rot=[0, 0, s * 8], tag=tag, pivot=piv))
        d.append(P('Wedge', [0.14, 3.3, 3.8], [s * 2.6, 4.75, 0.9], 'accent', rot=[0, 0, s * 90 + s * 6], tag=tag, pivot=piv))
        d.append(P('Wedge', [0.14, 1.8, 2.6], [s * 4.4, 5.7, 0.2], 'accent', rot=[0, 0, s * 90 + s * 14], tag=tag, pivot=piv))
    for k, (z, y, r) in enumerate([(3.1, 3.0, 1.6), (4.3, 2.6, 1.25), (5.4, 2.3, 0.95), (6.4, 2.1, 0.7), (7.2, 2.0, 0.5)]):
        d.append(P('Ball', [r, r * 0.9, r * 1.3], [0, y, z], 'main'))                    # tail
    d.append(P('Wedge', [0.18, 0.9, 1.1], [0, 2.05, 8.0], 'accent', rot=[90, 0, 0]))      # tail spade
    d.append(P('Wedge', [0.18, 0.9, 1.1], [0, 2.05, 8.0], 'accent', rot=[-90, 0, 0]))
    for z in (-2.2, -1.0, 0.2, 1.4, 2.6, 3.8):
        d.append(P('Wedge', [0.16, 0.6, 0.7], [0, 4.55 - abs(z) * 0.22 + (0.5 if z < -1.5 else 0), z], 'accent'))  # back spikes
    return d


M['dragon'] = dragon()

# ---------------------------------------------------------------- eggs
egg = [P('Ball', [1.0, 1.3, 1.0], [0, 0.65, 0], 'main')]
for (x, y, z, r) in [(0.3, 0.9, -0.38, 0.28), (-0.28, 0.55, -0.42, 0.22), (0.05, 0.3, -0.46, 0.2), (-0.36, 1.0, -0.1, 0.18), (0.42, 0.45, 0.05, 0.2)]:
    egg.append(P('Ball', [r, r, r * 0.6], [x, y, z], 'accent'))
M['egg'] = egg
M['egg_stone'] = [P('Ball', [1.0, 1.3, 1.0], [0, 0.65, 0], [128, 128, 132], 'Slate'),
                  P('Cylinder', [0.6, 1.6, 1.6], [0, -0.3, 0], [150, 146, 140], 'Concrete', rot=[0, 0, 90])]  # little pedestal
M['egg_shell'] = [P('Ball', [1.0, 0.5, 1.0], [0, 0.25, 0], 'main'),
                  P('Wedge', [0.3, 0.35, 0.3], [-0.25, 0.6, 0], 'main'), P('Wedge', [0.3, 0.3, 0.3], [0.22, 0.58, 0.1], 'main', rot=[0, 90, 0])]

# ---------------------------------------------------------------- carried props (origin = attach point)
M['backpack'] = [P('Block', [1.6, 1.8, 0.8], [0, 0, 0], [120, 74, 40], 'Fabric'),
                 P('Block', [1.2, 0.8, 0.3], [0, -0.35, 0.52], [98, 58, 30], 'Fabric'),
                 P('Block', [1.62, 0.25, 0.82], [0, 0.62, 0], [80, 48, 26], 'Fabric')]
M['flashlight'] = [P('Cylinder', [1.0, 0.32, 0.32], [0, 0, -0.3], [40, 40, 44], 'Metal', rot=[0, 90, 0]),
                   P('Cylinder', [0.25, 0.46, 0.46], [0, 0, -0.85], [60, 60, 64], 'Metal', rot=[0, 90, 0]),
                   P('Cylinder', [0.05, 0.38, 0.38], [0, 0, -0.98], [255, 246, 200], 'Neon', rot=[0, 90, 0], tag='light')]
M['owl'] = [P('Ball', [0.7, 0.85, 0.7], [0, 0.42, 0], [140, 100, 60]),
            P('Ball', [0.55, 0.5, 0.2], [0, 0.6, -0.28], [236, 224, 200]),
            P('Ball', [0.18, 0.18, 0.1], [-0.13, 0.64, -0.37], [20, 20, 20]), P('Ball', [0.18, 0.18, 0.1], [0.13, 0.64, -0.37], [20, 20, 20]),
            P('Wedge', [0.12, 0.14, 0.14], [0, 0.5, -0.4], [230, 170, 40], rot=[180, 0, 0]),
            P('Wedge', [0.16, 0.25, 0.16], [-0.2, 0.9, 0], [140, 100, 60]), P('Wedge', [0.16, 0.25, 0.16], [0.2, 0.9, 0], [140, 100, 60])]
M['shoes'] = [P('Block', [0.55, 0.3, 0.9], [-0.35, 0.15, 0], [250, 140, 180]), P('Block', [0.55, 0.3, 0.9], [0.4, 0.15, 0.15], [250, 140, 180], rot=[0, 14, 0])]


def footprints(n=14, step=1.6):
    f = []
    for i in range(n):
        s = -1 if i % 2 else 1
        f.append(P('Block', [0.35, 0.04, 0.6], [s * 0.3, 0.02, -i * step], [60, 46, 34], noShadow=True))
    return f


M['footprints'] = footprints()

# ---------------------------------------------------------------- dog (standing / sleeping)
def dog(sleep=False):
    c, dk = [150, 96, 52], [110, 68, 36]
    y = 0.55 if sleep else 1.0
    d = [P('Block', [1.4, 1.1, 2.6], [0, y + 0.3, 0], c),
         P('Block', [1.2, 1.1, 1.1], [0, y + (0.6 if sleep else 1.2), -1.6], c),
         P('Block', [0.7, 0.5, 0.6], [0, y + (0.4 if sleep else 1.0), -2.3], [200, 160, 120]),
         P('Block', [0.3, 0.25, 0.2], [0, y + (0.55 if sleep else 1.15), -2.62], [20, 20, 20]),
         P('Block', [0.3, 0.6, 0.15], [-0.5, y + (1.0 if sleep else 1.6), -1.4], dk, rot=[0, 0, 20]),
         P('Block', [0.3, 0.6, 0.15], [0.5, y + (1.0 if sleep else 1.6), -1.4], dk, rot=[0, 0, -20]),
         P('Block', [0.25, 0.25, 0.9], [0, y + 0.7, 1.6], c, rot=[-35 if not sleep else 0, 0, 0])]
    eye = [0.22, 0.06, 0.05] if sleep else [0.2, 0.22, 0.05]
    d += [P('Block', eye, [-0.3, y + (0.75 if sleep else 1.4), -2.16], [20, 20, 20]), P('Block', eye, [0.3, y + (0.75 if sleep else 1.4), -2.16], [20, 20, 20])]
    if not sleep:
        for x in (-0.45, 0.45):
            for z in (-0.9, 0.9):
                d.append(P('Block', [0.35, 1.0, 0.35], [x, 0.5, z], c))
    return d


M['dog'] = dog()
M['dog_sleep'] = dog(True)

out = os.path.join(os.path.dirname(__file__), '..', 'shared', 'models.json')
json.dump(M, open(out, 'w'), indent=0)
print('models:', ', '.join(f'{k}({len(v)})' for k, v in M.items()))
