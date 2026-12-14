"""Story 07 hair/hats -> shared/hair.json (head-centre studs, front = -Z). Run from the repo root."""
import json
import math

H = json.load(open('shared/hair.json'))


def b(size, pos, c, rot=None, shape='ball', **kw):
    d = {'shape': shape, 'size': size, 'pos': pos, 'c': c}
    if rot:
        d['rot'] = rot
    d.update(kw)
    return d


# Mom: auburn high ponytail with a pink scrunchie, a sleep mask pushed up on her forehead
H['sleepmask_pony'] = [
    b([1.36, 0.74, 1.38], [0, 0.3, 0.07], 'hair'),
    b([0.34, 0.72, 0.62], [-0.6, 0.02, 0.12], 'hair'), b([0.34, 0.72, 0.62], [0.6, 0.02, 0.12], 'hair'),
    b([0.42, 0.22, 0.42], [0, 0.6, 0.62], 'hair2', rot=[60, 0, 0], shape='cyl'),          # scrunchie
    b([0.5, 0.95, 0.5], [0, 0.32, 0.9], 'hair', rot=[-28, 0, 0]),                         # ponytail
    b([0.36, 0.7, 0.36], [0, -0.12, 1.02], 'hair', rot=[-10, 0, 0]),
    b([1.14, 0.34, 0.12], [0, 0.5, -0.62], 'hat', rot=[-18, 0, 0], shape='block', noShadow=True),   # sleep mask
    b([0.34, 0.06, 0.03], [-0.27, 0.48, -0.69], [40, 30, 40], rot=[-18, 0, 0], shape='block', noShadow=True),  # closed eyes printed on it
    b([0.34, 0.06, 0.03], [0.27, 0.48, -0.69], [40, 30, 40], rot=[-18, 0, 0], shape='block', noShadow=True),
]

# Dad: short brown hair + a long floppy striped nightcap with a pompom
cap = [([1.36, 0.24, 1.36], [0, 0.5, 0.06], 0, 'hair2'), ([1.18, 0.34, 1.18], [0, 0.74, 0.08], 0, 'hat'),
       ([0.94, 0.3, 0.94], [0.1, 1.0, 0.12], -14, 'hair2'), ([0.72, 0.3, 0.72], [0.28, 1.22, 0.16], -32, 'hat'),
       ([0.52, 0.28, 0.52], [0.52, 1.36, 0.2], -58, 'hair2'), ([0.36, 0.3, 0.36], [0.78, 1.38, 0.22], -92, 'hat'),
       ([0.26, 0.3, 0.26], [0.98, 1.24, 0.24], -140, 'hair2')]
H['nightcap'] = [b([1.3, 0.56, 1.32], [0, 0.3, 0.08], 'hair'),
                 b([0.12, 0.36, 0.3], [-0.62, 0.0, -0.05], 'hair', shape='block'), b([0.12, 0.36, 0.3], [0.62, 0.0, -0.05], 'hair', shape='block')] + \
                [b(s, p, c, rot=[0, 0, r] if r else None, shape='cyl') for s, p, r, c in cap] + \
                [b([0.36, 0.36, 0.36], [1.04, 1.03, 0.24], 'hair2')]

# Mrs. Pell: tall silver beehive, a front swoop, pearl pins and a plum velvet bow at the back
H['beehive_pin'] = [
    b([1.42, 0.76, 1.44], [0, 0.32, 0.08], 'hair'),
    b([1.22, 1.1, 1.22], [0, 0.92, 0.12], 'hair'), b([0.88, 0.72, 0.88], [0, 1.42, 0.14], 'hair'),
    b([0.95, 0.32, 0.42], [-0.16, 0.62, -0.5], 'hair', rot=[0, 0, -12]),
    b([0.34, 0.62, 0.55], [-0.62, 0.05, 0.14], 'hair'), b([0.34, 0.62, 0.55], [0.62, 0.05, 0.14], 'hair'),
    b([0.15, 0.15, 0.15], [0.52, 1.0, -0.22], 'hat'), b([0.15, 0.15, 0.15], [0.58, 0.86, -0.02], 'hat'), b([0.15, 0.15, 0.15], [0.46, 1.16, -0.32], 'hat'),
    b([0.4, 0.28, 0.16], [-0.2, 1.0, 0.66], 'hair2', rot=[0, 0, 12]), b([0.4, 0.28, 0.16], [0.2, 1.0, 0.66], 'hair2', rot=[0, 0, -12]),
    b([0.16, 0.16, 0.16], [0, 1.0, 0.71], 'hair2'),
]

# Harold (user: "improve Harold's hair"): a puffy eight-panel newsboy cap (band, button, curved brim) over white hair that
# hugs the sides, short sideburns, a messy fringe at the nape and two little curls over the ears
TWEED_D = [84, 70, 54]
H['flatcap_wisps'] = [
    # hair: a rim of white hair hugging the head under the cap, from ear to ear round the back, plus short sideburns
] + [b([0.34, 0.5, 0.24], [math.sin(math.radians(a_)) * 0.57, 0.18 - (0.06 if abs(a_) > 80 else 0), math.cos(math.radians(a_)) * 0.57], 'hair',
       rot=[0, a_, 0]) for a_ in range(-108, 109, 18)] + [
    b([0.12, 0.34, 0.22], [-0.58, -0.06, -0.2], 'hair'), b([0.12, 0.34, 0.22], [0.58, -0.06, -0.2], 'hair'),
    # cap
    b([1.38, 0.16, 1.38], [0, 0.5, 0.04], TWEED_D, shape='cyl'),                                 # band
    b([1.56, 0.52, 1.6], [0, 0.7, 0.04], 'hat'),                                                  # puffy crown
    b([1.32, 0.42, 0.95], [0, 0.66, -0.34], 'hat'),                                               # the newsboy puff over the brim
    b([0.18, 0.1, 0.18], [0, 0.98, 0.02], TWEED_D),                                              # button
    b([1.16, 0.08, 0.52], [0, 0.48, -0.82], 'hat', rot=[10, 0, 0], shape='block', noShadow=True),   # brim
]

# the mailman: postal peaked cap (navy, black band, gold badge) over short black hair
H['mail_cap'] = [
    b([1.28, 0.5, 1.3], [0, 0.3, 0.1], 'hair'), b([1.1, 0.5, 0.4], [0, 0.02, 0.52], 'hair'),
    b([1.32, 0.4, 1.32], [0, 0.62, 0.04], 'hat', shape='cyl'), b([1.44, 0.1, 1.44], [0, 0.85, 0.06], 'hat', shape='cyl'),
    b([1.35, 0.13, 1.35], [0, 0.48, 0.04], 'hair2', shape='cyl'),
    b([1.0, 0.06, 0.5], [0, 0.44, -0.8], [20, 20, 24], rot=[14, 0, 0], shape='block', noShadow=True),
    b([0.24, 0.24, 0.06], [0, 0.66, -0.69], [226, 186, 70], shiny=True),
]
json.dump(H, open('shared/hair.json', 'w'), indent=1)
print('hair:', len(H) - 1)
